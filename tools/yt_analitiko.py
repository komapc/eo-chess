"""YouTube Analytics канала Ŝakludo: помогают ли тизеры (холодное начало с карточками, с ролика 9).

Запуск (из корня проекта):  .venv/bin/python -I tools/yt_analitiko.py
Права — только чтение (yt-analytics.readonly + youtube.readonly), отдельный токен ~/keys/yt-token-sxakludo-analitiko.json:
токен загрузки (tools/yt_alsxuto.py) не трогается. Первый запуск открывает в браузере окно согласия Google.
Для каждого публичного длинного ролика:
  - просмотры за первые 2 дня (день публикации + следующий; дни — по времени YouTube, Тихоокеанскому);
  - средняя доля просмотра и средняя длительность;
  - удержание: доля зрителей на 30-й секунде и на 60-й (audienceWatchRatio по elapsedVideoTimeRatio, шаг 1 %).
Данные Analytics приходят с задержкой ~1–2 дня: у свежего ролика часть полей пустая.
"""
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from yt_alsxuto import KEYS, kliento  # noqa: E402

TOKEN = KEYS / "yt-token-sxakludo-analitiko.json"
SCOPES = ["https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly"]
TEASER_FROM = "GdnnqYhENz8"          # ролик 9 — первый с тизером


def creds():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    c = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if not c or not c.valid:
        if c and c.expired and c.refresh_token:
            try:
                c.refresh(Request())
            except Exception:
                c = None
        if not c or not c.valid:
            c = InstalledAppFlow.from_client_secrets_file(str(kliento()), SCOPES).run_local_server(port=0)
        TOKEN.write_text(c.to_json())
        TOKEN.chmod(0o600)
    return c


def secs(iso):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def main():
    from googleapiclient.discovery import build
    c = creds()
    yt = build("youtube", "v3", credentials=c)
    ya = build("youtubeAnalytics", "v2", credentials=c)
    ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vids = []
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,status,contentDetails,statistics", id=",".join(ids[k:k + 50])).execute()
        for v in r["items"]:
            dur = secs(v["contentDetails"]["duration"])
            if v["status"]["privacyStatus"] == "public" and dur > 180:
                vids.append((v["snippet"]["publishedAt"], v["id"], v["snippet"]["title"], dur,
                             int(v["statistics"].get("viewCount", 0))))
    vids.sort()
    today = dt.date.today().isoformat()
    teaser = False
    print(f"{'publ.':6} {'id':11} {'dauro':>5} {'ĉiuj':>5} {'2 tagoj':>7} {'mez.%':>6} {'mez.s':>6} {'@30s':>5} {'@60s':>5}  titolo")
    for pub, vid, title, dur, views in vids:
        teaser = teaser or vid == TEASER_FROM
        start = pub[:10]
        q = dict(ids="channel==MINE", startDate=start, endDate=today, filters=f"video=={vid}")
        days = ya.reports().query(**q, metrics="views", dimensions="day", sort="day").execute().get("rows") or []
        first2 = sum(r[1] for r in days[:2])
        tot = ya.reports().query(**q, metrics="averageViewPercentage,averageViewDuration").execute().get("rows") or []
        avgp, avgd = (tot[0] if tot else (None, None))
        ret = ya.reports().query(**q, metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio").execute()
        curve = {round(r[0], 2): r[1] for r in ret.get("rows") or []}

        def at(s):
            if not curve:
                return None
            x = min(curve, key=lambda k: abs(k - s / dur))
            return curve[x]
        r30, r60 = at(30), at(60)
        f = lambda x, p="": "—" if x is None else f"{x:.0f}{p}" if isinstance(x, (int, float)) and p else f"{x}"  # noqa: E731
        print(f"{pub[8:10]}.{pub[5:7]}  {vid} {dur // 60:3}:{dur % 60:02} {views:5} {first2:7} "
              f"{f(avgp, '%'):>6} {f(avgd, 's'):>6} {'—' if r30 is None else f'{r30:.0%}':>5} "
              f"{'—' if r60 is None else f'{r60:.0%}':>5}  {'★ ' if teaser else ''}{title[:50]}")
    print("★ — kun teasero (ekde video 9). @30s/@60s — kiom da spektantoj ankoraŭ spektas (audienceWatchRatio).")


if __name__ == "__main__":
    main()
