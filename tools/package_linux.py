#!/usr/bin/env python3
"""Build and package the portable Linux x86_64 release archive.

Builds all three disc revisions from your own disc dumps and matching retail
BIOS images, stages one portable folder per revision and packs them into a
single tarball:

  BugsLifeRecomp-<VERSION>-linux-x86_64/
    START_HERE.txt
    README.md
    LICENSE
    usa-rerelease/   SLUS-01538  (SCPH-5501, ABugsLife.cue)
    eur-pal/         SCES-01489  (SCPH-5502/5552, ABugsLifeEur.cue)
    usa-original/    SCUS-94288  (SCPH-5501, ABugsLifeOrig.cue)

Each revision folder contains the ELF executable, run.sh, game.toml,
settings.toml, input.ini, keybinds.ini, mods/, empty saves/, the bundled
OpenBIOS files (bios/openbios.bin + license) and README.txt. It contains no
retail BIOS, no disc image and no generated C; the user supplies those.

Example:
  python3 tools/package_linux.py \
    --usa-rerelease /path/ABugsLife.cue /path/scph5501.bin \
    --eur-pal       /path/ABugsLifeEur.cue /path/scph5502.bin \
    --usa-original  /path/ABugsLifeOrig.cue /path/scph5501.bin \
    --jobs 8 --out dist_release/BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz

The archive is written with fixed timestamps and root ownership so rebuilds
from the same inputs produce the same layout.
"""
from __future__ import annotations

import argparse
import gzip
import os
import shutil
import sys
import tarfile
from pathlib import Path, PurePosixPath

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import build_linux as bl  # noqa: E402

SLUGS = [
    ("usa-rerelease", "SLUS-01538"),
    ("eur-pal", "SCES-01489"),
    ("usa-original", "SCUS-94288"),
]
FIXED_MTIME = 1797897600  # 2026-12-22 00:00:00 UTC


def render_template(path: Path, tokens: dict[str, str]) -> str:
    text = path.read_text(encoding="utf-8")
    for key, value in tokens.items():
        text = text.replace("@" + key + "@", value)
    return text


def default_cue_name(build_dir: Path, fallback: str) -> str:
    game_toml = build_dir / "game.toml"
    if game_toml.is_file():
        for line in game_toml.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith('disc = "'):
                name = PurePosixPath(stripped.split('"')[1].replace("\\", "/")).name
                if name:
                    return name
    return fallback


def stage_portable(repo: Path, info: dict, project_root: Path, build_dir: Path,
                   dest: Path) -> None:
    """Stage a relocatable, redistribution-ready folder for one revision."""
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "bios").mkdir(parents=True)
    (dest / "saves").mkdir()

    src_exe = build_dir / bl.EXE_NAME
    if not src_exe.is_file():
        raise RuntimeError(f"Missing built executable: {src_exe}")
    shutil.copy2(src_exe, dest / bl.EXE_NAME)
    os.chmod(dest / bl.EXE_NAME, 0o755)

    shutil.copy2(repo / "psxrecomp" / "bios" / "openbios.bin", dest / "bios" / "openbios.bin")
    shutil.copy2(repo / "psxrecomp" / "bios" / "OpenBIOS.LICENSE", dest / "bios" / "OpenBIOS.LICENSE")

    cue_name = default_cue_name(build_dir, f"{info['BootExe']}.cue")
    bios_rel = f"bios/{info['BiosFile']}"
    disc_rel = f"disc/{cue_name}"
    (dest / "game.toml").write_text(bl.game_toml_for_stage(build_dir, disc_rel),
                                    encoding="utf-8", newline="\n")
    (dest / "settings.toml").write_text(bl.settings_text(disc_rel, bios_rel),
                                        encoding="ascii", newline="\n")
    (dest / "bios.cfg").write_text(bios_rel + "\n", encoding="ascii", newline="\n")
    (dest / "disc.cfg").write_text(disc_rel + "\n", encoding="ascii", newline="\n")

    bl.copy_configs(repo, build_dir, dest)
    if (build_dir / "mods").is_dir():
        shutil.copytree(build_dir / "mods", dest / "mods")
    readme = bl.readme_source(repo, info, project_root)
    if readme.is_file():
        shutil.copy2(readme, dest / "README.txt")

    run_sh = render_template(
        repo / "tools" / "linux" / "run.sh.in",
        {
            "SERIAL": info["Serial"],
            "NAME": info["Name"],
            "DEFAULT_CUE": cue_name,
            "DEFAULT_BIOS": info["BiosFile"],
            "BIOS_NAME": info["BiosFile"].upper(),
        },
    )
    run_path = dest / "run.sh"
    run_path.write_text(run_sh, encoding="utf-8", newline="\n")
    os.chmod(run_path, 0o755)
    bl.log(f"Staged portable {info['Serial']} -> {dest}")


