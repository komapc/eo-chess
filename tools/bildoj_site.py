"""Картинки для раздела «Kiel funkcias la matĉo» на eo.chess.lipu.dev (стиль карточек ролика 00).

Запуск из корня проекта:  .venv/bin/python -I tools/bildoj_site.py site/public/bildoj
Пишет PNG 1920×1080 (годятся прямо как слайды для видео) и WebP той же картинки для показа на сайте.
Все цифры — из videos/00-antaurigardo/fontoj.md (строки 11–15) и index.html; менять их только вместе.
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image

spec = importlib.util.spec_from_file_location("cards_00", Path(__file__).with_name("cards_00.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

W, H = c.W, c.H
DARK = (12, 18, 15)
LOCK = (58, 44, 30)


def center_text(d, box, text, fnt, fill):
    x0, y0, x1, y1 = box
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    d.text((x0 + (x1 - x0 - (r - l)) / 2 - l, y0 + (y1 - y0 - (b - t)) / 2 - t), text, font=fnt, fill=fill)


def card_clock(out):
    img, d = c.canvas()
    c.header(d)
    c.title(d, "Klasika tempokontrolo")
    # шахматные часы: корпус, две кнопки (правая нажата), два табло
    d.rounded_rectangle([196, 395, 376, 440], radius=12, fill=c.MUTED)
    d.rounded_rectangle([576, 418, 756, 440], radius=8, fill=c.ACCENT2)
    d.rounded_rectangle([96, 430, 856, 790], radius=40, fill=c.PANEL, outline=c.ACCENT, width=4)
    for x, disc in ((146, (240, 244, 241)), (496, (16, 22, 19))):
        d.rounded_rectangle([x, 500, x + 310, 640], radius=16, fill=DARK, outline=(43, 56, 50), width=2)
        center_text(d, (x, 500, x + 310, 640), "2:00:00", c.font(76, True), c.TEXT)
        cx = x + 155
        d.ellipse([cx - 26, 680, cx + 26, 732], fill=disc, outline=c.MUTED, width=3)
    d.text((96, 830), "Ĉiu ludanto havas sian propran tempon.", font=c.font(36), fill=c.MUTED)
    steps = [
        ("120 min", c.ACCENT, ["por la unuaj 40 movoj"]),
        ("+30 min", c.ACCENT2, ["post la 40-a movo,", "ĝis la fino de la partio"]),
        ("+30 s", c.ACCENT2, ["post ĉiu movo,", "ekde la 41-a"]),
    ]
    y = 330
    for big, col, lines in steps:
        d.rounded_rectangle([960, y, 1824, y + 170], radius=18, fill=c.PANEL)
        d.text((995, y + 30), big, font=c.font(72, True), fill=col)
        ly = y + 85 - len(lines) * 24
        for ln in lines:
            d.text((1340, ly), ln, font=c.font(36), fill=c.TEXT)
            ly += 48
        y += 200
    d.text((96, 990), "Fonto: FIDE, reguloj de la matĉo 2026", font=c.font(30), fill=c.MUTED)
    return img


def card_draw(out):
    img, d = c.canvas()
    c.header(d)
    c.title(d, "Kiam eblas proponi remison?")
    # дорожка ходов 1–40 (нельзя) и 41+ (можно)
    x0, y0, cw, g, ch = 96, 420, 31, 5, 90
    for i in range(40):
        x = x0 + i * (cw + g)
        d.rounded_rectangle([x, y0, x + cw, y0 + ch], radius=6, fill=LOCK)
        if (i + 1) in (1, 10, 20, 30, 40):
            center_text(d, (x - 20, y0 + ch + 10, x + cw + 20, y0 + ch + 56), str(i + 1), c.font(34, True), c.MUTED)
    xg = x0 + 40 * (cw + g) + 14
    for i in range(6):
        x = xg + i * (cw + g)
        d.rounded_rectangle([x, y0, x + cw, y0 + ch], radius=6, fill=c.ACCENT)
    d.text((xg + 6 * (cw + g) + 6, y0 + 8), "…", font=c.font(60, True), fill=c.ACCENT)
    center_text(d, (xg - 20, y0 + ch + 10, xg + cw + 20, y0 + ch + 56), "41", c.font(34, True), c.ACCENT)
    d.text((x0, y0 - 66), "Movoj 1–40: neniu propono de remiso", font=c.font(44, True), fill=c.ACCENT2)
    d.text((xg, y0 - 66), "Poste: eblas", font=c.font(44, True), fill=c.ACCENT)
    d.text((x0, 600), "La limo estas la 40-a movo de nigro.", font=c.font(40), fill=c.TEXT)
    d.rounded_rectangle([86, 700, W - 86, 885], radius=18, fill=c.PANEL)
    d.text((120, 725), "Pli frue remiso eblas nur per:", font=c.font(44, True), fill=c.TEXT)
    c.bullets(d, ["ripetiĝo de pozicio aŭ pato, konstatitaj de la arbitracianto"],
              x=120, y=800, max_w=1660, size=42)
    d.text((96, 990), "Fonto: FIDE, reguloj de la matĉo 2026", font=c.font(30), fill=c.MUTED)
    return img


def card_tiebreak(out):
    img, d = c.canvas()
    c.header(d)
    c.title(d, "Tajbreko ĉe 7 : 7")
    d.text((100, 240), "la 12-an de decembro", font=c.font(44), fill=c.MUTED)
    stages = [
        ("4 partioj", "rapidaj", "15 min + 10 s"),
        ("2 partioj", "rapidaj", "10 min + 5 s"),
        ("2 partioj", "fulmaj", "3 min + 2 s"),
        ("ĝis venko", "fulmaj partioj", "3 min + 2 s"),
    ]
    bw, gap, y0, y1 = 380, 68, 360, 800
    for i, (big, kind, tc) in enumerate(stages):
        x = 96 + i * (bw + gap)
        last = i == len(stages) - 1
        d.rounded_rectangle([x, y0, x + bw, y1], radius=22, fill=c.PANEL,
                            outline=c.ACCENT2 if last else c.ACCENT, width=4)
        d.text((x + 30, y0 + 36), f"{i + 1}.", font=c.font(40, True), fill=c.MUTED)
        d.text((x + 30, y0 + 110), big, font=c.font(58, True), fill=c.TEXT)
        d.text((x + 30, y0 + 190), kind, font=c.font(42), fill=c.TEXT)
        d.line([x + 30, y0 + 280, x + bw - 30, y0 + 280], fill=(43, 56, 50), width=3)
        d.text((x + 30, y0 + 315), tc, font=c.font(44, True), fill=c.ACCENT2)
        if not last:
            ax, ay = x + bw + 12, (y0 + y1) // 2
            d.polygon([(ax, ay - 26), (ax + 44, ay), (ax, ay + 26)], fill=c.ACCENT)
    d.text((96, 850), "Ĉiu sekva paŝo nur se la poentaro ankoraŭ estas egala.", font=c.font(40), fill=c.TEXT)
    d.text((96, 990), "Fonto: FIDE, reguloj de la matĉo 2026", font=c.font(30), fill=c.MUTED)
    return img


def save(img, out, stem):
    img.save(out / f"{stem}.png", optimize=True)
    img.resize((1280, 720), Image.LANCZOS).save(out / f"{stem}.webp", quality=88, method=6)


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    c.card_calendar(out, "kalendaro.png")
    save(Image.open(out / "kalendaro.png").convert("RGB"), out, "kalendaro")
    save(card_clock(out), out, "tempokontrolo")
    save(card_draw(out), out, "remiso")
    save(card_tiebreak(out), out, "tajbreko")
    for p in sorted(out.iterdir()):
        print(f"{p.name:22} {p.stat().st_size // 1024:5d} KB")


if __name__ == "__main__":
    main(sys.argv[1])
