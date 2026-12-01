# -*- coding: utf-8 -*-
'''42 基地对比评估：旧 37 标模型（versions/v63_37labels） vs 新 42 标模型（models/）。'''
import glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
sys.path.insert(0, BASE)
import cv2, numpy as np
from clashlab.geo import Calib
from tools.preannotate_core import HybridAnnotator
OLD = os.path.join(BASE, 'models', 'versions', 'v63_37labels')
NEW = os.path.join(BASE, 'models')
def make(d):
    return HybridAnnotator(os.path.join(d,'hybrid_gate.onnx'), os.path.join(d,'hybrid_emb.onnx'),
                           os.path.join(d,'hybrid_protos.npz'), os.path.join(d,'hybrid_meta.json'),
                           caps_path=os.path.join(d,'hybrid_caps.json'))
def th_of(d):
    ts = {b['type'] for b in d['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
def evaluate(pa, labels):
    tot = dict(labels=0, pred=0, ok=0, near=0, fp=0, miss=0, type_ok=0, type_tot=0)
    per = {}
    for p in labels:
        d = json.load(open(p, encoding='utf-8'))
        img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
        wn, hn = d['image_size']
        quad = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
        out = pa.detect(img, quad, gate_th=0.60, emb_th=0.75, phases=(0.0,0.5), th=th_of(d))
        gts = [(b['type'], b['tile'][0]+.5, b['tile'][1]+.5) for b in d['buildings']]
        used = set(); ok = near = fp = 0
        for o in out:
            cx, cy = o['center']
            best = None
            for gi, g in enumerate(gts):
                if gi in used: continue
                dd = abs(cx-g[1]) + abs(cy-g[2])
                if dd < 1.6 and (best is None or dd < best[0]): best = (dd, gi)
            if best is None:
                fp += 1; continue
            used.add(best[1])
            if best[0] <= 0.6:
                ok += 1
                if o.get('type') == gts[best[1]][0]: tot['type_ok'] += 1
                tot['type_tot'] += 1
            else:
                near += 1
        miss = len(gts) - len(used)
        name = os.path.basename(p)[:-5]
        per[name] = (len(gts), len(out), ok, near, fp, miss)
        tot['labels'] += len(gts); tot['pred'] += len(out); tot['ok'] += ok; tot['near'] += near; tot['fp'] += fp; tot['miss'] += miss
    return tot, per
labels = sorted(glob.glob(os.path.join(BASE,'dataset','labels','b*.json')))
print('labels', len(labels), flush=True)
res = {}
for tag, d in (('OLD', OLD), ('NEW', NEW)):
    pa = make(d)
    tot, per = evaluate(pa, labels)
    res[tag] = (tot, per)
    print('%s labels=%d pred=%d exact=%d (%.1f%%) near=%d fp=%d miss=%d type_acc=%.3f' % (
        tag, tot['labels'], tot['pred'], tot['ok'], 100.0*tot['ok']/max(1,tot['pred']), tot['near'], tot['fp'], tot['miss'],
        tot['type_ok']/max(1,tot['type_tot'])), flush=True)
    for n in ('b34','b35','b36','b37','b38'):
        if n in per: print('   %s %s' % (n, per[n]), flush=True)
print('DONE', flush=True)
