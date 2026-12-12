"""Карточки для ролика 03 (партия 3, Sindarov – Gukesh, берлинская защита).

Запуск:  .venv/bin/python -I tools/cards_03.py videos/03-partio-3/bildoj
Фото — bildoj/fotoj/*.jpg (копии из ролика 02; авторы и лицензии — fotoj.json).
Факты (источники — в skripto.md, «⚠ Kontrolendaj punktoj»):
  - до 13…Qb8 — Любоевич – Спасский 1988, там 14.Be3; 14.a3 — новый ход (Chess.com, ChessBase; база мастеров Lichess);
  - цитаты с пресс-конференции — ChessBase India / Chess.com.
Результат партии 3 на карточках до финала не показываем (03-gazetara идёт после результата).
"""
import sys
from pathlib import Path

import chess
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 3 · 26.11.2026"
MOVES = ("e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Nxe4 d4 Be7 Qe2 Nd6 Bxc6 bxc6 dxe5 Nf5 Qe4 g6 Nd4 Nxd4 Qxd4 d5 "
         "Nc3 Be6 Na4 Qb8").split()


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 3", font=font(84, True), fill=TEXT)
    cols = [(96, "sindarov", "BLANKE", "SINDAROV", "Uzbekio", "defianto", "Elo 2782"),
            (1000, "gukesh", "NIGRE", "GUKESH", "Barato", "mondĉampiono", "Elo 2710")]
    for x, key, color, name, land, who, elo in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 880], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 330, 550)
        d.text((x + 380, 310), color, font=font(40, True), fill=ACCENT)
        d.text((x + 380, 370), name, font=font(68 if len(name) > 7 else 76, True), fill=TEXT)
        d.text((x + 384, 500), land, font=font(48), fill=TEXT)
        d.text((x + 384, 570), who, font=font(44), fill=TEXT)
        d.text((x + 384, 650), elo, font=font(44), fill=MUTED)
    d.text((96, 920), "Cologny (Ĝenevo) · la tria el 14 partioj · poentaro 1 : 1", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def card_1988(out, F):
    """Позиция после 13…Qb8 и сравнение: 1988 — 14.Be3, 2026 — 14.a3."""
    img, d = canvas()
    header(d, HDR)
    b = chess.Board()
    for s in MOVES:
        b.push_san(s)
    bp = board_png(b, 760)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Ljubojević – Spaskij", font=font(72, True), fill=TEXT)
    d.text((944, 265), "1988", font=font(46), fill=ACCENT)
    d.text((944, 360), "La sama partio ĝis 13… Qb8", font=font(42), fill=TEXT)
    rows = [("1988", "14. Be3"), ("2026", "14. a3 — nova movo")]
    y = 470
    for year, mv in rows:
        d.rounded_rectangle([934, y - 10, 1830, y + 100], radius=14, fill=PANEL)
        d.text((964, y + 14), year, font=font(52, True), fill=ACCENT)
        d.text((1140, y + 18), mv, font=font(48), fill=TEXT)
        y += 140
    d.text((944, 780), "Lichess (majstraj partioj): post 13… Qb8", font=font(32), fill=MUTED)
    d.text((944, 825), "ekzistis nur ĉi tiu partio.", font=font(32), fill=MUTED)
    d.text((96, 990), "Fontoj: Chess.com, ChessBase; Lichess, majstraj partioj", font=font(28), fill=MUTED)
    img.save(out / "02-ljubojevic-spaskij.png")


def card_press(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "En la gazetara konferenco", font=font(76, True), fill=TEXT)
    cols = [(96, "sindarov", "Sindarov", ["„Mi ĝojas, ke mi", "tre bone defendis", "min.“"]),
            (1000, "gukesh", "Gukeŝ", ["„Oni multe pensas", "kaj multe provas", "esti pli ruza", "ol la alia.“"])]
    for x, key, name, lines in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 900], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 300, 400)
        d.text((x + 20, 720), name, font=font(56, True), fill=ACCENT)
        for i, ln in enumerate(lines):
            d.text((x + 350, 310 + i * 64), ln, font=font(42), fill=TEXT)
    d.text((96, 975), "Fonto: ChessBase India, la gazetara konferenco post la 3-a partio", font=font(28), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "03-gazetara.png")


VIDEOS = {1: "youtu.be/GRgvkIzwz24", 2: "youtu.be/OSfVvtXZ79w"}
PGN = Path(__file__).resolve().parent.parent / "data" / "wcc2026.pgn"


def game(n, ply=None):
    """Позиция партии n из трансляции (после ply полуходов; по умолчанию — конечная) и последний ход."""
    with PGN.open(encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)) is not None:
            if g.headers["Round"].split(".")[0] == str(n):
                break
    b = g.board()
    moves = list(g.mainline_moves())[:ply]
    for m in moves:
        b.push(m)
    return b, moves[-1], len(moves)


def card_previous(out, F):
    """Две прошлые партии: конечная позиция, дебют, число ходов, результат и ссылка на видео."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: du remisoj", font=font(76, True), fill=TEXT)
    rows = [(96, 1, "24.11.2026", "Sindarov – Gukesh", "la berlina defendo"),
            (1000, 2, "25.11.2026", "Gukesh – Sindarov", "la Londona sistemo")]
    for x, n, date, players, opening in rows:
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 810, 900], radius=18, fill=PANEL)
        bp = board_png(b, 400, lastmove=last)
        img.paste(bp, (x + 15, 270), bp)
        d.text((x + 440, 280), f"Partio {n}", font=font(56, True), fill=ACCENT)
        d.text((x + 440, 355), date, font=font(34), fill=MUTED)
        d.text((x + 440, 420), players, font=font(36, True), fill=TEXT)
        d.text((x + 440, 480), opening, font=font(34), fill=TEXT)
        d.text((x + 440, 540), f"{(plies + 1) // 2} movoj", font=font(34), fill=TEXT)
        d.text((x + 440, 600), "½ – ½", font=font(56, True), fill=TEXT)
        d.text((x + 15, 700), "Video:", font=font(34), fill=MUTED)
        d.text((x + 15, 750), VIDEOS[n], font=font(48, True), fill=ACCENT)
        d.text((x + 15, 830), f"eo.chess.lipu.dev/partioj/{n}/", font=font(30), fill=MUTED)
    d.text((96, 930), "Poentaro: 1 : 1", font=font(56, True), fill=TEXT)
    img.save(out / "04-partioj-1-2.png")


def card_game1_vs_3(out, F):
    """5-а ход чёрных: партия 1 (5…Nd6) рядом с партией 3 (5…Be7)."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "La sama malfermo — alia movo", font=font(70, True), fill=TEXT)
    for x, n, label in ((96, 1, "Partio 1: 5… Nd6"), (1000, 3, "Partio 3: 5… Be7")):
        b, last, _ = game(n, 10)
        bp = board_png(b, 600, lastmove=last)
        img.paste(bp, (x + 60, 230), bp)
        d.text((x + 60, 850), label, font=font(52, True), fill=ACCENT if n == 3 else TEXT)
    d.text((156, 930), "Video: " + VIDEOS[1], font=font(40), fill=MUTED)
    img.save(out / "05-partio-1-kaj-3.png")


def main(out_dir):
    out = Path(out_dir)
    F = Fotoj(out)
    for f in (card_players, card_1988, card_press, card_previous, card_game1_vs_3):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("0*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
