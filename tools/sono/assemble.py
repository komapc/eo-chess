"""Склейка выбранных дублей + обработка: ФВЧ, шумоподавление, лёгкий срез верха, компрессор, −16 LUFS, лимитер."""
import json, sys, wave
import numpy as np
import subprocess
from pathlib import Path
import time as _time; _T0 = _time.time()
def tick(s): print(f"[{_time.time() - _T0:5.0f} s] {s}", file=sys.stderr, flush=True)
POS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPT = dict((a[2:].split("=", 1) + [""])[:2] for a in sys.argv[1:] if a.startswith("--"))
kdir, outdir = POS[0], POS[1]
FRAG_TOL = 1.5                                          # дБ: фрагмент тише/громче медианы больше чем на столько — выравниваем
TARGET = float(POS[2]) if len(POS) > 2 else -17.0      # LUFS
REL_MS = float(POS[3]) if len(POS) > 3 else 30.0       # спад лимитера
USE_DF = "df" in OPT                                   # --df[=предел дБ]: DeepFilterNet3 вместо спектрального вычитания
WARM = "varma" in OPT                                  # --varma: меньше верхов, чуть больше низкой середины
NAME = OPT.get("nomo") or "v0-provo"
PREFIX = NAME.split("-")[0]                            # «v1-provo» → v1-kruda.wav, v1-pecoj-tempoj.txt
DF_PY = Path(__file__).resolve().parents[2] / ".venv-df" / "bin" / "python"
SR = 44100
# EDL: кусок → список (клип, от, до). Отступы добавляются ниже.
# 23.11.2026: перезаписи k31–k36 (el Ĉinio, peona, du mil dudek kvin, renkontiĝis, Tio ja) из d1.aup3;
# k37 = «Sed poste ne ĉio iris glate» из d2.aup3 (клип 1, −1,7 дБ под уровень k21). Старый список — sono/arkivo-2026-11-22/.
EDL = [
 ("0.1", [(20, 1.2, 8.7)]), ("0.2", [(1, 8.4, 32.1)]), ("0.3", [(1, 34.1, 43.9)]),
 ("1.1", [(2, 3.2, 24.0)]), ("1.2", [(2, 25.6, 42.6)]), ("1.3", [(25, 0.9, 29.2)]),
 ("1.4", [(3, 0.4, 16.0)]), ("1.5", [(3, 17.6, 40.8)]),
 ("2.1", [(4, 0.6, 19.2)]), ("2.2", [(26, 1.4, 10.25), (32, 0.9, 9.0)]), ("2.3", [(20, 10.7, 31.2), (33, 0.6, 9.1), (20, 42.0, 54.5)]), ("2.4", [(37, 1.3, 4.6), (21, 6.16, 26.0)]),
 ("3.1", [(7, 0.2, 17.0)]), ("3.2", [(34, 0.6, 12.4)]), ("3.3", [(28, 1.4, 23.4)]), ("3.4", [(8, 40.4, 60.9)]),
 ("4.1", [(30, 0.2, 26.5)]), ("4.2", [(35, 3.6, 22.9)]), ("4.3", [(13, 0.2, 14.4)]),
 ("5.1", [(21, 43.6, 59.75), (36, 1.6, 14.3)]), ("5.2", [(15, 1.0, 10.8)]), ("5.3", [(16, 0.4, 9.7)]),
 ("6.1", [(23, 1.4, 11.6), (17, 14.8, 18.6), (23, 19.0, 21.8)]),
]
TONE = (16, 32.6, 34.4)                                # room tone ролика 0: клип 16, 32,6–34,4 с
if OPT.get("edl"):                                     # --edl=файл.json: список дублей другого ролика
    _e = json.loads(Path(OPT["edl"]).read_text(encoding="utf-8"))   # {"pecoj": [["0.1", [[клип, от, до], …]], …], "tono": [клип, от, до]}
    EDL = [(pid, [tuple(c) for c in cs]) for pid, cs in _e["pecoj"]]
    TONE = tuple(_e["tono"])
PAD_IN, PAD_OUT = 0.12, 0.22
GAP_SPLICE, GAP_PIECE, GAP_SECTION = 0.45, 0.75, 1.3
MAX_PAUSE, SET_PAUSE = 0.9, 0.7
clips = {}
def _raw(k):
    w = wave.open(f"{kdir}/k{k:02d}.wav")
    return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
def _speech_db(x):                                       # уровень речи дубля: медиана 50-мс кадров на 20 дБ выше фона
    F = int(0.05 * SR); m = len(x) // F
    db = 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
    sp = db[db > np.percentile(db, 10) + 20]
    return float(np.median(sp)) if len(sp) > 20 else None
