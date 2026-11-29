#!/usr/bin/env bash
# Пересборка ролика 3 одной командой (из любой папки):
#   videos/03-partio-3/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/03-partio-3/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять:
#   текст на экране / доски / стрелки  → skripto.md ([EKRANO: …])
#   карточки                           → tools/cards_03.py
#   выбор дубля                        → sono/fiksoj.json (по умолчанию побеждает последний дубль)
#   комментарии к партии (сайт)        → analizo.pgn, потом tools/analizo.py videos/03-partio-3/analizo.pgn 3
# Выход: video/v3.mp4, video/v3.eo.srt, sono/v3-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_03.py videos/03-partio-3/bildoj
tools/sono/v_build.sh videos/03-partio-3 videos/Untitled.aup4 v3 "$@"
