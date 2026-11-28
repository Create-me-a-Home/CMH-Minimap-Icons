"""Tests for gen_minimap_icons. Usage: python test_gen_minimap_icons.py"""
import json, sys, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import gen_minimap_icons as g  # noqa: E402

BG = (169, 48, 159)


def capture(box, size=(200, 160), inner_bg_pixel=False):
    img = Image.new('RGB', size, BG)
    ImageDraw.Draw(img).rectangle(box, fill=(200, 30, 30))
    if inner_bg_pixel:
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        img.putpixel((cx, cy), BG)
    return img


class KeyOut(unittest.TestCase):
    def test_key_out_keeps_inner_pixels_close_to_bg(self):
        out = g.key_out(capture((60, 40, 120, 100), inner_bg_pixel=True), BG, 40)
        self.assertEqual(out.mode, 'RGBA')
        self.assertEqual(out.getpixel((90, 70))[3], 255)  # hole inside the creature stays opaque
        self.assertEqual(out.getpixel((5, 5))[3], 0)
        self.assertEqual(out.getpixel((60, 40))[3], 255)

    def test_key_out_drops_thin_streaks(self):
        img = capture((60, 40, 120, 100))
        ImageDraw.Draw(img).line((130, 10, 190, 30), fill=(255, 255, 255), width=1)
        out = g.key_out(img, BG, 40)
        self.assertEqual(out.getchannel('A').getbbox(), (60, 40, 121, 101))

class ToIcon(unittest.TestCase):
    def test_to_icon_rejects_edge_touching(self):
        self.assertIsNone(g.to_icon(g.key_out(capture((0, 40, 80, 100)), BG, 40)))

    def test_to_icon_rejects_tiny(self):
        self.assertIsNone(g.to_icon(g.key_out(capture((100, 80, 103, 83)), BG, 40)))

    def test_to_icon_is_64_square_centered(self):
        icon = g.to_icon(g.key_out(capture((40, 30, 160, 90)), BG, 40))
        self.assertEqual(icon.size, (64, 64))
        x0, y0, x1, y1 = icon.getchannel('A').getbbox()
        self.assertGreaterEqual(min(x0, y0, 64 - x1, 64 - y1), 4)
        self.assertLessEqual(abs(x0 - (64 - x1)), 1)
        self.assertLessEqual(abs(y0 - (64 - y1)), 1)
        self.assertTrue(set(icon.getchannel('A').getdata()) <= {0, 255})
        self.assertEqual(max(x1 - x0, y1 - y0), 26)  # Xaero draws the whole 64 px sprite: the creature fills ~40 %, like other icon packs


class Version(unittest.TestCase):
    def test_version_comes_from_version_txt(self):
        self.assertEqual(g.VERSION, (Path(g.__file__).parent / 'version.txt').read_text(encoding='utf-8').strip())


class WritePack(unittest.TestCase):
    def test_write_pack_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'CMH Minimap Icons'
            icon = Image.new('RGBA', (64, 64), (255, 0, 0, 255))
            g.write_pack(out, {'hybrid_aquatic:anglerfish': icon})
            meta = json.loads((out / 'pack.mcmeta').read_text(encoding='utf-8'))
            self.assertEqual(meta, {'pack': {'pack_format': 15, 'description': 'CMH Minimap Icons - minimap icons made for Create Me a Home'}})
            d = json.loads((out / 'assets/xaerominimap/entity/icon/definition/hybrid_aquatic/anglerfish.json').read_text(encoding='utf-8'))
            self.assertEqual(d, {'variants': {'default': 'outlined_sprite:cmh/hybrid_aquatic/anglerfish.png'}})
            with Image.open(out / 'assets/xaerominimap/entity/icon/sprite/cmh/hybrid_aquatic/anglerfish.png') as sprite:
                self.assertEqual((sprite.size, sprite.mode), ((64, 64), 'RGBA'))

    def test_write_pack_with_no_icons(self):
        with tempfile.TemporaryDirectory() as tmp:
            g.write_pack(Path(tmp) / 'p', {})
            self.assertTrue((Path(tmp) / 'p' / 'pack.mcmeta').exists())

    def test_write_pack_removes_stale_icons(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'p'
            icon = Image.new('RGBA', (64, 64), (255, 0, 0, 255))
            g.write_pack(out, {'a:old': icon})
            g.write_pack(out, {'a:new': icon})
            self.assertFalse((out / 'assets/xaerominimap/entity/icon/definition/a/old.json').exists())


if __name__ == '__main__':
    unittest.main()
