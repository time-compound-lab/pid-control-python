"""読者レビューで見つかった傷が戻っていないか、本に無い入力でも壊れないかを確かめる: python code/check_review.py

1 回目（202612291111-5a54）：見張り（Guard）・問 13.2・12.3 節の余裕・14.2 節の戻る早さ・5.3 節の 32 ビット・JIS の名前。
2 回目（202612300051-5f41）：11.2 節の言い切り・問 5.2 の余裕・9.1 節のばらつき。
"""
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from pastetest import chapter  # noqa: E402
from pid import *  # noqa: E402,F403

ROOT = Path(__file__).resolve().parent.parent
bad = []


def ok(name, cond, note=""):
    if not cond:
        bad.append(name)
        print("✗", name, note)


def md(n):
    return next((ROOT / "manuscript").glob(f"*_ch{n:02d}.md")).read_text(encoding="utf-8")


def pi150(lo=0, hi=100, dt=1, y=150):
    c = PID(*order(2, 100, 20, 3), lo=lo, hi=hi, dt=dt)
    c.start(y, y, (y - 20) / 2)
    return c


def guard():
    """見張りは、ふだんの制御の邪魔をしない・決めた速さを破らない・故障で止まる"""
    Guard = chapter(13)["Guard"]

    def mk(rate, y=150, dt=1, **kw):
        g = Guard(pi150(y=y, dt=dt), lo=5, hi=200, jump=20, rate=rate)
        g.u = (y - 20) / 2
        return g
    for a, b in ((150, 120), (120, 150), (100, 130)):
        bare = run(Oven(y=a), pi150(y=a), b, 900)
        held = run(Oven(y=a), mk(10, a), b, 900)
        ok(f"Guard：{a}→{b} ℃ で落ち着くのが、見張りなしの 1.3 倍以内",
           settle(held) <= 1.3 * settle(bare), f"{settle(bare)} → {settle(held)} 秒")
        ok(f"Guard：{a}→{b} ℃ の行き過ぎが、見張りなしより 3 % 以上増えない", over(held) <= over(bare) + 3)
    rng = random.Random(3)
    for k in range(200):
        dt, rate = rng.choice((.5, 1, 2)), rng.choice((.3, 1, 5, 20))
        a, b = rng.uniform(60, 180), rng.uniform(60, 180)
        g = mk(rate, a, dt)
        us = [(a - 20) / 2] + [x[3] for x in run(Oven(y=a), g, b, 400, dt)]
        ok(f"Guard：1 秒に {rate} % を破らない（周期 {dt} 秒）",
           max(abs(q - p) for p, q in zip(us, us[1:])) <= rate * dt + 1e-9)
        ok("Guard：上下限を破らない", min(us) >= -1e-9 and max(us) <= 100 + 1e-9)
    for name, y in (("None", None), ("NaN", float("nan")), ("0", 0), ("跳び", 171), ("無限大", float("inf"))):
        g = mk(10)
        g(150, 150)
        ok(f"Guard：{name} で止まる", g(150, y) == 0 and g.trip and g(150, 150) == 0)
        if hasattr(g, "reset"):
            g.reset(150)
            ok("Guard：人が戻すと、0 から動き直す", abs(g(150, 150)) < 1e-9 and not g.trip)
        else:
            ok("Guard：人が戻す関数がある", False)


def frozen():
    """「止まらない」と書いた値で本当に止まらず、離れた値なら止まる"""
    Guard, text = chapter(13)["Guard"], md(13)
    vals = {int(v) for v in re.findall(r"(\d+) ℃ (?:と読まれ続け|のまま動かなく)", text)}
    ok("13章に、止まった温度計の値がある", vals)
    for v in vals:
        g = Guard(pi150(hi=80), lo=5, hi=200, jump=5, rate=10)
        g.u = 65
        t = iter(range(10 ** 6))
        run(Oven(y=150), g, 150, 900, sense=lambda y: y if next(t) < 300 else v)
        ok(f"13章：{v} ℃ のまま止まる故障を、Guard は捕まえない", not g.trip, str(g.trip))
    a = (ROOT / "manuscript/16_appendix_a.md").read_text(encoding="utf-8")
    ok("問 13.2：140 ℃ でも同じ、と書かない", "140 ℃ で止めても同じ" not in a)


