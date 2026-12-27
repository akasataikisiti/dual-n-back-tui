import runpy
import unittest
from pathlib import Path

ui = runpy.run_path(str(Path(__file__).with_name("dnb")))


class TileTests(unittest.TestCase):
    def test_quadrant_masks(self):
        blocks = ui["QUADRANTS"]
        self.assertEqual(len(set(blocks)), 16)
        for large, width, height in [(False, 7, 6), (True, 11, 10)]:
            images = [ui["glyph"](shape, large) for shape in range(4)]
            self.assertEqual(len(set(images)), 4)
            for image in images:
                self.assertEqual(len(image) * 2, height)
                for line in image:
                    self.assertEqual(ui["width"](line), width)
                    for offset in (0, 2):
                        pixels = [
                            (blocks.index(ch) >> bit) & 1
                            for ch in line
                            for bit in (offset, offset + 1)
                        ]
                        self.assertEqual(pixels, pixels[::-1])
                        self.assertIn(1, pixels)
