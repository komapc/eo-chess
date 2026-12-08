# Video 11 — Partio 11: Sindarov – Gukeŝ, 0–1

> Titolo (proponoj, sen rezulto): „Sindarov – Gukesh, partio 11: kiam remiso egalas malvenkon | Ŝaka mondĉampioneco 2026 · Esperanto“ (angle: „Sindarov – Gukesh, game 11: when a draw means defeat | WCC 2026 (Esperanto)“). Alternativoj (Gemini): „…partio 11: unu movo en 14 sekundoj“, „Kiomfoje oni povas rifuzi remison?“.
> MALNETO por via redaktado (8.12.2026; kadro, strukturo kaj riskoj — konsultitaj kun Gemini). Pura legokopio: `skripto-legado.txt` (`python3 -I tools/legado.py videos/11-partio-11`).
> `[EKRANO: tabulo #N]` = la nodo N kiel en https://eo.chess.lipu.dev/partioj/11/#N: #0–#136 — la partio (post N duonmovoj); variantoj: 54. Rf5 Re6 55. Ke2 Ke7 56. Rd5 — #137–#141 (el #106) · 42. Qe6 Qb1+ 43. Kf2 Rb7 44. d7 Rb2+ 45. Kg3 Qg1+ 46. Kf3 Qf1+ — #142–#151 (el #82) · 41. Qe4! Qd8 42. Rh2 Qg8 43. Qh1 — #152–#156 (el #80) · 21… c5 22. b5 Kg7 23. Nb2 c4 — #157–#161 (el #41) · 21… c5 22. bxc5? Nxc5 23. Nxc5 Rxc5 — #162–#166 (el #41) · 20… c5 21. bxc5 Nxc5? 22. Qxc5! Qxc5 23. Nxc5 — #167–#172 (el #39) · 20… c5 21. bxc5 Rac8 22. a6 b6 23. c6 Nb8 — #173–#179 (el #39) · 7. e4! dxe4 8. dxe4 Bg4 9. h3 Bxf3 10. Qxf3 — #180–#186 (el #12) · 8… Nxe4 9. Nxe4 Bxe4 — #187–#189 (el #182). Ne aldonu variantojn al `analizo.pgn` (la numeroj ŝoviĝus; la paĝo jam estas publika).
> **Kadro** (ideo de la aŭtoro, 8.12): por Gukeŝ remiso = preskaŭ malvenko en la matĉo. Li riskas per 11… g5, mem plibonigas la blankan strukturon per 27… Rxd3 (por ke Sindarov havu kialon riski), kaj TRIFOJE evitas la ripetadon (49… e4, 53… Kd7, 62… Ke5). Sindarov ludas por remiso — kaj perdas per movo de 14 sekundoj.
> **Oferoj — ĉiam kun „!“**: 33. d5! (peono; glumarko por peono ne ekzistas — nur `jaro`). Ankaŭ en `analizo.pgn`.
> La bildoj (`bildoj/…`) — `.venv/bin/python -I tools/cards_11.py videos/11-partio-11/bildoj` (faritaj 8.12; `05-pesilo` el `evals.json`: nubo de Lichess + Sesse). Enhavo: `00a-remiso.png` (grande „REMISO = MALVENKO?“, sube 6 : 4 · „4 partioj restas“), `00b-ripetado.png` (grande „3×“ + „LI RIFUZAS LA RIPETADON“, sub ĝi 49… e4 · 53… Kd7 · 62… Ke5 — sen nomo), `00c-14-sekundoj.png` (grande „14 s“ + „54. ?“ — sen la movo), `01-ludantoj.png`, `02-partioj-1-10.png` (6 : 4; partioj 5 kaj 6 — venkoj de Sindarov, la aliaj — remisoj; Gukeŝ — 0 venkoj), `02b-malfermoj.png` (tabelo 1–11 kiel en v10, plus la vico 11: Sindarov — 1. Nf3, reĝa hinda atako, „?“; la vicoj 5 kaj 11 elstarigitaj), `03-datumbazo.png` (6. Nc3: 4 el 166 · 7. Qe1: 0), `05-pesilo.png` (Sesse + la nubo de Lichess post ĉiu movo: 0,00 ĝis 53… Kd7, post 54. Rc4 −4,87, poste mato), `06-poentaro.png` (6 : 5), `07-bezonas.png` (Sindarov: 1½ el 3 · Gukeŝ: 2 → 7:7, 2½ → venko), `08-klubo.png` („PERDIS LA TITOLON SEN EĈ UNU VENKO“: Lasker 1921 · Kasparov 2000 · Anand 2013). Fotoj: gukesh, sindarov, svidler, polgar, sxipov (`data/fotoj/homoj.json`); kasparov kaj anand13 ankaŭ ekzistas.
> **Mallongaj videoj** (ideoj): (1) „La turo sen loko“ — #106: kie stari la turo? (solvo: 54. Rf5; ludita 54. Rc4?? en 14 sekundoj); (2) „La vojo de solaj movoj“ — 42. Qe6 (Stockfish: el 25 movoj tenas nur 2); (3) „Trifoje li rifuzis remison“ — 49… e4, 53… Kd7 kaj 62… Ke5.
> Fakoj: a, bo, co, do, e, fo, go, ho. Fontoj — nur sur la ekrano kaj en la priskribo, ne parole. `⚠` = kontrolu. `✂` = forigebla. Taksoj parole — nur por luditaj pozicioj: Sesse (arkivo `esploro/sesse-historio.json`, 121 el 137 pozicioj, profundo 41–112; mankas la duonmovoj 101–110 = 51. Ke1 … 55… Rxa5) kaj la nubo de Lichess (`esploro/cloud-eval.json`) por la mankantaj.
> La partio: 1.Nf3 d5 2.g3 Nf6 3.Bg2 c6 4.d3 Bf5 5.O-O Nbd7 6.Nc3 h6 7.Qe1 e5 8.e4 dxe4 9.Nxe4 Nxe4 10.dxe4 Be6 11.b3 g5!? 12.Qc3 f6 13.Be3 Bd6 14.Ne1 h5 15.h3 Bc7 16.Nd3 Bb6 17.b4!? Bxe3 18.fxe3 Qe7 19.a4 O-O 20.a5 Rac8 21.Rfd1 Rc7 22.Nc5 Nxc5 23.bxc5 Rd8 24.Rd3 Rcd7 25.Rad1 Kf8 26.Kh2 Kg7 27.Qb4 Rxd3 28.cxd3 Qc7 29.Rd2 Rd7 30.Kg1 Rf7 31.Qc3 b6 32.d4 bxc5 33.d5! cxd5 34.exd5 Bd7 35.d6 Qc8 36.Bd5 Be6 37.Qc4 Bxd5 38.Qxd5 Rd7 39.g4! hxg4 40.hxg4 c4 41.Rh2 Qb7! 42.Qxb7?! Rxb7 43.Rc2 Kf7 44.Rxc4 Ke6 45.Rc6 Rd7 46.Kf2 Rxd6 47.Rc5 Rd5 48.Rc6+ Rd6 49.Rc5 e4 50.Ke2 a6 51.Ke1 Rd5 52.Rc6+ Rd6 53.Rc5 Kd7 54.Rc4?? Rd5! 55.Rxe4 Rxa5 56.Rd4+ Kc6 57.e4 Ra2 58.Kf1 a5 59.Rc4+ Kd6 60.Rd4+ Kc6 61.Rc4+ Kd6 62.Rd4+ Ke5 63.Rd5+ Kxe4 64.Rf5 a4 65.Rxf6 a3 66.Ra6 Kf3 67.Kg1 Kxg4 68.Ra5 Kf4 0–1

