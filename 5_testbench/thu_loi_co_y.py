"""Cài lỗi có chủ ý vào bản sao của RTL để xem testbench có phát hiện không (cần Icarus Verilog)."""
import csv
import shutil
import subprocess
import tempfile
from pathlib import Path

D = Path(__file__).resolve().parent
RTL = D.parent / "4_rtl"
C, T = "perceptron_core.v", "top_vio.v"
LOI = [("So sánh S >= 0 thay vì S > 0", C, "(score_next > 34'sd0)", "(score_next >= 34'sd0)"),
       ("Không mở rộng dấu cho bias", C, "{{10{bias_r1[15]}}, bias_r1, 8'b0}", "{10'b0, bias_r1, 8'b0}"),
       ("Không mở rộng dấu cho tích P1", C, "{{2{prod1_r[31]}}, prod1_r}", "{2'b0, prod1_r}"),
       ("Bias không dịch trái 8 bit", C, "{{10{bias_r1[15]}}, bias_r1, 8'b0}", "{{18{bias_r1[15]}}, bias_r1}"),
       ("Bias lệch một tầng pipeline", C, "bias_r1, 8'b0}", "bias_r0, 8'b0}"),
       ("Nhân nhầm trọng số W1 cho X2", C, "x2_r * w2_r", "x2_r * w1_r"),
       ("START theo mức, không bắt cạnh", T, "start & ~start_prev & ~rst", "start & ~rst")]
TB = {"tb_wifi_golden": [C], "tb_perceptron_protocol": [C], "tb_top_vio": [C, T]}
dong = []
with tempfile.TemporaryDirectory() as tam:
    tam = Path(tam)
    for m in D.glob("*.mem"):
        shutil.copy(m, tam)
    for ten, tep, cu, moi in [("(RTL gốc)", C, "", "")] + LOI:
        for f in (C, T):
            s = (RTL / f).read_text(encoding="utf-8")
            if f == tep and cu:
                assert s.count(cu) == 1, ten
                s = s.replace(cu, moi)
            (tam / f).write_text(s, encoding="utf-8")
        r = {"loi": ten}
        for tb, dung in TB.items():
            them = [D / "vio_0_sim.v"] if T in dung else []
            subprocess.run(["iverilog", "-g2012", "-o", tam / "a.vvp", "-s", tb, D / f"{tb}.sv", *(tam / f for f in dung), *them], check=True)
            o = subprocess.run(["vvp", "-n", "a.vvp"], cwd=tam, capture_output=True, text=True)
            r[tb] = "Phát hiện" if "FAIL" in o.stdout + o.stderr else "Đạt"
        dong.append(r); print(r)
with open(D.parent / "3_ket_qua" / "bang" / "thu_loi_co_y.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, dong[0]); w.writeheader(); w.writerows(dong)
