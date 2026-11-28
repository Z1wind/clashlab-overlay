Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class LD2 {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int data, UIntPtr extra);
  public struct RECT { public int Left, Top, Right, Bottom; }
  public struct POINT { public int X, Y; }
  public static IntPtr Find(string cls) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var sb = new StringBuilder(256); GetClassName(h, sb, 256);
      if (sb.ToString() == cls) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
  public static string Center(IntPtr h) {
    RECT r; GetClientRect(h, out r);
    POINT p; p.X = (r.Right - r.Left)/2; p.Y = (r.Bottom - r.Top)/2;
    ClientToScreen(h, ref p);
    return p.X + "," + p.Y + "," + (r.Right-r.Left) + "x" + (r.Bottom-r.Top);
  }
}
'@
$h = [LD2]::Find('LDPlayerMainFrame')
Write-Output ('handle=' + $h)
if ($h -eq [IntPtr]::Zero) { exit 1 }
[LD2]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 600
$c = [LD2]::Center($h)
Write-Output ('center=' + $c)
$xy = $c.Split(',')
[System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point([int]$xy[0], [int]$xy[1])
Start-Sleep -Milliseconds 300
for ($i=0; $i -lt 6; $i++) { [LD2]::mouse_event(0x0800, 0, 0, -120, [UIntPtr]::Zero); Start-Sleep -Milliseconds 120 }
Start-Sleep -Seconds 2
Write-Output 'wheel_out_sent'