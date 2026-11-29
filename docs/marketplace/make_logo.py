"""Renders static/icon.svg (shield + checkmark) as Marketplace logos with Pillow."""
from PIL import Image, ImageDraw

BLUE = (24, 104, 219, 255)  # #1868DB, same as static/icon.svg


def cubic(p0, p1, p2, p3, n=48):
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        yield (mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
               mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1])


def render(size: int, out: str, background=(255, 255, 255, 255)):
    ss = 8
    big = size * ss
    scale = big / 24 * 0.86          # the 24x24 icon fills 86 % of the canvas
    off = (big - 24 * scale) / 2
    P = lambda x, y: (off + x * scale, off + y * scale)

    img = Image.new('RGBA', (big, big), background)
    d = ImageDraw.Draw(img)
    # shield: M12 2 L4 5 V11 C4 16 7.4 20.4 12 22 C16.6 20.4 20 16 20 11 V5 Z
    pts = [P(12, 2), P(4, 5), P(4, 11)]
    pts += [P(*q) for q in cubic((4, 11), (4, 16), (7.4, 20.4), (12, 22))]
    pts += [P(*q) for q in cubic((12, 22), (16.6, 20.4), (20, 16), (20, 11))]
    pts += [P(20, 5)]
    d.polygon(pts, fill=BLUE)
    # checkmark: M8.2 12.2 l2.6 2.6 l5 -5.3, stroke 2, round caps/joins
    w = 2 * scale
    line = [P(8.2, 12.2), P(10.8, 14.8), P(15.8, 9.5)]
    d.line(line, fill='white', width=round(w), joint='curve')
    for x, y in (line[0], line[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill='white')
    img.resize((size, size), Image.LANCZOS).save(out)
    print('wrote', out, size)


if __name__ == '__main__':
    render(144, 'docs/marketplace/logo-144.png')
    render(512, 'docs/marketplace/logo-512.png')
