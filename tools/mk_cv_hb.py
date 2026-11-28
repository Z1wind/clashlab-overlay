# -*- coding: utf-8 -*-
"""给 train_hybrid_cv.py 加心跳打印：每折开始/gate每5轮/emb每10轮/折结束 带时间戳。"""
import os
BASE = r"C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat"
src = os.path.join(BASE, "tools", "train_hybrid_cv.py")
t = open(src, encoding="utf-8").read()
t = t.replace("import json, os, random, sys",
              "import json, os, random, sys, time\n_t0 = time.time()\ndef _hb(msg): print('[%6.1fs] %s' % (time.time()-_t0, msg), flush=True)", 1)
# 每折开始
t = t.replace("    for hold in range(len(data)):",
              "    for hold in range(len(data)):\n        _hb('fold %d start' % hold)", 1)
# gate 每5轮
t = t.replace("        for ep in range(26):",
              "        for ep in range(26):\n            if ep % 5 == 0: _hb('fold %d gate ep %d' % (hold, ep))", 1)
# emb 每10轮
t = t.replace("        for ep in range(30):",
              "        for ep in range(30):\n            if ep % 10 == 0: _hb('fold %d emb ep %d' % (hold, ep))", 1)
# 折结束
t = t.replace('        f1, th, prec, rec, tp, npred, tok = best_f1',
              '        _hb(\'fold %d eval done\' % hold)\n        f1, th, prec, rec, tp, npred, tok = best_f1', 1)
open(os.path.join(BASE, "tools", "train_hybrid_cv_hb.py"), "w", encoding="utf-8", newline="\n").write(t)
print("heartbeat script written")
