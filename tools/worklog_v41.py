# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
with open(os.path.join(BASE, 'docs', 'WORKLOG.md'), 'a', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join([
        '',
        '## v4.1：225 图库含 TH18/19（2026-11-29 09:50）',
        '- 用户确认 TH18/19 地图仍 44×44；抓取 TH18/19 war+defence 共 48 张（w145-w192）',
        '- 图库：TH16 33 + TH12-17 144 + TH18/19 48 = 225 张',
        '- EXE：225,582,777 B，md5 4D4F35BE…，sha256 98aa0a23…（Release 上传 201/下载 md5 一致）',
        '- smoke：页面 225 图加载+保存 ok；预标注 85/100/77；补充 75；导入 ok',
        '- 待办：用户标注 TH18/19 各 8-12 张 → 重训加新建筑类 → v4.2',
        '',
    ]))
print('worklog v41')