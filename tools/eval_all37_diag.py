# -*- coding: utf-8 -*-
"""37 基全量：精确命中/近差/误标/漏标（新管线 vs v6.0 快照）。"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from tools.preannotate_core import HybridAnnotator
def th_of(d):
    types = {b['type'] for b in d['buildings']}
    return '16' if ('multi-archer-tower' in types or 'ricochet-cannon' in types) else '15'
names = sorted(f[:-5] for f in os.listdir(os.path.join(BASE,'dataset','labels')) if f.startswith('b') and f.endswith('.json'))
def make(mdir):
    return HybridAnnotator(os.path.join(mdir,'hybrid_gate.onnx'), os.path.join(mdir,'hybrid_emb.onnx'),
                           os.path.join(mdir,'hybrid_protos.npz'), os.path.join(mdir,'hybrid_meta.json'),
                           caps_path=os.path.join(BASE,'models','hybrid_caps.json'))
def run(pa, names):
    agg = {'pred':0,'ok':0,'near':0,'fp':0,'gt':0,'cov':0}
    for n in names:
        d = json.load(open(os.path.join(BASE,'dataset','labels',n+'.json'), encoding='utf-8'))
        img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
        wn, hn = d['image_size']
        quad = [[u*wn, v*hn] for u, v in d['corners_norm']]
        out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th_of(d))
        gts = [(b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
        matched = set()
        for o in out:
            cx, cy = o['center']; best = None
            for gi, g in enumerate(gts):
                dd = abs(cx-g[0])+abs(cy-g[1])
                if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi)
            if best:
                matched.add(best[1])
                if best[0] <= 0.6: agg['ok'] += 1
                else: agg['near'] += 1
            else: agg['fp'] += 1
        agg['pred'] += len(out); agg['gt'] += len(gts); agg['cov'] += len(matched)
    return agg
for label, mdir in (('OLD v6.0', os.path.join(BASE,'models','versions','v60_37labels')), ('NEW v6.1', os.path.join(BASE,'models'))):
    agg = run(make(mdir), names)
    print('%-9s pred=%d ok=%d(%.1f%%) near=%d fp=%d leak=%d 覆盖=%.1f%%' % (
        label, agg['pred'], agg['ok'], 100.0*agg['ok']/max(1,agg['pred']), agg['near'], agg['fp'],
        agg['gt']-agg['cov'], 100.0*agg['cov']/max(1,agg['gt'])), flush=True)
