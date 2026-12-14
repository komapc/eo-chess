# Blogo — еженедельный блог eo.chess.lipu.dev

Один пост = один файл `blogo/AAAA-MM-TT-nomo.md` → страница `https://eo.chess.lipu.dev/blogo/nomo/`.
Дата публикации — из имени файла. `nomo` (латиница, цифры, дефисы) — навсегда: ссылки с сайта не меняем.
Лекция — тот же пост со `speco: prelego` и `video:` (отдельного раздела нет).

Шаблон — [`_sxablono.md`](_sxablono.md) (файлы с `_` генератор пропускает).

## Шапка (front matter)

```
---
titolo: Заголовок поста (H1, <title>, og:title, картинка превью)
priskribo: 1–2 фразы: meta description, карточка в списке, лента
speco: artikolo            # или prelego
video: W8ZSs7pdoUY         # необязательно: id ролика YouTube, встраивается сверху (youtube-nocookie)
fen: <FEN>                 # необязательно: позиция для og.png (иначе — первая диаграмма, иначе начальная)
gxisdatigita: 2026-12-28   # необязательно: дата правки (lastmod, Atom updated)
malneto: jes               # черновик: на сайт не попадает
---
```

## Текст

Markdown (CommonMark + таблицы + ~~зачёркивание~~). Подзаголовки — `##` и `###` (`#` — это заголовок поста).
Диаграмма — блок `fen` (статичная SVG-доска, без JS):

````
```fen
r1b2rk1/pp3ppp/2n5/8/2q5/2N2N2/PP3PPP/R2QR1K1 w - - 0 26
sagoj: c4c3 d1d8
Подпись под доской (она же alt).
```
````

`fen nigre` — доска со стороны чёрных. Картинки и прочие файлы поста — в папку `blogo/AAAA-MM-TT-nomo/`
рядом с файлом, в тексте — `![описание](bildo.webp)`. Внешние картинки — только Wikimedia,
iframe — только youtube-nocookie и lichess, `<script>` нельзя (CSP; генератор проверяет и падает).

**Источники — сносками, как в Википедии** (с 14.12.2026, по просьбе): в тексте после точки `…24-jaraĝa.[^cc11]`,
внизу файла по строке на источник:

```
[^cc11]: [„Sindarov Beats Gukesh To Become Chess World Champion: 11 Conclusions“](https://www.chess.com/…) (angle). Chess.com, 12-a de decembro 2026.
```

Генератор нумерует [1], [2]… по первому упоминанию, внизу поста делает свёрнутый блок «Fontoj (N)» (раскрывается кликом или сам при переходе по [1]) (повторная ссылка
на тот же источник — «↑ a b»). Ссылка без строки-определения или строка без ссылки — ошибка. Встроенные
ссылки `([Chess.com](…))` для источников не использовать; обычные ссылки — для навигации (партия на Lichess,
страница команды, наш разбор партии).

**Фото с Wikimedia Commons** (с 14.12.2026): только свободные лицензии; скрипт сам откажется от несвободной.

```
.venv/bin/python -I tools/commons_bildo.py blogo/2026-12-14-semajno-2026-50 "File:Gukesh in 2025 (cropped).jpg" gukesh [--auxtoro "Frans Peeters"]
```

Он кладёт `gukesh.webp` (портрет 400 px, остальное 640 px) рядом с постом и пишет автора и лицензию в `bildoj.json`
(на сайт этот файл не попадает). В тексте: `![что на фото](gukesh.webp "Gukeŝ en 2025")` отдельным абзацем.
Одна фотография — справа, текст её обтекает (как thumb в Википедии: портрет 190 px, горизонтальная 280 px);
ставить ПЕРЕД абзацем, к которому она относится. Несколько картинок строками подряд в одном абзаце — полоса
превью по 150 px (удобно сразу под заголовком раздела). Диаграммы задач на десктопе стоят слева, вопрос и «Respondo» — справа. Подпись «Foto: автор · лицензия» генератор добавляет сам.
Пустой alt или отсутствующий файл — ошибка сборки.

**Термины — ссылкой на глоссарий** (`/glosaro/#fulma-sxako`, якоря — id строк в `site/public/glosaro/index.html`), только первое упоминание.

**Википедия — умеренно** (с 14.12.2026, по просьбе): люди, шахматные темы, организации (FIDE, CERN);
географию (города, страны) не ссылать.

## Сборка и выкладка

```
.venv/bin/python -I tools/blogo_site.py                                   # опубликованные → site/public
.venv/bin/python -I tools/blogo_site.py --malnetoj --celo /tmp/…/public  # предпросмотр с черновиками
```

Предпросмотр: сначала скопировать `site/public` в отдельную папку, собрать туда с `--malnetoj`, открыть
через `python3 -m http.server`. С `--malnetoj` в `site/public` генератор не пишет: `wrangler deploy`
выкладывает папку целиком.

Генератор пишет `/blogo/`, страницы постов (+ `og.png`, `diagramo-N.svg`), `/blogo/atom.xml`,
блок «Blogo» на главной (между `<!-- blogo:komenco -->` и `<!-- blogo:fino -->`), строки в
`sitemap.xml` (между `<!-- blogo -->` и `<!-- /blogo -->`) и пункт «Blogo» в меню всех страниц
(`tools/navo.py`). Пока нет ни одного опубликованного поста, ничего этого на сайте нет.
Повторный запуск ничего не меняет (даты только из файлов).

## После выкладки: анонсы

Площадки (решено 14.12.2026): агрегатор blogoj.gemelo.org, Mastodon, посты на YouTube-канале.
Facebook и Medium — нет.

```
.venv/bin/python -I tools/blogo_anonci.py              # показать, что будет объявлено
.venv/bin/python -I tools/blogo_anonci.py --afisxi     # опубликовать в Mastodon
.venv/bin/python -I tools/blogo_anonci.py --youtube    # текст и картинка для поста на YouTube
```

- **Mastodon** — аккаунт блога на esperanto.masto.host (на сервере пишут только по-эсперанто,
  правило сервера: «Ne forgesu la akuzativon»). Скрипт берёт только живую ленту
  `https://eo.chess.lipu.dev/blogo/atom.xml`, проверяет, что страница отвечает 200, и пишет
  объявленное в `blogo/anoncitaj.json` (коммитить), поэтому повторный запуск ничего не удваивает.
  Токен (только `write:statuses`) лежит вне репозитория: `~/keys/mastodon-sxakludo.token`.
- **YouTube** — API для постов канала нет: текст печатает `--youtube`, пост делается руками или
  Claude через Chrome, только после «да».
- **blogoj.gemelo.org** — один раз: попросить владельца (Neil Roberts, @bpeel@esperanto.masto.host)
  добавить ленту `https://eo.chess.lipu.dev/blogo/atom.xml`. Дальше агрегатор сам рассылает новые
  посты в Telegram t.me/blogaro, Mastodon @blogaro@tvitero.com, Twitter @blogeroj и fb.me/blogoj.
