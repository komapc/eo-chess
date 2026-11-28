"""Страница A/B: одни и те же фразы из старой и новой сборки (по frazoj.json каждой).

Запуск:  python3 -I ab_frazoj.py <старый.wav> <старые_frazoj.json> <новый.wav> <новые_frazoj.json> <папка> "peco:n[-n2]" ...
Пример:  "2.2:2" — вторая фраза куска 2.2; "4.2:1-3" — фразы 1…3 куска 4.2 одним отрывком.
"""
import html
import json
import sys
import wave
from pathlib import Path


def load(p):
    w = wave.open(str(p))
    return w.getframerate(), w.getsampwidth(), w.readframes(w.getnframes())


def cut(src, F, peco, n0, n1, out):
    sr, sw, data = src
    idx = {(f["peco"], f["n"]): i for i, f in enumerate(F)}
    a = F[idx[(peco, n0)]]["t"] - 0.3
    j = idx[(peco, n1)] + 1
    b = F[j]["t"] - 0.25 if j < len(F) else len(data) / sw / sr
    s0, s1 = int(max(0, a) * sr) * sw, int(b * sr) * sw
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(sw); w.setframerate(sr); w.writeframes(data[s0:s1])
    texts = [f["teksto"] for f in F[idx[(peco, n0)]:j]]
    return " ".join(texts), b - a


def main(old_wav, old_json, new_wav, new_json, outdir, items):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    A, B = load(old_wav), load(new_wav)
    FA = json.loads(Path(old_json).read_text(encoding="utf-8"))
    FB = json.loads(Path(new_json).read_text(encoding="utf-8"))
    rows = ""
    for k, it in enumerate(items, 1):
        peco, ns = it.split(":")
        n0, n1 = (int(x) for x in (ns.split("-") + [ns])[:2])
        ta, da = cut(A, FA, peco, n0, n1, out / f"{k:02d}-malnova.wav")
        tb, db = cut(B, FB, peco, n0, n1, out / f"{k:02d}-nova.wav")
        rows += (f'<section><h2>{k}. <small>{peco}</small> {html.escape(tb)}</h2>'
                 f'<div class="ab"><div><b>старый</b> <small>{da:.1f} с</small><audio controls preload="none" src="{k:02d}-malnova.wav"></audio></div>'
                 f'<div><b>новый</b> <small>{db:.1f} с</small><audio controls preload="none" src="{k:02d}-nova.wav"></audio></div></div></section>')
    (out / "index.html").write_text(PAGE.replace("@@ROWS@@", rows), encoding="utf-8")
    print("preta:", out / "index.html")


PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Перезаписи: старый / новый</title><style>
:root{--bg:#101613;--panel:#1b241f;--text:#eef2ef;--muted:#8fa397;--accent:#23a55a}
body{background:var(--bg);color:var(--text);font:16px/1.45 "Noto Sans",sans-serif;margin:0}
main{max-width:980px;margin:0 auto;padding:16px}
h1{font-size:22px} h2{font-size:17px;font-weight:600;margin:0 0 8px} small{color:var(--muted);font-weight:400}
section{background:var(--panel);border-radius:8px;padding:12px 14px;margin:12px 0}
.ab{display:grid;grid-template-columns:1fr 1fr;gap:12px} audio{width:100%;margin-top:4px}
@media (max-width:640px){.ab{grid-template-columns:1fr}}
</style></head><body><main><h1>Перезаписи: старый и новый дубль</h1>
<p><small>Оба варианта — из готовой сборки B2 (DeepFilterNet, тихие паузы, −17 LUFS), так что звучат одинаково обработанными.</small></p>
@@ROWS@@</main></body></html>"""

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], a[3], a[4], a[5:])
