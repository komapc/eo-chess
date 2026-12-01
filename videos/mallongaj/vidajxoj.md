# Videovico de la Short (1080×1920) — malneto post diskuto kun Gemini (1.12.2026)

Konstante: titolo supre, subtekstoj malsupre. Ĉiu bildo — ĝuste sur la vorto, ≥2–3 s. Fotoj: `data/fotoj/homoj.json`
(fischer72, gelfand, zukertort, botvinnik62, petrosjan62, smislov77, kramnik11, steinitz, cxigorin; anand13, kasparov, gukesh, sindarov jam estis).
Ekrankopioj de la retejo (https://eo.chess.lipu.dev/mallongaj/): `tools/retejo_bildoj.py mallongaj videos/mallongaj/bildoj` →
`bildoj/retejo-{supro,venkoj,remisoj,nul,fontoj}.png`, 1080 px larĝaj. Super ĉiu ekrankopio — mallarĝa «adresa linio»
`eo.chess.lipu.dev/mallongaj`, por ke oni vidu, ke tio estas nia retejo.

| # | Voĉo | Ekrano | Movo |
|---|---|---|---|
| 1 | «Dudek kvin movoj — kaj Gukeŝ rezignis.» | HOKO: supre foto Gukeŝ + grandega «25»; malsupre tabulo 2026 p6 post 25… Qxc4 (rondo sur c4 — la damo prenis la kurieron); sur «rezignis» aperas «0–1» | malrapida zomo al Gukeŝ |
| 2 | «Ĉu la sesa partio … de la mondĉampionecoj?» | la sama tabulo; supre anstataŭ la foto: «La plej mallonga en la historio?» + granda «?» | «?» pulsas |
| 3 | «Tute ne! En 2012 Anand venkis Gelfand post nur dek sep movoj:» | Anand (2013) kontraŭ Gelfand, inter ili «17 movoj · 2012 · partio 8» | fotoj glitas de la flankoj |
| 4 | «la nigra damo estis kaptita en la angulo, sur ho unu.» | tabulo 2012 p8 post 17. Qf2, ruĝa rondo ĉirkaŭ la damo sur h1; ✕ sur ĉiuj kampoj, kien ŝi povus iri (kalkuli per python-chess, ne mane) | zomo al la angulo h1 |
| 5 | «Kaj jam en 1886 Steinitz venkis Zukertort post dek naŭ movoj.» | Steinitz kontraŭ Zukertort (malnovaj fotoj), «1886 · 19 movoj» + «la unua oficiala matĉo por la mondĉampioneco» | malrapida panoramo |
| 6 | «Entute dek unu partioj estis pli mallongaj ol nia.» | RETEJO: `retejo-venkoj.png` (2278 px alta) — «rulumado» de la vico 17 (2012) ĝis la helverda vico 2026; la vicoj 1–11 malheliĝas, la vico 2026 restas hela | rulumado ~3 s, poste 2 s halto ĉe 2026 |
| 6a | «Sed kun la nigraj pecoj nur Ĉigorin venkis pli rapide — en 1892, post dudek kvar movoj.» | foto Ĉigorin + tabulo 1892 p8, fina pozicio (el `data/mallongaj.json`, la sama kiel ĉe la retejo `#v8`), «1892 · 24 movoj · 0–1» | foto glitas, tabulo aperas |
| 6b | «Do Sindarov dividas la duan lokon kun Kasparov.» | du fotoj apude: Sindarov kaj Kasparov, inter ili «25 movoj · 0–1»; sub Kasparov «1995», sub Sindarov «2026» | — |
| 7 | «Kaj se kalkuli ankaŭ la remisojn — la sovetiaj ĉampionoj … pli rapide.» | RETEJO: `retejo-remisoj.png` (la tabelo 10–14 movoj) | malrapida zomo al la supraj vicoj |
| 8 | «Smislov kaj Botvinnik en 1957: dek unu movoj.» | Smislov kontraŭ Botvinnik, «1957 · partio 22 · 11 movoj · ½–½» | — |
| 9 | «Botvinnik kaj Petrosjan en 1963: nur dek movoj, kaj — remiso.» | Botvinnik RESTAS, Smislov ŝanĝiĝas al Petrosjan; granda «10» ⚠ (se ambaŭ p21 kaj p22 konfirmiĝos: «10 movoj — dufoje!») | nur unu foto ŝoviĝas |
| 10 | «Ĉu vi pensas … neniam okazis? Ho jes: nul movoj!» | «Pli mallonge ol 10?» → ĝuste sur «nul movoj» — tabulo en la komenca pozicio (neniu peco movita) + grandega «0» | subita «pop» de la nulo |
| 11 | «En 1972 Fischer simple ne venis al la dua partio — li protestis kontraŭ la kameraoj.» | la komenca tabulo restas, horloĝo de Fischer kuras ⚠ (en la 2-a partio Fischer havis la blankajn — kontrolu), stampo «0–1 sen movoj»; supre foto Fischer + «1972 · partio 2» + forstrekita kamerao | panoramo supren |
| 12 | «En 2006 Kramnik ne ludis la kvinan partion, ĉar oni ŝlosis lian necesejon.» | foto Kramnik + «2006 · partio 5 · 0–1 sen movoj» + ŝlosita pordo (desegnita) | zomo |
| 13 | «Kaj ambaŭ tamen gajnis la matĉon — Fischer eĉ post nul kontraŭ du!» | RETEJO: `retejo-nul.png` — la du vicoj 1972 kaj 2006 + la noto «Kaj ambaŭ tamen gajnis la matĉon…» emfazita | brilo sur la noto |
| 14 | «Ĉu Gukeŝ, kun du kontraŭ kvar, ankaŭ povos? Abonu la kanalon Ŝakludo!» | «Sindarov 4 : 2 Gukeŝ» + «Restas ok partioj»; sur «Abonu» — RETEJO `retejo-supro.png` + granda «eo.chess.lipu.dev/mallongaj» + «Ĉiuj partioj kaj fontoj» + «Abonu» + la emblemo Ŝ | «Abonu» pulsas, lasta kadro restas ~2 s |

Ne prenis el Gemini: «sovetia emblemo» (ne necesa); «sago al la prenita peono sur c4» (la damo prenis kurieron).
Daŭro: ~175 vortoj, kun `--rapido=1.1` ≈ 65–70 s (la uzanto permesis pli ol 1 min).
