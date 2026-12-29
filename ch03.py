"""第3章 D は、着く前にブレーキを踏む

実行：python3 ch03.py
"""
from pid import *

DT = 0.001


def P(kp):
    return lambda r, y: kp * (r - y)


for kp in (1, 4, 16):
    log = run(Cart(), P(kp), 1, 20, DT)
    far = max(y for _, _, y, _ in log)
    print(f"Kp = {kp:<2}  最も先は {far:.2f} m、",
          f"行き過ぎ {over(log):.0f} %", sep="")


def PD(kp, kd, dt=DT):
    old = None

    def ctrl(r, y):
        nonlocal old
        v = 0 if old is None else (y - old) / dt
        old = y
        return kp * (r - y) - kd * v
    return ctrl


for kd in (0, 0.4, 1, 2, 4, 8):
    log = run(Cart(), PD(4, kd), 1, 20, DT)
    print(f"Kd = {kd:<3} 行き過ぎ {over(log):3.0f} %",
          f"落ち着き {settle(log):5.2f} 秒")


from math import sqrt

for kd in (0.4, 1, 2, 2.8, 4):
    z = kd / (2 * sqrt(4))
    law = 0
    if z < 1:
        law = 100 * exp(-pi * z / sqrt(1 - z * z))
    log = run(Cart(), PD(4, kd), 1, 20, DT)
    print(f"ζ = {z:.2f}  式 {law:4.1f} %",
          f" 実験 {over(log):4.1f} %")


def PID3(kp, ki, kd, dt=DT):
    pd, total = PD(kp, kd, dt), 0

    def ctrl(r, y):
        nonlocal total
        total += ki * (r - y) * dt
        return pd(r, y) + total
    return ctrl


for ki in (0, 2, 8, 15, 17):
    log = run(Cart(), PID3(4, ki, 4), 1, 60, DT,
              load=lambda t: -2)
    tail = [y for _, _, y, _ in log[-6000:]]
    print(f"Ki = {ki:<2}  最後の 6 秒は",
          f"{min(tail):.2f} m から {max(tail):.2f} m")


for kp, ki, kd in ((1, 0.01, 0), (2, 0.02, 0),
                   (2, 0.017, 20)):
    log = run(Oven(), PID3(kp, ki, kd, dt=1), 60, 900)
    print(f"Kp {kp} Ki {ki:<5} Kd {kd:<2}",
          f"行き過ぎ {over(log):2.0f} %",
          f"{settle(log):3} 秒")
