# A Bug's Life - PS1 static recompilation (v0.5.0-alpha)

Native Windows x64 and Linux x86_64 static recompilation of *A Bug's Life* (PlayStation) built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). MIPS R3000A code is translated to C, compiled natively and run on psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads, memory cards).

Supported disc revisions: USA Rerelease (`SLUS-01538`), Europe PAL (`SCES-01489`) and USA Original (`SCUS-94288`). Coverage tracker: <https://nekiklokan.github.io/bugslife-recomp/> (data in [`docs/data/tracker.json`](docs/data/tracker.json)). The repository contains no game files, BIOS images, generated C or compiled game binaries; releases ship only the Windows builder (`BugsLifeBuilder.exe`), the Linux x86_64 archive with prebuilt executables (`BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz`) and the source zip. You supply your own legal disc dump and matching retail BIOS.

![A Bug's Life static recompilation: title screen and Training Level gameplay](docs/media/preview.png)

## Status

v0.5.0-alpha is a pre-release.

- Windows, USA Rerelease and Europe PAL: playable through Level 1 and Memory Card save/load with keyboard and gamepad.
- Windows, USA Original: boot, FMVs, title, "Flik's Journey" level select and Training Level gameplay verified in capture mode; interactive play, Level 1 and save/load not exercised.
- All three revisions: boot to the title screen, intro FMVs (`DLOGO.STR`, `TT.STR`, `INTRO.STR`), attract-mode demo, level select, Training Level with D-pad movement and camera follow, non-silent stereo audio (SPU/XA); 21 code overlays compiled per revision (4,317 variants for both USA revisions, 4,319 for Europe PAL), up to 99.982% native instructions on the verified route.
- Linux x86_64: all three prebuilt builds verified in scripted capture mode under Xvfb + Mesa llvmpipe (software OpenGL); hardware GPU, real audio devices, interactive play, Level 1 and Memory Card save/load not exercised.

Known limits:

- Levels beyond Level 1, the ending and two-player mode are untested.
- Cross-region Memory Card saves are not compatible. OpenBIOS-only builds stall after the Disney Interactive FMV, so a matching retail BIOS is required.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter. Only the three revisions above are supported; other revisions and dumps are rejected.

## Revisions

| Revision | Serial | Boot EXE | Required retail BIOS | Default staged folder (Windows / Linux) | Linux release folder |
|---|---|---|---|---|---|
| USA Rerelease | `SLUS-01538` | `SLUS_015.38` | SCPH-5501 (`scph5501.bin`) | `dist\` / `dist/` | `usa-rerelease/` |
| Europe PAL | `SCES-01489` | `SCES_014.89` | SCPH-5502/5552 (`scph5502.bin`) | `dist_eur\` / `dist_eur/` | `eur-pal/` |
| USA Original | `SCUS-94288` | `SCUS_942.88` | SCPH-5501 (`scph5501.bin`) | `dist_usa_orig\` / `dist_usa_orig/` | `usa-original/` |

## Requirements

- Your own legal *A Bug's Life* disc dump as `.cue` + `.bin` or `.chd` for a supported revision, and your own matching 512 KiB retail BIOS: SCPH-5501 (USA v3.0) for both USA revisions, SCPH-5502/5552 (Europe v3.0) for Europe PAL.
- Windows x64: Python 3.11+ and .NET Framework 4.x (included with Windows); Git is optional with the source zip. `BugsLifeBuilder.exe` downloads the portable Clang/CMake/Ninja toolchain (`cmake-clang-v1-windows-x64.zip` from the `RetroPortingToolKit/RetroPorting-Toolchains` releases page) if missing, or extract it under `toolchain\cmake-clang-v1`.
- Linux x86_64, prebuilt archive: OpenGL 3.3+ (Mesa or vendor driver), glibc 2.35+ (Debian 12+, Ubuntu 22.04+, SteamOS 3, Fedora 36+; built on Debian 12 / glibc 2.36), ALSA or PulseAudio/PipeWire; no compiler needed.
- Linux x86_64, building from source: Python 3.11+, GCC 12+ or Clang 16+, CMake 3.20+, Ninja, Git and the SDL3 X11/audio headers (`libxtst-dev` is usually the missing one; full list below), plus network access on the first configure for SDL 3.4.10.

<details>
<summary>Expected disc and BIOS checksums</summary>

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

## Run on Windows

Download `bugslife-recomp-v0.5.0-alpha-src.zip` from the [v0.5.0-alpha release](https://github.com/nekiklokan/bugslife-recomp/releases/tag/v0.5.0-alpha) (full tree plus the `psxrecomp` and `recomp-ui` submodules; no `.git`, binaries, game or BIOS files), or clone with submodules: `git clone --recurse-submodules https://github.com/nekiklokan/bugslife-recomp.git bugslife_recomp`. Build the GUI builder once from the repository root (uses the .NET Framework 4.x compiler included with Windows):

```powershell
powershell -ExecutionPolicy Bypass -File tools\build_builder.ps1
```

Run `dist_builder\BugsLifeBuilder.exe`, select your disc (`.cue` or `.chd`; the revision is detected automatically) and matching BIOS, and click **Build & Launch**. It checks the BIOS hash, downloads the portable toolchain if missing, prepares CHD support and the disc, builds and stages `BugsLifeRecomp.exe` in `dist\`, `dist_eur\` or `dist_usa_orig\`, then launches it. Python 3.11+ must be on PATH; see [`tools/builder/README.md`](tools/builder/README.md).

### Command line

Put your BIOS in the ignored `bios\` folder, point at the toolchain (`toolchain\cmake-clang-v1` or `PSXRECOMP_TOOLCHAIN_DIR`), then run with your disc (`.cue` or `.chd`):

```powershell
# USA Rerelease (SLUS-01538) -> writes dist\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin

# Europe PAL (SCES-01489) -> writes dist_eur\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeEur.cue -Bios C:\path\to\scph5502.bin

# USA Original (SCUS-94288) -> writes dist_usa_orig\
powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeOrig.cue -Bios C:\path\to\scph5501.bin
```

`tools\build.ps1` reads `SYSTEM.CNF`, detects the revision, verifies the BIOS hash, prepares the disc, builds the optimized release `BugsLifeRecomp.exe` (generated C, 21-overlay static shard, BIOS backend) and stages a runnable folder. Options: `-OutDir`, `-Jobs`, `-ToolchainDir`, `-DryRun`. Run `dist\BugsLifeRecomp.exe`, `dist_eur\BugsLifeRecomp.exe` or `dist_usa_orig\BugsLifeRecomp.exe`; add `--launcher` for the settings UI. Manual commands: [`revisions/README.md`](revisions/README.md).

## Run on Linux (prebuilt archive)

Download `BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz` from the [v0.5.0-alpha release](https://github.com/nekiklokan/bugslife-recomp/releases/tag/v0.5.0-alpha), then:

```bash
tar -xzf BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz
cd BugsLifeRecomp-0.5.0-alpha-linux-x86_64
```

The archive holds three folders (`usa-rerelease/`, `eur-pal/`, `usa-original/`); [Revisions](#revisions) lists the disc and BIOS for each. Each contains the ELF `BugsLifeRecomp`, `run.sh`, `game.toml`, `settings.toml`, `input.ini`, `keybinds.ini`, `mods/`, an empty `saves/`, `README.txt` and the bundled MIT OpenBIOS files (`bios/openbios.bin`, `bios/OpenBIOS.LICENSE`); no retail BIOS, disc image or generated C. Run the folder matching your disc:

```bash
cd usa-rerelease
./run.sh --disc /path/to/ABugsLife.cue --bios /path/to/scph5501.bin

cd ../eur-pal
./run.sh --disc /path/to/ABugsLifeEur.cue --bios /path/to/scph5502.bin

cd ../usa-original
./run.sh --disc /path/to/ABugsLifeOrig.cue --bios /path/to/scph5501.bin
```

Or copy your files to the default places (`disc/<cue name>` beside its `.bin`, `bios/scph5501.bin` or `bios/scph5502.bin`) and run `./run.sh`. It passes `--no-launcher`; add `--launcher` for the settings UI, or run `./BugsLifeRecomp` directly with `--disc` and `--bios`. Saves, settings and memory cards stay inside the revision folder.

Dynamic libraries: `libc`, `libm`, `libstdc++`, `libgcc_s`, `zlib1g`, `libpng16`, `libfreetype`, `libharfbuzz`, `libglib-2.0`, `libpcre2-8`, `libOpenGL`/`libGLdispatch` (libglvnd); SDL 3.4.10 is static. No AppImage or static glibc build.

## Build from source on Linux

`tools/build_linux.py` detects the revision from `SYSTEM.CNF`, verifies the BIOS SHA-256, prepares the disc, builds the optimized release executable with system cmake/ninja/GCC (or Clang 16+) and stages `dist/`, `dist_eur/` or `dist_usa_orig/`.

```bash
# USA Rerelease (SLUS-01538) -> writes dist/
python3 tools/build_linux.py --disc /path/ABugsLife.cue --bios /path/scph5501.bin

# Europe PAL (SCES-01489) -> writes dist_eur/
python3 tools/build_linux.py --disc /path/ABugsLifeEur.cue --bios /path/scph5502.bin

# USA Original (SCUS-94288) -> writes dist_usa_orig/
python3 tools/build_linux.py --disc /path/ABugsLifeOrig.cue --bios /path/scph5501.bin
```

Options: `--out <dir>`, `--jobs N`, `--dry-run`. Run the staged game with `cd dist && ./BugsLifeRecomp` (or `./BugsLifeRecomp --launcher`). On a revision project the tool creates the ignored `revisions/<rev>/psxrecomp` symlink to the shared engine (`../../psxrecomp`).

Debian 12 / Ubuntu 22.04+ prerequisites:

```bash
sudo apt install build-essential cmake ninja-build git python3 libxtst-dev \
  libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxi-dev libxfixes-dev \
  libxss-dev libxinerama-dev libxkbcommon-dev libwayland-dev libegl1-mesa-dev \
  libgl1-mesa-dev libasound2-dev libpulse-dev libudev-dev libdbus-1-dev
```

SDL3 enables every X11/audio backend whose headers it finds at configure; `libxtst-dev` was the only package missing from the Debian 12 release-build image, and this is the full set installed there. The first configure builds SDL 3.4.10 from source (about a minute); Debian 12's Clang 14 cannot compile psxrecomp's C++20 emitters, so `tools/build_linux.py` uses GCC when Clang is older than 16.

`.cue` + `.bin` was exercised in this release; `.iso` goes through the same `prepare_disc.py` path and `.chd` uses the same libchdr helper as Windows (`tools/revision_tool.py ensure-chd`), but neither was exercised on Linux. To build all three revisions into the portable release archive, run `tools/package_linux.py` (command in [`revisions/README.md`](revisions/README.md)).

### Linux verification (v0.5.0-alpha)

All three Linux builds were run in scripted capture mode (13,000 frames, 960x720 captures) under Xvfb + Mesa 22.3.6 llvmpipe (`LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy`) on Debian 12: exit 0, 13,001 VBlank rows and 99.977-99.982% native instructions for each (5,173,593,999 USA Rerelease, 6,222,002,697 Europe PAL, 5,166,692,675 USA Original). Frames match the Windows baselines within rasterization rounding (max mean absolute difference 0.088/255); the USA Rerelease WAV is byte-identical to Windows. Run details and ELF hashes are in the tracker and `docs/IMPLEMENTATION-REPORT.md`. Not exercised on Linux: hardware GPU, real audio devices, interactive play, Level 1, Memory Card save/load and `.chd`/`.iso` input; runs used Debian 12 only (executables need glibc 2.35+).

## Controls

| Action | Keyboard | Gamepad (SDL/Xbox layout) |
|---|---|---|
| Move | Arrow keys | Left stick / D-pad |
| Cross / confirm | `X` | A |
| Circle / back | `S` | B |
| Square / Triangle | `Z` / `A` | X / Y |
| Start / Select | `Return` / `Right Shift` | Start / Back |
| L1 / R1, L2 / R2 | `Q` / `W`, `E` / `R` | LB / RB, LT / RT |

The default maps live in `config/keybinds.ini` and `config/input.ini` and are copied into the staged folder by `tools\stage_dist.ps1` (Windows) and `tools/build_linux.py` (Linux).

## Further reading

- Technical notes: [`docs/FEASIBILITY-AND-BLUEPRINT.md`](docs/FEASIBILITY-AND-BLUEPRINT.md) and [`docs/IMPLEMENTATION-REPORT.md`](docs/IMPLEMENTATION-REPORT.md) cover the disc, executables, overlays, BIOS backends, the OpenBIOS `free()` stall and build/verification numbers; toolchain pins (`psxrecomp` `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`, `recomp-ui` `6b3e908b713008bcc28b50940aa6af585eab6fdf`; Windows clang 22.1.8, CMake 3.31.12, Ninja 1.13.2; Debian 12 GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1, glibc 2.36) are in `docs/IMPLEMENTATION-REPORT.md` and the tracker.
- Per-revision facts and overlay hashes: [`revisions/README.md`](revisions/README.md) and `revisions/*/NOTES.md`.
- Site and tracker maintenance: [`docs/README.md`](docs/README.md). Builder details: [`tools/builder/README.md`](tools/builder/README.md).

## Credits and license

- [RetroPortingToolKit/psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) - static recompiler, AOT overlay pipeline and PS1 runtime (submodule pinned at `62a57fd4c899`).
- [RetroPortingToolKit/recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) - launcher/UI (submodule, MIT license, Copyright (c) 2026 Matthew Stanley).
- OpenBIOS (PCSX-Redux project, MIT license) is bundled in the psxrecomp submodule and staged as `bios/openbios.bin` with `OpenBIOS.LICENSE`.
- This project's configs, scripts, docs and preview image are under the PolyForm Noncommercial License 1.0.0, matching psxrecomp; see [`LICENSE`](LICENSE). Commercial use is not permitted.
- *A Bug's Life* and related names and assets belong to their respective owners (Disney/Pixar, Sony Computer Entertainment, Traveller's Tales, Take-Two Interactive). This project is unofficial and not affiliated with or endorsed by them.

If you find it useful, you can tip on [Ko-fi](https://ko-fi.com/nekiklokan).
