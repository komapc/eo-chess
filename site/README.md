# eo.chess.lipu.dev — страница матча Gukesh – Sindarov 2026 на эсперанто

Статический сайт в `public/`, без сервера и без сборки. Счёт, таблица партий и местное время берутся в браузере из публичного API Lichess (трансляция `qfkdt8mn`: `/api/broadcast/qfkdt8mn` и `.pgn`).

**Архив (14.12.2026).** Матч закончился 10.12 (Sindarov 7½ : 5½ после 13 партий), страница матча — архив в прошедшем времени. Данные матча 2026 больше не запрашиваются у Lichess: копия лежит в `public/partioj/elsendo.json` и `.pgn` (только заголовки партий; на tp — `site-tp/public/musi/elsendo.*`), опроса нет. `?tour=<id>` по-прежнему ходит в живой API. Итоговые счёт, статус и таблица партий уже есть в HTML (без JS тоже видны, для поисковиков); `app.js` потом перестраивает таблицу (кнопки для доски, местное время).

**Портал (14.12.2026).** Главная `/` — портал «Ŝako en Esperanto» (ручной `public/index.html`: матч, глоссарий, mallongaj, tcec, tekstoj, сообщество). Страница матча переехала на `/partioj/`: её собирает `tools/partioj_site.py` из шаблона `tools/partioj_matcxo.html` (подставляет меню, строки таблицы и JSON-LD) — править шаблон, а не `public/partioj/index.html`. Меню — только в `tools/navo.py`: генераторы зовут `navo.html(pagxo)` с адресом страницы, ручные `index.html` и `glosaro/index.html` переписывает `.venv/bin/python -I tools/navo.py`. Новый пункт меню — только там.

**Меню и главная (14.12.2026, по просьбе).** Меню: логотип + «Ŝako en Esperanto» (= главная) · Blogo · Partioj · Glosaro · справа переключатель EO|TP (на странице партии ведёт на ту же партию в tp: `/partioj/N/` ↔ `/musi/N/`; обратный — в `tools/musi_site.py`). Тексты `/mallongaj/`, `/tcec/`, `/tekstoj/` — раздел «Blogo» (в `/blogo/` они в секции «Artikoloj», список `ARTIKOLOJ` в `tools/blogo_site.py`), адреса не менялись. Главная — не про матч: «Ĉi-semajne» (свежий пост крупно, с доской `tabulo.svg`), Legi kaj lerni, Videoj, Arkivo (матч одной карточкой), сообщество.

**Блог (с 14.12.2026).** Еженедельные посты: `blogo/AAAA-MM-TT-nomo.md` → `/blogo/nomo/`, собирает `tools/blogo_site.py` (как писать — `blogo/README.md`). Лекция — пост со `speco: prelego` и `video:`. Пункт «Blogo» в меню, блок на главной, строки в sitemap и лента `/blogo/atom.xml` появляются с первым опубликованным постом. Везде есть JSON-LD (WebPage → WebSite «Ŝako en Esperanto · ŝakludo»). `public/sitemap.xml` правится руками. tp остаётся архивом матча (таблица тоже в HTML). Доска — встроенный виджет Lichess (`/embed/broadcast/...`). Google Analytics: свойство `chess-eo`, ID `G-5YPG95DL5B` (аккаунт GA «komapc»), подключён на всех страницах через общий `https://geo.lipu.dev/consent.js` (баннер согласия на эсперанто встроен; в ЕС — Allow/Decline, в остальных странах — уведомление с «Malaliĝi»). Ссылка «Agordoj pri kuketoj» в подвале снова открывает баннер. CSP в `_headers` разрешает geo.lipu.dev, googletagmanager и google-analytics, а `style-src` — `'unsafe-inline'`: баннер добавляет свой `<style>`. Для токипоны заведено отдельное свойство `chess-tp`, ID `G-FJK1YTK2XB`.

