# -*- coding: utf-8 -*-
import hashlib, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
src = os.path.join(BASE, 'dist_exe', 'ClashLabAnnotator.exe')
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v4.0.exe')
shutil.copyfile(src, dst)
data = open(dst, 'rb').read()
print('EXE', len(data), 'md5', hashlib.md5(data).hexdigest(), 'sha256', hashlib.sha256(data).hexdigest())
doc = [
'# ClashLab 桌面标注器 v4.0（Windows EXE，无需 Python）',
'',
'## v4.0：177 张阵型大图库（阶段突破版）',
'- 内置图库扩到 177 张：TH16 战争/防御/混合 33 张 + TH12-17 战争/防御 144 张',
'- 已剔除旧版 20 张原图（文件仍保留在 android/assets/img，训练用）',
'- 支持「导入图片…」任意网图/截图；三档自动预标注 + 补充预标注',
'- 打包验证：页面 177 图加载+保存 ok；预标注 85/100/77；补充 75；导入 ok',
'- EXE ' + format(len(data), ',') + ' bytes',
'- 注：预标注模型仍是 TH16 训练版，TH12-15 图上会有部分漏检，属正常',
]
open(os.path.join(BASE, 'docs', 'DESKTOP_APP.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(doc) + '\n')
print('doc updated')