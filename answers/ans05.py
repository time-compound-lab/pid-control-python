"""第5章の演習の解答（付録A）

実行：python3 answers/ans05.py
第5章のコード（ch05.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch05.py").read_text(encoding="utf-8"))

for c, dt in ((Naive(1.2, 0.015, 8), 1),
              (Naive(1.2, 0.003, 40), 0.5),
              (Naive(1.2, 0.0075, 16), 0.5)):
    log = run(Oven(), c, 60, 900, dt)
    print(f"周期 {dt} 秒  Ki {c.ki}  Kd {c.kd}",
          f" 行き過ぎ {over(log):.0f} %")


dt = 1
while True:
    total = f32(65)
    n = round(100 / dt)
    for _ in range(n):
        total = f32(total + f32(f32(ki * e) * dt))
    want = ki * e * dt * n
    if abs(total - 65 - want) > 0.01 * want:
        break
    dt /= 2
print(f"周期 {dt:.4f} 秒で {total - 65:.3f}、",
      f"正しくは {want:.3f}")
