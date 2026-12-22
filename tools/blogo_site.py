"""Blogo de eo.chess.lipu.dev: blogo/AAAA-MM-TT-nomo.md → https://eo.chess.lipu.dev/blogo/nomo/

    .venv/bin/python -I tools/blogo_site.py                      # publikigitaj afiŝoj → site/public
    .venv/bin/python -I tools/blogo_site.py --malnetoj --celo DIR  # antaŭrigardo kun malnetoj (ne en site/public!)
    --fonto DIR  — alia fonta dosierujo (defaŭlte blogo/)

Kion ĝi faras (vidu blogo/README.md):
  /blogo/index.html, /blogo/<nomo>/index.html (+ og.png, diagramo-N.svg, la dosieroj el blogo/AAAA-MM-TT-nomo/),
  /blogo/atom.xml; la bloko inter <!-- blogo:komenco --> kaj <!-- blogo:fino --> sur la ĉefpaĝo; la eroj inter
  <!-- blogo --> kaj <!-- /blogo --> en sitemap.xml; la menuo de ĉiuj paĝoj (navo.apliki).
  Sen publikigitaj afiŝoj: /blogo/ ne ekzistas, kaj la menuo, ĉefpaĝo kaj sitemap ne mencias ĝin.
Datoj — nur el la dosiernomo kaj «ĝisdatigita:», neniam el mtime: dua lanĉo ne ŝanĝas ion.
Malnetoj (malneto: jes) neniam iras en site/public: wrangler deploy alŝutas la tutan dosierujon.
"""
import argparse
import html
import importlib.util
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import chess
import chess.svg
from markdown_it import MarkdownIt
from markdown_it.token import Token

sys.path.insert(0, str(Path(__file__).resolve().parent))
import navo  # noqa: E402  la menuo de la retejo
import yt_tempoj  # noqa: E402

BASE = "https://eo.chess.lipu.dev"
CSS_V = "20261219a"
MONATOJ = ["januaro", "februaro", "marto", "aprilo", "majo", "junio", "julio", "aŭgusto",
           "septembro", "oktobro", "novembro", "decembro"]
SPECOJ = {"artikolo": "Artikolo", "prelego": "Prelego"}
ENIGMO_SKRIPTO = '<script src="/enigmo.js?v=2" defer></script>\n'     # site/public/enigmo.js, por ```fen kun «solvo:»
SXLOSILOJ = {"titolo","priskribo", "speco", "video", "gxisdatigita", "malneto", "fen"}
NOMO_RE = re.compile(r"(\d{4}-\d{2}-\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md")
BLOGO_NOMO = "Blogo · Ŝako en Esperanto"
# la longaj tekstoj de la retejo, kiuj ne estas afiŝoj: ili aperas en /blogo/ (sekcio «Artikoloj»),
# kaj en la menuo ilia sekcio estas «Blogo» (tools/navo.py)
ARTIKOLOJ = [
    ("/mallongaj/", "La plej mallongaj partioj de la mondĉampionecoj",
     "La plej mallongaj venkoj kaj remisoj en la matĉoj por la titolo de 1886 ĝis 2026 — kaj la partioj sen eĉ unu movo."),
    ("/tcec/", "TCEC: rekordoj de la ŝakprogramoj",
     "Ĉiuj Superfinaloj 2011–2026: la plej mallongaj kaj la plej longaj partioj. Programoj ne rezignas — kiel do finiĝas iliaj partioj?"),
    ("/tekstoj/", "Tekstoj de la videoj", "La plenaj tekstoj de niaj videoj esperante, kun la bildoj el ili."),
]
BLOGO_PRISKRIBO = ("Ĉiusemajne nova afiŝo pri ŝako esperante: partioj, ideoj, historio kaj novaĵoj "
                   "el la ŝaka mondo. Iuj afiŝoj estas prelegoj kun video.")
TABULO_KOLOROJ = {"square light": "#EEEED2", "square dark": "#769656", "margin": "#101613", "coord": "#A0B0A7"}
EKSTERA_KAPO = ('<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" '
                'data-accent="var(--accent)"></script>')


def eraro(dosiero, msg):
    raise SystemExit(f"{dosiero}: {msg}")


def dato_eo(d):
    return f"{d.day}-a de {MONATOJ[d.month - 1]} {d.year}"


def tempo(d, klaso=""):
    k = f' class="{klaso}"' if klaso else ""
    return f'<time datetime="{d.isoformat()}"{k}>{dato_eo(d)}</time>'


# ---------- legado ----------

