# Technical notes: disc, binaries and recompilation blueprint

Target: *A Bug's Life* (USA Rerelease), serial `SLUS-01538`.
These notes record the binary facts the build depends on and why the overlay profile is
shaped the way it is.

## Disc

* Source used during development: CHD v5, 480,451,065 bytes, logical size 750,214,080
  bytes (306,460 units x 2,448 bytes = 2352 data + 96 subcode), compressed with
  `cdlz`/`cdzl`/`cdfl`. One track: `MODE2_RAW`, 306,458 frames. No other tracks.
* Track 01 extracted: `ABugsLife.bin` (720,789,216 bytes) + `ABugsLife.cue`.
  SHA-1 `0f07547e995851f84b1708bee7c85ce182565cc4`, MD5
  `b0cf20c523a858dd2d8d5bb2a1404731`, CRC32 `ed6e4cb9`.
* ISO9660 volume `ABUGSLIFE`, system `PLAYSTATION`, Mode 2 Form 1 sectors (2048-byte
  user data at sector offset +24). 321 files in 26 directories.

`SYSTEM.CNF`:

```text
BOOT = cdrom:\SLUS_015.38;1
TCB = 4
EVENT = 16
STACK = 801FFF00
```

## Main executable

`SLUS_015.38`: PS-X EXE, 471,040 bytes, load address `0x80010000`, entry `0x8005F690`,
text size `0x72800` (`0x80010000..0x80082800`), stack `0x801FFFF0`.
SHA-256 `1aa28954a1871d0799bf306a5ae746d17b143fce6d1965740f798862be519d20`.

Startup at `0x8005F690` clears `0x80082200..0x800B39A0`, sets `$gp = 0x80081D98`, calls
`0x80065eec` and `main` at `0x8004FA40`.

Linear disassembly (111,365 instructions, 95% of text words valid):

* 3,424 `jal` instructions to 1,618 unique targets; 139 `jalr`; 867 `jr`, of which 45 use
  `$t2` and 39 use `$v0` for switch/jump-table dispatch.
* 728 unaligned loads/stores (`lwl`/`lwr`/`swl`/`swr`), 1,522 `mult`/`multu`, 188
  `div`/`divu`.
* GTE: 253 arithmetic commands plus 507 `mfc2`, 508 `mtc2`, 79 `cfc2`, 240 `ctc2`.
  Geometry is almost entirely in the main EXE; one GTE command exists in `FMV/FMV.BIN`
  and none in the level overlays.

Build/SDK markers found in binary strings: PSY-Q library code (`libgs` `sys.c` revision
1.129, 1996-12-25; CD/SPU/MDEC helpers; "Library Programs (c) 1993-1997 Sony Computer
Entertainment Inc."). Leftover build files on disc (`LEVEL00/ERRORS.ERR`,
`CHARS/STATE.RST`) reference PsyMake 1.11 (SN Systems), Rob Northen PROPACK 2.29,
DOS/4GW and an `lbmbugs` backdrop converter. No runtime overlay is compressed with
PROPACK; all code overlays load verbatim.

## Code overlays

### Level overlays at `0x800B39A0`

`0x8003D620` builds `level%02d\level*.bin` (via `0x80046618`), loads the file to
`0x800B39A0` with `0x80046330`, then dispatches through `sltiu v0,s0,0x14` and the
20-entry jump table at `0x8001AFF8`. Each handler block (`0x8003D664..0x8003D794`) calls
one fixed entry: `0x800B39A4` (+0x04), `0x800B39B8` (+0x18), `0x800B39C8` (+0x28),
`0x800B39DC` (+0x3C) or `0x800B5BA8` (MEMORY.BIN +0x420).

