"""第10章の演習の解答（付録A）

実行：python3 answers/ans10.py
第10章のコード（ch10.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch10.py").read_text(encoding="utf-8"))

def push_by(g, heat):
    return run(Oven(y=150), make(g), 150, 600,
               load=lambda t: -heat)


for heat in (20, 10):
    log = push_by(new, heat)
    print(f"{heat} %  谷 {max(dips(log)):.2f} ℃",
          f" 面積 {iae(log):.0f}")


def zn_pi(K, T, L):
    return standard(0.9 * T / (K * L), 3.3 * L, 0)


for name, g in {"PI": zn_pi(2, 100, 20),
                "PID": old}.items():
    print(f"{name:3}  行き過ぎ {over(move(g)):.0f} %",
          f" 面積 {iae(push(g)):.0f}",
          f" 余裕 {limit(slow_oven, g, 20):.2f} 倍")


g = standard(2.5, 100, 0)
print(f"{limit(slow_oven, g, 20):.2f} 倍")
