"""Сцены шорта «Ĉu denove remiso?» (remiso.json) с привязкой смен картинки к словам.

После любой пересборки звука (konstrui.sh): .venv/bin/python -I videos/12-partio-12/mallongaj/remiso_scenoj.py
Распознаёт каждый кусок готового sono/remiso.wav (MMS, эсперанто), находит опорные слова и пишет remiso.json.
Опора — (начало слова, номер вхождения в куске); MMS ставит слова ~0,15 с позже — поправка VORTO_FRUE.
"""
import json
import subprocess
import sys
from pathlib import Path

import chess
import chess.pgn
import numpy as np
import torch
from transformers import AutoProcessor, Wav2Vec2ForCTC

D = Path(__file__).resolve().parent
VORTO_FRUE = 0.15


def pecoj():
    pt = []
    for ln in (D / "sono/remiso-pecoj-tempoj.txt").read_text().splitlines():
        a, p = ln.split("\t"); m, s = a.split(":"); pt.append((int(m) * 60 + float(s), p.strip()))
    raw = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(D / "sono/remiso.wav")], capture_output=True, text=True).stdout
    end = float(raw)
    return {p: (a, pt[i + 1][0] if i + 1 < len(pt) else end) for i, (a, p) in enumerate(pt)}


def vortoj(P):
    proc = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="epo")
    model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="epo", ignore_mismatched_sizes=True,
                                           use_safetensors=True).eval()
    pad = proc.tokenizer.pad_token_id
    out = {}
    for p, (t0, t1) in P.items():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-to", str(t1), "-i", str(D / "sono/remiso.wav"),
                              "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32); x = x / (np.abs(x).max() + 1e-9) * 0.9
        with torch.no_grad():
            ids = model(**proc(x, sampling_rate=16000, return_tensors="pt")).logits.argmax(-1)[0].tolist()
        dt = (t1 - t0) / len(ids)
        ws, cur, ts, prev = [], "", None, None
        for i, k in enumerate(ids + [-1]):
            c = "|" if k == -1 else proc.tokenizer.convert_ids_to_tokens(k)
            if k == prev or k == pad:
                prev = k; continue
            prev = k
            if c == "|":
                if cur: ws.append((ts, cur))
                cur = ""
            else:
                if not cur: ts = t0 + i * dt
                cur += c
        out[p] = ws
        print(p, " ".join(f"{w}@{t - t0:.1f}" for t, w in ws), flush=True)
    return out


