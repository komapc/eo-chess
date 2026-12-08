"""Список дублей (edl.json для assemble.py --edl) собирается сам: «последний дубль побеждает».

Запуск:  python3 -I tools/sono/edl_auto.py <pecoj.txt> <asr.json> <segs.json> <edl.json> [fiksoj.json]

Как работает. Каждый распознанный блок (asr_mms.py: текст + время каждой буквы) выравнивается по всему тексту
сценария. Блок «занимает» отрезок сценария от первого до последнего совпавшего слова; блоки красятся по порядку
записи (клип, время), поэтому более поздний дубль закрывает более ранний — целиком кусок или одну фразу.
Склейки — между словами, в паузе; отступы assemble.py (PAD_IN/PAD_OUT) учтены, чтобы не цеплять соседние слова.

Поправка ошибки = дописать фразу в конец проекта Audacity (любая дорожка) и пересобрать (tools/sono/v_build.sh).
fiksoj.json (необязательно, ручные поправки):
  {"ignori": [[клип, от_с], …],            — не использовать этот блок (клип и его начало, ±0,5 с)
   "pecoj": {"2.3": [[клип, от, до], …]}}  — кусок целиком задан вручную; [] — куска нет
Печатает куски, собранные из нескольких дублей (их стоит послушать), и слова, которых нет ни в одном дубле.
Сбился внутри дубля и сразу начал фразу заново — блок делится в этом месте (restarts), остаётся вторая попытка.
"""
import difflib
import json
import re
import sys
from pathlib import Path

PAD_IN, PAD_OUT = 0.12, 0.22          # как в assemble.py
L = "a-zĉĝĥĵŝŭ"


UNU = ["", "unu", "du", "tri", "kvar", "kvin", "ses", "sep", "ok", "naŭ"]


