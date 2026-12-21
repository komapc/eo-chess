"""Страница https://eo.chess.lipu.dev/en/chess-pieces/ — названия шахматных фигур на 20 языках (по-английски, для поиска).

    .venv/bin/python -I tools/pecnomoj_site.py

Данные — здесь же (LINGVOJ, SIGNIFOJ); сеть не нужна. Сверено 21.12.2026 по трём источникам: Wikidata (Q134–Q139),
шаблон «Chess names» английской Википедии, приложение «Chess pieces» английского Викисловаря. Буквы нотации — по шаблону
Википедии; эсперанто D/K/Ĉ — ещё и по партиям в eo.wikipedia (Dh5, Kc4, Ĉf6). У хинди букв нет: второго источника не нашлось.
Названия на эсперанто — как в glosaro.md, ссылки на его якоря.
Строка в sitemap.xml и карточка на главной — ручные (вне блоков blogo).
"""
import html as h
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import navo  # noqa: E402

URL = "https://eo.chess.lipu.dev/en/chess-pieces/"
CELO = navo.PUBLIC / "en" / "chess-pieces" / "index.html"
TITOLO = "Chess piece names in different languages: 20-language table"
H1 = "Chess piece names in different languages"
PRISKRIBO = ("King, queen, rook, bishop, knight and pawn in 20 languages — Esperanto, Spanish, French, German, Russian, "
             "Arabic, Hebrew, Hindi, Chinese, Japanese and more — with notation letters and what each name literally means.")
OG_BILDO = "https://eo.chess.lipu.dev/og-portalo.png"

PECOJ = [("♔", "King"), ("♕", "Queen"), ("♖", "Rook"), ("♗", "Bishop"), ("♘", "Knight"), ("♙", "Pawn")]
ANKROJ = ["regxo", "damo", "turo", "kuriero", "cxevalo", "peono"]          # glosaro.md

# (angla nomo, kodo, [reĝo, damo, turo, kuriero, ĉevalo, peono], literoj K Q R B N aŭ None); „nomo|transskribo“
LINGVOJ = [
    ("Esperanto", "eo", ["reĝo", "damo, reĝino", "turo", "kuriero", "ĉevalo, kavaliro", "peono"], "R D T K Ĉ"),
    ("English", "en", ["king", "queen", "rook", "bishop", "knight", "pawn"], "K Q R B N"),
    ("Arabic", "ar", ["ملك|malik", "وزير|wazīr", "رخ|rukhkh", "فيل|fīl", "حصان|ḥiṣān", "بيدق|baydaq"], "م و ر ف ح"),
    ("Chinese", "zh", ["王|wáng", "后|hòu", "車 / 车|jū", "象|xiàng", "馬 / 马|mǎ", "兵|bīng"], "K Q R B N"),
    ("Czech", "cs", ["král", "dáma", "věž", "střelec", "jezdec", "pěšec"], "K D V S J"),
    ("Dutch", "nl", ["koning", "dame", "toren", "loper", "paard", "pion"], "K D T L P"),
    ("French", "fr", ["roi", "dame", "tour", "fou", "cavalier", "pion"], "R D T F C"),
    ("German", "de", ["König", "Dame", "Turm", "Läufer", "Springer", "Bauer"], "K D T L S"),
    ("Greek", "el", ["βασιλιάς|vasiliás", "βασίλισσα|vasílissa", "πύργος|pýrgos", "αξιωματικός|axiomatikós",
                     "ίππος|íppos", "πιόνι|pióni"], "Ρ Β Π Α Ι"),
    ("Hebrew", "he", ["מלך|melekh", "מלכה|malka", "צריח|tsariakh", "רץ|rats", "פרש|parash", "רגלי|ragli"], "מ מה צ ר פ"),
    ("Hindi", "hi", ["राजा|rājā", "वज़ीर, रानी|vazīr, rānī", "हाथी|hāthī", "ऊँट|ūṁṭ", "घोड़ा|ghoṛā", "प्यादा|pyādā"], None),
    ("Hungarian", "hu", ["király", "vezér", "bástya", "futó", "huszár", "gyalog"], "K V B F H"),
    ("Italian", "it", ["re", "donna, regina", "torre", "alfiere", "cavallo", "pedone"], "R D T A C"),
    ("Japanese", "ja", ["キング|kingu", "クイーン|kuīn", "ルーク|rūku", "ビショップ|bishoppu", "ナイト|naito", "ポーン|pōn"], "K Q R B N"),
    ("Polish", "pl", ["król", "hetman", "wieża", "goniec", "skoczek", "pion"], "K H W G S"),
    ("Portuguese", "pt", ["rei", "dama, rainha", "torre", "bispo", "cavalo", "peão"], "R D T B C"),
    ("Russian", "ru", ["король|korol’", "ферзь|ferz’", "ладья|lad’ya", "слон|slon", "конь|kon’", "пешка|peshka"], "Кр Ф Л С К"),
    ("Spanish", "es", ["rey", "dama, reina", "torre", "alfil", "caballo", "peón"], "R D T A C"),
    ("Turkish", "tr", ["şah", "vezir", "kale", "fil", "at", "piyon"], "Ş V K F A"),
    ("Ukrainian", "uk", ["король|korol", "ферзь|ferz", "тура|tura", "слон|slon", "кінь|kin", "пішак|pishak"], "Кр Ф Т С К"),
]
DEKSTRE = {"ar", "he"}

