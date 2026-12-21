#!/usr/bin/env python3
"""Regenerate aot/overlays.json from an extracted SLUS-01538 disc tree.

The extracted directory must contain SLUS_015.38, LEVELxx/LEVEL*.BIN,
BITS/MEMORY.BIN and FMV/FMV.BIN at their original ISO9660 paths.

Loader facts encoded here (verified from the main EXE):
  0x8003D620  loads a level overlay to 0x800B39A0 and dispatches through the
              20-entry jump table at 0x8001AFF8 (entry +0x04/+0x18/+0x28/+0x3C).
  0x8003E7EC  loads FMV/FMV.BIN  to 0x800B5788.
  0x8003F5BC  loads BITS/MEMORY.BIN to 0x800B5788 (entry at +0x420).
"""
import argparse
import json
import os
import struct

LEVEL_BASE = 0x800B39A0
SLOT2_BASE = 0x800B5788
EXE_BASE = 0x80010000
EXE_TEXT_OFFSET = 0x800
DISC_SHA1 = "0f07547e995851f84b1708bee7c85ce182565cc4"

# Level overlay files and their loader entry offsets (from the 0x8001AFF8 switch).
OVERLAYS = [
    ("LEVEL01/LEVEL.BIN", 0x04), ("LEVEL02/LEVEL.BIN", 0x04), ("LEVEL03/LEVEL.BIN", 0x04),
    ("LEVEL04/LEVEL.BIN", 0x18), ("LEVEL05/LEVEL.BIN", 0x28), ("LEVEL06/LEVEL.BIN", 0x04),
    ("LEVEL07/LEVEL.BIN", 0x28), ("LEVEL08/LEVEL.BIN", 0x04), ("LEVEL09/LEVEL.BIN", 0x04),
    ("LEVEL10/LEVEL.BIN", 0x04),
    ("LEVEL01/LEVEL1.BIN", 0x04), ("LEVEL02/LEVEL1.BIN", 0x28), ("LEVEL03/LEVEL1.BIN", 0x04),
    ("LEVEL04/LEVEL1.BIN", 0x04), ("LEVEL05/LEVEL1.BIN", 0x18), ("LEVEL06/LEVEL1.BIN", 0x04),
    ("LEVEL07/LEVEL1.BIN", 0x3C), ("LEVEL08/LEVEL1.BIN", 0x04), ("LEVEL09/LEVEL1.BIN", 0x04),
]
OVERLAY_IDS = {  # module id (first u32 of the file) per overlay
    "LEVEL01/LEVEL.BIN": 5, "LEVEL02/LEVEL.BIN": 6, "LEVEL03/LEVEL.BIN": 7,
    "LEVEL04/LEVEL.BIN": 8, "LEVEL05/LEVEL.BIN": 9, "LEVEL06/LEVEL.BIN": 10,
    "LEVEL07/LEVEL.BIN": 11, "LEVEL08/LEVEL.BIN": 12, "LEVEL09/LEVEL.BIN": 13,
    "LEVEL10/LEVEL.BIN": 14, "LEVEL01/LEVEL1.BIN": 15, "LEVEL02/LEVEL1.BIN": 16,
    "LEVEL03/LEVEL1.BIN": 17, "LEVEL04/LEVEL1.BIN": 18, "LEVEL05/LEVEL1.BIN": 19,
    "LEVEL06/LEVEL1.BIN": 20, "LEVEL07/LEVEL1.BIN": 21, "LEVEL08/LEVEL1.BIN": 22,
    "LEVEL09/LEVEL1.BIN": 23,
}
MEMORY_ENTRIES = [SLOT2_BASE + 0x420, 0x800B96E4, 0x800BD518]
FMV_ENTRIES = [0x800B6250, 0x800B9A14, 0x800B9A28]


def read_file(path):
    with open(path, "rb") as f:
        return f.read()