def same_margin():
    """12.3 節で「同じ余裕」と書く二つの PID は、同じ倍率で注文してある"""
    s = md(12)
    m = re.search(r"def drop\(.*?(?=\n```)", s, re.S) or re.search(r"class Heated.*?(?=## 12\.4)", s, re.S)
    ks = set(re.findall(r"order\([^()]*, (\d+(?:\.\d+)?)\)", m[0]))
    ok("12.3 節の注文の倍率が、全部同じ", ks == {"3"}, str(ks))


def recovery():
    """14.2 節：「むだ時間が長いほど戻りが遅い」は成り立たない（C と B）"""
    ok("14.2 節：むだ時間の長い機械ほど戻りが遅い、と書かない", "むだ時間が長い機械ほど長くなります" not in md(14))


def outside():
    s = md(5)
    ok("5.3 節：double が 32 ビットなのは ATmega の板だけ（Uno R4 は 64 ビット）",
       not re.search(r"Arduino Uno など", s) and "ATmega" in s)
    r = (ROOT / "manuscript/21_references.md").read_text(encoding="utf-8")
    ok("参考文献：JIS B 9703 は 2019 年版の名前", "JIS B 9703:2019" in r and "非常停止機能" in r)


def same_c():
    book = re.search(r"```c\n(.*?)```", md(13), re.S)[1]
    ok("13.4 節の C と code/pid.c が同じ", book == (ROOT / "code/pid.c").read_text(encoding="utf-8"))


def mirror():
    """冷やす機械（ゲインが負）でも、温める機械と鏡写しに動く。限りに張り付いても I をためない"""
    rng = random.Random(1)
    for _ in range(200):
        g = (rng.uniform(.2, 4), rng.uniform(.001, .1), rng.uniform(0, 20))
        kw = dict(tf=rng.choice((0, 2)), b=rng.choice((1, .3)), dt=rng.choice((.5, 1, 3)))
        a, b = PID(*g, lo=0, hi=100, **kw), PID(*(-x for x in g), lo=0, hi=100, **kw)
        for _ in range(80):
            r, y = rng.uniform(-90, 90), rng.uniform(-90, 90)
            ok("PID：負のゲインが鏡写し", abs(a(r, y) - b(-r, -y)) < 1e-9)


def measure():
    """fit・order：くじの機械（温める・冷やす、上げる・下げる）で K・T・L を当て、注文を守る"""
    rng = random.Random(2)
    for _ in range(200):
        K, T, L = rng.choice((-1, 1)) * rng.uniform(.3, 4), rng.uniform(30, 400), rng.choice((5, 10, 20, 40))
        k, t, l = fit(bump(Oven(K=K, T=T, L=L, y=100), rng.choice((-1, 1)) * 10 + (80 / K), int(10 * T)), 1)
        ok(f"fit：T {T:.0f} L {L}", abs(t - T) <= 3 and abs(l - L) <= 3)
    for K, T, L, m in ((.5, 300, 20, 2), (3, 40, 40, 3), (1, 2000, 20, 3)):
        got = limit(lambda e: Oven(K=K, T=T, L=L + e, y=20), order(K, T, L, m), L)
        ok(f"order：{m} 倍の注文", got >= .96 * m, f"{got:.2f}")


