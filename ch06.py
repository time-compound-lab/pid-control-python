"""第6章 張り付いた出力の裏で、積分がたまる

実行：python3 ch06.py
"""
from pid import *


class Wound:
    """上限と下限を付けただけの PI（まずい所がある）"""

    def __init__(self, kp, ki, lo=0, hi=100):
        self.kp, self.ki = kp, ki
        self.lo, self.hi = lo, hi
        self.i = 0

    def __call__(self, r, y):
        self.i += self.ki * (r - y)
        u = self.kp * (r - y) + self.i
        return min(max(u, self.lo), self.hi)


for goal in (60, 120, 180, 200):
    log = run(Oven(), Wound(1.25, 0.0125), goal, 1500)
    top = max(y for _, _, y, _ in log)
    full = sum(u >= 100 for _, _, _, u in log)
    print(f"{goal:3} ℃ へ 行き過ぎ {top - goal:4.1f} ℃",
          f" 全開 {full:3} 秒")


c = Wound(1.25, 0.0125)
o = Oven()
for t in range(400):
    y = o.y
    u = c(180, y)
    if t in (0, 60, 120, 180, 240, 300, 360):
        p = 1.25 * (180 - y)
        print(f"{t:3} 秒 {y:5.1f} ℃  出力 {u:3.0f}",
              f" P {p:4.0f}  I {c.i:4.0f}")
    o.step(u, 1)


class Clamped(Wound):
    """1. I を上下の限りに収める"""

    def __call__(self, r, y):
        u = super().__call__(r, y)
        self.i = min(max(self.i, self.lo), self.hi)
        return u


class Paused(Wound):
    """2. 張り付いて、さらに押すときは足さない"""

    def __call__(self, r, y):
        old = self.i
        u = super().__call__(r, y)
        want = self.kp * (r - y) + self.i
        if (want - u) * (r - y) > 0:
            self.i = old
        return u


class Pulled(Wound):
    """3. はみ出した分だけ、I を引き戻す"""
    tt = 20

    def __call__(self, r, y):
        u = super().__call__(r, y)
        want = self.kp * (r - y) + self.i
        self.i += (u - want) / self.tt
        return u


def cut(c):
    """150 ℃ の炉で、60 秒から 600 秒間、電源を切る"""
    t, c.i = -1, 65

    def ctrl(r, y):
        nonlocal t
        t += 1
        u = c(r, y)
        return 0 if 60 <= t < 660 else u
    return run(Oven(y=150), ctrl, 150, 3000)


for kind in (Wound, Clamped, Paused, Pulled):
    up = run(Oven(), kind(1.25, 0.0125), 180, 1500)
    off = cut(kind(1.25, 0.0125))
    a = max(y for _, _, y, _ in up) - 180
    b = max(y for _, _, y, _ in off) - 150
    print(f"{kind.__name__:7} 180 ℃ へ",
          f"{abs(a):4.1f} ℃  電源切れ {b:4.1f} ℃")


def capped(hi):
    """弁は 50 % までしか開かない。hi：教えた上限"""
    c = Paused(1.25, 0.0125, hi=hi)
    goal = lambda t: 125 if t < 1800 else 100
    return run(Oven(), lambda r, y: min(c(r, y), 50),
               goal, 3600)


for name, hi in (("教えない", 100), ("教えた", 50)):
    log = [x for x in capped(hi) if x[0] >= 1800]
    drop = next(t for t, _, y, _ in log if y < 119)
    print(name, f"下がるまで {drop - 1800} 秒、",
          f"100 秒後 {log[100][2]:.0f} ℃")
