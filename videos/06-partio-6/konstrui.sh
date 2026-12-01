#!/usr/bin/env bash
# Пересборка ролика 6 одной командой (из любой папки):
#   videos/06-partio-6/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/06-partio-6/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_06.py; выбор дубля → sono/fiksoj.json.
# Выход: video/v6.mp4, video/v6.eo.srt, sono/v6-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_06.py videos/06-partio-6/bildoj
tools/sono/v_build.sh videos/06-partio-6 videos/06-partio-6/partio6.aup4 v6 "$@"
