# docs/ — A Bug's Life Recompiled static site (GitHub Pages root)

Static, self-contained site for the **A Bug's Life Recompiled** project (PS1, 1998; USA Rerelease `SLUS-01538`, Europe PAL `SCES-01489`, USA Original `SCUS-94288`).
No build step, no external fonts, no CDNs, no analytics, no cookies. Target URL: <https://neck0l.github.io/bugslife-recomp/>.

The two existing technical documents in this folder (`FEASIBILITY-AND-BLUEPRINT.md`, `IMPLEMENTATION-REPORT.md`) and `media/preview.png` are kept in place and are served as static files; the new site does not depend on them.

## Files

| Path | What it is |
|---|---|
| `index.html` | Single-page site: hero, What is this?, The Plan (picnic-blanket checklist), Tracker, Screenshots, Download, Links, footer. Contains a baked-in fallback snapshot of the tracker. |
| `styles.css` | All styling (twilight sky blues, clover greens, logo yellow, amber dirt, a blue gingham picnic blanket for the checklist and CRT-framed captures). |
| `app.js` | Fetches `data/tracker.json` and re-renders the tracker blocks; handles copy buttons and nav scroll-spy. Falls back to the inline snapshot when `fetch` fails (e.g. `file://`). |
| `data/tracker.json` | **Single source of truth** for tracker numbers, labels, workstreams, milestones, the 21 static overlays, verification runs, disc revisions, release info and checksums. |
| `assets/favicon.svg` | Original pixel leaf-and-ladybug favicon (SVG). |
| `tools/sync_fallback.mjs` | Optional Node helper that refreshes the inline fallback blocks in `index.html` from `data/tracker.json` using the renderers in `app.js`. CRLF-safe. |
| `media/*.webp` | Real 960×720 captures, converted to WebP (quality 84) with no cropping, scaling or compositing. See **Captures** below. |
| `media/preview.png` | Existing two-up composite used by the repository README; kept unchanged and not used on the site. |

## Preview locally

```powershell
# Option A: static server (live tracker.json fetch), run from the repository root
python -m http.server 8765 --bind 127.0.0.1 --directory docs
# open http://127.0.0.1:8765/

# Option B: just open docs\index.html in a browser (file://)
# The page shows the inline fallback snapshot and a "Built-in snapshot (inline fallback)" pill.
```

## Updating the tracker

Edit `docs/data/tracker.json`:

- `overall.percent` — headline percentage (currently `75`). Keep it equal to the weighted result of `tracks[]`; the page computes the weighted result and shows a warning if the declared value drifts by more than 0.05.
- `tracks[]` — the 9 weighted workstreams (`weight` sums to 100, `value` 0–100, `state`: `verified` / `wip` / `untested`, `state_label`).
  Verified workstreams count at full weight, untested ones count as 0% until a verification run covers them. No partial credit is guessed.
  Current weights: disc & boot EXE analysis 10, boot EXE recompilation 10, 21 static overlays 15, Windows Level 1 + Memory Card save/load on USA Rerelease + Europe PAL 20, Windows USA Original capture route 5, Linux builds + scripted capture routes for all three revisions 15 = **75 verified**; levels beyond Level 1 / ending / two-player 15, Linux hardware GPU + interactive play + Level 1 + save/load + `.chd`/`.iso` input 5, audio by ear 5 = **25 untested**.
- `stats[]` — the six snapshot cards.
- `milestones[]` — 21 checklist items with `state: "verified" | "untested"` and an evidence `note`. Rendered twice: as tick boxes in **The Plan** and as rows in the **Milestone ledger** table.
- `overlays[]` — 21 fixed-address overlay images for the USA Rerelease: slot, member, role/entries, load base, size, variants (from the USA Rerelease `AOT_STATIC_AUDIT.json`), SHA-256 and state. Europe PAL has its own 21 images at `+0xA0` addresses (4,319 variants); USA Original differs only in `BITS/MEMORY.BIN` (4,317 variants).
- `runs[]` — verification runs table (run, dir, platform/bios, frames & captures, native %, interpreted, note, state).
- `revisions[]` — the three disc revisions with digests, TOC fingerprints, BIOS, EXE hashes and per-revision numbers.
- `release` — tag `v0.5.0-alpha`, assets, sizes and SHA-256 values.
- `checksums[]` — rows in the Download checksum table. A row with `"value": null` and `"copy": false` renders as a note without a copy button.
- `meta.snapshot` — snapshot date shown next to the data source pill; `meta.version` / `meta.stage` feed the pill and footer chips.

