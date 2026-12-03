"""skripto.md ролика → skripto.html для чтения в браузере (тёмная тема, крупный шрифт).

Запуск из корня проекта:  .venv/bin/python -I tools/skripto_html.py videos/01-partio-1
Произносимый текст — обычные абзацы; [EKRANO: …] — серые плашки (не читать); ✂ — оранжевая пунктирная
черта слева (можно выкинуть); *RU: …* — мелкие заметки; списки (Fontoj, Kontrolendaj punktoj) — как есть.
Строки «>» (шапка для редактора) и «---» пропускаются.
"""
import html
import re
import sys
from pathlib import Path

import chess
import chess.pgn
import chess.svg

ROOT = Path(__file__).resolve().parent.parent

CSS = """body{background:#101613;color:#eef2ef;font:22px/1.6 'Noto Sans',sans-serif;margin:0}
main{max-width:900px;margin:0 auto;padding:30px 24px 80px}h1{font-size:34px}
h2{color:#23a55a;margin-top:48px;font-size:28px}h3{color:#8fa397;margin-top:48px}p{margin:12px 0}
.ru{color:#8fa397;font-size:16px}
.ek{color:#8fa397;font-size:15px;background:#1b241f;border-left:3px solid #23a55a;padding:6px 12px;border-radius:6px}
.cut{border-left:3px dashed #e8a33a;padding-left:12px}.sc,.w{color:#e8a33a}
li{font-size:17px;margin:6px 0}code{font-size:15px;color:#cfe}
.bd{display:flex;flex-wrap:wrap;gap:14px;margin:8px 0 4px}.bd figure{margin:0}.bd figcaption{color:#8fa397;font-size:15px;text-align:center}
.bd img{max-width:420px;border-radius:6px}"""


def load_game(d):
    """Партия ролика: <dir>/partio-N.pgn, иначе раунд N из data/wcc2026.pgn (N — из имени папки)."""
    m = re.search(r"partio-(\d+)", d.name)
    if not m:
        return None
    n = m.group(1)
    for path, rnd in ((d / f"partio-{n}.pgn", None), (ROOT / "data" / "wcc2026.pgn", f"{n}.")):
        if path.exists():
            with path.open(encoding="utf-8") as f:
                while (g := chess.pgn.read_game(f)) is not None:
                    if rnd is None or g.headers.get("Round", "").startswith(rnd):
                        return list(g.mainline_moves())
    return None


def boards(cue, moves, d):
    """HTML с досками для плашки [EKRANO: …]: #N → позиция после N полуходов; sagoj/sago — стрелки
    (на последней доске; «ruĝa» → красная), kampoj — подсветка; bildoj/x.png — картинка, если есть."""
    figs = []
    for img in re.findall(r"bildoj/[\w./-]+\.png", cue):
        if (d / img).exists():
            figs.append(f'<figure><img src="{img}"><figcaption>{img}</figcaption></figure>')
    plies = [int(x) for x in re.findall(r"#(\d+)", cue)] if moves else []
    color = "#d33c" if "ruĝa" in cue else "#23a55acc"
    arrows = []
    for grp in re.findall(r"sagoj?:?\s+([^;\]]+)", cue):
        arrows += [chess.svg.Arrow(chess.parse_square(a[:2]), chess.parse_square(a[2:]), color=color)
                   for a in re.findall(r"[a-h][1-8][a-h][1-8]", grp)]
    for grp in re.findall(r"vojo:\s+((?:[a-h][1-8]\s+)+[a-h][1-8])", cue):   # путь (короля) — синие стрелки по шагам
        sq = grp.split()
        arrows += [chess.svg.Arrow(chess.parse_square(a), chess.parse_square(b), color="#3fa9f5cc") for a, b in zip(sq, sq[1:])]
    fill = {}
    for grp in re.findall(r"kampoj:\s+((?:[a-h][1-8][ ,]*)+)", cue):
        fill.update({chess.parse_square(q): "#e8a33a99" for q in re.findall(r"[a-h][1-8]", grp)})
    for i, n in enumerate(plies):
        if n > len(moves):
            continue
        b = chess.Board()
        for m in moves[:n - 1]:
            b.push(m)
        cap = "komenco"
        if n:
            cap = f"#{n} · {b.fullmove_number}{'.' if b.turn else '…'} {b.san(moves[n - 1])}"
            b.push(moves[n - 1])
        last = i == len(plies) - 1
        svg = chess.svg.board(b, lastmove=b.peek() if n else None, size=260,
                              arrows=arrows if last else [], fill=fill if last else {})
        figs.append(f"<figure>{svg}<figcaption>{html.escape(cap)}</figcaption></figure>")
    return f'<div class="bd">{"".join(figs)}</div>' if figs else ""


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s.replace("⚠", '<span class="w">⚠</span>')


def main(video_dir):
    d = Path(video_dir)
    out, in_list = [], False
    moves = load_game(d)
    for line in (d / "skripto.md").read_text(encoding="utf-8").splitlines():
        l = line.strip()
        if in_list and not l.startswith("- "):
            out.append("</ul>")
            in_list = False
        if not l or l == "---" or l.startswith(">"):
            continue
        if l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("### "):
            out.append(f"<h3>{inline(l[4:])}</h3>")
        elif l.startswith("*RU:"):
            out.append(f'<p class="ru">{inline(l.strip("*"))}</p>')
        elif l.startswith("[EKRANO"):
            out.append(f'<p class="ek">{inline(l)}</p>' + boards(l, moves, d))
        elif l.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(l[2:])}</li>")
        elif l.startswith("✂"):
            out.append(f'<p class="cut"><span class="sc">✂</span> {inline(l[1:].strip())}</p>')
        else:
            out.append(f"<p>{inline(l)}</p>")
    if in_list:
        out.append("</ul>")
    words = len((d / "skripto-legado.txt").read_text(encoding="utf-8").split()) if (d / "skripto-legado.txt").exists() else 0
    note = f" ~{words / 125:.1f} min." if words else ""
    page = (f'<!doctype html><html lang="eo"><head><meta charset="utf-8"><title>Skripto — {html.escape(d.name)}</title>'
            f"<style>{CSS}</style></head><body><main>"
            f'<p class="ru">Grizaj kestoj = kio estas sur la ekrano (ne legi). ✂ = forigebla. ⚠ = kontrolu.{note}</p>\n'
            + "\n".join(out) + "\n</main></body></html>\n")
    (d / "skripto.html").write_text(page, encoding="utf-8")
    print(f"preta: {d / 'skripto.html'}")


if __name__ == "__main__":
    main(sys.argv[1])
