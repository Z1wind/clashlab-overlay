# -*- coding: utf-8 -*-
import os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from clashlab.anchors import cell_center_to_tile, tile_to_cell_center


class AnchorTests(unittest.TestCase):
    def test_roundtrip(self):
        for tx in (0, 5, 20, 43):
            for ty in (1, 7, 33):
                cx, cy = tile_to_cell_center(tx, ty)
                self.assertEqual(cell_center_to_tile(cx, cy), (tx, ty))

    def test_edges(self):
        self.assertEqual(cell_center_to_tile(5.2, 6.7), (5, 6))
        self.assertEqual(cell_center_to_tile(4.5, 6.5), (4, 6))
        self.assertEqual(cell_center_to_tile(0.49, 0.49), (0, 0))


if __name__ == '__main__':
    unittest.main()