def build_tar_gz(stage_root: Path, out_tar: Path, top_name: str) -> None:
    out_tar.parent.mkdir(parents=True, exist_ok=True)
    if out_tar.exists():
        out_tar.unlink()
    with out_tar.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
                root_info = tar.gettarinfo(str(stage_root), arcname=top_name)
                root_info.uid = root_info.gid = 0
                root_info.uname = root_info.gname = ""
                root_info.mtime = FIXED_MTIME
                root_info.mode = 0o755
                root_info.pax_headers = {}
                tar.addfile(root_info)
                paths = sorted(stage_root.rglob("*"),
                               key=lambda p: p.relative_to(stage_root).as_posix())
                for path in paths:
                    arc = top_name + "/" + path.relative_to(stage_root).as_posix()
                    ti = tar.gettarinfo(str(path), arcname=arc)
                    ti.uid = ti.gid = 0
                    ti.uname = ti.gname = ""
                    ti.mtime = FIXED_MTIME
                    ti.pax_headers = {}
                    if ti.isdir():
                        ti.mode = 0o755
                        tar.addfile(ti)
                    elif ti.isfile():
                        ti.mode = 0o755 if os.access(path, os.X_OK) and path.suffix in ("", ".sh") else 0o644
                        if path.name == bl.EXE_NAME:
                            ti.mode = 0o755
                        with path.open("rb") as fh:
                            tar.addfile(ti, fh)
                    else:
                        raise RuntimeError(f"Unexpected non-regular file in stage: {path}")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Build and package the portable Linux x86_64 release archive.",
    )
    ap.add_argument("--out", default="", help="Output .tar.gz (default: dist_release/BugsLifeRecomp-<VERSION>-linux-x86_64.tar.gz)")
    ap.add_argument("--jobs", type=int, default=bl.default_jobs(), help="Parallel build jobs")
    ap.add_argument("--stage-dir", default="", help="Where portable folders are staged (default: build/linux-package)")
    ap.add_argument("--usa-rerelease", nargs=2, metavar=("DISC", "BIOS"), required=True)
    ap.add_argument("--eur-pal", nargs=2, metavar=("DISC", "BIOS"), required=True)
    ap.add_argument("--usa-original", nargs=2, metavar=("DISC", "BIOS"), required=True)
    ap.add_argument("--dry-run", action="store_true", help="Print the plan without building")
    args = ap.parse_args()

    bl.check_host()
    repo = REPO_ROOT
    version = (repo / "VERSION").read_text(encoding="utf-8").strip()
    top_name = f"BugsLifeRecomp-{version}-linux-x86_64"
    out_tar = Path(args.out).expanduser() if args.out else repo / "dist_release" / f"{top_name}.tar.gz"
    if not out_tar.is_absolute():
        out_tar = (repo / out_tar).resolve()
    stage_dir = Path(args.stage_dir).expanduser() if args.stage_dir else repo / "build" / "linux-package"
    if not stage_dir.is_absolute():
        stage_dir = (repo / stage_dir).resolve()
    stage_root = stage_dir / top_name
    inputs = {
        "usa-rerelease": getattr(args, "usa_rerelease"),
        "eur-pal": getattr(args, "eur_pal"),
        "usa-original": getattr(args, "usa_original"),
    }

    env = bl.build_env(repo)
    if not args.dry_run:
        bl.check_tools(env)

    # Validate all three inputs before building anything.
    jobs_plan = []
    for slug, serial in SLUGS:
        disc = Path(inputs[slug][0]).expanduser().resolve()
        bios = Path(inputs[slug][1]).expanduser().resolve()
        info, _ = bl.validate_inputs(disc, bios, repo)
        if info["Serial"] != serial:
            bl.die(f"--{slug} expects {serial}, but {disc} was detected as {info['Serial']} ({info['Name']}).")
        jobs_plan.append((slug, disc, bios, info))
    if args.dry_run:
        for slug, disc, bios, info in jobs_plan:
            bl.log(f"[{slug}] would build {info['Serial']} from {disc} with {bios} -> {stage_root / slug}")
        bl.log(f"[package] would write {out_tar}")
        return 0

    if stage_root.exists():
        shutil.rmtree(stage_root)
    stage_root.mkdir(parents=True)
    for slug, disc, bios, info in jobs_plan:
        project_root = repo / info["RevisionDir"] if info["RevisionDir"] else repo
        bl.ensure_engine_link(info, repo)
        prepared_cue = bl.prepare_disc(repo, project_root, disc, env=env)
        bl.build_release(repo, project_root, info, prepared_cue, bios, max(1, args.jobs), env=env)
        stage_portable(repo, info, project_root, project_root / "build" / "release", stage_root / slug)

    shutil.copy2(repo / "README.md", stage_root / "README.md")
    shutil.copy2(repo / "LICENSE", stage_root / "LICENSE")
    start_here = render_template(repo / "tools" / "linux" / "START_HERE.txt.in", {"VERSION": version})
    (stage_root / "START_HERE.txt").write_text(start_here, encoding="utf-8", newline="\n")

    build_tar_gz(stage_root, out_tar, top_name)
    bl.log(f"Packaged {out_tar} ({out_tar.stat().st_size} bytes, SHA-256 {bl.sha256_file(out_tar)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
