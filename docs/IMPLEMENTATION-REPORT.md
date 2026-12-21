# Build and verification report: USA Rerelease (v0.1.0-alpha)

> Scope: this report records the initial `SLUS-01538` verification at v0.1.0-alpha.
> Later revisions and the current state (v0.4.0-alpha, including Memory Card
> save/load) are in `README.md` and `revisions/*/NOTES.md`.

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
