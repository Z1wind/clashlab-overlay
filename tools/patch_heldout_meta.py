# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE,'models','hybrid_meta.json')
d = json.load(open(p, encoding='utf-8'))
d['refine_peaks'] = True
d['gate_version'] = 'heldout37-mined'
json.dump(d, open(p,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('meta patched refine_peaks=True; keys', sorted(d.keys()))
