"""Монтажный лист → videovico.json + страница предпросмотра videovico.html (звук + кадры в браузере).

Запуск:  python3 -I tools/videovico.py videos/00-antaurigardo sono/v0-provo-df-pk-r118.wav --rapido=1.18
Читает: <video>/videovico.edl, <video>/sono/analizo/frazoj.json, <video>/sono/analizo/asr-*.json (один файл).
Формат строки .edl:  <якорь>  <путь к картинке относительно папки ролика>
  0               — начало
  "текст"[+N]     — начало фразы из frazoj.json (подстрока), плюс N секунд
  @слово>T        — первое слово после T секунд по времени ASR
Картинка меняется за LEAD секунд до якоря.
"""
import html, json, re, sys, wave
from pathlib import Path

LEAD = 0.3


def one(vd, pattern):
    """Единственный файл ролика по шаблону (asr-v1-….json, tp0-pecoj-tempoj.txt) — имена не зашиты под ролик 0."""
    hits = sorted(vd.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f"{vd}/{pattern}: найдено {len(hits)} файлов, нужен один")
    return hits[0]


def family(stem):
    """Варианты одной карточки (gukesh-0…5, p14-a…e) — одна «группа»: внутри неё без перехода и единый наезд."""
    return re.sub(r"-[^-]+$", "", stem) if "-" in stem else stem


def main(vdir, audio_rel, R=1.0):
    """R — во сколько раз ускорена дорожка audio_rel относительно той, по которой сделаны frazoj.json и ASR.
    Якоря (в т.ч. пороги @слово>T) считаются в исходном времени, потом всё делится на R."""
    vd = Path(vdir)
    F = json.loads((vd / "sono/analizo/frazoj.json").read_text(encoding="utf-8"))
    asr = json.loads(one(vd, "sono/analizo/asr-*.json").read_text(encoding="utf-8"))
    chars = [c for seg in asr for c in seg["signoj"]]
    with wave.open(str(vd / audio_rel)) as w:
        total = w.getnframes() / w.getframerate()

    def word_time(word, after):
        txt = "".join(c[0] for c in chars)
        for m in re.finditer(r"\b" + re.escape(word), txt):
            t = chars[m.start()][1]
            if t > after:
                return t
        raise SystemExit(f"слово «{word}» после {after} с не найдено")

    shots = []
    for ln in (vd / "videovico.edl").read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.match(r'^(0|"([^"]+)"(?:\+([\d.]+))?|@(\S+)>([\d.]+))\s+(\S+)$', ln)
        if not m:
            raise SystemExit(f"не разобрал строку: {ln}")
        if m.group(1) == "0":
            t, label = 0.0, "komenco"
        elif m.group(2):
            hits = [f for f in F if m.group(2) in f["teksto"]]
            if len(hits) != 1:
                raise SystemExit(f"«{m.group(2)}»: найдено {len(hits)} фраз")
            t = hits[0]["t"] + float(m.group(3) or 0) - LEAD
            label = m.group(2) + (f" +{m.group(3)}" if m.group(3) else "")
        else:
            t, label = word_time(m.group(4), float(m.group(5))) - 0.25, "@" + m.group(4)
        img = m.group(6)
        if not (vd / img).exists():
            raise SystemExit(f"нет файла {img}")
        shots.append({"de": round(max(0.0, t) / R, 2), "bildo": img, "ankro": label})
    shots.sort(key=lambda s: s["de"])
    F = [{**f, "t": f["t"] / R} for f in F]
    for a, b in zip(shots, shots[1:] + [None]):
        a["ĝis"] = b["de"] if b else round(total, 2)
        a["grupo"] = family(Path(a["bildo"]).stem)
    (vd / "videovico.json").write_text(json.dumps(shots, ensure_ascii=False, indent=1), encoding="utf-8")

    def mmss(t):
        return f"{int(t // 60)}:{t % 60:04.1f}"

    rows = ""
    for i, s in enumerate(shots):
        said = " ".join(f["teksto"] for f in F if s["de"] - 0.5 <= f["t"] < s["ĝis"] - 0.2)
        rows += (f'<tr data-i="{i}"><td class="tm">{mmss(s["de"])}<br><small>{s["ĝis"] - s["de"]:.1f} s</small></td>'
                 f'<td><img loading="lazy" src="{html.escape(s["bildo"])}"></td>'
                 f'<td>{html.escape(said)}<br><small>{html.escape(Path(s["bildo"]).name)}</small></td></tr>')
    data = json.dumps([{**s, "frazoj": None} for s in shots], ensure_ascii=False)
    sent = json.dumps([[f["t"], f["teksto"]] for f in F], ensure_ascii=False)
    page = PAGE.replace("@@AUDIO@@", html.escape(audio_rel)).replace("@@ROWS@@", rows) \
               .replace("@@DATA@@", data).replace("@@SENT@@", sent).replace("@@N@@", str(len(shots)))
    (vd / "videovico.html").write_text(page, encoding="utf-8")
    print(f"{len(shots)} kadroj, {mmss(total)}; plej longa:",
          max(((s["ĝis"] - s["de"], s["bildo"]) for s in shots))[1:], f'{max(s["ĝis"] - s["de"] for s in shots):.1f} s')