def legi(fonto, kun_malnetoj):
    afisxoj = []
    for p in sorted(fonto.glob("[0-9]*.md")):
        m = NOMO_RE.fullmatch(p.name)
        if not m:
            eraro(p, "la nomo estu AAAA-MM-TT-nomo.md (minuskloj, ciferoj, streketoj)")
        try:
            k, korpo = navo.kapo(p.read_text(encoding="utf-8"))
        except ValueError as e:
            eraro(p, e)
        nekonataj = set(k) - SXLOSILOJ
        if nekonataj:
            eraro(p, f"nekonataj ŝlosiloj: {', '.join(sorted(nekonataj))} (eblaj: {', '.join(sorted(SXLOSILOJ))})")
        if navo.malneto(k) and not kun_malnetoj:
            continue
        for s in ("titolo", "priskribo"):
            if not k.get(s):
                eraro(p, f"mankas «{s}:»")
        speco = k.get("speco", "artikolo")
        if speco not in SPECOJ:
            eraro(p, f"speco: {speco}? (eblaj: {', '.join(SPECOJ)})")
        video = k.get("video", "")
        if video and not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
            eraro(p, "video: nur la 11-signa identigilo de YouTube (el youtu.be/…)")
        d = date.fromisoformat(m.group(1))
        g = date.fromisoformat(k["gxisdatigita"]) if k.get("gxisdatigita") else d
        if g < d:
            eraro(p, "gxisdatigita estas antaŭ la dato de la afiŝo")
        if k.get("fen"):
            try:
                chess.Board(k["fen"])
            except ValueError:
                eraro(p, f"fen: nevalida pozicio {k['fen']!r}")
        afisxoj.append({"dosiero": p, "nomo": m.group(2), "dato": d, "gxisdatigita": g, "titolo": k["titolo"],
                        "priskribo": k["priskribo"], "speco": speco, "video": video, "fen": k.get("fen", ""),
                        "malneto": navo.malneto(k), "korpo": korpo,
                        "aldonoj": p.with_suffix("") if p.with_suffix("").is_dir() else None,
                        "url": f"{BASE}/blogo/{m.group(2)}/"})
    nomoj = [a["nomo"] for a in afisxoj]
    if len(nomoj) != len(set(nomoj)):
        raise SystemExit(f"du afiŝoj kun la sama nomo: {sorted(n for n in nomoj if nomoj.count(n) > 1)}")
    afisxoj.sort(key=lambda a: (a["dato"], a["nomo"]), reverse=True)    # plej nova unue
    return afisxoj


# ---------- markdown ----------

def diagramo(enhavo, opcioj, env):
    """```fen [nigre]
    <FEN>
    sagoj: e2e4 g1f3        (nedeviga)
    Subskribo …             (nedeviga, ankaŭ alt-teksto)
    ```"""
    linioj = [li.strip() for li in enhavo.strip().splitlines() if li.strip()]
    if not linioj:
        eraro(env["dosiero"], "malplena ```fen bloko")
    try:
        tabulo = chess.Board(linioj[0]) if " " in linioj[0] else chess.Board(f"{linioj[0]} w - - 0 1")
    except ValueError:
        eraro(env["dosiero"], f"nevalida FEN: {linioj[0]!r}")
    sagoj, subskribo, enigmo = [], [], None
    for li in linioj[1:]:
        if li.startswith("solvo:"):
            enigmo = solvo(tabulo, li[6:], env)
        elif li.startswith("sagoj:"):
            for s in li[6:].split():
                if not re.fullmatch(r"[a-h][1-8][a-h][1-8]", s):
                    eraro(env["dosiero"], f"sago {s!r}: skribu kiel e2e4")
                sagoj.append(chess.svg.Arrow(chess.parse_square(s[:2]), chess.parse_square(s[2:]), color="#e8a33dcc"))
        else:
            subskribo.append(li)
    svg = chess.svg.board(tabulo, size=360, coordinates=True, arrows=sagoj, colors=TABULO_KOLOROJ,
                          orientation=chess.BLACK if "nigre" in opcioj else chess.WHITE)
    env["diagramoj"].append(svg)
    env.setdefault("unua_fen", tabulo.fen())
    n = len(env["diagramoj"])
    teksto = " ".join(subskribo)
    alt = html.escape(teksto or f"Ŝaka diagramo {n}", quote=True)
    cap = f"<figcaption>{html.escape(teksto)}</figcaption>" if teksto else ""
    atributoj = 'class="diagramo"'
    if enigmo:      # site/public/enigmo.js faras el la bildo tabulon por solvi; sen JS kaj en Atom restas la bildo
        datumoj = html.escape(json.dumps(enigmo, separators=(",", ":")), quote=True)
        atributoj = f'class="diagramo enigmo" data-enigmo="{datumoj}"'
        env["enigmoj"] = env.get("enigmoj", 0) + 1
        env.setdefault("enigmo_tabuloj", []).append((tabulo.copy(stack=False), [p["u"] for p in enigmo["p"]]))
    return (f'<figure {atributoj}><img src="diagramo-{n}.svg" width="360" height="360" alt="{alt}" '
            f'loading="lazy">{cap}</figure>\n')


def solvo(tabulo, teksto, env):
    """«solvo: 40… exd3+ 41. Kg1 Rg2+» — la movoj de la solvanto kaj la respondoj (la leganto movas por la flanko,
    kiu movas en la FEN). La lasta movo povas havi alternativojn: «Rg2+/Qxe3». Por enigmo.js: ĉiu movo kiel UCI kun
    la FEN poste, kaj ĉe la movoj de la solvanto ĉiuj laŭleĝaj movoj (por ne akcepti nelaŭleĝajn)."""
    movoj = [re.sub(r"[!?]+", "", re.sub(r"^\d+(?:\.\.\.|\.|…)", "", m)) for m in teksto.split()]
    movoj = [m for m in movoj if m]
    # enigmo.js prenas la bildojn de la pecoj el diagramo-N.svg, kiu havas nur la pecojn de la komenca pozicio
    komencaj = {(p.color, p.piece_type) for p in tabulo.piece_map().values()}
    if not movoj or len(movoj) % 2 == 0:
        eraro(env["dosiero"], f"solvo: {teksto.strip()!r} — la lasta movo estu de la solvanto (nepara nombro da movoj)")
    b = tabulo.copy(stack=False)
    pasxoj = []
    for i, m in enumerate(movoj):
        variantoj = m.split("/")
        if len(variantoj) > 1 and i != len(movoj) - 1:
            eraro(env["dosiero"], f"solvo: alternativoj ({m}) nur ĉe la lasta movo")
        try:
            uci = [b.parse_san(v).uci() for v in variantoj]
        except ValueError:
            eraro(env["dosiero"], f"solvo: nelaŭleĝa movo {m!r} en {b.fen()}")
        promocio = chess.Move.from_uci(uci[0]).promotion
        if promocio and (b.turn, promocio) not in komencaj:
            eraro(env["dosiero"], f"solvo: {m} — promocio al peco, kiun la komenca pozicio ne havas (enigmo.js ne "
                                  "povas ĝin desegni)")
        p = {"u": uci[0]}
        if i % 2 == 0:
            p["l"] = sorted(mv.uci() for mv in b.legal_moves)
        if uci[1:]:
            p["a"] = uci[1:]
        b.push_uci(uci[0])
        p["f"] = b.board_fen()
        pasxoj.append(p)
    return {"f": tabulo.board_fen(), "k": "w" if tabulo.turn == chess.WHITE else "b", "p": pasxoj}


