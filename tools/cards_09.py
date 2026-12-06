"""Карточки для ролика 09 (партия 9, Sindarov – Gukesh ½–½, современная защита 1.e4 g6).

Запуск:  .venv/bin/python -I tools/cards_09.py videos/09-partio-9/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты (источники — videos/09-partio-9/skripto.md, «Kontrolendaj punktoj», и faktoj.md):
  - база мастеров Lichess (esploro/masters.json): 3…a6 — 244 из 6 928 партий после 1.e4 g6 2.d4 d6 3.Nc3;
    8.g4 — 11 из 98; 10.a3 — 0 из 8 (10.Ng3 3, 10.dxc5 3, 10.h5 1, 10.O-O-O 1). «Новинкой» 10.a3 НЕ называть:
    позиция после 10…Ngf6 была в Alanic – Stany, Liffre 2015 (TWIC, Монокруссос); настоящая новинка — 11.Rh3;
  - часы — PGN трансляции (partio-9.pgn, %clk): 10…Ngf6 25:56, 11.Rh3 21:53, 11…Nb6 17:58;
  - счёт после 9 партий 5½ : 3½; для победы нужно 7½: Синдарову 2 из 5, Гукешу 3½ (7 : 7 → рапид 12.12) или 4;
  - «pesilo» (08): оценки Sesse по ходам партии — evals.json[0:82] (дальше — узлы вариантов). Три ошибки Гукеша
    (21…fxg6 +3,30, 24…Ra5 +2,77, 27…Nxd2+ +2,31) и три хода Синдарова, отдавших перевес
    (24.Nf1 +0,66, 25.Bd2 0,00, 32.e5 +0,35). В партии чёрные ни разу не стояли лучше (минимум −0,07).
"""
import json

import chess.pgn
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards_07  # noqa: E402
import cards_08  # noqa: E402
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, W, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 9 · 4.12.2026"
cards_07.HDR = HDR
cards_07.VIDEOS[7] = "youtu.be/JEuAHg0xZP0"
cards_07.VIDEOS[8] = "youtu.be/o9x5g6aSncQ"
cards_07.REZ[8] = "½ – ½"
cards_07.REZ[9] = "½ – ½"
boards_row = cards_07.boards_row
prepare_photos = cards_08.prepare_photos


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 9", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la naŭa el 14 partioj · Sindarov gvidas 5 : 3", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: ses remisoj kaj du venkoj de Sindarov", font=font(66, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7, 8, 9), highlight=8, links=False, mystery=9)
    d.text((96, 830), "Sindarov 5 : 3 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Videoj pri ĉiuj partioj: ĉi tiu kanalo kaj eo.chess.lipu.dev/partioj/", font=font(40),
           fill=MUTED)
    img.save(out / "02-partioj-1-8.png")


def card_database(out, F):
    """Как редко играли этот путь: 3…a6, 8.g4 и 10.a3 (база мастеров Lichess)."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(9, 19)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Rara vojo", font=font(72, True), fill=TEXT)
    d.text((944, 265), "Lichess: majstraj partioj", font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in [("3… a6", "244 el 6 928", False), ("8. g4", "11 el 98", False),
                        ("10. a3", "0 el 8", True)]:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1300, y + 16), cnt, font=font(42, hl), fill=col)
        y += 112
    d.text((944, y + 20), "antaŭe ĉi tie: 10. Ng3, 10. dxc5, 10. h5, 10. O-O-O", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_clocks(out, F):
    """Три долгих раздумья в дебюте: 10…Ngf6, 11.Rh3, 11…Nb6."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Longaj pensadoj", font=font(80, True), fill=TEXT)
    rows = [("gukesh", "10… Ngf6", "25:56", "la plej longa en la partio"),
            ("sindarov", "11. Rh3", "21:53", "„ridinda trovaĵo“ (Robert Hess)"),
            ("gukesh", "11… Nb6", "17:58", "poste logika estus 12. g5!")]
    y = 250
    for key, mv, t, note in rows:
        d.rounded_rectangle([86, y, 1834, y + 210], radius=18, fill=PANEL)
        F.paste(img, key, 106, y + 15, 180, 180)
        d.text((330, y + 30), mv, font=font(64, True), fill=TEXT)
        d.text((330, y + 120), note, font=font(40), fill=ACCENT)
        d.text((1400, y + 50), t, font=font(84, True), fill=ACCENT2)
        y += 240
    d.text((96, 975), "Fonto: horloĝoj de la elsendo (Lichess) · Chess.com · nubo de Lichess", font=font(28),
           fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "04-horlogxo.png")


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 9 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7, 8, 9), highlight=9, links=False)
    d.text((96, 830), "Sindarov 5½ : 3½ Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Por venki necesas 7½ poentoj · restas 5 partioj", font=font(40), fill=MUTED)
    img.save(out / "06-poentaro.png")


