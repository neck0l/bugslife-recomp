# A Bug's Life (USA Original, NTSC-U) - SCUS-94288 revision notes

Revision-specific facts for the original USA retail release of *A Bug's Life*.
The repository root remains the USA Rerelease (`SLUS-01538`); see
`revisions/README.md` for the three-revision layout and unified build wrapper.

## Disc

- Source image: `Disney-Pixar A Bug's Life (USA).chd` (v5, 483,427,945 bytes,
  SHA-256 `f4dcfe1ce99c5c279fe5432b2238235dc16f5390bbff9ac74f67697809e9a7aa`),
  read-only on the Desktop; extracted to ignored `analysis/usa_orig/`.
- Track 01: MODE2/2352, 738,285,744 bytes, 313,897 frames (313,897 x 2352), single track;
  321 files, ISO9660 volume ID `A_BUGS_LIFE`, system `PLAYSTATION`.
- Track 01 digests: MD5 `2c3861a3a568d0e8119693f2117d2e00`, SHA-1 `0bc1a29748d4bd608d076495d085e825574880d1`,
  CRC32 `607704bb`, SHA-256 `2aeafad70d12b1bd0dc63bbb106f22ced4fae070cea8eef9de4f11072e944566`.
- TOC fingerprint: `e1cd80d457e9fe5ef743e8a635b53ce6ec6cf3e352103cbe5d5bdb415696499a`.
- Serial: `SCUS-94288`; boot executable `SCUS_942.88`.
- `SYSTEM.CNF`: `BOOT = cdrom:\SCUS_942.88;1`, `TCB = 4`, `EVENT = 16`, `STACK = 801FFF00`.
- Region/video: NTSC-U. Runtime reports `disc region NTSC-U (serial SCUS-94288)` and 59.94 Hz pacing.

## Main executable

- `SCUS_942.88`: PS-X EXE, 471,040 bytes, load `0x80010000`, entry `0x8005F690`,
  text size `0x72800` (`0x80010000..0x80082800`), stack `0x801FFFF0`.
- SHA-256 `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20`,
  byte-for-byte identical to `SLUS_015.38` (USA Rerelease).
- Startup clears BSS `0x80082200..0x800B39A0`, `main` at `0x8004FA40` (identical code).
- Generated main C from the original EXE: 136 shards, 2,170 functions, 1,423 dispatch entries.

## SHA-256 comparison vs SLUS-01538

Among the main EXE and all 21 AOT images, **22 of 23 files are byte-for-byte identical**:
the main EXE, all 19 level overlays and `FMV/FMV.BIN` (plus the 4-byte `LEVEL00/LEVEL.BIN` stub).
The only differing executable image is `BITS/MEMORY.BIN`:

- Original: 36,448 bytes, SHA-256 `e3f8697223e3a1a1bdfa385d417ce87928eaff40ea3e26d1a64f6f25234d8e37`.
- Rerelease: 36,448 bytes, SHA-256 `f0f74b6489ff9a357394dc3274a0f2fa134e7b74d814bee285975b593ced67a2`.
- Exactly 5 bytes differ, at file offsets `0x67`, `0x6B`, `0x6C`, `0x6D`, `0x6E`: the
  embedded serial string at `0x64` is `BASCUS-94288` (original) vs `BASLUS-01538`
  (Rerelease). Code bytes are otherwise identical.

Whole disc: 321 files on both sides; 294 files have the same path and SHA-256;
27 files differ (the above `BITS/MEMORY.BIN`, 21 `.STR` movies, 3 `BUGXASTR/AUDIO*.XA`
streams, `LEVEL00/LEVEL3.RAW` and `SYSTEM.CNF`); no files are unique to one disc.
No lifted C or AOT variant was copied from the `SLUS-01538` build: the revision's main C
and all 21 static overlay images were generated fresh from the original `SCUS-94288` disc
(audit `original_disc_sha256` matches `2aeafad7...e944566`).

