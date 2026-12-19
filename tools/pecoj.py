"""pecoj.txt (куски для записи) и pecoj.html (их же для чтения с экрана) из skripto-legado.txt ролика.

Запуск из корня проекта (после tools/legado.py):  python3 -I tools/pecoj.py videos/01-partio-1
Кусок = абзац сценария, номер «раздел.абзац» (0.1, 0.2, 1.1 …), рядом примерная длина (1,7 слова в секунду,
как в ролике 0). Формат тот же, что у videos/00-antaurigardo/pecoj.txt: его читают match_takes.py, frazoj.py, subtekstoj.py.
"""
import html
import re
import sys
from pathlib import Path

WPS = 1.7


def main(video_dir):
    d = Path(video_dir)
    lines = (d / "skripto-legado.txt").read_text(encoding="utf-8").splitlines()
    out = [f"Pecoj por registrado — {d.name}. Dosiernomo: <peco>-<preno>.wav, ekz. 1.3-a.wav, 1.3-b.wav", "", ""]
    hp = []
    sec, k, total = None, 0, 0
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        m = re.match(r"^(\d+)\. (.+)$", s)
        if m and m.group(2) == m.group(2).upper() and re.search(r"[^\W\d_]", m.group(2)):   # «4. FINĚK …» — ankaŭ ne-esperantaj literoj
            sec, k = m.group(1), 0
            if len(out) > 3:
                out.append("")
            out.append(s)
            hp.append(f"<h2>{html.escape(s)}</h2>")
            continue
        k += 1
        n = len(s.split())
        total += n
        out += [f"[{sec}.{k}]  ~{round(n / WPS)} s", s]
        hp.append(f'<p><span class="n">{sec}.{k}</span> {html.escape(s)}</p>')
    (d / "pecoj.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    page = ('<!doctype html><html lang="eo"><head><meta charset="utf-8"><title>Pecoj — ' + html.escape(d.name) +
            '</title><style>body{background:#101613;color:#eef2ef;font:26px/1.6 "Noto Sans",sans-serif;margin:0}'
            'main{max-width:960px;margin:0 auto;padding:30px 24px 120px}h2{color:#23a55a;font-size:24px;margin-top:44px}'
            'p{margin:18px 0}.n{display:inline-block;min-width:3.2em;color:#e8a33a;font-weight:700;font-size:20px}'
            '.top{color:#8fa397;font-size:17px}</style></head><body><main>'
            f'<p class="top">Unu peco — unu dosiero aŭ unu bloko kun paŭzo antaŭ kaj post. Ripetu la pecon, se vi eraris. '
            f'Ĉ. {total / WPS / 60:.0f} min da parolado.</p>\n' + "\n".join(hp) + "\n</main></body></html>\n")
    (d / "pecoj.html").write_text(page, encoding="utf-8")
    print(f"preta: {d / 'pecoj.txt'}, {d / 'pecoj.html'} — {sum(1 for x in out if x.startswith('['))} pecoj, "
          f"{total} vortoj ≈ {total / WPS / 60:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1])
