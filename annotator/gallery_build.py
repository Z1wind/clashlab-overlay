# -*- coding: utf-8 -*-
'''修复 v6.2：重建 IMAGES 数组，使其与 IMGIDS 严格同序（只内联 IMGIDS 的 200 张）。'''
import base64, hashlib, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v62.html')
dst = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v62.html')
t = open(src, encoding='utf-8').read()
m = re.search(r'var IMGIDS=\[(.*?)\];', t, re.S)
ids = re.findall(r'"([^"]+)"', m.group(1))
print('IMGIDS', len(ids), ids[:2])
IMGD = os.path.join(BASE, 'android', 'assets', 'img')
uris = []
missing = []
for rel in ids:
    p = os.path.join(BASE, 'android', 'assets', rel)
    if not os.path.exists(p):
        missing.append(rel); continue
    raw = open(p, 'rb').read()
    uris.append('data:image/jpeg;base64,' + base64.b64encode(raw).decode('ascii'))
print('built uris', len(uris), 'missing', missing[:5])
new_arr = 'var IMAGES=[' + ','.join('"%s"' % u for u in uris) + '];'
m2 = re.search(r'var IMAGES=\[.*?\];', t, re.S)
print('old IMAGES span chars', m2.end()-m2.start())
t2 = t[:m2.start()] + new_arr + t[m2.end():]
# 校验：IMAGES[0] 解码 md5 应等于 ids[0] 文件的 md5
first = base64.b64decode(uris[0].split(',', 1)[1])
print('NEW IMAGES[0] md5', hashlib.md5(first).hexdigest(), '| file', ids[0], 'md5', hashlib.md5(open(os.path.join(BASE,'android','assets',ids[0]),'rb').read()).hexdigest())
t2 = re.sub(r'<title>.*?</title>', '<title>ClashLab 阵型标注（桌面版 v6.2 · 图库顺序修复 · 居中修正 · 快捷键）</title>', t2, count=1)
open(dst, 'w', encoding='utf-8', newline='\n').write(t2)
print('wrote v62 html', len(t2), 'IMAGES count', t2.count('data:image/jpeg;base64,'))