| File | Original bytes | Original SHA-256 | Rerelease bytes | Rerelease SHA-256 | Result |
|---|---:|---|---:|---|---|
| `SCUS_942.88` | 471040 | `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` | 471040 | `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` | IDENTICAL |
| `LEVEL01/LEVEL.BIN` | 1680 | `f3b1bef4db67bb10a58ace167941f6e2becc4d8303756a58b5d0ba7601df1c21` | 1680 | `f3b1bef4db67bb10a58ace167941f6e2becc4d8303756a58b5d0ba7601df1c21` | IDENTICAL |
| `LEVEL02/LEVEL.BIN` | 4032 | `6e5040d0d053ad652ba2ab655af8d2d2731b7a77b704c68a815fc2868449ffed` | 4032 | `6e5040d0d053ad652ba2ab655af8d2d2731b7a77b704c68a815fc2868449ffed` | IDENTICAL |
| `LEVEL03/LEVEL.BIN` | 5036 | `fef7bd2a72c5c293b2f164ba1ca195f45c0843c5f19e52cbfdb48fd14fbc59a1` | 5036 | `fef7bd2a72c5c293b2f164ba1ca195f45c0843c5f19e52cbfdb48fd14fbc59a1` | IDENTICAL |
| `LEVEL04/LEVEL.BIN` | 3068 | `a346b8e6a6be4f2d27f7f73cd6dba8b1a96bd079c209d844ef140e2792ffd555` | 3068 | `a346b8e6a6be4f2d27f7f73cd6dba8b1a96bd079c209d844ef140e2792ffd555` | IDENTICAL |
| `LEVEL05/LEVEL.BIN` | 2400 | `93451e022e2613d9c7259e33007000155c8a8a9e2276a008327d42e0c63eba00` | 2400 | `93451e022e2613d9c7259e33007000155c8a8a9e2276a008327d42e0c63eba00` | IDENTICAL |
| `LEVEL06/LEVEL.BIN` | 1608 | `44a914db64074b60421d27f1be844f95d12a6dc4ec5a3f411bb3173548a4d395` | 1608 | `44a914db64074b60421d27f1be844f95d12a6dc4ec5a3f411bb3173548a4d395` | IDENTICAL |
| `LEVEL07/LEVEL.BIN` | 7656 | `a19927f5130bf5c8da6777f36aa5501a99dc1363a3f9e55e5997ad712473c4f5` | 7656 | `a19927f5130bf5c8da6777f36aa5501a99dc1363a3f9e55e5997ad712473c4f5` | IDENTICAL |
| `LEVEL08/LEVEL.BIN` | 3500 | `a0c0ac1da5c3a75296f0d79428ba1155f2f5d1ede3e2dcf9ffaee03fd8d2fec5` | 3500 | `a0c0ac1da5c3a75296f0d79428ba1155f2f5d1ede3e2dcf9ffaee03fd8d2fec5` | IDENTICAL |
| `LEVEL09/LEVEL.BIN` | 5232 | `9472fddce759161a887968fe98f1ded3282a4d8a4dc8c72fb27cbcd9c341d879` | 5232 | `9472fddce759161a887968fe98f1ded3282a4d8a4dc8c72fb27cbcd9c341d879` | IDENTICAL |
| `LEVEL10/LEVEL.BIN` | 2080 | `3bd80ee77b5ec1e12b458d330450c3963177e15470bc249f7a12fc071d8db928` | 2080 | `3bd80ee77b5ec1e12b458d330450c3963177e15470bc249f7a12fc071d8db928` | IDENTICAL |
| `LEVEL01/LEVEL1.BIN` | 2700 | `43c80f86eef71a3b51bef593889cfc1a3ef5a766c2eb1fd168b01db570073fd6` | 2700 | `43c80f86eef71a3b51bef593889cfc1a3ef5a766c2eb1fd168b01db570073fd6` | IDENTICAL |
| `LEVEL02/LEVEL1.BIN` | 4272 | `71a77ba1f7a0e985f8c5208318eaff7f6054dbf64f22981b5590160c77af97b1` | 4272 | `71a77ba1f7a0e985f8c5208318eaff7f6054dbf64f22981b5590160c77af97b1` | IDENTICAL |
| `LEVEL03/LEVEL1.BIN` | 3184 | `24adb413e88885b1614995e241da9961df1dc5e0f81ba5f820c32765918c04c9` | 3184 | `24adb413e88885b1614995e241da9961df1dc5e0f81ba5f820c32765918c04c9` | IDENTICAL |
| `LEVEL04/LEVEL1.BIN` | 4924 | `816667f0ba7ae2b602cc39da7c0b3b4020d1a231651d5b90e6374c66c34f39e6` | 4924 | `816667f0ba7ae2b602cc39da7c0b3b4020d1a231651d5b90e6374c66c34f39e6` | IDENTICAL |
| `LEVEL05/LEVEL1.BIN` | 4672 | `03b7bc62eae3416421f8fbea634efe28e5940b8496d1a0b0ef42dfb0d90607f2` | 4672 | `03b7bc62eae3416421f8fbea634efe28e5940b8496d1a0b0ef42dfb0d90607f2` | IDENTICAL |
| `LEVEL06/LEVEL1.BIN` | 1820 | `4ea72fd6caaddb287d8eef2086c3b66a74191b6c36ddbeb7feaa1fbf5c8db172` | 1820 | `4ea72fd6caaddb287d8eef2086c3b66a74191b6c36ddbeb7feaa1fbf5c8db172` | IDENTICAL |
| `LEVEL07/LEVEL1.BIN` | 4336 | `08272231b91320ebaa6b0a6b91ac50d1d160640769655a318fde86f889040521` | 4336 | `08272231b91320ebaa6b0a6b91ac50d1d160640769655a318fde86f889040521` | IDENTICAL |
| `LEVEL08/LEVEL1.BIN` | 4064 | `506abc378359b61c2975b7f829becb32a6c632bf2cf8d55f0bb5146d139db605` | 4064 | `506abc378359b61c2975b7f829becb32a6c632bf2cf8d55f0bb5146d139db605` | IDENTICAL |
| `LEVEL09/LEVEL1.BIN` | 532 | `f38922e876f98d44e483458565a093e37ec97369f121da04d39650958b4f4f88` | 532 | `f38922e876f98d44e483458565a093e37ec97369f121da04d39650958b4f4f88` | IDENTICAL |
| `BITS/MEMORY.BIN` | 36448 | `e3f8697223e3a1a1bdfa385d417ce87928eaff40ea3e26d1a64f6f25234d8e37` | 36448 | `f0f74b6489ff9a357394dc3274a0f2fa134e7b74d814bee285975b593ced67a2` | DIFF |
| `FMV/FMV.BIN` | 509800 | `a2ba85b4404f55e5b99189513e10959d2c8b99c9ba5c1f5aadcdbc26633f9fc9` | 509800 | `a2ba85b4404f55e5b99189513e10959d2c8b99c9ba5c1f5aadcdbc26633f9fc9` | IDENTICAL |
| `LEVEL00/LEVEL.BIN` | 4 | `fb5e512425fc9449316ec95969ebe71e2d576dbab833d61e2a5b9330fd70ee02` | 4 | `fb5e512425fc9449316ec95969ebe71e2d576dbab833d61e2a5b9330fd70ee02` | IDENTICAL |

