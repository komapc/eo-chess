"""Карточки и обложка для ролика 00 (анонс матча Gukesh – Sindarov 2026).

Запуск:  .venv/bin/python -I tools/cards_00.py data/wcc2024.pgn videos/00-antaurigardo/bildoj
"""
import io
import sys
from pathlib import Path

import cairosvg
import chess
import chess.pgn
import chess.svg
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (16, 22, 19)
PANEL = (27, 36, 31)
ACCENT = (35, 165, 90)       # зелёный как в логотипе канала
ACCENT2 = (232, 163, 61)     # оранжевый для акцентов/стрелок
TEXT = (240, 244, 241)
MUTED = (160, 176, 167)

FONT_DIR = Path("/usr/share/fonts/truetype")
BOLD = [FONT_DIR / "noto/NotoSans-Bold.ttf", FONT_DIR / "dejavu/DejaVuSans-Bold.ttf"]
REG = [FONT_DIR / "noto/NotoSans-Regular.ttf", FONT_DIR / "dejavu/DejaVuSans.ttf"]


def font(size, bold=False):
    for p in BOLD if bold else REG:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    raise SystemExit("нет шрифта с латиницей Extended-A")


def board_png(board, size, arrows=(), lastmove=None):
    svg = chess.svg.board(
        board, size=size, coordinates=True, arrows=list(arrows), lastmove=lastmove,
        colors={"square light": "#EEEED2", "square dark": "#769656",
                "margin": "#101613", "coord": "#A0B0A7"},
    )
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def canvas(size=(W, H)):
    img = Image.new("RGB", size, BG)
    return img, ImageDraw.Draw(img)


def header(d, text="ŜAKLUDO · MATĈO POR LA MONDĈAMPIONECO 2026"):
    d.rectangle([0, 0, W, 8], fill=ACCENT)
    d.text((96, 60), text, font=font(34, True), fill=ACCENT)


def title(d, text, y=130):
    d.text((96, y), text, font=font(84, True), fill=TEXT)


def bullets(d, items, x=96, y=300, max_w=1700, size=46, gap=34):
    f = font(size)
    for it in items:
        lines = wrap(d, it, f, max_w - 60)
        d.ellipse([x, y + size * 0.45, x + 18, y + size * 0.45 + 18], fill=ACCENT)
        for i, ln in enumerate(lines):
            d.text((x + 50, y + i * (size + 12)), ln, font=f, fill=TEXT)
        y += len(lines) * (size + 12) + gap
    return y


# ---------- карточки ----------

