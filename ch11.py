"""第11章 同じ「位相余裕 65°」が、片方だけ倒れる

実行：python3 ch11.py
"""
from pid import *
from math import cos, sin, sqrt


def wave(plant, period):
    """操作量を波で揺らし、振れ幅の比と、遅れを測る"""
    w, u0 = 2 * pi / period, plant.pipe[0]
    h, y0, a, b = plant.h, plant.y, 0, 0
    n = round(period / h)
    for k in range(6 * n):
        t = k * h
        # 終わりの 3 周期で測る
        if k >= 3 * n:
            a += (plant.y - y0) * sin(w * t)
            b += (plant.y - y0) * cos(w * t)
        plant.step(u0 + 10 * sin(w * (t + h / 2)), h)
    return sqrt(a * a + b * b) / (15 * n), phase(a, b)


def phase(a, b):
    """遅れを角度で。0° から -360° までで返す"""
    from math import atan2, degrees
    d = degrees(atan2(b, a))
    return d if d <= 0 else d - 360


for period in (2000, 600, 200, 80, 40):
    gain, late = wave(Oven(y=120), period)
    print(f"周期 {period:4} 秒  振れ幅の比 {gain:.2f}",
          f" 遅れ {late:.0f}°")


from cmath import exp as cexp, phase as angle
from math import degrees


def oven(s):
    return 2 * cexp(-20 * s) / (100 * s + 1)


def around(plant, g, w):
    """輪を一周した波（複素数）"""
    kp, ki, kd = g
    s = 1j * w
    # D には、第7章のフィルタも入れる
    d = kd * s / (kd / kp / 8 * s + 1)
    return plant(s) * (kp + ki / s + d)


def margins(plant, g, lo=1e-4, hi=1e3):
    """ゲイン余裕・位相余裕（度）・秒の余裕・最大感度"""
    gm = pm = dm = inf
    worst, w, old, turn = 0, lo, None, 0
    while w < hi:
        z = around(plant, g, w)
        a = angle(z) + turn
        # 一回りした
        if old and a > old[1] + pi:
            turn, a = turn - 2 * pi, a - 2 * pi
        elif old is None and a > 0:
            turn, a = -2 * pi, a - 2 * pi
        worst = max(worst, 1 / abs(1 + z))
        if old and old[0] > 1 >= abs(z):
            pm = min(pm, degrees(pi + a))
            dm = min(dm, (pi + a) / w)
        if old and old[1] > -pi >= a:
            gm = min(gm, 1 / abs(z))
        old, w = (abs(z), a), w * 1.002
    return gm, pm, dm, worst


rows = {"1942": zn(2, 100, 20),
        "2003": simc(2, 100, 20),
        "2 倍注文": order(2, 100, 20, 2),
        "3 倍注文": order(2, 100, 20, 3)}
for name, g in rows.items():
    gm, pm, dm, worst = margins(oven, g)
    print(f"{name} {gm:.2f} 倍 {pm:.0f}°",
          f"{dm:4.1f} 秒 Ms {worst:.2f}")


def cart(s):
    return 1 / (s * s)


for g in ((1, 0, 1.4), (100, 0, 14)):
    pd = lambda s: cart(s) * (g[0] + g[2] * s) / g[0]
    gm, pm, dm, _ = margins(pd, (g[0], 0, 0))
    print(f"Kp {g[0]}、Kd {g[2]} 位相余裕 {pm:.0f}°",
          f"余裕 {dm:.3f} 秒")
    for L in (0, 0.1):
        c = PID(*g, dt=0.001)
        log = run(Cart(L=L), c, 1, 10, 0.001)
        print(f"  返事が {L} 秒遅れると",
              "発散" if grows(log)
              else f"行き過ぎ {over(log):.0f} %")


def endless(s):
    return (4 * s + 1) / (4 * s * s)


print("遅れが無限に長い %.2f"
      % margins(endless, (1, 0, 0))[2])
# 遅れが λ の何倍か
for ratio in (4, 6, 10, 30):
    P = lambda s: (ratio * (4 * s + 1)
                   / (4 * s * (ratio * s + 1)))
    print(f"遅れが {ratio:2} 倍     ",
          "%.2f" % margins(P, (1, 0, 0))[2])
