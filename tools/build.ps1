#requires -Version 5.1
<#
.SYNOPSIS
  Unified build and stage wrapper for A Bug's Life (PS1) static recompilation.

.DESCRIPTION
  Detects the disc revision from SYSTEM.CNF, checks the supplied retail BIOS
  matches that revision, prepares the disc, builds the release executable and
  stages a runnable folder.

  Supported revisions:
    SLUS-01538  USA Rerelease  (SCPH-5501 BIOS) -> stages dist\
    SCES-01489  Europe PAL     (SCPH-5552 BIOS) -> stages dist_eur\
    SCUS-94288  USA Original   (SCPH-5501 BIOS) -> stages dist_usa_orig\

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLife.cue -Bios C:\path\to\scph5501.bin
  powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeEur.cue -Bios C:\path\to\scph5502.bin
  powershell -ExecutionPolicy Bypass -File tools\build.ps1 -Disc C:\path\to\ABugsLifeOrig.cue -Bios C:\path\to\scph5501.bin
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

function Read-UInt32LE {
    param([byte[]]$Bytes, [int]$Offset)
    return [BitConverter]::ToUInt32($Bytes, $Offset)
}

function Get-DiscRevision {
    param([string]$DiscPath)

    if (-not (Test-Path -LiteralPath $DiscPath -PathType Leaf)) {
        throw "Disc file not found: $DiscPath"
    }
    $discFull = (Resolve-Path -LiteralPath $DiscPath).Path
    $ext = [System.IO.Path]::GetExtension($discFull).ToLowerInvariant()
    $binPath = $null
    $sectorSize = 0
    $dataOffset = 0

    if ($ext -eq '.cue') {
        $cueText = [System.IO.File]::ReadAllText($discFull)
        $m = [regex]::Match($cueText, '(?im)^\s*FILE\s+(?:"([^"]+)"|(\S+))\s+BINARY')
        if (-not $m.Success) {
            throw "Could not find a BINARY data track in cue: $discFull"
        }
        $binName = if ($m.Groups[1].Success) { $m.Groups[1].Value } else { $m.Groups[2].Value }
        $track = [regex]::Match($cueText, '(?im)^\s*TRACK\s+0*1\s+MODE(\d)/(\d+)')
        if (-not $track.Success) {
            throw "Cue track 01 is not a MODE data track: $discFull"
        }
        $mode = [int]$track.Groups[1].Value
        $sectorSize = [int]$track.Groups[2].Value
        if ($sectorSize -ne 2352) {
            throw "Unsupported cue sector size $sectorSize (expected 2352): $discFull"
        }
        if ($mode -eq 2) { $dataOffset = 24 }
        elseif ($mode -eq 1) { $dataOffset = 16 }
        else { throw "Unsupported cue track mode MODE$mode`: $discFull" }
        $binPath = Join-Path (Split-Path -Parent $discFull) $binName
    }
    elseif ($ext -eq '.iso') {
        $binPath = $discFull
        $sectorSize = 2048
        $dataOffset = 0
    }
    elseif ($ext -eq '.bin') {
        $binPath = $discFull
        $sectorSize = 2352
        $dataOffset = 24
    }
    else {
        throw "Unsupported disc file type '$ext'. Pass a .cue (preferred), .bin or .iso; extract a .chd with chdman extractcd first."
    }

    if (-not (Test-Path -LiteralPath $binPath -PathType Leaf)) {
        throw "Disc data track not found: $binPath"
    }

    $fs = [System.IO.File]::Open($binPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    try {
        $readBlock = {
            param([long]$Lba)
            [void]$fs.Seek($Lba * $sectorSize, [System.IO.SeekOrigin]::Begin)
            $sector = New-Object byte[] $sectorSize
            $read = 0
            while ($read -lt $sectorSize) {
                $n = $fs.Read($sector, $read, $sectorSize - $read)
                if ($n -le 0) { throw "Unexpected end of disc reading sector $Lba" }
                $read += $n
            }
            $block = New-Object byte[] 2048
            [Array]::Copy($sector, $dataOffset, $block, 0, 2048)
            return ,$block
        }
        $readExtent = {
            param([long]$Lba, [long]$Size)
            $out = New-Object System.Collections.Generic.List[byte]
            $left = $Size
            $pos = $Lba
            while ($left -gt 0) {
                $block = & $readBlock $pos
                $take = [int][Math]::Min($left, 2048)
                $bytes = New-Object byte[] $take
                [Array]::Copy($block, 0, $bytes, 0, $take)
                $out.AddRange($bytes)
                $left -= $take
                $pos++
            }
            return ,$out.ToArray()
        }

        $pvd = & $readBlock 16
        if ([System.Text.Encoding]::ASCII.GetString($pvd, 1, 5) -ne 'CD001') {
            throw "Not an ISO9660/PS1 data track (no CD001 at sector 16): $DiscPath"
        }
        $rootLba = [long](Read-UInt32LE -Bytes $pvd -Offset 158)
        $rootSize = [long](Read-UInt32LE -Bytes $pvd -Offset 166)
        $dir = & $readExtent $rootLba $rootSize

        $cnfLba = -1
        $cnfSize = 0
        $off = 0
        while ($off -lt $dir.Length) {
            $len = [int]$dir[$off]
            if ($len -eq 0) {
                $off = ([Math]::Floor($off / 2048) + 1) * 2048
                continue
            }
            if ($off + 33 -gt $dir.Length) { break }
            $nameLen = [int]$dir[$off + 32]
            if ($off + 33 + $nameLen -le $dir.Length) {
                $name = [System.Text.Encoding]::ASCII.GetString($dir, $off + 33, $nameLen)
                $baseName = ($name -split ';')[0]
                if ($baseName -ieq 'SYSTEM.CNF') {
                    $cnfLba = [long](Read-UInt32LE -Bytes $dir -Offset ($off + 2))
                    $cnfSize = [long](Read-UInt32LE -Bytes $dir -Offset ($off + 10))
                    break
                }
            }
            $off += $len
        }
        if ($cnfLba -lt 0) {
            throw "SYSTEM.CNF not found on disc: $DiscPath"
        }
        $cnfBytes = & $readExtent $cnfLba $cnfSize
        $cnfText = [System.Text.Encoding]::ASCII.GetString($cnfBytes)
        $bootMatch = [regex]::Match($cnfText, '(?im)^\s*BOOT\s*=\s*cdrom:\\?([^;\s]+)')
        if (-not $bootMatch.Success) {
            throw "BOOT line not found in SYSTEM.CNF: $DiscPath"
        }
        $bootExe = ($bootMatch.Groups[1].Value -replace '/', '\').Split('\')[-1]
        $bootKey = $bootExe.ToUpperInvariant()
    }
    finally {
        $fs.Dispose()
    }

    switch ($bootKey) {
        'SLUS_015.38' {
            return @{
                Serial = 'SLUS-01538'
                Name = 'USA Rerelease'
                BootExe = $bootExe
                DiscPath = $discFull
                RevisionDir = ''
                BiosStem = 'SCPH-5501'
                BiosFile = 'scph5501.bin'
                BiosSha256 = '11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef'
                CmakeBiosVar = 'PSXRECOMP_BIOS_SCPH5501_IMAGE'
                DefaultOutDir = 'dist'
            }
        }
        'SCES_014.89' {
            return @{
                Serial = 'SCES-01489'
                Name = 'Europe PAL'
                BootExe = $bootExe
                DiscPath = $discFull
                RevisionDir = 'revisions\sces-01489'
                BiosStem = 'SCPH-5552'
                BiosFile = 'scph5502.bin'
                BiosSha256 = '1faaa18fa820a0225e488d9f086296b8e6c46df739666093987ff7d8fd352c09'
                CmakeBiosVar = 'PSXRECOMP_BIOS_SCPH5552_IMAGE'
                DefaultOutDir = 'dist_eur'
            }
        }
        'SCUS_942.88' {
            return @{
                Serial = 'SCUS-94288'
                Name = 'USA Original'
                BootExe = $bootExe
                DiscPath = $discFull
                RevisionDir = 'revisions\scus-94288'
                BiosStem = 'SCPH-5501'
                BiosFile = 'scph5501.bin'
                BiosSha256 = '11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef'
                CmakeBiosVar = 'PSXRECOMP_BIOS_SCPH5501_IMAGE'
                DefaultOutDir = 'dist_usa_orig'
            }
        }
        default {
            throw "Unsupported disc revision: boot EXE '$bootExe'. Supported: SLUS_015.38 (USA Rerelease), SCES_014.89 (Europe PAL) and SCUS_942.88 (USA Original)."
        }
    }
}

$info = Get-DiscRevision -DiscPath $Disc
Write-Host ("Detected {0} ({1}), boot EXE {2}" -f $info.Serial, $info.Name, $info.BootExe)

$biosFull = (Resolve-Path -LiteralPath $Bios).Path
$biosHash = (Get-FileHash -LiteralPath $biosFull -Algorithm SHA256).Hash.ToLowerInvariant()
if ($biosHash -ne $info.BiosSha256) {
    throw ("BIOS mismatch for {0} ({1}): expected {2} SHA-256 {3}, got {4}. Supply a matching retail dump." -f $info.Serial, $info.Name, $info.BiosStem, $info.BiosSha256, $biosHash)
}

if (-not $ToolchainDir) {
    if ($env:PSXRECOMP_TOOLCHAIN_DIR) { $ToolchainDir = $env:PSXRECOMP_TOOLCHAIN_DIR }
    else { $ToolchainDir = Join-Path $repo 'toolchain\cmake-clang-v1' }
}
if (-not (Test-Path -LiteralPath (Join-Path $ToolchainDir 'bin\cmake.exe'))) {
    throw "Toolchain not found at $ToolchainDir\bin\cmake.exe. Extract cmake-clang-v1-windows-x64.zip under toolchain\cmake-clang-v1, set PSXRECOMP_TOOLCHAIN_DIR, or pass -ToolchainDir."
}
$env:PSXRECOMP_TOOLCHAIN_DIR = (Resolve-Path -LiteralPath $ToolchainDir).Path
$env:Path = (Join-Path $env:PSXRECOMP_TOOLCHAIN_DIR 'bin') + ';' + $env:Path

$projectRoot = if ($info.RevisionDir) { Join-Path $repo $info.RevisionDir } else { $repo }
$gameConfig = Join-Path $projectRoot 'game.toml'

if ($info.RevisionDir) {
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
if ($info.RevisionDir) {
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
