# Stages a runnable release folder from a psxrecomp build output.
# The disc image and the retail SCPH-5501 BIOS are supplied by the user and
# copied into the staged folder locally; they are ignored by Git.
param(
    [Parameter(Mandatory=$true)][string]$DiscCue,
    [string]$Bios = '',
    [string]$BuildDir = '',
    [string]$ExeSource = '',
    [string]$OutDir = '',
    [string]$ToolchainBin = ''
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
if (-not $BuildDir) { $BuildDir = Join-Path $repo 'build\release' }
if (-not $ExeSource) { $ExeSource = Join-Path $BuildDir 'BugsLifeRecomp.exe' }
if (-not $OutDir) { $OutDir = Join-Path $repo 'dist' }
if (-not $Bios) { $Bios = Join-Path $repo 'bios\scph5501.bin' }
if (-not $ToolchainBin) { $ToolchainBin = Join-Path $repo 'toolchain\cmake-clang-v1\bin' }

foreach ($required in @($ExeSource, $Bios, $DiscCue)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Missing required input: $required" }
}

if (Test-Path -LiteralPath $OutDir) { Remove-Item -Recurse -Force -LiteralPath $OutDir }
New-Item -ItemType Directory -Force -Path $OutDir, "$OutDir\bios", "$OutDir\saves" | Out-Null

Copy-Item -LiteralPath $ExeSource -Destination "$OutDir\BugsLifeRecomp.exe" -Force

# MinGW runtime DLLs needed beside the executable.
foreach ($dll in 'libc++.dll', 'libunwind.dll', 'libwinpthread-1.dll') {
    $candidates = @((Join-Path $BuildDir $dll), (Join-Path $ToolchainBin $dll))
    $found = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    if (-not $found) { throw "Missing $dll (looked beside the build and in $ToolchainBin)" }
    Copy-Item -LiteralPath $found -Destination "$OutDir\$dll" -Force
}

# Bundled MIT OpenBIOS + the user's SCPH-5501 dump (the retail kernel is what
# avoids the OpenBIOS free() stall in this title).
Copy-Item -LiteralPath (Join-Path $repo 'psxrecomp\bios\openbios.bin') -Destination "$OutDir\bios\openbios.bin" -Force
Copy-Item -LiteralPath (Join-Path $repo 'psxrecomp\bios\OpenBIOS.LICENSE') -Destination "$OutDir\bios\OpenBIOS.LICENSE" -Force
Copy-Item -LiteralPath $Bios -Destination "$OutDir\bios\scph5501.bin" -Force

$disc = (Resolve-Path -LiteralPath $DiscCue).Path -replace '\\', '/'
$gameToml = Get-Content -LiteralPath (Join-Path $BuildDir 'game.toml') -Raw
$gameToml = $gameToml -replace 'disc = "[^"]*"', ('disc = "' + $disc + '"')
$gameToml = $gameToml -replace 'window_title = "[^"]*"', 'window_title = "A Bug''s Life Recompiled"'
Set-Content -LiteralPath "$OutDir\game.toml" -Value $gameToml -Encoding UTF8 -NoNewline

@"
settings_format = 2

[video]
renderer = "opengl"
internal_resolution = "2x"
supersample = 1

[launcher]
skip_launcher = true

[disc]
path = "$disc"

[bios]
path = "bios/scph5501.bin"
"@ | Set-Content -LiteralPath "$OutDir\settings.toml" -Encoding ASCII
Set-Content -LiteralPath "$OutDir\bios.cfg" -Value 'bios/scph5501.bin' -Encoding ASCII
Set-Content -LiteralPath "$OutDir\disc.cfg" -Value $disc -Encoding ASCII

foreach ($name in 'input.ini', 'keybinds.ini') {
    foreach ($source in @((Join-Path $BuildDir $name), (Join-Path $repo "config\$name"))) {
        if (Test-Path -LiteralPath $source) {
            Copy-Item -LiteralPath $source -Destination (Join-Path $OutDir $name) -Force
            break
        }
    }
}
if (Test-Path -LiteralPath (Join-Path $BuildDir 'mods')) {
    Copy-Item -LiteralPath (Join-Path $BuildDir 'mods') -Destination "$OutDir\mods" -Recurse -Force
}
$runtimeReadme = Join-Path $PSScriptRoot 'runtime-README.txt'
if (Test-Path -LiteralPath $runtimeReadme) {
    Copy-Item -LiteralPath $runtimeReadme -Destination "$OutDir\README.txt" -Force
}
Write-Output "Staged $OutDir"
Get-ChildItem -LiteralPath $OutDir -Force | Select-Object Mode, Name, Length | Format-Table -AutoSize
