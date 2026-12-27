"""Geometry regression checks that need no external models or profiles."""

import unittest

import numpy as np

from curve import BED, ENGINE, best
from samples import PAD, PITCH, SIZES, make, pads
from validate import margins


class GaugeTest(unittest.TestCase):
    def test_contact(self):
        for g, gap, overlap in [
            (31, 0.725, 1.525),
            (30.5, 0.475, 1.775),
            (30.2, 0.325, 1.8),
            (29.9, 0.175, 1.8),
            (29.6, 0.025, 1.8),
        ]:
            np.testing.assert_allclose(margins(g), (gap, overlap))
        self.assertLess(margins(29.6)[0] - 0.15, 0)
        self.assertGreater(margins(29.9)[0] - 0.15, 0)

    def test_export_geometry(self):
        for k, g in SIZES.items():
            for paired in (False, True):
                m = make(k, paired)
                self.assertTrue(m.is_volume and m.is_watertight)
                self.assertEqual(m.body_count, 1)
                z = m.vertices[:, 2]
                top = m.vertices[z > 4.39]
                np.testing.assert_allclose(
                    np.unique(top[:, 1]),
                    [-g / 2 - 0.9, -g / 2 + 0.9, g / 2 - 0.9, g / 2 + 0.9],
                    atol=1e-5,
                )
                self.assertTrue((abs(z - 2) < 0.001).any())

    def test_stroke(self):
        for x in (ENGINE, BED):
            for dx in [-8, 8]:
                offsets = x - np.mean([x.min(), x.max()]) + dx
                self.assertAlmostEqual(
                    max(min(abs(v - c) for c in pads(True)) for v in offsets),
                    PAD / 2 - 2.4,
                )
                self.assertEqual(x.max() - x.min(), PITCH + 30)

    def test_curve_sensitivity(self):
        for r, t, expected in [
            (280.8, 0.322, -0.47),
            (280.8, 1.019, 0.227),
            (1000, 0.322, 0.325),
        ]:
            _, reserve = best(ENGINE, r, 30.2, t, 3.289, True)
            self.assertAlmostEqual(reserve, expected, delta=0.005)
