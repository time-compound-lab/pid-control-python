"""第2章 I は、届くまであきらめない

実行：python3 ch02.py
"""
from pid import *


def PI(kp, ki, dt=1):
    total = 0

    def ctrl(r, y):
        nonlocal total
        total += ki * (r - y) * dt
        return kp * (r - y) + total
    return ctrl


for ki in (0, 0.002, 0.005, 0.01, 0.02, 0.04):
    log = run(Oven(), PI(1, ki), 60, 1500)
    print(f"Ki = {ki:<5} {log[-1][2]:.2f} ℃",
          f"行き過ぎ {over(log):2.0f} %",
          f"{settle(log):4.0f} 秒")


kp, ki = 1, 0.01
log = run(Oven(), PI(kp, ki), 60, 1500)
total = 0
for t, r, y, u in log:
    total += ki * (r - y)
    if t in (0, 50, 100, 200, 1499):
        print(f"{t:4} 秒 {y:5.1f} ℃",
              f"P {kp * (r - y):5.1f} I {total:5.1f}")


door = run(Oven(), PI(1, 0.01), 60, 1800,
           load=lambda t: -10 if t >= 900 else 0)
low = min(y for t, _, y, _ in door if t > 900)
print(f"いちばん下がって {low:.1f} ℃、",
      f"最後は {door[-1][2]:.2f} ℃", sep="")
print(f"最後の操作量 {door[-1][3]:.1f} %")


for ki in (0.01, 0.02, 0.04):
    log = run(Oven(), PI(1, ki), 60, 1500)
    total = 0
    for t, r, y, u in log:
        total += ki * (r - y)
        if y >= r - 0.01:
            break
    print(f"Ki = {ki:<4} {t:3} 秒に着いたとき",
          f"I は {total:.1f} %")


for ki in (0.005, 0.01, 0.02):
    log = run(Oven(), PI(0, ki), 60, 1500)
    print(f"I だけ Ki = {ki:<5}",
          f" 行き過ぎ {over(log):2.0f} %",
          f" {settle(log):4.0f} 秒")