## Overlay layout and AOT profile

### Level overlays at `0x800B39A0`

- Loader at `0x8003D620`; file-load helper `0x80046330`; jump table `0x8001AFF8` (20 entries);
  handlers `0x8003D664..0x8003D794`; `sltiu v0,s0,0x14` at `0x8003D640`.
- Entry offsets `+0x04`, `+0x18`, `+0x28` or `+0x3C`; `LEVEL00/LEVEL.BIN` is a 4-byte stub.

| File | Id | Size | Entry | Entry VA | SHA-256 (original) |
|---|---:|---:|---|---|---|
| `LEVEL01/LEVEL.BIN` | 5 | 1680 | `+0x04` | `0x800B39A4` | `f3b1bef4db67bb10a58ace167941f6e2becc4d8303756a58b5d0ba7601df1c21` |
| `LEVEL02/LEVEL.BIN` | 6 | 4032 | `+0x04` | `0x800B39A4` | `6e5040d0d053ad652ba2ab655af8d2d2731b7a77b704c68a815fc2868449ffed` |
| `LEVEL03/LEVEL.BIN` | 7 | 5036 | `+0x04` | `0x800B39A4` | `fef7bd2a72c5c293b2f164ba1ca195f45c0843c5f19e52cbfdb48fd14fbc59a1` |
| `LEVEL04/LEVEL.BIN` | 8 | 3068 | `+0x18` | `0x800B39B8` | `a346b8e6a6be4f2d27f7f73cd6dba8b1a96bd079c209d844ef140e2792ffd555` |
| `LEVEL05/LEVEL.BIN` | 9 | 2400 | `+0x28` | `0x800B39C8` | `93451e022e2613d9c7259e33007000155c8a8a9e2276a008327d42e0c63eba00` |
| `LEVEL06/LEVEL.BIN` | 10 | 1608 | `+0x04` | `0x800B39A4` | `44a914db64074b60421d27f1be844f95d12a6dc4ec5a3f411bb3173548a4d395` |
| `LEVEL07/LEVEL.BIN` | 11 | 7656 | `+0x28` | `0x800B39C8` | `a19927f5130bf5c8da6777f36aa5501a99dc1363a3f9e55e5997ad712473c4f5` |
| `LEVEL08/LEVEL.BIN` | 12 | 3500 | `+0x04` | `0x800B39A4` | `a0c0ac1da5c3a75296f0d79428ba1155f2f5d1ede3e2dcf9ffaee03fd8d2fec5` |
| `LEVEL09/LEVEL.BIN` | 13 | 5232 | `+0x04` | `0x800B39A4` | `9472fddce759161a887968fe98f1ded3282a4d8a4dc8c72fb27cbcd9c341d879` |
| `LEVEL10/LEVEL.BIN` | 14 | 2080 | `+0x04` | `0x800B39A4` | `3bd80ee77b5ec1e12b458d330450c3963177e15470bc249f7a12fc071d8db928` |
| `LEVEL01/LEVEL1.BIN` | 15 | 2700 | `+0x04` | `0x800B39A4` | `43c80f86eef71a3b51bef593889cfc1a3ef5a766c2eb1fd168b01db570073fd6` |
| `LEVEL02/LEVEL1.BIN` | 16 | 4272 | `+0x28` | `0x800B39C8` | `71a77ba1f7a0e985f8c5208318eaff7f6054dbf64f22981b5590160c77af97b1` |
| `LEVEL03/LEVEL1.BIN` | 17 | 3184 | `+0x04` | `0x800B39A4` | `24adb413e88885b1614995e241da9961df1dc5e0f81ba5f820c32765918c04c9` |
| `LEVEL04/LEVEL1.BIN` | 18 | 4924 | `+0x04` | `0x800B39A4` | `816667f0ba7ae2b602cc39da7c0b3b4020d1a231651d5b90e6374c66c34f39e6` |
| `LEVEL05/LEVEL1.BIN` | 19 | 4672 | `+0x18` | `0x800B39B8` | `03b7bc62eae3416421f8fbea634efe28e5940b8496d1a0b0ef42dfb0d90607f2` |
| `LEVEL06/LEVEL1.BIN` | 20 | 1820 | `+0x04` | `0x800B39A4` | `4ea72fd6caaddb287d8eef2086c3b66a74191b6c36ddbeb7feaa1fbf5c8db172` |
| `LEVEL07/LEVEL1.BIN` | 21 | 4336 | `+0x3C` | `0x800B39DC` | `08272231b91320ebaa6b0a6b91ac50d1d160640769655a318fde86f889040521` |
| `LEVEL08/LEVEL1.BIN` | 22 | 4064 | `+0x04` | `0x800B39A4` | `506abc378359b61c2975b7f829becb32a6c632bf2cf8d55f0bb5146d139db605` |
| `LEVEL09/LEVEL1.BIN` | 23 | 532 | `+0x04` | `0x800B39A4` | `f38922e876f98d44e483458565a093e37ec97369f121da04d39650958b4f4f88` |