SAN = r"(?:O-O-O|O-O|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|[a-h]x[a-h][1-8](?:=[QRBN])?|[a-h][1-8](?:=[QRBN])?)[+#]?[!?]*"
MOVO_RE = re.compile(rf"(?<![\w/.…])(?:(\d+)\s*(\.\.\.|…|\.)\s*)?({SAN})(?![\w/])")


def ligi_movojn(h, env):
    """En la «Respondo» (<details>) post ĉiu enigmo la movoj iĝas <span class="movo">: enigmo.js montras
    la pozicion post la movo sur la tabulo de la enigmo. Ligiĝas nur ĉenoj, kiuj komenciĝas per numero
    («32. Qxe5 Qxd1+»); nuda «e7» (kampo) restas teksto. Nova ĉeno: unue la linio de «solvo:», poste la
    antaŭaj ĉenoj (la plej nova unue). Kio ne estas laŭleĝa aŭ ne desegnebla, restas simpla teksto."""
    datumoj = env.get("enigmo_tabuloj", [])
    if not datumoj:
        return h
    eroj, pos, n = [], 0, 0
    for m in re.finditer(r'<figure class="diagramo enigmo"', h):
        if m.start() < pos or n >= len(datumoj):
            continue
        tabulo, solvo_uci = datumoj[n]
        n += 1
        d = h.find("<details>", m.end())
        if d < 0:
            continue
        inter = h[m.end():d]
        if re.search(r"<h[1-6]\b|<figure class=\"diagramo enigmo\"", inter):
            continue
        f = h.find("</details>", d)
        eroj.append(h[pos:d])
        eroj.append(_ligi_respondon(h[d:f], tabulo, solvo_uci, env, n))
        pos = f
    eroj.append(h[pos:])
    return "".join(eroj)


def _ply(b):
    return (b.fullmove_number - 1) * 2 + (0 if b.turn == chess.WHITE else 1)


def _ligi_respondon(respondo, tabulo, solvo_uci, env, n):
    komencaj = {(p.color, p.piece_type) for p in tabulo.piece_map().values()}
    b = tabulo.copy(stack=False)
    linio = {_ply(b): b.copy(stack=False)}       # ply → pozicio antaŭ la movo
    solvo_movoj = {}
    for u in solvo_uci:
        solvo_movoj[_ply(b)] = chess.Move.from_uci(u)
        b.push_uci(u)
        linio[_ply(b)] = b.copy(stack=False)
    cxenoj = [linio]
    ligitaj, ne = [], []

    def movo(b, san):
        san = re.sub(r"[!?]+$", "", san)
        try:
            return b.parse_san(san)
        except chess.AmbiguousMoveError:      # «Rxe5» kun du turoj: la movo de la solvo, se ĝi taŭgas
            sm = solvo_movoj.get(_ply(b))
            if sm and b.fen() == linio.get(_ply(b), chess.Board()).fen() and \
                    re.sub(r"^([KQRBN])[a-h]?[1-8]?", r"\1", b.san(sm)) == san:
                return sm
        except ValueError:
            pass
        return None

    def desegnebla(b, mv):
        return not mv.promotion or (b.turn, mv.promotion) in komencaj

    nuna, nuna_linio = None, None
    rezulto, profundo = [], 0
    for parto in re.split(r"(<[^>]+>)", respondo):
        if parto.startswith("<"):
            nomo = re.match(r"</?([a-z0-9]+)", parto)
            if nomo and nomo.group(1) in ("a", "summary", "sup"):
                profundo += -1 if parto.startswith("</") else 1
            if nomo and nomo.group(1) not in ("strong", "em", "b", "i"):
                nuna = None                   # alineo, ligilo ktp. finas la ĉenon
            rezulto.append(parto)
            continue
        if profundo > 0:
            rezulto.append(parto)
            continue
        el, lasta = [], 0
        for m in MOVO_RE.finditer(parto):
            num, punktoj, san = m.groups()
            dauxras = nuna is not None and parto[lasta:m.start()].strip() == ""
            mv, b = None, None
            if num:
                ply = (int(num) - 1) * 2 + (0 if punktoj == "." else 1)
                if dauxras and _ply(nuna) == ply:
                    b = nuna
                    mv = movo(b, san)
                if mv is None:
                    dauxras = False
                    for c in cxenoj[:1] + cxenoj[:0:-1]:
                        if ply in c:
                            kand = c[ply].copy(stack=False)
                            mv = movo(kand, san)
                            if mv:
                                b = kand
                                nuna_linio = {}
                                cxenoj.append(nuna_linio)
                                break
            elif dauxras:
                b = nuna
                mv = movo(b, san)
            if mv is None or not desegnebla(b, mv):
                if num:
                    ne.append(m.group(0))
                nuna = None
                continue
            etikedo = f"{b.fullmove_number}{'.' if b.turn == chess.WHITE else '…'} {b.san(mv)}"
            nuna_linio[_ply(b)] = b.copy(stack=False)
            b.push(mv)
            nuna_linio[_ply(b)] = b.copy(stack=False)
            nuna = b
            el.append(parto[lasta:m.start()])
            el.append(f'<span class="movo" data-f="{b.board_fen()}" data-m="{mv.uci()[:4]}" '
                      f'data-n="{html.escape(etikedo)}">{m.group(0)}</span>')
            lasta = m.end()
            ligitaj.append(etikedo)
        el.append(parto[lasta:])
        if nuna is not None and parto[lasta:].strip():
            nuna = None                       # teksto post la lasta movo finas la ĉenon
        rezulto.append("".join(el))
    print(f"  {env['dosiero'].name}, enigmo {n}: {len(ligitaj)} movoj ligitaj"
          + (f"; ne: {', '.join(ne)}" if ne else ""), file=sys.stderr)
    return "".join(rezulto)


