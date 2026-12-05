# Партия 9: Sindarov – Gukesh, 1/2-1/2

- 04.12.2026, Geneva, Switzerland
- Белые: Sindarov, Javokhir (2782), чёрные: Gukesh D (2710)
- Дебют: B06 Modern Defense (название с Lichess)
- 41 ходов; конец: ничья по соглашению (так по PGN; проверить)
- Последние ходы: 38... Ng7 39. Be3 39... Ne6 40. Rd1+ 40... Ke7 41. Rd3
- https://lichess.org/broadcast/fide-world-chess-championship-2026/game-9/gBI5kKDi/ACwXN5MX

## Оценка движка Lichess (в пешках; + = лучше белым)

| после хода | оценка |
|---|---|
| 10 | +0.41 |
| 20 | +1.24 |
| 30 | +2.51 |
| 40 | +0.02 |
| конец (41. Rd3) | +0.00 |

## Ошибки по порогам Lichess (пересчитано из %eval)

Потеря шансов на победу ходившего (шкала −1…+1): неточность ≥ 0,1, ошибка ≥ 0,2, зевок ≥ 0,3. Это пересчёт по оценкам из PGN, не разметка самого Lichess — пометки там могут слегка отличаться.

| ход | кто | оценка до → после | потеря | |
|---|---|---|---|---|
| 12... Qc7 | Gukesh | −0.35 → +0.29 | 0.12 | неточность |
| 13. O-O-O | Sindarov | +0.29 → −0.44 | 0.13 | неточность |
| 19. Kb1 | Sindarov | +0.13 → −0.51 | 0.12 | неточность |
| 19... a4 | Gukesh | −0.51 → +0.14 | 0.12 | неточность |
| 20... Kd7 | Gukesh | +0.10 → +1.24 | 0.21 | ошибка |
| 24. Nf1 | Sindarov | +1.73 → +0.96 | 0.13 | неточность |
| 24... Ra5 | Gukesh | +0.96 → +1.56 | 0.10 | неточность |
| 25. Bd2 | Sindarov | +1.56 → +0.18 | 0.25 | ошибка |
| 25... Nh5 | Gukesh | +0.18 → +0.83 | 0.12 | неточность |
| 26. Bxb4 | Sindarov | +0.83 → +0.15 | 0.12 | неточность |
| 27... Nxd2+ | Gukesh | +0.17 → +2.13 | 0.34 | зевок |
| 32. e5 | Sindarov | +2.66 → +0.17 | 0.42 | зевок |

## Часы (%clk — остаток после хода)

Контроль 40/7200:1800+30 (по регламенту FIDE; в [TimeControl] трансляции стоит другое) → добавка 30 с за ход с 41-го хода. Раздумья = разница часов между своими ходами + добавка; ходы, после которых добавили время, не считаются.

Самые долгие раздумья:
- 10... Ngf6 (Gukesh) — 25:56
- 11. Rh3 (Sindarov) — 21:53
- 11... Nb6 (Gukesh) — 17:58
- 16... Ba6 (Gukesh) — 13:52
- 26. Bxb4 (Sindarov) — 13:36

- Меньше всего времени до 40-го хода у Sindarov: 1:29 после 39-го хода
- Меньше всего времени до 40-го хода у Gukesh: 1:25 после 39-го хода
- На часах в конце: Sindarov 29:23, Gukesh 31:05

## Конечная позиция

`r7/4k3/4n1p1/4b3/1P6/p2RBP2/N1K5/8 b - - 7 41`

Позиции для карточек (перед каждой ошибкой со стрелкой хода, и конец):

`… bildoj <pgn> 9 <папка> 20...+ 23...+ 31...+ 32...+ 33+ 41`


## Счёт и расписание

- После 9 партий: Синдаров 5½ – Гукеш 3½ (до 7½; осталось 5 партий). 5.12 — выходной; партия 10 — воскресенье 6.12, 15:00 CET, Гукеш белыми (Chess.com; цвета — по PGN трансляции).

## Дебют по базе мастеров Lichess (esploro/masters.json)

