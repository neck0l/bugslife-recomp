#requires -Version 5.1
<#
.SYNOPSIS
  Unified build and stage wrapper for A Bug's Life (PS1) static recompilation.

.DESCRIPTION
  Detects the disc revision from SYSTEM.CNF (.cue, .chd, .bin or .iso),
  checks the supplied retail BIOS matches that revision, prepares the disc,
  builds the release executable and stages a runnable folder.

  Supported revisions:
    SLUS-01538  USA Rerelease  (SCPH-5501 BIOS) -> stages dist\
    SCES-01489  Europe PAL     (SCPH-5552 BIOS) -> stages dist_eur\
    SCUS-94288  USA Original   (SCPH-5501 BIOS) -> stages dist_usa_orig\

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin
  powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLife.chd -Bios C:\path\to\scph5502.bin
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Disc,
    [Parameter(Mandatory=$true)][string]$Bios,
    [string]$ToolchainDir = '',
    [int]$Jobs = 8,
    [string]$OutDir = '',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$revisionTool = Join-Path $PSScriptRoot 'revision_tool.py'

if (-not (Test-Path -LiteralPath $Disc -PathType Leaf)) {
    throw "Disc file not found: $Disc"
}
if (-not (Test-Path -LiteralPath $Bios -PathType Leaf)) {
    throw "BIOS file not found: $Bios"
}
$discFull = (Resolve-Path -LiteralPath $Disc).Path
$ext = [System.IO.Path]::GetExtension($discFull).ToLowerInvariant()

function Resolve-Toolchain {
    param([string]$Requested)
    $candidates = @()
    if ($Requested) { $candidates += $Requested }
    if ($env:PSXRECOMP_TOOLCHAIN_DIR) { $candidates += $env:PSXRECOMP_TOOLCHAIN_DIR }
    $candidates += (Join-Path $repo 'toolchain\cmake-clang-v1')
    foreach ($cand in $candidates) {
        if (-not $cand) { continue }
        if (Test-Path -LiteralPath (Join-Path $cand 'bin\cmake.exe')) {
            return (Resolve-Path -LiteralPath $cand).Path
        }
        if (Test-Path -LiteralPath (Join-Path $cand 'cmake.exe')) {
            return (Split-Path -Parent (Resolve-Path -LiteralPath $cand).Path)
        }
    }
    $tcOut = & python $revisionTool resolve-toolchain --repo $repo 2>&1
    $tcLine = $tcOut | Where-Object { "$_" -match '^TOOLCHAIN_JSON=' } | Select-Object -Last 1
    if ($tcLine) {
        $tc = ("$tcLine" -replace '^TOOLCHAIN_JSON=', '') | ConvertFrom-Json
        return (Split-Path -Parent $tc.bin)
    }
    return $null
}

$resolvedToolchain = Resolve-Toolchain -Requested $ToolchainDir
if (-not $resolvedToolchain -or -not (Test-Path -LiteralPath (Join-Path $resolvedToolchain 'bin\cmake.exe'))) {
    throw "Toolchain not found. Extract cmake-clang-v1-windows-x64.zip under toolchain\cmake-clang-v1, set PSXRECOMP_TOOLCHAIN_DIR, pass -ToolchainDir, or run tools\BugsLifeBuilder.exe to download the official pack."
}
$env:PSXRECOMP_TOOLCHAIN_DIR = $resolvedToolchain
$env:Path = (Join-Path $resolvedToolchain 'bin') + ';' + $env:Path

if ($ext -eq '.chd') {
    $chdOut = & python $revisionTool ensure-chd --repo $repo 2>&1
    $chdRc = $LASTEXITCODE
    foreach ($line in $chdOut) {
        $s = "$line"
        if ($s -notmatch '^CHD_JSON=') { Write-Host $s }
    }
    $chdLine = $chdOut | Where-Object { "$_" -match '^CHD_JSON=' } | Select-Object -Last 1
    if ($chdRc -ne 0 -or -not $chdLine) {
        throw "CHD support could not be prepared (libchdr build failed)."
    }
    $chdInfo = ("$chdLine" -replace '^CHD_JSON=', '') | ConvertFrom-Json
    $env:PSXRECOMP_LIBCHDR = $chdInfo.libchdr
}

$detectOut = & python $revisionTool detect --disc $discFull --repo $repo 2>&1
$detectRc = $LASTEXITCODE
foreach ($line in $detectOut) {
    $s = "$line"
    if ($s -notmatch '^DETECT_JSON=') { Write-Host $s }
}
$detectLine = $detectOut | Where-Object { "$_" -match '^DETECT_JSON=' } | Select-Object -Last 1
if ($detectRc -ne 0 -or -not $detectLine) {
    throw "Disc revision detection failed for $discFull."
}
$info = ("$detectLine" -replace '^DETECT_JSON=', '') | ConvertFrom-Json
Write-Host ("Detected {0} ({1}), boot EXE {2}" -f $info.Serial, $info.Name, $info.BootExe)