def foto(img, env, sola):
    """Unu ![alt](dosiero.webp "subskribo"): la atribuo (aŭtoro, permesilo) venas el bildoj.json de la afiŝo,
    kiun skribas tools/commons_bildo.py. Bildo sola → dekstre, kiel «thumb» en Vikipedio (larĝa bildo: pli larĝe)."""
    src, alt, sub = img.attrGet("src") or "", img.content.strip(), (img.attrGet("title") or "").strip()
    e = html.escape
    if not alt:
        eraro(env["dosiero"], f"bildo {src!r} sen alt-teksto: ![kio estas sur la bildo](…)")
    meta = env["bildoj"].get(src, {})
    w, h = meta.get("largxo"), meta.get("alto")
    if not re.match(r"[a-z]+:|//|/", src, re.I):
        loka = env["aldonoj"] / src if env["aldonoj"] else None
        if not loka or not loka.is_file():
            eraro(env["dosiero"], f"bildo {src!r} ne troviĝas en {env['dosiero'].with_suffix('')}/")
        if not w:
            from PIL import Image
            with Image.open(loka) as im:
                w, h = im.size
    if meta:
        lic = (f'<a href="{e(meta["permesilo_url"])}" rel="license">{e(meta["permesilo"])}</a>'
               if meta.get("permesilo_url") else e(meta["permesilo"]))
        atribuo = f'<span class="atribuo">Foto: <a href="{e(meta["pagxo"])}">{e(meta["auxtoro"])}</a> · {lic}</span>'
    else:
        atribuo = ""
    cap = f"<figcaption>{e(sub)}{atribuo}</figcaption>" if sub or atribuo else ""
    klaso = ("foto dekstre" + (" larga" if w and h and w > h else "")) if sola else "foto"
    dim = f' width="{w}" height="{h}"' if w else ""
    return f'<figure class="{klaso}"><img src="{e(src)}"{dim} alt="{e(alt)}" loading="lazy" decoding="async">{cap}</figure>'


def fotoj_regulo(state):
    """Alineo el nur bildoj → <figure> (unu bildo) aŭ galerio <div class="fotoj"> (pluraj, po linio)."""
    t, nova, i = state.tokens, [], 0
    while i < len(t):
        if (t[i].type == "paragraph_open" and not t[i].hidden and i + 2 < len(t) and t[i + 1].type == "inline"
                and t[i + 2].type == "paragraph_close"):
            eroj = [c for c in t[i + 1].children or []
                    if not (c.type == "softbreak" or (c.type == "text" and not c.content.strip()))]
            if eroj and all(c.type == "image" for c in eroj):
                tok = Token("html_block", "", 0)
                figuroj = "".join(foto(c, state.env, len(eroj) == 1) for c in eroj)
                tok.content = (figuroj if len(eroj) == 1 else f'<div class="fotoj">{figuroj}</div>') + "\n"
                tok.map, tok.block = t[i].map, True
                nova.append(tok)
                i += 3
                continue
        nova.append(t[i])
        i += 1
    state.tokens = nova


def md_por(dosiero):
    md = MarkdownIt("commonmark", {"html": True, "typographer": False}).enable(["table", "strikethrough"])
    md.core.ruler.after("inline", "fotoj", fotoj_regulo)
    defauxlta = md.renderer.rules.get("fence")

    def fence(_renderer, tokens, idx, options, env):
        info = tokens[idx].info.strip().split()
        if info and info[0] == "fen":
            return diagramo(tokens[idx].content, info[1:], env)
        return defauxlta(tokens, idx, options, env)

    md.add_render_rule("fence", fence)
    return md


def kontroli_csp(dosiero, h):
    """La CSP de site/public/_headers: kadroj nur de youtube-nocookie kaj lichess, bildoj nur de la retejo kaj
    Wikimedia, neniuj skriptoj aŭ on…= en la teksto de afiŝo."""
    if re.search(r"<script\b", h, re.I):
        eraro(dosiero, "<script> en afiŝo ne funkcios (CSP)")
    if re.search(r"\son[a-z]+\s*=", h, re.I):
        eraro(dosiero, "on…= atributoj ne funkcios (CSP)")
    for src in re.findall(r'<iframe\b[^>]*\ssrc="([^"]*)"', h, re.I):
        if not src.startswith(("https://www.youtube-nocookie.com/embed/", "https://lichess.org/")):
            eraro(dosiero, f"<iframe src={src!r}>: CSP permesas nur youtube-nocookie.com kaj lichess.org")
    for src in re.findall(r'<img\b[^>]*\ssrc="([^"]*)"', h, re.I):
        if re.match(r"[a-z]+:|//", src, re.I) and not src.startswith(("https://upload.wikimedia.org/",
                                                                         "https://thumb.wikimedia.org/")):
            eraro(dosiero, f"bildo {src!r}: CSP permesas nur bildojn de la retejo kaj de Wikimedia — "
                           "metu la dosieron en blogo/AAAA-MM-TT-nomo/")


