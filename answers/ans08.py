"""第8章の演習の解答（付録A）

実行：python3 answers/ans08.py
第8章のコード（ch08.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch08.py").read_text(encoding="utf-8"))

for name, g in (("元", standard(2, 100, 0)),
                ("並列形で Kp だけ", (0.5, 0.02, 0)),
                ("標準形で Kp", standard(0.5, 100, 0))):
    log = run(Oven(), PID(*g), 60, 2000)
    print(f"行き過ぎ {over(log):2.0f} % ",
          f"{settle(log)} 秒 ", name)