**Комментарии (15.12.2026, по просьбе).** Под каждым опубликованным постом блога — блок «Komentoj» (`tools/blogo_site.py` → `komentoj_bloko`, вне `<article>`, поэтому не попадает в Atom). Блок пустой и скрытый; `public/komentoj.js` спрашивает `/api/komentoj` и показывает его, только если комментарии включены. Сервер — Worker `src/index.js` (тот же `chess-eo`; статика по-прежнему идёт прямо из `public/`, Worker запускается только для `/api/*` и адресов без файла), база — D1 `chess-eo-komentoj` (`migrations/`).
- Вход только через Google (OpenID, доступ `openid profile`, без email; PKCE и `state` в подписанной cookie `__Host-oauth` на 10 минут). Храним Google `sub`, показываемое имя (сначала `given_name`, человек может его изменить) и комментарии. Сессия — cookie `__Host-sesio` на 30 дней, HMAC с `SESSION_SECRET`.
- API: `GET /api/komentoj?afisxo=`, `POST /api/komentoj`, `DELETE /api/komentoj/:id` (автор или админ), `PATCH /api/mi` (имя), `DELETE /api/mi` (удалить аккаунт и все комментарии), `POST /api/elsaluti`. Для POST, PATCH и DELETE обязателен Origin этого сайта. Лимит — 5 комментариев за 10 минут и 30 за сутки, длина до 2000 символов. Текст выводится только через `textContent`, ссылки не создаются.
- Режим `vars.KOMENTOJ = "provo"`: API работает полностью, но блок виден только в браузере, который хотя бы раз открыл пост с `?provo` (флаг в localStorage). `?provo=ne` убирает флаг. Нужен, чтобы проверить настоящий вход Google и назначить админа до публичного включения.
- Включение: в `wrangler.jsonc` поставить `vars.KOMENTOJ = "jes"` и задать секреты `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SESSION_SECRET` (`npx wrangler secret put …` в своём терминале). Без любого из них комментарии выключены.
- Администратор: войти один раз, затем `npx wrangler d1 execute chess-eo-komentoj --remote --command "UPDATE uzantoj SET admin = 1 WHERE id = N"` (id из `SELECT id, nomo, kreita FROM uzantoj`). В коде и репозитории админа нет.
- Политика конфиденциальности — ручная страница `public/privateco/index.html` (ссылка в подвале блога).
- Новая миграция: `npx wrangler d1 migrations apply chess-eo-komentoj --remote` (локально — `--local`).
- Локально: `npx wrangler dev --port 8787 --local-upstream localhost:8787 --var KOMENTOJ:jes --var GOOGLE_CLIENT_ID:… --var GOOGLE_CLIENT_SECRET:… --var SESSION_SECRET:…`. Без `--local-upstream` Worker видит адрес `http://eo.chess.lipu.dev`, и Origin не совпадает. `GOOGLE_TOKEN_URL` подменяет token endpoint Google — только для тестов с заглушкой.

## Проверка локально
```
cd site/public && python3 -m http.server 8643 --bind 127.0.0.1
```
- http://127.0.0.1:8643/ — портал; http://127.0.0.1:8643/partioj/ — матч 2026.
- http://127.0.0.1:8643/partioj/?tour=n3yHJI5Y — завершённый матч 2024: должно быть 7½ : 6½ и «Gukesh gajnis la matĉon…».
- `/partioj/#p3` открывает на доске 3-ю партию.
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
- **Глоссарий** (`/glosaro/`) — единственный источник `glosaro.md` (колонки и правила — в его шапке). После правки: `.venv/bin/python -I tools/glosaro_site.py`, затем деплой. Первой стоит форма из наших текстов, остальные — в скобках; † значит, что слова нет в списке Гюттера или это наша производная форма. Определения — колонка «Difino»; доски — таблица «Tabuloj» в конце файла (FEN, стрелки, подпись), из неё генератор пишет `public/glosaro/<id>.svg`. Новую позицию проверить движком после хода из подписи. Поиск определения не смотрит (иначе «damo» находит полтаблицы). `id` строк не менять: на них ссылается блог. Поиск — `public/glosaro/sercxo.js` (все три языка, без диакритики, x-система). Ссылки на термины в комментариях партий ставит `tools/partioj_site.py` (первое упоминание на странице; правила и исключения — `tools/glosaro_ligiloj.py`). После правки `glosaro.md` пересобрать и партии; новую партию проверить глазами: `.venv/bin/python -I tools/glosaro_ligiloj.py`.
- **Tekstoj** (`/tekstoj/`) — тексты роликов. После каждой правки `skripto.md`: `python3 -I tools/legado.py videos/00-antaurigardo` (пересобирает `skripto-legado.txt`), затем `python3 -I tools/tekstoj_site.py site/public/tekstoj/index.html`, затем деплой. Новый ролик — строка в `VIDEOS` в скрипте; когда ролик выйдет, вписать туда ссылку `youtube`. Картинки из подсказок `[EKRANO: bildoj/…png]` скрипт сам вставляет перед своим абзацем: картинки ролика копирует в `public/tekstoj/<id>/` (PNG + WebP), картинки сайта берёт из `public/bildoj/` с alt из `index.html`. Alt для картинок ролика — в `VIDEOS[…]['alt']`; без него сборка остановится.
- **OG-картинка.** `.venv/bin/python -I tools/og_site.py site/public/og.png`
- **Картинки в «Kiel funkcias la matĉo»** (календарь, контроль времени, ничья, тай-брейк): `.venv/bin/python -I tools/bildoj_site.py site/public/bildoj`. PNG 1920×1080 годятся прямо как слайды для видео; на странице показывается WebP 1280×720, клик открывает PNG. Цифры — из `fontoj.md`; при правке фактов менять и картинки, и текст в `index.html`.

## Indexing (26.11.2026)
- Google: `sc-domain:lipu.dev` in Search Console; for a new page, run URL Inspection → Request indexing.
- Bing: the site `https://eo.chess.lipu.dev/` is verified with `public/BingSiteAuth.xml` (don't delete it).
- IndexNow (Bing, Yandex, etc.): the key is in `tools/indexnow.key` and the file `public/<key>.txt`. After deploying a new page:
  `curl -X POST https://api.indexnow.org/indexnow -H 'Content-Type: application/json' --data '{"host":"eo.chess.lipu.dev","key":"<key>","keyLocation":"https://eo.chess.lipu.dev/<key>.txt","urlList":["https://eo.chess.lipu.dev/partioj/N/"]}'` → 202.
- Each page's title, description and `<p class="sub en">` contain English: "World Chess Championship 2026", "chess analysis", "in Esperanto".
