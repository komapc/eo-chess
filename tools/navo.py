"""Меню eo.chess.lipu.dev — единственный источник для всех генераторов и ручных страниц.

    .venv/bin/python -I tools/navo.py      # переписать <nav class="nav"> во всех site/public/**/index.html

Генераторы (partioj_site, mallongaj_site, tcec_site, tekstoj_site, blogo_site) зовут navo.html(pagxo)
с адресом страницы ("/partioj/5/"); ручные index.html и glosaro/index.html правит команда выше
(blogo_site зовёт её сам).

Меню (с 14.12.2026): логотип + «Ŝako en Esperanto» (= главная) · Blogo · Partioj · Glosaro · справа
переключатель EO|TP. Тексты (mallongaj, tcec, tekstoj) — раздел «Blogo». TP ведёт на ту же партию на
tp.chess.lipu.dev (/partioj/N/ → /musi/N/), иначе на главную tp. Обратный переключатель — tools/musi_site.py.
«Blogo» появляется в меню, только когда в blogo/ есть хотя бы одна опубликованная запись (не malneto).
"""
import re
import sys
from pathlib import Path

RADIKO = Path(__file__).resolve().parent.parent
PUBLIC = RADIKO / "site" / "public"
BLOGO_FONTO = RADIKO / "blogo"

AKTUALA = ' aria-current="page"'
TP = "https://tp.chess.lipu.dev"
# первый сегмент адреса → пункт меню, который подсвечивается
SEKCIOJ = {"blogo": "/blogo/", "mallongaj": "/blogo/", "tcec": "/blogo/", "tekstoj": "/blogo/",
           "partioj": "/partioj/", "glosaro": "/glosaro/"}
NAV_RE = re.compile(r'<nav class="nav" aria-label="Paĝoj">.*?</nav>')


def kapo(teksto):
    """Front matter «ŝlosilo: valoro» inter du linioj «---» → (dict, korpo)."""
    if not teksto.startswith("---\n"):
        raise ValueError("mankas front matter (--- … ---)")
    fino = teksto.index("\n---\n", 4)
    k = {}
    for linio in teksto[4:fino].splitlines():
        if linio.strip() and not linio.lstrip().startswith("#"):
            sxl, _, val = linio.partition(":")
            k[sxl.strip()] = val.strip()
    return k, teksto[fino + 5:]


def malneto(k):
    return k.get("malneto", "").lower() in ("jes", "true", "1")


def blogo_aktiva(fonto=BLOGO_FONTO):
    return any(not malneto(kapo(p.read_text(encoding="utf-8"))[0]) for p in sorted(fonto.glob("[0-9]*.md")))


def eroj(blogo=None):
    blogo = blogo_aktiva() if blogo is None else blogo
    return ([("/blogo/", "Blogo")] if blogo else []) + [("/partioj/", "Partioj"), ("/glosaro/", "Glosaro")]


def tp_por(pagxo):
    """La sama paĝo en toki pona: /partioj/5/ → tp /musi/5/; ĉio alia → la ĉefpaĝo de tp."""
    m = re.fullmatch(r"/partioj/(\d+)/", pagxo)
    return f"{TP}/musi/{m.group(1)}/" if m else f"{TP}/"


def html(pagxo="/", blogo=None):
    cur = SEKCIOJ.get(pagxo.strip("/").split("/")[0])
    marko = f'<a class="marko" href="/"{AKTUALA if pagxo == "/" else ""}><span>Ŝako en Esperanto</span></a>'
    ligiloj = "".join(f'<a href="{h}"{AKTUALA if h == cur else ""}>{t}</a>' for h, t in eroj(blogo))
    lingvoj = ('<span class="lingvoj" aria-label="Lingvo"><span class="nun" lang="eo" title="Esperanto">EO</span>'
               f'<a href="{tp_por(pagxo)}" hreflang="tok" lang="tok" title="toki pona">TP</a></span>')
    return f'<nav class="nav" aria-label="Paĝoj">{marko}{ligiloj}{lingvoj}</nav>'


def pagxo_por(dosiero, public=PUBLIC):
    """site/public/partioj/5/index.html → "/partioj/5/"; la radika index.html → "/"."""
    partoj = dosiero.relative_to(public).parts[:-1]
    return "/" + "".join(f"{p}/" for p in partoj)


def apliki(public=PUBLIC, blogo=None):
    blogo = blogo_aktiva() if blogo is None else blogo
    sxangxitaj = 0
    for p in sorted(public.rglob("index.html")):
        s = p.read_text(encoding="utf-8")
        if not NAV_RE.search(s):
            continue
        nova = NAV_RE.sub(lambda _: html(pagxo_por(p, public), blogo), s, count=1)
        if nova != s:
            p.write_text(nova, encoding="utf-8")
            sxangxitaj += 1
    return sxangxitaj


if __name__ == "__main__":
    print(f"navo: {apliki()} paĝoj ŝanĝitaj", file=sys.stderr)
