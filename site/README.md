# eo.chess.lipu.dev — страница матча Gukesh – Sindarov 2026 на эсперанто

Статический сайт в `public/`, без сервера и без сборки. Счёт, таблица партий и местное время берутся в браузере из публичного API Lichess (трансляция `qfkdt8mn`: `/api/broadcast/qfkdt8mn` и `.pgn`).

**Архив (14.12.2026).** Матч закончился 10.12 (Sindarov 7½ : 5½ после 13 партий), главная — архив в прошедшем времени. Данные матча 2026 больше не запрашиваются у Lichess: копия лежит в `public/partioj/elsendo.json` и `.pgn` (только заголовки партий; на tp — `site-tp/public/musi/elsendo.*`), опроса нет. `?tour=<id>` по-прежнему ходит в живой API. Итоговые счёт и статус продублированы в `index.html`, чтобы не мигали «0 : 0». План: когда выйдет первый ролик не про матч, главная eo станет порталом «ŝako en Esperanto», а матч переедет на `/partioj/`; tp остаётся архивом. Доска — встроенный виджет Lichess (`/embed/broadcast/...`). Google Analytics: свойство `chess-eo`, ID `G-5YPG95DL5B` (аккаунт GA «komapc»), подключён на всех страницах через общий `https://geo.lipu.dev/consent.js` (баннер согласия на эсперанто встроен; в ЕС — Allow/Decline, в остальных странах — уведомление с «Malaliĝi»). Ссылка «Agordoj pri kuketoj» в подвале снова открывает баннер. CSP в `_headers` разрешает geo.lipu.dev, googletagmanager и google-analytics, а `style-src` — `'unsafe-inline'`: баннер добавляет свой `<style>`. Для токипоны заведено отдельное свойство `chess-tp`, ID `G-FJK1YTK2XB`.

## Проверка локально
```
cd site/public && python3 -m http.server 8643 --bind 127.0.0.1
```
- http://127.0.0.1:8643/ — матч 2026.
- http://127.0.0.1:8643/?tour=n3yHJI5Y — завершённый матч 2024: должно быть 7½ : 6½ и «Gukesh gajnis la matĉon…».
- `#p3` в адресе открывает на доске 3-ю партию.
- Под статусом — обратный отсчёт до следующей партии (тикает каждую секунду, `renderCountdown` в `app.js`). Скрыт во время партии, после решения матча и когда следующей партии в Lichess нет. Проверка: `?case=pre`, `three` (виден), `live`, `win11`, `tie` (скрыт) в `fixture/stub.js`.
- До начала 1-й партии (ни одного раунда с `startsAt` в прошлом, результатом или `ongoing`) страница показывает только «Kalendaro»: без доски, без колонки «Rezulto», и виджет Lichess не загружается. С первой партии появляются доска и «Partioj». Проверка обоих состояний — тестовые данные `?case=pre` и `?case=kickoff` в `fixture/stub.js`.

## Деплой (Cloudflare Workers, статические файлы — как у hanzi.lipu.dev)
```
cd site && npx wrangler deploy
```
Команда обновляет Worker `chess-eo` на поддомене `eo.chess.lipu.dev`. Сертификат для поддомена второго уровня Cloudflare выпускает сам (Advanced Certificate при создании Custom Domain); Universal SSL такие адреса не покрывает. Версия на токипоне планируется на `tp.chess.lipu.dev`.

**Статус (22.11.2026):** сайт открыт и индексируется (`noindex` снят). Ссылки в lipu-hub, sitemap и поста в Reddit пока нет.

**Сразу после деплоя проверить** (локальный сервер `_headers` не применяет):
- `curl -sI https://eo.chess.lipu.dev/`: должен быть `Content-Security-Policy`, а `X-Robots-Tag` — нет;
- консоль браузера: нет ошибок CSP;
- телефон без входа в Lichess: доска открывается.

## Чек-лист запуска (перед постом в Reddit)
1. ~~Снять `noindex`~~ — сделано 22.11.2026.
2. Проверить превью ссылки (`og.png`, 1200×630), например в Telegram.
3. Добавить сайт в lipu-hub (`docs/index.html`), в Search Console и Bing.
4. Добавить строку в `lipu-hub/PROMOTION.md`.
5. Когда появится плейлист, поставить ссылку на него в разделе «Videoj».
6. Вычитать эсперанто на странице (статусы генерирует `app.js`, остальное — в `index.html`).
7. На канале должен быть хотя бы один ролик о партиях 2026 года: страница обещает, что разборы там выходят.
8. Пост в r/Esperanto — твой текст.

## Что обновлять вручную
- ~~Тай-брейк 12.12~~ — не понадобился: матч решился в 13-й партии.
- **Elo и места.** Список FIDE, ноябрь 2026 (`index.html`).
- **Факты на странице.** Только из `videos/00-antaurigardo/fontoj.md`.
- **Глоссарий** — отдельная страница `public/glosaro/index.html` (`/glosaro/`). Строки только из `glosaro.md`. Пометка † значит, что слова нет в списке Гюттера или это наша производная форма.
- **Tekstoj** (`/tekstoj/`) — тексты роликов. После каждой правки `skripto.md`: `python3 -I tools/legado.py videos/00-antaurigardo` (пересобирает `skripto-legado.txt`), затем `python3 -I tools/tekstoj_site.py site/public/tekstoj/index.html`, затем деплой. Новый ролик — строка в `VIDEOS` в скрипте; когда ролик выйдет, вписать туда ссылку `youtube`. Картинки из подсказок `[EKRANO: bildoj/…png]` скрипт сам вставляет перед своим абзацем: картинки ролика копирует в `public/tekstoj/<id>/` (PNG + WebP), картинки сайта берёт из `public/bildoj/` с alt из `index.html`. Alt для картинок ролика — в `VIDEOS[…]['alt']`; без него сборка остановится.
- **OG-картинка.** `.venv/bin/python -I tools/og_site.py site/public/og.png`
- **Картинки в «Kiel funkcias la matĉo»** (календарь, контроль времени, ничья, тай-брейк): `.venv/bin/python -I tools/bildoj_site.py site/public/bildoj`. PNG 1920×1080 годятся прямо как слайды для видео; на странице показывается WebP 1280×720, клик открывает PNG. Цифры — из `fontoj.md`; при правке фактов менять и картинки, и текст в `index.html`.

## Indexing (26.11.2026)
- Google: `sc-domain:lipu.dev` in Search Console; for a new page, run URL Inspection → Request indexing.
- Bing: the site `https://eo.chess.lipu.dev/` is verified with `public/BingSiteAuth.xml` (don't delete it).
- IndexNow (Bing, Yandex, etc.): the key is in `tools/indexnow.key` and the file `public/<key>.txt`. After deploying a new page:
  `curl -X POST https://api.indexnow.org/indexnow -H 'Content-Type: application/json' --data '{"host":"eo.chess.lipu.dev","key":"<key>","keyLocation":"https://eo.chess.lipu.dev/<key>.txt","urlList":["https://eo.chess.lipu.dev/partioj/N/"]}'` → 202.
- Each page's title, description and `<p class="sub en">` contain English: "World Chess Championship 2026", "chess analysis", "in Esperanto".
