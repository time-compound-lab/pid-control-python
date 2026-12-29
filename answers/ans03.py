"""第3章の演習の解答（付録A）

実行：python3 answers/ans03.py
第3章のコード（ch03.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch03.py").read_text(encoding="utf-8"))

log = run(Cart(m=4), PD(4, 5.6), 1, 20, DT)
print(f"行き過ぎ {over(log):.1f} %")


log = run(Cart(c=4), P(4), 1, 20, DT)
print(f"行き過ぎ {over(log):.1f} %")


log = run(Cart(m=4), PD(4, 4), 1, 20, DT)
print(f"行き過ぎ {over(log):.1f} %")
