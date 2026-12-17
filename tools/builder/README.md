# BugsLifeBuilder

Lightweight WinForms builder/launcher for local builds of *A Bug's Life*.

- `BugsLifeBuilder.cs` is a pure open-source UI wrapper compiled with the built-in
  .NET Framework 4.x C# compiler (no game runtime, emulator, or third-party
  binary is linked).
- It contains **no game code, lifted C, overlay shards, disc data, or BIOS
  bytes**. It only guides the user through selecting their own disc (`.cue` or
  `.chd`) and matching retail BIOS (`.bin`), then invokes the local
  `tools/build.ps1` / `psxrecomp` pipeline and launches the staged game.
- Disc revision detection (SLUS-01538 USA Rerelease, SCES-01489 Europe PAL,
  SCUS-94288 USA Original), CHD reader setup and official toolchain
  download/install are handled by `tools/revision_tool.py` using the
  repository's `psxrecomp` Python tools.
- If the portable `cmake-clang-v1` toolchain is missing, the builder offers to
  download the official `RetroPortingToolKit/RetroPorting-Toolchains` release
  pack and links to its releases page if a manual download is preferred.

## Build

```powershell
powershell -ExecutionPolicy Bypass -File tools\build_builder.ps1
```

Output is staged in the ignored `dist_builder\` folder:

```text
dist_builder\BugsLifeBuilder.exe
```

Double-click `dist_builder\BugsLifeBuilder.exe`, select your disc and BIOS, and
click **Build & Launch**. The staged game is written to `dist\`,
`dist_eur\` or `dist_usa_orig\` depending on the detected revision.

Headless verification helpers (no window is opened):

```powershell
BugsLifeBuilder.exe --self-test
BugsLifeBuilder.exe --detect --disc C:\path\to\game.cue --bios C:\path\to\scph5501.bin
```
