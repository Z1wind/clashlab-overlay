# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
reps = {
 'README.md': [('精确落格 66.2%，建筑覆盖 88.3%', '精确落格 68.2%，建筑覆盖 87.5%'),
               ('**66.2%**', '**68.2%**'), ('**88.3%**', '**87.5%**'),
               ('926 / 3,709', '837 / 3,687'), ('（v6.4：42 基 + 硬负例门控 + 调参）', '（v6.5：42 基 + 两轮硬负例门控 + 调参）')],
 'README.zh-TW.md': [('精確落格 66.2%，建築覆蓋 88.3%', '精確落格 68.2%，建築覆蓋 87.5%')],
 'README.en.md': [('**66.2%**', '**68.2%**'), ('**88.3%**', '**87.5%**')],
 'annotator/README.md': [('| 精确落格 | 66.2% |', '| 精确落格 | 68.2% |'), ('| 建筑覆盖 | 88.3% |', '| 建筑覆盖 | 87.5% |')],
}
for fn, pairs in reps.items():
    p = os.path.join(BASE, fn)
    s = open(p, encoding='utf-8').read(); n = 0
    for a, b in pairs:
        if a in s: s = s.replace(a, b); n += 1
    open(p,'w',encoding='utf-8',newline='\n').write(s)
    print(fn, 'replaced', n)
