"""Кадры видеоряда ролика 00 (см. videos/00-antaurigardo/videovico.md).

Те же цвета и шрифты, что в cards_00.py. Пункты появляются по очереди: у вариантов одной карточки
раскладка одинаковая, меняется только число видимых пунктов и подсветка.

Запуск:  .venv/bin/python -I tools/cards_00_video.py videos/00-antaurigardo
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chess  # noqa: E402
import chess.pgn  # noqa: E402
import chess.svg  # noqa: E402
from PIL import Image  # noqa: E402

from cards_00 import (ACCENT, ACCENT2, BG, H, MUTED, PANEL, TEXT, W, board_png,  # noqa: E402
                      canvas, font, header, title, wrap)

ROOT = Path(__file__).resolve().parents[1]
DIM = (110, 124, 116)

GUKESH = [
    "Naskiĝis la 29-an de majo 2006 en Ĉenajo",
    "Grandmajstro je la aĝo de 12 jaroj",
    "2024: venkinto de la Turniro de Kandidatoj (Toronto)",
    "2024: mondĉampiono — 7½ : 6½ kontraŭ Ding Liren (Singapuro)",
    "Elo 2710 · 26-a en la mondo (novembro 2026)",
]
SINDAROV = [
    "Naskiĝis la 8-an de decembro 2005 en Taŝkento",
    "Grandmajstro je la aĝo de 12 jaroj",
    "2025: venkinto de la Monda Pokalo de FIDE (Goa, Barato)",
    "2026: Turniro de Kandidatoj (Kipro) — 10 el 14, sen malvenko",
    "Elo 2782 · 4-a en la mondo (novembro 2026)",
    "La unua ludanto el Uzbekio en klasika matĉo por la mondĉampioneco",
]


def bullet_list(d, items, shown, hl=None, x=96, y=400, max_w=1700, size=48, gap=30, hl_color=ACCENT2, narrow=None):
    """Рисует первые `shown` пунктов; место под остальные остаётся пустым (раскладка не прыгает).
    narrow = (y, ширина): пункты, которые начинаются выше y, переносятся по узкой ширине (справа фото)."""
    f = font(size)
    for i, it in enumerate(items):
        mw = narrow[1] if narrow and y < narrow[0] else max_w
        lines = wrap(d, it, f, mw - 60)
        if i < shown:
            col = hl_color if i == hl else TEXT
            d.ellipse([x, y + size * 0.45, x + 18, y + size * 0.45 + 18], fill=hl_color if i == hl else ACCENT)
            for j, ln in enumerate(lines):
                d.text((x + 50, y + j * (size + 12)), ln, font=f, fill=col)
        y += len(lines) * (size + 12) + gap
    return y


# Фото с Wikimedia Commons (data/fotoj/FONTOJ.txt): файл, кадрирование 4:5, подпись с лицензией
FOTOJ = {
    "GUKESH D.": ("gukesh-commons.jpg", (60, 0, 820, 950), "Foto: Frans Peeters · CC BY-SA 2.0"),
    "JAVOKHIR SINDAROV": ("sindarov-commons.jpg", (181, 0, 1081, 1125), "Foto: MiroJP · CC BY-SA 4.0"),
    "DING LIREN": ("ding-commons.jpg", (273, 20, 1273, 1270), "Foto: Stefan64 · CC BY-SA 3.0"),
}
TELUGU = ("/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf", 0)
CJK_SC = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 2)      # индекс 2 = Noto Sans CJK SC


def native(d, text, fnt, size, translit, lines, y=420):
    """Имя в родной письменности (крупно, с шейпингом RAQM) + латиница + мини-пояснение на эсперанто."""
    from PIL import ImageFont
    f = ImageFont.truetype(fnt[0], size, index=fnt[1], layout_engine=ImageFont.Layout.RAQM)
    d.text((96, y), text, font=f, fill=TEXT)
    _, _, r, b = d.textbbox((96, y), text, font=f)
    assert r < PX - 30, text
    y = b + 34
    d.text((100, y), translit, font=font(48, True), fill=ACCENT2)
    y += 86
    for i, ln in enumerate(lines):
        fl = font(40 if i == 0 else 34)
        assert 100 + d.textlength(ln, font=fl) < W - 96, ln
        d.text((100, y), ln, font=fl, fill=TEXT if i == 0 else MUTED)
        y += 60
    return y
PX, PY, PW, PH = 1424, 40, 400, 500


def photo(img, name):
    from PIL import ImageDraw
    fn, box, credit = FOTOJ[name]
    ph = Image.open(ROOT / "data/fotoj" / fn).convert("RGB").crop(box).resize((PW, PH), Image.LANCZOS)
    d2 = ImageDraw.Draw(ph, "RGBA")
    d2.rectangle([0, PH - 34, PW, PH], fill=(0, 0, 0, 160))
    fc = font(20)
    d2.text((PW - 14 - d2.textlength(credit, font=fc), PH - 30), credit, font=fc, fill=(232, 236, 233))
    mask = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, PW - 1, PH - 1], radius=18, fill=255)
    img.paste(ph, (PX, PY), mask)
    ImageDraw.Draw(img).rounded_rectangle([PX - 2, PY - 2, PX + PW + 1, PY + PH + 1], radius=20,
                                          outline=ACCENT, width=3)


def player(out, stem, name, role, facts, shown, hl=None, nat=None):
    img, d = canvas()
    header(d)
    d.text((96, 140), name, font=font(110, True), fill=TEXT)
    assert 96 + d.textlength(name, font=font(110, True)) < PX - 30, name
    d.text((100, 280), role, font=font(48, True), fill=ACCENT)
    if name in FOTOJ:
        photo(img, name)
    if nat:
        end = native(d, *nat)
    else:
        end = bullet_list(d, facts, shown, hl, narrow=(PY + PH + 10, PX - 96 - 40))
    assert end < H - 40, (stem, end)
    img.save(out / f"{stem}.png")


def board_card(out, stem, board, head, sub, paras, shown, arrows=(), lastmove=None, evalbar=None):
    img, d = canvas()
    header(d)
    b = board_png(board, 900, arrows=arrows, lastmove=lastmove)
    img.paste(b, (96, 140), b)
    x = 1060
    if evalbar is not None:                       # (оценка в пешках, подпись) — полоса справа от доски
        ev, label = evalbar
        bx, by, bw, bh = 1010, 160, 26, 860
        white_share = 1 / (1 + 10 ** (-ev / 4))
        d.rectangle([bx, by, bx + bw, by + bh], fill=(30, 30, 30), outline=MUTED, width=2)
        d.rectangle([bx + 2, by + bh - int(bh * white_share), bx + bw - 2, by + bh - 2], fill=(238, 238, 210))
        d.text((bx - 6, by + bh + 8), label, font=font(26, True), fill=MUTED)
        x = 1080
    d.text((x, 160), head, font=font(56, True), fill=TEXT)
    d.text((x, 240), sub, font=font(38), fill=MUTED)
    f = font(40)
    y = 350
    for i, para in enumerate(paras):
        lines = wrap(d, para, f, W - x - 96)
        if i < shown:
            col = ACCENT2 if i == shown - 1 and shown > 1 else TEXT
            for ln in lines:
                d.text((x, y), ln, font=f, fill=col)
                y += 54
        else:
            y += 54 * len(lines)
        y += 22
    assert y < H - 20, (stem, y)
    img.save(out / f"{stem}.png")


def game(pgn, pred):
    with open(pgn) as f:
        while (g := chess.pgn.read_game(f)):
            if pred(g.headers):
                return g
    raise SystemExit(f"партия не найдена в {pgn}")


def after(g, ply):
    n = g
    for _ in range(ply):
        n = n.variations[0]
    return n


def g14_cards(out):
    g = game(ROOT / "data/wcc2024.pgn", lambda h: h.get("Round") == "14")
    n54 = after(g, 108)                              # после 54...Kre5, ход белых
    rf2 = n54.variations[0].move
    assert n54.board().san(rf2) == "Rf2"
    paras = [
        "Poentoj antaŭ la partio: 6½ : 6½.",
        "Blanko movas la turon al f2 kaj proponas ŝanĝon de turoj.",
        "Gukesh akceptas. Poste foriras ankaŭ la kurieroj.",
        "Restas peona finludo — perdita por blanko.",
        "Ding rezignis post la 58-a movo — Gukesh iĝis mondĉampiono.",
    ]
    hd, sub = "Ding Liren – Gukesh", "Partio 14 · Singapuro, 12.12.2024"
    arrow = [chess.svg.Arrow(rf2.from_square, rf2.to_square, color="#E8A33Dcc")]
    board_card(out, "p14-a", n54.board(), hd, sub, paras, 1, lastmove=n54.move)
    board_card(out, "p14-b", n54.board(), hd, sub, paras, 2, arrows=arrow, lastmove=n54.move)
    n56 = after(g, 112)                              # 55...Txf2 56.Rxf2 Kd5 — kurieroj ŝanĝiĝos
    b56 = n56.board()
    nb = n56.variations[0].move                      # 57.Bxd5
    board_card(out, "p14-c", b56, hd, sub, paras, 3, lastmove=n56.move,
               arrows=[chess.svg.Arrow(nb.from_square, nb.to_square, color="#E8A33Dcc")])
    n57 = after(g, 114)                              # 57...Kxd5 — peona finludo
    board_card(out, "p14-d", n57.board(), hd, sub, paras, 4, lastmove=n57.move)
    n58 = after(g, 116)                              # 58...Ke5, 0-1
    board_card(out, "p14-e", n58.board(), hd, sub + " · 0–1", paras, 5, lastmove=n58.move)


def wijk_cards(out):
    g = game(ROOT / "data/tatasteel2026-masters.pgn", lambda h: h.get("Round") == "1.5")
    h = g.headers
    assert "Sindarov" in h["White"] and "Gukesh" in h["Black"] and h["Result"] == "1/2-1/2"
    hd, sub = "Sindarov – Gukesh", "Wijk aan Zee · 17.01.2026"
    last = g.end()
    board_card(out, "wijk-a", last.board(), hd, sub + " · ½ : ½", [
        "La tria klasika partio inter ili.",
        "Fine blanko donas ŝakon post ŝako — remiso post 78 movoj.",
    ], 2, lastmove=last.move)
    n = after(g, 113)                                # 57.Kd3: la plej granda avantaĝo de nigro
    assert n.board().fullmove_number == 57 and "-7.83" in n.comment, n.comment
    board_card(out, "wijk-b", n.board(), hd, sub + " · post 57.Rd3", [
        "Laŭ la komputilo, nigro (Gukesh) tiam gajnis.",
        "Sed Sindarov savis la perditan pozicion — remiso.",
    ], 2, lastmove=n.move, evalbar=(-7.8, "–7,8"))


def compare(out, stem, rows_shown=4, hl_row=None, hl_cell=None, extra=None, footer=(True, True)):
    img, d = canvas()
    header(d)
    title(d, "Ili du")
    for txt, x in [("GUKESH", 820), ("SINDAROV", 1360)]:
        d.text((x, 290), txt, font=font(52, True), fill=ACCENT)
    rows = [
        ("Aĝo ĉe la 1-a partio", "20", "20"),
        ("Elo (novembro 2026)", "2710", "2782"),
        ("Loko en la mondo", "26-a", "4-a"),
        ("Venkoj inter ili (klasike)", "0", "2"),
    ]
    y = 390
    for i, (label, a, b) in enumerate(rows):
        if i < rows_shown:
            on = i == hl_row
            d.rounded_rectangle([86, y - 12, W - 86, y + 92], radius=14, fill=PANEL,
                                outline=ACCENT2 if on else None, width=4)
            d.text((110, y + 10), label, font=font(42), fill=TEXT if on else MUTED)
            for j, (v, x) in enumerate([(a, 820), (b, 1360)]):
                col = ACCENT2 if hl_cell == (i, j) else TEXT
                d.text((x, y + 4), v, font=font(56, True), fill=col)
            if extra and extra[0] == i:
                d.text((1360 + d.textlength(b, font=font(56, True)) + 30, y + 14), extra[1],
                       font=font(42, True), fill=ACCENT2)
        y += 130
    if footer[0]:
        d.text((96, 930), "+ 1 remiso (Wijk aan Zee, januaro 2026)", font=font(40), fill=MUTED)
    if footer[1]:
        d.text((96, 990), "La plej juna matĉo por la mondĉampioneco en la historio",
               font=font(40, True), fill=TEXT)
    img.save(out / f"{stem}.png")


def calendar_cell(out, src, stem, col, row):
    """Оранжевая рамка вокруг клетки календаря 03-kalendaro.png (столбец = день недели, строка = неделя)."""
    img = Image.open(src).convert("RGB")
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    x, y, cw, ch = 96 + col * 254, 330 + row * 204, 240, 190
    d.rounded_rectangle([x - 6, y - 6, x + cw + 6, y + ch + 6], radius=20, outline=ACCENT2, width=8)
    img.save(out / f"{stem}.png")


def calendar_812(out, src):
    calendar_cell(out, src, "kalendaro-812", 1, 2)


# Тай-брейк — те же ступени, что на сайте (tools/bildoj_site.py) и в fontoj.md (строка 13)
TAJBREKO = [("4 partioj", "rapidaj", "15 min + 10 s"), ("2 partioj", "rapidaj", "10 min + 5 s"),
            ("2 partioj", "fulmaj", "3 min + 2 s"), ("ĝis venko", "fulmaj partioj", "3 min + 2 s")]
KLARIGOJ = [(1, "Rapida partio:", " ĉiu ludanto havas 15 minutojn + 10 sekundojn post ĉiu movo"),
            (3, "Fulma partio:", " ĉiu ludanto havas nur 3 minutojn + 2 sekundojn post ĉiu movo")]


def tiebreak(out, k):
    """k = 0: только пустые рамки; k = 1…4: ступени 1…k заполнены, k-я — в оранжевой рамке.
    Пояснения «rapida» / «fulma» появляются со ступенями 1 и 3 и остаются до конца."""
    img, d = canvas()
    header(d)
    title(d, "Tajbreko ĉe 7 : 7")
    d.text((100, 240), "la 12-an de decembro", font=font(44), fill=MUTED)
    bw, gap, y0, y1 = 380, 68, 340, 760
    off = (43, 56, 50)
    for i, (big, kind, tc) in enumerate(TAJBREKO):
        x = 96 + i * (bw + gap)
        on, cur = i < k, i == k - 1
        d.rounded_rectangle([x, y0, x + bw, y1], radius=22, fill=PANEL if on else (22, 29, 25),
                            outline=ACCENT2 if cur else (ACCENT if on else off), width=6 if cur else 4)
        d.text((x + 30, y0 + 36), f"{i + 1}.", font=font(40, True), fill=MUTED)
        if on:
            d.text((x + 30, y0 + 110), big, font=font(58, True), fill=TEXT)
            d.text((x + 30, y0 + 190), kind, font=font(42), fill=TEXT)
            d.line([x + 30, y0 + 280, x + bw - 30, y0 + 280], fill=off, width=3)
            d.text((x + 30, y0 + 315), tc, font=font(44, True), fill=ACCENT2)
        if i < len(TAJBREKO) - 1:
            ax, ay = x + bw + 12, (y0 + y1) // 2
            d.polygon([(ax, ay - 26), (ax + 44, ay), (ax, ay + 26)], fill=ACCENT if i + 1 < k else off)
    y = 805
    for need, label, rest in KLARIGOJ:
        if k >= need:
            fb, fr = font(42, True), font(42)
            d.text((96, y), label, font=fb, fill=ACCENT2)
            d.text((96 + d.textlength(label, font=fb), y), rest, font=fr, fill=TEXT)
            assert 96 + d.textlength(label, font=fb) + d.textlength(rest, font=fr) < W - 96, label
        y += 62
    d.text((96, 945), "Ĉiu sekva paŝo nur se la poentaro ankoraŭ estas egala.", font=font(36), fill=MUTED)
    d.text((96, 1010), "Fonto: FIDE, reguloj de la matĉo 2026", font=font(28), fill=MUTED)
    img.save(out / f"tajbreko-{k}.png")


FAMILY_FIRST = {"CHN", "VIE"}
NOMOJ = {"Praggnanandhaa R": "R. Praggnanandhaa", "Erigaisi Arjun": "Arjun Erigaisi", "Gukesh D": "Gukesh D."}


def fide_list():
    """data/fide-top-2026-11.tsv: № · имя как у FIDE · федерация · Elo · год рождения."""
    rows = []
    for ln in (ROOT / "data/fide-top-2026-11.tsv").read_text(encoding="utf-8").splitlines():
        if ln and not ln.startswith("#"):
            rows.append(ln.split("\t"))
    return rows


def nice(name, fed):
    """«Carlsen, Magnus» → «Magnus Carlsen»; китайские и вьетнамские имена — фамилия первой."""
    if name in NOMOJ:
        return NOMOJ[name]
    if ", " in name:
        last, first = name.split(", ", 1)
        return f"{last} {first}" if fed in FAMILY_FIRST else f"{first} {last}"
    return name


def fide_top(out, stem, hl, hl2=None):
    """Топ-30 FIDE, ноябрь 2026, два столбца по 15. hl — оранжевая строка, hl2 — зелёная рамка."""
    rows = fide_list()[:30]
    img, d = canvas()
    header(d)
    title(d, "La plej bonaj 30 laŭ FIDE")
    d.text((100, 240), "Elo-listo de novembro 2026 · klasika ŝako", font=font(40), fill=MUTED)
    f, fb, fh = font(36), font(36, True), font(28, True)
    y0, rh, cw = 345, 43, 860
    for col in range(2):
        x = 96 + col * (cw + 20)
        for txt, tx, right in [("#", x + 50, True), ("Ludanto", x + 80, False), ("Lando", x + 620, False),
                               ("Elo", x + 810, True)]:
            d.text((tx - (d.textlength(txt, font=fh) if right else 0), y0 - 42), txt, font=fh, fill=MUTED)
    for i, (n, name, fed, elo, _) in enumerate(rows):         # сначала фоны строк, потом текст:
        col, r = divmod(i, 15)                                  # иначе фон следующей строки режет хвосты букв
        x, y = 96 + col * (cw + 20), y0 + r * rh
        if r % 2 == 0 and name not in (hl, hl2):
            d.rectangle([x - 14, y + 2, x + cw - 30, y + rh + 2], fill=(22, 29, 25))
    for i, (n, name, fed, elo, _) in enumerate(rows):
        col, r = divmod(i, 15)
        x, y = 96 + col * (cw + 20), y0 + r * rh
        if name in (hl, hl2):
            on = name == hl
            d.rounded_rectangle([x - 14, y + 2, x + cw - 30, y + rh + 2], radius=10,
                                fill=(58, 44, 30) if on else PANEL, outline=ACCENT2 if on else ACCENT, width=3)
    for i, (n, name, fed, elo, _) in enumerate(rows):
        col, r = divmod(i, 15)
        x, y = 96 + col * (cw + 20), y0 + r * rh
        on, on2 = name == hl, name == hl2
        c = ACCENT2 if on else TEXT
        nm = nice(name, fed)
        assert d.textlength(nm, font=fb) < 520, nm
        d.text((x + 50 - d.textlength(n, font=fb), y), n, font=fb, fill=ACCENT2 if on else MUTED)
        d.text((x + 80, y), nm, font=fb if on or on2 else f, fill=c)
        d.text((x + 620, y), fed, font=f, fill=c if on else MUTED)
        d.text((x + 810 - d.textlength(elo, font=fb), y), elo, font=fb, fill=c)
    d.text((96, 1022), "Fonto: ratings.fide.com · FID = sub la flago de FIDE", font=font(28), fill=MUTED)
    img.save(out / f"{stem}.png")


def candidates(out, stem, note=False):
    """Итоговая таблица Турнира претендентов 2026 по data/candidates2026.pgn (все 56 партий)."""
    pts, wdl, after13 = {}, {}, {}
    with open(ROOT / "data/candidates2026.pgn", encoding="utf-8") as fh:
        while (g := chess.pgn.read_game(fh)) is not None:
            h = g.headers
            sw = {"1-0": 1.0, "0-1": 0.0, "1/2-1/2": 0.5}[h["Result"]]
            for p, sc in ((h["White"], sw), (h["Black"], 1 - sw)):
                pts[p] = pts.get(p, 0) + sc
                wdl.setdefault(p, [0, 0, 0])[{1.0: 0, 0.5: 1, 0.0: 2}[sc]] += 1
                if h["Round"].split(".")[0] != "14":
                    after13[p] = after13.get(p, 0) + sc
    assert sum(sum(v) for v in wdl.values()) == 112, "ne ĉiuj 56 partioj"
    order = sorted(pts, key=lambda p: -pts[p])
    feds = {r[1]: r[2] for r in fide_list()}

    def half(v):
        return f"{int(v)}½" if v % 1 else f"{int(v)}"

    img, d = canvas()
    header(d)
    title(d, "Turniro de Kandidatoj 2026")
    d.text((100, 240), "Kipro · 8 ludantoj, ĉiu ludis 2 partiojn kontraŭ ĉiu · fina tabelo", font=font(40), fill=MUTED)
    cols = [("Poentoj", 1050), ("Venkoj", 1290), ("Remisoj", 1500), ("Malvenkoj", 1720)]
    fh = font(30, True)
    y0, rh = 395, 70
    for txt, cx in cols:
        d.text((cx - d.textlength(txt, font=fh) / 2, y0 - 50), txt, font=fh, fill=MUTED)
    for i, p in enumerate(order):
        y = y0 + i * rh
        same = [j for j, q in enumerate(order) if pts[q] == pts[p]]
        place = f"{same[0] + 1}–{same[-1] + 1}" if len(same) > 1 else f"{i + 1}"
        on = p.startswith("Sindarov")
        if on:
            d.rounded_rectangle([82, y - 6, W - 82, y + rh - 10], radius=12, fill=(58, 44, 30), outline=ACCENT2, width=3)
        elif i % 2 == 0:
            d.rectangle([82, y - 6, W - 82, y + rh - 10], fill=(22, 29, 25))
        f = font(42, on)
        col = ACCENT2 if on else TEXT
        d.text((110, y), place, font=f, fill=col if on else MUTED)
        d.text((260, y), nice(p, feds.get(p, "")), font=f, fill=col)
        vals = [half(pts[p])] + [str(v) for v in wdl[p]]
        for j, (v, (_, cx)) in enumerate(zip(vals, cols)):
            fv = font(46 if on and j == 3 else 42, on)
            d.text((cx - d.textlength(v, font=fv) / 2, y - (3 if on and j == 3 else 0)), v, font=fv,
                   fill=ACCENT2 if on else (TEXT if j == 0 else MUTED))
    if note:
        s1, s2 = after13["Sindarov, Javokhir"], sorted(after13.values())[-2]
        d.text((96, 960), f"Post la 13-a rondo: Sindarov {half(s1)}, la dua {half(s2)} — la unua loko jam certa",
               font=font(40, True), fill=ACCENT2)
    d.text((96, 1022), "Fonto: ĉiuj 56 partioj de la turniro (elsendo de FIDE ĉe Lichess)", font=font(28), fill=MUTED)
    img.save(out / f"{stem}.png")




def centered(d, y, text, size, bold=True, fill=TEXT):
    f = font(size, bold)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def toc(out):
    img, d = canvas()
    header(d)
    title(d, "Hodiaŭ")
    items = ["La matĉo: kie, kiam, kiel", "La mondĉampiono: Gukesh", "La defianto: Sindarov",
             "Ili du", "Kiu estas la favorato?"]
    y = 330
    for i, it in enumerate(items, 1):
        d.rounded_rectangle([96, y, 196, y + 100], radius=14, fill=ACCENT)
        n = str(i)
        d.text((146 - d.textlength(n, font=font(56, True)) / 2, y + 12), n, font=font(56, True), fill=BG)
        d.text((236, y + 16), it, font=font(54), fill=TEXT)
        y += 130
    img.save(out / "enhavo.png")


def favorito(out):
    for stem, with_fide in (("favorato-a", False), ("favorato-b", True)):
        img, d = canvas()
        header(d)
        centered(d, 330, "Kiu estas la favorato?", 110)
        if with_fide:
            centered(d, 560, "Laŭ FIDE, multaj opinias:", 56, bold=False, fill=MUTED)
            centered(d, 650, "SINDAROV", 120, fill=ACCENT)
        img.save(out / f"{stem}.png")


def markets(out):
    shots = ROOT / "videos/00-antaurigardo/bildoj/ekrankopioj"
    panels = [
        (shots / "polymarket-2026-11-23.png", "Polymarket", "Sindarov 77 % · Gukesh 24 %"),
        (shots / "daatan-2026-11-23.png", "Daatan", "komunumo 72 % · AI 61 %"),
    ]
    pw, gap = 840, 48
    for stem, k in (("prognozoj-a", 1), ("prognozoj-b", 2)):
        img, d = canvas()
        header(d)
        title(d, "Kiu gajnos? Prognozoj")
        for i, (p, name, val) in enumerate(panels[:k]):
            x = 96 + i * (pw + gap)
            s = Image.open(p).convert("RGB")
            s = s.resize((pw, round(s.height * pw / s.width)), Image.LANCZOS)
            y = 300
            img.paste(s, (x, y))
            d.rounded_rectangle([x - 2, y - 2, x + pw + 2, y + s.height + 2], radius=6, outline=PANEL, width=3)
            d.text((x, 790), name, font=font(48, True), fill=ACCENT)
            d.text((x, 856), val, font=font(46, True), fill=TEXT)
        d.text((96, 1000), "Ekrankopioj de la 23-a de novembro 2026", font=font(32), fill=MUTED)
        img.save(out / f"{stem}.png")


def experience(out):
    for stem, k in (("sperto-a", 0), ("sperto-b", 1), ("sperto-c", 2)):
        img, d = canvas()
        header(d)
        title(d, "Matĉo ne estas turniro")
        cols = [("GUKESH", "1 titolmatĉo — 1 venko", "Singapuro 2024"),
                ("SINDAROV", "ankoraŭ neniu titolmatĉo", "Ĝenevo 2026 — la unua")]
        for i, (nm, line, small) in enumerate(cols[:k]):
            x = 96 + i * 888
            d.rounded_rectangle([x, 330, x + 840, 760], radius=18, fill=PANEL)
            d.text((x + 40, 370), nm, font=font(64, True), fill=ACCENT)
            for j, ln in enumerate(wrap(d, line, font(58, True), 760)):
                d.text((x + 40, 480 + j * 72), ln, font=font(58, True), fill=TEXT)
            d.text((x + 40, 680), small, font=font(38), fill=MUTED)
        img.save(out / f"{stem}.png")


def comments(out):
    for stem, k in (("skribu-a", 1), ("skribu-b", 2), ("skribu-c", 3)):
        img, d = canvas()
        header(d)
        centered(d, 200, "Kaj vi — kion vi pensas?", 72, fill=MUTED)
        if k >= 2:
            centered(d, 360, "Kiu gajnos?", 110)
            f = font(96, True)
            d.text((W / 2 - 80 - d.textlength("GUKESH", font=f), 540), "GUKESH", font=f, fill=TEXT)
            centered(d, 548, "aŭ", 70, bold=False, fill=MUTED)
            d.text((W / 2 + 80, 540), "SINDAROV", font=f, fill=TEXT)
        if k >= 3:
            centered(d, 790, "Skribu en la komentoj — prefere en Esperanto!", 56, fill=ACCENT2)
        img.save(out / f"{stem}.png")


def end_screen(out):
    img, d = canvas()
    d.rectangle([0, 0, W, 8], fill=ACCENT)
    centered(d, 70, "Ni sekvos la matĉon ĉi tie, ĉe ŝakludo", 52, fill=MUTED)
    # средняя полоса (y ≈ 200–850) оставлена пустой под элементы конечной заставки YouTube
    centered(d, 900, "Ĝis revido — kaj bonan ŝakludon!", 64)
    centered(d, 990, "eo.chess.lipu.dev · poentaro, kalendaro kaj glosaro esperante", 36, bold=False, fill=ACCENT)
    img.save(out / "fino.png")


def main(video_dir):
    vd = Path(video_dir)
    out = vd / "bildoj/video"
    out.mkdir(parents=True, exist_ok=True)
    player(out, "gukesh-0", "GUKESH D.", "Mondĉampiono · Barato", GUKESH, 0)
    player(out, "gukesh-0t", "GUKESH D.", "Mondĉampiono · Barato", GUKESH, 0,
           nat=("దొమ్మరాజు గుకేష్", TELUGU, 110, "Dommaraju Gukesh",
                ["Tiel oni skribas lian nomon en lia gepatra lingvo, la telugua.",
                 "Dommaraju estas la familia nomo — tial ĉe FIDE li estas «Gukesh D»."]))
    player(out, "ding", "DING LIREN", "Antaŭa mondĉampiono (2023–2024) · Ĉinio", [], 0,
           nat=("丁立人", CJK_SC, 170, "Ding Liren",
                ["Tiel oni skribas lian nomon ĉine.",
                 "Ding estas la familia nomo — ĉine ĝi staras unue."]))
    for k in range(1, 5):
        player(out, f"gukesh-{k}", "GUKESH D.", "Mondĉampiono · Barato", GUKESH, k)
    player(out, "gukesh-4h", "GUKESH D.", "Mondĉampiono · Barato", GUKESH, 4, hl=3)
    player(out, "gukesh-5", "GUKESH D.", "Mondĉampiono · Barato", GUKESH, 5, hl=4)
    for k in range(0, 7):
        player(out, f"sindarov-{k}", "JAVOKHIR SINDAROV", "Defianto · Uzbekio", SINDAROV, k)
    toc(out)
    g14_cards(out)
    compare(out, "komparo-aĝo", rows_shown=3, hl_row=0, footer=(False, True))
    compare(out, "komparo-venkoj", hl_row=3, footer=(True, False))
    compare(out, "komparo-0", hl_row=3, hl_cell=(3, 0), footer=(True, False))
    compare(out, "komparo-elo", hl_row=1, hl_cell=(1, 1), extra=(1, "+72"), footer=(False, False))
    calendar_812(out, vd / "bildoj/03-kalendaro.png")
    calendar_cell(out, vd / "bildoj/03-kalendaro.png", "03-unua", 1, 0)     # 24.11 · Partio 1
    calendar_cell(out, vd / "bildoj/03-kalendaro.png", "03-lasta", 4, 2)    # 11.12 · Partio 14
    calendar_cell(out, vd / "bildoj/03-kalendaro.png", "03-tajbreko", 5, 2)  # 12.12 · tajbreko
    for k in range(5):
        tiebreak(out, k)
    fide_top(out, "fide30-gukesh", "Gukesh D", "Sindarov, Javokhir")
    fide_top(out, "fide30-sindarov", "Sindarov, Javokhir", "Gukesh D")
    candidates(out, "kandidatoj-a")
    candidates(out, "kandidatoj-b", note=True)
    wijk_cards(out)
    favorito(out)
    markets(out)
    experience(out)
    comments(out)
    end_screen(out)
    print(len(list(out.glob("*.png"))), "kadroj:", " ".join(sorted(p.stem for p in out.glob("*.png"))))


if __name__ == "__main__":
    main(sys.argv[1])
