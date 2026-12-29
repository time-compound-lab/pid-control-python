"""第1章 入り切りは揺れつづけ、P は届かない

実行：python3 ch01.py
"""
from pid import *


def onoff(r, y):
    return 100 if y < r else 0


log = run(Oven(), onoff, 60, 1200)
late = [y for t, _, y, _ in log if t > 300]
print(f"上 {max(late):.1f} ℃、下 {min(late):.1f} ℃")
flips = [b[0] for a, b in zip(log, log[1:])
         if a[3] != b[3]]
print("入り切りした時刻", flips[:6])
# 行頭の # を外すと、図1-1 が出る
# show(log)


def P(kp, base=0):
    return lambda r, y: base + kp * (r - y)


for kp in (0.5, 1, 2):
    log = run(Oven(), P(kp), 60, 1500)
    print(f"Kp = {kp:<3} 1500 秒後 {log[-1][2]:.2f} ℃")


for kp in (3, 4, 4.5):
    log = run(Oven(), P(kp), 60, 1500)
    tail = [y for _, _, y, _ in log[-200:]]
    print(f"Kp = {kp:<3}  最後の 200 秒は",
          f"{min(tail):.0f} ℃ から {max(tail):.0f} ℃")


kept = run(Oven(), P(1, base=20), 60, 900)
print(f"下駄あり {kept[-1][2]:.2f} ℃")
door = run(Oven(), P(1, base=20), 60, 1800,
           load=lambda t: -10 if t >= 900 else 0)
print(f"扉を開く {door[-1][2]:.2f} ℃")
