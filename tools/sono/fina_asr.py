"""Распознавание готовой дорожки (для времени каждого слова в видео): <ролик>/sono/analizo/{k01.wav, segs.json, asr-1.json}.

Запуск из корня проекта:  python3 -I tools/sono/fina_asr.py videos/01-partio-1 sono/v1-provo.wav
Делит дорожку на речевые блоки по паузам ≥ 0,3 с (не длиннее ~25 с) и запускает asr_mms.py (нужен .venv с torch).
"""
import json
import math
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def main(video_dir, wav_rel):
    d = R / video_dir
    out = d / "sono" / "analizo"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(d / wav_rel, out / "k01.wav")
    w = wave.open(str(out / "k01.wav"))
    sr, n = w.getframerate(), w.getnframes()
    x = array("h", w.readframes(n))
    F = int(0.02 * sr)
    db = []
    for i in range(0, n - F, F):
        s = sum(v * v for v in x[i:i + F]) / F
        db.append(10 * math.log10(s / 32768 ** 2 + 1e-12))
    floor = sorted(db)[len(db) // 10]
    sp = [v > floor + 12 for v in db]
    segs, i = [], 0
    while i < len(sp):
        if not sp[i]:
            i += 1
            continue
        j = i
        while j < len(sp) and (sp[j] or any(sp[j:j + 15])):        # склеить паузы < 0,3 с
            j += 1
        if j - i >= 15:
            segs.append([i * 0.02, j * 0.02])
        i = j
    res = []
    for a, b in segs:                                                 # длинные блоки — пополам по самой тихой точке
        stack = [(a, b)]
        while stack:
            a, b = stack.pop(0)
            if b - a <= 25:
                res.append((a, b))
                continue
            k0, k1 = int((a + 5) / 0.02), int((b - 5) / 0.02)
            m = min(range(k0, k1), key=lambda k: db[k]) * 0.02
            stack[:0] = [(a, m), (m, b)]
    js = {"segs": [{"klipo": 1, "de": round(a, 2), "ĝis": round(b, 2), "daŭro": round(b - a, 2), "projekte": round(a, 2)}
                   for a, b in res]}
    (out / "segs.json").write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
    print(f"{len(res)} blokoj; rekonado…", flush=True)
    subprocess.run([str(R / ".venv/bin/python"), "-I", str(R / "tools/sono/asr_mms.py"), str(out)], check=True,
                   env={"HF_HUB_OFFLINE": "1", "PATH": "/usr/bin:/bin", "HOME": str(Path.home())},
                   stdout=open(out / "asr.log", "w"), stderr=subprocess.STDOUT)
    print(f"preta: {out / 'asr-1.json'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
