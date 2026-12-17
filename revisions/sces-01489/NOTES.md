# A Bug's Life (Europe, PAL) - SCES-01489 revision notes

Revision-specific facts for the European retail release of *A Bug's Life*.
The default repository root remains the USA Rerelease (`SLUS-01538`); see
`revisions/README.md` for the multi-revision layout and build commands.

## Disc

- Source dump: `Disney-Pixar A Bug's Life (Europe).cue/.bin`, single MODE2/2352 track.
- Data track 01: 738,299,856 bytes, 313,903 sectors (volume ID `A_BUGS_LIFE`, system `PLAYSTATION`), 321 files.
- Track 01 digests: MD5 `c66c7352d05da882d68b1d1b2ec9f085`, SHA-1 `c3c320d234aa256efdba55c23479858163a5ee51`,
  CRC32 `51f4c8b8`, SHA-256 `d2b5f0490d6fdb8b6559d5efd165ba7bef3aaf2323a65dcb66cdca541a61fc78`.
- Boot executable: `SCES_014.89` (serial `SCES-01489`), 471,040 bytes.
- `SYSTEM.CNF`: `BOOT = cdrom:\SCES_014.89;1`, `TCB = 4`, `EVENT = 16`, `STACK = 801FFF00`.
- Region/video: PAL. Runtime detection reports `disc region PAL (serial SCES-01489)` and
  `guest video standard PAL: pacing 49.75 Hz` (20.1018 ms/frame).

## Main executable

- PS-X EXE header: load address `0x80010000`, entry PC `0x8005F730`, text size `0x72800`
  (`0x80010000`..`0x80082800`), stack `0x801FFFF0`.
- SHA-256 `b8c941c954b7842e8e43f9ddecb2dcf5a297423a788cba49a034cb090de43e08`
  (USA Rerelease `SLUS_015.38` is `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20`; different).
- Startup at `0x8005F730` clears BSS `0x800822A0`..`0x800B3A40` (+0xA0 vs USA),
  sets `$gp = 0x80081E38`, calls `0x80065F8C`, then `main` at `0x8004FABC`.
- Recompiled main C: 136 shards, 2,175 functions, 1,428 dispatch entries
  (USA Rerelease: 136 shards, 2,170 functions, 1,423 dispatch entries).
- Every EUR main/overlay hash differs from `SLUS-01538`; the only identical binary is
  `LEVEL00/LEVEL.BIN`, a 4-byte module-id stub with no code. No lifted C or AOT variant
  from the USA build was reused.

## Overlay layout and AOT profile

### Level overlays at `0x800B3A40`

- Loader at `0x8003D6A8`; file-load helper `0x800463AC`; dispatch table `0x8001AFF8`
  (20 entries); handlers `0x8003D6EC`..`0x8003D81C`; `sltiu v0,s0,0x14` at `0x8003D6C8`.
- Base is `0x800B3A40` (USA: `0x800B39A0`, +0xA0).