def loops():
    """11 章で余裕を測る輪は、どれも「遅い波では 180° に届かず、180° を超えるのは一度まで、速い波ほど小さい」。
    3.4 節の台車だけは違い、8 倍で帰るのに落ち着き、ゲインを 9 分の 1 にすると育つ"""
    import cmath
    c, text = chapter(11), md(11)

    def shape(loop):
        w, last, turn, mags, late = 1e-3, None, 0, [], []
        while w < 1e3:
            z = loop(w)
            a = cmath.phase(z) + turn
            if last is not None:
                while a - last > pi:
                    a, turn = a - 2 * pi, turn - 2 * pi
                while a - last < -pi:
                    a, turn = a + 2 * pi, turn + 2 * pi
            elif a > 0:
                a, turn = a - 2 * pi, -2 * pi
            last = a
            mags.append(abs(z))
            late.append(a > -pi - 1e-9)
            w *= 1.005
        return (late[0] and sum(p != q for p, q in zip(late, late[1:])) <= 1
                and all(q <= p * (1 + 1e-9) for p, q in zip(mags, mags[1:])))
    for g in (zn(2, 100, 20), simc(2, 100, 20), order(2, 100, 20, 2), order(2, 100, 20, 3), amigo(2, 100, 20)):
        ok("11.2 節：炉の輪が、書いた形をしている", shape(lambda w: c["around"](c["oven"], g, w)), str(g))
    for kp, kd in ((1, 1.4), (100, 14)):
        for L in (0, .1):
            ok("11.3 節：台車の輪が、書いた形をしている",
               shape(lambda w: cmath.exp(-1j * w * L) * (kp + kd * 1j * w) / (1j * w) ** 2), f"{kp} {L}")
    for f in [c["endless"]] + [lambda s, r=r: r * (4 * s + 1) / (4 * s * (r * s + 1)) for r in (4, 6, 10, 30)]:
        ok("11.5 節：輪が、書いた形をしている", shape(lambda w: f(1j * w)))
    s = 1j * .5 ** .5
    back = (4 * s * s + 4 * s + 2) / s ** 3
    ok("11.2 節：3.4 節の台車の波は、半周期遅れ・8 倍", abs(back + 8) < 1e-9 and "毎秒 0.71 ラジアン" in text and "8 倍の大きさ" in text)
    PID3 = chapter(3)["PID3"]
    calm, wild = (run(Cart(), PID3(4 * k, 2 * k, 4 * k), 1, 60, .001) for k in (1, 1 / 9))
    ok("11.2 節：3.4 節の台車は落ち着き、9 分の 1 のゲインでは育つ", abs(calm[-1][2] - 1) < .001 and grows(wild))
    ok("11.2 節：大きくなって帰れば育つ、と範囲なしに言わない",
       "少しでも大きくなって帰ってくれば" not in text and "この章の輪では、半周期遅れる波が" in text)


def period_margin():
    """問 5.2：余裕 3 倍の注文は、むだ時間 3 秒・周期 2 秒で何倍になるか。答えの式と数を、limit で確かめる"""
    a = (ROOT / "manuscript/16_appendix_a.md").read_text(encoding="utf-8")
    m = re.search(r"\*\*問 5\.2\*\*.*", a)[0]
    book = re.search(r"\$8 \\div 3 = ([\d.]+)\$", m)
    g = order(1, 300, 3, 3)
    real = limit(lambda e: Oven(K=1, T=300, L=3 + e, y=20), g, 3, dt=2, sec=2000)
    ok("問 5.2：PI に限り、およそと書く（D があると、もっと減る）", "PI のゲイン" in md(5).split("**問 5.2**")[1].split("**問 5.3**")[0] and "およそ" in m)
    ok("問 5.2：周期 2 秒での余裕", book and abs(float(book[1]) - real) < .1, f"本 {book and book[1]}／実験 {real:.2f}")


def noise():
    """9.1 節：「ばらつき 0.1 ℃ を乗せて試す」と書くなら、9.4 節より前のコードにも sense=noisy がある"""
    head = md(9).split("## 9.4")[0]
    code = "".join(re.findall(r"```python\n(.*?)```", head, re.S))
    ok("9.1 節：乗せていないばらつきを、乗せたと書かない", "ばらつき 0.1 ℃ を乗せて試します" not in head or "noisy(" in code)


if __name__ == "__main__":
    for f in (guard, frozen, same_margin, recovery, outside, same_c, mirror, measure, loops, period_margin, noise):
        try:
            f()
        except Exception as e:  # 途中で落ちても、残りを見る
            ok(f"{f.__name__} が動く", False, repr(e))
    print("OK：レビューの傷は戻っていない" if not bad else f"{len(set(bad))} 種類の傷")
    sys.exit(bool(bad))