REF_RE = re.compile(r"\[\^([\w-]+)\](?!:)")
FONTO_RE = re.compile(r"^\[\^([\w-]+)\]:[ \t]*(.+)$", re.M)


def fontoj(korpo, dosiero, md):
    """Referencoj kiel en Vikipedio: «…teksto.[^nomo]» kaj ie en la dosiero (kutime ĉe la fino) la linio
    «[^nomo]: [Titolo](url) (angle). Retejo, dato.» → [1] en la teksto kaj la sekcio «Fontoj» ĉe la fino.
    Unu fonto povas esti citita plurfoje (↑ a b, kiel en Vikipedio)."""
    difinoj = {}
    for m in FONTO_RE.finditer(korpo):
        if m.group(1) in difinoj:
            eraro(dosiero, f"[^{m.group(1)}] difinita dufoje")
        difinoj[m.group(1)] = m.group(2).strip()
    korpo = FONTO_RE.sub("", korpo)
    ordo, uzoj = [], {}

    def ref(m):
        n = m.group(1)
        if n not in difinoj:
            eraro(dosiero, f"[^{n}] sen la linio «[^{n}]: …»")
        if n not in uzoj:
            ordo.append(n)
            uzoj[n] = 0
        uzoj[n] += 1
        return f'\u2060<sup class="ref" id="ref-{n}-{uzoj[n]}"><a href="#fonto-{n}">[{ordo.index(n) + 1}]</a></sup>'

    korpo = REF_RE.sub(ref, korpo)
    if set(difinoj) - set(ordo):
        eraro(dosiero, f"fontoj sen [^…] en la teksto: {sorted(set(difinoj) - set(ordo))}")
    if not ordo:
        return korpo, ""
    eroj = []
    for n in ordo:
        if uzoj[n] == 1:
            reen = f'<a class="reen" href="#ref-{n}-1" aria-label="Reen al la teksto">↑</a>'
        else:
            reen = "↑ " + " ".join(f'<a class="reen" href="#ref-{n}-{k}" aria-label="Reen al la teksto ({k})">{chr(96 + k)}</a>'
                                   for k in range(1, uzoj[n] + 1))
        eroj.append(f'<li id="fonto-{n}">{reen} {md.renderInline(difinoj[n])}</li>')
    # faldita bloko (laŭ peto): la retumilo mem malfaldas ĝin, kiam oni alklakas [1] (#fonto-…)
    return korpo, (f'<details class="fontoj" id="fontoj">\n<summary><h2>Fontoj <span class="nombro">({len(ordo)})</span></h2></summary>\n<ol>\n'
                   + "\n".join(eroj) + "\n</ol>\n</details>\n")


def bildigi(a):
    bj = a["aldonoj"] / "bildoj.json" if a["aldonoj"] else None
    env = {"dosiero": a["dosiero"], "diagramoj": [], "aldonoj": a["aldonoj"],
           "bildoj": json.loads(bj.read_text(encoding="utf-8")) if bj and bj.exists() else {}}
    md = md_por(a["dosiero"])
    korpo, fontoj_html = fontoj(a["korpo"], a["dosiero"], md)
    h = ligi_movojn(md.render(korpo, env), env) + fontoj_html
    if re.search(r"<h1\b", h):
        eraro(a["dosiero"], "uzu ## por subtitoloj: # estas la titolo de la afiŝo")
    kontroli_csp(a["dosiero"], h)
    a["html"], a["diagramoj"], a["enigmoj"] = h, env["diagramoj"], env.get("enigmoj", 0)
    a["og_fen"] = a["fen"] or env.get("unua_fen") or chess.STARTING_FEN
    a["havas_tabulon"] = bool(a["fen"] or env.get("unua_fen"))   # por la granda karto sur la ĉefpaĝo


# ---------- paĝoj ----------

def ld(objekto):
    js = json.dumps({"@context": "https://schema.org", **objekto}, ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{js.replace("</", "<\\/")}</script>'


ELDONANTO = {"@type": "Organization", "name": "ŝakludo", "url": f"{BASE}/", "logo": f"{BASE}/logo.png",
             "sameAs": ["https://www.youtube.com/@%C5%9Dakludo"]}
BLOGO_LD = {"@type": "Blog", "@id": f"{BASE}/blogo/#blogo", "name": BLOGO_NOMO, "url": f"{BASE}/blogo/",
            "inLanguage": "eo", "isPartOf": {"@type": "WebSite", "name": "Ŝako en Esperanto · ŝakludo", "url": f"{BASE}/"},
            "publisher": ELDONANTO}


def kapo_html(titolo, og_titolo, priskribo, url, og_bildo, og_alt, og_tipo, ekstra=""):
    e = lambda s: html.escape(s, quote=True)  # noqa: E731
    return f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titolo)}</title>
<meta name="description" content="{e(priskribo)}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/atom+xml" title="{BLOGO_NOMO}" href="/blogo/atom.xml">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="{og_tipo}">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(og_titolo)}">
<meta property="og:description" content="{e(priskribo)}">
<meta property="og:image" content="{og_bildo}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css?v={CSS_V}">
{EKSTERA_KAPO}
{ekstra}</head>'''


PIEDO = '''<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>. Sekvu nin ankaŭ ĉe <a rel="me" href="https://esperanto.masto.host/@komap">Mastodon</a>.</p>
  <p>Ĉi tiu retejo ekzistas ankaŭ en <a href="https://eo.wikipedia.org/wiki/Tokipono">tokipono</a>: <a href="https://tp.chess.lipu.dev/" hreflang="tok">tp.chess.lipu.dev</a>.</p>
  <p lang="en" class="muted">Weekly chess blog in Esperanto: games, ideas, history and lectures.</p>
  <p class="muted"><a href="/privateco/">Privateco</a> · <a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
