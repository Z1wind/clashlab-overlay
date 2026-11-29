# -*- coding: utf-8 -*-
import hashlib, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
src = os.path.join(BASE, 'dist_exe', 'ClashLabAnnotator.exe')
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v4.1.exe')
shutil.copyfile(src, dst)
data = open(dst, 'rb').read()
print('EXE', len(data), 'md5', hashlib.md5(data).hexdigest(), 'sha256', hashlib.sha256(data).hexdigest())
doc = [
'# ClashLab 桌面标注器 v4.1（Windows EXE，无需 Python）',
'',
'## v4.1：225 张阵型图库（含 TH18/19）',
'- 图库：TH16 33 张 + TH12-17 144 张 + **TH18/19 48 张** = 225 张',
'- 地图网格仍为 44×44（用户确认）；TH18/19 新建筑类型待标注后加入训练',
'- 支持「导入图片…」、三档自动预标注、补充预标注（模型仍为 TH16 域）',
'- 打包验证：页面 225 图加载+保存 ok；预标注 85/100/77；补充 75；导入 ok',
'- EXE ' + format(len(data), ',') + ' bytes',
]
open(os.path.join(BASE, 'docs', 'DESKTOP_APP.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(doc) + '\n')
print('doc updated')