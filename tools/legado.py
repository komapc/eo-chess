"""Собирает skripto-legado.txt (чистый текст для чтения) из skripto.md ролика.

Запуск из корня проекта:  python3 -I tools/legado.py videos/00-antaurigardo
Берутся только произносимые строки: без заголовков «#», подсказок [EKRANO: …], *RU: …*,
цитат «>», списков и раздела «### ⚠ Kontrolendaj punktoj»; метки ⚠ и ✂ убираются.
Разделы пишутся как «N. ZAGOLOVOK». Печатает число слов по разделам.
"""
import re
import sys
from pathlib import Path


def main(video_dir):
    d = Path(video_dir)
    md = (d / "skripto.md").read_text(encoding="utf-8").split("\n### ⚠")[0]
    out, counts, cur = [], [], None
    for line in md.splitlines():
        l = line.strip()
        m = re.match(r"^## (\d+)\. (.+?)(?:\s+\(~[^)]*\))?$", l)
        if m:
            if out:
                out.append("")
            out.append(f"{m.group(1)}. {m.group(2).upper()}")
            cur = [m.group(2), 0]
            counts.append(cur)
            continue
        if not l or l.startswith(("#", "[", "*", ">", "---", "-")) or cur is None:
            continue
        l = re.sub(r"\s*⚠", "", l).replace("✂", "").strip()
        l = re.sub(r"\s{2,}", " ", l)
        out.append(l)
        cur[1] += len(l.split())
    (d / "skripto-legado.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    total = sum(c for _, c in counts)
    print(f"{d / 'skripto-legado.txt'}: {total} vortoj ≈ {total / 125:.1f} min")
    for title, c in counts:
        print(f"  {c:4d}  {title}")


if __name__ == "__main__":
    main(sys.argv[1])