| File | Id | Size | Entry | Entry VA | SHA-256 (EUR) |
|---|---:|---:|---|---|---|
| `LEVEL01/LEVEL.BIN` | 5 | 1680 | `+0x04` | `0x800B3A44` | `ffdbf748117ee8d6807765c8de9ccaae1d4744b8dc99a6412d9b7bc83896e260` |
| `LEVEL02/LEVEL.BIN` | 6 | 3984 | `+0x04` | `0x800B3A44` | `bbce75cc520bbbde04f05d7bc303e3e7d251b2c2c803642eefed706a85cec4f3` |
| `LEVEL03/LEVEL.BIN` | 7 | 5036 | `+0x04` | `0x800B3A44` | `ff1ca9cd6710ec2992529171717a877b73eee41331740287a1c092bcfc4d63fa` |
| `LEVEL04/LEVEL.BIN` | 8 | 3068 | `+0x18` | `0x800B3A58` | `11aadb35c9e76e2f9f08ef22a128f1556a24913c51eaccf16698aec49fb601dd` |
| `LEVEL05/LEVEL.BIN` | 9 | 2400 | `+0x28` | `0x800B3A68` | `15a99f0eb93c3da193ac1cadfe94dd5014b1fc753bd3e323e9d44eb13c546d56` |
| `LEVEL06/LEVEL.BIN` | 10 | 1608 | `+0x04` | `0x800B3A44` | `a0ef3eaf9ac4f939479975d25e539a9d645280448894c702d202890526675d2d` |
| `LEVEL07/LEVEL.BIN` | 11 | 7656 | `+0x28` | `0x800B3A68` | `39948759e6f3586f045cc554576f4b5ab762ba1d634e962b2a58f3cdd39a5b48` |
| `LEVEL08/LEVEL.BIN` | 12 | 3500 | `+0x04` | `0x800B3A44` | `bf754a638879b781d482589ebd5e2be634f2269e51edb17d62a8268e43992baf` |
| `LEVEL09/LEVEL.BIN` | 13 | 5232 | `+0x04` | `0x800B3A44` | `d8a374fb1f25fdce65565a0b37e488b3cff6bc234a6368f63806a29156d3d689` |
| `LEVEL10/LEVEL.BIN` | 14 | 2080 | `+0x04` | `0x800B3A44` | `bff974a7b5b31e05f585d9f8e5954376d77c5e93068da487f06246a7a878f543` |
| `LEVEL01/LEVEL1.BIN` | 15 | 2700 | `+0x04` | `0x800B3A44` | `273a1b09e8781f8fcf7e620585a73f7ea5be4b8ba0cafb961837845ae44c859e` |
| `LEVEL02/LEVEL1.BIN` | 16 | 4272 | `+0x28` | `0x800B3A68` | `1f23d15d04d901ebf832ab9eb6f076ac77a99ea189818747de23aea955cece19` |
| `LEVEL03/LEVEL1.BIN` | 17 | 3184 | `+0x04` | `0x800B3A44` | `91846c8726cb1c3197651b5ec05bd4e3380972d50a29a41bdadd6e6cf7bca599` |
| `LEVEL04/LEVEL1.BIN` | 18 | 4988 | `+0x04` | `0x800B3A44` | `d4eefa16097be62edf405c957f485eb81da52102b9ef321b6cdbcc3a5f02445d` |
| `LEVEL05/LEVEL1.BIN` | 19 | 4672 | `+0x18` | `0x800B3A58` | `28d6e504020229f283ae87359eea4fc2227bdac34698c49144eb421b4aeb51b9` |
| `LEVEL06/LEVEL1.BIN` | 20 | 1828 | `+0x04` | `0x800B3A44` | `ba7801c3b0180abd2de3aefd4dc7c34707c0c14bdcbf7e9d884744edea3ef879` |
| `LEVEL07/LEVEL1.BIN` | 21 | 4336 | `+0x3C` | `0x800B3A7C` | `955aa8fe738b4e37aa3740b97316357cc761498642abf0f4a75e0158575e9445` |
| `LEVEL08/LEVEL1.BIN` | 22 | 4092 | `+0x04` | `0x800B3A44` | `d507adf128857678e8682521a18ffa7de6af7902d83e87f23defb168fb9691c6` |
| `LEVEL09/LEVEL1.BIN` | 23 | 532 | `+0x04` | `0x800B3A44` | `43062f6e1db751471a1ebe93e4c57c72317db986d3ef8d9fa1eef5cbc30ad6c9` |

### Slot 2 at `0x800B5828`: `BITS/MEMORY.BIN` and `FMV/FMV.BIN`

- Base `0x800B5828` (USA: `0x800B5788`, +0xA0). Loaders: `0x8003D388`, `0x8003E878`,
  `0x8003F5F4`, `0x8003F648`; file-load helper `0x800463AC`.
- `BITS/MEMORY.BIN` (36,512 B, owner id 26): entries `0x800B5C48` (+0x420),
  `0x800B9794` (+0x3F6C), `0x800BD5F8` (+0x7DD0).
  SHA-256 `980ba3d811ce67789982a668769084cf0a2f173329655da08f69e3b85aa5621f`.
