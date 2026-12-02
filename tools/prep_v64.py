# -*- coding: utf-8 -*-
'''准备 v6.4 打包：html 复制改标题、desktop_app 指向 v64。'''
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
src = os.path.join(BASE,'dist','ClashLabAnnotator_Desktop_v63.html')
dst = os.path.join(BASE,'dist','ClashLabAnnotator_Desktop_v64.html')
if not os.path.exists(dst):
    t = open(src, encoding='utf-8').read()
    t = re.sub(r'<title>.*?</title>', '<title>ClashLab 阵型标注（桌面版 v6.4 · 42 基地模型 · 硬负例门控 · 居中修正）</title>', t, count=1)
    open(dst, 'w', encoding='utf-8', newline='\n').write(t)
    print('v64 html', os.path.getsize(dst))
p = os.path.join(BASE,'annotator','desktop_app.py')
s = open(p, encoding='utf-8').read()
s = s.replace('ClashLabAnnotator_Desktop_v63.html', 'ClashLabAnnotator_Desktop_v64.html')
s = s.replace('v6.3 · annotator 子目录', 'v6.4 · 42 基地模型')
open(p,'w',encoding='utf-8',newline='\n').write(s)
print('desktop_app -> v64')
b = os.path.join(BASE,'annotator','build.ps1')
s = open(b, encoding='utf-8').read()
s = s.replace('ClashLabAnnotator_Desktop_v63.html', 'ClashLabAnnotator_Desktop_v64.html')
open(b,'w',encoding='utf-8',newline='\n').write(s)
print('build.ps1 -> v64')
