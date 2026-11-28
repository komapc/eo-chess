"""Аннотированная партия: проверка ходов, время с часов Lichess, проверка вариантов облачной оценкой Lichess.

Запуск (из корня проекта):
  .venv/bin/python -I tools/analizo.py <analizo.pgn> <N> [--pgn=data/wcc2026.pgn] [--eligo=<выход.pgn>]

<analizo.pgn> — партия с комментариями и вариантами, написанная вручную (без %clk/%eval).
Скрипт:
  1) проверяет, что все ходы (и в вариантах) легальны, а главная линия совпадает с партией N из трансляции;
  2) переносит [%clk] из трансляции в главную линию и заголовки трансляции (Event, Site, Date, Elo…);
  3) для конца каждого варианта спрашивает облачную оценку Lichess (api/cloud-eval) и печатает таблицу:
     оценка в конце варианта (+ = лучше белым), глубина, лучшее продолжение; рядом — оценка партии (%eval) на том же ходу.
  Ответы облака кешируются в <папка analizo.pgn>/nubo.json (повторный запуск не ходит в сеть).
Выход по умолчанию: <папка>/partio-<N>.pgn — для сайта и импорта в студию Lichess.
"""
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
KEEP = ["Event", "Site", "Date", "Round", "White", "Black", "Result", "WhiteElo", "BlackElo",
        "WhiteFideId", "BlackFideId", "TimeControl", "ECO", "Opening"]


def find_game(path, n):
    with open(path, encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)) is not None:
            if g.headers.get("Round", "").split(".")[0] == str(n):
                return g
    sys.exit(f"{path}: нет партии с [Round] {n}")


def read_one(path):
    text = Path(path).read_text(encoding="utf-8")
    g = chess.pgn.read_game(io.StringIO(text))
    if g is None:
        sys.exit(f"{path}: партия не прочиталась")
    if g.errors:
        for e in g.errors:
            print("ОШИБКА PGN:", e)
        sys.exit(1)
    return g


def cloud(fen, cache):
    key = " ".join(fen.split()[:4])           # без счётчиков ходов
    if key in cache:
        return cache[key]
    u = "https://lichess.org/api/cloud-eval?" + urllib.parse.urlencode({"fen": fen, "multiPv": 1})
    req = urllib.request.Request(u, headers={"User-Agent": "eo-chess-script"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        pv = d["pvs"][0]
        res = {"depth": d["depth"], "cp": pv.get("cp"), "mate": pv.get("mate"), "pv": pv["moves"]}
    except urllib.error.HTTPError as e:
        res = {"http": e.code}
    time.sleep(1.1)
    cache[key] = res
    return res


def fmt_eval(res):
    if "http" in res:
        return f"нет в облаке ({res['http']})", ""
    ev = f"#{res['mate']}" if res["mate"] is not None else f"{res['cp'] / 100:+.2f}"
    return ev, f"d{res['depth']}"


def pv_san(board, uci_line, k=5):
    b = board.copy()
    out = []
    for u in uci_line.split()[:k]:
        m = chess.Move.from_uci(u)
        if m not in b.legal_moves:
            break
        out.append(b.san(m))
        b.push(m)
    return " ".join(out)


def label(node):
    b = node.parent.board()
    num = b.fullmove_number
    return f"{num}{'.' if b.turn == chess.WHITE else '...'}{node.san()}"


def line_text(start):
    parts, n = [], start
    while True:
        parts.append(label(n))
        if not n.variations:
            return " ".join(parts), n
        n = n.variations[0]


def main():
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if len(pos) != 2:
        sys.exit(__doc__)
    src, n = Path(pos[0]), pos[1]
    ref = find_game(ROOT / opt.get("pgn", "data/wcc2026.pgn"), n)
    ana = read_one(src)

    # 1) главная линия = партия трансляции
    a_main = [m.uci() for m in ana.mainline_moves()]
    r_main = [m.uci() for m in ref.mainline_moves()]
    if a_main != r_main:
        k = next((i for i, (x, y) in enumerate(zip(a_main, r_main)) if x != y), min(len(a_main), len(r_main)))
        sys.exit(f"Главная линия расходится с трансляцией на полуходе {k + 1}: "
                 f"{a_main[k:k + 3]} против {r_main[k:k + 3]} (длины {len(a_main)} и {len(r_main)})")

    # 2) часы и заголовки
    refnodes = list(ref.mainline())
    for an, rn in zip(ana.mainline(), refnodes):
        if rn.clock() is not None:
            an.set_clock(rn.clock())
    for h in KEEP:                       # свои заголовки (напр. Date) важнее: в трансляции дата бывает неверной
        if h in ref.headers and ana.headers.get(h, "?") in ("?", "????.??.??", ""):
            ana.headers[h] = ref.headers[h]
    ana.headers.setdefault("Annotator", "Ŝakludo (eo.chess.lipu.dev)")
    out = Path(opt.get("eligo", src.parent / f"partio-{n}.pgn"))
    exporter = chess.pgn.StringExporter(headers=True, variations=True, comments=True)
    out.write_text(ana.accept(exporter) + "\n", encoding="utf-8")
    print(f"preta: {out}")

    # 3) облачная проверка вариантов
    cache_p = src.parent / "nubo.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {}
    ref_eval = {}
    for rn in refnodes:
        ev = rn.eval()
        if ev is not None:
            ref_eval[rn.ply()] = ev.white().score(mate_score=100000) / 100
    print("\n| вариант | конец: облако | глубина | дальше | партия (%eval) на том же ходу |")
    print("|---|---|---|---|---|")
    stack = [ana]
    while stack:
        node = stack.pop()
        for i, child in enumerate(node.variations):
            stack.append(child)
            if i == 0:
                continue
            text, end = line_text(child)
            res = cloud(end.board().fen(), cache)
            ev, d = fmt_eval(res)
            cont = pv_san(end.board(), res["pv"]) if "pv" in res else ""
            main_child = node.variations[0]
            pe = ref_eval.get(main_child.ply()) if main_child.is_mainline() else None
            same = f"{label(main_child)}: {pe:+.2f}" if pe is not None else ""
            print(f"| {text} | {ev} | {d} | {cont} | {same} |")
    cache_p.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
