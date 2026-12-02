"""data/tcec.json из PGN Суперфиналов TCEC (CC BY-SA 3.0, github.com/TCEC-Chess/tcecgames, tcec-chess.com/archive).

Запуск: .venv/bin/python -I tools/tcec_datumoj.py <папка с sfN.pgn>
Считает по каждому сезону партии, победы, ничьи, маты (проверка python-chess: is_checkmate финальной позиции,
не по строке TerminationDetails) и рекорды: самые короткие победы/маты/ничьи и самые длинные партии — с SAN без комментариев.
"""
import collections
import io
import json
import re
import sys
from pathlib import Path

import chess.pgn

RADIK = Path(__file__).resolve().parent.parent


def nomo(s):
    return s.split()[0]


def main(d):
    d = Path(d)
    games = []                                   # n — numero de la partio ĉe tcec-chess.com (ne ĉiam = Round)
    for f in sorted(d.glob("sf*.pgn"), key=lambda p: int(re.sub(r"\D", "", p.stem))):
        s = int(re.sub(r"\D", "", f.stem))
        for g in re.split(r"\n(?=\[Event )", f.read_text(encoding="utf-8", errors="replace")):
            h = dict(re.findall(r'^\[(\w+) "(.*)"\]', g, re.M))
            if h.get("Result") not in ("1-0", "0-1", "1/2-1/2"):
                continue
            body = re.sub(r"\{[^}]*\}", "", g[g.rfind("]\n") + 2:])
            game = chess.pgn.read_game(io.StringIO(body))
            b = game.end().board()
            ply = game.end().ply()
            assert not h.get("PlyCount") or int(h["PlyCount"]) == ply, (s, h.get("Round"), h.get("PlyCount"), ply)
            games.append({"s": s, "n": sum(x["s"] == s for x in games) + 1, "r": h.get("Round"), "w": nomo(h["White"]), "b": nomo(h["Black"]), "res": h["Result"],
                          "ply": ply, "mato": b.is_checkmate(), "fino": h.get("TerminationDetails", ""),
                          "dato": h.get("Date", ""), "dauro": h.get("GameDuration", ""), "_g": game})
    sezonoj = []
    for s in sorted({g["s"] for g in games}):
        gs = [g for g in games if g["s"] == s]
        pt = collections.Counter()
        for g in gs:
            a, z = {"1-0": (1, 0), "0-1": (0, 1), "1/2-1/2": (0.5, 0.5)}[g["res"]]
            pt[g["w"]] += a
            pt[g["b"]] += z
        (v, pv), (dua, pd) = pt.most_common(2)
        sezonoj.append({"s": s, "jaro": gs[0]["dato"][:4], "venkinto": v, "dua": dua, "poentoj": [pv, pd],
                        "partioj": len(gs), "venkoj": sum(g["res"] != "1/2-1/2" for g in gs),
                        "matoj": sum(g["mato"] for g in gs)})
    dec = [g for g in games if g["res"] != "1/2-1/2"]
    rem = [g for g in games if g["res"] == "1/2-1/2"]

    def ero(g):
        e = {k: v for k, v in g.items() if k != "_g"}
        e["movoj"] = (g["ply"] + 1) // 2
        e["san"] = g["_g"].accept(chess.pgn.StringExporter(headers=False, comments=False, variations=False)).replace("\n", " ")
        return e
    rek = {"mallongaj_venkoj": [ero(g) for g in sorted(dec, key=lambda g: g["ply"])[:6]],
           "mallongaj_matoj": [ero(g) for g in sorted([g for g in dec if g["mato"]], key=lambda g: g["ply"])[:4]],
           "mallongaj_remizoj": [ero(g) for g in sorted(rem, key=lambda g: g["ply"])[:5]],
           "longaj": [ero(g) for g in sorted(games, key=lambda g: -g["ply"])[:6]],
           "longaj_venkoj": [ero(g) for g in sorted(dec, key=lambda g: -g["ply"])[:3]]}
    finoj = collections.Counter(("mato" if g["mato"] else re.sub(r"\d+", "N", g["fino"]).lower()) for g in dec)
    finoj_r = collections.Counter(re.sub(r"\d+", "N", g["fino"]).lower() for g in rem)
    out = {"_noto": "Faris tools/tcec_datumoj.py el la PGN de TCEC (CC BY-SA 3.0). Kontrolo: videos/komputila/faktoj.md.",
           "sezonoj": sezonoj, "rekordoj": rek, "finoj_venkoj": finoj.most_common(), "finoj_remizoj": finoj_r.most_common(),
           "sumo": {"partioj": len(games), "venkoj": len(dec), "matoj": sum(g["mato"] for g in dec)}}
    (RADIK / "data/tcec.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out["sumo"], "| matoj laŭ sezono:", {x["s"]: x["matoj"] for x in sezonoj if x["matoj"]})
    print("finoj de venkoj:", finoj.most_common(8))
    print("finoj de remizoj:", finoj_r.most_common(8))
    mis = [(g["s"], g["r"]) for g in dec if g["mato"] != ("mates" in g["fino"])]
    print("mato ≠ TerminationDetails:", mis[:10], len(mis))


if __name__ == "__main__":
    main(*sys.argv[1:2])
