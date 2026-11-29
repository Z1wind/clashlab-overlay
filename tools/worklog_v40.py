# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
with open(os.path.join(BASE, 'docs', 'WORKLOG.md'), 'a', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join([
        '',
        '## v4.0：177 张阵型大图库（2026-11-29 09:20）',
        '- 抓取 TH12-TH17 war/defence 共 144 张（clashofclans-layouts.com，1280 宽，去重后）',
        '- 图库构成：TH16 33 张 + TH12-17 144 张 = 177 张；旧 20 张原图从图库剔除（文件保留供训练）',
        '- EXE：201,077,788 B，md5 AE7CC1BD…，sha256 504c8066…（Release 上传 201/下载 md5 一致）',
        '- smoke：页面 177 图加载+保存 ok；预标注 85/100/77；补充 75；导入 ok',
        '- 已知限制：预标注模型仍为 TH16 训练版，在 TH12-15 图上会有漏检',
        '',
    ]))
print('worklog v40')