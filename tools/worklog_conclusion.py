# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
with open(os.path.join(BASE, 'docs', 'WORKLOG.md'), 'a', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join([
        '',
        '## 结论：数据翻倍未提升诚实 CV（2026-11-29 01:00）',
        '- 8 张数据 诚实 CV：F1 0.658',
        '- 18 张数据 18 折 CV（前 6 折）：F1 0.667/0.729/0.709/0.671/0.498/0.663，均值 0.656',
        '- 18 张数据 8 折抽样（前 5 折）：0.674/0.687/0.700/0.561/0.601，均值 0.645',
        '- 训练集内精度提升：b03 标准档 P84.0→91.8（+7.8pt）',
        '- 结论：18 张 vs 8 张对未见图泛化无统计显著提升；瓶颈从「数据量」转为「模型结构/阈值策略/密集阵」',
        '- 逐类型最弱（v2.1 leaky 整体 R72.6%）：barracks 0.28、dark-spell-factory 0.39、dark-barracks 0.41、pet-house 0.50、elixir-storage 0.52、laboratory 0.53、elixir-collector/gold-mine/drill 0.52-0.53',
        '- 建议下一步（需用户确认）：换 heatmap 检测架构（需 40+ 张）、或针对性补密集阵数据、或改门控多尺度策略',
        '- v2.1 已发布：dist/ClashLabAnnotator_Desktop_v2.1.exe（sha256 082b7cb8…，Release digest 一致）',
        '',
    ]))
print('worklog conclusion')