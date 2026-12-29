"""第6章の演習の解答（付録A）

実行：python3 answers/ans06.py
第6章のコード（ch06.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

for kind in (Wound, Paused):
    goal = lambda t: 230 if t < 1500 else 150
    log = run(Oven(), kind(1.25, 0.0125), goal, 5000)
    out = [t for t, r, y, _ in log
           if t >= 1500 and abs(y - r) > 5]
    print(kind.__name__, out[-1] + 1 - 1500, "秒")


for tt in (2, 20, 200):
    c = Pulled(1.25, 0.0125)
    c.tt = tt
    log = run(Oven(), c, 180, 1500)
    top = max(y for _, _, y, _ in log)
    print(f"tt = {tt:3}  {abs(top - 180):.1f} ℃")
