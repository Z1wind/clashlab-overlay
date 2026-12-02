# -*- coding: utf-8 -*-
'''对比候选生产配置在 5 个留出基地上的表现。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
os.environ['CLASHLAB_REFINE_GAIN'] = '0.00'
def ev(tag, d):
    pa = HybridAnnotator(os.path.join(d,'hybrid_gate.onnx'), os.path.join(d,'hybrid_emb.onnx'),
                         os.path.join(d,'hybrid_protos.npz'), os.path.join(d,'hybrid_meta.json'),
                         caps_path=os.path.join(d,'hybrid_caps.json'))
    ok=pred=near=fp=miss=0
    for n in ('b34','b35','b36','b37','b38'):
        x = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
        img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
        wn, hn = x['image_size']
        quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
        out = pa.detect(img, quad, gate_th=0.55, emb_th=0.75, phases=(0.0,0.5), th='16')
        gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]
        used=set(); pred += len(out)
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
        miss += len(gts)-len(used)
    print('%-22s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d manual=%d' % (tag, ok, pred, 100.0*ok/max(1,pred), near, fp, miss, near+fp+miss), flush=True)
V = os.path.join(BASE,'models','versions')
ev('OLD-37 (v6.3)', os.path.join(V,'v63_37labels'))
ev('b35fix (v6.4 gate)', os.path.join(V,'v65_b35fix'))
ev('mined1 (v6.4t)', os.path.join(V,'v66_mined'))
ev('mined2 (v6.5)', os.path.join(V,'v68_prod_v65'))
ev('M42 (old 42base)', os.path.join(V,'v64_42labels'))
