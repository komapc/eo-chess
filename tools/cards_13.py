"""Карточки для ролика 13 (партия 13, Sindarov – Gukesh ½–½, 69 ходов, Алапин; Синдаров — чемпион мира 7½ : 5½).

Запуск:  .venv/bin/python -I tools/cards_13.py videos/13-partio-13/bildoj
Фото — bildoj/fotoj/*.jpg (копии из ролика 06, авторы и лицензии — fotoj.json).
Факты — videos/13-partio-13/skripto.md («Kontrolendaj punktoj»), faktoj.md, partio-*.pgn (часы), esploro/masters.json:
  - самые долгие раздумья матча (часы всех 13 партий; +30 мин после 40-го хода, +30 с с 41-го): 28…g6 39:48 (п. 13),
    17…Bb4 36:14 (п. 1), 13…Nd5 32:45 (п. 5), 19…O-O 29:57 (п. 11), 16.f3 29:29 (п. 2) — все пять у Гукеша;
  - база мастеров Lichess после 8.cxd4: 2423 партии — 8…dxe5 1778, 8…Bd7 432, 8…d5 139, 8…a6 39;
  - часы после 39-го хода: Синдаров 7:46, Гукеш 5:29;
  - 2026: Синдаров — 4 поражения из 60+ классических партий (его слова на пресс-конференции, базой не проверено).
Тизер (00a–00c): результат не называем, кто ошибся — тоже. В шрифте нет «−» и «→»: минус — «–».
Каждая карточка — своя функция; поправить одну = поменять функцию и запустить скрипт снова (все PNG быстро).
"""
import sys
from pathlib import Path

import chess
import chess.pgn
import chess.svg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards_07  # noqa: E402
import cards_08  # noqa: E402
import cards_12  # noqa: E402
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_11 import wrap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 13 · 10.12.2026"
cards_07.HDR = HDR
cards_07.REZ.update({12: "0 – 1", 13: "½ – ½"})
prepare_photos = cards_08.prepare_photos
boards_row = cards_12.boards_row


def pos(n, extra=()):
    """Позиция партии 13 после n полуходов (+ ходы варианта extra, SAN)."""
    g = chess.pgn.read_game(open(ROOT / "videos/13-partio-13/partio-13.pgn", encoding="utf-8"))
    b = chess.Board()
    for mv in list(g.mainline_moves())[:n]:
        b.push(mv)
    for san in extra:
        b.push_san(san)
    return b


