#!/usr/bin/env python3
"""Tests for join_runs.py (ROBO-308) on drawn atlases: python3 -I src/textures/map-b/test_join_runs.py"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import join_runs as J  # noqa: E402

C = J.CELL
BRACKET = (50, 50, 50)
SMEAR = (200, 200, 200)


def band(cell, top, bottom, x0=0, x1=C, rgb=(120, 80, 60)):
    cell[top:bottom, x0:x1, :3] = rgb
    cell[top:bottom, x0:x1, 3] = 255


def cellof(a, i):
    return a[(i // 4) * C:(i // 4 + 1) * C, (i % 4) * C:(i % 4 + 1) * C]


def atlas():
    """A 4 x 4 atlas like the exported ones: a pipe run over rows 94-174 with a bracket at columns 60-80 and smeared
    (cross-faded) ends; a pipe end whose pipe is thinner and higher (rows 65-135), with its own bracket at 85-95,
    turning down into a flange at column 150; a cable run with a clamp at 100-112 and a cable end that already
    matches; a loose prop in cell 4."""
    a = np.zeros((4 * C, 4 * C, 4), np.float32)
    run, cap = cellof(a, 0), cellof(a, 2)
    band(run, 94, 134, rgb=(120, 80, 60))
    band(run, 134, 174, rgb=(100, 70, 50))
    band(run, 86, 182, 60, 80, rgb=BRACKET)
    band(run, 94, 174, 0, J.WRAP_FADE, rgb=SMEAR)  # the smeared ends export_map_b.py left
    band(run, 94, 174, C - J.WRAP_FADE, C, rgb=SMEAR)
    band(cap, 65, 100, 0, 170, rgb=(140, 90, 70))
    band(cap, 100, 135, 0, 170, rgb=(90, 60, 40))
    band(cap, 58, 142, 85, 95, rgb=BRACKET)  # the cap's own bracket
    band(cap, 65, 227, 150, 170)  # the elbow down to the flange
    band(cellof(a, 1), 110, 150, rgb=(60, 60, 60))
    band(cellof(a, 1), 100, 160, 100, 112, rgb=(90, 90, 90))  # the cable clamp
    band(cellof(a, 3), 110, 150, 0, 120, rgb=(60, 60, 60))
    band(cellof(a, 3), 90, 170, 120, 200, rgb=(80, 80, 80))  # junction box
    band(cellof(a, 4), 40, 200, 40, 200, rgb=(10, 200, 10))
    return a


def span(cell, x):
    rows = np.where(cell[:, x, 3] > 128)[0]
    return (int(rows.min()), int(rows.max()) + 1) if len(rows) else None


class JoinRuns(unittest.TestCase):
    def setUp(self):
        self.before = atlas()
        self.after = self.before.copy()
        self.assertEqual(J.join_runs(self.after), [])

    def test_cap_enters_at_the_run_height_and_thickness(self):
        for run, cap in J.PAIRS:
            r, c = cellof(self.after, run), cellof(self.after, cap)
            self.assertEqual(span(c, 0), span(r, C - 1), f"cell {cap} meets cell {run}")

    def test_every_joint_is_the_middle_of_one_collar(self):
        r, c = cellof(self.after, 0), cellof(self.after, 2)
        mid = (span(r, C // 4)[0] + span(r, C // 4)[1]) // 2
        for x in (0, 9, C - 10, C - 1):
            self.assertEqual(tuple(r[mid, x, :3]), BRACKET, f"run column {x} is collar")
        self.assertTrue(np.array_equal(c[:, :10], r[:, :10]), "the cap starts with the run's own collar half")
        self.assertEqual(span(r, 0), span(r, C - 1), "both collar halves are one bracket")
        self.assertGreater(span(r, 0)[1], span(r, C // 4)[1], "the collar stands out of the pipes")
        self.assertEqual(tuple(r[mid, C // 2, :3]), BRACKET, "a whole collar in the middle of the cell")

    def test_nothing_is_cross_faded(self):
        r, c = cellof(self.after, 0), cellof(self.after, 2)
        self.assertFalse((np.abs(r[..., :3] - SMEAR).sum(axis=-1) < 1).any(), "the run's smeared ends are dropped")
        self.assertTrue(np.array_equal(c[:, 30], c[:, 60]), "past its collar half the cap is its own drawing, unblended")

    def test_cap_keeps_its_own_end(self):
        c = cellof(self.after, 2)
        self.assertIsNotNone(span(c, 160), "the elbow is still drawn")
        self.assertGreater(span(c, 160)[1], span(cellof(self.after, 0), C // 4)[1] + 20, "the elbow still turns down")

    def test_everything_stays_inside_the_gutter(self):
        for i in range(4):
            c = cellof(self.after, i)
            self.assertEqual(c[:J.GUTTER, :, 3].max(), 0)
            self.assertEqual(c[-J.GUTTER:, :, 3].max(), 0)

    def test_other_cells_are_untouched(self):
        for i in range(4, 16):
            self.assertTrue(np.array_equal(cellof(self.after, i), cellof(self.before, i)))

    def test_check_tells_joined_from_not(self):
        for run, cap in J.PAIRS:
            self.assertTrue(J.check_pair(cellof(self.after, run), cellof(self.after, cap)))
        self.assertFalse(J.check_pair(cellof(self.before, 0), cellof(self.before, 2)))

    def test_art_with_nothing_to_measure_is_left_as_drawn(self):
        empty = np.zeros((4 * C, 4 * C, 4), np.float32)
        out = empty.copy()
        self.assertEqual(J.join_runs(out), [2, 3], "both caps are reported as not joined")
        self.assertTrue(np.array_equal(out, empty))

    def test_run_with_a_clear_first_column(self):
        a = atlas()
        cellof(a, 0)[:, 0] = 0  # the export's run starts one pixel in
        self.assertEqual(J.join_runs(a), [])


if __name__ == "__main__":
    unittest.main()
