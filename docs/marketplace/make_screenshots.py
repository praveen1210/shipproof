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


def contain(img: Image.Image, w: int, h: int, pad: int = 12) -> Image.Image:
    """Scales to fit inside w x h (minus padding) on white, so no text is cut off."""
    scale = min((w - 2 * pad) / img.width, (h - 2 * pad) / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    canvas = Image.new('RGB', (w, h), 'white')
    canvas.paste(resized, ((w - resized.width) // 2, (h - resized.height) // 2))
    return canvas


def cover(img: Image.Image, w: int, h: int, anchor_top: bool = True) -> Image.Image:
    scale = max(w / img.width, h / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (resized.width - w) // 2
    top = 0 if anchor_top else (resized.height - h) // 2
    return resized.crop((left, top, left + w, top + h))


# Browser chrome (address bar with site URLs and org ids) is trimmed off the top.
CHROME_PX = 62
# Focus areas for the small 580x330 images, in raw-capture pixels (x0, y0, x1, y1):
# whole screens shrunk to 580px wide are unreadable, so each one crops to its key part.
FOCUS = {
    '1': (530, 620, 1260, 905),   # "24 failures -> 6 clusters" + category cards
    '2': (535, 565, 1830, 890),   # readiness, confidence, verdict + reason
    '3': (690, 310, 1560, 700),   # the agent's answer
}

files = sorted(p for p in RAW.glob('[123]-*') if p.suffix.lower() in ('.png', '.jpg', '.jpeg') and 'bckup' not in p.name)
if not files:
    raise SystemExit(f'No captures found in {RAW}/ (expected 1-*.png, 2-*.png, 3-*.png)')
for p in files:
    n = p.name[0]
    raw = Image.open(p).convert('RGB')
    if raw.width < 1200:
        print(f'warning: {p.name} is only {raw.width}px wide; capture a larger window for sharper text')
    img = raw.crop((0, CHROME_PX, raw.width, raw.height))
    cover(img, 1840, 900).save(OUT / f'highlight-{n}-1840x900.png')
    focus = raw.crop(FOCUS[n]) if n in FOCUS else img
    contain(focus, 580, 330).save(OUT / f'highlight-{n}-580x330.png')
    print(f'{p.name}: {img.width}x{img.height} -> highlight-{n}-1840x900.png, highlight-{n}-580x330.png')