def card_teaser(out, F):
    """Тизер: доска слева, справа — ход в плашке, фраза крупно и подпись (шаблон роликов 11–12)."""
    kartoj = [
        ("00a-pensado.png", pos(55), "28… ?", "39:48", ACCENT2,
         "por unu sola movo — la plej longa pensado en la tuta matĉo"),
        ("00b-solaj.png", pos(83), "42. Qe2", "~15", ACCENT2,
         "solaj movoj sinsekve — unu eraro, kaj la partio estas perdita"),
        ("00c-kuriero.png", pos(111), "56… ?", "1 KURIERO", ACCENT2,
         "kiu povis ŝanĝi ĉion"),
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
        size = 190
        while True:
            fg = font(size, True)
            lines = wrap(d, granda, fg, wmax)
            if all(d.textlength(t, font=fg) <= wmax for t in lines) and len(lines) <= 2:
                break
            size -= 6
        y = 300
        for t in lines:
            d.text((x0 + 5, y + 5), t, font=fg, fill=(0, 0, 0))
            d.text((x0, y), t, font=fg, fill=kol)
            y += int(size * 1.08)
        fs = font(50, True)
        y += 40
        for t in wrap(d, sub, fs, wmax):
            d.text((x0, y), t, font=fs, fill=TEXT)
            y += 66
        img.save(out / nomo)


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 13", font=font(84, True), fill=TEXT)
    cols = [(96, "sindarov", "BLANKE", "SINDAROV", "Uzbekio", "defianto", "Elo 2782", "sufiĉas remiso"),
            (1000, "gukesh", "NIGRE", "GUKESH", "Barato", "mondĉampiono", "Elo 2710", "devas venki")]
    for x, key, color, name, land, who, elo, extra in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 880], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 330, 550)
        d.text((x + 380, 310), color, font=font(40, True), fill=ACCENT)
        d.text((x + 380, 370), name, font=font(68 if len(name) > 7 else 76, True), fill=TEXT)
        d.text((x + 384, 500), land, font=font(48), fill=TEXT)
        d.text((x + 384, 570), who, font=font(44), fill=TEXT)
        d.text((x + 384, 650), elo, font=font(44), fill=MUTED)
        d.text((x + 384, 750), extra, font=font(46, True), fill=ACCENT2)
    d.text((96, 920), "Cologny (Ĝenevo) · la dek-tria el 14 partioj · Sindarov gvidas 7 : 5", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def card_score_before(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 12 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 14)), highlight=12, mystery=13)
    d.text((96, 640), "Sindarov 7 : 5 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "Al Sindarov sufiĉas unu remiso", font=font(52, True), fill=ACCENT2)
    d.text((96, 870), "Por venki necesas 7½ poentoj · restas 2 partioj", font=font(40), fill=MUTED)
    img.save(out / "02-poentaro-7-5.png")


def card_openings(out, F):
    """Дебюты партий 1–13: сицилианская — 6-я (победа Синдарова чёрными) и 13-я (первая у Гукеша); результат 13-й — «?»."""
    rows = [(1, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (2, "Gukeŝ", "Londona sistemo", "½"),
            (3, "Sindarov", "Hispana malfermo · berlina defendo", "½"), (4, "Gukeŝ", "Rusa defendo · 3. d4", "½"),
            (5, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c5", "1 – 0"), (6, "Gukeŝ", "Sicilia defendo", "0 – 1"),
            (7, "Sindarov", "Franca defendo", "½"), (8, "Gukeŝ", "Angla malfermo", "½"),
            (9, "Sindarov", "Moderna defendo", "½"), (10, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "½"),
            (11, "Sindarov", "Reĝa hinda atako · 1. Nf3, 3… c6", "0 – 1"),
            (12, "Gukeŝ", "Rusa defendo · 3. Nxe5, 5. Nc3", "0 – 1"),
            (13, "Sindarov", "Sicilia defendo · Alapin (2. c3)", "?")]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 105), "La malfermoj de la matĉo", font=font(64, True), fill=TEXT)
    y = 196
    for n, white, op, rez in rows:
        hl = n in (6, 13)
        if hl:
            d.rounded_rectangle([86, y - 6, 1834, y + 54], radius=14, fill=PANEL, outline=ACCENT2, width=3)
        col = ACCENT2 if hl else TEXT
        f = font(36, hl)
        d.text((110, y + 4), f"{n}", font=f, fill=col)
        d.text((220, y + 4), white, font=f, fill=col if hl else MUTED)
        d.text((560, y + 4), op, font=f, fill=col)
        d.text((1700 - d.textlength(rez, font=f) / 2, y + 4), rez, font=f, fill=col)
        y += 63
    d.text((96, 1040), "kolumnoj: partio · blanke · malfermo · rezulto", font=font(28), fill=MUTED)
    img.save(out / "02b-malfermoj.png")


def card_database(out, F):
    """8…a6: 39 из 2423 (база мастеров Lichess, после 8.cxd4)."""
    rows = [("8… dxe5", "1778", MUTED), ("8… Bd7", "432", MUTED), ("8… d5", "139", MUTED), ("8… a6", "39", ACCENT2)]
    img, d = canvas()
    header(d, HDR)
    b = pos(16)
    bp = board_png(b, 880, lastmove=b.peek())   # как доска в video_partio.py (BOARD, BX, BY): не прыгает
    img.paste(bp, (180, 150), bp)
    d.text((1110, 150), "Malofta movo", font=font(72, True), fill=TEXT)
    d.text((1114, 240), "Lichess: majstraj partioj post 8. cxd4", font=font(40), fill=ACCENT)
    y = 350
    for mv, cnt, col in rows:
        d.rounded_rectangle([1100, y - 10, 1880, y + 76], radius=14, fill=PANEL)
        d.text((1124, y + 6), mv, font=font(46, True), fill=col)
        d.text((1440, y + 12), f"{cnt} el 2423", font=font(42, col == ACCENT2), fill=col)
        y += 100
    d.text((1114, y + 14), "8… a6 — nur 39 partioj", font=font(40, True), fill=ACCENT2)
    d.text((1114, 1040), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_thinks(out, F):
    """Самые долгие раздумья матча — все пять у Гукеша; 28…g6 сверху."""
    rows = [("39:48", "28… g6", "partio 13", ACCENT2), ("36:14", "17… Bb4", "partio 1", TEXT),
            ("32:45", "13… Nd5", "partio 5", TEXT), ("29:57", "19… O-O", "partio 11", TEXT),
            ("29:29", "16. f3", "partio 2", TEXT)]
    img, d = canvas()
    header(d, HDR)
    b = pos(56)
    bp = board_png(b, 880, lastmove=b.peek())   # как доска в video_partio.py (BOARD, BX, BY): не прыгает
    img.paste(bp, (180, 150), bp)
    d.text((1110, 150), "La plej longaj pensadoj", font=font(56, True), fill=TEXT)
    d.text((1114, 236), "en la tuta matĉo — ĉiuj de Gukeŝ", font=font(40), fill=ACCENT)
    y = 340
    for t, mv, p, col in rows:
        d.rounded_rectangle([1100, y - 10, 1880, y + 86], radius=14, fill=PANEL)
        d.text((1124, y), t, font=font(64 if col == ACCENT2 else 52, True), fill=col)
        d.text((1340, y + 14), mv, font=font(44, True), fill=col)
        d.text((1640, y + 18), p, font=font(38), fill=MUTED)
        y += 110
    d.text((1114, 1040), "Fonto: horloĝoj de la elsendo (Lichess)", font=font(28), fill=MUTED)
    img.save(out / "05-pensado.png")


def card_clock(out, F):
    """Часы после 39-го хода."""
    img, d = canvas()
    header(d, HDR)
    b = pos(78)
    bp = board_png(b, 880, lastmove=b.peek())   # как доска в video_partio.py (BOARD, BX, BY): не прыгает
    img.paste(bp, (180, 150), bp)
    d.text((1110, 150), "La horloĝo", font=font(72, True), fill=TEXT)
    d.text((1114, 240), "post la 39-a movo", font=font(40), fill=ACCENT)
    for i, (nomo, tempo, col) in enumerate([("Sindarov · blanke", "7:46", TEXT), ("Gukeŝ · nigre", "5:29", ACCENT2)]):
        y = 350 + i * 250
        d.rounded_rectangle([1100, y, 1880, y + 220], radius=18, fill=PANEL)
        d.text((1124, y + 20), nomo, font=font(40, True), fill=MUTED)
        d.text((1124, y + 70), tempo, font=font(120, True), fill=col)
    d.text((1114, 870), "post la 40-a movo: + 30 minutoj", font=font(44, True), fill=ACCENT2)
    d.text((1114, 940), "28… g6 — 39:48", font=font(40), fill=TEXT)
    img.save(out / "06-horlogxo-39.png")


def card_score_final(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 13 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, tuple(range(1, 14)), highlight=13)
    d.text((96, 640), "Sindarov 7½ : 5½ Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 780), "La 14-a partio ne plu necesas", font=font(52, True), fill=ACCENT2)
    d.text((96, 870), "Por venki necesis 7½ poentoj", font=font(40), fill=MUTED)
    img.save(out / "09-poentaro-fina.png")


def card_champion(out, F):
    img, d = canvas()
    header(d, HDR)
    F.paste(img, "sindarov", 96, 150, 620, 820)
    x = 790
    d.text((x, 130), "19", font=font(300, True), fill=ACCENT2)
    d.text((x + 8, 470), "la 19-a mondĉampiono de ŝako", font=font(60, True), fill=TEXT)
    d.text((x + 8, 570), "Javokhir Sindarov · Uzbekio", font=font(50), fill=TEXT)
    d.text((x + 8, 680), "21 jaroj — la dua plej juna", font=font(48, True), fill=ACCENT)
    d.text((x + 8, 745), "post Gukeŝ (18 jaroj, 2024)", font=font(44), fill=MUTED)
    d.text((x + 8, 850), "la unua nediskutebla mondĉampiono el Uzbekio", font=font(40), fill=TEXT)
    F.credit(d, ["sindarov"])
    img.save(out / "10-cxampiono.png")


def card_year(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Sindarov en 2026", font=font(72, True), fill=TEXT)
    d.rounded_rectangle([86, 250, 1834, 760], radius=18, fill=PANEL)
    d.text((140, 270), "4", font=font(380, True), fill=ACCENT2)
    d.text((520, 330), "malvenkoj", font=font(84, True), fill=TEXT)
    d.text((520, 450), "el pli ol 60 klasikaj partioj", font=font(60), fill=TEXT)
    d.text((96, 820), "„Ĉi tiu jaro estas mia plej bona jaro en ŝako.“", font=font(56, True), fill=ACCENT)
    d.text((96, 990), "Fonto: Sindarov, gazetara konferenco de FIDE, 10.12.2026", font=font(28), fill=MUTED)
    img.save(out / "11-2026.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_teaser, card_players, card_score_before, card_openings, card_database, card_thinks, card_clock,
              card_score_final, card_champion, card_year):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
