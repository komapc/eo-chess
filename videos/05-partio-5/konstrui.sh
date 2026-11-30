#!/usr/bin/env bash
# Пересборка ролика 5 одной командой (из любой папки):
#   videos/05-partio-5/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/05-partio-5/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки в skripto.md, карточки или fiksoj.json
# Что где менять: текст на экране → skripto.md ([EKRANO: …]); карточки → tools/cards_05.py; выбор дубля → sono/fiksoj.json.
# Выход: video/v5.mp4, video/v5.eo.srt, sono/v5-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
.venv/bin/python -I tools/cards_05.py videos/05-partio-5/bildoj
tools/sono/v_build.sh videos/05-partio-5 videos/05-partio-5/partio.aup4 v5 "$@"
