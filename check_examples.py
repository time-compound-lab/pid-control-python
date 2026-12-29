"""本文に手で書いた数が、本のコードの答えと合っているかを照らす。

使い方: python code/check_examples.py [本の場所]（cli.py validate が動かす）
出力の枠は pastetest.py が照らすので、ここでは文と表の中の数だけを見る。
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
sys.dont_write_bytecode = True
from pastetest import chapter  # noqa: E402
from pid import *  # noqa: E402,F403

bad = []


def text(name):
    f, = (ROOT / "manuscript").glob(f"*_{name}.md")
    return f.read_text(encoding="utf-8")


def near(name, phrase, book, real, tol=0.01):
    """name の本文に phrase があり、書いた数 book が計算 real と tol（割合）以内か"""
    if phrase not in text(name):
        bad.append(f"{name} に「{phrase}」が無い（本文を直したら、この検査も直す）")
    if abs(book - real) > tol * max(abs(real), 1e-12):
        bad.append(f"{name}「{phrase}」：本 {book}／計算 {real:.6g}")


def top(log):
    return max(x[2] for x in log)


# 第2章：表
PI = chapter(2)["PI"]
for ti, ki, o, s in ((500, .002, 0, 1298), (100, .01, 0, 92), (50, .02, 24, 189), (25, .04, 66, 420)):
    log = run(Oven(), PI(1, ki), 60, 1500)
    near("ch02", f"| {ti} 秒 | {ki} | {o} % | {s} 秒 |", s, settle(log), 0.002)
    near("ch02", f"| {ti} 秒 | {ki} | {o} % | {s} 秒 |", o + 1, round(over(log)) + 1, 0.001)

# 第4章：崖は π/2。細かく調べる
slow = chapter(4)["slow_reply"]
assert not grows(slow(1.56 / 2, 2, 300, 0.002)) and grows(slow(1.58 / 2, 2, 300, 0.002))
near("ch04", "= 3.9", 3.9, math.pi / 2 * 100 / 40)

# 第6章：電源切れ
c = chapter(6)
log = c["cut"](c["Wound"](1.25, 0.0125))
full = next(t for t, _, _, u in log if t > 660 and u < 100)
near("ch06", "電源を戻してから 18 分後", 18, (full - 660) / 60, 0.03)
near("ch06", "通りすぎてから、16 分もたって", 16, (full - next(t for t, _, y, _ in log if t > 700 and y > 150)) / 60, 0.03)
near("ch06", "220 ℃ まで上がり", 220, top(log))
near("ch06", "初めは毎秒 1.3 ℃ ほど", 1.3, 130 / 100)

# 第7章：D のばらつきと、フィルタの代金
def cliff(tf):
    """D だけを tf 秒でならした PID で、揺れが育ち始めるむだ時間"""
    L = 50
    while True:
        k = PID(1.2, .02, 12, tf=tf)
        k.start(60, 60, 20)
        if grows(run(Oven(L=L, y=60), k, 61, 4000)):
            return L
        L += .5


near("ch07", "= 3.4\\ \\%", 3.4, math.sqrt(2) * 0.2 * 12, 0.01)

near("ch07", "63 秒から 58.5 秒に縮みました", 58.5, cliff(20), 0.01)
near("ch07", "63 秒から 58.5 秒に縮みました", 63, cliff(1.25), 0.01)

# 第10章
c = chapter(10)
near("ch10", "158.6 ℃ まで", 158.6, top(c["move"](c["old"])), 0.0005)
near("ch10", "落ちるのは 90 台に減ります", 90, sum(r[3] for r in c["grade"](zn, fit)), 0.001)
near("ch10", "**258 台** が崖から落ちます", 258, sum(r[3] for r in c["marks"]["1942"]), 0.001)

# 第11章
c = chapter(11)
near("ch11", "= 0.23$", 0.23, 1 / c["margins"](c["oven"], zn(2, 100, 20))[3], 0.02)
near("ch11", "= 0.63$", 0.63, 1 / c["margins"](c["oven"], simc(2, 100, 20))[3], 0.01)
w = math.sqrt((16 + math.sqrt(320)) / 32)
near("ch11", "桁を増やして計算すると 1.295", 1.295, math.atan(4 * w) / w, 0.0005)

# 第12章：外側の上下限（二階建て）
c = chapter(12)


def climb(**kw):
    p, dt = c["Heated"](), .5
    out, inn = PID(*order(.5, 100, 22, 3), dt=dt, **kw), PID(*order(4, 10, 1, 3), dt=dt, lo=0, hi=100)
    out.start(150, 150, 280), inn.start(280, 280, 65)
    return top(run(p, lambda r, y: inn(out(r, y), p.hot.y), 200, 1500, dt)) - 200


near("ch12", "付けないほうは 11 ℃ 行き過ぎました", 11, climb(), 0.05)
near("ch12", "付けたほうは行き過ぎず", 1, 1 + climb(lo=20, hi=420), 0.01)

# 第13章
near("ch13", "100 % まで出せれば 220 ℃", 220, top(run(Oven(y=150), lambda r, y: 100, 150, 1500)), 0.001)

# 付録D の mystery.py は、code/ のものと同じか
mine = (ROOT / "code/mystery.py").read_text(encoding="utf-8").split('"""\n', 1)[1]
frames = re.findall(r"```python\n(.*?)```", text("appendix_d"), re.S)
if "\n\n".join(frames) != mine:
    bad.append("付録D の mystery.py が code/mystery.py と違う")

print("\n".join(bad) or "OK：本文の数は、計算と合っている")
sys.exit(bool(bad))
