"""TikTok 1080×1920 «la pesilo»: весы с фото игроков, мешок «200 000 $» катится к выигрывающему, доска под весами.

Запуск:
    .venv/bin/python -I tools/tt_pesilo.py <dir>            # с записью: sono/<nomo>.wav + sono/<nomo>-pecoj-tempoj.txt
    .venv/bin/python -I tools/tt_pesilo.py <dir> --seka     # без записи: тишина, длительности — оценки «~N s» из pecoj.txt
    .venv/bin/python -I tools/tt_pesilo.py <dir> <nomo> [--seka]   # сцены из <dir>/<nomo>.json (несколько клипов в одной папке)
<dir> — папка клипа (напр. videos/09-partio-9/pesilo) со scenoj.json и pecoj.txt; оценки — ../evals.json (Sesse).

scenoj.json: {"partio": 9, "nomo": "pesilo", "titolo": "…", "scenoj": [
    {"peco": "2.3", "nodo": 42, "noto": "21… fxg6?", "noto2": "…", "takso": 3.3, "fonto": "Sesse",
     "sagoj": ["c4e3"], "krono": true}, …]}
  nodo — номер узла analizo.pgn (как в tabulo #N); takso/fonto — если не из evals.json; krono — корона над Синдаровым.
  konteksto — вместо доски слайд с контекстом: {"supro", "loko", "antaux", "maldekstre": [nomo, pri],
  "dekstre": [nomo, pri], "poentoj", "sube"} (матч, игроки, счёт — для зрителя, который о матче не слышал).
  Последний ход — подсветка клеток + стрелка (если у сцены нет своих «sagoj»).
  Необязательно: "sono": "pesilo-ss.wav" — другой файл звука в sono/ (напр. без вдохов, tools/sono/spiroj.py);
  "rapido": 1.5 — ускорить речь (atempo, высота голоса та же) и все тайминги.
  "flankoj": ["gukesh", "sindarov"] — кто на левой (= белые, + оценки) и правой чаше; по умолчанию Синдаров слева.

Слои (кэш по хешу параметров в <dir>/kasxmemoro/): fono — фон+заголовок+табличка с ходом+доска, по одному на сцену;
pozo — коромысло, чаши с фото, мешок, корона, по одному на квантованный угол. Движение — пружина с затуханием,
кадры — симлинки на кэш, склейка и титры (ASS) — ffmpeg. Безопасная зона TikTok: y 205…1620, справа ≤940 при y≥1000.
Выход: <dir>/../video/short-<nomo>-tt.mp4 (или -seka.mp4).
"""
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, ACCENT2, BG, MUTED, PANEL, TEXT, board_png, font  # noqa: E402
from partioj_site import nodes_of  # noqa: E402
from short import ass_time  # noqa: E402
from tekstoj_site import kampoj  # noqa: E402

import chess  # noqa: E402
import chess.pgn  # noqa: E402
import chess.svg  # noqa: E402

VERSIO = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:8]   # правка кода → кэш слоёв заново
FPS = 30
W, H = 1080, 1920
CX, CY, L = 540, 420, 370        # ось весов, полудлина коромысла
HANG, FOTO = 140, 120             # подвес чаши (от конца коромысла до края чаши), диаметр фото
ANG_MAX, ANG_CLAMP = 15.0, 17.0
GOLD = (255, 200, 60)
BOX = (300, 590, 780, 690)        # табличка с ходом — «основание» весов
BOARD_Y, BOARD = 725, 740         # доска x 170…910; под ней — подпись к фото (y 1478), ниже титры
OMEGA, ZETA, DELAY = 7.0, 0.38, 0.25
NOMOJ = {"sindarov": "SINDAROV", "gukesh": "GUKEŜ"}
DEESSER = "deesser=i=0.6:m=0.6:f=0.5,volume=2dB"


def ang_of(ev):
    """Оценка (пешки, + = белые/Синдаров) → наклон в градусах (+ = левая чаша вниз)."""
    return math.copysign(min(ANG_MAX, 7.0 * math.sqrt(abs(ev))), ev) if ev else 0.0


