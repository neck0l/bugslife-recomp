#requires -Version 5.1
<#
.SYNOPSIS
  Builds the local GUI builder/launcher (dist_builder\BugsLifeBuilder.exe).

.DESCRIPTION
  Compiles tools\builder\BugsLifeBuilder.cs with the built-in .NET Framework
  C# compiler. The resulting executable is a pure WinForms UI wrapper: it
  contains no game code, lifted C, overlays, disc data or BIOS data.
#>
param(
    [string]$OutDir = ''
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
if (-not $OutDir) { $OutDir = Join-Path $repo 'dist_builder' }
$source = Join-Path $PSScriptRoot 'builder\BugsLifeBuilder.cs'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    throw "Builder source not found: $source"
}

$cscCandidates = @(
    (Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'),
    (Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe')
)
$csc = $cscCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $csc) {
    throw "Could not find the .NET Framework 4.x C# compiler (csc.exe)."
}

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$outExe = Join-Path $OutDir 'BugsLifeBuilder.exe'
if (Test-Path -LiteralPath $outExe) { Remove-Item -LiteralPath $outExe -Force }

$cscArgs = @(
    '/nologo',
    '/target:winexe',
    '/optimize+',
    '/platform:anycpu',
    "/out:$outExe",
    '/r:System.dll',
    '/r:System.Core.dll',
    '/r:System.Drawing.dll',
    '/r:System.Windows.Forms.dll',
    $source
)
& $csc @cscArgs
if ($LASTEXITCODE -ne 0) {
    throw "C# compile failed (exit $LASTEXITCODE)."
}
if (-not (Test-Path -LiteralPath $outExe -PathType Leaf)) {
    throw "Build finished but $outExe was not produced."
}
$hash = (Get-FileHash -LiteralPath $outExe -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Output "Built $outExe"
Get-Item -LiteralPath $outExe | Select-Object FullName, Length, LastWriteTime | Format-List
Write-Output "SHA-256 $hash"
