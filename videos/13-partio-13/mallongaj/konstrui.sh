#!/usr/bin/env bash
# Звук и шорт партии 13 одной командой (из корня проекта). Запись — videos/13-partio-13/13.aup4
# (последний дубль побеждает; ручные склейки — mallongaj/sono/fiksoj.json), куски — mallongaj/pecoj.txt. Ключ --sen-asr — без распознавания.
set -euo pipefail
D=videos/13-partio-13/mallongaj
SEN_VIDEO=1 tools/sono/v_build.sh $D videos/13-partio-13/13.aup4 mallongaj ${1:-}
python3 -I tools/sono/dividi.py $D mallongaj 1=kuriero
HF_HUB_OFFLINE=1 .venv/bin/python -I $D/kuriero_scenoj.py   # смены картинки — по словам готовой дорожки
.venv/bin/python -I tools/tt_tabulo.py $D kuriero          # TikTok (ссылки на длинный нет)
.venv/bin/python -I tools/tt_tabulo.py $D kuriero --yt     # Shorts
.venv/bin/python -I tools/kovrilo.py 13-partio-13         # обложка-крючок → short-kuriero-*-k.mp4 (их и выкладывать)
