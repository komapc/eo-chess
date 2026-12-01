"""Снимки разделов страницы сайта для роликов (вертикальный кадр шириной 1080 px).

Запуск:
    .venv/bin/python -I tools/retejo_bildoj.py <страница> <выход_dir> [ширина_css]
    страница — путь в site/public, напр. mallongaj (берётся mallongaj/index.html)
Для каждого <section aria-labelledby="h-…"> пишет <выход_dir>/retejo-<id без h->.png,
и «supro» — шапку страницы (заголовок + вступление). Те же CSS, что на сайте; без счётчиков и cookie-скрипта.
Ширина по умолчанию 600 css px × масштаб 1080/600 = 1080 px; пустой фон снизу обрезается.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

RADIK = Path(__file__).resolve().parent.parent
PUB = RADIK / "site" / "public"


def main(pagxo, eligo, larĝo="600"):
    larĝo = int(larĝo)
    skalo = 1080 / larĝo
    html = (PUB / pagxo / "index.html").read_text(encoding="utf-8")
    html = re.sub(r'<script[^>]*consent\.js[^>]*></script>', "", html).replace('href="/style.css"', 'href="style.css"')
    sekcioj = re.findall(r'<section[^>]*aria-labelledby="h-([\w-]+)"', html)
    out = Path(eligo)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(PUB / "style.css", tmp)
        for nomo in ["supro"] + sekcioj:
            if nomo == "supro":   # только шапка, без меню
                kasxi = "section, footer, .nav { display: none !important; }"
            else:                 # только один раздел
                kasxi = (f"header.top, footer, section:not([aria-labelledby='h-{nomo}']) {{ display: none !important; }}"
                         f" section[aria-labelledby='h-{nomo}'] {{ margin-top: 0 !important; }}")
            p = Path(tmp) / f"{nomo}.html"
            p.write_text(html.replace("</head>", f"<style>{kasxi} .scroll {{ overflow: visible !important; }}</style></head>"),
                         encoding="utf-8")
            png = out / f"retejo-{nomo}.png"
            subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--force-device-scale-factor={skalo}", f"--window-size={larĝo},3000",
                            f"--screenshot={png}", p.as_uri()], check=True, capture_output=True)
            im = Image.open(png).convert("RGB")
            fono = Image.new("RGB", im.size, im.getpixel((im.width - 1, im.height - 1)))
            bbox = ImageChops.difference(im, fono).getbbox()
            if bbox:
                im = im.crop((0, 0, im.width, min(im.height, bbox[3] + int(24 * skalo))))
            im.save(png)
            print(png, im.size)


if __name__ == "__main__":
    main(*sys.argv[1:])
