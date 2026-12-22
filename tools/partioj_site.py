"""Раздел «Partioj» сайта: комментированные партии с доской (site/public/partioj/).

Запуск (из корня проекта, после каждой правки analizo.pgn и прогона tools/analizo.py):
    .venv/bin/python -I tools/partioj_site.py

Берёт videos/*/partio-<N>.pgn (выход tools/analizo.py: комментарии, варианты, [%clk]) и пишет:
  site/public/partioj/<N>/index.html  — страница с доской (данные — в <script type="application/json">,
                                         потому что CSP сайта запрещает inline-скрипты и fetch к 'self');
  site/public/partioj/<N>/partio-<N>.pgn — тот же PGN для скачивания / импорта в студию Lichess;
  site/public/partioj/index.html      — список партий.
Просмотрщик — site/public/partioj/vidilo.js (статичный файл, без зависимостей).
Фигуры — набор cburnett из python-chess (chess.svg.PIECES; автор Colin M. L. Burnett, GPL/BSD/GFDL).
"""
import copy
import html
import json
import re
import shutil
import sys
from pathlib import Path

import chess
import chess.pgn
import chess.svg

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glosaro_ligiloj  # noqa: E402
import navo  # noqa: E402  la menuo de la retejo
import yt_tempoj  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "site" / "public"
BASE = "https://eo.chess.lipu.dev"
NAGS = {1: "!", 2: "?", 3: "!!", 4: "??", 5: "!?", 6: "?!"}
INCREMENT_FROM, INCREMENT = 41, 30           # регламент матча: +30 с с 41-го хода
NAMES = {"Sindarov, Javokhir": "Sindarov", "Gukesh D": "Gukeŝ"}  # Gukeŝ — как в роликах
SEO_NAMES = {"Sindarov, Javokhir": "Sindarov", "Gukesh D": "Gukeŝ (Gukesh)"}
EN_NAMES = {"Sindarov, Javokhir": "Sindarov", "Gukesh D": "Gukesh"}  # английская строка для поиска («Gukesh vs Sindarov»)  # <title>/description: Gukeŝ — как в роликах, Gukesh — так ищут
MONATOJ = ["januaro", "februaro", "marto", "aprilo", "majo", "junio", "julio", "aŭgusto",
           "septembro", "oktobro", "novembro", "decembro"]

