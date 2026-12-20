"""Превью (миниатюры) 1280×720 для роликов о партиях — без результата партии.

Запуск:  .venv/bin/python -I tools/miniaturoj.py [N]    → videos/NN-partio-N/bildoj/miniaturo.png (все или только N)
         .venv/bin/python -I tools/miniaturoj.py mallongaj → videos/mallongaj/bildoj/miniaturo.png (фото из data/fotoj)
Фото — videos/03-partio-3/bildoj/fotoj (авторы и лицензии — fotoj.json; они указаны в описаниях роликов 1–3).
"""
import json
import sys
from pathlib import Path

import chess.pgn
import chess.svg
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, TEXT, board_png, canvas, font  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RED = (214, 64, 52)

# n: (белые, чёрные, зацепка, полуход позиции на доске, значок на доске)
VIDEOS = {
    1: ("sindarov", "gukesh", "BERLINA MURO", 16, None),        # после 8…Kxd8
    2: ("gukesh", "sindarov", "LONDONA SISTEMO", 5, None),      # после 3.Bf4
    3: ("sindarov", "gukesh", "8 SEKUNDOJ!", 77, "0:08"),       # после 39-го хода белых
    4: ("gukesh", "sindarov", "DAMO BO UNU!", 17, "7 s"),       # после 9.Qb1 (сыгран за 7 секунд)
    5: ("sindarov", "gukesh", "KOJNO SUR HO SES", 49, None),   # после 25.h6 (пешка-клин; без результата)
    6: ("gukesh", "sindarov", "KVALITA OFERO!", 26, None),     # после 13…Rxf3 (без результата)
    7: ("sindarov", "gukesh", "KURAĜA REĜO!", 74, None),       # после 37…Kf7 — король дошёл c8–d8–e8–f7
    8: ("gukesh", "sindarov", "KAŜITA MOVO!", 39, None),       # после 20.Bf3: у чёрных 20…Bd2! (никто не увидел)
    9: ("sindarov", "gukesh", "FRENEZA MOVO!", 36, "b3!?"),    # вариант 19.hxg6 b3!? — «insane move» (Синдаров, ПК), как в тизере
    10: ("gukesh", "sindarov", "DU OFEROJ!", 44, "Rxe3!"),    # после 22…Rxe3! — вторая жертва качества (первая 17.Ng5!), как в тизере
    11: ("sindarov", "gukesh", "14 SEKUNDOJ!", 106, "54. ?"),  # после 53…Kd7: куда ставить ладью — партию решил ход за 14 с (как в тизере; без результата)
    12: ("gukesh", "sindarov", "DAMO-OFERO!", 65, "33… ?"),   # после 33.Bf2, до 33…Qe2+! — жертва ферзя (как в тизере и шорте; без результата)
    13: ("sindarov", "gukesh", "UNU KURIERO!", 111, "56… ?"),  # после 56.Qxd1, до 56…Bf8! — слон, который мог всё изменить (как тизер и шорт; без результата)
}
VARIANTOJ = {9: ["hxg6", "b3"]}
LOKO = {10: (680, 335), 12: (902, 297)}                                          # своё место значка (x, y), если и сверху, и снизу фигуры
SUBE = {9}                                                       # значок в правом нижнем углу доски                                  # несыгранные ходы поверх позиции (SAN)
VOJOJ = {7: "c8 d8 e8 f7"}                                       # путь фигуры на доске — синие стрелки по шагам


