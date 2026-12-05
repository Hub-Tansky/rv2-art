#!/usr/bin/env python3
"""Tests for join_runs.py (ROBO-308) on drawn atlases: python3 -I src/textures/map-b/test_join_runs.py"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import join_runs as J  # noqa: E402

C = J.CELL


def band(cell, top, bottom, x0=0, x1=C, rgb=(120, 80, 60)):
    cell[top:bottom, x0:x1, :3] = rgb
    cell[top:bottom, x0:x1, 3] = 255


def atlas():
    """A 4 x 4 atlas like the real ones: a pipe run over rows 94-174, a pipe end whose pipe is thinner and higher
    (rows 65-135) and turns down into a flange at column 150, each with a bracket, a cable run and a cable end that already match, and
    a loose prop in cell 4."""
    a = np.zeros((4 * C, 4 * C, 4), np.float32)
    cell = lambda i: a[(i // 4) * C:(i // 4 + 1) * C, (i % 4) * C:(i % 4 + 1) * C]
    band(cell(0), 94, 134, rgb=(120, 80, 60))
    band(cell(0), 134, 174, rgb=(100, 70, 50))
    band(cell(2), 65, 100, 0, 170, rgb=(140, 90, 70))
    band(cell(2), 100, 135, 0, 170, rgb=(90, 60, 40))
    band(cell(2), 65, 227, 150, 170)  # the elbow down to the flange
    band(cell(0), 86, 182, 60, 70, rgb=(50, 50, 50))  # the run's bracket
    band(cell(2), 58, 142, 85, 95, rgb=(50, 50, 50))  # the cap's bracket
    band(cell(1), 110, 150, rgb=(60, 60, 60))
    band(cell(3), 110, 150, 0, 120, rgb=(60, 60, 60))
    band(cell(3), 90, 170, 120, 200, rgb=(80, 80, 80))  # junction box
    band(cell(4), 40, 200, 40, 200, rgb=(10, 200, 10))
    return a


def cellof(a, i):
    return a[(i // 4) * C:(i // 4 + 1) * C, (i % 4) * C:(i % 4 + 1) * C]


def span(cell, x):
    rows = np.where(cell[:, x, 3] > 128)[0]
    return (int(rows.min()), int(rows.max()) + 1) if len(rows) else None


class JoinRuns(unittest.TestCase):
    def setUp(self):
        self.before = atlas()
        self.after = self.before.copy()
        self.assertEqual(J.join_runs(self.after), [])

    def test_cap_enters_at_the_run_height_and_thickness(self):
        for run, cap in ((0, 2), (1, 3)):
            r, c = cellof(self.after, run), cellof(self.after, cap)
            self.assertEqual(span(c, 0), span(r, C - 1), f"cell {cap} meets cell {run}")

    def test_cap_continues_the_run_pixel_for_pixel_at_the_joint(self):
        # the end cap follows the run's last column; the run tiles, so its first column is what comes next
        for run, cap in ((0, 2), (1, 3)):
            r, c = cellof(self.after, run), cellof(self.after, cap)
            self.assertLessEqual(np.abs(c[:, 0] - r[:, 0]).max(), 1.0)

    def test_cap_keeps_its_own_end(self):
        c = cellof(self.after, 2)
        self.assertIsNotNone(span(c, 160), "the elbow is still drawn")
        lo, hi = span(c, 160)
        r = span(cellof(self.after, 0), 0)
        self.assertGreater(hi, r[1] + 20, "the elbow still turns down past the pipe")

    def test_cap_gets_no_second_bracket(self):
        c, r = cellof(self.after, 2), cellof(self.after, 0)
        edge = span(r, 0)
        for x in range(0, 80):
            self.assertEqual(span(c, x), edge, f"column {x} of the cap is plain pipe")
        self.assertNotEqual(span(c, 90), edge, "the cap keeps its own bracket")

    def test_run_still_tiles(self):
        for run in (0, 1):
            r = cellof(self.after, run)
            self.assertLessEqual(np.abs(r[:, 0] - r[:, -1]).max(), 1.0)

    def test_everything_stays_inside_the_gutter(self):
        for i in range(4):
            c = cellof(self.after, i)
            self.assertEqual(c[:J.GUTTER, :, 3].max(), 0)
            self.assertEqual(c[-J.GUTTER:, :, 3].max(), 0)

    def test_other_cells_are_untouched(self):
        for i in range(4, 16):
            self.assertTrue(np.array_equal(cellof(self.after, i), cellof(self.before, i)))

    def test_second_pass_changes_nothing(self):
        again = self.after.copy()
        J.join_runs(again)
        self.assertLessEqual(np.abs(again - self.after).max(), 1.0)

    def test_art_with_nothing_to_measure_is_left_as_drawn(self):
        empty = np.zeros((4 * C, 4 * C, 4), np.float32)
        out = empty.copy()
        self.assertEqual(J.join_runs(out), [2, 3], "both caps are reported as not joined")
        self.assertTrue(np.array_equal(out, empty))

    def test_run_with_a_clear_first_column(self):
        a = atlas()
        cellof(a, 0)[:, 0] = 0  # the export's run starts one pixel in
        self.assertEqual(J.join_runs(a), [])
        self.assertEqual(span(cellof(a, 2), 1), span(cellof(a, 0), 1))


if __name__ == "__main__":
    unittest.main()