SIGNIFOJ = [
    ("King", [("king", "almost everywhere"), ("shah", "Turkish")]),
    ("Queen", [("lady", "Esperanto, Czech, Dutch, French, German, Italian, Portuguese, Spanish"),
               ("queen", "English, Chinese, Greek, Hebrew"),
               ("vizier (a king’s minister)", "Arabic, Hindi, Russian, Turkish, Ukrainian"),
               ("leader or commander", "Hungarian, Polish")]),
    ("Rook", [("tower", "Esperanto, Czech, Dutch, French, German, Greek, Hebrew, Italian, Polish, Portuguese, Spanish, Ukrainian"),
              ("castle or bastion", "Turkish, Hungarian"), ("boat", "Russian"), ("chariot", "Chinese"), ("elephant", "Hindi")]),
    ("Bishop", [("elephant", "Arabic, Chinese, Russian, Turkish, Ukrainian and, through Arabic, Spanish"),
                ("courier or runner", "Esperanto, Dutch, German, Hebrew, Hungarian, Polish"),
                ("bishop", "English, Portuguese"), ("jester", "French"), ("standard-bearer", "Italian"), ("shooter", "Czech"),
                ("officer", "Greek"), ("camel", "Hindi")]),
    ("Knight", [("horse", "Esperanto, Arabic, Chinese, Dutch, Greek, Hindi, Italian, Portuguese, Russian, Spanish, Turkish, Ukrainian"),
                ("rider", "Czech, French, Hebrew"), ("jumper", "German, Polish"), ("hussar", "Hungarian"), ("knight", "English")]),
    ("Pawn", [("foot soldier", "Chinese, Czech, Hebrew, Hindi, Hungarian, Italian, Portuguese, Spanish, Ukrainian"),
              ("peasant", "German")]),
]


def cxelo(kodo, teksto, i):
    nomo, _, trans = teksto.partition("|")
    if kodo == "eo":
        unua, _, dua = nomo.partition(", ")
        nomo_h = f'<a href="/glosaro/#{ANKROJ[i]}">{unua}</a>' + (f", {dua}" if dua else "")
    else:
        nomo_h = h.escape(nomo)
    dir_ = ' dir="rtl"' if kodo in DEKSTRE else ""
    t = f'<span class="trans">{h.escape(trans)}</span>' if trans else ""
    return f'<td><span lang="{kodo}"{dir_}>{nomo_h}</span>{t}</td>'


def tabelo():
    kapo = "".join(f'<th scope="col"><span class="fig" aria-hidden="true">{s}</span> {n}</th>' for s, n in PECOJ)
    vicoj = []
    for nomo, kodo, nomoj, literoj in LINGVOJ:
        assert len(nomoj) == 6 and (literoj is None or len(literoj.split()) == 5), nomo
        # ĉiu litero en propra <bdi>: ankaŭ en la hebrea kaj araba la ordo restas K Q R B N de maldekstre
        lit = f'<span lang="{kodo}">' + " ".join(f"<bdi>{x}</bdi>" for x in literoj.split()) + "</span>" if literoj else "—"
        vicoj.append(f'      <tr{" class=" + chr(34) + "nun" + chr(34) if kodo == "eo" else ""}><th scope="row">{nomo}</th>'
                     + "".join(cxelo(kodo, t, i) for i, t in enumerate(nomoj)) + f'<td class="lit">{lit}</td></tr>')
    return ('  <div class="scroll" tabindex="0" role="region" aria-label="Chess piece names by language">\n  <table>\n'
            f'    <thead><tr><th scope="col">Language</th>{kapo}<th scope="col">Letters<span class="trans">K Q R B N</span></th></tr></thead>\n'
            "    <tbody>\n" + "\n".join(vicoj) + "\n    </tbody>\n  </table>\n  </div>")


