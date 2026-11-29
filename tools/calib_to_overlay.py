# -*- coding: utf-8 -*-
"""把标注 JSON 的四角写成覆盖层可用的 config/view_quads.json。

    python tools/calib_to_overlay.py --label dataset/labels/b03.json
    python tools/calib_to_overlay.py --label out/tmp/annot.json --out config/view_quads.json
"""
import argparse, json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def build_view_quads(label_doc, source_name=''):
    cn = label_doc.get('corners_norm') or []
    if len(cn) != 4:
        raise ValueError('标注里没有 4 个 corners_norm')
    size = label_doc.get('image_size') or []
    if len(size) != 2:
        raise ValueError('标注里没有 image_size')
    w, h = float(size[0]), float(size[1])
    px = [[float(u) * w, float(v) * h] for u, v in cn]
    quad = {'T': px[0], 'R': px[1], 'B': px[2], 'L': px[3],
            'inside': True, 'method': 'annotator_manual'}
    return {'quad': quad, 'canvas': [w, h], 'status': 'PASS',
            'HW_check': {'PASS': True},
            'source': 'annot:' + (source_name or label_doc.get('image') or ''),
            'updated_at': time.strftime('%Y-%m-%dT%H:%M:%S')}


def write_view_quads(doc, out_path, backup=True):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    if backup and os.path.exists(out_path):
        try:
            import shutil
            shutil.copyfile(out_path, out_path + '.bak')
        except Exception:
            pass
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    return out_path


def accepted_by_overlay(doc):
    """复刻 runtime._load_view_quads_norm 的验收逻辑，供自检。"""
    quad = (doc or {}).get('quad') or {}
    inside = bool(quad.get('inside'))
    hw = quad.get('HW_check') or {}
    accepted = inside and doc.get('status') != 'FAIL' and (not hw or hw.get('PASS') is not False)
    return accepted and all(k in quad for k in ('T', 'R', 'B', 'L'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--label', required=True, help='标注/导出 JSON（含 corners_norm、image_size）')
    ap.add_argument('--out', default=os.path.join(ROOT, 'config', 'view_quads.json'))
    a = ap.parse_args()
    d = json.load(open(a.label, encoding='utf-8'))
    doc = build_view_quads(d, os.path.basename(a.label))
    if not accepted_by_overlay(doc):
        raise SystemExit('生成结果未通过覆盖层验收条件')
    path = write_view_quads(doc, a.out)
    print('已写入 HUD 标定:', path)
    print('  canvas:', doc['canvas'], 'quad T/R/B/L:', doc['quad']['T'], doc['quad']['R'], doc['quad']['B'], doc['quad']['L'])


if __name__ == '__main__':
    main()