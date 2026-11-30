"""Видео партии: доска со шкалой Stockfish, часами и стрелками; ход меняется, когда диктор называет его поле.

Запуск из корня проекта:  .venv/bin/python -I tools/video_partio.py videos/01-partio-1 sono/v1-provo.wav v1
Читает: skripto.md ([EKRANO: …]), pecoj.txt, analizo.pgn, evals.json (tools/evals.py),
        sono/klipoj/asr-1.json + sono/edl.json + sono/<nomo>-tempmapo.json (время слов без повторного распознавания).
Подсказки в skripto.md (перед абзацем; действуют до следующей подсказки):
  [EKRANO: tabulo #25 …]          дойти до узла 25; ходы по пути — в момент, когда названо поле хода
                                  (не названные — быстро, между названными); узлы — как в просмотрщике на сайте
  [EKRANO: tabulo #122 → #127 …]  все #N по порядку — точки пути; узел вне партии → плашка VARIANTO
  … sagoj: e5d6 e5f6              стрелки (в конце пути);  kampoj: d6 f6 — подсветка полей
  … sagoj: b1b7 ĉe „atakos“       стрелки и поля — на этом слове, на MARK секунд (угроза в момент, когда о ней говорят)
  … ligo: g2 c6 b7 ĉe „ligita“   связка: красный луч от связывающей фигуры к фигуре за связанной, связанное поле
                                  мигает (MARK секунд); своё «ĉe» сразу после полей, остальное «ĉe» подсказки — для sagoj/kampoj
  … sagoj: a6a6                   стрелка с полем = кружок; «peono a ses», «la peono sur a ses» — кружок сам, если пешка там стоит
  … ekde „ĉevalon do du“         эта доска — с этого слова (а не с начала абзаца): например, вернуться к доске после картинки
  … surskribo: „текст“ (автор)    подпись справа
  [EKRANO: bildoj/02-….png]       карточка;   [EKRANO: retejo …] — финальный кадр с адресом сайта
  [EKRANO: reago svidler „Vi povas simple atendi senfine.“ ĉe „Peter Svidler“ dum 0.5]
                                  фото, имя и реплика поверх правой панели на dum с (по умолчанию 0,5) с этого слова;
                                  люди (файл, кадрирование, автор фото) — data/fotoj/homoj.json
  [EKRANO: bildoj/03-b.png ĉe „Botvinnik“]  карточка с этого слова абзаца (несколько подсказок подряд — смена внутри абзаца)
Выход: video/<nomo>.mp4, video/plano.json (что и когда на экране), video/kadroj/*.png.
Правка: поменять подсказку в skripto.md или звук — и запустить снова (кадры кэшируются).
"""
import difflib
import hashlib
import inspect
import io
import json
import re
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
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
FPS = 25                                     # кадров в секунду (анимация ходов)
ANIM = 0.3                                   # сколько секунд фигура едет к своему полю
MARK = 2.5                                   # сколько секунд подсвечено названное поле
REAGO = 0.5                                  # реакция (reago): сколько секунд по умолчанию
HOMOJ = Path(__file__).resolve().parents[1] / "data/fotoj"
BLINK = 0.3                                  # связка (ligo): полупериод мигания; после 6 полупериодов — горит
SQW = {v: k for k, v in FILES.items()}, {v: k for k, v in RANKS.items()}
ATAK = {"atakas", "atakos", "atakis", "atakante", "minacas", "minacos", "minacis"}
TARGET = {"turon": "r", "turojn": "r", "reĝon": "k", "damon": "q", "kurieron": "b", "kurierojn": "b",
          "ĉevalon": "n", "ĉevalojn": "n", "peonon": "p", "peonojn": "p"}
PECO = {w + e: c for w, c in [("reĝo", "k"), ("damo", "q"), ("turo", "r"), ("kuriero", "b"), ("ĉevalo", "n"),
                              ("peono", "p")] for e in ("", "n")}       # «kurieron co kvin» — ход, а не поле


