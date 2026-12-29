"""第8章 同じ三つの数が、別の制御になる

実行：python3 ch08.py
"""
from pid import *


def test(**kw):
    return PID(1.2, 0.02, 12, tf=1.25,
               lo=0, hi=100, **kw)


for dt in (0.5, 1, 2):
    log = run(Oven(), test(dt=dt), 60, 900, dt)
    print(f"周期 {dt:<3} 秒  行き過ぎ {over(log):.0f} %")
log = run(Oven(), test(), 180, 900)
top = max(y for _, _, y, _ in log)
print(f"180 ℃ へ  いちばん上 {top:.1f} ℃")
c = test()
c.start(150, 150, 65)
print(f"引き継いだ最初の出力 {c(150, 150):.1f} %")


three = 1.2, 60, 10
forms = {"標準形": standard(*three),
         "直列形": series(*three),
         "比例帯 (%)": standard(100 / 1.2, 60, 10),
         "並列形": three}


def trial(g):
    c = PID(*g, lo=0, hi=100, tf=g[2] / g[0] / 8)
    return run(Oven(), c, 60, 900)


for name, g in forms.items():
    log = trial(g)
    tail = [u for t, _, _, u in log if t > 600]
    full = sum(u in (0, 100) for u in tail)
    print(name, "Kp %.2f Ki %.3f Kd %.0f" % g)
    print(f"  行き過ぎ {over(log):.0f} %、",
          f"張り付き {full / 3:.0f} %", sep="")


class Velocity:
    """速度形。前回の出力に、変化の分だけ足す"""

    def __init__(self, kp, ki, kd, u=0,
                 lo=-inf, hi=inf):
        self.g, self.u = (kp, ki, kd), u
        self.lo, self.hi, self.old = lo, hi, None

    def __call__(self, r, y):
        kp, ki, kd = self.g
        if self.old is None:
            self.old = r - y, y, y
        e1, y1, y2 = self.old
        self.old = r - y, y, y1
        self.u += (kp * (r - y - e1) + ki * (r - y)
                   - kd * (y - 2 * y1 + y2))
        self.u = min(max(self.u, self.lo), self.hi)
        return self.u


g = 1.2, 0.02, 12
a = run(Oven(), PID(*g), 60, 600)
b = run(Oven(), Velocity(*g, u=1.2 * 40), 60, 600)
gap = max(abs(p[3] - q[3]) for p, q in zip(a, b))
print("ふつうの形と同じか", gap < 1e-9)
for c in (PID(1, hi=30),
          Velocity(1, 0, 0, u=40, hi=30)):
    log = run(Oven(), c, 60, 900)
    print(f"P だけ、上限 30 %：{log[-1][2]:.2f} ℃")
