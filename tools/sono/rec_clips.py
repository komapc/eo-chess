"""Вытаскивает клипы из .aup3 в отдельные WAV и делит их на фразы по паузам."""
import json, sqlite3, sys, wave
import numpy as np
db, st, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
tracks = json.load(open(st)); con = sqlite3.connect(db); rate = 44100
import os; os.makedirs(outdir, exist_ok=True)
F = int(0.02 * rate)
allfr, clips = [], []
for ci, c in enumerate([c for t in tracks for c in t["clips"]], 1):   # все дорожки: дубли бывают на Audio 2
    blobs = [con.execute("select samples from sampleblocks where blockid=?", (bid,)).fetchone()[0] for _, bid in c["blocks"]]
    x = np.frombuffer(b"".join(blobs), dtype="<f4").astype(np.float64)
    assert len(x) == c["n"], (ci, len(x), c["n"])
    with wave.open(f"{outdir}/k{ci:02d}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(np.clip(np.trunc(x * 32767), -32768, 32767).astype("<i2").tobytes())
    m = len(range(0, len(x) - F, F))                                   # целые кадры по 20 мс, как раньше
    s = (x[:m * F].reshape(m, F) ** 2).sum(axis=1)
    fr = np.where(s > 0, 10 * np.log10(np.maximum(s, 1e-300) / F), -120.0).tolist()
    clips.append((ci, c["offset"], fr)); allfr += fr
srt = sorted(allfr); noise = srt[int(0.1 * len(srt))]; thr = noise + 12
print(f"bruo {noise:.1f} dBFS, sojlo {thr:.1f}")
segs = []
for ci, off, fr in clips:
    act = [v > thr for v in fr]
    # фразы: активные участки, слитые через паузы < 0.35 с; затем «блоки» через паузы < 1.2 с
    i, runs = 0, []
    while i < len(act):
        if act[i]:
            j = i
            while j < len(act) and act[j]: j += 1
            runs.append([i, j]); i = j
        else: i += 1
    runs = [r for r in runs if r[1] - r[0] >= 3]
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 60:   # пауза < 1.2 с — тот же блок
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    for a, b in merged:
        segs.append({"klipo": ci, "de": round(a * 0.02, 2), "ĝis": round(b * 0.02, 2), "daŭro": round((b - a) * 0.02, 1), "projekte": round(off + a * 0.02, 1)})
    print(f"k{ci:02d} ({len(fr) * 0.02:5.1f} s): " + " | ".join(f"{a * 0.02:.1f}–{b * 0.02:.1f}" for a, b in merged))
json.dump({"segs": segs, "noise": noise}, open(f"{outdir}/segs.json", "w"), ensure_ascii=False)
print(len(segs), "blokoj")
