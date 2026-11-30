"""Готовый ролик быстрее в K раз (по умолчанию 1,2): картинка и звук вместе, высота голоса та же (atempo).

Запуск из корня проекта:  python3 -I tools/rapidigi.py videos/05-partio-5 v5 [1.2]
Читает video/<nomo>.mp4 и video/<nomo>.*.srt; пишет video/<nomo>-rapida.mp4 и video/<nomo>-rapida.*.srt
(время титров делится на K). Печатает начала разделов сценария (для глав в описании) — тоже делённые на K.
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


def main(video_dir, nomo, k="1.2"):
    d, k = Path(video_dir), float(k)
    src, out = d / "video" / f"{nomo}.mp4", d / "video" / f"{nomo}-rapida.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex",
                    f"[0:v]setpts=PTS/{k}[v];[0:a]atempo={k}[a]", "-map", "[v]", "-map", "[a]",
                    "-r", f"{25 * k:g}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    for srt in sorted((d / "video").glob(f"{nomo}.*.srt")):
        txt = re.sub(r"(\d\d:\d\d:\d\d,\d\d\d)", lambda m: fmt(ts(m.group(1)) / k), srt.read_text(encoding="utf-8"))
        (srt.parent / srt.name.replace(f"{nomo}.", f"{nomo}-rapida.", 1)).write_text(txt, encoding="utf-8")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                               capture_output=True, text=True).stdout)
    print(f"preta: {out} ({int(dur // 60)}:{dur % 60:04.1f})")
    tempoj = d / "sono" / f"{nomo}-pecoj-tempoj.txt"
    if tempoj.exists():                        # главы: начало первого куска каждого раздела (0.1, 1.1, 2.1 …)
        for ln in tempoj.read_text(encoding="utf-8").splitlines():   # «6:08.61<TAB>3.1»
            tm, _, peco = ln.partition("\t")
            if re.fullmatch(r"\d+\.1", peco.strip()):
                mi, s = tm.split(":")
                t = (int(mi) * 60 + float(s)) / k
                print(f"  ĉapitro {peco.split('.')[0]}: {int(t // 60)}:{int(t % 60):02d}")


if __name__ == "__main__":
    main(*sys.argv[1:])
