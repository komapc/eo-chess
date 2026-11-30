"""Карточки для ролика 04 (партия 4, Gukesh – Sindarov, русская партия).

Запуск:  .venv/bin/python -I tools/cards_04.py videos/04-partio-4/bildoj
Фото — bildoj/fotoj/*.jpg (копии из ролика 03; авторы и лицензии — fotoj.json).
Факты (источники — в skripto.md, «⚠ Kontrolendaj punktoj»):
  - после 4…d5 в базе мастеров Lichess 582 партии: 5.Nbd2 — 530, 5.Be2 — 1 (2020); после 5…Nc6 — ни одной;
  - цитаты — Chess.com / ChessBase India (не перепроверены, см. ⚠).
Результат партии 4 до финала не показываем: 04-poentaro и 05-gazetara идут после результата.
"""
import sys
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 4 · 28.11.2026"
VIDEOS = {1: "youtu.be/GRgvkIzwz24", 2: "youtu.be/OSfVvtXZ79w", 3: "youtu.be/6N_9BGvNRbo", 4: "youtu.be/XrhuFo64zpA"}
PREV = [(1, "24.11.2026", "Sindarov – Gukesh", "la berlina defendo"),
        (2, "25.11.2026", "Gukesh – Sindarov", "la Londona sistemo"),
        (3, "26.11.2026", "Sindarov – Gukesh", "la berlina defendo")]


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 4", font=font(84, True), fill=TEXT)
    cols = [(96, "gukesh", "BLANKE", "GUKESH", "Barato", "mondĉampiono", "Elo 2710"),
            (1000, "sindarov", "NIGRE", "SINDAROV", "Uzbekio", "defianto", "Elo 2782")]
    for x, key, color, name, land, who, elo in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 880], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 330, 550)
        d.text((x + 380, 310), color, font=font(40, True), fill=ACCENT)
        d.text((x + 380, 370), name, font=font(68 if len(name) > 7 else 76, True), fill=TEXT)
        d.text((x + 384, 500), land, font=font(48), fill=TEXT)
        d.text((x + 384, 570), who, font=font(44), fill=TEXT)
        d.text((x + 384, 650), elo, font=font(44), fill=MUTED)
    d.text((96, 920), "Cologny (Ĝenevo) · la kvara el 14 partioj · poentaro 1½ : 1½", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    """Три прошлые партии: конечная позиция, дебют, число ходов, результат и ссылка на видео."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: tri remisoj", font=font(76, True), fill=TEXT)
    for i, (n, date, players, opening) in enumerate(PREV):
        x = 96 + i * 590
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 560, 920], radius=18, fill=PANEL)
        bp = board_png(b, 330, lastmove=last)
        img.paste(bp, (x + 15, 265), bp)
        d.text((x + 370, 270), f"Partio {n}", font=font(40, True), fill=ACCENT)
        d.text((x + 370, 325), date, font=font(26), fill=MUTED)
        d.text((x + 370, 400), "½ – ½", font=font(48, True), fill=TEXT)
        d.text((x + 370, 470), f"{(plies + 1) // 2} movoj", font=font(28), fill=TEXT)
        d.text((x + 15, 620), players, font=font(34, True), fill=TEXT)
        d.text((x + 15, 670), opening, font=font(32), fill=TEXT)
        d.text((x + 15, 760), "Video:", font=font(28), fill=MUTED)
        d.text((x + 15, 800), VIDEOS[n], font=font(36, True), fill=ACCENT)
        d.text((x + 15, 860), f"eo.chess.lipu.dev/partioj/{n}/", font=font(24), fill=MUTED)
    d.text((96, 950), "Poentaro: 1½ : 1½", font=font(56, True), fill=TEXT)
    img.save(out / "02-partioj-1-3.png")


def card_be2(out, F):
    """Позиция после 4…d5 и статистика базы мастеров Lichess: 5.Nbd2 почти всегда, 5.Be2 — один раз."""
    img, d = canvas()
    header(d, HDR)
    b = chess.Board()
    for s in "e4 e5 Nf3 Nf6 d4 Nxe4 dxe5 d5".split():
        b.push_san(s)
    bp = board_png(b, 760, lastmove=b.peek())
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "La rusa defendo", font=font(72, True), fill=TEXT)
    d.text((944, 265), "post 4… d5 — 582 majstraj partioj", font=font(42), fill=ACCENT)
    rows = [("5. Nbd2", "530 partioj", TEXT), ("5. Be2", "1 partio (2020)", ACCENT), ("aliaj movoj", "51 partioj", MUTED)]
    y = 370
    for mv, cnt, col in rows:
        d.rounded_rectangle([934, y - 10, 1830, y + 100], radius=14, fill=PANEL)
        d.text((964, y + 16), mv, font=font(52, True), fill=col)
        d.text((1300, y + 22), cnt, font=font(46), fill=TEXT if col != MUTED else MUTED)
        y += 140
    d.text((944, 800), "Post 5. Be2 Nc6: neniu partio —", font=font(38), fill=TEXT)
    d.text((944, 850), "la pozicio estas tute nova.", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj (29.11.2026)", font=font(28), fill=MUTED)
    img.save(out / "03-be2.png")


def card_score(out, F):
    """После результата: четыре ничьи подряд, конечные позиции, 2 : 2."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kvar remisoj sinsekve", font=font(76, True), fill=TEXT)
    for i, n in enumerate((1, 2, 3, 4)):
        x = 96 + i * 440
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 410, 830], radius=18, fill=PANEL)
        bp = board_png(b, 380, lastmove=last)
        img.paste(bp, (x + 10, 260), bp)
        d.text((x + 15, 665), f"Partio {n}", font=font(40, True), fill=ACCENT if n == 4 else TEXT)
        d.text((x + 15, 725), f"½ – ½ · {(plies + 1) // 2} movoj", font=font(32), fill=TEXT)
    d.text((96, 880), "Poentaro: 2 : 2", font=font(84, True), fill=TEXT)
    img.save(out / "04-poentaro.png")


def card_press(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Post la partio", font=font(76, True), fill=TEXT)
    cols = [(96, "gukesh", "Gukeŝ", ["pri 9. Qb1:", "„Ĝi estis simple", "tro bela.“"]),
            (1000, "sindarov", "Sindarov", ["„Ĝenerale ŝako estas", "egala ludo: se ambaŭ", "ludas bone, ĉiam", "estos remiso.“"])]
    for x, key, name, lines in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 900], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 300, 400)
        d.text((x + 20, 720), name, font=font(56, True), fill=ACCENT)
        for i, ln in enumerate(lines):
            d.text((x + 350, 310 + i * 64), ln, font=font(42), fill=MUTED if ln.startswith("pri ") else TEXT)
    d.text((96, 975), "Fontoj: ChessBase India (la gazetara konferenco), Chess.com", font=font(28), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "05-gazetara.png")


def main(out_dir):
    out = Path(out_dir)
    F = Fotoj(out)
    for f in (card_players, card_previous, card_be2, card_score, card_press):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("0*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
