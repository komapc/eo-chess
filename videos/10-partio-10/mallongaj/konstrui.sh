#!/usr/bin/env bash
# Звук и 5 клипов партии 10 одной командой (из корня проекта). Запись — в конце videos/10-partio-10/10.aup4
# (последний дубль побеждает), куски — mallongaj/pecoj.txt. Ключ --sen-asr — без распознавания (после правок fiksoj.json).
set -euo pipefail
D=videos/10-partio-10/mallongaj
tools/sono/v_build.sh $D videos/10-partio-10/10.aup4 mallongaj ${1:-}
python3 -I tools/sono/dividi.py $D mallongaj 1=sola 2=nulo 3=kvalito 4=damoj 5=kaptilo
for n in sola nulo damoj kaptilo; do .venv/bin/python -I tools/tt_tabulo.py $D $n; done
.venv/bin/python -I tools/tt_pesilo.py $D kvalito
