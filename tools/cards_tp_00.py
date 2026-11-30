"""Кадры ролика tp-00 (анонс матча на токипоне, канал @musi-pi-jan-lawa-moli).

Те же функции и стиль, что у ролика 0 (cards_00_video.py, mapoj_00.py) — подменяется только шапка и тексты.
Факты — из videos/00-antaurigardo/fontoj.md; на карточках цифры, имена по-токипонски + оригинал.
Запуск:  .venv/bin/python -I tools/cards_tp_00.py videos/tp-00-open
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chess.svg  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import cards_00_video as cv  # noqa: E402
import mapoj_00 as mp  # noqa: E402
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, W, board_png, canvas, font, header, title, wrap  # noqa: E402
from cards_03 import game  # noqa: E402  конечные позиции партий из data/wcc2026.pgn

ROOT = Path(__file__).resolve().parents[1]
HEADER = "MUSI PI JAN LAWA MOLI · UTALA SULI 2026"
cv.header = lambda d, text=HEADER: header(d, text)          # player(), board_card() рисуют эту шапку
mp.HEADER = HEADER
for tp, eo in (("JAN KUKESI", "GUKESH D."), ("JAN SINTALO", "JAVOKHIR SINDAROV"), ("JAN TIN", "DING LIREN")):
    cv.FOTOJ[tp] = cv.FOTOJ[eo]

KUKESI = [
    "Gukesh Dommaraju · 2006, Chennai",
    "2024: ona li anpa e jan Tin — jan nanpa wan pi ma ale",
    "lipu FIDE (11.2026): nanpa 26 · Elo 2710",
]
SINTALO = [
    "Javokhir Sindarov · 2005, Tashkent",
    "2025: sewi lon utala pi jan mute pi kulupu FIDE (World Cup)",
    "2026: sewi lon utala pi jan wile (Candidates) — anpa ala!",
    "lipu FIDE (11.2026): nanpa 4 · Elo 2782",
]
NASIN = [
    "musi 14",
    "anpa e jan ante: 1 · pini sama: ½",
    "7½ la — jan nanpa wan pi ma ale",
    "musi wan: 120 min (tawa 40) + 30 min, +30 s tan tawa 41",
    "tawa 40 li pini ala la, «pini sama» li ken ala",
    "musi 14 la 7 : 7? — musi pi tenpo lili",
]


def centered(d, y, text, size, bold=True, fill=TEXT):
    cv.centered(d, y, text, size, bold, fill)


def photo_at(img, key, x, y, w=400, h=500):
    fn, box, credit = cv.FOTOJ[key]
    ph = Image.open(ROOT / "data/fotoj" / fn).convert("RGB").crop(box).resize((w, h), Image.LANCZOS)
    d2 = ImageDraw.Draw(ph, "RGBA")
    d2.rectangle([0, h - 34, w, h], fill=(0, 0, 0, 160))
    fc = font(20)
    d2.text((w - 14 - d2.textlength(credit, font=fc), h - 30), credit, font=fc, fill=(232, 236, 233))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=255)
    img.paste(ph, (x, y), mask)
    ImageDraw.Draw(img).rounded_rectangle([x - 2, y - 2, x + w + 1, y + h + 1], radius=20, outline=ACCENT, width=3)


def title_card(out):
    img, d = canvas()
    header(d, HEADER)
    centered(d, 130, "utala suli 2026", 64, fill=ACCENT2)
    for key, nm, orig, x in (("JAN KUKESI", "jan Kukesi", "Gukesh", 330), ("JAN SINTALO", "jan Sintalo", "Sindarov", 1190)):
        photo_at(img, key, x, 250)
        f = font(64, True)
        d.text((x + 200 - d.textlength(nm, font=f) / 2, 790), nm, font=f, fill=TEXT)
        d.text((x + 200 - d.textlength(orig, font=font(40)) / 2, 875), orig, font=font(40), fill=MUTED)
    centered(d, 470, "–", 120, fill=MUTED)
    centered(d, 970, "ma tomo Senewa · 24.11 – 12.12.2026", 44, bold=False, fill=ACCENT)
    img.save(out / "titolo.png")


def map_card(out):
    countries = mp.load("ne_10m_admin_0_countries.geojson")
    lakes = mp.load("ne_10m_lakes.geojson")
    mp.render(("mapo-senewa", (8.2, 46.75), 7.5, ["CHE"], [(6.183, 46.217, "Senewa (Genève)", "r", True)],
               "ma tomo Senewa", "ma Suwisi · utala li lon ni"), countries, lakes, out)


def nasin(out):
    for k in range(1, len(NASIN) + 1):
        img, d = canvas()
        header(d, HEADER)
        title(d, "nasin utala")
        cv.bullet_list(d, NASIN, k, hl=k - 1 if k > 1 else None, y=320, size=52, gap=36)
        img.save(out / f"nasin-{k}.png")


def players(out):
    cv.player(out, "kukesi-0", "JAN KUKESI", "jan nanpa wan pi ma ale · ma Palata", KUKESI, 2)
    cv.player(out, "kukesi-nimi", "JAN KUKESI", "jan nanpa wan pi ma ale · ma Palata", KUKESI, 0,
              nat=("దొమ్మరాజు గుకేష్", cv.TELUGU, 110, "Dommaraju Gukesh",
                   ["toki mama ona li toki Teluku (Telugu). nimi ona li sama ni lon toki ni.",
                    "Dommaraju li nimi pi kulupu mama — tan ni la, lipu FIDE li toki e «Gukesh D»."]))
    cv.player(out, "tin", "JAN TIN", "jan nanpa wan pi ma ale (2023–2024) · ma Sonko", [], 0,
              nat=("丁立人", cv.CJK_SC, 170, "Ding Liren",
                   ["nimi ona lon toki Sonko.", "Ding li nimi pi kulupu mama — ona li lon open."]))
    cv.player(out, "kukesi-1", "JAN KUKESI", "jan nanpa wan pi ma ale · ma Palata", KUKESI, 3, hl=2)
    for k in range(1, len(SINTALO) + 1):
        cv.player(out, f"sintalo-{k}", "JAN SINTALO", "ona li wile kama jan nanpa wan · ma Usupekisan",
                  SINTALO, k, hl=k - 1 if k > 1 else None)


def g14(out):
    g = cv.game(ROOT / "data/wcc2024.pgn", lambda h: h.get("Round") == "14")
    n54 = cv.after(g, 108)                       # после 54...Kre5; следующий ход 55.Rf2 — зевок (#-33 по Lichess)
    rf2 = n54.variations[0].move
    assert n54.board().san(rf2) == "Rf2"
    paras = ["musi nanpa 14. nanpa li sama: 6½ : 6½.",
             "tawa 55 la, jan Tin li pakala.",
             "jan Tin li anpa. jan Kukesi li jan nanpa wan pi ma ale!"]
    hd, sub = "jan Tin – jan Kukesi", "musi 14 · 12.12.2024"
    cv.board_card(out, "p14-a", n54.board(), hd, sub, paras, 1, lastmove=n54.move)
    cv.board_card(out, "p14-b", n54.board(), hd, sub, paras, 2, lastmove=n54.move,
                  arrows=[chess.svg.Arrow(rf2.from_square, rf2.to_square, color="#E8A33Dcc")])
    n58 = cv.after(g, 116)
    cv.board_card(out, "p14-c", n58.board(), hd, sub + " · 0–1", paras, 3, lastmove=n58.move)


def two(out):
    img, d = canvas()
    header(d, HEADER)
    title(d, "jan tu")
    for txt, x in [("jan Kukesi", 820), ("jan Sintalo", 1360)]:
        d.text((x, 290), txt, font=font(52, True), fill=ACCENT)
    y = 390
    for i, (label, a, b) in enumerate([("tenpo sike (24.11.2026)", "20", "20"),
                                       ("Elo (11.2026)", "2710", "2782"),
                                       ("lipu FIDE", "nanpa 26", "nanpa 4")]):
        d.rounded_rectangle([86, y - 12, W - 86, y + 92], radius=14, fill=PANEL,
                            outline=ACCENT2 if i == 0 else None, width=4)
        d.text((110, y + 10), label, font=font(42), fill=TEXT if i == 0 else MUTED)
        for v, x in [(a, 820), (b, 1360)]:
            d.text((x, y + 4), v, font=font(56, True), fill=ACCENT2 if i == 0 else TEXT)
        y += 130
    d.text((96, 930), "tenpo pini ale la, jan pi utala ni li sin ni ala.", font=font(44, True), fill=TEXT)
    img.save(out / "tu-aka.png")


def head_to_head(out):
    rows = [("2018", "jan Sintalo li anpa e jan Kukesi", "1 : 0"),
            ("2022", "jan Sintalo li anpa e jan Kukesi", "1 : 0"),
            ("2026 · Wijk aan Zee", "pini sama", "½ : ½")]
    for stem, k in (("sona-a", 0), ("sona-b", 3), ("sona-c", 4)):
        img, d = canvas()
        header(d, HEADER)
        title(d, "musi suli 3 — tenpo pini")
        y = 330
        for i, (yr, txt, sc) in enumerate(rows):
            if i < k:
                d.rounded_rectangle([86, y - 12, W - 86, y + 92], radius=14, fill=PANEL)
                d.text((110, y + 14), yr, font=font(40), fill=MUTED)
                d.text((560, y + 8), txt, font=font(48, True), fill=TEXT)
                d.text((W - 110 - d.textlength(sc, font=font(52, True)), y + 6), sc, font=font(52, True), fill=ACCENT)
            y += 130
        if k >= 4:
            d.text((96, 760), "musi suli la, jan Kukesi li anpa e jan Sintalo: 0", font=font(60, True), fill=ACCENT2)
        d.text((96, 1000), "musi suli = klasika partio (classical)", font=font(32), fill=MUTED)
        img.save(out / f"{stem}.png")


def favorite(out):
    img, d = canvas()
    header(d, HEADER)
    centered(d, 330, "jan mute li pilin e ni:", 72, bold=False, fill=MUTED)
    centered(d, 470, "jan Sintalo li anpa e jan Kukesi", 96)
    centered(d, 700, "kulupu FIDE li toki e ni.", 40, bold=False, fill=MUTED)
    centered(d, 760, "Polymarket (23.11.2026): jan Sintalo ~3 / 4", 40, bold=False, fill=MUTED)
    img.save(out / "seme-a.png")
    img, d = canvas()
    header(d, HEADER)
    title(d, "utala pi jan tu li sama ala utala pi jan mute")
    cols = [("jan Kukesi", "utala 1 — anpa e jan Tin", "2024"),
            ("jan Sintalo", "utala ni li sin tawa ona", "2026")]
    for i, (nm, line, small) in enumerate(cols):
        x = 96 + i * 888
        d.rounded_rectangle([x, 330, x + 840, 760], radius=18, fill=PANEL)
        d.text((x + 40, 370), nm, font=font(64, True), fill=ACCENT)
        for j, ln in enumerate(wrap(d, line, font(58, True), 760)):
            d.text((x + 40, 480 + j * 72), ln, font=font(58, True), fill=TEXT)
        d.text((x + 40, 680), small, font=font(38), fill=MUTED)
    img.save(out / "seme-b.png")


DATOJ = {1: "24.11", 2: "25.11", 3: "26.11", 4: "28.11", 5: "29.11"}


def musi_1_5(out):
    """Партии 1–5 (раздел «3. musi»): конечные позиции и результаты. Общий счёт не пишем — устареет."""
    img, d = canvas()
    header(d, HEADER)
    centered(d, 120, "musi 1 – 5", 72)
    for i, n in enumerate(range(1, 6)):
        x = 96 + i * 352
        b, last, plies = game(n)
        d.rounded_rectangle([x - 10, 240, x + 330, 780], radius=18, fill=PANEL)
        bp = board_png(b, 300, lastmove=last)
        img.paste(bp, (x + 10, 260), bp)
        col = ACCENT if n == 5 else TEXT
        d.text((x + 15, 590), f"musi {n}", font=font(40, True), fill=col)
        d.text((x + 15, 645), "1 – 0" if n == 5 else "½ – ½", font=font(40, True), fill=col)
        d.text((x + 15, 705), f"{DATOJ[n]} · tawa {(plies + 1) // 2}", font=font(28), fill=MUTED)
    centered(d, 840, "musi 1 – 4: pini sama", 52, bold=False, fill=MUTED)
    centered(d, 920, "musi 5: jan Sintalo li anpa e jan Kukesi!", 60, fill=ACCENT2)
    img.save(out / "musi-1-5.png")


def comments(out):
    img, d = canvas()
    header(d, HEADER)
    centered(d, 200, "sina pilin e seme?", 72, fill=MUTED)
    centered(d, 360, "jan seme li anpa e jan ante?", 100)
    f = font(96, True)
    d.text((W / 2 - 80 - d.textlength("jan Kukesi", font=f), 560), "jan Kukesi", font=f, fill=TEXT)
    centered(d, 568, "anu", 70, bold=False, fill=MUTED)
    d.text((W / 2 + 80, 560), "jan Sintalo", font=f, fill=TEXT)
    centered(d, 800, "o sitelen lon anpa!", 64, fill=ACCENT2)
    img.save(out / "sitelen.png")


def end_screen(out):
    img, d = canvas()
    d.rectangle([0, 0, W, 8], fill=ACCENT)
    centered(d, 70, "tenpo suno kama la, musi nanpa wan li open", 52, fill=MUTED)
    centered(d, 140, "24.11.2026 · 15:00 (tenpo Senewa)", 40, bold=False, fill=ACCENT)
    # середина (y ≈ 220–850) пустая — под элементы конечной заставки YouTube
    centered(d, 920, "mi tawa. o awen pona!", 72)
    img.save(out / "pini.png")


def main(video_dir):
    out = Path(video_dir) / "bildoj/video"
    out.mkdir(parents=True, exist_ok=True)
    title_card(out)
    map_card(out)
    nasin(out)
    players(out)
    g14(out)
    two(out)
    head_to_head(out)
    favorite(out)
    musi_1_5(out)
    comments(out)
    end_screen(out)
    print(len(list(out.glob("*.png"))), "bildoj →", out)


if __name__ == "__main__":
    main(sys.argv[1])
