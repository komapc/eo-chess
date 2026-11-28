"""Склейка выбранных дублей + обработка: ФВЧ, шумоподавление, лёгкий срез верха, компрессор, −16 LUFS, лимитер."""
import json, sys, wave
import numpy as np
import subprocess
from pathlib import Path
POS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPT = dict((a[2:].split("=", 1) + [""])[:2] for a in sys.argv[1:] if a.startswith("--"))
kdir, outdir = POS[0], POS[1]
TARGET = float(POS[2]) if len(POS) > 2 else -17.0      # LUFS
REL_MS = float(POS[3]) if len(POS) > 3 else 30.0       # спад лимитера
USE_DF = "df" in OPT                                   # --df[=предел дБ]: DeepFilterNet3 вместо спектрального вычитания
WARM = "varma" in OPT                                  # --varma: меньше верхов, чуть больше низкой середины
NAME = OPT.get("nomo") or "v0-provo"
DF_PY = Path(__file__).resolve().parents[2] / ".venv-df" / "bin" / "python"
SR = 44100
# EDL: кусок → список (клип, от, до). Отступы добавляются ниже.
EDL = [
 ("0.1", [(20, 1.2, 8.7)]), ("0.2", [(1, 8.4, 32.1)]), ("0.3", [(1, 34.1, 43.9)]),
 ("1.1", [(2, 3.2, 24.0)]), ("1.2", [(2, 25.6, 42.6)]), ("1.3", [(25, 0.9, 29.2)]),
 ("1.4", [(3, 0.4, 16.0)]), ("1.5", [(3, 17.6, 40.8)]),
 ("2.1", [(4, 0.6, 19.2)]), ("2.2", [(26, 1.4, 22.7)]), ("2.3", [(20, 10.7, 54.5)]), ("2.4", [(21, 1.3, 26.0)]),
 ("3.1", [(7, 0.2, 17.0)]), ("3.2", [(21, 28.4, 41.8)]), ("3.3", [(28, 1.4, 23.4)]), ("3.4", [(8, 40.4, 60.9)]),
 ("4.1", [(30, 0.2, 26.5)]), ("4.2", [(11, 1.3, 22.3)]), ("4.3", [(13, 0.2, 14.4)]),
 ("5.1", [(21, 43.6, 59.75), (21, 64.8, 75.8)]), ("5.2", [(15, 1.0, 10.8)]), ("5.3", [(16, 0.4, 9.7)]),
 ("6.1", [(23, 1.4, 11.6), (17, 14.8, 18.6), (23, 19.0, 21.8)]),
]
PAD_IN, PAD_OUT = 0.12, 0.22
GAP_SPLICE, GAP_PIECE, GAP_SECTION = 0.45, 0.75, 1.3
MAX_PAUSE, SET_PAUSE = 0.9, 0.7
clips = {}
def clip(k):
    if k not in clips:
        w = wave.open(f"{kdir}/k{k:02d}.wav")
        clips[k] = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    return clips[k]
