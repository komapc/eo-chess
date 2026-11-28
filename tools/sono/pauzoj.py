"""Тише в паузах: по времени букв из распознавания (asr_mms.py) находим промежутки между словами
и приглушаем в них всё, что заметно тише речи (вдохи, шум). Громкие места в паузах не трогаем —
вдруг модель пропустила слово. Запуск: python -I pauzoj.py вход.wav asr.json выход.wav [глубина_дБ=15] [порог_дБ_ниже_речи=18] [сдвиг_с=0]"""
import json, sys, wave
import numpy as np
inp, asr_path, out = sys.argv[1:4]
DEPTH = float(sys.argv[4]) if len(sys.argv) > 4 else 15.0
REL = float(sys.argv[5]) if len(sys.argv) > 5 else 18.0
SHIFT = sys.argv[6] if len(sys.argv) > 6 else ""          # "после_t:сдвиг" — поправка времени, если ASR делали на старом рендере
PRE, POST, MIN_GAP = 0.10, 0.14, 0.12
w = wave.open(inp); SR = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float) / 32768
chars = sorted((tm, c) for blk in json.load(open(asr_path)) for c, tm in blk["signoj"])
if SHIFT:
    after, d = map(float, SHIFT.split(":")); chars = [(t + d if t > after else t, c) for t, c in chars]
words, cur = [], None
for t, c in chars:
    if c == " ":
        if cur: words.append(cur); cur = None
    else:
        cur = [t, t] if cur is None else [cur[0], t]
if cur: words.append(cur)
dur = len(x) / SR
speech = np.zeros(int(dur * 100) + 1, bool)                  # 10-мс кадры
for a, b in words:
    speech[max(0, int((a - PRE) * 100)):int((b + POST) * 100) + 1] = True
F = SR // 100; m = len(x) // F
lv = 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
speech = speech[:m]
ref = float(np.median(lv[speech & (lv > -50)]))
gap = ~speech
# короткие промежутки (< MIN_GAP) не трогаем
i = 0
while i < m:
    if gap[i]:
        j = i
        while j < m and gap[j]: j += 1
        if (j - i) / 100 < MIN_GAP: gap[i:j] = False
        i = j
    else: i += 1
quiet = gap & (lv < ref - REL)
keep_loud = gap & ~quiet
target = np.where(quiet, -DEPTH, 0.0)
# громкие кадры в паузе и их соседей (±30 мс) оставляем открытыми; переходы — 30 мс
openm = np.convolve(~quiet, np.ones(7), mode="same") > 0
target[openm] = 0.0
g = np.convolve(target, np.ones(4) / 4, mode="same")
gain = 10 ** (np.interp(np.arange(len(x)), np.arange(m) * F + F / 2, g) / 20)
y = x * gain
with wave.open(out, "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
ly = 10 * np.log10(np.mean(y[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
print(f"vortoj {len(words)}, parolo-mediano {ref:.1f} dBFS; paŭzoj {gap.mean():.0%} de la tempo, mallaŭtigitaj {quiet.mean():.0%}")
print(f"en paŭzoj: antaŭe mediano {np.median(lv[gap]):.1f} / p90 {np.percentile(lv[gap], 90):.1f} dBFS → post {np.median(ly[gap]):.1f} / p90 {np.percentile(ly[gap], 90):.1f}")
# что громкое осталось в паузах — для проверки на слух
runs, i = [], 0
while i < m:
    if keep_loud[i]:
        j = i
        while j < m and keep_loud[j]: j += 1
        if j - i >= 8: runs.append((i / 100, (j - i) / 100, float(lv[i:j].max())))
        i = j
    else: i += 1
print(f"laŭtaj lokoj en paŭzoj (≥80 ms, ne tuŝitaj): {len(runs)}")
for t, d, mx in sorted(runs, key=lambda r: -r[2])[:12]:
    print(f"   {int(t // 60)}:{t % 60:04.1f}  {d:.2f} s  pinto {mx:.0f} dBFS")
