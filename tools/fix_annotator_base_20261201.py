# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
import os
for f in ('train_hybrid_final.py', 'export_hybrid_onnx.py', 'train_gate_hard.py', 'gallery_build.py'):
    p = os.path.join(BASE, 'annotator', f)
    s = open(p, encoding='utf-8').read()
    # 统一：BASE = 仓库根 = dirname(dirname(abspath(__file__)))
    s2 = re.sub(r"BASE = os\.path\.dirname\(os\.path\.dirname\(os\.path\.dirname\(os\.path\.abspath\(__file__\)\)\)\)",
                "BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", s)
    s2 = re.sub(r"BASE = r'[^']*'", "BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", s2, count=1)
    if s2 != s:
        open(p, 'w', encoding='utf-8', newline='\n').write(s2)
        print('fixed BASE', f)
    else:
        print('unchanged', f)
