"""Время начала каждой фразы сценария в готовой дорожке: выравнивание букв pecoj.txt с буквами распознавания.
Запуск: python -I frazoj.py pecoj.txt asr.json v0-pecoj-tempoj.txt выход.json [после_t:сдвиг]"""
import difflib, json, re, sys, unicodedata
pecoj_path, asr_path, cues_path, out = sys.argv[1:5]
SHIFT = sys.argv[5] if len(sys.argv) > 5 else ""
pieces, pid = {}, None
for l in open(pecoj_path, encoding="utf-8").read().splitlines():
    m = re.match(r"^\[(\d+\.\d+)\]", l)
    if m: pid = m.group(1); continue
    if pid and l.strip(): pieces[pid] = l.strip(); pid = None
cues = []
for l in open(cues_path):
    a, b = l.rstrip("\n").split("\t")
    if "gluo" in b: continue
    mm, ss = a.split(":"); cues.append((b, int(mm) * 60 + float(ss)))
chars = sorted((tm, c) for blk in json.load(open(asr_path)) for c, tm in blk["signoj"])
if SHIFT:
    after, d = map(float, SHIFT.split(":")); chars = [(t + d if t > after else t, c) for t, c in chars]
def norm_char(c):
    c = unicodedata.normalize("NFC", c.lower())
    return c if re.match(r"[a-zĉĝĥĵŝŭ]", c) else ""
res = []
for i, (pid, t0) in enumerate(cues):
    t1 = cues[i + 1][1] if i + 1 < len(cues) else 1e9
    hc = [(t, c) for t, c in chars if t0 - 0.3 <= t < t1 - 0.2 and norm_char(c)]
    htxt = "".join(c for _, c in hc)
    text = pieces[pid]
    # фразы: режем после . ! ? (и оставляем знак)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    stxt, owner = "", []
    for k, s in enumerate(sents):
        for c in s:
            n = norm_char(c)
            if n: stxt += n; owner.append(k)
    sm = difflib.SequenceMatcher(None, stxt, htxt, autojunk=False)
    smap = {}
    for a, b, size in sm.get_matching_blocks():
        for j in range(size): smap[a + j] = hc[b + j][0]
    first = {}
    for idx, k in enumerate(owner):
        if k not in first and idx in smap: first[k] = smap[idx]
        if k not in first: continue
    for k, s in enumerate(sents):
        # первая сопоставленная буква фразы; если нет — ближайшая следующая
        idxs = [j for j, o in enumerate(owner) if o == k]
        t = next((smap[j] for j in idxs if j in smap), None)
        res.append({"peco": pid, "n": k + 1, "t": round(t, 2) if t is not None else None, "teksto": s})
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
for r in res:
    t = r["t"]; ts = f"{int(t // 60)}:{t % 60:04.1f}" if t is not None else "  ?  "
    print(f"{ts}  [{r['peco']}] {r['teksto'][:90]}")
