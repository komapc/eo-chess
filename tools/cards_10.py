"""Карточки для ролика 10 (партия 10, Gukesh – Sindarov ½–½, русская защита 5.Nc3, 8.Qe2).

Запуск:  .venv/bin/python -I tools/cards_10.py videos/10-partio-10/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты — videos/10-partio-10/skripto.md («Kontrolendaj punktoj») и faktoj.md:
  - база мастеров Lichess (esploro/masters.json): после 4…Nxe4 — 23 196 партий: 5.d4 12 863, 5.Nc3 5 920;
    после 7…Nc6: 8.Qd2 1 428, 8.Bd3 84, 8.Qe2 — 0 (TWIC: новинка);
  - дебюты партий 1–10 — data/wcc2026.pgn (ECO): русская защита только в 4-й (3.d4) и 10-й (3.Nxe5, 5.Nc3);
  - счёт после 9 партий 5½ : 3½, после 10 — 6 : 4; для победы 7½: Синдарову 1½ из 4, Гукешу 3 (7 : 7 → рапид)
    или 3½;
  - «pesilo» (05): оценки Sesse по ходам партии — evals.json[0:86] (дальше — узлы вариантов). У Sesse нет полуходов
    39, 68, 74, 81–85: 39 и 81–85 — локальный Stockfish = облако Lichess (+0,24; 0,00); 68 и 74 — локальный Stockfish 20
    дал −0,60 / −0,69 (облако d20 −0,37 / нет), соседи у Sesse 0,00 → в evals.json записан 0 (если evals.py
    перезапустить — поправить снова). Пик +2,82 после 24…Re8; 23…Qe5? +1,96; 25.f4? +0,52; дальше 0,00.
Википедия (эсперанто): «Rusa defendo», «Aron Nimzowitsch» — скриншоты мобильной версии (cards_07.card_wiki).
Каждая карточка — своя функция; поправить одну = поменять функцию и запустить скрипт снова (все PNG быстро).
"""
import json
import sys
from pathlib import Path

import chess
import chess.pgn
import chess.svg
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards_07  # noqa: E402
import cards_08  # noqa: E402
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, W, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 10 · 6.12.2026"
N = 86                                             # #0 … #85 — главное продолжение
cards_07.HDR = HDR
cards_07.VIDEOS.update({7: "youtu.be/JEuAHg0xZP0", 8: "youtu.be/o9x5g6aSncQ", 9: "youtu.be/GdnnqYhENz8"})
cards_07.REZ.update({8: "½ – ½", 9: "½ – ½", 10: "½ – ½"})
boards_row = cards_07.boards_row
prepare_photos = cards_08.prepare_photos
WIKI = [("rusa-defendo.png", "Rusa_defendo", "Rusa defendo", (380, 1240)),
        ("nimzowitsch.png", "Aron_Nimzowitsch", "Aron Nimzowitsch", (380, 1240))]


def pos(n, extra=()):
    """Позиция партии 10 после n полуходов (+ ходы варианта extra, SAN)."""
    g = chess.pgn.read_game(open(ROOT / "videos/10-partio-10/partio-10.pgn", encoding="utf-8"))
    b = chess.Board()
    for mv in list(g.mainline_moves())[:n]:
        b.push(mv)
    for san in extra:
        b.push_san(san)
    return b


def card_teaser(out, F):
    """Тизер: доска на всю высоту, притушена, поверх — фраза крупно (как в ролике 9). Результат не называем:
    00c — позиция ДО 39.f6 (вопрос «найдёт ли?»)."""
    kartoj = [
        ("00a-du-oferoj.png", pos(33), "17. Ng5!  ·  22… Rxe3!", "DU KVALITAJ OFEROJ", ACCENT2,
         "turo kontraŭ kuriero — dufoje en unu partio", [("h5", "d1")]),
        ("00a1-gukesh.png", pos(33), "17. Ng5!", "1\u00a0·\u00a0GUKEŜ", ACCENT2,
         "fordonas turon kontraŭ kuriero", [("h5", "d1")]),
        ("00a2-sindarov.png", pos(44), "22… Rxe3!", "2\u00a0·\u00a0SINDAROV", ACCENT2,
         "same — turon kontraŭ kuriero", [("g3", "e3")]),
        ("00b-kuriero.png", pos(59, ["Qe4", "Be6+"]), "30… Qe4?  31. Be6+!", "KAŜITA OFERO", ACCENT2,
         "— Sindarov jam etendis la manon", []),
        ("00c-sola-movo.png", pos(76), "38… Qd2", "1:31 · 2\u00a0MOVOJ", ACCENT2,
         "Ĉu Gukeŝ trovos la solan movon?", []),
    ]
    for nomo, b, notacio, granda, kol, sub, extra in kartoj:
        mv = b.peek()
        arrows = [chess.svg.Arrow(mv.from_square, mv.to_square, color="#E8A33D")]
        arrows += [chess.svg.Arrow(chess.parse_square(a), chess.parse_square(c), color="#d9453acc") for a, c in extra]
        img, d = canvas()                                 # доска слева во всю яркость, текст — справа (просьба 7.12:
        bd = board_png(b, 1000, arrows=arrows)            # «доска почти не видна» под крупным текстом)
        img.paste(bd, (40, 40), bd)
        x0, wmax = 1100, 770
        fn = font(64, True)
        wn = d.textlength(notacio, font=fn)
        d.rounded_rectangle([x0, 90, x0 + wn + 60, 190], radius=20, fill=PANEL)
        d.text((x0 + 30, 100), notacio, font=fn, fill=ACCENT2)
        size = 170
        while True:
            fg = font(size, True)
            lines, cur = [], ""
            for w in granda.split(" "):
                t = (cur + " " + w).strip()
                if d.textlength(t, font=fg) <= wmax or not cur:
                    cur = t
                else:
                    lines.append(cur)
                    cur = w
            lines.append(cur)
            if all(d.textlength(t, font=fg) <= wmax for t in lines) and len(lines) <= 3:
                break
            size -= 6
        y = 300
        for t in lines:
            d.text((x0 + 5, y + 5), t, font=fg, fill=(0, 0, 0))
            d.text((x0, y), t, font=fg, fill=kol)
            y += int(size * 1.08)
        fs = font(50, True)
        lines, cur = [], ""
        for w in sub.split(" "):
            t = (cur + " " + w).strip()
            if d.textlength(t, font=fs) <= wmax or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        y += 30
        for t in lines:
            d.text((x0, y), t, font=fs, fill=TEXT)
            y += 66
        img.save(out / nomo)


