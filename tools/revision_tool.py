#!/usr/bin/env python3
"""Disc revision detection and local toolchain/CHD helpers for BugsLifeBuilder.

Pure stdlib + the repository's psxrecomp Python tools. Contains no game code,
no BIOS images and no disc data.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

REVISIONS = {
    "SLUS_015.38": {
        "Serial": "SLUS-01538",
        "Name": "USA Rerelease",
        "BootExe": "SLUS_015.38",
        "RevisionDir": "",
        "BiosStem": "SCPH-5501",
        "BiosFile": "scph5501.bin",
        "BiosSha256": "11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef",
        "CmakeBiosVar": "PSXRECOMP_BIOS_SCPH5501_IMAGE",
        "DefaultOutDir": "dist",
    },
    "SCES_014.89": {
        "Serial": "SCES-01489",
        "Name": "Europe PAL",
        "BootExe": "SCES_014.89",
        "RevisionDir": "revisions/sces-01489",
        "BiosStem": "SCPH-5552",
        "BiosFile": "scph5502.bin",
        "BiosSha256": "1faaa18fa820a0225e488d9f086296b8e6c46df739666093987ff7d8fd352c09",
        "CmakeBiosVar": "PSXRECOMP_BIOS_SCPH5552_IMAGE",
        "DefaultOutDir": "dist_eur",
    },
    "SCUS_942.88": {
        "Serial": "SCUS-94288",
        "Name": "USA Original",
        "BootExe": "SCUS_942.88",
        "RevisionDir": "revisions/scus-94288",
        "BiosStem": "SCPH-5501",
        "BiosFile": "scph5501.bin",
        "BiosSha256": "11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef",
        "CmakeBiosVar": "PSXRECOMP_BIOS_SCPH5501_IMAGE",
        "DefaultOutDir": "dist_usa_orig",
    },
}


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _psxrecomp_tools(repo: Path) -> Path:
    tools_dir = repo / "psxrecomp" / "tools"
    if str(tools_dir) not in sys.path:
        sys.path.insert(0, str(tools_dir))
    return tools_dir


def _tool_file(bin_dir: Path, name: str) -> Path | None:
    for cand in (name, name + ".exe"):
        p = bin_dir / cand
        if p.is_file():
            return p
    return None


def resolve_toolchain(repo: Path) -> Path | None:
    _psxrecomp_tools(repo)
    try:
        import toolchain_pack
    except Exception:
        return None
    try:
        bin_dir = toolchain_pack.resolve_toolchain_bin(repo)
    except Exception:
        bin_dir = None
    if bin_dir and _tool_file(Path(bin_dir), "cmake"):
        return Path(bin_dir)
    return None


def ensure_toolchain(repo: Path) -> Path:
    _psxrecomp_tools(repo)
    import toolchain_pack
    bin_dir = toolchain_pack.ensure_toolchain(
        repo,
        download=True,
        log=lambda m: print(m, flush=True),
    )
    return Path(bin_dir)


def ensure_libchdr(repo: Path, *, build: bool = True) -> Path:
    _psxrecomp_tools(repo)
    import psx_chd

    lib = psx_chd.find_libchdr(repo, repo / "psxrecomp")
    if lib is not None:
        return lib

    cache_dir = repo / ".cache" / "chd-reader"
    for name in psx_chd.library_names():
        cand = cache_dir / name
        if cand.is_file():
            return cand.resolve()
    if not build:
        raise RuntimeError(
            "CHD support (libchdr) is not built yet; run Build & Launch to prepare it."
        )

    bin_dir = resolve_toolchain(repo)
    if not bin_dir:
        raise RuntimeError(
            "No usable cmake-clang-v1 toolchain found; cannot build the CHD reader."
        )
    cmake = _tool_file(bin_dir, "cmake")
    ninja = _tool_file(bin_dir, "ninja")
    clang = _tool_file(bin_dir, "clang")
    clangxx = _tool_file(bin_dir, "clang++")
    if not (cmake and ninja and clang and clangxx):
        raise RuntimeError(f"Toolchain at {bin_dir} is incomplete (need cmake/ninja/clang).")

    build_dir = cache_dir
    build_dir.mkdir(parents=True, exist_ok=True)
    src = repo / "psxrecomp" / "recompiler"
    log("Building CHD reader (libchdr) for .chd support...")
    configure = [
        str(cmake), "-S", str(src), "-B", str(build_dir), "-G", "Ninja",
        f"-DCMAKE_MAKE_PROGRAM={ninja}",
        "-DCMAKE_BUILD_TYPE=Release",
        f"-DCMAKE_C_COMPILER={clang}",
        f"-DCMAKE_CXX_COMPILER={clangxx}",
        "-DPSXRECOMP_STATIC_CLI=ON",
        "-DPSXRECOMP_ENABLE_CHD=ON",
        "-DBUILD_TESTING=OFF",
    ]
    for cmd in (configure, [str(cmake), "--build", str(build_dir), "--target", "chdr", "--parallel", str(min(8, os.cpu_count() or 4))]):
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace")
        assert proc.stdout is not None
        for line in proc.stdout:
            line = line.rstrip()
            if line:
                log(line)
        if proc.wait() != 0:
            raise RuntimeError("Failed to build the CHD reader (libchdr).")
    for name in psx_chd.library_names():
        cand = build_dir / name
        if cand.is_file():
            log(f"CHD reader ready: {cand}")
            return cand.resolve()
    raise RuntimeError("libchdr build finished but no shared library was produced.")


def _u32(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


def _parse_iso_system_cnf(read_block) -> str:
    pvd = read_block(16)
    if len(pvd) < 2048 or pvd[0] != 1 or pvd[1:6] != b"CD001":
        raise RuntimeError("Not an ISO9660/PS1 data track (no CD001 at sector 16).")
    root_lba = _u32(pvd, 158)
    root_size = _u32(pvd, 166)
    dir_data = bytearray()
    pos = root_lba
    while len(dir_data) < root_size:
        dir_data += read_block(pos)
        pos += 1
    dir_data = bytes(dir_data[:root_size])

    cnf_lba = None
    cnf_size = 0
    off = 0
    while off < len(dir_data):
        ln = dir_data[off]
        if ln == 0:
            off = (off // 2048 + 1) * 2048
            continue
        if off + 33 > len(dir_data):
            break
        name_len = dir_data[off + 32]
        if off + 33 + name_len <= len(dir_data):
            name = dir_data[off + 33: off + 33 + name_len].decode("ascii", "replace").split(";")[0]
            if name.upper() == "SYSTEM.CNF":
                cnf_lba = _u32(dir_data, off + 2)
                cnf_size = _u32(dir_data, off + 10)
                break
        off += ln
    if cnf_lba is None:
        raise RuntimeError("SYSTEM.CNF not found on disc.")
    cnf = bytearray()
    pos = cnf_lba
    while len(cnf) < cnf_size:
        cnf += read_block(pos)
        pos += 1
    return bytes(cnf[:cnf_size]).decode("ascii", "replace")


def _reader_for_disc(disc: Path, repo: Path, *, build_chd: bool):
    ext = disc.suffix.lower()
    if ext == ".chd":
        _psxrecomp_tools(repo)
        import psx_chd
        lib_path = ensure_libchdr(repo, build=build_chd)
        disc_obj = psx_chd.ChdDisc(disc, psx_chd.LibChdr(lib_path))
        data_tracks = [t for t in disc_obj.tracks if not t.is_audio]
        if not data_tracks:
            disc_obj.close()
            raise RuntimeError("CHD has no data track.")
        track = data_tracks[0]

        def read_block(lba: int) -> bytes:
            frame = track.chd_frame_start + lba
            hunk_index = frame // disc_obj.frames_per_hunk
            first = frame % disc_obj.frames_per_hunk
            hunk = disc_obj._hunk(hunk_index)
            start = first * psx_chd.CD_FRAME_SIZE
            sec = hunk[start:start + psx_chd.RAW_SECTOR_SIZE]
            mode = sec[15] if len(sec) > 16 else 0
            off = 16 if mode == 1 else 24
            return sec[off:off + 2048]

        return read_block, disc_obj.close

    if ext == ".cue":
        text = disc.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'(?im)^\s*FILE\s+(?:"([^"]+)"|(\S+))\s+BINARY', text)
        if not m:
            raise RuntimeError("Could not find a BINARY data track in cue.")
        bin_name = m.group(1) or m.group(2)
        track = re.search(r'(?im)^\s*TRACK\s+0*1\s+MODE(\d+)/(\d+)', text)
        if not track:
            raise RuntimeError("Cue track 01 is not a MODE data track.")
        mode = int(track.group(1))
        sector_size = int(track.group(2))
        if sector_size != 2352:
            raise RuntimeError(f"Unsupported cue sector size {sector_size} (expected 2352).")
        data_off = 24 if mode == 2 else (16 if mode == 1 else None)
        if data_off is None:
            raise RuntimeError(f"Unsupported cue track mode MODE{mode}.")
        bin_path = (disc.parent / bin_name)
    elif ext == ".bin":
        bin_path = disc
        sector_size = 2352
        data_off = 24
    elif ext == ".iso":
        bin_path = disc
        sector_size = 2048
        data_off = 0
    else:
        raise RuntimeError(
            f"Unsupported disc file type '{ext}'. Choose a .cue or .chd disc (or .bin/.iso)."
        )

    if not bin_path.is_file():
        raise RuntimeError(f"Disc data track not found: {bin_path}")
    fh = open(bin_path, "rb")

    def read_block(lba: int) -> bytes:
        fh.seek(lba * sector_size)
        sec = fh.read(sector_size)
        if len(sec) < sector_size:
            raise RuntimeError(f"Unexpected end of disc reading sector {lba}.")
        return sec[data_off:data_off + 2048]

    return read_block, fh.close


def detect_revision(disc: Path, repo: Path, *, build_chd: bool = True) -> dict:
    disc = disc.resolve()
    if not disc.is_file():
        raise RuntimeError(f"Disc file not found: {disc}")
    read_block, closer = _reader_for_disc(disc, repo, build_chd=build_chd)
    try:
        cnf = _parse_iso_system_cnf(read_block)
    finally:
        closer()
    m = re.search(r'(?im)^\s*BOOT\s*=\s*cdrom:\\?([^;\s]+)', cnf)
    if not m:
        raise RuntimeError("BOOT line not found in SYSTEM.CNF.")
    boot_exe = m.group(1).replace("/", "\\").split("\\")[-1]
    info = REVISIONS.get(boot_exe.upper())
    if not info:
        raise RuntimeError(
            f"Unsupported disc revision: boot EXE '{boot_exe}'. "
            "Supported: SLUS_015.38 (USA Rerelease), SCES_014.89 (Europe PAL), SCUS_942.88 (USA Original)."
        )
    out = dict(info)
    out["DiscPath"] = str(disc)
    return out


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main() -> int:
    _configure_stdio()
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)

    d = sub.add_parser("detect")
    d.add_argument("--disc", required=True)
    d.add_argument("--repo", default=str(REPO_ROOT))
    d.add_argument("--no-build-chd", action="store_true")

    r = sub.add_parser("resolve-toolchain")
    r.add_argument("--repo", default=str(REPO_ROOT))

    e = sub.add_parser("ensure-toolchain")
    e.add_argument("--repo", default=str(REPO_ROOT))

    c = sub.add_parser("ensure-chd")
    c.add_argument("--repo", default=str(REPO_ROOT))
    c.add_argument("--no-build", action="store_true")

    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    try:
        if args.command == "detect":
            info = detect_revision(Path(args.disc), repo, build_chd=not args.no_build_chd)
            print("DETECT_JSON=" + json.dumps(info), flush=True)
            return 0
        if args.command == "resolve-toolchain":
            bin_dir = resolve_toolchain(repo)
            if not bin_dir:
                log("No usable cmake-clang-v1 toolchain found.")
                return 3
            print("TOOLCHAIN_JSON=" + json.dumps({"bin": str(bin_dir), "root": str(bin_dir.parent)}), flush=True)
            return 0
        if args.command == "ensure-toolchain":
            bin_dir = ensure_toolchain(repo)
            print("TOOLCHAIN_BIN=" + str(bin_dir), flush=True)
            return 0
        if args.command == "ensure-chd":
            lib = ensure_libchdr(repo, build=not args.no_build)
            print("CHD_JSON=" + json.dumps({"libchdr": str(lib)}), flush=True)
            return 0
    except Exception as exc:  # noqa: BLE001
        log(f"ERROR: {exc}")
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
