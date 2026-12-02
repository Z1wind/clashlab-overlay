# -*- coding: utf-8 -*-
'''从预测假阳性中挖掘门控硬负例：高门控分、但离任何标注 >1.6 格的格子。'''
import json, glob, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from annotator.preannotate_core import HybridAnnotator, _crop
pa = HybridAnnotator(os.path.join(BASE,'models','hybrid_gate.onnx'), os.path.join(BASE,'models','hybrid_emb.onnx'),
                     os.path.join(BASE,'models','hybrid_protos.npz'), os.path.join(BASE,'models','hybrid_meta.json'),
                     caps_path=os.path.join(BASE,'models','hybrid_caps.json'))
def gp(crops):
    x = np.transpose(np.stack(crops)[:, :, :, ::-1].astype(np.float32)/255.0, (0,3,1,2))
    g = pa.gate.run(None, {pa.gate.get_inputs()[0].name: x})[0]
    e = np.exp(g - g.max(1, keepdims=True)); p = e / e.sum(1, keepdims=True)
    return p[:, 1]
mined, scores = [], []
labels = sorted(glob.glob(os.path.join(BASE,'dataset','labels','b*.json')))
for p in labels:
    d = json.load(open(p, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    cal = Calib.from_quad(quad, n=44)
    an = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
    cells, crops = [], []
    for ph in (0.0, 0.5):
        for cx in range(1, 43):
            for cy in range(1, 43):
                cells.append((cx+ph, cy+ph)); crops.append(_crop(img, cal, cx+ph, cy+ph, 96))
    probs = []
    for i in range(0, len(crops), 256):
        probs.extend(gp(crops[i:i+256]))
    probs = np.array(probs)
    for k, (cx, cy) in enumerate(cells):
        if probs[k] < 0.75: continue
        mx, my = cx+0.5, cy+0.5
        if any(abs(mx-a)+abs(my-b) < 1.6 for a, b in an): continue
        mined.append(crops[k]); scores.append(float(probs[k]))
print('mined patches', len(mined), flush=True)
if mined:
    order = np.argsort(scores)[::-1][:6000]
    arr = np.stack([mined[i] for i in order])
    np.savez_compressed(os.path.join(BASE,'out','logs','mined_neg.npz'), neg=arr)
    print('saved', arr.shape, 'mean score', float(np.mean([scores[i] for i in order])), flush=True)
