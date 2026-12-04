#!/usr/bin/env python3
"""Tradukitaj titoloj/priskriboj kaj etikedoj por YouTube Studio.

  python3 -I tools/yt_tradukoj.py videos/00-antaurigardo videos/01-partio-1 ...

Legas <dir>/tradukoj.json (titoloj, enkondukoj, nomoj de ĉapitroj, fontoj, etikedoj) kaj
la esperantan «## Priskribo» en <dir>/youtube.md (tempoj de ĉapitroj, ligiloj, fotoj).
Skribas en youtube.md: la sekcion «## Tradukoj» (inter markiloj, rekreata ĉiufoje) kaj
la sekcion «## Etikedoj (tags)». Kontrolas: titolo ≤100, priskribo ≤5000, neniu < >,
etikedoj ≤500, neniu vorto pri la rezulto (spoiler).
"""
import datetime
import json
import re
import sys
from pathlib import Path

SITE = "https://eo.chess.lipu.dev/"
LANG = {
    "en": dict(nomo="English", cap="Chapters:", rekte="Follow the games live:",
               retejo="Video text, calendar and glossary (in Esperanto):",
               partio="Annotated game (warning: shows the result):",
               fontoj="Sources:", taksoj="Evaluations: Stockfish.",
               sub="The video is in Esperanto, with Esperanto and English subtitles "
                   "(YouTube can translate them automatically: ⚙ → Subtitles/CC → Auto-translate).",
               krad="#Esperanto #chess #Gukesh #Sindarov"),
    "es": dict(nomo="Español", cap="Capítulos:", rekte="Sigue las partidas en directo:",
               retejo="Texto del vídeo, calendario y glosario (en esperanto):",
               partio="Partida comentada (atención: muestra el resultado):",
               fontoj="Fuentes:", taksoj="Evaluaciones: Stockfish.",
               sub="El vídeo está en esperanto, con subtítulos en esperanto e inglés "
                   "(YouTube puede traducirlos automáticamente: ⚙ → Subtítulos → Traducir automáticamente).",
               krad="#Esperanto #ajedrez #Gukesh #Sindarov"),
    "pt": dict(nomo="Português", cap="Capítulos:", rekte="Acompanhe as partidas ao vivo:",
               retejo="Texto do vídeo, calendário e glossário (em esperanto):",
               partio="Partida comentada (atenção: mostra o resultado):",
               fontoj="Fontes:", taksoj="Avaliações: Stockfish.",
               sub="O vídeo está em esperanto, com legendas em esperanto e inglês "
                   "(o YouTube pode traduzi-las automaticamente: ⚙ → Legendas → Traduzir automaticamente).",
               krad="#Esperanto #xadrez #Gukesh #Sindarov"),
    "fr": dict(nomo="Français", cap="Chapitres :", rekte="Suivez les parties en direct :",
               retejo="Texte de la vidéo, calendrier et glossaire (en espéranto) :",
               partio="Partie commentée (attention : le résultat y figure) :",
               fontoj="Sources :", taksoj="Évaluations : Stockfish.",
               sub="La vidéo est en espéranto, avec des sous-titres en espéranto et en anglais "
                   "(YouTube peut les traduire automatiquement : ⚙ → Sous-titres → Traduire automatiquement).",
               krad="#Esperanto #échecs #Gukesh #Sindarov"),
    "de": dict(nomo="Deutsch", cap="Kapitel:", rekte="Die Partien live verfolgen:",
               retejo="Text des Videos, Kalender und Glossar (auf Esperanto):",
               partio="Kommentierte Partie (Achtung: mit Ergebnis):",
               fontoj="Quellen:", taksoj="Bewertungen: Stockfish.",
               sub="Das Video ist auf Esperanto, mit Untertiteln auf Esperanto und Englisch "
                   "(YouTube kann sie automatisch übersetzen: ⚙ → Untertitel → Automatisch übersetzen).",
               krad="#Esperanto #Schach #Gukesh #Sindarov"),
    "ru": dict(nomo="Русский", cap="Главы:", rekte="Партии в прямом эфире:",
               retejo="Текст видео, календарь и глоссарий (на эсперанто):",
               partio="Партия с комментариями (осторожно: там виден результат):",
               fontoj="Источники:", taksoj="Оценки: Stockfish.",
               sub="Видео на эсперанто, с субтитрами на эсперанто и английском "
                   "(YouTube может перевести их автоматически: ⚙ → Субтитры → Перевести).",
               krad="#Esperanto #шахматы #Гукеш #Синдаров"),
    "hi": dict(nomo="हिन्दी", cap="अध्याय:", rekte="बाज़ियाँ लाइव देखें:",
               retejo="वीडियो का पाठ, कैलेंडर और शब्दावली (एस्पेरांतो में):",
               partio="टिप्पणियों सहित बाज़ी (सावधान: इसमें नतीजा दिखता है):",
               fontoj="स्रोत:", taksoj="मूल्यांकन: Stockfish।",
               sub="वीडियो एस्पेरांतो में है, एस्पेरांतो और अंग्रेज़ी उपशीर्षकों के साथ "
                   "(YouTube इन्हें अपने-आप अनुवाद कर सकता है: ⚙ → उपशीर्षक → अपने-आप अनुवाद करें)।",
               krad="#Esperanto #शतरंज #Gukesh #Sindarov"),
    "uz": dict(nomo="Oʻzbekcha", cap="Boblar:", rekte="Partiyalarni jonli kuzating:",
               retejo="Video matni, taqvim va lugʻat (esperanto tilida):",
               partio="Izohli partiya (diqqat: natija koʻrsatilgan):",
               fontoj="Manbalar:", taksoj="Baholar: Stockfish.",
               sub="Video esperanto tilida, esperanto va ingliz tilidagi subtitrlar bilan "
                   "(YouTube ularni avtomatik tarjima qila oladi: ⚙ → Subtitrlar → Avtomatik tarjima).",
               krad="#Esperanto #shaxmat #Gukesh #Sindarov"),
}
# La bloko de fotoj iras en ĉiun tradukon angle (nomoj, permesiloj kaj URL-oj restas).
FOTOJ_EN = [
    ("Fotoj (Wikimedia Commons, eltonditaj):", "Photos (Wikimedia Commons, cropped):"),
    ("Fotoj (Wikimedia Commons):", "Photos (Wikimedia Commons):"),
    ("Foto (Kasparov kaj Kramnik, 2001):", "Photo (Kasparov and Kramnik, 2001):"),
    ("publika havaĵo", "public domain"),
    ("La berlina muro", "Berlin Wall"),
    ("Nepomnjaŝĉij", "Nepomniachtchi"),
    ("Petrosjan", "Petrosian"),
    ("Miĥail Botvinnik", "Mikhail Botvinnik"),
    ("Viktor Korĉnoj", "Viktor Korchnoi"),
    ("Aljeĥin", "Alekhine"),
    ("Ekrankopioj de Vikipedio en Esperanto", "Screenshots of the Esperanto Wikipedia"),
    ("Kadro el elsendo de Hikaru Nakamura", "Frame from Hikaru Nakamura's stream"),
    ("Garri Kasparov", "Garry Kasparov"),
    ("Sergej Ŝipov", "Sergey Shipov"),
    ("Carlsen kaj Anand", "Carlsen and Anand"),
    ("Drako (stelfiguro) — mapo:", "Draco constellation — map:"),
    ("; foto: ", "; photo: "),
    ("Ekrankopio de Vikipedio en Esperanto", "Screenshot of the Esperanto Wikipedia"),
    ("Ĉigorin", "Chigorin"),
    ("Smislov", "Smyslov"),
    ("nekonata aŭtoro", "unknown author"),
    ("Emoĝioj", "Emoji"),
    ("Emoĝio", "Emoji"),
]
SPOILER = re.compile(r"draw|remis|remiz|ничь|empat|nulle|unentschieden|ड्रॉ|durang|"
                     r"победи|venkis|ganó|gagn|gewann|venceu|yutdi", re.I)