| File | Id | Size | Entry offset | File | Id | Size | Entry offset |
|---|---|---|---|---|---|---|---|
| `LEVEL01/LEVEL.BIN` | 5 | 1680 | 0x04 | `LEVEL01/LEVEL1.BIN` | 15 | 2700 | 0x04 |
| `LEVEL02/LEVEL.BIN` | 6 | 4032 | 0x04 | `LEVEL02/LEVEL1.BIN` | 16 | 4272 | 0x28 |
| `LEVEL03/LEVEL.BIN` | 7 | 5036 | 0x04 | `LEVEL03/LEVEL1.BIN` | 17 | 3184 | 0x04 |
| `LEVEL04/LEVEL.BIN` | 8 | 3068 | 0x18 | `LEVEL04/LEVEL1.BIN` | 18 | 4924 | 0x04 |
| `LEVEL05/LEVEL.BIN` | 9 | 2400 | 0x28 | `LEVEL05/LEVEL1.BIN` | 19 | 4672 | 0x18 |
| `LEVEL06/LEVEL.BIN` | 10 | 1608 | 0x04 | `LEVEL06/LEVEL1.BIN` | 20 | 1820 | 0x04 |
| `LEVEL07/LEVEL.BIN` | 11 | 7656 | 0x28 | `LEVEL07/LEVEL1.BIN` | 21 | 4336 | 0x3C |
| `LEVEL08/LEVEL.BIN` | 12 | 3500 | 0x04 | `LEVEL08/LEVEL1.BIN` | 22 | 4064 | 0x04 |
| `LEVEL09/LEVEL.BIN` | 13 | 5232 | 0x04 | `LEVEL09/LEVEL1.BIN` | 23 | 532 | 0x04 |
| `LEVEL10/LEVEL.BIN` | 14 | 2080 | 0x04 | | | | |

`LEVEL00/LEVEL.BIN` is a 4-byte module-id stub with no code. Switches in `0x8003CF2C`
map loader ids 1..15 to asset base names (e.g. id 1 -> `level01\level1a`, id 12 ->
`level02\level4b`). The main EXE also calls fixed exports inside the slot directly
(`0x800B3ADC`..`0x800B42AC`); those that land on a function prologue inside a given
overlay are added to that image's `entries` list.

### Slot 2: `BITS/MEMORY.BIN` and `FMV/FMV.BIN` at `0x800B5788`

* `0x8003D300` (level setup) and `0x8003F5BC` load `BITS/MEMORY.BIN` (36,448 bytes) to
  `0x800B5788`; entry `0x800B5BA8` (+0x420). Main EXE direct calls: `0x800B96E4` (+0x3F5C)
  and `0x800BD518` (+0x7D90).
* `0x8003E7EC` and `0x8003F568` load `FMV/FMV.BIN` (509,800 bytes) to the same base
  `0x800B5788`, overwriting the MEMORY.BIN slot during FMV playback. Live RAM at
  `0x800B6A98` during the Disney FMV matches FMV.BIN offset 0x1310 (`jal 0x80070C9C`),
  confirming the base and that the file contains executable code. Entries used:
  `0x800B6250` (+0xAC8, direct main-EXE call), `0x800B9A14` (+0x428C, leaf callback) and
  `0x800B9A28` (+0x42A0, libgs callback).
* Generic overlay discovery page-rounds both files to `0x800B5000`; the AOT profile pins
  the loader-established base and excludes the generic guesses via
  `generic_exclude_files`.

Other engine data uses a resource fixup routine at `0x8002FCE8` (handles `0x12345678`
pointer placeholders against a table), with a wrapper at `0x8002FFA8`. It is not applied
to the code overlays above.

## Other disc content

| Content | Count / size | Notes |
|---|---|---|
| `BUGSFMV1..3/*.STR` | 39 files, 352,423,936 B | Sony STR (MDEC + XA) movies: `LEV1A..LEV15D`, `INTRO.STR`, `DLOGO.STR`, `TT.STR`, `LOSE.STR`, `ALT1..3.STR` |
| `BUGXASTR/AUDIO1..5.XA` | 5 files, 207,783,936 B | raw XA streams; LBAs 188467, 227196, 263004, 282060, 285660 |
| `FMV/FMV.BIN` | 509,800 B | FMV script plus engine overlay; references `BUGSFMV3\tt.str`, `BUGSFMV3\dlogo.str`, `BUGSFMV1\LEV1A.STR` etc. |
| `GFX/*.RAW` | 21 files | level art / loading screens |
| `CHARS*`, `PLANTS*` | 78 `.ALL` + 58 `.ANM` | actor geometry and animation data |
| `LEVELxx/LEVEL*.DAT`, `.RAW` | 21 each | level data and backdrops |
| `*.VH` / `*.VB`, `SFX/GLOBAL.*` | 21 pairs + 1 | PS1 VAB sound banks (`VABp` header, ADPCM body) |
| `PAD/PATH*.BIN` | 7 files | NPC path tables |
| `BITS/TTLOGO.BGR` | 153,600 B | 320x240 16-bit backdrop |
| `BLANK.BIN` | 33,554,432 B | zero padding |