After editing `tracker.json`, the live site (over HTTP / GitHub Pages) picks the changes up on reload.
To also refresh the `file://` fallback baked into `index.html` (and keep no-JS visitors in sync):

```powershell
node docs\tools\sync_fallback.mjs
```

Always run `sync_fallback.mjs` after any `tracker.json` change before committing, and check `git diff docs/index.html`.
It should report `0 block(s) refreshed, 0 missing marker(s)` on a clean tree. The fallback blocks are delimited by
`<!-- fallback:<name>:start -->` / `<!-- fallback:<name>:end -->` for the 11 blocks in `app.js`'s `BLOCKS`.

## Release metadata (v0.5.0-alpha)

| Asset | Size (bytes) | SHA-256 |
|---|---|---|
| `BugsLifeBuilder.exe` | 35,328 | `2ba8eb591abb0074c32f486e6a67d142afef09e619f4e9377abd7cf5164f2aa1` |
| `BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz` | 36,108,153 | `90072021cd50e4b7a6268e267a4961dee298aa233149ac24db87b98f83154398` |
| `bugslife-recomp-v0.5.0-alpha-src.zip` | 15,742,917 | `0af6661e8680ab859921768713e852b8d2b4e86814c0c863d55f8ecbcb71132a` |
| `SHA256SUMS.txt` | 302 | `0f97610106e1cc40a237c4c07623ed77c91c67943a72e374b274fca8927628de` (not listed in the table) |
| `RELEASE_MANIFEST.json` | 6,886 | `01cb5c7306ede70286848a901c68995e93af2325602b7c21a82b87258f3dbf5b` (not listed in the table) |

When a release asset changes or a new release is cut:

1. Update `release`, `checksums[]`, `meta.version`, `meta.snapshot` in `tracker.json`.
2. Update the matching static HTML in `index.html`: the hero badge/facts (`#home`), `og:description`, and the Download buttons and filenames (`#download`).
3. If verification numbers changed, update `runs[]`, `stats[]`, `milestones[]`, `tracks[]` and `overall.percent` in `tracker.json`, plus the static copy in `index.html`.
4. Run `node docs\tools\sync_fallback.mjs`.

## Captures

All six `media/*.webp` files are real, unedited 960×720 frames converted with Pillow (`quality=84`, `method=6`) without cropping, scaling or compositing.
Source PNGs are local verification artifacts outside the repository; SHA-1 identifies the exact source frame and SHA-256 identifies the committed WebP.

| WebP | Source PNG (local) | Source SHA-1 | WebP SHA-256 | What it shows |
|---|---|---|---|---|
| `title.webp` | `runs/r_boot3/frame_007600.png` | `8ff99fb316e49681ad6591a87ed75414431fd4e3` | `15d08ef1619c6e0f8e25b1f11a61444d66153ebf588374c6134c92cd53e0f302` | USA Rerelease title screen with "Press START button" (Windows, static-overlay boot capture, frame 7600) |
| `fmv.webp` | `runs/r_boot3/frame_006400.png` | `fe81b0187ac082df0275f7ea2120dde8855f159f` | `eb7b87b23094dfa97cf29b8c0f072f62776b9f663bad1c5ea33477a33146fa57` | USA Rerelease intro FMV (`INTRO.STR`) frame 6400 |
| `level-select.webp` | `runs/dist_verify/frame_008500.png` | `052201af9181406b9aeac6cab3ada5e170d8c7ff` | `7fae12b26ebfa3125ee5d67dd016f502a81ccead09e4f9e6b4f880f46a7bc4a0` | USA Rerelease "Flik's Journey" level select, `training` selected (staged release exe, frame 8500) |
| `gameplay.webp` | `runs/dist_verify/frame_011750.png` | `8acd200af6bf97e0f76f114e87b7f5be2a33f57e` | `61340bbef3e4d6ab003239da157bdccadc3a922dbe8be5d0b2148bc3b79e24c7` | USA Rerelease Training Level: Flik, tutorial ant, "x6" sign, HUD item (frame 11750) |
| `gameplay-run.webp` | `runs/dist_verify/frame_012500.png` | `9f1d1c4eeb35cc07012742f97f96f804d109f345` | `80c5db2532e27f53a903b3cfa092204914859a359a197ad01580f9033108faeb` | USA Rerelease Training Level: Flik running under D-pad input (frame 12500) |
| `linux-gameplay.webp` | `linux-release-frames/frame_011750.png` | `ab3c025f3070035046435829f2d44d8c8ca266a3` | `cdb659aa3e87aa4eae826eaba5fc32767105ca0ef82da68d74c2168af2238a8c` | Linux x86_64 release tarball (`usa-rerelease/`), Mesa llvmpipe, frame 11750 |

