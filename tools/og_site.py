"""OG-картинка 1200×630 для eo.chess.lipu.dev и tp.chess.lipu.dev (в стиле карточек ролика 00).

Запуск:  .venv/bin/python -I tools/og_site.py site/public/og.png
         .venv/bin/python -I tools/og_site.py --tp site-tp/public/og.png
"""
import importlib.util
import sys
from pathlib import Path

import chess

spec = importlib.util.spec_from_file_location("cards_00", Path(__file__).with_name("cards_00.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main(out):
    img, d = c.canvas((1200, 630))
    board = c.board_png(chess.Board(), 470)
    img.paste(board, (1200 - 470 - 40, 80), board)
    d.rectangle([0, 0, 1200, 10], fill=c.ACCENT)
    d.text((50, 44), "ŜAKLUDO · ŜAKO ESPERANTE", font=c.font(28, True), fill=c.ACCENT)
    d.text((50, 100), "Matĉo por la ŝaka", font=c.font(40, True), fill=c.TEXT)
    d.text((50, 148), "mondĉampioneco 2026", font=c.font(40, True), fill=c.TEXT)
    d.text((50, 236), "GUKESH", font=c.font(78, True), fill=c.TEXT)
    d.text((50, 330), "SINDAROV", font=c.font(78, True), fill=c.TEXT)
    y = 452
    for line in ("Poentaro · Kalendaro laŭ via horo", "Rekta tabulo · Glosaro"):
        d.text((50, y), line, font=c.font(30), fill=c.ACCENT2)
        y += 44
    d.text((50, 566), "Ĝenevo · 24.11 – 12.12.2026", font=c.font(26), fill=c.MUTED)
    img.save(out)


def main_tp(out):
    """La sama aranĝo, toki pona (vortoj kiel sur tp.chess.lipu.dev)."""
    img, d = c.canvas((1200, 630))
    board = c.board_png(chess.Board(), 470)
    img.paste(board, (1200 - 470 - 40, 80), board)
    d.rectangle([0, 0, 1200, 10], fill=c.ACCENT)
    d.text((50, 44), "MUSI PI JAN LAWA MOLI · TOKI PONA", font=c.font(28, True), fill=c.ACCENT)
    d.text((50, 100), "utala pi jan nanpa wan", font=c.font(40, True), fill=c.TEXT)
    d.text((50, 148), "2026", font=c.font(40, True), fill=c.TEXT)
    d.text((50, 236), "jan Kukesi", font=c.font(72, True), fill=c.TEXT)
    d.text((50, 330), "jan Sintalo", font=c.font(72, True), fill=c.TEXT)
    y = 452
    for line in ("nanpa · tenpo musi · supa musi", "musi ale kepeken toki pona"):
        d.text((50, y), line, font=c.font(30), fill=c.ACCENT2)
        y += 44
    d.text((50, 566), "ma tomo Sene · 24.11 – 11.12.2026", font=c.font(26), fill=c.MUTED)
    img.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--tp":
        main_tp(sys.argv[2])
    else:
        main(sys.argv[1])
