& 'D:/Python313/python.exe' -u 'tools/worklog_v40.py'
& 'D:/Python313/python.exe' -u 'tools/sanitize_tokens.py'
$g = 'E:/Temp/mingit2/cmd/git.exe'
& $g -C . add -A
& $g -C . commit -m 'feat(desktop): v4.0 177-image library (TH12-17 bulk fetch, old 20 removed from lib); docs' 2>&1 | Select-Object -Last 1
$env:GH_TOKEN='GH_TOKEN_PLACEHOLDER'
& 'D:/Python313/python.exe' -u 'tools/push_changes.py' *> 'out/logs/push_v40.log'
Write-Output ('push_exit=' + $LASTEXITCODE)