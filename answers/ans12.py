"""第12章の演習の解答（付録A）

実行：python3 answers/ans12.py
第12章のコード（ch12.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

def tardy(wait):
    c = PID(*g)
    c.start(150, 150, 65)
    t = -1

    def ctrl(r, y):
        nonlocal t
        t += 1
        return c(r, y) + (20 if t >= 60 + wait else 0)
    return run(Oven(y=150), ctrl, 150, 1200,
               load=lambda t: -20 if t >= 60 else 0)


g = order(2, 100, 20, 3)
for wait in (0, 30):
    log = tardy(wait)
    low = 150 - min(y for _, _, y, _ in log)
    print(f"{wait:2} 秒遅れ  谷 {low:.1f} ℃",
          f" 面積 {iae(log):.0f}")


for m in (4, 1.2):
    inner = PID(1 / lam, 1 / lam / (4 * lam), dt=DT)
    c = Position(1.57 / (m * lam), inner, top=1)
    log = run(Cart(), c, 0.1, 4, DT)
    print(f"{m} 倍  行き過ぎ {over(log):.0f} %")


class Door(Heated):
    def step(self, u, dt):
        self.hot.step(u, dt)
        # 同じ大きさの熱に直す
        self.oven.d = self.d * 4
        self.oven.step(self.hot.y - 20, dt)
        self.y = self.oven.y


Heated = Door
for name, two in (("一つ", False), ("二つ", True)):
    log = drop(two)
    low = 150 - min(y for _, _, y, _ in log)
    print(f"PID が{name}  谷 {low:.1f} ℃",
          f" 面積 {iae(log):.0f}")
