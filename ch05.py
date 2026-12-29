"""第5章 周期を変えたら、別の PID になった

実行：python3 ch05.py
"""
from pid import *


class Naive:
    """よく見かける書き方（まずい所がある）"""

    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.total, self.last = 0, None

    def __call__(self, r, y):
        e = r - y
        self.total += e
        d = 0 if self.last is None else e - self.last
        self.last = e
        return (self.kp * e + self.ki * self.total
                + self.kd * d)


for dt in (0.5, 1, 2, 5):
    c = Naive(1.2, 0.015, 8)
    log = run(Oven(), c, 60, 900, dt)
    print(f"周期 {dt:<3} 秒 行き過ぎ {over(log):2.0f} %",
          f" 最後 {log[-1][2]:.1f} ℃")


class Timed(Naive):
    """Δt を入れた書き方"""

    def __init__(self, kp, ki, kd, dt):
        super().__init__(kp, ki * dt, kd / dt)


for dt in (0.5, 1, 2, 5):
    c = Timed(1.2, 0.015, 8, dt)
    log = run(Oven(), c, 60, 900, dt)
    print(f"周期 {dt:<3} 秒 行き過ぎ {over(log):2.0f} %",
          f" 最後 {log[-1][2]:.1f} ℃")


def cliff(dt):
    """揺れが育ち始めるむだ時間（秒）"""
    L = 20
    while True:
        o = Oven(L=L, y=60)
        c = Timed(1.25, 0.0125, 0, dt)
        # 60 ℃ を保つ分
        c.total = 20 / c.ki
        n = round(6000 / dt)
        if grows(run(o, c, 61, n * dt, dt)):
            return L
        L += 0.5


for dt in (0.5, 2, 5, 10, 20):
    print(f"周期 {dt:<3} 秒  崖 {cliff(dt)} 秒",
          f" 予想 {62.8 - dt / 2:.1f} 秒")


import struct


def f32(x):
    """32 ビットの小数に丸める"""
    return struct.unpack("f", struct.pack("f", x))[0]


# 64〜128 での刻み
step = 2**-17
print(f"65 の隣の数 {65 + step:.7f}")
print(f"刻みの半分を足す {f32(65 + step * 0.49):.7f}")


ki, e = 0.0125, 0.2
for dt in (1, 0.1, 0.01, 0.001):
    total = f32(65)
    for _ in range(round(100 / dt)):
        total = f32(total + f32(f32(ki * e) * dt))
    print(f"周期 {dt:<5} 秒 たまった量",
          f"{total - 65:.3f}")
