# -*- coding: utf-8 -*-
'''隔离：门控 vs 嵌入，看留出模型差在哪。'''
import json, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
os.environ['CLASHLAB_REFINE_GAIN'] = '0.00'
OLD = os.path.join(BASE,'models','versions','v63_37labels')
NEW = os.path.join(BASE,'models')
T1 = os.path.join(BASE,'out','logs','combo_gate_old'); T2 = os.path.join(BASE,'out','logs','combo_emb_old')
for d in (T1, T2): os.makedirs(d, exist_ok=True)
# A: old gate + new emb
for f in ('hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json'):
    shutil.copyfile(os.path.join(NEW,f), os.path.join(T1,f))
shutil.copyfile(os.path.join(OLD,'hybrid_gate.onnx'), os.path.join(T1,'hybrid_gate.onnx'))
# B: new gate + old emb
for f in ('hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json'):
    shutil.copyfile(os.path.join(OLD,f), os.path.join(T2,f))
shutil.copyfile(os.path.join(NEW,'hybrid_gate.onnx'), os.path.join(T2,'hybrid_gate.onnx'))
# meta refine
for d in (T1, T2):
    p = os.path.join(d,'hybrid_meta.json'); m = json.load(open(p, encoding='utf-8')); m['refine_peaks'] = True
    json.dump(m, open(p,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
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
    print('%-18s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d' % (tag, ok, pred, 100.0*ok/max(1,pred), near, fp, miss), flush=True)
ev('guard=old+emb=new', T1)
ev('guard=new+emb=old', T2)
ev('both=new(heldout)', NEW)
ev('both=old', OLD)
