#!/usr/bin/env python3
"""Contact sheets for checking crops for cut birds (needs Pillow).

Usage: crop_cut_sheets.py crops.json fulldir outdir [--per 20]
  crops.json: {"<id>": {"file": "RN0_1234", "crop": [left, top, right, bottom]}, ...}
              (normalized Lightroom CropLeft/Top/Right/Bottom, from a catalog copy)
  fulldir:    uncropped frames named <id>.jpg (e.g. the JPEG embedded in each raw)
Each tile shows the crop as a red rectangle with ~18 % of context around it, darkened,
so a bird that crosses the crop line is easy to see. Labels: "<id>  <file>".
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

def tile(im, crop, th=300, maxw=420):
    w, h = im.size; L, T, R, B = crop
    mx, my = (R - L) * 0.18, (B - T) * 0.18
    l, t, r, b = max(0, L - mx), max(0, T - my), min(1, R + mx), min(1, B + my)
    x = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    x = x.resize((max(1, int(x.width * th / x.height)), th))
    if x.width > maxw: x = x.resize((maxw, int(x.height * maxw / x.width)))
    sx, sy = x.width / ((r - l) * w), x.height / ((b - t) * h)
    box = [(L - l) * w * sx, (T - t) * h * sy, (R - l) * w * sx - 1, (B - t) * h * sy - 1]
    mask = Image.new('L', x.size, 110); ImageDraw.Draw(mask).rectangle(box, fill=0)
    x = Image.composite(Image.new('RGB', x.size), x.convert('RGB'), mask)
    ImageDraw.Draw(x).rectangle(box, outline=(255, 0, 0), width=2)
    return x

def main():
    crops, full, out = sys.argv[1:4]
    per = int(sys.argv[sys.argv.index('--per') + 1]) if '--per' in sys.argv else 20
    c = json.load(open(crops)); os.makedirs(out, exist_ok=True)
    try: font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
    except OSError: font = ImageFont.load_default()
    ids = sorted(c, key=lambda i: c[i].get('file', i)); cols, TH = 4, 300
    for k in range(0, len(ids), per):
        part = ids[k:k + per]; rows = (len(part) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 424, rows * (TH + 22)), 'white'); d = ImageDraw.Draw(sheet)
        for n, i in enumerate(part):
            X, Y = (n % cols) * 424, (n // cols) * (TH + 22)
            sheet.paste(tile(Image.open(os.path.join(full, f'{i}.jpg')), c[i]['crop'], TH), (X, Y))
            d.text((X + 2, Y + TH + 3), f"{i}  {c[i].get('file', '')}", fill='black', font=font)
        sheet.save(os.path.join(out, f'sheet{k // per:02d}.jpg'), quality=82)
    print(len(ids), 'photos,', (len(ids) + per - 1) // per, 'sheets')

if __name__ == '__main__':
    main()
