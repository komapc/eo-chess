"""TikTok/Shorts 1080×1920 «доска + крупный текст»: позиции партии, стрелки, крупные числа/цитаты, часы,
счётчик, следы ферзей, обратный отсчёт с тиканьем. Слои — PNG-состояния (кэш по хешу), склейка — ffmpeg.

Запуск:
    .venv/bin/python -I tools/tt_tabulo.py <dir> <nomo>          # звук: sono/<nomo>.wav + sono/<nomo>-pecoj-tempoj.txt
    .venv/bin/python -I tools/tt_tabulo.py <dir> <nomo> --seka   # без записи: тишина, длительности — «~N s» из pecoj.txt
    .venv/bin/python -I tools/tt_tabulo.py <dir> <nomo> --yt     # YouTube Shorts: полностью, с «la longa video»
Без --yt при «tiktok» в <nomo>.json — версия TikTok: в TikTok ссылки на YouTube нет (и платформа режет охват за
уводы наружу), поэтому последняя фраза обрезается: звук — до «gxis» (с от начала последнего куска, до ускорения),
из титров убирается «forigi», поля сцен заменяются из «scenoj»: {"<peco>": {"grande2": "…"}}.
<dir> — папка клипов (напр. videos/10-partio-10/mallongaj) с pecoj.txt и <nomo>.json; партия — <dir>/../partio-*.pgn.
«radiko»: "." в <nomo>.json — партия, bildoj/fotoj и video/ берутся из самой <dir> (ролики tp: videos/tp-12-musi-12).

<nomo>.json: {"titolo": "…", "rapido": 1.3, "sono": "<nomo>.wav",
  "horlogxo": {"de": "1.1", "al": "1.4", "blanka": [91, 60], "nigra": 227},   # белые часы тикают 91→60 с от «de» до «al»
  "scenoj": [{"peco": "1.1",
     "ply": 76,                      # позиция после N полуходов главной линии
     "variajxo": ["Qe4", "Be6+"],    # несыгранные ходы от этой позиции (последний — стрелка)
     "sagoj": ["f5f6", "e8e4:r"],    # стрелки; «:r» — красная, «:b» — синяя
     "lumoj": ["d2", "a2:b", "d4:o"],  # подсвеченные поля (красные; «:b» синие, «:o» жёлтые)
     "grande": "1:31", "grande2": "2 movoj · 1 savas", "ruga": true,   # крупный текст (красным — ruga)
     "linio": "39. f6!",             # строка над доской (если нет часов)
     "horlogxoj": true,              # показать часы (значения — из «horlogxo»)
     "foto": "gukesh",               # круглое фото слева от крупного текста
     "figuro": "Q" / ["N", "p"],     # значок фигуры (или «кто → кого») слева от крупного текста, вместо фото
     "koloro": "w" / "b",            # кружок белый/чёрный перед второй строкой («walo», «pimeja»)
     "fajro": "a3",                  # фигура на поле горит (tools/fajro.py; можно списком полей)
     "retronombrado": 5,             # после куска — N с отсчёта (цифры, тиканье), «grande2» отсчёта — «retro_teksto»
     "damoj": {"blanka": 15, "nigra": 0},   # доска только с ферзями + следы первых N ходов каждого
     "sinsekvo": [{…}, …]}]}         # подсостояния поровну на время куска (те же поля, перекрывают сцену);
                                     # «je»: 0.8 — подсостояние с 80 % куска
Безопасная зона TikTok: y 205…1620, справа ≤940 при y≥1000. Выход: <dir>/../video/short-<nomo>-tt.mp4 (TikTok; -yt.mp4 — Shorts; -seka.mp4).
"""
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import cairosvg
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, board_png, font, wrap  # noqa: E402
from short import ass_time  # noqa: E402
from tekstoj_site import kampoj  # noqa: E402
from tt_pesilo import DEESSER, circle_photo, cues, read_pecoj, read_tempoj  # noqa: E402
import fajro  # noqa: E402

import chess  # noqa: E402
import chess.pgn  # noqa: E402
import chess.svg  # noqa: E402

VERSIO = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:8]
W, H, FPS = 1080, 1920, 30
BX, BY, BS = 170, 720, 740          # доска x 170…910, y 720…1460
RED, BLUE = (230, 80, 70), (90, 160, 255)
SAGO = {"": "#E8A33Dd9", "r": "#E6504699", "b": "#5AA0FFcc"}
SQ, OFF = BS * 45 / 390, BS * 15 / 390