- `FMV/FMV.BIN` (509,816 B, owner id 25): entries `0x800B62F8` (+0xAD0),
  `0x800B9AC4` (+0x429C), `0x800B9AD8` (+0x42B0).
  SHA-256 `2fc969b5664eda3544ade33f03fa3209c7c1afc6699b972189afd0a774614d59`.
- `LEVEL00/LEVEL.BIN` is the same 4-byte stub as USA (`fb5e512425fc9449316ec95969ebe71e2d576dbab833d61e2a5b9330fd70ee02`)
  and is not an AOT image.

### Profile and static results

- Profile: `aot/overlays.json` (`psxrecomp AOT methods v1`, game id `SCES-01489`,
  disc SHA-1 pin, 21 images, 21 expected records, `strict_bounds`, 23 word checks).
- Images: 19 level overlays at `0x800B3A40` + `BITS/MEMORY.BIN` and `FMV/FMV.BIN` at `0x800B5828`.
- Static AOT audit: 4,319 variants in 22 files (`overlays_static.c` + 21 units),
  all guards match known input bytes; output `build/generated/game/overlays_static*.c`.
- Seeds: `seeds/ghidra_funcs.txt` (544 first-pass JAL targets from `SCES_014.89`).

## BIOS check

- OpenBIOS stall: EUR has the same PSY-Q `free()` wrapper at `0x8005F86C`
  (`addiu t2, 0xa0; jr t2; addiu t1, 0x34`), called from `FMV/FMV.BIN` at
  `0x800B7570`, `0x800B7580`, `0x800B7590`, `0x800B75A0`.
  A capture-mode run with `--bios openbios.bin` freezes black right after the
  Disney Interactive logo (frame ~1750-2000; frames unchanged through frame 4200),
  the same allocator stall seen in `SLUS-01538` after `DLOGO.STR`.
- Matching PAL retail BIOS is available read-only at
  `G:\duckstation-windows-x64-release\bios\scph5502.bin`: 524,288 bytes,
  SHA-256 `1faaa18fa820a0225e488d9f086296b8e6c46df739666093987ff7d8fd352c09`
  (MD5 `32736f17079d0b2b7024407c39bd3050`, CRC32 `D786F0B9`). This matches
  `psxrecomp/bios/SCPH5552.toml` (Sony SCPH-5552 Europe v3.0 01/06/97).
- The EUR revision links `bios_stems = ["OpenBIOS", "SCPH5552"]`; the retail image
  is passed at build time through `-DPSXRECOMP_BIOS_SCPH5552_IMAGE=...` and copied
  locally to ignored `bios/scph5502.bin`. Runtime log confirms `image=SCPH-5552`,
  `bios_backend=HLE (LLE fallback)  bios_boot=HLE (shell skipped)`.
- `PSX_SHELLWIN_INTERP=ON` is set for this revision because the SCPH5552 profile
  carries kernel seeds only (no EU shell seed corpus). No PAL BIOS is missing and
  `scph5501.bin` is not needed for EUR.

## Build and verification

- Release build: `CMAKE_BUILD_TYPE=Release`, `PSX_BUILD_MODE=release`, `-O3 -DNDEBUG`,
  PGO off, version `0.2.0-alpha`. Executable 30,452,224 bytes, SHA-256
  `5b0994c5f8103c8d7f555b9533e2625133d5bb5dd8b681f1086715d7bdaac6bd`.
- Staged to ignored `dist_eur/` (exe SHA-256 matches the build).
- Capture-mode verification (`analysis/eur/runs/final_verify`, hidden presenter, 13,000 frames):
  - timeline: Sony/Disney/Traveller's Tales logos and intro FMV -> title screen at
    frame 6250 -> START (6350) -> Flik's Journey level select 6750-7750 -> CROSS (7900)
    -> Training Level loading/start screen 8250-10000 -> CROSS (10200) -> gameplay
    from 10500 -> D-pad movement 11000-11400, Flik running and camera following.
  - guest instructions: native 6,171,814,695 (99.979%), interpreted 1,311,976 (0.021%),
    missed 1,311,976; 13,001 VBlank rows; game-thread cost mean 18.3 us, max 182.6 us.
  - audio WAV: 44,328,004 bytes, 251.29 s, 44.1 kHz 16-bit stereo, peak 23,198,
    RMS 1,588.9 (non-silent; 13,118,018/22,163,980 nonzero samples).
  - 51 captured PNGs (frames 500..13000 every 250), `script.txt`, `out.log`, `err.log`.
