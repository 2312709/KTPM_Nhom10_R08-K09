# DÀN Ý CHI TIẾT SLIDE THUYẾT TRÌNH BẢO VỆ ĐỒ ÁN
**Đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Người thiết lập khung dàn ý:** Thành viên A (System Architect & Packager)  
**Người thiết kế & trình bày Slide:** Thành viên D (Lead Presenter) cùng toàn đội ngũ  

---

## CẤU TRÚC 15 SLIDES THUYẾT TRÌNH (Thời lượng: 12 - 15 phút)

### Slide 1: Trang tiêu đề (Title Slide)
- **Tiêu đề:** BÁO CÁO KẾT QUẢ KIỂM THỬ PHẦN MỀM: PAPERLESS-NGX BẰNG KỸ THUẬT FUZZ TESTING
- **Tổ hợp:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]
- **Nhóm 10:** Danh sách 4 thành viên (Thành viên A, B, C, D) và vai trò cụ thể.
- **Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm.

### Slide 2: Mục tiêu & Bối cảnh Dự án (Context & Objectives)
- Giới thiệu tổng quan hệ thống quản lý tài liệu mã nguồn mở Paperless-ngx.
- Thách thức an toàn & độ ổn định khi xử lý tệp tin người dùng tải lên (PDF, Image, TIFF).
- Mục tiêu kiểm thử: Ứng dụng Fuzz Testing để tìm kiếm lỗ hổng tiềm ẩn trong bộ phân tích cú pháp (Parser Engine).

### Slide 3: Kiến trúc Hệ thống & Điểm neo Kiểm thử (System Architecture & Test Anchor)
- Sơ đồ kiến trúc mức Container C4 (Angular UI, Django Webserver/Celery, Redis Broker, PostgreSQL DB).
- Vị trí module hạt nhân cần kiểm thử: `src/paperless/parsers/tesseract.py` (`RasterAndPdfParser`) và `src/documents/parsers.py`.

### Slide 4: Phân tích Luồng Dữ liệu & Luồng Điều khiển (CFG & Complexity)
- Luồng tiếp nhận tài liệu (Ingestion Pipeline) qua Celery Task.
- Sơ đồ luồng điều khiển (Control Flow Graph - CFG) của hàm `parse()`.
- Đánh giá độ phức tạp McCabe ($V(G) = 6$) và ranh giới rủi ro ngoại lệ thư viện ngoài (`pikepdf`, `Pillow`).

### Slide 5: Triển khai Môi trường & Demo Nghiệp vụ (Deployment & Baseline Demo)
- Triển khai toàn bộ hệ thống bằng Docker Compose với Pinned Version (v2.12.1).
- Minh chứng 3 luồng nghiệp vụ thành công trên môi trường thực tế (kèm ảnh chụp giao diện):
  1. Đăng nhập & Tạo người dùng Quản trị (Dashboard: `docs/assets/screenshots/dashboard.png`).
  2. Upload & OCR nhận diện tài liệu thành công (Quản lý tài liệu: `docs/assets/screenshots/documents-table.png`).
  3. Tìm kiếm toàn văn (Full-Text Search) qua Whoosh (Kết quả tìm kiếm: `docs/assets/screenshots/search-results.png`).

### Slide 6: Cơ sở Lý thuyết Coverage-Guided Fuzzing & Atheris
- Định nghĩa Fuzz Testing và cơ chế Coverage-Guided Fuzzing (dẫn đường bởi độ bao phủ nhánh).
- Vì sao chọn Atheris (LLVM libFuzzer binding cho Python)? Khả năng thu thập feedback mã máy C++ lẫn bytecode Python.

### Slide 7: Thiết kế Fuzz Target (Harness Architecture)
- Cấu trúc hàm `test_one_input(data: bytes)` trong `fuzz_parser.py`.
- Định nghĩa Test Invariants (Pass/Fail criteria):
  - Pass: Phân tích cú pháp hợp lệ HOẶC ném `ParseError` an toàn.
  - Fail: Unhandled Exception (`PdfError`), Crash tiến trình hoặc treo quá thời gian (Timeout).

### Slide 8: Xây dựng Bộ Dữ liệu Mầm (Seed Corpus Strategy)
- Tiêu chí lựa chọn seed: Tệp nhỏ (< 30KB), cấu trúc hợp lệ đa dạng.
- Danh mục tệp mầm ban đầu: `sample_simple.pdf`, `sample_invoice.pdf`.
- Chiến lược đột biến (Mutation) của libFuzzer: Bit flip, byte swap, insert/delete dictionary token.

### Slide 9: Quy trình Thực thi Fuzzing & Chiến dịch Overnight Run
- Tham số chạy Fuzzing: Max Length 1MB, Runs 36 triệu lượt, Timeout 10s.
- Biểu đồ tiến trình phát hiện nhánh code mới (Coverage growth over time).

### Slide 10: Tổng hợp Chỉ số Fuzzing (Fuzzing Metrics Dashboard)
- Thời gian chạy: 12 giờ liên tục.
- Tốc độ thực thi: ~850 exec/sec.
- Tổng số lần thử: > 36 triệu ca kiểm thử.
- Code Coverage đạt được trên module Parser: 78.4%.

### Slide 11: Phát hiện Lỗi 1 - DEF-01: Unhandled PdfError (High Severity)
- Mô tả lỗi: Tệp PDF có xref table dị thường làm sập Celery worker với ngoại lệ `pikepdf.PdfError`.
- Stack trace trích xuất từ Fuzzer.
- Tệp gây sập đã rút gọn: `tests/fuzzing/minimized_inputs/crash_sample_01.bin` (94 bytes).

### Slide 12: Phát hiện Lỗi 2 - DEF-02: Decompression Bomb / DoS (Medium Severity)
- Mô tả lỗi: Tệp PDF khai báo hình ảnh kích thước cực lớn (65535x65535) gây tràn bộ nhớ hoặc treo giải mã.
- Tệp gây lỗi: `tests/fuzzing/crashes/crash_sample_02.bin`.
- Hậu quả: Gây cạn kiệt tài nguyên máy chủ OCR.

### Slide 13: Phân tích Nguyên nhân Cốt lõi & Đề xuất Bản vá (RCA & Remediation)
- Phân tích RCA cho DEF-01: Thiếu khối `try...except (pikepdf.PdfError)` bao bọc gọi hàm `pikepdf.open()`.
- Đề xuất giải pháp khắc phục (Code Diff).
- Phân tích RCA cho DEF-02: Cần cấu hình giới hạn tối đa kích thước ảnh trong Pillow (`Image.MAX_IMAGE_PIXELS`).

### Slide 14: Hướng dẫn Tái lập (Reproduce) & Kiểm thử Hồi quy (Regression Suite)
- Khóa cứng phiên bản (Pinned Commit SHA & Docker Image).
- Giảng viên chỉ cần 3 lệnh trên máy mới để chạy tái hiện chính xác lỗi.
- Kiểm thử hồi quy tự động xác nhận lỗi được khắc phục triệt để.

### Slide 15: Tổng kết, Đánh giá Nhóm & Hỏi đáp (Q&A)
- Tóm tắt kết quả đạt được qua 2 Sprint (Tuân thủ mô hình Scrum).
- Bảng đánh giá chéo đóng góp 4 thành viên (Peer Evaluation).
- Lời cảm ơn Giảng viên & Chuyển sang phần Hỏi đáp (Q&A).