def h(*parts):
    return hashlib.sha1("|".join(map(str, (VERSIO,) + parts)).encode()).hexdigest()[:16]


def circle_photo(path, d):
    ph = Image.open(path).convert("RGB")
    w, hh = ph.size
    s = min(w, hh)
    top = min(int(hh * 0.05), hh - s)
    ph = ph.crop(((w - s) // 2, top, (w - s) // 2 + s, top + s)).resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    return ph, m


def point(d, a):
    """Точка коромысла на знаковом расстоянии d от оси (d<0 — влево); a>0 — левый конец ниже."""
    return CX + d * math.cos(a), CY - d * math.sin(a)


def draw_bag(d, x, y):
    """Мешок с долларом, низ мешка в (x, y)."""
    d.ellipse([x - 54, y - 100, x + 54, y + 2], fill=ACCENT2, outline=(120, 80, 20), width=3)
    d.polygon([(x - 20, y - 95), (x + 20, y - 95), (x + 36, y - 126), (x - 36, y - 126)], fill=ACCENT2,
              outline=(120, 80, 20))
    d.rectangle([x - 24, y - 102, x + 24, y - 92], fill=(150, 95, 25))
    d.text((x, y - 48), "$", font=font(58, True), fill=BG, anchor="mm")


def draw_crown(img, x, y, alpha):
    """Корона на фото: (x, y) — середина основания."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = GOLD + (int(255 * alpha),)
    e = (150, 95, 25, int(255 * alpha))
    pts = [(x - 50, y), (x - 58, y - 52), (x - 26, y - 24), (x, y - 64), (x + 26, y - 24), (x + 58, y - 52),
           (x + 50, y)]
    d.polygon(pts, fill=c, outline=e)
    for px, py in ((x - 58, y - 52), (x, y - 64), (x + 58, y - 52)):
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=c, outline=e)
    d.rectangle([x - 50, y - 2, x + 50, y + 10], fill=c, outline=e)
    img.alpha_composite(lay)


def render_pose(out, angle, crown, fotoj, flankoj=("sindarov", "gukesh")):
    img = Image.new("RGBA", (W, BOARD_Y), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = math.radians(angle)
    l_end, r_end = point(-L, a), point(L, a)
    d.line([l_end, r_end], fill=TEXT, width=12)
    for (x, y), key in ((l_end, flankoj[0]), (r_end, flankoj[1])):
        nm = NOMOJ[key]
        py = y + HANG                       # верхний край чаши
        d.line([(x, y), (x - 104, py)], fill=MUTED, width=3)
        d.line([(x, y), (x + 104, py)], fill=MUTED, width=3)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=MUTED, width=3)
        ph, m = fotoj[key]
        img.paste(ph, (int(x - FOTO / 2), int(py - FOTO + 10)), m)
        d.chord([x - 110, py - 34, x + 110, py + 34], 0, 180, fill=PANEL, outline=TEXT, width=4)
        d.text((x, py + 19), nm, font=font(22, True), fill=TEXT, anchor="mm")
    u = max(-1.0, min(1.0, angle / ANG_MAX))
    bx, by = point(-u * 0.6 * L, a)
    draw_bag(d, bx, by - 6)
    d.ellipse([CX - 18, CY - 18, CX + 18, CY + 18], fill=ACCENT2)
    if crown > 0:
        draw_crown(img, l_end[0], l_end[1] + HANG - FOTO + 26, crown)
    img.save(out)


def render_bg(out, sc, title, board, credit):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((CX, 238), title, font=font(54, True), fill=ACCENT2, anchor="mm")
    d.text((CX, BOARD_Y + BOARD + 13), credit, font=font(18), fill=MUTED, anchor="mm")
    d.polygon([(CX - 10, CY), (CX + 10, CY), (CX + 26, BOX[1]), (CX - 26, BOX[1])], fill=PANEL)
    d.rounded_rectangle(BOX, radius=18, fill=PANEL, outline=ACCENT2 if sc.get("krono") else MUTED, width=3)
    n1, n2 = sc.get("noto", ""), sc.get("noto2", "")

    def fit(txt, size):                     # уменьшаем шрифт, пока строка не влезет в табличку
        while size > 20 and d.textlength(txt, font=font(size, True)) > BOX[2] - BOX[0] - 30:
            size -= 2
        return font(size, True)
    if n1 and n2:
        d.text((CX, BOX[1] + 34), n1, font=fit(n1, 52), fill=TEXT, anchor="mm")
        d.text((CX, BOX[1] + 78), n2, font=fit(n2, 36), fill=ACCENT2, anchor="mm")
    elif n1:
        d.text((CX, (BOX[1] + BOX[3]) // 2), n1, font=fit(n1, 60), fill=TEXT, anchor="mm")
    ev = sc["takso"]
    lbl = f"{ev:+.2f}".replace(".", ",").replace("+0,00", "0,00").replace("-", "–")
    d.text((CX, BOX[3] + 18), f"takso {lbl} · {sc['fonto']}", font=font(24), fill=MUTED, anchor="mm")
    if sc.get("konteksto"):
        draw_konteksto(d, sc["konteksto"])
    else:
        bp = board_png(board, BOARD, arrows=sc.get("arrows", ()), lastmove=sc.get("last"))
        img.paste(bp, ((W - BOARD) // 2, BOARD_Y), bp)
    img.save(out)


def draw_konteksto(d, k):
    """Слайд с контекстом на месте доски: матч, игроки, счёт (для зрителя, который о матче не знает)."""
    x0, x1, y0 = (W - BOARD) // 2, (W + BOARD) // 2, BOARD_Y
    d.rounded_rectangle([x0, y0, x1, y0 + BOARD], radius=24, fill=PANEL, outline=MUTED, width=3)
    sz = 50
    while d.textlength(k["supro"], font=font(sz, True)) > BOARD - 70:   # заголовок — во всю ширину рамки, не шире
        sz -= 2
    d.text((CX, y0 + 80), k["supro"], font=font(sz, True), fill=ACCENT, anchor="mm")
    d.text((CX, y0 + 145), k["loko"], font=font(38), fill=TEXT, anchor="mm")
    d.line([x0 + 60, y0 + 205, x1 - 60, y0 + 205], fill=MUTED, width=2)
    d.text((CX, y0 + 260), k["antaux"], font=font(34), fill=MUTED, anchor="mm")
    for cx, (nomo, pri) in ((CX - 190, k["maldekstre"]), (CX + 190, k["dekstre"])):
        d.text((cx, y0 + 335), nomo, font=font(54, True), fill=TEXT, anchor="mm")
        d.text((cx, y0 + 392), pri, font=font(28), fill=MUTED, anchor="mm")
    d.text((CX, y0 + 510), k["poentoj"], font=font(120, True), fill=ACCENT2, anchor="mm")
    d.line([x0 + 60, y0 + 610, x1 - 60, y0 + 610], fill=MUTED, width=2)
    d.text((CX, y0 + 670), k["sube"], font=font(38, True), fill=TEXT, anchor="mm")


def read_pecoj(p):
    """pecoj.txt → [(id, est_s, teksto)]."""
    out, cur = [], None
    for line in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[(\d+\.\d+)\]\s+~(\d+)\s*s", line)
        if m:
            cur = [m.group(1), float(m.group(2)), ""]
            out.append(cur)
        elif cur is not None and line.strip():
            cur[2] = (cur[2] + " " + line.strip()).strip()
        elif cur is not None and not line.strip() and cur[2]:
            cur = None
    return out


def read_tempoj(p):
    t = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if "\t" in line:
            ts, pid = line.split("\t")[:2]
            mm, ss = ts.split(":")
            t[pid.strip()] = int(mm) * 60 + float(ss)
    return t


def cues(text, t0, t1):
    """Длинную реплику — на части по фразам, время пропорционально длине."""
    parts = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", text) if x.strip()]
    merged = []
    for x in parts:
        if merged and len(merged[-1]) + len(x) < 48:
            merged[-1] += " " + x
        else:
            merged.append(x)
    tot = sum(len(x) for x in merged)
    out, t = [], t0
    for x in merged:
        dt = (t1 - t0) * len(x) / tot
        out.append((t, t + dt, x))
        t += dt
    return out


def main(args):
    seka = "--seka" in args
    pos = [a for a in args if not a.startswith("--")]
    vdir = Path(pos[0])
    cfg = json.loads((vdir / (f"{pos[1]}.json" if len(pos) > 1 else "scenoj.json")).read_text(encoding="utf-8"))
    nomo = cfg.get("nomo", pos[1] if len(pos) > 1 else "pesilo")
    flankoj = tuple(cfg.get("flankoj", ("sindarov", "gukesh")))
    rapido = float(cfg.get("rapido", 1))
    root = vdir.parent
    evals = json.loads((root / "evals.json").read_text())
    game = chess.pgn.read_game(open(root / "analizo.pgn", encoding="utf-8"))
    nodes = nodes_of(game)
    # узел → позиция: родитель узла — поле p (всегда раньше по номеру)
    boards = {0: game.board()}
    for i, n in enumerate(nodes):
        if i == 0:
            continue
        par = nodes[i]["p"]
        b = boards[par].copy()
        mv = b.parse_san(nodes[i]["s"])
        b.push(mv)
        boards[i] = b
        nodes[i]["mv"] = mv
    pecoj = {p[0]: p for p in read_pecoj(vdir / "pecoj.txt")}

    # время сцен
    scenes = cfg["scenoj"]
    if seka:
        t, starts = 0.4, []
        for sc in scenes:
            starts.append(t)
            t += pecoj[sc["peco"]][1] + 0.6
        total, audio = t + 0.8, None
    else:
        tempoj = read_tempoj(vdir / "sono" / f"{nomo}-pecoj-tempoj.txt")
        audio = vdir / "sono" / cfg.get("sono", f"{nomo}.wav")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(audio)], capture_output=True, text=True).stdout) / rapido
        starts = [tempoj[sc["peco"]] / rapido for sc in scenes]
        total = dur + 0.8
    ends = starts[1:] + [total - 0.5]

    for sc in scenes:
        nd = sc["nodo"]
        if "takso" not in sc:
            e = evals[nd]
            sc["takso"] = (e["cp"] / 100) if e["mate"] is None else math.copysign(9.9, e["mate"])
            sc.setdefault("fonto", "Sesse")
        sc["arrows"] = [chess.svg.Arrow(chess.parse_square(s[:2]), chess.parse_square(s[2:4]), color="#E8A33D")
                        for s in sc.get("sagoj", [])]
        sc["last"] = nodes[nd].get("mv") if nd else None
        if sc["last"] and not sc["arrows"]:          # без своих стрелок — стрелка последнего хода
            sc["arrows"] = [chess.svg.Arrow(sc["last"].from_square, sc["last"].to_square, color="#E8A33Dd9")]

    kas = vdir / ".kasxmemoro" / (nomo if len(pos) > 1 else "")
    (kas / "fonoj").mkdir(parents=True, exist_ok=True)
    (kas / "pozoj").mkdir(parents=True, exist_ok=True)
    fotodir = root / "bildoj" / "fotoj"
    fotoj = {k: circle_photo(fotodir / f"{k}.jpg", FOTO) for k in ("sindarov", "gukesh")}
    cred = json.loads((fotodir / "fotoj.json").read_text(encoding="utf-8"))
    credit = "Fotoj: " + ", ".join(f"{cred[k]['autoro']} ({cred[k]['permesilo']})" for k in ("sindarov", "gukesh"))
    fmt = (fotodir / "sindarov.jpg").stat().st_mtime, (fotodir / "gukesh.jpg").stat().st_mtime

    bg_files = []
    for sc in scenes:
        key = h("fono", cfg["titolo"], credit, sc["nodo"], sc.get("noto"), sc.get("noto2"), sc["takso"],
                sc["fonto"], sc.get("sagoj"), bool(sc.get("krono")), boards[sc["nodo"]].fen(),
                json.dumps(sc.get("konteksto"), ensure_ascii=False, sort_keys=True))
        f = kas / "fonoj" / f"{key}.png"
        if not f.exists():
            render_bg(f, sc, cfg["titolo"], boards[sc["nodo"]], credit)
        bg_files.append(f)

    # пружина: угол и корона по кадрам
    nfr = int(math.ceil(total * FPS))
    targets = [ang_of(sc["takso"]) for sc in scenes]
    ang, vel = cfg.get("start_angulo", -6.0), 0.0
    dt = 1 / (FPS * 10)
    seq_pose, seq_bg = [], []
    poses = {}
    for fr in range(nfr):
        t = fr / FPS
        i = max([k for k, s in enumerate(starts) if s <= t] or [0])
        tgt_i = max([k for k, s in enumerate(starts) if s + DELAY <= t] or [0])
        tgt = targets[tgt_i]
        for _ in range(10):
            acc = -2 * ZETA * OMEGA * vel - OMEGA ** 2 * (ang - tgt)
            vel += acc * dt
            ang += vel * dt
        cr = 0.0
        if scenes[i].get("krono"):
            cr = min(1.0, max(0.0, (t - starts[i] - 0.5) / 0.4))
        elif i > 0 and scenes[i - 1].get("krono"):
            cr = max(0.0, 1 - (t - starts[i]) / 0.3)
        qa = round(max(-ANG_CLAMP, min(ANG_CLAMP, ang)) / 0.2) * 0.2
        qc = round(cr * 5) / 5
        key = h("pozo", f"{qa:.1f}", f"{qc:.1f}", *fmt, *flankoj)
        f = kas / "pozoj" / f"{key}.png"
        if key not in poses:
            if not f.exists():
                render_pose(f, qa, qc, fotoj, flankoj)
            poses[key] = f
        seq_pose.append(f)
        seq_bg.append(bg_files[i])
    print(f"kadroj: {nfr}, pozoj: {len(poses)}, fonoj: {len(set(bg_files))}")

    for nm, seq in (("pozo", seq_pose), ("fono", seq_bg)):
        sd = kas / "seq" / nm
        shutil.rmtree(sd, ignore_errors=True)
        sd.mkdir(parents=True)
        for k, f in enumerate(seq):
            (sd / f"{k:06d}.png").symlink_to(f.resolve())

    # титры
    ass = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        "Style: T,Noto Sans,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,2,40,140,320,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for sc, s, e in zip(scenes, starts, ends):
        for a, b, txt in cues(kampoj(pecoj[sc["peco"]][2]), s, e - 0.1):
            ass.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},T,,0,0,0,,{txt}")
    assf = kas / f"{nomo}.ass"
    assf.write_text("\n".join(ass) + "\n", encoding="utf-8")

    outdir = root / "video"
    outdir.mkdir(exist_ok=True)
    out = outdir / f"short-{nomo}-{'seka' if seka else 'tt'}.mp4"
    cmd = ["ffmpeg", "-loglevel", "error", "-y",
           "-framerate", str(FPS), "-i", str(kas / "seq" / "fono" / "%06d.png"),
           "-framerate", str(FPS), "-i", str(kas / "seq" / "pozo" / "%06d.png")]
    if audio:
        cmd += ["-i", str(audio)]
        afil = f"[2:a]{'atempo=%g,' % rapido if rapido != 1 else ''}{DEESSER},apad[a]"
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        afil = "[2:a]anull[a]"
    cmd += ["-filter_complex", f"[0:v][1:v]overlay=0:0,ass={assf}[v];{afil}",
            "-map", "[v]", "-map", "[a]", "-t", f"{nfr / FPS:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("preta:", out)


if __name__ == "__main__":
    main(sys.argv[1:])
