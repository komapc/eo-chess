"""Страница «Tekstoj» сайта eo.chess.lipu.dev: тексты роликов из skripto-legado.txt.

Запуск (из корня проекта, после каждой правки текста ролика):
    python3 -I tools/tekstoj_site.py site/public/tekstoj/index.html

Текст берётся из videos/NN-*/skripto-legado.txt (строки «N. ЗАГОЛОВОК» начинают раздел),
заголовки разделов в обычном регистре — из «## N. Titolo» в skripto.md того же ролика.
Ролик добавляется в VIDEOS; когда он выйдет, впишите его YouTube-ссылку в «youtube».

Картинки: подсказки «[EKRANO: bildoj/X.png]» и «[EKRANO: site/public/bildoj/X.png]» из skripto.md
вставляются перед абзацем, к которому относятся (остальные подсказки — Lichess, скриншоты — пропускаются,
повторы тоже). Картинки ролика копируются в site/public/tekstoj/<id>/ (PNG 1920×1080 + WebP 1280×720),
картинки сайта берутся из site/public/bildoj/ вместе с alt со страницы матча partioj/index.html. Для картинок ролика alt — в «alt».
Поля в тексте («bo kvin») пишутся нотацией («b5»): kampoj().
Нужен Pillow (есть и в системном python3, и в .venv).
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numeroj import ciferoj  # noqa: E402  числа цифрами (сценарий для чтения — словами)

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "site" / "public"
SKIP = ("#", "[", "*", ">", "---", "-")  # те же правила, что в tools/legado.py
EKRANO_IMG = re.compile(r"^\[EKRANO: ((?:site/public/)?bildoj/(?:[\w-]+/)?[\w.-]+\.png)\b")  # ankaŭ bildoj/vikipedio/X.png
KAMPO = re.compile(r"\b(a|bo|co|do|e|fo|go|ho)[ -](unu|du|tri|kvar|kvin|ses|sep|ok)\b", re.IGNORECASE)
LITEROJ = dict(a="a", bo="b", co="c", do="d", e="e", fo="f", go="g", ho="h")
NUMEROJ = dict(unu=1, du=2, tri=3, kvar=4, kvin=5, ses=6, sep=7, ok=8)


def kampoj(text):
    """«bo kvin» → «b5»: на сайте поля пишутся как в нотации (сценарий для чтения — словами)."""
    return KAMPO.sub(lambda m: f"{LITEROJ[m.group(1).lower()]}{NUMEROJ[m.group(2).lower()]}", text)


VIDEOS = [
    {
        "id": "v0",
        "dir": "videos/00-antaurigardo",
        "title": "Antaŭrigardo: Gukesh – Sindarov 2026",
        "youtube": "https://www.youtube.com/watch?v=QWy0LnjeLj0",
        "sources": "FIDE, Al Jazeera, World Chess, Vikipedio, Lichess, Polymarket, Daatan",
        # картинка ролика, совпадающая с картинкой сайта, → берём картинку сайта
        "same": {"03-kalendaro": "kalendaro"},
        "alt": {
            "01-titolo": "Titola bildo de la video: Matĉo por la mondĉampioneco — Gukesh – Sindarov. "
                         "Ĝenevo, 24.11 – 12.12.2026. Antaŭrigardo. Apude ŝaktabulo en la komenca pozicio.",
            "02-formato": "Kiel funkcias la matĉo: ĝis 14 partioj, venkas tiu, kiu unua atingas 7½ poentojn. "
                          "120 minutoj por 40 movoj, poste plus 30 minutoj; plus 30 sekundoj post ĉiu movo "
                          "ekde la 41-a. Neniu propono de remiso antaŭ la 40-a movo de nigro. Ĉe 7 : 7 tajbreko "
                          "la 12-an de decembro: 4 rapidaj partioj, poste ĉiam pli rapidaj. Premia fonduso: "
                          "2,5 milionoj da usonaj dolaroj, 200 000 por ĉiu gajnita partio. Fondaĵo Martin Bodmer, "
                          "Cologny (Ĝenevo), Svislando.",
            "04-gukesh": "Gukesh D., mondĉampiono, Barato. Naskiĝis la 29-an de majo 2006 en Ĉenajo. "
                         "Grandmajstro je la aĝo de 12 jaroj. 2024: venkinto de la Turniro de Kandidatoj "
                         "(Toronto). 2024: mondĉampiono — 7½ : 6½ kontraŭ Ding Liren (Singapuro). "
                         "Elo 2710, 26-a en la mondo (novembro 2026).",
            "05-ding-gukesh-p14": "Ding Liren – Gukesh, partio 14, Singapuro, 12.12.2024. Sur la tabulo: blanka "
                                  "reĝo g1, turo f4, kuriero a8, peono g3; nigra reĝo e5, turo b2, kuriero e6, "
                                  "peonoj f5 kaj g4. Sago montras la movon de la blanka turo de f4 al f2. "
                                  "Poentoj antaŭ la partio: 6½ : 6½. Blanko movas la turon al f2 kaj proponas "
                                  "ŝanĝon de turoj. Post la ŝanĝoj restas peona finludo. Ding rezignis post la "
                                  "58-a movo — Gukesh iĝis mondĉampiono.",
            "06-sindarov": "Javokhir Sindarov, defianto, Uzbekio. Naskiĝis la 8-an de decembro 2005 en Taŝkento. "
                           "Grandmajstro je la aĝo de 12 jaroj. 2025: venkinto de la Monda Pokalo de FIDE. "
                           "2026: Turniro de Kandidatoj (Kipro) — 10 el 14, sen malvenko. "
                           "Elo 2782, 4-a en la mondo (novembro 2026).",
            "07-komparo": "Ili du — Gukesh kaj Sindarov. Aĝo ĉe la 1-a partio: 20 kaj 20. Elo (novembro 2026): "
                          "2710 kaj 2782. Loko en la mondo: 26-a kaj 4-a. Venkoj inter ili en klasikaj partioj: "
                          "0 kaj 2, plus 1 remiso (Wijk aan Zee, januaro 2026). La plej juna matĉo por la "
                          "mondĉampioneco en la historio.",
        },
    },
    {
        "id": "v1",
        "dir": "videos/01-partio-1",
        "title": "Partio 1: Sindarov – Gukesh",
        "youtube": "https://www.youtube.com/watch?v=GRgvkIzwz24",
        "sources": "chess.com (GM Dejan Bojkov), FIDE, ESPN, Lichess, Vikipedio, Stockfish",
        "alt": {
            "01-ludantoj": "Partio 1. Blanke: Sindarov, Uzbekio, defianto, Elo 2782. Nigre: Gukesh, Barato, "
                           "mondĉampiono, Elo 2710. Cologny (Ĝenevo), la unua el 14 partioj.",
            "02-kramnik-2000": "Londono, 2000: Kasparov – Kramnik, 6½ : 8½. La berlina finludo, Kramnik nigre: "
                               "partioj 1, 3, 9 kaj 13 — ĉiuj remisoj. Kasparov ne venkis eĉ unu partion: "
                               "2 venkoj de Kramnik, 13 remisoj. Kramnik — la nova mondĉampiono. "
                               "Foto de Kasparov kaj Kramnik, 2001.",
            "03-berlina-finludo": "La berlina finludo: 1. e4 e5 2. Nf3 Nc6 3. Bb5 Nf6 4. O-O Nxe4 5. d4 Nd6 "
                                  "6. Bxc6 dxc6 7. dxe5 Nf5 8. Qxd8+ Kxd8. 9 173 majstraj partioj: blanko venkas "
                                  "17 %, remiso 72 %, nigro venkas 12 % (majstra datumbazo de Lichess).",
            "04-berlina-matcoj": "La berlina finludo en matĉoj por la mondĉampioneco: 2000 Kasparov – Kramnik, "
                                 "4 partioj, ĉiuj remisoj; 2013 Anand – Carlsen, 1 partio, remiso; 2014 Carlsen – "
                                 "Anand, 3 partioj: du remisoj kaj venko de blanko en la 11-a partio, kiu decidis "
                                 "la matĉon; 2026 Sindarov – Gukesh, partio 1: ?",
            "05-precizeco": "Precizeco en la 1-a partio laŭ la komputilo de Chess.com: Sindarov blanke 98,9 %, "
                            "Gukeŝ nigre 99,0 %. Neniu eraro dum 38 movoj (fonto: ESPN).",
        },
    },
    {
        "id": "v2",
        "dir": "videos/02-partio-2",
        "title": "Partio 2: Gukesh – Sindarov",
        "youtube": "https://www.youtube.com/watch?v=OSfVvtXZ79w",
        "sources": "ChessBase India, ESPN, Lichess, chess.com, ChessBase, chessgames.com, Vikipedio, Stockfish",
        "alt": {
            "01-ludantoj": "Partio 2. Blanke: Gukesh, Barato, mondĉampiono, Elo 2710. Nigre: Sindarov, Uzbekio, "
                           "defianto, Elo 2782. Cologny (Ĝenevo), la dua el 14 partioj.",
            "02-londona-sistemo": "La Londona sistemo: 1. d4, poste Bf4, e3, c3, Nf3, Nd2, Bd3 — blanko starigas "
                                  "la figurojn preskaŭ ĉiam same. Foto de Tower Bridge en Londono.",
            "03-londono-1922": "Londono, 1922: la Londona sistemo en 7 partioj de la turniro. Fotoj de Capablanca, "
                               "Aljeĥin kaj Rubinstein.",
            "04-londono-matcoj": "La Londona sistemo en matĉoj por la mondĉampioneco: 2023 Ding – Nepomnjaŝĉij, "
                                 "partio 6, 1–0; 2024 Ding – Gukesh, partioj 6 kaj 10, ambaŭ remisoj; "
                                 "2026 Gukesh – Sindarov, partio 2.",
            "05-gazetara": "En la gazetara konferenco. Gukeŝ: „nostalgia malfermo“ — li sufiĉe multe ludis ĝin "
                           "dum la pandemio. Sindarov ne atendis la Londonan sistemon, sed antaŭe multe studis "
                           "ĉi tiun varianton.",
            "06-mallongaj-d": "Ĉu rekordo? 20 movoj. Mallongaj partioj en matĉoj por la mondĉampioneco (ne ĉiuj): "
                              "2014 Carlsen – Anand, partio 9, 20 movoj, ripetado en la berlina defendo; "
                              "2013 Carlsen – Anand, partio 1, 16 movoj; 1963 Petrosjan – Botvinnik, partio 21, "
                              "10 movoj.",
        },
    },
    {
        "id": "v3",
        "dir": "videos/03-partio-3",
        "title": "Partio 3: Sindarov – Gukesh",
        "youtube": "https://www.youtube.com/watch?v=6N_9BGvNRbo",
        "sources": "Chess.com, ChessBase, ChessBase India, FIDE, Lichess, Stockfish",
        "alt": {
            "01-ludantoj": "Partio 3. Blanke: Sindarov, Uzbekio, defianto, Elo 2782. Nigre: Gukesh, Barato, "
                           "mondĉampiono, Elo 2710. Cologny (Ĝenevo), la tria el 14 partioj, poentaro 1 : 1.",
            "02-ljubojevic-spaskij": "Ljubojević – Spaskij, 1988: la sama partio ĝis 13… Qb8. 1988: 14. Be3; "
                                     "2026: 14. a3 — nova movo. Lichess (majstraj partioj): post 13… Qb8 "
                                     "ekzistis nur ĉi tiu partio.",
            "03-gazetara": "En la gazetara konferenco. Sindarov: „Mi ĝojas, ke mi tre bone defendis min.“ "
                           "Gukeŝ: „Oni multe pensas kaj multe provas esti pli ruza ol la alia.“",
            "04-partioj-1-2": "Ĝis nun: du remisoj. Partio 1, 24.11.2026, Sindarov – Gukesh, la berlina defendo, "
                              "38 movoj, ½ – ½. Partio 2, 25.11.2026, Gukesh – Sindarov, la Londona sistemo, "
                              "20 movoj, ½ – ½. Poentaro: 1 : 1.",
            "05-partio-1-kaj-3": "La sama malfermo — alia movo: en la partio 1 nigro ludis 5… Nd6, "
                                 "en la partio 3 — 5… Be7.",
        },
    },
    {
        "id": "v4",
        "dir": "videos/04-partio-4",
        "title": "Partio 4: Gukesh – Sindarov",
        "youtube": "https://www.youtube.com/watch?v=XrhuFo64zpA",
        "sources": "Chess.com, ChessBase India, FIDE, Championat.com, Lichess, Stockfish",
        "alt": {
            "01-ludantoj": "Partio 4. Blanke: Gukesh, Barato, mondĉampiono, Elo 2710. Nigre: Sindarov, Uzbekio, "
                           "defianto, Elo 2782. Cologny (Ĝenevo), la kvara el 14 partioj, poentaro 1½ : 1½.",
            "02-partioj-1-3": "Ĝis nun: tri remisoj. Partio 1, 24.11.2026, Sindarov – Gukesh, la berlina defendo, "
                              "38 movoj; partio 2, 25.11.2026, Gukesh – Sindarov, la Londona sistemo, 20 movoj; "
                              "partio 3, 26.11.2026, Sindarov – Gukesh, la berlina defendo, 60 movoj; ĉiuj ½ – ½. "
                              "Poentaro: 1½ : 1½.",
            "03-be2": "La rusa defendo: post 4… d5 estas 582 majstraj partioj. 5. Nbd2 — 530 partioj, "
                      "5. Be2 — 1 partio (2020), aliaj movoj — 51 partioj. Post 5. Be2 Nc6: neniu partio — "
                      "la pozicio estas tute nova. Fonto: Lichess, majstraj partioj.",
            "04-poentaro": "Kvar remisoj sinsekve: partioj 1–4, ĉiuj ½ – ½ (38, 20, 60 kaj 34 movoj). "
                           "Poentaro: 2 : 2.",
            "05-gazetara": "Post la partio. Gukeŝ pri 9. Qb1: „Ĝi estis simple tro bela.“ Sindarov: „Ĝenerale "
                           "ŝako estas egala ludo: se ambaŭ ludas bone, ĉiam estos remiso.“",
        },
    },
    {
        "id": "v5",
        "dir": "videos/05-partio-5",
        "title": "Partio 5: Sindarov – Gukesh",
        "youtube": "https://www.youtube.com/watch?v=JOZsKVyJYiw",
        "sources": "Chess.com, ChessBase, ChessBase India, FIDE, Championat.com, Lichess, Stockfish, Vikipedio",
        "alt": {
            "01-ludantoj": "Partio 5. Blanke: Sindarov, Uzbekio, defianto, Elo 2782. Nigre: Gukesh, Barato, "
                           "mondĉampiono, Elo 2710. Cologny (Ĝenevo), la kvina el 14 partioj, poentaro 2 : 2.",
            "02-partioj-1-4": "Ĝis nun: kvar remisoj. Partio 1, 24.11.2026, 38 movoj; partio 2, 25.11.2026, 20 movoj; "
                              "partio 3, 26.11.2026, 60 movoj; partio 4, 28.11.2026, 34 movoj; ĉiuj ½ – ½. "
                              "Poentaro: 2 : 2.",
            "07-du-du": "2 : 2 post kvar remisoj: Sindarov kaj Gukeŝ.",
            "08-vikipedio-hra": "Vikipedio en Esperanto, artikolo „Hinda reĝa atako“: emfazitaj estas la movoj "
                                "1. Ĉf3 … 7. e4 — ĝuste la movoj de Sindarov. eo.wikipedia.org, CC BY-SA 4.0.",
            "09-vikipedio-reti": "Vikipedio en Esperanto, artikolo „Malfermo Reti“. eo.wikipedia.org, CC BY-SA 4.0.",
            "03-datumbazo": "Post 11. Nc4 — Lichess: nur 4 majstraj partioj. 11… e5 — 3 partioj, 11… Ng4 — 1 partio, "
                            "11… b5 — neniu. En ĉi tiu pozicio neniu majstro ludis 11… b5. "
                            "Fonto: Lichess, majstraj partioj.",
            "04-horlogxo": "La horloĝo post 31. f3: Gukeŝ — 10:32 minutoj, Sindarov — 21:28 minutoj. "
                           "Ĝis la 40-a movo restis 10 movoj. Fonto: oficiala PGN de FIDE.",
            "05-poentaro": "La unua venko: partioj 1–4 ½ – ½, partio 5 1 – 0 (47 movoj). Sindarov 3 : 2 Gukeŝ. "
                           "Restas naŭ partioj; la 6-a partio: 30.11.2026, Gukeŝ blanke.",
            "06-premio": "Kiom valoras venko? 200 000 $ por ĉiu venko en klasika partio. "
                         "La tuta premifonduso: 2,5 milionoj $. Fonto: Chess.com.",
        },
    },
    {
        "id": "v6",
        "dir": "videos/06-partio-6",
        "title": "Partio 6: Gukesh – Sindarov",
        "youtube": "https://www.youtube.com/watch?v=nIhYQoqAYzQ",
        "sources": "Chess.com, The Guardian, AFP, Gazeta.uz, ANI, Championat.com, FIDE, ChessBase, ChessBase India, "
                   "Crestbook (Sergej Ŝipov), Hikaru Nakamura, Lichess, Stockfish, Vikipedio",
        "alt": {
            "01-ludantoj": "Partio 6. Blanke: Gukesh, Barato, mondĉampiono, Elo 2710. Nigre: Sindarov, Uzbekio, "
                           "defianto, Elo 2782. Cologny (Ĝenevo), la sesa el 14 partioj, Sindarov gvidas 3 : 2.",
            "02-partioj-1-5": "Ĝis nun: kvar remisoj kaj unu venko. Partioj 1–4: ½ – ½ (38, 20, 60 kaj 34 movoj); "
                              "partio 5: 1 – 0, 47 movoj. Poentaro: Sindarov 3 : 2 Gukeŝ.",
            "sicilia-defendo": "Vikipedio en Esperanto, artikolo „Sicilia defendo“: 1. e4 c5. "
                               "eo.wikipedia.org, CC BY-SA 4.0.",
            "drako-konstelacio": "Drako — stelfiguro de la norda ĉielo: mapo de la stelfiguro kaj foto de la steloj. "
                                 "Mapo: Torsten Bronger, Kxx; foto: Till Credner, AlltheSky.com; CC BY-SA 3.0, "
                                 "el la artikolo de Vikipedio en Esperanto.",
            "03-datumbazo": "Post 2. Nf3 — Lichess: 523 463 majstraj partioj. 2… d6 — 46 %, 2… Nc6 — 27 %, "
                            "2… e6 — 23 %, 2… g6 — 2 %: nur ĉirkaŭ 2 % de la partioj, la „hiperakcelita drako“. "
                            "Fonto: Lichess, majstraj partioj.",
            "03-datumbazo-b": "Post 6… Nd5 — Lichess: 441 majstraj partioj. 7. Qe4 — 342 partioj, 7. Qb3 — 78, "
                              "7. Bd2 — nur 2. Gukeŝ elektis la maloftan 7. Bd2, sed Sindarov estis preta. "
                              "Fonto: Lichess, majstraj partioj.",
            "04-horlogxo": "La horloĝo post 19… Na5: Gukeŝ — 27:39 minutoj, Sindarov — 34:01 minutoj. "
                           "Ĝis la 40-a movo restis 21 movoj. Fonto: oficiala PGN de FIDE.",
            "04-horlogxo-b": "La horloĝo post 23. Qg4: Gukeŝ — 9:04 minutoj, Sindarov — 27:49 minutoj. "
                             "Ĝis la 40-a movo restis 17 movoj. Fonto: oficiala PGN de FIDE.",
            "04-horlogxo-c": "La horloĝo post 25… Qxc4: Gukeŝ — 6:36 minutoj, Sindarov — 23:58 minutoj. "
                             "Ĝis la 40-a movo restis 15 movoj. Fonto: oficiala PGN de FIDE.",
            "09-takso": "La takso de Stockfish por movoj 1–25: proksimume egala ĝis 13… Rxf3, poste 21. Qe2? "
                        "kaj 23. Qg4?? — la grafikaĵo falas al la flanko de nigro.",
            "05-poentaro": "Du venkoj sinsekve: partioj 1–4 ½ – ½, partio 5 1 – 0, partio 6 0 – 1. "
                           "Sindarov 4 : 2 Gukeŝ. Restas ok partioj; la 7-a partio: 2.12.2026, Sindarov blanke.",
            "06-historio": "Reveno post –2: nur kvarfoje. 1886 Steinitz kontraŭ Zukertort, 1892 Steinitz kontraŭ "
                           "Ĉigorin, 1935 Euwe kontraŭ Aljeĥin, 1972 Fischer kontraŭ Spaskij — matĉoj por la "
                           "mondĉampioneco, en kiuj ludanto estis du aŭ pli da poentoj malantaŭe kaj tamen gajnis "
                           "la titolon. Fonto: Chess.com.",
            "08-cxenajo-2013": "Ĉenajo 2013: Carlsen – Anand 6½ : 3½. Post kvar remisoj: venkoj en la 5-a kaj "
                               "6-a partioj. Carlsen fariĝis mondĉampiono. Fotoj: Stefan64, CC BY-SA 3.0.",
            "07-premio": "Kiom valoras venko? 200 000 $ por ĉiu venko en klasika partio. Sindarov jam gajnis: "
                         "2 × 200 000 $ = 400 000 $. Fonto: Chess.com.",
        },
    },
]

NAV = ('<nav class="nav" aria-label="Paĝoj"><a href="/">Hejmo</a><a href="/partioj/">Matĉo 2026</a><a href="/glosaro/">Glosaro</a><a href="/mallongaj/">Mallongaj partioj</a><a href="/tcec/">TCEC</a><a href="/tekstoj/" aria-current="page">Tekstoj</a><a href="https://tp.chess.lipu.dev/" hreflang="tok" lang="tok">toki pona</a></nav>')

def ld_pagxo(nomo, url):
    """JSON-LD por paĝo de la retejo (WebPage → WebSite, eldonas la kanalo ŝakludo); kiel en partioj_site.py."""
    js = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": nomo, "url": url,
                     "inLanguage": "eo",
                     "isPartOf": {"@type": "WebSite", "name": "Ŝako en Esperanto · ŝakludo",
                                  "url": "https://eo.chess.lipu.dev/"},
                     "publisher": {"@type": "Organization", "name": "ŝakludo", "url": "https://eo.chess.lipu.dev/",
                                   "sameAs": ["https://www.youtube.com/@%C5%9Dakludo"]}},
                    ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{js}</script>'



def sections(video_dir):
    titles = {}
    for line in (video_dir / "skripto.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## (\d+)\. (.+?)(?:\s+\(~[^)]*\))?\s*$", line)
        if m:
            titles[m.group(1)] = m.group(2)
    out, cur = [], None
    for line in (video_dir / "skripto-legado.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(\d+)\. (.+)$", line)
        if m and line.upper() == line:
            cur = {"no": m.group(1), "title": titles.get(m.group(1), m.group(2).capitalize()), "paras": []}
            out.append(cur)
        elif cur is None:
            raise SystemExit(f"{video_dir}: teksto antaŭ la unua sekcio: {line[:60]!r}")
        else:
            cur["paras"].append(line)
    return out


def screens(video_dir):
    """{(N раздела, номер абзаца): [пути картинок из EKRANO]} — картинки стоят перед этим абзацем."""
    md = (video_dir / "skripto.md").read_text(encoding="utf-8").split("\n### ⚠")[0]
    out, counts, cur, seen = {}, {}, None, set()
    for line in md.splitlines():
        l = line.strip()
        m = re.match(r"^## (\d+)\. ", l)
        if m:
            cur = m.group(1)
            counts[cur] = 0
            continue
        if cur is None:
            continue
        im = EKRANO_IMG.match(l)
        if im and im.group(1) not in seen:
            seen.add(im.group(1))
            lst = out.setdefault((cur, counts[cur]), [])
            serio = lambda x: re.sub(r"-[a-z]\.png$", "", x)   # шаги «06-x-a…d» → только последний (полная карточка)
            if lst and serio(lst[-1]) == serio(im.group(1)) != lst[-1]:
                lst[-1] = im.group(1)
            else:
                lst.append(im.group(1))
        if l and not l.startswith(SKIP):
            counts[cur] += 1
    return out, counts


# La bildo de la „tajbreko“ ne plu estas sur la paĝo de la matĉo (14.12.2026: ĝi ne necesis), sed ĝi restas en la teksto de video 0.
TAJBREKO_ALT = ("„Tajbreko“ (decidaj partioj) ĉe 7 : 7, la 12-an de decembro: 1. kvar rapidaj partioj, 15 minutoj plus "
                "10 sekundoj; 2. du rapidaj partioj, 10 minutoj plus 5 sekundoj; 3. du fulmaj partioj, 3 minutoj plus "
                "2 sekundoj; 4. fulmaj partioj, 3 minutoj plus 2 sekundoj, ĝis la unua venko. Ĉiu sekva paŝo nur se "
                "la poentaro ankoraŭ estas egala.")


def site_alts():
    """alt de la bildoj de la retejo — el la paĝo de la matĉo (ekde 14.12.2026 /partioj/)."""
    page = (PUBLIC / "partioj" / "index.html").read_text(encoding="utf-8")
    alts = {m.group(1): html.unescape(m.group(2))
            for m in re.finditer(r'<img src="/?bildoj/([\w-]+)\.webp"[^>]*? alt="([^"]*)"', page)}
    alts.setdefault("tajbreko", TAJBREKO_ALT)
    return alts


def publish_image(v, path, alts):
    """→ (src WebP, href PNG, alt) для картинки из подсказки EKRANO."""
    from PIL import Image
    stem = Path(path).stem
    if not path.startswith("site/public/"):
        stem_site = v.get("same", {}).get(stem)
        if stem_site is None:
            src = ROOT / v["dir"] / path
            out = PUBLIC / "tekstoj" / v["id"]
            out.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out / f"{stem}.png")
            Image.open(src).convert("RGB").resize((1280, 720), Image.LANCZOS).save(
                out / f"{stem}.webp", quality=88, method=6)
            if stem not in v["alt"]:
                raise SystemExit(f"{v['id']}: mankas alt por {stem} en VIDEOS[…]['alt']")
            base = f"/tekstoj/{v['id']}/{stem}"
            return f"{base}.webp", f"{base}.png", v["alt"][stem]
        stem = stem_site
    for ext in ("png", "webp"):
        if not (PUBLIC / "bildoj" / f"{stem}.{ext}").exists():
            raise SystemExit(f"mankas site/public/bildoj/{stem}.{ext} — rulu tools/bildoj_site.py")
    if stem not in alts:
        raise SystemExit(f"mankas alt por bildoj/{stem}.webp en site/public/partioj/index.html")
    return f"/bildoj/{stem}.webp", f"/bildoj/{stem}.png", alts[stem]


def figure(src, href, alt, first):
    e = html.escape
    lazy = "" if first else ' loading="lazy"'
    return (f'    <figure class="shot"><a href="{e(href)}"><img src="{e(src)}" width="1280" height="720"'
            f'{lazy} alt="{e(alt)}"></a></figure>')


def article(v):
    secs = sections(ROOT / v["dir"])
    shots, counts = screens(ROOT / v["dir"])
    for s in secs:
        if counts.get(s["no"]) != len(s["paras"]):
            raise SystemExit(f"{v['dir']}: skripto.md kaj skripto-legado.txt malsamas en sekcio {s['no']} "
                             f"— rulu tools/legado.py")
    alts = site_alts()
    words = sum(len(p.split()) for s in secs for p in s["paras"])
    e = html.escape
    if v["youtube"]:
        watch = f'<p class="vid-link"><a href="{e(v["youtube"])}">Spekti en YouTube</a></p>'
    else:
        watch = '<p class="vid-link muted">La video aperos baldaŭ en la kanalo.</p>'
    toc = "".join(f'<li><a href="#{v["id"]}-{s["no"]}">{e(kampoj(s["title"]))}</a></li>' for s in secs)
    body, nfig = [], 0
    for s in secs:
        items = []
        for i, p in enumerate(s["paras"]):
            for path in shots.get((s["no"], i), []):
                items.append(figure(*publish_image(v, path, alts), first=nfig == 0))
                nfig += 1
            items.append(f"    <p>{e(ciferoj(kampoj(p)))}</p>")
        paras = "\n".join(items)
        body.append(f'  <section id="{v["id"]}-{s["no"]}">\n    <h3>{e(kampoj(s["title"]))}</h3>\n{paras}\n  </section>')
    pics = " Kun la bildoj el la video; alklaku bildon por la plena grandeco." if nfig else ""
    return f'''<article class="script" id="{v["id"]}">
  <h2><span class="vid-no">{v["id"][1:]}</span> {e(kampoj(v["title"]))}</h2>
  {watch}
  <p class="note">Ĉirkaŭ {words // 10 * 10} vortoj · ĉ. {round(words / 125)} minutoj. Fontoj: {e(v["sources"])}.{pics}</p>
  <ol class="toc">{toc}</ol>
{chr(10).join(body)}
</article>'''


def page():
    arts = "\n\n".join(article(v) for v in VIDEOS)
    return f'''<!doctype html>
<html lang="eo">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Tekstoj de la videoj · Esperanto chess video transcripts</title>
<meta name="description" content="La plenaj tekstoj de la videoj de la kanalo ŝakludo pri la matĉo por la mondĉampioneco 2026 (Gukesh – Sindarov), esperante. Transcripts of the World Chess Championship 2026 videos in Esperanto.">
<link rel="canonical" href="https://eo.chess.lipu.dev/tekstoj/">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:locale" content="eo_EO">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="https://eo.chess.lipu.dev/tekstoj/">
<meta property="og:title" content="Tekstoj de la videoj · ŝakludo">
<meta property="og:description" content="La plenaj tekstoj de la videoj pri la matĉo Gukesh – Sindarov 2026, esperante.">
<meta property="og:image" content="https://eo.chess.lipu.dev/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
{ld_pagxo("Tekstoj de la videoj", "https://eo.chess.lipu.dev/tekstoj/")}
</head>
<body>
<div class="wrap">

<header class="top">
  {NAV}
  <p class="kicker"><a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a> · ŝako esperante</p>
  <h1>Tekstoj de la videoj</h1>
  <p class="sub">Kion ni diras en la videoj, por legi, kontroli aŭ uzi por lerni Esperanton.</p>
</header>

{arts}

<footer>
  <p>Neoficiala retejo de la kanalo <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>. Parto de <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p>Ĉi tiu retejo ekzistas ankaŭ en <a href="https://eo.wikipedia.org/wiki/Tokipono">tokipono</a>: <a href="https://tp.chess.lipu.dev/" hreflang="tok">tp.chess.lipu.dev</a>.</p>
  <p lang="en" class="muted">Full Esperanto transcripts of the ŝakludo videos about the 2026 World Chess Championship match.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>Agordoj pri kuketoj</a></p>
</footer>

</div>
</body>
</html>
'''


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(), encoding="utf-8")
    print(f"{out}: {len(VIDEOS)} video(j)")
