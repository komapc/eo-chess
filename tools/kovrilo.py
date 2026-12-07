"""Обложка-крючок на первые секунды шорта: кадр 0 — то, что видят в ленте до свайпа.
Доска, огромный знак поверх неё, крупный текст, жёлтая плашка, два фото. Ролик НЕ пересобирается:
PNG накладывается поверх готового mp4 (видео перекодируется, звук копируется как есть).

Запуск:  .venv/bin/python -I tools/kovrilo.py [фильтр]
         все ролики из videos/kanalo/kovriloj.json (или только те, где путь содержит «фильтр»).
Выход:   <ролик>-k.mp4 рядом с исходным; PNG — <папка ролика>/kovrilo-<ключ>.png.
         Пропускается, если выход новее ролика, kovriloj.json и этого скрипта.
Раскладка — в безопасной зоне TikTok (сверху 205, снизу 320, справа 140 при y ≥ 1000), годится и для Shorts.
Спецификация обложки: supro, pgn+ply (позиция после полухода; ply 0 — начальная) или kadro {t, skatolo}
(доска, вырезанная из кадра самого ролика), sagoj ["c4e6"], signo (+ signo_grando, ruga), grande, plato,
fotoj [{dosiero, nomo, kredito, skatolo?}], dauxro (с, по умолчанию 1.2).
"""
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import chess.pgn
import chess.svg
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, BG, TEXT, MUTED, board_png, canvas, font  # noqa: E402
from miniaturoj import fit, photo  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "videos/kanalo/kovriloj.json"
W, H = 1080, 1920
FLAVA, RUGA = (255, 214, 92), (226, 72, 58)
BSZ, BX0, BY0 = 720, 180, 275          # доска 180…900 × 275…995
CX = 500                                # центр текста ниже y 1000 (справа 140 — кнопки TikTok)


def tabulo(k, src):
    if "kadro" in k:
        png = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(k["kadro"]["t"]), "-i", str(src),
                              "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"],
                             capture_output=True, check=True).stdout
        return Image.open(BytesIO(png)).convert("RGB").crop(tuple(k["kadro"]["skatolo"])).resize((BSZ, BSZ),
                                                                                                 Image.LANCZOS)
    b, last = chess.Board(), None
    if k.get("ply"):
        game = chess.pgn.read_game(open(ROOT / k["pgn"], encoding="utf-8"))
        for i, mv in enumerate(game.mainline_moves()):
            if i == k["ply"]:
                break
            b.push(mv)
            last = mv
    sagoj = [chess.svg.Arrow(chess.parse_square(s[:2]), chess.parse_square(s[2:4]), color="#E8A33Dd9")
             for s in k.get("sagoj", [])]
    return board_png(b, BSZ, arrows=sagoj, lastmove=last)


def kovrilo(k, src, out):
    img, d = canvas((W, H))
    d.rectangle([0, 0, W, 14], fill=ACCENT)
    d.text((W // 2, 240), k["supro"], font=fit(d, k["supro"], 46, 900), fill=ACCENT, anchor="mm")
    bp = tabulo(k, src)
    img.paste(bp, (BX0, BY0), bp if bp.mode == "RGBA" else None)
    d = ImageDraw.Draw(img)
    if k.get("signo"):
        s = k["signo"]
        f = fit(d, s, k.get("signo_grando", 520), BSZ - 20)
        d.text((W // 2, BY0 + BSZ // 2), s, font=f, fill=RUGA if k.get("ruga") else FLAVA, anchor="mm",
               stroke_width=max(8, f.size // 40), stroke_fill=BG)
    d.text((CX, 1092), k["grande"], font=fit(d, k["grande"], 150, 860), fill=TEXT, anchor="mm",
           stroke_width=4, stroke_fill=BG)
    if k.get("plato"):
        f = fit(d, k["plato"], 80, 780)
        w = d.textlength(k["plato"], font=f)
        d.rounded_rectangle([CX - w / 2 - 32, 1178, CX + w / 2 + 32, 1278], radius=20, fill=FLAVA)
        d.text((CX, 1228), k["plato"], font=f, fill=BG, anchor="mm")
    for i, p in enumerate(k.get("fotoj", [])[:2]):
        x = 80 + i * 440
        ph = Image.open(ROOT / p["dosiero"])
        if p.get("skatolo"):
            ph = ph.crop(tuple(p["skatolo"]))
        photo(img, ph, x, 1300, 400, 230, top=p.get("supro", 0.12))
        d.text((x + 200, 1558), p["nomo"], font=fit(d, p["nomo"], 44, 390), fill=TEXT, anchor="mm")
    kred = " · ".join(p["kredito"] for p in k.get("fotoj", []) if p.get("kredito"))
    if kred:
        d.text((CX, 1590), kred, font=fit(d, kred, 18, 860), fill=MUTED, anchor="mm")
    img.save(out)


def main(filtro=""):
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    mtime = max(SPEC.stat().st_mtime, Path(__file__).stat().st_mtime)
    for vid, key in spec["videoj"].items():
        if filtro not in vid:
            continue
        src = ROOT / vid
        out = src.with_name(src.stem + "-k.mp4")
        if out.exists() and out.stat().st_mtime > max(mtime, src.stat().st_mtime):
            print("ne ŝanĝita:", out.relative_to(ROOT))
            continue
        k = spec["kovriloj"][key]
        png = src.with_name(f"kovrilo-{key}.png")
        kovrilo(k, src, png)
        t = str(k.get("dauxro", 1.2))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-loop", "1", "-framerate", "30",
                        "-t", t, "-i", str(png), "-filter_complex",
                        "[1:v]format=yuv420p[c];[0:v][c]overlay=eof_action=pass[v]", "-map", "[v]", "-map", "0:a",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(*sys.argv[1:2])
