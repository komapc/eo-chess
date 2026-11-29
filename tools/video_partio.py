"""Видео партии: доска со шкалой Stockfish, часами и стрелками; ход меняется, когда диктор называет его поле.

Запуск из корня проекта:  .venv/bin/python -I tools/video_partio.py videos/01-partio-1 sono/v1-provo.wav v1
Читает: skripto.md ([EKRANO: …]), pecoj.txt, analizo.pgn, evals.json (tools/evals.py),
        sono/klipoj/asr-1.json + sono/edl.json + sono/<nomo>-tempmapo.json (время слов без повторного распознавания).
Подсказки в skripto.md (перед абзацем; действуют до следующей подсказки):
  [EKRANO: tabulo #25 …]          дойти до узла 25; ходы по пути — в момент, когда названо поле хода
                                  (не названные — быстро, между названными); узлы — как в просмотрщике на сайте
  [EKRANO: tabulo #122 → #127 …]  все #N по порядку — точки пути; узел вне партии → плашка VARIANTO
  … sagoj: e5d6 e5f6              стрелки (в конце пути);  kampoj: d6 f6 — подсветка полей
  … surskribo: „текст“ (автор)    подпись справа
  [EKRANO: bildoj/02-….png]       карточка;   [EKRANO: retejo …] — финальный кадр с адресом сайта
  [EKRANO: bildoj/03-b.png ĉe „Botvinnik“]  карточка с этого слова абзаца (несколько подсказок подряд — смена внутри абзаца)
Выход: video/<nomo>.mp4, video/plano.json (что и когда на экране), video/kadroj/*.png.
Правка: поменять подсказку в skripto.md или звук — и запустить снова (кадры кэшируются).
"""
import difflib
import hashlib
import io
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import cairosvg
import chess
import chess.pgn
import chess.svg
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, W, canvas, font, header, wrap  # noqa: E402
from partioj_site import nodes_of  # noqa: E402

L = "a-zĉĝĥĵŝŭ"
MAXPASS = 8                                # больше полуходов по пути — прыжок к позиции за MAXPASS до цели
STEP = 0.5                                 # ровный темп непроизнесённых ходов, с
FILES = dict(zip("abcdefgh", ["a", "bo", "co", "do", "e", "fo", "go", "ho"]))
RANKS = dict(zip("12345678", ["unu", "du", "tri", "kvar", "kvin", "ses", "sep", "ok"]))
PIECEW = {"reĝo", "damo", "turo", "kuriero", "ĉevalo", "peono", "prenas", "prenis", "ŝako"}
BOARD, BX, BY = 880, 180, 150
MARK = 2.5                                   # сколько секунд подсвечено названное поле
SQW = {v: k for k, v in FILES.items()}, {v: k for k, v in RANKS.items()}
ATAK = {"atakas", "atakos", "atakis", "atakante", "minacas", "minacos", "minacis"}
TARGET = {"turon": "r", "turojn": "r", "reĝon": "k", "damon": "q", "kurieron": "b", "kurierojn": "b",
          "ĉevalon": "n", "ĉevalojn": "n", "peonon": "p", "peonojn": "p"}
COLORS = {"square light": "#EEEED2", "square dark": "#769656", "margin": "#101613", "coord": "#A0B0A7"}


def norm(s):
    return re.sub(r"\s+", " ", re.sub(rf"[^{L}]", " ", s.lower())).strip()


def clock(s):
    if s is None:
        return ""
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02}:{sec:02}" if h else f"{m}:{sec:02}"


def eval_txt(e):
    if e is None:
        return ""
    if e["mate"] is not None:
        return f"M{abs(e['mate'])}"
    return f"{round(e['cp'] / 100, 1) + 0.0:+.1f}"     # без −0.0; знака «−» (U+2212) нет в шрифте


def white_share(e):
    if e is None:
        return 0.5
    if e["mate"] is not None:
        return 1.0 if e["mate"] > 0 else 0.0
    return 1 / (1 + 10 ** (-e["cp"] / 400))


