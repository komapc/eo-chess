"""Оценки Stockfish для каждого узла партии (главное продолжение и варианты) → evals.json в папке ролика.

Запуск из корня проекта:  .venv/bin/python -I tools/evals.py videos/01-partio-1 [глубина=20]
Индексы узлов — как у просмотрщика на сайте (tools/partioj_site.nodes_of): 0..N главное продолжение, дальше варианты.
Формат: [{"cp": сантипешки за белых | null, "mate": ходов до мата (+ белые матуют) | null}, …]. Движок: /usr/games/stockfish.
Если есть esploro/sesse.json (JSON партии с analysis.sesse.net), главное продолжение берётся оттуда:
score_history[i] — позиция после i полуходов, конечная — поле score («m»/«t» — мат / таблицы, без знака: знак — у
предыдущей оценки). Ещё — архив Sesse esploro/sesse-historio.json (tools/sesse_historio.py).
Пропуски главной линии — из esploro/cloud-eval.json (облако Lichess), если есть; остальное и
варианты — локальный Stockfish.
"""
import json
import re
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
    hp = d / "esploro" / "sesse-historio.json"    # архив Sesse (tools/sesse_historio.py) — где нет живого снимка
    if hp.exists():
        for k, v in json.loads(hp.read_text(encoding="utf-8")).items():
            sc = v.get("score")
            if isinstance(sc, str):               # иногда в архиве строка «Score: +0.16» вместо ["cp", 16]
                m = re.search(r"([+-]?\d+(?:\.\d+)?)", sc)
                sc = ["cp", round(float(m.group(1)) * 100)] if m and "M" not in sc else None
            if sc:
                sesse.setdefault(int(k), sc)
    cloud = {}                                    # esploro/cloud-eval.json (облако Lichess): ключ — полуходы до позиции
    cp_ = d / "esploro" / "cloud-eval.json"
    if cp_.exists():
        cloud = {int(k): v["pvs"][0] for k, v in json.loads(cp_.read_text(encoding="utf-8")).items() if v.get("pvs")}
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
            if kind in ("m", "t"):                # мат / выигрыш по таблицам: число без знака — знак берём
                prev = out[-1] if out else {"cp": 0, "mate": None}       # у предыдущей оценки главной линии
                sgn = -1 if (prev["mate"] or prev["cp"] or 0) < 0 else 1
                out.append({"cp": None, "mate": sgn * val})
            else:
                out.append({"cp": 0 if kind == "d" else val, "mate": None})
            print(i, n.get("s", "—"), out[-1], "sesse", flush=True)
            continue
        if n["m"] and ply in cloud:
            out.append({"cp": cloud[ply].get("cp"), "mate": cloud[ply].get("mate")})
            print(i, n.get("s", "—"), out[-1], "nubo", flush=True)
            continue
        s = eng.analyse(b, chess.engine.Limit(depth=int(depth)))["score"].white()
        out.append({"cp": s.score(), "mate": s.mate()})
        print(i, n.get("s", "—"), out[-1], flush=True)
    eng.quit()
    (d / "evals.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"preta: {d / 'evals.json'} ({len(out)} nodoj, profundo {depth})")


if __name__ == "__main__":
    main(*sys.argv[1:])
