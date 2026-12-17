A Bug's Life (PS1, SLUS-01538) - local static recompilation build
================================================================

Run
---
Double-click BugsLifeRecomp.exe. It boots straight into the game
(settings.toml sets skip_launcher = true).

Run BugsLifeRecomp.exe --launcher to open the settings/launcher UI instead.

This folder does not contain the game or a BIOS. It reads:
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

Status (v0.3.0-alpha)
---------------------
Verified: boot to title, intro FMVs, audio, Flik's Journey level select,
Training Level and Level 1 gameplay with movement input, and Memory Card
save/load.
Not yet tested: levels beyond Level 1, the ending and two-player mode.
Cross-region Memory Card saves are not compatible (a USA save cannot be loaded
by the Europe PAL revision, or vice versa).
