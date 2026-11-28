"""Карты мест для ролика 00 (Natural Earth 1:10m, общественное достояние; data/geo/).

Запуск:  .venv/bin/python -I tools/mapoj_00.py videos/00-antaurigardo
Проекция Меркатора, рисуется в 2× и уменьшается (сглаживание). В углу — врезка с картой мира и рамкой.
Индию показываем только южную часть (Ченнаи и Гоа), спорные северные границы в кадр не попадают.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw  # noqa: E402

from cards_00 import ACCENT, ACCENT2, BG, MUTED, TEXT, H, W, font  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SS = 2
HEADER = "ŜAKLUDO · MATĈO POR LA MONDĈAMPIONECO 2026"   # другой ролик (токипона) подменяет
SEA = (13, 27, 33)
LAND = (34, 45, 39)
BORDER = (70, 86, 77)
HL_FILL = (28, 74, 48)

MAPS = [
    # stem, centro (lon, lat), larĝo en gradoj, emfazo (ADM0_A3 aŭ bbox), markiloj, titolo, subtitolo
    ("mapo-cologny", (8.2, 46.75), 7.5, ["CHE"],
     [(6.183, 46.217, "Cologny · Ĝenevo", "r", True)], "Cologny, apud Ĝenevo", "Svislando · ĉi tie okazas la matĉo"),
    ("mapo-cenajo", (77.6, 14.4), 18, ["IND"],
     [(80.27, 13.08, "Ĉenajo", "r", True)], "Ĉenajo", "Barato · ĉi tie naskiĝis Gukesh (2006)"),
    ("mapo-singapuro", (104.0, 2.5), 16, ["SGP"],
     [(103.82, 1.35, "Singapuro", "r", True)], "Singapuro", "matĉo por la mondĉampioneco 2024"),
    ("mapo-taskento", (64.5, 41.5), 22, ["UZB"],
     [(69.28, 41.31, "Taŝkento", "r", True)], "Taŝkento", "ĉefurbo de Uzbekio · ĉi tie naskiĝis Sindarov (2005)"),
    ("mapo-goa", (77.6, 14.4), 18, ["IND"],
     [(73.83, 15.49, "Goa", "l", True)], "Goa", "Barato · Monda Pokalo de FIDE 2025"),
    ("mapo-kipro", (33.3, 35.1), 5.5, [(32.0, 34.4, 34.8, 35.8)],
     [], "Kipro", "Turniro de Kandidatoj 2026"),
    ("mapo-wijk", (5.4, 52.25), 5.0, ["NLD"],
     [(4.603, 52.493, "Wijk aan Zee", "l", True), (4.90, 52.37, "Amsterdamo", "r", False)],
     "Wijk aan Zee", "Nederlando · turniro Tata Steel, januaro 2026"),
]


def merc(lat):
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def load(name):
    d = json.loads((ROOT / "data/geo" / name).read_text(encoding="utf-8"))
    feats = []
    for f in d["features"]:
        g = f["geometry"]
        if not g:
            continue
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [p[0] for p in polys]                     # только внешние контуры
        xs = [x for r in rings for x, _ in r]
        ys = [y for r in rings for _, y in r]
        feats.append({"p": f["properties"], "rings": rings, "bbox": (min(xs), min(ys), max(xs), max(ys))})
    return feats


def render(spec, countries, lakes, out):
    stem, (lon0, lat0), span, hl, markers, ttl, sub = spec
    w, h = W * SS, H * SS
    k = w / span
    my0 = merc(lat0)
    lat_half = (h / k) / 2
    lat_lo = math.degrees(2 * math.atan(math.exp(math.radians(my0 - lat_half))) - math.pi / 2)
    lat_hi = math.degrees(2 * math.atan(math.exp(math.radians(my0 + lat_half))) - math.pi / 2)
    view = (lon0 - span / 2, lat_lo, lon0 + span / 2, lat_hi)

    def P(lon, lat):
        return ((lon - lon0) * k + w / 2, -(merc(lat) - my0) * k + h / 2)

    def visible(b):
        return not (b[2] < view[0] or b[0] > view[2] or b[3] < view[1] or b[1] > view[3])

    def is_hl(f):
        for x in hl:
            if isinstance(x, str) and f["p"].get("ADM0_A3") == x:
                return True
            if isinstance(x, tuple):
                b = f["bbox"]
                if b[0] >= x[0] and b[1] >= x[1] and b[2] <= x[2] and b[3] <= x[3]:
                    return True
        return False

    img = Image.new("RGB", (w, h), SEA)
    d = ImageDraw.Draw(img)
    vis = [f for f in countries if visible(f["bbox"])]
    for f in vis:
        fill = HL_FILL if is_hl(f) else LAND
        for r in f["rings"]:
            pts = [P(x, y) for x, y in r]
            if len(pts) > 2:
                d.polygon(pts, fill=fill)
    for f in lakes:
        if visible(f["bbox"]) and (f["p"].get("scalerank") or 0) <= 9:
            for r in f["rings"]:
                pts = [P(x, y) for x, y in r]
                if len(pts) > 2:
                    d.polygon(pts, fill=SEA)
    island = any(isinstance(x, tuple) for x in hl)       # Кипр: остров одним цветом, без внутренних линий
    for f in vis:
        on = is_hl(f)
        if on and island:
            continue
        for r in f["rings"]:
            pts = [P(x, y) for x, y in r]
            if len(pts) > 2:
                d.line(pts + [pts[0]], fill=ACCENT if on else BORDER, width=(4 if on else 2) * SS, joint="curve")
    for lon, lat, label, side, main in markers:
        x, y = P(lon, lat)
        rr = (16 if main else 9) * SS
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=ACCENT2 if main else MUTED, outline=TEXT, width=3 * SS)
        fnt = font((52 if main else 38) * SS, True)
        tw = d.textlength(label, font=fnt)
        tx = x + rr + 14 * SS if side == "r" else x - rr - 14 * SS - tw
        d.text((tx, y - fnt.size * 0.62), label, font=fnt, fill=TEXT if main else MUTED,
               stroke_width=5 * SS, stroke_fill=BG)
    img = img.resize((W, H), Image.LANCZOS).convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    o.rectangle([0, 0, W, 140], fill=BG + (200,))
    o.rectangle([0, 0, W, 8], fill=ACCENT + (255,))
    o.text((96, 60), HEADER, font=font(34, True), fill=ACCENT + (255,))
    f1, f2 = font(72, True), font(40)
    bw = max(o.textlength(ttl, font=f1), o.textlength(sub, font=f2)) + 80
    o.rounded_rectangle([96, H - 250, 96 + bw, H - 70], radius=18, fill=BG + (225,))
    o.text((136, H - 232), ttl, font=f1, fill=TEXT + (255,))
    o.text((136, H - 135), sub, font=f2, fill=MUTED + (255,))
    img = Image.alpha_composite(img, ov)

    # врезка: весь мир (равнопромежуточная проекция) и рамка вида
    iw, ih = 360, 180
    ins = Image.new("RGB", (iw * SS, ih * SS), SEA)
    di = ImageDraw.Draw(ins)
    for f in countries:
        for r in f["rings"]:
            rr_ = r[::4] if len(r) > 40 else r
            if len(rr_) > 2:
                di.polygon([((x + 180) / 360 * iw * SS, (90 - y) / 180 * ih * SS) for x, y in rr_],
                           fill=HL_FILL if is_hl(f) else (52, 66, 58))
    bx0, by0 = (view[0] + 180) / 360 * iw * SS, (90 - view[3]) / 180 * ih * SS
    bx1, by1 = (view[2] + 180) / 360 * iw * SS, (90 - view[1]) / 180 * ih * SS
    if bx1 - bx0 < 10 * SS:
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        bx0, bx1, by0, by1 = cx - 5 * SS, cx + 5 * SS, cy - 4 * SS, cy + 4 * SS
    di.rectangle([bx0, by0, bx1, by1], outline=ACCENT2, width=3 * SS)
    ins = ins.resize((iw, ih), Image.LANCZOS)
    x0, y0 = W - iw - 60, 170
    frame = Image.new("RGB", (iw + 8, ih + 8), (60, 75, 66))
    img.paste(frame, (x0 - 4, y0 - 4))
    img.paste(ins, (x0, y0))
    img.convert("RGB").save(out / f"{stem}.png")


def main(video_dir):
    out = Path(video_dir) / "bildoj/video"
    out.mkdir(parents=True, exist_ok=True)
    countries = load("ne_10m_admin_0_countries.geojson")
    lakes = load("ne_10m_lakes.geojson")
    for spec in MAPS:
        render(spec, countries, lakes, out)
        print("ok", spec[0])


if __name__ == "__main__":
    main(sys.argv[1])
