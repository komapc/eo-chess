"""tp.chess.lipu.dev: musi kepeken toki pona (site-tp/public/musi/).

Запуск (из корня проекта, после tools/analizo.py и правки videos/*/tp.txt):
    .venv/bin/python -I tools/musi_site.py

Берёт videos/*/partio-<N>.pgn (часы [%clk], варианты, NAG) и videos/*/tp.txt — короткие комментарии
на toki pona, строка «13. Ne4 | toki», «13... Bd7 | toki», «0 | toki» (вступление), # — комментарий.
Эсперантский текст из PGN убирается целиком; ход ищется сначала в главной линии, потом в вариантах
(должен найтись ровно один, иначе ошибка). Пишет:
  site-tp/public/musi/<N>/index.html, musi-<N>.pgn, site-tp/public/musi/index.html, listo.json,
  site-tp/public/musi/vidilo.js (копия site/public/partioj/vidilo.js с подписями на toki pona).
Функции дерева/ходов — из tools/partioj_site.py (не правим его: им пользуется eo-сайт).
"""
import html
import json
import re
import sys
from pathlib import Path

import chess
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partioj_site as P  # noqa: E402

ROOT = P.ROOT
PUBLIC = ROOT / "site-tp" / "public"
BASE = "https://tp.chess.lipu.dev"
LD_MUSI = ('<script type="application/ld+json">'
           '{"@context":"https://schema.org","@type":"WebPage","name":"musi ale: jan Kukesi – jan Sintalo 2026","url":"https://tp.chess.lipu.dev/musi/","inLanguage":"tok","isPartOf":{"@type":"WebSite","name":"musi pi jan lawa moli · toki pona","url":"https://tp.chess.lipu.dev/"},"publisher":{"@type":"Organization","name":"musi pi jan lawa moli","url":"https://tp.chess.lipu.dev/","sameAs":["https://www.youtube.com/@musi-pi-jan-lawa-moli"]}}</script>')  # JSON-LD por /musi/
NAMES = {"Sindarov, Javokhir": "jan Sintalo", "Gukesh D": "jan Kukesi"}
TAG = re.compile(r"\[%[^\]]*\]")
VIDILO_TP = [("'Komenca pozicio'", "'open musi'"),
             ("`Pozicio post ${label(node)}`", "`supa musi: ${label(node)}`"),
             ("' (varianto)'", "' (nasin ante)'"),
             ("`Pripensado: ${hms(n.t)}`", "`toki insa: ${hms(n.t)}`")]
WIKI = "https://tok.wikipedia.org/wiki/"


def nodes(game):
    out, stack = [], [game]
    while stack:
        nd = stack.pop()
        out.append(nd)
        stack.extend(reversed(nd.variations))
    return out


def label(node):
    pb = node.parent.board()
    return f"{pb.fullmove_number}{'.' if pb.turn == chess.WHITE else '...'} {node.san()}"


def norm(s):
    return re.sub(r"[+#!?]+$", "", re.sub(r"\s+", " ", s.strip()))


def apply_tp(game, path):
    """Убрать эсперанто (оставив [%clk]) и вписать комментарии из tp.txt."""
    for nd in nodes(game):
        nd.comment = " ".join(TAG.findall(nd.comment or ""))
        nd.starting_comment = ""
    game.comment = ""
    by = {}
    for nd in nodes(game)[1:]:
        by.setdefault(norm(label(nd)), []).append(nd)
    errors = []
    for ln, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        where, _, text = (x.strip() for x in line.partition("|"))
        if where == "0":
            game.comment = text
            continue
        cands = by.get(norm(where), [])
        main = [c for c in cands if c.is_mainline()]
        hit = main if main else cands
        if len(hit) != 1:
            errors.append(f"{path.name}:{ln}: «{where}» — {len(hit)} trafoj")
            continue
        hit[0].comment = f"{text} {hit[0].comment}".strip()
    if errors:
        sys.exit("\n".join(errors))


def head(title, desc, url):
    return f'''<!doctype html>
<html lang="tok">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="article">
<meta property="og:site_name" content="musi pi jan lawa moli · lipu.dev">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css?v=20261214a">
<script defer src="/wiki.js?v=20261129a"></script>
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-FJK1YTK2XB" data-notice="off" data-accent="var(--accent)" data-msg="lipu ni li kepeken ilo Google Analytics (kuki) la, mi sona e nanpa pi jan lukin."></script>
</head>
<body>
<div class="wrap">
'''


