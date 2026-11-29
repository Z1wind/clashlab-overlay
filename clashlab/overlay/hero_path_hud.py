# -*- coding: utf-8 -*-
"""HUD 图层：英雄走位 + 穿云箭区域候选，直接画在游戏画面上。

数据来源：config/hero_plan_overlay.json（tools/plan_cli.py --emit-overlay 生成）。
坐标只走 calib.tile_to_px，与其它 HUD 标记同一口径。
"""
from __future__ import annotations

import json
import math
import os

from . import draw as _d

_CACHE = {"key": None, "plan": None}

GREEN = (80, 220, 90)
PATH = (255, 220, 80)
TARGET = (255, 120, 120)
ABILITY = (120, 200, 255)


def overlay_plan_path(root):
    return os.path.join(root, "config", "hero_plan_overlay.json")


def load_overlay_plan(root):
    """读 config/hero_plan_overlay.json（按 mtime 缓存）；不存在返回 None。"""
    path = overlay_plan_path(root)
    try:
        mtime = os.stat(path).st_mtime
    except OSError:
        return None
    key = (path, mtime)
    if _CACHE.get("key") == key:
        return _CACHE.get("plan")
    try:
        with open(path, "r", encoding="utf-8") as f:
            plan = json.load(f)
    except Exception:
        return None
    _CACHE["key"] = key
    _CACHE["plan"] = plan
    return plan


def _px(calib, tile, sx, sy):
    x, y = calib.tile_to_px(float(tile[0]), float(tile[1]))
    return x * sx, y * sy


def draw_hero_plan(dl, calib, plan, win_w=1280.0, win_h=720.0, labels=True):
    """在 imgui drawlist 上画区域候选线 + 走位路径；返回画出的元素数。"""
    if calib is None or not isinstance(plan, dict):
        return 0
    sx, sy = win_w / 1280.0, win_h / 720.0
    n = 0
    try:
        for i, reg in enumerate(plan.get("regions") or []):
            frm = reg.get("from") or []
            to = reg.get("to") or []
            if len(frm) < 2 or len(to) < 2:
                continue
            ax, ay = _px(calib, frm, sx, sy)
            bx, by = _px(calib, to, sx, sy)
            thick = 3.0 if i == 0 else 1.4
            dl.add_line(_d.imgui_pt(ax, ay), _d.imgui_pt(bx, by), _d._col((*GREEN, 0.85)), thick)
            if labels:
                dl.add_text(_d.imgui_pt(ax + 6.0, ay - 6.0), _d._col((*GREEN, 1.0)),
                            "%s %.1f" % (reg.get("id") or "R", float(reg.get("score") or 0.0)))
            n += 1
    except Exception:
        pass
    pts = []
    try:
        for wp in plan.get("waypoints") or []:
            t = wp.get("tile") if isinstance(wp, dict) else wp
            if not (isinstance(t, (list, tuple)) and len(t) == 2):
                continue
            pts.append(_px(calib, t, sx, sy))
    except Exception:
        pts = []
    for a, b in zip(pts, pts[1:]):
        dl.add_line(_d.imgui_pt(a[0], a[1]), _d.imgui_pt(b[0], b[1]), _d._col((*PATH, 0.95)), 2.6)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        s = 10.0
        dl.add_triangle_filled(
            _d.imgui_pt(b[0], b[1]),
            _d.imgui_pt(b[0] - s * math.cos(ang - 0.45), b[1] - s * math.sin(ang - 0.45)),
            _d.imgui_pt(b[0] - s * math.cos(ang + 0.45), b[1] - s * math.sin(ang + 0.45)),
            _d._col((*PATH, 0.95)))
        n += 1
    for i, p in enumerate(pts):
        dl.add_circle(_d.imgui_pt(p[0], p[1]), 6.0, _d._col((*PATH, 0.95)), 0, 2.0)
        if labels:
            dl.add_text(_d.imgui_pt(p[0] + 8.0, p[1] - 7.0), _d._col((*PATH, 1.0)), str(i))
        n += 1
    for tgt in plan.get("targets") or []:
        t = tgt.get("tile") if isinstance(tgt, dict) else None
        if not (isinstance(t, (list, tuple)) and len(t) == 2):
            continue
        try:
            x, y = _px(calib, t, sx, sy)
        except Exception:
            continue
        col = ABILITY if tgt.get("freeze") else TARGET
        dl.add_circle_filled(_d.imgui_pt(x, y), 11.0, _d._col((*col, 0.28)))
        dl.add_circle(_d.imgui_pt(x, y), 11.0, _d._col((*col, 0.95)), 0, 2.0)
        n += 1
    return n
