#!/usr/bin/env python3
"""Novaĵoj por «La ŝaka semajno»: kolekti, kio okazis en ISO-semajno, kaj montri kio estas nova.

    python3 -I tools/blogo_novajxoj.py 2026-51            # resumo en Markdown
    python3 -I tools/blogo_novajxoj.py 2026-51 --pgn ID   # + poentoj de elsendo laŭ PGN

Fontoj: FIDE-fluo, ChessBase-fluo, Lichess-elsendoj (aktivaj + pasintaj), arenoj de la teamo
Esperantistoj. Ĉiu ero, kiun la antaŭa lanĉo ne vidis, ricevas «NOVA». Stato:
blogo/_esploro/<semajno>-vidita.json (la generilo de la blogo ignoras dosierojn kun «_»).

Dato de publikigo ≠ dato de evento: kontrolu la daton en la artikolo mem.
"""
import argparse, datetime as D, html, json, re, sys, urllib.request
from pathlib import Path

UA = {"User-Agent": "eo-chess-blogo/1.0"}
RADIKO = Path(__file__).resolve().parent.parent
FLUOJ = {"FIDE": "https://www.fide.com/feed/", "ChessBase": "https://en.chessbase.com/feed"}
TEAMO = "esperantistoj"


def preni(url, json_=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        t = r.read().decode("utf-8", "replace")
    return json.loads(t) if json_ else t


def semajno(s):
    j, s_ = map(int, s.split("-"))
    lundo = D.date.fromisocalendar(j, s_, 1)
    return lundo, lundo + D.timedelta(days=6)


def ts(ms):
    return D.datetime.fromtimestamp(ms / 1000, D.UTC)


def fluo(nomo, url, de, gxis):
    eroj = []
    for it in re.findall(r"<item>(.*?)</item>", preni(url), re.S):
        ti = html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", re.search(r"<title>(.*?)</title>", it, re.S).group(1))).strip()
        li = re.search(r"<link>(.*?)</link>", it).group(1).strip()
        da = D.datetime.strptime(re.search(r"<pubDate>(.*?)</pubDate>", it).group(1)[5:16], "%d %b %Y").date()
        if de <= da <= gxis + D.timedelta(days=1):
            eroj.append({"id": li, "dato": da.isoformat(), "teksto": ti, "fonto": nomo})
    return eroj


def elsendoj(de, gxis):
    d = preni("https://lichess.org/api/broadcast/top?page=1", True)
    listo = d.get("active", []) + d.get("past", {}).get("currentPageResults", [])
    eroj = []
    for b in listo:
        t = b["tour"]
        datoj = [ts(x).date() for x in t.get("dates") or []]
        if not datoj or datoj[0] > gxis or datoj[-1] < de or t.get("tier", 0) < 4:
            continue
        eroj.append({"id": t["id"], "teksto": t["name"], "datoj": [x.isoformat() for x in datoj]})
    return eroj


def rondoj(tid):
    d = preni(f"https://lichess.org/api/broadcast/{tid}", True)
    r = d["rounds"]
    fin = sum(1 for x in r if x.get("finished"))
    lasta = max((x.get("startsAt", 0) for x in r), default=0)
    info = d["tour"].get("info", {})
    return fin, len(r), ts(lasta).strftime("%d.%m %H:%M UTC") if lasta else "?", info


def poentoj(tid):
    pgn = preni(f"https://lichess.org/api/broadcast/{tid}.pgn")
    p = {}
    for g in pgn.split("\n\n[Event ")[0:]:
        w = re.search(r'\[White "(.*?)"\]', g); b = re.search(r'\[Black "(.*?)"\]', g)
        r = re.search(r'\[Result "(.*?)"\]', g)
        if not (w and b and r) or r.group(1) == "*":
            continue
        pw, pb = {"1-0": (1, 0), "0-1": (0, 1), "1/2-1/2": (.5, .5)}.get(r.group(1), (0, 0))
        for n, x in ((w.group(1), pw), (b.group(1), pb)):
            s = p.setdefault(n, [0, 0]); s[0] += x; s[1] += 1
    return sorted(p.items(), key=lambda kv: -kv[1][0])


def arenoj(de, gxis):
    eroj = []
    for linio in preni(f"https://lichess.org/api/team/{TEAMO}/arena?max=6").splitlines():
        a = json.loads(linio)
        k = ts(a["startsAt"]).date()
        if de <= k <= gxis:
            gajn = a.get("winner", {}).get("name", "—" if a["status"] == 30 else "ankoraŭ ne")
            eroj.append({"id": a["id"], "teksto": f'{a["fullName"]}, {k}, {a["nbPlayers"]} ludantoj, venkis: {gajn}'})
    return eroj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("semajno", help="ISO-semajno, ekz. 2026-51")
    ap.add_argument("--pgn", action="append", default=[], help="Lichess-elsendo: kalkuli poentojn")
    a = ap.parse_args()
    de, gxis = semajno(a.semajno)
    stato = RADIKO / "blogo" / "_esploro" / f"{a.semajno}-vidita.json"
    vidita = set(json.loads(stato.read_text())) if stato.exists() else set()
    nun = set()

    def linio(id_, teksto):
        nun.add(id_)
        return f"- {'**NOVA** ' if vidita and id_ not in vidita else ''}{teksto}"

    print(f"# Semajno {a.semajno}: {de} – {gxis}  (kolektita {D.datetime.now(D.UTC):%d.%m %H:%M} UTC)\n")
    for nomo, url in FLUOJ.items():
        print(f"## {nomo}")
        for e in fluo(nomo, url, de, gxis):
            print(linio(e["id"], f'{e["dato"]} {e["teksto"]} — {e["id"]}'))
        print()
    print("## Lichess-elsendoj (nivelo ≥ 4)")
    for e in elsendoj(de, gxis):
        fin, cxiuj, lasta, info = rondoj(e["id"])
        st = "FINITA" if fin == cxiuj else f"{fin}/{cxiuj} rondoj, lasta {lasta}"
        tc = info.get("tc", "")
        print(linio(e["id"] + st, f'{e["teksto"]} [{e["id"]}] {e["datoj"][0]}…{e["datoj"][-1]} — {st} {tc}'))
    print()
    print(f"## Arenoj de la teamo {TEAMO}")
    for e in arenoj(de, gxis):
        print(linio(e["id"] + e["teksto"], e["teksto"]))
    for tid in a.pgn:
        print(f"\n## Poentoj {tid} (laŭ PGN)")
        for n, (p, g) in poentoj(tid)[:10]:
            print(f"- {n}: {p:g}/{g}")
    stato.parent.mkdir(exist_ok=True)
    stato.write_text(json.dumps(sorted(nun | vidita), ensure_ascii=False, indent=0))


if __name__ == "__main__":
    sys.exit(main())
