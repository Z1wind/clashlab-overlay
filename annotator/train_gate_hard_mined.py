# -*- coding: utf-8 -*-
'''门控重训（含挖掘硬负例）：在 train_gate_hard 基础上混入 CLASHLAB_EXTRA_NEG 挖出的假阳性 patch。'''
import json, os, random, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from clashlab.geo import Calib
S = 96
class Net(nn.Module):
    def __init__(self, n=2):
        super().__init__()
        def blk(i,o): return nn.Sequential(nn.Conv2d(i,o,3,padding=1), nn.BatchNorm2d(o), nn.ReLU(True), nn.MaxPool2d(2))
        self.f = nn.Sequential(blk(3,32), blk(32,64), blk(64,128), blk(128,192), nn.AdaptiveAvgPool2d(1))
        self.drop = nn.Dropout(0.2); self.head = nn.Linear(192, n)
    def forward(self, x): return self.head(self.drop(self.f(x).flatten(1)))
def warp(img, cal, ccx, ccy):
    x0, y0 = ccx-2.0, ccy-2.0
    p = [cal.tile_to_px(x0,y0), cal.tile_to_px(x0+4,y0), cal.tile_to_px(x0+4,y0+4), cal.tile_to_px(x0,y0+4)]
    H = cv2.getPerspectiveTransform(np.float32(p), np.float32([[0,0],[S,0],[S,S],[0,S]]))
    return cv2.warpPerspective(img, H, (S,S), flags=cv2.INTER_AREA)
def prep(path):
    d = json.load(open(path, encoding='utf-8'))
    img = cv2.imdecode(np.fromfile(os.path.join(BASE,'android','assets',d['image']), np.uint8), cv2.IMREAD_COLOR)
    wn, hn = d['image_size']
    q = np.float32([[u*wn, v*hn] for u, v in d['corners_norm']])
    return img, Calib.from_quad(q, n=44), [(b['type'], b['tile'][0], b['tile'][1]) for b in d['buildings']]
def main():
    paths = [x for x in re.split(r'[;\r\n]+', os.environ.get('CLASHLAB_EXPORTS','')) if x.strip()]
    extra_path = os.environ.get('CLASHLAB_EXTRA_NEG','')
    extra = np.load(extra_path)['neg'] if extra_path and os.path.exists(extra_path) else None
    print('bases', len(paths), '| mined_neg', 0 if extra is None else len(extra), flush=True)
    data = [dict(zip(('img','cal','blds'), prep(p))) for p in paths]
    rng = random.Random(21)
    DEV = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    anchors = [[(gx+0.5, gy+0.5) for (_t,gx,gy) in b['blds']] for b in data]
    pos = []
    for b, an in zip(data, anchors):
        for (ax, ay) in an: pos.append(warp(b['img'], b['cal'], ax, ay))
    print('pos', len(pos), flush=True)
    OFFS = [(1,0),(-1,0),(0,1),(0,-1),(.5,0),(-.5,0),(0,.5),(0,-.5),(1,1),(-1,-1),(1.5,0),(-1.5,0),(0,1.5),(0,-1.5)]
    def make_negs(k):
        outs = []
        for _ in range(k):
            bi = rng.randrange(len(data)); b = data[bi]; an = anchors[bi]
            if rng.random() < 0.6:
                ax, ay = an[rng.randrange(len(an))]
                dx, dy = OFFS[rng.randrange(len(OFFS))]
                cx, cy = ax+dx, ay+dy
                ok = True
                for (ox, oy) in an:
                    if abs(cx-ox)+abs(cy-oy) < 0.35: ok = False; break
                if not ok or not (0.5 <= cx <= 43.5 and 0.5 <= cy <= 43.5): continue
            else:
                cx = rng.uniform(1.0, 43.0); cy = rng.uniform(1.0, 43.0)
                if any(abs(cx-ox)+abs(cy-oy) < 2.2 for (ox,oy) in an): continue
            outs.append(warp(b['img'], b['cal'], cx, cy))
        return outs
    net = Net(2).to(DEV)
    opt = torch.optim.AdamW(net.parameters(), lr=1.6e-3, weight_decay=2e-4)
    lossf = nn.CrossEntropyLoss(weight=torch.tensor([1.0,2.5], device=DEV), label_smoothing=0.03)
    for ep in range(30):
        net.train()
        for it in range(110):
            npos = 24
            items = [pos[rng.randrange(len(pos))] for _ in range(npos)]
            negs = make_negs(24)
            if extra is not None and len(extra):
                k = min(16, max(4, len(negs)//2))
                negs += [extra[rng.randrange(len(extra))] for _ in range(k)]
            items += negs
            xs = np.stack(items)[:, :, :, ::-1].copy()
            x = torch.from_numpy(xs).permute(0,3,1,2).float().div(255).to(DEV)
            y = torch.tensor([1]*npos + [0]*(len(items)-npos), dtype=torch.long).to(DEV)
            loss = lossf(net(x), y); opt.zero_grad(); loss.backward(); opt.step()
        if ep % 5 == 0 or ep == 29:
            print('epoch', ep, 'loss %.4f' % float(loss.item()), flush=True)
    torch.save({'model': net.state_dict(), 'size': S}, os.path.join(BASE,'models','hybrid_gate_mined.pt'))
    net.eval(); net.cpu()
    torch.onnx.export(net, torch.randn(4,3,S,S), os.path.join(BASE,'models','hybrid_gate_mined.onnx'),
                      input_names=['input'], output_names=['logits'], opset_version=18, dynamo=False,
                      dynamic_axes={'input': {0:'batch'}, 'logits': {0:'batch'}})
    print('saved', os.path.getsize(os.path.join(BASE,'models','hybrid_gate_mined.onnx')), flush=True)
if __name__ == '__main__':
    main()
