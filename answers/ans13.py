"""第13章の演習の解答（付録A）

実行：python3 answers/ans13.py
第13章のコード（ch13.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch13.py").read_text(encoding="utf-8"))

class Watchful(Guard):
    """全開なのに上がらない、を見つける"""
    count, base = 0, 0

    def __call__(self, r, y):
        u = super().__call__(r, y)
        if u < self.pid.hi:
            self.count, self.base = 0, y
        else:
            self.count += 1
            if y > self.base + 1:
                self.count, self.base = 0, y
            if self.count >= 60:
                self.trip = "全開なのに上がらない"
        return u


w = Watchful(plain(), lo=5, hi=200, jump=5, rate=10)
# 断線
cut = lambda t: -100 if t >= 300 else 0
log = run(Oven(y=150), w, 150, 1200, load=cut)
when = next(t for t, _, _, u in log[301:] if u == 0)
print(f"{when} 秒で停止：{w.trip}")


def frozen(c):
    t = -1

    def sense(y):
        nonlocal t
        t += 1
        return max(y, 146) if t < 300 else 146
    return run(Oven(y=150), c, 150, 4000, sense=sense)


g = Guard(plain(), lo=5, hi=200, jump=5, rate=10)
log = frozen(g)
top = max(y for _, _, y, _ in log)
print(f"最高 {top:.0f} ℃、見張り {g.trip}")


class Forgot(PID):
    def __call__(self, r, y):
        first = self.old
        u = super().__call__(r, y)
        self.old = first if first is not None else y
        return u


for kind in (PID, Forgot):
    c = kind(1.2, 0.02, 12, tf=1.25, lo=0, hi=100)
    log = run(Oven(), c, 60, 900)
    print(f"{kind.__name__:6} {log[-1][2]:.1f} ℃")
