"""Видео из слоёв: каждая картинка — свой PNG со своим кэшем; время, появление и прокрутка — в ffmpeg.

Запуск из корня проекта:  .venv/bin/python -I tools/video_tavoloj.py videos/mallongaj mallonga
Шорт: третий аргумент — другой файл сцен (напр. scenoj-short.json: кадр 1080×1920, окно звука, титры).
Читает: <dir>/scenoj.json (сцены), pecoj.txt, sono/<nomo>-provo.wav, sono/edl.json, sono/klipoj/asr-1.json,
        sono/<nomo>-tempmapo.json, sono/<nomo>-pecoj-tempoj.txt; партии — data/mallongaj.json, data/wcc2026.pgn;
        люди — data/fotoj/homoj.json.
Кэш:    video/tavoloj/<speco>-<хеш>.png — хеш = параметры слоя + байты входных файлов + исходник ТОЛЬКО его
        функции рисования (с помощниками) + STIL; video/segmentoj/<хеш>.mp4 — сцена (хеш слоёв, мест, времён).
        Сдвинуть подсказку или пересобрать звук = ffmpeg только изменённых сцен; поправить рисовальщик =
        перерисовать его слои и сцены с ними. Остальное берётся из кэша.
Выход:  video/<nomo>.mp4, video/plano.json (что и когда), video/folio.png (кадр на каждое появление).

scenoj.json: {"kapo": "…", "scenoj": [сцена, …]}; сцена:
  "peco": "2.3"                 кусок; сцена с начала куска (или "ekde": „слова“ — с этого слова) до следующей
  "tavoloj": [слой, …]          {"speco": tabulo|fotoj|karto|retejo|teksto|granda|emoji|stampo|emblemo, параметры…,
                                 "xy": [x, y] | "c": [cx, cy] (центр), "ĉe": „слова“ (появиться), "ĝis": „слова“,
                                 "rulumo": [y0, y1] — прокрутка снимка сайта за время сцены}
  "kolumno": [ero, …]           правая колонка: {"s": titolo|sub|granda|mv|mez, "t": текст, "eti": подпись к числу,
                                 "ĉe": „слова“, "id": элемент с тем же id заменяет прежний}; «\\n» — перенос;
                                 элементы копятся сверху вниз, новый плавно появляется
  {"speco": "movoj", "partio": "1886/20", "de": 30, "ĝis": 37, "ĉe": „слова“, "paŝo": 0.6}
                                ходы de+1…ĝis по очереди на доске и растущим списком в колонке
  {"speco": "stangoj", "stangoj": [["Anand – Gelfand", "2012", 17, false], …], "maks": 25}  полосы ходов
  {"speco": "tempolinio", "punktoj": [[2012, 17, true], [2014, "", false], …], "krampo": [2013, 2024, "текст"]}
Лупа сцены (не слой): "lupeo": {"haltoj": [{"ĉe": „слова“, "plus": 0.3, "al": [x, y]}, …], "r": 120, "zomo": 1.6, "movo": 0.45}
  появляется на первой остановке, к каждой следующей плавно едет «movo» секунд и приходит к её слову;
  под стеклом — увеличенный кадр (crop+scale в ffmpeg), сверху — оправа с ручкой (слой lupeo).
  "nombroj": false              числа куска сцена показывает сама (иначе годы и числа ходов из речи сами
                                 появляются в колонке на своём слове); сборка проверяет, что каждое число видно
Партия в tabulo: "partio": "2012/8" (data/mallongaj.json) или "2026/2" (wcc2026.pgn, тур 2), "ply": N (без — конец),
  "kontrolo": "Ngh6" (SAN хода ply — защита от ошибки), "sagoj": ["g8h6"], "rondoj": ["h1"]; "fen": "start".
"""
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
from types import SimpleNamespace

import chess
import chess.pgn
import chess.svg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "sono"))
from cards_00 import ACCENT, BG, MUTED, TEXT, board_png, canvas, font, header, wrap  # noqa: E402
from edl_auto import norm  # noqa: E402  (числа → слова: «2012» = «du mil dek du»)
from video_partio import Video, emoji  # noqa: E402  (время слов готовой дорожки; цветные эмодзи)
from short import ass_time, srt_cues  # noqa: E402  (вшитые субтитры шорта)

