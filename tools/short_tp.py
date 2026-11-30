"""YouTube Short на токипоне 1080×1920: партии 1–5 — лица, начальная позиция → быстрый прогон → финальная, итог.

Запуск:  .venv/bin/python -I tools/short_tp.py videos/tp-01-short
Читает:  <папка>/tekstoj.txt («ключ | текст»), videos/0N-partio-N/partio-N.pgn, data/fotoj/*.jpg.
Пишет:   <папка>/video/short.mp4 (немой черновик: тишина в звуковой дорожке).
Всё важное — в y 130…1560: низ (~1/5) и правый край кадра закрывает интерфейс Shorts.
"""
import random
import re
import subprocess
import sys
from pathlib import Path

import chess
import chess.pgn
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, TEXT, board_png, font  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 30
# Тайминги, с: open — заставка; партия — (старт, прогон, финал); у партии 5 финал — три фазы; fino — концовка.
TEMPOJ = {"open": 1.8, 1: (0.35, 1.0, 1.7), 2: (0.35, 1.0, 2.3), 3: (0.35, 1.0, 1.9), 4: (0.25, 0.7, 1.7),
          5: (0.35, 1.4, (0.9, 1.6, 1.8)), "fino": 2.2}
FOTOJ = {  # data/fotoj (FONTOJ.txt), кадрирование как в cards_00_video.py
    "G": ("gukesh-commons.jpg", (60, 0, 820, 950), "Frans Peeters · CC BY-SA 2.0", "jan Kukesi", "Gukesh"),
    "S": ("sindarov-commons.jpg", (181, 0, 1081, 1125), "MiroJP · CC BY-SA 4.0", "jan Sintalo", "Sindarov"),
}
PW, PH, PY = 300, 375, 200
PX = {"G": 170, "S": 610}
BS, BX, BY = 660, 210, 900


def tekstoj(path):
    out = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.strip() and not ln.startswith("#"):
            k, _, v = ln.partition("|")
            out[k.strip()] = re.sub(r"\s+#.*$", "", v).strip()
    return out


def ludoj():
    out = []
    for n in range(1, 6):
        g = chess.pgn.read_game(open(ROOT / f"videos/0{n}-partio-{n}/partio-{n}.pgn", encoding="utf-8"))
        res, white = g.headers["Result"], g.headers["White"]
        assert res == ("1-0" if n == 5 else "1/2-1/2"), (n, res)
        if n == 5:
            assert white.startswith("Sindarov"), white
        b, pos = g.board(), [g.board().copy()]
        for m in g.mainline_moves():
            b.push(m)
            pos.append(b.copy())
        out.append(("S" if white.startswith("Sindarov") else "G", pos))
    return out


_cache = {}


def tabulo(b):
    k = b.fen()
    if k not in _cache:
        lm = b.peek() if b.move_stack else None
        _cache[k] = board_png(b, BS, lastmove=lm)
    return _cache[k]


def portreto(key, stato):
    fn, box, credit, *_ = FOTOJ[key]
    ph = Image.open(ROOT / "data/fotoj" / fn).convert("RGB").crop(box).resize((PW, PH), Image.LANCZOS)
    if stato == "malvenko":
        ph = ImageEnhance.Brightness(ImageOps.grayscale(ph).convert("RGB")).enhance(0.55)
    d = ImageDraw.Draw(ph, "RGBA")
    d.rectangle([0, PH - 26, PW, PH], fill=(0, 0, 0, 150))
    fc = font(15)
    d.text((PW - 10 - d.textlength(credit, font=fc), PH - 23), credit, font=fc, fill=(225, 230, 227))
    return ph


