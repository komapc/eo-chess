"""Готовый ролик быстрее в K раз (по умолчанию 1,2): картинка и звук вместе, высота голоса та же (atempo).

Запуск из корня проекта:  python3 -I tools/rapidigi.py videos/05-partio-5 v5 [1.2] [1.1:1.3 …]
Читает video/<nomo>.mp4 и video/<nomo>.*.srt; пишет video/<nomo>-rapida.mp4 и video/<nomo>-rapida.*.srt
(время титров пересчитывается). Печатает начала разделов сценария (для глав в описании) — тоже пересчитанные.
Скорость по частям: «peco:K» — с начала куска peco (по sono/<nomo>-pecoj-tempoj.txt) ролик идёт в K раз быстрее;
например «1.6 1.1:1.3» — тизер в 1,6 раза, всё с раздела 1 — в 1,3. Тогда кадров 30 в секунду.
Быстро (8.12): если в окружении RAPIDA="1.4 1.1:1.3", видео рисует video_partio.py — из тех же кадров, по кускам
с кэшем (video/segmentoj-rapida/); тогда здесь только титры и главы. Без RAPIDA — перекодирование целиком (~6 мин).
"""
import re
import subprocess
import sys
from pathlib import Path


def ts(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def fmt(x):
    ms = round(x * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def partoj(d, nomo, k="1.2", *sangoj):
    """Части с разной скоростью [(начало в исходнике, K)], mapo(t) исходник → ускоренный, начала кусков."""
    d = Path(d)
    tempoj = d / "sono" / f"{nomo}-pecoj-tempoj.txt"
    pt = {}
    if tempoj.exists():
        for ln in tempoj.read_text(encoding="utf-8").splitlines():   # «6:08.61<TAB>3.1»
            tm, _, peco = ln.partition("\t")
            mi, s = tm.split(":")
            pt[peco.strip()] = int(mi) * 60 + float(s)
    part = [(0.0, float(k))]                   # (начало в исходнике, K)
    for x in sangoj:
        peco, _, kk = x.partition(":")
        part.append((max(0.0, pt[peco] - 0.25), float(kk)))
    part.sort()

    def mapo(t):                               # время исходника → время ускоренного
        r = 0.0
        for i, (a, kk) in enumerate(part):
            b = part[i + 1][0] if i + 1 < len(part) else float("inf")
            r += (min(t, b) - a) / kk if t > a else 0
        return r
    return part, mapo, pt


def sono_rapida(wav, out, part):
    """Только звук: части с atempo (высота та же) → wav. Секунды — звук короткий, перекодировать нечего."""
    n = len(part)
    fil = f"[0:a]asplit={n}" + "".join(f"[a{i}]" for i in range(n))
    for i, (a, kk) in enumerate(part):
        b = f":end={part[i + 1][0]}" if i + 1 < n else ""
        fil += f";[a{i}]atrim=start={a}{b},asetpts=PTS-STARTPTS,atempo={kk}[aa{i}]"
    fil += ";" + "".join(f"[aa{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-filter_complex", fil, "-map", "[a]", str(out)], check=True)


def main(video_dir, nomo, k="1.2", *sangoj):
    d = Path(video_dir)
    src, out = d / "video" / f"{nomo}.mp4", d / "video" / f"{nomo}-rapida.mp4"
    part, mapo, pt = partoj(d, nomo, k, *sangoj)
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        print(f"video: {out.name} jam farita de video_partio.py (RAPIDA, po segmentoj)")
    elif len(part) == 1:
        kk = part[0][1]
        fil, rate = f"[0:v]setpts=PTS/{kk}[v];[0:a]atempo={kk}[a]", f"{25 * kk:g}"
    else:
        n = len(part)
        fil = f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n)) + f";[0:a]asplit={n}" + "".join(f"[a{i}]" for i in range(n))
        for i, (a, kk) in enumerate(part):
            b = f":end={part[i + 1][0]}" if i + 1 < n else ""
            fil += (f";[v{i}]trim=start={a}{b},setpts=(PTS-STARTPTS)/{kk},fps=30[vv{i}]"
                    f";[a{i}]atrim=start={a}{b},asetpts=PTS-STARTPTS,atempo={kk}[aa{i}]")
        fil += ";" + "".join(f"[vv{i}][aa{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        rate = "30"
    if not (out.exists() and out.stat().st_mtime >= src.stat().st_mtime):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", fil, "-map", "[v]", "-map", "[a]",
                        "-r", rate, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    for srt in sorted((d / "video").glob(f"{nomo}.*.srt")):
        txt = re.sub(r"(\d\d:\d\d:\d\d,\d\d\d)", lambda m: fmt(mapo(ts(m.group(1)))), srt.read_text(encoding="utf-8"))
        (srt.parent / srt.name.replace(f"{nomo}.", f"{nomo}-rapida.", 1)).write_text(txt, encoding="utf-8")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                               capture_output=True, text=True).stdout)
    print(f"preta: {out} ({int(dur // 60)}:{dur % 60:04.1f})")
    for peco, t0 in pt.items():                # главы: начало первого куска каждого раздела (0.1, 1.1, 2.1 …)
        if re.fullmatch(r"\d+\.1", peco):
            t = mapo(t0)
            print(f"  ĉapitro {peco.split('.')[0]}: {int(t // 60)}:{int(t % 60):02d}")


if __name__ == "__main__":
    main(*sys.argv[1:])