- Separate boot capture (`analysis/eur/runs/boot`, 9,000 frames): native 4,282,217,860
  (99.975%), interpreted 1,066,648 (0.025%).
- OpenBIOS stall capture: `analysis/eur/runs/openbios_check`.

## Binary hash comparison vs SLUS-01538

| File | EUR bytes | EUR SHA-256 | USA bytes | USA SHA-256 | Match |
|---|---:|---|---:|---|---|
| `SCES_014.89` | 471040 | `b8c941c954b7842e8e43f9ddecb2dcf5a297423a788cba49a034cb090de43e08` | 471040 | `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20` | DIFF |
| `LEVEL01/LEVEL.BIN` | 1680 | `ffdbf748117ee8d6807765c8de9ccaae1d4744b8dc99a6412d9b7bc83896e260` | 1680 | `f3b1bef4db67bb10a58ace167941f6e2becc4d8303756a58b5d0ba7601df1c21` | DIFF |
| `LEVEL02/LEVEL.BIN` | 3984 | `bbce75cc520bbbde04f05d7bc303e3e7d251b2c2c803642eefed706a85cec4f3` | 4032 | `6e5040d0d053ad652ba2ab655af8d2d2731b7a77b704c68a815fc2868449ffed` | DIFF |
| `LEVEL03/LEVEL.BIN` | 5036 | `ff1ca9cd6710ec2992529171717a877b73eee41331740287a1c092bcfc4d63fa` | 5036 | `fef7bd2a72c5c293b2f164ba1ca195f45c0843c5f19e52cbfdb48fd14fbc59a1` | DIFF |
| `LEVEL04/LEVEL.BIN` | 3068 | `11aadb35c9e76e2f9f08ef22a128f1556a24913c51eaccf16698aec49fb601dd` | 3068 | `a346b8e6a6be4f2d27f7f73cd6dba8b1a96bd079c209d844ef140e2792ffd555` | DIFF |
| `LEVEL05/LEVEL.BIN` | 2400 | `15a99f0eb93c3da193ac1cadfe94dd5014b1fc753bd3e323e9d44eb13c546d56` | 2400 | `93451e022e2613d9c7259e33007000155c8a8a9e2276a008327d42e0c63eba00` | DIFF |
| `LEVEL06/LEVEL.BIN` | 1608 | `a0ef3eaf9ac4f939479975d25e539a9d645280448894c702d202890526675d2d` | 1608 | `44a914db64074b60421d27f1be844f95d12a6dc4ec5a3f411bb3173548a4d395` | DIFF |
| `LEVEL07/LEVEL.BIN` | 7656 | `39948759e6f3586f045cc554576f4b5ab762ba1d634e962b2a58f3cdd39a5b48` | 7656 | `a19927f5130bf5c8da6777f36aa5501a99dc1363a3f9e55e5997ad712473c4f5` | DIFF |
| `LEVEL08/LEVEL.BIN` | 3500 | `bf754a638879b781d482589ebd5e2be634f2269e51edb17d62a8268e43992baf` | 3500 | `a0c0ac1da5c3a75296f0d79428ba1155f2f5d1ede3e2dcf9ffaee03fd8d2fec5` | DIFF |
| `LEVEL09/LEVEL.BIN` | 5232 | `d8a374fb1f25fdce65565a0b37e488b3cff6bc234a6368f63806a29156d3d689` | 5232 | `9472fddce759161a887968fe98f1ded3282a4d8a4dc8c72fb27cbcd9c341d879` | DIFF |
| `LEVEL10/LEVEL.BIN` | 2080 | `bff974a7b5b31e05f585d9f8e5954376d77c5e93068da487f06246a7a878f543` | 2080 | `3bd80ee77b5ec1e12b458d330450c3963177e15470bc249f7a12fc071d8db928` | DIFF |
| `LEVEL01/LEVEL1.BIN` | 2700 | `273a1b09e8781f8fcf7e620585a73f7ea5be4b8ba0cafb961837845ae44c859e` | 2700 | `43c80f86eef71a3b51bef593889cfc1a3ef5a766c2eb1fd168b01db570073fd6` | DIFF |
| `LEVEL02/LEVEL1.BIN` | 4272 | `1f23d15d04d901ebf832ab9eb6f076ac77a99ea189818747de23aea955cece19` | 4272 | `71a77ba1f7a0e985f8c5208318eaff7f6054dbf64f22981b5590160c77af97b1` | DIFF |
| `LEVEL03/LEVEL1.BIN` | 3184 | `91846c8726cb1c3197651b5ec05bd4e3380972d50a29a41bdadd6e6cf7bca599` | 3184 | `24adb413e88885b1614995e241da9961df1dc5e0f81ba5f820c32765918c04c9` | DIFF |
| `LEVEL04/LEVEL1.BIN` | 4988 | `d4eefa16097be62edf405c957f485eb81da52102b9ef321b6cdbcc3a5f02445d` | 4924 | `816667f0ba7ae2b602cc39da7c0b3b4020d1a231651d5b90e6374c66c34f39e6` | DIFF |
| `LEVEL05/LEVEL1.BIN` | 4672 | `28d6e504020229f283ae87359eea4fc2227bdac34698c49144eb421b4aeb51b9` | 4672 | `03b7bc62eae3416421f8fbea634efe28e5940b8496d1a0b0ef42dfb0d90607f2` | DIFF |
| `LEVEL06/LEVEL1.BIN` | 1828 | `ba7801c3b0180abd2de3aefd4dc7c34707c0c14bdcbf7e9d884744edea3ef879` | 1820 | `4ea72fd6caaddb287d8eef2086c3b66a74191b6c36ddbeb7feaa1fbf5c8db172` | DIFF |
| `LEVEL07/LEVEL1.BIN` | 4336 | `955aa8fe738b4e37aa3740b97316357cc761498642abf0f4a75e0158575e9445` | 4336 | `08272231b91320ebaa6b0a6b91ac50d1d160640769655a318fde86f889040521` | DIFF |
| `LEVEL08/LEVEL1.BIN` | 4092 | `d507adf128857678e8682521a18ffa7de6af7902d83e87f23defb168fb9691c6` | 4064 | `506abc378359b61c2975b7f829becb32a6c632bf2cf8d55f0bb5146d139db605` | DIFF |
| `LEVEL09/LEVEL1.BIN` | 532 | `43062f6e1db751471a1ebe93e4c57c72317db986d3ef8d9fa1eef5cbc30ad6c9` | 532 | `f38922e876f98d44e483458565a093e37ec97369f121da04d39650958b4f4f88` | DIFF |
| `BITS/MEMORY.BIN` | 36512 | `980ba3d811ce67789982a668769084cf0a2f173329655da08f69e3b85aa5621f` | 36448 | `f0f74b6489ff9a357394dc3274a0f2fa134e7b74d814bee285975b593ced67a2` | DIFF |
| `FMV/FMV.BIN` | 509816 | `2fc969b5664eda3544ade33f03fa3209c7c1afc6699b972189afd0a774614d59` | 509800 | `a2ba85b4404f55e5b99189513e10959d2c8b99c9ba5c1f5aadcdbc26633f9fc9` | DIFF |
| `LEVEL00/LEVEL.BIN` | 4 | `fb5e512425fc9449316ec95969ebe71e2d576dbab833d61e2a5b9330fd70ee02` | 4 | `fb5e512425fc9449316ec95969ebe71e2d576dbab833d61e2a5b9330fd70ee02` | IDENTICAL |