### Slot 2 at `0x800B5788`: `BITS/MEMORY.BIN` and `FMV/FMV.BIN`

- `BITS/MEMORY.BIN` (36,448 bytes, owner id 26): entries `0x800B5BA8` (+0x420),
  `0x800B96E4` (+0x3F5C), `0x800BD518` (+0x7D90).
  SHA-256 `e3f8697223e3a1a1bdfa385d417ce87928eaff40ea3e26d1a64f6f25234d8e37`.
- `FMV/FMV.BIN` (509,800 bytes, owner id 25): entries `0x800B6250` (+0xAC8),
  `0x800B9A14` (+0x428C), `0x800B9A28` (+0x42A0); identical to `SLUS-01538`.
  SHA-256 `a2ba85b4404f55e5b99189513e10959d2c8b99c9ba5c1f5aadcdbc26633f9fc9`.
- Profile: `aot/overlays.json` (`psxrecomp AOT methods v1`, game id `SCUS-94288`,
  disc SHA-1 pin `0bc1a297...`, 21 images, 21 records, `strict_bounds`, 23 word checks).
- Static audit from the original disc: 4,317 variants in 22 files (`overlays_static.c` +
  21 units, 19,233,774 bytes), all guards match original input bytes; `BITS/MEMORY.BIN`
  compiles 1,535 native entries / guarded variants from the original 36,448-byte image.