def card_needs(out, F):
    """Сколько нужно каждому из оставшихся 5 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kion ili bezonas el la lastaj 5 partioj?", font=font(66, True), fill=TEXT)
    for x, key, name, lines in [
            (96, "sindarov", "Sindarov", [("2", "= mondĉampiono", ACCENT)]),
            (1000, "gukesh", "Gukeŝ", [("3½", "= 7 : 7, rapidaj partioj", TEXT), ("4", "= venko", ACCENT)])]:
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


def card_scale(out, F):
    """Весы партии: оценка Sesse после каждого полухода, три ошибки Гукеша и три «возврата» Синдарова."""
    ev = json.load(open(Path(out).parent / "evals.json"))[:82]
    vals = [max(-1.0, min(5.0, (e["cp"] if e["mate"] is None else 1000 * (1 if e["mate"] > 0 else -1)) / 100))
            for e in ev]
    img, d = canvas()
    header(d, HDR)
    d.text((96, 110), "La pesilo de la partio", font=font(72, True), fill=TEXT)
    d.text((100, 200), "takso de la komputilo post ĉiu movo · supre — blanko pli bona", font=font(36), fill=MUTED)
    x0, x1, y0, y1 = 190, 1820, 280, 820          # +5 … −1
    d.rounded_rectangle([x0 - 110, y0 - 30, x1 + 40, y1 + 70], radius=18, fill=PANEL)
    X = lambda i: x0 + (x1 - x0) * i / (len(vals) - 1)
    Y = lambda v: y0 + (y1 - y0) * (5 - v) / 6
    for v in (4, 2):
        d.line([(x0, Y(v)), (x1, Y(v))], fill=(52, 66, 58), width=2)
        d.text((x0 - 90, Y(v) - 24), f"+{v}", font=font(36), fill=MUTED)
    d.text((x0 - 90, Y(0) - 24), "0", font=font(36), fill=MUTED)
    for m in (10, 20, 30, 40):
        d.text((X(2 * m - 1) - 22, y1 + 14), str(m), font=font(32), fill=MUTED)
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    d.polygon([(x0, Y(0))] + pts + [(x1, Y(0))], fill=(58, 78, 66))
    d.line([(x0, Y(0)), (x1, Y(0))], fill=MUTED, width=3)
    d.line(pts, fill=TEXT, width=5, joint="curve")
    gukesh, sindarov = (42, 48, 54), (47, 49, 63)
    for n, (a, b) in enumerate(zip(gukesh, sindarov), 1):
        for i, col, dy in ((a, ACCENT2, -62), (b, ACCENT, 18)):
            x, y = pts[i]
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=PANEL, width=3)
            dx = -46 if i == 47 else -12            # 24.Nf1: подпись левее, иначе ложится на линию
            d.text((x + dx, y + (dy if i != 47 else -26)), str(n), font=font(40, True), fill=col)
    ly = 925
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT2)
    d.text((145, ly - 4), "Eraroj de Gukeŝ:  1  21… fxg6   2  24… Ra5   3  27… Nxd2+", font=font(40, True), fill=ACCENT2)
    ly += 62
    d.ellipse([100, ly + 8, 128, ly + 36], fill=ACCENT)
    d.text((145, ly - 4), "Sindarov fordonas la avantaĝon:  1  24. Nf1   2  25. Bd2   3  32. e5", font=font(40, True),
           fill=ACCENT)
    d.text((1560, 1040), "Fonto: Sesse", font=font(28), fill=MUTED)
    img.save(out / "08-pesilo.png")


def card_teaser(out, F):
    """Тизер (раздел 0): три крупные карточки — доска на всю высоту, притушена, поверх — фраза крупно (просьба 6.12:
    «faster and more visual, e.g. FRENEZA MOVO shown»). Узлы: #2 (1…g6), #117 (вариант 19.hxg6 b3!?), #62 (31…exd4)."""
    import chess
    from PIL import Image, ImageDraw
    g = chess.pgn.read_game(open(Path(__file__).resolve().parents[1] / "videos/09-partio-9/analizo.pgn", encoding="utf-8"))
    ml = list(g.mainline_moves())
    def pos(n, extra=()):
        b = chess.Board()
        for mv in ml[:n]:
            b.push(mv)
        for san in extra:
            b.push_san(san)
        return b
    def arrow(b, color="#E8A33D"):
        mv = b.peek()
        return [chess.svg.Arrow(mv.from_square, mv.to_square, color=color)]
    kartoj = [
        ("00a-unu-movo.png", pos(2), "1… g6", "UNU MOVO", TEXT, "— kaj la tuta ŝaka mondo miregis"),
        ("00b-freneza.png", pos(36, ["hxg6", "b3"]), "19. hxg6 b3!?", "„FRENEZA MOVO“", ACCENT2, "— Sindarov"),
        ("00c-kvar-minutoj.png", pos(62), "31… exd4", "4 MINUTOJ · 9 MOVOJ", ACCENT2, "Ĉu Sindarov trovos la venkan movon?"),
    ]
    for nomo, b, notacio, granda, kol, sub in kartoj:
        img, d = canvas()
        bd = board_png(b, 1080, arrows=arrow(b)).convert("RGB")
        img.paste(bd, (420, 0))
        dark = Image.new("RGB", img.size, (8, 12, 10))
        img = Image.blend(img, dark, 0.62)
        d = ImageDraw.Draw(img)
        size = 210
        while d.textlength(granda, font=font(size, True)) > 1760:
            size -= 6
        fg = font(size, True)
        w = d.textlength(granda, font=fg)
        y = 540 - size // 2 - 40
        band = img.crop((0, y - 20, W, y + size + 150))        # полоса потемнее под текстом — читается поверх фигур
        img.paste(Image.blend(band, Image.new("RGB", band.size, (8, 12, 10)), 0.6), (0, y - 20))
        d = ImageDraw.Draw(img)
        d.text(((W - w) / 2 + 6, y + 6), granda, font=fg, fill=(0, 0, 0))
        d.text(((W - w) / 2, y), granda, font=fg, fill=kol)
        fs = font(64, True)
        ws = d.textlength(sub, font=fs)
        d.text(((W - ws) / 2, y + size + 50), sub, font=fs, fill=TEXT)
        fn = font(72, True)
        wn = d.textlength(notacio, font=fn)
        d.rounded_rectangle([(W - wn) / 2 - 30, 70, (W + wn) / 2 + 30, 180], radius=20, fill=PANEL)
        d.text(((W - wn) / 2, 84), notacio, font=fn, fill=ACCENT2)
        img.save(out / nomo)


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_teaser, card_players, card_previous, card_database, card_clocks, card_score, card_needs, card_scale):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
