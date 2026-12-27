"""Chạy lại toàn bộ phần Python theo đúng thứ tự (khoảng 3 phút)."""
import shutil
import subprocess
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
viec = [D / "train.py", D / "test.py", D / "khao_sat.py"]
if shutil.which("iverilog"):
    viec += [D.parent / "5_testbench" / "chay_icarus.py", D.parent / "5_testbench" / "thu_loi_co_y.py"]
for v in viec + [D / "ve_hinh.py"]:
    print(f"\n===== {v.name} =====", flush=True)
    subprocess.run([sys.executable, str(v)], check=True, cwd=D)
