param([string]$RootPath)
$root = $RootPath
Write-Output ('root=[' + $root + ']')
Set-Location -LiteralPath $root
& 'D:/Python313/python.exe' -m py_compile 'annotator/desktop_app.py'
Write-Output ('compile=' + $LASTEXITCODE)
Get-Process ClashLabAnnotator* -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Remove-Item (Join-Path $root 'dist_exe\ClashLabAnnotator.exe') -Force -ErrorAction SilentlyContinue
$html = Join-Path $root 'dist\ClashLabAnnotator_Desktop_v65.html'
$argList = @(
 '--noconfirm','--onefile','--windowed','--name','ClashLabAnnotator',
 '--add-data',($html + ';.'),
 '--add-data',((Join-Path $root 'android\assets\img') + ';img'),
 '--add-data',((Join-Path $root 'models\hybrid_gate.onnx') + ';models'),
 '--add-data',((Join-Path $root 'models\hybrid_emb.onnx') + ';models'),
 '--add-data',((Join-Path $root 'models\hybrid_protos.npz') + ';models'),
 '--add-data',((Join-Path $root 'models\hybrid_meta.json') + ';models'),
 '--add-data',((Join-Path $root 'models\hybrid_caps.json') + ';models'),
 '--collect-all','webview','--collect-all','clr_loader','--collect-all','pythonnet',
 '--hidden-import','onnxruntime','--hidden-import','clr','--hidden-import','webview.platforms.edgechromium',
 '--hidden-import','annotator.preannotate_core','--hidden-import','tools.calib_to_overlay',
 '--hidden-import','clashlab.geo','--hidden-import','clashlab.assets','--hidden-import','clashlab.anchors',
 '--exclude-module','torch','--exclude-module','torchvision','--exclude-module','onnx','--exclude-module','onnxscript','--exclude-module','triton',
 '--distpath',(Join-Path $root 'dist_exe'),'--workpath',(Join-Path $root 'build_exe'),
 (Join-Path $root 'annotator\desktop_app.py')
)
$log = Join-Path $root 'out\logs\build_v63.log'
& 'D:/Python313/python.exe' -m PyInstaller @argList *> $log
Write-Output ('build_exit=' + $LASTEXITCODE)
$exe = Join-Path $root 'dist_exe\ClashLabAnnotator.exe'
if (-not (Test-Path $exe)) { Write-Output 'NO_EXE'; exit 1 }
Get-Item $exe | ForEach-Object { Write-Output ('EXE ' + $_.Length + ' bytes') }
Remove-Item (Join-Path $root 'dist_exe\smoke_result.json') -ErrorAction SilentlyContinue
$env:CLASHLAB_SMOKE='1'
$p = Start-Process -FilePath $exe -PassThru -Wait -WindowStyle Hidden
Remove-Item Env:/CLASHLAB_SMOKE
Write-Output ('smoke1_exit=' + $p.ExitCode)
$smoke = Join-Path $root 'dist_exe\smoke_result.json'
if (Test-Path $smoke) { Get-Content $smoke -Raw | Out-String -Width 400 } else { Write-Output 'NO_SMOKE1' }