$dl = Join-Path $env:USERPROFILE 'Downloads'
$labels = @()
$labels += (Join-Path $dl 'annot_b01 (1).json')
$labels += (Join-Path $dl 'annot_b02 (1).json')
for ($i=3; $i -le 8; $i++) { $labels += (Join-Path $dl ('annot_b{0:D2}.json' -f $i)) }
foreach ($n in @('b10','b11','b12','b14','b15','b16','b17','b18','b19','b20')) { $labels += (Join-Path $dl ('annot_' + $n + '.json')) }
$missing = @($labels | Where-Object { -not (Test-Path $_) })
Write-Output ('total=' + $labels.Count + ' missing=' + $missing.Count)
if ($missing.Count -gt 0) { $missing | ForEach-Object { Write-Output ('MISSING ' + $_) }; exit 1 }
$env:CLASHLAB_EXPORTS = ($labels -join [char]10)
& 'D:/Python313/python.exe' -u 'tools/train_hybrid_cv_hb.py' *> 'out/logs/hybrid18_cv2.log'
Write-Output ('cv_exit=' + $LASTEXITCODE)
Remove-Item Env:/CLASHLAB_EXPORTS
Get-Content 'out/logs/hybrid18_cv2.log' -Tail 5 | Out-String -Width 170