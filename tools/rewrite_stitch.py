# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE, 'tools', 'auto_capture.py')
lines = open(p, encoding='utf-8').read().split('\n')
start = next(i for i,s in enumerate(lines) if s.startswith('def stitch('))
end = next(i for i,s in enumerate(lines) if s.startswith('print("== 首页 =="'))
new_fn = [
    'def stitch(all_frames):',
    '    imgs = [f[0] for f in all_frames]',
    '    h, w = imgs[0].shape[:2]',
    '    offs = [f[1] for f in all_frames]',
    '    xs = [o[0] for o in offs]; ys = [o[1] for o in offs]',
    '    minx, miny = min(xs), min(ys)',
    '    W = int(round(max(xs)-minx+w)); H = int(round(max(ys)-miny+h))',
    '    # 1) 中值画布',
    '    tmp = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)',
    '    for img, (dx, dy) in zip(imgs, offs):',
    '        x = int(round(dx-minx)); y = int(round(dy-miny))',
    '        tmp[y:y+h, x:x+w] += img.astype(np.float32); cnt[y:y+h, x:x+w] += 1.0',
    '    med = tmp / np.maximum(cnt, 1e-9)[..., None]',
    '    # 2) 对齐后差异 => UI/动画掩码（每帧）',
    '    bestd = np.full((H, W), 1e18, np.float32); out = np.zeros((H, W, 3), np.uint8)',
    '    valid = np.zeros((H, W), bool)',
    '    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7,7))',
    '    for img, (dx, dy) in zip(imgs, offs):',
    '        x = int(round(dx-minx)); y = int(round(dy-miny))',
    '        diff = np.abs(img.astype(np.float32) - med[y:y+h, x:x+w]).max(2)',
    '        bad = cv2.dilate((diff > 55).astype(np.uint8), k).astype(bool)',
    '        ok = ~bad',
    '        yy, xx = np.mgrid[0:h, 0:w]',
    '        cxf = x + w/2.0; cyf = y + h/2.0',
    '        dist = ((xx + x - cxf)**2 + (yy + y - cyf)**2).astype(np.float32)',
    '        sb = bestd[y:y+h, x:x+w]; so = out[y:y+h, x:x+w]',
    '        m = (dist < sb) & ok',
    '        sb[m] = dist[m]; so[m] = img[m]',
    '        bestd[y:y+h, x:x+w] = sb; out[y:y+h, x:x+w] = so',
    '        valid[y:y+h, x:x+w] |= ok',
    '    holes = ~valid',
    '    hx0, hx1 = int(W*0.15), int(W*0.85)',
    '    hy0, hy1 = int(H*0.15), int(H*0.85)',
    '    hole_ratio = float(holes[hy0:hy1, hx0:hx1].mean())',
    '    return out, holes, hole_ratio, W, H',
]
lines = lines[:start] + new_fn + lines[end:]
open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
print('stitch rewritten lines', start, end)