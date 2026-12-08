# Short — Partio 12: „Ĉu denove remiso?“ — 33… Qe2+!

> MALNETO (8.12.2026; ideo de la aŭtoro): montri la pozicion antaŭ la ofero kvazaŭ trankvilan („denove remiso…“) — BUM, la damo! — kaj poste ŝerce provi ĉiujn eskapojn de blanko: „eble ĉi tien? A, ne, mato… Aŭ ĉi tien? Ve…“.
> Unu sekcio = unu klipo, alineo = peco (por `pecoj.txt`). Celo: 35–45 s ĉe 1,4×. Movoj parole — vortoj, sur la ekrano — notacio, grande, ĝuste dum la vorto. Oferoj — kun „!“.
> Faktoj: `../partio-12.pgn` (horloĝoj), `../esploro/raporto.md` (TWIC, Chess.com, ANI), `../esploro/evals12.json` (Sesse); variantoj — Stockfish loke (8.12), kongruas kun Sesse kaj TWIC (vidu „Kontrolendaj punktoj“).

---

## 1. Ĉu denove remiso?
*RU: позиция после 33.Bf2 (ply 64). Крупно «31 : 31» (материал без королей; 8.12 перезаписано: «tridek unu kontraŭ tridek unu» вместо неточного «ĉiuj pecoj sur la tabulo» — кони разменяны) и «Ĉu denove remiso?»; часы Gukeŝ 7:45 · Sindarov ~36 мин. Честность: позиция НЕ равная (Sesse −23 уже после 33.Bf2, проиграно с 26.Kd2) — поэтому говорим про материал и задаём вопрос, а не утверждаем «равно».*

Dek-dua partio. Materialo egala — tridek unu kontraŭ tridek unu. Nu, ĉu denove remiso?

*RU: БАХ — 33…Qe2+! красным, вспышка/звук; стрелка e6→e2.*

Damo e du — ŝako!

*RU: подсветка двух полей: b1 и e2; крупно «2 movoj».*

La damo staras rekte sub la kuriero. Sed Gukeŝ havas nur du movojn.

*RU: 34.Kb1 — дальше вариант бежит сам (без голоса по ходам): 34…Qxd3+ 35.Kb2 Re2+ 36.Ka3 Qxc3 37.Bxc5 Qa5#. В конце крупно «#»; король на a3 ГОРИТ (`"fajro": "a3"`).*

Eble forkuri? Reĝo bo unu… Ne. Mato post kvar movoj.

*RU: 34.Bxe2 Rxe2+ — ходы крупно ровно на словах.*

Do prenu la damon! Kuriero prenas e du — turo prenas, ŝako.

*RU: 35.Kd3?? — 35…Bf5# мгновенно; крупно «#», красный; король на d3 ГОРИТ (`"fajro": "d3"`).*

Reĝo do tri? Kuriero fo kvin — mato. Aj!

*RU: 35.Kd1 Rd2+ 36.Kc1 Ree2 (линия TWIC). Две чёрные ладьи на 2-й горизонтали — подсветить d2 и e2.*

Reĝo do unu? Turo do du, ŝako, reĝo co unu… kaj la dua turo — e du.

*RU: крупно «25 / 31 → #»; можно быстро мигнуть стрелками нескольких «матующих» ответов; король на c1 ГОРИТ на «Ho ve…» (`"fajro": "c1"`).*

Du turoj sur la dua horizontalo. El tridek unu blankaj movoj — dudek kvin finiĝas per mato. La aliaj — la damo pereas. Ho ve…

*RU: финал. Вариант А (Shorts): фото Gukeŝ + цитата; вариант Б (TikTok): без цитаты, вопрос. См. «Kontrolendaj» про спойлер.*

Gukeŝ poste diris: „Mi tute perdis la senton de danĝero.“ Kaj ĉio ĉi — en la naskiĝtago de Sindarov.

Ĉu vi vidus la damon e du? Skribu en la komentoj!

---

### ⚠ Kontrolendaj punktoj
- ✓ **Spoiler** — decido de la aŭtoro (8.12): la klipo (Shorts kaj TikTok) aperas ANTAŬ la longa video; la rezulto jam estas en ĉiuj titoloj.
- ✓ **„Materialo egala“** — post 33. Bf2: 31 : 31 (sen reĝoj). Sed la pozicio NE estas egala: Sesse −23,34 post 33. Bf2, perdita ekde 26. Kd2 (0,00 → −4,16). Tial — demando, ne aserto.
- ✓ **Nur du movoj** post 33… Qe2+: 34. Kb1 kaj 34. Bxe2 (python-chess).
- ✓ **34. Kb1** Qxd3+ 35. Kb2 Re2+ 36. Ka3 Qxc3 37. Bxc5 Qa5# — mato en 4 (Sesse kaj Stockfish).
- ✓ **35. Kd3?? Bf5#** — Stockfish.
- ✓ **35. Kd1 Rd2+ 36. Kc1 Ree2** — la linio de TWIC. Post ĝi: 25 el 31 blankaj movoj — mato en ≤4; la aliaj 6 (Rg8+, Bxc5, Bd4, Bg3, Be3, Be1) perdas la damon aŭ matiĝas poste (Stockfish 1,5–6 s/movo).
- ✓ **Citaĵo** — Gukeŝ, gazetara konferenco, laŭ TWIC: „I completely lost a sense of danger.“
- ✓ **La naskiĝtago** — Sindarov naskiĝis la 8-an de decembro 2005 → 21 jaroj.
- ✓ **Horloĝoj** — 33. Bf2: Gukeŝ 7:45 (ludita en 10 s); 33… Qe2+: Sindarov pensis 4:44 (`../partio-12.pgn`).
- ✂ Ne uzita: 35. Kb1 Bf5+ — mato en 6 (tro longa); la linio de Sesse 35. Kd1 Bf5! (minaco Bc2#) — pli forta, sed la linio de TWIC estas pli vida (du turoj).
