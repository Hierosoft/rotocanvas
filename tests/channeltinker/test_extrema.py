import unittest

from PIL import Image

from channeltinker.extrema import select_darkest_lightest


class TestExtrema(unittest.TestCase):
    def test_colors_come_from_actual_pixels(self):
        image = Image.new("RGB", (2, 2))
        image.putdata([(70, 70, 70), (10, 0, 0),
                       (20, 220, 220), (0, 10, 0)])
        original = image.tobytes()
        dark, light = select_darkest_lightest(image)
        self.assertEqual(dark, ((1, 0), (10, 0, 0)))
        self.assertEqual(light, ((0, 1), (20, 220, 220)))
        self.assertEqual(image.tobytes(), original)

    def test_alpha_is_not_a_color_channel(self):
        image = Image.new("RGBA", (4, 1))
        image.putdata([(0, 0, 0, 0), (11, 11, 11, 255),
                       (12, 12, 12, 1), (255, 255, 255, 0)])
        dark, light = select_darkest_lightest(image)
        self.assertEqual(dark, ((1, 0), (11, 11, 11, 255)))
        self.assertEqual(light, ((2, 0), (12, 12, 12, 1)))

    def test_grayscale_and_ties(self):
        image = Image.new("L", (2, 1), 42)
        pixel = ((0, 0), 42)
        self.assertEqual(select_darkest_lightest(image), (pixel, pixel))

    def test_grayscale_with_alpha(self):
        image = Image.new("LA", (3, 1))
        image.putdata([(0, 0), (30, 255), (31, 1)])
        dark, light = select_darkest_lightest(image)
        self.assertEqual(dark, ((1, 0), (30, 255)))
        self.assertEqual(light, ((2, 0), (31, 1)))

    def test_float_interface_without_band_names(self):
        class FloatImage:
            size = (3, 1)

            def getbands(self):
                return None

            def getpixel(self, pos):
                return [(0.0, 0.0, 0.0, 0.0),
                        (0.501, 0.5, 0.5, 0.1),
                        (0.5, 0.5, 0.5, 1.0)][pos[0]]

        dark, light = select_darkest_lightest(FloatImage())
        self.assertEqual(dark, ((2, 0), (0.5, 0.5, 0.5, 1.0)))
        self.assertEqual(light, ((1, 0), (0.501, 0.5, 0.5, 0.1)))

    def test_no_visible_pixels(self):
        for image in (Image.new("LA", (2, 1)), Image.new("RGB", (0, 1))):
            self.assertEqual(select_darkest_lightest(image), (None, None))

    def test_palette_indices_are_not_brightness(self):
        with self.assertRaises(ValueError):
            select_darkest_lightest(Image.new("P", (1, 1)))
