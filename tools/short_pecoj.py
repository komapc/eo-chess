"""YouTube Short (1080×1920) из нескольких кусков готового ролика (раскладка кадра роликов 5–6).

Запуск:
    .venv/bin/python -I tools/short_pecoj.py <video_dir> <ролик> <имя> "<заголовок>" <кусок> [<кусок> …]
    кусок = «от-до:вид», вид: tabulo — доска крупно + правая панель (имена/часы, фото, значки) под ней;
                              karto — весь кадр целиком (полноэкранные карточки);
                              bildo=<png> — вместо кадра картинка 1920×1080 из <video_dir> (напр. bildoj/06-historio.png),
                              звук — из того же отрезка ролика (когда нужная карточка в ролике ещё не на экране).
Пример:
    .venv/bin/python -I tools/short_pecoj.py videos/06-partio-6 v6-rapida ofero "Turo kontraŭ ĉevalo — kaj kio nun?" \\
        3:03.2-3:30.5:tabulo 10:26.9-11:08.0:karto 12:18.4-12:28.0:karto
Ключ --rapido=1.1 (первым аргументом) ускоряет весь шорт: картинка setpts, звук atempo (голос не выше).
Читает video/<ролик>.mp4 и video/<ролик>.eo.srt; пишет video/short-<имя>.mp4 (+ .ass с титрами).
Поля в титрах — нотацией («fo tri» → «f3»), как на сайте (tekstoj_site.kampoj).
Кадр 1920×1080: шкала оценки + доска — x 95…1065, y 150…1050; правая панель — x 1100…1900, y 150…1050.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from short import ass_time, sec, srt_cues  # noqa: E402
from tekstoj_site import kampoj  # noqa: E402

FONT = "Noto Sans"
FADE = 0.15  # с — мягкие стыки звука между кусками

VIDOJ = {
    # доска 970×900 → 1080 в ширину (y 200…1202), панель 800×900 → 0.6 (480×540) по центру под доской
    "tabulo": ("[0:v]split=3[a][b][e];"
               "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"
               "[a]crop=970:900:95:150,scale=1080:-2[board];"
               "[b]crop=800:900:1100:150,scale=480:-2[pan];"
               "[bg][board]overlay=0:200[x1];[x1][pan]overlay=300:1215,setsar=1[v]"),
    # весь кадр без верхней зелёной полосы → 1080 в ширину, по центру экрана
    "karto": ("[0:v]split=2[a][e];"
              "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"
              "[a]crop=1880:1040:20:30,scale=1080:-2[k];"
              "[bg][k]overlay=0:560,setsar=1[v]"),
}


def main(*args):
    r = 1.0
    if args[0].startswith("--rapido="):
        r, args = float(args[0].split("=", 1)[1]), args[1:]
    vdir, rolo, nomo, titolo, *pecoj = args
    vd = Path(vdir) / "video"
    cues = srt_cues(vd / f"{rolo}.eo.srt")
    ev, dosieroj, t = [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        for i, p in enumerate(pecoj):
            span, vido = p.rsplit(":", 1)
            t0, t1 = (sec(x) for x in span.split("-"))
            dur = t1 - t0
            for a, z, txt in cues:
                if z > t0 and a < t1:
                    ev.append(f"Dialogue: 0,{ass_time((t + max(a, t0) - t0) / r)},{ass_time((t + min(z, t1) - t0) / r)},"
                              f"Sub,,0,0,0,,{kampoj(txt)}")
            out = Path(tmp) / f"p{i}.mp4"
            if vido.startswith("bildo="):   # картинка вместо кадра: вход 1 = png, звук — из ролика (вход 0)
                eniro = ["-loop", "1", "-framerate", "30", "-t", f"{dur:.2f}", "-i", str(Path(vdir) / vido[6:])]
                fc = VIDOJ["karto"].replace("[0:v]", "[1:v]")
            else:
                eniro, fc = [], VIDOJ[vido]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.2f}", "-t", f"{dur:.2f}",
                            "-i", str(vd / f"{rolo}.mp4"), *eniro, "-filter_complex", fc,
                            "-map", "[v]", "-map", "0:a", "-shortest",
                            "-af", f"afade=t=in:d={FADE},afade=t=out:st={dur - FADE:.2f}:d={FADE}",
                            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", str(out)], check=True)
            dosieroj.append(out)
            t += dur
        t /= r
        ev = [f"Dialogue: 0,{ass_time(0)},{ass_time(t)},Titolo,,0,0,0,,{titolo}",
              f"Dialogue: 0,{ass_time(0)},{ass_time(t)},Kanalo,,0,0,0,,ŜAKLUDO · MONDĈAMPIONECO 2026"] + ev
        ass = vd / f"short-{nomo}.ass"
        ass.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,2,60,60,40,1
Style: Titolo,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,95,1
Style: Kanalo,{FONT},32,&H0062BF3A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n", encoding="utf-8")
        lst = Path(tmp) / "pecoj.txt"
        lst.write_text("".join(f"file '{d}'\n" for d in dosieroj))
        out = vd / f"short-{nomo}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", f"setpts=PTS/{r},ass={ass.name}", "-af", f"atempo={r}",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "160k", out.name], check=True, cwd=vd)
    print(f"preta: {out} ({t:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:])
