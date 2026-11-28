"""Партия матча → справка с фактами и карточки досок для ролика.

Запуск (из корня проекта):
  .venv/bin/python -I tools/partio.py elsxuti [data/wcc2026.pgn]
      — весь матч из трансляции Lichess (та же, что на сайте: qfkdt8mn) + даты туров в data/wcc2026-rondoj.json.
  .venv/bin/python -I tools/partio.py faktoj <pgn> <N> [выход.md]
      — справка: кто чем играл, дебют, итог, оценки движка Lichess (%eval), время на часах (%clk).
  .venv/bin/python -I tools/partio.py bildoj <pgn> <N> <папка> <ход> [<ход> …] [--nomo=p01]
      — карточки <nomo>-a.png, <nomo>-b.png… (в videovico это одна «группа»: без растворения между ними).
Ход: «23» — после 23-го хода белых, «23...» — после 23-го хода чёрных, «0» — начальная позиция;
«+» в конце — стрелка следующего хода партии («54...+»).
Партия ищется по [Round] («3» или «3.1»), не по [Date]. Незаконченную (Result «*») скрипт не берёт.
Справка — только данные (оценки движка Lichess и часы); своих выводов о позиции в ней нет.
Проверка на прошлом матче:  … faktoj data/wcc2024.pgn 14   (55.Rf2 должен оказаться зевком).
"""
import datetime
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chess  # noqa: E402
import chess.pgn  # noqa: E402
import chess.svg  # noqa: E402
from PIL import ImageFont  # noqa: E402

from cards_00 import ACCENT, ACCENT2, MUTED, TEXT, board_png, canvas, font, header  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TOUR = "qfkdt8mn"
# Короткие имена по FIDE ID, как на сайте (app.js): источники пишут имена по-разному
KNOWN = {"46616543": "Gukesh", "14205483": "Sindarov", "8603677": "Ding Liren"}
CITY = {"Singapore": "Singapuro", "Geneva": "Ĝenevo", "Genève": "Ĝenevo"}
FIG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)   # есть ♔♕♖♗♘
FIGS = dict(zip("KQRBN", "♔♕♖♗♘"))
# [TimeControl] в трансляции 2026 — «40/7200:20/3600:900+30», а по регламенту FIDE (fide.com, объявление о матче):
# 120 мин на 40 ходов, затем 30 мин до конца, +30 с за ход с 41-го. Берём регламент.
TC_FIX = {"FIDE World Chess Championship 2026": "40/7200:1800+30"}
JUDGE = [(0.3, "зевок"), (0.2, "ошибка"), (0.1, "неточность")]   # пороги Lichess, шансы на шкале −1…+1


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "eo-chess-tools"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")


def save(path, text):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def dates_file(pgn):
    return Path(pgn).with_name(Path(pgn).stem + "-rondoj.json")


def fetch(out):
    """PGN всего матча + даты туров (по женевскому времени) из /api/broadcast/<tour>:
    в [Date] трансляции 2026 стоит дата её создания (11.11), а не дата партии."""
    out = Path(out)
    data = get(f"https://lichess.org/api/broadcast/{TOUR}.pgn")
    info = json.loads(get(f"https://lichess.org/api/broadcast/{TOUR}"))
    geneva = datetime.timezone(datetime.timedelta(hours=1))          # CET; матч целиком в ноябре–декабре
    dates = {}
    for i, r in enumerate(info.get("rounds", []), 1):
        m = re.search(r"\d+", r.get("name", ""))
        if r.get("startsAt"):
            d = datetime.datetime.fromtimestamp(r["startsAt"] / 1000, geneva)
            dates[m.group() if m else str(i)] = d.strftime("%d.%m.%Y")
    save(out, data)
    save(dates_file(out), json.dumps(dates, ensure_ascii=False, indent=1))
    rounds = re.findall(r'\[Round "([^"]*)"\][\s\S]*?\[Result "([^"]*)"\]', data)
    print(f"{out}: {len(rounds)} partio(j):", " ".join(f"{r}={res}" for r, res in rounds) or "—")


def load(pgn, n):
    found = []
    with open(pgn, encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)):
            if g.headers.get("Round", "").split(".")[0] == str(n):
                found.append(g)
    if len(found) != 1:
        raise SystemExit(f"партия {n}: в {pgn} найдено {len(found)}")
    g = found[0]
    if g.headers.get("Result", "*") == "*":
        raise SystemExit(f"партия {n} ещё не закончена (Result «*») — подождать и снова скачать")
    return g


