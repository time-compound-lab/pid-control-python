"""第14章の演習の解答（付録A）

実行：python3 answers/ans14.py
第14章のコード（ch14.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch14.py").read_text(encoding="utf-8"))

K, T, L = read("C")
for m in (2, 3, 5):
    log = hit("C", order(K, T, L, m))
    print(f"{m} 倍  面積 {iae(log):.0f}")


K, T, L = read("A")
w = amigo(*fit63(ask("A"), 5))
v = order(K, T, L, 2.25)
for name, g in (("PI 3 倍", gains["A"]),
                ("PI 2.25 倍", v),
                ("AMIGO", w)):
    m = limit(lambda e: machine("A", e), g, L)
    area = iae(hit("A", g))
    print(f"余裕 {m:.2f} 倍  面積 {area:.0f} ", name)
