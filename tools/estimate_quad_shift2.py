# -*- coding: utf-8 -*-
'''估计各基地四角平移偏差 δ（tile 单位）。修正 crop 约定：门控中心 = crop 参数 +0.5，
因此 crop 参数应取 tile + du（tile 为整数标注坐标）。'''
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from annotator.preannotate_core import HybridAnnotator, _crop
OLD = os.path.join(BASE, 'models', 'versions', 'v63_37labels')
pa = HybridAnnotator(os.path.join(OLD,'hybrid_gate.onnx'), os.path.join(OLD,'hybrid_emb.onnx'),
                     os.path.join(OLD,'hybrid_protos.npz'), os.path.join(OLD,'hybrid_meta.json'),
                     caps_path=os.path.join(OLD,'hybrid_caps.json'))
def load(n):
    d = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    return d, img, quad
def gp(crops):
    x = np.transpose(np.stack(crops)[:, :, :, ::-1].astype(np.float32)/255.0, (0,3,1,2))
    g = pa.gate.run(None, {pa.gate.get_inputs()[0].name: x})[0]
    e = np.exp(g - g.max(1, keepdims=True)); p = e / e.sum(1, keepdims=True)
    return p[:, 1]
def estimate(n, step=0.1, rng=1.0):
    d, img, quad = load(n)
    cal = Calib.from_quad(quad, n=44)
    tiles = [(b['tile'][0], b['tile'][1]) for b in d['buildings']]
    offs = [round(-rng + i*step, 2) for i in range(int(2*rng/step)+1)]
    crops, keys = [], []
    for du in offs:
        for dv in offs:
            for (tu, tv) in tiles:
                crops.append(_crop(img, cal, tu+du, tv+dv, 96)); keys.append((du, dv))
    probs = []
    for i in range(0, len(crops), 256):
        probs.extend(gp(crops[i:i+256]))
    probs = np.array(probs)
    acc = {}
    for k, key in enumerate(keys):
        acc.setdefault(key, 0.0)
        acc[key] += probs[k]
    mean = {k: v/len(tiles) for k, v in acc.items()}
    best = max(mean, key=mean.get)
    zero = mean[(0.0, 0.0)]
    return best, zero, mean[best]
for n in ('b34','b35','b36','b37','b38','b01','b03','b11','b20'):
    best, z, b = estimate(n)
    print('%-4s best=(%+.1f,%+.1f) gate@0=%.3f gate@best=%.3f gain=%+.3f' % (n, best[0], best[1], z, b, b-z), flush=True)