def short(h, color):
    fid = h.get(f"{color}FideId", "")
    if fid in KNOWN:
        return KNOWN[fid]
    name = h.get(color, "?")
    return " ".join(reversed([x.strip() for x in name.split(",")])) if "," in name else name


def nodes(g):
    """[(ply, node)] по главной линии; ply 1 = первый ход белых."""
    out, n, k = [], g, 0
    while n.variations:
        n = n.variations[0]
        k += 1
        out.append((k, n))
    return out


def label(ply, san, fig=False):
    if fig:
        san = re.sub(r"[KQRBN]", lambda m: FIGS[m.group()], san)
    n = (ply + 1) // 2
    return f"{n}. {san}" if ply % 2 else f"{n}... {san}"


def ev_text(sc):
    w = sc.white()
    if w.is_mate():
        return f"#{w.mate()}"
    return f"{w.score() / 100:+.2f}".replace("-", "−")


def chances(sc):
    """Шансы белых по формуле Lichess: −1…+1."""
    w = sc.white()
    cp = max(-1000, min(1000, w.score(mate_score=100000)))
    return 2 / (1 + math.exp(-0.00368208 * cp)) - 1


def increment(tc):
    """(секунды, с какого хода) из [TimeControl]: «…increment of 30 seconds … from move 41» или «40/7200:1800+30»."""
    m = re.search(r"increment of (\d+) seconds.*?move (\d+)", tc)
    if m:
        return int(m.group(1)), int(m.group(2))
    periods = tc.strip().split(":")
    m = re.fullmatch(r"\d+\+(\d+)", periods[-1])
    if m and all(re.fullmatch(r"\d+/\d+", x) for x in periods[:-1]):
        return int(m.group(1)), sum(int(x.split("/")[0]) for x in periods[:-1]) + 1
    return 0, 1


def first_control(tc):
    m = re.match(r"(\d+)/\d+", tc.strip()) or re.search(r"first (\d+) moves", tc)
    return int(m.group(1)) if m else 40


