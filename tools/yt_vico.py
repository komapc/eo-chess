"""YouTube: публиковать ролики по одному с интервалом; в ту же минуту старая версия (если указана) → private.

  .venv/bin/python -I tools/yt_vico.py 45 NOVA[:MALNOVA] NOVA2 ...   — первый сразу, дальше каждые 45 мин
Запускать только по прямому «да» автора (публикация). Ошибка API — повтор через минуту, затем следующий ролик.
"""
import datetime
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_alsxuto as y  # noqa: E402


def stato(yt, vid, priv):
    v = yt.videos().list(part="status", id=vid).execute()["items"][0]
    st = {k: v["status"][k] for k in y.STATUS if k in v["status"] and k != "publishAt"}
    st.update(privacyStatus=priv, selfDeclaredMadeForKids=False)
    return yt.videos().update(part="status", body={"id": vid, "status": st}).execute()["status"]["privacyStatus"]


def main():
    inter = float(sys.argv[1]) * 60
    for i, arg in enumerate(sys.argv[2:]):
        nova, _, malnova = arg.partition(":")
        if i:
            time.sleep(inter)
        for prov in (1, 2):
            try:
                yt = y.servo()
                msg = f"{datetime.datetime.now():%d.%m %H:%M} {nova} → {stato(yt, nova, 'public')}"
                if malnova:
                    msg += f"; {malnova} → {stato(yt, malnova, 'private')}"
                print(msg, flush=True)
                break
            except Exception as e:  # noqa: BLE001
                print(f"{datetime.datetime.now():%d.%m %H:%M} {nova}: eraro ({prov}): {e}", flush=True)
                time.sleep(60)


if __name__ == "__main__":
    main()