def move_arrow(b, last, sym, to, color=None):
    """Стрелка для названного, но не сыгранного хода («kurieron co kvin»): фигура типа sym, которая может пойти на to.
    Сначала ищем у стороны, сделавшей последний ход (альтернатива ему), потом у другой; неоднозначно — без стрелки."""
    t = chess.parse_square(to)
    first = color if color is not None else (not b.turn) if last else b.turn
    for color in (first, not first):
        bb = b.copy(stack=False)
        bb.turn, bb.ep_square = color, None
        c = {chess.square_name(mv.from_square) + to for mv in bb.pseudo_legal_moves
             if mv.to_square == t and bb.piece_at(mv.from_square).symbol().lower() == sym}
        if c:
            return sorted(c) if len(c) == 1 else []
    return []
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
        draw = [canvas, header, font, wrap, clock, eval_txt, white_share, Video.frame, Video.anim_board]   # правка рисования → новые кадры
        self.src = hashlib.sha1(("".join(inspect.getsource(x) for x in draw)
                                 + repr((BOARD, BX, BY, COLORS, ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, W))).encode()).hexdigest()[:8]
        self._ab = {}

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
        # непрочитанные слова: ряд несовпавших слов, между соседями которого почти нет времени
        # (фразу пропустили при записи) — для них не подсвечиваем поля
        self.unspoken = set()
        for lo, hi in zip(known, known[1:]):
            n = hi - lo - 1
            if n >= 3 and T[hi] - T[lo] < 0.12 * n:
                self.unspoken.update(range(lo + 1, hi))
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
        print(f"vortoj: {len(known)}/{len(T)} kongruis kun la rekonado"
              + (f"; ne legitaj: {len(self.unspoken)}" if self.unspoken else ""))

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

    def find_capture(self, node_i, w_from, w_to):
        """Взятие без поля: «(re)prenis per la peono» — слово «(re)pren…», после которого (до 4 слов) «per» и фигура
        того же типа; или просто «reprenis», если фигура не названа."""
        g = self.gnodes[node_i]
        b = g.parent.board()
        if not b.is_capture(g.move):
            return None
        sym = b.piece_at(g.move.from_square).symbol().lower()
        ws = [w for w, _ in self.words]
        for k in range(w_from, w_to + 1):
            if not ws[k].startswith(("repren", "pren")):
                continue
            nx = ws[k + 1:min(w_to, k + 4) + 1]
            if "per" in nx:
                pc = next((PECO[x] for x in nx[nx.index("per"):] if x in PECO), None)
                if pc == sym:
                    return k, k
            elif ws[k].startswith("repren") and not any(x in PECO or x in SQW[0] for x in nx):
                return k, k
        return None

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
            tp = min(ts, prev_end + 0.1) if n else 0.0      # начало паузы перед абзацем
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
                if cue.startswith("reago"):            # «reago svidler „реплика“ ĉe „Peter Svidler“ dum 0.5»
                    who = cue.split()[1]
                    qs = re.findall(r"„([^“”\"]+)", cue)
                    m = re.search(r"ĉe\s*„([^“”\"]+)", cue)
                    t = ts
                    if m:
                        q = norm(m.group(1)).split()
                        hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                        if hit is None:
                            print(f"  ⚠ {pid}: «{m.group(1)}» ne troviĝis — la reago ekde la komenco")
                        else:
                            t = self.T[hit]
                    md = re.search(r"dum\s*([\d.]+)", cue)
                    h = json.loads((HOMOJ / "homoj.json").read_text(encoding="utf-8"))[who]
                    ev.append({"t": t, "k": "marko", "dum": float(md.group(1)) if md else REAGO,
                               "reago": dict(h, cit=qs[0] if qs and not (m and qs[0] == m.group(1)) else "")})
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
                ts0, ts, ptr = ts, ts, a
                m = re.search(r"ekde\s*„([^“”\"]+)", cue)
                if m:
                    q = norm(m.group(1)).split()
                    hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                    if hit is None:
                        print(f"  ⚠ {pid}: «{m.group(1)}» ne troviĝis — la tabulo ekde la komenco")
                    else:
                        ts, ptr = max(ts, self.T[hit] - 0.2), hit
                ekde = bool(m)                         # с «ekde» можно вернуться назад по партии
                steps = []
                start_node = cur
                for wi, w in enumerate(int(x) for x in re.findall(r"#(\d+)", cue)):
                    st = self.path(cur, w, wi == 0 and not ekde)
                    steps += st
                    if st:
                        cur = w
                # время шагов
                times = []
                for kind, i in steps:
                    if kind == "jump":
                        times.append(("j", ts))
                        continue
                    r = self.find_move(i, ptr, z)
                    if r is None:
                        r = self.find_capture(i, ptr, z)
                    if r is not None:
                        j, k = r
                        times.append(("f", self.T[j]))
                        ptr = k + 2
                        used.update((k, k + 1))
                    else:
                        times.append(("u", None))
                tl = self._spread(times, ts, te, ts if ekde else tp)
                if not steps or tl[0] > ts + 0.05:
                    ev.append({"t": ts, "k": "tabulo", "n": start_node, "s": []})
                for (kind, i), t in zip(steps, tl):
                    sk = {"skip": self.skips[i]} if kind == "jump" and i in self.skips else {}
                    ev.append({"t": t, "k": "tabulo", "n": i, "s": [], **sk})
                ml = re.search(r"ligo:\s*([a-h][1-8])\s+([a-h][1-8])\s+([a-h][1-8])(?:\s+ĉe\s*„([^“”\"]+)[“”\"]?)?", cue)
                m = re.search(r"ĉe\s*„([^“”\"]+)", cue[:ml.start()] + cue[ml.end():] if ml else cue)   # «kampoj: d2 d1 ĉe „du kampojn“» — поля подсвечиваются на этом слове
                if m and (fills or arrows):
                    q = norm(m.group(1)).split()
                    hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                    if hit is None:
                        print(f"  ⚠ {pid}: «{m.group(1)}» ne troviĝis — la kampoj ĉe la fino de la indiko")
                    else:
                        ev.append({"t": self.T[hit], "k": "marko", "sq": fills, "sagoj": arrows})
                        fills, arrows = [], []
                ev[-1] = dict(ev[-1], s=arrows, f=fills, c=caption)
                if ml:                                 # «ligo: g2 c6 b7 ĉe „ligita“» — связка на этом слове
                    tl = ts
                    if ml.group(4):
                        q = norm(ml.group(4)).split()
                        hit = next((i for i in range(a, z + 1) if ws[i:i + len(q)] == q), None)
                        if hit is None:
                            print(f"  ⚠ {pid}: «{ml.group(4)}» ne troviĝis — la ligo ekde la komenco")
                        else:
                            tl = self.T[hit]
                    ev.append({"t": tl, "k": "marko", "ligo": list(ml.groups()[:3])})
                ts = ts0
            for k in range(a, z + 1):                          # названные поля, вертикали, «atakas la turon»
                if k in used or k in self.unspoken:
                    continue
                w, nx = ws[k], ws[k + 1] if k < z else ""
                if w in SQW[0] and (k > a and ws[k - 1].startswith("vertikal") or nx.startswith("vertikal")):   # «vertikalo co» и «co-vertikalo»
                    ev.append({"t": self.T[k], "k": "marko", "sq": [SQW[0][w] + r for r in "12345678"]})
                elif w in SQW[0] and nx in SQW[1]:
                    pv = ws[k - 1] if k > a else ""
                    pw = ws[k - 2] if k - 2 >= a and pv in ("al", "sur") else pv
                    mv = {("loko" if pv == "sur" else "movo"): PECO[pw]} if pw in PECO else {}
                    if "movo" in mv:               # чей ход: ближайшее слово «blanko/nigro» или имя игрока перед ним
                        cw = next((c for x in reversed(ws[max(a, k - 8):k]) for c in [self.color_word(x)] if c is not None), None)
                        if cw is not None:
                            mv["koloro"] = cw
                    ev.append({"t": self.T[k], "k": "marko", "sq": [SQW[0][w] + SQW[1][nx]], **mv})
                elif w in ATAK:
                    tg = next((TARGET[x] for x in ws[k + 1:min(z, k + 3) + 1] if x in TARGET), None)
                    if tg:
                        ev.append({"t": self.T[k], "k": "marko", "atako": tg})
        ev.append({"t": self.dur, "k": "fino_de_sono"})
        ev.sort(key=lambda e: e["t"])
        return ev

    def color_word(self, w):
        if w.startswith("blank"):
            return chess.WHITE
        if w.startswith("nigr"):
            return chess.BLACK
        w = w.replace("ŝ", "sh").replace("ĉ", "ch")
        for name, c in ((self.white, chess.WHITE), (self.black, chess.BLACK)):
            key = re.split(r"[ ,]", name.strip())[0].lower().replace("ŝ", "sh").replace("ĉ", "ch")
            if len(key) >= 4 and w.startswith(key[:5]):
                return c
        return None

    @staticmethod
    def _spread(times, ts, te, tp=None):
        """Время ходов. Непроизнесённые ходы перед первым названным играются с начала паузы перед абзацем
        (tp), чтобы доска была готова до того, как о позиции заговорят; остальные — ровно перед следующим названным."""
        out, n = [None] * len(times), len(times)
        tp = ts if tp is None else tp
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
            if i == 0 and j < n and out[j] - 0.3 > tp:      # ведущие ходы — с паузы, не позже чем за 0,3 с до названного
                step = min(STEP, (out[j] - 0.3 - tp) / j)
                for q in range(j):
                    out[q] = tp + step * q
            elif j < n:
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
        prev = min(ts, tp)
        for i in range(n):                    # монотонно
            out[i] = max(out[i], prev + 0.05 if i else prev)
            prev = out[i]
        return out

    # ---------- кадры ----------
    def fino(self, p):
        """Последний кадр (адрес сайта). Свой ключ кэша: правка здесь не перерисовывает остальные кадры."""
        img, d = canvas()
        header(d, self.hdr)
        x = 800                               # левые ~40% пусты: там встают элементы конечной заставки YouTube
        d.text((x, 330), "La tuta partio kun komentoj:", font=font(56), fill=TEXT)
        d.text((x, 420), f"eo.chess.lipu.dev/partioj/{self.hdr.split()[3]}/", font=font(64, True), fill=ACCENT)
        d.text((x, 620), "Abonu la kanalon Ŝakludo!", font=font(56, True), fill=ACCENT2)
        img.save(p)

    def frame(self, e):
        # Ключ кэша зависит только от того, что рисует этот вид кадра:
        #   bildo — содержимое файла карточки; fino — код fino(); доска — self.src (код рисования доски).
        if e["k"] == "bildo":
            src = hashlib.sha1((self.d / e["f"]).read_bytes()).hexdigest() + repr(W)
        elif e["k"] == "fino":
            src = "".join(inspect.getsource(x) for x in (canvas, header, font, Video.fino)) + self.hdr
        else:
            src = self.src
        key = hashlib.sha1((src + json.dumps({k: v for k, v in e.items() if k != "t"}, sort_keys=True)).encode()).hexdigest()[:12]
        p = self.d / "video" / "kadroj" / f"{key}.png"
        if p.exists():
            return p
        if e["k"] == "bildo":
            Image.open(self.d / e["f"]).convert("RGB").resize((W, 1080)).save(p)
            return p
        if e["k"] == "fino":
            self.fino(p)
            return p
        img, d = canvas()
        header(d, self.hdr)
        i = e["n"]
        g = self.gnodes[i]
        b = g.board()
        if e.get("anim"):                     # фигура в пути: доска без неё + фигура между полями
            bp = self.anim_board(i, *e["anim"])
        else:
            svg = chess.svg.board(
                b, size=BOARD, coordinates=True, colors=COLORS, lastmove=g.move,
                check=b.king(b.turn) if b.is_check() else None,
                arrows=[chess.svg.Arrow(chess.parse_square(a[:2]), chess.parse_square(a[2:]), color="#d9453acc") for a in e.get("s", [])],
                fill={**{chess.parse_square(s): "#e8a33a99" for s in e.get("f", [])},
                      **{chess.parse_square(s): "#d9453a40" for s in e.get("fl", [])},
                      **{chess.parse_square(s): "#d9453aaa" for s in e.get("fa", [])}})
            bp = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=BOARD, output_height=BOARD)))
        img.paste(bp, (BX, BY), bp.convert("RGBA"))
        gl = self.nodes[i].get("g") if i and not e.get("anim") else None
        if gl:                                # значок оценки хода (! ? !! ?? !? ?!) в углу поля, куда пошла фигура
            sq, k = g.move.to_square, BOARD / 400   # chess.svg: поле 45, поле координат 20 (при размере 400)
            cx = BX + (20 + 45 * chess.square_file(sq) + 45) * k - 6
            cy = BY + (20 + 45 * (7 - chess.square_rank(sq))) * k + 6
            col = {"!": "#22ac38", "!!": "#168226", "?": "#e69f00", "??": "#df5353", "!?": "#ea45d8", "?!": "#56b4e9"}.get(gl, ACCENT2)
            d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=col, outline="#ffffff", width=3)
            gf = font(40 if len(gl) == 1 else 32, True)
            d.text((cx - d.textlength(gl, font=gf) / 2, cy - 26), gl, font=gf, fill="#ffffff")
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
            label = f"{node['n']}{'.' if node['w'] else '…'} {node['s']}{node.get('g', '')}"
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
        if e.get("r"):                       # реакция: фото, имя, реплика поверх правой панели
            r = e["r"]
            d.rounded_rectangle([rx - 30, 130, W - 50, 1010], radius=24, fill=PANEL, outline=ACCENT2, width=4)
            ph = Image.open(HOMOJ / r["dosiero"]).convert("RGB").crop(tuple(r["skatolo"]))
            if r.get("cit"):                 # с репликой: фото слева вверху, имя справа от него
                img.paste(ph.resize((320, 400), Image.LANCZOS), (rx, 160))
                d.text((rx, 568), r["foto"], font=font(20), fill=MUTED)
                for j, ln in enumerate(wrap(d, r["nomo"], font(52, True), W - 80 - (rx + 350))):
                    d.text((rx + 350, 170 + j * 64), ln, font=font(52, True), fill=TEXT)
            else:                            # без реплики: имя сверху, фото крупно
                d.text((rx, 160), r["nomo"], font=font(56, True), fill=TEXT)
                img.paste(ph.resize((560, 700), Image.LANCZOS), (1205, 250))
                d.text((1205, 960), r["foto"], font=font(20), fill=MUTED)
            if r.get("cit"):
                lines = wrap(d, f"„{r['cit']}“", font(56, True), W - 90 - rx)
                for j, ln in enumerate(lines[:5]):
                    d.text((rx, 640 + j * 70), ln, font=font(56, True), fill=ACCENT2)
        img.save(p, compress_level=1)
        return p

    def anim_board(self, dest, ch, u):
        """Доска в момент u∈[0,1) хода узла ch (вперёд, если dest == ch, иначе назад): позиция до хода без
        движущихся фигур, они нарисованы между полями. Подсвечен последний ход позиции dest."""
        g = self.gnodes[ch]
        mv, pb = g.move, g.parent.board()
        if (dest, ch) not in self._ab:
            movers = [(pb.piece_at(mv.from_square), mv.from_square, mv.to_square)]
            if pb.is_castling(mv):
                r = chess.square_rank(mv.from_square)
                rf, rt = (7, 5) if pb.is_kingside_castling(mv) else (0, 3)
                movers = [(pb.piece_at(mv.from_square), mv.from_square, chess.square(6 if rf == 7 else 2, r)),
                          (pb.piece_at(chess.square(rf, r)), chess.square(rf, r), chess.square(rt, r))]
            base = pb.copy(stack=False)
            for _, a, _ in movers:
                base.remove_piece_at(a)
            svg = chess.svg.board(base, size=BOARD, coordinates=True, colors=COLORS, lastmove=self.gnodes[dest].move)
            bimg = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=BOARD, output_height=BOARD))).convert("RGBA")
            sc = BOARD / 390                          # chess.svg: поле 45, поля с координатами 15
            sz = round(45 * sc)
            pcs = [(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=chess.svg.piece(pc, size=sz).encode(),
                                                           output_width=sz, output_height=sz))).convert("RGBA"), a, z) for pc, a, z in movers]
            self._ab[(dest, ch)] = bimg, pcs, sc
        bimg, pcs, sc = self._ab[(dest, ch)]
        out = bimg.copy()
        for pim, a, z in pcs:
            if dest != ch:
                a, z = z, a
            xy = [(15 + chess.square_file(s) * 45) * sc for s in (a, z)], [(15 + (7 - chess.square_rank(s)) * 45) * sc for s in (a, z)]
            x, y = (c[0] + (c[1] - c[0]) * u for c in xy)
            out.alpha_composite(pim, (round(x), round(y)))
        return out

    def animate(self, out):
        """Между соседними позициями (ход вперёд или назад на один полуход) фигура едет ANIM с, а не прыгает."""
        res, g = [], self.gnodes
        for k, (t, f, e) in enumerate(out):
            pe = out[k - 1][2] if k else None
            if pe and pe["k"] == e["k"] == "tabulo" and pe["n"] != e["n"]:
                p, c = pe["n"], e["n"]
                ch = c if g[c].parent is g[p] else p if g[p].parent is g[c] else None
                nxt = out[k + 1][0] if k + 1 < len(out) else self.dur
                n = min(round(ANIM * FPS), int(0.7 * (nxt - t) * FPS))
                if ch is not None and n >= 3:
                    for j in range(n):
                        u = j / n
                        a = {"t": t + j / FPS, "k": "tabulo", "n": c, "c": e.get("c", ""), "anim": [ch, round(u * u * (3 - 2 * u), 3)]}
                        res.append((a["t"], self.frame(a), a))
                    t = t + n / FPS
            res.append((t, f, e))
        return res

    def render(self):
        ev = self.plan()
        marks = [e for e in ev if e["k"] == "marko"]
        base = [e for e in ev if e["k"] != "marko"]
        pts = sorted({e["t"] for e in base} | {m["t"] for m in marks} | {m["t"] + m.get("dum", MARK) for m in marks}
                     | {m["t"] + k * BLINK for m in marks if "ligo" in m for k in range(1, 7)})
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
                sq, sa, sg, sl = set(), set(), set(), set()
                for m in marks:
                    if "reago" in m:                   # реакция держится все dum секунд, даже если позиция сменилась
                        if m["t"] - 1e-6 <= t + 1e-6 < m["t"] + m["dum"]:
                            e["r"] = m["reago"]
                        continue
                    if not (cur["t"] - 1e-6 <= m["t"] <= t + 1e-6 < m["t"] + m.get("dum", MARK)):
                        continue
                    if "ligo" in m:                    # луч, фигура за связанной — оранжевая, связанная — мигает красным
                        pa, pp, pr = m["ligo"]
                        sg.add(pa + pr)
                        sq.add(pr)
                        ph = int((t - m["t"]) / BLINK + 1e-6)
                        (sa if ph % 2 == 0 or ph >= 6 else sl).add(pp)
                        continue
                    if "sq" in m:
                        sq.update(m["sq"])
                        sg.update(m.get("sagoj", []))
                        pc = m.get("movo") or m.get("loko")
                        if pc:                         # ход — стрелкой; фигура на своём поле — кружком
                            arr = move_arrow(b, lm, pc, m["sq"][0], m.get("koloro")) if "movo" in m else []
                            here = b.piece_at(chess.parse_square(m["sq"][0]))
                            if not arr and here and here.symbol().lower() == pc:
                                arr = [m["sq"][0] * 2]
                            sg.update(arr)
                    elif lm:
                        for x in b.attacks(lm.to_square):
                            pc = b.piece_at(x)
                            if pc and pc.symbol().lower() == m["atako"] and pc.color != b.color_at(lm.to_square):
                                sa.add(chess.square_name(x))
                if sq or sa or sg or sl:
                    e["s"] = list(cur.get("s", [])) + sorted(sg - set(cur.get("s", [])))
                    e["f"] = sorted(set(cur.get("f", [])) | sq)
                    e["fa"] = sorted(sa)
                    e["fl"] = sorted(sl)
            f = self.frame(e)
            if out and out[-1][1] == f:
                continue
            out.append((t, f, e))
        (self.d / "video" / "plano.json").write_text(json.dumps(
            [{"t": round(t, 2), "kadro": f.name, **{k: v for k, v in e.items() if k != "t"}} for t, f, e in out],
            ensure_ascii=False, indent=0), encoding="utf-8")
        mp4 = self.d / "video" / f"{self.name}.mp4"
        nov = self.encode(self.animate(out), mp4)
        print(f"preta: {mp4} ({len(out)} kadroj, {self.dur / 60:.1f} min; segmentoj: {nov} novaj)")

    def encode(self, out, mp4):
        """Видео по кускам: кадры выровнены по сетке 1/FPS с, куски режутся по самим кадрам (граница — кадр,
        у чьего имени хэш делится на 6, не чаще чем раз в 10 с), поэтому правка в одном месте меняет 1–2 куска.
        Готовые куски лежат в video/segmentoj/ под хэшем списка кадров и склеиваются без перекодирования."""
        q = []
        for t, f, _ in out:                                     # сетка 1/FPS с: кадр, не доживший до своего шага, выпадает
            tq = round(t * FPS)
            if q and q[-1][0] == tq:
                q[-1] = (tq, f)
            else:
                q.append((tq, f))
        end = round(self.dur * FPS)
        rows = [(f, nx - tq) for (tq, f), nx in zip(q, [x[0] for x in q[1:]] + [end]) if nx > tq]
        chunks, cur, dur = [], [], 0
        for f, n in rows:
            if cur and dur >= 10 * FPS and int(f.stem[:4], 16) % 6 == 0:
                chunks.append(cur)
                cur, dur = [], 0
            cur.append((f, n))
            dur += n
        if cur:
            chunks.append(cur)
        sd = self.d / "video" / "segmentoj"
        sd.mkdir(exist_ok=True)
        todo, parts = [], []
        for ch in chunks:
            txt = "ffconcat version 1.0\n" + "".join(f"file '{f.resolve()}'\nduration {n / FPS:.3f}\n" for f, n in ch) \
                + f"file '{ch[-1][0].resolve()}'\n"
            key = hashlib.sha1(txt.encode()).hexdigest()[:12]
            seg = sd / f"{key}.mp4"
            parts.append(seg)
            if not seg.exists():
                todo.append((txt, seg, sum(n for _, n in ch)))

        def enc(job):
            txt, seg, n = job
            lst = seg.with_suffix(".txt")
            lst.write_text(txt)
            tmp = seg.with_suffix(".tmp.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-vf", f"fps={FPS},format=yuv420p", "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast",
                            "-tune", "stillimage", "-crf", "20", "-threads", "2", str(tmp)], check=True)
            tmp.rename(seg)
            lst.unlink()

        with ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(enc, todo))
        keep = {p.name for p in parts}
        for p in sd.glob("*.mp4"):
            if p.name not in keep:
                p.unlink()
        lst = self.d / "video" / "segmentoj.txt"
        lst.write_text("ffconcat version 1.0\n" + "".join(f"file '{p.resolve()}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(self.wav),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(mp4)], check=True)
        return len(todo)


def main(video_dir, wav, name="v1"):
    v = Video(Path(video_dir), wav, name)
    v.load_text()
    v.render()


if __name__ == "__main__":
    main(*sys.argv[1:])
