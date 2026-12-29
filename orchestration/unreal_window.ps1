# Runs one Unreal editor session in its real window, for orchestration/unreal_test.sh (called through orchestration/unreal_common.sh).
# Every test run uses this: the editor opens on the desktop, is maximized and brought to the front once, and a picture is saved
# into the screenshot folder when the window opens and every 30 seconds after that. The editor closes itself when the test ends (QUIT_EDITOR).
# If the time limit runs out, it stops only the process it started. Exit code: the editor's, or 124 on timeout.
# The values come in base64, so nothing needs quoting on the command line.
param(
  [string]$ExeB64,
  [string]$ArgsB64,
  [string]$ShotDirB64,
  [int]$TimeoutS
)

$ErrorActionPreference = 'Stop'
function Read-B64([string]$text) { [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($text)) }
$exe = Read-B64 $ExeB64
$argText = Read-B64 $ArgsB64
$shotDir = Read-B64 $ShotDirB64
# While the window is open, the folder and the editor's process id are kept in shots/ACTIVE, so that
# orchestration/unreal_shot.sh can take a screenshot on request. The file is removed when the window closes.
$activeFile = Join-Path (Split-Path -Parent $shotDir) 'ACTIVE'

. (Join-Path $PSScriptRoot 'unreal_picture.ps1')
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class DdWindow {
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr hWnd, bool fAltTab);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
}
'@

# The editor's floating Content Browser lies over the game view: it hides the game and catches the test's clicks.
Add-Type -TypeDefinition @'
using System;using System.Text;using System.Runtime.InteropServices;
public static class DdBrowser {
  delegate bool E(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(E e, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int c);
  // Minimizes this process's floating "Content Browser" windows, without taking the focus. Returns how many.
  public static int Minimize(int pid) {
    int n = 0;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      if (p == (uint)pid && IsWindowVisible(h) && !IsIconic(h)) {
        var s = new StringBuilder(200); GetWindowText(h, s, 200);
        if (s.ToString() == "Content Browser") { ShowWindow(h, 7); n++; }
      }
      return true;
    }, IntPtr.Zero);
    return n;
  }
}
'@

New-Item -ItemType Directory -Force -Path $shotDir | Out-Null

function Play-Sound([string]$name) {
  try { (New-Object System.Media.SoundPlayer ('C:\Windows\Media\' + $name)).PlaySync() } catch { }
}

# Brings the window to the front and gives it focus. Windows refuses a background script that only asks, so
# one Alt press first lets this script take the front, and SwitchToThisWindow does the rest.
function Set-Front($handle, $processId) {
  $wsh = New-Object -ComObject WScript.Shell
  [void]$wsh.SendKeys('%')
  [DdWindow]::SwitchToThisWindow($handle, $true)
  [void][DdWindow]::SetForegroundWindow($handle)
  [void]$wsh.AppActivate($processId)
}

# The process id of the program whose window has the keyboard focus right now.
function Focus-Owner {
  $fgPid = [uint32]0
  [void][DdWindow]::GetWindowThreadProcessId([DdWindow]::GetForegroundWindow(), [ref]$fgPid)
  return [int]$fgPid
}

# Brings the editor to the front ONCE, with no second try (the lead, 2026-12-27: once per launch is the rule).
# Returns 'yes', or 'no' with the name of the program that has the focus instead.
function Take-Focus($handle, $processId) {
  Set-Front $handle $processId
  Start-Sleep -Milliseconds 700
  if ((Focus-Owner) -eq $processId) { return 'yes' }
  $owner = Focus-Owner
  $name = 'unknown'
  try { $name = (Get-Process -Id $owner -ErrorAction Stop).ProcessName } catch { }
  return ('no, ' + $name + ' (process ' + $owner + ') has the focus')
}

$log = Join-Path $shotDir 'window_log.txt'
function Note([string]$text) { try { Add-Content -LiteralPath $log -Value ((Get-Date -Format 'HH:mm:ss') + ' ' + $text) } catch { } }

$shell = New-Object -ComObject WScript.Shell
$p = Start-Process -FilePath $exe -ArgumentList $argText -PassThru
Note ('started editor process ' + $p.Id)

$deadline = (Get-Date).AddSeconds($TimeoutS)
$nextShot = Get-Date
$maximized = $false
while (-not $p.HasExited -and (Get-Date) -lt $deadline) {
  $p.Refresh()
  if (-not $maximized -and $p.MainWindowHandle -ne 0) {
    [void][DdWindow]::ShowWindow($p.MainWindowHandle, 3)   # 3 = maximize
    $focusNote = Take-Focus $p.MainWindowHandle $p.Id
    Play-Sound 'Windows Exclamation.wav'
    Note ('window found, handle ' + $p.MainWindowHandle + ', maximized; editor has the focus: ' + $focusNote)
    $maximized = $true
    $nextShot = (Get-Date).AddSeconds(2)
    try { Set-Content -LiteralPath $activeFile -Value @($shotDir, $p.Id) -Encoding ascii } catch { }
  }
  if ($maximized) {
    try { if ([DdBrowser]::Minimize($p.Id) -gt 0) { Note 'minimized the floating Content Browser' } } catch { }
  }
  if ($maximized -and (Get-Date) -ge $nextShot) {
    # No focus and no maximize here: that happens once, above, when the window opens.
    $file = Join-Path $shotDir ('shot_' + (Get-Date -Format 'HH-mm-ss') + '.png')
    try { $how = Save-EditorPicture $p.MainWindowHandle $p.Id $file } catch { $how = 'NO PICTURE: ' + $_.Exception.Message }
    Note ('picture ' + (Split-Path -Leaf $file) + ': ' + $how)
    $nextShot = (Get-Date).AddSeconds(30)
  }
  Start-Sleep -Milliseconds 500
}

Remove-Item -LiteralPath $activeFile -Force -ErrorAction SilentlyContinue
$p.Refresh()
Note ('loop ended: exited ' + $p.HasExited + ', window seen ' + $maximized)
if (-not $p.HasExited) {
  & taskkill.exe /T /F /PID $p.Id | Out-Null
  Write-Output 'unreal wrapper: timed out; closed the editor window it started'
  Play-Sound 'notify.wav'
  exit 124
}
Play-Sound 'notify.wav'
exit $p.ExitCode
