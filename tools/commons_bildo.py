"""Foto el Wikimedia Commons por blogafiŝo: elŝuti, malgrandigi al .webp, konservi la atribuon.

    .venv/bin/python -I tools/commons_bildo.py blogo/2026-12-14-semajno-2026-50 \\
        "File:Javokhir Sindarov in 2026 (cropped).jpg" sindarov [--auxtoro "Nomo"]

Rezulto: blogo/<afiŝo>/sindarov.webp kaj ero en blogo/<afiŝo>/bildoj.json (aŭtoro, permesilo, paĝo en Commons,
grandeco). En la teksto: ![Javokhir Sindarov](sindarov.webp "Javokhir Sindarov en 2026") — blogo_site.py
mem aldonas «Foto: aŭtoro · permesilo». Portreto (alta bildo) → 400 px larĝa, alia → 640 px.
Nur liberaj permesiloj (CC BY, CC BY-SA, CC0, publika havaĵo): alie la skripto rifuzas.
"""
import argparse
import html
import io
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

from PIL import Image

UA = "blog-image-fetch/1.0 (curl)"     # sen personaj datumoj (vidu la regulojn de la projekto)
LIBERAJ = re.compile(r"^(CC BY(-SA)? [\d.]+( [a-z]{2})?|CC0|Public domain)$", re.I)


def curl(url):
    r = subprocess.run(["curl", "-sfL", "--retry", "3", "--retry-delay", "5", "-A", UA, url], capture_output=True)
    if r.returncode:
        raise SystemExit(f"curl {r.returncode}: {url}")
    return r.stdout


def teksto(v):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("afisxo", type=Path, help="la dosierujo de la afiŝo: blogo/AAAA-MM-TT-nomo")
    ap.add_argument("titolo", help="«File:…» en Commons")
    ap.add_argument("nomo", help="nomo de la dosiero sen .webp")
    ap.add_argument("--auxtoro", help="mallonga nomo de la aŭtoro, se tiu de Commons estas tro longa")
    arg = ap.parse_args()
    titolo = arg.titolo if arg.titolo.startswith("File:") else "File:" + arg.titolo
    q = urllib.parse.urlencode({"action": "query", "titles": titolo, "prop": "imageinfo", "format": "json",
                                "formatversion": 2, "iiprop": "url|size|extmetadata", "iiurlwidth": 960})
    p = json.loads(curl("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"][0]
    if "imageinfo" not in p:
        raise SystemExit(f"ne trovita en Commons: {titolo}")
    ii = p["imageinfo"][0]
    m = {k: teksto(v.get("value")) for k, v in ii["extmetadata"].items()}
    permesilo = m.get("LicenseShortName", "")
    if not LIBERAJ.match(permesilo):
        raise SystemExit(f"permesilo {permesilo!r} ne estas libera aŭ nekonata — elektu alian bildon")
    auxtoro = arg.auxtoro or m.get("Artist", "")
    if not auxtoro:
        raise SystemExit("Commons ne donas aŭtoron: donu --auxtoro")
    im = Image.open(io.BytesIO(curl(ii.get("thumburl") or ii["url"]))).convert("RGB")
    larg = 400 if im.height > im.width else 640   # «thumb» 190/280 px → 2× por retina
    if im.width > larg:
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    arg.afisxo.mkdir(parents=True, exist_ok=True)
    dosiero = f"{arg.nomo}.webp"
    im.save(arg.afisxo / dosiero, "WEBP", quality=80, method=6)
    jp = arg.afisxo / "bildoj.json"
    bildoj = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
    bildoj[dosiero] = {"commons": titolo, "pagxo": ii["descriptionurl"], "auxtoro": auxtoro,
                       "permesilo": permesilo, "permesilo_url": m.get("LicenseUrl", ""),
                       "largxo": im.width, "alto": im.height}
    jp.write_text(json.dumps(bildoj, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{arg.afisxo / dosiero}: {im.width}×{im.height}, {(arg.afisxo / dosiero).stat().st_size // 1024} KiB, "
          f"{auxtoro} · {permesilo}", file=sys.stderr)


if __name__ == "__main__":
    main()
