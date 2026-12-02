# TCEC – la mondĉampioneco de la ŝakprogramoj (+ homo kontraŭ komputilo)

Kolektis subagento 2.12.2026. Fontoj: tcec-chess.com (winners.json, tournament/schedule JSON, PGN de ĉiuj Superfinaloj, kalkulitaj per python-chess), en/de/ru.wikipedia, chessprogramming.org (CPW), chessdom.com, TCEC Openings FAQ, CCRL 40/15 (27.11.2026), FIDE-listo nov. 2026 (`data/fide-top-2026-11.tsv`), Gemini + Google (2.12.2026). ⚠ = nur unu fonto aŭ la fontoj malkonsentas.

## 1. Bazoj

- **Nomo:** komence *Thoresen Chess Engines Competition*, nun *Top Chess Engine Championship*. Fondinto: la norvego **Martin Thoresen**, 2010 (S1: dec. 2010 – feb. 2011). Paŭzo en 2012, rekomenco en jan. 2013 kiel „nTCEC". Retejo **tcec-chess.com**, rekta elsendo 24 horojn tage.
- ⚠ Organizanto Chessdom (Anton Mihailov): ekde S7 (en.wiki, Gemini) aŭ ekde S8 (CPW). ⚠ La nova nomo „Top Chess Engine Championship": 2014 (en.wiki, Gemini) aŭ 2015 (CPW).
- **Kial ĝi estas la „vera" mondĉampioneco:** en.wiki nomas ĝin „neoficiala mondĉampioneco de komputila ŝako". Ĉiuj ludas sur **la sama aparataro**, multe da partioj (100 en la Superfinalo), kaj ĉiuj fortaj programoj partoprenas. La oficiala WCCC postulis ĉeeston kaj fizikan tabulon, do multaj fortaj programoj ne venis (en.wiki „WCCC").
- **Strukturo de sezono:** ligoj (Enira ligo → Ligo 2 → Ligo 1 → Ĉefdivizio „Premier") → **Superfinalo** de la 2 plej bonaj. Ekde S8: 100 partioj. Apude: Pokalo (Cup), Svisa turniro, Fischer-hazarda ŝako k.a. La venkinto de la Superfinalo estas „TCEC Grand Champion".
- **Reguloj:** la sama Linux-servilo por ĉiuj; „pondering" malŝaltita (oni ne pensas dum la tempo de la kontraŭulo); finludaj tabeloj Syzygy ĝis 7 pecoj; programoj kun neŭralaj retoj sur GPU ekde S12 (2018).
- **Malfermoj (devigaj):** la organizantoj elektas la malfermojn. Ĉiun malfermon oni ludas **dufoje, kun interŝanĝitaj koloroj**, do neniu programo havas avantaĝon. La Superfinalan libron kunmetas **Jeroen Noomen** (ekde S21 kun GM Matthew Sadler), la aliajn etapojn Nelson Hernandez. Ili intence elektas **malekvilibrajn** malfermojn, „por eviti enuajn remizojn" (TCEC Openings FAQ, chessdom).
- **Tempokontrolo** de la Superfinalo (PGN-kapoj): 150′+30″ (S1–2) → 180′+30″ (S8) → 90′+5″ (S17) → **120′ + 12″ por movo** ekde S22.
- **Aparataro** ekde S28 (2025): 2× AMD EPYC 9754 (256 kernoj) + 8× NVIDIA RTX 5090, donaco de „Kittenkaboodle". Antaŭe: 2× Xeon 6230R + 2× A100 (donaco de „Noobpwnftw"). ⚠ ambaŭ fontoj (chessdom 13.5.2025, Gemini) devenas de chessdom.
- **Forigoj:** en S13 DeusX (kopio de Leela); en S20 Houdini, Fire, Rybka kaj Critter, pro plagiato. La rezultoj de Houdini (krom versio 4 kaj pli fruaj) estas nuligitaj, do ankaŭ ĝia titolo de S10 (en.wiki, CPW).

## 2. Ĉiuj Superfinaloj (por la retejo)

Kontrolita: TCEC winners.json + PGN-arkivo = en.wiki = CPW (ĝis S24). V/R/M = venkoj/remizoj/malvenkoj de la venkinto.

| S | Datoj | Venkinto | Dua loko | V=R−M | Poentoj | Part. | Remizoj | Noto |
|---|---|---|---|---|---|---|---|---|
| 1 | 28.1–6.2.2011 | Houdini 1.5a | Rybka 4 | +12=23−5 | 23½–16½ | 40 | 58 % | „Elite Match" |
| 2 | 12–21.4.2011 | Houdini 1.5a | Rybka 4.1 | +9=26−5 | 22–18 | 40 | 65 % | |
| 3 | apr.–majo 2011 | — | — | — | — | — | — | sezono ĉesigita |
| 4 | 26.4–9.5.2013 | Houdini 3 | Stockfish | +6=38−4 | 25–23 | 48 | 79 % | |
| 5 | 22.11–1.12.2013 | Komodo 1142 | Stockfish | +10=30−8 | 25–23 | 48 | 62 % | |
| 6 | 19–30.5.2014 | **Stockfish** | Komodo | +13=45−6 | 35½–28½ | 64 | 70 % | 1-a titolo de Stockfish |
| 7 | 16–27.12.2014 | Komodo 1333 | Stockfish | +7=53−4 | 33½–30½ | 64 | 83 % | |
| 8 | 6–30.11.2015 | Komodo 9.3 | Stockfish | +9=89−2 | 53½–46½ | 100 | **89 %** | rekordo de remizoj |
| 9 | 11.11–5.12.2016 | Stockfish 8 | Houdini 5 | +17=75−8 | 54½–45½ | 100 | 75 % | |
| 10 | 20.11–7.12.2017 | ~~Houdini 6~~ | Komodo | +15=76−9 | 53–47 | 100 | 76 % | ⚠ nuligita; TCEC nun montras Komodo |
| 11 | 29.3–15.4.2018 | Stockfish | ~~Houdini 6~~ | +20=78−2 | 59–41 | 100 | 78 % | |
| 12 | 18.6–5.7.2018 | Stockfish | Komodo | +29=62−9 | 60–40 | 100 | 62 % | |
| 13 | 22.10–7.11.2018 | Stockfish | Komodo | +16=78−6 | 55–45 | 100 | 78 % | |
| 14 | 4–23.2.2019 | Stockfish | LCZero | +10=81−9 | 50½–49½ | 100 | 81 % | plej proksima: +1 |
| 15 | 10–28.5.2019 | **LCZero** | Stockfish | +14=79−7 | 53½–46½ | 100 | 79 % | 1-a ĉampiono kun neŭrala reto |
| 16 | 26.9–13.10.2019 | Stockfish | AllieStein | +14=81−5 | 54½–45½ | 100 | 81 % | |
| 17 | 8–21.4.2020 | **LCZero** | Stockfish | +17=71−12 | 52½–47½ | 100 | 71 % | 6 venkoj en la lastaj 10 |
| 18 | 19.6–2.7.2020 | Stockfish | LCZero | +23=61−16 | 53½–46½ | 100 | 61 % | |
| 19 | 30.9–16.10.2020 | Stockfish | LCZero | +18=73−9 | 54½–45½ | 100 | 73 % | unua Stockfish kun NNUE |
| 20 | 16.1–1.2.2021 | Stockfish | LCZero | +14=78−8 | 53–47 | 100 | 78 % | |
| 21 | 20.7–7.8.2021 | Stockfish 14 | LCZero | +19=74−7 | 56–44 | 100 | 74 % | |
| 22 | 5–23.4.2022 | Stockfish | Komodo Dragon | +28=63−9 | 59½–40½ | 100 | 63 % | |
| 23 | 30.10–17.11.2022 | Stockfish | LCZero | +27=63−10 | 58½–41½ | 100 | 63 % | |
| 24 | 10–27.4.2023 | Stockfish | LCZero | +20=64−16 | 52–48 | 100 | 64 % | |
| 25 | 11–29.10.2023 | Stockfish | LCZero | +27=50−23 | 52–48 | 100 | 50 % | plej longa partio (379 movoj) |
| 26 | 14.5–1.6.2024 | Stockfish | LCZero | +31=52−17 | 57–43 | 100 | 52 % | |
| 27 | 15.12.2024–2.1.2025 | Stockfish | LCZero | +35=47−18 | 58½–41½ | 100 | 47 % | |
| 28 | 25.8–13.9.2025 | Stockfish | LCZero | +36=43−21 | 57½–42½ | 100 | 43 % | |
| 29 | 28.3–15.4.2026 | Stockfish | **Reckless** | +41=36−23 | 59–41 | 100 | **36 %** | plej malmultaj remizoj |

**Titoloj:** Stockfish **19** (S18–S29: 12 sinsekvaj); Komodo 3 (⚠ 4, se oni kalkulas S10 post la nuligo); Houdini 3 validaj (S1, S2, S4); LCZero 2 (S15, S17).

## 3. Nun (fino de 2026) kaj la WCC 2026 en Ĝenevo

- **Pokalo 17**, finalo: Stockfish – LCZero 12½–11½, finita **23.11.2026**, unu tagon antaŭ la 1-a partio Gukeŝ–Sindarov (24.11). ⚠ nur tcec-chess.com.
- **Svisa 10**: venkis Stockfish antaŭ PlentyChess (17½ kontraŭ 16), 1.11.2026. ⚠ nur tcec-chess.com.
- **Sezono 30, „GPU Competition 1"**: komenciĝis **27.11.2026** (dum la WCC). Partoprenas 6 GPU-programoj: Ceres, LCZero, CatGPT, Fry, Stoofvlees, ChessFighter. 120 partioj, tempo 60′+6″. Ĝis 2.12: 50 finitaj partioj (+1 daŭranta): 32 remizoj, 18 venkoj de nigro, 0 venkoj de blanko. ⚠ nur tcec-chess.com; Gemini diras, ke S30 komenciĝis en septembro.
- La ligoj kaj la **Superfinalo de S30** ankoraŭ ne komenciĝis. Ili verŝajne estos en 2027 ⚠ (Gemini, laŭ la ritmo de du sezonoj jare). Do **neniu Superfinalo samtempe kun la WCC**; ĝi koincidas nur kun la flankaj eventoj.
- Lasta finita Superfinalo: **S29, Stockfish – Reckless 59–41** (aprilo 2026).

## 4. Notindaj faktoj

- **Remizoj falas:** 89 % (S8, 2015) → 36 % (S29, 2026). En S29 blanko venkis 60-foje kaj nigro nur 4-foje. Kaŭzo: la malfermoj estas pli kaj pli malekvilibraj, kaj ĉiun oni ludas kun ambaŭ koloroj. Do „venko kun blanko + remizo kun nigro" decidas la matĉon. (Kalkulite el la PGN; la celon de la libroj konfirmas chessdom + FAQ.)
- **Plej longaj partioj de Superfinaloj** (python-chess): S25 p. 84, Stockfish–LCZero, **379 movoj**, remizo per la 50-movoj-regulo, 6 h 28 min; S14 p. 86, 362 movoj; S18 p. 73, 357 movoj.
- **Leela (LCZero):** anoncita 9.1.2018 (Gary Linscott, Gian-Carlo Pascutto), kiel libera kopio de la ideo de AlphaZero. En aprilo 2018 ĝi debutis en la plej malalta divizio de S12: 1 venko, 2 remizoj, 25 malvenkoj (kaj la venko nur ĉar la kontraŭulo paneis). **13 monatojn poste** ĝi gajnis S15. (en.wiki, CPW)
- **AlphaZero** (DeepMind): batalis kontraŭ Stockfish nur en privataj matĉoj: +28=72−0 (dec. 2017, 1 minuto por movo) kaj +155=839−6 el 1000 partioj (*Science*, 7.12.2018). Ĉi-lasta matĉo uzis „la kondiĉojn de la TCEC-Superfinalo" kaj ankaŭ TCEC-malfermojn. La programo neniam estis publika, do **neniam ludis en TCEC** (⚠ dedukto; ĝi ne aperas en la listoj de partoprenantoj, kaj en.wiki diras „not released to the public").
- **S29 kaj Reckless:** nova programo, verkita en Rust (Arseniy Surkov). Ĝi rompis la „duopolon" Stockfish–Leela (6 Superfinaloj sinsekve, S23–S28) kaj gajnis la 1-an partion. ⚠ Nur chessdom: la Superfinalo estis rekomencita, ĉar Reckless funkciis duonrapide; oni rekompilis ĝin per alia versio de Rust.
- **Stockfish:** 1-a versio 2.11.2008 (Tord Romstad, Marco Costalba, Joona Kiiski). NNUE (malgranda neŭrala reto) en versio 12 (2.9.2020); la „mane skribita" taksado forigita en julio 2023; Stockfish 19 aperis 5.9.2026 (en.wiki, CPW).
- **Programoj kontraŭ homoj (Elo):** CCRL 40/15 (27.11.2026): Stockfish 19 = **3649**, Reckless 3644. FIDE nov. 2026: Carlsen 2823, Sindarov 2782 (4-a), Gukeŝ 2710 (26-a). Diferenco ~**830** poentoj. ⚠ La du listoj ne estas rekte kompareblaj (malsamaj grupoj de ludantoj). En.wiki ankaŭ donas ~3650.

