"""Карточки для ролика 11 (партия 11, Sindarov – Gukesh 0–1, 68 ходов, королевско-индийская атака, 7.Qe1).

Запуск:  .venv/bin/python -I tools/cards_11.py videos/11-partio-11/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты — videos/11-partio-11/skripto.md («Kontrolendaj punktoj») и faktoj.md:
  - база мастеров Lichess (esploro/masters.json): после 5…Nbd7 — 166 партий: 6.Nbd2 78, 6.c4 40, 6.Nh4 32,
    6.Nc3 4; после 6…h6 позиция была 2 раза (7.Nd4 1, 7.Nd2 1), 7.Qe1 — 0;
  - дебюты партий 1–11 — data/wcc2026.pgn; 1.Nf3 у Синдарова — в 5-й и 11-й;
  - счёт после 10 партий 6 : 4, после 11 — 6 : 5; для победы 7½: Синдарову 1½ из 3, Гукешу 2 (7 : 7 → рапид)
    или 2½;
  - «pesilo» (05): evals.json[0:137] — Sesse (живой снимок 111–136 + архив esploro/sesse-historio.json, 121 позиция;
    мат/таблицы → «mato»), дыры (полуходы 9, 83, 95–96, 101–110, 118, 124) — облако Lichess;
    0,00 до 53…Kd7, после 54.Rc4?? −4,87;
  - «klubo» (08): потеряли титул, не выиграв ни одной партии матча — Ласкер 1921 (Капабланка, +0 −4 =10),
    Каспаров 2000 (Крамник, +0 −2 =13), Ананд 2013 (Карлсен, +0 −3 =7) — по World Chess.
Тизер (00a–00c): результат не называем, кто ошибся в 54-м — тоже.
Каждая карточка — своя функция; поправить одну = поменять функцию и запустить скрипт снова (все PNG быстро).
"""
import json
import sys
from pathlib import Path

import chess
import chess.pgn
import chess.svg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards_07  # noqa: E402
import cards_08  # noqa: E402
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 11 · 7.12.2026"
N = 137                                            # #0 … #136 — главное продолжение
cards_07.HDR = HDR
cards_07.VIDEOS.update({7: "youtu.be/JEuAHg0xZP0", 8: "youtu.be/o9x5g6aSncQ", 9: "youtu.be/GdnnqYhENz8",
                        10: "youtu.be/Xwwl8LirTe4"})
cards_07.REZ.update({8: "½ – ½", 9: "½ – ½", 10: "½ – ½", 11: "0 – 1"})


def boards_row(d, img, games, y=240, highlight=None, mystery=None):
    """Как cards_07.boards_row, но для 11 досок: шрифты подписей мельче (иначе «Partio 10» налезает на соседа)."""
    w = 1728 // len(games)
    size = w - 52
    for i, n in enumerate(games):
        x = 96 + i * w
        col = ACCENT if n == highlight else TEXT
        d.rounded_rectangle([x - 10, y, x + w - 22, y + size + 170], radius=18, fill=PANEL)
        yt = y + size + 34
        if n == mystery:
            d.rounded_rectangle([x + 10, y + 20, x + 10 + size, y + 20 + size], radius=12, outline=ACCENT2, width=4)
            q = font(int(size * 0.7), True)
            d.text((x + 10 + size / 2 - d.textlength("?", font=q) / 2, y + 20 + size * 0.08), "?", font=q, fill=ACCENT2)
            d.text((x + 12, yt), f"Partio {n}", font=font(26, True), fill=ACCENT2)
            d.text((x + 12, yt + 40), "ĉi tiu video", font=font(22, True), fill=ACCENT2)
            continue
        b, last, plies = game(n)
        bp = board_png(b, size, lastmove=last)
        img.paste(bp, (x + 10, y + 20), bp)
        d.text((x + 12, yt), f"Partio {n}", font=font(26, True), fill=col)
        d.text((x + 12, yt + 40), cards_07.REZ[n], font=font(28, True), fill=col)
        d.text((x + 12, yt + 82), f"{(plies + 1) // 2} movoj", font=font(22), fill=MUTED)
