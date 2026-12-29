"""第13章 温度計が外れたら、加熱は全開になる

実行：python3 ch13.py
"""
from pid import *


class Guard:
    """PID の外側の見張り。おかしければ safe を出し続ける"""

    def __init__(self, pid, lo, hi, jump, rate,
                 u=0, safe=0):
        self.pid, self.lo, self.hi = pid, lo, hi
        self.jump, self.rate = jump, rate
        # いま出ている量
        self.u, self.safe = u, safe
        self.old = self.trip = None

    def check(self, y):
        # NaN も弾く
        if y is None or y != y:
            return "読めない"
        if not self.lo <= y <= self.hi:
            return "範囲の外"
        if (self.old is not None
                and abs(y - self.old) > self.jump):
            return "跳びすぎ"
        return None

    def reset(self, y):
        """人が確かめてから呼ぶ。safe の量から始め直す"""
        self.old = self.trip = None
        self.pid.start(y, y, self.u)

    def __call__(self, r, y):
        self.trip = self.trip or self.check(y)
        if self.trip:
            self.u = self.safe
            return self.safe
        self.old, i = y, self.pid.i
        want = self.pid(r, y)
        # 1 回に変えてよい量
        most = self.rate * self.pid.dt
        u = min(max(want, self.u - most),
                self.u + most)
        # 抑えた向きへは、I をためない
        if (want - u) * (self.pid.i - i) > 0:
            self.pid.i = i
        self.u = u
        return u


def plain():
    c = PID(*order(2, 100, 20, 3), lo=0, hi=80)
    c.start(150, 150, 65)
    return c


def guarded(rate=10):
    return Guard(plain(), lo=5, hi=200, jump=5,
                 rate=rate, u=65)


def unplug(c):
    """300 秒で線が抜け、0 ℃ と読まれる"""
    t = -1

    def sense(y):
        nonlocal t
        t += 1
        return 0.0 if t >= 300 else y
    return run(Oven(y=150), c, 150, 1500, sense=sense)


g = guarded()
for name, c in {"見張りなし": plain(),
                "見張りあり": g}.items():
    log = unplug(c)
    print(f"{name} 最高",
          f"{max(x[2] for x in log):.0f} ℃、",
          f"最後の加熱 {log[-1][3]:.0f} %")
print("止めたわけ：", g.trip)


for name, c in {"見張りなし": plain(),
                "1 秒に 10 %": guarded(10),
                "1 秒に 1 %": guarded(1)}.items():
    log = run(Oven(y=150), c, 120, 900)
    print(f"{settle(log):3} 秒、行き過ぎ",
          f"{over(log):.0f} % ", name)


def takeover(ready):
    """600 秒まで手動で 65 %。そのあと自動へ"""
    c = PID(*order(2, 100, 20, 3), lo=0, hi=100)
    c.start(144, 144, 65)
    t = -1

    def ctrl(r, y):
        nonlocal t
        t += 1
        if t < 600:
            if not ready:
                # 裏で動かし続ける
                c(r, y)
            return 65
        if t == 600 and ready:
            # いまの 65 % から始める
            c.start(r, y, 65)
        return c(r, y)
    return run(Oven(y=144), ctrl, 150, 1500,
               load=lambda t: -3)


for name, ready in (("裏で動かし続けた", False),
                    ("引き継いだ", True)):
    log = takeover(ready)
    top = max(x[2] for x in log)
    print(f"跳び {abs(log[600][3] - 65):4.1f} %、",
          f"最高 {top:.1f} ℃ ", name)


def late(n):
    """測定値を n 回分だけ古くする"""
    past = deque(maxlen=n + 1)

    def sense(y):
        past.append(y)
        return past[0]
    return sense


for n in (0, 10, 20, 30, 45):
    c = PID(*order(2, 100, 20, 3), lo=0, hi=80)
    c.start(150, 150, 65)
    log = run(Oven(y=150), c, 152, 1500,
              sense=late(n))
    ys = [y for t, _, y, _ in log if t > 1000]
    print(f"{n:2} 秒古く 行き過ぎ {over(log):3.0f} %",
          f"最後の揺れ {max(ys) - min(ys):.2f} ℃")