def card_game6(out, F):
    """Партия 6: 13…Rxf3!? — первая жертва качества в матче (Синдаров, The Guardian), ссылка на ролик 6."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(6, 26)
    arrows = [chess.svg.Arrow(last.from_square, last.to_square, color="#E8A33D")]
    bp = board_png(b, 820, lastmove=last, arrows=arrows)
    img.paste(bp, (96, 150), bp)
    x = 1000
    d.text((x, 160), "Partio 6", font=font(84, True), fill=TEXT)
    d.text((x, 270), "Gukeŝ – Sindarov · 0 – 1", font=font(44), fill=MUTED)
    d.text((x, 370), "13… Rxf3!?", font=font(96, True), fill=ACCENT2)
    d.text((x, 500), "turo kontraŭ ĉevalo —", font=font(50, True), fill=TEXT)
    d.text((x, 565), "la unua kvalita ofero", font=font(50, True), fill=TEXT)
    d.text((x, 630), "en ĉi tiu matĉo", font=font(50, True), fill=TEXT)
    d.rounded_rectangle([x - 20, 760, 1850, 900], radius=18, fill=PANEL)
    d.text((x + 10, 775), "Video pri la sesa partio:", font=font(36), fill=MUTED)
    d.text((x + 10, 822), cards_07.VIDEOS[6], font=font(52, True), fill=ACCENT)
    img.save(out / "04-partio-6.png")


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 10", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la deka el 14 partioj · Sindarov gvidas 5½ : 3½", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: sep remisoj kaj du venkoj de Sindarov", font=font(66, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 11)), highlight=9, links=False, mystery=10)
    d.text((96, 830), "Sindarov 5½ : 3½ Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Videoj pri ĉiuj partioj: ĉi tiu kanalo kaj eo.chess.lipu.dev/partioj/", font=font(40),
           fill=MUTED)
    img.save(out / "02-partioj-1-9.png")


def card_openings(out, F):
    """Дебюты партий 1–10 (просьба автора 7.12): русская защита — только 4-я и 10-я; результат 10-й — «?»."""
    rows = [(1, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (2, "Gukeŝ", "Londona sistemo", "½"),
            (3, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (4, "Gukeŝ", "Rusa defendo · 3. d4", "½"),
            (5, "Sindarov", "Reĝa hinda atako", "1 – 0"), (6, "Gukeŝ", "Sicilia defendo", "0 – 1"),
            (7, "Sindarov", "Franca defendo", "½"), (8, "Gukeŝ", "Angla malfermo", "½"),
            (9, "Sindarov", "Moderna defendo", "½"), (10, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "?")]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 115), "La malfermoj de la matĉo", font=font(70, True), fill=TEXT)
    y = 228
    for n, white, op, rez in rows:
        hl = n in (4, 10)
        if hl:
            d.rounded_rectangle([86, y - 6, 1834, y + 70], radius=14, fill=PANEL, outline=ACCENT2, width=3)
        col = ACCENT2 if hl else TEXT
        f = font(42, hl)
        d.text((110, y + 6), f"{n}", font=f, fill=col)
        d.text((220, y + 6), white, font=f, fill=col if hl else MUTED)
        d.text((560, y + 6), op, font=f, fill=col)
        d.text((1700 - d.textlength(rez, font=f) / 2, y + 6), rez, font=f, fill=col)
        y += 80
    d.text((96, 1036), "kolumnoj: partio · blanke · malfermo · rezulto", font=font(28), fill=MUTED)
    img.save(out / "02b-malfermoj.png")


def card_database(out, F):
    """8.Qe2 — новый ход: в базе мастеров Lichess 0 партий (8.Qd2 1 428, 8.Bd3 84)."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(10, 15)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Nova movo", font=font(72, True), fill=TEXT)
    d.text((944, 265), "Lichess: majstraj partioj", font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in [("5. Nc3", "5 920 el 23 196", False), ("8. Qd2", "1 428", False), ("8. Bd3", "84", False),
                        ("8. Qe2", "0", True)]:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1300, y + 16), cnt, font=font(42, hl), fill=col)
        y += 112
    d.text((944, y + 20), "8. Qe2 — neniu antaŭe (TWIC: novaĵo)", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 10 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 11)), highlight=10, links=False)
    d.text((96, 830), "Sindarov 6 : 4 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Por venki necesas 7½ poentoj · restas 4 partioj", font=font(40), fill=MUTED)
    img.save(out / "06-poentaro.png")