class Video:
    def __init__(self, d, wav, name):
        self.d, self.name = d, name
        self.game = chess.pgn.read_game(open(d / "analizo.pgn", encoding="utf-8"))
        self.nodes = nodes_of(self.game)
        self.gnodes = [self.game]
        self._collect(self.game)
        ev = d / "evals.json"
        self.evals = json.loads(ev.read_text()) if ev.exists() else [None] * len(self.nodes)
        h = self.game.headers
        nm = lambda x: "GUKEŜ" if "Gukesh" in x else x.split(",")[0].upper()      # «Gukesh D» → как в роликах
        self.white, self.black = nm(h["White"]), nm(h["Black"])
        self.hdr = f"ŜAKLUDO · PARTIO {h.get('Round', '1').split('.')[0]} · {'.'.join(reversed(h.get('Date', '').split('.')))}"
        w = wave.open(str(d / wav))
        self.dur = w.getnframes() / w.getframerate()
        self.wav = d / wav
        (d / "video" / "kadroj").mkdir(parents=True, exist_ok=True)
        self.clk = self._clocks()
        self.skips = {}
        self.src = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:8]   # правка дизайна → новые кадры

    def _clocks(self):
        """Время на часах после каждого полухода главной линии — из официального PGN (data/wcc2026.pgn, %clk)."""
        rnd = self.game.headers.get("Round", "1").split(".")[0]
        src = Path(__file__).resolve().parents[1] / "data" / "wcc2026.pgn"
        with open(src, encoding="utf-8") as f:
            while (g := chess.pgn.read_game(f)) and g.headers.get("Round", "").split(".")[0] != rnd:
                pass
        if not g:
            return []
        mine = [n.move for n in self.game.mainline()]
        theirs = [n.move for n in g.mainline()]
        assert mine == theirs[:len(mine)], "analizo.pgn kaj data/wcc2026.pgn: malsamaj movoj"
        tc = re.match(r"(\d+)'", g.headers.get("TimeControl", ""))
        w = b = int(tc.group(1)) * 60 if tc else None                         # «120'/40m…» → 2:00:00 на старте
        out = [(w, b)]
        for ply, n in enumerate(g.mainline(), 1):
            c = n.clock()
            c = int(round(c)) if c is not None else None
            if ply % 2:
                w = c
            else:
                b = c
            out.append((w, b))
        return out

    def _collect(self, node):             # тот же порядок, что nodes_of: в глубину, главное продолжение первым
        for ch in node.variations:
            self.gnodes.append(ch)
            self._collect(ch)

    # ---------- путь по дереву ----------
    def ancestors(self, i):
        out = []
        while i >= 0:
            out.append(i)
            i = self.nodes[i]["p"]
        return out

    def path(self, cur, w, first):
        """Шаги от cur к w: [('jump', i) | ('move', i)]."""
        anc_cur = self.ancestors(cur)
        if w in anc_cur:
            if first and self.nodes[w]["m"] and self.nodes[cur]["m"]:
                return []                      # назад по партии не возвращаемся
            return [("jump", w)]
        anc_w = self.ancestors(w)
        common = next(a for a in anc_w if a in anc_cur)
        steps = [("jump", common)] if common != cur else []
        down = list(reversed(anc_w[:anc_w.index(common)]))
        if len(down) > MAXPASS + 4:            # далеко вперёд (не ради 1–4 полуходов): прыжок, потом последние MAXPASS ходов в ровном темпе
            j = down[-MAXPASS - 1]
            self.skips[j] = len(down) - MAXPASS
            steps.append(("jump", j))
            down = down[-MAXPASS:]
        return steps + [("move", i) for i in down]

    # ---------- текст и время ----------
    def load_text(self):
        pieces, pid = [], None
        for ln in (self.d / "pecoj.txt").read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\[(\d+\.\d+)\]", ln)
            if m:
                pid = m.group(1)
                continue
            if pid and ln.strip():
                pieces.append((pid, norm(ln)))
                pid = None
        self.pieces = pieces
        P = {t: p for p, t in pieces}
        self.cues, pend = {}, []
        for line in (self.d / "skripto.md").read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("### ⚠"):
                break
            if s.startswith("[EKRANO"):
                pend.append(s[len("[EKRANO:"):].rstrip("]").strip())
                continue
            if not s or s[0] in "#*>-[":
                continue
            key = norm(re.sub(r"[*`✂]", "", s))
            if key in P:
                self.cues[P[key]] = pend
                pend = []
        # слова сценария ↔ слова распознанной дорожки
        self.words = [(w, p) for p, t in pieces for w in t.split()]
        fw, ft = self.final_words()
        T = [None] * len(self.words)
        sm = difflib.SequenceMatcher(None, [w for w, _ in self.words], fw, autojunk=False)
        for m in sm.get_matching_blocks():
            for i in range(m.size):
                T[m.a + i] = ft[m.b + i]
        known = [i for i, t in enumerate(T) if t is not None]
        for i in range(len(T)):
            if T[i] is None:
                lo = max((k for k in known if k < i), default=None)
                hi = min((k for k in known if k > i), default=None)
                if lo is None:
                    T[i] = T[hi]
                elif hi is None:
                    T[i] = T[lo] + 0.35 * (i - lo)
                else:
                    T[i] = T[lo] + (T[hi] - T[lo]) * (i - lo) / (hi - lo)
        self.T = T
        print(f"vortoj: {len(known)}/{len(T)} kongruis kun la rekonado")

    def final_words(self):
        """Слова готовой дорожки и их время: распознавание дублей (klipoj/asr-1.json) + карта склейки assemble.py."""
        s = self.d / "sono"
        edl = json.loads((s / "edl.json").read_text(encoding="utf-8"))["pecoj"]
        tmap = json.loads((s / f"{self.name}-tempmapo.json").read_text(encoding="utf-8"))
        segs = [(k, a, z) for _, sl in edl for k, a, z in sl]
        assert len(segs) == len(tmap), "edl.json kaj tempmapo ne kongruas: rekonstruu la sonon"
        asr = {}
        for b in sorted(json.load(open(s / "klipoj/asr-1.json", encoding="utf-8")), key=lambda b: b["de"]):
            asr.setdefault(b["klipo"], []).append(b)

        def out_t(t, m):
            r = rr = t - m["src0"]
            for c0, c1 in m["cuts"]:
                if r >= c1:
                    rr -= c1 - c0
                elif r > c0:
                    rr -= r - c0
            return m["out0"] + rr

        fw, ft, sig = [], [], []
        for (k, a, z), m in zip(segs, tmap):
            for b in asr.get(k, []):
                cur, t0 = "", None
                for c, t in b["signoj"] + [(" ", None)]:
                    c = c.lower()
                    if t is not None and not (a - 0.05 <= t <= z + 0.05):
                        c = " "
                    if re.match(rf"[{L}]", c):
                        if not cur:
                            t0 = t
                        sig.append([c, round(out_t(t, m), 3)])
                        cur += c
                    elif cur:
                        fw.append(cur)
                        ft.append(out_t(t0, m))
                        cur = ""
        an = s / "analizo"                      # буквы готовой дорожки — для tools/subtekstoj.py
        an.mkdir(exist_ok=True)
        (an / f"asr-{self.name}.json").write_text(json.dumps([{"signoj": sig}], ensure_ascii=False), encoding="utf-8")
        return fw, ft

    def piece_words(self, pid):
        idx = [i for i, (_, p) in enumerate(self.words) if p == pid]
        return idx[0], idx[-1]

    def find_move(self, node_i, w_from, w_to):
        """Индекс слова, с которого произносится ход (поле назначения), или None."""
        mv = self.gnodes[node_i].move
        sq = chess.square_name(mv.to_square)
        if self.gnodes[node_i].parent.board().is_castling(mv):
            return None
        f, r = FILES[sq[0]], RANKS[sq[1]]
        ws = [w for w, _ in self.words]
        for k in range(w_from, w_to):
            if ws[k] == f and ws[k + 1] == r:
                before = ws[max(0, k - 4):k]
                if before and before[-1] in ("sur", "vertikalo") and not any(b.startswith("pren") for b in before):
                    continue
                j = k
                while j - 1 >= max(w_from, k - 2) and ws[j - 1] in PIECEW:
                    j -= 1
                return j, k
        return None

    # ---------- план ----------
    def plan(self):
        ev, cur, used = [], 0, set()
        ws = [w for w, _ in self.words]
        arrows, fills, caption = [], {}, ""
        prev_end = 0.0
        for n, (pid, _) in enumerate(self.pieces):
            a, z = self.piece_words(pid)
            ts = max(prev_end, self.T[a] - 0.3) if n else 0.0
            te = self.T[z] + 0.6
            prev_end = te
            for cue in self.cues.get(pid, []):
                if cue.startswith("bildoj/"):
                    t, m = ts, re.search(r"ĉe:?\s*„([^“”\"]+)", cue)      # «bildoj/x.png ĉe „Botvinnik“» — с этого слова
                    if m:
                        q = norm(m.group(1)).split()
                        hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                        if hit is None:
                            print(f"  ⚠ {pid}: «{m.group(1)}» ne troviĝis — la bildo ekde la komenco")
                        else:
                            t = max(ts, self.T[hit] - 0.2)
                    ev.append({"t": t, "k": "bildo", "f": cue.split()[0]})
                    continue
                if cue.startswith("retejo"):
                    ev.append({"t": ts, "k": "fino"})
                    continue
                if not cue.startswith("tabulo"):
                    continue
                m = re.search(r"sagoj:\s*([a-h1-8 ,]+)", cue)
                arrows = re.findall(r"[a-h][1-8][a-h][1-8]", m.group(1)) if m else []
                m = re.search(r"kampoj:\s*([a-h1-8 ,]+)", cue)
                fills = re.findall(r"[a-h][1-8]", m.group(1)) if m else []
                m = re.search(r"surskribo:\s*„([^“”\"]+)[“”\"]\s*(\([^)]*\))?", cue)
                caption = (m.group(1) + (" " + m.group(2) if m.group(2) else "")) if m else ""
                steps = []
                start_node = cur
                for wi, w in enumerate(int(x) for x in re.findall(r"#(\d+)", cue)):
                    st = self.path(cur, w, wi == 0)
                    steps += st
                    if st:
                        cur = w
                # время шагов
                times, ptr = [], a
                for kind, i in steps:
                    if kind == "jump":
                        times.append(("j", ts))
                        continue
                    r = self.find_move(i, ptr, z)
                    if r is not None:
                        j, k = r
                        times.append(("f", self.T[j]))
                        ptr = k + 2
                        used.update((k, k + 1))
                    else:
                        times.append(("u", None))
                tl = self._spread(times, ts, te)
                if not steps or tl[0] > ts + 0.05:
                    ev.append({"t": ts, "k": "tabulo", "n": start_node, "s": []})
                for (kind, i), t in zip(steps, tl):
                    sk = {"skip": self.skips[i]} if kind == "jump" and i in self.skips else {}
                    ev.append({"t": t, "k": "tabulo", "n": i, "s": [], **sk})
                m = re.search(r"ĉe\s*„([^“”\"]+)", cue)   # «kampoj: d2 d1 ĉe „du kampojn“» — поля подсвечиваются на этом слове
                if m and fills:
                    q = norm(m.group(1)).split()
                    hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                    if hit is None:
                        print(f"  ⚠ {pid}: «{m.group(1)}» ne troviĝis — la kampoj ĉe la fino de la indiko")
                    else:
                        ev.append({"t": self.T[hit], "k": "marko", "sq": fills})
                        fills = []
                ev[-1] = dict(ev[-1], s=arrows, f=fills, c=caption)
            for k in range(a, z + 1):                          # названные поля, вертикали, «atakas la turon»
                if k in used:
                    continue
                w, nx = ws[k], ws[k + 1] if k < z else ""
                if w in SQW[0] and (k > a and ws[k - 1].startswith("vertikal") or nx.startswith("vertikal")):   # «vertikalo co» и «co-vertikalo»
                    ev.append({"t": self.T[k], "k": "marko", "sq": [SQW[0][w] + r for r in "12345678"]})
                elif w in SQW[0] and nx in SQW[1]:
                    ev.append({"t": self.T[k], "k": "marko", "sq": [SQW[0][w] + SQW[1][nx]]})
                elif w in ATAK:
                    tg = next((TARGET[x] for x in ws[k + 1:min(z, k + 3) + 1] if x in TARGET), None)
                    if tg:
                        ev.append({"t": self.T[k], "k": "marko", "atako": tg})
        ev.append({"t": self.dur, "k": "fino_de_sono"})
        ev.sort(key=lambda e: e["t"])
        return ev

    @staticmethod
    def _spread(times, ts, te):
        out, n = [None] * len(times), len(times)
        for i, (k, t) in enumerate(times):
            if k in ("j", "f"):
                out[i] = t
        i = 0
        while i < n:
            if out[i] is not None:
                i += 1
                continue
            j = i
            while j < n and out[j] is None:
                j += 1
            lo = out[i - 1] if i else ts
            if j < n:
                hi = out[j]
                step = min(STEP, (hi - lo) / (j - i + 1))
                for q in range(i, j):
                    out[q] = hi - step * (j - q)
            else:
                step = STEP
                start = lo + (1.0 if i and times[i - 1][0] == "j" else 0.7)
                for q in range(i, j):
                    out[q] = start + step * (q - i)
            i = j
        prev = ts
        for i in range(n):                    # монотонно
            out[i] = max(out[i], prev + 0.05 if i else prev)
            prev = out[i]
        return out

    # ---------- кадры ----------
    def frame(self, e):
        key = hashlib.sha1((self.src + json.dumps({k: v for k, v in e.items() if k != "t"}, sort_keys=True)).encode()).hexdigest()[:12]
        p = self.d / "video" / "kadroj" / f"{key}.png"
        if p.exists():
            return p
        if e["k"] == "bildo":
            Image.open(self.d / e["f"]).convert("RGB").resize((W, 1080)).save(p)
            return p
        img, d = canvas()
        header(d, self.hdr)
        if e["k"] == "fino":
            d.text((96, 330), "La tuta partio kun komentoj:", font=font(64), fill=TEXT)
            d.text((96, 430), f"eo.chess.lipu.dev/partioj/{self.hdr.split()[3]}/", font=font(80, True), fill=ACCENT)
            d.text((96, 640), "Abonu la kanalon Ŝakludo!", font=font(64, True), fill=ACCENT2)
            img.save(p)
            return p
        i = e["n"]
        g = self.gnodes[i]
        b = g.board()
        svg = chess.svg.board(
            b, size=BOARD, coordinates=True, colors=COLORS, lastmove=g.move,
            check=b.king(b.turn) if b.is_check() else None,
            arrows=[chess.svg.Arrow(chess.parse_square(a[:2]), chess.parse_square(a[2:]), color="#d9453acc") for a in e.get("s", [])],
            fill={**{chess.parse_square(s): "#e8a33a99" for s in e.get("f", [])},
                  **{chess.parse_square(s): "#d9453aaa" for s in e.get("fa", [])}})
        bp = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=BOARD, output_height=BOARD)))
        img.paste(bp, (BX, BY), bp.convert("RGBA"))
        ev = self.evals[i] if i < len(self.evals) else None
        sh = white_share(ev)
        x0, x1, y0, y1 = 110, 146, BY + 20, BY + BOARD - 20
        d.rectangle([x0, y0, x1, y1], fill="#2b2b2b")
        d.rectangle([x0, y0 + (y1 - y0) * (1 - sh), x1, y1], fill="#f0f0f0")
        txt = eval_txt(ev)
        f = font(26, True)
        d.text(((x0 + x1) / 2 - d.textlength(txt, font=f) / 2, y1 + 8 if sh >= 0.5 else y0 - 36), txt, font=f, fill=TEXT)
        rx = 1130
        node = self.nodes[i]
        main = node["m"]
        d.text((rx, 150), self.black, font=font(54, True), fill=TEXT)
        d.text((rx, 860), self.white, font=font(54, True), fill=TEXT)
        if main and i < len(self.clk):
            wc, bc = self.clk[i]
            d.text((rx, 220), clock(bc), font=font(60), fill=MUTED)
            d.text((rx, 930), clock(wc), font=font(60), fill=MUTED)
        if i:
            label = f"{node['n']}{'.' if node['w'] else '…'} {node['s']}"
            if not main:
                bf = font(40, True)
                d.rounded_rectangle([rx, 360, rx + 56 + d.textlength("VARIANTO", font=bf), 420], radius=12, fill=ACCENT2)
                d.text((rx + 28, 366), "VARIANTO", font=bf, fill=BG)
            d.text((rx, 440), label, font=font(96, True), fill=TEXT if main else ACCENT2)
        if txt:
            d.text((rx, 580), f"Stockfish: {txt}", font=font(40), fill=MUTED)
        if e.get("skip"):                     # после прыжка: сколько ходов пропущено
            n = (e["skip"] + 1) // 2
            d.text((rx, 370), f"… {n} {'movo' if n == 1 else 'movoj'} poste", font=font(40), fill=ACCENT2)
        if e.get("c"):                       # подпись: перенос строк по ширине плашки; знаков ≈ и − нет в шрифте
            cap = e["c"].replace("≈", "~").replace("−", "-")
            for size in (40, 34, 30):
                lines = wrap(d, cap, font(size), W - 70 - rx - 28)
                if len(lines) <= 3:
                    break
            lh = size + 12
            d.rounded_rectangle([rx - 10, 660, W - 70, 660 + 48 + lh * len(lines)], radius=14, fill=PANEL)
            for j, ln in enumerate(lines):
                d.text((rx + 14, 684 + j * lh), ln, font=font(size), fill=ACCENT)
        img.save(p)
        return p

    def render(self):
        ev = self.plan()
        marks = [e for e in ev if e["k"] == "marko"]
        base = [e for e in ev if e["k"] != "marko"]
        pts = sorted({e["t"] for e in base} | {m["t"] for m in marks} | {m["t"] + MARK for m in marks})
        out, bi, cur = [], 0, None
        for t in pts:
            while bi < len(base) and base[bi]["t"] <= t + 1e-6:
                cur = base[bi]
                bi += 1
            if cur is None:
                continue
            if cur["k"] == "fino_de_sono":
                break
            e = dict(cur, t=t)
            if cur["k"] == "tabulo":                  # подсветка живёт MARK секунд и гаснет при смене позиции
                g = self.gnodes[cur["n"]]
                b, lm = g.board(), g.move
                sq, sa = set(), set()
                for m in marks:
                    if not (cur["t"] - 1e-6 <= m["t"] <= t + 1e-6 < m["t"] + MARK):
                        continue
                    if "sq" in m:
                        sq.update(m["sq"])
                    elif lm:
                        for x in b.attacks(lm.to_square):
                            pc = b.piece_at(x)
                            if pc and pc.symbol().lower() == m["atako"] and pc.color != b.color_at(lm.to_square):
                                sa.add(chess.square_name(x))
                if sq or sa:
                    e["f"] = sorted(set(cur.get("f", [])) | sq)
                    e["fa"] = sorted(sa)
            f = self.frame(e)
            if out and out[-1][1] == f:
                continue
            out.append((t, f, e))
        (self.d / "video" / "plano.json").write_text(json.dumps(
            [{"t": round(t, 2), "kadro": f.name, **{k: v for k, v in e.items() if k != "t"}} for t, f, e in out],
            ensure_ascii=False, indent=0), encoding="utf-8")
        lst = self.d / "video" / "kadroj.txt"
        with open(lst, "w") as fh:
            fh.write("ffconcat version 1.0\n")
            for (t, f, _), nxt in zip(out, out[1:] + [(self.dur, None, None)]):
                fh.write(f"file '{f.resolve()}'\nduration {max(0.04, nxt[0] - t):.3f}\n")
            fh.write(f"file '{out[-1][1].resolve()}'\n")
        mp4 = self.d / "video" / f"{self.name}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(self.wav),
                        "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
                        "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4)], check=True)
        print(f"preta: {mp4} ({len(out)} kadroj, {self.dur / 60:.1f} min)")


def main(video_dir, wav, name="v1"):
    v = Video(Path(video_dir), wav, name)
    v.load_text()
    v.render()


if __name__ == "__main__":
    main(*sys.argv[1:])
