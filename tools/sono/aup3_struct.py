import json, sqlite3, sys
sys.path.insert(0, sys.argv[3])
from aup3_doc import parse
con = sqlite3.connect(sys.argv[1])
d, doc = (con.execute("select dict, doc from autosave where id=1").fetchone()  # несохранённое состояние новее
          or con.execute("select dict, doc from project where id=1").fetchone())
tracks, cur_t, cur_c, stack = [], None, None, []
for ev in parse(d, doc):
    if ev[0] == "start":
        stack.append(ev[1])
        if ev[1] in ("wavetrack", "labeltrack"):
            cur_t = {"kind": ev[1], "clips": [], "labels": []}; tracks.append(cur_t)
        elif ev[1] == "waveclip":
            cur_c = {"blocks": []}; cur_t["clips"].append(cur_c)
        elif ev[1] == "label":
            cur_t["labels"].append({})
    elif ev[0] == "end":
        stack.pop()
    else:
        tag = stack[-1] if stack else None
        if tag == "wavetrack" and ev[1] in ("name", "mute", "gain"): cur_t[ev[1]] = ev[2]
        elif tag == "waveclip" and ev[1] in ("offset", "trimLeft", "trimRight", "name"): cur_c[ev[1]] = ev[2]
        elif tag == "sequence" and ev[1] == "numsamples": cur_c["n"] = ev[2]
        elif tag == "waveblock" and ev[1] == "start": cur_c["blocks"].append([ev[2], None])
        elif tag == "waveblock" and ev[1] == "blockid": cur_c["blocks"][-1][1] = ev[2]
        elif tag == "label": cur_t["labels"][-1][ev[1]] = ev[2]
json.dump(tracks, open(sys.argv[2], "w"))
for t in tracks:
    print(t["kind"], t.get("name"), len(t["clips"]), "klipoj")
    for i, c in enumerate(t["clips"], 1):
        print(f"   k{i:02d} {c.get('name', ''):12} de {c['offset'] + c['trimLeft']:7.1f} s  daŭro {c['n'] / 44100 - c['trimLeft'] - c['trimRight']:6.1f} s  trim {c['trimLeft']:.1f}/{c['trimRight']:.1f}  blokoj {[b for _, b in c['blocks']][:1]}…")