def signifoj():
    return "\n".join(
        f'    <dt>{p}</dt>\n    <dd>' + "; ".join(f"<b>{h.escape(s)}</b> — {h.escape(l)}" for s, l in e) + ".</dd>"
        for p, e in SIGNIFOJ)


def pagxo():
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": H1, "description": PRISKRIBO, "url": URL, "inLanguage": "en",
          "isPartOf": {"@type": "WebSite", "name": "Ŝako en Esperanto · ŝakludo", "url": "https://eo.chess.lipu.dev/"},
          "publisher": {"@type": "Organization", "name": "ŝakludo", "url": "https://eo.chess.lipu.dev/"}}
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITOLO}</title>
<meta name="description" content="{PRISKRIBO}">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#101613">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="article">
<meta property="og:locale" content="en_US">
<meta property="og:site_name" content="ŝakludo · lipu.dev">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="{H1}">
<meta property="og:description" content="{PRISKRIBO}">
<meta property="og:image" content="{OG_BILDO}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
<script defer src="https://geo.lipu.dev/consent.js" data-ga="G-5YPG95DL5B" data-notice="off" data-accent="var(--accent)"></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<div class="wrap">

<header class="top">
  <div lang="eo">{navo.html("/en/chess-pieces/")}</div>
  <h1>{H1}</h1>
  <p class="sub">The six chess pieces in 20 languages, starting with <a href="https://en.wikipedia.org/wiki/Esperanto">Esperanto</a>, the language of this site. Below the table: what the names literally mean. The bishop, for example, is an elephant in Russian and a jester in French.</p>
</header>

<section class="glossary pecnomoj" aria-labelledby="names">
  <h2 id="names">Table of chess piece names</h2>
{tabelo()}
  <p class="note">“Letters” are the ones used to write down moves, in the order king, queen, rook, bishop, knight; pawn moves normally have no letter. They are a trap for readers: K is the king in English but the bishop (<i lang="eo">kuriero</i>) in Esperanto, so Esperanto Kc4 is English Bc4. International game files, and this site, use the English letters.</p>
</section>

<section class="glossary pecnomoj" aria-labelledby="meanings">
  <h2 id="meanings">What the names mean</h2>
  <dl>
{signifoj()}
  </dl>
  <p class="note">Japanese borrows all six names from English. <i>Pawn</i>, <i>pion</i>, <i>piyon</i> and Esperanto <i lang="eo">peono</i> belong to one word family. The English word “rook” goes back, through Arabic <i>rukhkh</i>, to the old Persian name of the piece.</p>
</section>

<section class="glossary" aria-labelledby="esperanto">
  <h2 id="esperanto">Chess in Esperanto</h2>
  <p>In Esperanto chess is <i lang="eo">ŝako</i>, check is <i lang="eo">ŝak</i> and checkmate is <i lang="eo">ŝakmato</i>. The <a href="/glosaro/" hreflang="eo">Esperanto–English–Russian chess glossary</a> explains about 90 more terms, and the <a href="/blogo/" hreflang="eo">weekly blog</a> and the <a href="/partioj/" hreflang="eo">annotated games of the 2026 World Championship</a> show them in use.</p>
</section>

<section class="glossary" aria-labelledby="sources">
  <h2 id="sources">Sources</h2>
  <p class="note">Names checked on 21 December 2026 against <a href="https://www.wikidata.org/wiki/Q138">Wikidata</a>, the <a href="https://en.wikipedia.org/wiki/Chess_piece#Names">table of names in Wikipedia</a> (also the source of the letters and meanings) and the <a href="https://en.wiktionary.org/wiki/Appendix:Chess_pieces">chess pieces appendix in Wiktionary</a>. Many languages also have informal names; the table gives the usual chess terms.</p>
</section>

<footer>
  <p>Unofficial site of the YouTube channel <a href="https://www.youtube.com/@%C5%9Dakludo">ŝakludo</a>: chess in Esperanto. Part of <a href="https://lipu.dev/">lipu.dev</a>.</p>
  <p class="muted"><a href="#" data-lipu-consent-open>Cookie settings</a></p>
</footer>

</div>
</body>
</html>
"""


if __name__ == "__main__":
    CELO.parent.mkdir(parents=True, exist_ok=True)
    CELO.write_text(pagxo(), encoding="utf-8")
    print(f"{CELO.relative_to(navo.RADIKO)}: {len(LINGVOJ)} lingvoj")
