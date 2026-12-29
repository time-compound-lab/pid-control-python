"""第9章の演習の解答（付録A）

実行：python3 answers/ans09.py
第9章のコード（ch09.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch09.py").read_text(encoding="utf-8"))

log = bump(Chain([60, 60], 5), 1, 900)
print("二点法 L %.0f 秒" % fit(log, 1)[2])
print("接線法 L %.0f 秒" % tangent(log, 1)[2])


hot = Oven(K=2, T=3000, L=20, y=120)
R, L = slope(bump(hot, 60, 200), 10)
print(f"R {R:.6f}  K/T {2 / 3000:.6f}  L {L:.0f}")


def smooth(log, n=10):
    ys = [y for _, y in log]
    return [(t, sum(ys[max(0, k - n):k + n + 1])
             / len(ys[max(0, k - n):k + n + 1]))
            for k, (t, _) in enumerate(log)]


Ls = [tangent(smooth(read(0.1, s)), 10)[2]
      for s in range(20)]
print(f"L は {min(Ls):.0f}〜{max(Ls):.0f} 秒")