def mmss(s):
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def facts(g, n, dates=None):
    h = g.headers
    N = nodes(g)
    wn, bn = short(h, "White"), short(h, "Black")
    end = N[-1][1].board()
    if end.is_checkmate():
        how = "мат"
    elif end.is_stalemate():
        how = "пат"
    elif end.is_insufficient_material():
        how = "недостаточно материала"
    elif end.is_repetition(3):
        how = "троекратное повторение позиции"
    elif end.halfmove_clock >= 100:
        how = "правило 50 ходов"
    elif h["Result"] == "1/2-1/2":
        how = "ничья по соглашению (так по PGN; проверить)"
    else:
        how = "сдача или просрочка времени (PGN их не различает)"
    L = [f"# Партия {n}: {wn} – {bn}, {h['Result']}", "",
         f"- {dates[str(n)] if dates and str(n) in dates else h.get('Date', '?') + ' (из [Date]; в трансляции 2026 это не дата партии)'}, {h.get('Site', '?')}",
         f"- Белые: {h.get('White')} ({h.get('WhiteElo', '?')}), чёрные: {h.get('Black')} ({h.get('BlackElo', '?')})",
         f"- Дебют: {h.get('ECO', '?')} {h.get('Opening', '')} (название с Lichess)" if h.get("Opening", "?") != "?"
         else "- Дебют: в PGN не указан",
         f"- {(N[-1][0] + 1) // 2} ходов; конец: {how}",
         f"- Последние ходы: {' '.join(label(k, nd.parent.board().san(nd.move)) for k, nd in N[-6:])}",
         f"- {h.get('GameURL', h.get('Site', ''))}", ""]

    E = [(k, nd, nd.eval()) for k, nd in N]
    have = [e for e in E if e[2] is not None]
    if not have:
        L += ["## Оценки движка", "", "В PGN нет %eval — Lichess ещё не посчитал. Скачать позже снова.", ""]
    else:
        L += ["## Оценка движка Lichess (в пешках; + = лучше белым)", "", "| после хода | оценка |", "|---|---|"]
        for mv in (10, 20, 30, 40, 50, 60):
            k = 2 * mv
            hit = [e for e in have if e[0] == k]
            if hit:
                L.append(f"| {mv} | {ev_text(hit[0][2])} |")
        L += [f"| конец ({label(have[-1][0], have[-1][1].parent.board().san(have[-1][1].move))}) | {ev_text(have[-1][2])} |", ""]
        bad = []
        for (k0, _, e0), (k1, nd, e1) in zip(E, E[1:]):
            if e0 is None or e1 is None:
                continue
            white_moved = k1 % 2 == 1
            loss = (chances(e0) - chances(e1)) * (1 if white_moved else -1)
            kind = next((name for t, name in JUDGE if loss >= t), None)
            if kind:
                bad.append((k1, nd, e0, e1, loss, kind))
        L += ["## Ошибки по порогам Lichess (пересчитано из %eval)", "",
              "Потеря шансов на победу ходившего (шкала −1…+1): неточность ≥ 0,1, ошибка ≥ 0,2, зевок ≥ 0,3. "
              "Это пересчёт по оценкам из PGN, не разметка самого Lichess — пометки там могут слегка отличаться.", ""]
        if bad:
            L += ["| ход | кто | оценка до → после | потеря | |", "|---|---|---|---|---|"]
            for k1, nd, e0, e1, loss, kind in bad:
                who = wn if k1 % 2 else bn
                L.append(f"| {label(k1, nd.parent.board().san(nd.move))} | {who} | {ev_text(e0)} → {ev_text(e1)} "
                         f"| {loss:.2f} | {kind} |")
        else:
            L.append("Ни одной.")
        L.append("")

    tc = TC_FIX.get(h.get("BroadcastName", ""), h.get("TimeControl", ""))
    tc_note = " (по регламенту FIDE; в [TimeControl] трансляции стоит другое)" if tc != h.get("TimeControl", "") else ""
    inc, inc_from = increment(tc)
    C = [(k, nd, nd.clock()) for k, nd in N]
    if not any(c for _, _, c in C):
        L += ["## Часы", "", "В PGN нет %clk.", ""]
    else:
        L += ["## Часы (%clk — остаток после хода)", ""]
        thinks, low = [], {}
        last = {}
        fc = first_control(tc)
        for k, nd, c in C:
            if c is None:
                continue
            side = k % 2
            mv = (k + 1) // 2
            if side in last:
                t = last[side] - c + (inc if mv >= inc_from else 0)
                if 0 <= t < 3 * 3600:
                    thinks.append((t, k, nd))
            last[side] = c
            if mv <= fc and (side not in low or c < low[side][0]):
                low[side] = (c, k)
        L.append(f"Контроль {tc}{tc_note} → добавка {inc} с за ход с {inc_from}-го хода. "
                 "Раздумья = разница часов между своими ходами + добавка; ходы, после которых добавили время, не считаются.")
        L.append("")
        L.append("Самые долгие раздумья:")
        for t, k, nd in sorted(thinks, key=lambda x: (-x[0], x[1]))[:5]:
            L.append(f"- {label(k, nd.parent.board().san(nd.move))} ({wn if k % 2 else bn}) — {mmss(t)}")
        L.append("")
        for side, name in ((1, wn), (0, bn)):
            if side in low:
                c, k = low[side]
                L.append(f"- Меньше всего времени до {fc}-го хода у {name}: {mmss(c)} после {(k + 1) // 2}-го хода")
        fin = {k % 2: c for k, _, c in C if c is not None}
        L.append(f"- На часах в конце: {wn} {mmss(fin.get(1, 0))}, {bn} {mmss(fin.get(0, 0))}")
        L.append("")

    L += ["## Конечная позиция", "", f"`{end.fen()}`", ""]
    if have:
        sug = []
        for k1, *_ in (bad if have else [])[:6]:
            k0 = k1 - 1
            sug.append(f"{(k0 + 1) // 2}{'' if k0 % 2 else '...'}+" if k0 else "0+")
        sug.append(f"{(N[-1][0] + 1) // 2}{'' if N[-1][0] % 2 else '...'}")
        L += ["Позиции для карточек (перед каждой ошибкой со стрелкой хода, и конец):", "",
              f"`… bildoj <pgn> {n} <папка> {' '.join(sug)}`", ""]
    return "\n".join(L)


