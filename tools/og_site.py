"""OG-картинка 1200×630 для eo.chess.lipu.dev и tp.chess.lipu.dev (в стиле карточек ролика 00).

Запуск:  .venv/bin/python -I tools/og_site.py site/public/og.png
         .venv/bin/python -I tools/og_site.py --tp site-tp/public/og.png
         .venv/bin/python -I tools/og_site.py --portalo site/public/og-portalo.png
og.png restas por la matĉo (/partioj/), og-portalo.png por / kaj la ne-matĉaj paĝoj.
"""
import importlib.util
import sys
from pathlib import Path

import chess

spec = importlib.util.spec_from_file_location("cards_00", Path(__file__).with_name("cards_00.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def nomo_poentoj(d, y, nomo, poentoj, size, color):
    """Nomo maldekstre, poentoj dekstre-ĝisrandigitaj ĉe x=620 (antaŭ la tabulo)."""
    f = c.font(size, True)
    d.text((50, y), nomo, font=f, fill=color)
    d.text((620 - d.textlength(poentoj, font=f), y), poentoj, font=f, fill=color)


def main(out):
    """Arkivo de la matĉo (ekde 14.12.2026): fina poentaro kaj la nova mondĉampiono."""
    img, d = c.canvas((1200, 630))
    board = c.board_png(chess.Board(), 470)
    img.paste(board, (1200 - 470 - 40, 80), board)
    d.rectangle([0, 0, 1200, 10], fill=c.ACCENT)
    d.text((50, 44), "ŜAKLUDO · ŜAKO ESPERANTE", font=c.font(28, True), fill=c.ACCENT)
    d.text((50, 100), "Matĉo por la ŝaka", font=c.font(40, True), fill=c.TEXT)
    d.text((50, 148), "mondĉampioneco 2026", font=c.font(40, True), fill=c.TEXT)
    nomo_poentoj(d, 236, "GUKESH", "5½", 72, c.MUTED)
    nomo_poentoj(d, 330, "SINDAROV", "7½", 72, c.ACCENT2)
    d.text((50, 452), "Sindarov — la 19-a mondĉampiono", font=c.font(30, True), fill=c.TEXT)
    d.text((50, 496), "13 partioj komentitaj · video-analizoj", font=c.font(30), fill=c.ACCENT2)
    d.text((50, 566), "Ĝenevo · 24.11 – 10.12.2026", font=c.font(26), fill=c.MUTED)
    img.save(out)


def main_portalo(out):
    """La portalo «Ŝako en Esperanto» (14.12.2026): ne nur la matĉo."""
    img, d = c.canvas((1200, 630))
    board = c.board_png(chess.Board(), 470)
    img.paste(board, (1200 - 470 - 40, 80), board)
    d.rectangle([0, 0, 1200, 10], fill=c.ACCENT)
    linioj = [
        (44, "ŜAKLUDO · ŜAKO ESPERANTE", c.font(28, True), c.ACCENT),
        (104, "Ŝako en", c.font(84, True), c.TEXT),
        (196, "Esperanto", c.font(84, True), c.TEXT),
        (330, "komentitaj partioj", c.font(32), c.ACCENT2),
        (374, "video-analizoj · ŝaka glosaro", c.font(32), c.ACCENT2),
        (452, "Mondĉampioneco 2026:", c.font(28, True), c.TEXT),
        (490, "ĉiuj 13 partioj Gukeŝ–Sindarov", c.font(28), c.TEXT),
        (566, "eo.chess.lipu.dev", c.font(26), c.MUTED),
    ]
    for y, teksto, f, koloro in linioj:
        assert 50 + d.textlength(teksto, font=f) <= 650, teksto
        d.text((50, y), teksto, font=f, fill=koloro)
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
    nomo_poentoj(d, 236, "jan Kukesi", "5½", 68, c.MUTED)
    nomo_poentoj(d, 330, "jan Sintalo", "7½", 68, c.ACCENT2)
    d.text((50, 452), "jan nanpa wan sin: jan Sintalo", font=c.font(30, True), fill=c.TEXT)
    d.text((50, 496), "musi ale · supa musi", font=c.font(30), fill=c.ACCENT2)
    d.text((50, 566), "ma tomo Sene · 24.11 – 10.12.2026", font=c.font(26), fill=c.MUTED)
    img.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--tp":
        main_tp(sys.argv[2])
    elif sys.argv[1] == "--portalo":
        main_portalo(sys.argv[2])
    else:
        main(sys.argv[1])
