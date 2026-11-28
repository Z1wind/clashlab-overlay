$exe = (Get-Item 'dist_exe\ClashLabAnnotator.exe').FullName
Get-Process ClashLabAnnotator -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Remove-Item 'dist_exe\smoke_result.json' -Force -ErrorAction SilentlyContinue
$env:CLASHLAB_SMOKE='1'
$p = Start-Process -FilePath $exe -WorkingDirectory (Get-Location) -PassThru
$null = $p.WaitForExit(180000)
Remove-Item Env:\CLASHLAB_SMOKE
Write-Output ('smoke1_exit=' + $p.ExitCode)
if (Test-Path 'dist_exe\smoke_result.json') { Get-Content 'dist_exe\smoke_result.json' -Raw } else { Write-Output 'NO_SMOKE1' }