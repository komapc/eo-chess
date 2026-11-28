"""Рендер ролика по videovico.json: картинки + медленный наезд + переходы между группами + звук.

Запуск:  .venv/bin/python -I tools/rendero.py videos/00-antaurigardo sono/v0-provo-df-pk-r118.wav eligo/v0-malneto.mp4 [fps=30] [procesoj=6]
Наезд 100→104 % идёт непрерывно внутри «группы» (варианты одной карточки, см. videovico.py);
между группами — перекрёстное растворение 0,3 с; внутри группы картинка меняется мгновенно.

Инкрементально: ролик режется на куски по группам, каждый кусок кодируется в H.264 отдельно и хранится
в кэше <папка вывода>/.kasxmemoro/<хэш>.mp4. Хэш берётся от всего, что влияет на кадры куска: содержимое
картинок, времена кадров, fps и код этого файла. При следующем запуске перерисовываются только изменившиеся
куски, остальные берутся из кэша; куски склеиваются без перекодирования, звук накладывается заново.
Если сдвинулся звук (перезапись фраз), меняются времена почти всех кусков — тогда рендер всё равно полный.
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import wave
from multiprocessing import Pool
from pathlib import Path

from PIL import Image

W, H = 1920, 1080
ZOOM = 0.04
FADE = 0.3
CODE = hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:12]   # правка этого файла сбрасывает кэш


def spans(S):
    out = []
    for i, s in enumerate(S):
        a = b = i
        while a > 0 and S[a - 1]["grupo"] == s["grupo"]:
            a -= 1
        while b < len(S) - 1 and S[b + 1]["grupo"] == s["grupo"]:
            b += 1
        out.append((S[a]["de"], S[b]["ĝis"]))
    return out


def frame_at(t, S, SP, imgs):
    i = max(k for k, s in enumerate(S) if s["de"] <= t + 1e-9)

    def draw(k):
        g0, g1 = SP[k]
        z = 1 + ZOOM * min(1.0, max(0.0, (t - g0) / max(0.1, g1 - g0)))
        c = (1 - 1 / z) / 2          # дробная рамка → плавный наезд без дрожания
        return imgs[S[k]["bildo"]].resize((W, H), Image.BICUBIC, box=(c * W, c * H, W - c * W, H - c * H))

    cur = draw(i)
    if i > 0 and S[i - 1]["grupo"] != S[i]["grupo"] and t - S[i]["de"] < FADE:
        return Image.blend(draw(i - 1), cur, (t - S[i]["de"]) / FADE)
    return cur


def blocks(S, fps, nfr):
    """Куски по группам: [(n0, n1, индексы кадров-шотов группы)]; кадр n показывает время n / fps."""
    starts = [k for k in range(len(S)) if k == 0 or S[k]["grupo"] != S[k - 1]["grupo"]]
    out = []
    for j, k in enumerate(starts):
        k2 = starts[j + 1] if j + 1 < len(starts) else len(S)
        n0 = 0 if j == 0 else math.ceil(S[k]["de"] * fps - 1e-6)
        n1 = nfr if k2 == len(S) else math.ceil(S[k2]["de"] * fps - 1e-6)
        if n1 > n0:
            out.append((n0, n1, list(range(k, k2))))
    return out


def block_key(S, SP, blk, fps, hashes):
    n0, n1, ks = blk
    k0 = ks[0]
    d = {"code": CODE, "fps": fps, "n": [n0, n1], "span": SP[k0],
         "shots": [[hashes[S[k]["bildo"]], S[k]["de"], S[k]["ĝis"]] for k in ks],
         # первые FADE секунд — растворение из последнего кадра предыдущей группы
         "prev": [hashes[S[k0 - 1]["bildo"]], S[k0 - 1]["de"], SP[k0 - 1]] if k0 > 0 else None}
    return hashlib.sha1(json.dumps(d, sort_keys=True).encode()).hexdigest()[:20]


def render_block(args):
    vd, S, SP, n0, n1, ks, fps, out = args
    need = {S[k]["bildo"] for k in ks} | ({S[ks[0] - 1]["bildo"]} if ks[0] > 0 else set())
    imgs = {}
    for b in need:
        im = Image.open(vd / b).convert("RGB")
        imgs[b] = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
    tmp = out.with_name(out.stem + ".tmp.mp4")
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), str(tmp)], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(frame_at(n / fps, S, SP, imgs).tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg завершился с ошибкой на куске {out.name}")
    os.replace(tmp, out)
    return n1 - n0


def main(vdir, audio_rel, out_rel, fps=30, nproc=6):
    vd = Path(vdir)
    S = json.loads((vd / "videovico.json").read_text(encoding="utf-8"))
    with wave.open(str(vd / audio_rel)) as w:
        total = w.getnframes() / w.getframerate()
    nfr = int(round(total * fps))
    out = vd / out_rel
    cache = out.parent / ".kasxmemoro"
    cache.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    hashes = {b: hashlib.sha1((vd / b).read_bytes()).hexdigest()[:16] for b in {s["bildo"] for s in S}}
    SP = spans(S)
    B = blocks(S, fps, nfr)
    assert B[0][0] == 0 and B[-1][1] == nfr and all(a[1] == b[0] for a, b in zip(B, B[1:])), "куски не стыкуются"
    keys = [block_key(S, SP, blk, fps, hashes) for blk in B]
    todo = [(vd, S, SP, n0, n1, ks, fps, cache / f"{k}.mp4")
            for (n0, n1, ks), k in zip(B, keys) if not (cache / f"{k}.mp4").exists()]
    todo.sort(key=lambda a: a[3] - a[4])                    # длинные куски первыми — ровнее загрузка
    nnew = sum(a[4] - a[3] for a in todo)
    print(f"{len(B)} pecoj; novaj {len(todo)} ({nnew} el {nfr} kadroj)", flush=True)
    if todo:
        with Pool(min(nproc, len(todo))) as pool:
            for _ in pool.imap_unordered(render_block, todo):
                pass
    lst = cache / "listo.txt"
    lst.write_text("".join(f"file '{k}.mp4'\n" for k in keys))
    tmp_out = out.with_name(out.stem + ".tmp.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-i", str(vd / audio_rel), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp_out)], check=True)
    os.replace(tmp_out, out)        # открытый в плеере старый файл не ломается
    keep = set(keys)
    for p in cache.glob("*.mp4"):
        if p.stem not in keep:
            p.unlink()
    print(f"preta: {out} · {nfr} kadroj, {total:.1f} s, en {time.time() - t0:.0f} s "
          f"(rerenderitaj {nnew} kadroj)")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 30, int(a[4]) if len(a) > 4 else 6)
