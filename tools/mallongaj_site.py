"""Страница https://eo.chess.lipu.dev/mallongaj/ — самые короткие партии матчей за звание чемпиона мира.

Запуск: .venv/bin/python -I tools/mallongaj_site.py
Данные: data/mallongaj.json (ходы побед — SAN; проверка и источники — videos/mallongaj/faktoj.md).
Пишет site/public/mallongaj/index.html. По клику на строку побед / «0 ходов» под ней открывается доска
с финальной позицией (site/public/mallongaj/tabulo.js; позиции считаются здесь, python-chess).
Фигуры — набор cburnett из python-chess (chess.svg.PIECES), как на страницах партий.
"""
import html
import io
import json
from pathlib import Path
from urllib.parse import quote

import chess
import chess.pgn
import chess.svg

RADIK = Path(__file__).resolve().parent.parent
DATUMOJ = RADIK / "data" / "mallongaj.json"
ELIGO = RADIK / "site" / "public" / "mallongaj" / "index.html"
URL = "https://eo.chess.lipu.dev/mallongaj/"


def ld_pagxo(nomo, url):
    """JSON-LD por paĝo de la retejo (WebPage → WebSite, eldonas la kanalo ŝakludo); kiel en partioj_site.py."""
    js = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": nomo, "url": url,
                     "inLanguage": "eo",
                     "isPartOf": {"@type": "WebSite", "name": "Ŝako en Esperanto · ŝakludo",
                                  "url": "https://eo.chess.lipu.dev/"},
                     "publisher": {"@type": "Organization", "name": "ŝakludo", "url": "https://eo.chess.lipu.dev/",
                                   "sameAs": ["https://www.youtube.com/@%C5%9Dakludo"]}},
                    ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{js}</script>'
VIKI = {   # artikoloj pri la matĉoj en la angla Vikipedio (titoloj kontrolitaj per la API, 1.12.2026)
    "1886": "World Chess Championship 1886", "1889": "World Chess Championship 1889",
    "1890–91": "World Chess Championship 1890–1891", "1892": "World Chess Championship 1892",
    "1907": "World Chess Championship 1907", "1910": "World Chess Championship 1910 (Lasker–Janowski)",
    "1937": "World Chess Championship 1937", "1954": "World Chess Championship 1954",
    "1957": "World Chess Championship 1957", "1958": "World Chess Championship 1958",
    "1963": "World Chess Championship 1963", "1969": "World Chess Championship 1969",
    "1972": "World Chess Championship 1972", "1984–85": "World Chess Championship 1984–1985",
    "1985": "World Chess Championship 1985", "1993 (FIDE)": "World Chess Championship 1993",
    "1995": "Classical World Chess Championship 1995", "2000": "Classical World Chess Championship 2000",
    "2006": "World Chess Championship 2006", "2012": "World Chess Championship 2012",
    "2026": "World Chess Championship 2026",
}


def viki_url(jaro):
    return "https://en.wikipedia.org/wiki/" + quote(VIKI[jaro].replace(" ", "_"))


def jaro_ligilo(jaro):
    return f'<a href="{viki_url(jaro)}" title="La matĉo en Vikipedio (angle)">{jaro}</a>'


def kapo(kolumnoj):
    """Kapo de ordigebla tabelo: (nomo, speco) — n nombro, j jaro, t teksto, None — ne ordigebla."""
    out = []
    for i, (nomo, speco) in enumerate(kolumnoj):
        if speco is None:
            out.append(f'<th scope="col">{nomo}</th>')
        else:
            sort = ' aria-sort="ascending"' if i == 0 else ""
            out.append(f'<th scope="col"{sort}><button type="button" class="ord" data-k="{speco}">{nomo}</button></th>')
    return "<thead><tr>" + "".join(out) + "</tr></thead>"


def fino(san):
    """Финальная позиция, последний ход (uci), подпись «17. Qf2» и текст партии без результата."""
    game = chess.pgn.read_game(io.StringIO(san))
    node = game.end()
    pb = node.parent.board()
    label = f"{pb.fullmove_number}{'.' if pb.turn == chess.WHITE else '…'} {node.san()}"
    teksto = game.accept(chess.pgn.StringExporter(headers=False, comments=False, variations=False))
    fen = node.board().fen()
    return {"f": fen, "u": node.move.uci(), "l": label, "m": teksto.rsplit(" ", 1)[0].replace("\n", " "),
            "x": "https://lichess.org/analysis/pgn/" + quote(teksto.replace("\n", " "), safe="")
                 + f"#{node.ply()}"}   # la tuta partio; #ply — malfermiĝas ĉe la fina pozicio


