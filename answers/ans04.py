"""第4章の演習の解答（付録A）

実行：python3 answers/ans04.py
第4章のコード（ch04.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch04.py").read_text(encoding="utf-8"))

kL = 0.4
while over(slow_reply(kL / 2, 2, 100)) < 5:
    kL += 0.01
print(f"kL = {kL:.2f}  余裕 {pi / 2 / kL:.1f} 倍")
