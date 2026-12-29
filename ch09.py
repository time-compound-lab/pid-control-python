"""第9章 機械に一度だけ、質問する

実行：python3 ch09.py
"""
from pid import *

form = "K %.2f  T %.0f  L %.0f"
oven = bump(Oven(y=120), 60, 900)
print("一段の炉", form % fit(oven, 10))
real = Chain([80, 30, 15], 10, K=2, room=20, y=120)
real = bump(real, 60, 900)
print("三段の炉", form % fit(real, 10))


print("二点法　T %.0f  L %.0f" % fit(real, 10)[1:])
print("接線法　T %.0f  L %.0f" % tangent(real, 10)[1:])
for name, how in ("二点法", fit), ("接線法", tangent):
    K, T, L = how(real, 10)
    print(f"{name}の数で、表の Kp = 1.2T/(KL) は",
          f"{1.2 * T / (K * L):.2f}")


def read(sd, seed):
    p = Chain([80, 30, 15], 10, K=2, room=20, y=120)
    return bump(p, 60, 900, sense=noisy(sd, seed))


for sd in (0, 0.02, 0.1):
    print(f"ばらつき {sd} ℃")
    logs = [read(sd, seed) for seed in range(20)]
    for name, how in ("二点", fit), ("接線", tangent):
        Ls = [how(x, 10)[2] for x in logs]
        print(f"  {name} {min(Ls):.0f}〜{max(Ls):.0f}")


def ask(u0, u1, wait):
    """u0 で wait 秒だけ待ってから、u1 へ変える"""
    p = Oven()
    bump(p, u0, wait)
    return fit(bump(p, u1, 900), u1 - u0)


print("よく待った", form % ask(50, 60, 900))
print("待ち不足  ", form % ask(50, 60, 100))
short = bump(Oven(y=120), 60, 120)
print("早く止めた", form % fit(short, 10))


log = bump(Tank(y=100), 10, 120)
R, L = slope(log, 10)
print(f"R = {R:.3f} cm/(秒・%)  L = {L:.0f} 秒")


Ku, Tu = relay(Oven(y=60), 60, 20, 5, 900)
print(f"一段の炉 Ku {Ku:.2f}  Tu {Tu:.0f} 秒")
p = Chain([80, 30, 15], 10, K=2, room=20, y=60)
Ku, Tu = relay(p, 60, 20, 5, 1500)
print(f"三段の炉 Ku {Ku:.2f}  Tu {Tu:.0f} 秒")
