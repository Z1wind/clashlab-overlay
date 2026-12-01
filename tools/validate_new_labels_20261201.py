# -*- coding: utf-8 -*-
'''校验 5 份新导出：类型词表 / 坐标 / 完全重复 / 图库对应。'''
import json, os, sys, collections
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
EXP = r'E:\ClashLab\exports'
meta = json.load(open(os.path.join(BASE, 'models', 'hybrid_meta.json'), encoding='utf-8'))
TYPES = set(meta.get('types') or [])
print('vocab', len(TYPES))
files = ['annot_b01_3.json','annot_b02.json','annot_b03.json','annot_b04.json','annot_b05.json']
for f in files:
    p = os.path.join(EXP, f)
    d = json.load(open(p, encoding='utf-8'))
    b = d.get('buildings') or []
    bad_types = sorted({x.get('type') for x in b if x.get('type') not in TYPES})
    tiles = [(x.get('type'), tuple(x.get('tile') or [])) for x in b]
    c = collections.Counter(tiles)
    dups = [(k, n) for k, n in c.items() if n > 1]
    bad_tile = [x for x in b if not (isinstance(x.get('tile'), list) and len(x['tile']) == 2 and 0 <= x['tile'][0] <= 43 and 0 <= x['tile'][1] <= 43)]
    grid = d.get('grid'); ver = d.get('version')
    print('%-16s bld=%3d | grid=%s ver=%s | bad_type=%s | bad_tile=%d | exact_dups=%d' % (f, len(b), grid, ver, bad_types, len(bad_tile), len(dups)))
    if dups:
        for k, n in dups[:4]:
            print('    DUP', n, k)
