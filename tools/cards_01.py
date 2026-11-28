"""Карточки для ролика 01 (партия 1, Sindarov – Gukesh): игроки, берлинский эндшпиль, «берлин» в матчах за звание.

Запуск:  .venv/bin/python -I tools/cards_01.py videos/01-partio-1/bildoj
Стиль и помощники — из tools/cards_00.py (1920×1080, те же цвета и шрифты).
Цифры (снимок 25.11.2026):
  - база мастеров Lichess, позиция после 8...Kxd8: 9173 партии, белые 1534, ничьи 6560, чёрные 1079;
  - матчи за звание — по статьям английской Википедии о матчах 2000, 2013, 2014 (ходы партий там же).
"""
import sys
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, W, board_png, canvas, font, header  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 1 · 24.11.2026"
BERLIN = "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Nxe4 d4 Nd6 Bxc6 dxc6 dxe5 Nf5 Qxd8+ Kxd8".split()


def card_players(out):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 150), "Partio 1", font=font(84, True), fill=TEXT)
    cols = [(96, "BLANKE", "SINDAROV", "Uzbekio · defianto", "Elo 2782"),
            (1000, "NIGRE", "GUKESH", "Barato · mondĉampiono", "Elo 2710")]
    for x, color, name, who, elo in cols:
        d.rounded_rectangle([x - 10, 330, x + 810, 760], radius=18, fill=PANEL)
        d.text((x + 30, 360), color, font=font(40, True), fill=ACCENT)
        d.text((x + 30, 420), name, font=font(110, True), fill=TEXT)
        d.text((x + 34, 580), who, font=font(48), fill=TEXT)
        d.text((x + 34, 660), elo, font=font(44), fill=MUTED)
    d.text((96, 856), "Cologny (Ĝenevo) · la unua el 14 partioj", font=font(46), fill=MUTED)   # без результата: не спойлерить
    img.save(out / "01-ludantoj.png")


