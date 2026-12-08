#!/usr/bin/env bash
# Звук и шорт партии 12 одной командой (из корня проекта). Запись — videos/12-partio-12/shorts.aup4
# (последний дубль побеждает; ручные склейки — sono/fiksoj.json), куски — mallongaj/pecoj.txt. Ключ --sen-asr — без распознавания.
set -euo pipefail
D=videos/12-partio-12/mallongaj
SEN_VIDEO=1 tools/sono/v_build.sh $D videos/12-partio-12/shorts.aup4 mallongaj ${1:-}
python3 -I tools/sono/dividi.py $D mallongaj 1=remiso
HF_HUB_OFFLINE=1 .venv/bin/python -I $D/remiso_scenoj.py   # смены картинки — по словам готовой дорожки
.venv/bin/python -I tools/tt_tabulo.py $D remiso          # TikTok (тот же ролик: ссылки на длинный нет)
.venv/bin/python -I tools/tt_tabulo.py $D remiso --yt     # Shorts
.venv/bin/python -I tools/kovrilo.py 12-partio-12         # обложка-крючок → short-remiso-*-k.mp4 (их и выкладывать)