# ŝaltilo EO|TP kiel en tools/navo.py: EO kondukas al la sama paĝo en eo.chess.lipu.dev
NAV = ('<nav class="nav" aria-label="lipu"><a href="/">utala</a><a href="/musi/"{cur}>musi</a>'
       '<span class="lingvoj" aria-label="toki"><a href="https://eo.chess.lipu.dev{eo}" hreflang="eo" lang="eo" '
       'title="Esperanto">EO</a><span class="nun" lang="tok" title="toki pona">TP</span></span></nav>')
FOOT = '''
<footer>
  <p>lipu ni li lipu lawa ala. lipu ni li lon <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p>lipu ni li lon <a href="https://tok.wikipedia.org/wiki/toki_Epelanto">toki Epelanto</a> kin: <a href="https://eo.chess.lipu.dev/" hreflang="eo">eo.chess.lipu.dev</a>.</p>
  <p class="muted">sitelen pi ijo musi: Colin M. L. Burnett (GPL/BSD/GFDL), kepeken python-chess.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>kuki</a></p>
</footer>

</div>
</body>
</html>
'''


def date_tp(d):  # "2026.11.24" -> "24.11.2026"
    y, m, dd = d.split(".")
    return f"{int(dd)}.{m}.{y}"


def game_page(n, game, pgn_name):
    h = game.headers
    w, b = NAMES.get(h["White"], h["White"]), NAMES.get(h["Black"], h["Black"])
    res = h["Result"].replace("1/2", "½")
    url = f"{BASE}/musi/{n}/"
    data = P.datumoj(game)
    data.update(w=w, b=b)
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = f"musi nanpa {n}: {w} – {b} · Game {n} in Toki Pona"
    desc = (f"musi nanpa {n} lon utala pi jan nanpa wan 2026: {w} – {b}, {res}. toki pona lon tawa. "
            f"World Chess Championship 2026, game {n}: annotated in Toki Pona.")
    return head(title, desc, url) + f'''
<header class="top">
  {NAV.format(cur=' aria-current="page"', eo=f'/partioj/{n}/')}
  <p class="kicker"><a href="/musi/">musi</a> · {date_tp(h["Date"])}</p>
  <h1>musi nanpa {n}: {w} – {b}, {res}</h1>
  <p class="sub">walo: {w} ({h.get("WhiteElo", "")}). pimeja: {b} ({h.get("BlackElo", "")}). toki pona lon tawa, en nasin ante, en tenpo.</p>
  <p class="sub en" lang="en">World Chess Championship 2026, game {n}: annotated in Toki Pona.</p>
</header>

<section class="vidilo" aria-label="musi">
  <div class="v-tabulo" id="vt">
    <p class="v-ludanto" id="pb">{b} <span class="hor" id="hb">–</span></p>
    <svg id="tabulo" class="tabulo" viewBox="0 0 360 360" role="img" aria-label="supa musi"></svg>
    <p class="v-ludanto" id="pw">{w} <span class="hor" id="hw">–</span></p>
    <div class="v-btn" role="group" aria-label="tawa">
      <button type="button" id="b-komenco" title="open (Home)" aria-label="open">⏮</button>
      <button type="button" id="b-antaua" title="tawa pini (←)" aria-label="tawa pini">◀</button>
      <button type="button" id="b-sekva" title="tawa kama (→)" aria-label="tawa kama">▶</button>
      <button type="button" id="b-fino" title="pini (End)" aria-label="pini">⏭</button>
      <button type="button" id="b-turni" title="o sike e supa" aria-label="o sike e supa">⇅</button>
    </div>
    <div class="v-stato">
      <p><b id="nuna">open musi</b> <span class="muted" id="pensis"></span></p>
      <p class="km-nuna" id="komento" aria-live="polite"></p>
    </div>
  </div>
  <div class="v-movoj" id="movoj">{P.static_moves(game, data)}</div>
</section>
<p class="note">tenpo: tenpo awen lon ilo tenpo, tan <a href="https://lichess.org/broadcast/fide-world-chess-championship-2026/qfkdt8mn">Lichess</a>. nasin ante li kule pimeja lili. nena: ← → Home End.</p>
<p class="note"><a href="{pgn_name}" download>o kama jo e PGN</a> (tawa Lichess, ChessBase…)</p>
<p class="note">sona li tan <a href="https://eo.chess.lipu.dev/partioj/{n}/" hreflang="eo">lipu pi toki Epelanto</a> (lipu ni li jo e toki mute e lipu sona). ilo nanpa pi Lichess li lukin e nasin ante ale. sona mute: <a href="{WIKI}musi_pi_jan_lawa_moli">musi pi jan lawa moli</a>.</p>

<script type="application/json" id="partio-datumoj">{blob}</script>
<script defer src="/musi/vidilo.js?v=20261129a"></script>
''' + FOOT


