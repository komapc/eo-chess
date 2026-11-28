"""Сопоставляет распознанные блоки с кусками pecoj.txt: какие куски прочитаны, сколько раз, насколько точно."""
import difflib, json, re, sys, unicodedata
asr = json.load(open(sys.argv[1])); pecoj_path = sys.argv[2]; out_path = sys.argv[3]
def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    s = re.sub(r"[^a-zĉĝĥĵŝŭ ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()
pieces, pid = {}, None
for l in open(pecoj_path, encoding="utf-8").read().splitlines():
    m = re.match(r"^\[(\d+\.\d+)\]", l)
    if m: pid = m.group(1); continue
    if pid and l.strip(): pieces[pid] = l.strip(); pid = None
order = list(pieces)
P = {k: norm(v) for k, v in pieces.items()}
def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
def locate(t, p):
    sm = difflib.SequenceMatcher(None, p, t, autojunk=False)
    bl = [m for m in sm.get_matching_blocks() if m.size >= 3]
    matched = sum(m.size for m in bl)
    if not bl: return 0.0, 0, 0
    return matched / max(1, len(t)), bl[0].a, bl[-1].a + bl[-1].size
res = []
for b in asr:
    t = norm(b["teksto"])
    best = max(((locate(t, P[k]), k) for k in order), key=lambda z: z[0][0]) if t else ((0, 0, 0), None)
    (score, s0, s1), k = best
    res.append(dict(b, norm=t, peco=k if score >= 0.45 else None, poentaro=round(score, 2), pos=(s0, s1)))
# дубли: подряд идущие блоки одного куска с растущей позицией = один дубль
takes = []
for r in res:
    if r["peco"] is None:
        continue
    cur = takes[-1] if takes else None
    if cur and cur["peco"] == r["peco"] and cur["klipo"] == r["klipo"] and r["pos"][0] >= cur["pos"][1] - 15:
        cur["blokoj"].append(r); cur["pos"] = (cur["pos"][0], max(cur["pos"][1], r["pos"][1]))
    else:
        takes.append({"peco": r["peco"], "klipo": r["klipo"], "blokoj": [r], "pos": r["pos"]})
for tk in takes:
    p = P[tk["peco"]]; t = " ".join(b["norm"] for b in tk["blokoj"])
    tk["de"], tk["ĝis"] = tk["blokoj"][0]["de"], tk["blokoj"][-1]["ĝis"]
    tk["kovro"] = round((tk["pos"][1] - tk["pos"][0]) / len(p), 2)
    tk["cer_tuta"] = round(lev(t, p) / len(p), 3)
    tk["cer_parto"] = round(lev(t, p[tk["pos"][0]:tk["pos"][1]]) / max(1, tk["pos"][1] - tk["pos"][0]), 3)
    tk["fido"] = round(sum(b["fido"] for b in tk["blokoj"]) / len(tk["blokoj"]), 3)
    tk["teksto"] = t
    del tk["blokoj"]
json.dump({"takes": takes, "unmatched": [dict(klipo=r["klipo"], de=r["de"], ĝis=r["ĝis"], teksto=r["teksto"], poentaro=r["poentaro"]) for r in res if r["peco"] is None], "pieces": pieces}, open(out_path, "w"), ensure_ascii=False, indent=1)
by = {}
for tk in takes: by.setdefault(tk["peco"], []).append(tk)
for k in order:
    tl = by.get(k, [])
    print(f"[{k}] {len(tl)} preno(j)" + ("  ← MANKAS" if not tl else ""))
    for tk in tl:
        print(f"     k{tk['klipo']:02d} {tk['de']:5.1f}–{tk['ĝis']:5.1f} s  kovro {tk['kovro']:.0%}  CER(tuta) {tk['cer_tuta']:.1%}  CER(parto) {tk['cer_parto']:.1%}  fido {tk['fido']:.2f}")
print("ne kongruis:", [(f"k{u['klipo']:02d} {u['de']}–{u['ĝis']}", u["teksto"][:40], u["poentaro"]) for u in json.load(open(out_path))["unmatched"]])
