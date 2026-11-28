& 'D:/Python313/python.exe' -u 'tools/package_v31.py'
Copy-Item 'tools/upload_exe30.py' 'tools/upload_exe31.py' -Force
& 'D:/Python313/python.exe' -c "p='tools/upload_exe31.py'; t=open(p,encoding='utf-8').read().replace('Desktop_v3.0.exe','Desktop_v3.1.exe'); open(p,'w',encoding='utf-8',newline='\n').write(t)"
$env:GH_TOKEN='GH_TOKEN_PLACEHOLDER'
for ($i=0; $i -lt 3; $i++) {
  & 'D:/Python313/python.exe' -u 'tools/upload_exe31.py' *> 'out/logs/upload31.log'
  if ($LASTEXITCODE -eq 0) { break }
  Start-Sleep -Seconds 3
}
Write-Output ('upload_exit=' + $LASTEXITCODE)
Get-Content 'out/logs/upload31.log' -Tail 5 | Out-String -Width 140