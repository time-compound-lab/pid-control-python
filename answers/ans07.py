"""第7章の演習の解答（付録A）

実行：python3 answers/ans07.py
第7章のコード（ch07.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch07.py").read_text(encoding="utf-8"))

def lag(tf):
    old = None

    def sense(y):
        nonlocal old
        old = y if old is None else old
        old += (y - old) / (tf + 1)
        return old
    return sense


def both(f):
    """ならし方 f での、操作量のばらつきと余裕"""
    eye = noisy(0.2)
    g = f()
    quiet = shake(Smooth(1.2, 0.02, 12, tf=1.25),
                  sense=lambda y: g(eye(y)))[1]
    m = 1
    while True:
        c = Smooth(1.2, 0.02, 12, tf=1.25)
        if grows(run(Oven(L=20 * m, y=60), c, 61,
                     4000, sense=f())):
            return quiet, m
        m += 0.05


for name, f in (("20 回の平均", lambda: average(20)),
                ("一次 12 秒", lambda: lag(12)),
                ("一次 20 秒", lambda: lag(20))):
    print(f"±%.3f %%  余裕 %.2f 倍 " % both(f), name)


def spiky(seed=3):
    rng = random.Random(seed)
    return lambda y: y + 20 * (rng.random() < 0.01)


def of3(f):
    past = deque(maxlen=3)

    def sense(y):
        past.append(y)
        return f(list(past))
    return sense


def mid(xs):
    return sorted(xs)[len(xs) // 2]


for name, f in (("そのまま", lambda xs: xs[-1]),
                ("平均", lambda xs: sum(xs) / len(xs)),
                ("中央値", mid)):
    bad, keep = spiky(), of3(f)
    c = Raw(1.2, 0.02, 12)
    log = run(Oven(y=60), c, 60, 2000,
              sense=lambda y: keep(bad(y)))
    worst = max(abs(u - 20) for _, _, _, u in log)
    print(name, f"{worst:.0f} %")
