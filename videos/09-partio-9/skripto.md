# Video 9 — Partio 9: Sindarov – Gukeŝ, ½–½

> Titolo (proponoj, sen rezulto): „Sindarov – Gukesh, partio 9: la plej malbona aŭ la plej bona? | Ŝaka mondĉampioneco 2026 · Esperanto“ (angle: „Sindarov – Gukesh, game 9: the worst or the best game of the match? | WCC 2026 (Esperanto)“). Alternativoj: „…partio 9: Gukeŝ riskas ĉion“, „…partio 9: la pesilo svingiĝas“.
> MALNETO por via redaktado (5.12.2026). Pura legokopio: `skripto-legado.txt` (`python3 -I tools/legado.py videos/09-partio-9`).
> `[EKRANO: tabulo #N]` = la nodo N kiel en https://eo.chess.lipu.dev/partioj/9/#N: #0–#81 — la partio (post N duonmovoj); variantoj: 33… Bf6 34. Qf7+ — #82–#83 · 32… Bxe5 33. Qxg6 — #84–#85 · 32. Qc4 d3 33. Qf7+ Kc8 34. Qd5 — #86–#90 · 27… Rc8 28. b3 Nxd2+ 29. Bxd2 Qb6 — #91–#95 · 26… Nf4 27. Bxa5 Nxd3 28. Bxc7 Nxc1 — #96–#100 · 25. Nxb4 Ke8 — #101–#102 · 24. Nxb4 Rb6 25. c3 Nxe3 26. Qxe3 Qc4 27. Nf1 — #103–#109 · 21… Rc8 22. g5 Qb7 — #110–#112 · 19… Nxe3 20. Qxe3 g5 — #113–#115 · 19. hxg6 b3 — #116–#117 · 11… Nb6 12. g5 hxg5 13. hxg5 Nfd7 14. Rxh8+ Bxh8 — #118–#124 · 5. h4 — #125. Ne aldonu variantojn al `analizo.pgn` (la numeroj ŝoviĝus; la paĝo jam estas publika).
> La bildoj (`bildoj/…`) — `tools/cards_09.py`. Ideoj: `01-ludantoj.png`, `02-partioj-1-8.png` (poentaro 5 : 3, la 9-a kun „?“), `03-datumbazo.png` (3… a6: 244 el 6 928 · 8. g4: 11 el 98 · 10. a3: 0 el 8), `04-horlogxo.png` (10… Ngf6 — 25:56 · 11. Rh3 — 21:53 · 11… Nb6 — 17:58), `06-poentaro.png` (5½ : 3½), `07-bezonas.png` (Sindarov: 2 el 5 · Gukeŝ: 3½ → 7:7, 4 → venko), `08-pesilo.png` (takso de Sesse post ĉiu movo; 3 eraroj de Gukeŝ, 3 movoj, per kiuj Sindarov fordonis la avantaĝon). Fotoj: gukesh, sindarov, kramnik11 (`data/fotoj/homoj.json`); Ashley, Hillarp Persson, Hess, Neiksans — nur surskriboj.
> Fakoj: a, bo, co, do, e, fo, go, ho. Fontoj — nur sur la ekrano kaj en la priskribo, ne parole. `⚠` = kontrolu. `✂` = forigebla. Taksoj parole — nur por luditaj pozicioj, laŭ Sesse (kiel la skalo en la video: `evals.json`).
> La partio: 1.e4 g6 2.d4 d6 3.Nc3 a6 4.Be3 Bg7 5.Qd2 b5 6.f3 Nd7 7.h4 h6 8.g4 Bb7 9.Nge2 c5 10.a3 Ngf6 11.Rh3 Nb6 12.Ng3 Qc7 13.O-O-O b4 14.axb4 cxb4 15.Na2 a5 16.h5 Ba6 17.Bxa6 Rxa6 18.Qd3 Nc4 19.Kb1 a4 20.Rc1 Kd7 21.hxg6 fxg6 22.g5 hxg5 23.Rxh8 Bxh8 24.Nf1 Ra5 25.Bd2 Nh5 26.Bxb4 Ra8 27.Nd2 Nxd2+ 28.Bxd2 Qb6 29.c3 a3 30.b4 e5 31.Bxg5 exd4 32.e5 dxe5 33.Qc4 Qe6 34.Qb5+ Qc6 35.Qxc6+ Kxc6 36.cxd4+ Kd6 37.dxe5+ Bxe5 38.Kc2 Ng7 39.Be3 Ne6 40.Rd1+ Ke7 41.Rd3 ½–½

---

## 0. Teasero  (~0:20, en la rapida versio ~0:12)
*RU: холодное начало до приветствия, результат НЕ называем, обрываем на вопросе. 6.12 (просьба автора: «faster and more visual, e.g. FRENEZA MOVO shown, or remove it»): только три фразы, каждая — крупная карточка поверх притушенной доски (tools/cards_09.py, card_teaser: 00a 1…g6, 00b 19.hxg6 b3!?, 00c 31…exd4). Убраны: 11.Rh3 («Turo, kiu ŝajne nenion faras»), весы, цитата Гукеша о трюках, «Hodiaŭ ni vidos…». Карточку 08 (весы) тут НЕ показывать.*

[EKRANO: bildoj/00a-unu-movo.png]

Unu movo — kaj la tuta ŝaka mondo miregis.

[EKRANO: bildoj/00b-freneza.png]

„Freneza movo“, diris Sindarov.

[EKRANO: bildoj/00c-kvar-minutoj.png]

Kvar minutoj por naŭ movoj — kaj la tuta matĉo preskaŭ en la manoj de Sindarov. Ĉu li trovos la venkan movon?

---

## 1. Enkonduko  (~0:30)
*RU: после 8 партий 5:3; в 9-й Гукеш чёрными — нужны победы; результат 9-й в начале НЕ называем (на карточке «?»). Крючок (6.12): моё мнение — самая интересная партия матча; Эшли — «the craziest game so far», Крамник — «one of the worst of all world championship match games in many years» (оба — World Chess, 6.12); «кто прав?» — ответ в §8.*

[EKRANO: bildoj/01-ludantoj.png]

Saluton, karaj ŝakemaj geesperantistoj, kaj bonvenon al la kanalo Ŝakludo!

[EKRANO: bildoj/02-partioj-1-8.png]

Post ok partioj Sindarov gvidas per kvin kontraŭ tri. Restas nur ses partioj, kaj en la naŭa Gukeŝ ludis per la nigraj figuroj. Al la mondĉampiono remisoj ne plu helpas — li bezonas venkojn. Do jam per la unua movo li elektis batalon. Kaj riskon.

