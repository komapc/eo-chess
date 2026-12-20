"""Карточки для ролика «La ŝaka semajno» 2 (14–20.12.2026): videos/semajno-2026-51/bildoj/*.png.

Запуск:  .venv/bin/python -I tools/cards_s51.py
Фото — Wikimedia Commons (те же File:, что в блоге, но 1200 px), кэш bildoj/fotoj/ + fotoj.json (автор, лицензия).
Карточка-новость = серия nomo-0.png, nomo-1.png …: каждый следующий кадр добавляет пункт или фото; в skripto.md
кадр N ставится на слово: [EKRANO: bildoj/02a-1.png ĉe „Fabiano Caruana“] — факт появляется ровно на слове.
Факты — из блога blogo/2026-12-19-semajno-2026-51.md (там сноски). Знаков «−» и «→» в шрифте нет.
"""
import io
import json
import sys
import urllib.parse
from pathlib import Path

import chess
import chess.svg
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, W, board_png, canvas, font, header, wrap  # noqa: E402
from commons_bildo import LIBERAJ, curl, teksto  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "videos/semajno-2026-51"
OUT = D / "bildoj"
HDR = "ŜAKLUDO · LA ŜAKA SEMAJNO 2 · 14–20.12.2026"
PERM = {"CC BY 4.0": "CC BY 4.0", "CC BY-SA 4.0": "CC BY-SA 4.0", "CC BY-SA 3.0": "CC BY-SA 3.0", "CC BY-SA 2.0": "CC BY-SA 2.0"}
# ключ: (File: в Commons, короткое имя автора, доля высоты сверху при обрезке — чтобы не резать голову)
FOTOJ = {
    "sindarov": ("File:Javokhir Sindarov in 2026 (cropped).jpg", "TheBoburshokh", 0.10),
    "caruana": ("File:Fabiano Caruana in 2025.jpg", "Frans Peeters", 0.12),
    "kramnik": ("File:VladimirKramnik11.jpg", "Stefan64", 0.10),
    "topalov": ("File:VeselinTopalov12a.jpg", "Stefan64", 0.10),
    "sxevcxenko": ("File:2022-Kirill-Shevchenko.JPG", "Krzysztof Szeląg", 0.15),
    "navara": ("File:DavidNavara23.jpg", "Stefan64", 0.12),
    "kairo": ("File:Cairo Skyline (2020).jpg", "Faris El-Gwely", 0.5),
    "zamenhof": ("File:Ludwig Zamenhof monument, Bialystok 1.jpg", "Ymblanter", 0.2),
    "carlsen": ("File:Magnus Carlsen in 2025.jpg", "Miroslav.vajdic", 0.10),
    "maurizzi": ("File:MarcandriaMaurizzi23.jpg", "Stefan64", 0.10),
}


