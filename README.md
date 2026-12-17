# A Bug's Life - PS1 static recompilation (v0.1.0-alpha)

Native Windows static recompilation of *A Bug's Life* for the original PlayStation (`SLUS-01538`, USA Rerelease), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game's MIPS R3000A code is translated to C, compiled natively, and run against psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

No game files, BIOS images, generated code or compiled binaries are included in this repository or its releases.

![A Bug's Life static recompilation: title screen and Training Level gameplay](docs/media/preview.png)

## Status at a Glance

**Works now (verified in this alpha):**

- Cold boot through the recompiled SCPH-5501 BIOS to the title screen ("a bug's life - Press START button").
- Intro FMVs (`DLOGO.STR`, `TT.STR`, `INTRO.STR`) with MDEC video and XA audio, plus the attract-mode demo loop when idle at the title.
- Title -> "Flik's Journey" level select -> Training Level loading and gameplay, with D-pad movement, running animation and camera follow.
- Level 1 gameplay and Memory Card save/load, verified by a full manual play-test of the release build. Training Level, Level 1, FMVs, audio, keyboard/gamepad controls and Memory Card save/load all work, and the game plays cleanly.
- Non-silent stereo audio output (SPU/XA).
- 21 code overlays statically compiled into 4,317 audited variants; ~99.98% native instruction execution on the verified route.

**Not yet tested / known limits:**

- Levels beyond Level 1 (the remaining later levels), the ending and two-player mode are still untested.
- An OpenBIOS-only build stalls after the Disney Interactive FMV (see Technical Notes); the SCPH-5501 BIOS is required for the hang-free path.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter at lower speed.
- Pinned to the USA Rerelease disc revision listed below; other revisions are rejected.

## What You Need

- Your own legal **A Bug's Life (USA Rerelease, `SLUS-01538`)** disc dump as `.cue` + `.bin` (extract a `.chd` with `chdman extractcd -i <disc.chd> -o ABugsLife.cue -ob ABugsLife.bin`).
- Your own **SCPH-5501 (USA v3.0)** retail BIOS image (`scph5501.bin`, 512 KiB).
- **Windows x64 build tools:** Git (with submodule support), Python 3.11+, and psxrecomp's bundled Clang/CMake/Ninja archive `cmake-clang-v1-windows-x64.zip` from the `RetroPortingToolKit/RetroPorting-Toolchains` GitHub releases page.

<details>
<summary>Expected Disc & BIOS Checksums</summary>

| Check | Expected value |
|---|---|
| Serial / volume ID | `SLUS-01538` / `ABUGSLIFE` |
| Track 01 size | 720,789,216 bytes (306,458 x 2352, single Mode 2 track) |
| Track 01 MD5 | `b0cf20c523a858dd2d8d5bb2a1404731` |
| Track 01 SHA-1 | `0f07547e995851f84b1708bee7c85ce182565cc4` |
| Track 01 CRC32 | `ed6e4cb9` |
| TOC fingerprint | `51c3531c15de5e5f10354fe7034024ad5b936bca9363fb9e80ecb1e398344d52` |
| Boot EXE `SLUS_015.38` SHA-256 | `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` |
| SCPH-5501 BIOS SHA-256 | `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |
| SCPH-5501 BIOS CRC32 | `8D8CB7E4` |

</details>

## Quick Start (Build & Run)

Run from PowerShell. The five steps clone the repo with its submodules, point at the toolchain, add your BIOS copy, build the release executable, and stage a double-clickable folder.

```powershell
# 1. Clone with the two upstream submodules
git clone --recurse-submodules https://github.com/neck0l/bugslife-recomp.git bugslife_recomp
cd bugslife_recomp

# 2. Point at the extracted toolchain (folder containing bin\cmake.exe)
$env:PSXRECOMP_TOOLCHAIN_DIR = "C:\path\to\cmake-clang-v1"
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# 3. Put your BIOS copy in the ignored bios\ folder (or pass its path in steps 4-5)
New-Item -ItemType Directory -Force bios | Out-Null
Copy-Item C:\path\to\scph5501.bin bios\scph5501.bin

# 4. Generate C, compile overlays and build the release executable
python psxrecomp\tools\title.py build --project-root . --mode release `
  --disc C:\path\to\ABugsLife.cue --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/scph5501.bin

# 5. Stage the runnable folder (defaults to dist\)
powershell -ExecutionPolicy Bypass -File tools\stage_dist.ps1 `
  -DiscCue C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin
```

The build writes `build\release\BugsLifeRecomp.exe`; the staging step copies it to `dist\` together with the required MinGW DLLs, BIOS copies, `game.toml`, `settings.toml`, `bios.cfg`, `disc.cfg` and key maps. Run `dist\BugsLifeRecomp.exe` to boot straight into the game, or `dist\BugsLifeRecomp.exe --launcher` to open the settings/launcher UI.

No Git? Download `bugslife-recomp-v0.1.0-alpha-src.zip` from the [v0.1.0-alpha release](https://github.com/neck0l/bugslife-recomp/releases/tag/v0.1.0-alpha) and unzip it instead of cloning.

## Controls

| Action | Keyboard | Gamepad (SDL/Xbox layout) |
|---|---|---|
| Move | Arrow keys | Left stick / D-pad |
| Cross / confirm | `X` | A |
| Circle / back | `S` | B |
| Square / Triangle | `Z` / `A` | X / Y |
| Start / Select | `Return` / `Right Shift` | Start / Back |
| L1 / R1, L2 / R2 | `Q` / `W`, `E` / `R` | LB / RB, LT / RT |

The default maps live in `config/keybinds.ini` and `config/input.ini` and are copied into `dist\` when staging.

## Technical Notes

<details>
<summary>Technical Details (MIPS, Overlays, OpenBIOS Stall, Repo Layout)</summary>

### Target and main executable

- **Target:** *A Bug's Life*, `SLUS-01538` (USA Rerelease), volume ID `ABUGSLIFE`.
- **Main executable:** `SLUS_015.38`, PS-X EXE, 471,040 bytes, load address `0x80010000`, entry `0x8005F690`, text size `0x72800` (`0x80010000..0x80082800`), stack `0x801FFFF0`. Startup clears BSS `0x80082200..0x800B39A0` and calls `main` at `0x8004FA40`.
- **Recompiled main EXE:** 2,170 functions, 136 C shards, 1,423-entry dispatch table.
- **Instruction profile:** 111,365 decoded instructions (95% of text words); 3,424 `jal` (1,618 unique targets), 139 `jalr`, 867 `jr` (45 `jr $t2`, 39 `jr $v0` for switch dispatch), 728 unaligned loads/stores, 1,522 `mult`/`multu`, 188 `div`/`divu`; 253 GTE arithmetic commands plus 507 `mfc2`, 508 `mtc2`, 79 `cfc2`, 240 `ctc2`.
- **SDK markers:** PSY-Q libraries (`libgs` `sys.c` rev 1.129, 1996-12-25; CD/SPU/MDEC helpers), PsyMake 1.11 / SN Systems and Rob Northen PROPACK references in leftover build logs (`LEVEL00/ERRORS.ERR`).

### Code overlays and static sharding

- **19 level overlays** (`LEVEL01..10/LEVEL.BIN`, `LEVEL1.BIN`; module ids 5..23) load to **`0x800B39A0`** from `0x8003D620`, which dispatches through the 20-entry jump table at `0x8001AFF8` to fixed entries at file offsets `+0x04`, `+0x18`, `+0x28` or `+0x3C`. `LEVEL00/LEVEL.BIN` is a 4-byte stub. Prologue-verified exports called directly by the main EXE (`0x800B3ADC..0x800B42AC`) are added per overlay.
- **Slot 2 (`0x800B5788`):** `BITS/MEMORY.BIN` (36,448 bytes, entry `0x800B5BA8`, also called at `0x800B96E4` and `0x800BD518`) and `FMV/FMV.BIN` (509,800 bytes, entries `0x800B6250`, `0x800B9A14`, `0x800B9A28`), which overwrites the MEMORY.BIN slot during FMV playback.
- **AOT profile:** `aot/overlays.json` declares **21 fixed-address images** (21 recipes, `strict_bounds`) with loader `checks.words` on the main EXE instructions, the jump table and every overlay entry. Generic extraction page-rounds the slot-2 base to `0x800B5000`, so MEMORY.BIN and FMV.BIN are excluded from generic discovery and pinned to the loader-established `0x800B5788`.
- **Result:** **4,317 audited static variants in 22 C files** (18.34 MB), linked into the exe via `[build] static_overlays = true`. Runtime dispatch picks a variant by byte guard; uncovered code uses the dirty-RAM interpreter.

### Runtime, media and measured coverage

- **BIOS backends:** OpenBIOS (MIT, bundled) and SCPH-5501 (retail profile `bios/SCPH5501.toml`, compiled at build time from the user's image).
- **Native coverage:** release capture of the verified route: 5,173,593,999 native (99.977%) and 1,165,120 interpreted (0.023%) instructions; ~13.7 microseconds mean per VBlank (debug build: 60.2).
- **Renderer:** OpenGL, 2x internal resolution, 1x supersample (staged `settings.toml`); 960x720 presented frames.
- **Media:** 39 Sony STR/MDEC movies (352,423,936 bytes) with XA audio, 5 `BUGXASTR/AUDIO*.XA` streams (207,783,936 bytes), 22 VAB banks (`.VH`/`.VB`), actor `.ALL`/`.ANM` data, `GFX/*.RAW`, `LEVELxx/LEVEL*.DAT/.RAW`, `PAD/PATH*.BIN`, `FMV/FMV.BIN`.
- **Build/tooling:** clang 22.1.8, CMake 3.31.12, Ninja 1.13.2; `psxrecomp` pinned at `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`, `recomp-ui` at `6b3e908b713008bcc28b50940aa6af585eab6fdf`.

### OpenBIOS `free()` stall

With OpenBIOS the game stalls at frame ~1857, right after `DLOGO.STR` finishes. Debug-server sampling placed the main thread at `0x00002254`/`0x000022D0` in OpenBIOS's low-memory kernel while pad/sound callbacks kept running. Call history put the caller in the FMV overlay at `0x800B74C0` (`jal 0x8005F7CC`, the PSY-Q wrapper for BIOS `A0(0x34)` = `free()`). OpenBIOS's custom allocator (`multi_free` in PCSX-Redux `openbios/kernel/alloc.c`) follows a NULL free-list `next` pointer and loops forever in its heap scan. Retail PS1 `free()` only sets a flag bit in the block header, so linking and selecting the recompiled SCPH-5501 backend removes the stall with no game-code patches.

### Repository layout

```text
aot/overlays.json          AOT overlay profile (21 images, loader checks, entries)
config/                    default input.ini (gamepad) and keybinds.ini (keyboard)
docs/                      technical notes, verification report, media/preview.png
seeds/ghidra_funcs.txt     main-EXE JAL target seeds (addresses only)
tools/make_aot_profile.py  regenerates aot/overlays.json from an extracted disc tree
tools/stage_dist.ps1       stages build/release + DLLs + config into dist/
tools/runtime-README.txt   notes copied beside the staged executable
game.toml, title.toml      psxrecomp title configuration
CMakeLists.txt, VERSION    build entry and version (0.1.0-alpha)
psxrecomp/, recomp-ui/     upstream submodules (pinned)
```

Further reading: `docs/FEASIBILITY-AND-BLUEPRINT.md` and `docs/IMPLEMENTATION-REPORT.md`.

</details>

## Credits & License

- [RetroPortingToolKit/psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) - static recompiler, AOT overlay pipeline and PS1 runtime (submodule pinned at `62a57fd4c899`).
- [RetroPortingToolKit/recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) - launcher/UI (submodule, MIT license, Copyright (c) 2026 Matthew Stanley).
- OpenBIOS (PCSX-Redux project, MIT license) is bundled in the psxrecomp submodule and staged as `bios/openbios.bin` with `OpenBIOS.LICENSE`.
- This project's configs, scripts, docs and preview image are under the **PolyForm Noncommercial License 1.0.0**, matching psxrecomp; see [`LICENSE`](LICENSE). Commercial use is not permitted.
- *A Bug's Life* and related names and assets belong to their respective owners (Disney/Pixar, Sony Computer Entertainment, Traveller's Tales, Take-Two Interactive). This project is unofficial and not affiliated with or endorsed by them.
