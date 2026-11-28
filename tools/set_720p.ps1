$ld = 'E:/leidian/LDPlayer9/ldconsole.exe'
$adb = 'E:/leidian/LDPlayer9/adb.exe'
& $ld quit --index 0 2>&1 | Out-Null
for ($i=0; $i -lt 20; $i++) {
  $running = & $ld runninglist 2>&1 | Out-String
  if (-not ($running -match '\d')) { break }
  Start-Sleep -Seconds 2
}
Write-Output 'stopped'
& $ld modify --index 0 --resolution 1280,720,320 2>&1 | Out-String
Write-Output ('modify_exit=' + $LASTEXITCODE)
& $ld launch --index 0 2>&1 | Out-Null
Write-Output 'launched'
for ($i=0; $i -lt 45; $i++) {
  $out = & $adb devices 2>&1 | Out-String
  if ($out -match 'emulator-\d+\s+device') { Write-Output ('adb_ready_after=' + ($i*2) + 's'); break }
  Start-Sleep -Seconds 2
}
& $adb -s emulator-5554 shell wm size 2>&1 | Out-String
& $adb -s emulator-5554 shell wm density 2>&1 | Out-String