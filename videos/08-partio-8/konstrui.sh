#!/usr/bin/env bash
# Пересборка ролика 8 одной командой (из любой папки):
#   videos/08-partio-8/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/08-partio-8/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_08.py; выбор дубля → sono/fiksoj.json.
# Выход: video/v8.mp4, video/v8.eo.srt, sono/v8-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_08.py videos/08-partio-8/bildoj
tools/sono/v_build.sh videos/08-partio-8 videos/08-partio-8/partio8.aup4 v8 "$@"
