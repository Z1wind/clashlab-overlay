# -*- coding: utf-8 -*-
'''扫 refine 参数（range/step/gain）：12 基地上统计 exact/near/fp/miss。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
MD = os.path.join(BASE,'models')
pa = HybridAnnotator(os.path.join(MD,'hybrid_gate.onnx'), os.path.join(MD,'hybrid_emb.onnx'),
                     os.path.join(MD,'hybrid_protos.npz'), os.path.join(MD,'hybrid_meta.json'),
                     caps_path=os.path.join(MD,'hybrid_caps.json'))
def th_of(x):
    ts = {b['type'] for b in x['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
SUBSET = ['b01','b05','b11','b20','b34','b35','b36','b37','b38','b58','b82','b130']
items = []
for n in SUBSET:
    x = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = x['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
    items.append((img, quad, th_of(x), [(b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]))
print('bases', len(items), flush=True)
CONFIGS = [
    ('r1.0 s0.5 g0.03', '1.0', '0.5', '0.03'),
    ('r1.0 s0.5 g0.01', '1.0', '0.5', '0.01'),
    ('r1.0 s0.5 g0.00', '1.0', '0.5', '0.00'),
    ('r1.5 s0.5 g0.01', '1.5', '0.5', '0.01'),
    ('r1.0 s0.25 g0.01', '1.0', '0.25', '0.01'),
]
for tag, rr, st, g in CONFIGS:
    os.environ['CLASHLAB_REFINE_RANGE'] = rr
    os.environ['CLASHLAB_REFINE_STEP'] = st
    os.environ['CLASHLAB_REFINE_GAIN'] = g
    ok=near=fp=miss=pred=0
    for (img, quad, th, gts) in items:
        out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th)
        used=set(); pred += len(out)
        for o in out:
            cx, cy = o['center']; best=None
            for gi,gg in enumerate(gts):
                if gi in used: continue
                dd = abs(cx-gg[0])+abs(cy-gg[1])
                if dd < 1.6 and (best is None or dd < best[0]): best=(dd,gi)
            if best is None: fp+=1; continue
            used.add(best[1])
            if best[0] <= 0.6: ok+=1
            else: near+=1
        miss += len(gts)-len(used)
    print('%-20s exact=%3d/%3d (%.1f%%) near=%3d fp=%3d miss=%3d manual=%3d' % (tag, ok, pred, 100.0*ok/max(1,pred), near, fp, miss, near+fp+miss), flush=True)
print('DONE')