'''


def video_kadro(a):
    return (f'<div class="video-kadro"><iframe src="https://www.youtube-nocookie.com/embed/{a["video"]}" '
            f'title="{html.escape(a["titolo"], quote=True)} (YouTube)" loading="lazy" '
            f'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            f'referrerpolicy="strict-origin-when-cross-origin"></iframe></div>\n')


def komentoj_bloko(a):
    """Malplena bloko por site/public/komentoj.js (API: site/src/index.js). Kaŝita, ĝis la API diras, ke la komentoj
    funkcias; ekster la artikolo, do ne en la Atom-fluo. Malnetoj ne havas komentojn."""
    if a["malneto"]:
        return ""
    return (f'<section class="komentoj" id="komentoj" data-afisxo="{a["nomo"]}" aria-labelledby="komentoj-titolo" hidden>\n'
            '<h2 id="komentoj-titolo">Komentoj</h2>\n<div class="komentoj-listo"></div>\n'
            '<p class="komento-mesagxo" role="status" hidden></p>\n<div class="komentoj-formo"></div>\n</section>\n'
            '<script src="/komentoj.js?v=2" defer></script>\n\n')


def afisxo_pagxo(a, pli_nova, pli_malnova, blogo_en_menuo):
    afisxo_ld = {"@type": "BlogPosting", "headline": a["titolo"], "description": a["priskribo"], "url": a["url"],
                 "mainEntityOfPage": a["url"], "datePublished": a["dato"].isoformat(),
                 "dateModified": a["gxisdatigita"].isoformat(), "inLanguage": "eo", "image": f"{a['url']}og.png",
                 "author": ELDONANTO, "publisher": ELDONANTO, "isPartOf": {"@id": f"{BASE}/blogo/#blogo"}}
    if a["video"]:
        afisxo_ld["video"] = {"@type": "VideoObject", "name": a["titolo"], "description": a["priskribo"],
                              "thumbnailUrl": f"https://i.ytimg.com/vi/{a['video']}/hqdefault.jpg",
                              "uploadDate": yt_tempoj.alsxuta_tempo(a["video"], a["dato"].isoformat()), "inLanguage": "eo",
                              "embedUrl": f"https://www.youtube.com/embed/{a['video']}",
                              "url": f"https://www.youtube.com/watch?v={a['video']}"}
    ekstra = ld(afisxo_ld) + "\n"
    if a["malneto"]:
        ekstra += '<meta name="robots" content="noindex">\n'
    ekstra += f'<meta property="article:published_time" content="{a["dato"].isoformat()}">\n'
    dato = tempo(a["dato"])
    if a["gxisdatigita"] != a["dato"]:
        dato += f' · ĝisdatigita {tempo(a["gxisdatigita"])}'
    navigo = []
    if pli_malnova:
        navigo.append(f'<a href="/blogo/{pli_malnova["nomo"]}/" rel="prev">← {html.escape(pli_malnova["titolo"])}</a>')
    navigo.append('<a href="/blogo/">Ĉiuj afiŝoj</a>')
    if pli_nova:
        navigo.append(f'<a href="/blogo/{pli_nova["nomo"]}/" rel="next">{html.escape(pli_nova["titolo"])} →</a>')
    malneto = '<p class="malneto">MALNETO — ne publikigita</p>\n  ' if a["malneto"] else ""
    return (kapo_html(f'{a["titolo"]} · Blogo · ŝakludo', a["titolo"], a["priskribo"], a["url"], f'{a["url"]}og.png',
                      f'{a["titolo"]} — {SPECOJ[a["speco"]].lower()} en la blogo «Ŝako en Esperanto».', "article", ekstra)
            + f'''
<body>
<div class="wrap">

<header class="top">
  {navo.html("/blogo/", blogo_en_menuo)}
  {malneto}<p class="kicker"><a href="/blogo/">Blogo</a> · {SPECOJ[a["speco"]].lower()}</p>
  <h1>{html.escape(a["titolo"])}</h1>
  <p class="sub">{dato}</p>
</header>

<article class="afisxo">
{video_kadro(a) if a["video"] else ""}{a["html"]}</article>
{ENIGMO_SKRIPTO if a["enigmoj"] else ""}
{komentoj_bloko(a)}<nav class="afisxo-navo" aria-label="Aliaj afiŝoj">{"".join(f"<span>{n}</span>" for n in navigo)}</nav>

''' + PIEDO)


def listero(a, h="h2"):
    return (f'<li class="karto"><p class="dato">{tempo(a["dato"])} · <span class="speco">{SPECOJ[a["speco"]]}</span>'
            f'{" · MALNETO" if a["malneto"] else ""}</p>'
            f'<{h}><a href="/blogo/{a["nomo"]}/">{html.escape(a["titolo"])}</a></{h}>'
            f'<p>{html.escape(a["priskribo"])}</p></li>')


def indekso_pagxo(afisxoj, blogo_en_menuo):
    ld_blogo = dict(BLOGO_LD, description=BLOGO_PRISKRIBO,
                    blogPost=[{"@type": "BlogPosting", "headline": a["titolo"], "url": a["url"],
                               "datePublished": a["dato"].isoformat()} for a in afisxoj])
    eroj = "\n  ".join(listero(a) for a in afisxoj)
    artikoloj = "\n    ".join(f'<li class="karto"><h3><a href="{u}">{html.escape(t)}</a></h3><p>{html.escape(p)}</p></li>'
                               for u, t, p in ARTIKOLOJ)
    return (kapo_html("Blogo: ŝako esperante ĉiusemajne · ŝakludo", "Blogo: ŝako esperante ĉiusemajne", BLOGO_PRISKRIBO, f"{BASE}/blogo/",
                      f"{BASE}/og-portalo.png", "Ŝako en Esperanto: komentitaj partioj, video-analizoj kaj ŝaka glosaro; ĉiusemajne ŝakaj novaĵoj kaj pozicioj por solvi.",
                      "website", ld(ld_blogo) + "\n")
            + f'''