# Ссылки на источники — по номеру партии
FONTOJ = {
    1: [("chess.com: raporto kaj komentoj de GM Dejan Bojkov",
         "https://www.chess.com/news/view/2026-fide-world-chess-championship-game-1"),
        ("ChessBase: raporto", "https://en.chessbase.com/post/world-championship-2026-1"),
        ("FIDE: raporto", "https://www.fide.com/salesforce-fide-world-championship-match-a-draw-in-the-opening-game/"),
        ("Lichess: la partio en la rekta elsendo (horloĝoj)",
         "https://lichess.org/broadcast/fide-world-chess-championship-2026/game-1/xLgOJ6cb/j7pdr7s2")],
    2: [("ChessBase India: la gazetara konferenco", "https://chessbase.in/news/gukesh-and-sindarov-press-conference-after-game-2"),
        ("ESPN: raporto", "https://www.espn.com/chess/story/_/id/50591889/gukesh-sindarov-live-world-chess-championship-2026-game-2-updates"),
        ("Vikipedio (angla): London System", "https://en.wikipedia.org/wiki/London_System"),
        ("Lichess: la partio en la rekta elsendo (horloĝoj)",
         "https://lichess.org/broadcast/fide-world-chess-championship-2026/game-2/L3j03TZq/p6HX9bPF")],
    7: [("FIDE: la gazetara konferenco (YouTube)", "https://youtu.be/6HNa4phTqq8"),
        ("FIDE: raporto", "https://www.fide.com/salesforce-fide-world-championship-match-2026-game-7-gukesh-recovers-with-a-confident-draw/"),
        ("chess.com: raporto", "https://www.chess.com/news/view/2026-fide-world-chess-championship-game-7"),
        ("ChessBase: raporto", "https://en.chessbase.com/post/world-championship-2026-7"),
        ("The Guardian: raporto", "https://www.theguardian.com/sport/2026/dec/02/world-chess-championship-2026-game-7-gukesh-sindarov"),
        ("The Week in Chess: raporto", "https://theweekinchess.com/twic-news-feed/gukesh-steadies-the-ship-with-a-draw-in-game-7"),
        ("The Indian Express: la gazetara konferenco", "https://indianexpress.com/article/sports/chess/gukesh-sindarov-game-7-positives-world-championship-10989335/"),
        ("Gazeta.uz: raporto (ruse)", "https://www.gazeta.uz/ru/2026/12/03/sindarov-gukesh-7/"),
        ("Vikipedio: Franca defendo", "https://eo.wikipedia.org/wiki/Franca_defendo"),
        ("Lichess: la partio en la rekta elsendo (horloĝoj)",
         "https://lichess.org/broadcast/fide-world-chess-championship-2026/game-7/OZYNuhhF/sD9adieq")],
    9: [("FIDE: la gazetara konferenco (YouTube)", "https://youtu.be/YwTBt-z5Oes"),
        ("FIDE: raporto", "https://www.fide.com/salesforce-fide-world-championship-match-2026-game-9-roller-coaster-game-ends-in-a-draw/"),
        ("chess.com: raporto", "https://www.chess.com/news/view/2026-fide-world-chess-championship-game-9"),
        ("Gazeta.uz: raporto (ruse)", "https://www.gazeta.uz/ru/2026/12/04/sindarov-gukesh-9/"),
        ("ChessBase: raporto kun la analizo de Stefan Liebig", "https://en.chessbase.com/post/world-championship-2026-9"),
        ("TWIC: raporto kaj analizo de Mark Crowther", "https://theweekinchess.com/twic-news-feed/gukesh-survives-to-fight-another-day-after-a-wild-game-9"),
        ("Dennis Monokroussos: analizo", "https://thechessmind.substack.com/p/2026-world-championship-games-7-9"),
        ("World Chess: Kramnik pri la partio", "https://worldchess.com/news/kramnik-gukesh-sindarov-world-championship-game-9-quiet-horror"),
        ("Hikaru Nakamura: video-analizo (YouTube)", "https://www.youtube.com/watch?v=-HwFe97SwOM"),
        ("Vikipedio: Moderna defendo", "https://eo.wikipedia.org/wiki/Moderna_malfermo"),
        ("Sesse: taksoj de Stockfish", "https://analysis.sesse.net/"),
        ("Lichess: la partio en la rekta elsendo (horloĝoj)",
         "https://lichess.org/broadcast/fide-world-chess-championship-2026/game-9/gBI5kKDi/ACwXN5MX")],
}

CSS_V = "20261217b"     # style.css?v= на страницах раздела
VIDILO_V = "20261217b"  # vidilo.js?v=
WD_SHORT = ["lu", "ma", "me", "ĵa", "ve", "sa", "di"]   # date.weekday(): 0 = lundo


def ld_pagxo(nomo, url):
    """JSON-LD por paĝo de la retejo (WebPage → WebSite, eldonas la kanalo ŝakludo)."""
    js = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": nomo, "url": url,
                     "inLanguage": "eo",
                     "isPartOf": {"@type": "WebSite", "name": "Ŝako en Esperanto · ŝakludo", "url": f"{BASE}/"},
                     "publisher": {"@type": "Organization", "name": "ŝakludo", "url": f"{BASE}/",
                                   "sameAs": ["https://www.youtube.com/@%C5%9Dakludo"]}},
                    ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{js}</script>'


def clean(comment):
    t = re.sub(r"\[%[^\]]*\]", "", comment or "")
    return re.sub(r"\s+", " ", t).strip()


