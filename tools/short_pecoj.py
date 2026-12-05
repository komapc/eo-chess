"""YouTube Short (1080×1920) из нескольких кусков готового ролика (раскладка кадра роликов 5–6).

Запуск:
    .venv/bin/python -I tools/short_pecoj.py <video_dir> <ролик> <имя> "<заголовок>" <кусок> [<кусок> …]
    кусок = «от-до:вид», вид: tabulo — доска крупно + правая панель (имена/часы, фото, значки) под ней;
                              karto — весь кадр целиком (полноэкранные карточки);
                              bildo=<png> — вместо кадра картинка 1920×1080 из <video_dir> (напр. bildoj/06-historio.png),
                              звук — из того же отрезка ролика (когда нужная карточка в ролике ещё не на экране);
                              kropoj=x,y,w,h[,W]/… — куски кадра стопкой сверху вниз (широкая карточка → столбик),
                              W — ширина на экране (по умолч. 920: x 20…940, левее кнопок TikTok), титры под стопкой;
                              kropoj=…@<png> — те же куски из картинки 1920×1080 (как bildo=).
Пример:
    .venv/bin/python -I tools/short_pecoj.py videos/06-partio-6 v6-rapida ofero "Turo kontraŭ ĉevalo — kaj kio nun?" \\
        3:03.2-3:30.5:tabulo 10:26.9-11:08.0:karto 12:18.4-12:28.0:karto
Ключ --rapido=1.1 (первым аргументом) ускоряет весь шорт: картинка setpts, звук atempo (голос не выше).
Ключ --tiktok="<строка о партии>" — раскладка в безопасной зоне TikTok (сверху ~200 — вкладки «Following / For You», снизу ~300 — подпись, справа ~140 px от y≈1000 — кнопки):
строка о партии над заголовком, доска крупно, панель и титры под ней → video/short-<имя>-tt.mp4.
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

VIDOJ_TT = {
    # Зоны TikTok (по превью Studio): сверху ~200 px вкладки, снизу ~300 px подпись поста, справа кнопки от y≈1000.
    # доска 970×900 → 930 (863 в высоту, x 10…940, y 340…1203); панель → 350×394 слева внизу (y 1210…1604),
    # титры — справа от панели (стиль SubT)
    "tabulo": ("[0:v]split=3[a][b][e];"
               "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"
               "[a]crop=970:900:95:150,scale=930:-2[board];"
               "[b]crop=800:900:1100:150,scale=350:-2[pan];"
               "[bg][board]overlay=10:340[x1];[x1][pan]overlay=20:1210,setsar=1[v]"),
    # карточка на всю ширину (1080×598, y 370…968 — выше кнопок), титры под ней (стиль SubK)
    "karto": ("[0:v]split=2[a][e];"
              "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[bg];"
              "[a]crop=1880:1040:20:30,scale=1080:-2[k];"
              "[bg][k]overlay=0:370,setsar=1[v]"),
}
POZ_TT = {"tabulo": ("SubT", r"{\an5\pos(660,1407)}"), "karto": ("SubK", r"{\an5\pos(490,1150)}")}


def kropoj(spec, eniro="[0:v]"):
    """Куски кадра «x,y,w,h[,W]/…» стопкой с y=345 → (filter_complex, низ стопки)."""
    kk = [[int(v) for v in s.split(",")] for s in spec.split("/")]
    fc = [eniro + f"split={len(kk) + 1}" + "".join(f"[k{i}]" for i in range(len(kk))) + "[e]",
          "[e]crop=20:20:0:300,scale=1080:1920,setsar=1[o0]"]
    y = 345
    for i, (x0, y0, w, h, *W) in enumerate(kk):
        W = W[0] if W else 920
        H = round(h * W / w / 2) * 2
        fc += [f"[k{i}]crop={w}:{h}:{x0}:{y0},scale={W}:{H}[c{i}]", f"[o{i}][c{i}]overlay=20:{y}[o{i + 1}]"]
        y += H + 20
    return ";".join(fc)[:-len(f"[o{len(kk)}]")] + ",setsar=1[v]", y - 20


SONO = "deesser=i=0.6:m=0.6:f=0.5,volume=2dB"  # голос резкий на «ŝ/s/ĉ»: −9 дБ выше 4 кГц (замер 5.12.2026)
STILOJ = f"""Style: Sub,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,2,60,60,40,1
Style: Titolo,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,95,1
Style: Kanalo,{FONT},32,&H0062BF3A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,50,40,1"""
STILOJ_TT = f"""Style: SubT,{FONT},48,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,5,390,150,0,1
Style: SubK,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,10,0,5,60,160,0,1
Style: Titolo,{FONT},52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,170,265,1
Style: Kanalo,{FONT},40,&H0062BF3A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,50,170,210,1"""


def main(*args):
    r, tt = 1.0, None
    while args[0].startswith("--"):
        k, _, v = args[0][2:].partition("=")
        if k == "rapido":
            r = float(v)
        elif k == "tiktok":
            tt = v
        else:
            sys.exit(f"nekonata ŝlosilo: {args[0]}")
        args = args[1:]
    vidoj, sfx = (VIDOJ_TT, "-tt") if tt else (VIDOJ, "")
    vdir, rolo, nomo, titolo, *pecoj = args
    vd = Path(vdir) / "video"
    cues = srt_cues(vd / f"{rolo}.eo.srt")
    ev, dosieroj, t = [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        for i, p in enumerate(pecoj):
            span, vido = p.rsplit(":", 1)
            t0, t1 = (sec(x) for x in span.split("-"))
            dur = t1 - t0
            eniro, malsupro = [], None
            if vido.startswith("bildo="):   # картинка вместо кадра: вход 1 = png, звук — из ролика (вход 0)
                eniro = ["-loop", "1", "-framerate", "30", "-t", f"{dur:.2f}", "-i", str(Path(vdir) / vido[6:])]
                fc = vidoj["karto"].replace("[0:v]", "[1:v]")
            elif vido.startswith("kropoj="):
                spec, _, bildo = vido[7:].partition("@")
                if bildo:
                    eniro = ["-loop", "1", "-framerate", "30", "-t", f"{dur:.2f}", "-i", str(Path(vdir) / bildo)]
                fc, malsupro = kropoj(spec, "[1:v]" if bildo else "[0:v]")
            else:
                fc = vidoj[vido]
            if not tt:
                stil, poz = "Sub", ""
            elif malsupro:
                stil, poz = "SubK", rf"{{\an5\pos(480,{min(malsupro + 95, 1470)})}}"
            else:
                stil, poz = POZ_TT["tabulo" if vido == "tabulo" else "karto"]
            for a, z, txt in cues:
                if min(z, t1) - max(a, t0) > 0.15:   # без титров-вспышек на стыках кусков
                    ev.append(f"Dialogue: 0,{ass_time((t + max(a, t0) - t0) / r)},{ass_time((t + min(z, t1) - t0) / r)},"
                              f"{stil},,0,0,0,,{poz}{kampoj(txt)}")
            out = Path(tmp) / f"p{i}.mp4"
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
              f"Dialogue: 0,{ass_time(0)},{ass_time(t)},Kanalo,,0,0,0,,{tt or 'ŜAKLUDO · MONDĈAMPIONECO 2026'}"] + ev
        ass = vd / f"short-{nomo}{sfx}.ass"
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
        lst = Path(tmp) / "pecoj.txt"
        lst.write_text("".join(f"file '{d}'\n" for d in dosieroj))
        out = vd / f"short-{nomo}{sfx}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", f"setpts=PTS/{r},ass={ass.name}", "-af", f"{SONO},atempo={r}",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "160k", out.name], check=True, cwd=vd)
    print(f"preta: {out} ({t:.1f} s)")


if __name__ == "__main__":
    main(*sys.argv[1:])