def fade(x, ms=12):
    n = min(len(x) // 2, int(ms / 1000 * SR)); r = np.linspace(0, 1, n)
    x = x.copy(); x[:n] *= r; x[-n:] *= r[::-1]; return x
# room tone: самые ровные 2 с во всей записи (клип 16, после конца речи); у начала клипа 1 есть вдох
tone = clip(16)[int(32.6 * SR):int(34.4 * SR)]
def room(sec):
    n = int(sec * SR); reps = int(np.ceil(n / len(tone))) + 1
    return fade(np.tile(tone, reps)[:n], 30) if n > 0 else np.zeros(0)
def frames_db(x, F=int(0.02 * SR)):
    m = len(x) // F
    return 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
thr = -47.8
def shorten_pauses(x):
    db = frames_db(x); F = int(0.02 * SR); act = db > thr
    out, i, last = [], 0, 0
    while i < len(act):
        if not act[i]:
            j = i
            while j < len(act) and not act[j]: j += 1
            if i > 0 and j < len(act) and (j - i) * 0.02 > MAX_PAUSE:
                keep = int(SET_PAUSE / 0.02); a = i + keep // 2; b = j - keep // 2
                out.append(fade(x[last:a * F], 8) if last else x[last:a * F]); last = b * F
            i = j
        else: i += 1
    out.append(x[last:])
    return np.concatenate([fade(o, 8) for o in out])
pieces, cues, t, rooms, splices = [], [], 0.0, [], []
def add_room(sec):
    global t
    rooms.append((t, t + sec)); pieces.append(room(sec)); t += sec
add_room(0.6)
prev_sec = None
for pid, segs in EDL:
    sec = pid.split(".")[0]
    if prev_sec is not None:
        g = GAP_SECTION if sec != prev_sec else GAP_PIECE
        add_room(g)
    prev_sec = sec
    cues.append((pid, round(t, 2)))
    for n, (k, a, b) in enumerate(segs):
        if n: add_room(GAP_SPLICE); splices.append((pid, round(t, 2)))
        x = clip(k); s0 = max(0, int((a - PAD_IN) * SR)); s1 = min(len(x), int((b + PAD_OUT) * SR))
        seg = shorten_pauses(fade(x[s0:s1]))
        pieces.append(seg); t += len(seg) / SR
add_room(1.5)
raw = np.concatenate(pieces)
def save(path, y):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
save(f"{outdir}/v0-kruda.wav", raw)
if USE_DF:
    tmp_in, tmp_out = f"{outdir}/.df-en.wav", f"{outdir}/.df-el.wav"
    save(tmp_in, raw)
    cmd = [str(DF_PY), "-I", str(Path(__file__).with_name("df_enh.py")), tmp_in, tmp_out] + ([OPT["df"]] if OPT["df"] else [])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(tmp_out); raw_df = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    Path(tmp_in).unlink(); Path(tmp_out).unlink()
# --- обработка ---
def fft_filter(x, mag):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * mag(f), len(x))
hp = lambda f: 1 / np.sqrt(1 + (90 / np.maximum(f, 1e-3)) ** 4)
def shelf(fc, db):
    g = 10 ** (db / 20); return lambda f: 1 + (g - 1) / (1 + (fc / np.maximum(f, 1e-3)) ** 2)
y = fft_filter(raw, hp)
if USE_DF:
    y = fft_filter(raw_df[:len(raw)], hp)
else:
    # шумоподавление: спектральное вычитание с полом −9 дБ и сглаживанием
    N, H = 2048, 512; win = np.hanning(N)
    def stft(x):
        pad = np.concatenate([np.zeros(N), x, np.zeros(N)]); m = (len(pad) - N) // H
        idx = np.arange(N)[None, :] + H * np.arange(m)[:, None]
        return np.fft.rfft(pad[idx] * win, axis=1), len(x)
    def istft(X, n):
        m = X.shape[0]; out = np.zeros(m * H + N); wsum = np.zeros_like(out); fr = np.fft.irfft(X, N, axis=1) * win
        for i in range(m):
            out[i * H:i * H + N] += fr[i]; wsum[i * H:i * H + N] += win ** 2
        out /= np.maximum(wsum, 1e-8); return out[N:N + n]
    noise_prof = np.mean(np.abs(stft(fft_filter(tone, hp))[0]), axis=0)
    X, n = stft(y); mag = np.abs(X)
    floor = 10 ** (-9 / 20)
    g = np.clip(1 - (1.8 * noise_prof[None, :] / np.maximum(mag, 1e-12)) ** 2, 0, 1) ** 0.5
    g = np.maximum(g, floor)
    for i in range(1, g.shape[0]):           # сглаживание во времени (быстрая атака, медленный спад)
        g[i] = np.maximum(g[i], g[i - 1] * 0.7)
    g = np.apply_along_axis(lambda r: np.convolve(r, np.ones(5) / 5, mode="same"), 1, g)
    y = istft(X * g, n)
def peak(fc, db, oct_w=0.7):
    g = 10 ** (db / 20); return lambda f: 1 + (g - 1) * np.exp(-np.log2(np.maximum(f, 1e-3) / fc) ** 2 / (2 * oct_w ** 2))
if WARM:
    y = fft_filter(y, lambda f: shelf(4500, -5.0)(f) * peak(220, 2.5)(f))
else:
    y = fft_filter(y, shelf(6500, -3.0))
