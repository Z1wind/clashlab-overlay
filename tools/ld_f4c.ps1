Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class PM {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  public static IntPtr FindMain(string cls) {
    IntPtr f = IntPtr.Zero;
    EnumWindows((h,l) => { if(!IsWindowVisible(h)) return true; var s=new StringBuilder(256); GetClassName(h,s,256); if(s.ToString()==cls){f=h;return false;} return true;}, IntPtr.Zero);
    return f;
  }
  public static IntPtr FindChild(IntPtr p, string cls) {
    IntPtr f = IntPtr.Zero;
    EnumChildWindows(p, (h,l) => { var s=new StringBuilder(256); GetClassName(h,s,256); if(s.ToString()==cls){f=h;return false;} return true;}, IntPtr.Zero);
    return f;
  }
}
'@
$main = [PM]::FindMain('LDPlayerMainFrame')
$render = [PM]::FindChild($main, 'RenderWindow')
Write-Output ('main=' + $main + ' render=' + $render)
# 方式1：全局 keybd_event（先强制前台到 render）
[PM]::SetForegroundWindow($render) | Out-Null
Start-Sleep -Milliseconds 600
for ($i=0; $i -lt 2; $i++) {
  [PM]::keybd_event(0x73, 0, 0, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds 80
  [PM]::keybd_event(0x73, 0, 2, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds 700
}
Write-Output 'keybd_event_f4_sent'