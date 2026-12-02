# -*- coding: utf-8 -*-
'''同一组参数下对比：OLD-37 快照 vs 当前（留出模型）。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
os.environ['CLASHLAB_REFINE_GAIN'] = '0.00'
def eval_dir(tag, d, names):
    pa = HybridAnnotator(os.path.join(d,'hybrid_gate.onnx'), os.path.join(d,'hybrid_emb.onnx'),
                         os.path.join(d,'hybrid_protos.npz'), os.path.join(d,'hybrid_meta.json'),
                         caps_path=os.path.join(d,'hybrid_caps.json'))
    tot = [0,0,0,0,0,0]
    for n in names:
        x = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
        img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
        wn, hn = x['image_size']
        quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
        out = pa.detect(img, quad, gate_th=0.55, emb_th=0.75, phases=(0.0,0.5), th='16')
        gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]
        used=set(); ok=near=fp=0
        for o in out:
            cx, cy = o['center']; best=None
            for gi,g in enumerate(gts):
                if gi in used: continue
                dd = abs(cx-g[0])+abs(cy-g[1])
                if dd < 1.6 and (best is None or dd < best[0]): best=(dd,gi)
            if best is None: fp+=1; continue
            used.add(best[1])
            if best[0] <= 0.6: ok+=1
            else: near+=1
        tot[0]+=ok; tot[1]+=len(out); tot[2]+=near; tot[3]+=fp; tot[4]+=len(gts)-len(used); tot[5]+=len(gts)
    print('%-12s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d manual=%d' % (tag, tot[0], tot[1], 100.0*tot[0]/max(1,tot[1]), tot[2], tot[3], tot[4], tot[2]+tot[3]+tot[4]), flush=True)
eval_dir('OLD-37', os.path.join(BASE,'models','versions','v63_37labels'), ['b34','b35','b36','b37','b38'])
eval_dir('HELDOUT-37', os.path.join(BASE,'models'), ['b34','b35','b36','b37','b38'])