def nodes_of(game):
    """Дерево в плоский список; индексы в порядке PGN (главное продолжение первым)."""
    out = []

    def add(node, parent_i, last_clock):
        i = len(out)
        b = node.board()
        rec = {"p": parent_i, "k": [], "f": b.fen(), "c": clean(node.comment), "m": node.is_mainline()}
        wc, bc = last_clock
        if node.parent is not None:
            pb = node.parent.board()
            rec.update(s=node.san(), n=pb.fullmove_number, w=pb.turn == chess.WHITE, u=node.move.uci(),
                       g="".join(NAGS.get(x, "") for x in sorted(node.nags)))
            clk = node.clock()
            if clk is not None:
                clk = round(clk)
                prev = wc if rec["w"] else bc
                start = 7200 if prev is None else prev
                think = start - clk + (INCREMENT if pb.fullmove_number >= INCREMENT_FROM else 0)
                if think >= 0:
                    rec["t"] = think
                wc, bc = (clk, bc) if rec["w"] else (wc, clk)
        rec["wc"], rec["bc"] = wc, bc
        out.append(rec)
        if parent_i >= 0:
            out[parent_i]["k"].append(i)
        for child in node.variations:
            add(child, i, (wc, bc))

    add(game, -1, (None, None))
    return out


def legordo(nodoj):
    """Indeksoj de la nodoj en la ordo de legado (kiel PGN kaj vidilo.js): movo, ĝiaj variantoj, la sekva movo."""
    out, stako = [], [0]
    while stako:
        i = stako.pop()
        out.append(i)
        p = nodoj[i]["p"]
        fratoj = nodoj[p]["k"] if p >= 0 else [i]
        if nodoj[i]["k"]:
            stako.append(nodoj[i]["k"][0])
        if fratoj[0] == i:
            stako.extend(reversed(fratoj[1:]))
    return out


def date_eo(d):
    y, m, dd = d.split(".")
    return f"{int(dd)}-a de {MONATOJ[int(m) - 1]} {y}"


MAX_TITLE = 61   # предел lipu-hub sites-check; Google всё равно обрезает длиннее ~60 знаков


def head(title, desc, url, extra=""):
    assert len(title) <= MAX_TITLE, f"<title> {len(title)} > {MAX_TITLE}: {title}"
    return f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="article">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">{extra}
<link rel="stylesheet" href="/style.css?v={CSS_V}">
<script defer src="/wiki.js?v=20261129a"></script>
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
</head>
<body>
<div class="wrap">
'''


FOOT = '''
<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p>Ĉi tiu retejo ekzistas ankaŭ en <a href="https://eo.wikipedia.org/wiki/Tokipono">tokipono</a>: <a href="https://tp.chess.lipu.dev/" hreflang="tok">tp.chess.lipu.dev</a>.</p>
  <p class="muted">Pecoj: Colin M. L. Burnett (GPL/BSD/GFDL), per python-chess.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
