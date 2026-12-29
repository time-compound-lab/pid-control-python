"""第12章 ずれが出る前に、手を打つ

実行：python3 ch12.py
"""
from pid import *

g = order(2, 100, 20, 3)


def oven_with(hint):
    """逃げる熱 20 % のうち、hint % 分だけ先に足す"""
    c = PID(*g)
    c.start(150, 150, 65)
    door = lambda t: -20 if t >= 60 else 0
    t = -1

    def ctrl(r, y):
        nonlocal t
        t += 1
        return c(r, y) + (hint if t >= 60 else 0)
    return run(Oven(y=150), ctrl, 150, 1200,
               load=door)


for hint in (0, 14, 20, 26):
    log = oven_with(hint)
    low = 150 - min(y for _, _, y, _ in log)
    print(f"先に {hint:2} % 足す  谷 {low:4.1f} ℃",
          f" 面積 {iae(log):4.0f}")


from math import sqrt

DT = 0.001


def track(t, far=1, top=1, acc=2):
    """加速 → 一定 → 減速。位置・速さ・加速度を返す。
    far は top * top / acc（ここでは 0.5 m）以上"""
    t1 = top / acc
    # 減速を始める時刻
    t2 = far / top
    if t < t1:
        return acc * t * t / 2, acc * t, acc
    if t < t2:
        return top * (t - t1 / 2), top, 0
    if t < t2 + t1:
        s = t2 + t1 - t
        return far - acc * s * s / 2, acc * s, -acc
    return far, 0, 0


def servo(ahead, m=1.0):
    """m：先回りの計算に使う重さ（本物は 1 kg）"""
    kp, kd, t = 100, 14, 0
    old = 0

    def ctrl(r, y):
        nonlocal t, old
        r, v, a = track(t)
        t += DT
        speed, old = (y - old) / DT, y
        if not ahead:
            return kp * (r - y) - kd * speed
        return kp * (r - y) + kd * (v - speed) + m * a
    goal = lambda t: track(t)[0]
    return run(Cart(), ctrl, goal, 3, DT)


for name, args in (("先回りなし", (False,)),
                   ("先回りあり", (True,)),
                   ("重さが 3 割ちがう", (True, 0.7))):
    log = servo(*args)
    gap = max(abs(r - y) for _, r, y, _ in log)
    print(f"遅れの最大 {gap * 1000:5.1f} mm ", name)


class Heated:
    """ヒーター（10 秒）が、炉（100 秒）を温める"""

    def __init__(self):
        self.hot = Oven(K=4, T=10, L=1, y=280)
        self.oven = Oven(K=0.5, T=100, L=20, y=150)
        self.d, self.y = 0, 150

    def step(self, u, dt):
        self.hot.d = self.d
        self.hot.step(u, dt)
        self.oven.step(self.hot.y - 20, dt)
        self.y = self.oven.y


def drop(two):
    """電源が弱り、加熱 20 % 分が失われる"""
    p, dt = Heated(), 0.5
    if two:
        out = PID(*order(0.5, 100, 22, 3), dt=dt,
                  lo=20, hi=420)
        inn = PID(*order(4, 10, 1, 3), dt=dt,
                  lo=0, hi=100)
        out.start(150, 150, 280)
        inn.start(280, 280, 65)
        ctrl = lambda r, y: inn(out(r, y), p.hot.y)
    else:
        ctrl = PID(*order(2, 100, 31, 3), dt=dt,
                   lo=0, hi=100)
        ctrl.start(150, 150, 65)
    return run(p, ctrl, 150, 1500, dt,
               load=lambda t: -20)


for name, two in (("一つ", False), ("二つ", True)):
    log = drop(two)
    low = 150 - min(y for _, _, y, _ in log)
    print(f"PID が{name}  谷 {low:4.1f} ℃",
          f" 面積 {iae(log):4.0f}")


class Position:
    """外側：位置の P、内側：速さの PI"""

    def __init__(self, kp, inner, top):
        self.kp, self.inner, self.top = kp, inner, top
        self.old = None

    def __call__(self, r, y):
        old = y if self.old is None else self.old
        self.old = y
        v = self.kp * (r - y)
        v = min(max(v, -self.top), self.top)
        return self.inner(v, (y - old) / DT)


# 内側の速さ（秒）
lam = 0.02
kp = 1.57 / (4 * lam)
for far in (0.1, 1, 5):
    inner = PID(1 / lam, 1 / lam / (4 * lam), dt=DT)
    log = run(Cart(), Position(kp, inner, top=1),
              far, 8, DT)
    v = max((b[2] - a[2]) / DT
            for a, b in zip(log, log[1:]))
    print(f"{far} m 先へ 最高 {v:.2f} m/s",
          f"行き過ぎ {over(log):.1f} %")
