"""第14章の、中身を見せない 5 台"""
from pid import *


class Valve(Oven):
    """弁の開き u の 2 乗で効く機械"""

    def step(self, u, dt):
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            x = max(self.pipe.popleft() + self.d, 0)
            goal = self.room + self.K * x * x / 100
            a = exp(-self.h / self.T)
            self.y = goal + (self.y - goal) * a


class Backward(Oven):
    """はじめ、逆向きに動く機械"""

    def __init__(self, L=5, y=50):
        super().__init__(1, 80, L, 0, y)
        self.up, self.down = 1.5 * y, 0.5 * y

    def step(self, u, dt):
        for _ in range(round(dt / self.h)):
            self.pipe.append(u)
            x = self.pipe.popleft() + self.d
            a, b = 1.5 * x, 0.5 * x
            h = self.h
            slow, fast = exp(-h / 80), exp(-h / 12)
            self.up = a + (self.up - a) * slow
            self.down = b + (self.down - b) * fast
        self.y = self.up - self.down


def machine(name, e=0):
    """e：むだ時間を e 秒足す。返す機械は、落ち着いている"""
    if name == "A":
        return Chain([60, 40, 30, 20], 5 + e,
                     1.5, 20, 65)
    if name == "B":
        return Tank(0.01, 30 + e, 100)
    if name == "C":
        return Oven(1, 40, 60 + e, 0, 50)
    if name == "D":
        p = Valve(2, 80, 10 + e, 20, 24.5)
        p.pipe = deque([15] * len(p.pipe))
        return p
    return Backward(5 + e)


START = {"A": 30, "B": 0, "C": 50, "D": 15, "E": 50}
