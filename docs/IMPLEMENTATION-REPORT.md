# Build and verification report: USA Rerelease (v0.1.0-alpha)

> Scope: this report records the initial `SLUS-01538` verification at v0.1.0-alpha.
> Later revisions and the current state (v0.5.0-alpha, including Memory Card
> save/load and Linux x86_64 support) are in `README.md` and
> `revisions/*/NOTES.md`; the v0.5.0-alpha Linux verification summary is at the
> end of this file. The v0.1.0-alpha sections are kept as written.

## Build outputs

| Build | Purpose | Exe size |
|---|---|---|
| `title.py build --mode quick` | first compile and boot checks (OpenBIOS only) | 96,977,920 B |
| `title.py build --mode debug --cmake-arg=-DPSX_DEBUG_TOOLS=ON` | TCP debug server, call histogram, function-entry rings, register/memory reads | 122,755,584 B |
| `title.py build --mode release` | final build | 30,459,904 B |

Release executable SHA-256 at the time of testing:
`a7fff59073b082c1055a7bbe8016c3ab87c3da45622c1bea1d9810ec6935ad70`.

Components linked into the release build:

* main game C: 2,170 functions, 136 shards, 1,423 dispatch entries
* static overlays: 21 images, 4,317 audited variants in 22 files (18.34 MB)
* BIOS backends: OpenBIOS and SCPH-5501 (`title.py` generates each backend's C during
  the build; the retail image is a build-time input only)
* toolchain: clang 22.1.8, CMake 3.31.12, Ninja 1.13.2
* upstream commits: `psxrecomp 62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`,
  `recomp-ui 6b3e908b713008bcc28b50940aa6af585eab6fdf`

## Verification evidence

All successful runs select SCPH-5501 (`image=SCPH-5501`,
`bios_backend=HLE (LLE fallback)  bios_boot=HLE (shell skipped)`) and identify the disc
as `NTSC-U (serial SLUS-01538)`.

### Release exe, sidecar config, scripted capture

Command (run from the staged folder; no disc or BIOS command-line flags):

```text
BugsLifeRecomp.exe --exit-at-frame 13000 --input-script script.txt \
  --capture-out <dir> --capture-every 250 --capture-from 7250 --capture-to 13000 \
  --capture-wav audio.wav
```

Input script: START at frame 7500, CROSS at 8900, CROSS at 11200, then UP / UP+RIGHT /
RIGHT / RIGHT+CROSS across frames 12000-12400.

Log results:

* `psxrecomp capture: done frames_written=24 audio_samples=4226985 present_size=960x720 handlers=13002`
* `guest instructions native=5173593999 (99.977%) interpreted=1165120 (0.023%)`
* game-thread cost: mean 13.7 us, max 198.9 us per VBlank
* audio WAV: 16,907,984 bytes, non-silent

Frame timeline (`--capture-from 7250`):

| Frame | Content |
|---|---|
| 7250-7500 | title screen, "Press START button" |
| 7750 | transition |
| 8000-8750 | "Flik's Journey" level-select menu, "training" selected |
| 9000 | transition |
| 9250-11000 | "Training Level - loading..." then "(X) start" |
| 11250 | transition |
| 11500-12000 | Training Level gameplay (Flik, tutorial NPC, "x6" sign, HUD) |
| 12250-13000 | Flik running with D-pad input; camera and animations advance |

### Boot and intro captures (debug exe, SCPH-5501)

* 6,001 VBlank capture: Take-Two logo (~frame 750), Disney Interactive FMV
  `DLOGO.STR` (~950-1856), Traveller's Tales logo, `INTRO.STR` scenes, "a bug's life"
  title card at frame 6000.
* 14,001 VBlank capture with static overlays linked: title at frame 7600; idle goes to
  "loading..." at 8400; attract-mode demo gameplay from 8800 to 11600 (3D demo labeled
  "demo"); attract loop restarts the Disney logo FMV around 12400.
  Counts: `native=5527545826 (99.976%) interpreted=1313320 (0.024%)`.
