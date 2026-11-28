& 'D:/Python313/python.exe' -u 'tools/worklog_overnight.py'
& 'D:/Python313/python.exe' -u 'tools/sanitize_tokens.py'
$g = 'E:/Temp/mingit2/cmd/git.exe'
& $g -C . add -A
& $g -C . commit -m 'feat(desktop): v3.0 53-image library + v3.1 import any image; bulk fetch scripts; overnight log' 2>&1 | Select-Object -Last 1
$env:GH_TOKEN='GH_TOKEN_PLACEHOLDER'
& 'D:/Python313/python.exe' -u 'tools/push_changes.py' *> 'out/logs/push_v31.log'
Write-Output ('push_exit=' + $LASTEXITCODE)