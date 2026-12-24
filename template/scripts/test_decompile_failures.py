#!/usr/bin/env python3
"""A failing decompile must fail one target check, not the whole run.

`verify-patch-targets.py` reports a per-target problem and carries on; a
raised `subprocess.TimeoutExpired` or `OSError` is not that. The caller
handles `RuntimeError` only, so either one escaped as a traceback that
killed the verifier partway through its target list and reported nothing
about the targets it never reached — the silent-green shape this suite
exists to prevent, one hung engine type away.

The same applies to how the decompiled bytes are read back. `subprocess.run`
hands over bytes; `text=True` decodes them with the locale's encoding, which
under LC_ALL=C is ASCII, so any engine type carrying a non-ASCII string
literal (the localized tables are full of them) raised UnicodeDecodeError
out of a gate that reports per-target problems instead of tracebacks. The
check below stands in for the real decoding the way `subprocess` does it, so
it fails on `text=True` under a C locale and passes on an explicit UTF-8.

`subprocess.run` is replaced, so nothing is executed and the answer does
not depend on the host's ilspycmd.
"""

from __future__ import annotations

import importlib.util
import locale
import os
import subprocess
import sys
from collections.abc import Callable
from types import ModuleType

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSEMBLY = "Assembly-CSharp.dll"
# A localized string literal as ilspycmd writes it: UTF-8, whatever the
# environment it ran in.
BODY = '\tpublic string Label { get { return "Café"; } }\n'


def decoding_run(
        stdout: bytes) -> Callable[..., subprocess.CompletedProcess[str]]:
    """A `subprocess.run` stand-in that decodes exactly as subprocess does.

    `text=True` picks the locale encoding, `encoding=` takes what the caller
    asked for, and bytes are what the child really produced.
    """
    def run(*_args: object, **kwargs: object) -> subprocess.CompletedProcess[str]:
        def decode(data: bytes) -> str:
            if kwargs.get("text"):
                return data.decode(locale.getpreferredencoding(False), "replace")
            return data.decode(str(kwargs["encoding"]), str(kwargs.get("errors", "strict")))
        return subprocess.CompletedProcess(
            args=["ilspycmd"], returncode=0,
            stdout=decode(stdout), stderr=decode(b""))
    return run


def load_verifier() -> ModuleType:
    """Import the hyphenated script by path; it has no package of its own."""
    path = os.path.join(SCRIPT_DIR, "verify-patch-targets.py")
    spec = importlib.util.spec_from_file_location("verify_patch_targets", path)
    if spec is None or spec.loader is None:
        raise SystemExit("ERROR: cannot load " + path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    verifier = load_verifier()
    failures: list[str] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        if ok:
            print("PASS " + name)
            return
        failures.append(name)
        print("FAIL " + name + (": " + detail if detail else ""), file=sys.stderr)

    real_run = subprocess.run

    def raising(exception: BaseException) -> Callable[..., subprocess.CompletedProcess[str]]:
        def run(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
            raise exception
        return run

    def decompiles(body: str) -> Callable[..., subprocess.CompletedProcess[str]]:
        def run(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(
                args=["ilspycmd"], returncode=0, stdout=body, stderr="")
        return run

    def exits_with(code: int, stderr: str) -> Callable[..., subprocess.CompletedProcess[str]]:
        def run(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(
                args=["ilspycmd"], returncode=code, stdout="", stderr=stderr)
        return run

    for name, patch, needle, subject in (
        ("a decompile timeout", raising(subprocess.TimeoutExpired(["ilspycmd"], 300)),
         "timed out", "Game"),
        ("ilspycmd cannot be launched",
         raising(OSError("No such file or directory")), "No such file", "Game"),
        ("ilspycmd exits non-zero", exits_with(1, "boom"), "boom", "Game"),
        ("the runtime probe times out",
         raising(subprocess.TimeoutExpired(["ilspycmd"], 60)), "did not answer", None),
        ("the runtime probe cannot be launched",
         raising(OSError("Permission denied")), "launched", None),
    ):
        cache: dict[tuple[str, str], list[str]] = {}
        verifier.subprocess.run = patch
        try:
            if subject is None:
                try:
                    probe = verifier.probe_ilspy()
                    ok = probe[0] is None and needle in probe[1]
                    detail = repr(probe)
                except Exception as exc:  # a raw escape is the defect
                    ok, detail = False, f"{type(exc).__name__}: {exc}"
            else:
                try:
                    verifier.decompile(verifier.Path(ASSEMBLY), subject, cache)
                    ok, detail = False, "returned instead of raising"
                except RuntimeError as exc:
                    ok = needle in str(exc)
                    detail = str(exc)
                except Exception as exc:
                    ok, detail = False, f"escaped as {type(exc).__name__}: {exc}"
        finally:
            verifier.subprocess.run = real_run
        check(name + " is a handled RuntimeError naming the type", ok, detail)
        check(name + " leaves the decompile cache unpolluted", cache == {}, repr(cache))

    # A type that decompiles fine must return the lines ilspycmd wrote and
    # cache them. An empty stand-in stdout would pass a decompile that
    # dropped its body on the floor, so the fixture carries real lines.
    WORLD_BODY = "\tpublic class World\n\t{\n\t}\n"
    cache = {}
    verifier.subprocess.run = decompiles(WORLD_BODY)
    try:
        body = verifier.decompile(verifier.Path(ASSEMBLY), "World", cache)
    finally:
        verifier.subprocess.run = real_run
    check("a successful decompile returns the type's own lines",
          body == WORLD_BODY.splitlines(), repr(body))
    check("a successful decompile caches them under the assembly and type name",
          cache == {(ASSEMBLY, "World"): WORLD_BODY.splitlines()}, repr(cache))
    # A cache that is written but never read pays for ilspycmd twice per type
    # and hides a type that decompiles differently the second time. A stand-in
    # that refuses to run at all proves the second call never reaches it.
    verifier.subprocess.run = raising(RuntimeError("the cache was not consulted"))
    try:
        again = verifier.decompile(verifier.Path(ASSEMBLY), "World", cache)
    finally:
        verifier.subprocess.run = real_run
    check("a cached type is not decompiled a second time",
          again == WORLD_BODY.splitlines(), repr(again))

    # The same type name in another assembly is another body, so it is
    # another entry. Keyed by the name alone, the second install was answered
    # from the first one's decompile and every target in it was checked
    # against the wrong engine version's source.
    OTHER_BODY = "\tpublic class World { /* v2 */ }\n"
    verifier.subprocess.run = decompiles(OTHER_BODY)
    try:
        other = verifier.decompile(verifier.Path("Other/Assembly-CSharp.dll"), "World", cache)
    finally:
        verifier.subprocess.run = real_run
    check("the same type in another assembly is decompiled again",
          other == OTHER_BODY.splitlines(), repr(other))

    # Decoded as UTF-8 whatever the locale is, so a C-locale gate (this
    # repository's own build.sh and package.sh export LC_ALL=C) still reads a
    # decompiled string literal instead of raising on it.
    locale.setlocale(locale.LC_ALL, "C")
    cache = {}
    verifier.subprocess.run = decoding_run(BODY.encode())
    try:
        body = verifier.decompile(verifier.Path(ASSEMBLY), "World", cache)
    except Exception as exc:  # a raw escape is the defect
        body, detail = None, f"{type(exc).__name__}: {exc}"
    else:
        detail = repr(body)
    finally:
        verifier.subprocess.run = real_run
    check("a non-ASCII decompiled body is read as UTF-8 under a C locale",
          body == BODY.splitlines(), detail)

    print(f"{len(failures)} failures.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
