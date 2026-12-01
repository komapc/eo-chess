"""Карточки для ролика 06 (партия 6, Gukesh – Sindarov 0-1, жертва качества 13…Rxf3).

Запуск:  .venv/bin/python -I tools/cards_06.py videos/06-partio-6/bildoj
Фото — bildoj/fotoj/*.jpg: Гукеш и Синдаров — копии из ролика 05, Карлсен и Ананд 2013 — обрезки из data/fotoj
(авторы и лицензии — fotoj.json и data/fotoj/FONTOJ.txt).
Факты (источники — videos/06-partio-6/skripto.md, «Kontrolendaj punktoj»):
  - база мастеров Lichess (esploro/masters.json): после 2.Nf3 — 2…d6 242 681, 2…Nc6 141 364, 2…e6 118 921,
    2…g6 10 893 из 523 463; после 6…Nd5 — 441 партия, 7.Qe4 342, 7.Qb3 78, 7.Bd2 — 2;
  - часы — официальный PGN (partio-6.pgn, %clk): после 19.Ne4 Гукеш 27:39, после 19…Na5 Синдаров 34:01;
    после 23.Qg4 Гукеш 9:04 (Синдаров 27:49); после 25.Bxc4 Гукеш 6:36 (Синдаров 23:58);
  - камбэки с −2 и больше: Steinitz 1886 и 1892, Euwe 1935, Fischer 1972 (Chess.com);
  - Ченнаи 2013: Carlsen – Anand 6½ : 3½, после четырёх ничьих победы в 5-й и 6-й партиях;
  - 200 000 $ за победу в классической партии (Chess.com);
  - график оценки — evals.json (tools/evals.py, Stockfish), главная линия #0–#50.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, board_png, canvas, font, header  # noqa: E402
from cards_02 import Fotoj  # noqa: E402
from cards_03 import game  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HDR = "ŜAKLUDO · PARTIO 6 · 30.11.2026"
VIDEOS = {1: "youtu.be/GRgvkIzwz24", 2: "youtu.be/OSfVvtXZ79w", 3: "youtu.be/6N_9BGvNRbo", 4: "youtu.be/XrhuFo64zpA",
          5: "youtu.be/JOZsKVyJYiw"}
REZ = {1: "½ – ½", 2: "½ – ½", 3: "½ – ½", 4: "½ – ½", 5: "1 – 0", 6: "0 – 1"}
# обрезки для фото 2013 (data/fotoj → bildoj/fotoj), с запасом вокруг лица
FOTOJ_2013 = {"carlsen13": ("carlsen13-commons.jpg", (420, 180, 1020, 930), "Stefan64", "CC BY-SA 3.0",
                            "https://commons.wikimedia.org/wiki/File:MagnusCarlsen13a.jpg"),
              "anand13": ("anand13-commons.jpg", (430, 180, 1030, 930), "Stefan64", "CC BY-SA 3.0",
                          "https://commons.wikimedia.org/wiki/File:ViswanathanAnand13.jpg")}


def prepare_photos(out):
    """bildoj/fotoj: Гукеш и Синдаров из ролика 05 + обрезки 2013 года; fotoj.json дополняется."""
    fd = out / "fotoj"
    fd.mkdir(parents=True, exist_ok=True)
    src = ROOT / "videos/05-partio-5/bildoj/fotoj"
    cred = json.loads((src / "fotoj.json").read_text(encoding="utf-8"))
    for k in ("gukesh", "sindarov"):
        shutil.copy(src / f"{k}.jpg", fd / f"{k}.jpg")
    for k, (f, box, aut, perm, url) in FOTOJ_2013.items():
        Image.open(ROOT / "data/fotoj" / f).convert("RGB").crop(box).save(fd / f"{k}.jpg", quality=92)
        cred[k] = {"dosiero": f, "autoro": aut, "permesilo": perm, "url": url}
    (fd / "fotoj.json").write_text(json.dumps(cred, ensure_ascii=False, indent=1), encoding="utf-8")


def card_players(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Partio 6", font=font(84, True), fill=TEXT)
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
    d.text((96, 920), "Cologny (Ĝenevo) · la sesa el 14 partioj · Sindarov gvidas 3 : 2", font=font(46), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / "01-ludantoj.png")


def boards_row(d, img, games, y=240, highlight=None, links=True):
    """Ряд конечных позиций: номер партии, результат, число ходов (и ссылка на видео)."""
    w = 1728 // len(games)
    size = w - 52
    for i, n in enumerate(games):
        x = 96 + i * w
        b, last, plies = game(n)
        col = ACCENT if n == highlight else TEXT
        d.rounded_rectangle([x - 10, y, x + w - 22, y + size + 330], radius=18, fill=PANEL)
        bp = board_png(b, size, lastmove=last)
        img.paste(bp, (x + 10, y + 20), bp)
        yt = y + size + 40
        d.text((x + 15, yt), f"Partio {n}", font=font(36, True), fill=col)
        d.text((x + 15, yt + 50), f"{REZ[n]} · {(plies + 1) // 2} movoj", font=font(30, True), fill=col)
        if links and n in VIDEOS:
            d.text((x + 15, yt + 110), "Video:", font=font(24), fill=MUTED)
            d.text((x + 15, yt + 142), VIDEOS[n], font=font(25, True), fill=ACCENT)
            d.text((x + 15, yt + 186), f"eo.chess.lipu.dev/partioj/{n}/", font=font(19), fill=MUTED)


def card_previous(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Ĝis nun: kvar remisoj kaj unu venko", font=font(72, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5), highlight=5)
    d.text((96, 960), "Sindarov 3 : 2 Gukeŝ", font=font(64, True), fill=TEXT)
    img.save(out / "02-partioj-1-5.png")


def stat_card(out, name, title, sub, ply, rows, note, src):
    """Позиция из партии 6 и строки базы Lichess (ход, число партий, выделение)."""
    img, d = canvas()
    header(d, HDR)
    b, last, _ = game(6, ply)
    bp = board_png(b, 760, lastmove=last)
    img.paste(bp, (96, 170), bp)
    d.text((940, 170), title, font=font(72, True), fill=TEXT)
    d.text((944, 265), sub, font=font(40), fill=ACCENT)
    y = 360
    for mv, cnt, hl in rows:
        col = ACCENT2 if hl else TEXT
        d.rounded_rectangle([934, y - 10, 1830, y + 86], radius=14, fill=PANEL)
        d.text((964, y + 10), mv, font=font(48, True), fill=col)
        d.text((1300, y + 16), cnt, font=font(42, hl), fill=col)
        y += 112
    for i, line in enumerate(note):
        d.text((944, y + 20 + i * 50), line, font=font(38), fill=TEXT)
    d.text((96, 990), src, font=font(28), fill=MUTED)
    img.save(out / name)


def card_database(out, F):
    tot = 523463
    pc = lambda n: f"{n / tot * 100:.0f} %".replace(".", ",")  # noqa: E731
    stat_card(out, "03-datumbazo.png", "Post 2. Nf3", f"Lichess: {tot:,} majstraj partioj".replace(",", " "), 3,
              [("2… d6", pc(242681), False), ("2… Nc6", pc(141364), False), ("2… e6", pc(118921), False),
               ("2… g6", pc(10893), True)],
              ["2… g6 — nur ĉirkaŭ 2 % de la partioj:", "la „hiperakcelita drako“"],
              "Fonto: Lichess, majstraj partioj")
    stat_card(out, "03-datumbazo-b.png", "Post 6… Nd5", "Lichess: 441 majstraj partioj", 12,
              [("7. Qe4", "342 partioj", False), ("7. Qb3", "78 partioj", False), ("7. Bd2", "nur 2 partioj", True)],
              ["Gukeŝ elektis la maloftan 7. Bd2 —", "sed Sindarov estis preta."],
              "Fonto: Lichess, majstraj partioj")


def clock_card(out, F, name, title, gt, st, left):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), title, font=font(76, True), fill=TEXT)
    cols = [(96, "gukesh", "Gukeŝ", gt, ACCENT2), (1000, "sindarov", "Sindarov", st, TEXT)]
    for x, key, nm, t, col in cols:
        d.rounded_rectangle([x - 10, 250, x + 810, 820], radius=18, fill=PANEL)
        F.paste(img, key, x + 20, 280, 300, 400)
        d.text((x + 20, 700), nm, font=font(52, True), fill=TEXT)
        d.text((x + 360, 360), t, font=font(150, True), fill=col)
        d.text((x + 370, 560), "minutoj", font=font(44), fill=MUTED)
    d.text((96, 870), f"Ĝis la 40-a movo restis {left} movoj.", font=font(56, True), fill=TEXT)
    d.text((96, 975), "Fonto: oficiala PGN de FIDE (horloĝoj)", font=font(28), fill=MUTED)
    F.credit(d, ["gukesh", "sindarov"])
    img.save(out / name)


def card_clocks(out, F):
    clock_card(out, F, "04-horlogxo.png", "La horloĝo post 19… Na5", "27:39", "34:01", 21)
    clock_card(out, F, "04-horlogxo-b.png", "La horloĝo post 23. Qg4", "9:04", "27:49", 17)
    clock_card(out, F, "04-horlogxo-c.png", "La horloĝo post 25… Qxc4", "6:36", "23:58", 15)


def card_score(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Du venkoj sinsekve", font=font(76, True), fill=TEXT)
    boards_row(d, img, (1, 2, 3, 4, 5, 6), highlight=6, links=False)
    d.text((96, 830), "Sindarov 4 : 2 Gukeŝ", font=font(96, True), fill=TEXT)
    d.text((96, 960), "Restas ok partioj · la 7-a partio: 2.12.2026, Sindarov blanke", font=font(40), fill=MUTED)
    img.save(out / "05-poentaro.png")


def card_history(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 130), "Reveno post –2: nur kvarfoje", font=font(76, True), fill=TEXT)
    rows = [("1886", "Steinitz", "kontraŭ Zukertort"), ("1892", "Steinitz", "kontraŭ Ĉigorin"),
            ("1935", "Euwe", "kontraŭ Aljeĥin"), ("1972", "Fischer", "kontraŭ Spaskij")]
    y = 280
    for yr, who, vs in rows:
        d.rounded_rectangle([86, y - 10, 1830, y + 120], radius=16, fill=PANEL)
        d.text((130, y + 18), yr, font=font(72, True), fill=ACCENT)
        d.text((460, y + 18), who, font=font(72, True), fill=TEXT)
        d.text((1000, y + 34), vs, font=font(52), fill=MUTED)
        y += 150
    d.text((96, 900), "Matĉoj por la mondĉampioneco, en kiuj ludanto estis du aŭ pli da poentoj", font=font(36), fill=TEXT)
    d.text((96, 945), "malantaŭe — kaj tamen gajnis la titolon.", font=font(36), fill=TEXT)
    d.text((96, 1010), "Fonto: Chess.com", font=font(28), fill=MUTED)
    img.save(out / "06-historio.png")


def card_prize(out, F):
    img, d = canvas()
    header(d, HDR)
    d.text((96, 150), "Kiom valoras venko?", font=font(76, True), fill=TEXT)
    d.rounded_rectangle([86, 300, 1830, 640], radius=18, fill=PANEL)
    d.text((140, 330), "200 000 $", font=font(170, True), fill=ACCENT)
    d.text((146, 545), "por ĉiu venko en klasika partio", font=font(52), fill=TEXT)
    d.text((96, 720), "Sindarov jam gajnis: 2 × 200 000 $ = 400 000 $", font=font(64, True), fill=TEXT)
    d.text((96, 990), "Fonto: Chess.com", font=font(28), fill=MUTED)
    img.save(out / "07-premio.png")


def card_2013(out, F):
    img, d = canvas()
    header(d, HDR)
    for x, key, name in ((96, "carlsen13", "Carlsen"), (1324, "anand13", "Anand")):
        F.paste(img, key, x, 170, 500, 620)
        d.text((x + 250 - d.textlength(name, font=font(60, True)) / 2, 815), name, font=font(60, True), fill=TEXT)
    for s, f, y, col in (("Ĉenajo 2013", font(72, True), 200, TEXT), ("6½ : 3½", font(170, True), 330, ACCENT),
                         ("post kvar remisoj:", font(44), 600, MUTED), ("venkoj en la 5-a kaj 6-a partioj", font(44), 660, TEXT)):
        d.text((960 - d.textlength(s, font=f) / 2, y), s, font=f, fill=col)
    s, f = "Carlsen fariĝis mondĉampiono", font(52, True)
    d.text((960 - d.textlength(s, font=f) / 2, 920), s, font=f, fill=TEXT)
    F.credit(d, ["carlsen13", "anand13"], y=1012)
    img.save(out / "08-cxenajo-2013.png")


def card_eval(out, F):
    """График оценки Stockfish по главной линии (за белых, обрезано до ±5)."""
    ev = out.parent / "evals.json"
    if not ev.exists():
        print("  ⚠ evals.json mankas — 09-takso.png ne farita (tools/evals.py)")
        return
    vals = []
    for e in json.loads(ev.read_text(encoding="utf-8"))[:51]:
        v = e["cp"] / 100 if e["cp"] is not None else (10 if (e["mate"] or 0) > 0 else -10)
        vals.append(max(-5, min(5, v)))
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "La takso de Stockfish", font=font(72, True), fill=TEXT)
    x0, x1, y0, y1 = 200, 1820, 260, 900
    ym = (y0 + y1) / 2
    sx = (x1 - x0) / (len(vals) - 1)
    sy = (y1 - y0) / 10
    d.rounded_rectangle([x0 - 110, y0 - 30, x1 + 30, y1 + 30], radius=18, fill=PANEL)
    for p in (-4, -2, 0, 2, 4):
        y = ym - p * sy
        d.line([(x0, y), (x1, y)], fill=MUTED if p == 0 else (60, 72, 66), width=3 if p == 0 else 1)
        d.text((x0 - 90, y - 20), f"{p:+d}" if p else "0", font=font(32), fill=MUTED)
    pts = [(x0 + i * sx, ym - v * sy) for i, v in enumerate(vals)]
    d.polygon([(x0, ym)] + pts + [(pts[-1][0], ym)], fill=(70, 84, 76))
    d.line(pts, fill=TEXT, width=6, joint="curve")
    for ply, lab, col, left in ((26, "13… Rxf3", ACCENT, False), (41, "21. Qe2?", ACCENT2, True),
                                (45, "23. Qg4??", ACCENT2, True)):
        x, y = pts[ply]
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col)
        tw = d.textlength(lab, font=font(36, True))
        d.text((x - tw - 28, y - 24) if left else (x - tw / 2, y - 70), lab, font=font(36, True), fill=col)
    d.text((x0, y1 + 50), "supre — pli bone por blanko   ·   malsupre — por nigro   ·   movoj 1–25", font=font(32), fill=MUTED)
    d.text((96, 1010), "Taksoj: Stockfish (peonoj; limigitaj al ±5)", font=font(28), fill=MUTED)
    img.save(out / "09-takso.png")


WIKI = [("sicilia-defendo.png", "Sicilia_defendo", "Sicilia defendo", (380, 1480))]   # без баннера: заголовок, доска, начало

DRAKO = [("drako-mapo.png", "Draco constellation map.svg"), ("drako-foto.jpg", "DracoCC.jpg")]   # обе — из статьи eo.wikipedia


def card_drako(out, F):
    """Созвездие Дракон: карта звёзд и фото неба из статьи «Drako (konstelacio)» (Commons, CC BY-SA 3.0)."""
    import urllib.parse
    import urllib.request
    vd = out / "vikipedio"
    vd.mkdir(exist_ok=True)
    ims = []
    for name, f in DRAKO:
        if not (vd / name).exists():
            q = urllib.parse.urlencode({"action": "query", "titles": f"File:{f}", "prop": "imageinfo",
                                        "iiprop": "url", "iiurlwidth": 1600, "format": "json"})
            h = {"User-Agent": "eo-chess-cards/1.0"}
            r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://commons.wikimedia.org/w/api.php?{q}", headers=h)))
            url = next(iter(r["query"]["pages"].values()))["imageinfo"][0]["thumburl"]
            (vd / name).write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=h)).read())
        ims.append(Image.open(vd / name).convert("RGB"))
    img, d = canvas()
    header(d, HDR)
    d.text((96, 120), "Drako — stelfiguro de la norda ĉielo", font=font(60, True), fill=TEXT)
    H = 760
    ims = [im.resize((round(im.width * H / im.height), H), Image.LANCZOS) for im in ims]
    x = (1920 - sum(im.width for im in ims) - 40) // 2
    for im in ims:
        d.rounded_rectangle([x - 6, 214, x + im.width + 6, 220 + H + 6], radius=10, fill=MUTED)
        img.paste(im, (x, 220))
        x += im.width + 40
    url = "eo.wikipedia.org/wiki/Drako_(konstelacio)"
    d.text((96, 998), url, font=font(36, True), fill=ACCENT)
    d.text((96, 1044), "Mapo: Torsten Bronger, Kxx · Foto: Till Credner, AlltheSky.com · CC BY-SA 3.0 · Wikimedia Commons",
           font=font(24), fill=MUTED)
    img.save(vd / "drako-konstelacio.png")


def card_wiki(out, F):
    """Скриншоты мобильной Википедии на эсперанто (Chrome без окна; кэш — bildoj/vikipedio/*-ekrano.png)."""
    import subprocess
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
        url = f"eo.wikipedia.org/wiki/{page}"                  # полный адрес статьи — его же даём в описании ролика
        d.text((96, 1000), url, font=font(36, True), fill=ACCENT)
        d.text((110 + d.textlength(url, font=font(36, True)), 1008), f"· Vikipedio: {title} · CC BY-SA 4.0",
               font=font(28), fill=MUTED)
        img.save(vd / name)


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prepare_photos(out)
    F = Fotoj(out)
    for f in (card_players, card_previous, card_database, card_clocks, card_score, card_history, card_prize,
              card_2013, card_eval, card_wiki, card_drako):
        f(out, F)
    print("preta:", ", ".join(sorted(p.name for p in out.glob("0*.png"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
