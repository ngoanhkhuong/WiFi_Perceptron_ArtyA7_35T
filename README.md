# Perceptron / NN 1 lớp phân loại tuyến tính (fixed-point)

Nhận biết điện thoại có đang ở Phòng 1 hay không dựa trên RSSI WiFi 1 và WiFi 5. Mô hình được huấn luyện trên máy tính, sau đó thực hiện suy luận số cố định Q8.8 trên FPGA Digilent Arty A7-35T.

## Dữ liệu

Bộ **Wireless Indoor Localization** gồm 2.000 mẫu. Mỗi mẫu có 7 giá trị RSSI (dBm) và nhãn phòng 1–4; mỗi phòng có 500 mẫu. Bài toán phân loại nhị phân: Phòng 1 (nhãn 1) và các phòng còn lại (nhãn 0). Tập Train/Validation/Test gồm 1.200/400/400 mẫu.

- Nguồn: Bhatt, R. (2017), *Wireless Indoor Localization*, UCI Machine Learning Repository, [DOI: 10.24432/C51880](https://doi.org/10.24432/C51880).
- Giấy phép dữ liệu: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Tệp thực tế dùng trong đề tài: [1_du_lieu/wifi_localization.txt](1_du_lieu/wifi_localization.txt), xuất từ bản sao `wireless` của gói R QuadratiK; xem [mô tả dữ liệu](1_du_lieu/MO_TA.md).

## Cấu trúc mã nguồn

| Vị trí | Chức năng |
|---|---|
| `1_du_lieu/` | Dữ liệu đầu vào và mô tả nguồn |
| `2_python/chung.py` | Đọc dữ liệu, chia tập, chuẩn hóa, hàm Perceptron và lượng tử hóa |
| `2_python/train.py` | Huấn luyện, chọn epoch theo Validation, lưu trọng số float và Q8.8 |
| `2_python/test.py` | Đánh giá tập Test, xuất vector kiểm thử RTL/VIO |
| `2_python/khao_sat.py` | Khảo sát đặc trưng, seed, số bit, tốc độ học và độ bền |
| `2_python/ve_hinh.py` | Tạo biểu đồ từ kết quả |
| `2_python/chay_tat_ca.py` | Điều phối chạy lại các bước Python và mô phỏng Icarus nếu được cài đặt |
| `3_ket_qua/` | Checkpoint, bảng CSV, biểu đồ PNG, log và VCD |
| `4_rtl/perceptron_core.v` | Lõi suy luận Perceptron Q8.8 |
| `4_rtl/top_vio.v` | Giao tiếp VIO, điều khiển START/DONE và kết nối lõi |
| `4_rtl/arty_a7_35t.xdc` | Ràng buộc clock và chân FPGA |
| `5_testbench/` | Testbench golden, giao thức, wrapper; vector .mem và VIO mô phỏng |
| `6_vivado/bao_cao/` | Báo cáo tổng hợp và định tuyến Vivado |
| `6_vivado/vector_test_vio.csv` | 400 vector Q8.8 dùng đối chiếu trên board |

## Kết quả

- Trọng số Q8.8: W1 = -190, W2 = -108, B = -102.
- Tập Test: 392/400 dự đoán đúng (98,00%), recall Phòng 1 là 99,00%. Float và Q8.8 cho cùng nhãn.
- Mô phỏng RTL: golden 400/400 vector khớp; protocol và wrapper đạt.
- Board: 400/400 mẫu có score và pred trùng Python (khác với tỷ lệ dự đoán đúng nhãn thật 98,00%).
- Vivado: 766 LUT, 1.443 FF, 2 DSP; WNS +3,757 ns tại 100 MHz.

Xem [checkpoint](3_ket_qua/checkpoint.json), [chỉ số Test](3_ket_qua/bang/chi_so_test.csv), [kết quả board](3_ket_qua/bang/ket_qua_board.csv) và [timing](6_vivado/bao_cao/timing.txt).

## Chạy phần Python

Từ thư mục gốc repository:

```bash
python -m pip install -r 2_python/requirements.txt
python -c "from pathlib import Path; Path('7_bao_cao/hinh').mkdir(parents=True, exist_ok=True)"
python 2_python/chay_tat_ca.py
```

Lệnh chạy lại ghi đè các kết quả sinh bởi Python. Thư mục `7_bao_cao/hinh` được tạo để tương thích với mã vẽ hình gốc; không cần có tài liệu LaTeX. Nếu không cài Icarus Verilog, chương trình bỏ qua các phép thử RTL do Icarus thực hiện.

Để chỉ huấn luyện và kiểm tra mô hình:

```bash
python 2_python/train.py
python 2_python/test.py
```

## Mô phỏng RTL

Cài Icarus Verilog và thêm `iverilog`, `vvp` vào PATH, sau đó chạy:

```bash
python 5_testbench/chay_icarus.py
python 5_testbench/thu_loi_co_y.py
```

Có thể sử dụng Vivado XSim bằng cách thêm RTL, testbench và vector .mem tương ứng vào simulation sources, chọn top testbench, chạy đến khi kết thúc. `vio_0_sim.v` chỉ dùng khi mô phỏng wrapper.

## Tái tạo thiết kế trên Vivado

Tạo project Verilog chọn part `xc7a35ticsg324-1L`, thêm hai tệp .v trong `4_rtl` và tệp XDC. Tạo IP Virtual Input/Output (VIO), đặt module name là `vio_0`.

| Hướng | Probe | Độ rộng bit |
|---|---|---:|
| FPGA → VIO | pred, valid, score, done | 1, 1, 34, 1 |
| VIO → FPGA | x1, x2, w1, w2, bias, start, rst | 16, 16, 16, 16, 16, 1, 1 |

Chọn `top_vio` làm top module, chạy Synthesis, Implementation và Generate Bitstream. Nạp design bằng Hardware Manager, sử dụng VIO để ghi giá trị Q8.8 và đối chiếu với vector kiểm thử. Khi START chuyển từ 0 sang 1, lõi tiếp nhận một mẫu. DONE báo hoàn thành. Tập vector sử dụng trong kiểm thử board có tại `6_vivado/vector_test_vio.csv`.

Repository chứa mã nguồn, dữ liệu, vector và kết quả kiểm thử. Repository không chứa kịch bản Tcl tự động hóa hoặc project Vivado tạo sẵn. Có thể tạo lại project và VIO theo hướng dẫn ở trên. Các biểu đồ PNG đã tạo được giữ lại; có thể tạo lại cả PDF bằng mã vẽ hình.

