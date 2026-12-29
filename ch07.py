"""第7章 D がヒーターをたたき続ける

実行：python3 ch07.py
"""
from pid import *


class Raw:
    """1 回ごとの差で D を出す PID（まずい所がある）"""

    def __init__(self, kp, ki, kd, dt=1):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.dt, self.i, self.old = dt, 20, None

    def speed(self, y):
        old = y if self.old is None else self.old
        self.old = y
        return (y - old) / self.dt

    def __call__(self, r, y):
        self.i += self.ki * (r - y) * self.dt
        return (self.kp * (r - y) + self.i
                - self.kd * self.speed(y))


def spread(xs):
    m = sum(xs) / len(xs)
    square = sum((x - m) ** 2 for x in xs) / len(xs)
    return square ** 0.5


def shake(c, dt=1, sense=None):
    """60 ℃ を保つあいだの、温度と操作量のばらつき"""
    log = run(Oven(y=60), c, 60, 3600, dt,
              sense=sense or noisy(0.2))
    return (spread([y for _, _, y, _ in log]),
            spread([u for _, _, _, u in log]))


for kd in (0, 12):
    for dt in (2, 1, 0.5):
        y, u = shake(Raw(1.2, 0.02, kd, dt), dt)
        print(f"Kd {kd:<2} 周期 {dt:<3}",
              f"温度 ±{y:.2f} 操作量 ±{u:.2f} %")


class Smooth(Raw):
    """速さをならしてから使う PID"""

    def __init__(self, kp, ki, kd, dt=1, tf=0):
        super().__init__(kp, ki, kd, dt)
        self.tf, self.v = tf, 0

    def speed(self, y):
        raw = super().speed(y)
        a = self.dt / (self.tf + self.dt)
        self.v += a * (raw - self.v)
        return self.v


for tf in (0, 1.25, 5, 20):
    up = Smooth(1.2, 0.02, 12, tf=tf)
    up.i = 0
    log = run(Oven(), up, 60, 900)
    y, u = shake(Smooth(1.2, 0.02, 12, tf=tf))
    print(f"Tf {tf:<4} 秒  操作量 ±{u:.2f} % ",
          f"行き過ぎ {over(log):.0f} %")


class OnError(Raw):
    """ずれの速さで D を出す（まずい所がある）"""
    last = None

    def __call__(self, r, y):
        e = r - y
        last = e if self.last is None else self.last
        self.last = e
        self.i += self.ki * e * self.dt
        return (self.kp * e + self.i
                + self.kd * (e - last) / self.dt)


for kind in (OnError, Raw):
    log = run(Oven(y=60), kind(1.2, 0.02, 12),
              lambda t: 60 if t < 10 else 70, 30)
    print(kind.__name__.ljust(7), "操作量",
          [round(x[3]) for x in log[8:13]])


def coarse(step):
    return lambda y: round(y / step) * step


for name, c in {
        "そのまま": Raw(1.2, 0.02, 12),
        "ならす": Smooth(1.2, 0.02, 12, tf=5)}.items():
    c.i = 0
    log = run(Oven(), c, 60, 600, sense=coarse(0.25))
    us = [u for t, _, _, u in log if 100 < t < 160]
    jump = max(abs(b - a) for a, b in zip(us, us[1:]))
    print(name, f"1 秒での操作量の動き 最大 {jump:.1f} %")


def average(n):
    past = deque(maxlen=n)

    def sense(y):
        past.append(y)
        return sum(past) / len(past)
    return sense


def cliff(n):
    """n 回の平均を挟んだとき、余裕は何倍か"""
    m = 1
    while True:
        c = Smooth(1.2, 0.02, 12, tf=1.25)
        plant = Oven(L=20 * m, y=60)
        if grows(run(plant, c, 61, 4000,
                     sense=average(n))):
            return m
        m += 0.05


for n in (1, 10, 20, 40):
    print(f"{n:2} 回の平均  余裕 {cliff(n):.2f} 倍")
