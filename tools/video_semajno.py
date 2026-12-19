"""Видео «La ŝaka semajno»: новости (карточки tools/cards_sNN.py) + задачи на доске (enigmo-N.pgn) с паузой-счётчиком.

Запуск:  .venv/bin/python -I tools/video_semajno.py videos/semajno-2026-51 sono/s51-provo.wav s51
         (RAPIDA="1.3" — ещё и быстрая версия; ABONU="2.6:1" — плашка «ABONU»; как в video_partio.py)
Это video_partio.Video, только вместо одной analizo.pgn — несколько задач enigmo-1.pgn, enigmo-2.pgn … (FEN за ход до
позиции задачи: первый ход — «как было в партии», его подпись и подсветка видны на доске). Узлы всех задач — один список
(задача 2 идёт после задачи 1), переход между задачами — прыжком. Часов нет; оценки — Stockfish, кэш evals.json.
Подсказки в skripto.md — все из video_partio.py (bildoj/…, jaro, reago, retejo, tabulo …), плюс:
  [EKRANO: enigmo 1 — 31. Red1]                              позиция после хода (первое появление задачи — прыжком)
  [EKRANO: enigmo 1 — 31… Rxe5! 32. Rxd3 Re1+ … sagoj: d1d3]  ходы по словам, как «tabulo #…»; после ходов — те же
                                                              опции (sagoj:, kampoj:, ligo:, ekde „…“, surskribo: …)
Пауза «Haltigu la videon»: sono/fiksoj.json {"pauzoj": {"2.5": 5}} — assemble.py вставляет 5 с тишины перед куском,
здесь поверх доски идёт счёт 5…1 (последняя цифра гаснет за 0,35 с до первого слова куска).
Шапка и адрес — video.json рядом со skripto.md: {"hdr": "ŜAKLUDO · LA ŜAKA SEMAJNO 2 · 14–20.12.2026",
"retejo": "eo.chess.lipu.dev/blogo/semajno-2026-51/"}.
"""
import hashlib
import inspect
import json
import os
import re
import sys
import wave
from pathlib import Path

import chess
import chess.engine
import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import video_partio as vp  # noqa: E402
from partioj_site import nodes_of  # noqa: E402

SAN = r"(?:O-O(?:-O)?|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|[a-h](?:x[a-h])?[1-8](?:=[QRBN])?)[+#]?"
MV = re.compile(r"\s*(?:\d+\s*(?:\.\.\.|…|\.)\s*)?(" + SAN + r")[!?]*")
SUB = "Haltigu la videon kaj pensu"


def canon(s):
    """«R4xe5!» и «Rxe5» — один ход для поиска: без оценок, шахов и уточнения исходного поля."""
    s = re.sub(r"[!?+#]", "", s or "")
    m = re.match(r"^([KQRBN])[a-h]?[1-8]?(x?[a-h][1-8])$", s)
    return m.group(1) + m.group(2) if m else s


