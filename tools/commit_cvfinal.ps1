& 'D:/Python313/python.exe' -u 'tools/sanitize_tokens.py'
$g = 'E:/Temp/mingit2/cmd/git.exe'
& $g -C . add -A
& $g -C . commit -m 'docs: final 18-fold honest CV (P61.2/R71.3/F1 .652/type95.6) - data doubles type accuracy, detection flat' 2>&1 | Select-Object -Last 1
$env:GH_TOKEN='GH_TOKEN_PLACEHOLDER'
& 'D:/Python313/python.exe' -u 'tools/push_changes.py' *> 'out/logs/push_cvfinal.log'
Write-Output ('push_exit=' + $LASTEXITCODE)