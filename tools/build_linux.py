#!/usr/bin/env python3
"""Build and stage A Bug's Life (PS1) static recompilation on Linux x86_64.

Mirrors tools/build.ps1 + tools/stage_dist.ps1 for Linux hosts:

  1. Detects the disc revision from SYSTEM.CNF (.cue/.bin/.iso; .chd needs libchdr).
  2. Verifies the supplied retail BIOS SHA-256 matches that revision.
  3. Prepares the disc into the project's ignored disc/ folder.
  4. Builds the optimized release executable with the system cmake/ninja/gcc
     (or clang) through psxrecomp/tools/title.py.
  5. Stages a runnable folder (dist/, dist_eur/ or dist_usa_orig/) with the
     executable, game.toml, settings.toml, bios/, mods/, saves/, configs and
     README.txt. The retail BIOS copy and disc image stay local and ignored.

Supported revisions:
  SLUS-01538  USA Rerelease  (SCPH-5501 BIOS) -> dist/
  SCES-01489  Europe PAL     (SCPH-5502/5552 BIOS) -> dist_eur/
  SCUS-94288  USA Original   (SCPH-5501 BIOS) -> dist_usa_orig/

Examples:
  python3 tools/build_linux.py --disc /path/ABugsLife.cue --bios /path/scph5501.bin
  python3 tools/build_linux.py --disc /path/ABugsLifeEur.cue --bios /path/scph5502.bin --jobs 8
  python3 tools/build_linux.py --disc /path/ABugsLifeOrig.cue --bios /path/scph5501.bin --out dist_usa_orig

Requires: Linux x86_64, Python 3.11+, cmake >= 3.20, ninja, gcc/g++ (or clang),
git, and network access for the first configure (CMake fetches pinned SDL3
unless a system SDL3 package is found). No game or BIOS files are tracked.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from revision_tool import detect_revision  # noqa: E402

EXE_NAME = "BugsLifeRecomp"


def log(msg: str) -> None:
    print(msg, flush=True)


def die(msg: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"ERROR: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(1)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def portable_rel(path: Path, start: Path) -> str:
    """POSIX relative path from start to path (falls back to absolute)."""
    try:
        return os.path.relpath(path, start).replace("\\", "/")
    except ValueError:
        return path.as_posix()


def check_host() -> None:
    if not sys.platform.startswith("linux"):
        die("tools/build_linux.py is for Linux hosts. On Windows use tools\\build.ps1.")


def clang_major(path_env: str) -> int | None:
    exe = shutil.which("clang++", path=path_env)
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=30).stdout
    except Exception:  # noqa: BLE001
        return None
    m = re.search(r"version\s+(\d+)", out)
    return int(m.group(1)) if m else None


def _is_clang_name(name: str) -> bool:
    return name == "clang" or name.startswith("clang++") or re.match(r"^clang(-\d+(\.\d+)*)?$", name) is not None


def build_env(repo: Path) -> dict[str, str]:
    """Return the environment for the psxrecomp build steps.

    psxrecomp_cli.py always prefers `clang` on PATH for its C++20 emitters, but
    Clang 14 (Debian 12's default) cannot compile them (structured bindings
    captured by lambdas). When the clang on PATH is older than 16, hide clang
    from PATH with a symlink shim so the build uses GCC instead.
    """
    env = os.environ.copy()
    path_value = env.get("PATH", "")
    major = clang_major(path_value)
    if major is not None and major < 16:
        if not (shutil.which("gcc", path=path_value) and shutil.which("g++", path=path_value)):
            die(f"clang {major} is too old to compile psxrecomp's emitters and gcc/g++ was not found. "
                "Install GCC 12+ (e.g. sudo apt install build-essential) or Clang 16+.")
        shim = repo / ".cache" / "linux-toolshim" / "bin"
        if shim.exists():
            shutil.rmtree(shim)
        shim.mkdir(parents=True)
        seen: set[str] = set()
        for directory in path_value.split(os.pathsep):
            if not directory or not os.path.isdir(directory):
                continue
            if Path(directory).resolve() == shim.resolve():
                continue
            try:
                entries = sorted(os.listdir(directory))
            except OSError:
                continue
            for entry in entries:
                if entry in seen or _is_clang_name(entry):
                    continue
                src = os.path.join(directory, entry)
                if not os.path.isfile(src) or not os.access(src, os.X_OK):
                    continue
                try:
                    os.symlink(src, shim / entry)
                except OSError:
                    continue
                seen.add(entry)
        # The shim holds symlinks for every non-clang executable on PATH, so
        # using it as the whole PATH hides clang while keeping cmake, ninja,
        # gcc, git and the rest resolvable.
        env["PATH"] = str(shim)
        log(f"clang {major} is older than 16 and cannot compile psxrecomp's C++20 emitters; using GCC for this build.")
    return env


def check_tools(env: dict[str, str]) -> None:
    path_value = env.get("PATH", "")
    missing = [t for t in ("cmake", "ninja", "git") if shutil.which(t, path=path_value) is None]
    have_gcc = bool(shutil.which("gcc", path=path_value) and shutil.which("g++", path=path_value))
    have_clang = (clang_major(path_value) or 0) >= 16
    if not (have_gcc or have_clang):
        missing.append("gcc/g++ (GCC 12+) or clang 16+")
    if missing:
        die("Missing build tools: " + ", ".join(missing) +
            ". On Debian/Ubuntu: sudo apt install build-essential cmake ninja-build git python3")


def default_jobs() -> int:
    return min(8, os.cpu_count() or 4)


def ensure_engine_link(info: dict, repo: Path) -> None:
    """revisions/<rev>/ is its own psxrecomp project; it needs a local link."""
    rev_dir = info.get("RevisionDir") or ""
    if not rev_dir:
        return
    project_root = repo / rev_dir
    link = project_root / "psxrecomp"
    if link.exists() or link.is_symlink():
        return
    target = Path("..") / ".." / "psxrecomp"
    os.symlink(target.as_posix(), link, target_is_directory=True)
    log(f"Created local engine link {link} -> {target.as_posix()}")


def run_streamed(cmd: list[str], cwd: Path, *, echo: bool = True,
                 env: dict[str, str] | None = None) -> tuple[int, list[str]]:
    lines: list[str] = []
    proc = subprocess.Popen(
        cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1, env=env,
    )
    assert proc.stdout is not None
    for raw in proc.stdout:
        line = raw.rstrip("\r\n")
        lines.append(line)
        if echo:
            print(line, flush=True)
    return proc.wait(), lines


def validate_inputs(disc: Path, bios: Path, repo: Path) -> tuple[dict, str]:
    disc = disc.resolve()
    bios = bios.resolve()
    if not disc.is_file():
        die(f"Disc file not found: {disc}")
    if not bios.is_file():
        die(f"BIOS file not found: {bios}")
    try:
        info = detect_revision(disc, repo, build_chd=True)
    except Exception as exc:  # noqa: BLE001
        die(f"Disc revision detection failed for {disc}: {exc}")
    log("DETECT_JSON=" + json.dumps(info))
    log(f"Detected {info['Serial']} ({info['Name']}), boot EXE {info['BootExe']}")
    bios_hash = sha256_file(bios)
    if bios_hash != info["BiosSha256"]:
        die(
            f"BIOS mismatch for {info['Serial']} ({info['Name']}): expected "
            f"{info['BiosStem']} SHA-256 {info['BiosSha256']}, got {bios_hash}. "
            "Supply the matching retail dump."
        )
    return info, bios_hash


def prepare_disc(repo: Path, project_root: Path, disc: Path, *, echo: bool = True,
                 env: dict[str, str] | None = None) -> Path:
    cmd = [
        sys.executable, str(repo / "psxrecomp" / "tools" / "prepare_disc.py"),
        "--config", str(project_root / "game.toml"),
        "--project-root", str(project_root),
        str(disc),
    ]
    log("Preparing disc: " + " ".join(cmd))
    rc, lines = run_streamed(cmd, repo, echo=echo, env=env)
    if rc != 0:
        die(f"Disc preparation failed (exit {rc}).")
    result = None
    for line in lines:
        if line.startswith("RESULT_CUE="):
            result = line[len("RESULT_CUE="):].strip()
    if not result:
        die("Disc preparation did not report RESULT_CUE.")
    cue = Path(result)
    if not cue.is_file():
        die(f"Prepared cue not found: {cue}")
    return cue.resolve()


def build_release(repo: Path, project_root: Path, info: dict, prepared_cue: Path,
                  bios: Path, jobs: int, *, echo: bool = True,
                  env: dict[str, str] | None = None) -> Path:
    bios_posix = bios.resolve().as_posix()
    cmd = [
        sys.executable, str(repo / "psxrecomp" / "tools" / "title.py"), "build",
        "--project-root", str(project_root),
        "--manifest", "title.toml",
        "--mode", "release",
        "--disc", str(prepared_cue),
        "--jobs", str(jobs),
        f"--cmake-arg=-D{info['CmakeBiosVar']}={bios_posix}",
    ]
    if info["Serial"] == "SCES-01489":
        cmd.append("--cmake-arg=-DPSX_SHELLWIN_INTERP=ON")
    log("Building release: " + " ".join(cmd))
    rc, _ = run_streamed(cmd, repo, echo=echo, env=env)
    if rc != 0:
        die(f"Build failed (exit {rc}).")
    exe = project_root / "build" / "release" / EXE_NAME
    if not exe.is_file():
        die(f"Build finished but {exe} was not produced.")
    return exe


def readme_source(repo: Path, info: dict, project_root: Path) -> Path:
    if info.get("RevisionDir"):
        cand = project_root / "runtime-README.txt"
        if cand.is_file():
            return cand
    return repo / "tools" / "runtime-README.txt"


def settings_text(disc_path: str, bios_rel: str) -> str:
    return (
        "settings_format = 2\n\n"
        "[video]\n"
        'renderer = "opengl"\n'
        'internal_resolution = "2x"\n'
        "supersample = 1\n\n"
        "[launcher]\n"
        "skip_launcher = true\n\n"
        "[disc]\n"
        f'path = "{disc_path}"\n\n'
        "[bios]\n"
        f'path = "{bios_rel}"\n'
    )


def game_toml_for_stage(build_dir: Path, disc_path: str) -> str:
    text = (build_dir / "game.toml").read_text(encoding="utf-8")
    if 'disc = "' not in text:
        raise RuntimeError("build/release/game.toml has no disc = \"...\" line to rewrite")
    import re
    return re.sub(r'disc = "[^"]*"', lambda _m: f'disc = "{disc_path}"', text, count=1)


def copy_configs(repo: Path, build_dir: Path, out_dir: Path) -> None:
    for name in ("input.ini", "keybinds.ini"):
        for source in (build_dir / name, repo / "config" / name):
            if source.is_file():
                shutil.copy2(source, out_dir / name)
                break


def stage_local(repo: Path, info: dict, project_root: Path, build_dir: Path,
                prepared_cue: Path, bios: Path, out_dir: Path) -> None:
    """Runnable folder on this machine; mirrors tools/stage_dist.ps1."""
    exe_src = build_dir / EXE_NAME
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "bios").mkdir(parents=True)
    (out_dir / "saves").mkdir()

    dst_exe = out_dir / EXE_NAME
    shutil.copy2(exe_src, dst_exe)
    dst_exe.chmod(0o755)
    os.chmod(dst_exe, 0o755)

    shutil.copy2(repo / "psxrecomp" / "bios" / "openbios.bin", out_dir / "bios" / "openbios.bin")
    shutil.copy2(repo / "psxrecomp" / "bios" / "OpenBIOS.LICENSE", out_dir / "bios" / "OpenBIOS.LICENSE")
    shutil.copy2(bios, out_dir / "bios" / info["BiosFile"])

    disc_str = prepared_cue.as_posix()
    (out_dir / "game.toml").write_text(game_toml_for_stage(build_dir, disc_str),
                                       encoding="utf-8", newline="\n")
    (out_dir / "settings.toml").write_text(settings_text(disc_str, f"bios/{info['BiosFile']}"),
                                           encoding="ascii", newline="\n")
    (out_dir / "bios.cfg").write_text(f"bios/{info['BiosFile']}\n", encoding="ascii", newline="\n")
    (out_dir / "disc.cfg").write_text(disc_str + "\n", encoding="ascii", newline="\n")

    copy_configs(repo, build_dir, out_dir)
    if (build_dir / "mods").is_dir():
        shutil.copytree(build_dir / "mods", out_dir / "mods")
    readme = readme_source(repo, info, project_root)
    if readme.is_file():
        shutil.copy2(readme, out_dir / "README.txt")
    log(f"Staged {out_dir} (BIOS {info['BiosStem']} from {bios})")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Build and stage A Bug's Life (PS1) static recompilation on Linux x86_64.",
        epilog="For the combined portable release tarball use tools/package_linux.py.",
    )
    ap.add_argument("--disc", required=True, help="Disc image (.cue, .bin, .iso or .chd)")
    ap.add_argument("--bios", required=True, help="Matching retail BIOS image (512 KiB)")
    ap.add_argument("--jobs", type=int, default=default_jobs(), help="Parallel build jobs")
    ap.add_argument("--out", default="", help="Output folder (default: dist, dist_eur or dist_usa_orig)")
    ap.add_argument("--dry-run", action="store_true", help="Print the plan without running it")
    args = ap.parse_args()

    check_host()
    repo = REPO_ROOT
    disc = Path(args.disc).expanduser()
    bios = Path(args.bios).expanduser()
    info, _ = validate_inputs(disc, bios, repo)
    project_root = repo / info["RevisionDir"] if info["RevisionDir"] else repo
    out_dir = Path(args.out).expanduser() if args.out else repo / info["DefaultOutDir"]
    if not out_dir.is_absolute():
        out_dir = (repo / out_dir).resolve()
    build_dir = project_root / "build" / "release"

    if args.dry_run:
        log(f"Project root: {project_root}")
        log(f"Prepare: {sys.executable} psxrecomp/tools/prepare_disc.py --config {project_root / 'game.toml'} "
            f"--project-root {project_root} {disc.resolve()}")
        extra = " --cmake-arg=-DPSX_SHELLWIN_INTERP=ON" if info["Serial"] == "SCES-01489" else ""
        log(f"Build:   {sys.executable} psxrecomp/tools/title.py build --project-root {project_root} "
            f"--manifest title.toml --mode release --disc <prepared-cue> --jobs {args.jobs} "
            f"--cmake-arg=-D{info['CmakeBiosVar']}={bios.resolve().as_posix()}{extra}")
        log(f"Stage:   {out_dir}")
        return 0

    env = build_env(repo)
    check_tools(env)
    ensure_engine_link(info, repo)
    prepared_cue = prepare_disc(repo, project_root, disc.resolve(), env=env)
    build_release(repo, project_root, info, prepared_cue, bios.resolve(), max(1, args.jobs), env=env)
    stage_local(repo, info, project_root, build_dir, prepared_cue, bios.resolve(), out_dir)
    exe_sha = sha256_file(out_dir / EXE_NAME)
    log(f"Built {info['Serial']}: {build_dir / EXE_NAME} (SHA-256 {exe_sha})")
    log(f"Staged to {out_dir}")
    log(f"Run: cd {out_dir} && ./{EXE_NAME}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
