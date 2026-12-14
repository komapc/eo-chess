"""Страница https://eo.chess.lipu.dev/tcec/ — TCEC: самые короткие и самые длинные партии Суперфиналов.

Запуск: .venv/bin/python -I tools/tcec_site.py
Данные: data/tcec.json (делает tools/tcec_datumoj.py из PGN TCEC, CC BY-SA 3.0; проверка — videos/komputila/faktoj.md).
Пишет site/public/tcec/index.html. Доска по клику — общий скрипт /mallongaj/tabulo.js (id="tcec-datumoj").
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
D = json.loads((RADIK / "data/tcec.json").read_text(encoding="utf-8"))
ELIGO = RADIK / "site/public/tcec/index.html"
URL = "https://eo.chess.lipu.dev/tcec/"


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
NOMOJ = {"LCZero": "Leela (LCZero)", "KomodoDragon": "Komodo Dragon"}
VIKI = {"Stockfish": "https://eo.wikipedia.org/wiki/Stockfish",
        "LCZero": "https://en.wikipedia.org/wiki/Leela_Chess_Zero", "Komodo": "https://en.wikipedia.org/wiki/Komodo_(chess)",
        "KomodoDragon": "https://en.wikipedia.org/wiki/Komodo_(chess)", "Houdini": "https://en.wikipedia.org/wiki/Houdini_(chess)",
        "Rybka": "https://en.wikipedia.org/wiki/Rybka"}
FINO = {"tcec win rule": "juĝita: ambaŭ programoj vidas grandan avantaĝon", "syzygytb": "tabelbazo Syzygy",
        "tb position": "tabelbazo", "n-fold repetition": "ripeto de la pozicio", "fifty moves rule": "regulo de 50 movoj",
        "tcec draw rule": "juĝita remizo: taksoj proksime al 0", "stalemate": "pato", "": "juĝita"}
TCEC_WIKI = "https://en.wikipedia.org/wiki/Top_Chess_Engine_Championship"


def nomo(n, ligo=False):
    t = html.escape(NOMOJ.get(n, n))
    return f'<a href="{VIKI[n]}">{t}</a>' if ligo and n in VIKI else t


def tcec_url(g):
    return f'https://tcec-chess.com/#season={g["s"]}&div=sf&game={g["n"]}'


def fino_teksto(g):
    if g["mato"]:
        return "mato"
    return FINO.get(g["fino"].lower().replace("3-fold", "n-fold").replace("5-fold", "n-fold"), html.escape(g["fino"]))


def pozicio(g):
    game = chess.pgn.read_game(io.StringIO(g["san"]))
    node = game.end()
    pb = node.parent.board()
    teksto = g["san"].rsplit(" ", 1)[0]
    p = {"f": node.board().fen(), "u": node.move.uci(), "r": g["res"].replace("1/2-1/2", "½–½").replace("-", "–"),
         "l": f"{pb.fullmove_number}{'.' if pb.turn == chess.WHITE else '…'} {node.san()}",
         "w": tcec_url(g), "wl": "La partio ĉe tcec-chess.com"}
    if g["ply"] <= 90:
        p["m"] = teksto
        p["x"] = "https://lichess.org/analysis/pgn/" + quote(g["san"], safe="") + f"#{g['ply']}"
    else:
        p["m"] = "… " + " ".join(teksto.split(" ")[-15:])
    return p


def butono(i, teksto, grupo):
    return (f'<button type="button" class="poz" data-g="{grupo}" data-i="{i}" aria-expanded="false" '
            f'title="Montri la finan pozicion">{teksto}</button>')


def kapo(kol):
    out = []
    for i, (n, sp) in enumerate(kol):
        if sp is None:
            out.append(f'<th scope="col">{n}</th>')
        else:
            out.append(f'<th scope="col"{" aria-sort=\"ascending\"" if i == 0 else ""}>'
                       f'<button type="button" class="ord" data-k="{sp}">{n}</button></th>')
    return "<thead><tr>" + "".join(out) + "</tr></thead>"


def tabelo(grupo, gs, poz, kun_dauro=False):
    poz[grupo] = [pozicio(g) for g in gs]
    vicoj = []
    for i, g in enumerate(gs):
        h, m = (int(x) for x in g["dauro"].split(":")[:2]) if g["dauro"] else (0, 0)
        dauro = f'<td>{h} h {m:02d} min</td>' if kun_dauro else ""
        vicoj.append(f'      <tr class="klak"><td>{butono(i, g["movoj"], grupo)}</td><td>S{g["s"]} ({g["dato"][:4]})</td>'
                     f'<td>{nomo(g["w"])} – {nomo(g["b"])}</td><td>{poz[grupo][i]["r"]}</td>{dauro}<td>{fino_teksto(g)}</td></tr>')
    kol = [("Movoj", "n"), ("Sezono", "t"), ("Blanko – Nigro", "t"), ("Rezulto", "t")] + \
          ([("Daŭro", "t")] if kun_dauro else []) + [("Kiel finiĝis", "t")]
    return f'''<div class="scroll">
  <table>
    {kapo(kol)}
    <tbody>
{chr(10).join(vicoj)}
    </tbody>
  </table>
  </div>'''


def main():
    R = D["rekordoj"]
    for k in ("mallongaj_matoj", "longaj_venkoj"):
        for g in R[k]:
            assert g["mato"] == (k == "mallongaj_matoj" or g["mato"])
    poz = {}
    t_venkoj = tabelo("v", R["mallongaj_venkoj"], poz)
    t_remizoj = tabelo("r", R["mallongaj_remizoj"], poz)
    t_longaj = tabelo("l", R["longaj"], poz, True)
    t_lvenkoj = tabelo("k", R["longaj_venkoj"], poz, True)
    poz["pieces"] = list(chess.svg.PIECES.values())
    datumoj = json.dumps(poz, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    sez = []
    for s in D["sezonoj"]:
        rem = s["partioj"] - s["venkoj"]
        noto = ' <span class="muted">(nuligita)</span>' if s["s"] == 10 else ""
        a, z = (str(x).replace(".5", "½").replace(".0", "") for x in s["poentoj"])
        sez.append(f'      <tr><td>{s["s"]}</td><td>{s["jaro"]}</td><td>{nomo(s["venkinto"], True)}{noto}</td><td>{nomo(s["dua"], True)}</td>'
                   f'<td>{a}–{z}</td><td>{s["partioj"]}</td><td>{round(100 * rem / s["partioj"])}&nbsp;%</td><td>{s["matoj"]}</td></tr>')
    su = D["sumo"]
    fv = dict(D["finoj_venkoj"])
    nl = "\n"
    ELIGO.parent.mkdir(parents=True, exist_ok=True)
    ELIGO.write_text(f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>TCEC: la plej mallongaj kaj plej longaj partioj de la ŝakprogramoj · ŝakludo</title>
<meta name="description" content="La neoficiala mondĉampioneco de la ŝakprogramoj (TCEC): ĉiuj Superfinaloj 2011–2026, la plej mallongaj venkoj kaj remizoj kaj partioj de 379 movoj. Programoj ne rezignas — kiel do finiĝas iliaj partioj?">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="article">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="TCEC: la plej mallongaj kaj plej longaj partioj de la ŝakprogramoj">
<meta property="og:description" content="33 movoj, 379 movoj, kaj kial programoj neniam rezignas.">
<meta property="og:image" content="https://eo.chess.lipu.dev/og-portalo.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Ŝako en Esperanto: komentitaj partioj, video-analizoj kaj ŝaka glosaro; ĉiuj 13 partioj de la mondĉampioneco 2026.">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
<script type="application/json" id="tcec-datumoj">{datumoj}</script>
<script defer src="/mallongaj/tabulo.js"></script>
{ld_pagxo("TCEC: la plej mallongaj kaj plej longaj partioj de la ŝakprogramoj", URL)}
</head>
<body>
<div class="wrap">

<header class="top">
  <nav class="nav" aria-label="Paĝoj"><a href="/">Hejmo</a><a href="/partioj/">Matĉo 2026</a><a href="/glosaro/">Glosaro</a><a href="/mallongaj/">Mallongaj partioj</a><a href="/tcec/" aria-current="page">TCEC</a><a href="/tekstoj/">Tekstoj</a><a href="https://tp.chess.lipu.dev/" hreflang="tok" lang="tok">toki pona</a></nav>
  <p class="kicker"><a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a> · ŝako esperante</p>
  <h1>TCEC: la plej mallongaj kaj plej longaj partioj de la programoj</h1>
  <p class="sub"><a href="{TCEC_WIKI}">TCEC</a> (Top Chess Engine Championship) estas la neoficiala mondĉampioneco de la ŝakprogramoj. Ekde 2011 la du plej fortaj programoj de ĉiu sezono ludas la Superfinalon — nun 100 partiojn. Programoj ne rezignas: ili ludas ĝis la fino, aŭ TCEC juĝas la rezulton. Ĉu do iliaj partioj estas pli mallongaj aŭ pli longaj ol la homaj? Ni kalkulis ĉiujn {su["partioj"]} partiojn de la Superfinaloj (S1–S29).</p>
</header>

<section class="glossary rekordoj" aria-labelledby="h-venkoj">
  <h2 id="h-venkoj">La plej mallongaj venkoj</h2>
  <p class="note">Alklaku vicon por vidi la finan pozicion; alklaku la kapon de kolumno por ordigi.</p>
  {t_venkoj}
  <p class="note">La movoj de la devigita malfermo estas kalkulitaj. La plej mallonga venko en la mondĉampionecoj de homoj havas <a href="/mallongaj/">17 movojn</a> — la programoj bezonas duoble pli. Kaj la plej mallonga <b>mato</b> en Superfinalo: {R["mallongaj_matoj"][0]["movoj"]} movoj, {nomo(R["mallongaj_matoj"][0]["w"])} – {nomo(R["mallongaj_matoj"][0]["b"])}, sezono {R["mallongaj_matoj"][0]["s"]}.</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-remizoj">
  <h2 id="h-remizoj">La plej mallongaj remizoj</h2>
  {t_remizoj}
  <p class="note">Programoj ne proponas remizon. Mallonga remizo okazas nur se ambaŭ ripetas la saman pozicion.</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-longaj">
  <h2 id="h-longaj">La plej longaj partioj</h2>
  {t_longaj}
  <p class="note">Por kompari: la plej longa turnira partio de homoj daŭris 269 movojn kaj 20 horojn (Nikolić – Arsović, <a href="https://eo.wikipedia.org/wiki/Beogrado">Beogrado</a> 1989, remizo); la plej longa partio de la homaj mondĉampionecoj — 136 movoj (Carlsen – Nepomnjaŝĉij, 2021, la 6-a partio). La programoj ludas la finalon de la partio senerare, sed ofte ankaŭ senfine: nur la regulo de 50 movoj ĉesigas ilin.</p>
  <p class="note">Kaj la plej longaj venkoj:</p>
  {t_lvenkoj}
</section>

<section class="glossary rekordoj" aria-labelledby="h-finoj">
  <h2 id="h-finoj">Programoj ne rezignas: kiel finiĝas la venkoj</h2>
  <p class="note">El {su["venkoj"]} venkoj en la Superfinaloj: {fv.get("tcec win rule", 0)} juĝis TCEC (ambaŭ programoj montris grandan avantaĝon), {su["matoj"]} finiĝis per mato sur la tabulo, {fv.get("syzygytb", 0) + fv.get("tb position", 0)} per la tabelbazo Syzygy (ĝi scias la rezulton de ĉiu pozicio kun 7 aŭ malpli da pecoj). Du partioj eĉ finiĝis pro tempo. Ĝis la 19-a sezono (2020) TCEC juĝis la venkon, kiam ambaŭ programoj montris grandan avantaĝon dum kelkaj movoj — tial ĝis la 16-a sezono neniu Superfinala partio finiĝis per mato. Ekde la 20-a sezono tiu regulo ne plu ekzistas: venkas nur mato aŭ la tabelbazo. Kaj ekde la 28-a sezono (2025) preskaŭ ĉiu venko estas mato — en la 29-a (2026) ĉiuj {D["sezonoj"][-1]["matoj"]}.</p>
  <div class="scroll">
  <table>
    {kapo([("Sezono", "n"), ("Jaro", "j"), ("Venkinto", "t"), ("Dua", "t"), ("Poentoj", "t"), ("Partioj", "n"), ("Remizoj", "n"), ("Matoj", "n")])}
    <tbody>
{nl.join(sez)}
    </tbody>
  </table>
  </div>
  <p class="note">La 3-a sezono ne havis Superfinalon. La titolon de la 10-a sezono (Houdini 6) oni poste nuligis.</p>
</section>

<section class="glossary rekordoj" aria-labelledby="h-fontoj">
  <h2 id="h-fontoj">Fontoj</h2>
  <p class="note">Partioj: <a href="https://tcec-chess.com/">TCEC</a> (<a href="https://github.com/TCEC-Chess/tcecgames">arĥivo de la PGN</a>), permesilo <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a>. Ĉiujn nombrojn ni kalkulis per programo (python-chess) el la PGN; la maton ni kontrolis sur la tabulo. Pecoj: cburnett (python-chess).</p>
</section>

<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p lang="en" class="muted">TCEC Superfinals 2011–2026: the shortest and longest games of the top chess engines, and how engine games end without resignations.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
''', encoding="utf-8")
    print(ELIGO)


if __name__ == "__main__":
    main()
