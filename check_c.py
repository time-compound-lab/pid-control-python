"""第13章：pid.c と pid.py に同じ入力を与えて、出力を並べる（cc が要る）: python code/check_c.py"""
import ctypes
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pid import PID, Oven, noisy, run  # noqa: E402

md = HERE.parent / "manuscript/14_ch13.md"
if md.exists():
    book = re.search(r"```c\n(.*?)```", md.read_text(encoding="utf-8"), re.S).group(1)
    assert book == (HERE / "pid.c").read_text(encoding="utf-8"), "本の C と code/pid.c が違う"


class Pid(ctypes.Structure):
    _fields_ = [(n, ctypes.c_float) for n in "kp ki kd dt lo hi tf b i d old".split()]


with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp) / "pid.so"
    subprocess.run(["cc", "-O2", "-Wall", "-shared", "-fPIC", "-o", str(lib), str(HERE / "pid.c")], check=True)
    c = ctypes.CDLL(str(lib))
    c.pid_step.restype = ctypes.c_float
    F = ctypes.c_float
    for b in (1, 0.3):
        py = PID(1.2, 0.02, 12, tf=5, lo=0, hi=100, b=b)
        py.start(60, 20, 0)
        rows, noise = [], noisy(0.2)

        def ctrl(r, y):
            u = py(r, y)
            rows.append((r, y, u))
            return u

        run(Oven(), ctrl, lambda t: 60 if t < 700 else 180 if t < 1400 else 40, 2000, sense=noise)
        s = Pid(1.2, 0.02, 12, 1, 0, 100, 5, b)
        c.pid_start(ctypes.byref(s), F(60), F(20), F(0))
        gap = max(abs(u - c.pid_step(ctypes.byref(s), F(r), F(y))) for r, y, u in rows)
        full = sum(u in (0, 100) for *_, u in rows)
        print(f"b = {b}：{len(rows)} 回、張り付き {full} 回、違いの最大 {gap:.1e} %")
        assert gap < 1e-3
