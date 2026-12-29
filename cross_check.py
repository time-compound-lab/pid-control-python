"""別の実装との突き合わせ（付録D）: python code/cross_check.py
pip install control simple-pid が要る。本文のコードを動かすだけなら、この 2 つは要らない。"""
import math

import control as ct
from simple_pid import PID as Simple

from pid import *


def show(name, ours, theirs, tol):
    ok = abs(ours - theirs) <= tol * abs(theirs)
    print("✓" if ok else "✗", f"{name}：本書 {ours:.4g}、相手 {theirs:.4g}")
    assert ok


# 1. simple-pid と、同じ入力で同じ出力か（上下限なし・フィルタなし・測定値の微分）
him = Simple(1.2, 0.02, 12, setpoint=60, sample_time=None)
me, plant, gap = PID(1.2, 0.02, 12), Oven(), 0
for k in range(900):
    y = plant.y
    a, b = me(60, y), him(y, dt=1)
    gap = max(gap, abs(a - b))
    plant.step(a, 1)
print("✓ simple-pid 2.0.1 との違いの最大", f"{gap:.1e} %")
assert gap < 1e-9

# 2. 炉の模型：一段の応答を、python-control の連続時間の答えと
s = ct.tf("s")
t = [k * 1.0 for k in range(400)]
_, want = ct.forced_response(2 / (100 * s + 1), t, [10] * 400)
got = [y - 120 for _, y in bump(Oven(y=120, L=0), 75 - 15, 399)]
show("炉の応答（200 秒）", got[200], want[200], 1e-6)

# 3. 台車：ζ = 0.7 の行き過ぎ
info = ct.step_info(ct.feedback((2.8 * s + 4) / s**2 * 4 / (2.8 * s + 4), 2.8 / 4 * s + 1))
c = PID(4, 0, 2.8, dt=0.001)
show("台車の行き過ぎ（%）", over(run(Cart(), c, 1, 20, 0.001)), info["Overshoot"], 0.03)

# 4. 余裕：むだ時間を除いた一周の式から、位相余裕を python-control で出し、むだ時間の分を引く
for name, g in (("1942", zn(2, 100, 20)), ("2003", simc(2, 100, 20)), ("3 倍注文", order(2, 100, 20, 3)),
                ("AMIGO", amigo(2, 100, 20))):
    kp, ki, kd = g
    tf = kd / kp / 8
    L = 2 / (100 * s + 1) * (kp + ki / s + (kd * s / (tf * s + 1) if kd else 0))
    _, pm, _, wc = ct.margin(L)
    total = math.radians(pm) / wc
    show(f"{name} の余裕（倍）", limit(lambda e: Oven(L=20 + e, y=150), g, 20), total / 20, 0.035)
    w = [10 ** (-4 + 5 * i / 20000) for i in range(20001)]
    Ms = max(abs(1 / (1 + L(1j * x) * complex(math.cos(20 * x), -math.sin(20 * x)))) for x in w)
    print(f"   Ms {Ms:.2f}、位相余裕 {math.degrees(math.radians(pm) - 20 * wc):.0f}°、秒の余裕 {total - 20:.1f} 秒")
