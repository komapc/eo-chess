"""Горящая фигура для шортов: процедурный огонь (частицы → тепловая карта → палитра пламени), кадры RGBA PNG.

Слои поверх готового кадра доски (ffmpeg overlay, только на время сцены):
  огонь (весь) → фигура «обугленная» (та же, что на поле) → огонь ещё раз, полупрозрачный (языки поверх фигуры).
В tt_tabulo.py — ключ сцены «fajro»: "a3" (или ["a3", "d3"]). Кадры кэшируются по параметрам.

Проверка отдельно:  .venv/bin/python -I tools/fajro.py <out-dir> [sekundoj] [kvadrato_px]
"""
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import cairosvg
import chess
import chess.svg

VERSIO = 4
FPS = 30
# палитра «температура 0…1 → RGBA» (без тёмных полупрозрачных тонов — на светлых полях они грязные)
_STOPS = np.array([
    (0.00, 255, 40, 0, 0),
    (0.07, 255, 50, 0, 0),
    (0.16, 230, 55, 5, 130),
    (0.32, 255, 105, 10, 225),
    (0.52, 255, 160, 30, 255),
    (0.72, 255, 210, 85, 255),
    (0.90, 255, 245, 185, 255),
    (1.00, 255, 255, 240, 255),
])


def _blur(a, sigma):
    """Разделимое гауссово размытие (numpy, без scipy)."""
    r = max(1, int(sigma * 3))
    x = np.arange(-r, r + 1)
    k = np.exp(-x * x / (2 * sigma * sigma))
    k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), 1, a)


def geometrio(sq):
    """Размер холста огня и где на нём низ поля: (FW, FH, низ_поля_y)."""
    fw, fh = int(round(sq * 2.0)) // 2 * 2, int(round(sq * 3.3)) // 2 * 2
    return fw, fh, fh - sq * 0.12


def kadroj(sq, n, seed=7, pasxoj=3):
    """n кадров огня для поля размером sq px (классический «огонь»: тепло поднимается, смешивается с соседями
    и остывает по шумовой текстуре, которая едет вверх вместе с пламенем). Список uint8 RGBA (FH×FW×4)."""
    fw, fh, bottom = geometrio(sq)
    H, Wd = fh // 2, fw // 2                     # считаем в половинном разрешении
    rng = np.random.default_rng(seed)
    L = H * 4
    C = _blur(rng.random((L, Wd)), 1.6)
    C = (C - C.min()) / (C.max() - C.min())
    C = 0.003 + 0.045 * C ** 3                   # остывание за шаг: языки ~1 поле над фигурой, рваные
    xs = np.arange(Wd)
    cx = Wd / 2
    src_y = int((bottom - sq * 0.08) / 2)        # источник — у основания фигуры
    prof = np.exp(-(((xs - cx) / (sq * 0.36 / 2)) ** 2) / 2)
    F = np.zeros((H, Wd))
    E = np.zeros((0, 5))                         # искры: x, y, vx, vy, age (полное разрешение)
    out, step = [], 0
    for f in range(FPS + n):
        t = f / FPS
        for _ in range(pasxoj):
            jit = _blur(rng.random(Wd)[None, :], 1.5)[0]
            F[src_y - 2:src_y + 1, :] = np.maximum(F[src_y - 2:src_y + 1, :], (0.95 + 0.40 * jit) * prof)
            P = np.pad(F, ((0, 2), (1, 1)))
            N = (P[1:H + 1, 0:Wd] + P[1:H + 1, 1:Wd + 1] + P[1:H + 1, 2:Wd + 2] + P[2:H + 2, 1:Wd + 1]) / 4
            F = np.clip(N - C[(np.arange(H) + step) % L], 0, None)
            F[src_y + 1:, :] = 0
            step += 1
        if rng.random() < 0.30:
            E = np.vstack([E, [fw / 2 + rng.normal(0, sq * 0.18), bottom - sq * 0.5, rng.normal(0, sq * 0.5),
                               -rng.uniform(fh * 0.5, fh * 0.9), 0.0]])
        E[:, 2] += np.sin(t * 9 + E[:, 1] * 0.1) * sq * 2 / FPS
        E[:, 0] += E[:, 2] / FPS
        E[:, 1] += E[:, 3] / FPS
        E[:, 4] += 1 / FPS
        E = E[(E[:, 4] < 1.2) & (E[:, 1] > 0)]
        if f < FPS:
            continue
        flick = 0.94 + 0.06 * np.sin(t * 21) * np.sin(t * 6.7 + 1)
        big = np.asarray(Image.fromarray((F * flick * 255).clip(0, 255).astype(np.uint8), "L")
                         .resize((fw, fh), Image.BILINEAR)).astype(float) / 255
        glow = _blur(big, sq * 0.12) * 0.55          # ореол — тем же оранжевым, слабее
        h = np.maximum(big, glow)
        rgba = np.stack([np.interp(h, _STOPS[:, 0], _STOPS[:, c]) for c in range(1, 5)], axis=-1)
        for x, y, *_ in E:
            x, y = int(x), int(y)
            if 1 <= x < fw - 1 and 1 <= y < fh - 1:
                rgba[y - 1:y + 1, x - 1:x + 1] = (255, 220, 120, 255)
        out.append(rgba.clip(0, 255).astype(np.uint8))
    return out