---

## 0. Teasero  (~0:20)
*RU: холодное начало до приветствия, результат НЕ называем, кто ошибся — тоже. Три крупные карточки поверх притушенной доски (как в v9/v10). Рамка автора: ничья для Гукеша = поражение; дважды отказ от повторения; партию решает ход за 14 с.*

[EKRANO: bildoj/00a-remiso.png]

Por la mondĉampiono eĉ remiso en ĉi tiu partio estus preskaŭ malvenko.

[EKRANO: bildoj/00b-ripetado.png]

Trifoje la movoj komencas ripetiĝi — kaj trifoje li rifuzas la remison.

[EKRANO: bildoj/00c-14-sekundoj.png]

Kaj la plej longan partion de la matĉo decidas unu movo, ludita en dek kvar sekundoj. Kiu ĝin ludos?

---

## 1. Enkonduko  (~0:45)
*RU: после 10 партий 6:4; Синдаров выиграл 5-ю и 6-ю, остальные 8 — ничьи; у Гукеша ни одной победы. Арифметика: при ничьей 4½:6½ → Гукешу нужно 2½ из 3 только для 7:7. Синдарову хватает ничьих (4 ничьи = 8:6). Вопрос рамки — ответ в §6–§7. Результат не называем.*

[EKRANO: bildoj/01-ludantoj.png]

Saluton, karaj ŝakemaj geesperantistoj, kaj bonvenon al la kanalo Ŝakludo!

[EKRANO: bildoj/02-partioj-1-10.png]
[EKRANO: jaro 0 „venkoj de Gukeŝ“ ĉe „eĉ unu“ dum 3]

Post dek partioj Sindarov gvidas per ses kontraŭ kvar. Li venkis en la kvina kaj la sesa partioj, ĉiuj aliaj finiĝis remise — kaj la mondĉampiono Gukeŝ ankoraŭ ne venkis eĉ unu partion. Restas kvar.

