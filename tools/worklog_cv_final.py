# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
with open(os.path.join(BASE, 'docs', 'WORKLOG.md'), 'a', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join([
        '',
        '## 18 折诚实 CV 完整结果（2026-11-29 02:10）',
        '- 数据：18 张标注（b01-b08 + b10-b12,b14-b20），留一验证（每折 17 张训练）',
        '- 最终：precision 61.2% / recall 71.3% / F1 0.652 / 命中类型 95.6%',
        '- 对比 8 张（v1.5）：P62.3% / R71.0% / F1 0.658 / 类型 91.8%',
        '- 结论：数据 8→18 张，类别识别显著提升（91.8%→95.6%，+3.8pt），但检测位置召回/精度基本持平（F1 0.658→0.652，在噪声内）',
        '- 检测瓶颈确认：门控/架构而非数据量；b05（pred178/prec0.36）等密集阵是主要拖累',
        '- 下一阶段建议：换检测架构（heatmap/分割）或专门优化门控；继续加同分布标注收益有限',
        '- 脚本：tools/train_hybrid_cv_hb.py（带心跳）；日志：out/logs/hybrid18_cv2.log',
    ]))
print('worklog final cv')