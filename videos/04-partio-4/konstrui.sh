#!/usr/bin/env bash
# Пересборка ролика 4 одной командой (из любой папки):
#   videos/04-partio-4/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/04-partio-4/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять:
#   текст на экране / доски / стрелки  → skripto.md ([EKRANO: …])
#   карточки                           → tools/cards_04.py
#   выбор дубля                        → sono/fiksoj.json (по умолчанию побеждает последний дубль)
#   комментарии к партии (сайт)        → analizo.pgn, потом tools/analizo.py videos/04-partio-4/analizo.pgn 4
# Выход: video/v4.mp4, video/v4.eo.srt, sono/v4-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_04.py videos/04-partio-4/bildoj
tools/sono/v_build.sh videos/04-partio-4 videos/partio-4a.aup4 v4 "$@"
