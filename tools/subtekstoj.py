"""Субтитры SRT на эсперанто: текст сценария (pecoj.txt) + время каждого слова из распознавания готовой дорожки.

Запуск:  python3 -I tools/subtekstoj.py videos/00-antaurigardo eligo/v0.eo.srt [--rapido=1.18]
Читает:  pecoj.txt, sono/*-pecoj-tempoj.txt, sono/analizo/asr-*.json (по одному файлу),
         subtekstoj-korektoj.txt (необязательно: строки «как в сценарии => как сказано»).
Числа — цифрами (tools/numeroj.py), как на сайте.
Время: буквы сценария сопоставляются с буквами распознавания (difflib) внутри каждого куска; у слова без
совпадений время интерполируется. Титр — до 2 строк по 42 знака и не дольше 7 с; режем предпочтительно после знаков препинания.
--rapido=R: дорожка в ролике ускорена в R раз — все времена делятся на R.
"""
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numeroj import spans as num_spans  # noqa: E402  числа цифрами, как на сайте

LINE, MAXC, MAXDUR = 42, 84, 7.0
LEAD, TAIL, GAP, MINDUR = 0.12, 0.6, 0.08, 1.0
# служебные слова: титр и строка на них не кончаются
FUNC = {"la", "de", "en", "al", "je", "por", "kaj", "el", "pri", "lia", "liaj", "unu", "ĉe", "kun", "sen",
        "kiel", "ke", "tiel", "plej", "pli", "ne", "jam", "ĉi", "da", "post", "antaŭ", "dum", "ĝis", "nur", "tre", "sur", "per", "sub", "super", "inter", "kontraŭ"}


def one(vd, pattern):
    """Единственный файл ролика по шаблону (asr-v1-….json, tp0-pecoj-tempoj.txt) — имена не зашиты под ролик 0."""
    hits = sorted(vd.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f"{vd}/{pattern}: найдено {len(hits)} файлов, нужен один")
    return hits[0]


def norm(c):
    c = unicodedata.normalize("NFC", c.lower())
    return c if re.match(r"[a-zĉĝĥĵŝŭ]", c) else ""


def read_pieces(p):
    pieces, pid = {}, None
    for ln in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(\d+\.\d+)\]", ln)
        if m:
            pid = m.group(1)
            continue
        if pid and ln.strip():
            pieces[pid] = ln.strip()
            pid = None
    return pieces


def word_times(text, hc):
    """[(слово, начало, конец)] для текста куска; hc — [(t, буква)] распознавания этого куска."""
    words = text.split()
    stxt, owner = "", []
    for k, w in enumerate(words):
        for c in w:
            n = norm(c)
            if n:
                stxt += n
                owner.append(k)
    htxt = "".join(c for _, c in hc)
    smap = {}
    for a, b, size in difflib.SequenceMatcher(None, stxt, htxt, autojunk=False).get_matching_blocks():
        for j in range(size):
            smap[a + j] = hc[b + j][0]
    st, en = [None] * len(words), [None] * len(words)
    for idx, k in enumerate(owner):
        if idx in smap:
            st[k] = smap[idx] if st[k] is None else st[k]
            en[k] = smap[idx] + 0.12
    known = [k for k in range(len(words)) if st[k] is not None]
    for k in range(len(words)):                      # интерполяция для слов без совпадений (и для «—»)
        if st[k] is None:
            lo = max((j for j in known if j < k), default=None)
            hi = min((j for j in known if j > k), default=None)
            if lo is None and hi is None:
                raise SystemExit(f"нет ни одного совпадения в куске: {text[:60]}")
            if lo is None:
                st[k] = en[k] = st[hi]
            elif hi is None:
                st[k] = en[k] = en[lo]
            else:
                f = (k - lo) / (hi - lo)
                st[k] = en[k] = en[lo] + f * (st[hi] - en[lo])
    return list(zip(words, st, en))


FILEW = {"a", "bo", "co", "do", "e", "fo", "go", "ho"}
RANKW = {"unu", "du", "tri", "kvar", "kvin", "ses", "sep", "ok"}


def square_split(left, right):
    """Разрыв посреди названия поля («sur bo | du»): так не режем ни титр, ни строку."""
    return left.lower() in FILEW and re.sub(r"[^\w]", "", right.lower()) in RANKW


