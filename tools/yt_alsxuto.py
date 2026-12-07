#!/usr/bin/env python3
"""YouTube: заполнить ролик, загруженный в Studio, по youtube.md — название, описание, теги, переводы,
дата записи, «не для детей», субтитры, превью, плейлист.

Сам mp4 загружает автор в Studio. Раньше ролики, загруженные через API (videos.insert) из непроверенного
проекта, становились «Locked as private». Сейчас документация (quota_and_compliance_audits, обновлена 23.11.2026)
говорит обратное: «Videos uploaded with the videos.insert method from unverified API projects aren't restricted to
private viewing mode» (лимит — 100 загрузок в день); справка YouTube (answer/7300965) всё ещё упоминает блокировку
за загрузку «unverified third party API service». Проверено 7.12.2026: пять шортов, загруженных --alsxuti,
не заблокированы (Studio: «No notices», доступны Unlisted/Public). Статус приватности скрипт не трогает (Publish нажимает автор);
конечную заставку и карточки (i) в API не задать — они в Studio вручную.

  .venv/bin/python -I tools/yt_alsxuto.py videos/05-partio-5 v5-rapida              # только показать
  .venv/bin/python -I tools/yt_alsxuto.py videos/05-partio-5 v5-rapida --video ID   # показать для этого ролика
  .venv/bin/python -I tools/yt_alsxuto.py videos/05-partio-5 v5-rapida --video ID --fari
  … --alsxuti video/x.mp4 --fari (без --video): загрузить через API приватным и сразу заполнить
  … --short: шорт (тексты — <dir>/youtube-<nomo>.md, если есть, иначе youtube.md) — тексты, переводы, дата, «не для детей», превью если есть bildoj/miniaturo.png (без srt и плейлиста;
  «Angla titolo/priskribo» и «Ludlisto» в youtube.md не обязательны)

OAuth-клиент (Desktop app): самый новый ~/keys/client_secret_*.json не из проекта daatan
(или $YT_KLIENTO); токен — ~/keys/yt-token-sxakludo.json. При первом запуске откроется вход Google:
выбрать канал Ŝakludo.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image

KEYS = Path.home() / "keys"
TOKEN = KEYS / "yt-token-sxakludo.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
STATUS = ("privacyStatus", "publishAt", "embeddable", "license", "publicStatsViewable", "containsSyntheticMedia")


def kliento():
    if os.environ.get("YT_KLIENTO"):
        return Path(os.environ["YT_KLIENTO"])
    for p in sorted(KEYS.glob("client_secret_*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        d = json.loads(p.read_text())
        if "installed" in d and d["installed"].get("project_id") != "daatan":
            return p
    sys.exit("mankas ~/keys/client_secret_*.json (Desktop app, ne el la projekto daatan)")


def servo():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:                  # в режиме «Testing» refresh-токен живёт 7 дней
                creds = None
        if not creds or not creds.valid:
            creds = InstalledAppFlow.from_client_secrets_file(str(kliento()), SCOPES).run_local_server(port=0)
        TOKEN.write_text(creds.to_json())
        TOKEN.chmod(0o600)
    return build("youtube", "v3", credentials=creds)


def sekcio(md, nomo, nepra=True):
    m = re.search(r"^## " + re.escape(nomo) + r"\n(.*?)(?=^## |^<!-- |\Z)", md, re.S | re.M)
    if not m:
        if not nepra:
            return None
        sys.exit(f"youtube.md: mankas «## {nomo}»")
    return "\n".join(l for l in m.group(1).splitlines() if not l.startswith(">")).strip()


def legi(d, short=False, nomo=None):
    f = d / f"youtube-{nomo}.md"                 # несколько шортов в одной папке: youtube-<nomo>.md
    md = (f if nomo and f.exists() else d / "youtube.md").read_text(encoding="utf-8")
    en = sekcio(md, "Angla titolo", not short)
    loc = {"en": {"title": en.splitlines()[0], "description": sekcio(md, "Angla priskribo")}} if en else {}
    for lg, tit, pri in re.findall(r"^### (\w+) — .*?\nTitolo:\n```\n(.*?)\n```\nPriskribo:\n```\n(.*?)\n```", md, re.S | re.M):
        loc[lg] = {"title": tit, "description": pri}
    r = {"titolo": sekcio(md, "Titolo (≤100 signoj)").splitlines()[0],
         "priskribo": sekcio(md, "Priskribo"),
         "etikedoj": [t.strip() for t in sekcio(md, "Etikedoj (tags)").split("\n\n")[0].split(",") if t.strip()],
         "ludlisto": None if short else sekcio(md, "Ludlisto").splitlines()[0],
         "loc": loc}
    for nomo, t, p in [("eo", r["titolo"], r["priskribo"])] + [(k, v["title"], v["description"]) for k, v in loc.items()]:
        if len(t) > 100 or len(p) > 5000 or re.search(r"[<>]", t + p):
            sys.exit(f"{nomo}: titolo {len(t)}/100, priskribo {len(p)}/5000 aŭ < >")
    return r


def registrodato(d):
    """День записи звука — по времени файлов sono/klipoj/ (правило 25 в videos/README.md)."""
    kl = d / "sono/klipoj"                       # шорт без своих дублей (pesilo) — по его wav в sono/
    fs = kl.iterdir() if kl.exists() else (d / "sono").glob("*.wav")
    ds = collections.Counter(datetime.date.fromtimestamp(p.stat().st_mtime) for p in fs)
    return ds.most_common(1)[0][0].isoformat() + "T00:00:00Z"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("nomo", help="ekz. v5-rapida → video/v5-rapida.eo.srt, .en.srt")
    ap.add_argument("--video", help="ID de la video en YouTube")
    ap.add_argument("--fari", action="store_true", help="vere ŝanĝi (sen ĝi — nur montri)")
    ap.add_argument("--short", action="store_true", help="shorto: sen miniaturo, subtekstoj kaj ludlisto")
    ap.add_argument("--alsxuti", help="mp4: alŝuti per API kiel privata (videos.insert), poste plenigi kiel kutime")
    a = ap.parse_args()
    d = Path(a.dir)
    r = legi(d, a.short, a.nomo)
    srt = {} if a.short else {lg: d / "video" / f"{a.nomo}.{lg}.srt" for lg in ("eo", "en")}
    bildo = d / "bildoj/miniaturo.png"
    if a.short and not (bildo.exists() and Image.open(bildo).height > Image.open(bildo).width):
        bildo = None                             # шорту — только вертикальное превью (не превью длинного ролика)
    for p in [*srt.values(), *([bildo] if bildo else [])]:
        if not p.exists():
            sys.exit(f"mankas {p}")
    dato = registrodato(d)
    print(f"titolo ({len(r['titolo'])}): {r['titolo']}")
    print(f"priskribo: {len(r['priskribo'])} signoj; etikedoj: {len(r['etikedoj'])}; "
          f"tradukoj: {', '.join(r['loc'])}; registrodato: {dato[:10]}")
    print(f"subtekstoj: {', '.join(str(p) for p in srt.values())}; miniaturo: {bildo}; ludlisto: {r['ludlisto']}")

    yt = servo()
    ch = yt.channels().list(part="snippet,contentDetails", mine=True).execute()["items"][0]
    print(f"kanalo: {ch['snippet']['title']} ({ch['id']})")
    if a.alsxuti and a.fari and not a.video:
        from googleapiclient.http import MediaFileUpload
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        last = yt.playlistItems().list(part="snippet", playlistId=up, maxResults=1).execute()["items"]
        kat = yt.videos().list(part="snippet", id=last[0]["snippet"]["resourceId"]["videoId"]).execute()[
            "items"][0]["snippet"]["categoryId"] if last else "27"
        req = yt.videos().insert(part="snippet,status,localizations,recordingDetails", body={
            "snippet": {"title": r["titolo"], "description": r["priskribo"], "tags": r["etikedoj"],
                        "categoryId": kat, "defaultLanguage": "eo", "defaultAudioLanguage": "eo"},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False},
            "localizations": r["loc"], "recordingDetails": {"recordingDate": dato}},
            media_body=MediaFileUpload(a.alsxuti, mimetype="video/mp4", chunksize=-1, resumable=True))
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        a.video = resp["id"]
        print(f"✓ alŝutita privata: {a.video} · {resp['status'].get('uploadStatus')} · {resp['status'].get('privacyStatus')}")
    if not a.video:
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        items = yt.playlistItems().list(part="snippet,status", playlistId=up, maxResults=5).execute()["items"]
        print("la lastaj alŝutoj (elektu kaj donu --video ID):")
        for it in items:
            print(f"  {it['snippet']['resourceId']['videoId']}  {it['status']['privacyStatus']:9}  {it['snippet']['title']}")
        return
    v = yt.videos().list(part="snippet,status,recordingDetails", id=a.video).execute()["items"]
    if not v:
        sys.exit(f"video {a.video} ne troviĝis en ĉi tiu kanalo")
    v = v[0]
    print(f"video: {a.video} · {v['status']['privacyStatus']} · nuna titolo: {v['snippet']['title']}")
    if not a.fari:
        print("(nur montrite; aldonu --fari)")
        return

    st = {k: v["status"][k] for k in STATUS if k in v["status"]}
    st["selfDeclaredMadeForKids"] = False
    yt.videos().update(part="snippet,status,localizations,recordingDetails", body={
        "id": a.video,
        "snippet": {"title": r["titolo"], "description": r["priskribo"], "tags": r["etikedoj"],
                    "categoryId": v["snippet"]["categoryId"], "defaultLanguage": "eo", "defaultAudioLanguage": "eo"},
        "status": st,
        "localizations": r["loc"],
        "recordingDetails": {"recordingDate": dato}}).execute()
    print("✓ titolo, priskribo, etikedoj, tradukoj, registrodato, ne por infanoj (privateco ne ŝanĝita)")
    from googleapiclient.http import MediaFileUpload
    if bildo:
        yt.thumbnails().set(videoId=a.video, media_body=MediaFileUpload(str(bildo), mimetype="image/png")).execute()
        print("✓ miniaturo")
    if a.short:
        print("Mane en Studio: ligita video (related video), Publish.")
        return

    ekz = {c["snippet"]["language"]: c["id"] for c in
           yt.captions().list(part="snippet", videoId=a.video).execute()["items"] if c["snippet"]["trackKind"] != "asr"}
    for lg, p in srt.items():
        media = MediaFileUpload(str(p), mimetype="application/octet-stream")
        if lg in ekz:
            yt.captions().update(part="snippet", body={"id": ekz[lg], "snippet": {"isDraft": False}}, media_body=media).execute()
        else:
            yt.captions().insert(part="snippet", body={"snippet": {"videoId": a.video, "language": lg, "name": "",
                                                                   "isDraft": False}}, media_body=media).execute()
        print(f"✓ subtekstoj {lg}{' (anstataŭigitaj)' if lg in ekz else ''}")

    pls = yt.playlists().list(part="snippet", mine=True, maxResults=50).execute()["items"]
    pl = next((p["id"] for p in pls if p["snippet"]["title"] == r["ludlisto"]), None)
    if not pl:
        print(f"! ludlisto «{r['ludlisto']}» ne troviĝis")
    elif yt.playlistItems().list(part="id", playlistId=pl, videoId=a.video).execute()["items"]:
        print("✓ ludlisto (jam enestis)")
    else:
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": a.video}}}).execute()
        print("✓ ludlisto")
    print("Mane en Studio: fina ekrano, informkarto, aŭtomataj subtekstoj → Unpublish, Publish.")


if __name__ == "__main__":
    main()
