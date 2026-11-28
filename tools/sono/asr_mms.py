"""Распознаёт каждый речевой блок (segs.json) моделью facebook/mms-1b-all (эсперанто, epo).
Память: <папка клипов>/../asr-kasxmemoro.json — блок с тем же звуком (sha1 отсчётов) не распознаётся заново,
поэтому после дописанного дубля распознаются только новые блоки."""
import hashlib, json, os, sys, time, wave
import numpy as np, torch
from transformers import AutoProcessor, Wav2Vec2ForCTC
kdir = sys.argv[1]
torch.set_num_threads(8)
t0 = time.time()
proc = model = None
def load_model():
    global proc, model
    proc = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="epo")
    model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="epo", ignore_mismatched_sizes=True, use_safetensors=True).eval()
    print(f"modelo ŝargita en {time.time() - t0:.0f} s", flush=True)
MP = os.path.join(os.path.dirname(os.path.abspath(kdir)), "asr-kasxmemoro.json")
mem = json.load(open(MP, encoding="utf-8")) if os.path.exists(MP) else {}
def key(path, de, gis):
    w = wave.open(path); sr = w.getframerate()
    a = max(0, int((de - 0.25) * sr)); w.setpos(min(a, w.getnframes()))
    return hashlib.sha1(b"mms-1b-all/epo" + w.readframes(max(0, int((gis + 0.25) * sr) - a))).hexdigest()
hits = 0
def load16(path):
    w = wave.open(path); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768
    n16 = int(round(len(x) * 16000 / sr))
    X = np.fft.rfft(x); Y = X[: n16 // 2 + 1]
    return (np.fft.irfft(Y, n16) * n16 / len(x)).astype(np.float32)
segs = [g for g in json.load(open(f"{kdir}/segs.json"))["segs"] if g["klipo"] >= (int(sys.argv[2]) if len(sys.argv) > 2 else 1)]
cache, out = {}, []
for i, s in enumerate(segs):
    k = s["klipo"]
    h = key(f"{kdir}/k{k:02d}.wav", s["de"], s["ĝis"])
    if h in mem:
        m = mem[h]; a0 = max(0.0, s["de"] - 0.25)
        out.append(dict(s, teksto=m["teksto"], fido=m["fido"], komenco_s=a0, signoj=[(c, round(a0 + t, 2)) for c, t in m["signoj"]]))
        hits += 1; continue
    if model is None: load_model()
    if k not in cache:
        cache = {k: load16(f"{kdir}/k{k:02d}.wav")}
    x = cache[k]
    a, b = max(0, int((s["de"] - 0.25) * 16000)), min(len(x), int((s["ĝis"] + 0.25) * 16000))
    inp = proc(x[a:b], sampling_rate=16000, return_tensors="pt")
    with torch.inference_mode():
        logits = model(**inp).logits[0]
    prob = logits.softmax(-1)
    ids = logits.argmax(-1)
    dec = proc.decode(ids, output_char_offsets=True)
    conf = float(prob.max(-1).values[ids != proc.tokenizer.pad_token_id].mean()) if (ids != proc.tokenizer.pad_token_id).any() else 0.0
    s2 = dict(s, teksto=dec.text, fido=round(conf, 3), komenco_s=a / 16000,
              signoj=[(c["char"], round(a / 16000 + c["start_offset"] * 0.02, 2)) for c in dec.char_offsets])
    out.append(s2)
    mem[h] = {"teksto": dec.text, "fido": round(conf, 3), "signoj": [(c, round(t - a / 16000, 2)) for c, t in s2["signoj"]]}
    json.dump(mem, open(MP, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{i + 1:2d}/{len(segs)} k{k:02d} {s['de']:5.1f}–{s['ĝis']:5.1f}  [{conf:.2f}] {dec.text}", flush=True)
json.dump(out, open(f"{kdir}/asr-{sys.argv[2] if len(sys.argv) > 2 else 1}.json", "w"), ensure_ascii=False)
print(f"preta en {time.time() - t0:.0f} s; el la memoro {hits}/{len(segs)} blokoj")
