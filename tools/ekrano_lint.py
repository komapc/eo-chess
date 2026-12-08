"""Проверка подсказок [EKRANO: …] в skripto.md ролика — без звука и без сборки.

Запуск из корня проекта:  .venv/bin/python -I tools/ekrano_lint.py videos/07-partio-7
Читает подсказки так же, как tools/video_partio.py (подсказки перед абзацем относятся к нему; до «### ⚠»), и сообщает:
  ✗ — сломается или пропадёт при сборке: слово из «ĉe/ekde „…“» не в своём абзаце, нет файла bildoj/…,
      нет человека в data/fotoj/homoj.json, узла #N нет в analizo.pgn, «surskribo» без двоеточия, «sago» вместо «sagoj:»,
      абзаца с подсказками нет в pecoj.txt (подсказки уедут к другому абзацу);
  ⚠ — сборщик это молча пропустит: неизвестный вид подсказки, лишнее «ĉe», не-поля в «sagoj:», шаг назад без «ekde».
Выход: код 1, если есть ✗.
"""
import json
import re
import sys
from pathlib import Path

import chess.pgn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from partioj_site import nodes_of  # noqa: E402
from video_partio import HOMOJ, MAXPASS, norm  # noqa: E402

KINDS = ("tabulo", "bildoj/", "reago", "jaro", "glumarko", "retejo")
GLUMARKOJ = ("forko", "ofero")
Q = r"„([^“”\"]+)"


def blocks(text):
    """[(подсказки, абзац)] — как Video.load_text."""
    out, pend = [], []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("### ⚠"):
            break
        if s.startswith("[EKRANO"):
            pend.append(s[len("[EKRANO:"):].rstrip("]").strip())
            continue
        if not s or s[0] in "#*>-[":
            continue
        out.append((pend, s))
        pend = []
    if pend:
        out.append((pend, ""))
    return out


def ancestors(nodes, i):
    out = []
    while i >= 0:                       # как Video.ancestors: у корня p = −1
        out.append(i)
        i = nodes[i]["p"]
    return out


def main(video_dir):
    d = Path(video_dir)
    nodes = nodes_of(chess.pgn.read_game(open(d / "analizo.pgn", encoding="utf-8")))
    homoj = json.loads((HOMOJ / "homoj.json").read_text(encoding="utf-8"))
    errs = warns = 0
    cur = 0
    pec = d / "pecoj.txt"                # подсказки цепляются к абзацу, только если он есть в pecoj.txt (как в load_text)
    P = {norm(ln) for ln in pec.read_text(encoding="utf-8").splitlines()
         if ln.strip() and not ln.startswith("[")} if pec.exists() else None

    def say(bad, cue, msg):
        nonlocal errs, warns
        errs += bad
        warns += not bad
        print(f"{'✗' if bad else '⚠'} {msg}\n    [EKRANO: {cue[:110]}]")

    for cues, par in blocks((d / "skripto.md").read_text(encoding="utf-8")):
        words = f" {norm(re.sub(r'[*`✂]', '', par))} "
        if cues and P is not None and words.strip() not in P:
            say(1, cues[0], f"la alineo «{par[:50]}…» ne estas en pecoj.txt — la indikoj glitos al alia alineo "
                            "(rulu tools/legado.py kaj tools/pecoj.py)")
        for cue in cues:
            if not cue.startswith(KINDS):
                say(0, cue, "nekonata speco — la konstruilo ĝin ignoras")
                continue
            for kw, x in re.findall(rf"(ĉe|ekde):?\s*{Q}", cue):
                if f" {norm(x)} " not in words:
                    say(1, cue, f"«{kw} „{x}“» ne troviĝas en la sekva alineo")
            if cue.startswith("bildoj/") and not (d / cue.split()[0]).exists():
                say(1, cue, f"mankas la dosiero {cue.split()[0]}")
            if cue.startswith("reago") and cue.split()[1] not in homoj:
                say(1, cue, f"«{cue.split()[1]}» ne estas en data/fotoj/homoj.json")
            if cue.startswith("glumarko") and cue.split()[1].split(":")[0] not in GLUMARKOJ:
                say(0, cue, f"glumarko «{cue.split()[1]}» — konataj: {', '.join(GLUMARKOJ)}")
            if not cue.startswith("tabulo"):
                continue
            if re.search(r"surskribo\s*„", cue):
                say(1, cue, "«surskribo» sen dupunkto — la subskribo perdiĝos (bezonas «surskribo: „…“»)")
            m = re.search(rf"surskribo:\s*{Q}[“”\"]", cue)
            if m and "„" in m.group(1):
                say(0, cue, "interna „…“ en la subskribo — ĝi estos tranĉita")
            if re.search(r"\bsago\b", cue):
                say(1, cue, "«sago» — la konstruilo komprenas nur «sagoj: a1b2»")
            m = re.search(r"sagoj:\s*([^;\]]*)", cue)
            if m:
                ok = re.match(r"[a-h1-8 ,]+", m.group(1))
                rest = m.group(1)[ok.end() if ok else 0:]
                if re.search(r"[a-h][1-8][a-h][1-8]", rest):
                    say(0, cue, "en «sagoj:» estas ne-kampoj (ekz. «ruĝa» aŭ «ĉe» inter sagoj) — la postaj sagoj perdiĝos")
            rest = re.sub(rf"(ligo|radio|vojo|marko):[^;]*", "", cue)
            if len(re.findall(r"ĉe\s*„", rest)) > 1:
                say(0, cue, "pli ol unu «ĉe» — validas nur la unua")
            if re.search(r"ĉe\s*„", rest) and not re.search(r"(sagoj|kampoj):", rest):
                say(0, cue, "«ĉe» sen «sagoj:»/«kampoj:» — ĝi nenion faras")
            ekde = "ekde" in cue
            for k, w in enumerate(int(x) for x in re.findall(r"#(\d+)", cue)):
                if w >= len(nodes):
                    say(1, cue, f"#{w} ne ekzistas (nodoj 0–{len(nodes) - 1})")
                    continue
                anc = ancestors(nodes, cur)
                if w in anc and w != cur and k == 0 and not ekde and nodes[w]["m"] and nodes[cur]["m"]:
                    say(0, cue, f"#{w} estas malantaŭ #{cur} — sen «ekde» la tabulo restas ĉe #{cur}")
                    continue
                aw = ancestors(nodes, w)
                common = next(a for a in aw if a in anc)
                if aw.index(common) > MAXPASS + 4:
                    print(f"ℹ #{cur} → #{w}: {aw.index(common)} duonmovoj — salto, poste la lastaj {MAXPASS}\n"
                          f"    [EKRANO: {cue[:110]}]")
                cur = w
    print(f"\n{errs} eraroj, {warns} avertoj")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
