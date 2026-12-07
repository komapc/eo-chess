"""Одна запись на несколько клипов → по файлу на клип: раздел сценария N (куски N.1, N.2, …) = клип.

Запуск из корня проекта (после tools/sono/v_build.sh <dir> <проект.aup4> <prefikso>):
    python3 -I tools/sono/dividi.py videos/10-partio-10/mallongaj mallongaj 1=sola 2=nulo 3=kvalito 4=damoj 5=kaptilo
Читает sono/<prefikso>-provo.wav и sono/<prefikso>-pecoj-tempoj.txt; пишет sono/<nomo>.wav и
sono/<nomo>-pecoj-tempoj.txt (время от начала клипа) — их читают tools/tt_tabulo.py и tools/tt_pesilo.py.
Граница — за 0,25 с до первого куска раздела (и следующего раздела).
"""
import subprocess
import sys
from pathlib import Path

ANTAUX = 0.25


def sec(ts):
    m, s = ts.split(":")
    return int(m) * 60 + float(s)


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main(args):
    d, pref = Path(args[0]) / "sono", args[1]
    mapo = dict(a.split("=") for a in args[2:])
    rows = []
    for ln in (d / f"{pref}-pecoj-tempoj.txt").read_text(encoding="utf-8").splitlines():
        if "\t" in ln:
            ts, pid = ln.split("\t")[:2]
            if " " not in pid.strip():               # «6.8 (gluo inter du prenoj)» — склейка, не начало куска
                rows.append((sec(ts), pid.strip()))
    wav = d / f"{pref}-provo.wav"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(wav)], capture_output=True, text=True).stdout)
    firsts = {}
    for t, pid in rows:
        firsts.setdefault(pid.split(".")[0], t)
    order = sorted(firsts, key=firsts.get)
    for k, sek in enumerate(order):
        if sek not in mapo:
            continue
        t0 = max(0.0, firsts[sek] - ANTAUX)
        t1 = firsts[order[k + 1]] - ANTAUX if k + 1 < len(order) else dur
        nomo = mapo[sek]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}",
                        "-c:a", "pcm_s16le", str(d / f"{nomo}.wav")], check=True)
        lines = [f"{mmss(t - t0)}\t{pid}" for t, pid in rows if pid.split(".")[0] == sek]
        (d / f"{nomo}-pecoj-tempoj.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{nomo}: {t1 - t0:.1f} s, {len(lines)} pecoj")


if __name__ == "__main__":
    main(sys.argv[1:])
