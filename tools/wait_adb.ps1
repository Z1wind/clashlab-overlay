$adb = 'E:/leidian/LDPlayer9/adb.exe'
for ($i=0; $i -lt 40; $i++) {
  $out = & $adb devices 2>&1 | Out-String
  if ($out -match 'emulator-\d+\s+device') { Write-Output ('READY after ' + ($i*3) + 's'); Write-Output $out; exit 0 }
  Start-Sleep -Seconds 3
}
Write-Output 'NOT_READY_120s'
& $adb devices 2>&1
Get-Process -Name 'dnplayer*','LdVBox*' -ErrorAction SilentlyContinue | Select-Object Name,Id | Format-Table -AutoSize | Out-String