<body>
<div class="wrap">

<header class="top">
  {navo.html("/blogo/", blogo_en_menuo)}
  <p class="kicker"><a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a> · ŝako esperante</p>
  <h1>Blogo</h1>
  <p class="sub">{BLOGO_PRISKRIBO}</p>
  <p class="sub en" lang="en">Weekly chess blog in Esperanto.</p>
</header>

<section aria-labelledby="afisxoj-title">
  <h2 id="afisxoj-title">Afiŝoj</h2>
  <ul class="afisxoj">
  {eroj}
  </ul>
  <p class="note">Abonu per <a href="/blogo/atom.xml">RSS (Atom)</a>.</p>
</section>

<section aria-labelledby="artikoloj-title">
  <h2 id="artikoloj-title">Artikoloj</h2>
  <ul class="kartoj">
    {artikoloj}
  </ul>
</section>

''' + PIEDO)


def absolutaj(h, url):
    """Por la fluo: relativaj src/href → absolutaj; YouTube-kadro → ligilo."""
    h = re.sub(r'<div class="video-kadro"><iframe src="https://www.youtube-nocookie.com/embed/([\w-]+)".*?</iframe></div>',
               r'<p><a href="https://www.youtube.com/watch?v=\1">▶ Spekti la videon ĉe YouTube</a></p>', h, flags=re.S)
    h = re.sub(r'(\s(?:src|href)=")/(?!/)', lambda m: m.group(1) + BASE + "/", h)
    return re.sub(r'(\s(?:src|href)=")(?![a-z]+:|/|#)', lambda m: m.group(1) + url, h)


def atom(afisxoj):
    e = html.escape
    eroj = []
    for a in afisxoj:
        enhavo = absolutaj((video_kadro(a) if a["video"] else "") + a["html"], a["url"])
        enhavo = re.sub(r' data-enigmo="[^"]*"', "", enhavo)     # en legiloj de fluoj la enigmo estas nur bildo
        eroj.append(f'''  <entry>
    <title>{e(a["titolo"])}</title>
    <link href="{a["url"]}"/>
    <id>{a["url"]}</id>
    <published>{a["dato"].isoformat()}T00:00:00Z</published>
    <updated>{a["gxisdatigita"].isoformat()}T00:00:00Z</updated>
    <summary>{e(a["priskribo"])}</summary>
    <content type="html">{e(enhavo)}</content>
  </entry>''')
    gxis = max(a["gxisdatigita"] for a in afisxoj).isoformat()
    nl = "\n"
    return f'''<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="eo">
  <title>{BLOGO_NOMO}</title>
  <subtitle>{e(BLOGO_PRISKRIBO)}</subtitle>
  <link href="{BASE}/blogo/atom.xml" rel="self"/>
  <link href="{BASE}/blogo/"/>
  <id>{BASE}/blogo/</id>
  <updated>{gxis}T00:00:00Z</updated>
  <author><name>ŝakludo</name><uri>https://www.youtube.com/@%C5%9Dakludo</uri></author>
  <icon>{BASE}/favicon.png</icon>
{nl.join(eroj)}
</feed>
'''


def og_bildo(a, celo):
    """1200×630 kiel og-portalo.png: titolo maldekstre, la unua diagramo (aŭ «fen:») dekstre."""
    spec = importlib.util.spec_from_file_location("cards_00", Path(__file__).with_name("cards_00.py"))
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    img, d = c.canvas((1200, 630))
    tabulo = c.board_png(chess.Board(a["og_fen"]), 470)
    img.paste(tabulo, (1200 - 470 - 40, 80), tabulo)
    d.rectangle([0, 0, 1200, 10], fill=c.ACCENT)
    d.text((50, 44), f"ŜAKLUDO · {SPECOJ[a['speco']].upper()}", font=c.font(28, True), fill=c.ACCENT)
    for grando in (60, 54, 48, 42, 36):
        f = c.font(grando, True)
        linioj = c.wrap(d, a["titolo"], f, 590)
        if len(linioj) * grando * 1.18 <= 380 and all(d.textlength(li, font=f) <= 590 for li in linioj):
            break
    else:
        eraro(a["dosiero"], "la titolo estas tro longa por og.png")
    y = 104
    for li in linioj:
        d.text((50, y), li, font=f, fill=c.TEXT)
        y += int(grando * 1.18)
    d.text((50, 520), dato_eo(a["dato"]), font=c.font(28), fill=c.ACCENT2)
    d.text((50, 566), "eo.chess.lipu.dev/blogo", font=c.font(26), fill=c.MUTED)
    img.save(celo / "og.png")


# ---------- ĉefpaĝo, sitemap ----------

def anstatauxi_blokon(s, komenco, fino, enhavo, dosiero):
    i, j = s.find(komenco), s.find(fino)
    if i < 0 or j < i:
        raise SystemExit(f"{dosiero}: mankas {komenco} … {fino}")
    return s[:i + len(komenco)] + enhavo + s[j:]


def elstara(a):
    """La plej nova afiŝo sur la ĉefpaĝo: granda karto kun la tabulo (la pozicio de la semajno)."""
    u = f'/blogo/{a["nomo"]}/'
    bildo = (f'<a class="elstara-tabulo" href="{u}" tabindex="-1" aria-hidden="true">'
             f'<img src="{u}tabulo.svg" width="240" height="240" alt=""></a>\n    ') if a["havas_tabulon"] else ""
    return f'''<article class="karto elstara">
    {bildo}<div>
      <p class="dato">{tempo(a["dato"])} · <span class="speco">{SPECOJ[a["speco"]]}</span></p>
      <h3><a href="{u}">{html.escape(a["titolo"])}</a></h3>
      <p>{html.escape(a["priskribo"])}</p>
      <p class="pli"><a href="{u}">Legi la afiŝon →</a></p>
    </div>
  </article>'''


def cxefpagxo(public, afisxoj):
    p = public / "index.html"
    s = p.read_text(encoding="utf-8")
    bloko = ""
    if afisxoj:
        ligiloj = '<p class="note"><a href="/blogo/">Ĉiuj afiŝoj →</a> · <a href="/blogo/atom.xml">RSS (Atom)</a></p>'
        bloko = f'''
