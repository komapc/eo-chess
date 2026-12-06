"""Убрать вдохи и щелчки из готовой склейки: глушим всё, что не речь.

Запуск:
    .venv/bin/python -I tools/sono/spiroj.py <склейка.wav> <выход.wav> [--profundo=30]
Речь = ядро + звук, примыкающий к нему.
  Ядро — громкие кадры (> −20 dBFS, ≥ 2 подряд: вдохи тише) и голосовые кадры: кадр 25 мс (шаг 10 мс, сигнал ~11 кГц) — «голосовой», если NCCF на задержках 2,5…14 мс
  (70…400 Гц) > 0,6 и громкость > −42 dBFS, и так ≥ 3 кадра подряд. В каждом слове эсперанто есть гласная.
  От ядра расширяем, пока полная громкость (вся полоса — шипящие тоже) выше −50 dBFS: назад до 0,16 с (глухое
  начало: s, ŝ, ĉ, k, str), вперёд до 0,40 с (хвосты -s, -n, затухание); + 30 мс запаса; промежутки < 0,12 с не трогаем.
Остальное — паузы и отдельные «островки» шума (вдох, щелчок, шорох) — ослабление на --profundo дБ с краями 20 мс.
Вдох вплотную к слову (без провала ниже −50 dBFS) этим способом не отделить — остаётся, если ≤ 0,16 с.
Печатает приглушённые места громче −45 dBFS: это и есть убранные вдохи/щелчки.
"""
import sys
import wave

import numpy as np

PRE_MAX, POST_MAX, PAD, MIN_GAP, FADE = 0.16, 0.40, 0.03, 0.12, 0.02
FLOOR, LOUD_DB = -50.0, -20.0
HOP = 0.010
VOICE_R, VOICE_DB = 0.60, -42.0

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict((a[2:].split("=", 1) + [""])[:2] for a in sys.argv[1:] if a.startswith("--"))
src, out = pos
depth = float(opt.get("profundo") or 30)

with wave.open(src) as w:                 # склейка assemble.py: моно, 16 бит
    sr = w.getframerate()
    y = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
n = len(y)
# голос: нормированная взаимная корреляция (NCCF, как в RAPT) на ~11 кГц, окно 25 мс, шаг 10 мс
Y = np.fft.rfft(y)
Y[int(len(Y) * 4500 / (sr / 2)):] = 0
dec = 4
x = np.fft.irfft(Y, n)[::dec]
fs = sr / dec
W, hop = int(0.025 * fs), int(HOP * fs)
lo, hi = int(fs / 400), int(fs / 70)
nf = max(0, (len(x) - W - hi) // hop)
st = hop * np.arange(nf)
view = np.lib.stride_tricks.sliding_window_view(x, W)
c2 = np.r_[0, np.cumsum(x ** 2)]
en = c2[W:] - c2[:-W]                                   # энергия окна с каждого отсчёта
A = view[st]
r = np.zeros(nf)
for lag in range(lo, hi + 1):
    num = np.einsum("ij,ij->i", A, view[st + lag])
    r = np.maximum(r, num / np.sqrt(en[st] * en[st + lag] + 1e-12))
db = 10 * np.log10(en[st] / W + 1e-12)
voiced = (r > VOICE_R) & (db > VOICE_DB)
# одиночные «голосовые» кадры среди шума — не голос: нужно ≥ 3 подряд
k3 = np.convolve(voiced.astype(int), np.ones(3, int), mode="full")
ok = np.zeros(nf, bool)
for j in np.flatnonzero(k3 == 3):                     # окна из 3 голосовых кадров подряд
    ok[max(0, j - 2):j + 1] = True
voiced = ok
# полная громкость тех же кадров (вся полоса), шаг 10 мс
hop0, win0 = hop * dec, W * dec                         # те же кадры, что у NCCF (шаг ровно hop·dec)
c20 = np.r_[0, np.cumsum(y ** 2)]
st0 = np.minimum(hop0 * np.arange(nf), n - win0)
dbf = 10 * np.log10((c20[st0 + win0] - c20[st0]) / win0 + 1e-12)
loud = dbf > FLOOR
# громкое (> −20 dBFS, ≥ 2 кадра подряд) — тоже речь, даже без голоса: скрипучий/придыхательный голос, громкие s, ŝ
lc = (dbf > LOUD_DB).astype(int)
core = voiced | (np.convolve(lc, [1, 1], mode="same") == 2) | (np.convolve(lc, [1, 1], mode="full")[1:] == 2)
speech = core.copy()
d = np.diff(np.r_[0, core.astype(np.int8), 0])
for a0, b0 in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
    j = b0
    while j < nf and loud[j] and j - b0 < POST_MAX / HOP:
        j += 1
    speech[b0:j] = True
    j = a0 - 1
    while j >= 0 and loud[j] and a0 - 1 - j < PRE_MAX / HOP:
        j -= 1
    speech[j + 1:a0] = True
mask = np.zeros(n, bool)
for i in np.flatnonzero(speech):
    mask[max(0, i * hop0 - int(PAD * sr)):min(n, i * hop0 + win0 + int(PAD * sr))] = True
# короткие промежутки не трогаем
edges = np.flatnonzero(np.diff(np.r_[0, mask.astype(np.int8), 0]))
starts, ends = edges[::2], edges[1::2]
for e0, s1 in zip(ends[:-1], starts[1:]):
    if (s1 - e0) / sr < MIN_GAP:
        mask[e0:s1] = True

gain = np.where(mask, 1.0, 10 ** (-depth / 20))
fl = int(FADE * sr)
k = np.hanning(2 * fl + 1)
k /= k.sum()
gain = np.convolve(gain, k, mode="same")          # плавные края

# отчёт: приглушённые места громче −45 dBFS
edges = np.flatnonzero(np.diff(np.r_[0, (~mask).astype(np.int8), 0]))
loud, total = [], 0.0
for a, z in zip(edges[::2], edges[1::2]):
    total += (z - a) / sr
    seg = y[a:z]
    w10 = int(0.05 * sr)
    if len(seg) >= w10:
        pk = 10 * np.log10(np.convolve(seg ** 2, np.ones(w10) / w10, mode="valid").max() + 1e-12)
        if pk > -45:
            loud.append((a / sr, z / sr, pk))

with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((np.clip(y * gain, -1, 1) * 32767).astype("<i2").tobytes())
print(f"preta: {out} | mallaŭtigitaj je {depth:.0f} dB: {total:.1f} s el {n / sr:.1f} s; "
      f"spiroj/bruoj > −45 dBFS: {len(loud)}")
for a, z, pk in loud:
    print(f"  {int(a // 60)}:{a % 60:04.1f}–{int(z // 60)}:{z % 60:04.1f}  {z - a:.2f} s  pinto {pk:.0f} dBFS")
