#!/usr/bin/env bash
# Пересборка ролика 10 одной командой (из любой папки):
#   videos/10-partio-10/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/10-partio-10/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст и доски на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_10.py (одна функция = одна
# карточка); выбор дубля → sono/fiksoj.json. Всё кэшируется: распознавание — по звуку блока (sono/asr-kasxmemoro.json),
# видео — по сегментам (video/segmentoj/<хэш>.mp4), так что правка одной подсказки пересобирает только её кусок.
# Выход: video/v10.mp4, video/v10.eo.srt, video/v10-rapida.mp4 (+ .eo.srt), sono/v10-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
python3 -I tools/legado.py videos/10-partio-10 > /dev/null      # skripto.md → skripto-legado.txt → pecoj.txt
python3 -I tools/pecoj.py videos/10-partio-10 > /dev/null
.venv/bin/python -I tools/cards_10.py videos/10-partio-10/bildoj
tools/sono/v_build.sh videos/10-partio-10 videos/10-partio-10/10.aup4 v10 "$@"
# Быстрая версия для YouTube, как v9: тизер в 1,4 раза, всё с куска 1.1 — в 1,3 → video/v10-rapida.mp4 (+ .eo.srt).
python3 -I tools/rapidigi.py videos/10-partio-10 v10 1.4 1.1:1.3
