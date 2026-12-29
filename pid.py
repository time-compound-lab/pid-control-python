import random
from collections import deque
from math import exp, inf, pi


class Oven:
    """炉の模型。加熱 1 % で K ℃ 上がる。
    T 秒の遅れと、L 秒のむだ時間がある"""
    # 計算の刻み（秒）
    h = 0.5

    def __init__(self, K=2, T=100, L=20, room=20,
                 y=None):
        self.K, self.T, self.L = K, T, L
        self.room = room
        self.y = room if y is None else y
        # 外乱（加熱の % に直した量）
        self.d = 0
        keep = (self.y - room) / K
        self.pipe = deque([keep] * round(L / self.h))

    def step(self, u, dt):
        """加熱 u のまま、dt 秒すすめる"""
        a = exp(-self.h / self.T)
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            heat = self.pipe.popleft() + self.d
            goal = self.room + self.K * heat
            self.y = goal + (self.y - goal) * a


def run(plant, ctrl, ref, sec, dt=1,
        load=None, sense=None):
    """dt 秒ごとに ctrl(目標, 測定値) で操作量を決めて回す"""
    log = []
    for k in range(round(sec / dt)):
        t = k * dt
        plant.d = load(t) if load else 0
        y = plant.y
        r = ref(t) if callable(ref) else ref
        u = ctrl(r, sense(y) if sense else y)
        log.append((t, r, y, u))
        plant.step(u, dt)
    return log


def show(*logs):
    """記録をグラフにする（matplotlib が要る）"""
    import matplotlib.pyplot as plt
    for log in logs:
        t, r, y, u = zip(*log)
        plt.plot(t, y)
    plt.plot(t, r, "k--")
    plt.show()


def over(log):
    """行き過ぎ。目標の変化の何 % 越えたか"""
    r, y0 = log[-1][1], log[0][2]
    s = 1 if r > y0 else -1
    top = max(s * (y - r) for _, _, y, _ in log)
    return 100 * max(top, 0) / abs(r - y0)


def settle(log, band=5):
    """目標の変化の ±band % に入り、もう出ない時刻"""
    r, y0 = log[-1][1], log[0][2]
    out = [t for t, _, y, _ in log
           if abs(y - r) > band / 100 * abs(r - y0)]
    return out[-1] + log[1][0] if out else 0


def iae(log):
    """ずれの面積（ずれの大きさを時間で足したもの）"""
    dt = log[1][0] - log[0][0]
    return sum(abs(r - y) for _, r, y, _ in log) * dt


class Cart:
    """台車の模型。力 u で押す。m：重さ、c：まさつ"""
    # 計算の刻み（秒）
    h = 0.001

    def __init__(self, m=1, c=0, L=0):
        self.m, self.c = m, c
        self.y = self.v = self.d = 0
        self.pipe = deque([0] * round(L / self.h))

    def step(self, u, dt):
        """力 u のまま、dt 秒すすめる"""
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            f = self.pipe.popleft() + self.d
            a = (f - self.c * self.v) / self.m
            v = self.v + a * self.h
            self.y += (self.v + v) / 2 * self.h
            self.v = v


def grows(log):
    """揺れが育っているか。記録の後ろ 3 分の 1 の幅を、
    その前の 3 分の 1 と比べる"""
    ys = [y for _, _, y, _ in log]
    n = len(ys) // 3
    late, mid = ys[-n:], ys[n:-n]
    late = max(late) - min(late)
    mid = max(mid) - min(mid)
    return late > mid and late > 0.001


def noisy(sd, seed=1):
    """標準偏差 sd のばらつきが乗った温度計"""
    rng = random.Random(seed)
    return lambda y: y + rng.gauss(0, sd)


class PID:
    def __init__(self, kp, ki=0, kd=0, dt=1,
                 lo=-inf, hi=inf, tf=0, b=1):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.dt, self.lo, self.hi = dt, lo, hi
        self.tf, self.b = tf, b
        self.i, self.d, self.old = 0, 0, None

    def start(self, r, y, u):
        """いまの出力 u から、段差なしで始める"""
        self.i = u - self.kp * (self.b * r - y)
        self.d, self.old = 0, y

    def __call__(self, r, y):
        if self.old is None:
            self.old = y
        # D：測定値の動きだけを見て、細かい揺れをならす
        self.d = ((self.tf * self.d
                   - self.kd * (y - self.old))
                  / (self.tf + self.dt))
        self.old = y
        # P：目標には重み b をかける
        p = self.kp * (self.b * r - y)
        i = self.i + self.ki * (r - y) * self.dt
        want = p + i + self.d
        u = min(max(want, self.lo), self.hi)
        # I：上下の限りの外へ押すときは、ためない
        if u == want or (want - u) * (i - self.i) < 0:
            self.i = i
        return u


def standard(kp, ti, td):
    """標準形（Kp, Ti, Td）を、並列形へ"""
    return kp, kp / ti, kp * td


def series(kp, ti, td):
    """直列形（Kp, Ti, Td）を、並列形へ"""
    f = 1 + td / ti
    return standard(kp * f, ti * f, td / f)


