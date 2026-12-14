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