def word(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def prologue(w):
    # addiu $sp, $sp, -N with N > 0
    return (w & 0xFFFF0000) == 0x27BD0000 and (w & 0x8000) != 0 and (w & 0xFFFF) != 0x8000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted", default=os.path.join("analysis", "disc_extracted"),
                        help="directory containing the extracted disc files")
    parser.add_argument("--out", default=os.path.join("aot", "overlays.json"))
    args = parser.parse_args()
    root = args.extracted

    exe = read_file(os.path.join(root, "SLUS_015.38"))
    text = exe[EXE_TEXT_OFFSET:EXE_TEXT_OFFSET + 0x72800]

    def exe_word(va):
        return word(exe, EXE_TEXT_OFFSET + (va - EXE_BASE))

    # Direct jal sites in the main EXE that target the shared overlay slots.
    jal_sites = {}
    for off in range(0, len(text) - 3, 4):
        w = struct.unpack_from("<I", text, off)[0]
        if (w >> 26) == 3:
            target = ((EXE_BASE + off + 4) & 0xF0000000) | ((w & 0x03FFFFFF) << 2)
            if LEVEL_BASE <= target < SLOT2_BASE:
                jal_sites.setdefault(target, []).append(EXE_BASE + off)

    images, checks = [], []

    # Main EXE: loader instructions, handler table, and direct call sites.
    main_words = {
        "0x8003D62C": exe_word(0x8003D62C),  # lui   a1, 0x800b
        "0x8003D630": exe_word(0x8003D630),  # addiu a1, a1, 0x39a0
        "0x8003D634": exe_word(0x8003D634),  # sw    ra, 0x14(sp)
        "0x8003D638": exe_word(0x8003D638),  # jal   0x80046330 (file load)
        "0x8003D63C": exe_word(0x8003D63C),  # nop
        "0x8003D640": exe_word(0x8003D640),  # sltiu v0, s0, 0x14
    }
    for i in range(20):
        addr = 0x8001AFF8 + 4 * i
        main_words[f"0x{addr:08X}"] = exe_word(addr)
    for i in range(20):
        blk = exe_word(0x8001AFF8 + 4 * i)
        for off in range(0, 0x20, 4):
            w = exe_word(blk + off)
            if (w >> 26) == 3:
                main_words[f"0x{blk + off:08X}"] = w
                break
    for t, sites in jal_sites.items():
        for s in sites:
            main_words[f"0x{s:08X}"] = exe_word(s)
    checks.append({
        "method": "words", "file": "SLUS_015.38", "base": "0x80010000", "file_offset": 2048,
        "values": {k: f"0x{v:08X}" for k, v in main_words.items()},
    })

    # Level overlays at 0x800B39A0.
    for rel, off in OVERLAYS:
        data = read_file(os.path.join(root, rel.replace("/", os.sep)))
        assert word(data, 0) == OVERLAY_IDS[rel], f"unexpected module id in {rel}"
        entry = LEVEL_BASE + off
        assert prologue(word(data, off)), f"no function prologue at entry of {rel}"
        entries = [entry]
        for t in sorted(jal_sites):
            o = t - LEVEL_BASE
            if 4 <= o <= len(data) - 4 and t not in entries and prologue(word(data, o)):
                entries.append(t)
        images.append({
            "method": "fixed_address_files", "files": [rel], "load_addr": f"0x{LEVEL_BASE:08X}",
            "allow_missing": True, "supplemental_entries": False,
            "entries": [f"0x{x:08X}" for x in entries],
        })
        words = {
            f"0x{LEVEL_BASE:08X}": word(data, 0),
            f"0x{entry:08X}": word(data, off),
            f"0x{entry + 4:08X}": word(data, off + 4),
        }
        for t in entries[1:]:
            words[f"0x{t:08X}"] = word(data, t - LEVEL_BASE)
        checks.append({"method": "words", "file": rel, "base": f"0x{LEVEL_BASE:08X}",
                       "file_offset": 0, "values": {k: f"0x{v:08X}" for k, v in words.items()}})

    # MEMORY.BIN and FMV.BIN share slot 0x800B5788.
    for rel, entries in (("BITS/MEMORY.BIN", MEMORY_ENTRIES), ("FMV/FMV.BIN", FMV_ENTRIES)):
        data = read_file(os.path.join(root, rel.replace("/", os.sep)))
        images.append({
            "method": "fixed_address_files", "files": [rel], "load_addr": f"0x{SLOT2_BASE:08X}",
            "allow_missing": True, "supplemental_entries": False,
            "entries": [f"0x{x:08X}" for x in entries],
        })
        words = {f"0x{SLOT2_BASE:08X}": word(data, 0)}
        for x in entries:
            o = x - SLOT2_BASE
            words[f"0x{x:08X}"] = word(data, o)
            words[f"0x{x + 4:08X}"] = word(data, o + 4)
        checks.append({"method": "words", "file": rel, "base": f"0x{SLOT2_BASE:08X}",
                       "file_offset": 0, "values": {k: f"0x{v:08X}" for k, v in words.items()}})

    # Loader instructions that place FMV.BIN and MEMORY.BIN at 0x800B5788.
    slot2_words = {
        "0x8003E7F0": exe_word(0x8003E7F0), "0x8003E7F4": exe_word(0x8003E7F4), "0x8003E7F8": exe_word(0x8003E7F8),
        "0x8003F56C": exe_word(0x8003F56C), "0x8003F570": exe_word(0x8003F570), "0x8003F574": exe_word(0x8003F574),
        "0x8003F5C0": exe_word(0x8003F5C0), "0x8003F5C4": exe_word(0x8003F5C4), "0x8003F5C8": exe_word(0x8003F5C8),
        "0x8003F5E4": exe_word(0x8003F5E4),  # jal 0x800bd518 (MEMORY.BIN export)
    }
    checks.append({"method": "words", "file": "SLUS_015.38", "base": "0x80010000", "file_offset": 2048,
                   "values": {k: f"0x{v:08X}" for k, v in slot2_words.items()}})

    profile = {
        "schema": "psxrecomp AOT methods v1",
        "game_id": "SLUS-01538",
        "disc_hashes": {"sha1": DISC_SHA1},
        "expected_records": len(OVERLAYS) + 2,
        "strict_bounds": True,
        "bios_resident": False,
        "static_output": "build/generated/game/overlays_static.c",
        "checks": checks,
        "generic_exclude_files": [
            {"files": ["BITS/MEMORY.BIN"],
             "reason": "Generic prologue fit page-rounds the base to 0x800B5000; this profile pins the loader-established base 0x800B5788."},
            {"files": ["FMV/FMV.BIN"],
             "reason": "Generic prologue fit page-rounds the base to 0x800B5000; this profile pins the loader-established base 0x800B5788."},
        ],
        "images": images,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(profile, f, indent=2)
        f.write("\n")
    print(f"wrote {args.out}: {len(images)} images, {profile['expected_records']} records")


if __name__ == "__main__":
    main()