def card_needs(out, F):
    """Сколько нужно каждому из оставшихся 4 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kion ili bezonas el la lastaj 4 partioj?", font=font(66, True), fill=TEXT)
    for x, key, name, lines in [
            (96, "sindarov", "Sindarov", [("1½", "= mondĉampiono", ACCENT)]),
            (1000, "gukesh", "Gukeŝ", [("3", "= 7 : 7, rapidaj partioj", TEXT), ("3½", "= venko", ACCENT)])]:
        d.rounded_rectangle([x - 10, 250, x + 810, 900], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 280, 260, 340)
        d.text((x + 20, 640), name, font=font(56, True), fill=TEXT)
        yy = 290
        for big, txt, col in lines:
            d.text((x + 320, yy), big, font=font(130, True), fill=col)
            d.text((x + 320, yy + 165), txt, font=font(38 if len(txt) > 20 else 44, True), fill=col)
            yy += 290
    d.text((96, 935), "Por venki en la matĉo necesas 7½ poentoj el 14.", font=font(44, True), fill=TEXT)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "07-bezonas.png")


def card_wiki(out, F):
    cards_07.WIKI = WIKI
    cards_07.card_wiki(out, F)


def card_scale(out, F=None):
    """Весы партии: оценка Sesse после каждого полухода; ошибки и жертвы подписаны."""
    ev = json.load(open(Path(out).parent / "evals.json"))[:N]
    vals = [max(-1.0, min(3.0, (e["cp"] if e["mate"] is None else 1000 * (1 if e["mate"] > 0 else -1)) / 100))
            for e in ev]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 110), "La pesilo de la partio", font=font(72, True), fill=TEXT)
    d.text((100, 200), "takso de la komputilo post ĉiu movo · supre — blanko pli bona", font=font(36), fill=MUTED)
    x0, x1, y0, y1 = 190, 1820, 300, 820          # +3 … −1
    d.rounded_rectangle([x0 - 110, y0 - 40, x1 + 40, y1 + 70], radius=18, fill=PANEL)
    X = lambda i: x0 + (x1 - x0) * i / (N - 1)
    Y = lambda v: y0 + (y1 - y0) * (3 - v) / 4
    for v in (3, 2, 1):
        d.line([(x0, Y(v)), (x1, Y(v))], fill=(52, 66, 58), width=2)
        d.text((x0 - 90, Y(v) - 24), f"+{v}", font=font(36), fill=MUTED)
    d.text((x0 - 90, Y(0) - 24), "0", font=font(36), fill=MUTED)
    for m in (10, 20, 30, 40):
        d.text((X(2 * m - 1) - 22, y1 + 14), str(m), font=font(32), fill=MUTED)
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    d.polygon([(x0, Y(0))] + pts + [(x1, Y(0))], fill=(58, 78, 66))
    d.line([(x0, Y(0)), (x1, Y(0))], fill=MUTED, width=3)
    d.line(pts, fill=TEXT, width=5, joint="curve")
    f = font(38, True)
    # (узел, подпись, цвет, смещение подписи dx, dy)
    for i, txt, col, dx, dy in ((33, "17. Ng5!", ACCENT, -190, 22), (44, "22… Rxe3!", ACCENT, -60, 72),
                                (46, "23… Qe5?", ACCENT2, -205, -24), (48, "+2,82", TEXT, -40, -66),
                                (49, "25. f4?", ACCENT2, 22, -10), (77, "39. f6!", ACCENT, -110, 22),
                                (84, "42… Kd6!", ACCENT, -150, 72)):
        x, y = pts[i]
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=PANEL, width=3)
        d.text((x + dx, y + dy), txt, font=f, fill=col)
    ly = 925
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT2)
    d.text((145, ly - 4), "Eraroj:  23… Qe5? (Sindarov)  ·  25. f4? (Gukeŝ)", font=font(40, True), fill=ACCENT2)
    ly += 62
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT)
    d.text((145, ly - 4), "Oferoj:  17. Ng5!  ·  22… Rxe3!  ·  39. f6!  ·  42… Kd6!", font=font(40, True), fill=ACCENT)
    d.text((1560, 1040), "Fonto: Sesse", font=font(28), fill=MUTED)
    img.save(out / "05-pesilo.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_teaser, card_game6, card_players, card_previous, card_openings, card_database, card_scale, card_score,
              card_needs, card_wiki):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