'''


def video_meta(src):
    """Ролик о партии — из youtube.md той же папки: строка «Publikigita la 25-an de novembro 2026: youtu.be/ID …
    (14:00)» и заголовок под «## Titolo». Нет строки — нет ролика (None)."""
    y = src.parent / "youtube.md"
    t = y.read_text(encoding="utf-8") if y.exists() else ""
    m = re.search(r"Publikigita la (\d+)-an de (\w+) (\d{4})[^\n]*youtu\.be/([\w-]{11})(?:[^\n]*?\((\d+):(\d\d)\))?", t)
    if not m:
        return None
    ti = re.search(r"## Titolo[^\n]*\n+([^\n]+)", t)
    return {"id": m.group(4), "title": ti.group(1).strip() if ti else "",
            "date": f"{m.group(3)}-{MONATOJ.index(m.group(2)) + 1:02}-{int(m.group(1)):02}",
            "dur": f"PT{int(m.group(5))}M{int(m.group(6))}S" if m.group(5) else None}


def video_ld(v, n, desc, url):
    """schema.org VideoObject — для видео-выдачи Google (ролик встроен в страницу)."""
    d = {"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"] or f"Partio {n}",
         "description": desc, "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['id']}/{q}.jpg" for q in ("maxresdefault", "hqdefault")],
         "uploadDate": yt_tempoj.alsxuta_tempo(v["id"], v["date"]), "embedUrl": f"https://www.youtube.com/embed/{v['id']}",
         "url": f"https://www.youtube.com/watch?v={v['id']}", "inLanguage": "eo", "isPartOf": {"@type": "WebPage", "@id": url}}
    if v["dur"]:
        d["duration"] = v["dur"]
    js = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return f'\n<script type="application/ld+json">{js}</script>'


def glosaro_en(nodoj):
    """Aldonas al nodoj «l» = [[komenco, fino, id], …]: ligiloj al /glosaro/ en la komento «c»; redonas {id: traduko}."""
    ordo = legordo(nodoj)
    tradukoj = {}
    for i, listo in zip(ordo, glosaro_ligiloj.trovi([nodoj[i]["c"] for i in ordo])):
        if listo:
            assert max(map(ord, nodoj[i]["c"])) < 0x10000, "JS kalkulas laŭ UTF-16"
            nodoj[i]["l"] = [[a, b, t] for a, b, t, _ in listo]
            tradukoj.update({t: tr for _, _, t, tr in listo})
    return tradukoj


def komento_html(nodo, tradukoj):
    """Kiel kom() en vidilo.js."""
    out, p, c = "", 0, nodo["c"]
    for a, b, t in nodo.get("l", []):
        out += (html.escape(c[p:a]) + f'<a class="glos" href="/glosaro/#{t}" title="{html.escape(tradukoj[t])}">'
                + html.escape(c[a:b]) + "</a>")
        p = b
    return out + html.escape(c[p:])


def static_moves(game, D):
    """Текст партии (ходы, варианты, комментарии) прямо в HTML — для поисковиков и без JS; vidilo.js его заменяет."""
    komentoj = iter([D["nodes"][i] for i in legordo(D["nodes"]) if D["nodes"][i]["c"]])
    g = copy.deepcopy(game)
    stack = [g]
    while stack:                                  # без [%clk]: иначе экспорт пишет «1. e4 1... e5»
        nd = stack.pop()
        nd.comment = clean(nd.comment)
        stack.extend(nd.variations)
    pgn = g.accept(chess.pgn.StringExporter(headers=False, variations=True, comments=True))
    out = []
    for i, part in enumerate(re.split(r"\{([^}]*)\}", pgn)):
        part = re.sub(r"\s+", " ", part).strip()
        if part and i % 2:
            nodo = next(komentoj)
            assert nodo["c"] == part, (nodo["c"], part)
            out.append(f'<p class="km">{komento_html(nodo, D.get("glosaro", {}))}</p>')
        elif part:
            out.append(f'<p class="mvl">{html.escape(part)}</p>')
    return "".join(out)


def datumoj(game, glosaro=False):
    """Данные для vidilo.js: на странице партии — внутри HTML, для главной — partioj/N/datumoj.json.

    glosaro=True (только eo-сайт) — ссылки на /glosaro/ в комментариях; tools/musi_site.py зовёт без них."""
    h = game.headers
    D = {"w": NAMES.get(h["White"], h["White"]), "b": NAMES.get(h["Black"], h["Black"]),
            "result": h["Result"].replace("1/2", "½"), "nodes": nodes_of(game),
         "pieces": list(chess.svg.PIECES.values())}
    if glosaro:
        D["glosaro"] = glosaro_en(D["nodes"])
    return D


def tp_ligilo(n):
    """La sama partio ĉe tp.chess.lipu.dev (tools/musi_site.py), se ĝi jam ekzistas."""
    if not (ROOT / "site-tp" / "public" / "musi" / str(n) / "index.html").exists():
        return ""
    return (f'\n<p class="note">La sama partio kun mallongaj komentoj en tokipono: '
            f'<a href="https://tp.chess.lipu.dev/musi/{n}/" hreflang="tok" lang="tok">musi nanpa {n}</a>.</p>')


def game_page(n, game, pgn_name, v=None):
    h = game.headers
    w, b = NAMES.get(h["White"], h["White"]), NAMES.get(h["Black"], h["Black"])
    res = h["Result"].replace("1/2", "½")
    sw, sb = SEO_NAMES.get(h["White"], w), SEO_NAMES.get(h["Black"], b)
    vid = v["id"] if v else None
    ew, eb = EN_NAMES.get(h["White"], w), EN_NAMES.get(h["Black"], b)
    # без результата: ссылка идёт из описания ролика. Английский хвост — для запросов «esperanto chess analysis»,
    # «world chess championship esperanto», «Gukesh vs Sindarov game N».
    # как на tp-сайте («musi nanpa N: … · Game N in Toki Pona»): «Mondĉampioneco 2026» и «analysis» — в description
    title = f"Partio {n}: {sw} – {sb} · Game {n} in Esperanto"
    desc = (f"Partio {n} de la matĉo por la mondĉampioneco pri ŝako 2026, {sw} – {sb}, komentita esperante: "
            + ("video-analizo, " if vid else "") + "tabulo, variantoj, horloĝoj. "
            + f"World Chess Championship 2026, game {n}: {ew} vs {eb} — chess analysis "
            + ("and video commentary " if vid else "") + "in Esperanto.")
    en = (f"World Chess Championship 2026, game {n}: {ew} vs {eb}. Annotated game with chess analysis in Esperanto"
          + (" and a video commentary (English subtitles)." if vid else "."))
    url = f"{BASE}/partioj/{n}/"
    D = datumoj(game, glosaro=True)
    blob = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    fontoj = "".join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for t, u in FONTOJ.get(n, []))
    video = "" if not vid else f'''