* Telemetry shows CD/XA streaming across STR and XA files: `DLOGO.STR` LBA 182820-185160,
  `TT.STR` 185160-187560, `INTRO.STR` 109564-118314, `BUGXASTR/AUDIO1..3.XA` at LBAs
  188467, 227196, 263004, `FMV/FMV.BIN` LBA 1336, `LEVEL01` files from LBA 3453.
* WAV captures: 44.1 kHz 16-bit stereo, peak 15,895 / RMS 1,410.2 (153.4 s boot capture)
  and peak 23,198 / RMS 844.8 (233.4 s scripted capture).

### Interactive no-argument launch

* Debug-stage test: desktop window "A Bug's Life Recompiled" opened with no arguments;
  log confirmed `bios/scph5501.bin`, `image=SCPH-5501`, game entry at frame 163.
* Release `dist` test: process stayed up for the 130 s run with window title
  "A Bug's Life Recompiled", Responding=True, CPU 31.7 s, working set ~1.50 GB; log
  showed SCPH-5501 selected and `game_entry frame=163`.
* Smoke test of the cleaned folder (450 frames): 452 handlers, 451 VBlank rows, mean
  13.2 us/VBlank, `native=79978851 (99.779%) interpreted=176808 (0.221%)` during boot.

## Issues resolved

| Symptom | Cause | Resolution |
|---|---|---|
| Exit code `0xC0000135` | MinGW runtime DLLs not beside the exe | copy `libc++.dll`, `libunwind.dll`, `libwinpthread-1.dll` |
| Capture flags wrote no frames and did not exit | `--headless` bypasses the SDL presenter vblank hook | use capture mode without `--headless` |
| Stall after `DLOGO.STR` at frame ~1857 | OpenBIOS `multi_free` NULL free-list loop on BIOS `free()` | link and select SCPH-5501 retail backend |
| `FMV/FMV.BIN` rejected/ignored as a generic false positive | generic extractor page-rounded the base to `0x800B5000` | confirmed from live RAM it is code at `0x800B5788`; declared as fixed-address image |
| Debug tools unavailable in a `debug` build | `--no-pgo` appends `-DPSX_DEBUG_TOOLS=OFF` | pass `--cmake-arg=-DPSX_DEBUG_TOOLS=ON` |
| SCPH-5501 not linked in an existing debug cache | `PSXRECOMP_BIOS_STEMS` cached as `OpenBIOS;SCPH1001` | pass `-DPSXRECOMP_BIOS_STEMS=OpenBIOS;SCPH5501` (fresh build dirs read `title.toml`) |

## Not verified

* Levels beyond the Training Level, the ending, and every STR/XA sequence.
* Memory-card save/load (verified later; see `README.md`), two-player mode,
  options submenus beyond level select.
* Static overlay coverage outside the exercised route; uncovered code would use the
  interpreter fallback.
* OpenBIOS-only operation (still stalls at the `free()` call; no allocator patch is
  included).

## v0.5.0-alpha Linux verification summary

Added in v0.5.0-alpha. The sections above are the v0.1.0-alpha Windows report and
are unchanged.

### Environment

- Build and run host: Debian 12 (bookworm) x86_64 container, GCC 12.2.0, CMake
  3.25.1, Ninja 1.11.1, Python 3.11.2, glibc 2.36, Mesa 22.3.6.
- Sources: repository tree at v0.5.0-alpha; `psxrecomp` `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f`
  and `recomp-ui` `6b3e908b713008bcc28b50940aa6af585eab6fdf` (unchanged pins, no
  patches).