RADIK = TOOLS.parent
HOMOJ = RADIK / "data/fotoj"
FPS = 25
FADE = 0.2                                   # появление слоя / элемента колонки, с
W, H = 1920, 1080
# Раскладка 16:9: слева картинка, справа колонка. Для шорта — другая таблица, слои те же.
LOK = {"maldekstre": (180, 150, 880, 880), "kolumno": (1140, 150, 700, 880)}
STIL = {"flava": "#ffd75e", "verda": "#7fd39a", "ruĝa": "#e0403a", "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}
KOL = {"T": TEXT, "M": MUTED, "A": ACCENT, "Y": STIL["flava"]}


def linioj(d, text, f, w):
    """Строки по ширине w: «\\n» — перенос; «Anand – Gelfand» и «· ½–½» не рвутся; строки примерно равной длины."""
    out = []
    for par in text.split("\n"):
        toks = re.split(r"(?<!–) (?![–·])", par)

        def greedy(mw):
            ls, cur = [], ""
            for t in toks:
                tr = (cur + " " + t).strip()
                if cur and d.textlength(tr, font=f) > mw:
                    ls.append(cur)
                    cur = t
                else:
                    cur = tr
            return ls + [cur]
        n = len(greedy(w))
        lo, hi = 1, w                            # самая узкая ширина с тем же числом строк — строки ровнее
        while lo < hi:
            mid = (lo + hi) // 2
            if len(greedy(mid)) <= n:
                hi = mid
            else:
                lo = mid + 1
        out += greedy(lo)
    return out


# ─────────────────────────── рисовальщики слоёв (каждый хешируется отдельно) ───────────────────────────

def d_fono(p):
    img, d = canvas(tuple(p.get("grando", (W, H))))
    header(d, p["kapo"])
    return img


def d_tabulo(p):
    b = chess.Board() if p["fen"] == "start" else chess.Board(p["fen"])
    ar = [chess.svg.Arrow(chess.parse_square(u[:2]), chess.parse_square(u[2:4]), color="#e8a33dd0") for u in p.get("sagoj", [])]
    ar += [chess.svg.Arrow(chess.parse_square(s), chess.parse_square(s), color=STIL["ruĝa"]) for s in p.get("rondoj", [])]
    lm = chess.Move.from_uci(p["lastmove"]) if p.get("lastmove") else None
    return board_png(b, p.get("grando", 880), ar, lm)


def portreto(homo, pw, malhela=False):
    """Фото человека (кадрирование из homoj.json) шириной pw, 4:5, со строкой автора фото под ним."""
    ph = round(pw * 1.25)
    im = Image.open(HOMOJ / homo["dosiero"]).convert("RGB").crop(tuple(homo["skatolo"]))
    im = ImageOps.fit(im, (pw, ph), Image.LANCZOS, centering=(0.5, 0.3))
    if malhela:
        im = Image.blend(im, Image.new("RGB", im.size, BG), 0.65)
    out = Image.new("RGBA", (pw, ph + 34), (0, 0, 0, 0))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    f = font(18)
    t = homo["foto"]
    while d.textlength(t, font=f) > pw and len(t) > 10:
        t = t[:-2]
    d.text((0, ph + 8), t, font=f, fill=MUTED)
    return out


def karto_img(homo, pw, nomo, sub="", malhela=False, nombro="", eti=""):
    """Карточка: фото, имя, подпись; nombro — крупное число под ними (жёлтое)."""
    por = portreto(homo, pw, malhela)
    hh = por.height + 70 + (50 if sub else 0) + (190 if nombro else 0)
    out = Image.new("RGBA", (pw, hh), (0, 0, 0, 0))
    out.alpha_composite(por)
    d = ImageDraw.Draw(out)
    y = por.height + 6
    d.text((0, y), nomo, font=font(52, True), fill=MUTED if malhela else TEXT)
    y += 66
    if sub:
        d.text((0, y), sub, font=font(36), fill=MUTED)
        y += 50
    if nombro:
        fb = font(160, True)
        d.text((0, y - 10), nombro, font=fb, fill=STIL["flava"])
        if eti:
            d.text((d.textlength(nombro, font=fb) + 20, y + 92), eti, font=font(48), fill=MUTED)
    return out


def d_karto(p):
    return karto_img(p["homo"], p["pw"], p["nomo"], p.get("sub", ""), p.get("malhela", False), p.get("nombro", ""), p.get("eti", ""))


def d_fotoj(p):
    """Ряд карточек одной ширины pw с промежутком gap (места карточек — kartoj_x)."""
    ks = [karto_img(h, p["pw"], n, s, p.get("malhela", False)) for h, n, s in zip(p["homoj"], p["nomoj"], p["subj"])]
    out = Image.new("RGBA", (len(ks) * p["pw"] + (len(ks) - 1) * p["gap"], max(k.height for k in ks)), (0, 0, 0, 0))
    for i, k in enumerate(ks):
        out.alpha_composite(k, (i * (p["pw"] + p["gap"]), 0))
    return out


def d_retejo(p):
    im = Image.open(RADIK / p["dosiero"]).convert("RGB")
    return im.resize((p["larĝo"], round(im.height * p["larĝo"] / im.width)), Image.LANCZOS)


def d_teksto(p):
    """Строки [текст, размер, цвет T/M/A/Y, жирный] по центру области w×h (или слева: "maldekstre")."""
    lines = []
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for t, sz, c, b in p["linioj"]:
        f = font(sz, b)
        for ln in linioj(tmp, t, f, p["w"]):
            lines.append((ln, f, KOL[c], round(sz * 1.25)))
    out = Image.new("RGBA", (p["w"], sum(l[3] for l in lines)), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    y = 0
    for ln, f, c, lh in lines:
        x = 0 if p.get("maldekstre") else (p["w"] - d.textlength(ln, font=f)) / 2
        d.text((x, y), ln, font=f, fill=c)
        y += lh
    return out


def d_granda(p):
    """Огромный знак («?», «0») с тёмной обводкой — поверх доски."""
    f = font(p["grando"], True)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), p["t"], font=f, stroke_width=14)
    out = Image.new("RGBA", (x1 - x0 + 20, y1 - y0 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(out).text((10 - x0, 10 - y0), p["t"], font=f, fill=KOL[p.get("k", "Y")], stroke_width=14, stroke_fill=BG)
    return out


def d_emoji(p):
    im = emoji(p["ch"], p["grando"])
    if p.get("streko"):
        d = ImageDraw.Draw(im)
        w = max(8, p["grando"] // 12)
        d.line([(0, im.height), (im.width, 0)], fill=STIL["ruĝa"], width=w)
    return im


def d_stampo(p):
    f = font(p.get("grando", 84), True)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    tw = tmp.textlength(p["t"], font=f)
    im = Image.new("RGBA", (round(tw) + 80, p.get("grando", 84) + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, im.width - 5, im.height - 5], radius=18, outline=STIL["ruĝa"], width=10, fill=(16, 22, 19, 215))
    d.text((40, 22), p["t"], font=f, fill=STIL["ruĝa"])
    return im.rotate(p.get("angulo", 8), expand=True, resample=Image.BICUBIC)


def d_emblemo(p):
    """Зелёный круг с «Ŝ» (как аватар канала) и надпись справа."""
    r = p.get("r", 90)
    f = font(p.get("grando", 64), True)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    out = Image.new("RGBA", (2 * r + 30 + round(tmp.textlength(p["t"], font=f)), 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=ACCENT)
    fs = font(round(r * 1.2), True)
    d.text((r, r), "Ŝ", font=fs, fill=TEXT, anchor="mm")
    d.text((2 * r + 30, r), p["t"], font=f, fill=TEXT, anchor="lm")
    return out


def d_tempolinio(p):
    """Матчи на линии через равные промежутки: {"punktoj": [[год, число, выделен]], "krampo": [от, до, текст]}.
    Обычные — серые (число над точкой, год под ней); выделенные — крупно жёлтым."""
    w, h, y = p["w"], p["h"], p.get("y", 300)
    n = len(p["punktoj"])
    x0, x1 = 170, w - 170
    X = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.line([(60, y), (w - 60, y)], fill=MUTED, width=4)
    if p.get("krampo"):
        a, b, t = p["krampo"]
        jj = [str(q[0]) for q in p["punktoj"]]
        xa, xb = X[jj.index(str(a))] - 10, X[jj.index(str(b))] + 10
        yk = y - 210
        d.line([(xa, yk), (xb, yk)], fill=TEXT, width=4)
        for xx in (xa, xb):
            d.line([(xx, yk), (xx, yk + 28)], fill=TEXT, width=4)
        d.text(((xa + xb) / 2, yk - 22), t, font=font(56, True), fill=TEXT, anchor="ms")
    for x, (jaro, num, emf) in zip(X, p["punktoj"]):
        if emf:
            d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=STIL["flava"])
            d.text((x, y + 130), str(jaro), font=font(100, True), fill=STIL["flava"], anchor="ms")
            if num != "":                                  # «17 movoj»: число крупно, «movoj» мелко справа
                fn, fm = font(120, True), font(44)
                wn = d.textlength(str(num), font=fn)
                x0n = x - (wn + 14 + d.textlength("movoj", font=fm)) / 2
                d.text((x0n, y - 115), str(num), font=fn, fill=STIL["flava"], anchor="ls")       # выше серых чисел
                d.text((x0n + wn + 14, y - 115), "movoj", font=fm, fill=MUTED, anchor="ls")
        else:
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=MUTED)
            d.text((x, y + 76), str(jaro), font=font(46, True), fill=MUTED, anchor="ms")
            if num != "":
                d.text((x, y - 40), str(num), font=font(76, True), fill=MUTED, anchor="ms")
    return out


def d_stangoj(p):
    """Полосы «сколько ходов»: {"stangoj": [[имя, подпись, ходы | null, выделить]], "maks": N}; null — пунктир с «?»."""
    w, rh = p["w"], p.get("rh", 170)
    out = Image.new("RGBA", (w, rh * len(p["stangoj"])), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    xb, xmax = p.get("xb", 640), w - 200
    for i, (nomo, sub, val, emf) in enumerate(p["stangoj"]):
        y = i * rh
        d.text((0, y + 20), nomo, font=font(50, True), fill=TEXT)
        if sub:
            d.text((0, y + 84), sub, font=font(36), fill=MUTED)
        y0, y1 = y + 28, y + rh - 42
        if val is None:
            x1 = xb + 180
            for xx in range(xb, x1, 28):
                d.line([(xx, y0), (min(xx + 14, x1), y0)], fill=MUTED, width=4)
                d.line([(xx, y1), (min(xx + 14, x1), y1)], fill=MUTED, width=4)
            d.line([(xb, y0), (xb, y1)], fill=MUTED, width=4)
            d.text((x1 + 30, (y0 + y1) / 2), "?", font=font(110, True), fill=STIL["flava"], anchor="lm")
            continue
        x1 = xb + (xmax - xb) * val / p["maks"]
        d.rounded_rectangle([xb, y0, x1, y1], radius=12, fill=STIL["flava"] if emf else ACCENT)
        d.text((x1 + 24, (y0 + y1) / 2), str(val), font=font(96, True), fill=STIL["flava"] if emf else TEXT, anchor="lm")
    return out


LUPEO_PAD = 40                                             # поле вокруг оправы (тень); центр стекла — (r+PAD, r+PAD)


def d_lupeo(p):
    """Оправа лупы с ручкой и тенью; стекло прозрачное (увеличение — в ffmpeg)."""
    import math
    k, R, P = 3, p["r"], LUPEO_PAD                          # рисуем втрое крупнее и уменьшаем — гладкие края
    S = 2 * (R + P) + 150
    c, u = (R + P) * k, math.sqrt(0.5)
    a = (c + (R + 6) * u * k, c + (R + 6) * u * k)
    b = (c + (R + 140) * u * k, c + (R + 140) * u * k)

    def kontur(d, col, dx=0, dy=0, rim=None):
        d.line([(a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)], fill=col, width=34 * k)
        d.ellipse([b[0] - 17 * k + dx, b[1] - 17 * k + dy, b[0] + 17 * k + dx, b[1] + 17 * k + dy], fill=col)
        d.ellipse([c - (R + 8) * k + dx, c - (R + 8) * k + dy, c + (R + 8) * k + dx, c + (R + 8) * k + dy],
                  outline=rim or col, width=17 * k)

    sh = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0))
    kontur(ImageDraw.Draw(sh), (0, 0, 0, 140), 8 * k, 12 * k)
    im = sh.filter(ImageFilter.GaussianBlur(10 * k))
    d = ImageDraw.Draw(im)
    kontur(d, (34, 34, 34, 255))                            # ручка и тёмный обод
    d.line([a, b], fill=(70, 70, 70, 255), width=12 * k)    # блик на ручке
    d.ellipse([c - (R + 4) * k, c - (R + 4) * k, c + (R + 4) * k, c + (R + 4) * k], outline=(236, 236, 236, 255), width=9 * k)
    d.arc([c - (R - 16) * k, c - (R - 16) * k, c + (R - 16) * k, c + (R - 16) * k], start=200, end=245,
          fill=(255, 255, 255, 110), width=7 * k)            # отблеск стекла
    return im.resize((S, S), Image.LANCZOS)


def d_masko(p):
    """Круг стекла (серый: 255 — видно) для alphamerge."""
    k, R = 4, p["r"]
    im = Image.new("L", (2 * R * k, 2 * R * k), 0)
    ImageDraw.Draw(im).ellipse([0, 0, 2 * R * k - 1, 2 * R * k - 1], fill=255)
    return im.resize((2 * R, 2 * R), Image.LANCZOS)


def ero_img(e, w):
    """Один элемент колонки."""
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    s = e["s"]
    if s == "mv":                                          # ход; несколько строк — список ходов
        ls = e["t"].split("\n")
        one = len(ls) == 1
        f = ImageFont.truetype(STIL["mono"], 76 if one else 56)
        lh = 112 if one else 74
        tw = max(tmp.textlength(ln, font=f) for ln in ls)
        im = Image.new("RGBA", (round(tw) + 44, lh * len(ls) + (0 if one else 24)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=16, fill=STIL["verda"])
        for i, ln in enumerate(ls):
            d.text((22, (0 if one else 12) + lh // 2 + i * lh), ln, font=f, fill=BG, anchor="lm")
        return im
    if s == "granda":
        fb, fe = font(150, True), font(52)
        nw = tmp.textlength(e["t"], font=fb)
        eti = e.get("eti", "")
        below = eti and nw + 24 + tmp.textlength(eti, font=fe) > w
        im = Image.new("RGBA", (w, 175 + (64 if below else 0)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((0, 150), e["t"], font=fb, fill=STIL["flava"], anchor="ls")
        if eti:
            d.text((0, 230) if below else (nw + 24, 150), eti, font=fe, fill=MUTED, anchor="ls")
        return im
    f, c = {"titolo": (font(56, True), TEXT), "sub": (font(42), MUTED), "mez": (font(76, True), TEXT)}[s]
    lines = linioj(tmp, e["t"], f, w)
    lh = round(f.size * 1.22)
    im = Image.new("RGBA", (w, lh * len(lines)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((0, i * lh), ln, font=f, fill=c)
    return im


def d_kolumno(p):
    """Состояние правой колонки: элементы сверху вниз; не влезают — уходят самые старые (кроме первого titolo)."""
    ims = [ero_img(e, p["w"]) for e in p["eroj"]]
    gap = 26
    keep = list(range(len(ims)))
    while sum(ims[i].height for i in keep) + gap * (len(keep) - 1) > p["h"] and len(keep) > 1:
        keep.pop(1 if p["eroj"][keep[0]]["s"] == "titolo" and len(keep) > 2 else 0)
    out = Image.new("RGBA", (p["w"], p["h"]), (0, 0, 0, 0))
    y = 0
    for i in keep:
        out.alpha_composite(ims[i], (0, y))
        y += ims[i].height + gap
    return out


DRAW = {
    "fono": (d_fono, [canvas, header, font]),
    "tabulo": (d_tabulo, [board_png]),
    "karto": (d_karto, [karto_img, portreto, font]),
    "fotoj": (d_fotoj, [karto_img, portreto, font]),
    "retejo": (d_retejo, []),
    "teksto": (d_teksto, [font, linioj]),
    "granda": (d_granda, [font]),
    "emoji": (d_emoji, [emoji]),
    "stampo": (d_stampo, [font]),
    "emblemo": (d_emblemo, [font]),
    "kolumno": (d_kolumno, [ero_img, font, linioj]),
    "tempolinio": (d_tempolinio, [font]),
    "stangoj": (d_stangoj, [font]),
    "lupeo": (d_lupeo, []),
    "masko": (d_masko, []),
}
_SRC = {}


def tavolo(dosujo, speco, p, dosieroj=()):
    """PNG слоя из кэша; хеш — только то, от чего зависит именно этот слой."""
    if speco not in _SRC:
        f, helpers = DRAW[speco]
        _SRC[speco] = "".join(inspect.getsource(g) for g in [f] + helpers) + json.dumps(STIL)
    h = hashlib.sha1((speco + json.dumps(p, sort_keys=True, ensure_ascii=False) + _SRC[speco]).encode())
    for f in dosieroj:
        h.update(Path(f).read_bytes())
    out = dosujo / f"{speco}-{h.hexdigest()[:14]}.png"
    if not out.exists():
        tmp = out.with_suffix(".tmp.png")
        DRAW[speco][0](p).save(tmp)
        tmp.rename(out)
    return out


# ─────────────────────────── партии ───────────────────────────

def pozicio(spec):
    """{"partio": "2012/8", "ply": N, "kontrolo": SAN} → fen и последний ход."""
    if spec.get("fen"):
        return {"fen": spec["fen"], "lastmove": None}
    jaro, n = spec["partio"].split("/")
    if jaro == "2026":
        pgn = open(RADIK / "data/wcc2026.pgn", encoding="utf-8")
        while (g := chess.pgn.read_game(pgn)) and g.headers.get("Round") != f"{n}.1":
            pass
    else:
        v = next(v for v in json.load(open(RADIK / "data/mallongaj.json", encoding="utf-8"))["venkoj"]
                 if v["jaro"] == jaro and v["partio"] == int(n))
        g = chess.pgn.read_game(io.StringIO(v["san"]))
    assert g, f"partio {spec['partio']} ne trovita"
    node = g
    while node.variations and (spec.get("ply") is None or node.ply() < spec["ply"]):
        node = node.variations[0]
    if spec.get("kontrolo"):
        san = node.parent.board().san(node.move)
        assert san.rstrip("+#") == spec["kontrolo"].rstrip("+#?!"), f"{spec['partio']} ply {node.ply()}: {san} ≠ {spec['kontrolo']}"
    return {"fen": node.board().fen(), "lastmove": node.move.uci() if node.move else None}


def movoj_san(partio, de, gis):
    """[(ply, SAN)] ходов de+1 … gis партии."""
    out = []
    for ply in range(de + 1, gis + 1):
        a, b = pozicio({"partio": partio, "ply": ply - 1}), pozicio({"partio": partio, "ply": ply})
        out.append((ply, chess.Board(a["fen"]).san(chess.Move.from_uci(b["lastmove"]))))
    return out


# ─────────────────────────── числа из речи ───────────────────────────

V = {"dudek": 20, "tridek": 30, "kvardek": 40, "kvindek": 50, "sesdek": 60, "sepdek": 70, "okdek": 80, "naŭdek": 90,
     "dek": 10, "nul": 0, "unu": 1, "du": 2, "tri": 3, "kvar": 4, "kvin": 5, "ses": 6, "sep": 7, "ok": 8, "naŭ": 9}
NUM = "(?:" + "|".join(V) + ")"
PHR = rf"{NUM}(?:\s{NUM})*"


def val(t):
    return sum(V[w] for w in t.lower().split())


def nombroj(teksto):
    """Годы и числа ходов в тексте куска: [(слово, с которого показать (индекс), текст, подпись)]."""
    pats = [
        (r"\b(1[89]\d\d|20\d\d)\b", lambda m: (m[1], "")),
        (rf"\b({PHR})\s+kontraŭ\s+({PHR})\b", lambda m: (f"{val(m[1])} : {val(m[2])}", "")),
        (rf"\b({PHR})\s+(mov\w*)", lambda m: (str(val(m[1])), "movo" if val(m[1]) == 1 else "movoj")),
        (rf"\bpost\s+({PHR})(?=[,.!?]|\s—)", lambda m: (str(val(m[1])), "movoj")),
        (rf"\b({NUM})deka\b", lambda m: (f"{V[m[1].lower()] * 10}-a", "movo")),
    ]
    found = []
    for rx, fn in pats:
        for m in re.finditer(rx, teksto, flags=re.I):
            if not any(a < m.end() and m.start(1) < b for a, b, *_ in found):
                found.append((m.start(1), m.end(), *fn(m)))
    found.sort()
    return [(len(norm(teksto[:a]).split()), t, eti) for a, _, t, eti in found]


# ─────────────────────────── время слов ───────────────────────────

class Tempoj:
    def __init__(self, d, nomo):
        import difflib
        self.pecoj, pid = [], None
        for ln in (d / "pecoj.txt").read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\[(\d+\.\d+)\]", ln)
            if m:
                pid = m.group(1)
            elif pid and ln.strip():
                self.pecoj.append((pid, ln.strip()))
                pid = None
        self.teksto = dict(self.pecoj)
        self.words = [(w, p) for p, t in self.pecoj for w in norm(t).split()]
        self.ek = {p: next(i for i, (_, q) in enumerate(self.words) if q == p) for p, _ in self.pecoj}
        fw, ft = Video.final_words(SimpleNamespace(d=d, name=nomo))     # + sono/analizo/asr-<nomo>.json (subtekstoj)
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
                T[i] = T[hi] if lo is None else T[lo] + 0.35 * (i - lo) if hi is None else T[lo] + (T[hi] - T[lo]) * (i - lo) / (hi - lo)
        self.T, self.kongruis = T, set(known)
        self.komenco = {}
        for ln in (d / f"sono/{nomo}-pecoj-tempoj.txt").read_text().splitlines():
            if ln.strip() and "gluo" not in ln:
                a, p = ln.split("\t")
                mm, ss = a.split(":")
                self.komenco[p.strip()] = int(mm) * 60 + float(ss)
        print(f"vortoj: {len(known)}/{len(T)} kongruis kun la rekonado")

    def ĉe(self, pid, frazo):
        """Время слова «frazo» в куске pid (первое вхождение); буквы распознавания — с запаздыванием ~0,1 с."""
        q = norm(frazo).split()
        idx = [i for i, (_, p) in enumerate(self.words) if p == pid]
        ws = [self.words[i][0] for i in idx]
        for k in range(len(ws) - len(q) + 1):
            if ws[k:k + len(q)] == q:
                i = idx[k]
                return max(0.0, self.T[i] - 0.1), i in self.kongruis
        raise SystemExit(f"[{pid}] ne trovita: „{frazo}“ en: {' '.join(ws)}")


# ─────────────────────────── сборка ───────────────────────────

def daŭro(wav):
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def main(d, nomo, scenoj="scenoj.json"):
    """scenoj.json может задать шорт: "grando": [1080, 1920], "lok": раскладка, "fenestro": ["5.1", "6.3"]
    (звук от начала куска до начала другого; null — до конца), "eligo": имя mp4, "rapido": 1.25,
    "subtekstoj": {"marĝeno": px снизу} — титры из video/<nomo>.eo.srt вшиваются вместе с ускорением."""
    d = Path(d)
    cfg = json.loads((d / scenoj).read_text(encoding="utf-8"))
    lok = cfg.get("lok", LOK)
    eligo = cfg.get("eligo", nomo)
    fen = cfg.get("fenestro")
    sufikso = "" if eligo == nomo else f"-{eligo}"
    tav = d / "video/tavoloj"
    seg = d / "video/segmentoj"
    tav.mkdir(parents=True, exist_ok=True)
    seg.mkdir(parents=True, exist_ok=True)
    wav = d / f"sono/{nomo}-provo.wav"
    fin = daŭro(wav)
    tj = Tempoj(d, nomo)
    homoj = json.loads((HOMOJ / "homoj.json").read_text(encoding="utf-8"))

    sc = cfg["scenoj"]
    for i, s in enumerate(sc):
        s["t0"] = ((tj.komenco[fen[0]] - 0.4 if fen else 0.0) if i == 0 else
                   tj.ĉe(s["peco"], s["ekde"])[0] if s.get("ekde") else tj.komenco[s["peco"]] - 0.05)
    if fen and fen[1]:
        fin = tj.komenco[fen[1]] - 0.05
    for i, s in enumerate(sc):
        s["t1"] = sc[i + 1]["t0"] if i + 1 < len(sc) else fin
        s["f0"], s["f1"] = round(s["t0"] * FPS), round(s["t1"] * FPS)
        assert s["f1"] > s["f0"], f"sceno {i} ({s['peco']}) malplena"

    def sceno_de(t):
        return next(s for s in sc if s["t0"] <= t < s["t1"])

    # числа из речи → колонка той сцены, что на экране в этот момент
    mankas, tabelo = [], []
    for pid, teksto in tj.pecoj:
        for wi, t, eti in nombroj(teksto):
            gi = tj.ek[pid] + wi
            tt = max(0.0, tj.T[gi] - 0.1)
            if not sc[0]["t0"] <= tt < fin:                  # вне окна шорта
                continue
            s = sceno_de(tt)
            tabelo.append(f"  {pid} {t:>6} {eti:6} @{tt:6.2f}  {'rekonita' if gi in tj.kongruis else 'INTERPOLITA'}")
            if s.get("nombroj", True):
                s.setdefault("kolumno", []).append({"s": "granda", "t": t, "eti": eti, "_t": tt})
            elif t not in json.dumps(s["tavoloj"], ensure_ascii=False):
                mankas.append(f"{pid}: {t}")
    print("Nombroj (aperas ĉe la vorto):\n" + "\n".join(tabelo))
    assert not mankas, f"nombroj ne montritaj: {mankas}"

    fono = tavolo(tav, "fono", {"kapo": cfg["kapo"], **({"grando": cfg["grando"]} if "grando" in cfg else {})})
    ofs = sc[0]["f0"] / FPS                                 # начало mp4 на дорожке (у шорта — не 0)
    plano, laboroj = [], []
    for i, s in enumerate(sc):
        a0 = s["f0"] / FPS
        dur = (s["f1"] - s["f0"]) / FPS

        def rel(frazo, default):
            return default if not frazo else round(tj.ĉe(s["peco"], frazo)[0] - a0, 3)

        lays = []                                         # (png, x, y, de, ĝis, fade, rulumo)
        tavoloj = []
        for L in s.get("tavoloj", []):                    # серия ходов → доски по очереди + список в колонке
            if L["speco"] != "movoj":
                tavoloj.append(L)
                continue
            t0 = tj.ĉe(s["peco"], L["ĉe"])[0]
            ml = []
            for k, (ply, san) in enumerate(movoj_san(L["partio"], L["de"], L["ĝis"])):
                tt = t0 + k * L.get("paŝo", 0.6)
                tavoloj.append({"speco": "tabulo", "partio": L["partio"], "ply": ply, "_t": tt})
                if ply % 2:
                    ml.append(f"{(ply + 1) // 2}. {san}")
                elif ml:
                    ml[-1] += f" {san}"
                else:
                    ml.append(f"{ply // 2}… {san}")
                s.setdefault("kolumno", []).append({"s": "mv", "t": "\n".join(ml), "id": "movoj", "_t": tt})
        for L in tavoloj:
            p = {k: v for k, v in L.items() if k not in ("speco", "xy", "c", "ĉe", "ĝis", "rulumo", "_t")}
            dos = []
            sp = L["speco"]
            if sp == "tabulo":
                pz = pozicio(p)
                p = {"fen": pz["fen"], "lastmove": p.get("lastmove", pz["lastmove"]), "sagoj": p.get("sagoj", []),
                     "rondoj": p.get("rondoj", []), "grando": p.get("grando", 880)}
            elif sp in ("fotoj", "karto"):
                ids = p.pop("homoj") if sp == "fotoj" else [p.pop("homo")]
                hs = [homoj[h] for h in ids]
                dos = [HOMOJ / h["dosiero"] for h in hs]
                nomoj = p.pop("nomoj", None) or [re.sub(r"\s*\(.*\)", "", h["nomo"]).split()[-1] for h in hs]
                if sp == "fotoj":
                    p.update(homoj=hs, nomoj=nomoj, subj=p.pop("subj", [""] * len(hs)), pw=p.get("pw", 400), gap=p.get("gap", 60))
                else:
                    p.update(homo=hs[0], nomo=p.get("nomo", nomoj[0]))
            elif sp == "retejo":
                p.setdefault("larĝo", 880)
                dos = [RADIK / p["dosiero"]]
            png = tavolo(tav, sp, p, dos)
            with Image.open(png) as im:
                w, h = im.size
            if "c" in L:
                x, y = L["c"][0] - w // 2, L["c"][1] - h // 2
            else:
                x, y = L.get("xy", lok["maldekstre"][:2])
            de = round(L["_t"] - a0, 3) if "_t" in L else rel(L.get("ĉe"), 0.0)
            fade = FADE if L.get("ĉe") else 0.1 if "_t" in L else 0
            gis = min(dur, rel(L["ĝis"], dur) + FADE) if L.get("ĝis") else dur
            lays.append([str(png), x, y, de, gis, fade, L.get("rulumo")])
        # колонка: состояние на каждое появление элемента
        eroj = []
        for e in s.get("kolumno", []):
            t = round(e["_t"] - a0, 3) if "_t" in e else rel(e.get("ĉe"), 0.0)
            eroj.append((max(0.0, t), {k: v for k, v in e.items() if k in ("s", "t", "eti", "id")}))
        eroj.sort(key=lambda x: x[0])
        momentoj = sorted({t for t, _ in eroj})
        kx, ky, kw, kh = lok["kolumno"]
        for j, t in enumerate(momentoj):
            vid, slot = [], {}
            for tt, e in eroj:                            # элемент с тем же "id" заменяет прежний на его месте
                if tt <= t:
                    if e.get("id") and e["id"] in slot:
                        vid[slot[e["id"]]] = e
                    else:
                        slot[e.get("id")] = len(vid)
                        vid.append(e)
            p = {"eroj": [{k: v for k, v in e.items() if k != "id"} for e in vid], "w": kw, "h": kh}
            nxt = momentoj[j + 1] + FADE if j + 1 < len(momentoj) else dur
            lays.append([str(tavolo(tav, "kolumno", p)), kx, ky, t, nxt, FADE if t > 0 else 0, None])
        plano.append({"sceno": i, "peco": s["peco"], "de": round(a0 - ofs, 2), "ĝis": round(s["f1"] / FPS - ofs, 2),
                      "tavoloj": [[Path(l[0]).name, l[1], l[2], round(a0 - ofs + l[3], 2), round(a0 - ofs + l[4], 2)] for l in lays]})
        lup = None
        if s.get("lupeo"):                                 # лупа: остановки по словам
            L = s["lupeo"]
            R = L.get("r", 120)
            hs = [[round(rel(h["ĉe"], 0.0) + h.get("plus", 0), 3), h["al"]] for h in L["haltoj"]]
            lup = {"r": R, "zomo": L.get("zomo", 1.6), "movo": L.get("movo", 0.45), "haltoj": hs,
                   "ringo": str(tavolo(tav, "lupeo", {"r": R})), "masko": str(tavolo(tav, "masko", {"r": R}))}
            plano[-1]["tavoloj"] += [[Path(lup["ringo"]).name, x, y, round(a0 - ofs + t, 2), plano[-1]["ĝis"]]
                                     for t, (x, y) in hs]
        laboroj.append((i, s["f1"] - s["f0"], lays, lup))

    def koduj(job):
        i, n, lays, lup = job
        dur = n / FPS
        key = hashlib.sha1(json.dumps([n, [[Path(l[0]).name] + l[1:] for l in lays], FPS, "v1"]
                                      + ([Path(fono).name] if "grando" in cfg else [])
                                      + ([{k: Path(v).name if k in ("ringo", "masko") else v for k, v in lup.items()}]
                                         if lup else [])).encode()).hexdigest()[:16]
        out = seg / f"{key}.mp4"
        if out.exists():
            return out, False
        args = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(fono)]
        fg, cur = [], "[0:v]"
        for k, (png, x, y, de, gis, fade, rul) in enumerate(lays, 1):
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png]
            ch = f"[{k}:v]format=rgba"
            if rul:
                y0, y1 = rul
                ch += (f",crop=w=iw:h={lok['maldekstre'][3]}:x=0:"
                       f"y='{y0}+({y1 - y0})*(1-cos(PI*min(1,max(0,(t-{de})/{max(0.1, gis - de):.3f}))))/2'")
            if fade:
                ch += f",fade=t=in:st={de:.3f}:d={fade}:alpha=1"
            fg.append(f"{ch}[l{k}]")
            fg.append(f"{cur}[l{k}]overlay=x={x}:y={y}:enable='between(t,{de:.3f},{gis:.3f})'[v{k}]")
            cur = f"[v{k}]"
        if lup:
            cur = lupeo_filtroj(lup, cur, len(lays) + 1, args, fg, dur)
        fg.append(f"{cur}format=yuv420p[out]")
        tmp = out.with_suffix(".tmp.mp4")
        subprocess.run(args + ["-filter_complex", ";".join(fg), "-map", "[out]", "-frames:v", str(n), "-r", str(FPS),
                               "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20",
                               "-threads", "2", "-an", str(tmp)], check=True)
        tmp.rename(out)
        return out, True

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(koduj, laboroj))
    print(f"scenoj: {len(res)}, novaj: {sum(r[1] for r in res)}")
    lst = d / f"video/segmentoj{sufikso}.txt"
    lst.write_text("".join(f"file '{r[0].resolve()}'\n" for r in res))
    r = cfg.get("rapido", 1.0)
    fina = "subtekstoj" in cfg or r != 1.0
    mp4 = d / f"video/{eligo}{'-kruda' if fina else ''}.mp4"
    longo = (sc[-1]["f1"] - sc[0]["f0"]) / FPS
    sono = ["-ss", f"{ofs:.3f}", "-t", f"{longo:.3f}", "-i", str(wav)] if fen else ["-i", str(wav)]
    af = ["-af", f"afade=t=in:d=0.15,afade=t=out:st={longo - 0.15:.3f}:d=0.15"] if fen else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *sono,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", *af, "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4)],
                   check=True)
    if fina:                                               # титры (время до ускорения) + ускорение одним проходом
        vf = []
        if "subtekstoj" in cfg:
            if not (d / f"video/{nomo}.eo.srt").exists():     # титры из сценария и sono/analizo/asr-<nomo>.json
                subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("subtekstoj.py")), str(d),
                                f"video/{nomo}.eo.srt"], check=True)
            ass = d / f"video/{eligo}.ass"
            ass.write_text(ass_dosiero(srt_cues(d / f"video/{nomo}.eo.srt"), ofs, ofs + longo, cfg), encoding="utf-8")
            vf.append(f"ass={ass.name}")
        vf.append(f"setpts=PTS/{r}")
        mp4, kruda = d / f"video/{eligo}.mp4", mp4
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", kruda.name, "-vf", ",".join(vf), "-af", f"atempo={r}",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "192k", mp4.name], check=True, cwd=d / "video")
    (d / f"video/plano{sufikso}.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
    folio(mp4, plano, d / f"video/folio{sufikso}.png", r, cfg.get("grando", [W, H]))
    print(f"preta: {mp4} ({longo / r:.1f} s)")


def lupeo_filtroj(lup, cur, k, args, fg, dur):
    """Лупа поверх готового кадра: центр едет по остановкам (косинус), под стеклом — кадр крупнее в zomo раз."""
    R, mv, hs = lup["r"], lup["movo"], lup["haltoj"]
    c = round(2 * R / lup["zomo"]) // 2 * 2

    def ex(j):                                             # координата центра (j=0 x, 1 y) как функция t
        e = str(hs[-1][1][j])
        for q in range(len(hs) - 1, 0, -1):
            (ta, pa), (tb, pb) = hs[q - 1], hs[q]
            m = min(mv, tb - ta)
            s0 = tb - m
            e = (f"if(lt(t,{s0:.3f}),{pa[j]},if(lt(t,{tb:.3f}),"
                 f"{pa[j]}+({pb[j] - pa[j]})*(1-cos(PI*(t-{s0:.3f})/{m:.3f}))/2,{e}))")
        return e
    X, Y, t0 = ex(0), ex(1), hs[0][0]
    for png in (lup["ringo"], lup["masko"]):
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", png]
    on = f"enable='gte(t,{t0:.3f})'"
    fg += [f"{cur}format=rgb24,split[za][zb]",
           f"[zb]crop=w={c}:h={c}:x='{X}-{c // 2}':y='{Y}-{c // 2}',scale={2 * R}:{2 * R}:flags=lanczos,format=rgba[zc]",
           f"[{k + 1}:v]format=gray[zm]",
           f"[zc][zm]alphamerge,fade=t=in:st={t0:.3f}:d=0.25:alpha=1[zl]",
           f"[za][zl]overlay=x='{X}-{R}':y='{Y}-{R}':{on}[zv]",
           f"[{k}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.25:alpha=1[zr]",
           f"[zv][zr]overlay=x='{X}-{R + LUPEO_PAD}':y='{Y}-{R + LUPEO_PAD}':{on}[zf]"]
    return "[zf]"


def ass_dosiero(cues, a, z, cfg):
    """Вшитые субтитры шорта: реплики .eo.srt внутри [a, z), время от начала шорта."""
    w, h = cfg["grando"]
    ev = [f"Dialogue: 0,{ass_time(max(x, a) - a)},{ass_time(min(y, z) - a)},Sub,,0,0,0,,{t}"
          for x, y, t in cues if y > a and x < z]
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,2,60,60,{cfg["subtekstoj"].get("marĝeno", 280)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"


def folio(mp4, plano, out, r=1.0, grando=(W, H)):
    """Контактный лист: кадр через 0,4 с после каждого появления слоя (ролик ускорен в r раз)."""
    ts = sorted({round((l[3] + 0.4) / r, 2) for p in plano for l in p["tavoloj"]} | {round((p["de"] + 0.4) / r, 2) for p in plano})
    tw, cols = (384, 6) if grando[0] > grando[1] else (216, 8)
    th = round(tw * grando[1] / grando[0])
    sheet = Image.new("RGB", (cols * tw, ((len(ts) + cols - 1) // cols) * (th + 24)), BG)
    d = ImageDraw.Draw(sheet)

    def kadro(t):
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1",
                            "-vf", f"scale={tw}:{th}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        return Image.open(io.BytesIO(r.stdout)) if r.stdout else Image.new("RGB", (tw, th))

    with ThreadPoolExecutor(6) as ex:
        ims = list(ex.map(kadro, ts))
    for k, (t, im) in enumerate(zip(ts, ims)):
        x, y = (k % cols) * tw, (k // cols) * (th + 24)
        sheet.paste(im, (x, y + 24))
        d.text((x + 6, y + 2), f"{int(t // 60)}:{t % 60:04.1f}", font=font(18, True), fill=TEXT)
    sheet.save(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
