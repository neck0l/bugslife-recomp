A Bug's Life (PS1, SCUS-94288, USA Original) - local static recompilation build
==============================================================================

Run
---
Windows: double-click BugsLifeRecomp.exe.
Linux:   run ./BugsLifeRecomp (in the release archive: ./run.sh --disc <cue> --bios <scph5501.bin>).

The game boots straight into the title screen (settings.toml sets skip_launcher = true). Add --launcher (BugsLifeRecomp.exe --launcher / ./BugsLifeRecomp --launcher) to open the settings/launcher UI instead.

This folder does not contain the game or a retail BIOS. It reads:
  * the disc image named in game.toml / settings.toml (a BIN/CUE or CHD dump)
  * bios/scph5501.bin (your own SCPH-5501 dump; required)

bios/openbios.bin is bundled for reference, but the game stalls after the Disney Interactive FMV under OpenBIOS's allocator. Use the retail BIOS.

Controls
--------
Keyboard (keybinds.ini):
  Arrow keys = D-pad        X = Cross      S = Circle
  Z = Square                A = Triangle   Return = Start
  Right Shift = Select      Q/W = L1/R1    E/R = L2/R2

Gamepad (input.ini): standard SDL/Xbox layout (left stick/D-pad move, A = Cross, B = Circle, X = Square, Y = Triangle, Start, Back).

Status (v0.5.0-alpha)
---------------------
Windows (capture mode): verified through boot, intro FMVs, audio, Flik's Journey level select and Training Level gameplay with movement input.
Linux (scripted capture under Xvfb + Mesa llvmpipe software GL): boot, FMVs, title, Flik's Journey level select, Training Level gameplay with D-pad movement and non-silent audio. Interactive play, Level 1, Memory Card save/load and hardware GPU rendering were not exercised on Linux.
Not yet tested on either platform: levels beyond Training Level for this revision, the ending and two-player mode.
Cross-region Memory Card saves are not compatible (a USA Original save cannot be loaded by the other revisions, or vice versa).
