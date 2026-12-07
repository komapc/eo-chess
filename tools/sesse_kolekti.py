"""Снимки Sesse во время партии: история оценок целиком, а не только хвост.

Запуск (из корня проекта, отвязанным от терминала):
    setsid nohup .venv/bin/python -I tools/sesse_kolekti.py 12 --ekde=15:55 > videos/12-partio-12/esploro/sesse.log 2>&1 &

Каждые --intervalo секунд (по умолчанию 120) берёт https://analysis.sesse.net/analysis.pl и, если на нём
партия N (фамилия белых из data/wcc2026.pgn), сливает его в videos/<N-папка>/esploro/sesse.json:
  score_history — объединение всех снимков (свежие значения Sesse важнее; оценка текущей позиции
  тоже записывается под её номером полухода, если у Sesse для неё ещё нет своей);
  остальные поля — из последнего снимка (их читает tools/evals.py).
Останавливается через 2 снимка после появления результата партии или в --gxis (по умолчанию 23:59).
"""
import json
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "https://analysis.sesse.net/analysis.pl"


def white_surname(n):
    import chess.pgn
    with open(ROOT / "data" / "wcc2026.pgn") as f:
        while (g := chess.pgn.read_game(f)):
            if g.headers.get("Round", "").split(".")[0] == str(n):
                return g.headers["White"].split(",")[0].split()[0]
    sys.exit(f"partio {n} ne trovita en data/wcc2026.pgn")


def wait_until(hhmm):
    h, m = map(int, hhmm.split(":"))
    while (now := datetime.now()).hour * 60 + now.minute < h * 60 + m:
        time.sleep(30)


def main():
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    n = int(pos[0])
    step = int(opt.get("intervalo", 120))
    end = opt.get("gxis", "23:59")
    dirs = sorted(ROOT.glob(f"videos/{n:02d}-partio-{n}")) or [ROOT / "videos" / f"{n:02d}-partio-{n}"]
    out = dirs[0] / "esploro" / "sesse.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    white = white_surname(n)
    merged = json.loads(out.read_text()) if out.exists() else None
    hist = {int(k): v for k, v in (merged or {}).get("score_history", {}).items()}
    if "ekde" in opt:
        wait_until(opt["ekde"])
    after_result = 0
    while True:
        now = datetime.now().strftime("%H:%M")
        if now >= end:
            print(now, "fino (horo)", flush=True)
            break
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "eo-chess-research"})
            d = json.load(urllib.request.urlopen(req, timeout=30))
            p = d["position"]
            if white.lower() not in (p.get("player_w") or "").lower():
                print(now, "alia partio:", p.get("player_w"), "–", p.get("player_b"), flush=True)
            else:
                ply = len(p["history"])
                for k, v in d.get("score_history", {}).items():
                    hist[int(k)] = v
                if ply not in d.get("score_history", {}) and d.get("score"):
                    hist.setdefault(ply, d["score"])
                d["score_history"] = {str(k): hist[k] for k in sorted(hist)}
                tmp = out.with_suffix(".tmp")
                tmp.write_text(json.dumps(d, ensure_ascii=False))
                tmp.replace(out)
                res = p.get("result")
                print(now, f"polmovo {ply}, taksoj {len(hist)}, rezulto {res}", flush=True)
                if res and res != "*":
                    after_result += 1
                    if after_result >= 2:
                        print(now, "fino (rezulto)", flush=True)
                        break
        except Exception as e:  # сеть/JSON: просто следующий снимок
            print(now, "eraro:", e, flush=True)
        time.sleep(step)


if __name__ == "__main__":
    main()
