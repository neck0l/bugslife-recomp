A Bug's Life (PS1, SCUS-94288, USA Original) - local static recompilation build
==============================================================================

Run
---
Windows: double-click BugsLifeRecomp.exe.
Linux:   run ./BugsLifeRecomp (in the release archive: ./run.sh --disc <cue> --bios <scph5501.bin>).

It boots straight into the game (settings.toml sets skip_launcher = true).
Add --launcher (BugsLifeRecomp.exe --launcher / ./BugsLifeRecomp --launcher)
to open the settings/launcher UI instead.

This folder does not contain the game or a retail BIOS. It reads:
  * the disc image named in game.toml / settings.toml (a BIN/CUE or CHD dump)
  * bios/scph5501.bin (your own SCPH-5501 dump; required for stable boot)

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
Verified on Windows (capture mode): boot to title, intro FMVs, audio, Flik's
Journey level select and Training Level gameplay with movement input.
Verified on Linux (scripted capture under Xvfb + Mesa llvmpipe software GL):
boot to title, FMVs, Flik's Journey level select and Training Level gameplay
with D-pad movement and non-silent audio. Interactive play, Level 1 and Memory
Card save/load were not exercised on Linux; hardware GPU rendering is untested.
Not yet tested on either platform: levels beyond Training Level for this
revision, the ending and two-player mode.
Cross-region Memory Card saves are not compatible (a USA Original save cannot
be loaded by the other revisions, or vice versa).