def vorte(n):
    """Число словами, как его читают: 1886 → «mil okcent okdek ses», 2012 → «du mil dek du»."""
    if n == 0:
        return "nul"
    w = []
    for val, nomo in ((n // 1000 % 10, "mil"), (n // 100 % 10, "cent"), (n // 10 % 10, "dek")):
        if val:
            w.append(f"{UNU[val]} mil" if nomo == "mil" and val > 1 else ("" if val == 1 else UNU[val]) + nomo)
    if n % 10:
        w.append(UNU[n % 10])
    return " ".join(w)


def norm(s):
    # Годы в сценарии — цифрами, а в записи — словами: без этого буквы года не находятся в распознавании
    # и склейка отрезает год на краю куска (так пропали 2012 и 1963 в videos/mallongaj, 1.12.2026).
    s = re.sub(r"\d+", lambda m: f" {vorte(int(m[0]))} ", s)
    return re.sub(r"\s+", " ", re.sub(rf"[^{L}]", " ", s.lower())).strip()


RESTARTS = []                         # (клип, время): здесь диктор начал фразу заново — не склеивать через это место


def jumps(b, C, tol=25):
    """Делит блок там, где чтение прыгнуло назад по сценарию (перечитал фразу или абзац целиком, без паузы).
    Якорь — три слова подряд, найденные в сценарии дословно; место якоря берём ближайшее к ожидаемому (прошлый якорь +
    прочитанные с тех пор буквы). Прыжок назад засчитывается, только если следующие два якоря с ним согласны."""
    s = b["s"]
    starts = [i for i in range(len(s)) if s[i] != " " and (i == 0 or s[i - 1] == " ")]
    CL = C.replace(" ", "")
    words = s.split()
    li, n = [], 0                                       # буква блока (без пробелов), с которой начинается слово
    for w in words:
        li.append(n)
        n += len(w)
    anchors = []                                        # (слово, буква блока, места в сценарии)
    for i in range(len(words)):
        key = "".join(words[i:i + 3])
        if len(key) >= 9:
            occ = [m.start() for m in re.finditer(re.escape(key), CL)]
            if occ:
                anchors.append((i, li[i], occ))

    def agree(k, base, base_l, need=2):
        got = 0
        for i, l, occ in anchors[k + 1:k + 4]:
            if any(abs(o - (base + l - base_l)) <= tol for o in occ):
                got += 1
        return got >= need

    cut_at, last, last_l, last_i = [], None, None, None
    for k, (i, l, occ) in enumerate(anchors):
        if last is None:
            c = [o for o in occ if agree(k, o, l, 1)]          # первый якорь — только подтверждённый следующим
            if c:
                last, last_l, last_i = c[0], l, i
            continue
        exp = last + l - last_l
        o = min(occ, key=lambda o: abs(o - exp))
        if abs(o - exp) <= tol + 0.3 * (l - last_l):
            last, last_l, last_i = o, l, i
            continue
        back = [o for o in occ if o < exp - tol and agree(k, o, l)]
        if back:
            cut_at.append(min(i, last_i + 3))                   # слова без якоря между попытками — к новой попытке
            last, last_l, last_i = max(back), l, i
    cut_at = [i for i in cut_at if i > 0]
    if not cut_at:
        return [b]
    parts, prev = [], 0
    bounds = [starts[i] for i in cut_at] + [len(s)]
    cur = 0
    for p in bounds:
        e = p - 1
        while e > cur and s[e] == " ":
            e -= 1
        if p == len(s):
            parts.append(dict(b, s=s[cur:], t=b["t"][cur:], de=b["de"] if not parts else parts[-1]["_cut"]))
            break
        cut = round((b["t"][e] + b["t"][p]) / 2, 2)
        RESTARTS.append((b["k"], cut))
        parts.append(dict(b, s=s[cur:e + 1], t=b["t"][cur:e + 1], de=b["de"] if not parts else parts[-1]["_cut"],
                          ĝis=cut, _cut=cut))
        cur = p
    return parts


def restarts(b, C, min_len=10, window=160):
    """Делит блок там, где диктор сбился и без паузы начал фразу заново («…kaj elektis la sekura | kaj elektis la
    sekuran vojon…»): вторая попытка становится отдельным, более поздним блоком и закрывает первую («последний дубль
    побеждает»). Повтор ≥ min_len букв, который в сценарии не стоит дважды подряд («denove kaj denove» короче)."""
    s = b["s"]
    starts = [i for i in range(len(s)) if s[i] != " " and (i == 0 or s[i - 1] == " ")]
    letters = [i for i in range(len(s)) if s[i] != " "]
    pos = {i: n for n, i in enumerate(letters)}
    ls = "".join(s[i] for i in letters)
    for p in starts[2:]:
        lp = pos[p]
        for q in starts:
            if q >= p or p - q > window:
                continue
            lq, L = pos[q], 0
            while lp + L < len(ls) and lq + L < lp and ls[lq + L] == ls[lp + L]:
                L += 1
            if L < min_len:
                continue
            rep = s[p:letters[lp + L - 1] + 1]
            occ = [m.start() for m in re.finditer(re.escape(rep), C)]
            if any(0 < y - x <= len(rep) + 60 for x, y in zip(occ, occ[1:])):
                continue                                          # так в сценарии и написано
            e = p - 1
            while e > 0 and s[e] == " ":
                e -= 1
            cut = round((b["t"][e] + b["t"][p]) / 2, 2)
            RESTARTS.append((b["k"], cut))
            a_ = dict(b, s=s[:e + 1], t=b["t"][:e + 1], ĝis=cut)
            rest = dict(b, s=s[p:], t=b["t"][p:], de=cut)
            return [a_] + restarts(rest, C, min_len, window)
    return [b]


def main(pecoj, asr, segs_p, out, fiksoj=None):
    pieces, pid = [], None
    for ln in Path(pecoj).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\[(\d+\.\d+)\]", ln)
        if m:
            pid = m.group(1)
            continue
        if pid and ln.strip():
            pieces.append((pid, norm(ln)))
            pid = None
    C, owner_piece = "", []
    for pid, t in pieces:
        C += t + " "
        owner_piece += [pid] * (len(t) + 1)
    fx = json.loads(Path(fiksoj).read_text(encoding="utf-8")) if fiksoj and Path(fiksoj).exists() else {}
    ign = fx.get("ignori", [])

    blocks = []
    for b in json.load(open(asr, encoding="utf-8")):
        if any(b["klipo"] == k and abs(b["de"] - d) < 0.5 for k, d in ign):
            continue
        chars, times = [], []
        for c, t in b["signoj"]:
            c = c.lower() if re.match(rf"[{L}]", c.lower()) else " "
            if c == " " and (not chars or chars[-1] == " "):
                continue
            chars.append(c)
            times.append(t)
        while chars and chars[-1] == " ":
            chars.pop(); times.pop()
        if len(chars) < 8:
            continue
        nb = {"k": b["klipo"], "de": b["de"], "ĝis": b["ĝis"], "fido": b["fido"], "s": "".join(chars), "t": times}
        for big in jumps(nb, C):
            for part in restarts(big, C):
                if len(part["s"]) >= 8:
                    blocks.append(part)

    def fit(b, lo, hi, short):
        sm = difflib.SequenceMatcher(None, b["s"], C[lo:hi], autojunk=False)
        mb = [m for m in sm.get_matching_blocks() if m.size >= 3]
        if not mb:
            return False
        big = max(mb, key=lambda m: m.size)
        off = big.b - big.a
        keep = [m for m in mb if abs((m.b - m.a) - off) <= 0.3 * len(b["s"]) + 15]
        matched, letters = sum(m.size for m in keep), len(b["s"].replace(" ", ""))
        if short:
            if matched < 5 or matched < 0.4 * letters or b["fido"] < 0.4:
                return False
        elif matched < 12 or matched < 0.5 * letters:
            return False
        b["map"] = {lo + m.b + i: m.a + i for m in keep for i in range(m.size)}   # позиция в C → буква блока
        head = min(m.a for m in keep)                                       # нераспознанные края блока:
        tail = len(b["s"]) - max(m.a + m.size for m in keep)                # их звук всё равно в блоке
        j0, j1 = min(b["map"]), max(b["map"])
        while j0 < j1 and C[j0] == " ": j0 += 1                 # совпадение с пробела: это граница слова,
        while j1 > j0 and C[j1] == " ": j1 -= 1                 # а не предыдущее слово (было: «ĉie» из чужого дубля)
        if 0 < head <= 40 and owner_piece[max(0, j0 - head)] == owner_piece[j0]:     # не дальше своего абзаца:
            j0 -= head                                                            # иначе старая формулировка
        if 0 < tail <= 40 and owner_piece[min(len(C) - 1, j1 + tail)] == owner_piece[j1]:   # залезает в соседний
            j1 += tail
        o0, o1 = j0, j1
        ws, we = C.rfind(" ", 0, j0) + 1, C.find(" ", j0)                   # к ближайшим границам слов:
        if we != -1 and (C[j0] == " " or we - j0 < j0 - ws):                # «la lun» ≈ «la lu» — край ушёл
            j0 = we + 1                                                      # на букву дальше, в чужое «fojon»
        else:
            j0 = ws
        ws = C.rfind(" ", 0, j1 + 1) + 1
        we = C.find(" ", j1); we = len(C) if we == -1 else we
        if C[j1] == " ":
            j1 -= 1
        elif j1 - ws < we - 1 - j1 and ws >= 2:
            j1 = ws - 2
        if j0 > j1:
            j0, j1 = C.rfind(" ", 0, o0) + 1, o1
        j1e = C.find(" ", j1)
        b["span"] = (j0, (j1e if j1e != -1 else len(C)) - 1)
        return True

    for b in blocks:                            # 1) длинные уверенные блоки — по всему сценарию
        b["long"] = len(b["s"]) >= 30 and b["fido"] >= 0.6
        b["ok"] = b["long"] and fit(b, 0, len(C), False)
    for bi, b in enumerate(blocks):             # 2) короткие — только между соседями из того же клипа
        if b["ok"]:
            continue
        same = [x for x in blocks if x["k"] == b["k"] and x["ok"] and x.get("long")]
        prv = max((x for x in same if x["de"] < b["de"]), key=lambda x: x["de"], default=None)
        nxt = min((x for x in same if x["de"] > b["de"]), key=lambda x: x["de"], default=None)
        if not prv and not nxt:
            continue
        lo = prv["span"][1] - 10 if prv else max(0, nxt["span"][0] - 150)
        hi = nxt["span"][0] + 10 if nxt else min(len(C), prv["span"][1] + 150)
        if hi - lo >= 4:
            b["ok"] = fit(b, max(0, lo), hi, True)

    good = sorted((b for b in blocks if b["ok"]), key=lambda b: (b["k"], b["de"]))
    own = [None] * len(C)
    for bi, b in enumerate(good):
        for j in range(b["span"][0], b["span"][1] + 1):
            own[j] = bi

    def t_at(b, j, side):                       # время буквы блока около позиции j сценария
        for d in range(0, 12):
            for jj in ((j + d, j - d) if side > 0 else (j - d, j + d)):
                if jj in b["map"]:
                    return b["t"][b["map"][jj]]
        if b["map"]:                            # длинное нераспознанное место — ближайшая сопоставленная буква
            jj = min(b["map"], key=lambda q: abs(q - j))
            return b["t"][b["map"][jj]]
        return None

    def word_bounds(b, j_first, j_last):        # [начало первого слова, конец последнего] по буквам блока
        return t_at(b, j_first, +1), t_at(b, j_last, -1)

    segs = []                                   # (кусок, bi, j_a, j_b): подряд идущие слова одного блока и куска
    for m in re.finditer(rf"[{L}]+", C):
        a, z = m.start(), m.end() - 1
        key = (owner_piece[a], own[a])
        if key[1] is None:
            continue
        if segs and (segs[-1][0], segs[-1][1]) == key and segs[-1][4] == a - 1:
            segs[-1] = (key[0], key[1], segs[-1][2], z, z + 1)
        else:
            segs.append((key[0], key[1], a, z, z + 1))
    segs = [s[:4] for s in segs]

    edl, report = {}, []
    for p, bi, a, z in segs:
        b = good[bi]
        ta, tz = word_bounds(b, a, z)
        prev_end = t_at(b, a - 2, -1) if a > b["span"][0] else None    # конец предыдущего слова этого блока
        next_beg = t_at(b, z + 2, +1) if z < b["span"][1] else None
        start = b["de"] if a <= b["span"][0] else max(ta - 0.06, (prev_end + 0.08 + PAD_IN) if prev_end else 0)
        # время буквы у распознавания — середина звука, начало слова раньше на ~0,1 с: без запаса PAD_OUT цеплял
        # начало следующего слова старого дубля («ne vidis e|ekde 2012» в videos/mallongaj 1.2, 1.12.2026)
        end = b["ĝis"] if z >= b["span"][1] else min(tz + 0.12, (next_beg - PAD_OUT - 0.10) if next_beg else tz + 0.12)
        start = min(start, ta) if ta is not None else start
        edl.setdefault(p, []).append([b["k"], round(start, 2), round(max(end, start + 0.2), 2)])

    for p, segl in edl.items():                                    # подряд из одного клипа — одним куском
        merged = [segl[0]]
        for k, a, z in segl[1:]:
            if k == merged[-1][0] and 0 <= a - merged[-1][2] < 3.0 and \
                    not any(kk == k and merged[-1][2] - 0.3 <= t <= a + 0.3 for kk, t in RESTARTS):
                merged[-1][2] = z
            else:
                merged.append([k, a, z])
        edl[p] = merged
    for p, v in fx.get("pecoj", {}).items():                      # [] — куска нет (не записан, чужой дубль)
        if v:
            edl[p] = v
        else:
            edl.pop(p, None)
    for p, segl in edl.items():
        if len(segl) > 1:
            report.append(f"  {p}: " + " + ".join(f"k{k:02} {a:.1f}–{z:.1f}" for k, a, z in segl))
    missing = {}
    for j, c in enumerate(C):
        if c != " " and own[j] is None:
            missing.setdefault(owner_piece[j], []).append(j)
    sg = json.load(open(segs_p, encoding="utf-8"))["segs"]
    tono = None
    for s0, s1 in zip(sg, sg[1:]):                                 # первая пауза ≥ 2,2 с внутри клипа
        if s0["klipo"] == s1["klipo"] and s1["de"] - s0["ĝis"] >= 2.2:
            tono = [s0["klipo"], round(s0["ĝis"] + 0.1, 2), round(s0["ĝis"] + 2.1, 2)]
            break
    if tono is None:
        heads = [s for s in sg if s["de"] >= 2.2]
        tono = [heads[0]["klipo"], 0.05, 2.05] if heads else [1, 0.0, 1.0]
    order = [p for p, _ in pieces]
    data = {"pecoj": [[p, edl[p]] for p in order if p in edl], "tono": tono}
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"preta: {out} — {len(data['pecoj'])}/{len(order)} pecoj, tono {tono}")
    if report:
        print("Kunmetitaj el pluraj prenoj (aŭskultu la kunigojn):\n" + "\n".join(report))
    for p, js in missing.items():
        words = sorted({C[C.rfind(' ', 0, j) + 1:C.find(' ', j)] for j in js}, key=lambda w: C.find(w))
        print(f"  MANKAS en {p}: {' '.join(words)[:120]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