def parse_ply(s):
    arrow = s.endswith("+")
    s = s.rstrip("+")
    m = re.fullmatch(r"(\d+)(\.\.\.|…)?", s)
    if not m:
        raise SystemExit(f"не понял ход «{s}»: нужно «23», «23...» или «0»")
    mv = int(m.group(1))
    return (0 if mv == 0 else 2 * mv - (0 if m.group(2) else 1)), arrow


def card(out, stem, g, n, ply, arrow, dates=None):
    h = g.headers
    N = nodes(g)
    if ply > N[-1][0]:
        raise SystemExit(f"в партии {n} только {N[-1][0]} полуходов")
    nd = g if ply == 0 else N[ply - 1][1]
    board = nd.board()
    arrows = []
    if arrow:
        if not nd.variations:
            raise SystemExit(f"после полухода {ply} ходов больше нет — стрелку не нарисовать")
        nx = nd.variations[0].move
        arrows = [chess.svg.Arrow(nx.from_square, nx.to_square, color="#E8A33Dcc")]
    img, d = canvas()
    header(d)
    b = board_png(board, 900, arrows=arrows, lastmove=nd.move if ply else None)
    img.paste(b, (96, 140), b)
    x = 1060
    ev = nd.eval() if ply else None
    if ev is not None:                       # полоса оценки справа от доски, как в board_card (cards_00_video.py)
        bx, by, bw, bh = 1010, 160, 26, 860
        share = (chances(ev) + 1) / 2
        d.rectangle([bx, by, bx + bw, by + bh], fill=(30, 30, 30), outline=MUTED, width=2)
        d.rectangle([bx + 2, by + bh - int(bh * share), bx + bw - 2, by + bh - 2], fill=(238, 238, 210))
        d.text((bx - 6, by + bh + 8), ev_text(ev).replace("−", "-"), font=font(26, True), fill=MUTED)   # в Noto Bold нет «−»
        x = 1080
    site = re.split(r"[ ,]", h.get("Site", "?"))[0]
    city = CITY.get(site, site)
    if dates and str(n) in dates:
        date = dates[str(n)]
    else:
        y, mo, dd = (h.get("Date", "????.??.??").split(".") + ["?", "?"])[:3]
        date = f"{dd}.{mo}.{y}"
    sub = f"Partio {n} · {city}, {date}"
    if ply == N[-1][0]:
        sub += " · " + h["Result"].replace("1/2", "½").replace("-", "–")
    d.text((x, 160), f"{short(h, 'White')} – {short(h, 'Black')}", font=font(56, True), fill=TEXT)
    d.text((x, 240), sub, font=font(38), fill=MUTED)
    if ply:
        d.text((x, 350), label(ply, nd.parent.board().san(nd.move), fig=True), font=FIG, fill=ACCENT2)
    if arrow:
        nx_lbl = label(ply + 1, board.san(nd.variations[0].move), fig=True)
        d.text((x, 450), "→ " + nx_lbl, font=FIG, fill=ACCENT)
    img.save(out / f"{stem}.png")


def main(a):
    opts = dict(x[2:].split("=", 1) for x in a if x.startswith("--") and "=" in x)
    a = [x for x in a if not x.startswith("--")]
    cmd = a[0] if a else ""
    if cmd == "elsxuti":
        fetch(a[1] if len(a) > 1 else ROOT / "data/wcc2026.pgn")
    elif cmd == "faktoj":
        g = load(a[1], int(a[2]))
        df = dates_file(a[1])
        txt = facts(g, int(a[2]), json.loads(df.read_text(encoding="utf-8")) if df.exists() else None)
        if len(a) > 3:
            Path(a[3]).write_text(txt, encoding="utf-8")
            print("preta:", a[3])
        else:
            print(txt)
    elif cmd == "bildoj":
        n = int(a[2])
        g = load(a[1], n)
        out = Path(a[3])
        out.mkdir(parents=True, exist_ok=True)
        stem = opts.get("nomo", f"p{n:02d}")
        df = dates_file(a[1])
        dates = json.loads(df.read_text(encoding="utf-8")) if df.exists() else None
        for i, s in enumerate(a[4:]):
            ply, arrow = parse_ply(s)
            card(out, f"{stem}-{chr(ord('a') + i)}", g, n, ply, arrow, dates)
            print(f"{stem}-{chr(ord('a') + i)}.png ← {s}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
