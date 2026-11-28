# -*- coding: utf-8 -*-
import os
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
with open(os.path.join(BASE, 'docs', 'WORKLOG.md'), 'a', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join([
        '',
        '## 通宵任务：扩图库 + 新 EXE（2026-11-29 02:20-03:00）',
        '- 抓图：clashofclans-layouts.com TH16（war/defence/hybrid 分类页，?page 无分页），33 张新图 → b21-b53；合计 53 张',
        '- 事故与修复：首版抓取覆盖了 b01-b12（对应已标注数据），用 git checkout 全部恢复；之后抓图改为只写 b21+ 不覆盖',
        '- v3.0：53 图库打包（136,738,247 B，sha256 88a57dd3…），页面 53 图加载+保存通过，三模式预标注 85/100/77',
        '- v3.1：新增「导入图片…」（任意网图/截图 → clashlab_imports/），预标注按真实尺寸；修复 img/ 路径 join bug',
        '- v3.1 验证：sha256 d7d52fb1…（Release digest 一致）；smoke 预标注 85/100/77、补充 75、导入 ok、53 图页面保存 ok',
        '- 其他源探测：cocbases.com API/页面被 SSL/403 拦截；media.oneclash.com 只有缩略图(72KB)；clashspot 403 → TH16 可用源只有 33 张',
        '',
    ]))
print('worklog overnight')