"""Сцены шорта «La kuriero» (kuriero.json) с привязкой смен картинки к словам.

После любой пересборки звука (konstrui.sh): .venv/bin/python -I videos/13-partio-13/mallongaj/kuriero_scenoj.py
Распознаёт каждый кусок готового sono/kuriero.wav (MMS, эсперанто), находит опорные слова и пишет kuriero.json.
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
    for ln in (D / "sono/kuriero-pecoj-tempoj.txt").read_text().splitlines():
        a, p = ln.split("\t"); m, s = a.split(":"); pt.append((int(m) * 60 + float(s), p.strip()))
    raw = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(D / "sono/kuriero.wav")], capture_output=True, text=True).stdout
    end = float(raw)
    return {p: (a, pt[i + 1][0] if i + 1 < len(pt) else end) for i, (a, p) in enumerate(pt)}


def vortoj(P):
    proc = AutoProcessor.from_pretrained("facebook/mms-1b-all", target_lang="epo")
    model = Wav2Vec2ForCTC.from_pretrained("facebook/mms-1b-all", target_lang="epo", ignore_mismatched_sizes=True,
                                           use_safetensors=True).eval()
    pad = proc.tokenizer.pad_token_id
    out = {}
    for p, (t0, t1) in P.items():
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-to", str(t1), "-i", str(D / "sono/kuriero.wav"),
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

    def j(p, prefikso, n=1, fb=None):
        a, z = P[p]
        hits = [t for t, w in W[p] if w.startswith(prefikso)]
        if len(hits) < n:
            if fb is not None:
                print(f"  ! {p}: «{prefikso}» #{n} ne trovita → {fb}", file=sys.stderr)
                return fb
            sys.exit(f"{p}: «{prefikso}» #{n} ne trovita: {[w for _, w in W[p]]}")
        return round(max(0.0, (hits[n - 1] - VORTO_FRUE - a) / (z - a)), 3)

    g = chess.pgn.read_game(open(D.parent / "partio-13.pgn")); b = g.board()
    ml = list(g.mainline_moves())
    for m in ml[:111]: b.push(m)
    assert b.fen().startswith("8/6bk/8/p3q1p1/P5P1/1P5P/5PK1/3Q4 b"), b.fen()
    BF = ["Bf8", "Qd3+", "Kg7", "Qd7+", "Kh6", "Qc6+", "Bd6"]
    y = b.copy(); [y.push_san(m) for m in BF]
    G = "Sindarov – Gukeŝ"
    cfg = {"titolo": "La kuriero · partio 13", "rapido": 1.4, "scenoj": [
        {"peco": "1.1", "ply": 111, "linio": "56. Qxd1", "sinsekvo": [
            {"je": 0, "grande": "Partio 13", "grande2": G},
            {"je": j("1.1", ("sindarov", "alsin", "als"), fb=0.25), "grande": "7 : 5", "grande2": "al Sindarov sufiĉas remiso"},
            {"je": j("1.1", ("mond", "monĉ"), fb=0.5), "grande": "½", "grando": 260, "grande2": "= mondĉampiono"},
            {"je": j("1.1", "sed", fb=0.75), "foto": "gukesh", "grande": "Ŝanco!", "grande2": "por Gukeŝ"}]},
        {"peco": "1.2", "ply": 111, "linio": "56. Qxd1", "sinsekvo": [
            {"je": 0, "grande": "10:59", "grande2": "Gukeŝ: horloĝo"},
            {"je": j("1.2", "kaj", fb=0.4), "grande": "12 s", "ruga": True, "grande2": "kaj li ludas…"},
            {"je": j("1.2", "damo", fb=0.7), "variajxo": ["Qe4+"], "linio": "56… Qe4+", "grande": "56… Qe4+",
             "grande2": "damo e4 — ŝako!"}]},
        {"peco": "1.3", "ply": 111, "linio": "56. Qxd1", "sinsekvo": [
            {"je": 0, "grande": "Sed…", "grande2": "la forta movo estis alia"},
            {"je": j("1.3", "kuriero", 1, 0.15), "variajxo": BF[:1], "linio": "56… Bf8!", "grande": "56… Bf8!",
             "grande2": "kuriero f8!"},
            {"je": j("1.3", "kuriero", 2, 0.3), "variajxo": BF[:2], "linio": "56… Bf8! 57. Qd3+",
             "grande": "57. Qd3+", "grande2": "la kuriero revenas"},
            {"je": j("1.3", "kaŝ", fb=0.45), "variajxo": BF[:5], "lumoj": ["h6:o"], "linio": "… 57… Kg7 58. Qd7+ Kh6",
             "grande": "58… Kh6", "grande2": "la reĝo kaŝiĝas sur h6"},
            {"je": j("1.3", "kovr", fb=0.62), "variajxo": BF, "lumoj": ["d6:b", "h6:o"], "linio": "… 58… Kh6 59. Qc6+ Bd6",
             "grande": "59… Bd6", "grande2": "la kuriero kovras la reĝon"},
            {"je": j("1.3", "nigro", fb=0.8), "variajxo": BF, "lumoj": ["d6:b", "h6:o"], "linio": "56… Bf8! — Sesse",
             "grande": "–2,0", "grando": 200, "grande2": "granda avantaĝo por nigro"}]},
        {"peco": "1.4", "ply": 111, "variajxo": BF[:1], "linio": "56… Bf8!", "sinsekvo": [
            {"je": 0, "foto": "gukesh", "grande": "„Ĝi estas tre komputila venko.“", "grando": 76, "grande2": "— Gukeŝ"}]},
        {"peco": "1.5", "ply": 112, "linio": "56… Qe4+", "sinsekvo": [
            {"je": 0, "foto": "sindarov", "grande": "56… Qe4+", "grande2": "kaj nun Sindarov…"},
            {"je": j("1.5", "tri", fb=0.5), "foto": "sindarov", "grande": "3", "grando": 260,
             "grande2": "solaj movoj sinsekve"}]},
        {"peco": "1.6", "ply": 112, "linio": "56… Qe4+", "sinsekvo": [
            {"je": 0, "grande": "1", "grando": 200, "grande2": "sola movo"},
            {"je": j("1.6", ("peono", "piono"), 1, 0.08), "ply": 113, "linio": "57. f3!", "grande": "57. f3!", "grande2": "1 · sola movo"},
            {"je": j("1.6", "du", fb=0.3), "ply": 114, "variajxo": ["Qc2+"], "linio": "57… Qd4 58. Qc2+!",
             "grande": "58. Qc2+!", "grande2": "2 · sola movo — ŝako!"},
            {"je": j("1.6", "tri", fb=0.6), "ply": 116, "linio": "58… Kh6", "grande": "3", "grando": 200,
             "grande2": "kaj tri…"},
            {"je": j("1.6", ("peono", "piono"), 2, 0.72), "ply": 117, "linio": "59. h4!!", "ruga": True, "grande": "59. h4!!",
             "grande2": "3 · sola movo"},
            {"je": j("1.6", "ofer", fb=0.88), "ply": 117, "linio": "59. h4!!", "ruga": True, "lumoj": ["h4"],
             "grande": "59. h4!!", "grande2": "ofero! · Sesse: 0,00"}]},
        {"peco": "1.7", "ply": 117, "linio": "59. h4!!", "lumoj": ["h4"], "sinsekvo": [
            {"je": 0, "foto": "gukesh", "grande": "„Mi tute maltrafis, ke li havas h4.“", "grando": 76,
             "grande2": "— Gukeŝ"}]},
        {"peco": "1.8", "ply": 137, "linio": "69. Kf2 · ½–½", "sinsekvo": [
            {"je": 0, "grande": "+10", "grande2": "movojn poste"},
            {"je": j("1.8", ("remis", "rimis"), fb=0.3), "grande": "½ – ½", "grande2": "69 movoj"},
            {"je": j("1.8", "sindarov", fb=0.45), "foto": "sindarov", "grande": "7½ : 5½", "grande2": "Sindarov venkas la matĉon"},
            {"je": j("1.8", "dek", 2, 0.7), "foto": "sindarov", "grande": "19", "grando": 260,
             "grande2": "la 19-a mondĉampiono!"}]},
        {"peco": "1.9", "ply": 111, "linio": "56… ?", "sagoj": ["g7f8:r"], "sinsekvo": [
            {"je": 0, "grande": "Ĉu vi trovus Bf8?", "grando": 100, "grande2": ""},
            {"je": j("1.9", "skrib", fb=0.6), "grande": "Ĉu vi trovus Bf8?", "grando": 100,
             "grande2": "Skribu en la komentoj!"}]}]}
    (D / "kuriero.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("preta:", D / "kuriero.json")


if __name__ == "__main__":
    main()