<section class="video" aria-labelledby="video-title">
  <h2 id="video-title">Video-analizo</h2>
  <div class="video-kadro"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="Video-analizo de la partio {n} (YouTube)"
    loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
  <p class="note"><a href="https://youtu.be/{vid}">Spekti en YouTube</a> · subtekstoj en Esperanto kaj la angla</p>
</section>
'''
    return head(title, desc, url, video_ld(v, n, desc, url) if v else "") + f'''
<header class="top">
  {navo.html(f'/partioj/{n}/')}
  <p class="kicker"><a href="/partioj/">Partioj</a> · {date_eo(h["Date"])}</p>
  <h1>Partio {n}: {w} – {b}, {res}</h1>
  <p class="sub">Blanke: {w} ({h.get("WhiteElo", "")}), nigre: {b} ({h.get("BlackElo", "")}). Komentoj esperante, kun la ĉefaj variantoj kaj la tempoj sur la horloĝoj.</p>
  <p class="sub en" lang="en">{html.escape(en)}</p>
</header>
{video}
<section class="vidilo" aria-label="Komentita partio">
  <div class="v-tabulo" id="vt">
    <p class="v-ludanto" id="pb">{b} <span class="hor" id="hb">–</span></p>
    <svg id="tabulo" class="tabulo" viewBox="0 0 360 360" role="img" aria-label="Ŝaktabulo"></svg>
    <p class="v-ludanto" id="pw">{w} <span class="hor" id="hw">–</span></p>
    <div class="v-btn" role="group" aria-label="Movoj">
      <button type="button" id="b-komenco" title="Al la komenco (Home)" aria-label="Al la komenco">⏮</button>
      <button type="button" id="b-antaua" title="Antaŭa movo (←)" aria-label="Antaŭa movo">◀</button>
      <button type="button" id="b-sekva" title="Sekva movo (→)" aria-label="Sekva movo">▶</button>
      <button type="button" id="b-fino" title="Al la fino (End)" aria-label="Al la fino">⏭</button>
      <button type="button" id="b-turni" title="Turni la tabulon" aria-label="Turni la tabulon">⇅</button>
    </div>
    <div class="v-stato">
      <p><b id="nuna">Komenca pozicio</b> <span class="muted" id="pensis"></span></p>
      <p class="km-nuna" id="komento" aria-live="polite"></p>
    </div>
  </div>
  <div class="v-movoj" id="movoj">{static_moves(game, D)}</div>
</section>
<p class="note">Horloĝoj: la restanta tempo post la movo, laŭ la rekta elsendo ĉe Lichess; en variantoj — la horloĝoj de la partio (grize). Klavoj: ← → Home End.</p>
<p class="note"><a href="{pgn_name}" download>Elŝuti la PGN</a> (por Lichess, ChessBase k. a.)</p>{tp_ligilo(n)}

