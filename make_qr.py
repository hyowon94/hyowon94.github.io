#!/usr/bin/env python3
"""
make_qr.py — 사이트 주소의 QR 코드와 휴대폰 홈 화면용 아이콘을 만듭니다.

Usage:  python make_qr.py
Needs:  pip install segno pillow
Output: assets/qr.png, assets/qr.svg, assets/qr-print.png (인쇄용, 여백 포함, 주소 글자)
        assets/icons/icon-192.png, icon-512.png, apple-touch-icon.png, favicon.png
"""
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ICONS = ASSETS / "icons"
ICONS.mkdir(parents=True, exist_ok=True)

SITE_URL = "https://hyowon94.github.io"
ACCENT = (43, 76, 126)       # css --accent  #2b4c7e
BG = (251, 251, 249)         # css --bg      #fbfbf9

# ---------- QR ----------
qr = segno.make(SITE_URL, error="h")          # error level H: 로고/손상에 강함
qr.save(ASSETS / "qr.png", scale=16, border=2, dark=ACCENT, light=None)
qr.save(ASSETS / "qr.svg", scale=16, border=2, dark="#2b4c7e", light=None)

# 인쇄용: 흰 바탕 + 주소 글자
qr_img = Image.open(ASSETS / "qr.png").convert("RGBA")
w = qr_img.width
canvas = Image.new("RGB", (w + 160, w + 260), "white")
canvas.paste(qr_img, (80, 80), qr_img)
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 44)
except OSError:
    font = ImageFont.load_default()
text = SITE_URL.replace("https://", "")
tw = draw.textlength(text, font=font)
draw.text(((canvas.width - tw) / 2, w + 130), text, fill=ACCENT, font=font)
canvas.save(ASSETS / "qr-print.png")

# ---------- App icons (홈 화면 아이콘) ----------
def make_icon(size: int, path: Path, rounded: bool = True):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(size * 0.22) if rounded else 0
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=r, fill=ACCENT)
    # water drop
    cx, top, bottom = size / 2, size * 0.16, size * 0.60
    rad = (bottom - top) * 0.42
    d.ellipse((cx - rad, bottom - 2 * rad, cx + rad, bottom), fill=BG)
    d.polygon([(cx, top), (cx - rad * 0.98, bottom - rad * 1.15), (cx + rad * 0.98, bottom - rad * 1.15)], fill=BG)
    # initials
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", int(size * 0.26))
    except OSError:
        f = ImageFont.load_default()
    label = "HA"
    tw = d.textlength(label, font=f)
    d.text(((size - tw) / 2, size * 0.63), label, fill=BG, font=f)
    img.save(path)

make_icon(512, ICONS / "icon-512.png")
make_icon(192, ICONS / "icon-192.png")
make_icon(180, ICONS / "apple-touch-icon.png", rounded=False)   # iOS가 자체적으로 둥글게 처리
make_icon(64, ICONS / "favicon.png")
print("QR and icons written to", ASSETS)
