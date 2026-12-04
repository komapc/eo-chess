#!/usr/bin/env python3
"""Аватар канала ŝakludo: зелёный круг, белая «Ŝ» и длинная плоская тень вправо-вниз (вариант 4, 4.12.2026).

Буква S — из Noto Sans Black; домик рисуется отдельно (толщина ≈ половина штриха S, угол ~43°),
вся группа стоит на 2% выше центра (оптический центр). Цвет — как у прежнего аватара (#3EAF71).

  .venv/bin/python -I tools/avataro.py   → videos/kanalo/avataro.png (800×800, для Studio → Picture)
Водяной знак (tools/akvomarko.py) берёт тот же рисунок через bildo(150).
"""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
GREEN = (62, 175, 113)        # #3EAF71
SHADOW = (44, 140, 88)        # тень, кладётся с прозрачностью 55%
WHITE = (255, 255, 255)
S = 2048                      # рисуем крупно, потом уменьшаем


def _s_glyph(letter_h):
    """Маска буквы S высотой letter_h (по реальной рамке глифа) и толщина её верхнего штриха."""
    f = ImageFont.truetype(FONT, 1000)
    m = Image.new("L", (1400, 1400), 0)
    ImageDraw.Draw(m).text((200, 0), "S", font=f, fill=255)
    m = m.crop(m.getbbox())
    m = m.resize((round(m.width * letter_h / m.height), round(letter_h)), Image.LANCZOS)
    col = [m.getpixel((m.width // 2, y)) > 128 for y in range(m.height)]
    a = col.index(True)
    return m, col.index(False, a) - a


def _letter():
    """Маска «Ŝ» на холсте S×S."""
    lh = S * 0.48
    g, t = _s_glyph(lh)
    w = g.width * 0.74                              # домик
    h = w * 0.46
    gap = t * 0.5
    top = (S - (h + gap + lh)) / 2 - S * 0.02
    m = Image.new("L", (S, S), 0)
    m.paste(g, (round((S - g.width) / 2), round(top + h + gap)))
    cx, yb, yt = S / 2, top + h, top
    slope = h / (w / 2)
    tv = t * 0.52 / math.cos(math.atan(slope))      # вертикальная толщина при перпендикулярной t·0,52
    a = tv / slope
    ImageDraw.Draw(m).polygon([(cx - w / 2, yb), (cx, yt), (cx + w / 2, yb),
                               (cx + w / 2 - a, yb), (cx, yt + tv), (cx - w / 2 + a, yb)], fill=255)
    return m


def bildo(n):
    """Аватар n×n, RGBA (вне круга прозрачно)."""
    circle = Image.new("L", (S, S), 0)
    ImageDraw.Draw(circle).ellipse([0, 0, S - 1, S - 1], fill=255)
    img = Image.new("RGBA", (S, S), GREEN + (0,))
    img.putalpha(circle)
    lm = _letter()
    sh = Image.new("L", (S, S), 0)                  # длинная тень: буква, протянутая по диагонали
    for i in range(0, S // 2, 6):
        o = Image.new("L", (S, S), 0)
        o.paste(lm.crop((0, 0, S - i, S - i)), (i, i))
        sh = ImageChops.lighter(sh, o)
    sh = ImageChops.multiply(sh, circle).point(lambda v: v * 0.55)
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (S, S), SHADOW).split(), sh)))
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (S, S), WHITE).split(), lm)))
    return img.resize((n, n), Image.LANCZOS)


def main():
    out = ROOT / "videos/kanalo/avataro.png"
    bildo(800).save(out, optimize=True)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