- 1…g6 — впервые в матчах за звание чемпиона мира (Chess.com: «no one had previously done in a world championship match»). ⚠ проверить по базе матчей — именно 1.e4 g6, не 1.d4 g6.
- «Tiger Modern» (Chess.com): …g6, …Bg7, …a6, …b5 — по имени шведского гроссмейстера Tiger Hillarp Persson.
- 3…a6: 244 из 6 928 партий после 1.e4 g6 2.d4 d6 3.Nc3 (3…Bg7 5 346).
- 8.g4: 11 из 98 (чаще 8.O-O-O — 29); 8…Bb7 — 3 из 14; 9.Nge2 — 4 из 12; 9…c5 — 3 из 8.
- 10.a3 — новинка по базе мастеров (до неё 8 партий: 10.Ng3 3, 10.dxc5 3, 10.h5 1).

## Sesse (esploro/sesse.json)

- Снимок analysis.sesse.net/analysis.pl от 5.12 ~01:50 (конечная позиция партии 9, Stockfish dev-20261115, глубина 70); `score_history` — оценка после каждого полухода (ключ = число полуходов), у 12 полуходов значения нет. Страница перезапишется с началом партии 10 — снимок сохранён.
- Ключевое: 21…fxg6 +3,30; 23…Bxh8 +4,12; 24.Nf1 +0,66; 24…Ra5 +2,77; 25.Bd2 0,00; 27…Nxd2+ +2,31; 30…e5 +4,58; 31.Bxg5 +4,82; 31…exd4 +4,40; **32.e5 +0,35**; 32…dxe5 +0,04.

## Облако Lichess (esploro/cloud-eval.json)

- 11.Rh3!? — облако его в первую тройку не ставит (11.Ng3 +0,15, d55), но и не наказывает: после 11.Rh3 — 0,00 (11…Nb6 12.g5!). Chess.com: Хесс — «A ridiculous find!»; Синдаров потом не сыграл g5 («seeing some ghosts»).
- После 18…Nc4: 19.hxg6 +0,08 (d32), 19.Kb1 −0,38. Синдаров: 19.hxg6 он отверг из-за 19…b3!? («an insane move»).
- После 19.Kb1: 19…Nxe3 20.Qxe3 g5! −0,24 — это те «нечеловеческие» ходы, о которых говорил Гукеш (19…Nxe3 и 20…g5).
- После 20.Rc1: 20…Rb6 / 20…d5 / 20…Nd7 — 0,00 (d50); 20…Kd7 → по облаку +0,30 (d50), Sesse +0,33, по PGN трансляции +1,24. Сам по себе не грубая ошибка.
- **Настоящая ошибка — 21…fxg6?** После 21.hxg6: 21…Rc8! +0,10 (d32; 22.g5 Qb7 23.Rh2 hxg5 24.gxf7 d5), а 21…fxg6 +2,10 (облако) / +3,30 (Sesse) — после 22.g5! hxg5 23.Rxh8 Bxh8 ладья h8 уходит с доски, атака чёрных пропадает (так и Синдаров, и Гукеш на ПК).
- **Первый упущенный выигрыш:** после 23…Bxh8 — 24.Nxb4! +3,48 (d34; 24…Rb6 25.c3 Nxe3 26.Qxe3 Qc4 27.Nf1). Сыграно 24.Nf1 → +0,91.
- После 24…Ra5: опять 25.Nxb4! +2,15 (облако d32; Sesse после 24…Ra5 +2,77); сыграно 25.Bd2 → 0,00 (Sesse). Синдаров: «I played fast 25.Bd2, and probably this was my mistake».
- После 26.Bxb4: 26…Nf4 0,03; сыграно 26…Ra8 +0,51.
- После 27.Nd2: 27…Rc8 0,05; **27…Nxd2+? +2,99** (d44). Синдаров: «very ugly».
- После 30…e5: 31.Bxg5 +4,35 (d38) — сыграно.
- **Второй упущенный выигрыш:** после 31…exd4 — 32.Qc4! +4,09 (d44; 32…d3 33.Qf7+ Kc8 34.Qd5 Kb8 35.Qxd3); также 32.c4 +3,59, 32.f4 +3,49. Сыграно 32.e5? → +0,06. На часах у Синдарова 3:53 на 9 ходов (до 40-го).
- После 32.e5: единственный ход 32…dxe5 (0,06); 32…Bxe5? +5,00, 32…d5? +7,14.
- После 33.Qc4: единственный ход 33…Qe6! (0,18); 33…Rf8? +7,46, 33…Bf6? +8,65. Гукеш нашёл его, имея 4:23.
- Конечная позиция — 0,00 (d60).

