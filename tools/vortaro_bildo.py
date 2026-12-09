"""Инфографика «Ŝaka vortaro» (фигуры, вертикали, примеры) для постов в сообществах (Reddit, Telegram).

Запуск:  .venv/bin/python -I tools/vortaro_bildo.py videos/kanalo/saka-vortaro.png
Формат 1080×1350 (4:5) — так картинка занимает больше места в мобильной ленте.
"""
import io
import sys
from pathlib import Path

import cairosvg
import chess
import chess.svg
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, canvas, font  # noqa: E402

W, H = 1080, 1350
LIGHT, DARK = (238, 238, 210), (118, 150, 86)
FIGUROJ = [(chess.KING, "reĝo", "king"), (chess.QUEEN, "damo", "queen"),
           (chess.ROOK, "turo", "rook"), (chess.BISHOP, "kuriero", "bishop"),
           (chess.KNIGHT, "ĉevalo", "knight"), (chess.PAWN, "peono", "pawn")]
FAKOJ = ["a", "bo", "co", "do", "e", "fo", "go", "ho"]


def figuro(pt, size):
    svg = chess.svg.piece(chess.Piece(pt, chess.WHITE), size=size)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def centre(d, x0, x1, y, text, fnt, fill):
    d.text(((x0 + x1 - d.textlength(text, font=fnt)) / 2, y), text, font=fnt, fill=fill)


def main(out):
    img, d = canvas((W, H))
    d.rectangle([0, 0, W, 8], fill=ACCENT)
    d.text((64, 44), "ŜAKLUDO", font=font(30, True), fill=ACCENT)
    d.text((64, 92), "ŜAKA VORTARO", font=font(92, True), fill=TEXT)
    d.text((68, 210), "Chess words in Esperanto", font=font(40), fill=MUTED)

    cw, ch, y0, tile = 476, 178, 290, 132          # 2 колонки × 3 ряда
    for i, (pt, eo, en) in enumerate(FIGUROJ):
        x, y = 64 + (i % 2) * (cw + 24), y0 + (i // 2) * (ch + 18)
        d.rounded_rectangle([x, y, x + cw, y + ch], 18, fill=PANEL)
        tx, ty = x + 22, y + (ch - tile) // 2
        d.rounded_rectangle([tx, ty, tx + tile, ty + tile], 12, fill=LIGHT)
        p = figuro(pt, tile - 16)
        img.paste(p, (tx + 8, ty + 8), p)
        d.text((tx + tile + 28, y + 34), eo, font=font(62, True), fill=TEXT)
        d.text((tx + tile + 30, y + 108), en, font=font(36), fill=MUTED)

    y = 905
    d.text((64, y), "La fakoj — files:", font=font(36, True), fill=TEXT)
    sq, x0 = 112, (W - 8 * 112) // 2
    for i, f in enumerate(FAKOJ):
        x = x0 + i * sq
        d.rectangle([x, y + 62, x + sq, y + 62 + sq], fill=LIGHT if i % 2 else DARK)
        centre(d, x, x + sq, y + 62 + 26, f, font(48, True), (16, 22, 19))

    y = 1110
    for j, (a, b) in enumerate([("e4", "e kvar"), ("Nf3", "ĉevalo fo tri")]):
        x = 64 + j * 500
        d.text((x, y), a, font=font(48, True), fill=ACCENT2)
        d.text((x + d.textlength(a, font=font(48, True)) + 20, y + 4), "= " + b, font=font(44), fill=TEXT)

    linio = "ŝako = check · mato = mate · remiso = draw · aroki = castle"
    centre(d, 0, W, 1196, linio, font(30), MUTED)
    d.line([64, 1262, W - 64, 1262], fill=PANEL, width=3)
    centre(d, 0, W, 1282, "youtube.com/@Ŝakludo  ·  eo.chess.lipu.dev", font(34, True), ACCENT)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