## 5. TCEC, WCCC kaj CCC

| | TCEC | WCCC (ICGA) | CCC (chess.com) |
|---|---|---|---|
| Ekde | 2010 | 1974 (venkis Kaissa) – 2024 | nov. 2017 |
| Kiel | interrete, 24/7, sama servilo por ĉiuj | surloke, homa operaciisto movas sur vera tabulo | interrete, senĉesaj turniroj, ofte blitz |
| Partioj en la finalo | 100 | ~5–9 partoprenantoj, rondira turniro | 1-a superfinalo: 20 (Stockfish–Houdini 10½–9½) |
| Lastaj venkintoj | Stockfish (12× sinsekve) | 2024: Jonny, Stoofvlees, Raptor (kunaj); Komodo 2016–2019 | Stockfish; Torch (de chess.com) ofte dua |

Rybka „gajnis" la WCCC 2007–2010, sed poste ĝi estis malkvalifikita pro plagiato (en.wiki).

## 6. Homo kontraŭ komputilo (mallonge)

| Jaro | Matĉo | Rezulto | Noto |
|---|---|---|---|
| 1989 | Kasparov – Deep Thought | 2–0 | |
| 1996 | Kasparov – Deep Blue (Filadelfio) | 4–2 | 1-a partio: unua malvenko de ĉampiono en klasika ŝako kontraŭ komputilo |
| 1997 | Kasparov – Deep Blue (Novjorko) | 2½–3½ | komputilo venkas matĉon |
| 2002 | Kramnik – Deep Fritz (Barejno) | 4–4 | |
| 2003 | Kasparov – Deep Junior / X3D Fritz | 3–3 / 2–2 | |
| 2005 | Bilbao: 3 eks-ĉampionoj de FIDE – komputiloj | 4–8 | 21.11.2005 Ponomariov venkis Fritz – lasta venko de homo kontraŭ pinta programo en turniraj kondiĉoj |
| 2006 | Kramnik – Deep Fritz (Bonn) | 2–4 | 2-a partio: 34…Qe3?? 35.Qh7# (mato per unu movo; kontrolita per python-chess). ⚠ honorario 500 000 € aŭ $ |

