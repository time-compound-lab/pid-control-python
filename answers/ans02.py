"""第2章の演習の解答（付録A）

実行：python3 answers/ans02.py
第2章のコード（ch02.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

log = run(Oven(), PI(1, 0.01), 80, 1500)
_, r, y, u = log[-1]
print(f"P {r - y:.1f} %  全部で {u:.1f} %")


for kp, ki in ((1, 0.01), (2, 0.02), (1, 0.02)):
    log = run(Oven(), PI(kp, ki), 60, 1500)
    print(f"Kp {kp} Ki {ki} 行き過ぎ{over(log):3.0f} %",
          f" {settle(log):.0f} 秒")


for heat in (-10, -20):
    log = run(Oven(), PI(1, 0.01), 60, 1800,
              load=lambda t: heat if t >= 900 else 0)
    low = min(y for t, _, y, _ in log if t > 900)
    print(f"{heat} %  60 ℃ より {60 - low:.2f} ℃ 下")
