# -*- coding: utf-8 -*-
'''按 tuned 参数（gate .55 / gain 0）评估多个模型目录，输出人工动作合计。用法: tag=dir ...'''
import glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
os.environ['CLASHLAB_REFINE_GAIN'] = '0.00'
def th_of(x):
    ts = {b['type'] for b in x['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
labels = sorted(glob.glob(os.path.join(BASE,'dataset','labels','b*.json')))
items = []
for p in labels:
    x = json.load(open(p, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = x['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
    items.append((img, quad, th_of(x), [(b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]))
print('bases', len(items), flush=True)
for arg in sys.argv[1:]:
    tag, d = arg.split('=', 1)
    pa = HybridAnnotator(os.path.join(d,'hybrid_gate.onnx'), os.path.join(d,'hybrid_emb.onnx'),
                         os.path.join(d,'hybrid_protos.npz'), os.path.join(d,'hybrid_meta.json'),
                         caps_path=os.path.join(d,'hybrid_caps.json'))
    ok=near=fp=miss=pred=0
    for (img, quad, th, gts) in items:
        out = pa.detect(img, quad, gate_th=0.55, emb_th=0.75, phases=(0.0,0.5), th=th)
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
    print('%-12s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d manual=%d' % (tag, ok, pred, 100.0*ok/max(1,pred), near, fp, miss, near+fp+miss), flush=True)
print('DONE')