def kadroj_dosierujo(kas, sq, sekundoj, seed=7):
    """Кадры в кэше: <kas>/fajro-<hash>/0000.png…; возвращает папку."""
    n = int(np.ceil(sekundoj * FPS)) + 2
    key = hashlib.sha1(f"{VERSIO}|{sq}|{n}|{seed}".encode()).hexdigest()[:12]
    d = Path(kas) / f"fajro-{key}"
    if not (d / f"{n - 1:04d}.png").exists():
        d.mkdir(parents=True, exist_ok=True)
        for i, a in enumerate(kadroj(sq, n, seed)):
            Image.fromarray(a, "RGBA").save(d / f"{i:04d}.png")
    return d


def bruligita(piece, sq):
    """Фигура как на доске (chess.svg), «обугленная»: темнее и рыжее."""
    png = cairosvg.svg2png(bytestring=chess.svg.piece(piece).encode(), output_width=int(round(sq)),
                           output_height=int(round(sq)))
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")).astype(float)
    a[..., 0] *= 0.95
    a[..., 1] *= 0.62
    a[..., 2] *= 0.42
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def ffmpeg_tavoloj(okazoj, kas, sq, sq_xy, idx0, fps=FPS):
    """okazoj: [(de, gxis, chess.Square, chess.Piece)]. Возвращает (доп. входы ffmpeg, функцию фильтра):
    filtro(label_in) → (список строк фильтра, label_out)."""
    fw, fh, bottom = geometrio(sq)
    inputs, plan = [], []
    for k, (a, b, s, piece) in enumerate(okazoj):
        d = kadroj_dosierujo(kas, sq, b - a + 0.5, seed=7 + k)
        g = Path(kas) / f"bruligita-{piece.symbol()}-{int(round(sq))}.png"
        if not g.exists():
            bruligita(piece, sq).save(g)
        inputs += ["-framerate", str(fps), "-i", str(d / "%04d.png"), "-loop", "1", "-i", str(g)]
        cx, cy = sq_xy(s)
        fx, fy = int(round(cx - fw / 2)), int(round(cy + sq / 2 - bottom))
        gx, gy = int(round(cx - sq / 2)), int(round(cy - sq / 2))
        plan.append((a, b, idx0 + 2 * k, idx0 + 2 * k + 1, fx, fy, gx, gy))

    def filtro(lab):
        rows = []
        for k, (a, b, fi, gi, fx, fy, gx, gy) in enumerate(plan):
            en = f"enable='between(t,{a:.3f},{b:.3f})'"
            rows += [f"[{fi}:v]setpts=PTS-STARTPTS+{a:.3f}/TB,format=rgba,split[fa{k}][fb{k}]",
                     f"[fb{k}]colorchannelmixer=aa=0.35[fc{k}]",
                     f"[{lab}][fa{k}]overlay={fx}:{fy}:eof_action=pass:{en}[fx{k}a]",
                     f"[fx{k}a][{gi}:v]overlay={gx}:{gy}:shortest=0:{en}[fx{k}b]",
                     f"[fx{k}b][fc{k}]overlay={fx}:{fy}:eof_action=pass:{en}[fx{k}c]"]
            lab = f"fx{k}c"
        return rows, lab

    return inputs, filtro


if __name__ == "__main__":
    out = Path(sys.argv[1])
    sek = float(sys.argv[2]) if len(sys.argv) > 2 else 3
    sq = float(sys.argv[3]) if len(sys.argv) > 3 else 85.4
    print(kadroj_dosierujo(out, sq, sek))
