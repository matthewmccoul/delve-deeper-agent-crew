# Takes one screenshot of the Unreal editor window that is running a test (called by orchestration/unreal_shot.sh).
# It leaves the focus and the window alone, and saves a PNG to the file given (see unreal_picture.ps1).
# The editor's process id comes from shots/ACTIVE, which the test window keeps while it is open.
param(
  [int]$EditorPid,
  [string]$OutB64
)

$ErrorActionPreference = 'Stop'
$outFile = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($OutB64))

. (Join-Path $PSScriptRoot 'unreal_picture.ps1')

$p = Get-Process -Id $EditorPid -ErrorAction SilentlyContinue
if (-not $p -or $p.MainWindowHandle -eq 0) {
  Write-Output 'refused: the editor window is not open'
  exit 3
}

$how = Save-EditorPicture $p.MainWindowHandle $p.Id $outFile
if ($how -like 'NO PICTURE*') { Write-Output $how; exit 4 }
Write-Output ('saved ' + $outFile)
Write-Output $how
exit 0
