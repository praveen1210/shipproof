"""Draws docs/architecture.png (1920x1080) for the README and Devpost. Run: python docs/make_architecture.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
OUT = Path(__file__).with_name("architecture.png")
FONTS = Path("C:/Windows/Fonts")

INK = (23, 43, 77)
MUTED = (80, 95, 121)
LINE = (94, 108, 132)
BLUE = (0, 82, 204)
BLUE_BG = (233, 242, 255)
GREEN = (31, 132, 90)
GREEN_BG = (227, 252, 239)
PURPLE = (101, 84, 192)
PURPLE_BG = (243, 240, 255)
ORANGE = (194, 89, 0)
ORANGE_BG = (255, 244, 229)
GREY_BG = (244, 245, 247)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


TITLE = font("segoeuib.ttf", 44)
SUB = font("segoeui.ttf", 24)
H1 = font("segoeuib.ttf", 26)
BODY = font("segoeui.ttf", 20)
SMALL = font("segoeui.ttf", 18)
TAG = font("segoeuib.ttf", 18)

img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)


def box(x, y, w, h, title, lines=(), fg=BLUE, bg=BLUE_BG, radius=14):
    d.rounded_rectangle((x, y, x + w, y + h), radius, fill=bg, outline=fg, width=3)
    d.text((x + 20, y + 14), title, font=H1, fill=INK)
    ty = y + 52
    for line in lines:
        d.text((x + 20, ty), line, font=BODY, fill=MUTED)
        ty += 27


def arrow(x1, y1, x2, y2, label=None, color=LINE, lx=None, ly=None):
    d.line((x1, y1, x2, y2), fill=color, width=4)
    import math

    a = math.atan2(y2 - y1, x2 - x1)
    s = 16
    p1 = (x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45))
    p2 = (x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45))
    d.polygon([(x2, y2), p1, p2], fill=color)
    if label:
        d.text((lx if lx is not None else (x1 + x2) / 2 + 10, ly if ly is not None else (y1 + y2) / 2 - 26), label, font=SMALL, fill=MUTED)


# Header
d.text((60, 40), "ShipProof architecture", font=TITLE, fill=INK)
d.text((60, 100), "Deterministic core, AI on top. Runs on Atlassian: no external backend, no egress.", font=SUB, fill=MUTED)

# Outside Atlassian: CI
box(60, 230, 330, 220, "Your CI", ["Jenkins · Azure DevOps", "GitHub Actions", "", "shipproof-upload.mjs"], fg=LINE, bg=GREY_BG)
d.text((60, 460), "Cucumber JSON · JUnit XML", font=SMALL, fill=MUTED)
d.text((60, 484), "Playwright JSON", font=SMALL, fill=MUTED)

# Forge boundary
FX, FY, FW, FH = 450, 170, 1410, 860
d.rounded_rectangle((FX, FY, FX + FW, FY + FH), 24, outline=BLUE, width=3, fill=(250, 252, 255))
d.text((FX + 28, FY + 16), "Atlassian Forge  (Runs on Atlassian)", font=TAG, fill=BLUE)

# Ingest row
box(500, 230, 360, 220, "Ingest web trigger", ["static · 7 fixed responses", "hashed token · zod · 200 KB", "stores raw part, enqueues", "answers in < 3 s"])
box(930, 230, 330, 220, "Async queue", ["@forge/events", "one consumer per project", "order not guaranteed:", "flaky logic is order-free"], fg=PURPLE, bg=PURPLE_BG)
box(1330, 230, 480, 220, "Triage consumer", ["normalise → signature → classify", "33 rules: product defect · maintenance", "environment · flaky · unclassified", "cluster · dedupe by sp-sig label"], fg=PURPLE, bg=PURPLE_BG)

arrow(390, 330, 500, 330, "POST", lx=396, ly=296)
arrow(860, 340, 930, 340)
arrow(1260, 340, 1330, 340)

# Storage
box(1330, 510, 480, 150, "Forge storage", ["KVS: settings, per-issue history", "Custom Entities: runs, clusters (30-day purge)"], fg=GREEN, bg=GREEN_BG)
arrow(1570, 450, 1570, 510)

# Service layer
box(500, 510, 760, 150, "Shared service layer  (src/services/app.ts)", ["readiness score (product risk) × evidence confidence", "one code path for UI, Rovo agent and MCP · permission checks as the user"], fg=ORANGE, bg=ORANGE_BG)
arrow(1330, 585, 1260, 585, "read", lx=1274, ly=548)

# Surfaces
SY = 740
sw, gap = 300, 36
surfaces = [
    ("Issue panel", ["evidence per story", "10-run history"], BLUE, BLUE_BG),
    ("Project page", ["Triage board", "Release readiness"], BLUE, BLUE_BG),
    ("Rovo agent", ["7 actions (5 read, 2 write)", "asks before writing"], PURPLE, PURPLE_BG),
    ("MCP server", ["5 read-only tools", "Claude Code, Cursor"], PURPLE, PURPLE_BG),
]
for i, (t, lines, fg, bg) in enumerate(surfaces):
    x = 500 + i * (sw + gap)
    box(x, SY, sw, 140, t, lines, fg=fg, bg=bg)

# connectors from service layer to surfaces
d.line((880, 660, 880, 700), fill=LINE, width=4)
d.line((500 + sw // 2, 700, 500 + 3 * (sw + gap) + sw // 2, 700), fill=LINE, width=4)
for i in range(4):
    cx = 500 + i * (sw + gap) + sw // 2
    arrow(cx, 700, cx, SY)

# Jira REST
d.rounded_rectangle((500, 930, 1810, 990), 14, fill=GREY_BG, outline=LINE, width=2)
d.text((524, 944), "Jira REST as the user (asUser): issues, fix versions, bugs, comments · Teamwork Graph (optional, off by default)", font=BODY, fill=INK)

img.save(OUT)
print(OUT)