def card_title(out, start_board):
    img, d = canvas()
    header(d)
    b = board_png(start_board, 760)
    img.paste(b, (W - 760 - 96, (H - 760) // 2), b)
    d.text((96, 250), "MATĈO POR LA", font=font(54, True), fill=MUTED)
    d.text((96, 315), "MONDĈAMPIONECO", font=font(54, True), fill=MUTED)
    d.text((96, 430), "GUKESH –", font=font(150, True), fill=TEXT)
    d.text((96, 600), "SINDAROV", font=font(150, True), fill=TEXT)
    d.text((96, 800), "Ĝenevo · 24.11 – 12.12.2026", font=font(46), fill=MUTED)
    d.rounded_rectangle([96, 890, 560, 960], radius=14, fill=ACCENT)
    d.text((124, 897), "ANTAŬRIGARDO", font=font(44, True), fill=BG)
    img.save(out / "01-titolo.png")


def card_format(out):
    img, d = canvas()
    header(d)
    title(d, "Kiel funkcias la matĉo")
    bullets(d, [
        "Ĝis 14 partioj · venkas tiu, kiu unua atingas 7½ poentojn",
        "120 minutoj por 40 movoj, poste +30 minutoj · +30 sekundoj post ĉiu movo ekde la 41-a",
        "Neniu propono de remiso antaŭ la 40-a movo de nigro",
        "Ĉe 7 : 7 — tajbreko la 12-an de decembro: 4 rapidaj partioj, poste ĉiam pli rapidaj",
        "Premia fonduso: 2,5 milionoj da usonaj dolaroj · 200 000 por ĉiu gajnita partio",
    ])
    d.text((96, 990), "Fondaĵo Martin Bodmer · Cologny (Ĝenevo), Svislando",
           font=font(34), fill=MUTED)
    img.save(out / "02-formato.png")


def card_calendar(out, fname="03-kalendaro.png", rez=None, titolo="Kalendaro", hdr=None, sube=None):
    """Календарь матча. rez — {партия: (строка результата, цвет)} для сыгранных (ролики по ходу матча):
    сыгранные — с результатом, следующая — в рамке ACCENT2, остальные приглушены; sube — строка внизу вместо примечаний."""
    img, d = canvas()
    header(d, *([hdr] if hdr else []))
    title(d, titolo)
    days = ["lu", "ma", "me", "ĵa", "ve", "sa", "di"]
    # (дата, метка); None = пустая клетка. Неделя 23.11–29.11, 30.11–6.12, 7.12–13.12
    grid = [
        [None, ("24.11", "P1"), ("25.11", "P2"), ("26.11", "P3"), ("27.11", "ripozo"), ("28.11", "P4"), ("29.11", "P5")],
        [("30.11", "P6"), ("1.12", "ripozo"), ("2.12", "P7"), ("3.12", "P8"), ("4.12", "P9"), ("5.12", "ripozo"), ("6.12", "P10")],
        [("7.12", "P11"), ("8.12", "P12"), ("9.12", "ripozo"), ("10.12", "P13"), ("11.12", "P14"), ("12.12", "tajbreko"), None],
    ]
    x0, y0, cw, ch, g = 96, 330, 240, 190, 14
    for i, dn in enumerate(days):
        d.text((x0 + i * (cw + g) + 16, y0 - 60), dn, font=font(36, True), fill=MUTED)
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            x, y = x0 + c * (cw + g), y0 + r * (ch + g)
            if cell is None:
                continue
            date, label = cell
            game = label.startswith("P")
            fill = PANEL if game else (22, 29, 25)
            n = int(label[1:]) if game else 0
            line = ACCENT if game else None
            if rez is not None and game and n not in rez:      # ещё не сыграна: следующая — оранжевая рамка, прочие тусклые
                line = ACCENT2 if n == max(rez) + 1 else MUTED
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=16, fill=fill,
                                outline=line, width=6 if rez is not None and n == max(rez, default=0) + 1 else 3)
            d.text((x + 18, y + 14), date, font=font(34), fill=MUTED)
            if game:
                played = rez is None or n in rez
                d.text((x + 18, y + 70), "Partio " + label[1:], font=font(44, True), fill=TEXT if played else MUTED)
                if rez is not None and n in rez:
                    d.text((x + 18, y + 128), rez[n][0], font=font(36, True), fill=rez[n][1])
                elif rez is not None and n == max(rez) + 1:
                    d.text((x + 18, y + 128), "venonta", font=font(36, True), fill=ACCENT2)
            else:
                d.text((x + 18, y + 80), label, font=font(36, True),
                       fill=ACCENT2 if label == "tajbreko" else MUTED)
            if date == "8.12" and rez is None:
                d.text((x + 18, y + 136), "Sindarov 21-jara*", font=font(26), fill=ACCENT2)
    if sube is not None:
        sube(d)
        img.save(out / fname)
        return
    d.text((96, 975), "Ĉiuj partioj komenciĝas je 15:00 laŭ ĝeneva tempo (14:00 UTC)",
           font=font(38), fill=TEXT)
    d.text((96, 1030), "* La matĉo finiĝas pli frue, se iu atingas 7½ poentojn; tajbreko nur ĉe 7 : 7.",
           font=font(26), fill=MUTED)
    img.save(out / fname)


def card_player(out, fname, name, role, facts):
    img, d = canvas()
    header(d)
    d.text((96, 140), name, font=font(110, True), fill=TEXT)
    d.text((100, 280), role, font=font(48, True), fill=ACCENT)
    bullets(d, facts, y=400, size=48, gap=30)
    img.save(out / fname)


def card_g14(out, game):
    node = game
    for _ in range(108):          # после 54...Kre5, ход белых
        node = node.variations[0]
    board = node.board()
    nxt = node.variations[0].move  # 55.Rf2
    assert board.san(nxt) == "Rf2", board.san(nxt)
    img, d = canvas()
    header(d)
    b = board_png(board, 900, arrows=[chess.svg.Arrow(nxt.from_square, nxt.to_square, color="#E8A33Dcc")],
                  lastmove=node.move)
    img.paste(b, (96, 140), b)
    x = 1060
    d.text((x, 160), "Ding Liren – Gukesh", font=font(56, True), fill=TEXT)
    d.text((x, 240), "Partio 14 · Singapuro, 12.12.2024", font=font(38), fill=MUTED)
    f = font(42)
    y = 360
    for para in [
        "Poentoj antaŭ la partio: 6½ : 6½.",
        "Blanko movas la turon al f2 kaj proponas ŝanĝon de turoj.",
        "Post la ŝanĝoj restas peona finludo.",
        "Ding rezignis post la 58-a movo — Gukesh iĝis mondĉampiono.",
    ]:
        for ln in wrap(d, para, f, W - x - 96):
            d.text((x, y), ln, font=f, fill=TEXT)
            y += 56
        y += 26
    img.save(out / "05-ding-gukesh-p14.png")
    return board


def card_compare(out):
    img, d = canvas()
    header(d)
    title(d, "Ili du")
    cols = [("", 96), ("GUKESH", 820), ("SINDAROV", 1360)]
    for txt, x in cols:
        d.text((x, 290), txt, font=font(52, True), fill=ACCENT)
    rows = [
        ("Aĝo ĉe la 1-a partio", "20", "20"),
        ("Elo (novembro 2026)", "2710", "2782"),
        ("Loko en la mondo", "26-a", "4-a"),
        ("Venkoj inter ili (klasike)", "0", "2"),
    ]
    y = 390
    for label, a, b in rows:
        d.rounded_rectangle([86, y - 12, W - 86, y + 92], radius=14, fill=PANEL)
        d.text((110, y + 10), label, font=font(42), fill=MUTED)
        d.text((820, y + 4), a, font=font(56, True), fill=TEXT)
        d.text((1360, y + 4), b, font=font(56, True), fill=TEXT)
        y += 130
    d.text((96, 930), "+ 1 remiso (Wijk aan Zee, januaro 2026)", font=font(40), fill=MUTED)
    d.text((96, 990), "La plej juna matĉo por la mondĉampioneco en la historio",
           font=font(40, True), fill=TEXT)
    img.save(out / "07-komparo.png")


def thumbnail(out, board):
    img, d = canvas((1280, 720))
    b = board_png(board, 560)
    img.paste(b, (1280 - 560 - 30, 80), b)
    d.rectangle([0, 0, 1280, 10], fill=ACCENT)
    d.text((50, 40), "MATĈO POR LA", font=font(36, True), fill=ACCENT)
    d.text((50, 85), "MONDĈAMPIONECO 2026", font=font(36, True), fill=ACCENT)
    d.text((50, 165), "GUKESH", font=font(100, True), fill=TEXT, stroke_width=4, stroke_fill=BG)
    d.text((50, 300), "SINDAROV", font=font(100, True), fill=TEXT, stroke_width=4, stroke_fill=BG)
    d.rounded_rectangle([50, 500, 560, 590], radius=16, fill=ACCENT2)
    d.text((76, 508), "ANTAŬRIGARDO", font=font(56, True), fill=BG)
    d.text((50, 625), "Ĝenevo · ekde la 24-a de novembro", font=font(32), fill=MUTED)
    img.save(out / "miniaturo.png")


def main(pgn_path, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    g14 = None
    with open(pgn_path) as f:
        while (g := chess.pgn.read_game(f)):
            if g.headers.get("Round") == "14":
                g14 = g
    assert g14 is not None, "партия 14 не найдена в PGN"

    card_title(out, chess.Board())
    card_format(out)
    card_calendar(out)
    card_player(out, "04-gukesh.png", "GUKESH D.", "Mondĉampiono · Barato", [
        "Naskiĝis la 29-an de majo 2006 en Ĉenajo",
        "Grandmajstro je la aĝo de 12 jaroj",
        "2024: venkinto de la Turniro de Kandidatoj (Toronto)",
        "2024: mondĉampiono — 7½ : 6½ kontraŭ Ding Liren (Singapuro)",
        "Elo 2710 · 26-a en la mondo (novembro 2026)",
    ])
    g14_board = card_g14(out, g14)
    card_player(out, "06-sindarov.png", "JAVOKHIR SINDAROV", "Defianto · Uzbekio", [
        "Naskiĝis la 8-an de decembro 2005 en Taŝkento",
        "Grandmajstro je la aĝo de 12 jaroj",
        "2025: venkinto de la Monda Pokalo de FIDE",
        "2026: Turniro de Kandidatoj (Kipro) — 10 el 14, sen malvenko",
        "Elo 2782 · 4-a en la mondo (novembro 2026)",
    ])
    card_compare(out)
    thumbnail(out, g14_board)
    print("ok:", sorted(p.name for p in out.glob("*.png")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
