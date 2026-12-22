A Bug's Life (PS1, SCES-01489, Europe PAL) - local static recompilation build
============================================================================

Run
---
Windows: double-click BugsLifeRecomp.exe.
Linux:   run ./BugsLifeRecomp (in the release archive: ./run.sh --disc <cue> --bios <scph5502.bin>).

It boots straight into the game (settings.toml sets skip_launcher = true).
Add --launcher (BugsLifeRecomp.exe --launcher / ./BugsLifeRecomp --launcher)
to open the settings/launcher UI instead.

This folder does not contain the game or a retail BIOS. It reads:
  * the disc image named in game.toml / settings.toml (a BIN/CUE or CHD dump)
  * bios/scph5502.bin (your own PAL SCPH-5502/5552 dump; required for stable boot)

The OpenBIOS fallback in bios/openbios.bin is bundled for reference, but this
title stalls after the Disney Interactive FMV under OpenBIOS's allocator.

Controls
--------
Keyboard (keybinds.ini):
  Arrow keys = D-pad        X = Cross      S = Circle
  Z = Square                A = Triangle   Return = Start
  Right Shift = Select      Q/W = L1/R1    E/R = L2/R2

Gamepad (input.ini): standard SDL/Xbox layout (left stick/D-pad move,
A = Cross, B = Circle, X = Square, Y = Triangle, Start, Back).

Status (v0.5.0-alpha)
---------------------
Verified on Windows: boot to title, intro FMVs, audio, Flik's Journey level
select, Training Level and Level 1 gameplay with movement input, and Memory
Card save/load.
Verified on Linux (scripted capture under Xvfb + Mesa llvmpipe software GL):
boot to title, FMVs, Flik's Journey level select and Training Level gameplay
with D-pad movement and non-silent audio. Interactive play, Level 1 and Memory
Card save/load were not exercised on Linux; hardware GPU rendering is untested.
Not yet tested: levels beyond Level 1, the ending and two-player mode.
Cross-region Memory Card saves are not compatible (a Europe PAL save cannot be
loaded by the USA revisions, or vice versa).
