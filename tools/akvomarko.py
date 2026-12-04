"""Водяной знак (akvomarko) канала ŝakludo: 150×150 PNG — тот же рисунок, что аватар (tools/avataro.py).

YouTube показывает его в правом нижнем углу каждого ролика как кнопку подписки.
Запуск:  .venv/bin/python -I tools/akvomarko.py   → videos/kanalo/akvomarko.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avataro import ROOT, bildo  # noqa: E402


def main():
    out = ROOT / "videos/kanalo/akvomarko.png"
    bildo(150).save(out, optimize=True)
    print(out, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
