# -*- coding: utf-8 -*-
'''在修正后的 b35 上分别评估：OLD-37（未见 b35）/ M42（b35 旧标注训练）/ 新模型（b35 修正后重训）。
用修正后的四角 + 同一份标注，衡量「四角修正」本身的效果。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
def make(d):
    return HybridAnnotator(os.path.join(d,'hybrid_gate.onnx'), os.path.join(d,'hybrid_emb.onnx'),
                           os.path.join(d,'hybrid_protos.npz'), os.path.join(d,'hybrid_meta.json'),
                           caps_path=os.path.join(d,'hybrid_caps.json'))
def eval_b35(tag, mdir, label_path):
    pa = make(mdir)
    d = json.load(open(label_path, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th='16')
    gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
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
    print('%-24s exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d' % (tag, ok, len(out), 100.0*ok/max(1,len(out)), near, fp, len(gts)-len(used)), flush=True)
BKP = os.path.join(BASE,'out','labels_backup','b35.json.bak')
FIXED = os.path.join(BASE,'dataset','labels','b35.json')
eval_b35('OLD-37 on OLD quad', os.path.join(BASE,'models','versions','v63_37labels'), BKP)
eval_b35('OLD-37 on FIXED quad', os.path.join(BASE,'models','versions','v63_37labels'), FIXED)
eval_b35('M42 on OLD quad', os.path.join(BASE,'models','versions','v64_42labels'), BKP)
eval_b35('M42 on FIXED quad', os.path.join(BASE,'models','versions','v64_42labels'), FIXED)
if os.path.exists(os.path.join(BASE,'models','hybrid_gate.onnx')):
    eval_b35('NEW on FIXED quad', os.path.join(BASE,'models'), FIXED)
print('DONE')
