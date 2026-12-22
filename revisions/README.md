# Disc revisions

The repository root is the default `SLUS-01538` (USA Rerelease) psxrecomp project.
Additional disc revisions live in self-contained subprojects under `revisions/<serial>/`.

## Unified build wrapper (recommended)

End users do not need to pick a revision folder. Pass the disc and matching retail
BIOS to `tools\build.ps1`; it reads `SYSTEM.CNF` from the disc, chooses the revision,
verifies the BIOS hash, builds the release executable and stages the runnable folder
(`dist\` for `SLUS-01538`, `dist_eur\` for `SCES-01489`, `dist_usa_orig\` for `SCUS-94288`):

```powershell
powershell -ExecutionPolicy Bypass -File tools\build.ps1 `
  -Disc C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin

powershell -ExecutionPolicy Bypass -File tools\build.ps1 `
  -Disc C:\path\to\ABugsLifeEur.cue -Bios C:\path\to\scph5502.bin

powershell -ExecutionPolicy Bypass -File tools\build.ps1 `
  -Disc C:\path\to\ABugsLifeOrig.cue -Bios C:\path\to\scph5501.bin
```

`psxrecomp` builds a separate executable per disc revision (each has its own static
MIPS code, AOT overlay shard and BIOS backend), so the wrapper selects the matching
build instead of combining revisions in one binary. The manual commands below remain
available for development and for adding future revisions.

## Linux (v0.5.0-alpha)

On Linux x86_64 the same three revisions are built with `tools/build_linux.py`
(GCC 12+ or Clang 16+, system cmake/ninja, Python 3.11+). It performs the same
detection, BIOS SHA-256 check, disc preparation, release build and staging, and
creates the `revisions/<rev>/psxrecomp` symlink automatically:

```bash
python3 tools/build_linux.py --disc /path/ABugsLife.cue    --bios /path/scph5501.bin   # -> dist/
python3 tools/build_linux.py --disc /path/ABugsLifeEur.cue --bios /path/scph5502.bin   # -> dist_eur/
python3 tools/build_linux.py --disc /path/ABugsLifeOrig.cue --bios /path/scph5501.bin  # -> dist_usa_orig/
```

The staged folders contain the ELF `BugsLifeRecomp` (no `.exe`, no DLLs), the same
`game.toml`/`settings.toml`/`bios/`/`mods/`/`saves/` layout, `input.ini`,
`keybinds.ini` and `README.txt`. To produce the combined portable release archive
(`usa-rerelease/`, `eur-pal/`, `usa-original/`, each with `run.sh`):

```bash
python3 tools/package_linux.py \
  --usa-rerelease /path/ABugsLife.cue /path/scph5501.bin \
  --eur-pal /path/ABugsLifeEur.cue /path/scph5502.bin \
  --usa-original /path/ABugsLifeOrig.cue /path/scph5501.bin \
  --jobs 8 --out dist_release/BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz
```

`tools/verify_linux.sh` replays the scripted capture route (title -> level select ->
Training Level gameplay) against a staged folder under Xvfb + Mesa llvmpipe. The
Windows `tools\build.ps1` and `tools\stage_dist.ps1` are unchanged; the manual
Windows commands below still apply.

## Layout

```text
revisions/<serial>/
  game.toml                 game config: serial, EXE, disc digests, seeds, BIOS profile
  title.toml                title manifest: executable, window title, static overlays, BIOS stems
  CMakeLists.txt            build entry pointing at the shared psxrecomp/recomp-ui
  aot/overlays.json         AOT overlay profile for this disc revision
  seeds/ghidra_funcs.txt    first-pass main-EXE JAL target seeds
  mods/preloaded/...        diagnostics catalog package for this serial
  runtime-README.txt        notes staged beside the executable
  NOTES.md                  disc, EXE, overlay, BIOS and hash facts for the revision
```

Shared code stays at the repository root: `psxrecomp/`, `recomp-ui/`, `toolchain/`,
`config/`, `VERSION` and `tools/`. Each revision keeps its working disc, build tree,
generated C, cache and saves in ignored directories (`disc/`, `build/`, `.cache/`,
`saves/`, `logs/`).

## Revisions

| Location | Serial | Region | Retail BIOS | Notes |
|---|---|---|---|---|
| repository root | `SLUS-01538` | USA Rerelease | `SCPH5501` (`bios/scph5501.bin`) | Existing default, unchanged |
| `revisions/sces-01489/` | `SCES-01489` | Europe (PAL) | `SCPH5552` (`bios/scph5502.bin`) | See `revisions/sces-01489/NOTES.md` |
| `revisions/scus-94288/` | `SCUS-94288` | USA Original | `SCPH5501` (`bios/scph5501.bin`) | See `revisions/scus-94288/NOTES.md` |

## Shared engine link

A revision directory is its own psxrecomp project root, so it needs a local, ignored
link to the shared engine. This lets `psxrecomp-game` and `compile_overlays.py`
discover the BIOS profile and keeps generated files inside the revision's `build/`.

```powershell
# Windows junction (no admin required), once per revision
New-Item -ItemType Junction -Path revisions\sces-01489\psxrecomp -Target psxrecomp
# cmd.exe equivalent: mklink /J revisions\sces-01489\psxrecomp psxrecomp
# POSIX: ln -s ../../psxrecomp revisions/sces-01489/psxrecomp
```

`revisions/*/psxrecomp/` is ignored by Git. `tools/build_linux.py` creates the
POSIX symlink itself when it is missing.

## Build and stage SCES-01489 (Europe PAL)

You need the extracted toolchain (`toolchain\cmake-clang-v1`), your own legal
`SCES-01489` cue/bin dump inside the ignored `revisions\sces-01489\disc\` working
folder, and your own PAL `scph5502.bin` (SCPH-5552, SHA-256
`1faaa18fa820a0225e488d9f086296b8e6c46df739666093987ff7d8fd352c09`).
No game or BIOS files are tracked by Git.

```powershell
New-Item -ItemType Directory -Force bios | Out-Null
Copy-Item C:\path\to\scph5502.bin bios\scph5502.bin

# 1. Normalize the EUR dump into ignored revisions\sces-01489\disc\ (verifies known hashes)
python psxrecomp\tools\prepare_disc.py --config revisions\sces-01489\game.toml `
  --project-root revisions\sces-01489 C:\path\to\ABugsLifeEur.cue

# 2. Point at the shared toolchain
$env:PSXRECOMP_TOOLCHAIN_DIR = "C:\path\to\cmake-clang-v1"
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# 3. Emit EUR C + static overlays and build the Release executable
python psxrecomp\tools\title.py build --project-root revisions\sces-01489 --manifest title.toml `
  --mode release --disc revisions\sces-01489\disc\ABugsLifeEur.cue --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5552_IMAGE=C:/path/to/bios/scph5502.bin `
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON

# 4. Stage ignored dist_eur\ (dist\ stays untouched)
powershell -ExecutionPolicy Bypass -File tools\stage_dist.ps1 `
  -DiscCue revisions\sces-01489\disc\ABugsLifeEur.cue `
  -Bios bios\scph5502.bin -BiosFileName scph5502.bin -BiosStem "SCPH-5552" `
  -BuildDir revisions\sces-01489\build\release -OutDir dist_eur `
  -ReadmeSource revisions\sces-01489\runtime-README.txt
```

`PSX_SHELLWIN_INTERP=ON` is required for the `SCPH5552` profile, which ships kernel
seeds only (no EU shell seed corpus).

The `SLUS-01538` staging command is unchanged; defaults still read `build\release`
and write `dist\` with `scph5501.bin`:

```powershell
powershell -ExecutionPolicy Bypass -File tools\stage_dist.ps1 `
  -DiscCue C:\path\to\ABugsLife.cue -Bios bios\scph5501.bin
```

## Build and stage SCUS-94288 (USA Original, manual)

Use the same steps as EUR with the USA Original paths, the retail USA `scph5501.bin`
(SCPH-5501, SHA-256 `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef`),
and no `PSX_SHELLWIN_INTERP` flag:

```powershell
python psxrecomp\tools\prepare_disc.py --config revisions\scus-94288\game.toml `
  --project-root revisions\scus-94288 C:\path\to\ABugsLifeOrig.cue

python psxrecomp\tools\title.py build --project-root revisions\scus-94288 --manifest title.toml `
  --mode release --disc revisions\scus-94288\disc\ABugsLifeOrig.cue --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/bios/scph5501.bin

powershell -ExecutionPolicy Bypass -File tools\stage_dist.ps1 `
  -DiscCue revisions\scus-94288\disc\ABugsLifeOrig.cue `
  -Bios bios\scph5501.bin -BiosFileName scph5501.bin -BiosStem "SCPH-5501" `
  -BuildDir revisions\scus-94288\build\release -OutDir dist_usa_orig `
  -ReadmeSource revisions\scus-94288\runtime-README.txt
```

## Adding a future revision

1. Copy an existing revision directory under `revisions/<new-serial>/` and update
   `game.toml`, `title.toml`, the mod manifest, `runtime-README.txt` and `NOTES.md`.
2. Create the local `psxrecomp` junction/symlink and run `prepare_disc.py` on the new dump.
3. Generate the new `seeds/ghidra_funcs.txt` and `aot/overlays.json` from that dump.
4. Compare every disc EXE and overlay by SHA-256 against existing revisions. A lifted C
   file or AOT variant may be reused only when the binary is byte-for-byte identical;
   lift and compile every differing image from the new disc.
5. Build and stage into a separate ignored output folder and add the revision to
   `tools/build.ps1`.
