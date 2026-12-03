"""Логотип ŝakludo (зелёный круг с белой «Ŝ») → иконки сайта eo.chess.lipu.dev.

Один раз — из картинки Gemini (2048×2048, круг: центр 1024,1024, r 680) вырезать круг на прозрачном фоне:
  .venv/bin/python -I tools/logo.py ~/Downloads/Gemini_Generated_Image_shcvg6shcvg6shcv.jpeg
  → data/logo/sxakludo-1024.png
Дальше (и без аргумента) — из data/logo/sxakludo-1024.png:
  site/public/favicon.ico (16, 32, 48) · favicon.png (96) · apple-touch-icon.png (180, тёмный фон) · logo.png (128, шапка)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "data/logo/sxakludo-1024.png"
PUB = ROOT / "site/public"
BG = (16, 22, 19)                                   # #101613 — фон сайта и старой иконки
CX, CY, R = 1024, 1024, 680                         # круг в исходнике Gemini


def master_from(src):
    im = Image.open(src).convert("RGB").crop((CX - R, CY - R, CX + R, CY + R))
    big = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(big).ellipse([2, 2, big.width - 3, big.height - 3], fill=255)   # сглаженный край
    im.putalpha(big.resize(im.size, Image.LANCZOS))
    MASTER.parent.mkdir(parents=True, exist_ok=True)
    im.resize((1024, 1024), Image.LANCZOS).save(MASTER, optimize=True)


def icons():
    m = Image.open(MASTER).convert("RGBA")
    sz = lambda n: m.resize((n, n), Image.LANCZOS)  # noqa: E731
    m.save(PUB / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    sz(96).save(PUB / "favicon.png", optimize=True)
    sz(128).save(PUB / "logo.png", optimize=True)
    t = Image.new("RGBA", (180, 180), BG + (255,))
    t.alpha_composite(sz(156), (12, 12))
    t.convert("RGB").save(PUB / "apple-touch-icon.png", optimize=True)
    print("preta:", ", ".join(f"site/public/{n}" for n in ("favicon.ico", "favicon.png", "logo.png", "apple-touch-icon.png")))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        master_from(sys.argv[1])
    icons()
