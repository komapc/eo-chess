"""Анимированная плашка «ABONU» для длинных роликов (своя, не копия ютубовской): кадры RGBA PNG + звук.

Ход анимации (~4,6 с): плашка выпрыгивает → курсор нажимает «ABONU» (кнопка → серая «ABONITA ✓», круг-волна,
щелчок) → курсор нажимает колокольчик (качается, становится оранжевым, «динь») → курсор уходит → плашка исчезает.
Ставить один раз за ролик, после вступления (0:40–1:00), в правую колонку под оценкой Stockfish.

Превью на кадре готового ролика:
  .venv/bin/python -I tools/abonu.py <video.mp4> <t_sek> <out.mp4>
"""
import hashlib
import io
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import cairosvg
import chess
import chess.svg

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, MUTED, PANEL, TEXT, font  # noqa: E402

VERSIO = 1
FPS = 30
SS = 3                                   # суперсэмплинг спрайтов
W, H = 820, 300                          # холст анимации
PX, PY, PW, PH = 40, 40, 700, 150        # плашка на холсте
BTN = (PX + 490, PY + PH // 2, 210, 66)  # центр x, y, ширина, высота кнопки
BELL = (PX + PW - 52, PY + PH // 2, 66)  # центр колокольчика, диаметр
DAUXRO = 4.6
T1, T2 = 1.15, 2.0                       # нажатия: кнопка, колокольчик
POZICIO = (1090, 640)                    # верхний левый угол холста на кадре 1920×1080 (плашка x=1130, y=680)
RUGA, GRIZA = (229, 57, 53), (74, 84, 79)


def _down(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def _plato():
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    # тень
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([(PX + 4) * SS, (PY + 8) * SS, (PX + PW + 4) * SS, (PY + PH + 8) * SS],
                                         radius=30 * SS, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10 * SS)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([PX * SS, PY * SS, (PX + PW) * SS, (PY + PH) * SS], radius=30 * SS,
                        fill=PANEL + (255,), outline=ACCENT + (255,), width=3 * SS)
    # аватар: белый конь на зелёном круге
    ax, ay, ad = PX + 24, PY + (PH - 104) // 2, 104
    d.ellipse([ax * SS, ay * SS, (ax + ad) * SS, (ay + ad) * SS], fill=ACCENT + (255,))
    kn = cairosvg.svg2png(bytestring=chess.svg.piece(chess.Piece(chess.KNIGHT, chess.WHITE)).encode(),
                          output_width=78 * SS, output_height=78 * SS)
    kn = Image.open(io.BytesIO(kn)).convert("RGBA")
    im.alpha_composite(kn, ((ax + 13) * SS, (ay + 11) * SS))
    d.text(((PX + 148) * SS, (PY + 30) * SS), "Ŝakludo", font=font(42 * SS, True), fill=TEXT)
    d.text(((PX + 150) * SS, (PY + 86) * SS), "ŝako en Esperanto", font=font(25 * SS), fill=MUTED)
    return _down(im)


def _butono(abonita):
    _, _, bw, bh = BTN
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw * SS - 1, bh * SS - 1], radius=bh * SS // 2, fill=(GRIZA if abonita else RUGA) + (255,))
    f = font(30 * SS if not abonita else 26 * SS, True)
    txt = "ABONITA" if abonita else "ABONU"
    tw = d.textlength(txt, font=f)
    gap = 40 * SS if abonita else 0
    x0 = (bw * SS - tw - gap) / 2 + gap
    y0 = (bh * SS - f.size * 1.36) / 2
    d.text((x0, y0), txt, font=f, fill=TEXT)
    if abonita:  # галочка
        cx, cy = x0 - 26 * SS, bh * SS / 2
        d.line([(cx - 11 * SS, cy), (cx - 3 * SS, cy + 8 * SS), (cx + 12 * SS, cy - 9 * SS)],
               fill=TEXT, width=5 * SS, joint="curve")
    return _down(im)


def _sonorilo(sxaltita):
    D = BELL[2]
    im = Image.new("RGBA", (D * SS, D * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = D * SS / 64
    d.ellipse([2 * s, 2 * s, 62 * s, 62 * s], fill=(ACCENT2 + (60,)) if sxaltita else (0, 0, 0, 0),
              outline=(ACCENT2 if sxaltita else MUTED) + (255,), width=int(3 * s))
    c = (ACCENT2 if sxaltita else TEXT) + (255,)
    d.ellipse([29.5 * s, 12 * s, 34.5 * s, 17 * s], fill=c)
    d.pieslice([21 * s, 15 * s, 43 * s, 39 * s], 180, 360, fill=c)
    d.polygon([(21 * s, 27 * s), (43 * s, 27 * s), (47 * s, 43 * s), (17 * s, 43 * s)], fill=c)
    d.rounded_rectangle([14 * s, 42 * s, 50 * s, 47 * s], radius=2.5 * s, fill=c)
    d.ellipse([28.5 * s, 46 * s, 35.5 * s, 53 * s], fill=c)
    return _down(im)


def _kursoro():
    pts = [(0, 0), (0, 36), (9, 28), (16, 43), (23, 40), (16, 25), (28, 25)]
    k = 1.25 * SS
    im = Image.new("RGBA", (int(34 * k) + 8, int(48 * k) + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(4 + x * k, 4 + y * k) for x, y in pts]
    d.polygon(p, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=int(2.2 * SS))
    return _down(im)


def _ease_back(x):
    c1 = 1.70158
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def _lerp(a, b, x):
    return (a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x)


def kadro(t, spr):
    plato, btn0, btn1, bel0, bel1, kur = spr
    lay = plato.copy()
    bx, by, bw, bh = BTN
    # кнопка: нажатие = сжатие 0.92 на 0,12 с
    press = 1 - 0.08 * math.sin(math.pi * min(max((t - T1) / 0.16, 0), 1))
    b = btn1 if t >= T1 + 0.08 else btn0
    if press != 1:
        b = b.resize((int(bw * press), int(bh * press)), Image.LANCZOS)
    lay.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2)))
    # колокольчик: качание после нажатия
    cx, cy, D = BELL
    bel = bel1 if t >= T2 + 0.05 else bel0
    if t > T2:
        tau = t - T2
        ang = 28 * math.exp(-3.2 * tau) * math.sin(2 * math.pi * 4.2 * tau)
        bel = bel.rotate(ang, resample=Image.BICUBIC, center=(D / 2, D * 14 / 64))
    lay.alpha_composite(bel, (int(cx - D / 2), int(cy - D / 2)))
    # волны от нажатий
    rip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rip)
    for tc, (x, y), rmax in ((T1, (bx, by), 95), (T2, (cx, cy), 60)):
        u = (t - tc) / 0.5
        if 0 <= u <= 1:
            r = rmax * (1 - (1 - u) ** 2)
            dr.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(200 * (1 - u))), width=4)
    lay = Image.alpha_composite(lay, rip)
    # общий «прыжок»: появление и исчезновение
    if t < 0.45:
        sc, al = 0.55 + 0.45 * _ease_back(t / 0.45), min(1, t / 0.2)
    elif t > DAUXRO - 0.45:
        u = (t - (DAUXRO - 0.45)) / 0.45
        sc, al = 1 - 0.3 * _ease(u), 1 - _ease(u)
    else:
        sc, al = 1.0, 1.0
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sc != 1:
        ccx, ccy = PX + PW / 2, PY + PH / 2
        lay2 = lay.resize((max(1, int(W * sc)), max(1, int(H * sc))), Image.LANCZOS)
        out.alpha_composite(lay2, (int(ccx - ccx * sc), int(ccy - ccy * sc)))
    else:
        out = lay
    if al < 1:
        a = np.asarray(out).copy()
        a[..., 3] = (a[..., 3] * max(al, 0)).astype(np.uint8)
        out = Image.fromarray(a, "RGBA")
    # курсор (кончик стрелки в точке)
    start, on_btn, on_bel = (W - 40, H - 25), (bx + 18, by + 8), (cx + 6, cy + 10)
    if 0.5 <= t <= 3.0:
        if t < 1.05:
            p = _lerp(start, on_btn, _ease((t - 0.5) / 0.55))
        elif t < 1.5:
            p = on_btn
        elif t < 1.92:
            p = _lerp(on_btn, on_bel, _ease((t - 1.5) / 0.42))
        elif t < 2.45:
            p = on_bel
        else:
            p = _lerp(on_bel, (cx + 60, cy + 95), _ease((t - 2.45) / 0.55))
        ka = min(1, (t - 0.5) / 0.15) * (1 - max(0, (t - 2.55) / 0.45))
        k = kur
        if abs(t - T1) < 0.1 or abs(t - T2) < 0.1:
            k = kur.resize((int(kur.width * 0.9), int(kur.height * 0.9)), Image.LANCZOS)
        if ka < 1:
            a = np.asarray(k).copy()
            a[..., 3] = (a[..., 3] * max(ka, 0)).astype(np.uint8)
            k = Image.fromarray(a, "RGBA")
        out.alpha_composite(k, (int(p[0] - 4 / SS), int(p[1] - 4 / SS)))
    return out


