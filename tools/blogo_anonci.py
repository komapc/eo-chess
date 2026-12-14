#!/usr/bin/env python3
"""Anoncas novajn afiŝojn de la blogo ekster la retejo.

Legas la VIVAN fluon https://eo.chess.lipu.dev/blogo/atom.xml (do nur jam deplojitajn afiŝojn),
kontrolas, ke la paĝo respondas per 200, kaj:

  * Mastodon (esperanto.masto.host, la konto de la blogo): afiŝas mesaĝon kun titolo, priskribo,
    ligilo kaj kradvortoj; la ligilon Mastodon mem montras kun la bildo og.png;
  * YouTube (afiŝoj de la kanalo ŝakludo): API por ili ne ekzistas — la skripto nur presas la
    tekston kaj la vojon al la bildo; afiŝas oni mane (aŭ Claude per Chrome post «da»).

Kio jam estas anoncita, estas en blogo/anoncitaj.json (en la deponejo), do ripeta lanĉo
nenion duobligas. Sen --afisxi la skripto nur montras, kion ĝi farus.

La ĵetono de Mastodon (nur la rajto write:statuses) loĝas ekster la deponejo:
~/keys/mastodon-sxakludo.token (aŭ $MASTODON_JXETONO kun alia vojo).

  .venv/bin/python -I tools/blogo_anonci.py              # montri
  .venv/bin/python -I tools/blogo_anonci.py --afisxi     # afiŝi en Mastodon
  .venv/bin/python -I tools/blogo_anonci.py --youtube    # teksto por la jutuba afiŝo
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RADIKO = Path(__file__).resolve().parent.parent
STATO = RADIKO / "blogo" / "anoncitaj.json"
FLUO = "https://eo.chess.lipu.dev/blogo/atom.xml"
MASTODON = "https://esperanto.masto.host"
JXETONO = Path(os.environ.get("MASTODON_JXETONO", Path.home() / "keys" / "mastodon-sxakludo.token"))
KRADVORTOJ = "#Esperanto #ŝako #chess"
ATOM = "{http://www.w3.org/2005/Atom}"
UA = "eo-chess-blogo/1.0 (+https://eo.chess.lipu.dev/blogo/)"
LIMO = 500  # signoj en unu mesaĝo de esperanto.masto.host


def preni(url, datumoj=None, kapoj=None):
    peto = urllib.request.Request(url, data=datumoj, headers={"User-Agent": UA, **(kapoj or {})})
    with urllib.request.urlopen(peto, timeout=30) as r:
        return r.status, r.read()


def afisxoj(fluo):
    try:
        _, korpo = preni(fluo)
    except urllib.error.HTTPError as e:
        sys.exit(f"{fluo}: HTTP {e.code} — ĉu la blogo jam havas publikigitan afiŝon?")
    radiko = ET.fromstring(korpo)
    for e in radiko.findall(f"{ATOM}entry"):
        yield {
            "titolo": e.findtext(f"{ATOM}title").strip(),
            "priskribo": e.findtext(f"{ATOM}summary").strip(),
            "url": e.find(f"{ATOM}link").get("href"),
            "dato": e.findtext(f"{ATOM}published")[:10],
        }


def vivas(url):
    try:
        return preni(url)[0] == 200
    except urllib.error.URLError:
        return False


def mastodon_teksto(a):
    t = f"{a['titolo']}\n\n{a['priskribo']}\n\n{a['url']}\n\n{KRADVORTOJ}"
    if len(t) > LIMO:  # Mastodon kalkulas ligilon kiel 23 signojn, sed ni ne riskas
        sys.exit(f"tro longa mesaĝo ({len(t)} > {LIMO}): mallongigu la priskribon de {a['url']}")
    return t


def youtube_teksto(a):
    vojo = urllib.parse.urlparse(a["url"]).path  # /blogo/nomo/
    bildo = RADIKO / "site" / "public" / vojo.strip("/") / "og.png"
    return f"Nova afiŝo en la blogo: {a['titolo']}\n\n{a['priskribo']}\n\nLegu: {a['url']}", bildo


def afisxi_mastodon(teksto, url):
    if not JXETONO.is_file():
        sys.exit(f"mankas la ĵetono {JXETONO} (Mastodon → Preferoj → Disvolvado, nur write:statuses)")
    jxetono = JXETONO.read_text().strip()
    datumoj = urllib.parse.urlencode({"status": teksto, "language": "eo", "visibility": "public"}).encode()
    _, korpo = preni(f"{MASTODON}/api/v1/statuses", datumoj, {
        "Authorization": f"Bearer {jxetono}",
        # la sama ŝlosilo por la sama afiŝo: se la reto rompiĝas kaj ni reprovas, Mastodon ne duobligas
        "Idempotency-Key": hashlib.sha256(url.encode()).hexdigest(),
    })
    return json.loads(korpo)["url"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--afisxi", action="store_true", help="vere afiŝi en Mastodon (sen ĝi: nur montri)")
    ap.add_argument("--youtube", action="store_true", help="presi la tekston por la jutuba afiŝo de la plej nova")
    ap.add_argument("--fluo", default=FLUO, help="alia fluo, nur por provi sen --afisxi")
    arg = ap.parse_args()

    stato = json.loads(STATO.read_text()) if STATO.is_file() else {"mastodon": {}}
    if arg.afisxi and arg.fluo != FLUO:
        sys.exit("--afisxi nur kun la vera fluo")
    cxiuj = sorted(afisxoj(arg.fluo), key=lambda a: a["dato"])
    if not cxiuj:
        sys.exit("la fluo estas malplena")

    if arg.youtube:
        teksto, bildo = youtube_teksto(cxiuj[-1])
        print(teksto)
        print(f"\n[bildo: {bildo}{'' if bildo.is_file() else ' — MANKAS'}]")
        return

    novaj = [a for a in cxiuj if a["url"] not in stato["mastodon"]]
    if not novaj:
        print("nenio nova por Mastodon")
        return
    for a in novaj:
        teksto = mastodon_teksto(a)
        if not vivas(a["url"]):
            if arg.afisxi:
                sys.exit(f"{a['url']} ne respondas per 200 — ĉu deplojita?")
            print(f"(atentu: {a['url']} ankoraŭ ne respondas per 200)")
        if not arg.afisxi:
            print(f"--- Mastodon (ne afiŝita; aldonu --afisxi) ---\n{teksto}\n")
            continue
        stato["mastodon"][a["url"]] = afisxi_mastodon(teksto, a["url"])
        STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=2) + "\n")
        print(f"Mastodon: {stato['mastodon'][a['url']]}")


if __name__ == "__main__":
    main()
