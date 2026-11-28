"""Страница прослушивания: для каждого куска — дубли (отдельные WAV), что услышала модель, расхождения с текстом."""
import difflib, html, json, re, sys, unicodedata, wave
kdir, pecoj_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
import os; os.makedirs(out, exist_ok=True)
asr = json.load(open(f"{kdir}/asr.json"))
pieces, pid = {}, None
for l in open(pecoj_path, encoding="utf-8").read().splitlines():
    m = re.match(r"^\[(\d+\.\d+)\]", l)
    if m: pid = m.group(1); continue
    if pid and l.strip(): pieces[pid] = l.strip(); pid = None
# дубли размечены вручную по распознанному тексту: (клип, от, до); * = рекомендуемый
T = {
 "0.1": [(1, 1.8, 6.7, ""), (20, 1.2, 8.7, "*")], "0.2": [(1, 8.4, 32.1, "*")],
 "0.3": [(1, 34.1, 43.5, "*"), (24, 1.1, 10.3, "")],
 "1.1": [(2, 3.2, 24.0, "*")], "1.2": [(2, 25.6, 42.6, "*")], "1.3": [(2, 44.8, 72.9, ""), (25, 0.9, 29.2, "*")],
 "1.4": [(3, 0.4, 16.0, "*")], "1.5": [(3, 17.6, 40.8, "*")],
 "2.1": [(4, 0.6, 19.2, "*")], "2.2": [(4, 21.3, 41.6, ""), (6, 0.9, 19.9, ""), (26, 1.4, 22.7, "*"), (27, 1.6, 15.5, "")],
 "2.3": [(6, 21.7, 63.9, ""), (20, 10.7, 54.5, "*")], "2.4": [(6, 65.7, 90.8, ""), (21, 1.3, 26.0, "*")],
 "3.1": [(7, 0.2, 17.0, "*")], "3.2": [(7, 18.6, 33.1, ""), (8, 1.3, 14.3, ""), (21, 28.4, 41.8, "*")],
 "3.3": [(8, 16.5, 37.8, ""), (28, 1.4, 23.4, "*")], "3.4": [(8, 40.4, 60.9, "*")],
 "4.1": [(9, 0.4, 26.1, ""), (10, 0.4, 28.5, ""), (30, 0.2, 26.5, "*"), (28, 25.4, 38.1, ""), (29, 1.8, 29.1, "")],
 "4.2": [(10, 30.5, 43.1, ""), (11, 1.3, 22.3, "*"), (30, 28.4, 32.9, "")],
 "4.3": [(11, 23.9, 29.1, ""), (12, 1.1, 7.0, ""), (13, 0.2, 14.4, "*")],
 "5.1": [(13, 16.5, 48.2, ""), (14, 2.9, 32.2, ""), (21, 43.6, 75.8, "*")],
 "5.2": [(14, 33.7, 44.7, ""), (15, 1.0, 10.8, "*")],
 "5.3": [(15, 12.5, 19.3, ""), (16, 0.4, 9.7, "*")],
 "6.1": [(16, 12.4, 32.3, ""), (17, 1.3, 23.0, ""), (19, 1.9, 22.2, ""), (22, 0.8, 22.5, ""), (23, 1.4, 21.8, "*")],
}
def norm_words(s):
    s = unicodedata.normalize("NFC", s.lower()).replace("-", "")
    return re.sub(r"[^a-zĉĝĥĵŝŭ0-9 ]+", " ", s).split()
NAMES = {"gukesh", "dommaraju", "javokhir", "sindarov", "cologny", "wijk", "aan", "zee", "ding", "liren", "fide", "goa", "f2"}
BENIGN = [("matĉ", "maĉ"), ("ndĉ", "nĉ"), ("tt", "t")]
def chars_with_map(words):
    out, idx = [], []
    for wi, w in enumerate(words):
        for ch in w:
            out.append(ch); idx.append(wi)
    return "".join(out), idx
def benign(w):
    for a, b in BENIGN: w = w.replace(a, b)
    return w
def diff_html(script, heard):
    raw = script.split()
    sw = [benign(" ".join(norm_words(w)).replace(" ", "")) for w in raw]
    hraw = heard.split()
    hw = [benign(w) for w in norm_words(heard)]
    sc, si = chars_with_map(sw); hc, hi = chars_with_map(hw)
    sm = difflib.SequenceMatcher(None, sc, hc, autojunk=False)
    bad, notes = set(), []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal": continue
        ws = sorted(set(si[i1:i2])) if i2 > i1 else ([si[i1 - 1]] if i1 else [0])
        wh = sorted(set(hi[j1:j2])) if j2 > j1 else ([hi[j1 - 1]] if j1 and hi else [])
        if all(sw[i] in NAMES for i in ws):
            continue
        bad.update(ws)
        notes.append((" ".join(raw[i].strip(".,:!?—") for i in ws), " ".join(hw[j] for j in wh) or "—"))
    # слить соседние одинаковые заметки
    seen, uniq = set(), []
    for n in notes:
        if n not in seen: seen.add(n); uniq.append(n)
    txt = " ".join(f'<mark>{html.escape(w)}</mark>' if i in bad else html.escape(w) for i, w in enumerate(raw))
    return txt, uniq
