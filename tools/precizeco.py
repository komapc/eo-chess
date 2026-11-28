"""Точность игры (accuracy) по формуле Lichess из оценок Stockfish (evals.json, главная линия).

Запуск:  python3 -I tools/precizeco.py videos/01-partio-1   → печатает и пишет precizeco.json
Формула: lichess.org/page/accuracy (Win% из сантипешек, точность хода из потери Win%,
итог — среднее взвешенного по волатильности и гармонического).
"""
import json
import math
import statistics
import sys
from pathlib import Path


def win(e):
    cp = 1000 * (1 if e["mate"] > 0 else -1) if e["mate"] is not None else max(-1000, min(1000, e["cp"]))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def main(d):
    d = Path(d)
    ev = json.loads((d / "evals.json").read_text())
    nodes = json.loads((d / "nodoj.json").read_text()) if (d / "nodoj.json").exists() else None
    n_main = next(i for i in range(1, len(ev)) if i >= len(ev) or (nodes and not nodes[i]["m"])) if nodes else 77
    w = [win(e) for e in ev[:n_main]]                     # Win% белых после каждого полухода, w[0] — старт
    acc = []
    for i in range(1, len(w)):
        white = i % 2 == 1
        before, after = (w[i - 1], w[i]) if white else (100 - w[i - 1], 100 - w[i])
        a = 100.0 if after >= before else 103.1668100711649 * math.exp(-0.04354415386753951 * (before - after)) - 3.166924740191411
        acc.append(max(0.0, min(100.0, a)))
    win_sz = max(2, min(8, len(acc) // 10))
    weights = []
    for i in range(len(acc)):
        lo = max(0, min(i, len(w) - win_sz))
        weights.append(max(0.5, min(12.0, statistics.pstdev(w[lo:lo + win_sz]))))
    res = {}
    for name, par in (("blanko", 0), ("nigro", 1)):
        a = [x for i, x in enumerate(acc) if i % 2 == par]
        ws = [x for i, x in enumerate(weights) if i % 2 == par]
        wm = sum(x * y for x, y in zip(a, ws)) / sum(ws)
        hm = len(a) / sum(1 / max(x, 1e-6) for x in a)
        res[name] = round((wm + hm) / 2, 1)
    (d / "precizeco.json").write_text(json.dumps(res))
    print(res, f"({len(acc)} duonmovoj, Stockfish laŭ evals.json)")


if __name__ == "__main__":
    main(*sys.argv[1:])
