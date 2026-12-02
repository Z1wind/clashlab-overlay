# -*- coding: utf-8 -*-
'''留出验证：排除 b34–b38 重训（37 基）→ 在 5 个留出基地上评估泛化；随后恢复生产模型。'''
import glob, json, os, shutil, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'C:\Users\Admin（无密码）\Doubao\chats\2026-11-23\new-chat'
MOD = os.path.join(BASE,'models')
PY = r'D:\Python313\python.exe'
snap = os.path.join(MOD,'versions','v68_prod_v65')
os.makedirs(snap, exist_ok=True)
for f in ('hybrid_gate.onnx','hybrid_emb.onnx','hybrid_protos.npz','hybrid_meta.json','hybrid_caps.json'):
    shutil.copyfile(os.path.join(MOD,f), os.path.join(snap,f))
print('snapshot ->', snap, flush=True)
labels = sorted(p for p in glob.glob(os.path.join(BASE,'dataset','labels','b*.json')))
held = [p for p in labels if os.path.basename(p) in ('b34.json','b35.json','b36.json','b37.json','b38.json')]
train = [p for p in labels if p not in held]
print('train', len(train), 'heldout', len(held), flush=True)
env = dict(os.environ); env['CLASHLAB_EXPORTS'] = ';'.join(train)
def run(script, env=env):
    t0 = time.time()
    r = subprocess.run([PY,'-u',os.path.join(BASE,'annotator',script)], cwd=BASE, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('[%s] exit=%d %.0fs' % (script, r.returncode, time.time()-t0), flush=True)
    print((r.stdout or '')[-1200:], flush=True)
    if r.returncode: print('ERR', (r.stderr or '')[-800:], flush=True); sys.exit(1)
run('train_hybrid_final.py')
env2 = dict(env); env2['CLASHLAB_EXTRA_NEG'] = os.path.join(BASE,'out','logs','mined_neg_all.npz')
run('train_gate_hard_mined.py', env2)
shutil.copyfile(os.path.join(MOD,'hybrid_gate_mined.onnx'), os.path.join(MOD,'hybrid_gate.onnx'))
run('export_hybrid_onnx.py')
print('HELDOUT_TRAINED', flush=True)