rows = []
for pid, takes in T.items():
    tk_html = []
    for n, (k, a, b, rec) in enumerate(takes):
        letter = "abcdef"[n]
        blocks = [s for s in asr if s["klipo"] == k and s["de"] >= a - 0.05 and s["ĝis"] <= b + 0.05]
        heard = " ".join(s["teksto"] for s in blocks)
        gaps = [round(blocks[i + 1]["de"] - blocks[i]["ĝis"], 1) for i in range(len(blocks) - 1) if blocks[i + 1]["de"] - blocks[i]["ĝis"] > 1.6]
        fname = f"{pid}-{letter}.wav"
        w = wave.open(f"{kdir}/k{k:02d}.wav"); sr = w.getframerate()
        s0, s1 = max(0, int((a - 0.2) * sr)), min(w.getnframes(), int((b + 0.3) * sr))
        w.setpos(s0); data = w.readframes(s1 - s0)
        with wave.open(f"{out}/{fname}", "wb") as o:
            o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(data)
        txt, notes = diff_html(pieces[pid], heard)
        nt = "; ".join(f"«{html.escape(x)}» → «{html.escape(y)}»" for x, y in notes) or "kongruas"
        gp = f' <span class="warn">paŭzo(j) {", ".join(map(str, gaps))} s interne</span>' if gaps else ""
        tk_html.append(f'''<div class="take{' rec' if rec else ''}"><label><input type="radio" name="p{pid}" value="{letter}"{' checked' if rec else ''}> <b>{pid}-{letter}</b>{' ★' if rec else ''} · klipo {k}, {a:.1f}–{b:.1f} s ({b - a:.0f} s){gp}</label>
<audio controls preload="none" src="{fname}"></audio>
<p class="script">{txt}</p><p class="heard">Modelo aŭdis: {html.escape(heard)}</p><p class="notes">Diferencoj: {nt}</p></div>''')
    rows.append(f'<section data-id="{pid}"><h2>[{pid}] <label class="redo"><input type="checkbox" name="r{pid}"> перезаписать</label></h2>{"".join(tk_html)}</section>')
page = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Дубли — video 0</title>
<style>
body {{ background:#101613; color:#eef2ef; font:17px/1.5 "Noto Sans", sans-serif; margin:0; }}
main {{ max-width:1000px; margin:0 auto; padding:24px; }}
section {{ border-top:1px solid #2b3832; padding:10px 0 18px; }}
h2 {{ font-size:20px; color:#23a55a; margin:6px 0; }}
.redo {{ font-size:15px; color:#e8a33d; margin-left:16px; font-weight:normal; }}
.take {{ background:#1b241f; border-radius:10px; padding:10px 14px; margin:8px 0; border-left:5px solid #3a4a41; }}
.take.rec {{ border-left-color:#23a55a; }}
audio {{ width:100%; margin:6px 0; }}
.script {{ font-size:19px; margin:4px 0; }}
mark {{ background:#6b3b12; color:#fff; border-radius:3px; padding:0 2px; }}
.heard, .notes {{ color:#8fa397; font-size:14px; margin:2px 0; }}
.warn {{ color:#e8a33d; }}
textarea {{ width:100%; height:90px; background:#1b241f; color:#eef2ef; border:1px solid #2b3832; border-radius:8px; font:14px monospace; }}
</style></head><body><main>
<h1>Дубли — video 0</h1>
<p>★ — мой выбор (меньше всего расхождений). <mark>Подсвечено</mark> — слова, которые модель распознала иначе: это может быть оговорка, нечёткое произношение или ошибка модели — решает слух. Выбери дубль, отметь «перезаписать», внизу — строка для меня.</p>
{"".join(rows)}
<h2>Итог (скопируй мне)</h2><textarea id="sum" readonly></textarea>
</main><script>
const K = "dubloj-v0-r2";
let st = {{}}; try {{ st = JSON.parse(localStorage.getItem(K) || "{{}}"); }} catch (e) {{}}
const inputs = [...document.querySelectorAll("input")];
inputs.forEach(i => {{ if (i.name in st) {{ if (i.type === "radio") i.checked = st[i.name] === i.value; else i.checked = st[i.name]; }} }});
function upd() {{
  const out = [];
  document.querySelectorAll("section").forEach(s => {{
    const id = s.dataset.id, r = s.querySelector('input[type=radio]:checked'), redo = s.querySelector('input[type=checkbox]').checked;
    out.push(id + ":" + (redo ? "REFARI" : (r ? r.value : "?")));
  }});
  document.getElementById("sum").value = out.join(" ");
  const save = {{}}; inputs.forEach(i => {{ if (i.type === "radio") {{ if (i.checked) save[i.name] = i.value; }} else save[i.name] = i.checked; }});
  try {{ localStorage.setItem(K, JSON.stringify(save)); }} catch (e) {{}}
}}
inputs.forEach(i => i.addEventListener("change", upd)); upd();
</script></body></html>'''
open(f"{out}/index.html", "w", encoding="utf-8").write(page)
print("ok", sum(len(v) for v in T.values()), "prenoj")
