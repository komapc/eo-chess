"""Список фраз на перезапись: что автомат услышал в выбранных дублях иначе, чем в тексте сценария.

Запуск (из корня проекта):  python3 -I tools/sono/relegi.py videos/11-partio-11 v11
Пока распознавание идёт:  … v11 --asr=частичный.json --edl=частичный_edl.json (время — по проекту Audacity)
Берёт pecoj.txt, sono/edl.json (выбранные дубли), sono/klipoj/asr-1.json (время каждой буквы),
sono/<N>-tempmapo.json и sono/<N>-provo.wav (черновая дорожка). Пишет sono/relegi.html и отрывки sono/relegi/NN.wav
(фраза ±0,4 с из черновой дорожки), в stdout — тот же список текстом.
Расхождение — не обязательно оговорка: автомат путает o/u, e/i и имена. Поэтому:
  ✗ — слово не услышано вовсе или услышано совсем другим (стоит послушать первым);
  ~ — отличие в одну-две буквы (чаще ошибка автомата; слушать, если есть время).
Имена (слова с заглавной не в начале фразы) не проверяются. Нет куска — «MANKAS», его надо дописать.
"""
import difflib
import html
import json
import re
import sys
import unicodedata
import wave
from pathlib import Path

L = "a-zĉĝĥĵŝŭ0-9"


def norm(w):
    w = unicodedata.normalize("NFC", w.lower()).replace("-", "")
    return re.sub(rf"[^{L}]+", "", w)


KAMPOJ = {"a", "bo", "co", "do", "e", "fo", "go", "ho"}       # названия вертикалей: автомат их почти всегда теряет
KLASOJ = str.maketrans({"p": "b", "t": "d", "k": "g", "f": "v", "s": "z", "c": "z", "ĵ": "ĝ", "ĉ": "ĝ", "ŝ": "ĝ",
                        "ĥ": "h", "r": "l", "n": "m"})


def skel(w):
    """Согласные по классам звучания, без гласных и j: так o/u, e/i, ĝ/ĵ, l/r и т. п. автомата не считаются ошибкой."""
    return re.sub(r"[aeiouŭj]", "", w).translate(KLASOJ)


def heard_txt(heard, t0, t1):
    if t0 is None:
        return "—"
    s = "".join(c for c, t in heard if c == " " or (t is not None and t0 - 0.05 <= t <= t1 + 0.05))
    return re.sub(r"\s+", " ", s).strip()


def pieces_of(path):
    out, pid = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(\d+\.\d+)\]", line)
        if m:
            pid = m.group(1)
            continue
        if pid and line.strip():
            out[pid] = line.strip()
            pid = None
    return out


def names_of(texts):
    names = set()
    for t in texts:
        for sent in re.split(r"(?<=[.!?:—])\s+", t):
            for w in sent.split()[1:]:
                if w[:1].isupper():
                    names.add(norm(w))
    return names


def to_out(tmap, k, t):
    """Время буквы клипа k → время в черновой дорожке (с учётом вырезанных длинных пауз)."""
    for e in tmap:
        if e["k"] == k and e["src0"] - 0.05 <= t <= e["src1"] + 0.05:
            rel = t - e["src0"]
            cut = 0.0
            for a, b in e["cuts"]:
                if rel >= b:
                    cut += b - a
                elif rel > a:
                    cut += rel - a
            return e["out0"] + rel - cut
    return None