MARK0, MARK1 = "<!-- tradukoj: el tradukoj.json per tools/yt_tradukoj.py; ne redaktu mane -->", "<!-- /tradukoj -->"


def sekcio(md, nomo):
    m = re.search(r"^## " + re.escape(nomo) + r"\n(.*?)(?=^## |\Z)", md, re.S | re.M)
    if not m:
        sys.exit(f"mankas «## {nomo}»")
    return m


def fotoj(desc):
    ls = desc.splitlines()
    i = next((i for i, l in enumerate(ls) if l.startswith("Foto")), None)
    if i is None:
        return ""
    bloko = []
    for l in ls[i:]:
        if not l.strip():
            break
        bloko.append(l)
    t = "\n".join(bloko)
    for a, b in FOTOJ_EN:
        t = t.replace(a, b)
    if re.search(r"[ĉĝĥĵŝŭĈĜĤĴŜŬ]", t):
        print("  ! fotoj: restas esperanto:", [l for l in t.splitlines() if re.search(r"[ĉĝĥĵŝŭ]", l)])
    return t


def etikedoj_longo(tags):
    return sum(len(t) + 2 * (" " in t) for t in tags) + len(tags) - 1


def unu(d):
    d = Path(d)
    md = (d / "youtube.md").read_text()
    data = json.loads((d / "tradukoj.json").read_text())
    desc = sekcio(md, "Priskribo").group(1)
    tempoj = re.findall(r"^(\d+:\d\d) ", desc, re.M)
    rekte = re.search(r"https://lichess\.org/broadcast/\S+", desc)
    partio = re.search(r"https://eo\.chess\.lipu\.dev/partioj/\d+/", desc)
    foto = fotoj(desc)
    print(d.name)
    eraroj = 0
    out = [MARK0, "## Tradukoj",
           "Studio → Subtekstoj → Aldoni lingvon → kolumno «Titolo kaj priskribo». "
           "La lingvo de la video restas esperanto. Fotoj: angle en ĉiu traduko."]
    if data.get("_noto"):
        out.append(f"> {data['_noto']}")
    for lg, titolo in data["titoloj"].items():
        L = LANG[lg]
        caps = data["capitroj"][lg]
        if len(caps) != len(tempoj):
            sys.exit(f"{lg}: {len(caps)} ĉapitroj, sed {len(tempoj)} tempoj en la priskribo")
        p = [data["enkonduko"][lg], "", L["sub"], "", L["cap"]]
        p += [f"{t} {c}" for t, c in zip(tempoj, caps)]
        p.append("")
        if rekte:
            p.append(f"{L['rekte']} {rekte.group(0)}")
        p.append(f"{L['retejo']} {SITE}")
        if partio:
            p.append(f"{L['partio']} {partio.group(0)}")
        p += ["", f"{L['fontoj']} {data['fontoj']}." + (f" {L['taksoj']}" if data.get("stockfish") else "")]
        if foto:
            p += ["", foto]
        p += ["", L["krad"]]
        teksto = "\n".join(p)
        prob = []
        if len(titolo) > 100:
            prob.append(f"titolo {len(titolo)}>100")
        if len(teksto) > 5000:
            prob.append(f"priskribo {len(teksto)}>5000")
        if re.search(r"[<>]", titolo + teksto):
            prob.append("< aŭ >")
        sp = SPOILER.findall(titolo + "\n" + teksto)
        if sp:
            prob.append(f"spoiler? {sp}")
        eraroj += bool(prob)
        print(f"  {lg}: titolo {len(titolo)}/100, priskribo {len(teksto)}/5000 {'; '.join(prob)}")
        out += ["", f"### {lg} — {L['nomo']}", "Titolo:", "```", titolo, "```",
                "Priskribo:", "```", teksto, "```"]
    out.append(MARK1)
    bloko = "\n".join(out) + "\n"
    if MARK0 in md:
        md = md[:md.index(MARK0)] + bloko + md[md.index(MARK1) + len(MARK1) + 1:]
    else:
        md = md.rstrip("\n") + "\n\n" + bloko

    tags = data["etikedoj"]
    n = etikedoj_longo(tags)
    print(f"  etikedoj: {len(tags)}, longo {n}/500")
    eraroj += n > 500
    m = sekcio(md, "Etikedoj (tags)")
    hodiau = datetime.date.today().strftime("%d.%m.%Y")
    korpo = (", ".join(tags) + "\n\n"
             f"> Etendita la {hodiau} (tools/yt_tradukoj.py, el tradukoj.json) — apliki en Studio: "
             f"Detaloj → Montri pli → Etikedoj. Longo laŭ YouTube: {n}/500.\n"
             f"> Kradvortoj — propono por la fino de la esperanta priskribo (la unuaj 3 aperas "
             f"super la titolo): {data['kradvortoj']}\n\n")
    md = md[:m.start(1)] + korpo + md[m.end(1):]
    (d / "youtube.md").write_text(md)
    return eraroj


if __name__ == "__main__":
    e = sum(unu(d) for d in sys.argv[1:])
    sys.exit(1 if e else 0)
