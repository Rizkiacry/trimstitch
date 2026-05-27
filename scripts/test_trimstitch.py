import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from trimstitch import calc_strip_geometry, build_command

class TestCalcStripGeometry(unittest.TestCase):
    def test_four_strips_with_remainder(self):
        result = calc_strip_geometry(1080, 5747, 4)
        self.assertEqual(result["width"], 1080)
        self.assertEqual(result["strip_height"], 1436)
        self.assertEqual(result["trimmed_height"], 5744)

    def test_even_division(self):
        result = calc_strip_geometry(100, 100, 5)
        self.assertEqual(result["strip_height"], 20)
        self.assertEqual(result["trimmed_height"], 100)

    def test_single_strip(self):
        result = calc_strip_geometry(500, 1000, 1)
        self.assertEqual(result["strip_height"], 1000)
        self.assertEqual(result["trimmed_height"], 1000)

    def test_two_strips(self):
        result = calc_strip_geometry(800, 600, 2)
        self.assertEqual(result["strip_height"], 300)
        self.assertEqual(result["trimmed_height"], 600)

class TestBuildCommand(unittest.TestCase):
    def test_builds_expected_command(self):
        cmd = build_command("in.png", "out.png", 1080, 1436, 5744)
        expected = [
            "magick", "in.png",
            "-crop", "1080x5744+0+0",
            "+repage",
            "-crop", "1080x1436",
            "+repage",
            "+append",
            "out.png"
        ]
        self.assertEqual(cmd, expected)

    def test_remainder_calculation_integration(self):
        geo = calc_strip_geometry(1080, 5747, 4)
        self.assertEqual(geo["trimmed_height"], geo["strip_height"] * 4)

    def test_n_larger_than_height_returns_zero(self):
        result = calc_strip_geometry(100, 10, 20)
        self.assertEqual(result["strip_height"], 0)
        self.assertEqual(result["trimmed_height"], 0)
