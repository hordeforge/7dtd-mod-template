<!-- Vendored from hordeforge/.github MODDING_BEST_PRACTICES.md (upstream state: 2026-12-21, game V3.5.0 b16).
     Location: 7dtd-mod-template/docs/best-practices.md
     The body below is unmodified upstream, so sibling-repo paths in it resolve only in a
     workspace checkout. Machine-local install paths in §1 describe the machine the guide was
     validated on; your paths live in the ignored .local.env (see environment.md).
     Sync manually when upstream changes. -->

# 7 Days to Die modding: consolidated best practices

**Target game:** V **3.5.0** (b16)  
**Engine (this machine):** Unity **2022.3.62f2**, **Mono** (not IL2CPP), WindowsPlayer under Proton for client; dedicated is Linux/x86_64 headless  
**Last validated:** 2026-12-21 against the shipped V3.5.0 (b16) dedicated `Assembly-CSharp.dll` and `Data/Config` tree (sha256 pin in [`7dtd-engine-research/tools/data/stock_facts.json`](7dtd-engine-research/tools/data/stock_facts.json)), the corpus [3.5.0 changelog](7dtd-engine-research/docs/releases/changelog-3.5.0.md), [7d2dmodding.wiki.gg](https://7d2dmodding.wiki.gg/) (pages marked verified for 3.0), official [Mod Interface](https://7daystodie.wiki.gg/wiki/Mod_Interface) / [XUi](https://7daystodie.wiki.gg/wiki/XUi), [7DaysToDieMods.com](https://7daystodiemods.com/) install guidance, **the local Steam client install**, and the projects in this workspace.

This is the **workspace root** canonical guide. Project-specific docs stay for deep detail; this file owns **what to do where**, **which method to use when**, and **how to validate** after game updates.

| Deeper doc | Owns |
|---|---|
| [`7dtd-server-optimizer/docs/DEVELOPMENT.md`](7dtd-server-optimizer/docs/DEVELOPMENT.md) | EfficientServer-only workflow (rebuild, feature groups, RE dumps) |
| [`7dtd-server-optimizer/docs/ARCHITECTURE.md`](7dtd-server-optimizer/docs/ARCHITECTURE.md) | Dedicated-server hot path RE notes |
| [`7dtd-server-optimizer/docs/HOST_TUNING.md`](7dtd-server-optimizer/docs/HOST_TUNING.md) | CCD/NUMA/affinity, IRQ, storage; measure-first host ops |
| [`7dtd-server-optimizer/docs/OPTIMIZATION_IDEAS.md`](7dtd-server-optimizer/docs/OPTIMIZATION_IDEAS.md) | Research map: threading, I/O, net, near/far levers |
| [`7dtd-server-optimizer/docs/OPTIMIZATION_CANDIDATES.md`](7dtd-server-optimizer/docs/OPTIMIZATION_CANDIDATES.md) | Graded optim candidates from dedicated RE |
| [`7dtd-server-optimizer/docs/SCALE_1000x10000.md`](7dtd-server-optimizer/docs/SCALE_1000x10000.md) | Thought experiment: data structures for huge MP/AI |
| [`7dtd-server-optimizer/docs/SIM_PARALLELISM.md`](7dtd-server-optimizer/docs/SIM_PARALLELISM.md) | Speeding sim: extract off main, threading policy, hot paths, Amdahl |
| [`7dtd-server-optimizer/docs/FEATURES.md`](7dtd-server-optimizer/docs/FEATURES.md) | EfficientServer patch groups and acceptance notes |
| [`7dtd-engine-research/oss-tools/NOTES.md`](7dtd-engine-research/oss-tools/NOTES.md) | OSS tools survey (optim lessons from IceCoffee, SphereII, CSMM, …) |
| [`7dtd-engine-research/oss-tools/servertools.md`](7dtd-engine-research/oss-tools/servertools.md) | ServerTools optim-relevant bits |
| [`7dtd-engine-research/oss-tools/naiwazi.md`](7dtd-engine-research/oss-tools/naiwazi.md) | NAIWAZI ServerKit reconstruction |
| [`7dtd-engine-research/docs/loop/loop.md`](7dtd-engine-research/docs/loop/loop.md) | Complete dedicated server game/sim loop RE map |
| [`7dtd-engine-research/docs/INDEX.md`](7dtd-engine-research/docs/INDEX.md) | Dedicated RE dumps index |
| [`7dtd-realearth/docs/MODDING_REFERENCES.md`](7dtd-realearth/docs/MODDING_REFERENCES.md) | Link index (sites, Discords, tools) |
| [`7dtd-realearth/docs/MODLET.md`](7dtd-realearth/docs/MODLET.md) | RealEarth install + YDim expand |
| [`7dtd-realearth/docs/HEIGHT_LIMITS.md`](7dtd-realearth/docs/HEIGHT_LIMITS.md) | Vertical engine limits |
| [`7dtd-server-apm/docs/APM.md`](7dtd-server-apm/docs/APM.md) | Capture validity and evidence model |

### Evidence grades used below

| Grade | Meaning |
|---|---|
| **Measured** | Observed on this machine (log, filesystem, `serverconfig.xml`, assemblies) |
| **Official** | TFP release notes or official wiki |
| **Community 3.0** | 7d2dmodding.wiki.gg pages marked verified for 3.0 |
| **Workspace** | True of these four projects by design / code |

---

## 1. Current version snapshot

| Field | Value | Grade |
|---|---|---|
| Client log version | `Version: V 3.4.0 (b10) Compatibility Version: V 3.4.0` | Measured (client still V3.4.0 b10; client not re-extracted on b16) |
| Dedicated log version | `Version: V 3.5.0 (b16) Compatibility Version: V 3.5.0` | Measured (headless dedicated boot, 2026-12-21) |
| Unity | `2022.3.62f2` | Measured (`UnityPlayer.so` strings) + ARCHITECTURE |
| Runtime | Mono / MonoBleedingEdge | Measured (log: Mono path + Manager ReloadAssembly) |
| Stock Harmony | `Mods/0_TFP_Harmony`, `Name=TFP_Harmony`, **Version 1.1.1.1** on the V3.5.0 b16 dedicated install (1.1.0.4 on the V3.4.0 b10 client), `SkipWithAntiCheat=true` | Measured (`ModInfo.xml`, 2026-12-21) |
| Localization vanilla file | `Data/Config/Localization.csv` (not `.txt`) | Measured |
| XUi folders | `XUi_Common`, `XUi_Menu`, `XUi_InGame` each with `styles.xml`, `templates.xml`, … | Measured |
| Vertical markers in assembly | `Height255`, `ChunkBlockYDim`, `ChunkBlockYDimM1`, … | Measured (`strings` on dedicated `Assembly-CSharp`) |
| Local install pins | Client under Steam common (build `26309840`, has `Data/Config/toolbelt.xml`); dedicated studied from the shipped b16 copy (sha256 pin above) | Measured 2026-12-21 |

### Install roots on this machine (Measured)

| Role | Path |
|---|---|
| Client (Proton) | `~/.local/share/Steam/steamapps/common/7 Days To Die` |
| Dedicated | `~/.cache/zdtd-scratch/sdtd_v350` (the verified V3.5.0 copy; no Steam dedicated install is present on this host, 2026-12-21) |
| Client Managed | `…/7 Days To Die/7DaysToDie_Data/Managed/` |
| Dedicated Managed | `…/sdtd_v350/7DaysToDieServer_Data/Managed/` |
| Mods (both) | `<install>/Mods/` (log: load from `…_Data/../Mods`) |
| Proton userdata | `…/compatdata/251570/pfx/drive_c/users/steamuser/AppData/Roaming/7DaysToDie/` |
| Native userdata (if used) | `~/.local/share/7DaysToDie/` |
| Client logs (Proton) | `…/Roaming/7DaysToDie/logs/output_log_client__*.txt` |
| Generated worlds (Proton) | `…/Roaming/7DaysToDie/GeneratedWorlds/` |
| Stock worlds | `<install>/Data/Worlds/` (`Navezgane`, `Pregen*`, …) |
| Prefabs | `<install>/Data/Prefabs/` (`POIs`, `RWGTiles`, …) |

Dedicated can override userdata with uncommented `UserDataFolder` in `serverconfig.xml` (stock comment documents this).

### V3.3.0 inventory/equipment rework: what a b10 mod must change (Corpus)

The V3.3.0 dedicated assembly reworked item containers and the sign subsystem. A code mod built against V3.2.0 b10 breaks at compile time or on first use, and an XML mod that assumed a compiled toolbelt or a transactional-inventory patch point has nothing left to patch.

- **Equipment is 13 slots.** `EquipmentSlots.Backpack = 12` was appended; `Count` and `None` moved from 12 to 13, and every b10 slot keeps its number. `Equipment.GetSlotCount()` is the grid length, so loops over it now visit slot 12 and the armor passes include it. Sources: [`7dtd-engine-research/docs/gameplay/items.md`](7dtd-engine-research/docs/gameplay/items.md), [`combat-damage.md`](7dtd-engine-research/docs/gameplay/combat-damage.md).
- **The toolbelt is data-driven.** New `Data/Config/toolbelt.xml` and `ToolbeltConfig` size it: 10 play slots, 20 prefab-editor slots. The b10 constants `PUBLIC_SLOTS`, `INVENTORY_SLOTS`, `DUMMY_SLOT_IDX` and `SHIFT_KEY_SLOT_OFFSET` are gone. A mod that enumerates or hashes `Data/Config` must include the new file. Sources: [`items.md`](7dtd-engine-research/docs/gameplay/items.md), [`changelog-3.3.0.md`](7dtd-engine-research/docs/releases/changelog-3.3.0.md) §3.
- **The held item lives in `Hand`.** `HeldItemState` is replaced by `HoldingMode {Current, Bare, Transient}`; `EntityAlive.Hand` and `Inventory.Hand` own selection, equip and the held model, and `Inventory` keeps delegating wrappers. Source: [`items.md`](7dtd-engine-research/docs/gameplay/items.md).
- **Two equipment API breaks.** `Equipment.SetSlotItem(int, ItemValue)` lost its `isLocal` argument, and `Equipment.GetItems` was removed; read slots with `GetSlotCount()` and `GetSlotItem(i)`, or use the `ItemGrid`. Source: [`items.md`](7dtd-engine-research/docs/gameplay/items.md).
- **The inventory wire is client-serialized blobs.** `NetPackagePlayerInventory` carries optional `inventoryData`, `bagData` and `equipmentData` blobs plus the drag `ItemStack`; `NetPackagePlayerEquipment` carries one equipment blob. `NetPackageInventoryData*` and `NetPackageInventoryTransaction*` are gone with `TransactionalInventory`, `InventoryTransaction` and `InventoryManager`, so a mod that patched or sent the b10 transaction gate has no target. The b10 and b18 bodies are not mutually readable, so a client and a server must be on the same build. Source: [`protocol-packages.md`](7dtd-engine-research/docs/network/protocol-packages.md).
- **Signs.** `SignData` blobs are version 3 and carry `SignSharing` (`Private`, `Selectable`, `Copyable`); the reader still accepts versions 1 to 3 and rewrites them to 3, and `<sign>` XML gains an optional `sharing` attribute. Source: [`signs.md`](7dtd-engine-research/docs/gameplay/signs.md).
- **Saves still load.** The per-player `.ttp` header version moved to 62; a b10 save migrates on read and is rewritten in the new container format. A tool that parses `PlayerDataFile` directly must handle version 62. Source: [`save-region.md`](7dtd-engine-research/docs/world/save-region.md) §1.3.

### V3.4.0 delta: what a b18 mod must change (Corpus)

The V3.4.0 dedicated assembly adds a client-triggered drone recovery path and removes the dynamic mesh from every server call site. The save format did not move (`Constants.CurrentSaveVersion` stays 23, `PlayerDataFile` stays 62) and no package's `read`/`write` layout changed, so the same-build rule from the V3.3.0 rework above still applies. Sources: [`7dtd-engine-research/docs/releases/changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §3, §4, §6.3.

- **Package ids above 46 moved by +2.** The registered table holds 190 ids (b18: 188). Ids `0..44` are unchanged; `NetPackageDroneRecoveryRequest` = 45 (`i32 playerId`, `string actionId`, `ToServer`) and `NetPackageDroneRecoveryResponse` = 46 (`i32 playerId`, `i32 droneId`, `ToClient`) take the gap, both channel 0, reliable, uncompressed, post-authentication. Every id above 46 is +2 against b18, so `NetPackageLight` is 187, not 185. A mod that hardcodes a b18 package id, or filters, blocks or renumbers by id, must shift those ids and handle the new pair. A mod that logs or gates vehicle teleports must also cover `DroneManager.RecoverDroneForPlayer`, which a client dialog action reaches: it scans the player's active, unloaded and ownerless drones, teleports one to the owner, triggers a save and broadcasts `NetPackageVehicleCount`. Framing, channel bands, compression and the encryption handshake are unchanged. Source: [`7dtd-engine-research/docs/releases/changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §3, §6.2.
- **Dynamic mesh has no server call site left.** Twelve call sites were removed (block damage and placement, world falling blocks, `NetPackageSetBlock`, `chunkreset`, `ChunkManager`, `SaveAndCleanupWorld`, `Origin`, distant terrain, `DynamicObserver`), prefs 204 to 209 are no longer loaded, and `DynamicMeshManager.Init()` is reachable only from the console. A Harmony patch or a lever aimed at the server-side mesh path has nothing left to act on unless the mod starts the subsystem from the console; §10 covers the four `DynamicMesh*` serverconfig properties. Source: [`7dtd-engine-research/docs/releases/changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §6.3.
- **Carry capacity is a flat 96.** `buffs.xml` and `progression.xml` no longer grant 27, 45, 48 or 50 through the carry-capacity perks and buffs, and the item descriptions that printed those numbers moved with them, so every player has one carry limit. A mod that patches those perk or buff values, or expects per-rank carry numbers, must target the flat value. Source: [`7dtd-engine-research/docs/releases/changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §5.

### V3.5.0 delta: what a b10 mod must change (Corpus)

The V3.5.0 dedicated assembly is a bug-fix and platform release. No wire package was added or removed and the registered table still holds 190 ids in the same order. The save format did not move, so a b10 world loads on a b16 server. One package layout and the handshake versions changed, and several chunk, console and log paths moved. A code mod built against V3.4.0 b10 must rebuild against the b16 `Assembly-CSharp.dll`, and a client and server must be on the same build. Sources: [`7dtd-engine-research/docs/releases/changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §1, §3, §4, §6.

- **One wire package gained a field.** `NetPackageAddRemoveBuff` gains a trailing `instigatorItemName` string after the existing vector, set by `MinEventActionAddBuff` from the applied item's XML name. A b10 reader and a b16 writer disagree on the declared payload length and disconnect with an `InvalidDataException`; the 190 ids and their order are unchanged. Handshake strings move to package ids `1 3.50.16`, GSI `V.3.50.16` and login `V 3.5.0`, and the version authorizer rejects a V3.4.0 minor (40) peer. Framing, channels, compression, the 17-byte `0xCA` pre-auth challenge and the `authstate_*` strings are unchanged. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §3.
- **Saves still load.** No record version moved: `Constants.CurrentSaveVersion` stays 23, `PlayerDataFile` stays 62, its inner versions stay 38 and 47. `WorldState.SaveLoad(Stream)` shrank only in its catch handler log call and in the version literals passed to the reader, which the reader ignores. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §4.
- **Chunk diagnostics moved.** `ChunkManager.DetermineChunksToLoad` no longer writes a per-chunk timestamp into the static dictionary for every observer call, and `ChunkProviderGenerateWorld` gains `DiagnosticGenerationStart` and `DiagnosticGenerationEnd` monitor and timestamp writes. `ChunkCluster.ChunkRegenerationState` and `UpdateRegenerationDiagnostic` replace the old per-chunk timestamp dictionaries and `UpdateRegenerationState`; `Chunk.FormatRegenerationLayers` is replaced by `GetNeedsRegenerationDebugString` and `GetNeedsCopyingDebugString`. Regeneration decisions are unchanged, but a mod that patches those methods or the static timestamp dictionary must retarget. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §6.1.
- **Console command `ftw` is now `lcg`.** `ConsoleCmdLogFellThroughWorldDebugInfo` (aliases `ftw`, `fellthroughworld`) is removed; `ConsoleCmdLogChunkGenerationDebugInfo` (`lcg`, alias `logChunkGenerationState`) replaces it and keeps `ftw` as a subcommand. It is marked client-executable, so a remote admin's call routes to the client. The registry still has 190 rows and no permission level changed. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §6.2.
- **Error logging moved to `SdtdErrorCodes`.** `Log.Error` plus `Log.Exception` pairs became `Log.Exception(ex, message, subsystem, SdtdErrorCodes)`. Server paths include `WorldState.SaveLoad`, `EntityCreationData.ApplyToEntity`, `ChunkSnapshotUtil.LoadChunk`, `Chunk.read`, `World.Read*Volumes`, `SleeperVolume`, `EventPrefabs.Load`, `Prefab`, `NetPackageVehicleDataSync`, `VehicleManager.Update` and `Vehicle.SetupProperties`. A log scraper or Harmony patch on those sites sees new text and sink. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §6.4.
- **`Data/Config` changed five files.** `shapes.xml` sets `LightOpacity="0"` on 106 shapes (greenhouse light); `progression.xml` and `buffs.xml` carry the Euthanizer rework and the sprained-arm exclusion; `items.xml` adds 16 DLC cosmetic armors with no existing property changed; `Localization.csv` adds 26 rows. `xmlsToLoad` and every `behaviour` setting are unchanged. The dedicated server does not load the new `Platform.Kraken` backend (Twitch Drops grants are platform-side), so a dedicated mod has no Kraken seam. Source: [`changelog-3.5.0.md`](7dtd-engine-research/docs/releases/changelog-3.5.0.md) §1, §5.

### V3.0 modding deltas that still matter on 3.0.1 (Official)

From [V3.0 release notes](https://7daystodie.com/v3-0-dead-hot-summer-release-notes/) (still the API contract; V3.0.1 is bugfix only):

1. **WebDashboard is in core.** Code mods reference **`Assembly-CSharp.dll` only** for game APIs (no extra WebDashboard assemblies).
2. **Publicizer:** overrides of vanilla methods may need to be **public**.
3. **`Localization.txt` → `Localization.csv`.**
4. **`entitygroups.xml`** is proper XML again (old text format still accepted for now; write real XML).
5. **XUi overhaul:** folder `XUi` → **`XUi_InGame`**, `controls.xml` → **`templates.xml`**, new binding system `{% expression %}`, new views, rect-over-panel preference.
6. **Sandbox:** many legacy `serverconfig.xml` knobs moved into **`SandboxCode`**.
7. **XML shape refactors** (pipe properties → nested classes, composite tile entities, renamed properties like `Map.Color` → `MapColor`). XPath targeting old shapes will break.
8. **Major-version save warning** when loading older major saves (Added in V3.0 changelog).

[V3.0.1 Stable](https://7daystodie.com/v3-0-1-stable-release/): Sign-Tech, cosmetics, degradation reset, loot bag UI, multiplayer edge cases. **No new mod API surface.**

### After every Steam update

1. Stop client and dedicated.
2. Verify game files if anything looks wrong (also undoes engine expand).
3. Rebuild every C# mod against **this install’s** `*_Data/Managed/`.
4. Re-check Harmony targets (ILSpy / Cecil dumps).
5. Re-run a short loadgen + APM scenario before trusting optimizations.
6. If you use RealEarth engine expand: re-apply after Verify.

---

## 2. Mental model: layers (shallowest first)

Prefer the **shallowest** layer that solves the problem. Depth costs update fragility, EAC friction, and install burden.

| Layer | Changes | Client install? | EAC? | Survives updates? | Use for |
|---|---|---|---|---|---|
| **0. Outside `Mods/`** | Telnet / WebAPI / host tools / external bots | No | On OK | Yes | Crossplay admin, APM **host** capture, loadgen process |
| **1. XML / XPath modlet** | `Data/Config` via mod `Config/*.xml` | Server only (XML push) | Usually on | Yes if XPath stays valid | Balance, loot, recipes, spawns, progression |
| **2. Assets** | Bundles, icons (`UIAtlases/…`) | **Yes** every client | Usually on | Bundle must match Unity | Models, sounds, icons |
| **3. ModAPI (C# `IModApi`)** | New systems / commands / WebMod plugins | Usually yes if clients run code | Usually **off** | Rebuild each update | Console cmds, session systems, bridges |
| **4. Harmony** | Runtime patches on `Assembly-CSharp` | Same as C# | Usually **off** | Breaks on renames | Intercept compiled behavior |
| **5. Engine expand / binary patch** | Permanent edits to game DLLs (e.g. YDim) | Matching expanded install | Off / no EAC path | **Verify undoes it** | Only when stock limits block the product (RealEarth height) |

**Crossplay:** stock `serverconfig.xml` documents `ServerAllowCrossplay`. Community Getting Started (3.0): crossplay wants **EAC on** and effectively **no content mods** for console join; use layer 0 for automation. Crossplay also constrains slots and RWG size (community wiki; re-check current console branch if multi-platform).

**Never delete `Mods/0_TFP_Harmony`.** Stock Harmony is required for C# mods. Measured: client loads it first and runs `[Harmony] Init done` before other mod `InitMod`.

### Method chooser (when to use what)

| Goal | Method | Do not |
|---|---|---|
| Change numbers in XML data (damage, loot, recipes, spawn tables) | **XPath modlet** | Edit vanilla `Data/Config` on disk |
| Add text strings | **`Localization.csv`** in mod root | `Localization.txt` |
| New mesh / sound / icon | **Asset bundle / UIAtlases** + XML refs | Expect server to push assets |
| New console command, session object, JSON config load | **`IModApi.InitMod`** | Patch `Update` every frame for config |
| Change behavior of existing compiled methods | **Harmony** Prefix/Postfix first | Transpile first; ship second Harmony |
| Skip work only on dedicated | Harmony + **`GameManager.IsDedicatedServer`** gate | Run presentation skips on clients blindly |
| Measure host CPU / GC / threads | **`7dtd-server-apm` host collectors** (layer 0) | Put optimizers in the capturer |
| Measure managed method time | **APM bridge** Harmony instrumentation only | Combine with AI LOD “fixes” in same DLL |
| Apply reviewed AI/mesh budgets | **EfficientServer** after APM evidence | Invent patches without a baseline |
| Fake multiplayer load | **`7dtd-loadgen`** LiteNetLib clients | Use real clients for CI soak only if needed |
| Earth terrain / tall columns | **RealEarth** tiles + **YDim expand** (required for real height) | Put expand in EfficientServer |
| Choose API for a RealEarth gap | **`7dtd-realearth/docs/GAP_HARMONY_MODLETS.md` §0b** (vs XPath/IModApi/Harmony/XUi/WebMod/bake) | Force XML-only or second Harmony |
| Admin automation with empty `Mods/` | **Telnet / WebDashboard** | Harmony admin frameworks on crossplay |
| UI layout / HUD | **XUi XPath** under `Config/XUi_*` + `{% %}` | Pre-3.0 `{binding}` / `XUi/` paths |
| Sandbox difficulty-style knobs | **`SandboxCode`** in `serverconfig.xml` | Removed V2 property names (see §10) |

---

## 3. Workspace project boundaries (what goes where)

Sibling projects are independent git trees. None silently installs or mutates another. Prefer each project's `AGENTS.md` for Owns / Does not own detail. (Workspace README + each project README.)

### Testing ownership (three tiers)

| Tier | Project | Owns | Must not |
|---|---|---|---|
| **Isolation** | `7dtd-sandbox` (Safehouse; remote `7dtd-sandbox`) | Fresh Steam-free client/dedi instances and `sb` lifecycle (`create`, `launch`, `stop`, `wipe`, `destroy`) | Gameplay suites, scoring, mod scenario logic |
| **Harness** | `7dtd-playtest` (Vanguard) | Host orchestrator, provisioning adapters, declarative JSON suites (`suites/*.json`), stock Catalog cases (`smoke`, `core`) | Lab isolation, config rendering, port allocation, exec'ing a dedicated, production deploy, mod-local cases |
| **Mod-local** | Each mod repo | Mod-specific scenarios via local `IScenarioProvider` implementations | Stock-fidelity suites that belong in playtest; sandbox lifecycle |

A run picks two axes, not one fused target: `--provision managed|attach` (who owns the server process; managed is always a Safehouse instance) and `--server stock|zdtd` (which server is under test), plus an attach-only `--readonly` for a production host. Folder is `7dtd-sandbox/`; product name is Safehouse. Stock-fidelity suite files stay under playtest; a mod repo keeps its own suite JSON beside its own provider and runs it with `--suite-file`.

### Full project roster

| Project | Responsibility | Must not | Typical install surface |
|---|---|---|---|
| **`7dtd-sandbox`** (Safehouse) | Steam-free client/dedi instance isolation + `sb` CLI | Own playtest suites or scoring | External tool; no game `Mods/` entry |
| **`7dtd-playtest`** (Vanguard) | Stock-client scenario harness, JSON suites, Catalog plumbing | Isolate instances; host production; own mod-local cases | `Mods/7dtd-playtest/` + host Python/`uv` |
| **`7dtd-server-container`** (Outpost) | LAN dedicated Podman deploy, config template, mod staging | Measurement, RE, playtest scoring, sandbox CLI | Container image only |
| **`7dtd-loadgen`** (Screamer) | Controlled LiteNetLib clients, dedicated start helpers, workload manifests | Measure or optimize the server; ship game-balance content; act as playtest oracle | **No** game `Mods/` entry; external `net8` process |
| **`7dtd-server-apm`** (Geiger) | Host + optional bridge **measurement**, compare, budget, export | Apply performance "fixes"; embed loadgen protocol; auto-edit EfficientServer | Host: Python/`uv`. Optional: `Mods/7dtd-server-apm-bridge/` |
| **`7dtd-server-optimizer`** (Crucible / EfficientServer) | **Reviewed** Harmony optimizations only (AI LOD, dedicated skips, mesh budgets, pathfinding graph throttle) | Ship profiler UI; generate load; invent patches without APM evidence | `Mods/EfficientServer/` (dedicated) |
| **`7dtd-realearth`** (Pangea / RealEarth) | Real-world terrain packs, streaming, real-height inject, world bake | Become a general optimizer or APM tool | `Mods/RealEarth/` + engine expand tools; offline Python under `tools/` |
| **`7dtd-fastconnect`** (Hotwire) | Client join-by-IP / auto-join / boot skip helper | Gameplay automation or server fixes | Client `Mods/` helper only |
| **`7dtd-wasm`** (Quarantine) | Embeddable Wasm sandbox host (fuel, memory, ABI caps) | Filesystem lab isolation (that is Safehouse); game objects | Host library / embed surface |
| **`7dtd-fps-bots`** (Clanker) | Server-side FPS combat bots + neural brains | Loadgen demand bots; playtest stock suites | `Mods/` dedicated (EAC off) |
| **`7dtd-server-guard`** (Landclaim) | Server-side behavioral validation, inventory conservation, anti-cheat evidence | Client scanners; automatic permanent bans by default | `Mods/` dedicated |
| **`7dtd-engine-research`** (Schematics) | Stock dedicated RE narratives + Cecil dump tooling | Shipping optim patches or product mods | Docs + offline tools only |
| **`7dtd-asset-pipeline`** (Shamway) | Editable Unity assets → validated `Resources/*.unity3d` + offline gates | Runtime game server; playtest harness | Offline Python/`uv` + consumer modlet layout |
| **`7dtd-vision-review`** (deadeye) | Vision-model clip review gateway (advisory evidence) | Acceptance sign-off; owning clips/intent | External CLI / MCP |
| **`zdtd-server`** (BloodWire) | Native Zig dedicated rewrite (client wire) | Mod host; stock APM Mono bridge target | Standalone binary |

### Offline tooling vs in-game mod (Workspace)

| Kind | Lives in | Loaded by game? | TFM examples |
|---|---|---|---|
| In-game mod DLL | `Mods/<Name>/*.dll` | Yes | **net48** (EfficientServer, APM bridge, RealEarth) |
| Offline pipeline | `7dtd-realearth/tools/` Python | No | uv / Python 3.11+ |
| Engine height patcher | RealEarth `Tools/` / `engine_patcher` | No (run while game stopped) | net48 console app |
| Loadgen client | `7dtd-loadgen` | No | **net8.0** |
| Host APM | `7dtd-server-apm` Python + optional eBPF | No | uv |

**Rule:** if it is not loaded through `[MODS]`, it may use modern .NET or Python. If it is loaded by the game, target **net48** and reference **this** install’s Managed assemblies with `Private=false`.

### Intended performance loop (Workspace)

```
loadgen scenario  →  APM baseline  →  explicit EfficientServer change
                  →  same load shape  →  APM compare + budget gate
```

RealEarth can be the world under test; it is not required by the other three.

### Where work belongs (decision table)

| You want to… | Put it in |
|---|---|
| Isolate a Steam-free client/dedi instance for a harness | `7dtd-sandbox` (Safehouse; `sb` CLI) |
| Run stock-client gameplay suites (drive + assert) | `7dtd-playtest` (`suites/*.json` + Catalog) |
| Add mod-specific playtest cases | Owning mod via `IScenarioProvider` (not playtest stock suites) |
| Deploy a LAN dedicated container | `7dtd-server-container` |
| Join N simulated clients and wander/die/respawn | `7dtd-loadgen` |
| Capture CPU, GC, threads, managed timings | `7dtd-server-apm` (+ optional bridge DLL) |
| Tighten distant AI / skip dedicated-only work / bound mesh | `7dtd-server-optimizer` after evidence |
| Build Earth tiles, stream terrain, expand YDim | `7dtd-realearth` |
| Client join-by-IP / intro skip only | `7dtd-fastconnect` |
| Sandbox-host untrusted wasm mods | `7dtd-wasm` (Quarantine; not Safehouse) |
| Server-side FPS combat bots | `7dtd-fps-bots` |
| Server-side anti-cheat / behavioral validation | `7dtd-server-guard` |
| Stock dedicated RE narratives and Cecil dumps | `7dtd-engine-research` |
| Editable Unity assets → validated Resources | `7dtd-asset-pipeline` |
| Vision-model clip review gateway | `7dtd-vision-review` |
| Native Zig dedicated rewrite (client wire) | `zdtd-server` |
| Change zombie HP / loot tables / recipes | XML modlet (own or separate), not optimizer |
| Automate admin without blocking crossplay | Telnet / WebAPI (layer 0), not Harmony |
| Add a HUD globe for RealEarth | RealEarth XUi + assets, not EfficientServer |
| Instrument `gmUpdate` for a report | APM bridge only (no optimization side effects) |
| Bake a finite playable heightmap world | RealEarth offline `bake-world` → GeneratedWorlds / importer path |
| Stream absolute Earth tiles at runtime | RealEarth C# streamer + Harmony inject |

### Who installs which DLL (Workspace + Measured installs)

| Mod | Client | Dedicated | Notes |
|---|---|---|---|
| `0_TFP_Harmony` | Stock | Stock | Never delete |
| EfficientServer | Usually no | Yes | Config `DedicatedOnly` default **true** (code) |
| 7dtd-server-apm-bridge | No | Optional | Instrumentation + WebMod panel; EAC off when using mods |
| RealEarth | Yes (product) | Yes (MP/tests) | Expand tools required for real height product |
| TFP_CommandExtensions | Stock sample on DS | Stock | Extra server commands |
| Xample_MarkersMod | Stock sample on DS | Stock | Example **WebMod** markers plugin |

### Evidence rules (APM, Workspace)

- Missing evidence is **unavailable**, not a healthy zero.
- Health grades need sufficient coverage (see APM docs; ~80% weighted coverage threshold).
- Comparisons reject mismatched layer sets, collector selection, or durations differing by more than ~10%.
- Lower CPU alone does **not** accept an optimization: validate combat, sleepers, quests, MP separation, saves.
- Deep entity/path hooks in the bridge are **off by default** because high-frequency timing has measurable overhead (bridge README).

---

## 4. Modlet layout (always)

```
7DaysToDie/   or   7 Days to Die Dedicated Server/
  7DaysToDie.exe | 7DaysToDieServer.x86_64
  Mods/
    0_TFP_Harmony/                 # stock; never delete or replace
      ModInfo.xml
      0Harmony.dll
      TfpHarmony.dll
      Mono.Cecil*.dll              # shipped by TFP for HarmonyX (Measured)
      MonoMod.*.dll
    YourMod/
      ModInfo.xml                  # required or folder is ignored
      Config/                      # XPath; mirror Data/Config names
        items.xml                  # must use <configs> root for XPath ops
        blocks.xml
        XUi_InGame/windows.xml     # V3 path names (Measured folders)
      YourMod.dll                  # optional C#
      Config/yourmod.json          # optional runtime config (this workspace)
      Localization.csv             # 3.x (not .txt)
      UIAtlases/ItemIconAtlas/     # icons (not legacy ItemIcons/ post-A18)
      WebMod/                      # optional WebDashboard plugin assets
```

### Install rules

1. **`ModInfo.xml` sits directly under `Mods/YourMod/`** (no zip nesting `YourMod/YourMod/`). Community install guides + Measured load paths.
2. **Do not edit** vanilla `Data/Config/*` in place. Updates wipe it; use XPath. (Community 3.0 + Official)
3. **Load order** is folder order under `Mods/`. Measured client log: `0_TFP_Harmony` then `RealEarth` (alphabetical / `0_` prefix). Last writer wins on conflicting XPath.
4. **Same mod on client and dedicated** when the DLL or assets matter. Pure XML server-only is the exception. Dedicated-only optimizers are an intentional exception (EfficientServer).
5. **Tag releases** with **game version** (`3.0.1`) as well as mod semver.
6. Keep stock **`0_TFP_Harmony`**. Do not ship a second Harmony or a competing MonoMod stack in your mod folder.

### Modern `ModInfo.xml` (Measured stock + workspace mods)

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<xml>
  <Name value="YourModId" />
  <DisplayName value="Human Readable Name" />
  <Description value="What it does." />
  <Author value="You" />
  <Version value="1.0.0" />
  <Website value="" />
  <!-- stock Harmony and our server DLLs set this -->
  <SkipWithAntiCheat value="true" />
</xml>
```

Pre-1.0 ModInfo shapes are obsolete (Community 3.0). `Name` is the mod id used in logs (`Loaded Mod: TFP_Harmony`).

---

## 5. XML / XPath best practices

### How patches work (Community 3.0)

1. Game loads vanilla `Data/Config/foo.xml`.
2. Each mod’s `Config/foo.xml` applies **XPath operations** in load order.
3. Prefer **targeted** set/append/remove over wholesale file replace.

**Root element:** XPath files use a **`<configs>`** root (community XPath page). Vanilla files use their own roots (`<items>`, …). Do not paste vanilla root wrappers into XPath files.

Commands (verified for 3.0 on community wiki): `set`, `setattribute`, `remove`, `removeattribute`, `append`, `insertAfter`, `insertBefore`, `csv`. Optional A22+ `<if condition="HasMod('OtherMod')">` for soft deps.

| Command | Use when | Missing target |
|---|---|---|
| `set` | Attribute **exists**; change its value | Warns; does not create |
| `setattribute` | Add or change attribute by name | Creates attribute |
| `append` | Add children or suffix attribute text | Creates children |
| `insertBefore` / `insertAfter` | Precise sibling placement | Creates siblings |
| `remove` / `removeattribute` | Delete node or attribute | Warns if absent |
| `csv` | One entry in a delimited list (tags) | Per wiki semantics |

### Prefer

```xml
<configs>
  <set xpath="/items/item[@name='gunHandgunT1Pistol']/property[@name='DegradationMax']/@value">500</set>

  <append xpath="/recipes">
    <recipe name="myItem" count="1" craft_area="workbench">
      <ingredient name="resourceScrapIron" count="10"/>
    </recipe>
  </append>

  <csv xpath="/items/item[@name='toolPickaxeT0Stone']/property[@name='Tags']/@value"
       delim="," op="add">mytag</csv>
</configs>
```

### Avoid

- Copy-pasting entire vanilla files into the mod.
- Fragile indices (`/items/item[17]`) that shift every patch.
- Over-broad paths that rewrite every item accidentally.
- Editing `Data/Config` on disk.
- Missing leading `/` on XPath; wrong case (XPath is case-sensitive).
- Using `<` inside attributes without `&lt;`.

### Developer notes on disk

Vanilla ships **`Data/Config/XML.txt`** (Measured: ~123 KB on client and dedicated). Informal but useful for property semantics. Prefer it over random forum posts for field meaning.

### Localization (3.x)

- **`Localization.csv`** in the mod root (Official + Measured vanilla file name).
- Prefix keys with mod id (`yourmod_ui_title`).

### Cheatsheets

- [XPath (3.0)](https://7d2dmodding.wiki.gg/wiki/XPath)
- [XPath Cheat Sheet](https://7d2dmodding.wiki.gg/wiki/XPath_Cheat_Sheet)
- [XML File Index](https://7d2dmodding.wiki.gg/wiki/XML_File_Index)
- sphereii XPath thread (TFP forums)

### Sandbox / serverconfig (V3) (Official + Measured stock DS config)

- Difficulty-style knobs live in **`SandboxCode`**. Stock default comment: Adventurer equivalent `AAAJABJACJADJARFBNC`.
- Generate codes via in-game sandbox UI “copy code”, or community [Sandbox Code Generator](https://7d2dmodding.wiki.gg/wiki/Sandbox_Code_Generator).
- **Still in `serverconfig.xml` on this install** (non-exhaustive, Measured): ports, visibility, `EACEnabled`, `ServerAllowCrossplay`, `Telnet*`, `WebDashboard*`, `MaxSpawnedZombies`, `MaxSpawnedAnimals`, `ServerMaxAllowedViewDistance`, `DynamicMesh*`, `WorldGenSeed` / `WorldGenSize`, `GameWorld`, `UserDataFolder` (commented), land claim knobs, `SandboxCode`.
- **Removed / converted into Sandbox** (Official V3.0 list): `GameDifficulty`, `BlockDamagePlayer`, `BlockDamageAI`, `BlockDamageAIBM`, `XPMultiplier`, `DayNightLength`, `DayLightLength`, `BiomeProgression`, `StormFreq`, `DeathPenalty`, `DropOnDeath`, `DropOnQuit`, `JarRefund`, `EnemySpawnMode`, `EnemyDifficulty`, `ZombieFeralSense`, `ZombieMove`, `ZombieMoveNight`, `ZombieFeralMove`, `ZombieBMMove`, `AISmellMode`, `BloodMoonFrequency`, `BloodMoonRange`, `BloodMoonWarning`, `BloodMoonEnemyCount`, `LootAbundance`, `LootRespawnDays`, `AirDropFrequency`, `AirDropMarker`, `QuestProgressionDailyLimit`.

Do not invent removed property names. Prefer `SandboxCode` + remaining dedicated knobs.

**RWG size (Measured stock comment):** officially supported widths **6144-10240**, multiple of **2048** (e.g. 6144, 8192, 10240). Larger custom worlds exist in the wild but are outside that comment’s support statement.

---

## 6. Assets and XUi (V3)

### Assets

- Match **Unity version to the game** for bundles (**2022.3.62f2** on this install).
- Icons: **`UIAtlases/ItemIconAtlas/`** (Official Mod Interface: path changed A18; legacy `ItemIcons/` is obsolete).
- Clients must install asset mods; they do **not** push like XML (Community 3.0).
- A bundle the runtime accepts needs a class-142 `AssetBundle` object and the game's own editor revision. `shamway` ([`hordeforge/7dtd-asset-pipeline`](https://github.com/hordeforge/7dtd-asset-pipeline)) gates both offline, plus stem collisions, icon atlas cells and clip format. It also synthesizes texture, audio and text bundles without Unity; meshes, prefabs and materials still need the editor.

### XUi (V3 overhaul) (Official wiki + Measured folders)

| Old (pre-3.0) | Current (3.0+) |
|---|---|
| `Data/Config/XUi/` | **`XUi_InGame/`** (plus `XUi_Menu/`, `XUi_Common/`) |
| `controls.xml` | **`templates.xml`** |
| `{binding}` / `{# ncalc }` | Prefer **`{% expression %}`** (typed NCalc bindings) |
| `force_hide` | Use normal **`visible`** |

Rules of thumb:

- Prefer **rect** over **panel** where possible.
- Register custom bindings/parsers in **`IModApi.InitMod`** before UI init (`BindingMethodCache` / `ParsingMethodCache`) per official XUi page.
- Main menu was redesigned in 3.0; full in-game HUD overhaul is still forthcoming (Official notes). Expect further UI churn.
- Docs: [XUi](https://7daystodie.wiki.gg/wiki/XUi).

### WebDashboard / WebMod (Official V3 + Measured stock samples)

- WebDashboard is **core**, not a separate mod assembly (Official V3.0).
- Stock DS includes **`Xample_MarkersMod`** with a `WebMod/` folder (example plugin).
- APM bridge uses the same pattern: `WebMod/` UI + authenticated API route; does **not** open a separate web listener (bridge README). Enable `WebDashboardEnabled` and use `WebDashboardPort` (stock default **8080**).
- **When:** extend dashboard with a plugin. **When not:** do not reintroduce old external WebDashboard DLL references.

---

## 7. C# ModAPI best practices

### Entry point

```csharp
public class ModApi : IModApi
{
    public void InitMod(Mod _modInstance)
    {
        // Fast, defensive: log, never throw if you can recover
    }
}
```

Measured log sequence: `[MODS] Found ModAPI in assembly …, creating instance` then your init. Console commands subclassing `ConsoleCmdAbstract` are auto-discovered (community + common practice; used across this workspace).

### Project setup (Measured csproj patterns)

| Setting | Practice | Evidence |
|---|---|---|
| Target | **net48** for in-game mod DLLs | RealEarth, EfficientServer, ApmBridge csproj |
| References | `Assembly-CSharp`, `UnityEngine.CoreModule`, game’s `0Harmony`; **Private=false** | Same |
| Optional Managed refs | `Newtonsoft.Json`, `LogLibrary`, … as needed | EfficientServer / bridge |
| Harmony path | `<install>/Mods/0_TFP_Harmony/0Harmony.dll` | RealEarth csproj |
| Do not ship | Vanilla assemblies, second Harmony, extra MonoMod stack | Stock already ships Cecil for Harmony |
| Path | Build against **this** install’s Managed after every update | GAME_VERSION.md |
| V3 WebDashboard | Core only; no extra dashboard assembly refs | Official V3.0 |

Tools **not** loaded by the game (loadgen, host APM, patchers) may use modern .NET (loadgen **net8.0**).

### Do

- Gate dedicated-only logic with `GameManager.IsDedicatedServer` (EfficientServer: `DedicatedOnly` config, default true).
- Prefer public APIs over private field digging when possible.
- Register console commands via `ConsoleCmdAbstract`.
- Log with the game logger under a clear prefix (`[YourMod]` / project constants).
- Fail soft per feature: one missing Harmony target must not kill the whole mod (`PatchAllSafe` pattern in EfficientServer; optional targets in DedicatedSkipPatch).

### Don’t

- Ship a second Harmony that conflicts with `0_TFP_Harmony`.
- Hardcode absolute Steam paths in released builds; inject `GameDir` at build time (RealEarth uses `SEVENDTD_GAME_DIR` / `GameDir`).
- Assume Windows-only paths on Linux dedicated (`7DaysToDieServer_Data` vs `7DaysToDie_Data`).
- Put measurement and optimization in the same DLL (this workspace splits APM bridge vs EfficientServer on purpose).

### EAC

- Client: launch **without EAC** for most DLL mods (Community 3.0).
- Dedicated: `EACEnabled=false` when required (loadgen serverconfig uses false for bots).
- Stock dedicated default on this install: `EACEnabled=true` (Measured). Turn off only when your mod set requires it.
- Some server-side admin tools claim EAC-safe operation; treat as exception and verify their docs.
- Loadgen: EAC/encryption path is **not** implemented for simulated clients (loadgen codec comments); test servers must disable EAC for bots.

---

## 8. Harmony best practices

Harmony ships as **HarmonyX** via stock `Mods/0_TFP_Harmony`. Since A20 you do not need SDX/DMT for normal patching (Community glossary). Measured: TFP loads Cecil + MonoMod stack from that folder only.

### Which Harmony tool when

| Tool | Use when | Avoid when |
|---|---|---|
| **Prefix** | Guard, skip original (`return false`), rewrite args, timing start | You only need after-effects |
| **Postfix** | Observe/adjust result, timing end, logging | You must prevent original side effects |
| **Transpiler** | No other option; surgical IL edit of large method | First choice; untested IL; every update |
| **Finalizer** | Must run cleanup after exceptions | Normal control flow |
| **Manual `Patch(MethodInfo)`** | Optional/reflection targets, missing methods OK | Everything is a stable public API |
| **`PatchAll` on a type** | Cohesive patch class with known targets | One failure should not abort others without try/catch |

Workspace patterns:

- EfficientServer: `new Harmony("com.7dtd.efficientserver")` + per-group `PatchAllSafe`; compile-time `[HarmonyPatch(typeof(World), nameof(World.EntityActivityUpdate))]` etc.
- APM bridge: name-resolved methods + Prefix/Postfix timing; missing hooks → `unavailable`.
- RealEarth: runtime discovery where TFP renames are expected.

### Hygiene

| Practice | Why |
|---|---|
| Unique Harmony id (`com.author.mod`) | Avoid clobbering other mods |
| Prefer Prefix/Postfix over Transpiler | Easier to debug and update |
| Catch / isolate per-patch failures | One bad target should not kill the mod |
| Patch **stable methods** (public tick/API) | Private renames break every patch |
| Document targets + game version | Next update: re-check with ILSpy |
| Avoid double-patching incompatible prefixes | Load-order wars |
| Budget hot paths | Entity ticks, pathfinding, terrain inject scale badly |

### What not to do

- Transpile giant methods without tests.
- Patch ultra-hot paths every frame without APM budgets.
- Replace whole systems when XML or a postfix would do.
- Auto-generate Harmony patches from profiler heuristics into production (APM deliberately removed this).
- Reimplement the dedicated server to “fix lag” (ARCHITECTURE: multi-year full sim rewrite is the wrong first move).

Docs: [Harmony](https://harmony.pardeike.net/) · community [Harmony Patch Targets](https://7d2dmodding.wiki.gg/wiki/Harmony_Patch_Targets)

---

## 9. Engine expand / binary patch (exceptional)

**Default answer: do not patch `Assembly-CSharp` on disk.** Prefer Harmony.

**Exception in this workspace:** RealEarth **YDim expand** (`EngineHeightPatcher`) raises vertical column limits so true tall terrain is possible. Stock markers include `Height255` / chunk Y dims (Measured). Compression alone cannot give 1 m = 1 block Everest-scale mountains (HEIGHT_LIMITS.md).

| Mode | When | Behavior |
|---|---|---|
| Stock-safe | Expand not applied | Compress real meters into ~0-250; mod still loads |
| Expanded | `make engine-expand` / Tools script | YDim raised (product docs: 16384 path); full height |

Rules:

1. Document that **Steam Verify undoes** the patch; re-apply after updates.
2. Never redistribute stock or patched `Assembly-CSharp.dll`.
3. Ship the **patcher tool**, not a game binary.
4. Keep expand logic in **RealEarth**, not in EfficientServer or APM.
5. Treat expand as a **product prerequisite**, not a casual optimization.
6. Close the game before patching (MODLET.md).

See `7dtd-realearth/docs/MODLET.md` and `HEIGHT_LIMITS.md`.

---

## 10. Dedicated server specifics

| Topic | Practice | Grade |
|---|---|---|
| Install path | Same `Mods/` next to dedicated binary | Measured |
| Managed | `7DaysToDieServer_Data/Managed/` | Measured |
| Client vs dedicated DLL | Often the **same** DLL works both; rebuild against dedicated Managed if APIs diverge | Workspace practice |
| Headless flags | `-quit -batchmode -nographics -dedicated -configfile=…` | ARCHITECTURE / stock scripts |
| Simulation | Lag is almost always **sim budget** (AI, chunks, mesh), not missing protocol | ARCHITECTURE |
| Network | LiteNetLib primary; optional SteamNetworking (can disable via `ServerDisabledNetworkProtocols`) | ARCHITECTURE + loadgen config |
| XML | Still pushes to clients | Community 3.0 |
| Harmony that changes sim | Must match client expectations or you get desync/kicks | Engineering truth |
| Telnet | `TelnetEnabled` / `TelnetPort` (stock **8081**) / password | Measured stock config |
| Web dashboard | `WebDashboardEnabled` / port **8080** | Measured |
| Crossplay | `ServerAllowCrossplay`; empty/mod policy per community; version match | Measured + Community |
| Userdata | `UserDataFolder` override; else platform default | Measured comment |

Hot path research (for optimizers): `GameManager.gmUpdate` → world tick → entity AI → dynamic mesh. See `7dtd-server-optimizer/docs/ARCHITECTURE.md`.

Known lag drivers (ordered, ARCHITECTURE): entity AI + pathfinding → active chunk volume / view distance → spawn walks → dynamic mesh / deco → disk saves → heavy terrain mods → single-thread main loop.

Both dynamic-mesh entries above are V3.3.0 history: V3.4.0 removed every server call site for the subsystem, so a dedicated server no longer runs it (see [`changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §6.3).

### Tunables that are *not* mods (use first)

Before writing Harmony, exhaust stock knobs that still exist on dedicated:

- `MaxSpawnedZombies` / `MaxSpawnedAnimals` (stock comments warn of huge perf impact)
- `ServerMaxAllowedViewDistance`
- `DynamicMeshEnabled`, `DynamicMeshLandClaimOnly`, `DynamicMeshLandClaimBuffer`, `DynamicMeshMaxItemCache` (V3.4.0 leaves the subsystem with no server call site: three of the four name prefs 205, 206 and 209, which the build no longer loads, and the fourth gates a manager nothing server-side enters, so they no longer tune a headless server; [`changelog-3.4.0.md`](7dtd-engine-research/docs/releases/changelog-3.4.0.md) §6.3)
- `MaxQueuedMeshLayers`
- `SandboxCode` (spawn density, blood moon, etc. without XML)

EfficientServer tightens **beyond** stock AI LOD / mesh budgets; it does not replace these knobs.

After config + sim-side work, if APM still shows a hot main thread and sched noise, use **host topology** (CCD pin, NUMA bind, isolation, IRQ steering). That is ops, not a game mod: [`7dtd-server-optimizer/docs/HOST_TUNING.md`](7dtd-server-optimizer/docs/HOST_TUNING.md).

---

## 11. Worlds, prefabs, and RealEarth content boundaries

| Content | Where it lives | How you change it |
|---|---|---|
| Stock pregens / Navezgane | `<install>/Data/Worlds/` | Usually leave alone; point `GameWorld` at name |
| RWG / custom generated | `UserData…/GeneratedWorlds/` | RWG settings, heightmap importers, bake-world export |
| Prefab library | `<install>/Data/Prefabs/` | Prefab editor / POI packs (asset + XML), not EfficientServer |
| Save games | `UserData…/Saves/` | Backup before invasive mods |
| RealEarth offline packs | repo `data/`, `worlds/`, `.rte` tiles | Python pipeline only |
| RealEarth runtime | `Mods/RealEarth` + tile path config | C# streamer / inject |

### Baked vs Streamed (RealEarth, Workspace)

| Mode | Method | MP story |
|---|---|---|
| **Baked** | Offline `bake-world` → finite map in GeneratedWorlds / importer | Best MP story: one shared vanilla-sized world |
| **Streamed** | Absolute Earth + tile bubbles + host window | Shared origin rules matter; see MULTIPLAYER_STREAMING.md |

**Do not** invent a second combat/coordinate model. Vanilla already has shared coords, chunks, and hits (MULTIPLAYER_STREAMING.md). RealEarth only answers: when a chunk is needed at (x,z), what terrain data fills it.

| Concern | Where / how |
|---|---|
| Shared absolute Earth coords | RealEarth session; not loadgen |
| Sliding local window vs shared fixed origin | Config (`SoloSlide` vs `SharedFixed`); document for MP |
| Tile bubble / CDN | RealEarth streamer; measure with APM under loadgen |
| Fake client join soak | loadgen only |
| Height inject cost | RealEarth Harmony; validate with APM, do not “fix” by deleting instrumentation |

World sizes: stock RWG comment supports 6k-10k class sizes; pure PC can go larger but memory and mesh cost dominate. Do not bake a planet-sized heightmap.

---

## 12. Debugging and validation

### Logs (Measured paths)

- Look for `[MODS]` load lines, `Loaded Mod:`, `Found ModAPI`, and your prefix.
- Failed Harmony patches often show during init.
- After updates: confirm patch targets still exist in `Assembly-CSharp`.
- Proton client logs: `…/7DaysToDie/logs/output_log_client__*.txt`.
- Dedicated: use `-logfile` or the userdata logs location for that install/`UserDataFolder`.

### Local RE / tooling

| Tool | Use | Where in this workspace |
|---|---|---|
| ILSpy / ilspycmd / dnSpyEx / monodis | Browse / decompile Managed | Host tools |
| Mono.Cecil dump helpers | Scripted type/method dumps | `7dtd-server-optimizer/tools/` (Dump*.cs) |
| Harmony file logs | When patches misbehave | Game / Harmony config |
| Telnet | Live commands without restart | Dedicated `TelnetPort` |
| `7dtd-server-apm` | Host + managed evidence | Sibling project |
| `7dtd-loadgen` | Repeatable MP load | Sibling project |
| eBPF / perf | Scheduler, IO, syscalls | `7dtd-server-apm` collectors (not optimizer) |
| AssetStudio / UABE | Unity assets (version-sensitive) | External |
| Wireshark | LiteNetLib traffic (protocol work) | External; loadgen territory |

### Live inspection (your own client and dedicated only)

Static reading (ILSpy, Cecil dumps) says what the code can do; these show what a running process does. Use them only on a stock client or dedicated you run yourself, EAC off (any C# mod already forces `-noeac`), never against a public server. None is wired into a workspace harness yet; facts below are from each tool's upstream page (checked 2026-10-07), not from a run here.

| Tool | Use | Caveat |
|---|---|---|
| [UnityExplorer](https://github.com/yukieiji/UnityExplorer) (maintained fork; [sinai-dev's original](https://github.com/sinai-dev/UnityExplorer) is archived) | In-game scene hierarchy, component inspector, C# console | Ships for BepInEx and MelonLoader, which 7DTD does not use. The **Standalone (Mono)** build loads from any host if UniverseLib, HarmonyX and MonoMod are loaded first, then `ExplorerStandalone.CreateInstance()`; a 7DTD `IModApi` mod would be that host. HarmonyX beside stock `0_TFP_Harmony` is untested |
| [Frida](https://frida.re/) | Attach to the client or dedicated, hook native functions, log arguments | Native-level; managed methods are reached through the Mono runtime's exported API, not by C# name |
| [RenderDoc](https://github.com/baldurk/renderdoc) | Client frame captures: draws, render targets, constant buffers, depth | Under Proton the client's D3D calls reach Vulkan through the translation layer, so captures show Vulkan calls; enable RenderDoc's Vulkan layer with `ENABLE_VULKAN_RENDERDOC_CAPTURE=1` in the launch options. Client only: the dedicated renders nothing |
| [dnSpyEx](https://github.com/dnSpyEx/dnSpy) | Breakpoints and stepping in `Assembly-CSharp` | Unity debugging needs a debug-enabled `mono-2.0-bdwgc.dll` from [dnSpy-Unity-mono](https://github.com/dnSpyEx/dnSpy-Unity-mono), whose solutions stop at Unity 2020.x; the 2022.3 client needs a new port first (its README's "Supporting a new Unity version" steps). Windows build, so Proton client only, not the Linux dedicated |

### Trace-replay oracle (stock server vs a port)

Reading IL finds what a port should do; replaying real traffic finds where it does not. Record a session against the **stock** dedicated (every packet in order, plus per-tick state snapshots: entity positions, health, inventories, world time) and replay the client side against the port (zdtd), comparing replies and state tick by tick. The first divergent tick and field is the bug report. Rules: one recording pins the game build, world, seed and serverconfig, like any baseline; prove the comparator can fail (perturb one field, expect a mismatch) before trusting a pass; off-by-one tick is the usual false mismatch, so measure which tick an input lands on before reading a diff. Method from universal-modder's [oracles note](https://github.com/rehan-remade/universal-modder/blob/main/knowledge/techniques/oracles-how-agents-know-a-mod-works.md) (MIT). Recording stock behaviour is research ([`7dtd-engine-research`](7dtd-engine-research/AGENTS.md)); replay checks live with the port. This is also what closes an open item in [`zdtd-server/docs/GAP_ANALYSIS.md`](zdtd-server/docs/GAP_ANALYSIS.md) (section "V3.2.0"): replacing the bundled 3.1.0 AssignIds dump still needs a live 3.3.0 client capture to prove byte-exactness.

### Test discipline

1. Fresh throwaway world for spawn/loot/progression changes.
2. Backup saves before invasive mods or engine expand:
   - Windows: `%AppData%/Roaming/7DaysToDie/`
   - Proton (this machine): `compatdata/251570/.../AppData/Roaming/7DaysToDie/`
   - Native Linux: `~/.local/share/7DaysToDie/` when used
3. Bisect: empty `Mods` → Harmony only → your mod → others.
4. After Steam update: verify files, rebuild C#, retest XPath, re-expand if used.
5. Performance claims: **same** loadgen manifest, duration, and APM preset for baseline vs candidate.
6. Optimizations that change AI/mesh: soak combat, sleepers, quests, multi-player separation (`7dtd-server-optimizer/docs/FEATURES.md`).

### Validation matrix (Workspace)

| Change type | Minimum proof |
|---|---|
| XPath balance tweak | Fresh world + log clean of XPath errors + in-game check |
| ModAPI command | Dedicated or client log init OK + command works via telnet/console |
| Harmony optional skip | Log shows patch applied or soft-failed; gameplay path still correct |
| EfficientServer feature group | APM baseline → change one group → APM compare + budget + gameplay soak |
| RealEarth height/stream | Correct heightMode log; MP origin rules; no desync in co-op smoke |
| Engine expand | Log/assert expanded YDim; Verify restores stock; re-expand documented |

---

## 13. Tooling map

### Authoring

| Tool | Role |
|---|---|
| VS Code / Rider / VS 2022 | XML + C# |
| .NET SDK targeting **net48** | In-game mod DLLs |
| .NET 8+ SDK | Loadgen and other out-of-process tools |
| Unity (**game-matched**, here 2022.3.62f2) | Asset bundles only |
| Notepad++ / any good XML editor | Lightweight XPath (avoid plain Notepad) |
| `uv` + Python 3.11+ | RealEarth offline pipeline, APM host |
| `shamway` (`7dtd-asset-pipeline`) | Build, gate and stage a mod AssetBundle; synthesize texture, audio and text bundles with no editor |

### Reverse engineering

| Tool | Role |
|---|---|
| ILSpy / AvaloniaILSpy / dnSpyEx / ilspycmd | Decompile Managed |
| Mono.Cecil | Automated dumps, RealEarth height patcher, optimizer Dump* tools |
| AssetStudio / UABE | Unity assets (pin versions carefully) |
| Wireshark | LiteNetLib / join protocol (advanced; prefer loadgen for load) |

### Distribution / discovery

| Site | Role |
|---|---|
| [7DaysToDieMods.com](https://7daystodiemods.com/) | Primary 7D2D mod hub; install guides; keep-Harmony warnings |
| [Nexus Mods](https://www.nexusmods.com/7daystodie) | Alternate hosting, tools |
| [TFP forums](https://community.thefunpimps.com/) | Official + sphereii XPath |
| [7d2dmodding.wiki.gg](https://7d2dmodding.wiki.gg/) | Community technical wiki (3.0) |
| [7daystodie.wiki.gg Modding](https://7daystodie.wiki.gg/wiki/Modding) | Official wiki hub |

### Server ops (often not mods)

| Tooling | Role |
|---|---|
| Telnet / WebDashboard (core V3) | Automation and admin without invasive patches |
| Allocs / Server Tools family | Map, claims, web UI (check EAC claims **per version**) |
| TianYi / ServerKit-style kits | Full control panels (version-pin carefully) |
| systemd / Docker | Process supervision (your ops, not TFP); `CPUAffinity=` for CCD pin |
| CCD / NUMA / IRQ / governor | Host topology; see [`7dtd-server-optimizer/docs/HOST_TUNING.md`](7dtd-server-optimizer/docs/HOST_TUNING.md) |
| `7dtd-server-apm` + `7dtd-loadgen` | Evidence-backed capacity work in this workspace |

### Templates and learning

- https://github.com/7D2D/Templates-and-Utilities
- https://github.com/7D2D/Unity-Scripts
- Harmony intro: https://harmony.pardeike.net/articles/intro.html
- XPath intro: https://darkaoraidenx.github.io/7DTD/introduction.html
- Discords: Guppycur modding, 7d2d wiki, 7DaysToDieMods.com, TFP official (see `7dtd-realearth/docs/MODDING_REFERENCES.md`)

---

## 14. Packaging checklist (release)

```
Mods/YourMod/
  ModInfo.xml
  YourMod.dll                 # if C#
  Config/**                   # XPath + json only
  Localization.csv            # if needed
  UIAtlases/...               # if icons
  WebMod/...                  # if dashboard plugin
  README.txt                  # game version, EAC, Harmony note, client vs server
```

Zip so extracting into `Mods/` yields `Mods/YourMod/ModInfo.xml` immediately.

README must state:

1. Supported **game version** (e.g. 3.0.1).
2. Requires stock **`0_TFP_Harmony`** (do not delete).
3. **EAC** off if DLL.
4. Client vs server install requirements.
5. How to read logs if it fails.
6. If engine expand: stop game, apply tool, re-apply after Verify.

Distribution hubs: [7DaysToDieMods.com](https://7daystodiemods.com/), [Nexus](https://www.nexusmods.com/7daystodie), TFP resources.

---

## 15. Anti-patterns

| Anti-pattern | Prefer |
|---|---|
| Delete `0_TFP_Harmony` | Keep stock Harmony |
| Nested zip folders | Flat `Mods/Name/ModInfo.xml` |
| Editing `Data/Config` in place | XPath modlet |
| One mega-DLL that optimizes + profiles + generates load | Split projects (this workspace) |
| No game version on release page | Pin version; retest every patch |
| Harmony on every entity tick without budgets | Profile first (APM) |
| Crossplay server + DLL mods | Choose mods **or** consoles |
| Shipping `Assembly-CSharp.dll` | Runtime Harmony, or document expand tool |
| Accepting CPU drop without sim fidelity checks | APM + gameplay soak |
| Auto-codegen Harmony from samples as production code | Human-reviewed patches only |
| Pre-3.0 XUi paths / `{binding}` only | `XUi_InGame` + `{% %}` |
| `Localization.txt` | `Localization.csv` |
| Extra WebDashboard assembly refs | Core `Assembly-CSharp` only |
| Removed V2 `serverconfig` difficulty properties | `SandboxCode` |
| Second combat/coordinate system for streaming maps | Shared origin + vanilla netcode |
| Loadgen against EAC-on servers | EAC off for bot protocol |
| Putting Python bake logic inside the game DLL | Offline `tools/` pipeline |

---

## 16. Quick decision trees

### Feature layer

```
Need balance / recipes / loot / spawn rates?
  → XML modlet (layer 1)

Need new mesh / sound / icon?
  → Assets + XML (layer 2); clients install

Need new command or small system?
  → ModAPI DLL (layer 3)

Need to intercept existing compiled logic?
  → Harmony Prefix/Postfix first (layer 4)

Need host automation without blocking crossplay?
  → Telnet / WebAPI (layer 0)

Need vertical world beyond stock ~255 markers?
  → RealEarth expand path (layer 5), not a random Harmony one-liner

Need dashboard UI plugin?
  → WebMod/ under a server mod + WebDashboardEnabled
```

### Performance work (this monorepo)

```
Can stock serverconfig knobs fix it (zombie caps, view distance, dynamic mesh)?
  → Change config first; re-measure

Need a controlled multiplayer workload?
  → 7dtd-loadgen (EAC off)

Need evidence of where time goes?
  → 7dtd-server-apm host (± bridge)

Need a reviewed sim change with budgets?
  → 7dtd-server-optimizer, one feature group at a time

Main thread hot, multi-CCD/NUMA host, knobs already sane?
  → Host pin / isolation (HOST_TUNING.md); do not put affinity in the mod DLL

Need real-world terrain product work?
  → 7dtd-realearth (offline bake vs runtime stream)
```

### Harmony patch style

```
Only need to observe or tweak return?
  → Postfix

Need to skip or gate original?
  → Prefix (return false carefully)

Method missing on some builds / optional feature?
  → Manual Patch(MethodInfo) + soft fail

Must edit IL mid-method?
  → Transpiler last; pin game version; add tests
```

---

## 17. External references (primary)

### Official

| Resource | URL |
|---|---|
| V3.0 release notes (modding section) | https://7daystodie.com/v3-0-dead-hot-summer-release-notes/ |
| V3.5.0 (b16) | Pin studied 2026-12-21; exact-diff: `7dtd-engine-research/docs/releases/changelog-3.5.0.md` |
| V3.4.0 (b10) | Previous pin (2026-11-05); exact-diff: `7dtd-engine-research/docs/releases/changelog-3.4.0.md` |
| V3.3.0 (b18) | Previous pin (2026-10-24); exact-diff: `7dtd-engine-research/docs/releases/changelog-3.3.0.md` |
| V3.1.0 Henpocalypse | https://7daystodie.com/v3-1-0-henpocalypse-release-notes/ |
| V3.0.1 Stable | https://7daystodie.com/v3-0-1-stable-release/ |
| Mod Interface | https://7daystodie.wiki.gg/wiki/Mod_Interface |
| XUi (V3 bindings) | https://7daystodie.wiki.gg/wiki/XUi |
| Modding Resources | https://7daystodie.wiki.gg/wiki/Modding_Resources |
| TFP forums / news | https://community.thefunpimps.com/ |
| Official Discord | https://discord.gg/taYNEUS |

### Community (technical)

| Resource | URL |
|---|---|
| 7D2D Modding Wiki (3.0) | https://7d2dmodding.wiki.gg/ |
| Getting Started | https://7d2dmodding.wiki.gg/wiki/Getting_Started |
| XPath | https://7d2dmodding.wiki.gg/wiki/XPath |
| Harmony targets | https://7d2dmodding.wiki.gg/wiki/Harmony_Patch_Targets |
| Sandbox Code Generator | https://7d2dmodding.wiki.gg/wiki/Sandbox_Code_Generator |
| 7DaysToDieMods.com | https://7daystodiemods.com/ |
| Install guide | https://7daystodiemods.com/posts/how-to-install-7-days-to-die-mods |
| Nexus | https://www.nexusmods.com/7daystodie |
| Harmony docs | https://harmony.pardeike.net/articles/intro.html |
| Templates | https://github.com/7D2D/Templates-and-Utilities |
| XPath intro | https://darkaoraidenx.github.io/7DTD/introduction.html |

### Discords

Guppycur modding, 7d2d wiki modding, 7DaysToDieMods.com, TFP official: see `7dtd-realearth/docs/MODDING_REFERENCES.md`.

---

## 18. Legal / distribution

- Own a legitimate game copy.
- Do not redistribute decompiled game IL or `Assembly-CSharp.dll`.
- Ship only your mod binaries, configs, tools you wrote, and original notes.
- Respect EAC and platform policies; document EAC requirements honestly.
- Attribute third-party data (elevation, landcover, OSM) in RealEarth packaging.

---

## Changelog

- **2026-07-16 (sim):** SIM_PARALLELISM description covers extract-off-main, threading policy, hot paths.
- **2026-07-16 (oss):** Linked research notes for OSS tools survey, ServerTools, and NAIWAZI.
- **2026-07-16 (host):** Linked [`7dtd-server-optimizer/docs/HOST_TUNING.md`](7dtd-server-optimizer/docs/HOST_TUNING.md) (CCD/NUMA/affinity measure-first ops).
- **2026-07-16 (merge):** Folded remaining unique content from `7dtd-server-optimizer/docs/MODDING_BEST_PRACTICES.md` (tooling map, server-ops tools, RE tool names, Windows save path, client/dedicated DLL note). Optimizer file replaced by project-specific `DEVELOPMENT.md`.
- **2026-07-16 (review):** Grounded version/Unity/Harmony/paths/logs in local installs and client log; added method chooser, evidence grades, offline vs in-game TFMs, stock serverconfig property lists (kept vs Sandbox-migrated), WebMod/WebDashboard, world/prefab boundaries, Harmony tool matrix, stock-knob-before-Harmony, validation matrix, XPath `<configs>`/`set` vs `setattribute`, loadgen EAC limit.
- **2026-07-16:** Initial workspace consolidation from optimizer draft, RealEarth packaging/height/modlet notes, APM/loadgen/optimizer boundaries, V3.0 / V3.0.1 notes, 7d2dmodding Getting Started + XPath (3.0), official XUi / Mod Interface, 7DaysToDieMods install conventions.

- **2026-08-28:** Retarget workspace modding guide to the V3.2.0 line; wire + held-entity notes carried from V3.1.0, exact-diff changelog in `7dtd-engine-research`.
- **2026-08-02:** Retarget workspace modding guide to V3.1.0 (b14) Henpocalypse; TE wire + held-entity notes.
- **2026-10-24:** Retarget workspace modding guide from V3.2.0 (b10) to V3.3.0 (b18); added the inventory/equipment rework deltas and regenerated the vendored copies.
- **2026-11-05:** Retarget workspace modding guide from V3.3.0 (b18) to V3.4.0 (b10); added the drone-recovery package pair with the +2 id shift, the dynamic-mesh server call-site removal, and the flat carry capacity, from `7dtd-engine-research/docs/releases/changelog-3.4.0.md`.
- **2026-12-21:** Retarget workspace modding guide from V3.4.0 (b10) to V3.5.0 (b16); added the `NetPackageAddRemoveBuff` string field, the unchanged save format, the chunk diagnostics, `ftw` to `lcg`, the `SdtdErrorCodes` log migration and the five `Data/Config` changes, from `7dtd-engine-research/docs/releases/changelog-3.5.0.md`.
