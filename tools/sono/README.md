# Звук роликов: от проекта Audacity до черновой дорожки

Все скрипты принимают пути аргументами; запускать с `-I`. Нужен `.venv` с numpy, а для `asr_mms.py` ещё torch и transformers. Модель facebook/mms-1b-all, язык `epo`, кэшируется в `~/.cache/huggingface`.

1. Скопировать `d1.aup3` вместе с `-wal` и `-shm` в рабочую папку. Оригинал не трогать.
2. `python3 -I aup3_struct.py <копия.aup3> <struct.json> <папка с aup3_doc.py>` — дорожки и клипы.
3. `python3 -I rec_clips.py <копия.aup3> <struct.json> <папка_клипов>` — `kNN.wav` и `segs.json` (речевые блоки).
4. `.venv/bin/python -I asr_mms.py <папка_клипов> [с какого клипа]` — `asr-N.json`: текст и время каждой буквы.
5. `python3 -I match_takes.py <asr.json> <pecoj.txt> <takes.json>` — какой блок к какому куску относится.
6. `python3 -I review_page.py <папка_клипов> <pecoj.txt> <папка_страницы>` — страница прослушивания дублей. Список дублей (`T`) правится вручную.
7. `.venv/bin/python -I assemble.py <папка_клипов> <выход> [LUFS=-17] [спад_мс=30]` — склейка по списку `EDL`, затем обработка: ФВЧ 90 Гц, шумоподавление, экспандер пауз, компрессор верхов, компрессор, громкость, лимитер −1,5 dBFS. На выходе `v0-kruda.wav` (только склейка), `<nomo>.wav` (с обработкой, по умолчанию `v0-provo`) и `v0-pecoj-tempoj.txt`.
   Флаги: `--df[=предел_дБ]` — DeepFilterNet3 вместо спектрального вычитания (через `df_enh.py` в отдельном `.venv-df`: Python 3.11, torch 2.1.2 CPU, deepfilternet 0.5.6, numpy<2 — в основном `.venv` numpy 2, они несовместимы); `--varma` — тембр теплее (верхи −5 дБ от 4,5 кГц, +2,5 дБ около 220 Гц); `--nomo=имя` — имя выходного файла.

Данные распознавания для ролика 0 лежат в `videos/00-antaurigardo/sono/analizo/`.

Следующие ролики: `--nomo=v1-provo` даёт `v1-kruda.wav` и `v1-pecoj-tempoj.txt`; список дублей — `--edl=videos/01-…/sono/edl.json`
(`{"pecoj": [["0.1", [[клип, от, до]]], …], "tono": [клип, от, до]}` — tono = 2 с ровной тишины для пауз). Без `--edl` берётся список ролика 0.
Клипы (`kNN.wav`) держать в `videos/NN-…/sono/klipoj/`, не в /tmp: после перезагрузки их не будет.
`videovico.py` и `subtekstoj.py` сами находят `sono/*-pecoj-tempoj.txt` и `sono/analizo/asr-*.json` (по одному на ролик; `asr.json` клипов под шаблон не попадает).
Токипона: `asr_mms.py` с адаптером `epo` — звуки токипоны почти целиком входят в эсперанто, а текст для сверки берётся из сценария.