$biosFull = (Resolve-Path -LiteralPath $Bios).Path
$biosHash = (Get-FileHash -LiteralPath $biosFull -Algorithm SHA256).Hash.ToLowerInvariant()
if ($biosHash -ne $info.BiosSha256) {
    throw ("BIOS mismatch for {0} ({1}): expected {2} SHA-256 {3}, got {4}. Supply a matching retail dump." -f $info.Serial, $info.Name, $info.BiosStem, $info.BiosSha256, $biosHash)
}

$revisionDir = ($info.RevisionDir -replace '/', '\')
$projectRoot = if ($revisionDir) { Join-Path $repo $revisionDir } else { $repo }
$gameConfig = Join-Path $projectRoot 'game.toml'

if ($revisionDir) {
    $link = Join-Path $projectRoot 'psxrecomp'
    if (-not (Test-Path -LiteralPath $link)) {
        $target = Join-Path $repo 'psxrecomp'
        if ($env:OS -eq 'Windows_NT') {
            New-Item -ItemType Junction -Path $link -Target $target | Out-Null
        } else {
            New-Item -ItemType SymbolicLink -Path $link -Target $target | Out-Null
        }
        Write-Host "Created local engine link $link -> $target"
    }
}

$biosPosix = $biosFull -replace '\\', '/'
if ($OutDir) {
    $outFull = if ([System.IO.Path]::IsPathRooted($OutDir)) { $OutDir } else { Join-Path $repo $OutDir }
} else {
    $outFull = Join-Path $repo $info.DefaultOutDir
}
$buildDir = Join-Path $projectRoot 'build\release'
$exeSource = Join-Path $buildDir 'BugsLifeRecomp.exe'

$prepArgs = @(
    'psxrecomp\tools\prepare_disc.py',
    '--config', $gameConfig,
    '--project-root', $projectRoot,
    $info.DiscPath
)
$buildArgs = @(
    'psxrecomp\tools\title.py', 'build',
    '--project-root', $projectRoot,
    '--manifest', 'title.toml',
    '--mode', 'release',
    '--disc', '<prepared-cue>',
    '--jobs', "$Jobs",
    "--cmake-arg=-D$($info.CmakeBiosVar)=$biosPosix"
)
if ($info.Serial -eq 'SCES-01489') {
    $buildArgs += '--cmake-arg=-DPSX_SHELLWIN_INTERP=ON'
}
$stageParams = @{
    DiscCue = '<prepared-cue>'
    Bios = $biosFull
    BiosFileName = $info.BiosFile
    BiosStem = $info.BiosStem
    BuildDir = $buildDir
    ExeSource = $exeSource
    OutDir = $outFull
}
if ($revisionDir) {
    $stageParams['ReadmeSource'] = Join-Path $projectRoot 'runtime-README.txt'
}

if ($DryRun) {
    Write-Host ("Prepare: python " + ($prepArgs -join ' '))
    Write-Host ("Build:   python " + ($buildArgs -join ' '))
    Write-Host ("Stage:   " + (Join-Path $PSScriptRoot 'stage_dist.ps1') + " -DiscCue <prepared-cue> -Bios `"$biosFull`" -BiosFileName $($info.BiosFile) -BiosStem `"$($info.BiosStem)`" -BuildDir `"$buildDir`" -OutDir `"$outFull`"")
    return
}

Push-Location -LiteralPath $repo
try {
    Write-Host "Preparing disc for $($info.Serial)..."
    $prepOut = & python @prepArgs 2>&1
    $prepRc = $LASTEXITCODE
    $prepOut | ForEach-Object { Write-Host "$_" }
    if ($prepRc -ne 0) {
        throw "Disc preparation failed (exit $prepRc)."
    }
    $resultLine = $prepOut | Where-Object { "$_" -match '^RESULT_CUE=' } | Select-Object -Last 1
    if (-not $resultLine) {
        throw "Disc preparation did not report RESULT_CUE."
    }
    $workingCue = ("$resultLine" -replace '^RESULT_CUE=', '').Trim()
    if (-not (Test-Path -LiteralPath $workingCue)) {
        throw "Prepared cue not found: $workingCue"
    }

    $buildArgs[$buildArgs.IndexOf('<prepared-cue>')] = $workingCue
    $stageParams['DiscCue'] = $workingCue

    Write-Host "Building $($info.Serial) release..."
    & python @buildArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Build failed (exit $LASTEXITCODE)."
    }

    Write-Host "Staging $($info.Serial)..."
    & (Join-Path $PSScriptRoot 'stage_dist.ps1') @stageParams
}
finally {
    Pop-Location
}

$exeHash = (Get-FileHash -LiteralPath $exeSource -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host ("Built {0}: {1} (SHA-256 {2})" -f $info.Serial, $exeSource, $exeHash)
Write-Host ("Staged to {0}" -f $outFull)
