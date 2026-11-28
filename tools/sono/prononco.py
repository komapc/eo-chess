"""Pronunciation references with OmniVoice (k2-fsa, Apache-2.0), next to your own take.

Run with the separate env (.venv-tts: torch CPU + omnivoice):
  ../../.venv-tts/bin/python -I prononco.py frazoj.json via.wav out_dir --ref="serĉo" "fokuso|serĉo" ...
  --ref    — substring of a clean sentence of yours in frazoj.json: the clone reference
  serĉo    — substring that picks the target sentence in frazoj.json (output of frazoj.py)
  fokuso   — short phrase also synthesized on its own, slower (defaults to serĉo)
Writes per item: NN-via.wav (your take, cut from via.wav), NN-klono.wav (sentence, cloned voice),
NN-fokuso.wav (phrase, cloned voice, slower), NN-alia.wav (sentence, neutral designed voice),
plus index.html. The model (~3.3 GB) is fetched into the HF cache on first run.
"""
import html, json, sys, time, wave
from pathlib import Path

import numpy as np
import torch
from omnivoice import OmniVoice

MODEL = "k2-fsa/OmniVoice"
LANG = "eo"
ALIA = "male, middle-aged, moderate pitch"


def write_wav(path, x, sr):
    x = np.asarray(x, dtype=np.float32).reshape(-1)
    x = 0.89 * x / (np.abs(x).max() + 1e-9)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def read_wav(path):
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    return x, sr


def cut(F, idx, x, sr):
    t0 = max(0.0, F[idx]["t"] - 0.3)
    t1 = F[idx + 1]["t"] - 0.2 if idx + 1 < len(F) else t0 + 12
    seg = x[int(t0 * sr):int(t1 * sr)].copy()
    r = int(0.03 * sr); seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
    return seg, t0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
    frazoj_p, via_p, out = Path(args[0]), Path(args[1]), Path(args[2])
    items = [a.split("|", 1) if "|" in a else [a, a] for a in args[3:]]
    out.mkdir(parents=True, exist_ok=True)
    F = json.loads(frazoj_p.read_text(encoding="utf-8"))
    via, vsr = read_wav(via_p)
    find = lambda s: next(i for i, f in enumerate(F) if s in f["teksto"])

    t = time.time()
    model = OmniVoice.from_pretrained(MODEL, device_map="cpu", dtype=torch.float32)
    sr = model.sampling_rate
    print(f"modelo ŝargita en {time.time() - t:.0f} s, sr {sr}", flush=True)

    ri = find(opts["ref"])
    ref, _ = cut(F, ri, via, vsr)
    write_wav(out / "referenco.wav", ref, vsr)
    prompt = model.create_voice_clone_prompt(ref_audio=(torch.from_numpy(ref), vsr), ref_text=F[ri]["teksto"])

    def gen(text, **kw):
        torch.manual_seed(7)
        t = time.time()
        y = model.generate(text=text, language=LANG, **kw)[0]
        print(f"   {time.time() - t:5.1f} s  {text[:50]}", flush=True)
        return y

    rows = []
    for n, (fokuso, serco) in enumerate(items, 1):
        idx = find(serco); f = F[idx]; stem = f"{n:02d}"
        seg, t0 = cut(F, idx, via, vsr)
        write_wav(out / f"{stem}-via.wav", seg, vsr)
        write_wav(out / f"{stem}-klono.wav", gen(f["teksto"], voice_clone_prompt=prompt), sr)
        write_wav(out / f"{stem}-fokuso.wav", gen(fokuso, voice_clone_prompt=prompt, speed=0.8), sr)
        write_wav(out / f"{stem}-alia.wav", gen(f["teksto"], instruct=ALIA), sr)
        rows.append((stem, f, fokuso, t0))

    mmss = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
    body = ""
    for stem, f, fokuso, t0 in rows:
        txt = html.escape(f["teksto"]).replace(html.escape(fokuso), f"<mark>{html.escape(fokuso)}</mark>", 1)
        body += f'''<section><h2>{f["peco"]} · {mmss(t0)}</h2><p class="t">{txt}</p>
<div class="v"><span>Ты (B2)</span><audio controls preload="auto" src="{stem}-via.wav"></audio></div>
<div class="v"><span>Модель твоим голосом</span><audio controls preload="auto" src="{stem}-klono.wav"></audio></div>
<div class="v"><span>Модель твоим голосом — «{html.escape(fokuso)}», медленно</span><audio controls preload="auto" src="{stem}-fokuso.wav"></audio></div>
<div class="v"><span>Модель, другой голос</span><audio controls preload="auto" src="{stem}-alia.wav"></audio></div></section>'''
    page = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Произношение — образцы</title>
<style>body{{background:#101613;color:#eef2ef;font:17px/1.5 "Noto Sans",sans-serif;margin:0}}main{{max-width:900px;margin:0 auto;padding:24px}}
h2{{color:#23a55a;font-size:18px;margin:0 0 4px}}section{{margin:26px 0}}.t{{font-size:20px;margin:4px 0 10px}}
mark{{background:#e8a33a;color:#101613;padding:0 3px;border-radius:3px}}.v{{background:#1b241f;border-radius:10px;padding:8px 14px;margin:6px 0}}
.v span{{display:block;color:#8fa397;font-size:15px}}audio{{width:100%}}p.n{{color:#8fa397}}</style></head><body><main>
<h1>Образцы произношения</h1>
<p class="n">Синтез OmniVoice (k2-fsa). «Твоим голосом» — клон по фразе <i>{html.escape(F[ri]["teksto"][:60])}…</i> (<a href="referenco.wav" style="color:#8fa397">образец</a>). Это ориентир для перезаписи; модель тоже может ошибаться — сверяйся с текстом.</p>
{body}</main></body></html>'''
    (out / "index.html").write_text(page, encoding="utf-8")
    print("preta")


if __name__ == "__main__":
    main()