<section class="fontoj" aria-labelledby="fontoj-title">
  <h2 id="fontoj-title">Fontoj</h2>
  <ul>{fontoj}</ul>
  <p class="note">La variantoj venas el la fontoj (kun indiko) kaj estas kontrolitaj per la nuba analizo de Lichess; kie la komputilo ne konsentas, ni tion skribas.</p>
</section>

<script type="application/json" id="partio-datumoj">{blob}</script>
<script defer src="/partioj/vidilo.js?v={VIDILO_V}"></script>
''' + FOOT


def index_page(items):
    """La paĝo de la matĉo 2026 (ekde 14.12.2026 — /partioj/, la ĉefpaĝo estas portalo).

    Ŝablono: tools/partioj_matcxo.html. La tabelo de partioj estas jam en la HTML (por serĉiloj kaj sen JS);
    /app.js poste anstataŭigas ĝin per la interaga (butonoj por la tabulo, loka horo).
    """
    import datetime
    vicoj, antaua = [], None
    for n, w, b, res, d, v, iso in sorted(items):
        tago = datetime.date.fromisoformat(iso.replace(".", "-"))
        if antaua and (tago - antaua).days > 1:
            vicoj.append(f'<tr class="rest"><td colspan="5">ripoztago{"j" if (tago - antaua).days > 2 else ""}</td></tr>')
        antaua = tago
        r = res.replace("-", "–")
        ligiloj = f' <a class="kom" href="/partioj/{n}/">komentoj →</a>' + (
            f' <a class="kom" href="https://youtu.be/{v}">▶ video</a>' if v else "")
        vicoj.append(f'<tr><td>{n}</td><td>{WD_SHORT[tago.weekday()]} {tago.day}.{tago.month:02d}</td><td>15:00</td>'
                     f'<td><a href="/partioj/{n}/">{w} – {b}</a></td><td class="res">{r}{ligiloj}</td></tr>')
    s = (ROOT / "tools" / "partioj_matcxo.html").read_text(encoding="utf-8")
    for k, val in {"{{NAV}}": navo.html("/partioj/"), "{{CSS_V}}": CSS_V, "{{VIDILO_V}}": VIDILO_V,
                   "{{VICOJ}}": "".join("\n        " + x for x in vicoj),
                   "{{LD}}": ld_pagxo("Ŝaka mondĉampioneco Gukesh–Sindarov 2026: ĉiuj partioj", f"{BASE}/partioj/")}.items():
        assert s.count(k) == 1, k
        s = s.replace(k, val)
    return s


def main():
    items = []
    for src in sorted(ROOT.glob("videos/[0-9]*-partio-*/partio-*.pgn")):
        n = int(re.search(r"partio-(\d+)\.pgn$", src.name).group(1))
        with open(src, encoding="utf-8") as f:
            game = chess.pgn.read_game(f)
        d = PUBLIC / "partioj" / str(n)
        d.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, d / src.name)
        v = video_meta(src)
        vid = v["id"] if v else None
        (d / "index.html").write_text(game_page(n, game, src.name, v), encoding="utf-8")
        (d / "datumoj.json").write_text(json.dumps(datumoj(game, glosaro=True), ensure_ascii=False, separators=(",", ":")),
                                        encoding="utf-8")  # для главной: доска с комментариями вместо Lichess
        h = game.headers
        items.append((n, NAMES.get(h["White"], h["White"]), NAMES.get(h["Black"], h["Black"]),
                      h["Result"].replace("1/2", "½"), date_eo(h["Date"]), vid, h["Date"]))
        print(f"preta: {d / 'index.html'}")
    (PUBLIC / "partioj" / "index.html").write_text(index_page(items), encoding="utf-8")
    (PUBLIC / "partioj" / "listo.json").write_text(json.dumps(sorted(i[0] for i in items)), encoding="utf-8")  # для главной: «komentoj →»
    (PUBLIC / "partioj" / "videoj.json").write_text(json.dumps({i[0]: i[5] for i in items if i[5]}), encoding="utf-8")  # «▶ video»
    print(f"preta: {PUBLIC / 'partioj' / 'index.html'} ({len(items)} partio(j))")


if __name__ == "__main__":
    sys.exit(main())
