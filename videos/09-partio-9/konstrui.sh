#!/usr/bin/env bash
# Пересборка ролика 9 одной командой (из любой папки):
#   videos/09-partio-9/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/09-partio-9/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_09.py; выбор дубля → sono/fiksoj.json.
# Выход: video/v9.mp4, video/v9.eo.srt, sono/v9-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_09.py videos/09-partio-9/bildoj
tools/sono/v_build.sh videos/09-partio-9 videos/09-partio-9/9.aup4 v9 "$@"
