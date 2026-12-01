# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
man = json.load(open(os.path.join(BASE, 'dataset', 'labels', 'manifest.json'), encoding='utf-8'))
by_img = {e['image']: e for e in man['labels']}
print('manifest entries', len(man['labels']))
for f, img in [('annot_b01_3.json','img/b34.jpg'),('annot_b02.json','img/b35.jpg'),('annot_b03.json','img/b36.jpg'),('annot_b04.json','img/b37.jpg'),('annot_b05.json','img/b38.jpg')]:
    d = json.load(open(os.path.join(r'E:\ClashLab\exports', f), encoding='utf-8'))
    cur = by_img.get(img)
    print('%-16s img=%s -> existing=%s' % (f, img, (cur['file'], cur['buildings'], cur['types']) if cur else 'NEW'))
    # 与现有标注比较 type+tile 重合度
    if cur:
        old = json.load(open(os.path.join(BASE, cur['file'].replace('/', os.sep)), encoding='utf-8'))
        new_set = {(x['type'], tuple(x['tile'])) for x in d['buildings']}
        old_set = {(x['type'], tuple(x['tile'])) for x in old['buildings']}
        print('    old_bld=%d new_bld=%d | same=%d new_only=%d old_only=%d' % (
            len(old_set), len(new_set), len(new_set & old_set), len(new_set - old_set), len(old_set - new_set)))
print('--- all manifest images ---')
print([ (e['file'].split('/')[-1], e['image'], e['buildings']) for e in man['labels'][10:24] ])
