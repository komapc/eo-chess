"""Сцены вертикального tp-ролика «musi nanpa 12» (musi12.json для tools/tt_tabulo.py) со сменами картинки на словах.

Запуск из корня проекта: .venv/bin/python -I videos/tp-12-musi-12/scenoj.py [--seka]
Есть sono/musi12.wav + sono/musi12-pecoj-tempoj.txt — распознаёт каждый кусок (MMS, модель эсперанто: токипона ей
по звукам близка) и ставит смену на начало опорного слова; нет записи или слово не нашлось — оценка по месту слова в тексте.
"""
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

import chess
import chess.pgn

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / "tools"))
from tt_pesilo import read_pecoj  # noqa: E402

VORTO_FRUE = 0.15
WAV, TEMPOJ = D / "sono/musi12-provo.wav", D / "sono/musi12-pecoj-tempoj.txt"
TEKSTO = {p: t for p, _, t in read_pecoj(D / "pecoj.txt")}


def pecoj_tempoj():
    pt = []
    for ln in TEMPOJ.read_text().splitlines():
        if "gluo" in ln:                          # строки склеек — не начала кусков
            continue
        a, p = ln.split("\t"); m, s = a.split(":"); pt.append((int(m) * 60 + float(s), p.strip()))
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(WAV)], capture_output=True, text=True).stdout)
    return {p: (a, pt[i + 1][0] if i + 1 < len(pt) else end) for i, (a, p) in enumerate(pt)}


def vortoj(P):
    import numpy as np
    import torch
    from transformers import AutoProcessor, Wav2Vec2ForCTC
    proc = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="epo")
    model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="epo", ignore_mismatched_sizes=True,
                                           use_safetensors=True).eval()
    pad = proc.tokenizer.pad_token_id
    out = {}
    for p, (t0, t1) in P.items():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-to", str(t1), "-i", str(WAV),
                              "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32); x = x / (np.abs(x).max() + 1e-9) * 0.9
        with torch.no_grad():
            ids = model(**proc(x, sampling_rate=16000, return_tensors="pt")).logits.argmax(-1)[0].tolist()
        dt = (t1 - t0) / len(ids)
        ws, cur, ts, prev = [], "", [], None
        for i, k in enumerate(ids + [-1]):
            c = "|" if k == -1 else proc.tokenizer.convert_ids_to_tokens(k)
            if k == prev or k == pad:
                prev = k; continue
            prev = k
            if c == "|":
                if cur: ws.append((ts[0], cur, ts))
                cur, ts = "", []
            else:
                ts.append(t0 + i * dt)
                cur += c
        out[p] = ws
        print(p, " ".join(f"{w}@{t - t0:.1f}" for t, w, _ in ws), flush=True)
    return out


