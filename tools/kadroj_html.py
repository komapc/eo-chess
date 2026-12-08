"""Раскадровка ролика партии: каждый кадр (смена картинки) — миниатюра, время, кусок и слова, которые звучат.

Запуск (из корня проекта):  python3 -I tools/kadroj_html.py videos/11-partio-11 v11
Читает video/plano.json и video/kadroj/*.png (их пишет video_partio.py), pecoj.txt, sono/edl.json,
sono/klipoj/asr-1.json, sono/<N>-tempmapo.json, sono/<N>-pecoj-tempoj.txt. Пишет video/kadroj.html.
Зачем: сказать «на 3:12 — другую доску / карточку раньше» и найти подсказку [EKRANO: …] в skripto.md
по словам кадра; после правки — konstrui.sh --sen-asr пересоберёт только изменённые сегменты.
"""
import html
import json
import re
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "sono"))
from relegi import to_out  # noqa: E402


def words_timeline(S, N):
    """(время в дорожке, слово) для всех слов выбранных дублей."""
    edl = json.loads((S / "edl.json").read_text())["pecoj"]
    asr = json.loads((S / "klipoj" / "asr-1.json").read_text())
    tmap = json.loads((S / f"{N}-tempmapo.json").read_text())
    chars = {}
    for b in asr:
        for c, t in b["signoj"]:
            chars.setdefault(b["klipo"], []).append((t, c))
    out = []
    for _, segs in edl:
        for k, a, b in segs:
            word, t0 = "", None
            for t, c in sorted(chars.get(k, [])):
                if not (a - 0.1 <= t <= b + 0.1):
                    continue
                if c.strip() and c not in "|":
                    if not word:
                        t0 = to_out(tmap, k, t)
                    word += c
                elif word:
                    if t0 is not None:
                        out.append((t0, word))
                    word = ""
            if word and t0 is not None:
                out.append((t0, word))
    out.sort()
    return out


def main(vdir, N):
    V = Path(vdir)
    S = V / "sono"
    plano = json.loads((V / "video" / "plano.json").read_text())
    pecoj = []
    for line in (S / f"{N}-pecoj-tempoj.txt").read_text().splitlines():
        if "gluo" in line:
            continue
        a, pid = line.split("\t")
        m, s = a.split(":")
        pecoj.append((int(m) * 60 + float(s), pid))
    pecoj.sort()
    words = words_timeline(S, N)
    wt = [t for t, _ in words]

    def said(t0, t1):
        i, j = bisect_right(wt, t0 - 0.3), bisect_right(wt, min(t1, t0 + 6))
        return " ".join(w for _, w in words[max(0, i - 1):j][:18])

    def mmss(t):
        return f"{int(t // 60)}:{t % 60:04.1f}"

    cards, cur = [], None
    for n, e in enumerate(plano):
        t = e["t"]
        t1 = plano[n + 1]["t"] if n + 1 < len(plano) else t + 5
        pid = next((p for tt, p in reversed(pecoj) if tt <= t + 0.05), pecoj[0][1] if pecoj else "")
        if pid != cur:
            cards.append(f'<h2 id="p{pid}">[{pid}] <small>{mmss(t)}</small></h2>')
            cur = pid
        kind = e.get("k", "")
        what = e.get("f") if kind == "bildo" else (f'#{e["n"]}' if "n" in e else kind)
        if kind == "tabulo" and e.get("s"):
            what += " · sagoj " + " ".join(e["s"])
        cards.append(
            f'<figure data-t="{t}"><img loading="lazy" src="kadroj/{e["kadro"]}">'
            f'<figcaption><b>{mmss(t)}</b> <span class="k">{html.escape(str(what))}</span> · {t1 - t:.1f} s'
            f'<br><i>{html.escape(said(t, t1))}</i></figcaption></figure>')
    nav = " ".join(f'<a href="#p{p}">{p}</a>' for _, p in pecoj)
    page = f"""<!DOCTYPE html><html lang="eo"><head><meta charset="utf-8"><title>Kadroj — {V.name}</title><style>
body{{font:14px/1.35 system-ui,sans-serif;margin:1em 2em}}nav{{position:sticky;top:0;background:#fff;padding:.4em 0;
border-bottom:1px solid #ddd;z-index:1}}nav a{{margin-right:.5em}}h2{{clear:both;margin:1.2em 0 .3em;font-size:1.1em}}
figure{{display:inline-block;vertical-align:top;width:330px;margin:0 10px 14px 0}}img{{width:330px;border:1px solid #ccc}}
figcaption{{font-size:12px}}.k{{color:#06c}}i{{color:#555}}</style></head><body>
<h1>Kadroj — {V.name} ({N}.mp4)</h1>
<p>Ĉiu ŝanĝo de la bildo: tempo, kio estas sur la ekrano (#nodo / karto), kiom longe, kaj la vortoj dum ĝi.
Por ŝanĝi: diru la tempon kaj kion montri — la indiko [EKRANO: …] en skripto.md troviĝas laŭ la vortoj.</p>
<nav>{nav}</nav>{"".join(cards)}</body></html>"""
    (V / "video" / "kadroj.html").write_text(page, encoding="utf-8")
    print(f"preta: {V / 'video' / 'kadroj.html'} — {len(plano)} kadroj")


if __name__ == "__main__":
    main(*sys.argv[1:3])