# дубль, записанный заметно тише или громче остальных (другая чувствительность микрофона), выравниваем по медиане
# всех дублей ДО обработки: иначе порог шумового гейта (thr) режет его тихие слоги и громкость «плавает»
_LEV = {k: _speech_db(_raw(k)) for k in sorted({c[0] for _, cs in EDL for c in cs} | {TONE[0]})}
_REF = float(np.median([v for v in _LEV.values() if v is not None]))
GAIN_DB = {k: _REF - v for k, v in _LEV.items() if v is not None and abs(_REF - v) > 3}
for _k, _g in GAIN_DB.items():
    print(f"k{_k:02d}: nivelo {_LEV[_k]:.1f} dB, la aliaj {_REF:.1f} dB → {_g:+.1f} dB", file=sys.stderr)
def clip(k):
    if k not in clips:
        clips[k] = _raw(k) * 10 ** (GAIN_DB.get(k, 0.0) / 20)
    return clips[k]
# уровень каждого склеиваемого фрагмента (после поправки дубля): вставка из другого дубля бывает тише на 3–5 дБ,
# и на стыке громкость «скачет» (видео 6, кусок 5.7: k66 на 5 дБ тише соседей) — подтягиваем к медиане фрагментов
def _frag_db(x):
    F = int(0.05 * SR); m = len(x) // F
    if m < 6:
        return None
    db = 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
    sp = db[db > db.max() - 25]
    return float(np.median(sp)) if len(sp) > 5 else None
_FL = {(k, a, b): _frag_db(clip(k)[int(a * SR):int(b * SR)]) for _, cs in EDL for k, a, b in cs}
_FREF = float(np.median([v for v in _FL.values() if v is not None]))
def frag_gain(pid, k, a, b):
    v = _FL[(k, a, b)]
    if v is None or abs(_FREF - v) < FRAG_TOL:
        return 1.0
    g = max(-6.0, min(6.0, _FREF - v))
    print(f"{pid} k{k:02d} {a:.1f}–{b:.1f}: {v:.1f} dB, mediano {_FREF:.1f} → {g:+.1f} dB", file=sys.stderr)
    return 10 ** (g / 20)
