"""Оценки Stockfish для каждого узла партии (главное продолжение и варианты) → evals.json в папке ролика.

Запуск из корня проекта:  .venv/bin/python -I tools/evals.py videos/01-partio-1 [глубина=20]
Индексы узлов — как у просмотрщика на сайте (tools/partioj_site.nodes_of): 0..N главное продолжение, дальше варианты.
Формат: [{"cp": сантипешки за белых | null, "mate": ходов до мата (+ белые матуют) | null}, …]. Движок: /usr/games/stockfish.
Если есть esploro/sesse.json (JSON партии с analysis.sesse.net), главное продолжение берётся оттуда:
score_history[i] — позиция после i полуходов, конечная — поле score. Пропуски и варианты считает локальный Stockfish.
"""
import json
import sys
from pathlib import Path

import chess
import chess.engine
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from partioj_site import nodes_of  # noqa: E402


def main(video_dir, depth="20"):
    d = Path(video_dir)
    game = chess.pgn.read_game(open(d / "analizo.pgn", encoding="utf-8"))
    nodes = nodes_of(game)
    sesse = {}
    sp = d / "esploro" / "sesse.json"
    if sp.exists():
        sj = json.loads(sp.read_text(encoding="utf-8"))
        sesse = {int(k): v for k, v in sj["score_history"].items()}
        sesse[len(sj["position"]["history"])] = sj["score"]
    eng = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
    eng.configure({"Threads": 2, "Hash": 256})
    out = []
    for i, n in enumerate(nodes):
        b = chess.Board(n["f"])
        if b.is_game_over():
            out.append({"cp": 0 if not b.is_checkmate() else None,
                        "mate": None if not b.is_checkmate() else (0 if b.turn == chess.BLACK else -0)})
            continue
        ply = b.ply()
        if n["m"] and ply in sesse:
            kind, val = sesse[ply][0], sesse[ply][1]
            out.append({"cp": None, "mate": val} if kind == "m" else {"cp": 0 if kind == "d" else val, "mate": None})
            print(i, n.get("s", "—"), out[-1], "sesse", flush=True)
            continue
        s = eng.analyse(b, chess.engine.Limit(depth=int(depth)))["score"].white()
        out.append({"cp": s.score(), "mate": s.mate()})
        print(i, n.get("s", "—"), out[-1], flush=True)
    eng.quit()
    (d / "evals.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"preta: {d / 'evals.json'} ({len(out)} nodoj, profundo {depth})")


if __name__ == "__main__":
    main(*sys.argv[1:])
