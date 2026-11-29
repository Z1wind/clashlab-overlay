# -*- coding: utf-8 -*-
import json, os, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools.calib_to_overlay import accepted_by_overlay, build_view_quads, write_view_quads


class CalibToOverlayTests(unittest.TestCase):
    def _label(self):
        return {'image': 'img/b23.jpg', 'image_size': [1600, 736],
                'corners_norm': [[0.106, 0.51], [0.491, -0.104],
                                 [0.875, 0.508], [0.489, 1.133]]}

    def test_build_and_accept(self):
        doc = build_view_quads(self._label(), 'b03.json')
        self.assertTrue(accepted_by_overlay(doc))
        self.assertEqual(doc['canvas'], [1600.0, 736.0])
        self.assertAlmostEqual(doc['quad']['T'][0], 0.106 * 1600, places=3)

    def test_reject_fail_status(self):
        doc = build_view_quads(self._label())
        doc['status'] = 'FAIL'
        self.assertFalse(accepted_by_overlay(doc))

    def test_missing_corners(self):
        with self.assertRaises(ValueError):
            build_view_quads({'image_size': [100, 100], 'corners_norm': []})

    def test_write_file(self):
        doc = build_view_quads(self._label())
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, 'view_quads.json')
            write_view_quads(doc, p, backup=False)
            self.assertTrue(os.path.exists(p))
            self.assertEqual(json.load(open(p, encoding='utf-8'))['status'], 'PASS')


if __name__ == '__main__':
    unittest.main()