PAGE = r"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Видеоряд — предпросмотр</title>
<style>
:root{--bg:#101613;--panel:#1b241f;--text:#eef2ef;--muted:#8fa397;--accent:#23a55a;--accent2:#e8a33a}
body{background:var(--bg);color:var(--text);font:16px/1.45 "Noto Sans",sans-serif;margin:0}
main{max-width:1100px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:4px 0 12px}
.stage{position:relative;width:100%;aspect-ratio:16/9;overflow:hidden;background:#000;border-radius:8px}
.stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transform-origin:50% 50%;transition:opacity .3s linear}
.cap{min-height:3em;margin:8px 0;padding:8px 12px;background:var(--panel);border-radius:8px;font-size:18px}
audio{width:100%;margin-top:8px}
.bar{display:flex;gap:12px;align-items:center;color:var(--muted);font-size:14px;flex-wrap:wrap}
table{width:100%;border-collapse:collapse;margin-top:18px}
td{border-top:1px solid #26302a;padding:8px;vertical-align:top}
td img{width:240px;border-radius:4px;display:block}
td.tm{white-space:nowrap;color:var(--accent);font-variant-numeric:tabular-nums}
tr{cursor:pointer} tr.on{background:#1d2a22} small{color:var(--muted)}
@media (max-width:640px){td img{width:120px}}
</style></head><body><main>
<h1>Видеоряд: предпросмотр (@@N@@ кадров)</h1>
<div class="stage" id="stage"><img id="a" alt=""><img id="b" alt="" style="opacity:0"></div>
<audio id="au" controls preload="auto" src="@@AUDIO@@"></audio>
<div class="bar"><label><input type="checkbox" id="zoom" checked> медленный наезд 100→104 %</label><span id="pos"></span></div>
<div class="cap" id="cap"></div>
<table id="tb">@@ROWS@@</table>
</main><script>
const S=@@DATA@@, F=@@SENT@@, au=document.getElementById('au'), A=document.getElementById('a'), B=document.getElementById('b');
let cur=-1, front=A, back=B, gstart=0, gend=0;
function idx(t){let i=0;for(let k=0;k<S.length;k++) if(S[k].de<=t) i=k; return i}
function groupSpan(i){let a=i,b=i;while(a>0&&S[a-1].grupo===S[i].grupo)a--;while(b<S.length-1&&S[b+1].grupo===S[i].grupo)b++;return [S[a].de,S[b]['ĝis']]}
function show(i){
  if(i===cur) return; const prev=cur; cur=i; const s=S[i];
  const sameGroup = prev>=0 && S[prev].grupo===s.grupo;
  [gstart,gend]=groupSpan(i);
  if(sameGroup){ front.src=s.bildo; }
  else { back.src=s.bildo; back.style.opacity=1; front.style.opacity=0; [front,back]=[back,front]; }
  document.querySelectorAll('tr.on').forEach(r=>r.classList.remove('on'));
  const row=document.querySelector(`tr[data-i="${i}"]`); if(row) row.classList.add('on');
}
function tick(){
  const t=au.currentTime; show(idx(t));
  const z=document.getElementById('zoom').checked ? 1+0.04*Math.min(1,Math.max(0,(t-gstart)/Math.max(0.1,gend-gstart))) : 1;
  A.style.transform=B.style.transform=`scale(${z})`;
  let c=''; for(const [ft,tx] of F) if(ft-0.3<=t) c=tx; document.getElementById('cap').textContent=c;
  const m=Math.floor(t/60), sec=(t%60).toFixed(1).padStart(4,'0'); document.getElementById('pos').textContent=`${m}:${sec} · кадр ${cur+1}: ${S[cur].bildo.split('/').pop()}`;
  requestAnimationFrame(tick);
}
document.querySelectorAll('#tb tr').forEach(r=>r.addEventListener('click',()=>{au.currentTime=S[+r.dataset.i].de+0.01; au.play()}));
A.src=S[0].bildo; cur=0; [gstart,gend]=groupSpan(0); requestAnimationFrame(tick);
</script></body></html>"""

if __name__ == "__main__":
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    rap = next((float(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--rapido=")), 1.0)
    main(pos[0], pos[1], rap)
