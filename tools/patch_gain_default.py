# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE, 'annotator', 'preannotate_core.py')
s = open(p, encoding='utf-8').read()
old = 'gain_th = float(os.environ.get("CLASHLAB_REFINE_GAIN", "0.03"))'
new = 'gain_th = float(os.environ.get("CLASHLAB_REFINE_GAIN", "0.00"))'
assert old in s
s = s.replace(old, new)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('default refine gain -> 0.00')
