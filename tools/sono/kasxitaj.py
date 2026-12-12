# Запуск (из папки ролика): ../../.venv/bin/python -I ../../tools/sono/kasxitaj.py <лог v_build.sh> — речь внутри выбранных кусков, которую ASR не распознал (фальстарты); чинить через sono/fiksoj.json (12.12).
# Речь без распознанных букв внутри выбранных кусков (фальстарты, которые ASR пропустил)
import json, re, wave, numpy as np, sys
e = json.load(open('sono/edl.json'))['pecoj']
asr = json.load(open('sono/klipoj/asr-1.json'))
log = open(sys.argv[1], encoding='utf-8').read()
kom = {p: float(m)*60+float(s) for p, m, s in re.findall(r'(\d+\.\d+)@(\d+):([\d.]+)', log.split('komencoj:')[1].split('\n')[0])}
chars = {}
for b in asr:
    for c, t in b['signoj']:
        if c != ' ': chars.setdefault(b['klipo'], []).append(t)
W = {}
def env(k):
    if k not in W:
        w = wave.open(f'sono/klipoj/k{k:02d}.wav'); sr = w.getframerate(); ch = w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
        if ch > 1: x = x.reshape(-1, ch).mean(1)
        fr = int(0.1 * sr); n = len(x) // fr
        W[k] = 20 * np.log10(np.sqrt((x[:n*fr].reshape(n, fr) ** 2).mean(1)) + 1)
    return W[k]
def rap(t): return t / 1.4 if t < 25.1 else 17.93 + (t - 25.1) / 1.3
fmt = lambda t: f"{int(t//60)}:{t%60:04.1f}"
for pid, segs in e:
    off = 0
    for k, a, b in segs:
        ct = np.array(sorted(t for t in chars.get(k, []) if a - 0.3 <= t <= b + 0.3))
        en = env(k); run = []
        for i in range(int(a*10), int(b*10)):
            t = i / 10
            loud = en[i] >= 50 if i < len(en) else False
            far = len(ct) == 0 or np.min(np.abs(ct - t)) > 0.45
            if loud and far: run.append(t)
            else:
                if len(run) >= 5:
                    pt = kom[pid] + off + (run[0] - a)
                    print(f"{pid}: k{k:02d} {run[0]:.1f}–{run[-1]+0.1:.1f} ({len(run)/10:.1f} s) | provo {fmt(pt)} | rapida {fmt(rap(pt))}")
                run = []
        off += b - a + 0.34