def main(vdir, N, asr_path=None, edl_path=None):
    """asr_path/edl_path — частичный прогон (распознавание ещё идёт): время — по проекту Audacity, без отрывков и страницы."""
    V = Path(vdir)
    S = V / "sono"
    pieces = pieces_of(V / "pecoj.txt")
    names = names_of(pieces.values())
    part = asr_path is not None
    edl = dict((p, segs) for p, segs in json.loads(Path(edl_path or S / "edl.json").read_text())["pecoj"])
    asr = json.loads(Path(asr_path or S / "klipoj" / "asr-1.json").read_text())
    tmap = None if part else json.loads((S / f"{N}-tempmapo.json").read_text())
    chars = {}
    for b in asr:
        for c, t in b["signoj"]:
            chars.setdefault(b["klipo"], []).append((t, c, b.get("projekte", b["de"]) + t - b["de"]))
    for k in chars:
        chars[k].sort()
    items, missing = [], []
    for pid, text in pieces.items():
        segs = edl.get(pid)
        if not segs:
            missing.append(pid)
            continue
        heard = []                                       # (буква, время в черновой дорожке)
        src = []                                         # (клип, время в клипе) для каждой буквы heard
        for k, a, b in segs:
            for t, c, tp in chars.get(k, []):
                if a - 0.15 <= t <= b + 0.15:
                    n = norm(c)
                    if n:
                        heard.append((n, tp if part else to_out(tmap, k, t)))
                        src.append((k, t))
                    elif heard and heard[-1][0] != " ":
                        heard.append((" ", None))
        raw = text.split()
        sw = [skel(norm(w)) for w in raw]
        sc, si = [], []
        for i, w in enumerate(sw):
            for ch in w:
                sc.append(ch)
                si.append(i)
        hs, hsrc = [], []
        for (c, t), sc_ in zip([h for h in heard if h[0] != " "], src):
            if skel(c):
                hs.append((skel(c), t))
                hsrc.append(sc_)
        hc = [c for c, _ in hs]
        ht = [t for _, t in hs]
        sm = difflib.SequenceMatcher(None, "".join(sc), "".join(hc), autojunk=False)
        matched = [None] * len(sc)                       # буква сценария → номер буквы услышанного
        for blk in sm.get_matching_blocks():
            for x in range(blk.size):
                matched[blk.a + x] = blk.b + x
        hmatched = set(m for m in matched if m is not None)
        # плохое слово: совпало меньше половины его скелета
        bad = set()
        for i, w in enumerate(sw):
            if not w or norm(raw[i]) in names or norm(raw[i]) in KAMPOJ:
                continue
            idx = [j for j, x in enumerate(si) if x == i]
            if sum(matched[j] is not None for j in idx) < len(idx) / 2:
                bad.add(i)
        # фразы куска
        bounds, start = [], 0
        for i, w in enumerate(raw):
            if re.search(r"[.!?…]$", w) or i == len(raw) - 1:
                bounds.append((start, i))
                start = i + 1
        for s0, s1 in bounds:
            ids = sorted(i for i in bad if s0 <= i <= s1)
            run, best = 0, 0
            for i in range(s0, s1 + 1):
                run = run + 1 if i in bad else 0
                best = max(best, run)
            sidx = [j for j, x in enumerate(si) if s0 <= x <= s1]
            hidx = sorted(matched[j] for j in sidx if matched[j] is not None)
            extra = 0                                     # лишнее внутри фразы: оговорка, повтор, хвост другого дубля
            if hidx:
                extra = sum(1 for j in range(hidx[0], hidx[-1] + 1) if j not in hmatched)
            strong = [i for i in ids if len(sw[i]) >= 3]
            if not (strong or best >= 3 or extra >= 6):
                continue
            sev = "✗" if (len(strong) >= 2 or best >= 3 or extra >= 6 or
                          any(len(sw[i]) >= 4 for i in strong)) else "~"
            times = [ht[j] for j in hidx if ht[j] is not None]
            t0 = min(times) if times else None
            t1 = max(times) if times else None
            words = " ".join(f"[{w}]" if i in ids else w for i, w in enumerate(raw) if s0 <= i <= s1)
            heard_s = heard_txt(heard, t0, t1)
            if extra >= 6:
                heard_s += f"  (+{extra} kromaj sonoj)"
            cl = [hsrc[j] for j in hidx]
            items.append({"pid": pid, "sev": sev, "t0": t0, "t1": t1, "frazo": words, "aŭdita": heard_s,
                          "klipo": (cl[0][0], cl[0][1], max(t for k, t in cl if k == cl[0][0])) if cl else None})
    items.sort(key=lambda x: (x["sev"] != "✗", [int(p) for p in x["pid"].split(".")], x["t0"] or 0))
    # отрывки
    out_dir = S / "relegi"
    out_dir.mkdir(exist_ok=True)
    for f in out_dir.glob("*.wav"):
        f.unlink()
    for n, it in enumerate(items, 1):
        if it["t0"] is None or (part and not it["klipo"]):
            continue
        if part:                                         # отрывок — из самого дубля (клипа), черновой дорожки ещё нет
            k, c0, c1 = it["klipo"]
            w = wave.open(str(S / "klipoj" / f"k{k:02d}.wav"))
            a, b = max(0, c0 - 0.4), c1 + 0.6
        else:
            w = wave.open(str(S / f"{N}-provo.wav"))
            a, b = max(0, it["t0"] - 0.4), it["t1"] + 0.6
        sr, nch, sw_ = w.getframerate(), w.getnchannels(), w.getsampwidth()
        b = min(b, w.getnframes() / sr)
        w.setpos(int(a * sr))
        data = w.readframes(int((b - a) * sr))
        with wave.open(str(out_dir / f"{n:02d}.wav"), "wb") as o:
            o.setnchannels(nch)
            o.setsampwidth(sw_)
            o.setframerate(sr)
            o.writeframes(data)
        it["wav"] = f"relegi/{n:02d}.wav"
    mmss = lambda t: "—" if t is None else f"{int(t // 60)}:{t % 60:04.1f}"  # noqa: E731
    tlabel = "proj. " if part else ""
    lines = [f"MANKAS (ne registrita): {', '.join(missing)}" if missing else "Ĉiuj pecoj registritaj."]
    for n, it in enumerate(items, 1):
        lines.append(f"{n:2} {it['sev']} [{it['pid']}] {tlabel}{mmss(it['t0'])}  {it['frazo']}\n      aŭdita: {it['aŭdita']}")
    print("\n".join(lines))
    rows = []
    for n, it in enumerate(items, 1):
        fr = html.escape(it["frazo"])
        fr = re.sub(r"\[([^\]]+)\]", r"<mark>\1</mark>", fr)
        au = f'<audio controls preload="none" src="{it["wav"]}"></audio>' if it.get("wav") else ""
        rows.append(f'<tr class="{"forta" if it["sev"] == "✗" else "malforta"}"><td>{n}</td><td>{it["sev"]}</td>'
                    f'<td>[{it["pid"]}]<br>{tlabel}{mmss(it["t0"])}</td><td>{fr}<div class="a">aŭdita: {html.escape(it["aŭdita"])}</div></td>'
                    f'<td>{au}</td><td><input type="checkbox" data-n="{n}" data-pid="{it["pid"]}"></td></tr>')
    miss = f'<p class="mankas">{"Ankoraŭ ne rekonitaj" if part else "Mankas (ne registrita)"}: {", ".join(missing)}</p>' if missing else ""
    page = f"""<!DOCTYPE html><html lang="eo"><head><meta charset="utf-8"><title>Relegi — {V.name}</title><style>
body{{font:16px/1.45 system-ui,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em}}
table{{border-collapse:collapse;width:100%}}td{{border-top:1px solid #ddd;padding:.5em;vertical-align:top}}
mark{{background:#ffd84d}}.a{{color:#777;font-size:.85em;margin-top:.3em}}.malforta{{opacity:.75}}
.mankas{{color:#b00;font-weight:600}}#el{{width:100%;font:14px monospace;margin-top:1em}}</style></head><body>
<h1>Frazoj por relegi — {V.name}</h1>
<p>✗ — vorto ne aŭdita aŭ tute alia (aŭskultu unue); ~ — malgranda diferenco (ofte eraro de la rekonilo).
Tempo — {"en la projekto de Audacity (parta listo: la rekonado ankoraŭ iras)" if part else f"en <code>sono/{N}-provo.wav</code>"}. Marku tiujn, kiujn vi relegos: la listo aperas malsupre.</p>
{miss}<table>{"".join(rows)}</table>
<textarea id="el" rows="3" readonly></textarea>
<script>
const el=document.getElementById('el');
document.querySelectorAll('input[type=checkbox]').forEach(c=>c.onchange=()=>{{
 el.value='relegi: '+[...document.querySelectorAll('input:checked')].map(x=>x.dataset.n+' ['+x.dataset.pid+']').join(', ');}});
</script></body></html>"""
    (S / "relegi.html").write_text(page, encoding="utf-8")
    print(f"\npreta: {S / 'relegi.html'} — {sum(i['sev'] == '✗' for i in items)} ✗, {sum(i['sev'] == '~' for i in items)} ~")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    o = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--"))
    main(*a[:2], asr_path=o.get("asr"), edl_path=o.get("edl"))
