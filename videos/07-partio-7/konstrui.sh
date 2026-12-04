#!/usr/bin/env bash
# Пересборка ролика 7 одной командой (из любой папки):
#   videos/07-partio-7/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/07-partio-7/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_07.py; выбор дубля → sono/fiksoj.json.
# Выход: video/v7.mp4, video/v7.eo.srt, sono/v7-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_07.py videos/07-partio-7/bildoj
tools/sono/v_build.sh videos/07-partio-7 videos/07-partio-7/partio-7.aup4 v7 "$@"