## Источники

- ФИДЕ — Yannick Pelletier, «Game 9: Roller-coaster game ends in a draw», fide.com/salesforce-fide-world-championship-match-2026-game-9-roller-coaster-game-ends-in-a-draw/ (найден через wp-json API 5.12; Gemini дал неверный адрес /news/3325 — там другая статья):
  - Modern Defence против «любимого 1.e4» Синдарова; у обоих мало опыта в этом дебюте; в Fact Sheet — «Modern Opening»;
  - ⚠ пишет «8.h4 and 9.g4» — в партии 7.h4 и 8.g4;
  - 10…Ngf6 — 26 минут; 16.h5 — по Синдарову, его единственный шанс на активную игру; 16…Ba6 — «fine move» (размен белопольных слонов, поле c4 коню);
  - 19…Nxe3 20.Qxe3 g5! 21.Nf5 O-O — движки; 20.Rc1 — профилактика; 20…Kd7 — 5 минут при 20 оставшихся, сам ход «objectively sound», ошибка — 21…fxg6 вместо 21…Rc8!;
  - Синдаров не брал b4 из соображений безопасности («never seriously considered opening lines around his own king»); 26.Bxb4 — 13 из 20 минут, рассчитал до равного эндшпиля; Гукеш отказался от ничейного пути — 26…Ra8 и 27…Nxd2 («mistaken»);
  - 32.e5? — не заметил, что после 32…dxe5 пешка g6 остаётся защищённой (ферзь b6 по 6-й горизонтали); 32.Qc4 «might have virtually decided the match»;
  - Гукеш: «All in all, a fun game»; церемония первого хода — Cédric Decrue (Salesforce Switzerland) и Martin Kallen (CEO UEFA Events); комментаторы — Петер Леко и Пётр Свидлер, в фан-зоне — Морис Эшли; модератор ФИДЕ — Charlize Van Zyl.
