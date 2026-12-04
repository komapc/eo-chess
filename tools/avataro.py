#!/usr/bin/env python3
"""Аватар канала ŝakludo (вариант A2/F6, 4.12.2026): зелёный круг с диагональным градиентом,
белая «Ŝ» с тёмно-зелёной обводкой и мягкой тенью, тонкий светлый блик по краю.

Буква S — DejaVu Sans Bold (у неё толстый, тупо обрезанный нижний конец); домик рисуется отдельно
(толщина ≈ 0,55 штриха S). Высота S подобрана так, чтобы «Ŝ» с обводкой не касалась края круга
(вся буква внутри 80% радиуса); группа на 1% выше центра. Зелёный в середине градиента ≈ #3EAF71,
как у прежнего аватара.

  .venv/bin/python -I tools/avataro.py   → videos/kanalo/avataro.png (800×800, для Studio → Picture)
Водяной знак (tools/akvomarko.py) берёт тот же рисунок через bildo(150).
"""
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LIGHT, DEEP = (96, 206, 140), (24, 140, 84)    # градиент: сверху-слева светлее
OUTLINE = (18, 98, 60)                          # обводка буквы
SHADOW = (5, 60, 35)                            # мягкая тень под буквой (с прозрачностью 50%)
WHITE = (255, 255, 255)
S = 2048                                        # рисуем крупно, потом уменьшаем
LETTER_H = 0.577                                # высота S в долях холста (подбор: «Ŝ» внутри 0,80 радиуса)


def _s_glyph(letter_h):
    """Маска буквы S высотой letter_h (по реальной рамке глифа) и толщина её верхнего штриха."""
    f = ImageFont.truetype(FONT, 1000)
    m = Image.new("L", (1600, 1600), 0)
    ImageDraw.Draw(m).text((200, 100), "S", font=f, fill=255)
    m = m.crop(m.getbbox())
    m = m.resize((round(m.width * letter_h / m.height), round(letter_h)), Image.LANCZOS)
    col = [m.getpixel((m.width // 2, y)) > 128 for y in range(m.height)]
    a = col.index(True)
    return m, col.index(False, a) - a


def _letter():
    """Маски S и домика на холсте S×S."""
    lh = S * LETTER_H
    g, t = _s_glyph(lh)
    w = g.width * 0.74                              # домик
    h = w * 0.46
    gap = t * 0.5
    top = (S - (h + gap + lh)) / 2 - S * 0.01
    sm = Image.new("L", (S, S), 0)
    sm.paste(g, (round((S - g.width) / 2), round(top + h + gap)))
    cm = Image.new("L", (S, S), 0)
    cx, yb, yt = S / 2, top + h, top
    slope = h / (w / 2)
    tv = t * 0.55 / math.cos(math.atan(slope))      # вертикальная толщина при перпендикулярной t·0,55
    a = tv / slope
    ImageDraw.Draw(cm).polygon([(cx - w / 2, yb), (cx, yt), (cx + w / 2, yb),
                                (cx + w / 2 - a, yb), (cx, yt + tv), (cx - w / 2 + a, yb)], fill=255)
    return ImageChops.lighter(sm, cm)


def _layer(color, mask):
    return Image.merge("RGBA", (*Image.new("RGB", (S, S), color).split(), mask))


def bildo(n):
    """Аватар n×n, RGBA (вне круга прозрачно)."""
    circle = Image.new("L", (S, S), 0)
    ImageDraw.Draw(circle).ellipse([0, 0, S - 1, S - 1], fill=255)
    v = Image.linear_gradient("L").resize((S, S))
    grad = ImageChops.add(v.point(lambda x: x // 2), v.rotate(90).point(lambda x: x // 2))
    img = Image.composite(Image.new("RGB", (S, S), DEEP), Image.new("RGB", (S, S), LIGHT), grad).convert("RGBA")
    img.putalpha(circle)

    lm = _letter()
    d = round(S * 0.018)                            # мягкая тень вправо-вниз
    sh = Image.new("L", (S, S), 0)
    sh.paste(lm.crop((0, 0, S - d, S - d)), (d, d))
    img.alpha_composite(_layer(SHADOW, sh.filter(ImageFilter.GaussianBlur(S * 0.016)).point(lambda x: x * 0.5)))
    r = S * 0.022                                   # обводка: расширенная маска под буквой
    ring_mask = lm.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda x: 255 if x > 6 else 0)
    img.alpha_composite(_layer(OUTLINE, ring_mask.filter(ImageFilter.GaussianBlur(2))))
    img.alpha_composite(_layer(WHITE, lm))

    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))   # тонкий светлый блик по краю
    ImageDraw.Draw(ov).ellipse([S * .025, S * .025, S * .975, S * .975], outline=WHITE + (60,), width=round(S * .01))
    img.alpha_composite(ov)
    return img.resize((n, n), Image.LANCZOS)


def main():
    out = ROOT / "videos/kanalo/avataro.png"
    bildo(800).save(out, optimize=True)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
