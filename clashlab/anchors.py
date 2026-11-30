# -*- coding: utf-8 -*-
"""网格锚点换算：模型输出中心 -> 标注 tile（占地左上角）。

约定（与训练一致）：
- 标注 tile = 建筑占用区域的左上角格子索引；
- 预标注模型在「格子中心」触发，即 label_tile + 0.5；
- 因此 落盘 tile = floor(center)（格子 t 覆盖 [t, t+1)），不是 center - size/2。
"""
import math


def cell_center_to_tile(cx, cy):
    """把格子中心坐标转成 tile 索引（左上角格子）。"""
    return int(math.floor(cx)), int(math.floor(cy))


def tile_to_cell_center(tx, ty):
    """tile 索引 -> 该格子中心坐标。"""
    return float(tx) + 0.5, float(ty) + 0.5