prepare_photos = cards_08.prepare_photos


def pos(n, extra=()):
    """Позиция партии 11 после n полуходов (+ ходы варианта extra, SAN)."""
    g = chess.pgn.read_game(open(ROOT / "videos/11-partio-11/partio-11.pgn", encoding="utf-8"))
    b = chess.Board()
    for mv in list(g.mainline_moves())[:n]:
        b.push(mv)
    for san in extra:
        b.push_san(san)
    return b


def wrap(d, text, fnt, wmax):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= wmax or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def card_teaser(out, F):
    """Тизер: доска слева во всю яркость, справа — ход в плашке, фраза крупно и подпись (как в ролике 10)."""
    kartoj = [
        ("00a-remiso.png", pos(22), "11… g5!?", "REMISO = MALVENKO?", ACCENT2,
         "6 : 4 por Sindarov · restas 4 partioj · Gukeŝ ankoraŭ sen venko", []),
        ("00b-ripetado.png", pos(123), "62. Rd4+", "3× LI RIFUZAS REMISON", ACCENT2,
         "49… e4  ·  53… Kd7  ·  62… Ke5", []),
        ("00c-14-sekundoj.png", pos(106), "54. ?", "14 SEKUNDOJ", ACCENT2,
         "unu movo decidas la plej longan partion de la matĉo", []),
    ]
    for nomo, b, notacio, granda, kol, sub, extra in kartoj:
        mv = b.peek()
        arrows = [chess.svg.Arrow(mv.from_square, mv.to_square, color="#E8A33D")]
        arrows += [chess.svg.Arrow(chess.parse_square(a), chess.parse_square(c), color="#d9453acc") for a, c in extra]
        img, d = canvas()
        bd = board_png(b, 1000, arrows=arrows)
        img.paste(bd, (40, 40), bd)
        x0, wmax = 1100, 770
        fn = font(64, True)
        wn = d.textlength(notacio, font=fn)
        d.rounded_rectangle([x0, 90, x0 + wn + 60, 190], radius=20, fill=PANEL)
        d.text((x0 + 30, 100), notacio, font=fn, fill=ACCENT2)
        size = 170
        while True:
            fg = font(size, True)
            lines = wrap(d, granda, fg, wmax)
            if all(d.textlength(t, font=fg) <= wmax for t in lines) and len(lines) <= 3:
                break
            size -= 6
        y = 300
        for t in lines:
            d.text((x0 + 5, y + 5), t, font=fg, fill=(0, 0, 0))
            d.text((x0, y), t, font=fg, fill=kol)
            y += int(size * 1.08)
        fs = font(50, True)
        y += 30
        for t in wrap(d, sub, fs, wmax):
            d.text((x0, y), t, font=fs, fill=TEXT)
            y += 66
        img.save(out / nomo)


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 11", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la dek-unua el 14 partioj · Sindarov gvidas 6 : 4", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: ok remisoj kaj du venkoj de Sindarov", font=font(66, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 12)), highlight=10, mystery=11)
    d.text((96, 640), "Sindarov 6 : 4 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "Gukeŝ — ankoraŭ sen eĉ unu venko", font=font(52, True), fill=ACCENT2)
    d.text((96, 990), "Videoj pri ĉiuj partioj: ĉi tiu kanalo kaj eo.chess.lipu.dev/partioj/", font=font(40),
           fill=MUTED)
    img.save(out / "02-partioj-1-10.png")


def card_openings(out, F):
    """Дебюты партий 1–11: 1.Nf3 у Синдарова — в 5-й (победа) и 11-й; результат 11-й — «?»."""
    rows = [(1, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (2, "Gukeŝ", "Londona sistemo", "½"),
            (3, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (4, "Gukeŝ", "Rusa defendo · 3. d4", "½"),
            (5, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c5", "1 – 0"), (6, "Gukeŝ", "Sicilia defendo", "0 – 1"),
            (7, "Sindarov", "Franca defendo", "½"), (8, "Gukeŝ", "Angla malfermo", "½"),
            (9, "Sindarov", "Moderna defendo", "½"), (10, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "½"),
            (11, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c6", "?")]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 110), "La malfermoj de la matĉo", font=font(68, True), fill=TEXT)
    y = 214
    for n, white, op, rez in rows:
        hl = n in (5, 11)
        if hl:
            d.rounded_rectangle([86, y - 6, 1834, y + 64], radius=14, fill=PANEL, outline=ACCENT2, width=3)
        col = ACCENT2 if hl else TEXT
        f = font(40, hl)
        d.text((110, y + 6), f"{n}", font=f, fill=col)
        d.text((220, y + 6), white, font=f, fill=col if hl else MUTED)
        d.text((560, y + 6), op, font=f, fill=col)
        d.text((1700 - d.textlength(rez, font=f) / 2, y + 6), rez, font=f, fill=col)
        y += 74
    d.text((96, 1040), "kolumnoj: partio · blanke · malfermo · rezulto", font=font(28), fill=MUTED)
    img.save(out / "02b-malfermoj.png")


def card_database(out, F):
    """7.Qe1 — новый ход: в базе мастеров Lichess 0 партий; 6.Nc3 — 4 из 166."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(11, 13)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Nova movo", font=font(72, True), fill=TEXT)
    d.text((944, 265), "Lichess: majstraj partioj", font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in [("6. Nbd2", "78 el 166", False), ("6. Nc3", "4 el 166", False), ("7. Nd4 / Nd2", "1 / 1", False),
                        ("7. Qe1", "0", True)]:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1360, y + 16), cnt, font=font(42, hl), fill=col)
        y += 112
    d.text((944, y + 20), "7. Qe1 — neniu antaŭe", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_scale(out, F=None):
    """Весы партии: оценка после каждого полухода (облако Lichess, с 111-го — Sesse); мат → низ шкалы."""
    ev = json.load(open(Path(out).parent / "evals.json"))[:N]
    lo, hi = -6.0, 1.0
    vals = [max(lo, min(hi, (e["cp"] / 100) if e["mate"] is None else (hi if e["mate"] > 0 else lo))) for e in ev]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 110), "La pesilo de la partio", font=font(72, True), fill=TEXT)
    d.text((100, 200), "takso de la komputilo post ĉiu movo · malsupre — nigro pli bona", font=font(36), fill=MUTED)
    x0, x1, y0, y1 = 190, 1820, 300, 820
    d.rounded_rectangle([x0 - 110, y0 - 40, x1 + 40, y1 + 70], radius=18, fill=PANEL)
    X = lambda i: x0 + (x1 - x0) * i / (N - 1)  # noqa: E731
    Y = lambda v: y0 + (y1 - y0) * (hi - v) / (hi - lo)  # noqa: E731
    for v in (-1, -2, -3, -4, -5):
        d.line([(x0, Y(v)), (x1, Y(v))], fill=(52, 66, 58), width=2)
        d.text((x0 - 90, Y(v) - 24), f"–{-v}", font=font(36), fill=MUTED)
    d.text((x0 - 90, Y(0) - 24), "0", font=font(36), fill=MUTED)
    d.text((x0 - 100, Y(lo) - 24), "mato", font=font(30, True), fill=MUTED)
    for m in (10, 20, 30, 40, 50, 60):
        d.text((X(2 * m - 1) - 22, y1 + 14), str(m), font=font(32), fill=MUTED)
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    d.polygon([(x0, Y(0))] + pts + [(x1, Y(0))], fill=(58, 78, 66))
    d.line([(x0, Y(0)), (x1, Y(0))], fill=MUTED, width=3)
    d.line(pts, fill=TEXT, width=5, joint="curve")
    f = font(38, True)
    # (узел, подпись, цвет, смещение подписи dx, dy)
    for i, txt, col, dx, dy in ((22, "11… g5!?", TEXT, -80, -66), (65, "33. d5!", ACCENT, -70, -66),
                                (98, "49… e4", TEXT, -70, 30), (106, "53… Kd7", TEXT, -30, -66),
                                (107, "54. Rc4??", ACCENT2, -240, -40), (124, "62… Ke5", TEXT, -70, -72)):
        x, y = pts[i]
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=PANEL, width=3)
        d.text((x + dx, y + dy), txt, font=f, fill=col)
    ly = 925
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT2)
    d.text((145, ly - 4), "Eraro:  54. Rc4?? (Sindarov, 14 sekundoj)   ·   ", font=font(40, True), fill=ACCENT2)
    xo = 145 + d.textlength("Eraro:  54. Rc4?? (Sindarov, 14 sekundoj)   ·   ", font=font(40, True))
    d.ellipse([xo, ly + 8, xo + 28, ly + 36], fill=ACCENT)
    d.text((xo + 45, ly - 4), "Ofero:  33. d5!", font=font(40, True), fill=ACCENT)
    ly += 62
    d.ellipse([100, ly + 8, 128, ly + 36], fill=TEXT)
    d.text((145, ly - 4), "Gukeŝ evitas ripetadon:  49… e4  ·  53… Kd7  ·  62… Ke5", font=font(40, True), fill=TEXT)
    d.text((1390, 1040), "Fontoj: Sesse, nubo de Lichess", font=font(28), fill=MUTED)
    img.save(out / "05-pesilo.png")


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 11 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 12)), highlight=11)
    d.text((96, 640), "Sindarov 6 : 5 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "Por venki necesas 7½ poentoj · restas 3 partioj", font=font(40), fill=MUTED)
    img.save(out / "06-poentaro.png")


def card_needs(out, F):
    """Сколько нужно каждому из оставшихся 3 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kion ili bezonas el la lastaj 3 partioj?", font=font(66, True), fill=TEXT)
    for x, key, name, lines in [
            (96, "sindarov", "Sindarov", [("1½", "= mondĉampiono", ACCENT)]),
            (1000, "gukesh", "Gukeŝ", [("2", "= 7 : 7, rapidaj partioj", TEXT), ("2½", "= venko", ACCENT)])]:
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


def card_club(out, F):
    """«Клуб»: чемпионы, потерявшие титул без единой победы в матче (World Chess)."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Perdis la titolon sen eĉ unu venko", font=font(72, True), fill=TEXT)
    d.text((100, 220), "mondĉampionoj, kiuj ne venkis eĉ unu partion en la matĉo", font=font(38), fill=MUTED)
    for i, (jaro, nomo, kontraŭ, rez) in enumerate([("1921", "Emanuel Lasker", "kontraŭ Capablanca", "0 venkoj · 4 malvenkoj"),
                                                   ("2000", "Garri Kasparov", "kontraŭ Kramnik", "0 venkoj · 2 malvenkoj"),
                                                   ("2013", "Viswanathan Anand", "kontraŭ Carlsen", "0 venkoj · 3 malvenkoj")]):
        x = 96 + i * 584
        d.rounded_rectangle([x - 10, 320, x + 554, 820], radius=18, fill=PANEL)
        d.text((x + 20, 350), jaro, font=font(130, True), fill=ACCENT2)
        d.text((x + 24, 530), nomo, font=font(44 if len(nomo) > 15 else 50, True), fill=TEXT)
        d.text((x + 24, 610), kontraŭ, font=font(40), fill=TEXT)
        d.text((x + 24, 700), rez, font=font(34), fill=MUTED)
    d.text((96, 880), "Gukeŝ post 10 partioj: 0 venkoj · 2 malvenkoj", font=font(56, True), fill=ACCENT2)
    d.text((96, 1000), "Fonto: World Chess", font=font(28), fill=MUTED)
    img.save(out / "08-klubo.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_teaser, card_players, card_previous, card_openings, card_database, card_scale, card_score,
              card_needs, card_club):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
