"""Архив Sesse: анализ каждой позиции партии уже после неё — https://analysis.sesse.net/history/move<P>-<FEN>.json
(P — полуходов до позиции, в FEN пробелы → «_», «/» → «-»; так страницу листает сам analysis.sesse.net).

Запуск (из корня проекта):  .venv/bin/python -I tools/sesse_historio.py videos/11-partio-11
Берёт главное продолжение из partio-N.pgn в папке ролика, пишет esploro/sesse-historio.json:
  {"<полуходы>": {"score": ["cp", -840] | ["m"/"t", N без знака] | ["d", 0], "depth": "...", "pv": [...]}}
Позиций, которых у Sesse нет (404), в файле нет — их добирает evals.py из облака Lichess или Stockfish.
"""
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import chess.pgn

URL = "https://analysis.sesse.net/history/move{}-{}.json"


def fetch(ply, fens):
    for fen in dict.fromkeys(fens):                       # en passant: python-chess пишет «-», chess.js — поле
        url = URL.format(ply, fen.replace(" ", "_").replace("/", "-"))
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "eo-chess-research"})
            d = json.load(urllib.request.urlopen(req, timeout=30))
            return ply, {"score": d.get("score"), "depth": d.get("depth"), "pv": d.get("pv")}
        except Exception:
            continue
    return ply, None


def main(video_dir):
    d = Path(video_dir)
    pgn = next(d.glob("partio-*.pgn"))
    g = chess.pgn.read_game(open(pgn, encoding="utf-8"))
    b = g.board()
    fens = {0: (b.fen(), b.fen(en_passant="fen"))}
    for i, mv in enumerate(g.mainline_moves(), 1):
        b.push(mv)
        fens[i] = (b.fen(), b.fen(en_passant="fen"))
    with ThreadPoolExecutor(4) as ex:
        got = dict(ex.map(lambda p: fetch(p, fens[p]), fens))
    out = {str(p): v for p, v in sorted(got.items()) if v}
    (d / "esploro").mkdir(exist_ok=True)
    (d / "esploro" / "sesse-historio.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"{len(out)} el {len(fens)} pozicioj; mankas: {[p for p, v in sorted(got.items()) if not v]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
