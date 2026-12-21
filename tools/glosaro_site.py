"""Страница https://eo.chess.lipu.dev/glosaro/ — глоссарий «эсперанто–английский–русский».

Запуск: .venv/bin/python -I tools/glosaro_site.py
Данные: glosaro.md (единственный источник; правила колонок — в его шапке).
Пишет site/public/glosaro/index.html и доски site/public/glosaro/<id>.svg (таблица «Tabuloj»). Поиск и разделы — site/public/glosaro/sercxo.js, стили — .glosaro в style.css.
При ошибке в таблице (повтор id, пустой перевод, лишняя колонка) сборка останавливается.
"""
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

import chess
import chess.svg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import navo  # noqa: E402  la menuo de la retejo
from mallongaj_site import ld_pagxo  # noqa: E402

RADIK = Path(__file__).resolve().parent.parent
FONTO = RADIK / "glosaro.md"
ELIGO = RADIK / "site" / "public" / "glosaro" / "index.html"
URL = "https://eo.chess.lipu.dev/glosaro/"
CSS_V = "20261217c"   # style.css?v=
JS_V = "2"            # sercxo.js?v=
KOLUMNOJ = ["id", "Esperante", "Krome", "Difino", "English", "По-русски", "viki eo", "viki en", "Notoj"]
TABULOJ = ["id", "FEN", "Sagoj", "Subskribo"]
TABULO_KOLOROJ = {"square light": "#EEEED2", "square dark": "#769656", "margin": "#101613", "coord": "#A0B0A7"}   # kiel en la blogo
GUTTER = "https://www.esperanto.de/sites/default/files/esperanto.de/DEB_OG_Muenchen/schach2026.pdf"
X = str.maketrans({"ĉ": "cx", "ĝ": "gx", "ĥ": "hx", "ĵ": "jx", "ŝ": "sx", "ŭ": "ux", " ": "-"})


def legi_tabulojn(teksto, idoj):
    """La lasta sekcio «Tabuloj» → {id: (chess.Board, [sagoj], subskribo)}."""
    out = {}
    for linio in teksto.splitlines():
        cxeloj = [c.strip() for c in linio.strip().removeprefix("|").removesuffix("|").split("|")]
        if not linio.startswith("|") or cxeloj == TABULOJ or set("".join(cxeloj)) == {"-"}:
            continue
        if len(cxeloj) != len(TABULOJ) or cxeloj[0] not in idoj or cxeloj[0] in out:
            sys.exit(f"glosaro.md, Tabuloj: malbona vico «{linio}»")
        tabulo = chess.Board(cxeloj[1])
        if not tabulo.is_valid():
            sys.exit(f"glosaro.md, Tabuloj: nevalida pozicio de «{cxeloj[0]}»")
        out[cxeloj[0]] = (tabulo, cxeloj[2].split(), cxeloj[3])
    return out


def legi(teksto):
    """glosaro.md → [(titolo, [dict laŭ KOLUMNOJ; «tabulo» = subskribo aŭ None])]."""
    return legi_cxion(teksto)[0]


def legi_cxion(teksto):
    teksto, _, tab = teksto.partition("\n## Tabuloj\n")
    sekcioj, idoj = [], set()
    for n, linio in enumerate(teksto.splitlines(), 1):
        if linio.startswith("## "):
            sekcioj.append((linio[3:].strip(), []))
        elif linio.startswith("|"):
            cxeloj = [c.strip() for c in linio.strip().removeprefix("|").removesuffix("|").split("|")]
            if cxeloj == KOLUMNOJ or set("".join(cxeloj)) == {"-"}:
                continue
            if len(cxeloj) != len(KOLUMNOJ) or not sekcioj:
                sys.exit(f"glosaro.md:{n}: {len(cxeloj)} kolumnoj anstataŭ {len(KOLUMNOJ)}")
            v = dict(zip(KOLUMNOJ, cxeloj))
            if not re.fullmatch(r"[a-z0-9-]+", v["id"]) or v["id"] in idoj:
                sys.exit(f"glosaro.md:{n}: malbona aŭ ripetita id «{v['id']}»")
            if not (v["Esperante"] and v["English"] and v["По-русски"]):
                sys.exit(f"glosaro.md:{n}: mankas termino aŭ traduko")
            idoj.add(v["id"])
            sekcioj[-1][1].append(v)
    return sekcioj, legi_tabulojn(tab, idoj)


def bildo(tabulo, sagoj):
    return chess.svg.board(tabulo, size=360, coordinates=True, colors=TABULO_KOLOROJ, arrows=[
        chess.svg.Arrow(chess.parse_square(s[:2]), chess.parse_square(s[2:]), color="#e8a33dcc") for s in sagoj])


def teksto(s):
    return html.escape(s, quote=False).replace("†", "&nbsp;†")


def ligilo(s, lingvo, titolo):
    """La termino kun ligilo al Vikipedio; fina † restas ekster la ligilo."""
    if not titolo:
        return teksto(s)
    kerno, fino = (s[:-1], "†") if s.endswith("†") else (s, "")
    url = f"https://{lingvo}.wikipedia.org/wiki/" + quote(titolo.replace(" ", "_"), safe="()',:")
    return f'<a href="{html.escape(url)}">{teksto(kerno)}</a>{teksto(fino)}'


