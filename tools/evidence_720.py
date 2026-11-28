# -*- coding: utf-8 -*-
import os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import cv2, numpy as np
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
p = os.path.join(BASE, 'out', 'ld_verify720.png')
d = open(p, 'rb').read()
img = cv2.imdecode(np.frombuffer(d, np.uint8), cv2.IMREAD_COLOR)
print('SCREENSHOT', 'bytes=' + str(len(d)), 'shape=' + str(img.shape[1]) + 'x' + str(img.shape[0]))
exe = os.path.join(BASE, 'dist', 'ClashLabAnnotator_Desktop_v2.1.exe')
e = open(exe, 'rb').read()
import hashlib
print('EXE_v2.1', 'bytes=' + str(len(e)), 'md5=' + hashlib.md5(e).hexdigest().upper(), 'sha256=' + hashlib.sha256(e).hexdigest())