# экспандер пауз: ниже (шум + 10 дБ) — плавно до −14 дБ; открывается за 5 мс, держит 60 мс, закрывается за 100 мс
Be = int(0.005 * SR); me = len(y) // Be + 1
ep = np.concatenate([y, np.zeros(me * Be - len(y))]).reshape(me, Be)
le = 10 * np.log10(np.mean(ep ** 2, axis=1) + 1e-12)
le = np.maximum.reduce([np.roll(le, k) for k in range(-2, 3)])           # ±10 мс сглаживание по максимуму
NF = float(np.percentile(le, 10))
target = np.where(le > NF + 10, 0.0, -np.minimum(14.0, (NF + 10 - le) * 2.0))
hold = int(0.06 / 0.005); ge = np.zeros(me); since = hold
target = np.maximum.reduce([np.roll(target, -k) for k in range(2)])   # 10 мс упреждения открытия
cur = target[0]
for i in range(me):
    t = target[i]
    if t > cur: cur = t; since = 0                                       # открыться сразу
    else:
        since += 1
        if since > hold: cur = max(t, cur - 14 * 0.005 / 0.1)            # −14 дБ за 100 мс
    ge[i] = cur
y = y * 10 ** (np.interp(np.arange(len(y)), np.arange(me) * Be + Be / 2, ge) / 20)
# быстрый компрессор верхов (> 3.5 кГц): взрывы t/p/k и шипящие. Атака ~1 мс, спад 20 мс, 4:1 выше p95 уровня речи
lp35 = lambda f: 1 / np.sqrt(1 + (np.maximum(f, 1e-3) / 3500) ** 8)
lo = fft_filter(y, lp35); hi = y - lo
Bh = int(0.001 * SR); mh = len(hi) // Bh + 1
hp_ = np.concatenate([hi, np.zeros(mh * Bh - len(hi))]).reshape(mh, Bh)
pkh = 20 * np.log10(np.max(np.abs(hp_), axis=1) + 1e-9)
act = pkh > np.percentile(pkh, 10) + 15
HTHR = float(np.percentile(pkh[act], 95))
grh = np.where(pkh > HTHR, (pkh - HTHR) * (1 - 1 / 4), 0.0)
grh = np.maximum.reduce([np.roll(grh, -k) for k in range(2)])      # 1 мс упреждения
smh = np.zeros_like(grh); relh = np.exp(-1 / 20)
for i in range(mh):
    prev = smh[i - 1] if i else 0.0
    smh[i] = grh[i] if grh[i] > prev else prev * relh
gh = 10 ** (-np.interp(np.arange(len(hi)), np.arange(mh) * Bh + Bh / 2, smh) / 20)
y = lo + hi * gh
HF_TIME = np.mean(smh > 1)
# компрессор по 10-мс блокам: порог = медианный уровень речи, 3:1
B = int(0.01 * SR); m = len(y) // B
lev = 10 * np.log10(np.mean(y[:m * B].reshape(m, B) ** 2, axis=1) + 1e-12)
CTHR = float(np.median(lev[lev > np.percentile(lev, 10) + 15]))
gr = np.where(lev > CTHR, (lev - CTHR) * (1 - 1 / 3), 0.0)
sm = np.zeros_like(gr)
for i in range(m):
    prev = sm[i - 1] if i else 0.0
    sm[i] = prev + (gr[i] - prev) * (0.6 if gr[i] > prev else 0.08)
gain = 10 ** (-np.interp(np.arange(len(y)), np.arange(m) * B + B / 2, sm) / 20)
y = y * gain
# громкость BS.1770 (K-взвешивание приближённо в частотной области)
def lufs(x):
    kw = fft_filter(x, lambda f: shelf(1500, 4.0)(f) / np.sqrt(1 + (38 / np.maximum(f, 1e-3)) ** 2))
    bl, hop = int(0.4 * SR), int(0.1 * SR)
    z = np.array([np.mean(kw[i:i + bl] ** 2) for i in range(0, len(kw) - bl, hop)])
    l = -0.691 + 10 * np.log10(z + 1e-12); z = z[l > -70]
    rel = -0.691 + 10 * np.log10(np.mean(z)) - 10
    z = z[(-0.691 + 10 * np.log10(z)) > rel]
    return -0.691 + 10 * np.log10(np.mean(z))
