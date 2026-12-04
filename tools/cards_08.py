"""Карточки для ролика 08 (партия 8, Gukesh – Sindarov ½–½, английское начало 1.c4 c5 2.b3).

Запуск:  .venv/bin/python -I tools/cards_08.py videos/08-partio-8/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты (источники — videos/08-partio-8/skripto.md, «Kontrolendaj punktoj», и faktoj.md):
  - база мастеров Lichess: после 1.c4 c5 — 23 158 партий: 2.Nf3 11 221, 2.Nc3 6 644, 2.g3 5 004, 2.b3 220
    (explorer.lichess.ovh/masters?play=c2c4,c7c5, 4.12.2026); после 5.g3 — 29, 5…Bxf3 — 2, после 7…g6 — 0
    (esploro/masters.json);
  - часы — PGN трансляции (partio-8.pgn, %clk): 15…Rfd8 — 6 с, 20.Bf3 — 45 с, 20…e6 — 37 с;
    облако Lichess: 15…Qa8 −0,35, 20…Bd2 −0,53; FIDE: 20.Rxd8+ Rxd8 21.Kc2 — лёгкая ничья;
  - счёт после 8 партий 5 : 3; для победы нужно 7½: Синдарову 2½ из 6, Гукешу 4 (7 : 7 → рапид 12.12) или 4½.
Википедия (эсперанто): «Flanka malfermo», «Howard Staunton» — скриншоты мобильной версии (card_wiki).
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards_07  # noqa: E402
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 8 · 3.12.2026"
cards_07.HDR = HDR
cards_07.VIDEOS[7] = "youtu.be/JEuAHg0xZP0"
cards_07.REZ[8] = "½ – ½"
boards_row = cards_07.boards_row
WIKI = [("flanka-malfermo.png", "Flanka_malfermo", "Flanka malfermo", (380, 1240)),
        ("howard-staunton.png", "Howard_Staunton", "Howard Staunton", (380, 1240))]


def prepare_photos(out):
    fd = out / "fotoj"
    fd.mkdir(parents=True, exist_ok=True)
    src = ROOT / "videos/06-partio-6/bildoj/fotoj"
    cred = json.loads((src / "fotoj.json").read_text(encoding="utf-8"))
    for k in ("gukesh", "sindarov"):
        shutil.copy(src / f"{k}.jpg", fd / f"{k}.jpg")
    (fd / "fotoj.json").write_text(json.dumps({k: cred[k] for k in ("gukesh", "sindarov")}, ensure_ascii=False,
                                              indent=1), encoding="utf-8")


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 8", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la oka el 14 partioj · Sindarov gvidas 4½ : 2½", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: kvin remisoj kaj du venkoj de Sindarov", font=font(66, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7, 8), highlight=7, links=False, mystery=8)
    d.text((96, 830), "Sindarov 4½ : 2½ Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Videoj pri ĉiuj partioj: ĉi tiu kanalo kaj eo.chess.lipu.dev/partioj/", font=font(40),
           fill=MUTED)
    img.save(out / "02-partioj-1-7.png")


def card_database(out, F):
    tot = 23158
    num = lambda n: f"{n:,}".replace(",", " ")  # noqa: E731
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(8, 3)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Post 1. c4 c5", font=font(72, True), fill=TEXT)
    d.text((944, 265), f"Lichess: {num(tot)} majstraj partioj", font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in [("2. Nf3", 11221, False), ("2. Nc3", 6644, False), ("2. g3", 5004, False),
                        ("2. b3", 220, True)]:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1300, y + 16), f"{num(cnt)} partioj", font=font(42, hl), fill=col)
        y += 112
    d.text((944, y + 20), "2. b3 — malpli ol 1 % de la partioj", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj (klasikaj, de 2200)", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_clocks(out, F):
    """Три быстрых решения: 15…Rfd8 (6 с), 20.Bf3 (45 с), 20…e6 (37 с) — и что было сильнее."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Rapidaj decidoj", font=font(80, True), fill=TEXT)
    rows = [("sindarov", "15… Rfd8", "6 sekundoj", "pli forta: 15… Qa8!"),
            ("gukesh", "20. Bf3", "45 sekundoj", "pli simple: 20. Rxd8+"),
            ("sindarov", "20… e6", "37 sekundoj", "pli forta: 20… Bd2!")]
    y = 250
    for key, mv, t, better in rows:
        d.rounded_rectangle([86, y, 1834, y + 210], radius=18, fill=PANEL)
        F.paste(img, key, 106, y + 15, 180, 180)
        d.text((330, y + 30), mv, font=font(64, True), fill=TEXT)
        d.text((330, y + 120), better, font=font(40), fill=ACCENT)
        d.text((1180, y + 50), t, font=font(84, True), fill=ACCENT2)
        y += 240
    d.text((96, 975), "Fonto: horloĝoj de la elsendo (Lichess) · taksoj: nubo de Lichess, FIDE", font=font(28),
           fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "05-horlogxo.png")


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Post 8 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7, 8), highlight=8, links=False)
    d.text((96, 830), "Sindarov 5 : 3 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Por venki necesas 7½ poentoj · restas 6 partioj", font=font(40), fill=MUTED)
    img.save(out / "06-poentaro.png")


def card_needs(out, F):
    """Сколько нужно каждому из оставшихся 6 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Kion ili bezonas el la lastaj 6 partioj?", font=font(66, True), fill=TEXT)
    for x, key, name, lines in [
            (96, "sindarov", "Sindarov", [("2½", "= mondĉampiono", ACCENT)]),
            (1000, "gukesh", "Gukeŝ", [("4", "= 7 : 7, rapidaj partioj", TEXT), ("4½", "= venko", ACCENT)])]:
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


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_players, card_previous, card_database, card_clocks, card_score, card_needs, card_wiki):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
