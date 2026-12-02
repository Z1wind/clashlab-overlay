# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE,'README.md'); s = open(p, encoding='utf-8').read()
old = '37 个基地 / 40 类；类型准确率 99.0%，精确落格 63.2%，建筑覆盖 85.1%（训练集内口径）。'
new = '42 个基地（TH15×10 + TH16×32，共 3,828 个建筑实例）/ 40 类；类型准确率约 99%，精确落格 66.2%，建筑覆盖 88.3%（训练集内口径）。'
assert old in s
open(p,'w',encoding='utf-8',newline='\n').write(s.replace(old,new)); print('README.md ok')
p = os.path.join(BASE,'README.zh-TW.md'); s = open(p, encoding='utf-8').read()
old = '37 個基地 / 40 類；類型準確率 99.0%，精確落格 63.2%，建築覆蓋 85.1%（訓練集內口徑）。'
new = '42 個基地（TH15×10 + TH16×32，共 3,828 個建築實例）/ 40 類；類型準確率約 99%，精確落格 66.2%，建築覆蓋 88.3%（訓練集內口徑）。'
assert old in s
open(p,'w',encoding='utf-8',newline='\n').write(s.replace(old,new)); print('zh-TW ok')
p = os.path.join(BASE,'README.en.md'); s = open(p, encoding='utf-8').read()
if '## Recognition model' not in s:
    block = ('## Recognition model\n\n'
             '- 42 bases / 3,828 building instances (TH15 ×10, TH16 ×32), 40 classes\n'
             '- Type accuracy ~99%, exact cell placement **66.2%**, detection coverage **88.3%** (in-training-set)\n'
             '- Rebuild / retrain: [docs/RETRAIN.md](docs/RETRAIN.md)\n\n')
    s = s.replace('## Companion: base annotator', block + '## Companion: base annotator', 1)
    open(p,'w',encoding='utf-8',newline='\n').write(s); print('EN section added')
