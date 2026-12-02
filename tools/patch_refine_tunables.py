# -*- coding: utf-8 -*-
'''给 _refine_peak_centers 加环境变量可调：CLASHLAB_REFINE_RANGE / STEP / GAIN。'''
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE, 'annotator', 'preannotate_core.py')
s = open(p, encoding='utf-8').read()
old_offs = "        offs = [(ox, oy) for ox in (-1.0, -0.5, 0.0, 0.5, 1.0) for oy in (-1.0, -0.5, 0.0, 0.5, 1.0)]"
new_offs = '''        step = float(os.environ.get("CLASHLAB_REFINE_STEP", "0.5"))
        rr = float(os.environ.get("CLASHLAB_REFINE_RANGE", "1.0"))
        gain_th = float(os.environ.get("CLASHLAB_REFINE_GAIN", "0.03"))
        n = max(1, int(round(rr / step)))
        vals = [round(-rr + i * step, 3) for i in range(2 * n + 1)]
        offs = [(ox, oy) for ox in vals for oy in vals]
        mid = offs.index((0.0, 0.0))'''
old_cond = "            if float(row[bi]) > float(row[12]) + 0.03:"
new_cond = "            if float(row[bi]) > float(row[mid]) + gain_th:"
assert old_offs in s, 'offs not found'
assert old_cond in s, 'cond not found'
s = s.replace(old_offs, new_offs).replace(old_cond, new_cond)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched refine tunables')
