# -*- coding: utf-8 -*-
import base64, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
IMG = os.path.join(BASE, 'android', 'assets', 'img')
SRC = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v40.html')
t = open(SRC, encoding='utf-8').read()
files = []
for f in sorted(os.listdir(IMG)):
    if not f.lower().endswith('.jpg'): continue
    m = re.match(r'b(\d+)\.jpg', f)
    if m and 1 <= int(m.group(1)) <= 20: continue
    files.append(f)
print('library images:', len(files))
urls = ['data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(IMG, f), 'rb').read()).decode() for f in files]
ids = 'var IMGIDS=' + json.dumps(['img/' + f for f in files], ensure_ascii=False) + ';'
imgs = 'var IMAGES=' + json.dumps(urls, ensure_ascii=False) + ';'
out = []
for ln in t.split('\n'):
    s = ln.strip()
    if s.startswith('var IMGIDS='): out.append(ids)
    elif s.startswith('var IMAGES='): out.append(imgs)
    else: out.append(ln)
t = '\n'.join(out)
t = re.sub(r'<title>.*?</title>', '<title>ClashLab 阵型标注（桌面版 v4.1 · %d 图库）</title>' % len(files), t, count=1)
t = t.replace('（桌面版 v4.0 · 177 图库）', '（桌面版 v4.1 · %d 图库）' % len(files))
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v41.html')
open(dst, 'w', encoding='utf-8', newline='\n').write(t)
print('v41 html', len(t), 'bytes')