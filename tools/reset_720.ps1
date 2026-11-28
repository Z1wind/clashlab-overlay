$adb = 'E:/leidian/LDPlayer9/adb.exe'
for ($i=0; $i -lt 60; $i++) {
  $out = & $adb devices 2>&1 | Out-String
  if ($out -match 'emulator-\d+\s+device') { Write-Output ('online_after=' + ($i*2) + 's'); break }
  Start-Sleep -Seconds 2
}
& $adb shell wm size reset 2>&1 | Out-String
& $adb shell wm density reset 2>&1 | Out-String
Start-Sleep -Seconds 2
Write-Output '--- wm ---'
& $adb shell wm size 2>&1 | Out-String
& $adb shell wm density 2>&1 | Out-String
cmd /c "E:\leidian\LDPlayer9\adb.exe exec-out screencap -p > out\ld_720.png"
Get-Item 'out/ld_720.png' | ForEach-Object { Write-Output ('bytes=' + $_.Length) }