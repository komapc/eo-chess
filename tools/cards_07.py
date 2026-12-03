"""Карточки для ролика 07 (партия 7, Sindarov – Gukesh ½–½, французская защита, разменный вариант).

Запуск:  .venv/bin/python -I tools/cards_07.py videos/07-partio-7/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 06 (авторы и лицензии — fotoj.json).
Факты (источники — videos/07-partio-7/skripto.md, «Kontrolendaj punktoj», и faktoj.md):
  - база мастеров Lichess (esploro/masters.json): после 2…d5 — 144 716 партий: 3.Nc3 72 929, 3.Nd2 45 317,
    3.e5 16 495, 3.exd5 8 541 (≈ 6 %);
  - часы — PGN трансляции (partio-7.pgn, %clk): после 39-го хода Синдаров 1:44, Гукеш 2:05;
    36.Rg2 — 2:25 после хода, 40.Rg4 — 0:08 (+30 мин +30 с);
  - «Gukesh recovers with a confident draw» — FIDE; «He put pressure until the end» — Синдаров (The Guardian);
    «Sindarov Holds With No Mistakes» — Chess.com; Неиксанс — Chess.com; «kept his composure when it mattered most» —
    The Guardian;
  - счёт после 7 партий 4½ : 2½; для победы нужно 7½ (Синдарову ещё 3, Гукешу 5), осталось 7 партий;
  - календарь — тот же, что на сайте (cards_00.card_calendar), партия 8 — четверг 3.12;
  - 1935, Euwe – Aljeĥin (en.wikipedia «World Chess Championship 1935»): после 19 партий 8½ : 10½, итог 15½ : 14½ из 30;
  - Botvinnik, Korĉnoj, Petrosjan — en.wikipedia «French Defence»;
  - 2024, партия 5 (data/wcc2024.pgn): Gukesh – Ding ½–½, 40 ходов, 1.e4 e6 2.d4 d5 3.exd5 exd5 4.Nf3 Nf6;
    48 французских в матчах за титул — Chess.com.
Фото Эйве, Ботвинника, Петросяна, Корчного — data/fotoj (homoj.json, обрезка по «skatolo»); Алехин и Дин — из ролика 02.
Весёлые карточки (08–10) — фото + эмодзи Noto Color Emoji (как торт и колпак в tools/video_partio.py).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import chess.pgn
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, card_calendar, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402
from video_partio import emoji, wrap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 7 · 2.12.2026"
VIDEOS = {1: "youtu.be/GRgvkIzwz24", 2: "youtu.be/OSfVvtXZ79w", 3: "youtu.be/6N_9BGvNRbo", 4: "youtu.be/XrhuFo64zpA",
          5: "youtu.be/JOZsKVyJYiw", 6: "youtu.be/nIhYQoqAYzQ"}
REZ = {1: "½ – ½", 2: "½ – ½", 3: "½ – ½", 4: "½ – ½", 5: "1 – 0", 6: "0 – 1", 7: "½ – ½"}
RED = (217, 69, 58)
WIKI = [("franca-defendo.png", "Franca_defendo", "Franca defendo", (380, 1240))]   # до «Historio»: там «per telegrafo» — расходится с текстом


def prepare_photos(out):
    fd = out / "fotoj"
    fd.mkdir(parents=True, exist_ok=True)
    res = {}
    for vid, keys in (("06-partio-6", ("gukesh", "sindarov")), ("02-partio-2", ("aljehin", "ding"))):
        src = ROOT / f"videos/{vid}/bildoj/fotoj"
        cred = json.loads((src / "fotoj.json").read_text(encoding="utf-8"))
        for k in keys:
            shutil.copy(src / f"{k}.jpg", fd / f"{k}.jpg")
            res[k] = cred[k]
    homoj = json.loads((ROOT / "data/fotoj/homoj.json").read_text(encoding="utf-8"))
    for k, h in (("euwe", "euwe"), ("botvinnik", "botvinnik62"), ("petrosjan", "petrosjan62"), ("korcxnoj", "korcxnoj")):
        e = homoj[h]                                          # «Foto: Harry Pot / Anefo · CC BY-SA 3.0 nl»
        Image.open(ROOT / "data/fotoj" / e["dosiero"]).convert("RGB").crop(e["skatolo"]).save(fd / f"{k}.jpg", quality=92)
        autoro, permesilo = e["foto"].removeprefix("Foto: ").split(" · ")
        res[k] = {"dosiero": e["dosiero"], "autoro": autoro, "permesilo": permesilo}
    (fd / "fotoj.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


def paste_emoji(img, ch, x, y, size, angle=0):
    e = emoji(ch, size)
    if angle:
        e = e.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.paste(e, (x, y), e)


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 7", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la sepa el 14 partioj · Sindarov gvidas 4 : 2", font=font(46), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "01-ludantoj.png")


def boards_row(d, img, games, y=240, highlight=None, links=True, mystery=None):
    """Ряд конечных позиций; mystery — номер партии, у которой вместо доски «?» (результат не называем)."""
    w = 1728 // len(games)
    size = w - 52
    for i, n in enumerate(games):
        x = 96 + i * w
        col = ACCENT if n == highlight else TEXT
        d.rounded_rectangle([x - 10, y, x + w - 22, y + size + (330 if links else 190)], radius=18, fill=PANEL)
        yt = y + size + 40
        if n == mystery:
            d.rounded_rectangle([x + 10, y + 20, x + 10 + size, y + 20 + size], radius=12, outline=ACCENT2, width=4)
            q = font(int(size * 0.7), True)
            d.text((x + 10 + size / 2 - d.textlength("?", font=q) / 2, y + 20 + size * 0.08), "?", font=q, fill=ACCENT2)
            d.text((x + 15, yt), f"Partio {n}", font=font(36, True), fill=ACCENT2)
            d.text((x + 15, yt + 50), "ĉi tiu video", font=font(30, True), fill=ACCENT2)
            continue
        b, last, plies = game(n)
        bp = board_png(b, size, lastmove=last)
        img.paste(bp, (x + 10, y + 20), bp)
        d.text((x + 15, yt), f"Partio {n}", font=font(36, True), fill=col)
        d.text((x + 15, yt + 50), REZ[n], font=font(34, True), fill=col)
        d.text((x + 15, yt + 96), f"{(plies + 1) // 2} movoj", font=font(28), fill=MUTED)
        if links and n in VIDEOS:
            d.text((x + 15, yt + 110), "Video:", font=font(24), fill=MUTED)
            d.text((x + 15, yt + 142), VIDEOS[n], font=font(25, True), fill=ACCENT)


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: kvar remisoj kaj du venkoj de Sindarov", font=font(68, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7), highlight=6, links=False, mystery=7)
    d.text((96, 830), "Sindarov 4 : 2 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Videoj pri ĉiuj partioj: ĉi tiu kanalo kaj eo.chess.lipu.dev/partioj/", font=font(40),
           fill=MUTED)
    img.save(out / "02-partioj-1-6.png")


def card_database(out, F):
    tot = 144716
    pc = lambda n: f"{n / tot * 100:.0f} %"  # noqa: E731
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(7, 4)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), "Post 2… d5", font=font(72, True), fill=TEXT)
    d.text((944, 265), f"Lichess: {tot:,} majstraj partioj".replace(",", " "), font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in [("3. Nc3", pc(72929), False), ("3. Nd2", pc(45317), False), ("3. e5", pc(16495), False),
                        ("3. exd5", pc(8541), True)]:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1300, y + 16), cnt, font=font(42, hl), fill=col)
        y += 112
    for i, line in enumerate(["3. exd5 — la interŝanĝa varianto:", "simetria kaj trankvila"]):
        d.text((944, y + 20 + i * 50), line, font=font(38), fill=TEXT)
    d.text((96, 990), "Fonto: Lichess, majstraj partioj", font=font(28), fill=MUTED)
    img.save(out / "03-datumbazo.png")


def card_clocks(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "La horloĝo post 39… Nxf8", font=font(76, True), fill=TEXT)
    for x, key, nm, t in [(96, "sindarov", "Sindarov", "1:44"), (1000, "gukesh", "Gukeŝ", "2:05")]:
        d.rounded_rectangle([x - 10, 250, x + 810, 820], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 280, 300, 400)
        d.text((x + 20, 700), nm, font=font(52, True), fill=TEXT)
        d.text((x + 360, 360), t, font=font(150, True), fill=ACCENT2)
        d.text((x + 370, 560), "minutoj", font=font(44), fill=MUTED)
    d.text((96, 870), "Ĝis la 40-a movo restis unu movo.", font=font(56, True), fill=TEXT)
    d.text((96, 975), "Fonto: horloĝoj de la elsendo (Lichess)", font=font(28), fill=MUTED)
    F.credit(d, ["sindarov", "gukesh"])
    img.save(out / "04-horlogxo.png")


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Duono de la matĉo: 7 el 14 partioj", font=font(72, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6, 7), highlight=7, links=False)
    d.text((96, 830), "Sindarov 4½ : 2½ Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Por venki necesas 7½ poentoj: al Sindarov mankas 3, al Gukeŝ — 5 · restas 7 partioj",
           font=font(40), fill=MUTED)
    img.save(out / "06-poentaro.png")


def card_calendar_half(out, F):
    """Календарь с сайта: сыгранные партии с результатами, следующая (8-я, четверг) — в рамке, внизу — полоса 7/14."""
    rez = {n: ("remiso", MUTED) for n in (1, 2, 3, 4, 7)}
    rez.update({5: ("Sindarov", ACCENT2), 6: ("Sindarov", ACCENT2)})                # кто выиграл

    def sube(d):
        x0, x1, y0 = 96, 1824, 962
        d.rounded_rectangle([x0, y0, x1, y0 + 60], radius=30, fill=PANEL)
        d.rounded_rectangle([x0, y0, x0 + (x1 - x0) // 2, y0 + 60], radius=30, fill=ACCENT)
        d.text((x0 + 28, y0 + 8), "7 el 14 partioj", font=font(36, True), fill=(12, 18, 15))
        d.text((x0 + (x1 - x0) // 2 + 28, y0 + 8), "Sindarov 4½ : 2½ Gukeŝ", font=font(36, True), fill=TEXT)
    card_calendar(out, "07-kalendaro.png", rez=rez, titolo="Duono de la matĉo pasis", hdr=HDR, sube=sube)


def brick_wall(d, box, rows=4):
    """Мультяшная кирпичная стена в рамке box."""
    x0, y0, x1, y1 = box
    rh = (y1 - y0) / rows
    bw = rh * 2.1
    for r in range(rows):
        y = y0 + r * rh
        off = 0 if r % 2 == 0 else -bw / 2
        x = x0 + off
        while x < x1:
            a, b = max(x, x0), min(x + bw, x1)
            if b - a > 8:
                d.rounded_rectangle([a + 3, y + 3, b - 3, y + rh - 3], radius=6, fill=(176, 74, 52),
                                    outline=(120, 48, 34), width=3)
            x += bw


def quote_lines(d, x, y, text, size, color, width, gap=14, maxl=4):
    for i, ln in enumerate(wrap(d, text, font(size, True), width)[:maxl]):
        d.text((x, y + i * (size + gap)), ln, font=font(size, True), fill=color)
    return y + min(maxl, len(wrap(d, text, font(size, True), width))) * (size + gap)


def card_gukesh(out, F):
    """Похвала Гукешу: «Ne rompiĝis!» — фото, бицепс и огонь."""
    img, d = canvas()
    header(d, HDR)
    d.rounded_rectangle([86, 150, 746, 950], radius=22, fill=PANEL)
    F.paste(img, "gukesh", 116, 180, 600, 740)
    paste_emoji(img, "💪", 520, 690, 230, angle=-8)
    paste_emoji(img, "🔥", 92, 120, 120)
    x = 840
    d.text((x, 170), "Ne rompiĝis!", font=font(120, True), fill=ACCENT2)
    y = quote_lines(d, x, 330, "Post du malvenkoj sinsekve — denove batalema ŝako, eĉ per la nigraj.", 50, TEXT, 980)
    y += 40
    d.rounded_rectangle([x - 20, y, 1840, y + 150], radius=16, fill=PANEL)
    d.text((x + 10, y + 20), "FIDE:", font=font(34), fill=MUTED)
    d.text((x + 10, y + 66), "„Gukesh recovers with a confident draw“", font=font(42, True), fill=ACCENT)
    y += 180
    d.rounded_rectangle([x - 20, y, 1840, y + 150], radius=16, fill=PANEL)
    d.text((x + 10, y + 20), "Sindarov (The Guardian):", font=font(34), fill=MUTED)
    d.text((x + 10, y + 66), "„Li premis ĝis la fino.“", font=font(42, True), fill=ACCENT)
    F.credit(d, ["gukesh"])
    img.save(out / "08-gukesh-laudo.png")


def card_sindarov(out, F):
    """Похвала Синдарову: «La perfekta defendo» — фото за кирпичной стеной со щитом и «0 eraroj»."""
    img, d = canvas()
    header(d, HDR)
    d.rounded_rectangle([86, 150, 746, 950], radius=22, fill=PANEL)
    F.paste(img, "sindarov", 116, 180, 600, 740)
    brick_wall(d, (106, 700, 726, 940), rows=4)
    paste_emoji(img, "🛡️", 560, 560, 200, angle=6)
    s = "0 eraroj"
    f = font(64, True)
    d.rounded_rectangle([140, 770, 160 + d.textlength(s, font=f) + 20, 860], radius=14, fill=(255, 255, 255))
    d.text((160, 780), s, font=f, fill=(120, 48, 34))
    x = 840
    d.text((x, 170), "La perfekta defendo", font=font(100, True), fill=ACCENT2)
    d.rounded_rectangle([x - 20, 330, 1840, 470], radius=16, fill=PANEL)
    d.text((x + 10, 345), "Chess.com:", font=font(34), fill=MUTED)
    d.text((x + 10, 395), "„Sindarov Holds With No Mistakes“", font=font(44, True), fill=ACCENT)
    d.rounded_rectangle([x - 20, 500, 1840, 790], radius=16, fill=PANEL)
    d.text((x + 10, 515), "GM Arturs Neiksans (Chess.com):", font=font(34), fill=MUTED)
    quote_lines(d, x + 10, 570, "„Sindarov simple neniam eraris en ĉi tiu partio.“", 52, TEXT, 940)
    d.text((x, 830), "Laŭ la komputilo: neniu malprecizaĵo.", font=font(40), fill=MUTED)
    F.credit(d, ["sindarov"])
    img.save(out / "09-sindarov-muro.png")


def card_calm(out, F):
    """Хладнокровие: 😎 и часы 2:25 (36. Rg2) и 0:08 (40. Rg4)."""
    img, d = canvas()
    header(d, HDR)
    paste_emoji(img, "😎", 120, 230, 420)
    paste_emoji(img, "⏱️", 430, 560, 170, angle=-12)
    d.text((660, 150), "Trankvile!", font=font(120, True), fill=ACCENT2)
    for i, (t, mv, col) in enumerate([("2:25", "36. Rg2", TEXT), ("0:08", "40. Rg4", RED)]):
        x = 660 + i * 600
        d.rounded_rectangle([x - 10, 330, x + 540, 700], radius=18, fill=PANEL)
        d.text((x + 30, 350), "sur la horloĝo", font=font(36), fill=MUTED)
        d.text((x + 30, 400), t, font=font(160, True), fill=col)
        d.text((x + 30, 600), mv, font=font(56, True), fill=ACCENT)
    d.rounded_rectangle([650, 750, 1840, 930], radius=16, fill=PANEL)
    d.text((680, 768), "The Guardian:", font=font(34), fill=MUTED)
    d.text((680, 818), "„kept his composure when it mattered most“", font=font(48, True), fill=ACCENT)
    d.text((96, 990), "Horloĝoj: elsendo de Lichess · post la 40-a movo: +30 minutoj", font=font(28), fill=MUTED)
    img.save(out / "10-trankvile.png")


def card_wiki(out, F):
    """Скриншот мобильной Википедии на эсперанто (Chrome без окна; кэш — bildoj/vikipedio/*-ekrano.png)."""
    vd = out / "vikipedio"
    vd.mkdir(exist_ok=True)
    for name, page, title, (top, bot) in WIKI:
        shot = vd / name.replace(".png", "-ekrano.png")
        if not shot.exists():
            subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--user-data-dir={vd / 'profilo'}", "--window-size=900,1300", "--force-device-scale-factor=2",
                            f"--screenshot={shot}", f"https://eo.m.wikipedia.org/wiki/{page}"],
                           check=True, capture_output=True, timeout=90)
        ph = Image.open(shot).convert("RGB").crop((0, top, 1800, bot))
        s = 860 / ph.height
        ph = ph.resize((round(ph.width * s), 860), Image.LANCZOS)
        img, d = canvas()
        header(d, HDR)
        x = (1920 - ph.width) // 2
        d.rounded_rectangle([x - 8, 112, x + ph.width + 8, 112 + 860 + 16], radius=14, fill=MUTED)
        img.paste(ph, (x, 120))
        url = f"eo.wikipedia.org/wiki/{page}"
        d.text((96, 1000), url, font=font(36, True), fill=ACCENT)
        d.text((110 + d.textlength(url, font=font(36, True)), 1008), f"· Vikipedio: {title} · CC BY-SA 4.0",
               font=font(28), fill=MUTED)
        img.save(vd / name)


def card_french(out, F):
    """«Ĝin ofte ludis Botvinnik, Korĉnoj kaj Petrosjan»."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Ĝin ofte ludis:", font=font(84, True), fill=TEXT)
    cols = (("botvinnik", "Miĥail Botvinnik", "1911–1995"), ("korcxnoj", "Viktor Korĉnoj", "1931–2016"),
            ("petrosjan", "Tigran Petrosjan", "1929–1984"))
    for i, (key, name, yrs) in enumerate(cols):
        x = 96 + i * 590
        F.paste(img, key, x, 260, 520, 620, top=0.1)
        d.text((x, 895), name, font=font(46, True), fill=TEXT)
        d.text((x, 955), yrs, font=font(32), fill=MUTED)
    F.credit(d, ["botvinnik", "korcxnoj", "petrosjan"], y=1030)
    img.save(out / "05-francaj-ludantoj.png")


def card_euwe(out, F):
    """1935: Эйве отставал на 2 очка после 19 партий и всё же выиграл — но матч был из 30 партий."""
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "1935: Euwe – Aljeĥin", font=font(84, True), fill=TEXT)
    for x, key, name in ((96, "euwe", "Max Euwe"), (556, "aljehin", "Aleksandr Aljeĥin")):
        F.paste(img, key, x, 270, 430, 580, top=0.1)
        d.text((x, 865), name, font=font(40, True), fill=TEXT)
    x = 1080
    d.text((x, 280), "post 19 partioj", font=font(44), fill=MUTED)
    d.text((x, 330), "8½ : 10½", font=font(120, True), fill=RED)
    d.text((x, 500), "fine", font=font(44), fill=MUTED)
    d.text((x, 550), "15½ : 14½", font=font(120, True), fill=ACCENT)
    d.text((x, 720), "Euwe — mondĉampiono", font=font(48, True), fill=TEXT)
    d.text((x, 790), "sed el 30 partioj, ne 14", font=font(44), fill=MUTED)
    d.text((96, 975), "Fonto: Vikipedio (angla), World Chess Championship 1935", font=font(24), fill=MUTED)
    F.credit(d, ["euwe", "aljehin"], y=1022)
    img.save(out / "11-euwe-1935.png")


def card_ding(out, F):
    """2024, партия 5: та же разменная французская — тогда белыми играл сам Гукеш."""
    with (ROOT / "data/wcc2024.pgn").open(encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)).headers["Round"].split(".")[0] != "5":
            pass
    moves = list(g.mainline_moves())
    b = g.board()
    for m in moves[:6]:
        b.push(m)
    img, d = canvas()
    header(d, HDR)
    bp = board_png(b, 760, lastmove=moves[5])
    img.paste(bp, (96, 170), bp)
    x = 940
    d.text((x, 160), "2024 · partio 5", font=font(72, True), fill=TEXT)
    d.text((x + 4, 255), f"Gukeŝ – Ding · {g.headers['Result'].replace('1/2', '½').replace('-', ' – ')} · "
                         f"{(len(moves) + 1) // 2} movoj", font=font(40), fill=ACCENT)
    for px, key, role in ((x + 4, "gukesh", "blanke: Gukeŝ"), (x + 404, "ding", "nigre: Ding Liren")):
        F.paste(img, key, px, 340, 360, 400, top=0.1)
        d.text((px, 752), role, font=font(36, True), fill=TEXT)
    d.text((x + 4, 830), b.root().variation_san(moves[:8]), font=font(36), fill=TEXT)
    d.text((x + 4, 885), "La sama interŝanĝa varianto — tiam Gukeŝ ludis blanke", font=font(32), fill=MUTED)
    d.text((96, 975), "Fonto: Chess.com (48 francaj defendoj en matĉoj por la titolo) · partio: FIDE", font=font(24),
           fill=MUTED)
    F.credit(d, ["gukesh", "ding"], y=1022)
    img.save(out / "12-gukesh-ding-2024.png")


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_players, card_previous, card_database, card_clocks, card_score, card_calendar_half,
              card_gukesh, card_sindarov, card_calm, card_wiki, card_french, card_euwe, card_ding):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