Notes on the sources:

- `runs/r_boot3` is the 14,001-VBlank USA Rerelease boot + attract-mode capture (debug build with static overlays linked, 4× internal resolution, SCPH-5501), logged in `docs/IMPLEMENTATION-REPORT.md`: 5,527,545,826 native (99.976%) / 1,313,320 interpreted, 21 PNG at 960×720, `handlers=14002`. Title appears at 7600 with "Press START button" visible; attract-mode demo runs 8800–11600.
- `runs/dist_verify` is the staged release `dist\BugsLifeRecomp.exe` USA Rerelease run on Windows (RX 7900 XTX): 13,000 frames, 5,173,583,999→5,173,593,999 native (99.977%) / 1,165,120 interpreted, 24 PNG at 960×720, exit 0, 4,226,985 audio samples.
- The Linux frame comes from the published `BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz` (SHA-256 `90072021…54398`), extracted in `psxrecomp-linux:bookworm` and run under Xvfb + Mesa llvmpipe with the USA Rerelease route:

```bash
# inside psxrecomp-linux:bookworm; /out = host work dir, /disc and /bios mounted read-only
tar -xzf /out/BugsLifeRecomp-0.5.0-alpha-linux-x86_64.tar.gz -C /tmp/pkg
cd /tmp/pkg/BugsLifeRecomp-0.5.0-alpha-linux-x86_64/usa-rerelease
env -i PATH=/usr/bin:/bin HOME=/tmp/home LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy \
  xvfb-run -a -s "-screen 0 1280x800x24" \
  ./run.sh --disc /disc/ABugsLife.cue --bios /bios/scph5501.bin \
  --exit-at-frame 13000 --capture-out /out/linux-release-frames \
  --capture-every 250 --capture-from 7250 --capture-to 13000 --capture-size 960x720 \
  --capture-wav /out/linux-release-frames/audio.wav --input-script /out/input-usa-rerelease.txt
```

Run result: exit 0; `disc region NTSC-U (serial SLUS-01538)`, `image=SCPH-5501`, `OpenGL 4.5 (Core Profile) Mesa 22.3.6; llvmpipe (LLVM 15.0.6, 256 bits)`, `bios phase: end=game_entry frame=163`, `capture: done frames_written=24 audio_samples=4226985 present_size=960x720 handlers=13002`, 13,001 VBlank rows, 5,173,593,999 native (99.977%) / 1,165,120 interpreted (0.023%), game-thread cost mean 40.2 µs / max 6,471.3 µs. Against the Windows `runs/dist_verify` baseline: 24 frames compared, 1 pixel-identical (frame 9000), max mean absolute difference 0.0875/255; `audio.wav` 16,907,984 bytes, SHA-256 `8a4093a0f83ea701174ce60984c82bb3741d2f322373b2e2c0d74f87219b66b0`, byte-identical to the Windows WAV.

- Do not replace these files with mockups, upscales, composites or AI-generated images. `media/preview.png` is the pre-existing README composite and is intentionally not used by the site.

## Notes

- External links point at `github.com/neck0l/bugslife-recomp` (repo, releases, release assets), `neck0l.github.io/bugslife-recomp/`, `recomp.fyi/game/a-bugs-life-ps1`, `github.com/RetroPortingToolKit/psxrecomp` and `github.com/RetroPortingToolKit/recomp-ui`.
- Only `.webp` and `.svg` images are added to `docs/` by the site; `media/preview.png` predates the site and is kept as-is.
- `docs/media/*.webp` are real game captures and remain the property of their respective owners; the project is an unofficial fan project and ships no game data or BIOS image.
- `index.html` is plain HTML + CSS + one small script; there are no cookies, analytics, external fonts, CDN assets or remote images. The only network request is the same-origin `data/tracker.json` fetch.
