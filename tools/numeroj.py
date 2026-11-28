"""Числа на эсперанто словами → цифры (для сайта и субтитров; сценарий для чтения остаётся словами).

Правила: годы, даты («la 24-an de novembro»), Elo и всё ≥ 10 — цифрами; порядковые «14-a», «24-an»;
«dek-ok-jara» → «18-jara»; «sep poentojn kaj duonon» → «7½ poentojn»; числа < 10 вне дат остаются словами.
    spans(words)  → [(новый_текст, i0, i1)] — замены по индексам слов (для субтитров с таймингами)
    ciferoj(text) → текст с заменами
Проверка:  python3 -I tools/numeroj.py "La dudek-kvaran de novembro du mil dudek ses"
"""
import re
import sys

UNITS = {"unu": 1, "du": 2, "tri": 3, "kvar": 4, "kvin": 5, "ses": 6, "sep": 7, "ok": 8, "naŭ": 9}
MONTHS = {"januaro", "februaro", "marto", "aprilo", "majo", "junio", "julio", "aŭgusto", "septembro",
          "oktobro", "novembro", "decembro"}
U = "unu|du|tri|kvar|kvin|ses|sep|ok|naŭ"
TOK = re.compile(rf"({U})?(dek|cent)|({U})|(mil)")
PUNCT = re.compile(r"([,.;:!?…»)]+)$")
ORD = ("ajn", "an", "aj", "a")


def core(s):
    """'dudek' → [(20, 10)]; 'dekdu' → [(10, 10), (2, 1)]; None, если это не число целиком."""
    pos, out = 0, []
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m:
            return None
        if m.group(2):
            base = 10 if m.group(2) == "dek" else 100
            out.append(((UNITS[m.group(1)] if m.group(1) else 1) * base, base))
        elif m.group(3):
            out.append((UNITS[m.group(3)], 1))
        else:
            out.append((1000, 1000))
        pos = m.end()
    return out or None


def value(parts):
    def group(ps):
        last, v = 1000, 0
        for val, mag in ps:
            if mag >= last:
                return None
            last, v = mag, v + val
        return v
    mags = [m for _, m in parts]
    if mags.count(1000) > 1:
        return None
    if 1000 in mags:
        i = mags.index(1000)
        a = group(parts[:i]) if i else 1
        b = group(parts[i + 1:])
        return None if a is None or b is None or a == 0 else a * 1000 + b
    return group(parts)


def token(w):
    """Одно слово (может быть через дефис) → (части, суффикс) или None. Суффикс: '', 'a', 'an', …, 'jara', …"""
    w = w.lower()
    pieces = w.split("-")
    last = pieces[-1]
    suf = ""
    jm = re.match(r"^(.*?)(jar(?:a|aj|an|ajn))$", last)
    if jm:
        suf, last = jm.group(2), jm.group(1)
        if not last:                      # «dek-ok-jara»: суффикс отдельной частью
            pieces = pieces[:-1]
            last = pieces[-1] if pieces else ""
            pieces = pieces[:-1] + [last]
    else:
        for o in ORD:
            if last.endswith(o) and core(last[:-len(o)]):
                suf, last = o, last[:-len(o)]
                break
    pieces = pieces[:-1] + [last]
    parts = []
    for p in pieces:
        c = core(p)
        if c is None:
            return None
        parts += c
    return parts, suf


def spans(words):
    out, i = [], 0
    low = [PUNCT.sub("", w).lower() for w in words]
    while i < len(words):
        parts, j, suf, punct = [], i, "", ""
        while j < len(words):
            t = token(PUNCT.sub("", words[j]))
            if t is None or value(parts + t[0]) is None:
                break
            parts += t[0]
            suf = t[1]
            punct = (PUNCT.search(words[j]) or [""])[0] if PUNCT.search(words[j]) else ""
            j += 1
            if suf or punct:
                break
        if j == i:
            i += 1
            continue
        v = value(parts)
        nxt = low[j:j + 3]
        date = suf in ("an", "a") and len(nxt) >= 2 and nxt[0] == "de" and nxt[1] in MONTHS
        if not suf and not punct and nxt[:3] == ["poentojn", "kaj", "duonon"]:
            p2 = (PUNCT.search(words[j + 2]) or [""])[0] if PUNCT.search(words[j + 2]) else ""
            out.append((f"{v}½ {PUNCT.sub('', words[j])}{p2}", i, j + 3))
            i = j + 3
            continue
        if v >= 10 or date:
            out.append((f"{v}-{suf}{punct}" if suf else f"{v}{punct}", i, j))
        i = j
    return out


def ciferoj(text):
    words = text.split(" ")
    res, i = [], 0
    for txt, a, b in spans(words):
        res += words[i:a] + [txt]
        i = b
    return " ".join(res + words[i:])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(ciferoj(a))
