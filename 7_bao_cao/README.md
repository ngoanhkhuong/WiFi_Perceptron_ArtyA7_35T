# Báo cáo đề tài Perceptron WiFi

- [Báo cáo PDF](Bao_cao_Perceptron_WiFi_DT070128.pdf)
- Tệp chính: [main.tex](main.tex).
- `cau_hinh.tex`: cấu hình trình bày và font chữ.
- `noi_dung/`: các chương, phần đầu và phụ lục.
- `hinh/`: hình ảnh, biểu đồ và ảnh thực nghiệm.
- `ref/`: nguồn tài liệu tham khảo BibTeX.
- `code/`: mã nguồn được trích trong phụ lục.
- `bao_cao_vivado/`: báo cáo Vivado được trích trong phụ lục.

## Biên dịch

Trên Windows: cài MiKTeX hoặc TeX Live, bảo đảm XeLaTeX và BibTeX có trong PATH.
Với MiKTeX, cập nhật các package và bật tự động cài package còn thiếu.
Chạy `Tao_PDF.bat` ngay trong thư mục này; PDF mới được tạo là `main.pdf`.
Có thể cần cài thêm font Tinos và Cousine để tái tạo kiểu chữ của báo cáo gốc.

Trên Overleaf: tải nội dung thư mục này (trừ PDF báo cáo đã biên dịch và tệp BAT)
lên một project, chọn Main document = main.tex, Compiler = XeLaTeX.
Giữ nguyên các thư mục con để không lỗi đường dẫn.
Nếu giới hạn thời gian biên dịch của Overleaf không đủ, biên dịch trên máy tính.

Không cần chạy quá trình huấn luyện hoặc mô phỏng để mở PDF có sẵn.
