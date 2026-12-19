#!/usr/bin/env bash
# Пересборка звука ролика из проекта Audacity одной командой:
#   копия проекта → клипы всех дорожек → распознавание → список дублей (последний дубль побеждает) → склейка и обработка.
# Запуск из корня проекта:
#   tools/sono/v_build.sh videos/01-partio-1 videos/ludo1.aup4 v1            # полный прогон
#   tools/sono/v_build.sh videos/01-partio-1 videos/ludo1.aup4 v1 --sen-asr  # только список дублей и склейка
# Поправка: дописать фразу в конец проекта (любая дорожка), сохранить, запустить снова.
# Ручные исключения — videos/NN-…/sono/fiksoj.json (формат в edl_auto.py).
# Выход: sono/v1-kruda.wav, sono/v1-provo.wav, sono/v1-pecoj-tempoj.txt, sono/edl.json; video/v1.mp4 (если есть analizo.pgn).
set -euo pipefail
R=$(cd "$(dirname "$0")/../.." && pwd)
V=$R/$1; PRJ=$R/$2; N=$3; S=$V/sono
mkdir -p "$S/projekto"
cp "$PRJ" "$S/projekto/"
for x in wal shm; do [ -f "$PRJ-$x" ] && cp "$PRJ-$x" "$S/projekto/"; done
B=$S/projekto/$(basename "$PRJ")
cd "$R/tools/sono"
python3 -I aup3_struct.py "$B" "$S/projekto/struct.json" "$R/tools/sono" > /dev/null
if [ "${4:-}" != "--sen-asr" ]; then
  rm -rf "$S/klipoj"
  "$R/.venv/bin/python" -I rec_clips.py "$B" "$S/projekto/struct.json" "$S/klipoj" > /dev/null
  # Дубли, пропавшие из проекта (Undo, перезапись): sono/rezervo*/k9N.wav + segs.json со своими номерами — добавить к клипам.
  for d in "$S"/rezervo*/; do
    [ -f "$d/segs.json" ] || continue
    cp "$d"/k*.wav "$S/klipoj/"
    python3 -I -c 'import json,sys; p=sys.argv[1]; s=json.load(open(p)); s["segs"]+=json.load(open(sys.argv[2]))["segs"]; json.dump(s,open(p,"w"),ensure_ascii=False)' "$S/klipoj/segs.json" "$d/segs.json"
  done
  echo "rekonado…"
  HF_HUB_OFFLINE=1 "$R/.venv/bin/python" -I asr_mms.py "$S/klipoj" > "$S/asr.log" 2>&1
fi
python3 -I edl_auto.py "$V/pecoj.txt" "$S/klipoj/asr-1.json" "$S/klipoj/segs.json" "$S/edl.json" "$S/fiksoj.json"
"$R/.venv/bin/python" -I assemble.py "$S/klipoj" "$S" --edl="$S/edl.json" --nomo="$N-provo" | tail -3
# Видео (если есть analizo.pgn): оценки Stockfish (один раз) → время слов в готовой дорожке → кадры и mp4.
if [ -f "$V/analizo.pgn" ] && [ -z "${SEN_VIDEO:-}" ]; then   # SEN_VIDEO=1 — только звук (например, пока идёт запись)
  cd "$R"
  [ -f "$V/evals.json" ] || "$R/.venv/bin/python" -I tools/evals.py "$1" > "$V/evals.log"
  "$R/.venv/bin/python" -I tools/video_partio.py "$1" "sono/$N-provo.wav" "$N"
  python3 -I tools/subtekstoj.py "$1" "video/$N.eo.srt"
elif [ -f "$V/video.json" ] && [ -z "${SEN_VIDEO:-}" ]; then   # «La ŝaka semajno»: карточки + задачи enigmo-N.pgn
  cd "$R"
  "$R/.venv/bin/python" -I tools/video_semajno.py "$1" "sono/$N-provo.wav" "$N"
  [ -n "${NUR_PLANO:-}" ] || python3 -I tools/subtekstoj.py "$1" "video/$N.eo.srt"
fi
