"""Карточки для ролика 12 (партия 12, Gukesh – Sindarov 0–1, 33 хода, русская партия, 8.Qd5 N).

Запуск:  .venv/bin/python -I tools/cards_12.py videos/12-partio-12/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты — videos/12-partio-12/skripto.md («Kontrolendaj punktoj»), faktoj.md, partio-12.pgn (часы):
  - база мастеров Lichess: после 7.Be3 — 131 партия: 7…Be7 107, 7…Bf5 11; после 7…Bf5 — 8.Qd2 7, 8.Bb5 2,
    8.Bd3 1, 8.h3 1; 8.Qd5 — 0 (новинка по Chess.com, FIDE, ChessBase, TWIC);
  - дебюты партий 1–12 — data/wcc2026.pgn; русская партия — 4-я, 10-я, 12-я;
  - счёт после 11 партий 6 : 5, после 12 — 7 : 5; для победы 7½: Синдарову ½ из 2, Гукешу 2 из 2 → 7 : 7, рапид;
  - часы после 22-го хода: Гукеш 35:40, Синдаров 69:01; 21.g4 — 8:23, 22.Bd3 — 8:00;
  - «pesilo» (05): esploro/evals12.json — Sesse, где есть (мат → низ шкалы), иначе облако Lichess;
    0,00 с 18-го по 25-й ход, после 26.Kd2 −4,16;
  - две победы чёрных подряд (08): Chess.com — последний раз 1993 (Карпов – Тимман), в матче за единоличный
    титул — 1978 (Карпов – Корчной). ⚠ пересказ, абзац в сценарии помечен ✂.
Тизер (00a–00c): результат не называем, кто ошибся — тоже. В шрифте нет «−» и «→»: минус — «–».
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
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402
from cards_11 import wrap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 12 · 8.12.2026"
N = 67                                             # #0 … #66 — главное продолжение
cards_07.HDR = HDR
cards_07.VIDEOS.update({7: "youtu.be/JEuAHg0xZP0", 8: "youtu.be/o9x5g6aSncQ", 9: "youtu.be/GdnnqYhENz8",
                        10: "youtu.be/Xwwl8LirTe4", 11: "youtu.be/6ZxGHwHEd8w"})
cards_07.REZ.update({8: "½ – ½", 9: "½ – ½", 10: "½ – ½", 11: "0 – 1", 12: "0 – 1"})
prepare_photos = cards_08.prepare_photos


def boards_row(d, img, games, y=240, highlight=None, mystery=None):
    """Ряд мини-досок партий 1…n; для 12 досок подписи мельче."""
    w = 1728 // len(games)
    size = w - 52
    fs = 26 if len(games) <= 11 else 22
    for i, n in enumerate(games):
        x = 96 + i * w
        col = ACCENT if n == highlight else TEXT
        d.rounded_rectangle([x - 10, y, x + w - 22, y + size + 170], radius=18, fill=PANEL)
        yt = y + size + 34
        if n == mystery:
            d.rounded_rectangle([x + 10, y + 20, x + 10 + size, y + 20 + size], radius=12, outline=ACCENT2, width=4)
            q = font(int(size * 0.7), True)
            d.text((x + 10 + size / 2 - d.textlength("?", font=q) / 2, y + 20 + size * 0.08), "?", font=q, fill=ACCENT2)
            d.text((x + 12, yt), f"Partio {n}", font=font(fs, True), fill=ACCENT2)
            d.text((x + 12, yt + 40), "ĉi tiu video", font=font(fs - 4, True), fill=ACCENT2)
            continue
        b, last, plies = game(n)
        bp = board_png(b, size, lastmove=last)
        img.paste(bp, (x + 10, y + 20), bp)
        d.text((x + 12, yt), f"Partio {n}", font=font(fs, True), fill=col)
        d.text((x + 12, yt + 40), cards_07.REZ[n], font=font(fs + 2, True), fill=col)
        d.text((x + 12, yt + 82), f"{(plies + 1) // 2} movoj", font=font(fs - 4), fill=MUTED)


def pos(n, extra=()):
    """Позиция партии 12 после n полуходов (+ ходы варианта extra, SAN)."""
    g = chess.pgn.read_game(open(ROOT / "videos/12-partio-12/partio-12.pgn", encoding="utf-8"))
    b = chess.Board()
    for mv in list(g.mainline_moves())[:n]:
        b.push(mv)
    for san in extra:
        b.push_san(san)
    return b


def card_teaser(out, F):
    """Тизер: доска слева, справа — ход в плашке, фраза крупно и подпись (шаблон ролика 11)."""
    kartoj = [
        ("00a-egaleco.png", pos(50), "25… Qe6", "0,00", TEXT,
         "dudek kvin movoj — kaj la pozicio estas tute egala"),
        ("00b-unu-movo.png", pos(50), "26. ?", "0,00  ▸  –4,16", ACCENT2,
         "unu sola movo — kaj la egala pozicio fariĝas perdita"),
        ("00c-ofero.png", pos(66), "33… Qe2+!", "DAMO-OFERO!", ACCENT2,
         "Kiu perdis la senton de danĝero?"),
    ]
    for nomo, b, notacio, granda, kol, sub in kartoj:
        mv = b.peek()
        arrows = [chess.svg.Arrow(mv.from_square, mv.to_square, color="#E8A33D")]
        img, d = canvas()
        bd = board_png(b, 1000, arrows=arrows)
        img.paste(bd, (40, 40), bd)
        x0, wmax = 1100, 770
        fn = font(64, True)
        wn = d.textlength(notacio, font=fn)
        d.rounded_rectangle([x0, 90, x0 + wn + 60, 190], radius=20, fill=PANEL)
        d.text((x0 + 30, 100), notacio, font=fn, fill=ACCENT2)
        if "▸" in granda:                          # «0,00 ▸ –4,16»: две строки, между ними стрелка-треугольник
            a, c = [t.strip() for t in granda.split("▸")]
            fg = font(170, True)
            d.text((x0, 290), a, font=fg, fill=TEXT)
            ya = 290 + 190 + 30
            d.polygon([(x0 + 40, ya), (x0 + 110, ya), (x0 + 75, ya + 50)], fill=ACCENT2)
            d.text((x0 + 5, ya + 75), c, font=fg, fill=(0, 0, 0))
            d.text((x0, ya + 70), c, font=fg, fill=kol)
            y = ya + 70 + 200
        else:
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
    d.text((96, 130), "Partio 12", font=font(84, True), fill=TEXT)
    cols = [(96, "gukesh", "BLANKE", "GUKESH", "Barato", "mondĉampiono", "Elo 2710", None),
            (1000, "sindarov", "NIGRE", "SINDAROV", "Uzbekio", "defianto", "Elo 2782", "hodiaŭ 21-jara!")]
    for x, key, color, name, land, who, elo, extra in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 880], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 330, 550)
        d.text((x + 380, 310), color, font=font(40, True), fill=ACCENT)
        d.text((x + 380, 370), name, font=font(68 if len(name) > 7 else 76, True), fill=TEXT)
        d.text((x + 384, 500), land, font=font(48), fill=TEXT)
        d.text((x + 384, 570), who, font=font(44), fill=TEXT)
        d.text((x + 384, 650), elo, font=font(44), fill=MUTED)
        if extra:
            d.text((x + 384, 750), extra, font=font(46, True), fill=ACCENT2)
    d.text((96, 920), "Cologny (Ĝenevo) · la dek-dua el 14 partioj · Sindarov gvidas 6 : 5", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def card_score_before(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 11 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 13)), highlight=11, mystery=12)
    d.text((96, 640), "Sindarov 6 : 5 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "Hieraŭ Gukeŝ venkis — la unuan fojon en la matĉo", font=font(52, True), fill=ACCENT2)
    d.text((96, 870), "Por venki necesas 7½ poentoj · restas 3 partioj", font=font(40), fill=MUTED)
    img.save(out / "02-poentaro-6-5.png")


def card_openings(out, F):
    """Дебюты партий 1–12: русская партия — 4-я, 10-я, 12-я (выделены); результат 12-й — «?»."""
    rows = [(1, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (2, "Gukeŝ", "Londona sistemo", "½"),
            (3, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (4, "Gukeŝ", "Rusa defendo · 3. d4", "½"),
            (5, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c5", "1 – 0"), (6, "Gukeŝ", "Sicilia defendo", "0 – 1"),
            (7, "Sindarov", "Franca defendo", "½"), (8, "Gukeŝ", "Angla malfermo", "½"),
            (9, "Sindarov", "Moderna defendo", "½"), (10, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "½"),
            (11, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c6", "0 – 1"),
            (12, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "?")]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 110), "La malfermoj de la matĉo", font=font(68, True), fill=TEXT)
    y = 206
    for n, white, op, rez in rows:
        hl = n in (4, 10, 12)
        if hl:
            d.rounded_rectangle([86, y - 6, 1834, y + 58], radius=14, fill=PANEL, outline=ACCENT2, width=3)
        col = ACCENT2 if hl else TEXT
        f = font(38, hl)
        d.text((110, y + 4), f"{n}", font=f, fill=col)
        d.text((220, y + 4), white, font=f, fill=col if hl else MUTED)
        d.text((560, y + 4), op, font=f, fill=col)
        d.text((1700 - d.textlength(rez, font=f) / 2, y + 4), rez, font=f, fill=col)
        y += 67
    d.text((96, 1040), "kolumnoj: partio · blanke · malfermo · rezulto", font=font(28), fill=MUTED)
    img.save(out / "02b-malfermoj.png")


def card_database(out, F):
    """Две карточки: 03 — к 7…Bf5 (11 из 131), без 8.Qd5, чтобы не показать ход раньше слов;
    03b — к «neniu ludis ĝin»: позиция после 8.Qd5 и строка «8. Qd5 — 0»."""
    rows = [("7… Be7", "107 el 131", MUTED), ("7… Bf5", "11 el 131", TEXT),
            ("8. Qd2", "7 el 11", MUTED), ("8. Bb5", "2 el 11", MUTED), ("8. Qd5", "0", ACCENT2)]
    for node, name, title, n_rows, foot in ((14, "03-datumbazo.png", "Malofta movo", 4, "7… Bf5 — nur 11 el 131"),
                                            (15, "03b-datumbazo-qd5.png", "Malofta kaj nova", 5, "8. Qd5 — neniu antaŭe")):
        img, d = canvas()
        header(d, HDR)
        b, last, _ = game(12, node)
        bp = board_png(b, 760, lastmove=last)
        img.paste(bp, (96, 170), bp)
        d.text((940, 170), title, font=font(72, True), fill=TEXT)
        d.text((944, 265), "Lichess: majstraj partioj", font=font(40), fill=ACCENT)
        y = 350
        for mv, cnt, col in rows[:n_rows]:
            d.rounded_rectangle([934, y - 10, 1830, y + 76], radius=14, fill=PANEL)
            d.text((964, y + 6), mv, font=font(46, True), fill=col)
            d.text((1360, y + 12), cnt, font=font(42, col == ACCENT2), fill=col)
            y += 100
        d.text((944, y + 14), foot, font=font(40, True), fill=ACCENT2 if n_rows == 5 else TEXT)
        d.text((96, 990), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
        img.save(out / name)


def card_clock(out, F):
    """Часы после 22-го хода."""
    img, d = canvas()
    header(d, HDR)
    bp = board_png(pos(43), 760, lastmove=pos(43).peek())
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "La horloĝo", font=font(72, True), fill=TEXT)
    d.text((944, 265), "post la 22-a movo", font=font(40), fill=ACCENT)
    for i, (nomo, tempo, col) in enumerate([("Gukeŝ · blanke", "35:40", ACCENT2), ("Sindarov · nigre", "69:01", TEXT)]):
        y = 350 + i * 250
        d.rounded_rectangle([934, y, 1830, y + 220], radius=18, fill=PANEL)
        d.text((964, y + 20), nomo, font=font(40, True), fill=MUTED)
        d.text((964, y + 70), tempo, font=font(120, True), fill=col)
    d.text((944, 870), "21. g4 — 8:23  ·  22. Bd3 — 8:00", font=font(40), fill=TEXT)
    d.text((944, 940), "diferenco: pli ol duonhoro", font=font(44, True), fill=ACCENT2)
    img.save(out / "04-horlogxo.png")


def evals_line():
    """Оценка после каждого полухода (пешки, с точки зрения белых): Sesse, если есть, иначе облако; мат → ±99."""
    ev = json.load(open(ROOT / "videos/12-partio-12/esploro/evals12.json"))
    out = []
    for i in range(N):
        e = ev[str(i)]
        s = (e.get("sesse") or {}).get("score")
        if isinstance(s, list) and s[0] == "cp":
            out.append(s[1] / 100)
        elif isinstance(s, list):                  # мат по Sesse (знак у Sesse не по стороне) — здесь всегда за чёрных
            out.append(-99)
        elif isinstance(s, str) and "Score:" in s:
            out.append(float(s.split(":")[1]))
        else:
            pv = e["cloud"]["pvs"][0]
            out.append(pv["cp"] / 100 if "cp" in pv else (99 if pv["mate"] > 0 else -99))
    return out


def card_scale(out, F=None):
    lo, hi = -6.0, 1.0
    vals = [max(lo, min(hi, v)) for v in evals_line()]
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
    for m in (5, 10, 15, 20, 25, 30):
        d.text((X(2 * m - 1) - 22, y1 + 14), str(m), font=font(32), fill=MUTED)
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    d.polygon([(x0, Y(0))] + pts + [(x1, Y(0))], fill=(58, 78, 66))
    d.line([(x0, Y(0)), (x1, Y(0))], fill=MUTED, width=3)
    d.line(pts, fill=TEXT, width=5, joint="curve")
    f = font(38, True)
    # (узел, подпись, цвет, смещение подписи dx, dy)
    for i, txt, col, dx, dy in ((15, "8. Qd5", TEXT, -60, -70), (45, "23. Reg1?!", TEXT, -150, -70),
                                (49, "25. Kc1?!", TEXT, -40, -110), (51, "26. Kd2?", ACCENT2, -215, -22),
                                (66, "", ACCENT, 0, 0)):        # подпись — в легенде (зелёная точка)
        x, y = pts[i]
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=PANEL, width=3)
        if txt:
            d.text((x + dx, y + dy), txt, font=f, fill=col)
    ly = 925
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT2)
    t1 = "Eraro:  26. Kd2?  (de 0,00 al –4,16)   ·   "
    d.text((145, ly - 4), t1, font=font(40, True), fill=ACCENT2)
    xo = 145 + d.textlength(t1, font=font(40, True))
    d.ellipse([xo, ly + 8, xo + 28, ly + 36], fill=ACCENT)
    d.text((xo + 45, ly - 4), "Ofero:  33… Qe2+!", font=font(40, True), fill=ACCENT)
    ly += 62
    d.ellipse([100, ly + 8, 128, ly + 36], fill=TEXT)
    d.text((145, ly - 4), "Ĝis la 25-a movo — 0,00", font=font(40, True), fill=TEXT)
    d.text((1390, 1040), "Fontoj: Sesse, nubo de Lichess", font=font(28), fill=MUTED)
    img.save(out / "05-pesilo.png")


def card_score_after(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 12 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 13)), highlight=12)
    d.text((96, 640), "Sindarov 7 : 5 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "Por venki necesas 7½ poentoj · restas 2 partioj", font=font(40), fill=MUTED)
    img.save(out / "06-poentaro-7-5.png")


def card_needs(out, F):
    """Сколько нужно каждому из оставшихся 2 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kion ili bezonas el la lastaj 2 partioj?", font=font(66, True), fill=TEXT)
    for x, key, name, lines in [
            (96, "sindarov", "Sindarov", [("½", "= mondĉampiono", ACCENT), ("unu remiso", "sufiĉas", TEXT)]),
            (1000, "gukesh", "Gukeŝ", [("2", "= nur 7 : 7", TEXT), ("rapidaj", "partioj sabate", TEXT)])]:
        d.rounded_rectangle([x - 10, 250, x + 810, 900], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 280, 260, 340)
        d.text((x + 20, 640), name, font=font(56, True), fill=TEXT)
        (big, txt, col), (s1, s2, c2) = lines
        d.text((x + 320, 270), big, font=font(150, True), fill=col)
        d.text((x + 320, 470), txt, font=font(44, True), fill=col)
        d.text((x + 320, 600), s1, font=font(50, True), fill=c2)
        d.text((x + 320, 665), s2, font=font(44), fill=MUTED)
    d.text((96, 935), "Por venki en la matĉo necesas 7½ poentoj el 14.", font=font(44, True), fill=TEXT)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "07-bezonas.png")