def card_kramnik(out):
    """Лондон 2000 (англ. Википедия, Classical World Chess Championship 2000): 8½–6½, 2 победы Крамника, 13 ничьих;
    берлинский эндшпиль в партиях 1, 3, 9, 13 — все ничьи."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 140), "Londono, 2000", font=font(96, True), fill=TEXT)
    d.text((100, 270), "Kasparov – Kramnik · 6½ : 8½", font=font(56, True), fill=ACCENT)
    d.text((100, 400), "La berlina finludo — Kramnik nigre:", font=font(46), fill=TEXT)
    x = 96
    for n in (1, 3, 9, 13):
        d.rounded_rectangle([x, 480, x + 400, 660], radius=18, fill=PANEL)
        d.text((x + 30, 500), f"partio {n}", font=font(40), fill=MUTED)
        d.text((x + 30, 556), "½", font=font(80, True), fill=TEXT)
        x += 432
    d.text((100, 730), "Kasparov ne venkis eĉ unu partion: 2 venkoj de Kramnik, 13 remisoj.", font=font(44), fill=TEXT)
    badge, bf = "Kramnik — la nova mondĉampiono", font(50, True)
    d.rounded_rectangle([96, 820, 96 + 56 + d.textlength(badge, font=bf), 910], radius=16, fill=ACCENT2)
    d.text((124, 830), badge, font=bf, fill=BG)
    from PIL import Image
    ph = Image.open(out / "fotoj" / "kasparov-kramnik-2001.jpg").convert("RGB")
    ph = ph.resize((460, round(ph.height * 460 / ph.width)))
    img.paste(ph, (W - 460 - 96, 40))
    d.text((W - 460 - 96, 40 + ph.height + 4), "Kasparov kaj Kramnik, 2001", font=font(26), fill=MUTED)
    d.text((96, 975), "Fonto: Vikipedio (angla), Classical World Chess Championship 2000", font=font(28), fill=MUTED)
    d.text((96, 1015), "Foto: Owen Williams, The Kasparov Agency · CC BY-SA 3.0 · Wikimedia Commons", font=font(28), fill=MUTED)
    img.save(out / "02-kramnik-2000.png")


def card_endgame(out):
    b = chess.Board()
    for san in BERLIN:
        b.push_san(san)
    img, d = canvas()
    header(d, HDR)
    bp = board_png(b, 820, lastmove=b.peek())
    img.paste(bp, (W - 820 - 70, 150), bp)
    d.text((96, 140), "La berlina", font=font(96, True), fill=TEXT)
    d.text((96, 250), "finludo", font=font(96, True), fill=TEXT)
    d.text((100, 390), "1. e4 e5 2. Nf3 Nc6 3. Bb5 Nf6", font=font(38), fill=MUTED)
    d.text((100, 440), "4. O-O Nxe4 5. d4 Nd6 6. Bxc6 dxc6", font=font(38), fill=MUTED)
    d.text((100, 490), "7. dxe5 Nf5 8. Qxd8+ Kxd8", font=font(38), fill=MUTED)
    d.text((96, 590), "9 173 majstraj partioj:", font=font(48, True), fill=TEXT)
    parts = [("blanko venkas", 1534, TEXT), ("remiso", 6560, ACCENT), ("nigro venkas", 1079, MUTED)]
    total = sum(n for _, n, _ in parts)
    x0, x1, y = 100, 960, 680
    x = x0
    for _, n, color in parts:
        w = round((x1 - x0) * n / total)
        d.rectangle([x, y, x + w, y + 60], fill=color)
        x += w
    y = 770
    for label, n, color in parts:
        d.rectangle([100, y + 12, 130, y + 42], fill=color)
        d.text((150, y), f"{label}: {round(100 * n / total)} %", font=font(44), fill=TEXT)
        y += 66
    d.text((96, 1010), "Fonto: majstra datumbazo de Lichess (25.11.2026)", font=font(30), fill=MUTED)
    img.save(out / "03-berlina-finludo.png")


def card_wcc(out):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "La berlina finludo en matĉoj", font=font(76, True), fill=TEXT)
    d.text((96, 225), "por la mondĉampioneco", font=font(76, True), fill=TEXT)
    rows = [("2000", "Kasparov – Kramnik", "4 partioj", "½  ½  ½  ½", "Kramnik nigre; li gajnis la matĉon"),
            ("2013", "Anand – Carlsen", "1 partio", "½", ""),
            ("2014", "Carlsen – Anand", "3 partioj", "½  ½  1–0", "la 11-a partio decidis la matĉon"),
            ("2026", "Sindarov – Gukesh", "partio 1", "?", "")]   # результат не показываем: карточка идёт до финала
    y = 370
    for year, players, n, res, note in rows:
        d.rounded_rectangle([86, y - 14, W - 86, y + 112], radius=14, fill=PANEL)
        d.text((116, y + 8), year, font=font(60, True), fill=ACCENT)
        d.text((360, y + 4), players, font=font(50, True), fill=TEXT)
        d.text((360, y + 66), n + (f" · {note}" if note else ""), font=font(32), fill=MUTED)
        d.text((1450, y + 14), res, font=font(56, True), fill=TEXT)
        y += 150
    d.text((96, 975), "La berlina defendo (sen ĉi tiu finludo) aperis jam en 1886: Steinitz – Zukertort.",
           font=font(32), fill=MUTED)
    d.text((96, 1022), "Fonto: Vikipedio (angla), artikoloj pri la matĉoj 2000, 2013, 2014",
           font=font(28), fill=MUTED)
    img.save(out / "04-berlina-matcoj.png")


def card_accuracy(out):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Precizeco en la 1-a partio", font=font(76, True), fill=TEXT)
    d.text((96, 228), "laŭ la komputilo de Chess.com", font=font(44), fill=MUTED)
    for i, (name, side, val) in enumerate((("Sindarov", "blanke", "98,9 %"), ("Gukeŝ", "nigre", "99,0 %"))):
        x = 96 + i * 880
        d.rounded_rectangle([x, 360, x + 780, 800], radius=24, fill=PANEL)
        d.text((x + 50, 400), name, font=font(68, True), fill=TEXT)
        d.text((x + 50, 485), side, font=font(40), fill=MUTED)
        d.text((x + 50, 580), val, font=font(150, True), fill=ACCENT if i == 0 else ACCENT2)
    d.text((96, 860), "Neniu eraro dum 38 movoj — ambaŭ ludis preskaŭ perfekte.", font=font(44), fill=TEXT)
    d.text((96, 1022), "Fonto: ESPN, raporto pri la 1-a partio (laŭ la analizo de Chess.com)", font=font(28), fill=MUTED)
    img.save(out / "05-precizeco.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    card_players(out)
    card_kramnik(out)
    card_endgame(out)
    card_wcc(out)
    card_accuracy(out)
    print(f"preta: {out}/01-ludantoj.png, 02-kramnik-2000.png, 03-berlina-finludo.png, 04-berlina-matcoj.png, 05-precizeco.png")


if __name__ == "__main__":
    main(sys.argv[1])