[EKRANO: tabulo #0]

Kial remiso estus preskaŭ malvenko? Post ĝi Gukeŝ devus akiri du poentojn kaj duonon el la lastaj tri partioj — nur por egaligi. Al Sindarov sufiĉas remisoj. Do la demando de ĉi tiu partio: kiel venki kontraŭ homo, al kiu sufiĉas remiso — kaj kiu ludas ĝuste por remiso?

---

## 2. Seka malfermo kaj riska respondo  (~3:00)
*RU: 1.Nf3 — второй раз в матче (5-я партия, победа); в 4 из 5 белых — 1.e4; Свидлер: «сухая, неамбициозная игра — не его стихия» (World Chess). 3…c6 (в 5-й 3…c5). 7.Qe1 — 0 партий в базе мастеров; облако: 7.e4 +0,34 (лучший; в подварианте 8…Nxe4 чёрные выигрывают пешку, но равенство); Синдаров: «думал сыграть, но не верю в сильную атаку». 11…g5!? — 14:24; рискованно (пешка не вернётся, слабость f5, рокировка опасна), но Гукешу нужна борьба (ChessBase India: «all in»); облако: ход не ошибка (+0,15). Цель — Bb6 и размен чернопольных (ФИДЕ) → 17…Bxe3. 14.Ne1 — до …g4; путь e1–d3–c5; облако +0,14 → 0,00. 17.b4!? — сдвоенные e; Синдаров: «ок для белых» (TWIC). Полгар (Chess.com). 19…O-O — 29:57, самое долгое раздумье; Гукеш недоволен (ПК).*

[EKRANO: tabulo #0 → #1 — 1. Nf3]
[EKRANO: bildoj/02b-malfermoj.png ĉe „nur unufoje“ dum 5]

Sindarov komencis per ĉevalo fo tri. En kvar el siaj kvin antaŭaj partioj kun la blankaj figuroj li ludis peonon e kvar — kaj ĉevalon fo tri nur unufoje, en la kvina partio. Tiun partion li venkis.

[EKRANO: reago svidler „Tio ne estas la natura medio de Javokhir. Tia vere seka, neambicia ludo kun la blankaj pecoj ne estas tio, kion li kutime faras.“ ĉe „Peter Svidler“ dum fino]

Sed la stilo estis alia. La komentisto Peter Svidler diris: „Tio ne estas la natura medio de Javokhir. Tia vere seka, neambicia ludo kun la blankaj pecoj ne estas tio, kion li kutime faras.“

[EKRANO: tabulo #1 → #6 — 1… d5 2. g3 Nf6 3. Bg2 c6; sagoj: c7c5 ĉe „co kvin“ dum 2]

Ĝis la tria movo ĉio estis kiel en la kvina partio. Sed tiam Gukeŝ ludis peonon co kvin — nun li elektis la pli trankvilan co ses.

[EKRANO: tabulo #6 → #13 — 4. d3 Bf5 5. O-O Nbd7 6. Nc3 h6 7. Qe1]
[EKRANO: bildoj/03-datumbazo.png ĉe „neniu“ dum 5]

Post kelkaj movoj venis la unua nova movo: damo e unu. En la majstra datumbazo de Lichess neniu ludis ĝin en ĉi tiu pozicio. La damo subtenas la puŝon de la peono e.

[EKRANO: tabulo #12 → #186 — 7. e4! dxe4 8. dxe4 Bg4 9. h3 Bxf3 10. Qxf3; ekde „Pli forta“; sagoj: e2e4 ĉe „tuj“ dum 3]
[EKRANO: reago sindarov „Mi vere pensis ludi ĝin, sed mi ne kredas, ke tie povas esti tre forta atako.“ ĉe „Sindarov pripensis“ dum fino]

✂ Pli forta laŭ la komputilo estis tuj peono e kvar, eĉ kun ofero de peono. Sindarov pripensis ĝin: „Mi vere pensis ludi ĝin, sed mi ne kredas, ke tie povas esti tre forta atako.“

[EKRANO: tabulo #13 → #22 — 7… e5 8. e4 dxe4 9. Nxe4 Nxe4 10. dxe4 Be6 11. b3 g5!?]
[EKRANO: jaro 14 „minutoj“ ĉe „dek kvar“ dum 3]
[EKRANO: tabulo #22; ekde „Riska movo“; kampoj: f5 ĉe „fo kvin“ dum 3]

Post interŝanĝoj en la centro Gukeŝ pensis dek kvar minutojn kaj ludis peonon go kvin. Riska movo! Tiu peono neniam povos reveni, la kampo fo kvin malfortiĝas, kaj aroki al la reĝa flanko fariĝas danĝere. Gukeŝ tion bone scias. Sed li bezonas batalon — per trankvila ludo li ne venkos.

[EKRANO: tabulo #22; ekde „Kaj la ideo“; vojo: f8 d6 c7 b6 ĉe „bo ses“ dum 4]

Kaj la ideo: kuriero al bo ses, por interŝanĝi la malhelkampajn kurierojn. Tio poste okazis.

[EKRANO: tabulo #22 → #27 — 12. Qc3 f6 13. Be3 Bd6 14. Ne1; vojo: f3 e1 d3 c5 ĉe „tra do tri“ dum 4]

Sindarov respondis solide. Lia ĉevalo retiriĝis al e unu, antaŭ ol peono go kvar forpelos ĝin, kaj poste — tra do tri — celis la kampon co kvin. Solida, sed pasiva movo: laŭ la nubo de Lichess blanko perdis sian etan avantaĝon. Sed kun ses kontraŭ kvar Sindarov ne bezonas riski.

[EKRANO: tabulo #27 → #35 — 14… h5 15. h3 Bc7 16. Nd3 Bb6 17. b4!? Bxe3 18. fxe3; kampoj: e3 e4 ĉe „duoblajn peonojn“ dum 3]

La kurieroj interŝanĝiĝis, kaj blanko ricevis du peonojn sur la vertikalo e — duoblajn peonojn. Laŭ Sindarov tio estas en ordo por blanko.

[EKRANO: tabulo #35 → #37 — 18… Qe7 19. a4]
[EKRANO: reago polgar „Kompreneble blanko ne havas ambicion — la ambicio estas fari remison!“ ĉe „Judit Polgár“ dum fino]

Judit Polgár, komentante, diris rekte: „Kompreneble blanko ne havas ambicion — la ambicio estas fari remison!“

[EKRANO: tabulo #37 → #38 — 19… O-O; kampoj: f6 g5 h5 ĉe „antaŭ sia reĝo“ dum 3]
[EKRANO: jaro 30 „minutoj“ ĉe „tridek“ dum 3]

Kaj Gukeŝ pensis tridek minutojn — la plej longe en la tuta partio — kaj arokis al la reĝa flanko, malgraŭ la peonoj fo ses, go kvin kaj ho kvin antaŭ sia reĝo.

[EKRANO: reago gukesh „Mi ne estis kontenta pri tio, kion mi ludis en la partio, sed mi simple ne vidis, kion alian fari.“ dum fino]

Li poste konfesis: „Mi ne estis kontenta pri tio, kion mi ludis en la partio, sed mi simple ne vidis, kion alian fari.“

---

## 3. La kampo co kvin kaj la provoko  (~2:30)
*RU: 20…c5 сразу — жертва пешки: c5 бьют Qc3 и Nd3, защищает только Qe7; 21…Nxc5? 22.Qxc5! (облако: 20…c5 всё равно ≈ равенство — в озвучке не нужно). После 20…Rac8 21…c5 уже можно: 22.bxc5? Nxc5 23.Nxc5 Rxc5 (−1,78), поэтому 22.b5; облако: 21…c5 лучший (−0,14). Почему Гукеш сыграл 21…Rc7 — источники молчат (в озвучке не гадаем). 22.Nc5 + 23.bxc5 закрепили c6; чёрные освободятся только через 31…b6 32.d4 bxc5. 27…Rxd3 — мотив по комментаторам (автор: Шипов; текста не нашёл ⚠); Синдаров сам видел план d4 (ChessBase India). Цитата Синдарова о Qb4/Qc3 — Chess.com.*

[EKRANO: tabulo #38 → #39 — 20. a5; sagoj: c6c5 ĉe „co kvin“ dum 3]

Nun nigro volis liberigan puŝon: peonon co ses al co kvin. Sed tuj ĝi ne funkciis.

[EKRANO: tabulo #39 → #172 — 20… c5 21. bxc5 Nxc5? 22. Qxc5! Qxc5 23. Nxc5; ekde „Se peono co kvin“; sagoj: c3c5 d3c5 ĉe „du blankaj pecoj“ dum 4]

Se peono co kvin, blanko prenas per la peono, kaj la kampon co kvin atakas du blankaj pecoj — la damo kaj la ĉevalo. Nigro defendas ĝin nur per la damo: se la ĉevalo reprenas, blanko gajnas ĝin. Do peono co kvin estus simple ofero de peono.

[EKRANO: tabulo #41 → #166 — 21… c5 22. bxc5? Nxc5 23. Nxc5 Rxc5; ekde „Sed post turo co ok“; radio: c8 c5 ĉe „sur la vertikalo co“]

Sed post turo co ok ĉio ŝanĝiĝis: nun la turo staras sur la vertikalo co. Post la sama interŝanĝo nigro reprenus per la turo. Laŭ la nubo de Lichess peono co kvin nun estis eĉ la plej bona movo.

[EKRANO: tabulo #41 → #45 — 21… Rc7 22. Nc5 Nxc5 23. bxc5; kampoj: c5 c6 ĉe „fiksas“ dum 4]

Sed Gukeŝ ludis turon co sep — kaj Sindarov tuj okupis la kampon mem: ĉevalo co kvin, interŝanĝo, kaj nun la blanka peono co kvin fiksas la nigran peonon co ses. La liberiga puŝo ne plu eblas.

[EKRANO: tabulo #45 → #53 — 23… Rd8 24. Rd3 Rcd7 25. Rad1 Kf8 26. Kh2 Kg7 27. Qb4]

Sekvis longa trankvila danco: turoj sur la vertikalo do, reĝoj tien kaj reen. Kaj tiam Gukeŝ faris interesan decidon.

[EKRANO: tabulo #53 → #55 — 27… Rxd3 28. cxd3; sagoj: c2d3 ĉe „la peono co“ dum 3]
[EKRANO: tabulo #55; ekde „Tiel la blanka“; sagoj: d3d4 ĉe „peonon do kvar“ dum 3]

Li mem interŝanĝis la turojn sur do tri — kaj Sindarov reprenis per la peono co. Tiel la blanka strukturo pliboniĝis: la peono iris al la centro, la duoblaj peonoj ricevis apogon, kaj blanko ekhavis klaran planon — peonon do kvar.

[EKRANO: tabulo #55; surskribo: „Por Gukeŝ remiso ≈ malvenko“ (Sergej Ŝipov)]

Kial Gukeŝ donis tion al la kontraŭulo? Komentistoj, ekzemple Sergej Ŝipov, klarigis: por Gukeŝ remiso estas preskaŭ malvenko. Se blanko havas nenion por ludi, Sindarov simple sidos. Sed se blanko havas planon — eble li volos ludi por venko. Kaj riski.

[EKRANO: reago sindarov „Mi vidis ĉi tiun ideon kun Rd3 kaj Rd1, kaj ie mi povas ludi d4.“ dum fino]

Kaj Sindarov vere vidis tiun planon: „Mi vidis ĉi tiun ideon kun turo do tri kaj turo do unu, kaj ie mi povas ludi do kvar.“

[EKRANO: tabulo #55 → #63 — 28… Qc7 29. Rd2 Rd7 30. Kg1 Rf7 31. Qc3 b6 32. d4; sagoj: b6c5 ĉe „bo ses“ dum 3]
[EKRANO: reago sindarov „Mi sentas, ke hodiaŭ tio estas mia eraro! Se mi volas remison, mi simple ludas Qb4, Qc3 — nigro neniam povas batali.“ ĉe „Poste li mem“ dum fino]

Gukeŝ fine atakis la peonon co kvin per peono bo ses, kaj Sindarov defendis ĝin per do kvar. Poste li mem diris: „Mi sentas, ke hodiaŭ tio estas mia eraro! Se mi volas remison, mi simple ludas damon bo kvar, damon co tri — nigro neniam povas batali.“

---

## 4. Ofero kontraŭ la horloĝo  (~1:40)
*RU: 32…bxc5 33.d5! — 15 с; у Гукеша 12 мин на 8 ходов до 40-го (Chess.com); Полгар: «ход Синдарова!»; Chess.com «!?», ChessBase India «?!». Компенсация — далеко продвинутая проходная d6 (ФИДЕ), блокада d7/d8; облако 0,00 до 41-го хода. Гукеш: «крепость… а тут шанс — захватывающе» (Chess.com). 36.Bd5 — 14:51. 39.g4! — лучший (Chess.com); после 39…hxg4 у Гукеша 0:42 на 40-й ход (у Синдарова после 39-го 2:09). Синдаров: «ошибся, начав играть на его время» (Chess.com).*

[EKRANO: tabulo #63 → #64 — 32… bxc5; sagoj: d4c5 ĉe „simple reprenus“ dum 3]

Nigro prenis sur co kvin. Normale blanko simple reprenus per la peono do.

[EKRANO: tabulo #64 → #65 — 33. d5!; sagoj: d4d5 ĉe „peonon do kvin“ dum 3]
[EKRANO: jaro 15 „sekundoj“ ĉe „dek kvin“ dum 3]
[EKRANO: jaro 12 „minutoj por 8 movoj“ ĉe „dek du minutoj“ dum 3]

Sed Sindarov, en nur dek kvin sekundoj, ludis peonon do kvin! Li oferas peonon. Kaj rigardu la horloĝon: al Gukeŝ restis nur dek du minutoj por ok movoj ĝis la kontrolo de la tempo.

[EKRANO: reago polgar „Movo de Sindarov!“ ĉe „Judit Polgár“ dum fino]

Judit Polgár tuj ekkriis: „Movo de Sindarov!“

[EKRANO: tabulo #65 → #69 — 33… cxd5 34. exd5 Bd7 35. d6; ekde „Kion blanko ricevas“; vojo: d4 d5 d6 ĉe „do ses“ dum 4; kampoj: d7 d8 ĉe „por bloki“ dum 4]

Kion blanko ricevas por la peono? Post interŝanĝo sur do kvin la blanka peono iras al do ses — libera peono, nur du paŝojn de la damiĝo. Ĝi premas la tutan nigran pozicion: nigro devas teni pecojn sur do sep kaj do ok por bloki ĝin, kaj tiuj pecoj ne povas helpi aliloke. Laŭ la nubo de Lichess la kompenso estas ĝuste sufiĉa: la takso restas nulo.

[EKRANO: reago gukesh „Mi pensis, ke estas nenio: li simple sidos trankvile, estas fortikaĵo, remiso. Havi iujn komplikaĵojn, iun malproksiman ŝancon puŝi por venko — tio estis vere ekscita.“ dum fino]

Kaj Gukeŝ? Li ĝojis: „Mi pensis, ke estas nenio: li simple sidos trankvile, estas fortikaĵo, remiso. Havi iujn komplikaĵojn, iun malproksiman ŝancon puŝi por venko — tio estis vere ekscita.“

[EKRANO: tabulo #69 → #79 — 35… Qc8 36. Bd5 Be6 37. Qc4 Bxd5 38. Qxd5 Rd7 39. g4! hxg4 40. hxg4]
[EKRANO: jaro 42 „sekundoj“ ĉe „kvardek du“ dum 3]

Sindarov pensis dek kvin minutojn kaj ludis kurieron do kvin; la kurieroj interŝanĝiĝis, kaj per peono go kvar — la plej bona movo — li malfermis la reĝan flankon. Post la preno al Gukeŝ restis nur kvardek du sekundoj por la kvardeka movo!

[EKRANO: tabulo #79 → #80 — 40… c4]
[EKRANO: reago sindarov „Mi eraris, kiam mi komencis ludi kontraŭ lia horloĝo.“ ĉe „Sindarov poste“ dum fino]

Li sukcesis: peono co kvar, kaj ambaŭ ludantoj ricevis pliajn tridek minutojn. Sindarov poste diris: „Mi eraris, kiam mi komencis ludi kontraŭ lia horloĝo.“

---

## 5. La mallarĝa vojo  (~2:15)
*RU: 41.Rh2 — 12 мин; Синдаров: «надо было сначала 41.Qe4!, она убивает партию» (Chess.com) — поворотный момент (TWIC). 41…Qb7! — 26:14, после хода 5 мин (+30 с за ход) на всю партию; «я уже смирился с ничьей» (Chess.com); видел узкую тропу белых к вечному шаху (ФИДЕ). 42.Qe6 — Stockfish: после 42…Qb1+ только 43.Kf2 (43.Kg2? Qe4+); после 43…Rb7 из 25 ходов держат только 44.d7 и 44.a6; потом только 45.Kg3, 46.Kf3. У Синдарова 20 мин, думал ~6 (TWIC «?», Chess.com «?!», облако: 42.Qxb7 тоже 0,00 — НЕ называть проигрывающим). Гукеш: «Qe6 было просто ничьей», «приятное чувство» (World Chess); «скорее выигрыш… видимо, ошибаюсь… практически неприятно» (Chess.com). Синдаров: «мёртвая ничья».*

[EKRANO: tabulo #80 → #81 — 41. Rh2; sagoj: h2h7 ĉe „vertikalo ho“ dum 3]

Sindarov pensis dek du minutojn kaj ludis turon ho du — al la malfermita vertikalo ho.

[EKRANO: tabulo #80 → #156 — 41. Qe4! Qd8 42. Rh2 Qg8 43. Qh1; ekde „Poste li diris“]
[EKRANO: reago sindarov „Verŝajne mi simple devis unue ludi 41. Qe4!, kiu tute mortigas la partion.“ ĉe „Poste li diris“ dum fino]

Poste li diris, ke la ĝusta ordo estis unue damo e kvar: „Verŝajne mi simple devis unue ludi damon e kvar, kiu tute mortigas la partion.“ Al tiu momento li revenis denove kaj denove.

[EKRANO: tabulo #81 → #82 — 41… Qb7!; sagoj: b7d5 ĉe „interŝanĝon de la damoj“ dum 3]
[EKRANO: jaro 26 „minutoj“ ĉe „dudek ses“ dum 3]

Nun Gukeŝ pensis dudek ses minutojn — post tio al li restis nur kvin minutoj por la tuta resto de la partio, plus tridek sekundoj por ĉiu movo. Kaj per damo bo sep li proponis interŝanĝon de la damoj.

[EKRANO: reago gukesh „Mi esence jam akceptis remison.“ ĉe „konfesis“ dum fino]

Kial tiom longe? Gukeŝ konfesis: „Mi esence jam akceptis remison.“ Li vidis, ke blanko havas mallarĝan vojon al eterna ŝako.

[EKRANO: tabulo #82 → #151 — 42. Qe6 Qb1+ 43. Kf2 Rb7 44. d7 Rb2+ 45. Kg3 Qg1+ 46. Kf3 Qf1+]

Jen ĝi: damo e ses! La blanka reĝo estas nuda, la nigraj damo kaj turo ŝakas ĝin de ĉiuj flankoj — sed la peono atingas do sep, unu paŝon de la damiĝo, kaj nigro devas kontentiĝi per eterna ŝako.

[EKRANO: tabulo #145; ekde „Sed rigardu“; sagoj: d6d7 a5a6 ĉe „nur du“ dum 4]
[EKRANO: jaro 2 „el 25 movoj“ ĉe „nur du“ dum 3]

Sed rigardu, kiel mallarĝa estas la vojo. Post la unua ŝako savas nur unu reĝa movo. Post turo bo sep — el dudek kvin eblaj blankaj movoj nur du tenas remison; ĉiuj aliaj perdas, multaj eĉ per mato. Kaj poste denove nur unu movo, kaj denove nur unu.

[EKRANO: tabulo #82 → #84 — 42. Qxb7?! Rxb7]

Sur la tabulo tio aspektas timige. Sindarov havis ankoraŭ dudek minutojn; li pensis ses — kaj elektis la sekuran vojon: li interŝanĝis la damojn. Objektive ankaŭ la turfinalo estas remiso. Sindarov nomis ĝin „morta remiso“. Sed Gukeŝ vidis ĝin alie.

[EKRANO: reago gukesh „Anstataŭ interŝanĝi la damojn, Qe6 estis simple remiso. … Kiam li iris al la turfinalo, tio estis tiel agrabla sento.“ dum fino]

Gukeŝ: „Anstataŭ interŝanĝi la damojn, damo e ses estis simple remiso.“ Kaj: „Kiam li iris al la turfinalo, tio estis tiel agrabla sento.“

[EKRANO: reago gukesh „Mi simple pensis, ke ĝi estas pli verŝajne venko ol remiso — ŝajne mi eraras — sed mi pensas, ke praktike estas tiel malagrable ludi ĉi tiun finludon kun blanko …“ dum fino]

✂ Kaj li aldonis: „Mi simple pensis, ke ĝi estas pli verŝajne venko ol remiso — ŝajne mi eraras — sed mi pensas, ke praktike estas tiel malagrable ludi ĉi tiun finludon kun blanko.“

---

## 6. Turfinalo: la reĝo, la ripetado kaj dek kvar sekundoj  (~4:20)
*RU: 43…Kf7/44…Ke6 — активный король, белый на g1 до 46-го; Sesse (архив, глубина 65–105) — ровно 0,00 до 50-го хода; облако давало до −0,86 на малой глубине. 46…Rxd6 — без ферзей d6 = слабость; 4 пешки против 3 (пешка жертвы 33.d5 осталась у чёрных); Синдаров: «понимал… 3 против 4» (Gazeta.uz). 47–49: после 49.Rc5 позиция во 2-й раз; 49…e4 — Гукеш (≈3:27 против 13:24) отказывается; e4 отнимает d3/f3. 51.Ke1 — «шаг не туда» (Chess.com). 53.Rc5 = позиция после 51.Ke1 (2-й раз): 53…Rd5 54.Rc6+ Rd6 55.Rc5 дало бы 3-й → 53…Kd7 — второй отказ (в анализах не отмечен, найден python-chess). 54.Rc4?? — 14 с при ~8:24; ладья c5: c6–c8 бьёт король, b5 — пешка a6 (54.Rb5?? axb5), d5 — Rd6, e5 — f6 → свободно только f5; угроза …Rc6 → пешечный эндшпиль проигран (Stockfish: мат); Rc4 бьёт e4, но бросает 5-ю горизонталь; 54…Rd5! — e4 приманка; 55.Rxe4 Rxa5 — облако 0,00 → −4,87 → −3,98; спасали 54.Rf5 / Kf2 / Ke2. 62…Ke5 — третий отказ: 62…Kc6 = 3-й раз позиция после 58…a5 и 60…Kc6; ~1:26 на часах; облако — лучший. 68.Ra5 Kf4 — сдача; таблицы: мат ≤ 18.*

[EKRANO: tabulo #84 → #88 — 43. Rc2 Kf7 44. Rxc4 Ke6; vojo: g7 f7 e6 ĉe „al la centro“ dum 4; marko: g1 ĉe „go unu“ dum 3]

En turfinaloj la pozicio de la reĝo estas tre grava. Gukeŝ tuj sendis sian reĝon al la centro — fo sep, e ses — al la peono do ses. La blanka reĝo dume restis sur go unu, kaj la blanka turo okupiĝis pri la peono co kvar.

[EKRANO: tabulo #88 → #92 — 45. Rc6 Rd7 46. Kf2 Rxd6]

Sen la damoj la libera peono ne plu estas forto, sed malforto: la nigra reĝo kaj turo simple prenis ĝin. La blanka turo jam antaŭe prenis la peonon co kvar — sed la peono de la ofero restis ĉe nigro: kvar nigraj peonoj kontraŭ tri blankaj.

[EKRANO: reago sindarov „Mi komprenis, ke iam ni povos transiri al egala finludo kun tri peonoj kontraŭ kvar.“ dum fino]

Sindarov tion antaŭvidis: „Mi komprenis, ke iam ni povos transiri al egala finludo kun tri peonoj kontraŭ kvar.“ Kaj vere, laŭ la komputilo tio estas remiso. Sed blanko devas ankoraŭ ludi precize.

[EKRANO: tabulo #92 → #97 — 47. Rc5 Rd5 48. Rc6+ Rd6 49. Rc5]

Kaj nun Sindarov komencis ripeti la movojn: turo co kvin, turo co ses kun ŝako, turo co kvin. La sama pozicio aperis la duan fojon. Ankoraŭ unu fojon — kaj estus remiso.

[EKRANO: tabulo #97 → #98 — 49… e4; kampoj: d3 f3 ĉe „do tri kaj fo tri“ dum 3]
[EKRANO: jaro 3 „minutoj kontraŭ 13“ ĉe „tri minutoj“ dum 3]

Sed por Gukeŝ remiso estas preskaŭ malvenko. Kun nur tri minutoj kontraŭ dek tri li puŝis peonon e kvar kaj daŭrigis la batalon. La peono forprenas de la blanka reĝo la kampojn do tri kaj fo tri.

[EKRANO: tabulo #98 → #101 — 50. Ke2 a6 51. Ke1]

La blanka reĝo eĉ paŝis en la malĝustan direkton — al e unu, for de la nigraj peonoj.

[EKRANO: tabulo #101 → #106 — 51… Rd5 52. Rc6+ Rd6 53. Rc5 Kd7; vojo: d6 d7 ĉe „reĝo do sep“ dum 3]

Kaj denove la sama danco: turo do kvin, turo co ses kun ŝako, turo do ses, turo co kvin — la pozicio aperis la duan fojon. Kaj Gukeŝ denove deflankiĝis: reĝo do sep. Ankoraŭ remiso. Kaj tiam venis la momento.

[EKRANO: tabulo #106; kampoj: c6 c7 c8 ĉe „la nigra reĝo“ dum 3; marko: f5 ĉe „nur unu kampo“ dum 4]

Rigardu la blankan turon sur co kvin. Supren, sur la vertikalo co, ĉion gardas la nigra reĝo. Sur la kvina horizontalo la peono a ses gardas bo kvin, la nigra turo — do kvin, la peono fo ses — e kvin. Restas nur unu kampo: fo kvin.

[EKRANO: tabulo #106; ekde „Kaj nigro minacas“; sagoj: d6c6 ĉe „turon co ses“ dum 4]

Kaj nigro minacas turon co ses: post interŝanĝo de la turoj la peona finludo estas perdita — la nigra reĝo iras al bo kvin kaj prenas la peonon a kvin. Do la turo volas foriri.

[EKRANO: tabulo #106 → #107 — 54. Rc4??; sagoj: c4e4 ĉe „atakas la peonon“ dum 3]
[EKRANO: jaro 14 „sekundoj“ ĉe „dek kvar“ dum 3]

Sindarov havis ankoraŭ ok minutojn. Li pensis dek kvar sekundojn kaj ludis turon co kvar. Natura movo: la turo eĉ atakas la peonon e kvar. Sed ĝi forlasis la kvinan horizontalon — kaj la peono a kvin restis sen defendo.

[EKRANO: tabulo #107 → #110 — 54… Rd5! 55. Rxe4 Rxa5; sagoj: d5a5 ĉe „la peonon a kvin“ dum 3]
[EKRANO: bildoj/05-pesilo.png ĉe „saltis“ dum 5]

Turo do kvin! La peono e kvar estas logaĵo: blanko prenis ĝin, nigro prenis la peonon a kvin. Peono kontraŭ peono — sed la interŝanĝo klare favoras nigron: li fordonis malfortan peonon kaj ricevis liberan peonon a, malproksime de la blanka reĝo. Post la movo de la turo la takso de la nubo de Lichess saltis de nulo al preskaŭ kvin peonoj por nigro.

[EKRANO: tabulo #106 → #137 — 54. Rf5; ekde „Kaj la savo“; sagoj: f5a5 f5f6 ĉe „gardas“ dum 4]

Kaj la savo? Turo fo kvin — la sola libera kampo. De tie la turo gardas la peonon a kvin kaj atakas fo ses. Aŭ simple atendaj movoj de la reĝo.

[EKRANO: tabulo #110 → #123 — 56. Rd4+ Kc6 57. e4 Ra2 58. Kf1 a5 59. Rc4+ Kd6 60. Rd4+ Kc6 61. Rc4+ Kd6 62. Rd4+; kampoj: e4 ĉe „al e kvar“ dum 3]

Blanko puŝis sian peonon al e kvar kaj ankoraŭ provis ŝakojn tien kaj reen: turo co kvar, turo do kvar. Denove la pozicio ripetiĝis. Unu plia reĝa paŝo al co ses — kaj estus la tria fojo.

[EKRANO: tabulo #123 → #126 — 62… Ke5 63. Rd5+ Kxe4; vojo: d6 e5 e4 ĉe „antaŭen“ dum 3]

Sed Gukeŝ, kun nur unu minuto kaj duono, denove rifuzis: la reĝo iris antaŭen, al e kvin — kaj prenis la peonon e kvar.

[EKRANO: tabulo #126 → #136 — 64. Rf5 a4 65. Rxf6 a3 66. Ra6 Kf3 67. Kg1 Kxg4 68. Ra5 Kf4; vojo: a5 a4 a3 ĉe „la peono a“ dum 4]

La peono a kuris antaŭen, la reĝo prenis ankaŭ la peonon go kvar, kaj post la sesdek oka movo Sindarov rezignis. Laŭ la tabelbazo nigro matas post maksimume dek ok movoj.

---

## 7. Fino  (~1:50)
*RU: 68 ходов — самая длинная партия матча (до этого 3-я, 60). Первая победа Гукеша в матче и над Синдаровым в классике (Chess.com, ChessBase India); первое поражение Синдарова. «Клуб» Ласкер 1921, Каспаров 2000, Ананд 2013 (World Chess). Цитаты ПК — Chess.com. 6:5, осталось 3: Синдарову 1½ → 7½ (победа), 1 → 7:7; Гукешу 2 → 7:7 (тай-брейк), 2½ → победа. 12-я — 8.12, в день 21-летия Синдарова. ⚠ Если ролик выходит после 12-й — переписать последний абзац (счёт и «okazas»). Вопрос зрителям — #82: 42.Qe6 или 42.Qxb7 (идея Gemini).*

[EKRANO: tabulo #136]
[EKRANO: jaro 68 „movoj“ ĉe „Sesdek ok“ dum 3]

Sesdek ok movoj — la plej longa partio de la matĉo. Kaj la unua venko de Gukeŝ — en la matĉo, kaj entute kontraŭ Sindarov en klasika ŝako.

[EKRANO: bildoj/08-klubo.png ĉe „malgaja klubo“ dum 8]
[EKRANO: jaro 1921 „Lasker“ ĉe „mil naŭcent dudek unu“ dum 2.5]
[EKRANO: jaro 2000 „Kasparov“ ĉe „du mil,“ dum 2.5]
[EKRANO: jaro 2013 „Anand“ ĉe „du mil dek tri“ dum 2.5]

Gukeŝ riskis aliĝi al malgaja klubo: Emanuel Lasker en mil naŭcent dudek unu, Garri Kasparov en du mil, Viswanathan Anand en du mil dek tri — ili perdis la titolon sen venki eĉ unu partion. Nun Gukeŝ ne plu estos en tiu listo.

[EKRANO: reago gukesh „Mi ĝojas, ke mi finfine rompis lin! … Pli kontentige estas simple resti viva en la matĉo!“ dum fino]

Gukeŝ: „Mi ĝojas, ke mi finfine rompis lin!“ Kaj: „Pli kontentige estas simple resti viva en la matĉo!“

[EKRANO: reago sindarov „Mi simple faris eraron, el kiu mi devas lerni.“ dum fino]

Kaj Sindarov: „Mi simple faris eraron, el kiu mi devas lerni.“

[EKRANO: bildoj/06-poentaro.png ĉe „ses kontraŭ kvin“]
[EKRANO: bildoj/07-bezonas.png ĉe „poento kaj duono“ dum 6]

Nun Sindarov gvidas per ses kontraŭ kvin, kaj restas tri partioj. Al Sindarov sufiĉas poento kaj duono por venki. Gukeŝ bezonas du poentojn por egaligi kaj iri al rapidaj partioj — kaj du kaj duonon por venki. La dek-dua partio okazas la okan de decembro — en la naskiĝtago de Sindarov: li fariĝas dudek-unu-jara.

[EKRANO: retejo]
[EKRANO: tabulo #82 — Kion vi ludus? 42. Qe6 aŭ 42. Qxb7; ekde „Kaj demando“; sagoj: d5e6 ĉe „damon e ses“ dum 3]
[EKRANO: tabulo #82; ekde „aŭ la sekuran“; sagoj: d5b7 ĉe „interŝanĝon de la damoj“ dum 3]

La tutan partion kun komentoj vi trovos en mia retejo — la ligilo estas en la priskribo. Kaj demando por vi, geamikoj: kion vi ludus kun blanko post damo bo sep? La timigan damon e ses, kun nuda reĝo kaj serio de solaj movoj ĝis la eterna ŝako — aŭ la sekuran interŝanĝon de la damoj? Skribu en la komentoj — prefere en Esperanto! Abonu la kanalon, kaj ĝis la venonta partio — kaj bonan ŝakludon!

---

### ⚠ Kontrolendaj punktoj
- ✓ **Kadro „remiso = preskaŭ malvenko“** — aritmetiko: post 10 partioj 6:4; remiso → 4½:6½, por 7:7 Gukeŝ bezonus 2½ el 3; al Sindarov sufiĉas kvar remisoj (8:6). La vorto „preskaŭ“ — ĉar matematike ne perdita.
- ✓ **Partioj 1–10** — Sindarov venkis la 5-an kaj la 6-an, la aliaj ok — remisoj (`faktoj.md`); Gukeŝ sen venko.
- ✓ **1. Nf3** — la dua fojo en la matĉo (la 5-a partio, venko de Sindarov); en la 1-a, 3-a, 7-a kaj 9-a — 1. e4 (`analizo.pgn`). Svidler — laŭ World Chess.
- ✓ **3… c6** — en la 5-a partio 3… c5 (`faktoj.md`). **7. Qe1** — 0 en la majstra datumbazo; la nubo: 7. e4 +0,34 (la plej forta). ⚠ „eĉ kun ofero de peono“ — en la subvarianto 8… Nxe4 9. Nxe4 Bxe4 nigro gajnas peonon, sed la nubo diras: egale. Se dubas — forigu la duonfrazon.
- ✓ **11… g5!?** — 14:24 (`faktoj.md`); celo Bb6 kaj interŝanĝo de la malhelkampaj kurieroj — FIDE; vojo de la kuriero f8–d6–c7–b6 (13… Bd6, 15… Bc7, 16… Bb6). „Gukeŝ tion bone scias“ — mia interpreto (la aŭtoro).
- ✓ **14. Ne1** — la nubo: 14. Rfb1/Rfd1 ≈ +0,14, post 14. Ne1 0,00. Vojo e1–d3–c5 (16. Nd3, 22. Nc5).
- ✓ **19… O-O** — 29:57, la plej longa pensado (`faktoj.md`); citaĵo — Chess.com.
- ✓ **20… c5 / 21… c5** — la nubo kaj Stockfish: 20… c5 21. bxc5 Nxc5? 22. Qxc5! (+6,8); 21… c5 — la unua movo de la nubo (−0,14); 22. bxc5? Nxc5 23. Nxc5 Rxc5 (−1,78). Kial Gukeŝ ne ludis ĝin — la fontoj ne diras (parole ne divenas).
- ⚠ **27… Rxd3 — la motivo** — la versio de komentistoj; la aŭtoro aŭdis ĝin de Sergej Ŝipov (rekta elsendo), skribitan tekston mi ne trovis. Gukeŝ mem ne klarigis la movon. La nubo: 0,00 (ankaŭ 28. Rxd3 −0,03). La citaĵo de Sindarov pri d4 — ChessBase India. ⚠ La surskribo „Por Gukeŝ remiso ≈ malvenko“ (Sergej Ŝipov) — parafrazo, ne citaĵo; eble pli bone sen la nomo en la surskribo.
- ✓ **31… b6 32. d4 bxc5** — la blanka peono c5 estas prenita ĉi tie (ne subtenas d6 poste — korektita en `analizo.pgn` kaj `tp.txt` 8.12).
- ✓ **33. d5!** — 15 s; 12 minutoj por ok movoj — Chess.com; Polgár — Chess.com; FIDE: „malproksime antaŭenirinta libera peono sur d6“; la nubo 0,00 ĝis la 41-a movo.
- ✓ **Horloĝoj** (`partio-11.pgn`, `faktoj.md`): 36. Bd5 14:51; post 39… hxg4 Gukeŝ 0:42 (Sindarov post la 39-a 2:09); 41. Rh2 ~12 min; 41… Qb7 26:14 → restis ~5:15; 42. Qxb7 ~6 min (antaŭe 20:00); 49… e4: Gukeŝ 3:27, Sindarov 13:24; 54. Rc4: 14 s el ~8:24; 62… Ke5: 1:26 antaŭ la movo.
- ✓ **41. Qe4!** — citaĵo de Sindarov (Chess.com); „turnopunkto“ — TWIC.
- ✓ **42. Qe6 — solaj movoj** (Stockfish 8.12, d24): 43. Kf2 (43. Kg2? Qe4+ −6,6); post 43… Rb7 tenas nur 44. d7 kaj 44. a6 el 25; 45. Kg3 (45. Kf3? −8,7); 46. Kf3 (46. Kh3?? / Rg2?? — mato). Gemini: 42. Qxb7 laŭ la nubo ankaŭ 0,00 — tial „objektive ankaŭ la turfinalo estas remiso“, ne „eraro“.
- ✓ **Citaĵoj de Gukeŝ pri 42. Qe6 kaj la „agrabla sento“** — World Chess; „pli verŝajne venko“ — Chess.com (mallongigita: la fino „kaj simple daŭrigi la partion estis granda sukceso por mi“ forigita).
- ✓ **43… Kf7 / 44… Ke6** — Sesse 0,00 (profundo 76–91; la nubo montris ĝis −0,86 je malpli granda profundo) — remiso; 45. Kf2? Kxd6 −4,93 (nubo).
- ✓ **46… Rxd6** — 4 kontraŭ 3 peonoj: blanko a5, e3, g4; nigro a7, e5, f6, g5. Citaĵo de Sindarov — Gazeta.uz (rusa traduko de la gazetara konferenco → Esperanto).
- ✓ **Ripetadoj** (python-chess, la tuta ĉeflinio): la pozicio post 49. Rc5 = post 47. Rc5 (2-a fojo; 49… Rd5 50. Rc6+ Rd6 = 3-a fojo de la pozicio post 46… Rxd6); post 53. Rc5 = post 51. Ke1 (2-a fojo; 53… Rd5 54. Rc6+ Rd6 55. Rc5 = 3-a); post 62. Rd4+ = post 60. Rd4+; 62… Kc6 = la pozicio post 58… a5 kaj 60… Kc6 la 3-an fojon. ⚠ Gemini opiniis, ke 62… Kc6 estus nur la 2-a fojo — tio estas malĝusta (post 58… a5 la turo jam staris sur d4, la reĝo sur c6).
- ✓ **51. Ke1** — „paŝo en la malĝusta direkto“ — Chess.com.
- ✓ **54. Rc4??** — la nubo 0,00 → −4,87; Stockfish: 54. Rb5?? axb5; 54. Ke2 Rc6 55. Rxc6? Kxc6 — mato-takso (la reĝo prenas a5); remison tenas 54. Rf5, Kf2, Ke2 (−0,7…−0,8, d43–46). „La punkto sen reveno“ — Chess.com (ne uzita parole).
- ✓ **55… Rxa5** — la nubo −3,98; peonoj: blanko e3, g4 kontraŭ nigro a6, f6, g5. „Preskaŭ kvin peonoj“ = −4,87 post 54… Rd5.
- ✓ **Fino** — la tabelbazo de Lichess: mato post maks. 18 movoj; 68 movoj — la plej longa (antaŭe la 3-a, 60).
- ✓ **La klubo** — World Chess: Lasker (1921), Kasparov (2000), Anand (2013).
- ✓ **Aritmetiko post 11** — 6:5; venko = 7½: Sindarov bezonas 1½ el 3; Gukeŝ 2 → 7:7, 2½ → 7½:6½.
- ⚠ **La naskiĝtago** — Sindarov naskiĝis la 8-an de decembro 2005 (ChessBase India, TWIC, World Chess) → 21 jaroj. Se la video aperos post la 12-a partio — reskribu la lastan alineon de §7.
- ✂ **Ne uzitaj**: 6. Nc3 (4 el 166) — nur sur la karto `03-datumbazo.png`; 17. b4!? kiel insigno; 36… Be6 37. Qc4; 39. g4! — nur „la plej bona movo“; 53. Rc5 (la nubo −0,38 — bagatelo); 56. Rd4+ kaj 58. Kf1 (malprecizaĵoj en perdita pozicio); Svidler kaj Leko pri „ĉu Sindarov restos fidela al si mem“ (World Chess); Susan Polgar en X.
