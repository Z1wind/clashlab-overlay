# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE, 'annotator', 'desktop_app.py')
s = open(p, encoding='utf-8').read()
old = '"standard": (0.60, 0.75, (0.0, 0.5)),'
new = '"standard": (0.55, 0.75, (0.0, 0.5)),'
assert old in s
s = s.replace(old, new)
s = s.replace('}.get(mode, (0.60, 0.75, (0.0, 0.5)))', '}.get(mode, (0.55, 0.75, (0.0, 0.5)))')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('standard gate_th -> 0.55')
