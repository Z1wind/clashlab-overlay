# -*- coding: utf-8 -*-
'''42 基地全量重训流水线：备份 → 训练 → 硬负例门控 → 导出 ONNX → caps/meta → 评估。'''
import collections, glob, hashlib, json, os, shutil, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
LAB = os.path.join(BASE, 'dataset', 'labels')
MOD = os.path.join(BASE, 'models')
PY = r'D:\Python313\python.exe'
labels = sorted(p for p in glob.glob(os.path.join(LAB, 'b*.json')))
print('labels', len(labels), flush=True)
# 1) 备份
stamp = 'v64_42labels'
snap = os.path.join(MOD, 'versions', stamp)
os.makedirs(snap, exist_ok=True)
for f in ('hybrid_gate.onnx','hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json','hybrid_gate_hard.onnx'):
    src = os.path.join(MOD, f)
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join(snap, f))
print('backup ->', snap, flush=True)
# 2) 训练（env 传 42 份标注）
env = dict(os.environ)
env['CLASHLAB_EXPORTS'] = ';'.join(labels)
def run(script, tag):
    t0 = time.time()
    r = subprocess.run([PY, '-u', os.path.join(BASE, 'annotator', script)], cwd=BASE, env=env,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('[%s] exit=%d %.0fs' % (tag, r.returncode, time.time()-t0), flush=True)
    print((r.stdout or '')[-2500:], flush=True)
    if r.returncode != 0:
        print('STDERR', (r.stderr or '')[-1500:], flush=True)
        sys.exit(1)
run('train_hybrid_final.py', 'train')
run('train_gate_hard.py', 'gate_hard')
run('export_hybrid_onnx.py', 'export')
# 3) 用硬负例门控替换主门控
hard = os.path.join(MOD, 'hybrid_gate_hard.onnx')
if os.path.exists(hard):
    shutil.copyfile(os.path.join(MOD, 'hybrid_gate.onnx'), os.path.join(MOD, 'hybrid_gate_baseline.onnx'))
    shutil.copyfile(hard, os.path.join(MOD, 'hybrid_gate.onnx'))
    print('gate replaced with hard-neighborhood', os.path.getsize(os.path.join(MOD,'hybrid_gate.onnx')), flush=True)
# 4) meta 补字段
mp = os.path.join(MOD, 'hybrid_meta.json')
meta = json.load(open(mp, encoding='utf-8'))
meta['refine_peaks'] = True
meta['gate_version'] = 'hard-neighborhood-42b'
meta['caps_path'] = 'models/hybrid_caps.json'
json.dump(meta, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('meta', meta.get('types') and len(meta['types']), 'types | refine_peaks', meta['refine_peaks'], flush=True)
# 5) caps 按等级分别推导（≥2 基地出现的最大计数）
def th_of(d):
    ts = {b['type'] for b in d['buildings']}
    return '16' if ('multi-archer-tower' in ts or 'ricochet-cannon' in ts) else '15'
hist = {'15': collections.defaultdict(collections.Counter), '16': collections.defaultdict(collections.Counter)}
n15 = n16 = 0
for p in labels:
    d = json.load(open(p, encoding='utf-8'))
    th = th_of(d); n15 += th == '15'; n16 += th == '16'
    c = collections.Counter(b['type'] for b in d['buildings'])
    for t in c: hist[th][t][c[t]] += 1
caps = {}
for th in ('15','16'):
    caps[th] = {}
    for t, h in hist[th].items():
        vals = sorted(k for k in h if k > 0)
        robust = next((v for v in reversed(vals) if h[v] >= 2), max(vals))
        caps[th][t] = robust
out = {'_source': 'recomputed 2026-12-01 from 42 labels (TH15=%d, TH16=%d)' % (n15, n16), '15': caps['15'], '16': caps['16']}
json.dump(out, open(os.path.join(MOD, 'hybrid_caps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('caps 15:', len(caps['15']), '| caps 16:', len(caps['16']), '| labels TH15=%d TH16=%d' % (n15, n16), flush=True)
for f in ('hybrid_gate.onnx','hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json'):
    p = os.path.join(MOD, f)
    print('MODEL %-20s %8d B md5 %s' % (f, os.path.getsize(p), hashlib.md5(open(p,'rb').read()).hexdigest()[:12]), flush=True)
print('PIPELINE_DONE', flush=True)
