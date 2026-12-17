"""Термины глоссария в тексте на эсперанто: где поставить ссылку на /glosaro/#id.

Зовёт tools/partioj_site.py (комментарии партий). Формы берутся из glosaro.md: колонка «Esperante» и «ankaŭ: …»
в колонке «Krome»; падежи, множественное число и глагол от одиночного существительного (ofero → oferas) — сами.
Ссылка — только на первое упоминание в тексте (как в блоге).

    .venv/bin/python -I tools/glosaro_ligiloj.py      # все найденные ссылки партий с контекстом — просмотреть глазами
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glosaro_site  # noqa: E402

# слишком простые или прозрачные слова: ссылка только мешает
SEN_LIGILO = {"partio", "movo", "matcxo", "blankulo", "sxaktabulo", "mondcxampioneco", "mondcxampiono"}
# формы, которых нет в таблице
KROMAJ = {"katenado": ["katenita", "kateni"], "rezigni": ["rezigno"], "peona-promocio": ["promocio"], "sxak": ["ŝaki"],
          "malkovrita-sxako": ["malkovra ŝako"], "aroko": ["roki"]}
# двусмысленные формы: «vico» чаще значит «очередь (хода)»
SEN_FORMO = {"vico"}
# только существительное: «malfermi la linion» — не дебют
SEN_VERBO = {"malfermo"}
# не термин, если дальше стоит это: «rezignis pri h5» — отказался от хода, а не сдался
SEN_POSTE = {"rezigni": r"\s+pri\b"}

SUBSTANTIVO, ADJEKTIVO, VERBO = "o|on|oj|ojn", "a|an|aj|ajn", "i|as|is|os|us|u"


def vorta_sxablono(v, sola):
    if len(v) > 2 and v[-1] == "o":
        return re.escape(v[:-1]) + f"(?:{SUBSTANTIVO}{'|' + VERBO if sola else ''})"
    if len(v) > 2 and v[-1] == "a":
        return re.escape(v[:-1]) + f"(?:{ADJEKTIVO})"
    if len(v) > 2 and v[-1] == "i":
        return re.escape(v[:-1]) + f"(?:{VERBO})"
    return re.escape(v)


def formoj(v):
    """Ĉiuj formoj de unu vico de glosaro.md."""
    ankaux = re.search(r"ankaŭ: ([^;]+)", v["Krome"])
    cxiuj = re.split(r"[,;]", re.sub(r"\(.*?\)", "", v["Esperante"])) + (ankaux.group(1).split(",") if ankaux else [])
    cxiuj = [f.strip(" †„“”!") for f in cxiuj] + KROMAJ.get(v["id"], [])
    return [f for f in cxiuj if f and f not in SEN_FORMO and not f.endswith("ŝak")]


def sxablonoj(sekcioj):
    """[(regulesprimo, id, traduko)], la plej longaj formoj unue."""
    out = []
    for _, vicoj in sekcioj:
        for v in vicoj:
            if v["id"] in SEN_LIGILO:
                continue
            for f in formoj(v):
                vortoj = f.split()
                s = r"\s+".join(vorta_sxablono(w, len(vortoj) == 1 and f not in SEN_VERBO) for w in vortoj)
                ne = f'(?!{SEN_POSTE[v["id"]]})' if v["id"] in SEN_POSTE else ""
                out.append((len(f), re.compile(rf"(?<!\w){s}(?!\w){ne}", re.I), v["id"], f'{v["English"]} · {v["По-русски"]}'))
    return [x[1:] for x in sorted(out, key=lambda x: -x[0])]


def trovi(tekstoj, sxabl=None):
    """tekstoj en la ordo de legado → por ĉiu teksto listo de (komenco, fino, id, traduko); ĉiu id nur unufoje."""
    sxabl = sxabl or sxablonoj(glosaro_site.legi(glosaro_site.FONTO.read_text(encoding="utf-8")))
    uzitaj, out = set(), []
    for t in tekstoj:
        kandidatoj = sorted((m.start(), -m.end(), i, tr) for rx, i, tr in sxabl for m in rx.finditer(t))
        listo, fino = [], 0
        for a, b, i, tr in kandidatoj:
            if a < fino:
                continue
            fino = -b                       # ankaŭ jam ligita termino okupas sian lokon: «libera peono» ≠ «peono»
            if i not in uzitaj:
                uzitaj.add(i)
                listo.append((a, -b, i, tr))
        out.append(listo)
    return out


if __name__ == "__main__":
    import chess.pgn
    import partioj_site as P
    for n, src in sorted((int(re.search(r"(\d+)\.pgn$", p.name).group(1)), p) for p in P.ROOT.glob("videos/[0-9]*-partio-*/partio-*.pgn")):
        with open(src, encoding="utf-8") as f:
            nodoj = P.nodes_of(chess.pgn.read_game(f))
        tekstoj = [nodoj[i]["c"] for i in P.legordo(nodoj)]
        trovoj = trovi(tekstoj)
        print(f"== partio {n}: {sum(map(len, trovoj))}")
        for t, listo in zip(tekstoj, trovoj):
            for a, b, i, _ in listo:
                print(f"  {i:20} {t[max(0, a - 38):a]}[{t[a:b]}]{t[b:b + 28]}")