def h(*parts):
    return hashlib.sha1("|".join(map(str, (VERSIO,) + parts)).encode()).hexdigest()[:16]


def sq_xy(sq):
    """Центр поля на кадре (белые снизу)."""
    return BX + OFF + (chess.square_file(sq) + 0.5) * SQ, BY + OFF + (7.5 - chess.square_rank(sq)) * SQ


def mmss(s):
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}"


def fit_lines(d, text, size, max_w, max_h, bold=True):
    while size > 28:
        f = font(size, bold)
        lines = wrap(d, text, f, max_w)
        if len(lines) * size * 1.18 <= max_h:
            return f, lines
        size -= 4
    f = font(size, bold)
    return f, wrap(d, text, f, max_w)


def queen_paths(game):
    """Поля ферзей по ходам: {True: [d1, e2, …], False: [d8, d7, …]} (без превращений — их в партии нет)."""
    b = game.board()
    p = {chess.WHITE: [chess.D1], chess.BLACK: [chess.D8]}
    for mv in game.mainline_moves():
        pc = b.piece_at(mv.from_square)
        if pc.piece_type == chess.QUEEN:
            p[pc.color].append(mv.to_square)
        b.push(mv)
    return p


def piece_icon(sym, size):
    png = cairosvg.svg2png(bytestring=chess.svg.piece(chess.Piece.from_symbol(sym), size=size).encode(),
                           output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def render(out, st, title, game_boards, qpaths, fotoj, credit):
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 245), title, font=font(50, True), fill=ACCENT2, anchor="mm")
    # крупный текст: y 290…600 (с фото или значком фигуры — правее)
    x0 = 70
    if st.get("foto"):
        ph, m = fotoj[st["foto"]]
        img.paste(ph, (60, 330), m)
        x0 = 60 + ph.size[0] + 30
    elif st.get("figuro"):
        syms = [st["figuro"]] if isinstance(st["figuro"], str) else st["figuro"]
        sz = 220 if len(syms) == 1 else 150
        x = 50
        for k, s in enumerate(syms):
            if k:                                   # стрелка «кто → кого» (рисованная: в шрифте её нет)
                d.line([(x + 8, 445), (x + 40, 445)], fill=ACCENT2, width=8)
                d.polygon([(x + 52, 445), (x + 34, 430), (x + 34, 460)], fill=ACCENT2)
                x += 60
            d.rounded_rectangle([x, 445 - sz // 2, x + sz, 445 + sz // 2], radius=18, fill=(235, 236, 208))
            img.alpha_composite(piece_icon(s, sz - 20), (x + 10, 445 - sz // 2 + 10))
            x += sz
        x0 = x + 30
    gr, gr2 = st.get("grande"), st.get("grande2")
    top, bot = 290, 600
    if gr:
        f, lines = fit_lines(d, gr, st.get("grando", 150), 1010 - x0, (bot - top) - (70 if gr2 else 0))
        lh = f.size * 1.18
        y = top + ((bot - top) - (70 if gr2 else 0) - lh * len(lines)) / 2 + lh / 2
        for ln in lines:
            d.text(((x0 + 1010) / 2, y), ln, font=f, fill=RED if st.get("ruga") else TEXT, anchor="mm")
            y += lh
        if gr2:
            f2, l2 = fit_lines(d, gr2, 46, 1010 - x0, 70, bold=False)
            d.text(((x0 + 1010) / 2, bot - 30), l2[0], font=f2, fill=ACCENT2, anchor="mm")
            if st.get("koloro"):
                tw = d.textlength(l2[0], font=f2)
                cx, cy = (x0 + 1010) / 2 - tw / 2 - 34, bot - 30
                d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(245, 245, 245) if st["koloro"] == "w" else (20, 20, 20),
                          outline=MUTED, width=3)
    elif gr2:
        f2, l2 = fit_lines(d, gr2, 56, 1010 - x0, bot - top)
        y = (top + bot) / 2 - (len(l2) - 1) * f2.size * 0.59
        for ln in l2:
            d.text(((x0 + 1010) / 2, y), ln, font=f2, fill=ACCENT2, anchor="mm")
            y += f2.size * 1.18
    # строка над доской: часы или подпись
    if st.get("horlogxoj"):
        for cx, nm, val, col in ((330, "GUKEŜ", st["_hb"], RED if st["_hb"] < 61 else TEXT),
                                 (750, "SINDAROV", st["_hn"], TEXT)):
            d.rounded_rectangle([cx - 190, 615, cx + 190, 705], radius=14, fill=PANEL,
                                outline=ACCENT2 if nm == "GUKEŜ" else MUTED, width=3)
            d.text((cx - 175, 660), nm, font=font(30, True), fill=MUTED, anchor="lm")
            d.text((cx + 175, 660), mmss(val), font=font(64, True), fill=col, anchor="rm")
    elif st.get("linio"):
        d.text((W // 2, 662), st["linio"], font=font(58, True), fill=ACCENT2, anchor="mm")
    # доска
    if st.get("damoj"):
        bb = chess.Board(None)
        segs = []
        for color, key, col in ((chess.WHITE, "blanka", ACCENT2), (chess.BLACK, "nigra", BLUE)):
            n = st["damoj"].get(key)
            if n is None:
                continue
            path = qpaths[color][: n + 1]
            bb.set_piece_at(path[-1], chess.Piece(chess.QUEEN, color))
            segs.append((path, col))
        bp = board_png(bb, BS)
        img.paste(bp, (BX, BY), bp)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for path, col in segs:
            pts = [sq_xy(s) for s in path]
            if len(pts) > 1:
                ld.line(pts, fill=col + (200,), width=10, joint="curve")
            for k, (x, y) in enumerate(pts[:-1]):
                ld.ellipse([x - 15, y - 15, x + 15, y + 15], fill=col + (230,))
                if k:
                    ld.text((x, y), str(k), font=font(18, True), fill=BG, anchor="mm")
        img.alpha_composite(lay)
        # ферзи поверх следов
        bp2 = board_png(bb, BS)
        mask = Image.new("L", (BS, BS), 0)
        md = ImageDraw.Draw(mask)
        for path, _ in segs:
            x, y = sq_xy(path[-1])
            md.rectangle([x - BX - SQ / 2, y - BY - SQ / 2, x - BX + SQ / 2, y - BY + SQ / 2], fill=255)
        img.paste(bp2, (BX, BY), mask)
    else:
        b, last = game_boards
        arrows = []
        for s in st.get("sagoj", []):
            u, _, c = s.partition(":")
            arrows.append(chess.svg.Arrow(chess.parse_square(u[:2]), chess.parse_square(u[2:4]), color=SAGO[c]))
        if last and not arrows:
            arrows = [chess.svg.Arrow(last.from_square, last.to_square, color=SAGO[""])]
        bp = board_png(b, BS, arrows=arrows, lastmove=last)
        img.paste(bp, (BX, BY), bp)
        if st.get("lumoj"):
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            for s in st["lumoj"]:                     # «b2» — красная рамка, «a2:b» — синяя (свои фигуры), «d4:o» — жёлтая
                s, _, c = s.partition(":")
                x, y = sq_xy(chess.parse_square(s))
                col = {"b": BLUE, "o": ACCENT2}.get(c, RED)
                ld.rectangle([x - SQ / 2 + 3, y - SQ / 2 + 3, x + SQ / 2 - 3, y + SQ / 2 - 3], outline=col + (255,),
                             width=7)
            img.alpha_composite(lay)
    if credit:
        d.text((W // 2, BY + BS + 13), credit, font=font(18), fill=MUTED, anchor="mm")
    img.convert("RGB").save(out)


def main(args):
    seka, yt = "--seka" in args, "--yt" in args
    pos = [a for a in args if not a.startswith("--")]
    vdir, nomo = Path(pos[0]), pos[1]
    cfg = json.loads((vdir / f"{nomo}.json").read_text(encoding="utf-8"))
    tk = None if yt else cfg.get("tiktok")
    rapido = float(cfg.get("rapido", 1))
    root = (vdir / cfg["radiko"]).resolve() if "radiko" in cfg else vdir.parent
    game = chess.pgn.read_game(open(next(root.glob("partio-*.pgn")), encoding="utf-8"))
    mainline = list(game.mainline_moves())
    qpaths = queen_paths(game)
    pecoj = {p[0]: p for p in read_pecoj(vdir / "pecoj.txt")}
    scenes = cfg["scenoj"]
    if tk:                                        # TikTok: без отсылки к длинному видео
        scenes = [{**sc, **tk.get("scenoj", {}).get(sc["peco"], {})} for sc in scenes]
        for pid, p in pecoj.items():
            pecoj[pid] = (p[0], p[1], " ".join(p[2].replace(tk.get("forigi", "\0"), "").split()))

    # время кусков (после ускорения), затем вставки отсчёта
    if seka:
        t, starts = 0.4, []
        for sc in scenes:
            starts.append(t)
            t += pecoj[sc["peco"]][1] / rapido + 0.5
        audio_end = t
        audio = None
    else:
        tempoj = read_tempoj(vdir / "sono" / f"{nomo}-pecoj-tempoj.txt")
        audio = vdir / "sono" / cfg.get("sono", f"{nomo}.wav")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(audio)], capture_output=True, text=True).stdout)
        starts = [tempoj[sc["peco"]] / rapido for sc in scenes]
        cut = tempoj[scenes[-1]["peco"]] + tk["gxis"] if tk else None
        audio_end = (cut or dur) / rapido
    inserts = []                     # (время вставки в исходной шкале, длительность)
    shift, starts2 = 0.0, []
    for i, sc in enumerate(scenes):
        starts2.append(starts[i] + shift)
        n = sc.get("retronombrado")
        if n:
            at = starts[i + 1] if i + 1 < len(scenes) else audio_end
            inserts.append((at, n, at + shift))
            shift += n
    total = audio_end + shift + 0.8
    ends2 = [starts2[i + 1] - (scenes[i].get("retronombrado") or 0) if i + 1 < len(scenes) else total - 0.5
             for i in range(len(scenes))]

    # позиции
    def boards_of(st):
        b = game.board()
        last = None
        for mv in mainline[: st.get("ply", 0)]:
            b.push(mv)
            last = mv
        for san in st.get("variajxo", []):
            last = b.parse_san(san)
            b.push(last)
        return b, last

    # часы
    hcfg = cfg.get("horlogxo")

    def clock_at(t):
        sid = {sc["peco"]: k for k, sc in enumerate(scenes)}
        a, z = starts2[sid[hcfg["de"]]], starts2[sid[hcfg["al"]]]
        w0, w1 = hcfg["blanka"]
        if t <= a:
            return w0
        if t >= z:
            return w1
        return w0 - int((t - a) / (z - a) * (w0 - w1))

    # таймлайн состояний: (начало, состояние)
    states = []
    for i, sc in enumerate(scenes):
        base = {k: v for k, v in sc.items() if k != "sinsekvo"}
        sub = sc.get("sinsekvo")
        a, z = starts2[i], ends2[i]
        if sub:
            step = (z - a) / len(sub)
            for k, s in enumerate(sub):                    # «je»: начало подсостояния — доля куска (0…1)
                states.append((a + s["je"] * (z - a) if "je" in s else a + k * step, {**base, **s}))
        else:
            states.append((a, base))
        n = sc.get("retronombrado")
        if n:
            for k in range(n):
                states.append((z + k, {**base, "grande": str(n - k), "grando": 260, "ruga": True,
                                       "grande2": sc.get("retro_teksto", "Kion vi ludus?")}))
    # часы — раз в секунду в сценах с часами
    if hcfg:
        out = []
        for k, (t, st) in enumerate(states):
            t_end = states[k + 1][0] if k + 1 < len(states) else total
            if not st.get("horlogxoj"):
                out.append((t, st))
                continue
            k2 = 0
            while t + k2 < t_end - 1e-6:
                out.append((t + k2, {**st, "_hb": clock_at(t + k2), "_hn": hcfg["nigra"]}))
                k2 += 1
        states = out
    states.sort(key=lambda x: x[0])

    fotodir = root / "bildoj" / "fotoj"
    fotoj, credit = {}, ""
    keys = sorted({st["foto"] for _, st in states if st.get("foto")})
    if keys:
        fotoj = {k: circle_photo(fotodir / f"{k}.jpg", 240) for k in keys}
        cred = json.loads((fotodir / "fotoj.json").read_text(encoding="utf-8"))
        credit = "Foto: " + ", ".join(f"{cred[k]['autoro']} ({cred[k]['permesilo']})" for k in keys)

    kas = vdir / ".kasxmemoro" / nomo
    kas.mkdir(parents=True, exist_ok=True)
    files = []
    for t, st in states:
        bb = boards_of(st)
        key = h(cfg["titolo"], credit, json.dumps(st, ensure_ascii=False, sort_keys=True), bb[0].fen(),
                bb[1].uci() if bb[1] else "")
        f = kas / f"{key}.png"
        if not f.exists():
            render(f, st, cfg["titolo"], bb, qpaths, fotoj, credit)
        files.append(f)
    print(f"statoj: {len(states)}, unikaj: {len(set(files))}, daŭro {total:.1f} s")

    # горящие фигуры: «fajro» → интервалы (de, gxis, поле, фигура); соседние состояния с тем же полем — одним куском
    okazoj = []
    for k, (t, st) in enumerate(states):
        t_end = states[k + 1][0] if k + 1 < len(states) else total
        f = st.get("fajro") or []
        for sn in ([f] if isinstance(f, str) else f):
            sqr = chess.parse_square(sn)
            pc = boards_of(st)[0].piece_at(sqr)
            prev = next((i for i, o in enumerate(okazoj) if o[2] == sqr and abs(o[1] - t) < 1e-6), None)
            if prev is not None:
                okazoj[prev] = (okazoj[prev][0], t_end, sqr, pc)
            else:
                okazoj.append((t, t_end, sqr, pc))

    lst = kas / "listo.txt"
    rows = []
    for k, ((t, _), f) in enumerate(zip(states, files)):
        t_end = states[k + 1][0] if k + 1 < len(states) else total
        t = 0.0 if k == 0 else t                  # первое состояние — с нуля, иначе всё видео съезжает раньше звука
        rows.append(f"file '{f.resolve()}'\nduration {max(0.034, t_end - t):.3f}")
    rows.append(f"file '{files[-1].resolve()}'")
    lst.write_text("\n".join(rows) + "\n")

    # титры (поля — нотацией)
    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        "Style: T,Noto Sans,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,40,140,320,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for sc, s, e in zip(scenes, starts2, ends2):
        for a, b, txt in cues(kampoj(pecoj[sc["peco"]][2]), s, e - 0.1):
            ass.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},T,,0,0,0,,{txt}")
    assf = kas / f"{nomo}.ass"
    assf.write_text("\n".join(ass) + "\n", encoding="utf-8")

    # звук: ускорение, вставки тиканья
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    if audio:
        trim = f"atrim=0:{cut:.3f},afade=t=out:st={cut - 0.06:.3f}:d=0.06," if audio and tk else ""
        src = [f"[1:a]{trim}{'atempo=%g,' % rapido if rapido != 1 else ''}{DEESSER},{fmt}[v0]"]
    else:
        src = [f"anullsrc=r=48000:cl=stereo,atrim=0:{audio_end:.3f}[v0]"]
    parts, cuts, prev = [], [x[0] for x in inserts], 0.0
    if inserts:
        src.append(f"[v0]asplit={len(cuts) + 1}" + "".join(f"[s{k}]" for k in range(len(cuts) + 1)))
        for k, (at, n, _) in enumerate(inserts):
            src.append(f"[s{k}]atrim={prev:.3f}:{at:.3f},asetpts=PTS-STARTPTS[p{k}]")
            src.append(f"aevalsrc=exprs='0.35*sin(2*PI*1400*t)*exp(-45*mod(t\\,1))':s=48000:d={n},{fmt}[t{k}]")
            parts += [f"[p{k}]", f"[t{k}]"]
            prev = at
        src.append(f"[s{len(cuts)}]atrim=start={prev:.3f},asetpts=PTS-STARTPTS[pz]")
        parts.append("[pz]")
        src.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1,apad[a]")
    else:
        src.append("[v0]apad[a]")
    outdir = root / "video"
    outdir.mkdir(exist_ok=True)
    out = outdir / f"short-{nomo}-{'seka' if seka else 'yt' if yt else 'tt'}.mp4"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio:
        cmd += ["-i", str(audio)]
    vrows, vlab = [], "b0"
    if okazoj:
        extra, filtro = fajro.ffmpeg_tavoloj(okazoj, kas, SQ, sq_xy, 2 if audio else 1, FPS)
        cmd += extra
        vrows, vlab = filtro("b0")
    video = ";".join([f"[0:v]fps={FPS}[b0]"] + vrows + [f"[{vlab}]format=yuv420p,ass={assf}[v]"])
    cmd += ["-filter_complex", video + ";" + ";".join(src),
            "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("preta:", out)


if __name__ == "__main__":
    main(sys.argv[1:])
