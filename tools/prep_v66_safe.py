# -*- coding: utf-8 -*-
'''切回「非挖掘门控 + 42 基嵌入」作为安全生产配置，并准备 v6.6。'''
import os, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
MOD = os.path.join(BASE,'models')
V = os.path.join(MOD,'versions','v65_b35fix')
for f in ('hybrid_gate.onnx','hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json'):
    shutil.copyfile(os.path.join(V,f), os.path.join(MOD,f))
print('production -> v65_b35fix (non-mined gate + 42-base emb)')
src = os.path.join(BASE,'dist','ClashLabAnnotator_Desktop_v65.html')
dst = os.path.join(BASE,'dist','ClashLabAnnotator_Desktop_v66.html')
if not os.path.exists(dst):
    t = open(src, encoding='utf-8').read()
    t = re.sub(r'<title>.*?</title>', '<title>ClashLab 阵型标注（桌面版 v6.6 · 42 基地 + 非挖掘门控 · 居中修正）</title>', t, count=1)
    open(dst,'w',encoding='utf-8',newline='\n').write(t); print('v66 html', os.path.getsize(dst))
p = os.path.join(BASE,'annotator','desktop_app.py'); s = open(p, encoding='utf-8').read()
s = s.replace('ClashLabAnnotator_Desktop_v65.html','ClashLabAnnotator_Desktop_v66.html').replace('v6.5 · 42 基地 + 门控迭代','v6.6 · 42 基地 + 非挖掘门控')
open(p,'w',encoding='utf-8',newline='\n').write(s); print('app -> v66')
b = os.path.join(BASE,'annotator','build.ps1'); s = open(b, encoding='utf-8').read()
open(b,'w',encoding='utf-8',newline='\n').write(s.replace('ClashLabAnnotator_Desktop_v65.html','ClashLabAnnotator_Desktop_v66.html')); print('build -> v66')
