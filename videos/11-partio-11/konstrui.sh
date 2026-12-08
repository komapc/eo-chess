#!/usr/bin/env bash
# Пересборка ролика 11 одной командой (из любой папки):
#   videos/11-partio-11/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/11-partio-11/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст и доски на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_11.py (одна функция = одна
# карточка); выбор дубля → sono/fiksoj.json. Всё кэшируется: распознавание — по звуку блока (sono/asr-kasxmemoro.json),
# видео — по сегментам (video/segmentoj/<хэш>.mp4), так что правка одной подсказки пересобирает только её кусок.
# Выход: video/v11.mp4, video/v11.eo.srt, video/v11-rapida.mp4 (+ .eo.srt), sono/v11-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
python3 -I tools/legado.py videos/11-partio-11 > /dev/null      # skripto.md → skripto-legado.txt → pecoj.txt
python3 -I tools/pecoj.py videos/11-partio-11 > /dev/null
.venv/bin/python -I tools/cards_11.py videos/11-partio-11/bildoj
export RAPIDA="1.4 1.1:1.3"   # быстрая версия: video_partio.py рисует её из тех же кадров, по кускам (кэш video/segmentoj-rapida/)
tools/sono/v_build.sh videos/11-partio-11 videos/11-partio-11/11.aup4 v11 "$@"
python3 -I tools/sono/relegi.py videos/11-partio-11 v11 > videos/11-partio-11/sono/relegi.txt   # фразы на перезапись → sono/relegi.html
python3 -I tools/kadroj_html.py videos/11-partio-11 v11                                        # раскадровка → video/kadroj.html
# Быстрая версия для YouTube, как v10: тизер в 1,4 раза, всё с куска 1.1 — в 1,3 → video/v11-rapida.mp4 (+ .eo.srt).
python3 -I tools/rapidigi.py videos/11-partio-11 v11 $RAPIDA   # здесь — только титры и главы