def photo(img, path, x, y, w, h, top=0.12):
    ph = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGB")
    s = max(w / ph.width, h / ph.height)
    ph = ph.resize((round(ph.width * s), round(ph.height * s)), Image.LANCZOS)
    cx, cy = (ph.width - w) // 2, round((ph.height - h) * top)
    ph = ph.crop((cx, cy, cx + w, cy + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=255)
    img.paste(ph, (x, y), mask)


def fit(d, text, size, max_w):
    while d.textlength(text, font=font(size, True)) > max_w:
        size -= 2
    return font(size, True)


def thumb(n):
    white, black, hook, ply, badge = VIDEOS[n]
    vdir = ROOT / f"videos/{n:02d}-partio-{n}"
    g = chess.pgn.read_game(open(vdir / f"partio-{n}.pgn", encoding="utf-8"))
    b = g.board()
    moves = list(g.mainline_moves())[:ply]
    for m in moves:
        b.push(m)
    for san in VARIANTOJ.get(n, []):
        moves.append(b.push_san(san))

    img, d = canvas((1280, 720))
    d.rectangle([0, 0, 1280, 10], fill=ACCENT)
    sq = VOJOJ.get(n, "").split()
    arrows = [chess.svg.Arrow(chess.parse_square(a), chess.parse_square(z), color="#3fa9f5dd") for a, z in zip(sq, sq[1:])]
    bp = board_png(b, 600, arrows=arrows, lastmove=None if arrows else moves[-1])
    img.paste(bp, (650, 70), bp)
    if badge:
        bx, by = 650 + 600 - 250, (70 + 600 - 84) if n in SUBE else (70 + 6)   # внизу — если наверху фигуры
        bx, by = LOKO.get(n, (bx, by))
        d.rounded_rectangle([bx, by, bx + 220, by + 76], radius=16, fill=RED, outline=TEXT, width=4)
        f = font(62, True)
        d.text((bx + 110, by + 38), badge, font=f, fill=TEXT, anchor="mm")

    d.text((40, 28), "ŜAKA MONDĈAMPIONECO 2026", font=font(32, True), fill=ACCENT)
    for i, key in enumerate((white, black)):
        x = 40 + i * 295
        photo(img, ROOT / "videos/03-partio-3/bildoj/fotoj" / f"{key}.jpg", x, 82, 275, 320)
        dot = TEXT if i == 0 else (0, 0, 0)
        d.ellipse([x, 422, x + 30, 452], fill=dot, outline=TEXT, width=3)
        d.text((x + 42, 437), key.upper(), font=fit(d, key.upper(), 40, 230), fill=TEXT, anchor="lm")

    d.text((36, 470), f"PARTIO {n}", font=font(118, True), fill=TEXT, stroke_width=3, stroke_fill=BG)
    f = fit(d, hook, 60, 560)
    w = d.textlength(hook, font=f)
    d.rounded_rectangle([40, 615, 40 + w + 52, 700], radius=16, fill=ACCENT2)
    d.text((66, 657), hook, font=f, fill=BG, anchor="lm")

    out = vdir / "bildoj/miniaturo.png"
    img.save(out)
    print(out, f"{out.stat().st_size // 1024} KB")


def mallongaj():
    """«Ĉu la plej mallonga partio?»: Фишер и Крамник (партии без ходов), начальная позиция, «0 MOVOJ»."""
    homoj = json.loads((ROOT / "data/fotoj/homoj.json").read_text(encoding="utf-8"))
    img, d = canvas((1280, 720))
    d.rectangle([0, 0, 1280, 10], fill=ACCENT)
    bp = board_png(chess.Board(), 600)
    img.paste(bp, (650, 70), bp)
    d.text((40, 28), "ŜAKA MONDĈAMPIONECO 1886–2026", font=font(32, True), fill=ACCENT)
    for i, (key, nomo) in enumerate((("fischer72", "FISCHER 1972"), ("kramnik11", "KRAMNIK 2006"))):
        x, e = 40 + i * 295, homoj[key]
        ph = Image.open(ROOT / "data/fotoj" / e["dosiero"]).crop(tuple(e["skatolo"]))
        photo(img, ph, x, 82, 275, 320)
        d.text((x + 4, 437), nomo, font=fit(d, nomo, 40, 270), fill=TEXT, anchor="lm")
    d.text((36, 462), "0 MOVOJ", font=font(110, True), fill=TEXT, stroke_width=3, stroke_fill=BG)
    hook = "LA PLEJ MALLONGA PARTIO?"
    f = fit(d, hook, 60, 560)
    w = d.textlength(hook, font=f)
    d.rounded_rectangle([40, 615, 40 + w + 52, 700], radius=16, fill=ACCENT2)
    d.text((66, 657), hook, font=f, fill=BG, anchor="lm")
    out = ROOT / "videos/mallongaj/bildoj/miniaturo.png"
    img.save(out)
    print(out, f"{out.stat().st_size // 1024} KB")


def mallongaj_short():
    """Вертикальное превью шорта «0 movoj»: доска с огромным «0», «NUL MOVOJ — EĈ DUFOJE!», Фишер и Крамник."""
    homoj = json.loads((ROOT / "data/fotoj/homoj.json").read_text(encoding="utf-8"))
    W, H, flava = 1080, 1920, (255, 214, 92)
    img, d = canvas((W, H))
    d.rectangle([0, 0, W, 14], fill=ACCENT)
    titolo = "ŜAKA MONDĈAMPIONECO"
    d.text((W // 2, 82), titolo, font=fit(d, titolo, 56, 940), fill=ACCENT, anchor="mm")
    bp = board_png(chess.Board(), 860)
    img.paste(bp, ((W - 860) // 2, 140), bp)
    d.text((W // 2, 590), "0", font=font(760, True), fill=flava, anchor="mm", stroke_width=14, stroke_fill=BG)
    d.text((W // 2, 1120), "NUL MOVOJ", font=fit(d, "NUL MOVOJ", 170, 980), fill=TEXT, anchor="mm",
           stroke_width=4, stroke_fill=BG)
    hook = "— EĈ DUFOJE!"
    f = fit(d, hook, 96, 760)
    w = d.textlength(hook, font=f)
    d.rounded_rectangle([(W - w) / 2 - 36, 1222, (W + w) / 2 + 36, 1342], radius=20, fill=flava)
    d.text((W // 2, 1282), hook, font=f, fill=BG, anchor="mm")
    for i, (key, nomo) in enumerate((("fischer72", "FISCHER 1972"), ("kramnik11", "KRAMNIK 2006"))):
        x, e = 60 + i * 500, homoj[key]
        ph = Image.open(ROOT / "data/fotoj" / e["dosiero"]).crop(tuple(e["skatolo"]))
        photo(img, ph, x, 1400, 460, 400)
        d.text((x + 230, 1852), nomo, font=fit(d, nomo, 56, 450), fill=TEXT, anchor="mm")
    out = ROOT / "videos/mallongaj/short/bildoj/miniaturo.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out)
    print(out, f"{out.stat().st_size // 1024} KB")


def semajno51():
    """«La ŝaka semajno 2»: Sindarov + enigmo 1 (Caruana – Sindarov, post 31. Red1: la nigra damo sub atako), «31… ?»."""
    vdir = ROOT / "videos/semajno-2026-51"
    b = chess.Board("4r1k1/5pp1/p2Q3p/3bB3/P3r3/3q4/1P3PPP/R2R2K1 b - - 4 31")
    img, d = canvas((1280, 720))
    d.rectangle([0, 0, 1280, 10], fill=ACCENT)
    arrows = [chess.svg.Arrow(chess.D1, chess.D3, color="#d64034dd")]
    bp = board_png(b, 600, arrows=arrows, lastmove=chess.Move(chess.E1, chess.D1))
    img.paste(bp, (650, 70), bp)
    bx, by = LOKO.get("s51", (690, 150))
    d.rounded_rectangle([bx, by, bx + 220, by + 76], radius=16, fill=RED, outline=TEXT, width=4)
    d.text((bx + 110, by + 38), "31… ?", font=font(62, True), fill=TEXT, anchor="mm")
    d.text((40, 28), "LA ŜAKA SEMAJNO 2 · 14–20.12", font=font(32, True), fill=ACCENT)
    photo(img, vdir / "bildoj/fotoj/sindarov.jpg", 40, 82, 570, 360, top=0.10)
    d.text((36, 462), "SINDAROV", font=fit(d, "SINDAROV", 118, 580), fill=TEXT, stroke_width=3, stroke_fill=BG)
    hook = "DAMO SUB ATAKO?!"
    f = fit(d, hook, 60, 540)
    w = d.textlength(hook, font=f)
    d.rounded_rectangle([40, 615, 40 + w + 52, 700], radius=16, fill=ACCENT2)
    d.text((66, 657), hook, font=f, fill=BG, anchor="lm")
    out = vdir / "bildoj/miniaturo.png"
    img.save(out)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    if sys.argv[1:] == ["s51"]:
        semajno51()
    elif sys.argv[1:] == ["mallongaj"]:
        mallongaj()
    elif sys.argv[1:] == ["mallongaj-short"]:
        mallongaj_short()
    else:
        for n in ([int(sys.argv[1])] if sys.argv[1:] else VIDEOS):
            thumb(n)