Ligo al la WCC: en 2006 Kramnik ludis kontraŭ Fritz tuj post la „necesejskandalo" de Elisto (Danajlov akuzis lin pri helpo de komputilo; Regan trovis neniajn pruvojn).

## 7. Bildoj

- La emblemoj de TCEC, Stockfish, Leela k.a. **ne estas liberaj** (aŭ la permesilo estas nekonata ⚠). La kodo de Stockfish kaj Lc0 estas GPL, sed tio ne validas por la emblemoj.
- Anstataŭe: **niaj propraj tabuloj** el la PGN de TCEC (partioj estas faktoj, ne verkoj); grafikaĵoj (% de remizoj laŭ sezono, titoloj laŭ programo); skribo „S1 … S29" sur ekrano.
- El Commons (⚠ kontroli la permesilon antaŭ uzo): Deep Blue en la Computer History Museum; fotoj de Kasparov kaj Kramnik.

## Proponoj por la video

1. **„La mondĉampioneco de la maŝinoj"**: dum Gukeŝ kaj Sindarov ludas en Ĝenevo, alia mondĉampioneco daŭras 24/7 interrete. Pokalo 17 finiĝis la tagon antaŭ la 1-a partio, kaj nova TCEC-evento komenciĝis 27.11. Paralelo: 100 partioj kontraŭ 14 (+ rapidaj partioj).
2. **„Kial la maŝinoj ne plu remizas?"**: 89 % → 36 %. Blanko 60 : nigro 4. Kiel la devigaj malfermoj ŝanĝis la ludon. Montri unu paron (sama malfermo, ambaŭ koloroj).
3. **„De Kasparov ĝis Stockfish 19"**: 1997 la maŝino venkas la homon; 2019 la neŭrala reto (Leela) venkas la klasikan programon; 2026 la diferenco estas ~830 Elo. Fino: 379-mova remizo.