def paste_box(img, path, box, x, y, w, h):
    """Фото: вырезать box (координаты оригинала) и вписать в рамку w×h со скруглением."""
    ph = Image.open(path).convert("RGB").crop(box).resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    img.paste(ph, (x, y), mask)


FACE = {"karpov": (380, 380, 1180, 1390), "timman": (80, 120, 1200, 1540), "korcxnoj": (220, 40, 1130, 1192)}


def card_black_wins(out, F):
    """Две победы чёрных подряд в матчах за звание чемпиона мира (Chess.com, проверено 10.12) — с фото участников."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Du nigraj venkoj sinsekve", font=font(72, True), fill=TEXT)
    d.text((100, 220), "en matĉo por la mondĉampioneco — antaŭe lastfoje:", font=font(38), fill=MUTED)
    for i, (jaro, mat, noto, homoj) in enumerate([("1993", "Karpov – Timman", "FIDE-matĉo", ("karpov", "timman")),
                                                  ("1978", "Karpov – Korĉnoj", "por la nedisputata titolo",
                                                   ("karpov", "korcxnoj"))]):
        x = 96 + i * 880
        d.rounded_rectangle([x - 10, 300, x + 830, 800], radius=18, fill=PANEL)
        d.text((x + 24, 320), jaro, font=font(130, True), fill=ACCENT2)
        for j, k in enumerate(homoj):
            px = x + 380 + j * 220
            paste_box(img, ROOT / "data/fotoj" / f"{k}-commons.jpg", FACE[k], px, 325, 200, 254)
            nm = {"karpov": "Karpov", "timman": "Timman", "korcxnoj": "Korĉnoj"}[k]
            f = font(30, True)
            d.text((px + 100 - d.textlength(nm, font=f) / 2, 588), nm, font=f, fill=MUTED)
        d.text((x + 30, 650), mat, font=font(54, True), fill=TEXT)
        d.text((x + 34, 728), noto, font=font(40), fill=MUTED)
    d.text((96, 850), "2026: Gukeŝ (partio 11) kaj Sindarov (partio 12)", font=font(56, True), fill=ACCENT2)
    d.text((96, 985), "Fonto: Chess.com · Fotoj (Wikimedia Commons, CC0): Rob Croes / Anefo (Karpov 1979, Timman 1989), "
                      "Hans Peters / Anefo (Korĉnoj 1978)", font=font(24), fill=MUTED)
    img.save(out / "08-nigraj-venkoj.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_teaser, card_players, card_score_before, card_openings, card_database, card_clock, card_scale,
              card_score_after, card_needs, card_black_wins):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