def centre(d, y, txt, fnt, fill, cx=W // 2):
    d.text((cx - d.textlength(txt, font=fnt) / 2, y), txt, font=fnt, fill=fill)


def bazo(T, poentoj, walo, titolo, stato=None):
    """Неподвижная часть кадра: шапка, лица, имена, счёт, подпись над доской."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    centre(d, 130, T["supra"], font(36, True), ACCENT)
    for k in "GS":
        st = (stato or {}).get(k)
        ph = portreto(k, st)
        mask = Image.new("L", (PW, PH), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, PW - 1, PH - 1], radius=20, fill=255)
        img.paste(ph, (PX[k], PY), mask)
        col, wdt = (ACCENT2, 9) if st == "venko" else (ACCENT, 3)
        d.rounded_rectangle([PX[k] - 3, PY - 3, PX[k] + PW + 2, PY + PH + 2], radius=22, outline=col, width=wdt)
        cx = PX[k] + PW // 2
        centre(d, PY + PH + 14, FOTOJ[k][3], font(42, True), TEXT, cx)
        sub = FOTOJ[k][4] + ("" if walo is None else " · " + ("walo" if walo == k else "pimeja"))
        centre(d, PY + PH + 66, sub, font(30), MUTED, cx)
    if poentoj is not None:
        centre(d, 680, f"{poentoj[0]} : {poentoj[1]}", font(84, True), TEXT)
    centre(d, 815, titolo, font(54, True), ACCENT2)
    return img


def strio(img, linioj, skalo=1.0, dx=0, dy=0):
    """Надпись поверх доски: тёмная полоса и 1–2 строки; skalo > 1 — «влёт»."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sizes = [(t, s) for t, s in linioj if t]
    hgt = sum(s + 22 for _, s in sizes) + 40
    y0 = BY + BS // 2 - hgt // 2
    d.rectangle([0, y0, W, y0 + hgt], fill=(10, 14, 12, 215))
    y = y0 + 22
    for t, s in sizes:
        f = font(s, True)
        tw = d.textlength(t, font=f)
        if tw > W - 80:  # слишком длинно — уменьшить
            f = font(int(s * (W - 80) / tw), True)
            tw = d.textlength(t, font=f)
        d.text(((W - tw) / 2, y), t, font=f, fill=ACCENT2 if s >= 100 else TEXT)
        y += s + 22
    if skalo != 1.0:
        big = lay.resize((int(W * skalo), int(H * skalo)), Image.BICUBIC)
        lay = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
    img.paste(lay, (dx, dy), lay)


def kadro(baz, b, linioj=None, t_strio=None, skuo=0):
    img = baz.copy()
    tb = tabulo(b)
    img.paste(tb, (BX, BY), tb)
    if linioj:
        sk = 1.0 if t_strio is None or t_strio >= 0.15 else 1.35 - 0.35 * t_strio / 0.15
        dx, dy = (random.randint(-skuo, skuo), random.randint(-skuo, skuo)) if skuo else (0, 0)
        strio(img, linioj, sk, dx, dy)
    return img


def main(vdir):
    vd = ROOT / vdir if not Path(vdir).is_absolute() else Path(vdir)
    T = tekstoj(vd / "tekstoj.txt")
    L = ludoj()
    random.seed(5)
    frames = []  # список (функция → кадр); рисуем лениво, чтобы не держать всё в памяти

    def add(sec, fn):
        n0 = len(frames)
        for i in range(round(sec * FPS)):
            frames.append((fn, i / FPS))
        return n0

    start = chess.Board()
    b0 = bazo(T, (0, 0), None, "musi 1 – 5")
    add(TEMPOJ["open"], lambda t: kadro(b0, start, [(T["open"], 64)], t))
    pt = [0.0, 0.0]
    fmt = lambda x: ("½" if x == 0.5 else f"{int(x)}½" if x % 1 else f"{int(x)}")  # noqa: E731
    sxtampoj = {1: [(T["m1"], 100)], 2: [(T["m2"], 100), (T["m2b"], 54)], 3: [(T["m3"], 120)],
                4: [(T["m4"], 100), (T["m4b"], 54)]}
    for n, (walo, pos) in enumerate(L, 1):
        t_st, t_rp, t_fin = TEMPOJ[n]
        bz = bazo(T, (fmt(pt[0]), fmt(pt[1])), walo, f"musi nanpa {n}")
        add(t_st, lambda t, bz=bz, p=pos[0]: kadro(bz, p))
        nrp = round(t_rp * FPS)
        add(t_rp, lambda t, bz=bz, pos=pos, nrp=nrp: kadro(bz, pos[min(len(pos) - 1, round((t * FPS + 1) / nrp * (len(pos) - 1)))]))
        fin = pos[-1]
        if n < 5:
            pt = [pt[0] + 0.5, pt[1] + 0.5]
            bz2 = bazo(T, (fmt(pt[0]), fmt(pt[1])), walo, f"musi nanpa {n}")
            add(t_fin, lambda t, bz=bz2, fin=fin, s=sxtampoj[n]: kadro(bz, fin, s, t))
        else:
            a, b_, c = t_fin
            add(a, lambda t, bz=bz, fin=fin: kadro(bz, fin, [(T["m5"], 110)], t))
            pt = [pt[0], pt[1] + 1]
            bz2 = bazo(T, (fmt(pt[0]), fmt(pt[1])), walo, f"musi nanpa {n}", {"G": "malvenko", "S": "venko"})
            add(b_, lambda t, bz=bz2, fin=fin: kadro(bz, fin, [(T["m5"], 110), (T["m5b"], 50)], t))
            add(c, lambda t, bz=bz2, fin=fin: kadro(bz, fin, [(T["m5c"], 150)], t, skuo=14))
    bf = bazo(T, (fmt(pt[0]), fmt(pt[1])), None, "musi 1 – 5", {"G": "malvenko", "S": "venko"})
    add(TEMPOJ["fino"], lambda t: kadro(bf, L[-1][1][-1], [(T["fino"], 46)], t))

    out = vd / "video"
    out.mkdir(exist_ok=True)
    mp4 = out / "short.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                           "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for fn, t in frames:
        ff.stdin.write(fn(t).tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"{mp4}  {len(frames) / FPS:.1f} s, {len(frames)} kadroj")


if __name__ == "__main__":
    main(*sys.argv[1:])