def index_page(items):
    lis = "".join(f'<li><a href="/musi/{n}/">musi nanpa {n}: {w} – {b}</a> '
                  f'<span class="muted">· {res} · {d}</span></li>' for n, w, b, res, d, _ in items)
    return head("musi ale: jan Kukesi – jan Sintalo 2026 · Games in Toki Pona",
                "musi ale lon utala pi jan nanpa wan 2026 (jan Kukesi – jan Sintalo) kepeken toki pona. "
                "World Chess Championship 2026, Gukesh vs Sindarov: annotated games in Toki Pona.",
                f"{BASE}/musi/").replace("</head>", LD_MUSI + "\n</head>", 1) + f'''
<header class="top">
  {NAV.format(cur=' aria-current="page"', eo='/partioj/')}
  <p class="kicker"><a href="https://www.youtube.com/@musi-pi-jan-lawa-moli">musi pi jan lawa moli</a> · <a href="{WIKI}toki_pona">toki pona</a></p>
  <h1>musi ale</h1>
  <p class="sub">musi ale pi jan Kukesi en jan Sintalo, kepeken toki pona lili lon tawa.</p>
  <p class="sub en" lang="en">World Chess Championship 2026, Gukesh vs Sindarov: every game with short comments in Toki Pona.</p>
</header>

<section class="partioj">
  <ul class="p-listo">{lis}</ul>
</section>
''' + FOOT


def day_of(*paths):
    import datetime
    return max(datetime.date.fromtimestamp(p.stat().st_mtime) for p in paths).isoformat()


def main():
    items = []
    for src in sorted(ROOT.glob("videos/[0-9]*-partio-*/partio-*.pgn")):
        tp = src.parent / "tp.txt"
        if not tp.exists():
            continue
        n = int(re.search(r"partio-(\d+)\.pgn$", src.name).group(1))
        with open(src, encoding="utf-8") as f:
            game = chess.pgn.read_game(f)
        apply_tp(game, tp)
        game.headers["Annotator"] = "musi pi jan lawa moli (tp.chess.lipu.dev)"
        game.headers["Site"] = "Cologny, ma tomo Sene, ma Suwasi"
        d = PUBLIC / "musi" / str(n)
        d.mkdir(parents=True, exist_ok=True)
        name = f"musi-{n}.pgn"
        (d / name).write_text(str(game) + "\n", encoding="utf-8")
        (d / "index.html").write_text(game_page(n, game, name), encoding="utf-8")
        h = game.headers
        items.append((n, NAMES.get(h["White"], h["White"]), NAMES.get(h["Black"], h["Black"]),
                      h["Result"].replace("1/2", "½"), date_tp(h["Date"]), day_of(tp, src)))
        print(f"pona: {d / 'index.html'}")
    (PUBLIC / "musi" / "index.html").write_text(index_page(items), encoding="utf-8")
    (PUBLIC / "musi" / "listo.json").write_text(json.dumps(sorted(i[0] for i in items)), encoding="utf-8")
    js = (ROOT / "site" / "public" / "partioj" / "vidilo.js").read_text(encoding="utf-8")
    for a, b in VIDILO_TP:
        if a not in js:
            sys.exit(f"vidilo.js: «{a}» mankas")
        js = js.replace(a, b)
    (PUBLIC / "musi" / "vidilo.js").write_text(js, encoding="utf-8")
    # sitemap.xml: / kaj /musi/ (lastmod = la plej nova musi), /musi/N/ (lastmod = dato de la PGN-dosiero)
    import datetime
    day = lambda p: datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
    urls = [(f"{BASE}/", day(PUBLIC / "index.html")), (f"{BASE}/musi/", max(i[5] for i in items))]
    urls += [(f"{BASE}/musi/{i[0]}/", i[5]) for i in items]
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n",
        encoding="utf-8")
    print(f"pona: {PUBLIC / 'musi' / 'index.html'} ({len(items)}), sitemap.xml ({len(urls)})")


if __name__ == "__main__":
    sys.exit(main())
