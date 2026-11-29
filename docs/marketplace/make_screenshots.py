"""Turns raw screen captures into Marketplace highlight images.

Put full-window captures in docs/marketplace/raw/ named 1-*.png, 2-*.png, 3-*.png, then run:
    python docs/marketplace/make_screenshots.py
Writes highlight-N-1840x900.png (main screenshot) and highlight-N-580x330.png (cropped image):
each capture is scaled to cover the target and centre-cropped, so nothing is stretched.
"""
from pathlib import Path
from PIL import Image

RAW = Path('docs/marketplace/raw')
OUT = Path('docs/marketplace')


def cover(img: Image.Image, w: int, h: int, anchor_top: bool = True) -> Image.Image:
    scale = max(w / img.width, h / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (resized.width - w) // 2
    top = 0 if anchor_top else (resized.height - h) // 2
    return resized.crop((left, top, left + w, top + h))


files = sorted(p for p in RAW.glob('[123]-*') if p.suffix.lower() in ('.png', '.jpg', '.jpeg'))
if not files:
    raise SystemExit(f'No captures found in {RAW}/ (expected 1-*.png, 2-*.png, 3-*.png)')
for p in files:
    n = p.name[0]
    img = Image.open(p).convert('RGB')
    if img.width < 1200:
        print(f'warning: {p.name} is only {img.width}px wide; capture a larger window for sharper text')
    cover(img, 1840, 900).save(OUT / f'highlight-{n}-1840x900.png')
    cover(img, 580, 330).save(OUT / f'highlight-{n}-580x330.png')
    print(f'{p.name}: {img.width}x{img.height} -> highlight-{n}-1840x900.png, highlight-{n}-580x330.png')
