#!/usr/bin/env bash
# Пересборка ролика 13 одной командой (из любой папки):
#   videos/13-partio-13/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/13-partio-13/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст и доски на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_13.py (одна функция = одна
# карточка); выбор дубля → sono/fiksoj.json. Всё кэшируется: распознавание — по звуку блока (sono/asr-kasxmemoro.json),
# видео — по сегментам (video/segmentoj/<хэш>.mp4), так что правка одной подсказки пересобирает только её кусок.
# Выход: video/v13.mp4, video/v13.eo.srt, video/v13-rapida.mp4 (+ .eo.srt), sono/v13-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
python3 -I tools/legado.py videos/13-partio-13 > /dev/null      # skripto.md → skripto-legado.txt → pecoj.txt
python3 -I tools/pecoj.py videos/13-partio-13 > /dev/null
.venv/bin/python -I tools/cards_13.py videos/13-partio-13/bildoj
export RAPIDA="1.4 1.1:1.3"   # быстрая версия: video_partio.py рисует её из тех же кадров, по кускам (кэш video/segmentoj-rapida/)
tools/sono/v_build.sh videos/13-partio-13 videos/13-partio-13/13.aup4 v13 "$@"
python3 -I tools/sono/relegi.py videos/13-partio-13 v13 > videos/13-partio-13/sono/relegi.txt   # фразы на перезапись → sono/relegi.html
python3 -I tools/kadroj_html.py videos/13-partio-13 v13                                        # раскадровка → video/kadroj.html
# Быстрая версия для YouTube, как v12: тизер в 1,4 раза, всё с куска 1.1 — в 1,3 → video/v13-rapida.mp4 (+ .eo.srt).
python3 -I tools/rapidigi.py videos/13-partio-13 v13 $RAPIDA   # здесь — только титры и главы
