"""Карточки для ролика 05 (партия 5, Sindarov – Gukesh, первая победа в матче).

Запуск:  .venv/bin/python -I tools/cards_05.py videos/05-partio-5/bildoj
Фото — bildoj/fotoj/*.jpg (копии из ролика 04; авторы и лицензии — fotoj.json).
Факты (источники — videos/05-partio-5/faktoj.md):
  - после 11.Nc4 в базе мастеров Lichess 4 партии: 11…e5 — 3, 11…Ng4 — 1, 11…b5 — ни одной (esploro/masters.json);
  - часы после 31.f3 — официальный PGN (data/wcc2026.pgn, %clk): Гукеш 10:32 на 10 ходов, Синдаров 21:28;
  - 200 000 $ за победу в классической партии, призовой фонд 2,5 млн $ — Chess.com.
Результат партии 5 до финала не показываем: 05-poentaro и 06-premio идут после результата.
"""
import sys
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

HDR = "ŜAKLUDO · PARTIO 5 · 29.11.2026"
VIDEOS = {1: "youtu.be/GRgvkIzwz24", 2: "youtu.be/OSfVvtXZ79w", 3: "youtu.be/6N_9BGvNRbo", 4: "youtu.be/XrhuFo64zpA"}
DATOJ = {1: "24.11.2026", 2: "25.11.2026", 3: "26.11.2026", 4: "28.11.2026", 5: "29.11.2026"}


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 5", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la kvina el 14 partioj · poentaro 2 : 2", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def card_previous(out, F):
    """Четыре прошлые ничьи: конечная позиция, число ходов и ссылка на видео."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: kvar remisoj", font=font(76, True), fill=TEXT)
    for i, n in enumerate((1, 2, 3, 4)):
        x = 96 + i * 440
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 410, 900], radius=18, fill=PANEL)
        bp = board_png(b, 380, lastmove=last)
        img.paste(bp, (x + 10, 260), bp)
        d.text((x + 15, 660), f"Partio {n}", font=font(40, True), fill=TEXT)
        d.text((x + 15, 712), f"{DATOJ[n]} · ½ – ½ · {(plies + 1) // 2} movoj", font=font(26), fill=MUTED)
        d.text((x + 15, 770), "Video:", font=font(26), fill=MUTED)
        d.text((x + 15, 806), VIDEOS[n], font=font(29, True), fill=ACCENT)
        d.text((x + 15, 856), f"eo.chess.lipu.dev/partioj/{n}/", font=font(22), fill=MUTED)
    d.text((96, 950), "Poentaro: 2 : 2", font=font(56, True), fill=TEXT)
    img.save(out / "02-partioj-1-4.png")


def card_even(out, F):
    """«du kontraŭ du»: на весь экран 2 : 2 и оба портрета (после четырёх ничьих, до результата партии 5)."""
    img, d = canvas()
    header(d, HDR)
    for x, key, name in ((96, "sindarov", "Sindarov"), (1324, "gukesh", "Gukeŝ")):
        F.paste(img, key, x, 170, 500, 640)
        d.text((x + 250 - d.textlength(name, font=font(64, True)) / 2, 840), name, font=font(64, True), fill=TEXT)
    s, f = "2 : 2", font(260, True)
    d.text((960 - d.textlength(s, font=f) / 2, 330), s, font=f, fill=ACCENT)
    s, f = "post kvar remisoj", font(44)
    d.text((960 - d.textlength(s, font=f) / 2, 680), s, font=f, fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "07-du-du.png")


WIKI = [("08-vikipedio-hra.png", "Hinda_re%C4%9Da_atako", "Hinda reĝa atako", 1100, (80, 680, 300, 1075)),
        ("09-vikipedio-reti.png", "Malfermo_Reti", "Malfermo Reti", 1000, None)]


def card_wiki(out, F):
    """Выдержка из Википедии на эсперанто (скриншот мобильной версии, Chrome без окна; кэш — bildoj/vikipedio/).
    В «Hinda reĝa atako» обведены ходы 1.Ĉf3 … 7.e4 — ровно ходы Синдарова."""
    from PIL import Image, ImageDraw
    import subprocess
    vd = out / "vikipedio"
    vd.mkdir(exist_ok=True)
    for name, page, title, h, box in WIKI:
        shot = vd / name
        if not shot.exists():
            subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--user-data-dir={vd / 'profilo'}", "--window-size=900,1300", "--force-device-scale-factor=2",
                            f"--screenshot={shot}", f"https://eo.m.wikipedia.org/wiki/{page}"],
                           check=True, capture_output=True, timeout=90)
        ph = Image.open(shot).convert("RGB").crop((0, 0, 1800, h))
        if box:
            ImageDraw.Draw(ph).rounded_rectangle(box, radius=16, outline="#e8a33a", width=8)
        s = 860 / ph.height
        ph = ph.resize((round(ph.width * s), 860), Image.LANCZOS)
        img, d = canvas()
        header(d, HDR)
        x = (1920 - ph.width) // 2
        d.rounded_rectangle([x - 8, 112, x + ph.width + 8, 112 + 860 + 16], radius=14, fill="#e8a33a" if box else MUTED)
        img.paste(ph, (x, 120))
        d.text((96, 1010), f"Vikipedio: {title} · eo.wikipedia.org · CC BY-SA 4.0", font=font(28), fill=MUTED)
        img.save(out / name)


def card_database(out, F):
    """Позиция после 11.Nc4 и база мастеров Lichess: 4 партии, 11…b5 — ни разу."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(5, 21)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Post 11. Nc4", font=font(72, True), fill=TEXT)
    d.text((944, 265), "Lichess: nur 4 majstraj partioj", font=font(42), fill=ACCENT)
    rows = [("11… e5", "3 partioj", TEXT), ("11… Ng4", "1 partio", TEXT), ("11… b5", "neniu", ACCENT)]
    y = 370
    for mv, cnt, col in rows:
        d.rounded_rectangle([934, y - 10, 1830, y + 100], radius=14, fill=PANEL)
        d.text((964, y + 16), mv, font=font(52, True), fill=col)
        d.text((1300, y + 22), cnt, font=font(46), fill=col)
        y += 140
    d.text((944, 800), "En ĉi tiu pozicio neniu majstro", font=font(38), fill=TEXT)
    d.text((944, 850), "ludis 11… b5 (laŭ Lichess).", font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_clock(out, F):
    """Часы после 31.f3: у Гукеша 10:32 на 10 ходов до 40-го, у Синдарова 21:28."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "La horloĝo post 31. f3", font=font(76, True), fill=TEXT)
    cols = [(96, "gukesh", "Gukeŝ", "10:32", ACCENT), (1000, "sindarov", "Sindarov", "21:28", TEXT)]
    for x, key, name, t, col in cols:
        d.rounded_rectangle([x - 10, 250, x + 810, 820], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 280, 300, 400)
        d.text((x + 20, 700), name, font=font(52, True), fill=TEXT)
        d.text((x + 360, 360), t, font=font(150, True), fill=col)
        d.text((x + 370, 560), "minutoj", font=font(44), fill=MUTED)
    d.text((96, 870), "Ĝis la 40-a movo restis 10 movoj.", font=font(56, True), fill=TEXT)
    d.text((96, 975), "Fonto: oficiala PGN de FIDE (horloĝoj)", font=font(28), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "04-horlogxo.png")


def card_score(out, F):
    """После результата: четыре ничьи и победа Синдарова, 3 : 2."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "La unua venko", font=font(76, True), fill=TEXT)
    for i, n in enumerate((1, 2, 3, 4, 5)):
        x = 96 + i * 352
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 330, 760], radius=18, fill=PANEL)
        bp = board_png(b, 300, lastmove=last)
        img.paste(bp, (x + 10, 260), bp)
        d.text((x + 15, 590), f"Partio {n}", font=font(38, True), fill=ACCENT if n == 5 else TEXT)
        d.text((x + 15, 645), "1 – 0" if n == 5 else "½ – ½", font=font(38, True), fill=ACCENT if n == 5 else TEXT)
        d.text((x + 15, 700), f"{(plies + 1) // 2} movoj", font=font(28), fill=MUTED)
    d.text((96, 820), "Sindarov 3 : 2 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Restas naŭ partioj · la 6-a partio: 30.11.2026, Gukeŝ blanke", font=font(40), fill=MUTED)
    img.save(out / "05-poentaro.png")


def card_prize(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 150), "Kiom valoras venko?", font=font(76, True), fill=TEXT)
    d.rounded_rectangle([86, 300, 1830, 640], radius=18, fill=PANEL)
    d.text((140, 330), "200 000 $", font=font(170, True), fill=ACCENT)
    d.text((146, 545), "por ĉiu venko en klasika partio", font=font(52), fill=TEXT)
    d.text((96, 720), "La tuta premifonduso: 2,5 milionoj $", font=font(64, True), fill=TEXT)
    d.text((96, 990), "Fonto: Chess.com", font=font(28), fill=MUTED)
    img.save(out / "06-premio.png")


def main(out_dir):
    out = Path(out_dir)
    F = Fotoj(out)
    for f in (card_players, card_previous, card_even, card_wiki, card_database, card_clock, card_score, card_prize):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("0*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
