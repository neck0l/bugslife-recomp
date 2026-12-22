#!/usr/bin/env bash
# Scripted capture check of a staged Linux build under Xvfb (software OpenGL).
#
# Usage:
#   tools/verify_linux.sh --dir <staged folder> --disc <cue> --bios <bin> --out <capture dir>
#                         [--script <input script>] [--from N] [--to N] [--exit-at-frame N]
#                         [--size 960x720] [--every 250]
#
# The staged folder is the one produced by tools/build_linux.py (dist/, dist_eur/,
# dist_usa_orig/) or a revision folder from the release archive. The route input
# script and frame window default to the revision recorded in game.toml:
#   SLUS-01538: tools/linux/input/usa-rerelease.txt, frames 7250..13000
#   SCES-01489: tools/linux/input/eur-pal.txt,       frames  500..13000
#   SCUS-94288: tools/linux/input/usa-original.txt,  frames  500..13000
# Requires: xvfb-run (xvfb), Mesa software GL (LIBGL_ALWAYS_SOFTWARE=1).
set -euo pipefail

HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DIR=""; DISC=""; BIOS=""; OUT=""; SCRIPT=""; FROM=""; TO=""; EXIT_AT=""; SIZE="960x720"; EVERY="250"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dir) DIR="${2:?}"; shift 2 ;;
    --disc) DISC="${2:?}"; shift 2 ;;
    --bios) BIOS="${2:?}"; shift 2 ;;
    --out) OUT="${2:?}"; shift 2 ;;
    --script) SCRIPT="${2:?}"; shift 2 ;;
    --from) FROM="${2:?}"; shift 2 ;;
    --to) TO="${2:?}"; shift 2 ;;
    --exit-at-frame) EXIT_AT="${2:?}"; shift 2 ;;
    --size) SIZE="${2:?}"; shift 2 ;;
    --every) EVERY="${2:?}"; shift 2 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$DIR" && -n "$DISC" && -n "$BIOS" && -n "$OUT" ]] || { echo "need --dir --disc --bios --out" >&2; exit 2; }
DIR="$(cd "$DIR" && pwd)"
DISC="$(realpath -- "$DISC")"
BIOS="$(realpath -- "$BIOS")"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
SERIAL="$(sed -n 's/^id = "\([A-Z0-9-]*\)".*/\1/p' "$DIR/game.toml" | head -1)"
case "$SERIAL" in
  SLUS-01538) SCRIPT="${SCRIPT:-$HERE/linux/input/usa-rerelease.txt}"; FROM="${FROM:-7250}"; TO="${TO:-13000}"; EXIT_AT="${EXIT_AT:-13000}" ;;
  SCES-01489) SCRIPT="${SCRIPT:-$HERE/linux/input/eur-pal.txt}";       FROM="${FROM:-500}";  TO="${TO:-13000}"; EXIT_AT="${EXIT_AT:-13000}" ;;
  SCUS-94288) SCRIPT="${SCRIPT:-$HERE/linux/input/usa-original.txt}";  FROM="${FROM:-500}";  TO="${TO:-13000}"; EXIT_AT="${EXIT_AT:-13000}" ;;
  *) echo "unrecognised serial in $DIR/game.toml: '$SERIAL'" >&2; exit 2 ;;
esac
SCRIPT="$(realpath -- "$SCRIPT")"
cp -f "$SCRIPT" "$OUT/script.txt"
echo "Verifying $SERIAL in $DIR: frames $FROM..$TO (exit $EXIT_AT), capture every $EVERY at $SIZE"
cd "$DIR"
set +e
LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy xvfb-run -a -s "-screen 0 1280x800x24" \
  ./BugsLifeRecomp --no-launcher --game "$DIR/game.toml" --disc "$DISC" --bios "$BIOS" \
  --exit-at-frame "$EXIT_AT" --capture-out "$OUT" --capture-every "$EVERY" \
  --capture-from "$FROM" --capture-to "$TO" --capture-size "$SIZE" \
  --capture-wav "$OUT/audio.wav" --input-script "$OUT/script.txt" \
  > "$OUT/out.log" 2> "$OUT/err.log"
rc=$?
set -e
echo "exit=$rc frames_written=$(ls "$OUT"/frame_*.png 2>/dev/null | wc -l)"
grep -E 'disc region|bios_backend|OpenGL context created|capture: done|bios phase' "$OUT/out.log" | sed 's/^/  /' || true
grep -E 'guest instructions|VBlank rows' "$OUT/err.log" | sed 's/^/  /' || true
exit "$rc"
