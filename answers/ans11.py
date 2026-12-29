"""第11章の演習の解答（付録A）

実行：python3 answers/ans11.py
第11章のコード（ch11.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch11.py").read_text(encoding="utf-8"))

gm, pm, dm, worst = margins(oven, amigo(2, 100, 20))
print(f"ゲイン {gm:.2f} 倍  位相 {pm:.0f}°",
      f" {dm:.1f} 秒  Ms {worst:.2f}")


for dt in (0.001, 0.05, 0.1):
    c = PID(100, 0, 14, dt=dt)
    log = run(Cart(), c, 1, 6, dt)
    print(f"周期 {dt} 秒 ", "発散" if grows(log)
          else f"行き過ぎ {over(log):.0f} %")


for kp in (12, 15):
    c = PID(kp, 0, 1.4 * sqrt(kp), dt=0.001)
    log = run(Cart(L=0.2), c, 1, 30, 0.001)
    print(kp, "発散" if grows(log) else "収まる")