<section aria-labelledby="cxi-semajne-title">
  <h2 id="cxi-semajne-title">Ĉi-semajne</h2>
  {elstara(afisxoj[0])}
  {"" if len(afisxoj) > 1 else ligiloj}
</section>
'''
        if len(afisxoj) > 1:
            eroj = "\n    ".join(listero(a, "h3") for a in afisxoj[1:4])
            bloko += f'''
<section aria-labelledby="blogo-title">
  <h2 id="blogo-title">Blogo</h2>
  <ul class="kartoj">
    {eroj}
  </ul>
  {ligiloj}
</section>
'''
    s = anstatauxi_blokon(s, "<!-- blogo:komenco -->", "<!-- blogo:fino -->", bloko, p)
    s = re.sub(r'<link rel="alternate" type="application/atom\+xml"[^>]*>\n', "", s)
    if afisxoj:
        s = re.sub(r'(<link rel="canonical"[^>]*>\n)', lambda m: m.group(1) + f'<link rel="alternate" type="application/atom+xml" '
                   f'title="{BLOGO_NOMO}" href="/blogo/atom.xml">\n', s, count=1)
    p.write_text(s, encoding="utf-8")


def sitemap(public, afisxoj):
    p = public / "sitemap.xml"
    eroj = ""
    if afisxoj:
        u = [(f"{BASE}/blogo/", max(a["gxisdatigita"] for a in afisxoj))] + [(a["url"], a["gxisdatigita"]) for a in afisxoj]
        eroj = "\n" + "\n".join(f"  <url><loc>{url}</loc><lastmod>{d.isoformat()}</lastmod></url>" for url, d in u) + "\n"
    p.write_text(anstatauxi_blokon(p.read_text(encoding="utf-8"), "<!-- blogo -->", "<!-- /blogo -->", eroj, p),
                 encoding="utf-8")


# ---------- ĉefa ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fonto", type=Path, default=navo.BLOGO_FONTO)
    ap.add_argument("--celo", type=Path, default=navo.PUBLIC)
    ap.add_argument("--malnetoj", action="store_true", help="ankaŭ malnetoj (nur por antaŭrigardo en --celo)")
    arg = ap.parse_args()
    if arg.malnetoj and arg.celo.resolve() == navo.PUBLIC.resolve():
        raise SystemExit("--malnetoj nur kun --celo ALIA_DOSIERUJO: site/public iras al la retejo tute")
    afisxoj = legi(arg.fonto, arg.malnetoj)
    for a in afisxoj:
        bildigi(a)
    blogo_dir = arg.celo / "blogo"
    if blogo_dir.exists():
        shutil.rmtree(blogo_dir)          # nur generitaj dosieroj: la fonto estas en blogo/
    aktiva = bool(afisxoj)
    if aktiva:
        blogo_dir.mkdir()
        for i, a in enumerate(afisxoj):
            d = blogo_dir / a["nomo"]
            if a["aldonoj"]:
                shutil.copytree(a["aldonoj"], d, ignore=shutil.ignore_patterns("bildoj.json"))
            else:
                d.mkdir()
            for n, svg in enumerate(a["diagramoj"], 1):
                (d / f"diagramo-{n}.svg").write_text(svg, encoding="utf-8")
            (d / "index.html").write_text(afisxo_pagxo(a, afisxoj[i - 1] if i else None,
                                                       afisxoj[i + 1] if i + 1 < len(afisxoj) else None, aktiva),
                                          encoding="utf-8")
            og_bildo(a, d)
            if a["havas_tabulon"]:
                (d / "tabulo.svg").write_text(chess.svg.board(chess.Board(a["og_fen"]), size=240, coordinates=False,
                                                              colors=TABULO_KOLOROJ), encoding="utf-8")
        (blogo_dir / "index.html").write_text(indekso_pagxo(afisxoj, aktiva), encoding="utf-8")
        (blogo_dir / "atom.xml").write_text(atom(afisxoj), encoding="utf-8")
    cxefpagxo(arg.celo, afisxoj)
    sitemap(arg.celo, afisxoj)
    n = navo.apliki(arg.celo, blogo=aktiva)
    print(f"blogo: {len(afisxoj)} afiŝoj{' (kun malnetoj)' if arg.malnetoj else ''} → {arg.celo}; menuo ŝanĝita en {n} paĝoj",
          file=sys.stderr)


if __name__ == "__main__":
    main()