def chunks(sentence_words):
    """Режем фразу на титры: ≤ MAXC знаков и ≤ MAXDUR секунд, лучше после , : — ;"""
    out, cur = [], []
    for w in sentence_words:
        trial = cur + [w]
        txt = " ".join(x[0] for x in trial)
        if cur and (len(txt) > MAXC or trial[-1][2] - trial[0][1] > MAXDUR):
            cut = max((i for i in range(len(cur) - 1) if re.search(r"[,:;—]$", cur[i][0]) or cur[i + 1][0] == "—"),
                      default=None)
            if cut is not None and len(" ".join(x[0] for x in cur[:cut + 1])) >= 0.4 * MAXC:
                out.append(cur[:cut + 1])
                cur = cur[cut + 1:] + [w]
            else:
                k = len(cur)
                while k > 1 and (cur[k - 1][0].lower() in FUNC or square_split(cur[k - 1][0], (cur + [w])[k][0])):
                    k -= 1
                out.append(cur[:k])
                cur = cur[k:] + [w]
        else:
            cur = trial
    if cur:
        out.append(cur)
    return out


def two_lines(txt):
    if len(txt) <= LINE:
        return txt
    sp = [m.start() for m in re.finditer(" ", txt)]
    ok = [i for i in sp if i <= LINE and len(txt) - i - 1 <= LINE] or sp      # обе строки ≤ LINE, если возможно
    def cost(i):                                  # ближе к середине; лучше после знака; не отрывать число и предлог
        c = abs(i - len(txt) / 2)
        if re.search(r"[,:;—]$", txt[:i]):
            c -= 10
        if re.search(r"(?:^|\s)[\d½-]+$", txt[:i]) or txt[:i].rsplit(" ", 1)[-1].lower() in FUNC:
            c += 8
        if square_split(txt[:i].rsplit(" ", 1)[-1], txt[i + 1:].split(" ", 1)[0]):
            c += 30
        return c
    best = min(ok, key=cost)
    return txt[:best] + "\n" + txt[best + 1:]


def ts(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"


def main(vdir, out_rel, R=1.0):
    vd = Path(vdir)
    pieces = read_pieces(vd / "pecoj.txt")
    kor = vd / "subtekstoj-korektoj.txt"
    if kor.exists():
        for ln in kor.read_text(encoding="utf-8").splitlines():
            if "=>" in ln and not ln.lstrip().startswith("#"):
                a, b = (x.strip() for x in ln.split("=>", 1))
                hits = [p for p, t in pieces.items() if a in t]
                if len(hits) != 1:
                    raise SystemExit(f"исправление «{a}»: найдено в {len(hits)} кусках")
                pieces[hits[0]] = pieces[hits[0]].replace(a, b)
    cues = []
    for ln in one(vd, "sono/*-pecoj-tempoj.txt").read_text().splitlines():
        a, b = ln.split("\t")
        if "gluo" not in b:
            mm, ss = a.split(":")
            cues.append((b, int(mm) * 60 + float(ss)))
    asr = json.loads(one(vd, "sono/analizo/asr-*.json").read_text(encoding="utf-8"))
    chars = sorted((t, c) for blk in asr for c, t in blk["signoj"])
    subs = []
    for i, (pid, t0) in enumerate(cues):
        t1 = cues[i + 1][1] if i + 1 < len(cues) else 1e9
        hc = [(t, norm(c)) for t, c in chars if t0 - 0.3 <= t < t1 - 0.2 and norm(c)]
        wt = word_times(pieces[pid], hc)
        rep = {a: (txt, b) for txt, a, b in num_spans([w for w, _, _ in wt])}
        merged, k = [], 0
        while k < len(wt):                          # «du mil dudek ses» → одно «слово» «2026» с общим временем
            if k in rep:
                txt, b = rep[k]
                merged.append((txt, wt[k][1], wt[b - 1][2]))
                k = b
            else:
                merged.append(wt[k])
                k += 1
        wt = merged
        sent, sents = [], []
        for w in wt:
            sent.append(w)
            if re.search(r"[.!?]$", w[0]):
                sents.append(sent)
                sent = []
        if sent:
            sents.append(sent)
        for s in sents:
            for ch in chunks(s):
                subs.append([(ch[0][1] - LEAD) / R, (ch[-1][2] + TAIL) / R, " ".join(x[0] for x in ch)])
    for a, b in zip(subs, subs[1:]):
        a[1] = min(a[1], b[0] - GAP)
        if a[1] - a[0] < MINDUR:
            a[1] = min(a[0] + MINDUR, b[0] - GAP)
    srt = "".join(f"{k}\n{ts(a)} --> {ts(b)}\n{two_lines(t)}\n\n" for k, (a, b, t) in enumerate(subs, 1))
    out = vd / out_rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(srt, encoding="utf-8")
    durs = [b - a for a, b, _ in subs]
    print(f"{len(subs)} titroj → {out}; daŭro {min(durs):.1f}–{max(durs):.1f} s, "
          f"plej longa linio {max(len(x) for _, _, t in subs for x in two_lines(t).splitlines())} signoj")


if __name__ == "__main__":
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    rap = next((float(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--rapido=")), 1.0)
    main(pos[0], pos[1], rap)
