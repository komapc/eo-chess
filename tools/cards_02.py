"""Карточки для ролика 02 (партия 2, Gukesh – Sindarov, Лондонская система).

Запуск:  .venv/bin/python -I tools/cards_02.py videos/02-partio-2/bildoj
Фото — bildoj/fotoj/*.jpg с Wikimedia Commons (авторы и лицензии — bildoj/fotoj/fotoj.json; подписи на карточках).
Факты (источники — в skripto.md, «⚠ Kontrolendaj punktoj»):
  - Лондон 1922: 7 партий этим началом, среди игроков Капабланка, Алехин, Рубинштейн (англ. Википедия, London System);
  - матчи: 2023 Дин – Непомнящий, партия 6, 1–0 (chess.com); 2024 Дин – Гукеш, партии 6 и 10, обе ½ (PGN Lichess);
  - короткие партии: 2014/9 — 20 ходов (chess.com), 2013/1 — 16 (ChessBase), 1963/21 — 10 (chessgames.com). Список не полный.
Результат партии 2 на карточках до финала не показываем.
"""
import json
import sys
from pathlib import Path

import chess
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, H, MUTED, PANEL, TEXT, W, board_png, canvas, font, header  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 2 · 25.11.2026"
AUTORO = {"rubinstein": "nekonata aŭtoro", "capablanca": "Keystone-France", "botvinnik": "Harry Pot / Anefo",
          "aljehin": "Bain Collection (Library of Congress)"}
PERM = {"Public domain": "publika havaĵo"}


class Fotoj:
    def __init__(self, out):
        self.dir = out / "fotoj"
        self.cred = json.loads((self.dir / "fotoj.json").read_text(encoding="utf-8"))

    def paste(self, img, key, x, y, w, h, top=0.12):
        """Фото, обрезанное под рамку w×h (по центру, чуть выше середины — чтобы не резать головы), со скруглением."""
        ph = Image.open(self.dir / f"{key}.jpg").convert("RGB")
        s = max(w / ph.width, h / ph.height)
        ph = ph.resize((round(ph.width * s), round(ph.height * s)), Image.LANCZOS)
        cx, cy = (ph.width - w) // 2, round((ph.height - h) * top)
        ph = ph.crop((cx, cy, cx + w, cy + h))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=255)
        img.paste(ph, (x, y), mask)

    def credit(self, d, keys, y=1022):
        parts = []
        for k in keys:
            c = self.cred[k]
            parts.append(f"{AUTORO.get(k, c['autoro'])}, {PERM.get(c['permesilo'], c['permesilo'])}")
        d.text((96, y), "Fotoj (Wikimedia Commons): " + " · ".join(parts), font=font(24), fill=MUTED)


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 2", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la dua el 14 partioj", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def card_london(out, F):
    """Типичная расстановка «Лондона»: d4, Nf3, Bf4, e3, c3, Nbd2, Bd3 (чёрные — в начальной позиции)."""
    img, d = canvas()
    header(d, HDR)
    b = chess.Board()
    for sq, pc in ((chess.D2, None), (chess.E2, None), (chess.C2, None), (chess.G1, None), (chess.B1, None),
                   (chess.C1, None), (chess.F1, None), (chess.D4, "P"), (chess.E3, "P"), (chess.C3, "P"),
                   (chess.F3, "N"), (chess.D2, "N"), (chess.F4, "B"), (chess.D3, "B")):
        b.set_piece_at(sq, chess.Piece.from_symbol(pc) if pc else None)
    img.paste(board_png(b, 760), (96, 170), board_png(b, 760))
    d.text((940, 170), "La Londona sistemo", font=font(76, True), fill=TEXT)
    d.text((944, 275), "1. d4 · 2. Bf4 · e3 · c3 · Nf3 · Nd2 · Bd3", font=font(40), fill=ACCENT)
    F.paste(img, "londono", 940, 360, 880, 440, top=0.5)
    d.text((944, 812), "Londono", font=font(28), fill=MUTED)
    d.text((944, 870), "Blanko starigas la figurojn preskaŭ ĉiam same.", font=font(38), fill=TEXT)
    d.text((96, 975), "Fonto: Vikipedio (angla), London System", font=font(28), fill=MUTED)
    F.credit(d, ["londono"])
    img.save(out / "02-londona-sistemo.png")