def limit(z, ceil_db=-1.5, rel_ms=25):
    B = 32; m = len(z) // B + 1; zp = np.concatenate([z, np.zeros(m * B - len(z))])
    pk = np.max(np.abs(zp.reshape(m, B)), axis=1); ceil = 10 ** (ceil_db / 20)
    need = np.minimum(1, ceil / np.maximum(pk, 1e-9))
    look = np.minimum.reduce([np.roll(need, -k) for k in range(4)])
    env = np.empty(m); cur = 1.0; rel = np.exp(-B / (rel_ms / 1000 * SR))
    for i in range(m):
        cur = look[i] if look[i] < cur else min(1.0, look[i], 1 - (1 - cur) * rel); env[i] = cur
    out = zp * np.interp(np.arange(len(zp)), np.arange(m) * B + B / 2, env)
    return np.clip(out[:len(z)], -ceil, ceil), env
L0 = lufs(y); gdb = TARGET - L0
for _ in range(4):                       # подбираем усиление так, чтобы ПОСЛЕ лимитера было −16 LUFS
    out, env = limit(y * 10 ** (gdb / 20), rel_ms=REL_MS)
    gdb += TARGET - lufs(out)
y = out
lim_time = np.mean(env < 10 ** (-1 / 20)); lim3 = np.mean(env < 10 ** (-3 / 20)); clipped = int(np.sum(np.abs(out) >= 10 ** (-1.5 / 20) * 0.9999))
# вставленные паузы (room tone между кусками и по краям) — ровно −64 dBFS, без всплесков; края пауз 25 мс не трогаем
for a, b in rooms:
    i0, i1 = int((a + 0.025) * SR), int((b - 0.025) * SR)
    if i1 - i0 < int(0.06 * SR): continue
    seg = y[i0:i1]; fr = np.sqrt(np.mean(seg[:len(seg) // 441 * 441].reshape(-1, 441) ** 2, axis=1) + 1e-12)
    gk = np.minimum(1.0, 10 ** (-64 / 20) / fr)                     # по 10-мс окнам
    gk = np.convolve(np.concatenate([[1, 1], gk, [1, 1]]), np.ones(5) / 5, mode="same")[2:-2]
    g_s = np.interp(np.arange(len(seg)), np.arange(len(gk)) * 441 + 220, gk)
    r = min(len(seg) // 2, int(0.02 * SR)); ramp = np.linspace(1, 0, r)
    g_s[:r] = np.maximum(g_s[:r], ramp); g_s[-r:] = np.maximum(g_s[-r:], ramp[::-1])
    y[i0:i1] = seg * g_s
fi = int(0.3 * SR); y[:fi] *= np.linspace(0, 1, fi) ** 2; fo = int(0.8 * SR); y[-fo:] *= np.linspace(1, 0, fo) ** 2
L1 = lufs(y)
save(f"{outdir}/{NAME}.wav", y)
with open(f"{outdir}/v0-pecoj-tempoj.txt", "w") as f:
    for pid, tt in cues: f.write(f"{int(tt // 60)}:{tt % 60:05.2f}\t{pid}\n")
    for pid, tt in splices: f.write(f"{int(tt // 60)}:{tt % 60:05.2f}\t{pid} (gluo inter du prenoj)\n")
print(f"altoj: sojlo {HTHR:.1f} dBFS, laboras dum {HF_TIME:.1%} | kompresoro sojlo {CTHR:.1f} dBFS | limigilo > 1 dB dum {lim_time:.1%}, > 3 dB dum {lim3:.1%}, ĉe la plafono {clipped} specimenoj")
print(f"daŭro {len(y) / SR // 60:.0f}:{len(y) / SR % 60:04.1f} | laŭteco antaŭ {L0:.1f} → post {L1:.1f} LUFS | pinto {20 * np.log10(np.max(np.abs(y))):.1f} dBFS | limigilo maks. {20 * np.log10(env.min()):.1f} dB | gajno {gdb:+.1f} dB")
print("komencoj:", " ".join(f"{p}@{int(tt // 60)}:{tt % 60:04.1f}" for p, tt in cues))
print("gluoj:", " ".join(f"{p}@{int(tt // 60)}:{tt % 60:04.1f}" for p, tt in splices))
