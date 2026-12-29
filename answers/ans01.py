"""第1章の演習の解答（付録A）

実行：python3 answers/ans01.py
第1章のコード（ch01.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

print(f"{run(Oven(), P(1), 80, 1500)[-1][2]:.2f} ℃")


for L in (10, 40):
    late = run(Oven(L=L), onoff, 60, 2000)[600:]
    ys = [y for _, _, y, _ in late]
    print(f"L = {L}  幅 {max(ys) - min(ys):.1f} ℃")


def hysteresis(gap):
    on = True

    def ctrl(r, y):
        nonlocal on
        if y > r + gap:
            on = False
        elif y < r - gap:
            on = True
        return 100 if on else 0
    return ctrl


for gap in (0, 2, 5):
    c = hysteresis(gap)
    late = run(Oven(), c, 60, 3600)[600:]
    ys = [y for _, _, y, _ in late]
    us = [u for _, _, _, u in late]
    n = sum(a != b for a, b in zip(us, us[1:]))
    print(f"±{gap} ℃  幅 {max(ys) - min(ys):.1f} ℃",
          f" 入り切り {n} 回")