- Seeds: `seeds/ghidra_funcs.txt` (543 first-pass JAL targets from `SCUS_942.88`).

## BIOS and OpenBIOS check

- OpenBIOS stall: `FMV/FMV.BIN` is identical to `SLUS-01538` and calls the PSY-Q
  `free()` wrapper at `0x8005F7CC` from `0x800B74C0` (`jal 0x8005F7CC`, BIOS `A0(0x34)`).
  A capture-mode run with `--bios openbios.bin` freezes black after the Disney Interactive
  logo (frames unchanged from about frame 2250 through frame 4200), the same OpenBIOS
  allocator stall as `SLUS-01538`.
- Retail USA SCPH-5501 works cleanly: `bios_stems = ["OpenBIOS", "SCPH5501"]`,
  built with `-DPSXRECOMP_BIOS_SCPH5501_IMAGE=.../bios/scph5501.bin` (SHA-256
  `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef`). Runtime log:
  `image=SCPH-5501`, `bios_backend=HLE (LLE fallback)  bios_boot=HLE (shell skipped)`.

## Build and verification

- Release build: `CMAKE_BUILD_TYPE=Release`, `PSX_BUILD_MODE=release`, `-O3 -DNDEBUG`,
  PGO off, version `0.3.0-alpha`. Executable 30,460,416 bytes, SHA-256
  `3385d623a1eb14ad2ec872fe81b3d0c71d658d8e77d657e8f43e9e3f525b9296`.
- Staged to ignored `dist_usa_orig/` (exe SHA-256 matches the build); `dist/` and
  `dist_eur/` were left untouched.
- Capture-mode verification (`analysis/usa_orig/runs/final_verify`, hidden presenter, 13,000 frames):
  - timeline: Sony Computer Entertainment America Presents -> Disney Interactive /
    Traveller's Tales logos and intro FMV (including "a bug's life" card) -> title screen
    "Press START button" at frame ~7500 -> START (7500) -> Flik's Journey level select
    7750-8750 -> CROSS (8900) -> Training Level loading/start screen 9250-11000 ->
    CROSS (11200) -> gameplay from 11500 -> D-pad movement 12000-12400, Flik running
    with camera follow through 13000.
  - guest instructions: native 5,161,275,972 (99.977%), interpreted 1,193,692 (0.023%),
    missed 1,193,692; 13,001 VBlank rows; game-thread cost mean 18.0 us, max 174.3 us.
  - audio WAV: 36,752,984 bytes, 208.35 s, 44.1 kHz 16-bit stereo, peak 23,198,
    RMS 1,689.5 (non-silent; 12,140,428/18,376,470 nonzero samples).
  - 51 captured PNGs (frames 500..13000 every 250), `script.txt`, `out.log`, `err.log`.
- Differences vs `SLUS-01538`: same NTSC-U 59.94 Hz video standard, same main EXE code,
  all level overlays and FMV identical; only `BITS/MEMORY.BIN` differs by its serial string.
  Runtime game entry is frame 166 vs 163 for `SLUS-01538`; the same scripted route timings
  worked, and the release executable hash differs because of the revision config/title/diagnostics id.
- OpenBIOS stall capture: `analysis/usa_orig/runs/openbios_check`.
- Unified wrapper: `tools/build.ps1 -Disc <SCUS-94288 cue> -Bios <scph5501.bin>` detects
  `SCUS-94288` (USA Original) and builds/stages ignored `dist_usa_orig/`.
