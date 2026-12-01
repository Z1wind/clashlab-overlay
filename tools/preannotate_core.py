# -*- coding: utf-8 -*-
"""兼容层：旧脚本仍可按 tools.preannotate_core 导入；实现已迁到 annotator/。"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from annotator.preannotate_core import *  # noqa: F401,F403
