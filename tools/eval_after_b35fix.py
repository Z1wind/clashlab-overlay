# -*- coding: utf-8 -*-
'''b35 四角修正后：全 42 基地对比（OLD-37 / M42-旧b35 / NEW-修正b35），含 b35 单独行。'''
import glob, json, os, sys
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
def th_of(x):
    ts = {b['type'] for b in x['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
def one(pa, p):
    x = json.load(open(p, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',x['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = x['image_size']
    quad = np.float32([[u*wn, v*hn] for u, v in x['corners_norm']])
    out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th_of(x))
    gts = [(b['type'], b['tile'][0]+.5, b['tile'][1]+.5) for b in x['buildings']]
    used=set(); ok=near=fp=tok=0
    for o in out:
        cx, cy = o['center']; best=None
        for gi,g in enumerate(gts):
            if gi in used: continue
            dd = abs(cx-g[1])+abs(cy-g[2])
            if dd < 1.6 and (best is None or dd < best[0]): best=(dd,gi)
        if best is None: fp+=1; continue
        used.add(best[1])
        if best[0] <= 0.6:
            ok+=1; tok += (o.get('type') == gts[best[1]][0])
        else: near+=1
    return dict(labels=len(gts), pred=len(out), ok=ok, near=near, fp=fp, miss=len(gts)-len(used), tok=tok)
labels = sorted(glob.glob(os.path.join(BASE,'dataset','labels','b*.json')))
dirs = [('OLD-37', os.path.join(BASE,'models','versions','v63_37labels')),
        ('M42', os.path.join(BASE,'models','versions','v64_42labels')),
        ('NEW-b35fix', os.path.join(BASE,'models'))]
for tag, d in dirs:
    pa = make(d)
    tot = dict(labels=0,pred=0,ok=0,near=0,fp=0,miss=0,tok=0); b35 = None
    for p in labels:
        r = one(pa, p)
        for k in tot: tot[k]+=r[k]
        if os.path.basename(p) == 'b35.json': b35 = r
    print('%-12s 42 bases: exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d type=%.3f' % (
        tag, tot['ok'], tot['pred'], 100.0*tot['ok']/max(1,tot['pred']), tot['near'], tot['fp'], tot['miss'], tot['tok']/max(1,tot['ok'])))
    if b35: print('             b35: exact=%d/%d (%.1f%%) near=%d fp=%d miss=%d' % (b35['ok'], b35['pred'], 100.0*b35['ok']/max(1,b35['pred']), b35['near'], b35['fp'], b35['miss']))
    print('             (excl b35: exact=%d/%d=%.1f%%)' % (tot['ok']-(b35['ok'] if b35 else 0), tot['pred']-(b35['pred'] if b35 else 0), 100.0*(tot['ok']-(b35['ok'] if b35 else 0))/max(1,(tot['pred']-(b35['pred'] if b35 else 0)))))
    print(flush=True)
print('DONE')