def difino(v, tabuloj):
    """Difino kaj (en <details>) malgranda tabulo sub la termino."""
    d = f'<p class="difino">{teksto(v["Difino"])}</p>' if v["Difino"] else ""
    if v["id"] in tabuloj:
        s = html.escape(tabuloj[v["id"]][2])
        d += (f'<details class="tabuleto"><summary>Montri sur la tabulo</summary><img src="/glosaro/{v["id"]}.svg" width="240" '
              f'height="240" alt="{s}" loading="lazy"><p class="difino">{s}</p></details>')
    return d


def vico(v, tabuloj):
    krome = f' <span class="muted">({teksto(v["Krome"])})</span>' if v["Krome"] else ""
    return (f'      <tr id="{v["id"]}"><td>{ligilo(v["Esperante"], "eo", v["viki eo"])}{krome}{difino(v, tabuloj)}</td>'
            f'<td lang="en">{ligilo(v["English"], "en", v["viki en"])}</td><td lang="ru">{teksto(v["По-русски"])}</td></tr>')


def ankro(titolo):
    return "s-" + titolo.lower().translate(X)


def pagxo(sekcioj, tabuloj):
    nl = "\n"
    toc = "".join(f'<li><a href="#{ankro(t)}">{t}</a></li>' for t, _ in sekcioj)
    korpoj = nl.join(
        f'    <tbody>\n      <tr class="grupo" id="{ankro(t)}"><th colspan="3" scope="rowgroup">{t}</th></tr>\n'
        + nl.join(vico(v, tabuloj) for v in vicoj) + "\n    </tbody>" for t, vicoj in sekcioj)
    return f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Ŝaka glosaro esperanta–angla–rusa · Esperanto chess glossary</title>
<meta name="description" content="Ŝakaj terminoj en Esperanto kun angla kaj rusa tradukoj: pecoj, tabulo, malfermoj, taktiko, konkursoj — remiso, aroko, forko, interŝanĝo, eterna ŝako, „tajbreko“ (decidaj partioj) kaj aliaj vortoj el la videoj kaj la blogo de la kanalo ŝakludo. Esperanto chess terms with English and Russian translations.">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="Ŝaka glosaro esperanta–angla–rusa">
<meta property="og:description" content="Ŝakaj terminoj en Esperanto kun angla kaj rusa tradukoj, el la videoj de la kanalo ŝakludo.">
<meta property="og:image" content="https://eo.chess.lipu.dev/og-portalo.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Ŝako en Esperanto: komentitaj partioj, video-analizoj kaj ŝaka glosaro; ĉiusemajne ŝakaj novaĵoj kaj pozicioj por solvi.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css?v={CSS_V}">
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
<script defer src="/glosaro/sercxo.js?v={JS_V}"></script>
{ld_pagxo("Ŝaka glosaro esperanta–angla–rusa", URL)}
</head>
<body>
<div class="wrap">

<header class="top">
  {navo.html("/glosaro/")}
  <p class="kicker"><a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a> · ŝako esperante</p>
  <h1>Ŝaka glosaro</h1>
  <p class="sub">La vortoj, kiujn ni uzas en la videoj kaj sur ĉi tiu retejo — esperante, angle kaj ruse.</p>
</header>

<section class="glossary glosaro" aria-label="Glosaro">
  <div class="sercxo" hidden>
    <input type="search" id="sercxo" aria-label="Serĉi terminon esperante, angle aŭ ruse" placeholder="Serĉi: forko, pin, ничья…" autocomplete="off" autocapitalize="off" spellcheck="false">
    <p class="note" id="sercxo-stato" role="status"></p>
  </div>
  <ul class="toc" aria-label="Sekcioj">{toc}</ul>
  <table>
    <thead><tr><th scope="col" lang="eo">Esperante</th><th scope="col" lang="en">English</th><th scope="col" lang="ru">По-русски</th></tr></thead>
{korpoj}
  </table>
  <p class="note">Vidu ankaŭ: <a href="/en/chess-pieces/" hreflang="en">nomoj de la ŝakpecoj en 20 lingvoj</a> (angle).</p>
  <p class="note">Referenco: Norbert Gütter, <a href="{GUTTER}"><i>Fachwortliste Schach / Terminaro Ŝako</i></a> (Esperanto-Klub München, 2026). Ĉi tie estas nur nia elekto, ne kopio de la listo. Unue kutime staras la formo, kiun ni uzas; en krampoj — aliaj formoj kaj klarigoj. † = ne troviĝas en la listo aŭ estas nia propra derivaĵo. Ligiloj kondukas al Vikipedio: esperanta termino — al la esperanta artikolo, se ĝi ekzistas; angla — al la angla.</p>
</section>

<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p>Ĉi tiu retejo ekzistas ankaŭ en <a href="https://eo.wikipedia.org/wiki/Tokipono">tokipono</a>: <a href="https://tp.chess.lipu.dev/" hreflang="tok">tp.chess.lipu.dev</a>.</p>
  <p lang="en" class="muted">Esperanto chess terms with English and Russian translations, as used on the ŝakludo channel.</p>
  <p class="muted"><a href="/privateco/">Privateco</a> · <a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
'''


if __name__ == "__main__":
    sekcioj, tabuloj = legi_cxion(FONTO.read_text(encoding="utf-8"))
    ELIGO.write_text(pagxo(sekcioj, tabuloj), encoding="utf-8")
    for i, (tabulo, sagoj, _) in tabuloj.items():
        (ELIGO.parent / f"{i}.svg").write_text(bildo(tabulo, sagoj), encoding="utf-8")
    print(f"{ELIGO.relative_to(RADIK)}: {sum(len(v) for _, v in sekcioj)} terminoj, {len(sekcioj)} sekcioj, {len(tabuloj)} tabuloj")
