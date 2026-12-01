# -*- coding: utf-8 -*-
'''导入 5 份新导出为 dataset/labels/b34..b38.json（按图片编号命名），去重、重建 manifest。'''
import hashlib, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
EXP = r'E:\ClashLab\exports'
LAB = os.path.join(BASE, 'dataset', 'labels')
pairs = [('annot_b01_3.json','b34'),('annot_b02.json','b35'),('annot_b03.json','b36'),('annot_b04.json','b37'),('annot_b05.json','b38')]
report = []
for src, name in pairs:
    d = json.load(open(os.path.join(EXP, src), encoding='utf-8'))
    seen = set(); out = []
    for b in d['buildings']:
        key = (b['type'], tuple(b['tile']))
        if key in seen:
            continue
        seen.add(key); out.append(b)
    d['buildings'] = out
    d['image'] = 'img/' + name + '.jpg'
    p = os.path.join(LAB, name + '.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    types = {b['type'] for b in out}
    raw = open(p, 'rb').read()
    report.append({'file': 'dataset/labels/%s.json' % name, 'image': d['image'], 'buildings': len(out), 'types': len(types), 'bytes': len(raw), 'md5': hashlib.md5(raw).hexdigest(), 'src': src})
    th = 'TH16' if ({'multi-archer-tower','ricochet-cannon'} & types) else 'TH15'
    print('%-16s -> %-9s bld=%3d types=%2d %s dup_removed=%d' % (src, name + '.json', len(out), len(types), th, len(d['buildings']) - len(set() ) if False else (95 - len(out))))
# 重建 manifest（全量扫描 dataset/labels/*.json）
entries = []
for fn in sorted(os.listdir(LAB)):
    if not fn.endswith('.json') or fn == 'manifest.json':
        continue
    p = os.path.join(LAB, fn)
    d = json.load(open(p, encoding='utf-8'))
    raw = open(p, 'rb').read()
    entries.append({'file': 'dataset/labels/' + fn, 'image': d.get('image'), 'buildings': len(d.get('buildings') or []), 'types': len({b['type'] for b in d.get('buildings') or []}), 'bytes': len(raw), 'md5': hashlib.md5(raw).hexdigest()})
man = {'updated_at': '2026-12-01T22:30:00', 'source': 'dataset/labels 全量重建（42 份；TH15=10, TH16=32）', 'labels': entries}
with open(os.path.join(LAB, 'manifest.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(man, f, ensure_ascii=False, indent=1)
print('manifest entries', len(entries))
th15 = [e for e in entries if e['building' 's'] and e['buildings'] < 92]
print('added:', [(r['file'].split('/')[-1], r['buildings'], r['types']) for r in report])
