# -*- coding: utf-8 -*-
import hashlib, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
src = os.path.join(BASE, 'dist_exe', 'ClashLabAnnotator.exe')
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v3.1.exe')
shutil.copyfile(src, dst)
data = open(dst, 'rb').read()
print('EXE', len(data), 'md5', hashlib.md5(data).hexdigest(), 'sha256', hashlib.sha256(data).hexdigest())
doc = [
'# ClashLab 桌面标注器 v3.1（Windows EXE，无需 Python）',
'',
'## v3.1：53 图库 + 导入任意图片',
'- 内置 53 张 TH16 阵型图（网图批量采集）',
'- 新增「导入图片…」按钮：可选任意网图/游戏截图，复制到 EXE 同目录 clashlab_imports/ 后直接标注',
'- 导入图支持自动预标注（按该图真实尺寸计算）',
'- 其余功能同 v2.1：三档预标注 + 补充预标注',
'- 打包验证：预标注 85/100/77；补充 75；导入接口 ok（1 张 389,673 bytes）',
'- EXE ' + format(len(data), ',') + ' bytes',
]
open(os.path.join(BASE, 'docs', 'DESKTOP_APP.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(doc) + '\n')
print('doc updated')