- Gazeta.uz — «Два очка до титула…», gazeta.uz/ru/2026/12/04/sindarov-gukesh-9/: «современная защита… также известная как защита Робача»; 10.a3 — новое продолжение, Гукеш думал ~27 мин; у Гукеша <18 мин на >20 ходов. ⚠ «похожие идеи применял Спасский против Петросяна в 1966» — не проверено, не использовать.
- Gemini (5.12): адреса Guardian, Indian Express, ChessBase («…-g9») — 404; цитаты Chess.com у Gemini выдуманы («I knew I had to take risks…» — в отчёте нет). The Hindu — без адреса. Ничего из этого не использовано.
- Chess.com — Colin McGourty, «Sindarov Misses Chance To Almost Clinch Match After Gukesh Goes All-Out In Game 9», chess.com/news/view/2026-fide-world-chess-championship-game-9 (прочитан curl'ом 5.12). Цитаты — по отчёту; сверить с записью пресс-конференции:
  - Гукеш: «It was a lot of fun this game!»; «a little sad», когда пришлось менять ферзей; «I was burning a lot of bridges and happy not to lose!»
  - Синдаров (интервью Майку Кляйну): «…I'm happy that I didn't lose!»; на ПК: «Probably it's my mistake to go to this position»; «I did so many mistakes, I'm not proud of this game».
  - 20.Rc1! (Синдаров: «now he cannot take on e3, he cannot play any pawn»); 20…Kd7!? — Нейксанс: «That is cool!»
  - После размена ладей (23.Rxh8): Синдаров — «Black's attack is completely dead … With three pieces you can never give a mate here»; Гукеш — «I knew after the rooks were exchanged I was losing, or maybe just lost … it's time for tricks!»
  - Синдаров: «I never believed Nxb4 is a good move!»; 24.Nf1 — «a very simple move and a very easy move»; 25.Bd2 — «probably this was my mistake».
  - 32.e5? при 4 минутах на 8 ходов; Синдаров: «He did the right thing — he played very fast, because if I had more time I'll find this.» Вариант с ПК: 32.Qc4! Rf8 (предложение Гукеша) 33.cxd4 Bxd4 34.Nc3!
  - 33…Qe6! — единственный ход; Синдаров предложил ничью 41-м ходом.
  - Гукеш о «нечеловеческих» ходах 19…Nxe3 и 20…g5; «having fun is part of the plan in Geneva for me».
  - Трансляцию вели Роберт Хесс и Артурс Нейксанс; у Гукеша тренер Гаевский (Grzegorz Gajewski).
- Пресс-конференция ФИДЕ — youtu.be/YwTBt-z5Oes (25:15; расшифровка whisper medium.en в scratchpad pk9/, ведущий — Maurice; ⚠ цитаты сверить на слух). Ключевое (время — по записи):
  - 0:56 Синдаров: «I was expecting today this line… We did so many mistakes. I'm not proud of this game, but the position was super hard. Probably it's my mistake to go to this position… happy that I don't lose, but super stressful game.»
  - 1:31 Гукеш: «it was a lot of fun this game»; «for g6 it's not a mainstream opening».
  - 3:39 Синдаров: после …b4 «start worrying that I can be very bad here».
  - 4:29–5:00 Синдаров: хотел 19.hxg6, но 19…b3 «insane» → сыграл 19.Kb1. 5:27 Гукеш: «some kind of computerish defence… b3 is such a cool concept».
  - 6:37 Синдаров о 20.Rc1 («very cool… he cannot take on e3, he cannot play any pawn… cannot play with queen also»).
  - 7:34 Гукеш: облако давало 19…Nxe3 20.Qxe3 g5 — «I saw that it's possible, but I just could not really believe in this… so inhuman».
  - 8:13 Синдаров: после размена ладей атака чёрных мертва, «three pieces, you can never give a mate here»; 8:40 24.Nf1 «very simple… very easy move», 25.Bd2 «fast… probably this was my mistake»; играл быстрее «for his time».
  - 9:21 Гукеш: «after the rooks are exchanged I'm probably losing or maybe just lost… okay, it's time for tricks».
  - 9:53 Синдаров: «my mistake. I never believed Nxb4 is a good move».
  - 10:19 Синдаров: после 27.Nd2 — «at least I have a very solid position… only six minutes for next 13 moves»; 27…Nxd2+ «from start very ugly… should be just completely winning».
  - 10:51 Синдаров: «he do right things that he played very fast, because if I get more time… I'll find this». 11:09 Гукеш: Qc4 Rf8 cxd4 Bxd4 Nc3 — «very hard to understand… time trouble».
  - 11:42 Гукеш: «happy that at least I found this a3, b4, e5 idea, which is just creating chaos when he's low on time. Otherwise it's just like slowly losing.»
  - 13:02 Синдаров: «a little bit upset, but I can lose also this game… I should work on myself».
  - 14:31 Гукеш (вопрос Майка Кляйна о 20…Kd7): не увидел концепцию с g5; «missed hxg6 … g5… just killing all my attacks… other than this I couldn't see what else to do».
  - 15:40 Гукеш: искал чистую ничью, «he just offered a draw».
  - 16:13 Гукеш (The Hindu): партией 8 не доволен, 7-я и 9-я — «pretty fun games… I gave my best».
  - 17:06 Гукеш: «having fun is probably the most important… two people in this world who get to play such a match… having fun is part of the plan in Geneva for me».
  - 18:41–19:17 о цейтноте: Синдаров — «trying to stay calm»; Гукеш — «everybody gets anxious or nervous… at least I was very nervous».
  - 19:28 вопрос от самого Tiger Hillarp Persson (через Майка Кляйна): рассматривал ли Синдаров 5.h4 («critical»)? Синдаров: «No, actually I didn't consider this move.» Гукеш: «h4 is one of the main moves in this position… part of my prep, but… try to spice things up today.»
  - 23:03 Гукеш о размене ферзей: «bit of both… anything can happen in two minutes… little sad that I had to trade the queens… I was burning a lot of bridges and I'm happy not to lose»; после 32…dxe5 без 33.Qc4 «it might get a little tricky for him».
  - 24:14 Синдаров ждёт «well-prepared Gukesh».
- Интервью после партии — youtu.be/z1TDcOH1SsE (1:20): Синдаров «very stressful game… I'm just completely winning but didn't manage… in time trouble»; Гукеш «it was just a time scramble. I was just gambling… luckily I didn't lose».
