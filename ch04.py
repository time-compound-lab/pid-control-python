"""第4章 むだ時間：返事の遅い機械は、急がせると暴れる

実行：python3 ch04.py
"""
from pid import *


def slow_reply(k, L, sec, dt=0.01):
    """見えたずれに比例した速さで動く。返事は L 秒遅れ"""
    late = round(L / dt)
    ys, log = [0.0] * (late + 1), []
    for n in range(round(sec / dt)):
        log.append((n * dt, 1, ys[-1], 0))
        seen = ys[-1 - late]
        ys.append(ys[-1] + k * (1 - seen) * dt)
    return log


for kL in (0.2, 0.37, 0.5, 1.0, 1.5, 1.6):
    log = slow_reply(kL / 2, 2, 100)
    end = max(abs(1 - x[2]) for x in log[-2000:])
    print(f"kL = {kL:<4} 行き過ぎ {over(log):3.0f} %",
          f"最後のずれ {end:.2f}")


def try_p(kp, L):
    """60 ℃ で落ち着いた炉の目標を 1 ℃ 上げる"""
    ctrl = lambda r, y: 20 + kp * (r - y)
    return run(Oven(L=L, y=60), ctrl, 61, 80 * L)


for L in (10, 20, 40):
    lo, hi = 0, 20
    # 半分ずつ狭める
    while hi - lo > 0.001:
        kp = (lo + hi) / 2
        if grows(try_p(kp, L)):
            hi = kp
        else:
            lo = kp
    ys = [y for _, _, y, _ in try_p(lo, L)]
    tops = [i for i in range(1, len(ys) - 1)
            if ys[i - 1] < ys[i] >= ys[i + 1]]
    print(f"L = {L}  Ku = {lo:.2f}",
          f" Tu = {(tops[-1] - tops[-5]) / 4:.0f} 秒")


def PI(kp, ki, dt=1):
    # 60 ℃ を保つ分
    total = 20

    def ctrl(r, y):
        nonlocal total
        total += ki * (r - y) * dt
        return kp * (r - y) + total
    return ctrl


for kp, ki in ((1, 0.01), (2, 0.02), (3, 0.03)):
    log, m = run(Oven(y=60), PI(kp, ki), 61, 600), 1
    top = over(log)
    while not grows(log):
        m += 0.05
        log = run(Oven(L=20 * m, y=60), PI(kp, ki),
                  61, 6000)
    print(f"Kp {kp} Ki {ki} 行き過ぎ {top:2.0f} %",
          f"余裕 {m:.2f} 倍")