def card_1922(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Londono, 1922", font=font(96, True), fill=TEXT)
    d.text((100, 260), "La Londona sistemo en 7 partioj de la turniro", font=font(46), fill=ACCENT)
    for i, (key, name) in enumerate((("capablanca", "Capablanca"), ("aljehin", "Aljeĥin"), ("rubinstein", "Rubinstein"))):
        x = 96 + i * 590
        F.paste(img, key, x, 350, 520, 560, top=0.15)
        d.text((x, 925), name, font=font(48, True), fill=TEXT)
    d.text((96, 990), "Fonto: Vikipedio (angla), London System", font=font(24), fill=MUTED)
    F.credit(d, ["capablanca", "aljehin", "rubinstein"])
    img.save(out / "03-londono-1922.png")


def card_matches(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "La Londona sistemo en matĉoj", font=font(76, True), fill=TEXT)
    d.text((96, 225), "por la mondĉampioneco", font=font(76, True), fill=TEXT)
    rows = [("2023", ("ding", "nepomnjasxcxij"), "Ding – Nepomnjaŝĉij", "partio 6 · la unua fojo", "1–0"),
            ("2024", ("ding", "gukesh"), "Ding – Gukesh", "partioj 6 kaj 10", "½  ½"),
            ("2026", ("gukesh", "sindarov"), "Gukesh – Sindarov", "partio 2", "?")]   # без результата до финала
    y = 370
    for year, keys, players, note, res in rows:
        d.rounded_rectangle([86, y - 14, W - 86, y + 176], radius=14, fill=PANEL)
        d.text((116, y + 50), year, font=font(60, True), fill=ACCENT)
        for j, k in enumerate(keys):
            F.paste(img, k, 330 + j * 150, y, 135, 162, top=0.1)
        d.text((660, y + 30), players, font=font(52, True), fill=TEXT)
        d.text((660, y + 100), note, font=font(36), fill=MUTED)
        d.text((1560, y + 44), res, font=font(64, True), fill=TEXT)
        y += 205
    d.text((96, 990), "Fontoj: chess.com (2023); Lichess, partioj de la matĉo 2024", font=font(24), fill=MUTED)
    F.credit(d, ["ding", "nepomnjasxcxij", "gukesh", "sindarov"])
    img.save(out / "04-londono-matcoj.png")


def card_press(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "En la gazetara konferenco", font=font(76, True), fill=TEXT)
    cols = [(96, "gukesh", "Gukeŝ", ["„Nostalgia malfermo“ —", "li sufiĉe multe ludis ĝin", "dum la pandemio."]),
            (1000, "sindarov", "Sindarov", ["Li ne atendis la", "Londonan sistemon,", "sed antaŭe multe", "studis ĉi tiun", "varianton."])]
    for x, key, name, lines in cols:
        d.rounded_rectangle([x - 10, 270, x + 810, 900], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 300, 300, 400)
        d.text((x + 20, 720), name, font=font(56, True), fill=ACCENT)
        for i, ln in enumerate(lines):
            d.text((x + 350, 310 + i * 64), ln, font=font(42), fill=TEXT)
    d.text((96, 975), "Fonto: ChessBase India, la gazetara konferenco post la 2-a partio", font=font(28), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "05-gazetara.png")


def card_short(out, F):
    """Четыре шага: заголовок, +2014 (с берлинской стеной), +2013, +1963 — карточки меняются по словам диктора."""
    rows = [("2014", ("carlsen", "anand"), "Carlsen – Anand", "partio 9 · ripetado · la berlina defendo", "20"),
            ("2013", ("carlsen", "anand"), "Carlsen – Anand", "partio 1", "16"),
            ("1963", ("petrosjan", "botvinnik"), "Petrosjan – Botvinnik", "partio 21", "10")]
    for k, suf in enumerate("abcd"):
        img, d = canvas()
        header(d, HDR)
        d.text((96, 130), "Ĉu rekordo? 20 movoj", font=font(84, True), fill=TEXT)
        d.text((100, 240), "Mallongaj partioj en matĉoj por la mondĉampioneco (ne ĉiuj)", font=font(40), fill=MUTED)
        y, used = 330, []
        for year, keys, players, note, moves in rows[:k]:
            d.rounded_rectangle([86, y - 14, W - 86, y + 176], radius=14, fill=PANEL)
            d.text((116, y + 50), year, font=font(60, True), fill=ACCENT)
            for j, key in enumerate(keys):
                F.paste(img, key, 330 + j * 150, y, 135, 162, top=0.1)
            d.text((660, y + 30), players, font=font(52, True), fill=TEXT)
            d.text((660, y + 100), note, font=font(36), fill=MUTED)
            d.text((1560, y + 30), moves, font=font(76, True), fill=ACCENT2)
            d.text((1680, y + 62), "movoj", font=font(36), fill=MUTED)
            used += [x for x in keys if x not in used]
            if year == "2014" and k == 1:            # пока назван только 2014: место справа — берлинская стена
                F.paste(img, "berlino-muro", 1000, 560, 820, 380, top=0.5)
                d.text((1000, 950), "La berlina muro", font=font(28), fill=MUTED)
                used.append("berlino-muro")
            y += 205
        if k:
            d.text((96, 990), "Fontoj: chess.com (2014), ChessBase (2013), chessgames.com (1963)", font=font(24), fill=MUTED)
            F.credit(d, used)
        img.save(out / f"06-mallongaj-{suf}.png")


def main(out_dir):
    out = Path(out_dir)
    F = Fotoj(out)
    for f in (card_players, card_london, card_1922, card_matches, card_press, card_short):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("0*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
