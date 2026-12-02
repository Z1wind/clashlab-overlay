# -*- coding: utf-8 -*-
'''更新三语 README + annotator README 的模型指标（42 基 v6.4）。'''
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
SUB = {
 'README.md.txt': None,
 'README.md': [
   ('| 训练数据 | 37 个基地 / 2,876 个建筑实例 | TH15 ×10 + TH16 ×27 |', '| 训练数据 | 42 个基地 / 3,828 个建筑实例 | TH15 ×10 + TH16 ×32 |'),
   ('| 精确落格 | **63.2%** | 预测标签落在人工标注那一格（v6.1 居中修正后） |', '| 精确落格 | **66.2%** | 预测标签落在人工标注那一格（v6.4：42 基 + 硬负例门控 + 调参） |'),
   ('| 建筑覆盖 | **85.1%** | 人工标注建筑被检出的比例 |', '| 建筑覆盖 | **88.3%** | 人工标注建筑被检出的比例 |'),
   ('| 近差（±1 格） | 785 / 3,387 | 同比减半 |', '| 近差（±1 格） | 926 / 3,709 | 拖拽微调即可 |'),
 ],
 'README.en.md': [
   ('| Training data | 37 bases / 2,876 building instances (TH15 ×10, TH16 ×27) |', '| Training data | 42 bases / 3,828 building instances (TH15 ×10, TH16 ×32) |'),
   ('| Exact cell placement | **63.2%** |', '| Exact cell placement | **66.2%** |'),
   ('| Detection coverage | **85.1%** |', '| Detection coverage | **88.3%** |'),
 ],
 'README.zh-TW.md': [
   ('| 訓練資料 | 37 個基地 / 2,876 個建築實例 | TH15 ×10 + TH16 ×27 |', '| 訓練資料 | 42 個基地 / 3,828 個建築實例 | TH15 ×10 + TH16 ×32 |'),
   ('| 精確落格 | **63.2%** |', '| 精確落格 | **66.2%** |'),
   ('| 建築覆蓋 | **85.1%** |', '| 建築覆蓋 | **88.3%** |'),
 ],
 'annotator/README.md': [
   ('| 訓練データ', None),
   ('| 训练数据 | 37 个基地 / 2,876 个建筑实例 | TH15 ×10 + TH16 ×27 |', '| 训练数据 | 42 个基地 / 3,828 个建筑实例 | TH15 ×10 + TH16 ×32 |'),
   ('| 精确落格 | 63.2% |', '| 精确落格 | 66.2% |'),
   ('| 建筑覆盖 | 85.1% |', '| 建筑覆盖 | 88.3% |'),
 ],
}
for fn, reps in SUB.items():
    if fn.endswith('.txt'): continue
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read()
    n = 0
    for old, new in reps:
        if new is None: continue
        if old in s:
            s = s.replace(old, new); n += 1
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print(fn, 'replacements', n)
