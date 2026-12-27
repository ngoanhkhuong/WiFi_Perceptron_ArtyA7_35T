"""BƯỚC 3 (tùy chọn) - Chạy ba testbench bằng Icarus Verilog, ghi log và VCD vào 3_ket_qua/mo_phong.
Cần iverilog/vvp >= 12 trong PATH. Trên máy có Vivado, dùng 6_vivado/1_mo_phong.tcl thay thế."""
import shutil
import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
RTL, RA = D.parent / "4_rtl", D.parent / "3_ket_qua" / "mo_phong"
RA.mkdir(parents=True, exist_ok=True)
if not shutil.which("iverilog"):
    sys.exit("Không thấy iverilog; hãy cài Icarus Verilog hoặc dùng Vivado XSim")
core, top = RTL / "perceptron_core.v", RTL / "top_vio.v"
for tb, tep in (("tb_wifi_golden", [core]), ("tb_perceptron_protocol", [core]), ("tb_top_vio", [core, top, D / "vio_0_sim.v"])):
    ghi = RA / f"{tb}_dump.v"
    ghi.write_text(f'module ghi_song; initial begin $dumpfile("{tb}.vcd"); $dumpvars(0, {tb}); end endmodule\n')
    subprocess.run(["iverilog", "-g2012", "-Wall", "-Wno-timescale", "-o", str(RA / f"{tb}.vvp"), "-s", tb, "-s", "ghi_song",
                    str(D / f"{tb}.sv"), str(ghi), *map(str, tep)], check=True)
    for m in D.glob("*.mem"):
        shutil.copy(m, RA)
    r = subprocess.run(["vvp", "-n", f"{tb}.vvp"], cwd=RA, capture_output=True, text=True)
    (RA / f"{tb}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    print(f"--- {tb} ---\n{r.stdout}{r.stderr}")
    ghi.unlink(); (RA / f"{tb}.vvp").unlink()
    if r.returncode or "PASS" not in r.stdout:
        sys.exit(f"{tb}: KHÔNG ĐẠT")
for m in RA.glob("*.mem"):
    m.unlink()
