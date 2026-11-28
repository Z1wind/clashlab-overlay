$ld = 'E:/leidian/LDPlayer9/ldconsole.exe'
$adb = 'E:/leidian/LDPlayer9/adb.exe'
& $ld quit --index 0 2>&1 | Out-Null
for ($i=0; $i -lt 25; $i++) { $r = & $ld runninglist 2>&1 | Out-String; if (-not ($r -match '\d')) { break }; Start-Sleep -Seconds 2 }
Write-Output 'stopped'
& $ld launch --index 0 2>&1 | Out-Null
Write-Output 'launched'
for ($i=0; $i -lt 60; $i++) {
  $out = & $adb devices 2>&1 | Out-String
  if ($out -match 'emulator-\d+\s+device') { Write-Output ('online_after=' + ($i*2) + 's'); break }
  Start-Sleep -Seconds 2
}
& $adb devices 2>&1 | Out-String
& $adb -s emulator-5554 shell wm size 2>&1 | Out-String