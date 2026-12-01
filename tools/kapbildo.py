"""Баннер (kapbildo) канала ŝakludo для YouTube: 2560×1440.

Запуск:  .venv/bin/python -I tools/kapbildo.py      → videos/kanalo/kapbildo.png
         .venv/bin/python -I tools/kapbildo.py tp   → videos/kanalo/kapbildo-tp.png (канал @musi-pi-jan-lawa-moli)
Всё важное — в «безопасной зоне» 1546×423 по центру (её видно на всех устройствах);
полоса 2560×423 видна на компьютере, весь холст — только на ТВ.
"""
import sys
from pathlib import Path

import chess
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, TEXT, board_png, canvas, font  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
W, H = 2560, 1440
SAFE = (507, 509, 2053, 931)          # x0, y0, x1, y1
SQ = 141                               # клетка фона: 423 / 3
TEKSTOJ = {  # название, подзаголовок, строка, адрес, файл
    "eo": ("ŝakludo", "Esperanto chess", "Ŝakpartioj analizitaj esperante · Nova video post ĉiu partio",
           "eo.chess.lipu.dev", "kapbildo.png"),
    "tp": ("musi pi jan lawa moli", "chess in Toki Pona", "utala pi jan nanpa wan 2026 · jan Kukesi – jan Sintalo",
           "tp.chess.lipu.dev", "kapbildo-tp.png"),
}


def fit(d, text, size, max_w, bold=True):
    while d.textlength(text, font=font(size, bold)) > max_w:
        size -= 2
    return font(size, bold)


def main(lingvo="eo"):
    nomo, sub, line, url, fn = TEKSTOJ[lingvo]
    img, d = canvas((W, H))
    # фон — едва заметная шахматная доска, клетки совпадают с полосой для компьютера
    y0 = SAFE[1] - SQ * 4
    for r in range(11):
        for c in range(W // SQ + 1):
            if (r + c) % 2:
                y = y0 + r * SQ
                d.rectangle([c * SQ, y, c * SQ + SQ - 1, y + SQ - 1], fill=(21, 29, 25))
    # затемнение под текстом, чтобы клетки не мешали читать
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).rounded_rectangle([SAFE[0] - 40, SAFE[1] - 10, SAFE[2] + 40, SAFE[3] + 10],
                                            radius=40, fill=235)
    img.paste(Image.new("RGB", (W, H), BG), (0, 0), shade)
    d = ImageDraw.Draw(img)
    # зелёная линия по всей ширине — внизу полосы для компьютера
    d.rectangle([0, SAFE[3] - 8, W, SAFE[3]], fill=ACCENT)

    bsz = 380
    bx, by = SAFE[2] - bsz - 10, SAFE[1] + 12
    bp = board_png(chess.Board(), bsz)
    img.paste(bp, (bx, by), bp)

    x, max_w = SAFE[0] + 20, bx - 60 - (SAFE[0] + 20)
    d.text((x, SAFE[1] - 15), nomo, font=fit(d, nomo, 170, max_w), fill=TEXT, anchor="la")
    d.text((x, SAFE[1] + 165), sub, font=fit(d, sub, 80, max_w), fill=ACCENT, anchor="la")
    d.text((x, SAFE[1] + 275), line, font=fit(d, line, 40, max_w, False), fill=MUTED, anchor="la")
    d.text((x, SAFE[3] - 43), url, font=font(34, True), fill=ACCENT2, anchor="ls")  # не вплотную к зелёной линии

    out = ROOT / "videos/kanalo" / fn
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