## Tool assessment (psxrecomp)

Checked at commit `62a57fd4c899ce4a632c0f3e44d28c1564bb1f9f` (2026-12-17).

* MIPS R3000A to C recompiler (`psxrecomp-game`) with branch-delay slots, GTE, jump-table
  recovery and continuation-passing output. Generated game C and overlay shards both use
  CPS.
* AOT overlay sharding (`tools/aot_overlay_pipeline.py`) supports `fixed_address_files`
  images with explicit entries, guard verification against original disc bytes, and a
  static linked output (`overlays_static.c` + numbered units via `GAME_OVERLAY_STATIC_C`).
  Runtime dispatch picks the matching shard by byte guard; uncovered code falls back to
  the dirty-RAM interpreter.
* Recompiled BIOS backends: bundled OpenBIOS and retail profiles (`SCPH1001`, `SCPH5501`,
  `SCPH5500`, `SCPH5552`, `SCPH101`). `title.toml` `bios_stems` selects which are linked;
  a retail image is passed at build time through `PSXRECOMP_BIOS_<STEM>_IMAGE`.
* Runtime layer: own GPU (OpenGL/Vulkan/software), SPU, CD-ROM, XA, MDEC, GTE, pads and
  memory cards; recomp-ui launcher; capture/input-script harness; TCP debug server in
  development builds.
* Limitations encountered:
  * `title.py build --no-pgo` appends `-DPSX_DEBUG_TOOLS=OFF`, so a debug build needs
    `--cmake-arg=-DPSX_DEBUG_TOOLS=ON` to get TCP tracing/rings.
  * `PSXRECOMP_BIOS_STEMS` is a sticky cache variable; fresh build directories pick up
    `title.toml`, existing ones need the CMake argument or a cache reset.
  * Capture/exit flags only advance inside the SDL presenter vblank hook; do not combine
    them with `--headless`.
  * Coverage is not proven complete; release shards are a fixed snapshot.
* Alternatives considered: pcsx-redux (reference emulator and OpenBIOS source, not a
  static recompiler), ghidra_psx_ldr (Ghidra loader), generic MIPS lifters/n64recomp
  (no PS1 hardware runtime or overlay dispatch). None provide a usable PS1 static
  recompilation path without rebuilding what psxrecomp already supplies.

## OpenBIOS `free()` stall and SCPH-5501

With OpenBIOS, the game stalls at frame ~1857, immediately after `DLOGO.STR` finishes.
Debug-server register sampling showed the main thread at `0x00002254`/`0x000022D0`
inside OpenBIOS's low-memory kernel while the per-frame pad/sound callbacks kept
running. Call history and memory inspection placed the caller in `FMV.BIN` at `0x800B74C0`
(`jal 0x8005F7CC`, the PSY-Q wrapper for BIOS `A0(0x34)` = `free()`).

OpenBIOS's allocator (`multi_free` in `pcsx-redux/src/mips/openbios/kernel/alloc.c`)
maintains a free list with a marker sentinel. On this call the list walk reached a NULL
`next` pointer and looped between the scan blocks. Retail PS1 `free()` only sets a bit in
the block header and uses no list walk, so switching to the recompiled SCPH-5501 kernel
removed the stall without touching game code. The local SCPH-5501 dump
(SHA-256 `11052b64...f8a1fef`) matches psxrecomp's `bios/SCPH5501.toml` pin.

## Blueprint as built

1. Normalize disc to CUE/BIN; `probe_disc.py` writes `game.toml` and seeds.
2. Recompile `SLUS_015.38` (2,170 functions, 1,423 dispatch entries).
3. AOT profile: 19 level overlays at `0x800B39A0`; MEMORY.BIN and FMV.BIN at
   `0x800B5788`; 21 images, 21 records, `strict_bounds`; loader `words` checks on the
   main EXE, jump table, and each overlay entry. Result: 4,317 static variants in 22 C
   files.
4. Link OpenBIOS + SCPH-5501 backends; generate `overlays_static*.c` during
   `psxrecomp_cli.py generate` via `static_output` and `[build] static_overlays = true`.
5. Stage `dist\` with the release exe, MinGW DLLs, BIOS copies, `game.toml`,
   `settings.toml`, `bios.cfg`, `disc.cfg`, key maps and mod catalog.
