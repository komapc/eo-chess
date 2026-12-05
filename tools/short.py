"""YouTube Short (1080×1920) из готового ролика: отрезок → доска крупно, имена с часами, ход и оценка, титры.

Запуск:  python3 -I tools/short.py [--tiktok] <video_dir> <от> <до> "<заголовок>" [имя]
         --tiktok: всё важное внутри безопасной зоны TikTok (сверху ~200 (вкладки «Following / For You»), снизу ~400, справа ~140 px
         закрыты интерфейсом) → video/short-<имя>-tt.mp4.
         python3 -I tools/short.py videos/01-partio-1 9:04.3 9:56.3 "Kaptilo: ĉu preni la ĉevalon?" kaptilo
Читает:  video/v1.mp4 и video/v1.eo.srt (их делает tools/sono/v_build.sh).
Пишет:   video/short-<имя>.mp4 (+ .ass с титрами).
Раскладка кадра ролика — из tools/video_partio.py (1920×1080): шкала оценки и доска слева, имена/часы и ход справа.
"""
import re
import subprocess
import sys
from pathlib import Path

FONT = "Noto Sans"


def sec(s):
    m, _, x = s.rpartition(":")
    return (int(m) * 60 if m else 0) + float(x)


def srt_cues(path):
    out = []
    for b in Path(path).read_text(encoding="utf-8").strip().split("\n\n"):
        ln = b.split("\n")
        a, z = (sum(float(p) * f for p, f in zip(t.replace(",", ".").split(":"), (3600, 60, 1))) for t in ln[1].split(" --> "))
        out.append((a, z, " ".join(ln[2:])))
    return out


STILOJ = """Style: Sub,{F},62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,0,2,60,60,120,1
Style: Titolo,{F},70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,120,1
Style: Kanalo,{F},34,&H0062BF3A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,60,1
Style: Fino,{F},46,&H003AA3E8,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,240,1""".format(F=FONT)
# TikTok: заголовок и строка о партии ниже верхней панели; субтитры кончаются на y≈1500 (над подписью поста);
# всё в полосе x 50…890 (справа кнопки).
STILOJ_TT = """Style: Sub,{F},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,0,2,80,200,420,1
Style: Titolo,{F},62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,60,200,210,1
Style: Kanalo,{F},42,&H0062BF3A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,60,200,292,1
Style: Fino,{F},42,&H003AA3E8,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,60,200,292,1""".format(F=FONT)
FC_TT = ("[0:v]split=5[a][b][c][d][e];"
         "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"
         "[a]crop=990:930:100:130,scale=780:-2[board];"            # 780×733
         "[b]crop=400:150:1120:150,scale=340:-2[bn];"              # 340×128
         "[c]crop=400:150:1120:850,scale=340:-2[wn];"
         "[d]crop=780:200:1120:430,scale=480:-2[mv];"
         "[bg][bn]overlay=50:365[x1];[x1][mv]overlay=410:375[x2];"
         "[x2][board]overlay=50:500[x3];[x3][wn]overlay=50:1236[x4];"
         "[x4]ass={ass}[v]")


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:05.2f}"


def main(*args):
    tt = args[0] == "--tiktok"
    vdir, t0, t1, title, name = (list(args[1:] if tt else args) + ["1"])[:5]
    vd = Path(vdir)
    sfx = "-tt" if tt else ""
    t0, t1 = sec(t0), sec(t1)
    dur = t1 - t0
    ev = [f"Dialogue: 0,{ass_time(0)},{ass_time(dur)},Titolo,,0,0,0,,{title}",
          f"Dialogue: 0,{ass_time(0)},{ass_time(dur - 3 if tt else dur)},Kanalo,,0,0,0,,"
          + ("Mondĉampioneco 2026 · partio 1" if tt else "ŜAKLUDO · MONDĈAMPIONECO 2026 · PARTIO 1"),
          f"Dialogue: 1,{ass_time(dur - 3)},{ass_time(dur)},Fino,,0,0,0,,"
          + ("La plena analizo — YouTube: ŝakludo" if tt else "La plena analizo — en la kanalo ŝakludo")]
    for a, z, txt in srt_cues(vd / "video/v1.eo.srt"):
        if z > t0 and a < t1:
            ev.append(f"Dialogue: 0,{ass_time(a - t0)},{ass_time(min(z, t1) - t0)},Sub,,0,0,0,,{txt}")
    ass = vd / f"video/short-{name}{sfx}.ass"
    ass.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{STILOJ_TT if tt else STILOJ}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n", encoding="utf-8")
    out = vd / f"video/short-{name}{sfx}.mp4"
    fc = FC_TT.format(ass=ass.name) if tt else ("[0:v]split=5[a][b][c][d][e];"
          "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"      # фон — из самого кадра: цвет совпадает точно
          "[a]crop=990:930:100:130,scale=1080:-2[board];"          # шкала оценки + доска с координатами
          "[b]crop=400:150:1120:150[bn];"                           # чёрные: имя и часы
          "[c]crop=400:150:1120:850[wn];"                           # белые: имя и часы
          "[d]crop=780:200:1120:430,scale=600:-2[mv];"              # ход и оценка Stockfish
          "[bg][bn]overlay=40:330[x1];[x1][mv]overlay=450:335[x2];"
          "[x2][board]overlay=0:500[x3];[x3][wn]overlay=40:1520[x4];"
          f"[x4]ass={ass.name}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.2f}", "-t", f"{dur:.2f}", "-i", "v1.mp4",
                    "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                    "-af", "deesser=i=0.6:m=0.6:f=0.5,volume=2dB," f"afade=t=in:d=0.3,afade=t=out:st={dur - 0.5:.2f}:d=0.5",
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", out.name], check=True, cwd=vd / "video")
    print(f"preta: {out} ({dur:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:])