def sono(path, sr=48000):
    """Два щелчка (T1, T2) и тихий «динь» колокольчика (T2)."""
    n = int(DAUXRO * sr)
    a = np.zeros(n)
    rng = np.random.default_rng(3)
    for tc in (T1, T2):
        i = int(tc * sr)
        m = int(0.025 * sr)
        tt = np.arange(m) / sr
        klak = rng.normal(0, 1, m) * np.exp(-tt / 0.003) * 0.5 + np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt / 0.006) * 0.4
        a[i:i + m] += klak
    i = int((T2 + 0.03) * sr)
    tt = np.arange(n - i) / sr
    a[i:] += (np.sin(2 * np.pi * 1760 * tt) * 0.16 + np.sin(2 * np.pi * 2640 * tt) * 0.09
              + np.sin(2 * np.pi * 3520 * tt) * 0.05) * np.exp(-tt / 0.35) * (1 + 0.15 * np.sin(2 * np.pi * 7 * tt))
    a = np.clip(a * 0.9, -1, 1)
    pcm = (np.repeat(a[:, None], 2, axis=1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def dosierujo(kas):
    """Кадры и звук в кэше: <kas>/abonu-<hash>/0000.png…, sono.wav."""
    key = hashlib.sha1(f"{VERSIO}|{DAUXRO}|{W}x{H}".encode()).hexdigest()[:12]
    d = Path(kas) / f"abonu-{key}"
    n = int(round(DAUXRO * FPS))
    if not (d / "sono.wav").exists():
        d.mkdir(parents=True, exist_ok=True)
        spr = (_plato(), _butono(False), _butono(True), _sonorilo(False), _sonorilo(True), _kursoro())
        for i in range(n):
            kadro(i / FPS, spr).save(d / f"{i:04d}.png")
        sono(d / "sono.wav")
    return d


def ffmpeg_tavolo(kas, de, idx_v, pozicio=POZICIO):
    """Входы ffmpeg (кадры + звук: индексы idx_v, idx_v+1) и функция фильтра:
    filtro(v_lab, a_lab) → (строки, v_out, a_out). de — секунда начала в ролике."""
    d = dosierujo(kas)
    inputs = ["-framerate", str(FPS), "-i", str(d / "%04d.png"), "-i", str(d / "sono.wav")]
    ms = int(round(de * 1000))

    def filtro(v, a):
        rows = [f"[{idx_v}:v]setpts=PTS-STARTPTS+{de:.3f}/TB,format=rgba[ab_v]",
                f"[{v}][ab_v]overlay={pozicio[0]}:{pozicio[1]}:eof_action=pass[ab_vo]",
                f"[{idx_v + 1}:a]adelay={ms}|{ms},volume=0.8[ab_a]",
                f"[{a}][ab_a]amix=inputs=2:duration=first:normalize=0[ab_ao]"]
        return rows, "ab_vo", "ab_ao"

    return inputs, filtro


if __name__ == "__main__":
    vid, t0, out = sys.argv[1], float(sys.argv[2]), Path(sys.argv[3])
    kas = out.parent / ".abonu-kas"
    inp, filtro = ffmpeg_tavolo(kas, 0.6, 1)
    rows, vo, ao = filtro("0:v", "0:a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", "6", "-i", vid] + inp +
                   ["-filter_complex", ";".join(rows), "-map", f"[{vo}]", "-map", f"[{ao}]", "-t", "6",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out)],
                   check=True)
    print("preta:", out)
