# -*- coding: utf-8 -*-
import itertools, json, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from clashlab.geo import Calib, order_diamond


class CornerOrderTests(unittest.TestCase):
    def setUp(self):
        self.quad = np.array([[820.0, 30.0], [1180.0, 360.0], [820.0, 690.0], [460.0, 360.0]],
                             dtype=np.float32)
        self.canon = order_diamond(self.quad)

    def test_any_permutation_reorders_same(self):
        for perm in itertools.permutations(range(4)):
            got = order_diamond(self.quad[list(perm)])
            self.assertTrue(np.allclose(got, self.canon, atol=1e-4), perm)

    def test_permuted_quad_same_pixels(self):
        ref = Calib.from_quad(self.quad, n=44)
        want = ref.tile_to_px(10.5, 20.5)
        for perm in itertools.permutations(range(4)):
            cal = Calib.from_quad(self.quad[list(perm)], n=44)
            got = cal.tile_to_px(10.5, 20.5)
            self.assertLess(float(np.abs(np.array(got) - np.array(want)).sum()), 0.05, perm)

    def test_label_roundtrip(self):
        p = os.path.join(ROOT, 'dataset', 'labels', 'b130.json')
        d = json.load(open(p, encoding='utf-8'))
        wn, hn = d['image_size']
        quad = np.array([[u * wn, v * hn] for u, v in d['corners_norm']], dtype=np.float32)
        ref = Calib.from_quad(quad, n=44)
        for perm in ([3, 0, 1, 2], [1, 2, 3, 0], [2, 1, 0, 3]):
            cal = Calib.from_quad(quad[perm], n=44)
            for b in d['buildings'][:5]:
                a = np.array(ref.tile_to_px(b['tile'][0] + .5, b['tile'][1] + .5))
                c = np.array(cal.tile_to_px(b['tile'][0] + .5, b['tile'][1] + .5))
                self.assertLess(float(np.abs(a - c).sum()), 0.1)


if __name__ == '__main__':
    unittest.main()