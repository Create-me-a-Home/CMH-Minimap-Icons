"""Builds pack/ from in-game captures (tools/capture.py).

Each capture shows one creature alone in front of a plain wall. The wall colour is keyed out, the silhouette is
cropped, centred and reduced to a 64x64 Xaero's Minimap "outlined_sprite" (Xaero draws the black outline).
Usage: python gen_minimap_icons.py [<captures_dir> <targets.json>]   (default: build/captures)
       python gen_minimap_icons.py --zip   -> build/cmh-minimap-icons-<VERSION>.zip from pack/
"""
import json, shutil, statistics, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ADDON = Path(__file__).resolve().parent
OUT = ADDON / 'pack'
SHEET = ADDON / 'build' / 'minimap-icons-sheet.png'
CAPTURES = ADDON / 'build' / 'captures'
VERSION = (ADDON / 'version.txt').read_text(encoding='utf-8').strip()
DESCRIPTION = 'CMH Minimap Icons - minimap icons made for Create Me a Home'


def border_colour(img):
    w, h = img.size
    px = img.load()
    edge = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    return tuple(int(statistics.median(c[i] for c in edge)) for i in range(3))


def key_out(img, bg, tol):
    """RGBA copy where only the background connected to the border is transparent: pixels inside the
    silhouette that happen to match the wall colour stay opaque."""
    rgb = img.convert('RGB')
    w, h = rgb.size
    near = Image.new('L', (w + 2, h + 2), 0)  # 0 = wall-like, 255 = creature; 1 px wall frame for the flood fill
    near.putdata([0] * (w + 2) * (h + 2))
    mask = Image.new('L', (w, h))
    mask.putdata([255 if (r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2 > tol * tol else 0 for r, g, b in rgb.get_flattened_data()])
    near.paste(mask, (1, 1))
    ImageDraw.floodfill(near, (0, 0), 128)
    alpha = near.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)
    alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))  # opening: drops particle streaks up to 4 px wide
    out = rgb.convert('RGBA')
    out.putalpha(alpha)
    return out


def to_icon(img, size=64, content=26, min_side=24):
    """64x64 icon with the creature centred on its middle 26 px, or None when the silhouette touches the capture edge (cut off) or is too small."""
    box = img.getchannel('A').getbbox()
    if not box:
        return None
    x0, y0, x1, y1 = box
    w, h = img.size
    if x0 == 0 or y0 == 0 or x1 == w or y1 == h or max(x1 - x0, y1 - y0) < min_side:
        return None
    crop = img.crop(box)
    inner = content  # Xaero scales the whole sprite to the icon size: other packs draw the creature on ~40 % of it
    scale = inner / max(crop.size)
    crop = crop.resize((max(1, round(crop.width * scale)), max(1, round(crop.height * scale))), Image.LANCZOS)
    crop.putalpha(crop.getchannel('A').point(lambda v: 255 if v >= 128 else 0))
    icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    icon.paste(crop, ((size - crop.width) // 2, (size - crop.height) // 2))
    return icon


def write_pack(out_dir, icons):
    """Writes the whole pack again: icons is {"namespace:id": 64x64 RGBA image}."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    root = out_dir / 'assets' / 'xaerominimap' / 'entity' / 'icon'
    for key, icon in sorted(icons.items()):
        ns, eid = key.split(':', 1)
        definition = root / 'definition' / ns / f'{eid}.json'
        sprite = root / 'sprite' / 'cmh' / ns / f'{eid}.png'
        definition.parent.mkdir(parents=True, exist_ok=True)
        sprite.parent.mkdir(parents=True, exist_ok=True)
        definition.write_text(json.dumps({'variants': {'default': f'outlined_sprite:cmh/{ns}/{eid}.png'}}, indent=1) + '\n', encoding='utf-8')
        icon.save(sprite)
    (out_dir / 'pack.mcmeta').write_text(json.dumps({'pack': {'pack_format': 15, 'description': DESCRIPTION}}, indent=1) + '\n', encoding='utf-8')


def contact_sheet(icons, path, cols=12):
    cell = 96
    rows = (len(icons) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell, max(1, rows) * cell), (60, 60, 60))
    draw = ImageDraw.Draw(sheet)
    for i, (key, icon) in enumerate(sorted(icons.items())):
        x, y = i % cols * cell, i // cols * cell
        sheet.paste(icon, (x + 16, y + 4), icon)
        draw.text((x + 2, y + 72), key.split(':', 1)[1][:15], fill=(230, 230, 230))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def build_zip():
    zip_path = shutil.make_archive(str(ADDON / 'build' / f'cmh-minimap-icons-{VERSION}'), 'zip', OUT)
    print('->', zip_path)


def main(captures=CAPTURES, targets_file=CAPTURES / 'targets.json'):
    targets = json.loads(Path(targets_file).read_text(encoding='utf-8'))
    icons, rejected = {}, []
    for t in targets:
        shot = Path(captures) / (t['id'].replace(':', '__') + '.png')
        if not shot.exists():
            continue
        img = Image.open(shot).convert('RGB')
        icon = to_icon(key_out(img, border_colour(img), 40))
        if icon is None:
            rejected.append(t['id'])
        else:
            icons[t['id']] = icon
    write_pack(OUT, icons)
    contact_sheet(icons, SHEET)
    print(len(icons), 'icons ->', OUT)
    print('rejected (cut off, empty or too small):', rejected)


if __name__ == '__main__':
    build_zip() if sys.argv[1:] == ['--zip'] else main(*sys.argv[1:3])
