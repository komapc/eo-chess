#!/usr/bin/env bash
# Пересборка ролика «La ŝaka semajno» 2 одной командой (из любой папки):
#   videos/semajno-2026-51/konstrui.sh            — после новой записи в Audacity (дописать дубль в конец проекта, сохранить)
#   videos/semajno-2026-51/konstrui.sh --sen-asr  — без распознавания: поменялись только подсказки, карточки или fiksoj.json
#   NUR_PLANO=1 …/konstrui.sh --sen-asr           — только кадры и раскадровка video/kadroj.html, без mp4
# Что где менять: текст и доски на экране → skripto.md ([EKRANO: …], задачи — enigmo-N.pgn); карточки → tools/cards_s51.py;
# выбор дубля и паузы-счётчики перед ответами → sono/fiksoj.json («pauzoj»). Сборщик — tools/video_semajno.py.
# Выход: video/s51.mp4 (+ .eo.srt), video/s51-rapida.mp4, sono/s51-provo.wav.
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
cd "$R"
V=videos/semajno-2026-51
python3 -I tools/legado.py $V > /dev/null
python3 -I tools/pecoj.py $V > /dev/null
.venv/bin/python -I tools/cards_s51.py > /dev/null
export ABONU="${ABONU-2.6:1}"
[ -n "${NUR_PLANO:-}" ] && export RAPIDA="" || export RAPIDA="${RAPIDA-1.3}"
tools/sono/v_build.sh $V $V/2.aup4 s51 "$@"
python3 -I tools/sono/relegi.py $V s51 > $V/sono/relegi.txt
python3 -I tools/kadroj_html.py $V s51
[ -z "$RAPIDA" ] || python3 -I tools/rapidigi.py $V s51 $RAPIDA