def butono(i, teksto, grupo):
    return (f'<button type="button" class="poz" data-g="{grupo}" data-i="{i}" aria-expanded="false" '
            f'title="Montri la finan pozicion">{teksto}</button>')


def main():
    D = json.loads(DATUMOJ.read_text(encoding="utf-8"))
    pozicioj = {"v": [], "n": []}
    vicoj_v = []
    for i, v in enumerate(D["venkoj"]):
        p = fino(v["san"])
        p["r"] = v["rezulto"]
        p["w"] = viki_url(v["jaro"])
        if v["jaro"] == "2026":
            p["n"] = f'/partioj/{v["partio"]}/'
        pozicioj["v"].append(p)
        nomoj = html.escape(v["nomoj"])
        if v["jaro"] == "2026":
            nomoj = f'<a href="/partioj/{v["partio"]}/">{nomoj}</a>'
        cls = ' class="klak nun"' if v["jaro"] == "2026" else ' class="klak"'
        vicoj_v.append(f'      <tr{cls}><td>{butono(i, v["movoj"], "v")}</td><td>{jaro_ligilo(v["jaro"])}</td><td>{v["partio"]}</td>'
                       f'<td>{nomoj}</td><td>{v["rezulto"]}</td><td>{html.escape(v["kio"])}</td></tr>')
    vicoj_r = [f'      <tr><td>{r["movoj"]}</td><td>{jaro_ligilo(r["jaro"])}</td><td>{r["partio"]}</td>'
               f'<td>{html.escape(r["nomoj"])}{"&nbsp;*" if r["nur_365chess"] else ""}</td></tr>' for r in D["remisoj"]]
    start = chess.Board().fen()
    pozicioj["n"] = [{"f": start, "l": "neniu movo", "m": "", "r": "0–1", "w": viki_url(j)} for j in ("1972", "2006")]
    pozicioj["pieces"] = list(chess.svg.PIECES.values())
    datumoj = json.dumps(pozicioj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    nl = "\n"
    ELIGO.parent.mkdir(parents=True, exist_ok=True)
    ELIGO.write_text(f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>La plej mallongaj partioj de la ŝakaj mondĉampionecoj · ŝakludo</title>
<meta name="description" content="Ĉu la sesa partio Gukeŝ – Sindarov (25 movoj) estas la plej mallonga en la historio de la ŝakaj mondĉampionecoj? Tabelo de la plej mallongaj venkoj kaj remisoj de 1886 ĝis 2026, kaj la partioj sen eĉ unu movo.">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="article">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="La plej mallongaj partioj de la ŝakaj mondĉampionecoj">
<meta property="og:description" content="17 movoj en 2012, 10-movaj remisoj en 1963 kaj du partioj sen eĉ unu movo. Kie staras la sesa partio de 2026?">
<meta property="og:image" content="https://eo.chess.lipu.dev/og-portalo.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Ŝako en Esperanto: komentitaj partioj, video-analizoj kaj ŝaka glosaro; ĉiuj 13 partioj de la mondĉampioneco 2026.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
<script type="application/json" id="mallongaj-datumoj">{datumoj}</script>
<script defer src="/mallongaj/tabulo.js"></script>
{ld_pagxo("La plej mallongaj partioj de la ŝakaj mondĉampionecoj", URL)}
</head>
<body>
<div class="wrap">

<header class="top">
  <nav class="nav" aria-label="Paĝoj"><a href="/">Hejmo</a><a href="/partioj/">Matĉo 2026</a><a href="/glosaro/">Glosaro</a><a href="/mallongaj/" aria-current="page">Mallongaj partioj</a><a href="/tcec/">TCEC</a><a href="/tekstoj/">Tekstoj</a><a href="https://tp.chess.lipu.dev/" hreflang="tok" lang="tok">toki pona</a></nav>
  <p class="kicker"><a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a> · ŝako esperante</p>
  <h1>La plej mallongaj partioj de la mondĉampionecoj</h1>
  <p class="sub">La <a href="/partioj/6/">sesa partio</a> de la matĉo 2026 daŭris nur 25 movojn — post 25… Qxc4 Gukeŝ rezignis. Ĉu tio estas rekordo? Tute ne: en la matĉoj por la titolo de 1886 ĝis 2026 dek unu rezultaj partioj estis eĉ pli mallongaj. Kaj la remisoj kaj la partioj sen eĉ unu movo estas aparta historio.</p>
</header>

<section class="glossary rekordoj" aria-labelledby="h-venkoj">
  <h2 id="h-venkoj">Venkoj en 25 movoj aŭ malpli</h2>
  <p class="note">Alklaku vicon por vidi la finan pozicion kaj ĉiujn movojn; alklaku la kapon de kolumno por ordigi. La jaro ligas al la artikolo pri la matĉo en Vikipedio.</p>
  <div class="scroll">
  <table>
    {kapo([("Movoj", "n"), ("Jaro", "j"), ("Partio", "n"), ("Blanko – Nigro", "t"), ("Rezulto", "t"), ("Kio okazis", None)])}
    <tbody>
{nl.join(vicoj_v)}
    </tbody>
  </table>
  </div>
  <p class="note">Nur la klasikaj partioj de la matĉoj por la titolo (ankaŭ la PCA- kaj FIDE-matĉoj de 1993–2004), sen „tajbrekoj“ (decidaj partioj), KO-ĉampionadoj kaj turniroj. Neniu el ĉi tiuj partioj finiĝis per mato sur la tabulo: ĉiam la perdanto rezignis antaŭe. Do la sesa partio de 2026 dividas la 12-an–16-an lokojn; ĝi estas la plej mallonga rezulta partio de la mondĉampionecoj ekde 2012. La 5-a partio de 1890–91 (Steinitz – Gunsberg, 0–1) havas 28 movojn laŭ Vikipedio, sed 25 laŭ 365chess.</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-remisoj">
  <h2 id="h-remisoj">La plej mallongaj remisoj</h2>
  <div class="scroll">
  <table>
    {kapo([("Movoj", "n"), ("Jaro", "j"), ("Partio", "n"), ("Blanko – Nigro", "t")])}
    <tbody>
{nl.join(vicoj_r)}
    </tbody>
  </table>
  </div>
  <p class="note">Ĉiuj estis interkonsentitaj remisoj. Preskaŭ ĉiujn ludis sovetiaj ĉampionoj. 15 movoj: 1957 (partio 19), 1966 (partio 6), 1984–85 (partioj 10, 20 kaj 37). Nun tio ne plu eblas: ekde 2016 la ludantoj ne rajtas proponi remison antaŭ la 30-a movo (en 2021 — antaŭ la 40-a). * = la nombro de movoj nur laŭ 365chess.</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-nul">
  <h2 id="h-nul">Nul movoj</h2>
  <div class="scroll">
  <table>
    <thead><tr><th scope="col">Jaro</th><th scope="col">Partio</th><th scope="col">Kiu ne ludis</th><th scope="col">Kial</th></tr></thead>
    <tbody>
      <tr class="klak"><td>{butono(0, "1972", "n")}</td><td>2</td><td>Fischer (kontraŭ Spaskij)</td><td>Li ne venis — protesto kontraŭ la televidaj kameraoj. 0–1 sen movoj — post du partioj Fischer perdis 0 : 2.</td></tr>
      <tr class="klak"><td>{butono(1, "2006", "n")}</td><td>5</td><td>Kramnik (kontraŭ Topalov)</td><td>Li rifuzis ludi, ĉar oni ŝlosis lian privatan necesejon post plendo de la teamo de Topalov. 0–1 sen movoj.</td></tr>
    </tbody>
  </table>
  </div>
  <p class="note">Kaj ambaŭ tamen gajnis la matĉon: Fischer — eĉ post 0 : 2, Kramnik — en la „tajbreko“ (decidaj partioj).</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-fontoj">
  <h2 id="h-fontoj">Fontoj</h2>
  <p class="note">La notacioj de la partioj: la artikoloj pri ĉiu matĉo en la angla kaj germana Vikipedioj (ekz. <a href="https://en.wikipedia.org/wiki/World_Chess_Championship_2012">World Chess Championship 2012</a>, <a href="https://en.wikipedia.org/wiki/World_Chess_Championship_1886">1886</a>, <a href="https://en.wikipedia.org/wiki/World_Chess_Championship_1972">1972</a>, <a href="https://en.wikipedia.org/wiki/World_Chess_Championship_2006">2006</a>); ĉiun venkon ĝis 25 movoj ni kontrolis per programo. La serĉo laŭ nombro de movoj: <a href="https://www.365chess.com/">365chess.com</a>. Pecoj: cburnett (python-chess).</p>
</section>

<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p>Ĉi tiu retejo ekzistas ankaŭ en <a href="https://eo.wikipedia.org/wiki/Tokipono">tokipono</a>: <a href="https://tp.chess.lipu.dev/" hreflang="tok">tp.chess.lipu.dev</a>.</p>
  <p lang="en" class="muted">The shortest games in World Chess Championship matches, 1886–2026: decisive games, draws and forfeits. Click a row to see the final position.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
''', encoding="utf-8")
    print(ELIGO)


if __name__ == "__main__":
    main()
