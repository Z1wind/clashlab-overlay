# -*- coding: utf-8 -*-
'''按估计出的 δ 平移基地四角；先备份原始标注。'''
import json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
LAB = os.path.join(BASE,'dataset','labels')
BKP = os.path.join(BASE,'out','labels_backup')
os.makedirs(BKP, exist_ok=True)
FIX = {'b35': (-0.3, -0.1)}
for name, (du, dv) in FIX.items():
    p = os.path.join(LAB, name + '.json')
    shutil.copyfile(p, os.path.join(BKP, name + '.json.bak'))
    d = json.load(open(p, encoding='utf-8'))
    wn, hn = d['image_size']
    quad = [[u*wn, v*hn] for u, v in d['corners_norm']]
    top, right, bottom, left = quad
    Eu = ((right[0]-top[0])/44.0, (right[1]-top[1])/44.0)
    Ev = ((left[0]-top[0])/44.0, (left[1]-top[1])/44.0)
    t = (du*Eu[0] + dv*Ev[0], du*Eu[1] + dv*Ev[1])
    new = [[ (x + t[0])/wn, (y + t[1])/hn] for (x, y) in quad]
    d['corners_norm'] = new
    d['corners'] = [[x + t[0], y + t[1]] for (x, y) in quad]
    d['calib_fix'] = {'delta_tile': [du, dv], 'shift_px': [round(t[0],3), round(t[1],3)], 'applied_at': '2026-12-02'}
    json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print(name, 'shift_px', round(t[0],2), round(t[1],2), '| corners_norm0', [round(v,4) for v in new[0]])
print('done')