class Chain(Oven):
    """遅れが何段もつながった機械"""

    def __init__(self, lags, L, K=1, room=0, y=None):
        super().__init__(K, lags[0], L, room, y)
        self.lags = lags
        self.xs = [self.y] * len(lags)

    def step(self, u, dt):
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            heat = self.pipe.popleft() + self.d
            x = self.room + self.K * heat
            for i, T in enumerate(self.lags):
                a = exp(-self.h / T)
                x += (self.xs[i] - x) * a
                self.xs[i] = x
        self.y = x


def bump(plant, u1, sec, dt=1, sense=None):
    """操作量を u1 へ一段変え、測定値の記録をとる"""
    log = []
    for k in range(round(sec / dt) + 1):
        y = plant.y
        log.append((k * dt, sense(y) if sense else y))
        plant.step(u1, dt)
    return log


def fit(log, du):
    """28 % と 63 % に着いた時刻から K・T・L を出す"""
    y0, y1 = log[0][1], log[-1][1]
    t28, t63 = [next(t for t, y in log
                     if (y - y0) / (y1 - y0) >= p)
                for p in (0.283, 0.632)]
    T = 1.5 * (t63 - t28)
    return (y1 - y0) / du, T, t63 - T


def tangent(log, du):
    """1942 年の測り方。いちばん急な所の接線で出す"""
    y0, y1 = log[0][1], log[-1][1]
    pairs = list(zip(log, log[1:]))
    (t, a), (s, b) = max(
        pairs, key=lambda p: abs(p[1][1] - p[0][1]))
    R = (b - a) / (s - t)
    L = (t + s) / 2 - ((a + b) / 2 - y0) / R
    return (y1 - y0) / du, (y1 - y0) / R, L


class Tank(Oven):
    """水槽の模型。u の分だけ、水位が動き続ける"""

    def __init__(self, R=0.02, L=15, y=0):
        super().__init__(1, 1, L, 0, y)
        self.R = R
        self.pipe = deque([0] * round(L / self.h))

    def step(self, u, dt):
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            flow = self.pipe.popleft() + self.d
            self.y += self.R * flow * self.h


def slope(log, du):
    """落ち着かない機械の、傾き R と、むだ時間 L"""
    half = log[len(log) // 2:]
    (t, a), (s, b) = half[0], half[-1]
    v = (b - a) / (s - t)
    return v / du, t - (a - log[0][1]) / v


def relay(plant, r, u0, d, sec, dt=1, sense=None):
    """u0±d の入り切りで揺らし、Ku と Tu を測る"""
    flip = lambda r, y: u0 + (d if y < r else -d)
    log = run(plant, flip, r, sec, dt, sense=sense)
    ups = [q[0] for p, q in zip(log, log[1:])
           if q[3] > p[3]]
    n = min(4, len(ups) - 1)
    Tu = (ups[-1] - ups[-1 - n]) / n
    late = [q[2] for q in log if q[0] >= ups[-1 - n]]
    a = (max(late) - min(late)) / 2
    return 4 * d / (pi * a), Tu


def zn(K, T, L):
    """1942 年の表（応答曲線から決める PID）"""
    kp = 1.2 * T / (K * L)
    return standard(kp, 2 * L, 0.5 * L)


def simc(K, T, L, tc=None):
    """2003 年の SIMC（PI）。tc は急ぎぐあいのつまみ"""
    tc = L if tc is None else tc
    kp = T / (K * (tc + L))
    return standard(kp, min(T, 4 * (tc + L)), 0)


def limit(mk, g, L, dt=1, sec=6000):
    """mk(e)：むだ時間を e 秒足した機械。揺れが育ち始める
    まで足し、むだ時間が L 秒の何倍になったかを返す"""
    e = 0
    while e < 30 * L:
        plant = mk(e)
        y0 = plant.y
        c = PID(*g, dt=dt, tf=g[2] / g[0] / 8)
        c.start(y0, y0, plant.pipe[0])
        if grows(run(plant, c, y0 + 1, sec, dt)):
            break
        e += plant.h if L < 40 * plant.h else L / 40
    return 1 + e / L


def order(K, T, L, m):
    """むだ時間が m 倍に延びても耐える PI"""
    lam = 2 * m * L / pi
    # 遅れがとても長い機械
    if T > 4 * lam:
        lam = m * L / 1.295
    return simc(K, T, L, lam - L)


def amigo(K, T, L):
    """2004 年の AMIGO（ステップ応答法の PID）"""
    kp = (0.2 + 0.45 * T / L) / K
    ti = (0.4 * L + 0.8 * T) / (L + 0.1 * T) * L
    td = 0.5 * L * T / (0.3 * L + T)
    return standard(kp, ti, td)


def fit63(log, du):
    """AMIGO の読み方。L は接線、T は 63 % の時刻から"""
    K, _, L = tangent(log, du)
    y0, y1 = log[0][1], log[-1][1]
    t63 = next(t for t, y in log
               if (y - y0) / (y1 - y0) >= 0.632)
    return K, t63 - L, L
