# A Bug's Life - PS1 static recompilation (v0.1.0-alpha)

Static recompilation of *A Bug's Life* for the original PlayStation (`SLUS-01538`,
USA Rerelease), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

**Legal notice:** this repository contains no game assets, no disc images, no PlayStation
BIOS files, and no generated recompilation output. You must own and supply your own legal
disc dump and your own SCPH-5501 BIOS image. Generated C, compiled binaries, extracted
files and captures are produced locally and ignored by Git.

## Overview

The project uses `psxrecomp` to translate the game's MIPS R3000A code into C, compile it
into a native Windows executable, and run it against psxrecomp's PS1 hardware runtime
(OpenGL GPU renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

This is an early alpha. Boot, intro FMVs, audio, the title screen, level select and the
Training Level with working controls are verified; the rest of the game has not been
play-tested yet.

## Technical details

* **Target:** *A Bug's Life*, `SLUS-01538` (USA Rerelease).
* **Main executable:** `SLUS_015.38`, PS-X EXE, loads at `0x80010000`, entry `0x8005F690`,
  text size `0x72800`. Recompiled to C: 2,170 functions, 136 source shards, 1,423-entry
  dispatch table.
* **Overlays:** the game streams code into two reused RAM slots and executes it:
  * 19 level overlays (`LEVEL01..10/LEVEL.BIN`, `LEVEL1.BIN`) at `0x800B39A0`, entries at
    file offsets `+0x04`, `+0x18`, `+0x28` or `+0x3C` depending on the level;
  * `BITS/MEMORY.BIN` (memory manager, entry `0x800B5BA8`) and `FMV/FMV.BIN` (509 KB FMV
    engine) sharing `0x800B5788`.
  `aot/overlays.json` declares all 21 fixed-address images with loader-verified entry
  points. During a release build the psxrecomp AOT pipeline compiles them from the disc
  into **4,317 audited static variants** (22 C files), linked into the executable and
  selected at runtime by byte guards.
* **Native coverage:** on the verified boot -> title -> Training Level route, 99.97-99.98%
  of guest instructions ran as static native code (~13.7 microseconds per VBlank in the
  release build). Anything uncovered falls back to psxrecomp's dirty-RAM interpreter.
* **Audio/video:** 39 Sony STR/MDEC movies (352 MB) with XA audio, 5 `BUGXASTR/AUDIO*.XA`
  streams (208 MB), PS1 VAB banks (`.VH`/`.VB`), and PSY-Q GPU/SPU/CD libraries statically
  linked in the main EXE. The main EXE contains 253 GTE arithmetic commands.
* **BIOS requirement - why SCPH-5501 and not OpenBIOS:** with the bundled OpenBIOS,
  playback stalls right after the Disney Interactive FMV (`BUGSFMV3/DLOGO.STR`) at frame
  ~1857. The FMV overlay calls the BIOS `free()` service (`A0(0x34)`); OpenBIOS's custom
  allocator (`multi_free` in PCSX-Redux `openbios/kernel/alloc.c`) follows a NULL free-list
  link and loops forever in its heap scan. The retail SCPH-5501 kernel implements `free()`
  as a simple block-flag update and does not stall. No game code patches are applied.

## Repository layout

```text
aot/overlays.json          AOT overlay profile (21 images, loader checks, entries)
config/                    default input.ini (gamepad) and keybinds.ini (keyboard)
docs/                      technical notes and verification report
seeds/ghidra_funcs.txt     main-EXE JAL target seeds (addresses only)
tools/make_aot_profile.py  regenerates aot/overlays.json from an extracted disc tree
tools/stage_dist.ps1       stages build/release + DLLs + config into dist/
tools/runtime-README.txt   notes copied beside the staged executable
game.toml, title.toml      psxrecomp title configuration
CMakeLists.txt, VERSION    build entry and version (0.1.0-alpha)
psxrecomp/, recomp-ui/     upstream submodules (pinned)
```

## Requirements

You must supply these files yourself. Nothing here downloads or includes them.

### 1. Disc dump - *A Bug's Life* (USA Rerelease), `SLUS-01538`

Provide as `.cue` + `.bin` (extract a `.chd` with `chdman extractcd -i <disc.chd> -o ABugsLife.cue -ob ABugsLife.bin`).
The build checks these values:

| Check | Value |
|---|---|
| Serial | `SLUS-01538` |
| Volume ID | `ABUGSLIFE` |
| Track 01 size | 720,789,216 bytes (306,458 x 2352, single Mode 2 track) |
| Track 01 MD5 | `b0cf20c523a858dd2d8d5bb2a1404731` |
| Track 01 SHA-1 | `0f07547e995851f84b1708bee7c85ce182565cc4` |
| Track 01 CRC32 | `ed6e4cb9` |
| TOC fingerprint | `51c3531c15de5e5f10354fe7034024ad5b936bca9363fb9e80ecb1e398344d52` |
| Boot EXE `SLUS_015.38` SHA-256 | `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` |

### 2. Retail BIOS - SCPH-5501 (USA, v3.0)

| Check | Value |
|---|---|
| File | 512 KiB raw BIOS image (`SCPH-5501.BIN` / `scph5501.bin`) |
| SHA-256 | `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |
| CRC32 | `8D8CB7E4` |

### 3. Build tools (Windows x64)

* Git (with submodule support) and Python 3.11+
* CMake, Ninja and Clang: psxrecomp's bundled toolchain archive
  `cmake-clang-v1-windows-x64.zip` from the `RetroPortingToolKit/RetroPorting-Toolchains`
  GitHub releases page (extract to a folder that contains `bin\cmake.exe`)
* Disk space: a few GB for the toolchain, build tree and generated C

## How to build and run

Run from the repository root in PowerShell.

```powershell
# 1. Clone with the two upstream submodules
git clone --recurse-submodules <repo-url> bugslife_recomp
cd bugslife_recomp

# 2. Point at the local toolchain
$env:PSXRECOMP_TOOLCHAIN_DIR = "C:\path\to\cmake-clang-v1"
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# 3. Put your BIOS copy in the ignored bios\ folder (or pass its path directly)
New-Item -ItemType Directory -Force bios | Out-Null
Copy-Item C:\path\to\scph5501.bin bios\scph5501.bin

# 4. Generate, compile overlays and build the release executable
python psxrecomp\tools\title.py build --project-root . --mode release `
  --disc C:\path\to\ABugsLife.cue --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/scph5501.bin

# 5. Stage a double-clickable folder (defaults to dist\)
powershell -ExecutionPolicy Bypass -File tools\stage_dist.ps1 `
  -DiscCue C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin
```

Step 4 runs `psxrecomp_cli.py generate` (recompiles `SLUS_015.38`, recompiles the OpenBIOS
and SCPH-5501 backends, runs the AOT overlay pipeline on `aot/overlays.json`) and then
builds `build\release\BugsLifeRecomp.exe`. Step 5 copies the exe, the required MinGW
DLLs, the BIOS files, config files and key maps into `dist\`, generating `game.toml`,
`settings.toml`, `bios.cfg` and `disc.cfg` for that machine.

Run `dist\BugsLifeRecomp.exe` to start the game directly. Run
`dist\BugsLifeRecomp.exe --launcher` to open the settings/launcher UI. `settings.toml`
selects OpenGL, 2x internal resolution, 1x supersampling, and disables the launcher for
normal starts.

To regenerate `aot/overlays.json` from an extracted disc tree (only needed if you change
the profile code):

```powershell
python tools\make_aot_profile.py --extracted C:\path\to\extracted_disc --out aot\overlays.json
```

### Controls

Keyboard (`keybinds.ini`, player 1):

| Action | Key | Action | Key |
|---|---|---|---|
| D-pad / move | Arrow keys | Cross | `X` |
| Circle | `S` | Square | `Z` |
| Triangle | `A` | Start | `Return` |
| Select | `Right Shift` | L1 / R1 | `Q` / `W` |
| L2 / R2 | `E` / `R` | | |

Gamepad (`input.ini`): standard SDL/Xbox layout - left stick or D-pad moves, A = Cross,
B = Circle, X = Square, Y = Triangle, Start, Back = Select.

## Current status and known limitations (v0.1.0-alpha)

Verified on this build:

* Cold boot through the recompiled SCPH-5501 backend to the title screen
  ("a bug's life - Press START button").
* Intro FMVs (`DLOGO.STR`, `TT.STR`, `INTRO.STR`) with MDEC video and XA audio, plus the
  attract-mode demo loop when idle at the title screen.
* Non-silent stereo audio output (SPU/XA) in captured WAV files.
* START at the title -> "Flik's Journey" level select -> Cross on "training" -> Training
  Level loads -> Cross to start -> D-pad movement, running animation and camera follow
  in the Training Level.
* ~99.98% native instruction execution on that route with 4,317 static overlay variants.

Not yet tested / known limitations:

* Only the title screen, attract demo and Training Level were played. The other levels
  (all 19 level overlays are statically compiled), the ending and every FMV/STR sequence
  have not been exercised end to end.
* Memory-card save/load, two-player mode, and full options menus are untested.
* Static overlay coverage is not proven exhaustive; uncovered or self-modifying code
  still runs correctly on the interpreter fallback, at lower speed.
* An OpenBIOS-only build stalls after the Disney Interactive FMV because of the
  OpenBIOS `free()` loop described above; no OpenBIOS allocator fix is included. Keep the
  SCPH-5501 BIOS selected.
* The config is pinned to the USA Rerelease disc revision listed above; other revisions
  are rejected by digest.

## Credits and license

* [RetroPortingToolKit/psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) -
  static recompiler, AOT overlay pipeline and PS1 runtime. The `psxrecomp/` submodule is
  pinned at `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`.
* [RetroPortingToolKit/recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) -
  launcher/UI (`recomp-ui/` submodule, MIT license, Copyright (c) 2026 Matthew Stanley).
* OpenBIOS (PCSX-Redux project, MIT license) is bundled inside the psxrecomp submodule and
  staged as `bios/openbios.bin` with `OpenBIOS.LICENSE`.
* This project's configs, scripts and docs are released under the **PolyForm Noncommercial
  License 1.0.0**, matching psxrecomp; see [`LICENSE`](LICENSE). Do not use this project
  commercially.
* *A Bug's Life* and all related names and assets are the property of their respective
  owners (Disney/Pixar, Sony Computer Entertainment, Traveller's Tales, Take-Two
  Interactive). This project is unofficial and not affiliated with or endorsed by them.