def main():
    P = pecoj()
    W = vortoj(P)

    def j(p, prefikso, n=1):
        a, z = P[p]
        hits = [t for t, w in W[p] if w.startswith(prefikso)]
        if len(hits) < n:
            sys.exit(f"{p}: «{prefikso}» #{n} ne trovita: {[w for _, w in W[p]]}")
        return round(max(0.0, (hits[n - 1] - VORTO_FRUE - a) / (z - a)), 3)

    g = chess.pgn.read_game(open(D.parent / "partio-12.pgn")); b = g.board()
    for m in list(g.mainline_moves())[:66]: b.push(m)
    for ms in (["Kb1", "Qxd3+", "Kb2", "Re2+", "Ka3", "Qxc3", "Bxc5", "Qa5#"], ["Bxe2", "Rxe2+", "Kd3", "Bf5#"]):
        y = b.copy(); [y.push_san(m) for m in ms]; assert y.is_checkmate()

    K = ["Kb1", "Qxd3+", "Kb2", "Re2+", "Ka3", "Qxc3", "Bxc5", "Qa5#"]
    KN = ["34. Kb1", "Qxd3+", "35. Kb2", "Re2+", "36. Ka3", "Qxc3", "37. Bxc5", "Qa5#"]
    kl = ["34. Kb1", "34… Qxd3+", "35. Kb2", "35… Re2+", "36. Ka3", "36… Qxc3", "37. Bxc5", "37… Qa5#"]
    t_ne = j("1.4", "ne")
    kb1 = [{"je": round(t_ne + i * 0.05, 3), "variajxo": K[:i + 2],
            "linio": ("… " if i + 2 > 3 else "") + " ".join(KN[max(0, i - 1):i + 2]),
            "grande": kl[i + 1], "grande2": "Ne." if i < 2 else "mato post 4 movoj"} for i in range(7)]
    kb1[-1].update({"grande": "#", "ruga": True, "fajro": "a3", "grando": 260})
    TW = ["Bxe2", "Rxe2+", "Kd1", "Rd2+", "Kc1", "Ree2"]
    cfg = {"titolo": "Ĉu denove remiso? · partio 12", "rapido": 1.4, "scenoj": [
        {"peco": "1.1", "ply": 65, "linio": "33. Bf2", "sinsekvo": [
            {"grande": "Partio 12", "grande2": "Gukeŝ – Sindarov"},
            {"je": j("1.1", "materialo"), "grande": "Materialo…", "grande2": "egala"},
            {"je": j("1.1", "tridek"), "grande": "31 : 31", "grande2": "materialo egala"},
            {"je": j("1.1", "nu"), "grande": "Ĉu denove remiso?", "grando": 100, "grande2": "31 : 31"}]},
        {"peco": "1.2", "ply": 66, "linio": "33… Qe2+!", "sagoj": ["e6e2:r"], "ruga": True, "sinsekvo": [
            {"grande": "Qe2+!"},
            {"je": j("1.2", "ŝako"), "grande": "Qe2+!", "grande2": "ŝako!"}]},
        {"peco": "1.3", "ply": 66, "linio": "33… Qe2+!", "sinsekvo": [
            {"sagoj": ["d3e2"], "lumoj": ["e2"], "grande": "Qe2+!", "grande2": "rekte sub la kuriero"},
            {"je": j("1.3", "sed"), "sagoj": ["c2b1", "d3e2"], "lumoj": ["b1", "e2"], "grande": "2 movoj",
             "grande2": "Kb1 aŭ Bxe2"}]},
        {"peco": "1.4", "ply": 66, "linio": "33… Qe2+!", "sinsekvo": [
            {"sagoj": ["c2b1"], "grande": "Kb1?", "grande2": "eble forkuri?"},
            {"je": j("1.4", "reĝo"), "variajxo": ["Kb1"], "linio": "34. Kb1", "grande": "34. Kb1?", "grande2": "eble forkuri?"}]
            + kb1},
        {"peco": "1.5", "ply": 66, "linio": "33… Qe2+!", "sinsekvo": [
            {"sagoj": ["d3e2"], "grande": "Bxe2?", "grande2": "do prenu la damon!"},
            {"je": j("1.5", "kuriero"), "variajxo": ["Bxe2"], "linio": "34. Bxe2", "grande": "34. Bxe2", "grande2": "do prenu la damon!"},
            {"je": j("1.5", "turo"), "variajxo": ["Bxe2", "Rxe2+"], "linio": "34. Bxe2 Rxe2+", "grande": "34… Rxe2+", "grande2": "ŝako!"}]},
        {"peco": "1.6", "ply": 66, "variajxo": TW[:2], "linio": "34. Bxe2 Rxe2+", "sinsekvo": [
            {"grande": "?", "grande2": "kien la reĝo?"},
            {"je": j("1.6", "do"), "variajxo": TW[:2] + ["Kd3"], "linio": "… 35. Kd3??", "grande": "35. Kd3??", "grande2": "reĝo d3?"},
            {"je": j("1.6", "kuriero"), "variajxo": TW[:2] + ["Kd3", "Bf5#"], "linio": "… 35. Kd3?? Bf5#",
             "grande": "#", "grando": 260, "ruga": True, "grande2": "Bf5 — mato!", "fajro": "d3"}]},
        {"peco": "1.7", "ply": 66, "variajxo": TW[:2], "linio": "34. Bxe2 Rxe2+", "sinsekvo": [
            {"grande": "Kd1?", "grande2": "reĝo d1?", "sagoj": ["c2d1"]},
            {"je": j("1.7", "d"), "variajxo": TW[:3], "linio": "… 35. Kd1", "grande": "35. Kd1", "grande2": "reĝo d1?"},
            {"je": j("1.7", "turo"), "variajxo": TW[:4], "linio": "… 35. Kd1 Rd2+", "grande": "35… Rd2+", "grande2": "ŝako!"},
            {"je": j("1.7", "reĝo", 2), "variajxo": TW[:5], "linio": "… 35. Kd1 Rd2+ 36. Kc1", "grande": "36. Kc1", "grande2": "reĝo c1…"},
            {"je": j("1.7", "la"), "variajxo": TW[:5], "sagoj": ["e8e2:r"], "linio": "… 35. Kd1 Rd2+ 36. Kc1", "grande": "36. Kc1",
             "grande2": "kaj la dua turo…"},
            {"je": j("1.7", "e", 1) if any(w == "e" or w.startswith("ed") for _, w in W["1.7"]) else j("1.7", "turo", 2),
             "variajxo": TW, "lumoj": ["d2", "e2"], "linio": "… 35. Kd1 Rd2+ 36. Kc1 Ree2", "grande": "36… Ree2",
             "grande2": "kaj la dua turo — e2!"}]},
        {"peco": "1.8", "ply": 66, "variajxo": TW, "linio": "… 35. Kd1 Rd2+ 36. Kc1 Ree2", "lumoj": ["d2", "e2"], "sinsekvo": [
            {"grande": "2 turoj", "grande2": "sur la dua horizontalo"},
            {"je": j("1.8", "el"), "grande": "31", "grande2": "blankaj movoj"},
            {"je": j("1.8", "du", 2), "grande": "25 / 31", "ruga": True, "grande2": "finiĝas per mato"},
            {"je": j("1.8", "aliaj"), "grande": "6 / 31", "grande2": "la aliaj — la damo pereas"},
            {"je": j("1.8", "hove"), "grande": "Ho ve…", "ruga": True, "grande2": "la damo pereas", "fajro": "c1"}]},
        {"peco": "1.9", "ply": 66, "linio": "33… Qe2+! · 0–1", "sinsekvo": [
            {"foto": "gukesh", "grande": "„Mi tute perdis la senton de danĝero.“", "grando": 76, "grande2": "— Gukeŝ"},
            {"je": j("1.9", "kaj"), "foto": "sindarov", "grande": "21 jaroj!", "grande2": "la naskiĝtago de Sindarov"}]},
        {"peco": "1.10", "ply": 65, "linio": "33. Bf2 … ?", "sagoj": ["e6e2:r"], "sinsekvo": [
            {"grande": "Ĉu vi vidus Qe2+?", "grando": 100, "grande2": ""},
            {"je": j("1.10", "skrib"), "grande": "Ĉu vi vidus Qe2+?", "grando": 100, "grande2": "Skribu en la komentoj!"}]}]}
    (D / "remiso.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("preta:", D / "remiso.json")


if __name__ == "__main__":
    main()