def fade(x, ms=12):
    n = min(len(x) // 2, int(ms / 1000 * SR)); r = np.linspace(0, 1, n)
    x = x.copy(); x[:n] *= r; x[-n:] *= r[::-1]; return x
# room tone: самые ровные 2 с во всей записи (клип 16, после конца речи); у начала клипа 1 есть вдох
tone = clip(TONE[0])[int(TONE[1] * SR):int(TONE[2] * SR)]
def _quietest(x, sec=0.8):                               # фон — самые тихие 0,8 с (без хвостов вдоха и слов)
    F = int(0.02 * SR); m = len(x) // F; w = int(sec / 0.02)
    if m <= w: return x
    db = 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
    i = min(range(m - w), key=lambda i: db[i:i + w].max())
    return x[i * F:(i + w) * F]
tone = _quietest(tone)
def room(sec):
    n = int(sec * SR); reps = int(np.ceil(n / len(tone))) + 1
    return fade(np.tile(tone, reps)[:n], 30) if n > 0 else np.zeros(0)
def frames_db(x, F=int(0.02 * SR)):
    m = len(x) // F
    return 10 * np.log10(np.mean(x[:m * F].reshape(m, F) ** 2, axis=1) + 1e-12)
thr = -47.8
GATE = 0.15                                              # тихие паузы внутри фраз (вдох, щелчок) −16 дБ: иначе усиление их поднимает
PRE, POST = 0.3, 0.3                                     # «речь» = от 0,3 с до первой буквы распознавания до 0,3 с после последней
CHARS = {}
if Path(f"{kdir}/asr-1.json").exists():
    for _b in json.load(open(f"{kdir}/asr-1.json", encoding="utf-8")):
        CHARS.setdefault(_b["klipo"], []).extend(t for c, t in _b["signoj"] if c.strip())
CHARS = {k: np.array(sorted(v)) for k, v in CHARS.items()}
def speech_mask(k, t0, n):                               # кадры по 20 мс, где рядом есть распознанные буквы
    ct = CHARS.get(k)
    if ct is None or not len(ct): return np.ones(n, bool)
    ft = t0 + np.arange(n) * 0.02 + 0.01
    idx = np.searchsorted(ct, ft - POST)
    return (idx < len(ct)) & (ct[np.minimum(idx, len(ct) - 1)] <= ft + PRE)
def gate_gaps(x, act, F, sp=None):
    g = np.ones(len(act)); i = 0
    if sp is not None: g[~sp] = GATE                     # вдох перед фразой, шум после неё — вне слов
    while i < len(act):
        if act[i]: i += 1; continue
        j = i
        while j < len(act) and not act[j]: j += 1
        if j - i >= 10: g[i + 2:j - 2] = GATE           # пауза ≥ 0,2 с; по 40 мс у краёв слов не трогаем
        i = j
    gs = np.repeat(g, F)[:len(x)]
    gs = np.concatenate([gs, np.ones(len(x) - len(gs))])
    k = int(0.015 * SR); c = np.concatenate([[0.0], np.cumsum(gs)])         # скользящее среднее за O(n)
    lo = np.clip(np.arange(len(gs)) - k // 2, 0, len(gs)); hi = np.clip(lo + k, 0, len(gs))
    return x * (c[hi] - c[lo]) / np.maximum(hi - lo, 1)
CUTS, TMAP = [], []                                     # карта времени: исходник клипа → готовая дорожка (для видео)
def shorten_pauses(x, k=None, t0=0.0):
    db = frames_db(x); F = int(0.02 * SR)
    sp = speech_mask(k, t0, len(db)) if k is not None else np.ones(len(db), bool)
    sp |= db > -30                                       # громко — точно речь
    i = 0
    while i < len(sp):                                   # распознавание пропустило слова: громкий «пробел» ≥ 0,3 с — речь
        if sp[i]: i += 1; continue
        j = i
        while j < len(sp) and not sp[j]: j += 1
        if j - i >= 15 and 10 * np.log10(np.mean(10 ** (db[i:j] / 10))) > -40: sp[i:j] = True
        i = j
    act = (db > thr) & sp
    out, i, last = [], 0, 0; CUTS.clear()
    x = gate_gaps(x, act, F, sp)
    while i < len(act):
        if not act[i]:
            j = i
            while j < len(act) and not act[j]: j += 1
            if i > 0 and j < len(act) and (j - i) * 0.02 > MAX_PAUSE:
                keep = int(SET_PAUSE / 0.02); a = i + keep // 2; b = j - keep // 2
                out.append(fade(x[last:a * F], 8) if last else x[last:a * F]); last = b * F; CUTS.append((a * F / SR, b * F / SR))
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
        seg = shorten_pauses(fade(x[s0:s1] * frag_gain(pid, k, a, b)), k, s0 / SR)
        TMAP.append({"k": k, "src0": s0 / SR, "src1": s1 / SR, "out0": t, "cuts": list(CUTS)})
        pieces.append(seg); t += len(seg) / SR
add_room(1.5)
raw = np.concatenate(pieces)
def fast_len(n):                                         # ближайшая длина 2^a·3^b·5^c ≥ n: с большими простыми множителями БПФ идёт минутами
    best = 1 << (n - 1).bit_length(); p5 = 1
    while p5 < best:
        p35 = p5
        while p35 < best:
            q = p35
            while q < n: q *= 2
            best = min(best, q); p35 *= 3
        p5 *= 5
    return best
def notch_tones(y):                                      # постоянный писк (наводка, ~2,9 кГц): найти в тихих местах и вырезать узко
    F = 8192; m = len(y) // F
    X = y[:m * F].reshape(m, F); db = 10 * np.log10((X ** 2).mean(1) + 1e-12)
    sp = (np.abs(np.fft.rfft(X[db < np.percentile(db, 25)] * np.hanning(F), axis=1)) ** 2).mean(0)
    fr = np.fft.rfftfreq(F, 1 / SR)
    med = np.array([np.median(sp[max(0, i - 40):i + 40]) for i in range(len(sp))])
    r = 10 * np.log10(sp / med)
    tones = [fr[i] for i in range(1, len(sp) - 1) if 1000 < fr[i] < 12000 and r[i] > 5 and r[i] >= r[i - 1] and r[i] >= r[i + 1]]
    if not tones: return y
    L = fast_len(len(y)); Y = np.fft.rfft(y, L); f = np.fft.rfftfreq(L, 1 / SR); g = np.ones(len(f))
    for f0 in tones:
        d = np.abs(f - f0); g = np.minimum(g, np.where(d < 25, 0.1, np.where(d < 60, 0.1 + 0.9 * (d - 25) / 35, 1.0)))
    print("pepoj forigitaj:", ", ".join(f"{t:.0f} Hz" for t in tones))
    return np.fft.irfft(Y * g, L)[:len(y)]
raw = notch_tones(raw)
tick("kunmetado de pecoj")
def save(path, y):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
save(f"{outdir}/{PREFIX}-kruda.wav", raw)
tick("kunmetado + pepoj")
if USE_DF:
    tmp_in, tmp_out = f"{outdir}/.df-en.wav", f"{outdir}/.df-el.wav"
    save(tmp_in, raw)
    cmd = [str(DF_PY), "-I", str(Path(__file__).with_name("df_enh.py")), tmp_in, tmp_out] + ([OPT["df"]] if OPT["df"] else [])
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(tmp_out); raw_df = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    Path(tmp_in).unlink(); Path(tmp_out).unlink()
# --- обработка ---
def fft_filter(x, mag):
    L = fast_len(len(x)); X = np.fft.rfft(x, L); f = np.fft.rfftfreq(L, 1 / SR); return np.fft.irfft(X * mag(f), L)[:len(x)]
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
        m = X.shape[0]; R = N // H; fr = (np.fft.irfft(X, N, axis=1) * win).reshape(m, R, H)
        out = np.zeros((m + R - 1, H)); wsum = np.zeros_like(out); w2 = (win ** 2).reshape(R, H)
        for k in range(R - 1, -1, -1):         # сложение с перекрытием блоками по H (порядок сложения как у кадров по очереди)
            out[k:k + m] += fr[:, k]; wsum[k:k + m] += w2[k]
        out = out.ravel(); wsum = wsum.ravel()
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
    tick("brua filtrilo")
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
cur = float(target[0]); _ge = []
for t in target.tolist():                                                # списки, а не numpy-скаляры: в разы быстрее
    if t > cur: cur = t; since = 0                                       # открыться сразу
    else:
        since += 1
        if since > hold: cur = max(t, cur - 14 * 0.005 / 0.1)            # −14 дБ за 100 мс
    _ge.append(cur)
ge = np.array(_ge)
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
relh = float(np.exp(-1 / 20)); prev = 0.0; _s = []
for g_ in grh.tolist():
    prev = g_ if g_ > prev else prev * relh; _s.append(prev)
smh = np.array(_s)
gh = 10 ** (-np.interp(np.arange(len(hi)), np.arange(mh) * Bh + Bh / 2, smh) / 20)
y = lo + hi * gh
HF_TIME = np.mean(smh > 1)
# компрессор по 10-мс блокам: порог = медианный уровень речи, 3:1
B = int(0.01 * SR); m = len(y) // B
lev = 10 * np.log10(np.mean(y[:m * B].reshape(m, B) ** 2, axis=1) + 1e-12)
CTHR = float(np.median(lev[lev > np.percentile(lev, 10) + 15]))
gr = np.where(lev > CTHR, (lev - CTHR) * (1 - 1 / 3), 0.0)
prev = 0.0; _s = []
for g_ in gr.tolist():
    prev = prev + (g_ - prev) * (0.6 if g_ > prev else 0.08); _s.append(prev)
sm = np.array(_s)
gain = 10 ** (-np.interp(np.arange(len(y)), np.arange(m) * B + B / 2, sm) / 20)
y = y * gain
tick("kompresoro")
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
    cur = 1.0; rel = float(np.exp(-B / (rel_ms / 1000 * SR))); _e = []
    for v in look.tolist():
        cur = v if v < cur else min(1.0, v, 1 - (1 - cur) * rel); _e.append(cur)
    env = np.array(_e)
    out = zp * np.interp(np.arange(len(zp)), np.arange(m) * B + B / 2, env)
    return np.clip(out[:len(z)], -ceil, ceil), env
L0 = lufs(y); gdb = TARGET - L0
for _ in range(4):                       # подбираем усиление так, чтобы ПОСЛЕ лимитера было −16 LUFS
    out, env = limit(y * 10 ** (gdb / 20), rel_ms=REL_MS)
    d_ = TARGET - lufs(out); gdb += d_
    if abs(d_) < 0.005: break            # уже точно: лишние проходы — по 8 с
y = out
tick("limigilo")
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
tick("konservado")
Path(f"{outdir}/{PREFIX}-tempmapo.json").write_text(json.dumps(TMAP), encoding="utf-8")
with open(f"{outdir}/{PREFIX}-pecoj-tempoj.txt", "w") as f:
    for pid, tt in cues: f.write(f"{int(tt // 60)}:{tt % 60:05.2f}\t{pid}\n")
    for pid, tt in splices: f.write(f"{int(tt // 60)}:{tt % 60:05.2f}\t{pid} (gluo inter du prenoj)\n")
print(f"altoj: sojlo {HTHR:.1f} dBFS, laboras dum {HF_TIME:.1%} | kompresoro sojlo {CTHR:.1f} dBFS | limigilo > 1 dB dum {lim_time:.1%}, > 3 dB dum {lim3:.1%}, ĉe la plafono {clipped} specimenoj")
print(f"daŭro {len(y) / SR // 60:.0f}:{len(y) / SR % 60:04.1f} | laŭteco antaŭ {L0:.1f} → post {L1:.1f} LUFS | pinto {20 * np.log10(np.max(np.abs(y))):.1f} dBFS | limigilo maks. {20 * np.log10(env.min()):.1f} dB | gajno {gdb:+.1f} dB")
print("komencoj:", " ".join(f"{p}@{int(tt // 60)}:{tt % 60:04.1f}" for p, tt in cues))
print("gluoj:", " ".join(f"{p}@{int(tt // 60)}:{tt % 60:04.1f}" for p, tt in splices))
