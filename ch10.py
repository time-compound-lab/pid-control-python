"""第10章 1942 年の表は、まちがっていない

実行：python3 ch10.py
"""
from pid import *


def make(g, b=1):
    """ゲインの組から PID を作り、150 ℃ で落ち着かせる"""
    kp, ki, kd = g
    c = PID(kp, ki, kd, lo=0, hi=100,
            tf=kd / kp / 8, b=b)
    c.start(150, 150, 65)
    return c


def move(g, b=1):
    """目標を 150 ℃ から 155 ℃ へ"""
    return run(Oven(y=150), make(g, b), 155, 600)


old, new = zn(2, 100, 20), simc(2, 100, 20)
for name, g in (("1942", old), ("2003", new)):
    print(name, "Kp %.2f Ki %.4f Kd %.0f" % g,
          f"行き過ぎ {over(move(g)):.0f} %")


def push(g, b=1):
    """目標はそのまま。加熱 20 % 分の熱が逃げ始める"""
    return run(Oven(y=150), make(g, b), 150, 600,
               load=lambda t: -20)


def dips(log):
    """下に振れた谷の深さを、順に"""
    e = [r - y for _, r, y, _ in log]
    return [b for a, b, c in zip(e, e[1:], e[2:])
            if a < b >= c]


for name, g in (("1942", old), ("2003", new)):
    log = push(g)
    print(name, f"最大のずれ {max(dips(log)):.1f} ℃",
          f" ずれの面積 {iae(log):.0f}")
a, b = dips(push(old))[:2]
print(f"谷 {a:.2f} ℃、次の谷 {b:.2f} ℃、比 {b / a:.2f}")


half = tuple(x / 2 for x in old)
print(f"半分：行き過ぎ {over(move(half)):.0f} %、",
      f"乱れの面積 {iae(push(half)):.0f}", sep="")


for b in (1, 0.7, 0.5, 0.3, 0):
    log = move(old, b)
    rise = next(t for t, _, y, _ in log if y >= 154.5)
    print(f"b {b:<3} 行き過ぎ {over(log):2.0f} %",
          f"9 割 {rise} 秒",
          f"面積 {iae(push(old, b)):.1f}")


def slow_oven(e):
    return Oven(L=20 + e, y=150)


for name, g in (("1942", old), ("半分", half),
                ("2003", new)):
    m = limit(slow_oven, g, 20)
    print(name, f"余裕 {m:.2f} 倍")


def machine(rng):
    """くじで機械を一台つくる（遅れの並びと、むだ時間）"""
    lags = [100] + [rng.uniform(3, 50)
                    for _ in range(rng.randint(0, 3))]
    return lags, round(5 * 20 ** rng.random())


rng = random.Random(1942)
fleet = [machine(rng) for _ in range(300)]


def grade(rule, read):
    """300 台の、行き過ぎ・乱れの面積・谷の比・発散"""
    rows = []
    for lags, L in fleet:
        test = bump(Chain(lags, L), 1, 1500)
        g = rule(*read(test, 1))
        c = lambda: PID(*g, tf=g[2] / g[0] / 8)
        up = run(Chain(lags, L), c(), 1, 1000)
        hit = run(Chain(lags, L), c(), 0, 1000,
                  load=lambda t: -1)
        v = dips(hit) + [0]
        worn = Chain(lags, 1.4 * L, K=1.4)
        rows.append((over(up), iae(hit), v[1] / v[0],
                     grows(run(worn, c(), 1, 4000))))
    return rows


def middle(xs):
    return sorted(xs)[len(xs) // 2]


marks = {"1942": grade(zn, tangent),
         "2003": grade(simc, fit)}
for name, rows in marks.items():
    top, area, ratio, bad = zip(*rows)
    print(name, f"行き過ぎ {middle(top):.0f} %、",
          f"乱れの面積 {middle(area):.0f}")
    print(f"  谷の比 {middle(ratio):.2f}、",
          f"1.4 倍で {sum(bad)} 台が発散")


class Fine(Oven):
    """計算の刻みを細かくした炉"""
    h = 0.01


def twin(lam, L=20, h=0.01):
    """毎秒、L 秒前のずれ ÷ lam だけ動く機械"""
    ys, late = [150.0], round(L / h)
    for n in range(round(400 / h) - 1):
        e = 155 - ys[n - late] if n >= late else 0
        ys.append(ys[n] + e / lam * h)
    return ys


kp, ki, _ = standard(1.31, 100, 0)
c = PID(kp, ki, dt=0.01)
c.start(150, 150, 65)
real = run(Fine(y=150), c, 155, 400, 0.01)
real = [y for _, _, y, _ in real]
copy = twin(100 / (2 * kp))
for t in (30, 60, 90, 150):
    print(f"{t:3} 秒 炉と PI {real[t * 100]:.2f}",
          f"一行の機械 {copy[t * 100]:.2f}")
gap = max(abs(a - b) for a, b in zip(real, copy))
print(f"違いは、いちばん大きくて {gap:.3f} ℃")


for m in (2, 2.5, 3, 4, 5):
    g = order(2, 100, 20, m)
    print(f"注文 {m:<3} 実験",
          f"{limit(slow_oven, g, 20):.2f} 倍",
          f"Kp {g[0]:.2f}",
          f"面積 {iae(push(g)):.0f}")


def trial(m):
    got = []
    for lags, L in fleet[:40]:
        test = bump(Chain(lags, L), 1, 1500)
        K, T, Lm = fit(test, 1)
        g = order(K, T, Lm, m)
        late = lambda e: Chain(lags, L + e)
        got.append(limit(late, g, Lm, sec=3000))
    return min(got), middle(got), max(got)


for m in (2, 3):
    print(f"注文 {m} 倍 最小 %.2f 中央 %.2f 最大 %.2f"
          % trial(m))
R, L = slope(bump(Tank(), 10, 120), 10)
# とても大きな T
big = 1e6
g = order(R * big, big, L, 3)
print("水槽 3 倍  実験",
      f"{limit(lambda e: Tank(L=L + e), g, L):.2f} 倍")


g = amigo(2, 100, 20)
print(f"余裕 {limit(slow_oven, g, 20):.2f} 倍、",
      f"乱れの面積 {iae(push(g)):.0f}", sep="")
