Add-Type @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class CH {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out uint pid);
  public static IntPtr FindMain() {
    IntPtr f = IntPtr.Zero;
    EnumWindows((h,l) => { if(!IsWindowVisible(h)) return true; var s=new StringBuilder(256); GetClassName(h,s,256); if(s.ToString()=="LDPlayerMainFrame"){f=h;return false;} return true;}, IntPtr.Zero);
    return f;
  }
  public static List<string> Children(IntPtr parent) {
    var res = new List<string>();
    EnumChildWindows(parent, (h,l) => { var s=new StringBuilder(256); GetClassName(h,s,256); uint pid; GetWindowThreadProcessId(h, out pid); res.Add(h.ToString()+"|"+pid+"|"+s.ToString()+"|vis="+IsWindowVisible(h)); return true; }, IntPtr.Zero);
    return res;
  }
}
'@
$m = [CH]::FindMain()
Write-Output ('main=' + $m)
[CH]::Children($m) | ForEach-Object { Write-Output $_ }