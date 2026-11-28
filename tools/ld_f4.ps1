Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class LD4 {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  public static IntPtr Find(string cls) {
    IntPtr f = IntPtr.Zero;
    EnumWindows((h,l) => { if(!IsWindowVisible(h)) return true; var s=new StringBuilder(256); GetClassName(h,s,256); if(s.ToString()==cls){f=h;return false;} return true;}, IntPtr.Zero);
    return f;
  }
}
'@
$h = [LD4]::Find('LDPlayerMainFrame')
[LD4]::ShowWindow($h, 9) | Out-Null
[LD4]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 800
[System.Windows.Forms.SendKeys]::SendWait('{F4}')
Start-Sleep -Milliseconds 900
[System.Windows.Forms.SendKeys]::SendWait('{F4}')
Write-Output 'f4x2_sent'