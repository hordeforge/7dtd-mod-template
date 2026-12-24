# Agent Instructions — Anvil (7dtd-mod-template)

Rules for working on the template repo itself. A mod *generated* from this
template carries its own `AGENTS.md` (see `template/AGENTS.md`).

## What this repo is

Everything under `template/` is scaffolding that `new-mod.sh` instantiates:
`__MOD_NAME__`, `__MOD_DISPLAY_NAME__`, `__MOD_AUTHOR__`, and
`__MOD_PURPOSE__` are substitution tokens, and the `src/__MOD_NAME__/`
directory is renamed at scaffold time. Keep tokens intact; never replace one
with a concrete value inside `template/`.

## Editing rules

- **Nothing mod-specific.** The template must contain only structure,
  tooling, and discipline that any 7DTD mod needs. If a change only makes
  sense for one mod, it belongs in that mod, not here.
- **No absolute or machine-local paths in tracked files.** Machine paths
  live in a generated mod's ignored `.local.env`; this repo's docs refer to
  those keys, never to concrete paths.
- **No required paths into sibling checkouts.** Tool repos
  (`7dtd-playtest`, `7dtd-asset-pipeline`, …) are referenced by their
  installed CLIs or via `.local.env` keys, and their absence degrades
  gracefully (a skipped target, not a broken build).
- **`docs/best-practices.md` is vendored**, from
  `hordeforge/.github/MODDING_BEST_PRACTICES.md`. Do not edit its content
  except to re-sync from upstream (update the provenance header's date when
  you do). Anything Anvil-specific goes in the other docs.
- **Template CLAUDE.md stays exactly `@AGENTS.md`.** All instructions live
  in AGENTS.md; CLAUDE.md is only the import.

## Testing a change

Any change to `template/`, `new-mod.sh` or `scripts/` is proven by
scaffolding:

```bash
make check                  # scaffolds and runs every gate CI runs
```

`make check` is `.github/workflows/ci.yml` step for step: it re-scaffolds
`ci/smoke.conf` into the gitignored `.scratch/` (so a stale tree never makes
the gates pass), then runs the generated mod's `make test`, `make lint-shell`
and `make lint-py`, asserts what the scaffold made of that config's text with
`ci/check-smoke-mod.py`, holds `CHANGELOG.md` to the release contract its own
header states with `ci/check-changelog.py`, shellchecks `new-mod.sh` and
`ci/*.sh`, runs the modlet's
ruff rules over `ci/` and `scripts/`, type checks those and
`template/scripts/` with `uv check` (config: `ty.toml`), and proves `make package`
produces a zip that extracts to `Mods/<Name>/ModInfo.xml`. The last two steps
scaffold hostile values of their own: `ci/scaffolder-encoding.sh` from a config
that is not UTF-8, and `ci/scaffolder-hostile-text.sh` from one whose values
carry a quote, a backslash, a line break, a control character and a non-Latin
sentence stop. `make preflight`
names any missing host tool first. `make scaffold` alone, then working inside
`.scratch/anvil-smoke/CiSmoke`, is the loop for iterating on one gate. Never
mark template work done on inspection alone.

`ci/smoke.conf` carries text that is hostile on purpose (`&`, `<`, a quote in
the display name and author, a backslash and a straight quote in the display
name, an accented letter, a CJK sentence end), and `ci/check-smoke-mod.py` pins
what the substitution owes ModInfo.xml and to the C# string literal the console
command's description is written in. Change
either and the checker fails, by design.

`new-mod.sh` is re-runnable in the same sense: it builds the mod in a staging
directory and moves it into place as its last step, so an interrupted run
leaves no half-written mod that the next run would refuse. Proving that means
scaffolding, killing the run, and scaffolding again.

## Git workflow

Trunk-based: commit straight to `main`, small and self-contained, and push.
Take a worktree on a short-lived branch only for work that must not land yet
(risky, long-running, or awaiting review), then merge by fast-forward and
delete the branch. Concurrent sessions each use their own clone: git refuses
two worktrees on one branch, so a shared tree means a shared index. No
`Co-Authored-By` or other attribution trailers in commits or PRs.
