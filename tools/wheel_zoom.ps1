Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int data, UIntPtr extra);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
'@
$p = Get-Process dnplayer -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { Write-Output 'no dnplayer window'; exit 1 }
Write-Output ('window=' + $p.MainWindowTitle + ' pid=' + $p.Id)
[W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Milliseconds 500
$r = New-Object W+RECT
[W]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
$cx = [int](($r.Left + $r.Right)/2); $cy = [int](($r.Top + $r.Bottom)/2)
Write-Output ('center=' + $cx + ',' + $cy + ' rect=' + $r.Left + ',' + $r.Top + ',' + $r.Right + ',' + $r.Bottom)
[System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point($cx, $cy)
Start-Sleep -Milliseconds 300
# 向上滚 = 放大/缩小取决于映射；先滚 -600 试
for ($i=0; $i -lt 6; $i++) { [W]::mouse_event(0x0800, 0, 0, -120, [UIntPtr]::Zero); Start-Sleep -Milliseconds 150 }
Start-Sleep -Seconds 2
Write-Output 'wheel_sent'