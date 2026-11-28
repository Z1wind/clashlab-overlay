Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class LDF {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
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
}
'@
$h = [LDF]::Find('LDPlayerMainFrame')
Write-Output ('handle=' + $h)
[LDF]::ShowWindow($h, 9) | Out-Null
[LDF]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 800
for ($i=0; $i -lt 6; $i++) { [System.Windows.Forms.SendKeys]::SendWait('{F5}'); Start-Sleep -Milliseconds 350 }
Start-Sleep -Seconds 2
Write-Output 'f5_sent'