**Kolumnoj por la tabelo en la retejo:** Sezono | Datoj | Venkinto | Dua loko | V–R–M | Poentoj | Partioj | % remizoj | Tempokontrolo | Noto (+ ligo al PGN en tcec-chess.com/archive).

## 8. Plej mallongaj kaj plej longaj Superfinalaj partioj (kalkulite 2.12.2026)
Fonto: PGN de ĉiuj 28 Superfinaloj (S1–S29 sen S3), 2504 partioj, `PlyCount` kaj `TerminationDetails` el la PGN-kapoj; ĉiuj komenciĝas de la komenca pozicio (neniu FEN), movoj de la devigita malfermo estas kalkulitaj.

**Programoj ne rezignas, sed TCEC juĝas.** Fino de la 815 venkoj: „TCEC win rule" (ambaŭ programoj montras grandan avantaĝon dum kelkaj movoj) 304, mato 278, Syzygy-tabelbazo 171, juĝo de la GUI 58, perdo pro tempo 2 (S28: r26.1 LCZero kaj r43.1 Stockfish!). Remizoj: „TCEC draw rule" 1040, tabelbazo 287, ripeto 195, 50-mova regulo 46, pato 2 (kontrolite per tools/tcec_datumoj.py; matoj kontrolitaj per is_checkmate — ĉiuj 278 kongruas).
- Mato antaŭ S16: **neniam** (ĉiun venkon oni juĝis). Unua mato: S16 r26.1. Poste pli kaj pli: S25 27 el 50 venkoj, S28 55 el 57, **S29 64 el 64** — nun oni ludas ĝis la mato. La venko-regulo („TCEC win rule") laŭ la PGN: lasta uzo S19, ekde S20 neniam (Gemini: nuligita en S20 — kongruas). Venkoj per tabelbazo: S17–S27, en S28–S29 neniu (⚠ nur el la datumoj: ŝajne TCEC ĉesis juĝi venkojn per tabelbazo; Gemini klarigas per malekvilibraj malfermoj — malverŝajne).

| | Sezono, rondo | Blanko–Nigro | Rez. | Movoj | Fino |
|---|---|---|---|---|---|
| Plej mallonga venko | S6 r47 (2014) | Stockfish–Komodo | 1-0 | **33** | TCEC win rule |
| Plej mallonga mato | S16 r26.1 (2019) | Stockfish–AllieStein | 1-0 | **34** | blanko matas |
| Dua plej mallonga mato | S17 r83.1 (2020) | Stockfish–LCZero | 1-0 | 46 | blanko matas |
| Plej mallongaj remizoj | S8 r2 (2015); S16 r19.1 | Stockfish–Komodo; AllieStein–Stockfish | ½ | **16** | triobla ripeto |
| **Plej longa partio** | S25 r84.1 (2023) | Stockfish–LCZero | ½ | **379** | 50-mova regulo, 6 h 28 min |
| 2-a plej longa | S14 r86.1 (2019) | Stockfish–LCZero | ½ | 362 | 50-mova regulo |
| 3-a | S18 r73.1 (2020) | LCZero–Stockfish | ½ | 357 | TCEC draw rule |
| Plej longa venko (kaj mato) | S21 r68.1 (2021) | Stockfish–LCZero | 1-0 | **217** | blanko matas |
| Plej longa juĝita venko | S17 r16.1 (2020) | LCZero–Stockfish | 0-1 | 196 | TCEC win rule |

Por kompari (Gemini, 2+ fontoj, kongruas kun mia scio): plej longa homa turnira partio Nikolić–Arsović, Beogrado 1989, 269 movoj, 20 h 15 min (remizo); plej longa partio de MĈ — Carlsen–Nepomnjaŝĉij 2021 p6, 136 movoj. La plej mallonga venko de MĈ estas 17 movoj (2012 p8), do la programoj bezonas duoble pli.

## 9. Arĥivoj kaj permesiloj (kontrolite 2.12.2026 per GitHub API)
- **PGN de ĉiuj partioj: CC BY-SA 3.0** — README de github.com/TCEC-Chess/tcecgames („The PGN game files are released under the Creative Commons BY-SA 3.0"). Skriptoj: Apache 2.0. Eldonoj (.7z): „full" (kun taksoj ev, profundo d, nodoj, tempo, PV) kaj „compacted". Ankaŭ tcec-chess.com/archive.html. → Ni rajtas uzi la partiojn kaj taksojn kun atribuo „TCEC, CC BY-SA 3.0".
- **La GUI** (github.com/TCEC-Chess/tcecgui) estas **Apache 2.0** (kodo, ne nepre la emblemo). Ekrankopioj de la retejo: neniu skribita permeso aŭ malpermeso (⚠ nur Gemini: aliaj jutubistoj ilin uzas sen plendoj). Malgranda ekrankopio + „Fonto: tcec-chess.com" = citaĵo; la emblemon ne uzi grande.
- Ligoj al partioj: `https://tcec-chess.com/#season=29&div=sf&game=7`.
