# -*- coding: utf-8 -*-
import hashlib, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
src = os.path.join(BASE, 'dist_exe', 'ClashLabAnnotator.exe')
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v3.0.exe')
shutil.copyfile(src, dst)
data = open(dst, 'rb').read()
print('EXE', len(data), 'md5', hashlib.md5(data).hexdigest(), 'sha256', hashlib.sha256(data).hexdigest())
doc = [
'# ClashLab 桌面标注器 v3.0（Windows EXE，无需 Python）',
'',
'## v3.0：53 张阵型图库',
'- 内置图片从 20 张扩到 53 张（新增 33 张 TH16 战争/防御阵型，来源 clashofclans-layouts.com）',
'- 其余功能同 v2.1：三档自动预标注（标准/多标/少错）+ 补充预标注',
'- 打包验证：页面 53 图加载、保存正常；预标注 85/100/77 栋、补充过滤正常',
'- EXE ' + format(len(data), ',') + ' bytes',
'',
'## 用法',
'左右切换阵型图 → 点四角 →「自动预标注」→ 修正 →「补充预标注」→ 导出',
]
open(os.path.join(BASE, 'docs', 'DESKTOP_APP.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(doc) + '\n')
print('doc updated')