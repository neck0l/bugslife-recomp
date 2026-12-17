# A Bug's Life - PS1 static recompilation (v0.4.0-alpha)

Native Windows static recompilation of *A Bug's Life* for the original PlayStation, supporting three disc revisions:

- **USA Rerelease (`SLUS-01538`)**
- **Europe PAL (`SCES-01489`)**
- **USA Original (`SCUS-94288`)**

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game's MIPS R3000A code is translated to C, compiled natively, and run against psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

No game files, BIOS images, generated code or compiled binaries are included in this repository or its releases.

![A Bug's Life static recompilation: title screen and Training Level gameplay](docs/media/preview.png)

## Status at a Glance

**Works now (verified in this alpha):**

- Cold boot through the recompiled retail BIOS (SCPH-5501 for USA Rerelease and USA Original, SCPH-5552 for Europe PAL) to the title screen ("a bug's life - Press START button").
- Intro FMVs (`DLOGO.STR`, `TT.STR`, `INTRO.STR`) with MDEC video and XA audio, plus the attract-mode demo loop when idle at the title.
- Title -> "Flik's Journey" level select -> Training Level loading and gameplay, with D-pad movement, running animation and camera follow.
- **USA Rerelease (`SLUS-01538`) and Europe PAL (`SCES-01489`) are verified playable through Level 1 and Memory Card save/load, and USA Original (`SCUS-94288`) is verified through boot, FMVs, title screen, level select and Training Level gameplay in capture mode.** Training Level, FMVs, audio, keyboard/gamepad controls and Memory Card save/load work, and the game plays cleanly.
- Non-silent stereo audio output (SPU/XA).
- 21 code overlays statically compiled into audited variants (4,317 for both USA revisions, 4,319 for Europe PAL); ~99.98% native instruction execution on the verified route.

**Not yet tested / known limits:**

- Levels beyond Level 1 (the remaining later levels), the ending and two-player mode are still untested.
- **Cross-region Memory Card saves are not compatible:** a save created on one revision (e.g., USA `SLUS-01538`) appears as a block on another revision (e.g., EUR `SCES-01489` or USA Original `SCUS-94288`), but cannot be loaded.
- An OpenBIOS-only build stalls after the Disney Interactive FMV (see Technical Notes); a matching retail BIOS (SCPH-5501 for USA Rerelease and USA Original, SCPH-5502/5552 for Europe PAL) is required for the hang-free path.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter at lower speed.
- Supported disc revisions are USA Rerelease (`SLUS-01538`), Europe PAL (`SCES-01489`) and USA Original (`SCUS-94288`); other revisions or dumps are not supported.

## Revisions

| Revision | Serial | Boot EXE | Required retail BIOS | Default staged folder |
|---|---|---|---|---|
| USA Rerelease | `SLUS-01538` | `SLUS_015.38` | SCPH-5501 (`scph5501.bin`) | `dist\` |
| Europe PAL | `SCES-01489` | `SCES_014.89` | SCPH-5502/5552 (`scph5502.bin`) | `dist_eur\` |
| USA Original | `SCUS-94288` | `SCUS_942.88` | SCPH-5501 (`scph5501.bin`) | `dist_usa_orig\` |

## What You Need

- Your own legal **A Bug's Life** disc dump as `.cue` + `.bin` or `.chd` for one of the supported revisions:
  - **USA Rerelease (`SLUS-01538`)**
  - **Europe PAL (`SCES-01489`)**
  - **USA Original (`SCUS-94288`)**
- Your own matching retail BIOS image (512 KiB):
  - **SCPH-5501 (USA v3.0)** for USA Rerelease or USA Original, or
  - **PAL SCPH-5502/5552 (Europe v3.0)** for Europe PAL.
- **Windows x64:** Python 3.11+ (required for the build pipeline) and .NET Framework 4.x (included with Windows; used to build `BugsLifeBuilder.exe`). Git is optional when using the source zip. The portable Clang/CMake/Ninja toolchain (`cmake-clang-v1-windows-x64.zip` from the `RetroPortingToolKit/RetroPorting-Toolchains` GitHub releases page) is installed automatically by `BugsLifeBuilder.exe` if missing, or can be extracted under `toolchain\cmake-clang-v1`.

<details>
<summary>Expected Disc & BIOS Checksums</summary>

| Check | USA Rerelease (`SLUS-01538`) | Europe PAL (`SCES-01489`) | USA Original (`SCUS-94288`) |
|---|---|---|---|
| Serial / volume ID | `SLUS-01538` / `ABUGSLIFE` | `SCES-01489` / `A_BUGS_LIFE` | `SCUS-94288` / `A_BUGS_LIFE` |
| Region / video | NTSC-U, 59.94 Hz | PAL, 49.75 Hz | NTSC-U, 59.94 Hz |
| Track 01 size | 720,789,216 bytes (306,458 x 2352, single Mode 2 track) | 738,299,856 bytes (313,903 x 2352, single Mode 2 track) | 738,285,744 bytes (313,897 x 2352, single Mode 2 track) |
| Track 01 MD5 | `b0cf20c523a858dd2d8d5bb2a1404731` | `c66c7352d05da882d68b1d1b2ec9f085` | `2c3861a3a568d0e8119693f2117d2e00` |
| Track 01 SHA-1 | `0f07547e995851f84b1708bee7c85ce182565cc4` | `c3c320d234aa256efdba55c23479858163a5ee51` | `0bc1a29748d4bd608d076495d085e825574880d1` |
| Track 01 CRC32 | `ed6e4cb9` | `51f4c8b8` | `607704bb` |
| Track 01 SHA-256 | `bac14e37fed52cff90a1a92bfa788d4bb66e89c5c8f49b73da2c44888f606e2d` | `d2b5f0490d6fdb8b6559d5efd165ba7bef3aaf2323a65dcb66cdca541a61fc78` | `2aeafad70d12b1bd0dc63bbb106f22ced4fae070cea8eef9de4f11072e944566` |
| TOC fingerprint | `51c3531c15de5e5f10354fe7034024ad5b936bca9363fb9e80ecb1e398344d52` | `d6621b8b672a38d29fb5ac3f372576921be4275976113eade029d50a162c13db` | `e1cd80d457e9fe5ef743e8a635b53ce6ec6cf3e352103cbe5d5bdb415696499a` |
| Boot EXE SHA-256 | `SLUS_015.38`: `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` | `SCES_014.89`: `b8c941c954b7842e8e43f9ddecb2dcf5a297423a788cba49a034cb090de43e08` | `SCUS_942.88`: `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` |
| Retail BIOS SHA-256 | SCPH-5501: `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` | SCPH-5502/5552: `1faaa18fa820a0225e488d9f086296b8e6c46df739666093987ff7d8fd352c09` | SCPH-5501: `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |
| Retail BIOS CRC32 | SCPH-5501: `8D8CB7E4` | SCPH-5502/5552: `D786F0B9` | SCPH-5501: `8D8CB7E4` |

</details>

## Quick Start (Build & Run)

### Step 1 - Download the source first (no Git required)

Download `bugslife-recomp-v0.4.0-alpha-src.zip` from the [v0.4.0-alpha release](https://github.com/neck0l/bugslife-recomp/releases/tag/v0.4.0-alpha) and unzip it. The archive contains the full source tree plus the `psxrecomp` and `recomp-ui` submodule contents (no `.git`, no binaries, no game or BIOS files), so you can build without installing Git.

Or clone with submodules:

```powershell
git clone --recurse-submodules https://github.com/neck0l/bugslife-recomp.git bugslife_recomp
cd bugslife_recomp
```

### Step 2 - Use BugsLifeBuilder.exe (recommended)

`BugsLifeBuilder.exe` is a small open-source GUI wrapper that builds and launches the game locally from your own files. It contains no game code, disc assets or BIOS data.

Build it once from the repository root (uses the .NET Framework 4.x compiler included with Windows):

```powershell
powershell -ExecutionPolicy Bypass -File tools\build_builder.ps1
```

Then double-click `dist_builder\BugsLifeBuilder.exe` and:

1. Select your disc (`.cue` or `.chd`) - the builder detects **USA Rerelease (`SLUS-01538`)**, **Europe PAL (`SCES-01489`)** or **USA Original (`SCUS-94288`)** automatically.
2. Select your matching retail BIOS (`.bin`).
3. Click **Build & Launch**.

The builder checks the BIOS hash, offers to download the official portable toolchain if it is missing, prepares CHD support and the disc, streams the live build log and progress, builds `BugsLifeRecomp.exe`, stages it (`dist\`, `dist_eur\` or `dist_usa_orig\`) and launches the game when the build succeeds. You need Python 3.11+ on PATH. See `tools/builder/README.md` for details.

### Step 3 - Or build from the command line (optional)

For manual builds, put your matching BIOS copy in the ignored `bios\` folder, point at the toolchain (`toolchain\cmake-clang-v1` or `PSXRECOMP_TOOLCHAIN_DIR`), then run the one-shot wrapper with your disc (`.cue` or `.chd`) and BIOS:

```powershell
# USA Rerelease (SLUS-01538) -> writes dist\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin

# Europe PAL (SCES-01489) -> writes dist_eur\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeEur.cue -Bios C:\path\to\scph5502.bin

# USA Original (SCUS-94288) -> writes dist_usa_orig\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeOrig.cue -Bios C:\path\to\scph5501.bin
```

`tools\build.ps1` accepts `.cue` or `.chd` input, reads `SYSTEM.CNF`, detects `SLUS-01538`, `SCES-01489` or `SCUS-94288`, verifies the BIOS hash, prepares the disc, builds the optimized release `BugsLifeRecomp.exe` with that revision's generated C, 21-overlay static shard and BIOS backend, and stages a runnable folder. Optional parameters: `-OutDir`, `-Jobs`, `-ToolchainDir`, `-DryRun`. `psxrecomp` links one revision's generated MIPS and overlay payload per executable, so the wrapper builds and stages the right executable for the disc you pass.

Run `dist\BugsLifeRecomp.exe` (USA Rerelease), `dist_eur\BugsLifeRecomp.exe` (Europe PAL) or `dist_usa_orig\BugsLifeRecomp.exe` (USA Original) to boot straight into the game, or add `--launcher` to open the settings/launcher UI. Advanced manual per-revision commands are in `revisions/README.md`.

## Controls

| Action | Keyboard | Gamepad (SDL/Xbox layout) |
|---|---|---|
| Move | Arrow keys | Left stick / D-pad |
| Cross / confirm | `X` | A |
| Circle / back | `S` | B |
| Square / Triangle | `Z` / `A` | X / Y |
| Start / Select | `Return` / `Right Shift` | Start / Back |
| L1 / R1, L2 / R2 | `Q` / `W`, `E` / `R` | LB / RB, LT / RT |

The default maps live in `config/keybinds.ini` and `config/input.ini` and are copied into the staged folder by `tools\stage_dist.ps1`.

## Technical Notes

<details>
<summary>Technical Details (MIPS, Overlays, OpenBIOS Stall, Repo Layout)</summary>

### Supported revisions and main executables

| | USA Rerelease (`SLUS-01538`) | Europe PAL (`SCES-01489`) | USA Original (`SCUS-94288`) |
|---|---|---|---|
| Volume ID | `ABUGSLIFE` | `A_BUGS_LIFE` | `A_BUGS_LIFE` |
| Video standard | NTSC-U, 59.94 Hz | PAL, 49.75 Hz | NTSC-U, 59.94 Hz |
| Main executable | `SLUS_015.38`, 471,040 bytes | `SCES_014.89`, 471,040 bytes | `SCUS_942.88`, 471,040 bytes |
| Load / entry / text / stack | `0x80010000` / `0x8005F690` / `0x72800` / `0x801FFFF0` | `0x80010000` / `0x8005F730` / `0x72800` / `0x801FFFF0` | `0x80010000` / `0x8005F690` / `0x72800` / `0x801FFFF0` |
| Startup | clears BSS `0x80082200..0x800B39A0`, `main` at `0x8004FA40` | clears BSS `0x800822A0..0x800B3A40`, `$gp = 0x80081E38`, `main` at `0x8004FABC` | clears BSS `0x80082200..0x800B39A0`, `main` at `0x8004FA40` |
| Recompiled main C | 2,170 functions, 136 shards, 1,423 dispatch entries | 2,175 functions, 136 shards, 1,428 dispatch entries | 2,170 functions, 136 shards, 1,423 dispatch entries |
| Level overlay base | `0x800B39A0` | `0x800B3A40` | `0x800B39A0` |
| Slot-2 base (`MEMORY.BIN` / `FMV.BIN`) | `0x800B5788` | `0x800B5828` | `0x800B5788` |
| Static AOT result | 4,317 variants in 22 C files (18.34 MB) | 4,319 variants in 22 C files (19.25 MB) | 4,317 variants in 22 C files (19.23 MB) |
| BIOS backends | OpenBIOS + SCPH-5501 | OpenBIOS + SCPH-5552 (`PSX_SHELLWIN_INTERP=ON`) | OpenBIOS + SCPH-5501 |

- **USA Rerelease SDK markers:** PSY-Q libraries (`libgs` `sys.c` rev 1.129, 1996-12-25; CD/SPU/MDEC helpers), PsyMake 1.11 / SN Systems and Rob Northen PROPACK references in leftover build logs (`LEVEL00/ERRORS.ERR`).
- **Europe PAL differences:** every EUR main executable and overlay binary differs from `SLUS-01538` by SHA-256; only `LEVEL00/LEVEL.BIN` (4-byte module-id stub, no code) is identical. All EUR lifted C and AOT variants were generated from the `SCES-01489` disc; none were reused from the USA build.
- **USA Original differences:** the main EXE, all 19 level overlays and `FMV/FMV.BIN` are byte-identical to `SLUS-01538`. Only `BITS/MEMORY.BIN` differs among the 21 AOT images (5 bytes in the embedded serial string `BASCUS-94288` vs `BASLUS-01538`); whole-disc data differs in 27 of 321 files. The revision's lifted C and all 21 static overlay images were generated fresh from the original `SCUS-94288` disc.

### Code overlays and static sharding

- **USA Rerelease:** 19 level overlays (`LEVEL01..10/LEVEL.BIN`, `LEVEL1.BIN`; module ids 5..23) load to `0x800B39A0` from `0x8003D620`, which dispatches through the 20-entry jump table at `0x8001AFF8` to fixed entries at file offsets `+0x04`, `+0x18`, `+0x28` or `+0x3C`. `LEVEL00/LEVEL.BIN` is a 4-byte stub. Prologue-verified exports called directly by the main EXE (`0x800B3ADC..0x800B42AC`) are added per overlay.
- **USA Rerelease slot 2 (`0x800B5788`):** `BITS/MEMORY.BIN` (36,448 bytes, entry `0x800B5BA8`, also called at `0x800B96E4` and `0x800BD518`) and `FMV/FMV.BIN` (509,800 bytes, entries `0x800B6250`, `0x800B9A14`, `0x800B9A28`), which overwrites the MEMORY.BIN slot during FMV playback.
- **USA Rerelease AOT profile:** `aot/overlays.json` declares 21 fixed-address images (21 recipes, `strict_bounds`) with loader `checks.words` on the main EXE instructions, the jump table and every overlay entry. Generic extraction page-rounds the slot-2 base to `0x800B5000`, so MEMORY.BIN and FMV.BIN are excluded from generic discovery and pinned to the loader-established `0x800B5788`.
- **Europe PAL:** 19 level overlays (module ids 5..23) load to `0x800B3A40` from loader `0x8003D6A8`; file-load helper `0x800463AC`; jump table `0x8001AFF8`; handlers `0x8003D6EC..0x8003D81C`; `sltiu v0,s0,0x14` at `0x8003D6C8`. Slot 2 at `0x800B5828`: `BITS/MEMORY.BIN` (36,512 bytes, entries `0x800B5C48`, `0x800B9794`, `0x800BD5F8`) and `FMV/FMV.BIN` (509,816 bytes, entries `0x800B62F8`, `0x800B9AC4`, `0x800B9AD8`).
- **Europe PAL AOT profile:** `revisions/sces-01489/aot/overlays.json` declares the same 21-image structure with EUR loader/table/entry word checks and pins the EUR disc SHA-1. Full facts and hashes are in `revisions/sces-01489/NOTES.md`.
- **USA Original:** uses the same loader/table/entry layout and disc images as USA Rerelease, except the original `BITS/MEMORY.BIN` (5 bytes different) compiled from the `SCUS-94288` disc. Its profile is `revisions/scus-94288/aot/overlays.json` (21 images, 21 records, `strict_bounds`, original disc SHA-1 pin) with facts and the hash comparison table in `revisions/scus-94288/NOTES.md`.
- **Static result:** overlays are linked into each release executable via `[build] static_overlays = true`. Runtime dispatch picks a variant by byte guard; uncovered code uses the dirty-RAM interpreter.

### Runtime, media and measured coverage

- **BIOS backends:** OpenBIOS (MIT, bundled) plus SCPH-5501 (USA Rerelease and USA Original) or SCPH-5552 (Europe PAL), compiled at build time from the user's retail image. `title.toml` selects the linked stems.
- **USA Rerelease coverage:** release capture of the verified route: 5,173,593,999 native (99.977%) and 1,165,120 interpreted (0.023%) instructions; ~13.7 microseconds mean per VBlank (debug build: 60.2).
- **Europe PAL coverage:** 13,000-frame capture of the verified route: 6,171,814,695 native (99.979%) and 1,311,976 interpreted (0.021%) instructions over 13,001 VBlank rows; game-thread cost mean 18.3 microseconds, max 182.6; 44.1 kHz 16-bit stereo WAV non-silent (peak 23,198, RMS 1,588.9).
- **USA Original coverage:** 13,000-frame capture of the verified route: 5,161,275,972 native (99.977%) and 1,193,692 interpreted (0.023%) instructions over 13,001 VBlank rows; game-thread cost mean 18.0 microseconds, max 174.3; 44.1 kHz 16-bit stereo WAV non-silent (peak 23,198, RMS 1,689.5).
- **Renderer:** OpenGL, 2x internal resolution, 1x supersample (staged `settings.toml`); 960x720 presented frames. Running capture mode uses a hidden presenter window.
- **Media:** Sony STR/MDEC movies with XA audio, `BUGXASTR/AUDIO*.XA` streams, VAB banks (`.VH`/`.VB`), actor `.ALL`/`.ANM` data, `GFX/*.RAW`, `LEVELxx/LEVEL*.DAT/.RAW`, `PAD/PATH*.BIN` and `FMV/FMV.BIN`. USA Rerelease disc: 39 STR movies (352,423,936 bytes) and 5 XA streams (207,783,936 bytes).
- **Build/tooling:** clang 22.1.8, CMake 3.31.12, Ninja 1.13.2; `psxrecomp` pinned at `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`, `recomp-ui` at `6b3e908b713008bcc28b50940aa6af585eab6fdf`.
- **GUI builder:** `BugsLifeBuilder.exe` is a small .NET Framework WinForms wrapper built by `tools\build_builder.ps1`. It contains no game code, lifted C, overlays, disc or BIOS data; it detects the revision, checks the BIOS, prepares the toolchain/CHD reader and runs `tools\build.ps1` locally with live progress and auto-launch.

### OpenBIOS `free()` stall

With OpenBIOS the game stalls right after the Disney Interactive FMV (`DLOGO.STR` in the USA releases, around frame 1857 for USA Rerelease and frames 2000-2250 for USA Original; the Europe PAL capture freezes at the same point around frame 1750-2000). Debug-server sampling on the USA build placed the main thread at `0x00002254`/`0x000022D0` in OpenBIOS's low-memory kernel while pad/sound callbacks kept running; call history put the caller in the FMV overlay at `0x800B74C0` (`jal 0x8005F7CC`, the PSY-Q wrapper for BIOS `A0(0x34)` = `free()`). The Europe PAL FMV overlay calls the same wrapper at `0x8005F86C` from `0x800B7570`/`0x800B7580`/`0x800B7590`/`0x800B75A0`. OpenBIOS's custom allocator (`multi_free` in PCSX-Redux `openbios/kernel/alloc.c`) follows a NULL free-list `next` pointer and loops forever in its heap scan. Retail PS1 `free()` only sets a flag bit in the block header, so linking and selecting the matching recompiled retail BIOS backend (SCPH-5501 or SCPH-5552) removes the stall with no game-code patches.

### Repository layout

```text
aot/overlays.json             USA Rerelease AOT overlay profile (21 images)
revisions/README.md           multi-revision layout, manual commands and engine link
revisions/sces-01489/         Europe PAL revision project (game.toml, title.toml, CMakeLists.txt, aot/, seeds/, mods/, NOTES.md)
revisions/scus-94288/         USA Original revision project (game.toml, title.toml, CMakeLists.txt, aot/, seeds/, mods/, NOTES.md)
config/                       default input.ini (gamepad) and keybinds.ini (keyboard)
docs/                         technical notes, verification report, media/preview.png
seeds/ghidra_funcs.txt        USA Rerelease main-EXE JAL target seeds (addresses only)
tools/build.ps1               unified auto-detecting build wrapper (-Disc, -Bios), .cue and .chd
tools/build_builder.ps1       builds the standalone GUI builder (dist_builder/BugsLifeBuilder.exe)
tools/builder/                BugsLifeBuilder.cs WinForms UI wrapper + README (no game/BIOS data)
tools/revision_tool.py        revision detection + toolchain/CHD helper for CLI and GUI
tools/make_aot_profile.py     regenerates the USA aot/overlays.json from an extracted disc tree
tools/stage_dist.ps1          stages build/release + DLLs + config into dist/, dist_eur/ or dist_usa_orig/
tools/runtime-README.txt      notes copied beside the staged USA Rerelease executable
game.toml, title.toml         USA Rerelease psxrecomp title configuration
CMakeLists.txt, VERSION       build entry and version (0.4.0-alpha)
psxrecomp/, recomp-ui/        upstream submodules (pinned)
```

Further reading: `docs/FEASIBILITY-AND-BLUEPRINT.md`, `docs/IMPLEMENTATION-REPORT.md`, `revisions/sces-01489/NOTES.md`, `revisions/scus-94288/NOTES.md` and `tools/builder/README.md`.

</details>

## Credits & License

- [RetroPortingToolKit/psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) - static recompiler, AOT overlay pipeline and PS1 runtime (submodule pinned at `62a57fd4c899`).
- [RetroPortingToolKit/recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) - launcher/UI (submodule, MIT license, Copyright (c) 2026 Matthew Stanley).
- OpenBIOS (PCSX-Redux project, MIT license) is bundled in the psxrecomp submodule and staged as `bios/openbios.bin` with `OpenBIOS.LICENSE`.
- This project's configs, scripts, docs and preview image are under the **PolyForm Noncommercial License 1.0.0**, matching psxrecomp; see [`LICENSE`](LICENSE). Commercial use is not permitted.
- *A Bug's Life* and related names and assets belong to their respective owners (Disney/Pixar, Sony Computer Entertainment, Traveller's Tales, Take-Two Interactive). This project is unofficial and not affiliated with or endorsed by them.

---

This project is completely free and open-source. If you enjoy it and feel like buying me a coffee, you can optionally tip on [Ko-fi](https://ko-fi.com/neck0l) — zero pressure.
