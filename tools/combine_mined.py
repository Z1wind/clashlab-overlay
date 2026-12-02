# -*- coding: utf-8 -*-
import numpy as np, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
a = np.load(os.path.join(BASE,'out','logs','mined_neg.npz'))['neg']
b = np.load(os.path.join(BASE,'out','logs','mined_neg2.npz'))['neg']
both = np.concatenate([a, b], axis=0)
np.savez_compressed(os.path.join(BASE,'out','logs','mined_neg_all.npz'), neg=both)
print('combined', both.shape)
