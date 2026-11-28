Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class LDK2 {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int d, UIntPtr e);
  public struct RECT { public int Left, Top, Right, Bottom; }
  public static IntPtr Find(string cls) {
    IntPtr f = IntPtr.Zero;
    EnumWindows((h,l) => { if(!IsWindowVisible(h)) return true; var s=new StringBuilder(256); GetClassName(h,s,256); if(s.ToString()==cls){f=h;return false;} return true;}, IntPtr.Zero);
    return f;
  }
}
'@
$h = [LDK2]::Find('LDPlayerMainFrame')
[LDK2]::ShowWindow($h, 9) | Out-Null
[LDK2]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 800
$r = New-Object LDK2+RECT
[LDK2]::GetWindowRect($h, [ref]$r) | Out-Null
$cx = [int](($r.Left+$r.Right)/2); $cy = [int](($r.Top+$r.Bottom)/2)
[System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point($cx, $cy)
Start-Sleep -Milliseconds 300
[LDK2]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
[LDK2]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 500
$fg = [LDK2]::GetForegroundWindow()
Write-Output ('foreground=' + $fg + ' target=' + $h)
[System.Windows.Forms.SendKeys]::SendWait('{F4}')
Start-Sleep -Milliseconds 1200
[System.Windows.Forms.SendKeys]::SendWait('{F4}')
Write-Output 'f4_after_click'