"""第14章 中身を見せない5 台に、ゲインを付ける

実行：python3 ch14.py
"""
from pid import *
from mystery import machine, START


def ask(name, sec=900, du=5):
    return bump(machine(name), START[name] + du, sec)


for name in "ABCDE":
    log = ask(name)
    y = [v for _, v in log]
    still = y[-1] - y[-100] < 0.02 * (y[-1] - y[0])
    print(f"{name}  {y[0]:.1f} から {y[-1]:.1f} へ ",
          "落ち着いた" if still else "動き続けている")


def read(name):
    """二点法で読む。落ち着かない機械は傾きで"""
    if name == "B":
        R, L = slope(ask(name), 5)
        return R * 1e6, 1e6, L
    return fit(ask(name), 5)


for name in "ABCDE":
    K, T, L = read(name)
    if name == "B":
        print(f"{name}  R {K / T:.3f}  L {L:.0f} 秒")
    else:
        print(f"{name} K {K:.2f} T {T:.0f} L {L:.0f}",
              f" L÷T {L / T:.2f}")


gains = {}
for name in "ABCDE":
    K, T, L = read(name)
    g = gains[name] = order(K, T, L, 3)
    m = limit(lambda e: machine(name, e), g, L)
    ti = g[0] / g[1]
    print(f"{name} Kp {g[0]:.2f}  Ti {ti:.0f} 秒",
          f" 余裕 {m:.2f} 倍")


def hit(name, g):
    """操作量 5 に当たる乱れを入れる"""
    p = machine(name)
    c = PID(*g)
    c.start(p.y, p.y, START[name])
    return run(p, c, p.y, 3000, load=lambda t: -5)


for name in "ABCDE":
    log = hit(name, gains[name])
    y0 = log[0][1]
    low = y0 - min(y for _, _, y, _ in log)
    back = [t for t, _, y, _ in log
            if abs(y - y0) > 0.1 * low]
    print(f"{name} 谷 {low:.1f} 戻るまで {back[-1]} 秒")


goals = dict(A=140, B=300, C=80, D=145, E=80)
for name in "ABCDE":
    p = machine(name)
    c = PID(*gains[name], hi=100,
            # B は抜ける
            lo=-100 if name == "B" else 0)
    c.start(p.y, p.y, START[name])
    log = run(p, c, goals[name], 4000)
    ys = [y for t, _, y, _ in log if t > 3000]
    print(f"{name}  目標 {goals[name]}  3000 秒からは",
          f"{min(ys):.0f}〜{max(ys):.0f}")


def feel(u0):
    """操作量 u0 のそばで、D の効きを測る"""
    p = machine("D")
    bump(p, u0, 1500)
    return fit(bump(p, u0 + 5, 900), 5)


for u0 in (15, 30, 50, 80):
    K, T, L = feel(u0)
    print(f"u = {u0}  K {K:.2f} T {T:.0f} L {L:.0f}")


def use(g, fix, goal, load=None):
    """fix：弁の曲がりを、逆に通して直すか"""
    p, c = machine("D"), PID(*g, lo=0, hi=100)
    c.start(p.y, p.y, 15 ** 2 / 100 if fix else 15)

    def ctrl(r, y):
        u = c(r, y)
        return (100 * u) ** 0.5 if fix else u
    return run(p, ctrl, goal, 3000, load=load)


K, T, L = feel(80)
safe = order(K, T, L, 3)
# 曲がりの分
bend = (85 ** 2 - 80 ** 2) / 100 / 5
flat = order(K / bend, T, L, 3)
for name, g, fix in (("元のまま", gains["D"], False),
                     ("いちばん効く所", safe, False),
                     ("曲がりを直す", flat, True)):
    up = [x[2] for x in use(g, fix, 145)[2000:]]
    low = iae(use(g, fix, 24.5, lambda t: -5))
    print(f"上の揺れ {max(up) - min(up):4.1f}、",
          f"下の面積 {low:3.0f} ", name)