class Semajno(vp.Video):
    def __init__(self, d, wav, name):
        self.d, self.name = d, name
        cfg = json.loads((d / "video.json").read_text(encoding="utf-8"))
        self.hdr, self.retejo = cfg["hdr"], cfg["retejo"]
        self.nodes, self.gnodes, self.enigmoj = [], [], {}
        for p in sorted(d.glob("enigmo-*.pgn"), key=lambda p: int(re.search(r"(\d+)", p.stem).group(1))):
            g = chess.pgn.read_game(open(p, encoding="utf-8"))
            off = len(self.nodes)
            for n in nodes_of(g):
                n = dict(n, p=n["p"] + off if n["p"] >= 0 else -1, k=[k + off for k in n.get("k", [])])
                self.nodes.append(n)
            self.gnodes.append(g)
            self._collect(g)
            nm = lambda x: x.split(",")[0].upper()       # noqa: E731
            self.enigmoj[int(re.search(r"(\d+)", p.stem).group(1))] = (off, len(self.nodes), nm(g.headers["White"]),
                                                                        nm(g.headers["Black"]))
        assert len(self.nodes) == len(self.gnodes)
        self.evals = self._evals()
        for k, g in enumerate(self.gnodes):            # мат на доске: шкала — к победителю, текст «#»
            bm = g.board()
            if bm.is_checkmate():
                self.evals[k] = {"cp": None, "mate": 0, "w": 0.0 if bm.turn == chess.WHITE else 1.0}
        w = wave.open(str(d / wav))
        self.dur = w.getnframes() / w.getframerate()
        self.wav = d / wav
        (d / "video" / "kadroj").mkdir(parents=True, exist_ok=True)
        self.clk, self.skips, self._ab = [], {}, {}
        self.white = self.black = ""
        draw = [vp.canvas, vp.header, vp.font, vp.wrap, vp.clock, vp.eval_txt, vp.white_share, vp.Video.frame,
                vp.Video.anim_board, vp.sticker, vp.fork_sprite, vp.party_hat, vp.emoji, vp.bow_arrow, vp.piece_img,
                vp.path_line, vp.sq_center, Semajno.frame]
        self.src = hashlib.sha1(("".join(inspect.getsource(x) for x in draw)
                                 + repr((vp.BOARD, vp.BX, vp.BY, vp.COLORS, vp.ACCENT, vp.ACCENT2, vp.BG, vp.MUTED,
                                         vp.PANEL, vp.TEXT, vp.W))).encode()).hexdigest()[:8]

    def _evals(self):
        """Stockfish (глубина 22) для каждого узла; кэш evals.json по FEN — правка PGN досчитывает только новые узлы."""
        p = self.d / "evals.json"
        old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        old = old if isinstance(old, dict) else {}
        need = [n["f"] for n in self.nodes if n["f"] not in old and not chess.Board(n["f"]).is_game_over()]
        if need:
            eng = chess.engine.SimpleEngine.popen_uci("/usr/games/stockfish")
            eng.configure({"Threads": 2, "Hash": 256})
            for f in need:
                s = eng.analyse(chess.Board(f), chess.engine.Limit(depth=22))["score"].white()
                old[f] = {"cp": s.score(), "mate": s.mate()}
                print("stockfish", f, old[f], flush=True)
            eng.quit()
            p.write_text(json.dumps(old, indent=0), encoding="utf-8")
        return [old.get(n["f"], {"cp": 0, "mate": None}) for n in self.nodes]

    def enigmo_de(self, i):
        return next(k for k, (a, z, *_) in self.enigmoj.items() if a <= i < z)

    def path(self, cur, w, first):
        if self.enigmo_de(cur) != self.enigmo_de(w):   # другая задача — прыжком (общего предка нет)
            return [("jump", w)]
        return super().path(cur, w, first)

    # ---------- подсказки ----------
    def load_text(self):
        super().load_text()
        seen = set()
        for pid, _ in self.pieces:
            if pid in self.cues:
                self.cues[pid] = [self.enigmo_cue(c, seen, pid) if c.startswith("enigmo") else c for c in self.cues[pid]]

    def enigmo_cue(self, c, seen, pid):
        """«enigmo 1 — 32. Qxe5 Qxd1+! 33. Rxd1 Rxe5 sagoj: …» → «tabulo #11 #12 #13 #14 sagoj: …» (+ salto в первый раз)."""
        m = re.match(r"enigmo\s+(\d+)\s*[—–:-]?\s*(.*)$", c)
        k, rest = int(m.group(1)), m.group(2)
        a, z, *_ = self.enigmoj[k]
        sans, pos = [], 0
        while (mm := MV.match(rest, pos)):
            sans.append(mm.group(1))
            pos = mm.end()
        if not sans:
            raise SystemExit(f"{pid}: «{c}» — ne estas movoj")
        chains = []
        for i in range(a, z):
            if canon(self.nodes[i].get("s")) != canon(sans[0]):
                continue
            ch = [i]
            for s in sans[1:]:
                nx = next((j for j in range(a, z) if self.nodes[j]["p"] == ch[-1] and canon(self.nodes[j].get("s")) == canon(s)), None)
                if nx is None:
                    break
                ch.append(nx)
            if len(ch) == len(sans):
                chains.append(ch)
        if not chains:
            raise SystemExit(f"{pid}: «{c}» — tiuj movoj ne troviĝis en enigmo-{k}.pgn")
        if len(chains) > 1:
            print(f"  ⚠ {pid}: «{' '.join(sans)}» — {len(chains)} lokoj en enigmo-{k}.pgn, prenita la unua")
        out = "tabulo " + " ".join(f"#{i}" for i in chains[0]) + rest[pos:] + (" salto" if k not in seen else "")
        seen.add(k)
        return out

    def plan(self):
        ev = super().plan()
        fx = self.d / "sono" / "fiksoj.json"
        pz = json.loads(fx.read_text(encoding="utf-8")).get("pauzoj", {}) if fx.exists() else {}
        for pid, sec in pz.items():
            if pid not in getattr(self, "recorded", {pid}):
                continue
            a, _ = self.piece_words(pid)
            fin = self.T[a] - 0.35
            for k in range(int(sec), 0, -1):
                ev.append({"t": fin - k, "k": "marko", "dum": 1.0, "jaro": {"k": "jaro", "a": str(k), "sub": SUB}})
        ev.sort(key=lambda e: e["t"])
        return ev

    def encode(self, out, mp4, **kw):
        if os.environ.get("NUR_PLANO"):                # NUR_PLANO=1 — только кадры и plano.json (раскадровка), без mp4
            return 0
        return super().encode(out, mp4, **kw)

    # ---------- кадры ----------
    def fino(self, p):
        img, d = vp.canvas()
        vp.header(d, self.hdr)
        x = 800                               # левые ~40% пусты: там встают элементы конечной заставки YouTube
        for i, ln in enumerate(["Novaĵoj kun fontoj", "Du pozicioj por solvi", "Ŝaka glosaro"]):
            d.ellipse([x, 262 + i * 80, x + 20, 282 + i * 80], fill=vp.ACCENT2)
            d.text((x + 40, 240 + i * 80), ln, font=vp.font(54), fill=vp.TEXT)
        dom, _, pado = self.retejo.partition("/")
        d.text((x, 520), dom, font=vp.font(80, True), fill=vp.ACCENT)
        if pado:
            d.text((x, 625), "/" + pado, font=vp.font(44), fill=vp.MUTED)
        d.text((x, 780), "Abonu la kanalon Ŝakludo!", font=vp.font(56, True), fill=vp.ACCENT2)
        img.save(p)

    def frame(self, e):
        if e["k"] == "fino":
            key = hashlib.sha1((inspect.getsource(Semajno.fino) + self.hdr + self.retejo).encode()).hexdigest()[:12]
            p = self.d / "video" / "kadroj" / f"{key}.png"
            if not p.exists():
                self.fino(p)
            return p
        if e["k"] == "tabulo":
            _, _, self.white, self.black = self.enigmoj[self.enigmo_de(e["n"])]
        return super().frame(e)


def main(video_dir, wav, name="v1"):
    v = Semajno(Path(video_dir), wav, name)
    v.load_text()
    v.render()


if __name__ == "__main__":
    main(*sys.argv[1:])
