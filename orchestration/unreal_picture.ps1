# Saves one picture of the Unreal editor without touching the focus (used by unreal_window.ps1 and unreal_shot.ps1).
# The user's rule, 2026-12-24: the editor is focused and maximized once, when it opens, and never again after that.
# If the editor is in front, the whole screen is saved, so popups show. If something else is in front, only the
# editor's own window is saved, from behind, so the user's other windows are neither moved nor photographed.
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class DdPicture {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc callback, IntPtr lParam);
  // The biggest visible window of one program: the editor itself, not one of its pop-up tips.
  public static IntPtr Biggest(uint pid) {
    IntPtr best = IntPtr.Zero; long area = 0;
    EnumWindows((h, l) => {
      uint p; GetWindowThreadProcessId(h, out p);
      RECT r;
      if (p == pid && IsWindowVisible(h) && GetWindowRect(h, out r)) {
        long a = (long)(r.Right - r.Left) * (r.Bottom - r.Top);
        if (a > area) { area = a; best = h; }
      }
      return true;
    }, IntPtr.Zero);
    return best;
  }
}
'@

# Saves the picture to $file and returns a few words saying how it was taken.
function Save-EditorPicture($handle, $processId, [string]$file) {
  $editorPid = [uint32]0
  [void][DdPicture]::GetWindowThreadProcessId($handle, [ref]$editorPid)
  $fgPid = [uint32]0
  [void][DdPicture]::GetWindowThreadProcessId([DdPicture]::GetForegroundWindow(), [ref]$fgPid)
  if ([int]$fgPid -eq $processId) {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap -ArgumentList $bounds.Width, $bounds.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $how = 'editor in front, whole screen'
  } else {
    $big = [DdPicture]::Biggest([uint32]$editorPid)
    if ($big -ne [IntPtr]::Zero) { $handle = $big }
    if ([DdPicture]::IsIconic($handle)) { return 'NO PICTURE: the editor window is minimized' }
    $r = New-Object DdPicture+RECT
    [void][DdPicture]::GetWindowRect($handle, [ref]$r)
    $bmp = New-Object System.Drawing.Bitmap -ArgumentList ($r.Right - $r.Left), ($r.Bottom - $r.Top)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    $ok = [DdPicture]::PrintWindow($handle, $hdc, 2)   # 2 = include what the graphics card draws
    $g.ReleaseHdc($hdc)
    $how = 'editor behind another window, editor window only'
    if (-not $ok) { $how = 'editor behind another window, Windows reported the picture failed' }
  }
  $bmp.Save($file, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose()
  $bmp.Dispose()
  return $how
}