def main():
    seka = "--seka" in sys.argv or not (WAV.exists() and TEMPOJ.exists())
    P = None if seka else pecoj_tempoj()
    W = {}
    if not seka:                                  # распознавание — в кэше по хешу дорожки и времён кусков
        import hashlib
        key = hashlib.sha1(WAV.read_bytes() + TEMPOJ.read_bytes()).hexdigest()[:16]
        kf = D / ".kasxmemoro" / f"scenoj-asr-{key}.json"
        if kf.exists():
            W = {p: [tuple(x) for x in v] for p, v in json.loads(kf.read_text()).items()}
        else:
            W = vortoj(P)
            kf.parent.mkdir(exist_ok=True)
            kf.write_text(json.dumps(W))

    def j(p, prefikso, n=1):
        """Доля куска p, где начинается n-е слово на prefikso (по записи или по тексту)."""
        if W.get(p):
            a, z = P[p]
            pr = prefikso.replace("w", "v")         # модель эсперанто пишет w как v, слова иногда сливает
            hits = []                               # начало слова, внутри слитного слова (≥3 букв) или похоже
            for t, w, ct in W[p]:
                if w.startswith(pr) or (len(pr) > 3 and difflib.SequenceMatcher(None, w[:len(pr)], pr).ratio() >= 0.75):
                    hits.append(t)
                elif len(pr) >= 3 and pr in w:
                    hits.append(ct[w.index(pr)])
            if len(hits) >= n:
                return round(min(0.97, max(0.0, (hits[n - 1] - VORTO_FRUE - a) / (z - a))), 3)
            print(f"  {p}: «{prefikso}» #{n} — ne en ASR {[w for _, w, _ in W[p]]}, takso laŭ teksto", flush=True)
        t = TEKSTO[p].lower()
        pos = [m.start() for m in re.finditer(r"\b" + re.escape(prefikso), t)]
        if len(pos) < n:
            sys.exit(f"{p}: «{prefikso}» #{n} ne en teksto: {t}")
        return round(pos[n - 1] / len(t), 3)

    # проверка линий
    g = chess.pgn.read_game(open(D / "partio-12.pgn")); b = g.board()
    for m in list(g.mainline_moves())[:66]: b.push(m)
    K = ["Kb1", "Qxd3+", "Kb2", "Re2+", "Ka3", "Qxc3", "Bxc5", "Qa5#"]
    y = b.copy(); [y.push_san(m) for m in K]; assert y.is_checkmate()

    def pulso(p, ply, linio, n):
        """«sama» №n: 0.00 подпрыгивает (крупно → обычно)."""
        t = j(p, "sama", n)
        return [{"je": t, "ply": ply, "linio": linio, "grande": "0.00", "grando": 300, "grande2": "sama (equal)"},
                {"je": round(t + 0.07, 3), "ply": ply, "linio": linio, "grande": "0.00", "grando": 230,
                 "grande2": "sama (equal)"}]

    MATO = {"variajxo": K, "lumoj": ["b2", "a4", "b4", "a2:b", "b3:b"],
            "sagoj": ["a5a3:r", "a5b4", "d7a4", "e2b2"]}
    cfg = {"titolo": "musi nanpa 12 · toki pona", "radiko": ".", "rapido": 1.15, "sono": "musi12-provo.wav", "scenoj": [
        {"peco": "0.1", "ply": 0, "sinsekvo": [
            {"grande": "toki!", "grando": 220, "grande2": "(hello!)"},
            {"je": j("0.1", "musi"), "grande": "musi nanpa 12", "grando": 120,
             "grande2": "luka luka tu = 5 + 5 + 2 = 12"}]},
        {"peco": "0.2", "ply": 0, "sinsekvo": [
            {"foto": "gukesh", "grande": "jan Kukesi", "grande2": "walo (white)", "koloro": "w"},
            {"je": j("0.2", "jan", 2), "foto": "sindarov", "grande": "jan Sintalo", "grande2": "pimeja (black)",
             "koloro": "b"}]},
        {"peco": "1.1", "ply": 4, "linio": "1. e4 e5 2. Nf3 Nf6", "sinsekvo": [
            {"grande": "open pi ma Losi", "grando": 110, "grande2": "= Petrov (Russian) Defense"},
            {"je": j("1.1", "sin"), "grande": "sin!", "grando": 220, "grande2": "(again!)"}]},
        {"peco": "1.2", "ply": 4, "linio": "1. e4 e5 2. Nf3 Nf6", "sinsekvo": [
            {"grande": "musi 4 · musi 10", "grando": 100, "grande2": "open pi ma Losi"},
            {"je": j("1.2", "tu"), "grande": "musi 4 · musi 10 · musi 12", "grando": 100,
             "grande2": "tenpo nanpa tu wan = 3rd time"}]},
        {"peco": "1.3", "sinsekvo": [
            {"je": j("1.3", "moku", 1), "ply": 5, "figuro": ["N", "p"], "lumoj": ["e5"], "grande": "3. Nxe5",
             "grande2": "moku! (captures) · soweli li moku e ijo lili"},
            {"je": j("1.3", "moku", 2), "ply": 8, "figuro": ["n", "P"], "lumoj": ["e4"], "grande": "4… Nxe4",
             "grande2": "soweli li moku e ijo lili"},
            {"je": j("1.3", "moku", 3), "ply": 10, "figuro": ["n", "N"], "lumoj": ["c3"], "grande": "5… Nxc3",
             "grande2": "soweli li moku e soweli"},
            {"je": j("1.3", "moku", 4), "ply": 11, "figuro": ["P", "n"], "lumoj": ["c3"], "grande": "6. dxc3",
             "grande2": "ijo lili li moku e soweli"}]},
        {"peco": "2.1", "ply": 15, "figuro": "Q", "grande": "8. Qd5", "koloro": "w", "sinsekvo": [
            {"lumoj": ["d5"], "grande2": "jan lawa meli walo (white queen)"},
            {"je": j("2.1", "insa"), "lumoj": ["d5", "d4:o", "e4:o", "e5:o"], "grande2": "insa (centre)"}]},
        {"peco": "2.2", "ply": 15, "sinsekvo": [
            {"grande": "8. Qd5!?", "grande2": "tawa sin! (new move)"},
            {"je": j("2.2", "jan"), "grande": "0 / 11", "grando": 200,
             "grande2": "jan ala (nobody) · database after 7… Bf5"}]},
        {"peco": "2.3", "ply": 15, "sinsekvo": [
            {"figuro": "Q", "grande": "8. Qd5", "grande2": "wile moku (wants to capture)"},
            {"je": j("2.3", "jan"), "figuro": ["Q", "b"], "sagoj": ["d5f5:r", "d5f7"], "lumoj": ["f5"],
             "grande": "jan sewi", "grande2": "(bishop) · + ijo lili f7 (pawn)"}]},
        {"peco": "3.1", "sinsekvo": [
            {"ply": 17, "figuro": "K", "lumoj": ["c1"], "grande": "9. O-O-O", "grande2": "jan lawa walo (white king)",
             "koloro": "w"},
            {"je": j("3.1", "tu"), "ply": 26, "figuro": ["K", "k"], "lumoj": ["b1", "c8"], "grande": "13… O-O-O",
             "grande2": "jan lawa tu (two kings)"},
            {"je": j("3.1", "poka"), "ply": 26, "figuro": ["K", "k"], "lumoj": ["b1", "c8"],
             "sagoj": ["e1b1", "e8c8"], "grande": "poka sama", "grande2": "(same side)"}]},
        {"peco": "3.2", "sinsekvo": [
            {"ply": 27, "linio": "14. Nd4", "grande": "0.00", "grando": 230, "grande2": "musi li sama (equal)"}]
            + pulso("3.2", 31, "16. c4", 1) + pulso("3.2", 35, "18. f3", 2) + pulso("3.2", 40, "20… Qd8", 3)},
        {"peco": "3.3", "ply": 40, "linio": "20… Qd8", "grande": "z z z", "grando": 220,
         "grande2": "mi lape (I'm sleeping) · 0.00"},
        {"peco": "4.1", "ply": 40, "foto": "gukesh", "koloro": "w", "grande": "wile utala!",
         "grande2": "jan Kukesi · walo (wants to fight)"},
        {"peco": "4.2", "figuro": "P", "sinsekvo": [
            {"ply": 40, "sagoj": ["g2g4"], "lumoj": ["g2"], "grande": "21. g4", "grande2": "ijo lili (pawn)"},
            {"je": j("4.2", "tawa"), "ply": 41, "lumoj": ["g4"], "grande": "21. g4", "grande2": "ijo lili li tawa!"},
            {"je": j("4.2", "utala"), "ply": 41, "lumoj": ["g4"], "grande": "21. g4", "grande2": "utala! (attack!)"}]},
        {"peco": "5.1", "figuro": "K", "koloro": "w", "sinsekvo": [
            {"ply": 48, "lumoj": ["b1"], "grande": "jan lawa walo", "grando": 110, "grande2": "(white king)"},
            {"je": j("5.1", "insa"), "ply": 49, "lumoj": ["c1", "d4:o", "e4:o", "d5:o", "e5:o"], "grande": "25. Kc1",
             "grande2": "insa (centre)"}]},
        {"peco": "5.2", "figuro": "K", "sinsekvo": [
            {"ply": 50, "sagoj": ["c1d2"], "lumoj": ["d4:o", "e4:o", "d5:o", "e5:o"], "grande": "26. Kd2??",
             "grande2": "insa…"},
            {"je": j("5.2", "insa", 2), "ply": 51, "lumoj": ["d2", "d4:o", "e4:o", "d5:o", "e5:o"],
             "grande": "26. Kd2??", "grande2": "insa… insa…"}]},
        {"peco": "5.3", "ply": 51, "lumoj": ["d2"], "grande2": "pakala! (blunder)", "sinsekvo": [
            {"grande": "0.00", "grando": 220},
            {"je": 0.3, "grande": "–4.16", "grando": 260, "ruga": True, "fajro": "d2"}]},
        {"peco": "5.4", "figuro": "K", "sinsekvo": [
            {"ply": 51, "lumoj": ["d2"], "grande": "jan lawa o!", "grande2": "(king!)"},
            {"je": j("5.4", "monsi"), "ply": 50, "sagoj": ["c1b1:b"], "lumoj": ["b1:b"], "grande": "26. Kb1",
             "grande2": "o tawa monsi! (go back!)"}]},
        {"peco": "6.1", "figuro": "b", "koloro": "b", "sinsekvo": [
            {"ply": 51, "lumoj": ["f6"], "grande": "jan sewi pimeja", "grando": 100, "grande2": "(black bishop)"},
            {"je": j("6.1", "kama"), "ply": 52, "lumoj": ["e5"], "grande": "26… Be5!",
             "grande2": "jan sewi pimeja li kama"}]},
        {"peco": "6.2", "ply": 54, "sinsekvo": [
            {"figuro": "b", "sagoj": ["f4d2:r"], "grande": "27… Bf4+", "ruga": True, "grande2": "utala! (check)"},
            {"je": j("6.2", "jan"), "figuro": "K", "lumoj": ["d2"], "grande": "27… Bf4+",
             "grande2": "jan lawa o tawa! (king, move!)"}]},
        {"peco": "7.1", "sinsekvo": [
            {"ply": 65, "foto": "sindarov", "koloro": "b", "grande": "jan Sintalo", "grande2": "pimeja (black)"},
            {"je": j("7.1", "pana"), "ply": 66, "figuro": "q", "lumoj": ["e2"], "grande": "33… Qe2+!", "ruga": True,
             "grande2": "pana! (sacrifice)"},
            {"je": j("7.1", "jan", 2), "ply": 66, "figuro": "q", "lumoj": ["e2"], "grande": "33… Qe2+!",
             "ruga": True, "grande2": "jan lawa meli pimeja (black queen)"}]},
        {"peco": "7.2", "ply": 66, "lumoj": ["e2"], "grande": "A!", "grando": 320, "ruga": True,
         "grande2": "33… Qe2+!"},
        {"peco": "7.3", "ply": 66, "sinsekvo": [
            {"variajxo": ["Bxe2"], "figuro": ["B", "q"], "grande": "34. Bxe2",
             "grande2": "nasin wan (way 1): jan sewi walo li moku"},
            {"je": j("7.3", "ike"), "variajxo": ["Bxe2", "Rxe2+"], "grande": "34… Rxe2+", "ruga": True,
             "grande2": "ike! (bad)"}]},
        {"peco": "7.4", "ply": 66, "sinsekvo": [
            {"variajxo": K[:1], "figuro": "K", "grande": "34. Kb1", "grande2": "nasin tu (way 2): jan lawa li tawa"},
            {"je": 0.25, "variajxo": K[:2], "grande": "34… Qxd3+", "grande2": "nasin tu (way 2)"},
            {"je": 0.4, "variajxo": K[:4], "grande": "35. Kb2 Re2+", "grande2": "nasin tu (way 2)"},
            {"je": 0.55, "variajxo": K[:6], "grande": "36. Ka3 Qxc3", "grande2": "nasin tu (way 2)"},
            {"je": max(0.7, j("7.4", "ike")), **MATO, "grande": "37. Bxc5 Qa5#", "ruga": True,
             "grande2": "ike! (bad)"}]},
        {"peco": "7.5", "ply": 66, "sinsekvo": [
            {**MATO, "grande": "#", "grando": 260, "ruga": True, "grande2": "jan lawa walo li moli (checkmate)",
             "fajro": "a3"},
            {"je": j("7.5", "pini"), "foto": "gukesh", "koloro": "w", "grande": "0–1",
             "grande2": "jan Kukesi li pini e musi (resigns)"}]},
        {"peco": "8.1", "ply": 66, "sinsekvo": [
            {"grande": "musi 12 li pini", "grando": 110, "grande2": "(game 12 over)"},
            {"je": j("8.1", "jan"), "foto": "sindarov", "koloro": "b", "grande": "7", "grando": 260,
             "grande2": "luka tu = 5 + 2 = 7"},
            {"je": j("8.1", "jan", 2), "foto": "gukesh", "koloro": "w", "grande": "5", "grando": 260,
             "grande2": "luka = 5"},
            {"je": 0.94, "grande": "7 – 5", "grando": 220, "grande2": "jan Sintalo – jan Kukesi"}]},
        {"peco": "8.2", "ply": 66, "foto": "sindarov", "naskigxtago": "kuko", "sinsekvo": [
            {"grande": "tenpo suno ni", "grando": 100, "grande2": "(that day)"},
            {"je": j("8.2", "sike"), "grande": "21", "grando": 260, "grande2": "sike suno mute wan = 20 + 1 (birthday)"}]},
        {"peco": "8.3", "ply": 66, "foto": "sindarov", "naskigxtago": "capelo",
         "grande": "„tenpo suno ni li tenpo suno pona nanpa wan lon ale mi.“", "grando": 64,
         "grande2": "„Today is the best day of my life“ (Chess.com)"},
        {"peco": "9.1", "ply": 66, "sinsekvo": [
            {"grande": "tp.chess.lipu.dev", "grando": 100, "grande2": "lipu mi (my site) · musi ale (all games)"},
            {"je": j("9.1", "awen"), "grande": "o awen pona!", "grando": 130, "grande2": "tp.chess.lipu.dev"}]}]}
    (D / "musi12.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("preta:", D / "musi12.json", "(seka)" if seka else "")


if __name__ == "__main__":
    main()
