"""Водяной знак (akvomarko) канала ŝakludo: 150×150 PNG — зелёный круг с белой «Ŝ», как аватар.

YouTube показывает его в правом нижнем углу каждого ролика как кнопку подписки.
Запуск:  .venv/bin/python -I tools/akvomarko.py   → videos/kanalo/akvomarko.png
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards_00 import ACCENT, TEXT, font  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
N, K = 150, 4                      # итоговый размер и сглаживание (рисуем в K раз крупнее)


def main():
    s = N * K
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, s - 1, s - 1], fill=ACCENT + (255,))
    f = font(int(s * 0.62), True)
    # «Ŝ» с циркумфлексом: центрируем по реальной рамке глифа, а не по базовой линии
    x0, y0, x1, y1 = d.textbbox((0, 0), "Ŝ", font=f)
    d.text(((s - (x1 - x0)) / 2 - x0, (s - (y1 - y0)) / 2 - y0), "Ŝ", font=f, fill=TEXT + (255,))
    out = ROOT / "videos/kanalo/akvomarko.png"
    img.resize((N, N), Image.LANCZOS).save(out, optimize=True)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
