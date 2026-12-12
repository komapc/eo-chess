# Запуск: .venv/bin/python -I tools/sono/ripetoj.py videos/NN-partio-N vNN <лог v_build.sh> — после сборки звука, ДО прослушивания (12.12).
# Повторы в готовой дорожке: каждый кусок provo распознаётся заново, ищем лишние слова и повторённые пары слов.
import sys, re, json, wave, difflib, numpy as np, torch
from transformers import AutoProcessor, Wav2Vec2ForCTC
D, N, LOG = sys.argv[1:4]
log = open(LOG, encoding='utf-8').read()
kom = [(p, float(m)*60+float(s)) for p, m, s in re.findall(r'(\d+\.\d+)@(\d+):([\d.]+)', log.split('komencoj:')[1].split('\n')[0])]
txt = open(f'{D}/pecoj.txt', encoding='utf-8').read()
script = {m.group(1): m.group(2) for m in re.finditer(r'^\[(\d+\.\d+)\][^\n]*\n(.*?)(?=^\[|\Z)', txt, re.M | re.S)}
w = wave.open(f'{D}/sono/{N}-provo.wav'); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if ch > 1: x = x.reshape(-1, ch).mean(1)
if sr != 16000: x = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
p = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="epo")
m = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="epo", ignore_mismatched_sizes=True, use_safetensors=True).eval()
norm = lambda s: re.findall(r'[a-zĉĝĥĵŝŭ]+', s.lower())
rap = lambda t: t / 1.4 if t < 25.1 else 17.93 + (t - 25.1) / 1.3
fmt = lambda t: f"{int(t//60)}:{t%60:04.1f}"
ends = [t for _, t in kom[1:]] + [len(x) / 16000]
for (pid, a), b in zip(kom, ends):
    seg = x[int(a * 16000):int(b * 16000)]
    with torch.no_grad():
        ids = m(**p(seg, sampling_rate=16000, return_tensors="pt")).logits.argmax(-1)[0]
    out = p.decode(ids, output_word_offsets=True)
    heard = [(d['word'], a + d['start_offset'] * 0.02) for d in out.word_offsets]
    hw = [h for h, _ in heard]; sw = norm(script.get(pid, ''))
    probs = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, hw, autojunk=False).get_opcodes():
        if op in ('insert', 'replace') and (i2 - i1) + 1 < (j2 - j1) and j2 - j1 >= 2:
            probs.append(f"kromaj: «{' '.join(hw[j1:j2])}» @{fmt(heard[j1][1])} (rapida {fmt(rap(heard[j1][1]))})")
    bg = lambda ws: [' '.join(ws[i:i+2]) for i in range(len(ws) - 1)]
    for g in set(bg(hw)):
        if bg(hw).count(g) > max(1, bg(sw).count(g)):
            probs.append(f"ripeto: «{g}»")
    print(f"{pid} {fmt(a)} (rapida {fmt(rap(a))}): " + ("; ".join(probs) if probs else "ok"), flush=True)