def fotoj():
    """Скачать недостающие фото (1200 px) и записать автора и лицензию в fotoj.json."""
    fd = OUT / "fotoj"
    fd.mkdir(parents=True, exist_ok=True)
    jp = fd / "fotoj.json"
    cred = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
    for k, (titolo, auxtoro, _) in FOTOJ.items():
        if (fd / f"{k}.jpg").exists() and k in cred:
            continue
        q = urllib.parse.urlencode({"action": "query", "titles": titolo, "prop": "imageinfo", "format": "json",
                                    "formatversion": 2, "iiprop": "url|extmetadata", "iiurlwidth": 1200})
        ii = json.loads(curl("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"][0]["imageinfo"][0]
        m = {kk: teksto(v.get("value")) for kk, v in ii["extmetadata"].items()}
        perm = m.get("LicenseShortName", "")
        if not LIBERAJ.match(perm):
            raise SystemExit(f"{titolo}: permesilo {perm!r}")
        Image.open(io.BytesIO(curl(ii.get("thumburl") or ii["url"]))).convert("RGB").save(fd / f"{k}.jpg", quality=92)
        cred[k] = {"autoro": auxtoro, "permesilo": perm, "commons": titolo, "pagxo": ii["descriptionurl"]}
        print(f"foto {k}: {auxtoro} · {perm}")
    jp.write_text(json.dumps(cred, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return cred


CRED = {}


def paste(img, key, x, y, w, h):
    """Фото под рамку w×h (обрезка по центру, по высоте — доля FOTOJ[key][2]) со скруглёнными углами."""
    ph = Image.open(OUT / "fotoj" / f"{key}.jpg").convert("RGB")
    s = max(w / ph.width, h / ph.height)
    ph = ph.resize((round(ph.width * s), round(ph.height * s)), Image.LANCZOS)
    cx, cy = (ph.width - w) // 2, round((ph.height - h) * FOTOJ[key][2])
    ph = ph.crop((cx, cy, cx + w, cy + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=255)
    img.paste(ph, (x, y), mask)


def credit(d, keys, y=1030):
    if keys:
        parts = [f"{CRED[k]['autoro']}, {PERM.get(CRED[k]['permesilo'], CRED[k]['permesilo'])}" for k in dict.fromkeys(keys)]
        d.text((96, y), ("Foto" if len(parts) == 1 else "Fotoj") + " (Wikimedia Commons): " + " · ".join(parts),
               font=font(24), fill=MUTED)


STILOJ = {  # стиль пункта: (размер, жирный, цвет, межстрочный)
    "granda": (150, True, ACCENT2, 1.05),
    "meza": (84, True, ACCENT2, 1.1),
    "normala": (52, False, TEXT, 1.3),
    "forta": (54, True, TEXT, 1.3),
    "citajxo": (54, True, ACCENT2, 1.28),
    "ligilo": (60, True, ACCENT2, 1.2),
    "malgranda": (42, False, MUTED, 1.3),
}


def serio(nomo, supro, titolo, eroj, fotoj=()):
    """Карточка-новость, кадры nomo-0…nomo-N. fotoj: [(ключ, подпись, кадр)] — 1 фото во всю высоту слева или 2 рядом;
    eroj: [(стиль, текст, кадр)] — пункты справа (без фото — на всю ширину). Место каждого элемента одно во всех
    кадрах серии: появляется, но ничего не сдвигает."""
    n_kadroj = 1 + max([k for *_, k in eroj] + [k for *_, k in fotoj] + [0])
    x = 880 if fotoj else 96
    wmax = W - 90 - x
    for n in range(n_kadroj):
        img, d = canvas()
        header(d, HDR)
        if len(fotoj) == 1:
            key, sub, k = fotoj[0]
            if n >= k:
                paste(img, key, 96, 130, 720, 800 if sub else 870)
                if sub:
                    d.text((96, 948), sub, font=font(44, True), fill=TEXT)
        else:
            for j, (key, sub, k) in enumerate(fotoj):
                fx = 96 + j * 375
                if n >= k:
                    paste(img, key, fx, 130, 345, 700)
                    for i, ln in enumerate(wrap(d, sub, font(38, True), 345)[:2]):
                        d.text((fx, 850 + i * 48), ln, font=font(38, True), fill=TEXT)
        y = 140
        d.text((x, y), supro, font=font(36, True), fill=ACCENT)
        y += 70
        for ln in wrap(d, titolo, font(76, True), wmax):
            d.text((x, y), ln, font=font(76, True), fill=TEXT)
            y += 92
        y += 36
        for stilo, txt, k in eroj:
            size, bold, col, lh = STILOJ[stilo]
            f = font(size, bold)
            lines = wrap(d, txt, f, wmax)
            if n >= k:
                for ln in lines:
                    if stilo == "granda":
                        d.text((x + 5, y + 5), ln, font=f, fill=(0, 0, 0))
                    d.text((x, y), ln, font=f, fill=col)
                    y += round(size * lh)
            else:
                y += round(size * lh) * len(lines)
            y += 22
        credit(d, [key for key, _, k in fotoj if n >= k])
        img.save(OUT / f"{nomo}-{n}.png")


def teaser(nomo, granda, sub, board=None, arrows=(), foto=None, emo=None, plato=None):
    """Тизер (как в роликах 11–13): слева доска, фото или большой эмодзи, справа крупная фраза и подпись."""
    img, d = canvas()
    if board is not None:
        bd = board_png(board, 1000, arrows=arrows)
        img.paste(bd, (40, 40), bd)
    elif foto:
        paste(img, foto, 60, 60, 960, 960)
    if emo:
        from video_partio import emoji
        e = emoji(emo, 520 if foto is None else 300)
        ex, ey = (290, 280) if foto is None else (60 + 960 - e.width - 30, 60 + 960 - e.height - 30)
        img.paste(e, (ex, ey), e)
    x0, wmax = 1100, 770
    if plato:
        fn = font(64, True)
        d.rounded_rectangle([x0, 90, x0 + d.textlength(plato, font=fn) + 60, 190], radius=20, fill=PANEL)
        d.text((x0 + 30, 100), plato, font=fn, fill=ACCENT2)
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
        d.text((x0, y), t, font=fg, fill=ACCENT2)
        y += int(size * 1.08)
    y += 40
    for t in wrap(d, sub, font(50, True), wmax):
        d.text((x0, y), t, font=font(50, True), fill=TEXT)
        y += 66
    if foto:
        credit(d, [foto], y=1030)
    img.save(OUT / nomo)


def enigmo1():
    b = chess.Board("4r1k1/5pp1/p2Q3p/3bB3/P3r3/3q4/1P3PPP/R2R2K1 b - - 4 31")
    return b, [chess.svg.Arrow(chess.D1, chess.D3, color="#E8A33D")]


def medaloj(nomo="05-medaloj"):
    """Таблица медалей Каира (рапид + блиц, 24 группы): строки по одной, потом трое с золотом в обоих видах."""
    rows = [("Uzbekio", 9, 12, 10, 31), ("Kazaĥio", 4, 7, 10, 21), ("Rusio", 4, 3, 3, 10)]
    duoble = [("Mazen Fandy", "Sirio"), ("Alisa Yunker", "Rusio"), ("Khumoyun Begmuratov", "Uzbekio")]
    medal = [(232, 190, 60), (190, 196, 204), (196, 128, 70)]
    cols = [900, 1080, 1260, 1480]
    for n in range(len(rows) + len(duoble) + 1):
        img, d = canvas()
        header(d, HDR)
        d.text((96, 140), "KAIRO · RAPIDA KAJ FULMA ŜAKO KUNE (24 GRUPOJ)", font=font(36, True), fill=ACCENT)
        d.text((96, 210), "Medaloj", font=font(76, True), fill=TEXT)
        for c, col in zip(cols[:3], medal):
            d.ellipse([c + 20, 330, c + 80, 390], fill=col)
        d.text((cols[3], 330), "sume", font=font(48, True), fill=MUTED)
        for i, (land, o, a, b, s) in enumerate(rows):
            y = 420 + i * 110
            if n < i + 1:
                continue
            d.rounded_rectangle([86, y - 8, 1700, y + 92], radius=16, fill=PANEL)
            d.text((120, y), land, font=font(64, True), fill=TEXT)
            for c, v in zip(cols[:3], (o, a, b)):
                t = str(v)
                d.text((c + 50 - d.textlength(t, font=font(64)) / 2, y), t, font=font(64), fill=TEXT)
            t = str(s)
            d.text((cols[3] + 50 - d.textlength(t, font=font(72, True)) / 2, y - 4), t, font=font(72, True), fill=ACCENT2)
        if n > len(rows):
            d.text((96, 780), "Oro en ambaŭ formoj:", font=font(48, True), fill=ACCENT)
            for j, (nm, land) in enumerate(duoble[:n - len(rows)]):
                d.text((96 + j * 590, 850), nm, font=font(46, True), fill=TEXT)
                d.text((96 + j * 590, 912), land, font=font(42), fill=MUTED)
        img.save(OUT / f"{nomo}-{n}.png")


def main():
    global CRED
    OUT.mkdir(parents=True, exist_ok=True)
    CRED = fotoj()
    b, arr = enigmo1()
    teaser("00a-ses-tagoj.png", "6 TAGOJ", "post la titolo — kaj denove la damo sub atako", board=b, arrows=arr, plato="31… ?")
    teaser("00b-necesejo.png", "LA NECESEJO", "la plej danĝera loko en la ŝaka mondo?", emo="🚽")
    teaser("00c-medaloj.png", "31 MEDALOJ", "por unu lando en Kairo", foto="kairo", emo="🥇")

    img, d = canvas()
    header(d, HDR)
    d.text((96, 140), "LA ŜAKA SEMAJNO · N-RO 2", font=font(40, True), fill=ACCENT)
    d.text((96, 210), "14–20 decembro 2026", font=font(96, True), fill=TEXT)
    temoj = ["Sindarov – Caruana: la mondĉampiono en fulma ŝako", "La plej danĝera loko en la ŝaka mondo",
             "Finěk – Navara en Prago", "Junaj ĉampionoj en Kairo", "Esperante: areno kaj Memorialo Zamenhof",
             "Venontaj semajnoj: Istanbulo"]
    for i, t in enumerate(temoj):
        y = 400 + i * 92
        d.ellipse([100, y + 18, 124, y + 42], fill=ACCENT2)
        d.text((150, y), t, font=font(54), fill=TEXT)
    d.text((96, 975), "La plena teksto kun fontoj: eo.chess.lipu.dev/blogo/", font=font(40, True), fill=MUTED)
    img.save(OUT / "01-semajno.png")

    scc = "CHESS.COM · SPEED CHESS CHAMPIONSHIP"
    serio("02a", scc, "Okonfinalo, 16.12.2026",
          [("forta", "Sindarov – Caruana", 1), ("malgranda", "interrete · 16 ludantoj · nokaŭta turniro", 1)],
          fotoj=[("sindarov", "Javokhir Sindarov", 0), ("caruana", "Fabiano Caruana", 1)])
    serio("02b", scc, "Ĉiu matĉo — tri partoj",
          [("meza", "5 min + 1 s", 1), ("meza", "3 min + 1 s", 2), ("meza", "1 min + 1 s", 3)])
    serio("02c", scc, "Sindarov – Caruana",
          [("granda", "13½ : 8½", 1), ("forta", "22 partioj · 4 : 3, 5 : 3, 4½ : 2½", 1),
           ("malgranda", "Laŭ ChessBase: de la kvalifiko por la matĉo pri la titolo — neniu interreta fulma ŝako", 2)],
          fotoj=[("sindarov", "Javokhir Sindarov", 0)])
    serio("02d", scc, "Kvaronfinalo: Sindarov – Firouzja",
          [("citajxo", "„Ŝajne mi devos iom trejni ŝakon — kion mi vere tute ne emas fari.“", 1),
           ("forta", "Lunde, 21.12 · la gajninto kontraŭ Denis Lazavik", 2),
           ("normala", "Duonfinaloj kaj finalo: 5–7.02.2027, Londono", 3),
           ("malgranda", "Wijk aan Zee 2027 — sen Sindarov kaj Firouzja", 4)],
          fotoj=[("sindarov", "Javokhir Sindarov", 0)])

    serio("03a", "ELISTO, 2006 · MATĈO PRI LA TITOLO", "Kramnik – Topalov",
          [("normala", "Plendo: Kramnik tro ofte iras al sia necesejo", 2),
           ("normala", "La privataj necesejoj — fermitaj", 3),
           ("normala", "5-a partio: Kramnik ne venis — malvenko", 4),
           ("forta", "Kramnik tamen gajnis la matĉon", 5)],
          fotoj=[("topalov", "Veselin Topalov", 1), ("kramnik", "Vladimir Kramnik", 2)])
    serio("03b", "TEAMA ĈAMPIONADO DE HISPANIO", "Melilla, 2024",
          [("forta", "Grandmajstro Kirill Ŝevĉenko", 1), ("normala", "Ree kaj ree al la sama kabino", 2),
           ("normala", "Kontraŭulo: Francisco Vallejo", 3), ("citajxo", "En la necesejo: telefono kun noto per lia mano", 4)],
          fotoj=[("sxevcxenko", "Kirill Ŝevĉenko", 1)])
    serio("03c", "FIDE", "La puno",
          [("normala", "Konfeso: per la telefono — Lichess", 0), ("forta", "For la titolo de grandmajstro", 1),
           ("normala", "Suspendo — ĝis oktobro 2026", 2)],
          fotoj=[("sxevcxenko", "Kirill Ŝevĉenko", 0)])
    serio("03d", "PUBLIKA PARDONPETO", "Al Vallejo, al FIDE, al la tuta ŝaka komunumo",
          [("citajxo", "„Mi ne petas, ke iu forgesu, kio okazis.“", 1),
           ("citajxo", "„Mi petas ŝancon reakiri la fidon per honesta ludo kaj honesta laboro.“", 2)],
          fotoj=[("sxevcxenko", "Kirill Ŝevĉenko", 0)])
    serio("03e", "DUM LA SUSPENDO", "La surprizo",
          [("forta", "Sekundanto de la mondĉampiono", 1), ("citajxo", "Motoroj — jes, sed hejme, ne en la necesejo", 2)],
          fotoj=[("sindarov", "Javokhir Sindarov", 0), ("sxevcxenko", "Kirill Ŝevĉenko", 1)])

    serio("04a", "PRAGO · 17.12.2026", "Finěk – Navara",
          [("normala", "6 partioj · 15 min + 5 s · ĉiuj en unu tago", 1),
           ("malgranda", "Navara: eŭropa ĉampiono pri Ŝako 960 — la 8-an de decembro", 2),
           ("granda", "3½ : 2½", 3), ("forta", "Finěk venkis", 3)],
          fotoj=[("navara", "David Navara", 0)])

    serio("05a", "FIDE · KAIRO · ĜIS LA 14-A DE DECEMBRO", "Mondĉampionadoj por junuloj",
          [("normala", "Rapida kaj fulma ŝako", 0), ("forta", "Aĝoj: 7–17 jaroj", 1), ("granda", "29 landoj", 2)],
          fotoj=[("kairo", "", 0)])
    medaloj()

    serio("06a", "LICHESS · TEAMO „ESPERANTISTOJ“", "Areno „Decembro III“",
          [("normala", "Sabato, 19.12 · 2 horoj · 10 min + 10 s", 0), ("forta", "Venkis: stopas · 4 poentoj", 1),
           ("normala", "4 ludantoj", 2), ("ligilo", "lichess.org/team/esperantistoj", 3)])
    serio("06b", "BJALISTOKO · LA NASKIĜURBO DE ZAMENHOF", "27–31 decembro 2026",
          [("forta", "45-a Ŝaka Memorialo de Ludoviko Zamenhof", 1), ("normala", "Ekde 1979", 2),
           ("normala", "La plej forta grupo — rekte ĉe Lichess", 3)],
          fotoj=[("zamenhof", "Monumento de Zamenhof, Bjalistoko", 0)])
    serio("07", "ISTANBULO · 26–30.12.2026", "Mondĉampionadoj pri rapida kaj fulma ŝako",
          [("forta", "Magnus Carlsen defendas ambaŭ titolojn", 1)],
          fotoj=[("carlsen", "Magnus Carlsen", 0)])
    serio("07b", "VROCLAVO · 14–20.12.2026", "Malfermita turniro A",
          [("forta", "Francio", 0), ("granda", "7 / 9", 1)],
          fotoj=[("maurizzi", "Marc'Andria Maurizzi", 0)])
    print("preta:", OUT)


if __name__ == "__main__":
    main()