- Commands: `python3 tools/build_linux.py --disc <cue> --bios <bin> --jobs 14 --out <dir>`
  for each revision, then `tools/verify_linux.sh --dir <staged> --disc <cue> --bios <bin> --out <capture>`
  (runs the staged `BugsLifeRecomp` under `xvfb-run -a -s "-screen 0 1280x800x24"`
  with `LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy`, `--capture-size 960x720`,
  `--capture-every 250`, `--capture-wav`, `--exit-at-frame 13000`).
- SDL 3.4.10 is built statically from the pinned release archive during the first
  CMake configure. Debian 12's Clang 14 cannot compile psxrecomp's C++20 emitters,
  so `tools/build_linux.py` runs the emitters and runtime with GCC 12 instead. The
  SDL3 configure required `libxtst-dev` (installed into the build container in
  addition to the image's existing X11/GL/audio dev packages).

### Build results

| Revision | Recompiled main C | Static overlays | ELF size | ELF SHA-256 |
|---|---|---|---|---|
| USA Rerelease `SLUS-01538` | 2,170 functions, 136 shards (4,814,256 lines), 1,423 dispatch entries | 21 images, 4,317 variants in 22 files (19,233,609 B) | 28,981,976 B | `4d317dac823eb6692aa651dceb14320e4fb521f3f111570a8b7d2cbd1dea3c1e` |
| Europe PAL `SCES-01489` | 2,175 functions, 136 shards (4,815,541 lines), 1,428 dispatch entries | 21 images, 4,319 variants in 22 files (19,245,595 B) | 28,979,072 B | `d8940cdf7685506dce6f0b5f3ddfd6ec7c711ce36d8cb670526506e64844adfd` |
| USA Original `SCUS-94288` | 2,170 functions, 136 shards (4,814,256 lines), 1,423 dispatch entries | 21 images, 4,317 variants in 22 files (19,233,609 B) | 28,987,680 B | `b178ec2da4a1b3e684eaa82d46678bbecf6855ade7bbe89550d57fb1183f92eb` |

All three are dynamically linked x86-64 PIE ELF executables (`GNU/Linux`), not
stripped, linking dynamically against `libc`, `libm`, `libstdc++`, `libgcc_s`,
`libz`, `libpng16`, `libfreetype`, `libharfbuzz`, `libglib-2.0`, `libpcre2-8`,
`libOpenGL`/`libGLdispatch` (libglvnd); the highest required glibc symbol version
is `GLIBC_2.35`. SDL3 is statically linked. Static overlay C totals 22 files per
revision.

### Capture results

Input scripts: `tools/linux/input/usa-rerelease.txt`, `eur-pal.txt`,
`usa-original.txt` (same frame/button events as the Windows routes).

| Revision | Frames | Result | VBlank rows | Native | Interpreted | Game-thread cost (mean / max) |
|---|---|---|---|---|---|---|
| USA Rerelease | 7250..13000 (24 PNG) | exit 0, `NTSC-U (serial SLUS-01538)`, `image=SCPH-5501`, `bios phase end=game_entry frame=163` | 13,001 | 5,173,593,999 (99.977%) | 1,165,120 (0.023%) | 64.7 us / 41,894.5 us |
| Europe PAL | 500..13000 (51 PNG) | exit 0, `PAL (serial SCES-01489)`, `image=SCPH-5552`, `bios phase end=game_entry frame=138` | 13,001 | 6,222,002,697 (99.982%) | 1,144,540 (0.018%) | 52.2 us / 25,377.1 us |
| USA Original | 500..13000 (51 PNG) | exit 0, `NTSC-U (serial SCUS-94288)`, `image=SCPH-5501`, `bios phase end=game_entry frame=166` | 13,001 | 5,166,692,675 (99.977%) | 1,172,032 (0.023%) | 50.4 us / 17,977.2 us |

All runs: `OpenGL 4.5 (Core Profile) Mesa 22.3.6; llvmpipe (LLVM 15.0.6, 256 bits)`,
`present_size=960x720`, `handlers=13002`, `frames_written` equal to the PNG count,
`audio_samples` 4,226,985 (USA Rerelease), 11,081,990 (Europe PAL) and 9,188,235
(USA Original) — the same sample counts as the Windows captures. The game-thread
cost maxima sit on llvmpipe frame uploads; they are CPU software-rasterizer
stalls, not game-code cost.

### Audio comparison

| Revision | Linux peak / RMS | Windows baseline peak / RMS | Sample-exact comparison |
|---|---|---|---|
| USA Rerelease | 23,198 / 1,727.2 | 23,198 / 1,727.2 | Byte-identical WAV, SHA-256 `8a4093a0f83ea701174ce60984c82bb3741d2f322373b2e2c0d74f87219b66b0` |
| Europe PAL | 23,198 / 1,636.1 | 23,198 / 1,588.9 | Same length (11,081,990 frames, 251.29 s); differs only from 8.53 s to 149.24 s (FMV/XA window), identical afterwards |
| USA Original | 23,198 / 1,694.4 | 23,198 / 1,689.5 | Same length (9,188,235 frames, 208.35 s); differs only from 8.91 s to 117.07 s (FMV/XA window), identical afterwards |

### Frame comparison against Windows baselines

PNG captures at 960x720 were compared pixel-by-pixel with the Windows reference
captures (`runs/dist_verify` for USA Rerelease, `analysis/eur/runs/final_verify`
and `analysis/usa_orig/runs/final_verify` for the other two, captured on Windows
with an AMD Radeon RX 7900 XTX). Both sides used the same input scripts and
capture frames.

| Revision | Window compared | Frames | Pixel-identical | Max mean abs diff (/255) | Max pixels differing | Max channel diff |
|---|---|---|---|---|---|---|
| USA Rerelease | 7250..13000 (all captured frames) | 24 | 1 | 0.087 | 9.49% | 92 |
| Europe PAL | 6750..13000 (title, level select, Training Level) | 26 | 1 | 0.085 | 9.33% | 94 |
| USA Original | 7750..13000 (title, level select, Training Level) | 22 | 1 | 0.088 | 9.49% | 92 |

After the FMV window the Linux captures line up with the Windows content
frame-for-frame: title screen, "Flik's Journey" level select with `training`
selected, Training Level loading, Flik and the tutorial NPC with the `x6` sign
and HUD, and Flik running under D-pad input (also checked visually). The small
remaining pixel differences are rasterization/blending rounding between Mesa
llvmpipe and the Windows GPU driver.

In the FMV window (frames 500..6500 for Europe PAL, 500..7500 for USA Original)
the Linux run reaches FMV content and the title screen earlier than the v0.4.0
Windows baseline capture (for example Europe PAL frame 1000 already shows FMV
content on Linux while the Windows baseline is black, and frame 6250 is the
title screen on Linux while the Windows baseline is still black). The scripted
route starts after that window (Europe PAL START at 6350, USA Original START at
7500), and from frame 6500 (Europe PAL) / 7750 (USA Original) onward both
captures show the same title, level select and gameplay content, so the state
timeline exercised by the route is aligned. The Windows baseline audio matches
the Linux audio exactly from the title screen on. This timing difference was
observed against the existing v0.4.0 captures; it was not re-measured on
Windows in this round.

### Not verified on Linux

- Hardware GPU rendering (Mesa or vendor drivers), real audio devices, and
  interactive keyboard/gamepad play; all Linux runs were scripted captures under
  Xvfb + llvmpipe with dummy audio.
- Memory Card save/load, Level 1 and progress beyond the Training Level, the
  ending and two-player mode (Windows status for these is unchanged and listed in
  `README.md`).
- Other Linux distributions or glibc versions (the executables require glibc
  2.35+ and were run on Debian 12 / glibc 2.36 only); `.chd` input through
  `tools/build_linux.py` was not exercised.
- `.AppImage`: none was built; the Linux release is a `.tar.gz` of runnable
  folders.