[EKRANO: tabulo #0; ekde „La grandmajstro“; surskribo: „La plej freneza partio ĝis nun.“ (Maurice Ashley, laŭ World Chess)]

La grandmajstro kaj komentisto Maurice Ashley nomis ĝin la plej freneza partio ĝis nun.

[EKRANO: reago kramnik11 „Unu el la plej malbonaj partioj de mondĉampionecaj matĉoj de multaj jaroj.“ ĉe „Vladimir Kramnik“ dum fino]

Sed la eksa mondĉampiono Vladimir Kramnik nomis ĝin unu el la plej malbonaj partioj de mondĉampionecaj matĉoj de multaj jaroj. Kiu pravas? Ni rigardu.

---

## 2. La malfermo  (~2:30)
*RU: 1.e4 — любимый ход Синдарова (ФИДЕ); 1…g6 — Modern; по Chess.com и ChessBase впервые в матчах за титул (✓); чёрные отдают центр и атакуют его с флангов; Гукеш: «not a mainstream opening» (ПК 1:31); 3…a6 — 244 из 6 928 (база мастеров); «Tiger Modern» — по Тигеру Хилларпу Перссону (Chess.com); его вопрос на ПК о 5.h4 (19:28); 6.f3 + Be3/Qd2 — типичная расстановка; 7.h4, 8.g4 — 11 из 98; 10.a3 — в базе мастеров Lichess 0 из 8 (настоящая новинка — 11.Rh3: позиция после 10…Ngf6 уже была в 2015 г., там 11.Ng3 — TWIC, Монокруссос); Нейксанс (Chess.com); 10…Ngf6 — 25:56, самое долгое раздумье.*

[EKRANO: tabulo #0 → #2 — 1. e4 g6]

Sindarov komencis per sia ŝatata movo: peono e kvar. Kaj Gukeŝ respondis per peono go ses — la Moderna defendo.

[EKRANO: tabulo #2; kampoj: d4 e4 d5 e5 ĉe „la centron“ dum 3; marko: g6 ĉe „neniu respondis“ dum 3; sen: e4; surskribo: „Neniu antaŭe respondis 1. e4 per 1… g6 en matĉo por la mondĉampioneco.“ (Chess.com)]

Nigro ne okupas la centron per peonoj. Ĝi lasas la centron al blanko kaj poste atakas ĝin de la flankoj. Tio estis premiero: dum cent kvardek jaroj neniu respondis tiel al peono e kvar en matĉo por la mondĉampioneco.

[EKRANO: reago gukesh „Kompreneble 1… g6 ne estas ĉefa malfermo.“ ĉe „ĉefa malfermo“ dum fino]

Gukeŝ mem poste diris: „Kompreneble go ses ne estas ĉefa malfermo.“ Tian malfermon oni elektas, kiam oni nepre volas venki nigre — kaj pretas riski.

[EKRANO: tabulo #2 → #6 — 2. d4 d6 3. Nc3 a6]
[EKRANO: jaro 244 „el 6 928 partioj“ ĉe „ducent kvardek kvar“ dum fino]

Post peono do kvar, peono do ses kaj ĉevalo co tri, Gukeŝ ŝovis la peonon al a ses. Tio estas malofta movo: en la majstra datumbazo de Lichess ĝi aperas nur en ducent kvardek kvar el preskaŭ sep mil partioj.

[EKRANO: tabulo #6; sagoj: b7b5 ĉe „bo kvin“; surskribo: „Tiger Hillarp Persson, Svedio“]

Nigro preparas la movon bo kvin. Tiu sistemo havas eĉ propran nomon: „Tiger Modern“ — laŭ la sveda grandmajstro Tiger Hillarp Persson.

[EKRANO: tabulo #6 → #9 — 4. Be3 Bg7 5. Qd2; sagoj: h2h4 ĉe „ho kvar“ dum 4]
[EKRANO: jaro 5 „5. h4“ ĉe „kvina movo“ dum 3]
[EKRANO: reago sindarov „Ne, fakte mi ne pripensis ĉi tiun movon.“ ĉe „Ne, fakte“ dum fino]

Kaj amuza detalo: post la partio Tiger Hillarp Persson mem sendis demandon al la gazetara konferenco. Ĉu Sindarov pripensis ŝovi la peonon al ho kvar jam en la kvina movo? Tiun movon li nomis „kritika“. Sindarov honeste respondis: „Ne, fakte mi ne pripensis ĉi tiun movon.“

[EKRANO: reago gukesh „h4 estas unu el la ĉefaj movoj. Ĝi estis parto de mia preparo, sed hodiaŭ mi provis iom vigligi la ludon.“ ĉe „Kaj Gukeŝ“ dum fino]

Kaj Gukeŝ: „Ho kvar estas unu el la ĉefaj movoj. Ĝi estis parto de mia preparo — sed hodiaŭ mi provis iom vigligi la ludon.“

[EKRANO: tabulo #9 → #15 — 5… b5 6. f3 Nd7 7. h4 h6 8. g4]
[EKRANO: jaro 11 „el 98 partioj“ ĉe „dek unu“ dum 3]

Gukeŝ ŝovis la peonon al bo kvin, kaj Sindarov konstruis la tipan aranĝon per peono fo tri. Post ĉevalo do sep li ekmarŝis per la peonoj sur la reĝa flanko: ho kvar, kaj post ho ses — go kvar. Go kvar ĉi tie estas rara: dek unu el naŭdek ok majstraj partioj.

[EKRANO: tabulo #15 → #19 — 8… Bb7 9. Nge2 c5 10. a3]
[EKRANO: bildoj/03-datumbazo.png ĉe „neniu antaŭe“ dum 4]

Kuriero bo sep, ĉevalo e du, peono co kvin — kaj Sindarov ludis peonon a tri. En la majstra datumbazo de Lichess neniu antaŭe ludis ĝin en ĉi tiu pozicio.

[EKRANO: tabulo #19; surskribo: „Rilate al la malfermo ĉi tiu pozicio estas plena sukceso por Gukeŝ. Li volis batalan pozicion — kaj li ricevis ĝin!“ (Arturs Neiksans, Chess.com)]

La komentisto Arturs Neiksans ĝojis: „Rilate al la malfermo ĉi tiu pozicio estas plena sukceso por Gukeŝ. Li volis batalan pozicion — kaj li ricevis ĝin!“

[EKRANO: tabulo #19 → #20 — 10… Ngf6]
[EKRANO: jaro 26 „minutoj“ ĉe „dudek ses“ dum 3]

Kaj Gukeŝ ekpensis. Por la sekva movo — ĉevalo fo ses — li uzis dudek ses minutojn. Tio estis la plej longa pensado en la tuta partio.

---

## 3. La turo sur ho tri  (~2:30)
*RU: 11.Rh3 — 21:53; идея: g4–g5 и вскрыть линию h; на h3 ладья защищена слоном f1 (python-chess: f1–g2–h3 свободна; на h1 после g5 hxg5 hxg5 Rxh1 ладья пропала бы без размена) — то же объяснение у ChessBase и Монокруссоса (✓); 11.Rh3 — настоящая новинка (TWIC, Монокруссос); Хесс: «A ridiculous find!» (Chess.com); 11…Nb6 — 17:58; облако: 12.g5! — не сыграл, «seeing some ghosts» (Chess.com); 13.O-O-O на фланг, где …b5; короли на разных флангах → гонка пешечных атак: белые g/h (7.h4, 8.g4, 16.h5, 22.g5), чёрные a/b (5…b5, 13…b4, 15…a5, 19…a4); чёрный король НЕ рокировал (e8, потом Kd7) — поэтому «la reĝoj staras sur malsamaj flankoj», а не «arokoj»; Синдаров о …b4 (ПК 3:39); 15…a5 — естественный, но Накамура (10:03) предпочёл 15…b3! 16.Nc3 bxc2 17.Qxc2 и …h5, ChessBase (Liebig) — …h5; облако d38: 15…h5 −0,08, 15…b3 −0,07, 15…a5 0,00 (разница мала — «?» не ставить, Sesse тоже 0,00); после 16.h5 идея …h5 пропала, позже 21.hxg6 вскрыл линию h; 16.h5 — единственный шанс на активную игру (ФИДЕ); 16…Ba6 — «fine move», поле c4 коню (ФИДЕ).*

[EKRANO: tabulo #20 → #21 — 11. Rh3]
[EKRANO: jaro 22 „minutoj“ ĉe „dudek du“ dum 3]

Sindarov respondis same malrapide. Post dudek du minutoj li ludis turon ho tri — kaj tio estis la vera nova movo: la pozicio jam aperis unufoje en malpli konata partio, sed tie blanko ludis alian movon. Kial turo sur ho tri, kie ĝi ŝajne nenion faras?

[EKRANO: tabulo #21; sagoj: g4g5 ĉe „go kvin“; radio: f1 h3 ĉe „kuriero fo unu“; surskribo: „Ridinda trovaĵo!“ (Robert Hess, Chess.com)]

Blanko volas puŝi peonon go kvin kaj malfermi la linion ho. Sur ho unu la turo estus negardata, kaj post la interŝanĝo de la peonoj nigro simple prenus ĝin. Sed sur ho tri ĝin gardas la kuriero fo unu. La komentisto Robert Hess nomis la movon „ridinda trovaĵo“ — kaj tio estas laŭdo: tiel neatendita, ke oni apenaŭ kredas ĝin.

[EKRANO: tabulo #21 → #22 — 11… Nb6]
[EKRANO: bildoj/04-horlogxo.png ĉe „dek ok“ dum 4]

Gukeŝ denove pensis — dek ok minutojn — kaj ludis ĉevalon bo ses.

[EKRANO: tabulo #22; ekde „Nun la logika“; sagoj: g4g5 ĉe „go kvin“ dum 4]

Nun la logika daŭrigo estus peono go kvin — ĝuste por tio staris la turo sur ho tri. Sed Sindarov ne puŝis. Laŭ la komentistoj, li „vidis fantomojn“: li timis danĝerojn, kiuj ne ekzistis.

[EKRANO: tabulo #22 → #25 — 12. Ng3 Qc7 13. O-O-O]

Anstataŭe: ĉevalo go tri, damo co sep — kaj Sindarov faris la grandan arokon. La blanka reĝo iris al la damflanko, ĝuste tien, kie nigro jam havis peonon sur bo kvin.

[EKRANO: tabulo #25; ekde „Nun la reĝoj“; kampoj: c1 e8 ĉe „malsamaj flankoj“]

Nun la reĝoj staras sur malsamaj flankoj, kaj tio ŝanĝas ĉion.

[EKRANO: tabulo #25; ekde „En tiaj“; sagoj: g4g5 h4h5 ĉe „go kaj ho“]

En tiaj pozicioj komenciĝas vetkuro: ĉiu ludanto puŝas siajn peonojn al la reĝo de la kontraŭulo. Blanko atakas sur la reĝa flanko, kie restis la nigra reĝo, per la peonoj go kaj ho.

[EKRANO: tabulo #25; ekde „Nigro atakas“; sagoj: b5b4 a6a5 ĉe „a kaj bo“]

Nigro atakas sur la damflanko, rekte al la blanka reĝo, per la peonoj a kaj bo. La atakantaj peonoj ne staras antaŭ la propra reĝo, do ili ne malfortigas la propran defendon. Venkas tiu, kies atako alvenas pli frue — ĉi tie gravas ĉiu movo.

[EKRANO: tabulo #25 → #26 — 13… b4]

Kaj Gukeŝ tuj ekmarŝis: bo kvar!

[EKRANO: reago sindarov „Post …b4 mi komencis timi, ke mi eble staras tre malbone.“ dum fino]

Sindarov konfesis: „Post bo kvar mi komencis timi, ke mi eble staras tre malbone.“

[EKRANO: tabulo #26 → #29 — 14. axb4 cxb4 15. Na2]

Post la interŝanĝo sur bo kvar la blanka ĉevalo retiriĝis al a du. Kaj ĉi tie Gukeŝ havis elekton.

[EKRANO: tabulo #29; ekde „Laŭ Hikaru“; sagoj: b4b3 ĉe „bo tri“]

Laŭ Hikaru Nakamura, pli bona estis peono bo tri! Nigro fordonas peonon, sed malfermas la linion co rekte al la blanka reĝo — kaj sur ĝi jam staras la nigra damo.

[EKRANO: tabulo #29; ekde „Kaj poste“; sagoj: h6h5 ĉe „ho kvin“]

Kaj poste peono ho kvin fermus la reĝan flankon, kaj la blanka atako haltus. Ankaŭ ChessBase rekomendis ho kvin.

[EKRANO: tabulo #29 → #30 — 15… a5; ekde „Sed Gukeŝ“; surskribo: „La evidenta movo, kiun oni ludas en kvin sekundoj.“ (Hikaru Nakamura)]

Sed Gukeŝ elektis la plej naturan movon: peono a kvin, kiu gardas la peonon sur bo kvar. „La evidenta movo, kiun oni ludas en kvin sekundoj“, diris Nakamura. La komputilo ne vidas grandan diferencon — sed la sekva movo de blanko montris, kio perdiĝis.

[EKRANO: tabulo #30 → #31 — 16. h5; ekde „Sindarov tuj“; kampoj: h5 h6 ĉe „por ĉiam“]

Sindarov tuj ŝovis peonon ho kvin — laŭ li, lia sola ŝanco por aktiva ludo. Nun la ideo ho kvin malaperis por ĉiam, kaj poste blanko povos malfermi la linion ho per preno sur go ses.

[EKRANO: tabulo #31 → #36 — 16… Ba6 17. Bxa6 Rxa6 18. Qd3 Nc4; kampoj: c4 ĉe „co kvar“ dum 3]

Gukeŝ respondis per bona movo: kuriero a ses. La blankkampaj kurieroj interŝanĝiĝis, kaj post damo do tri la nigra ĉevalo saltis al la bela kampo co kvar — sur la flanko de la blanka reĝo.

---

## 4. Du nehomaj ideoj  (~2:00)
*RU: Синдаров хотел 19.hxg6, но увидел 19…b3!? — «insane move» (ПК 4:29–5:00); Гукеш: «computerish defence… b3 is such a cool concept» (ПК 5:27); после 19.hxg6 b3 20.Nc3! — равенство (облако 0,00; ChessBase, Монокруссос), 19.Kb1 — трансляция −0,51; облако: 19…Nxe3 20.Qxe3 g5! −0,57; Гукеш: «I saw that it's possible… so inhuman» (ПК 7:34); 20.Rc1 — Синдаров (ПК 6:37).*

[EKRANO: tabulo #36 → #116 → #117 — 19. hxg6 b3!?]

Ĉi tie Sindarov volis preni sur go ses. Sed li vidis respondon: peono bo tri! Nigro simple fordonas ankoraŭ unu peonon, por malfermi liniojn al la blanka reĝo. „Freneza movo“, li diris poste.

[EKRANO: reago gukesh „Certe ekzistis ia komputila defendo, sed por blanko ĝi aspektis tiel malfacila. …b3 estas tia bela ideo.“ dum fino]

Gukeŝ konsentis: „Certe ekzistis ia komputila defendo, sed por blanko ĝi aspektis tiel malfacila. Bo tri estas tia bela ideo.“

[EKRANO: tabulo #36 → #37 — 19. Kb1; ekde „Tial Sindarov“]

Tial Sindarov ludis pli singarde: reĝo bo unu.

[EKRANO: tabulo #37 → #113 → #115 — 19… Nxe3! 20. Qxe3 g5!]

Kaj nun Gukeŝ havis sian propran nehoman ŝancon. La komputilo proponas: ĉevalo prenas sur e tri, la damo reprenas — kaj peono go kvin! Nigro fermas la reĝan flankon, kaj la blanka atako haltas.

[EKRANO: reago gukesh „Mi vidis, ke tio eblas, sed mi simple ne povis kredi je ĝi. Unue fordoni la ĉevalon c4, poste ludi g5 — tio estas tiel nehoma.“ dum fino]

Gukeŝ vidis tion, sed ne kredis: „Unue fordoni la ĉevalon, poste ludi go kvin — tio estas tiel nehoma.“

[EKRANO: tabulo #115; sagoj: g3f5 ĉe „fo kvin“]

Kial nehoma? Post go kvin la blanka ĉevalo povas salti al fo kvin — kaj tie ĝi staras kiel monstro. Tian ĉevalon homoj timas. La komputilo — ne.

[EKRANO: tabulo #37 → #39 — 19… a4 20. Rc1; ekde „Anstataŭe li“; kampoj: c2 ĉe „co du“ dum 3]

Anstataŭe li ŝovis peonon a kvar. Kaj Sindarov trovis bonan profilaktan movon: turo co unu. La turo gardas la peonon co du — kaj nun, se nigro prenas sur e tri, la blanka damo simple prenas la turon sur a ses.

[EKRANO: reago sindarov „Nun li ne povas preni sur e3, li ne povas movi iun ajn peonon. Ankaŭ per la damo li nenion povas fari.“ dum fino]

Sindarov estis kontenta: „Nun li ne povas preni sur e tri, li ne povas movi iun ajn peonon. Ankaŭ per la damo li nenion povas fari.“

---

## 5. La reĝo marŝas  (~2:00)
*RU: 20…Kd7 — 5:06, осталось 15:15 на 20 ходов; король уходит, ладья h8 связывается с атакой; Нейксанс «That is cool!» (Chess.com); Гукеш: «missed hxg6… g5… just killing all my attacks» (ПК 14:31); сам ход — спорный: Sesse +0,33, облако +0,30, ФИДЕ: «objectively sound»; но ChessBase (Либиг), TWIC (Кроутер) и Монокруссос ставят «?» (лучше 20…Rb6 или 20…d5); решающая ошибка — 21…fxg6 (Sesse +3,30), надо 21…Rc8! — единственный ход (облако multipv: +0,10, следующий +2,06); 22.g5 hxg5 23.Rxh8 Bxh8 — Sesse +4,12; цитаты Синдарова (8:13) и Гукеша (9:21).*

[EKRANO: tabulo #39 → #40 — 20… Kd7!?; vojo: h8 g8 f8 e8 d8 c8 b8 a8 ĉe „turo ho ok“ dum 4]
[EKRANO: jaro 15 „minutoj por 20 movoj“ ĉe „dek kvin minutoj“ dum 3]

Gukeŝ pensis kvin minutojn — kaj ludis reĝon do sep! Nun al li restis dek kvin minutoj por dudek movoj. La reĝo forlasas la linion e, por ke ankaŭ la turo ho ok povu eniri la atakon.

[EKRANO: tabulo #40; ekde „Arturs Neiksans“; surskribo: „Tio estas mojosa!“ (Arturs Neiksans, Chess.com)]

Arturs Neiksans ekkriis: „Tio estas mojosa!“ Sed ĉu la movo estis bona? Ĉi tie la komentistoj malkonsentas. FIDE nomas ĝin objektive en ordo, kaj la komputilo montras nur etan avantaĝon de blanko. Sed multaj komentistoj donas al ĝi demandosignon: post la reĝa movo nigro devis trovi unu solan bonan respondon.

[EKRANO: tabulo #40 → #42 — 21. hxg6 fxg6?]

Sindarov prenis sur go ses, kaj Gukeŝ reprenis per la peono fo. Jen la decida eraro.

[EKRANO: tabulo #41 → #110 — 21… Rc8!; ekde „Necesis“]

Necesis turo co ok — la sola movo! La turo eniras la atakon, kaj nigro tenas egalan pozicion.

[EKRANO: tabulo #42 → #46 — 22. g5 hxg5 23. Rxh8 Bxh8; ekde „Post la repreno“; kampoj: h8 ĉe „turon ho ok“ dum 3]

Post la repreno per la peono fo blanko puŝas peonon go kvin, la linio ho malfermiĝas — kaj blanko interŝanĝas ĝuste la turon ho ok, tiun, kiu devis ataki. Laŭ la komputilo blanko nun havas pli ol kvar peonojn da avantaĝo. La pesilo forte kliniĝis al blanko.

[EKRANO: reago sindarov „Post la interŝanĝo de unu paro da turoj la nigra atako estas tute morta. Per tri pecoj oni neniam povas matigi ĉi tie.“ dum fino]

Sindarov: „Post la interŝanĝo de unu paro da turoj la nigra atako estas tute morta. Per tri pecoj oni neniam povas matigi ĉi tie.“

[EKRANO: reago gukesh „Mi sciis, ke post la interŝanĝo de la turoj mi verŝajne perdas, aŭ eble jam perdis. Sed ni ambaŭ havis malmulte da tempo, kaj mi pensis: jen la tempo por trukoj.“ dum fino]

Kaj Gukeŝ: „Mi sciis, ke post la interŝanĝo de la turoj mi verŝajne perdas, aŭ eble jam perdis. Sed ni ambaŭ havis malmulte da tempo, kaj mi pensis: jen la tempo por trukoj.“

---

## 6. La tempo kaj la trukoj  (~2:30)
*RU: 24.Nxb4! (облако +3,48) — Синдаров сыграл 24.Nf1 «very simple… very easy» (ПК 8:40), играл быстрее ради часов соперника; Sesse после 24.Nf1 +0,66; 24…Ra5? — ошибка Гукеша: b4 без защиты, лучше 24…Rb6 (ChessBase, Монокруссос; Sesse +0,66 → +2,77; облако: Rb6 +1,07, Ra5 +2,05); 25.Nxb4! снова; 25.Bd2 → Sesse 0,00; «probably this was my mistake», «I never believed Nxb4 is a good move» (ПК 8:40, 9:53); ФИДЕ: не хотел вскрывать линии у своего короля; 26.Bxb4 — 13:36, осталось 7:07 на 14 ходов, рассчитал равный эндшпиль (ФИДЕ); 26…Nf4 — ничейный путь, Гукеш отказался (ФИДЕ); 27.Nd2 «very solid… six minutes» (ПК 10:19); 27…Nxd2+? (Sesse +2,31; надо 27…Rc8); «very ugly… completely winning» (ПК 10:19); идея …a3/…e5 — «creating chaos» (ПК 11:42); 31…exd4 — Sesse +4,40; у Синдарова 4:03 на 9 ходов (32–40).*

[EKRANO: tabulo #46 → #103 — 24. Nxb4!; kampoj: b4 ĉe „bo kvar“ dum 3]

Kaj nun ekludis la horloĝo. Pli forta estis simple preni la peonon: ĉevalo prenas sur bo kvar! Blanko forigas la plej danĝeran nigran peonon kaj trankviligas sian reĝon.

[EKRANO: tabulo #46 → #47 — 24. Nf1; ekde „Sed Sindarov“]

Sed Sindarov volis ludi rapide, por ke al Gukeŝ restu eĉ malpli da tempo. Li elektis ĉevalon fo unu — laŭ li, „tre simpla kaj tre facila movo“. Sed la granda avantaĝo preskaŭ malaperis.

[EKRANO: tabulo #47 → #49 — 24… Ra5 25. Bd2; sagoj: a2b4 ĉe „denove“ dum 4]

Sed ankaŭ Gukeŝ eraris: li ludis turon a kvin, kaj la peono bo kvar restis sen gardo. Turo bo ses gardus ĝin. Do denove blanko povis preni sur bo kvar. Sed Sindarov rapide ludis kurieron do du. Li ne volis malfermi liniojn ĉirkaŭ sia propra reĝo. Kaj nun la pozicio estis egala.

[EKRANO: reago sindarov „Mi rapide ludis Bd2, kaj verŝajne tio estis mia eraro. Mi neniam kredis, ke Nxb4 estas bona movo.“ dum fino]

„Verŝajne tio estis mia eraro“, diris Sindarov. „Mi neniam kredis, ke la preno sur bo kvar estas bona movo.“

[EKRANO: tabulo #49 → #51 — 25… Nh5 26. Bxb4]
[EKRANO: jaro 7 „minutoj por 14 movoj“ ĉe „sep minutoj“ dum 3]

Post ĉevalo ho kvin Sindarov pensis preskaŭ dek kvar minutojn kaj finfine prenis sur bo kvar — per la kuriero. Li kalkulis, ke tio kondukas al egala finaĵo. Sed al li restis nur sep minutoj por dek kvar movoj.

[EKRANO: tabulo #51 → #96 → #100 — 26… Nf4 27. Bxa5 Nxd3 28. Bxc7 Nxc1]

Nun Gukeŝ mem povis trankvile atingi remison: per ĉevalo fo kvar preskaŭ ĉiuj pecoj interŝanĝiĝus.

[EKRANO: tabulo #51 → #53 — 26… Ra8 27. Nd2; ekde „Sed remiso“]

Sed remiso ne sufiĉis al li. Li ludis turon a ok — kaj daŭre riskis. Sindarov respondis per ĉevalo do du: „Nun almenaŭ mia pozicio estas tre solida.“

[EKRANO: tabulo #53 → #55 — 27… Nxd2+? 28. Bxd2]

Kaj Gukeŝ prenis sur do du kun ŝako. Tio estis jam lia tria eraro — kaj la pesilo denove kliniĝis al blanko. La ĉevaloj devis resti: la nigra ĉevalo pli utilis por la defendo ol la blanka por la atako. Post la repreno la blanka kuriero staras sur do du, la reĝo estas sekura — kaj la nigra atako ne plu ekzistas.

[EKRANO: reago sindarov „Mi ne atendis tiun movon. Jam de la komenco ĝi aspektis por mi tre malbela — ĉi tie blanko devus tute venki.“ dum fino]

Sindarov: „Mi ne atendis tiun movon. Jam de la komenco ĝi aspektis por mi tre malbela — ĉi tie blanko devus tute venki.“

[EKRANO: tabulo #55 → #60 — 28… Qb6 29. c3 a3 30. b4 e5!?]

Sed Gukeŝ ne rezignis. Damo bo ses, peono a tri — kaj kiam Sindarov ŝovis peonon bo kvar, subite peono e kvin!

[EKRANO: reago gukesh „Mi ĝojas, ke mi almenaŭ trovis ĉi tiun ideon kun …a3 kaj …e5, kiu simple kreas ĥaoson, kiam al li mankas tempo. Alie mi simple malrapide perdus.“ dum fino]

Gukeŝ klarigis: „Mi ĝojas, ke mi almenaŭ trovis ĉi tiun ideon kun a tri kaj e kvin, kiu simple kreas ĥaoson, kiam al li mankas tempo. Alie mi simple malrapide perdus.“

[EKRANO: tabulo #60 → #62 — 31. Bxg5 exd4]
[EKRANO: jaro 4 „minutoj por 9 movoj“ ĉe „kvar minutoj“ dum 3]

Objektive la pozicio de blanko restis gajna: post la preno sur go kvin kaj la respondo sur do kvar la komputilo montras pli ol kvar peonojn. Sed al Sindarov restis kvar minutoj por naŭ movoj.

---

## 7. La kulmino  (~2:30)
*RU: 32.e5? — 10 с (часы: 4:03 → 3:53); надо 32.Qc4! (облако +4,09; 32…d3 33.Qf7+ Kc8 34.Qd5); ФИДЕ: «might have virtually decided the match»; также 32.c4 / 32.f4 — явный перевес (ChessBase, TWIC; облако d44: +3,59 / +3,49); Кроутер: «something like the 15th best move»; не заметил, что после 32…dxe5 открывается 6-я горизонталь и ферзь b6 защищает g6 (ФИДЕ); Sesse +4,40 → +0,35; Синдаров: «he played very fast… if I had more time I'll find this» (ПК 10:51); 32…dxe5 — единственный (32…Bxe5? 33.Qxg6); 33…Qe6! — единственный (33…Bf6? 34.Qf7+), у Гукеша было 6:00 → 4:23; сам предлагает размен ферзей, которого избегал (Chess.com); Гукеш: «a little sad… burning a lot of bridges» (ПК 23:03); ничья: Синдаров предложил вместе с 41-м ходом (Chess.com).*

[EKRANO: tabulo #62 → #63 — 32. e5?]
[EKRANO: jaro 10 „sekundoj“ ĉe „dek sekundojn“ dum 3]

Kaj jen la kulmino de la partio. Sindarov pensis nur dek sekundojn kaj ŝovis peonon e kvin.

[EKRANO: tabulo #62 → #86 → #90 — 32. Qc4! d3 33. Qf7+ Kc8 34. Qd5; ekde „Pli forta“; surskribo: „32. Qc4 eble preskaŭ decidus la matĉon.“ (FIDE)]
[EKRANO: jaro 15 „plej bona movo, proksimume (Mark Crowther, TWIC)“ ĉe „dek-kvina“ dum 3]

Pli forta estis damo co kvar! Ekzemple post peono do tri venas damo fo sep kun ŝako, kaj la nigra reĝo ne havas ripozon. Tiu movo eble preskaŭ decidus la tutan matĉon. Kaj laŭ Mark Crowther el TWIC, e kvin estis proksimume nur la dek-kvina plej bona movo.

[EKRANO: tabulo #62 → #64 — 32. e5? dxe5; ekde „Post e kvin“; radio: b6 g6 ĉe „sesa horizontalo“]

Post e kvin blanko simple fordonis peonon. Sindarov preteratentis, ke post la preno sur e kvin la sesa horizontalo malfermiĝas — kaj la nigra damo sur bo ses nun gardas la peonon go ses. La takso falis de pli ol kvar peonoj al preskaŭ nulo. Jam la trian fojon la granda avantaĝo forglitis el la manoj de Sindarov.

[EKRANO: reago sindarov „Li agis ĝuste — li ludis tre rapide, ĉar se mi havus pli da tempo, mi trovus tion.“ dum fino]

Sindarov poste laŭdis sian kontraŭulon: „Li agis ĝuste — li ludis tre rapide, ĉar se mi havus pli da tempo, mi trovus tion.“

[EKRANO: tabulo #63 → #84 → #85 — 32… Bxe5? 33. Qxg6; ekde „Kaj Gukeŝ“]

Kaj Gukeŝ ne povis preni per la kuriero: tiam la blanka damo prenus sur go ses, kaj blanko venkus. La preno per la peono estis la sola movo.

[EKRANO: tabulo #64 → #66 — 33. Qc4 Qe6!; ekde „Sindarov tamen“; sagoj: c4f7 ĉe „fo sep“ dum 3]

Sindarov tamen ludis damon co kvar, minacante damon fo sep. Kaj denove Gukeŝ devis trovi la solan movon. Al li restis ses minutoj — kaj li trovis ĝin: damo e ses!

[EKRANO: tabulo #66; ekde „Ironie“; sagoj: e6c4 ĉe „interŝanĝi la damojn“]

Ironie: nun Gukeŝ mem proponis interŝanĝi la damojn — ĝuste tion, kion li evitis dum la lastaj dudek movoj.

[EKRANO: reago gukesh „Mi estis iom malĝoja, ke mi devis interŝanĝi la damojn. Sed mi sciis: mi bruligis multajn pontojn, kaj mi ĝojas, ke mi ne perdis.“ dum fino]

„Mi estis iom malĝoja, ke mi devis interŝanĝi la damojn“, li diris. „Sed mi bruligis multajn pontojn, kaj mi ĝojas, ke mi ne perdis.“

---

## 8. Fino  (~1:30)
*RU: размен ферзей, равный эндшпиль; ничья — Синдаров предложил вместе с 41-м ходом; цитаты: Синдаров «so many mistakes, not proud» (ПК 0:56), Гукеш «a lot of fun» (ПК 1:31), «having fun is part of the plan in Geneva» (ПК 17:06). Ответ на крючок из §1: весы (карточка 08, Sesse) — три ошибки Гукеша (21…fxg6, 24…Ra5, 27…Nxd2+) и три хода Синдарова, отдавших перевес (24.Nf1, 25.Bd2, 32.e5; на 24.Nf1 он потратил 2½ мин — «быстрым» не называть); Крамник щадит игроков: усталость и нервы — «happens to everyone, himself included» (World Chess); Накамура: «we cannot be super critical of the moves by either player because there's immense pressure» (его ролик youtu.be/-HwFe97SwOM, 15:14); моё мнение — самая интересная, может, лучшая партия матча. 5½:3½, осталось 5; Синдарову 2, Гукешу 3½ → 7:7, 4 → победа. Про 10-ю партию и «Гукеш ещё не выиграл ни одной» — НЕ говорим (10-я сыграна 6.12, ролик выйдет позже).*

[EKRANO: tabulo #66 → #81 — 34. Qb5+ Qc6 35. Qxc6+ Kxc6 36. cxd4+ Kd6 37. dxe5+ Bxe5 38. Kc2 Ng7 39. Be3 Ne6 40. Rd1+ Ke7 41. Rd3]
[EKRANO: jaro 41 „movoj“ ĉe „kvardek-unua“ dum 3]

La damoj forlasis la tabulon, kaj restis egala finaĵo. Kune kun sia kvardek-unua movo — turo do tri — Sindarov proponis remison, kaj Gukeŝ akceptis.

[EKRANO: reago sindarov „Ni faris tiom da eraroj. Mi ne fieras pri ĉi tiu partio, sed la pozicio estis tre malfacila.“ dum fino]

Sindarov estis memkritika: „Ni faris tiom da eraroj. Mi ne fieras pri ĉi tiu partio, sed la pozicio estis tre malfacila.“

[EKRANO: reago gukesh „Ĉi tiu partio estis tre amuza! Amuziĝi estas parto de mia plano en Ĝenevo.“ dum fino]

Kaj Gukeŝ — tute male: „Ĉi tiu partio estis tre amuza!“ Kaj: „Amuziĝi estas parto de mia plano en Ĝenevo.“

[EKRANO: bildoj/08-pesilo.png ĉe „Rigardu“]

Do kiu pravas? Rigardu la takson de la komputilo. Trifoje Gukeŝ eraris, kaj blanko ricevis grandan avantaĝon. Kaj trifoje Sindarov ĝin fordonis. Kramnik ne kulpigis la ludantojn: laceco kaj nervoj okazas al ĉiuj — ankaŭ al li mem.

[EKRANO: reago nakamura „Ni ne povas esti tro kritikaj pri la movoj de ambaŭ ludantoj, ĉar la premo estis grandega.“ ĉe „Hikaru Nakamura“ dum fino]

Objektive Kramnik pravas: tio ne estis preciza partio. Sed Hikaru Nakamura memorigis: „Ni ne povas esti tro kritikaj pri la movoj de ambaŭ ludantoj, ĉar la premo estis grandega.“

Kaj mi konsentas kun Gukeŝ. Por mi tio estis la plej interesa partio de la matĉo — eble eĉ la plej bona. Ambaŭ riskis, ambaŭ eraris sub la premo de la horloĝo, kaj preskaŭ ĝis la fino neniu sciis, kiel ĝi finiĝos.

[EKRANO: bildoj/06-poentaro.png ĉe „kvin kaj duono“]
[EKRANO: bildoj/07-bezonas.png ĉe „du poentoj“ dum 6]

Post naŭ partioj Sindarov gvidas per kvin kaj duono kontraŭ tri kaj duono, kaj restas kvin partioj. Al Sindarov sufiĉas du poentoj. Gukeŝ bezonas tri kaj duonon por egaligi kaj iri al rapidaj partioj — kaj kvar por venki.

[EKRANO: retejo]

La tutan partion kun komentoj vi trovos en mia retejo — la ligilo estas en la priskribo. Kion vi pensas, geamikoj: ĉu tio estis unu el la plej malbonaj partioj — aŭ unu el la plej bonaj? Skribu en la komentoj — prefere en Esperanto! Abonu la kanalon, kaj ĝis la venonta partio — kaj bonan ŝakludon!

---

### ⚠ Kontrolendaj punktoj
- ✂ **Longeco: ~2 300 vortoj (≈18½ min) — la plej longa skripto ĝis nun** (07: 1 728). 6.12 (2-a revizio): teasero (§0, ~45 v.) + nova kadro — „la plej malbona aŭ la plej bona?“ (§1 → §8), la pesilo tra la tuta partio, karto 08; forigitaj: Spasskij 1966, Svidler ×2, „Kurioze…“ pri 19.hxg6, 32.c4/f4, Lasker/Kasparov/Anand, la frazo pri la 10-a partio. Se necesas plu: la respondo de Gukeŝ pri h4 (§2, ~25 v.), la citaĵo de Neiksans (§2, ~30 v.), „Nun almenaŭ mia pozicio estas tre solida“ (§6), „Li agis ĝuste…“ (§7). NE forigi: 10.a3 / 11.Rh3 nova, 20… Kd7 pridisputata, 21… Rc8 sola movo, 24… Ra5 eraro, la ses svingoj de la pesilo.
- ✓ **La pesilo (karto 08, §5–§8)** — Sesse (`evals.json[0:82]`): 21… fxg6 +3,30 → 24.Nf1 +0,66 → 24… Ra5 +2,77 → 25.Bd2 0,00 → 27… Nxd2+ +2,31 → 31… exd4 +4,40 → 32.e5 +0,35. Nigro neniam staris pli bone (minimumo −0,07) — do ne diru „jen unu, jen la alia povis venki“. „Grandan avantaĝon“, ne „gajnan“, por +2,3…+2,8. Horloĝo: 24.Nf1 — 2½ min, 25.Bd2 — 33 s, 32.e5 — 10 s (ne diru „ĉiufoje rapide“; §6 „volis ludi rapide“ — lia motivo laŭ la gazetara konferenco 8:40, ne la fakta tempo).
- ✓ **Ashley kaj Kramnik (§1, §8)** — World Chess, 6.12 („Gukesh and Sindarov got the best reviews of the match“): Maurice Ashley „the craziest game so far“; Kramnik „one of the worst of all world championship match games in many years“, „Just quiet horror“, li kontrolis per motoro, kulpigis lacecon kaj nervojn, „happens to everyone, himself included“. „Por mi … la plej interesa, eble eĉ la plej bona“ — via opinio (unua persono).
- ✓ **„neniu antaŭe respondis 1. e4 per 1… g6 en matĉo por la mondĉampioneco“** — Chess.com kaj ChessBase („the first instance of 1...g6 in response to 1.e4 in the 140-year history“). (✂ en la teksto ne plu: Spasskij 1966 — partioj 12 kaj 16 kontraŭ Petrosjan, aliaj vicordoj: 1.Nf3 g6 2.c4 kaj 1.d4 g6 2.e4; Spasskij malantaŭis 4½–6½ kaj 7–8; ambaŭ ½–½ — tabelo de ChessBase.)
- ✓ **„ŝatata movo“ 1.e4** — FIDE („Sindarov’s favourite 1.e4“).
- ✓ **„244 el preskaŭ 7 000“, „11 el 98“, 10.a3: 0 el 8** — `esploro/masters.json` (majstra datumbazo de Lichess; antaŭe 8 partioj: 10.Ng3 3, 10.dxc5 3, 10.h5 1, 10.O-O-O 1). **La vera novaĵo — 11.Rh3**: TWIC ($146) kaj Monokroussos (N); la pozicio post 10… Ngf6 aperis en Alanic – Stany, Liffre 2015 (11.Ng3). Ne diru „10.a3 estis nova movo“.
- ✓ **„Tiger Modern“, Tiger Hillarp Persson** — Chess.com. Lia demando pri 5.h4 („critical“) — gazetara konferenco 19:28 (per Mike Klein). ⚠ „sveda“ — laŭ Chess.com/ĝenerale konata; „Svedio“ en la surskribo.
- ✓ **Kial Rh3** — post 12.g5 hxg5 13.hxg5 la turo h3 estas gardata de Bf1 (f1–g2–h3 libera), turo sur h1 estus negardata (Rxh1 sen repreno). Konfirmas ChessBase („to have the rook defended by the bishop on f1 should the h-file open following a potential g4-g5 advance“) kaj Monokroussos („The point is to defend the rook“).
- ✓ **Horloĝoj** (elsendo de Lichess, `partio-9.pgn`): 10… Ngf6 25:56 (parole „dudek ses“); 11.Rh3 21:53 („dudek du“); 11… Nb6 17:58 („dek ok“); 20… Kd7 5:06, poste 15:15 por 20 movoj; 26.Bxb4 13:36 („preskaŭ dek kvar“), poste 7:07 por 14 movoj; 31.Bxg5 → 4:03 por 9 movoj (32–40); 32.e5 4:03 → 3:53 = ~10 s (⚠ la horloĝoj de la elsendo povas esti malprecizaj je kelkaj sekundoj); 32… dxe5 → 6:00, 33… Qe6 → 4:23.
- ✓ **Taksoj parole** (Sesse, `esploro/sesse.json`, = la skalo): 21… fxg6 +3,30; 23… Bxh8 +4,12 („pli ol kvar“); 24.Nf1 +0,66; 25.Bd2 0,00 („egala“); 27… Nxd2+ +2,31; 31… exd4 +4,40 („pli ol kvar“); 32.e5 +0,35, 32… dxe5 +0,04 („preskaŭ nulo“). Alternativoj (24.Nxb4, 21… Rc8, 32.Qc4) — nur vorte, sen nombroj.
- ✓ **20… Kd7 — pridisputata** — nubo +0,30, Sesse +0,33; FIDE: „objectively sound“; ChessBase (Liebig), TWIC (Crowther), Monokroussos: „?“. La decida eraro — 21… fxg6 (nubo +2,10, Sesse +3,30) anstataŭ la sola movo 21… Rc8 (+0,10; multipv: la dua plej bona +2,06).
- ✓ **24… Ra5 — eraro de Gukeŝ** — Sesse +0,66 → +2,77; nubo d28: 24… Rb6 +1,07, 24… Ra5 +2,05; ChessBase kaj Monokroussos: 24… Rb6.
- ✓ **„Proksimume nur la 15-a plej bona movo“** — Crowther (TWIC). (✂ 32.c4 / 32.f4 — nubo d44: +3,59 / +3,49; ChessBase, TWIC — en la teksto ne plu.)
- ✂ **Svidler pri Rh3 kaj pri 26.Bxb4** — forigita 6.12 (nur ChessBase/Liebig, rerakonto; restas en `analizo.pgn`).
- ✓ **15… a5 / 15… b3 (§3)** — nubo d38: 15… h5 −0,08, 15… b3 −0,07, 15… a5 0,00 (Sesse 0,00) — eta diferenco, do „laŭ Nakamura“, ne „eraro“. Nakamura 10:03 („the obvious move… five seconds… I would have preferred b3, knight c3, takes takes and again h5“); ChessBase/Liebig: „...h5 would also have had its merits“. Teasero §0 + vetkuro de peonoj (§3, malsamaj flankoj; nigro NE arokis — e8, poste Kd7).
- ⚠ **Nakamura (§8)** — lia video youtu.be/-HwFe97SwOM, 15:14: „at this point again we cannot be super critical to moves by either player because there's immense pressure at this point, much more pressure on Sindarov than Gukesh“ (whisper beam 5, kontrolita 2-foje; dirita ĉe 24.Nf1 — pri la tuta fazo de tempomanko). En la priskribo: la ligilo al lia video.
- ⚠ **Kramnik** — nur World Chess (citaĵoj el lia afiŝo); tradukitaj el la angla. Foto: kramnik11 (2011). La `reago` ne montras fonton → en la priskribo: World Chess (Kramnik, Ashley).
- ✓ **24.Nxb4 / 25.Nxb4** — nubo +3,48 / +2,15; „ne volis malfermi liniojn ĉirkaŭ sia reĝo“ — FIDE („never seriously considered opening lines around his own king“).
- ✓ **26… Nf4 — remisa vojo** — FIDE („drawish path“); nubo 0,03.
- ✓ **32.Qc4 „eble preskaŭ decidus la matĉon“** — FIDE („might have virtually decided the match“); nubo +4,09 (32… d3 33.Qf7+ Kc8 34.Qd5).
- ✓ **Sola movo 32… dxe5 kaj 33… Qe6** — nubo: 32… Bxe5? +5,00; 33… Rf8? +7,46, 33… Bf6? +8,65.
- ✓ **Remizo per la 41-a movo** — Chess.com („Sindarov offered a draw with his 41st move“) + gazetara konferenco 15:40.
- ⚠ **Citaĵoj** — tradukitaj el `analizo.pgn` (laŭ Chess.com kaj la registraĵo youtu.be/YwTBt-z5Oes, whisper); aŭskultu antaŭ la registrado: 1:31 „not a mainstream opening“; 3:39 …b4; 4:29–5:27 b3; 6:37 Rc1; 7:34 „inhuman“; 8:13 „three pieces“; 8:40 Nf1/Bd2; 9:21 „time for tricks“; 9:53 Nxb4; 10:19 Nd2/Nxd2; 10:51 „he played very fast“; 11:42 „chaos“; 0:56 „not proud“; 17:06 „having fun“; 23:03 „burning bridges“. „Neiksans“ kaj „Hess“ — nur Chess.com.
- ⚠ **„La komputilo proponas“ 19… Nxe3 20.Qxe3 g5** — nubo −0,24; Gukeŝ mem diris, ke la nubo (engine) montris ĝin (ПК 7:34).
- ✓ **Aritmetiko** — 5½:3½; venko = 7½: Sindarov bezonas 2 el 5; Gukeŝ 3½ → 7:7 (rapidaj partioj), 4 → 7½:6½.
- ✓ **10-a partio — Gukeŝ blanke** — faktoj.md (Chess.com; koloroj laŭ la PGN). La daton ne nomas (la video eble aperos post ĝi).
- ✂ **Ceremonio de la unua movo** — Cédric Decrue (Salesforce Svislando) kaj Martin Kallen (UEFA Events) (FIDE) — ne uzita.
- ✂ **Spasskij – Petrosjan 1966** — konfirmita de ChessBase (vd. supre), sed en la teksto ne plu.
