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
- Cấu trúc entrypoint `TestOneInput(data: bytes)` trong `fuzz_parser.py` và ba pivot harness: matching, serializers, metadata.
- Định nghĩa Test Invariants (Pass/Fail criteria):
  - Pass: Phân tích cú pháp hợp lệ HOẶC ném `ParseError` an toàn.
- Fail: Exception ngoài danh sách dự kiến, crash tiến trình hoặc treo quá thời gian (Timeout). Không gọi đây là `PdfError` khi target đang chạy MIME `text/plain`.

### Slide 8: Xây dựng Bộ Dữ liệu Mầm (Seed Corpus Strategy)
- Tiêu chí lựa chọn seed: Tệp nhỏ (< 30KB), cấu trúc hợp lệ đa dạng.
- Corpus hiện có seed PDF/PNG và các input byte do fuzzer thu được; xem trực tiếp `tests/fuzzing/corpus/`.
- Chiến lược đột biến (Mutation) của libFuzzer: Bit flip, byte swap, insert/delete dictionary token.

### Slide 9: Quy trình Thực thi Fuzzing & Chiến dịch Overnight Run
- Tham số chạy Fuzzing và biểu đồ coverage phải lấy từ log campaign thực tế; cấu hình tham khảo là `-max_len=30720` và giới hạn `-runs`/`-max_total_time`.

### Slide 10: Tổng hợp Chỉ số Fuzzing (Fuzzing Metrics Dashboard)
- Metrics cần báo cáo theo từng log: thời lượng, exec/sec, số lượt, coverage và artifact.

### Slide 11: Phát hiện Lỗi 1 - DEF-01: Unhandled PdfError (High Severity)
- Báo cáo artifact và stack trace chỉ sau khi xác nhận bằng harness tương ứng. `fuzz_parser.py` hiện ghi input thành `.txt`/`text/plain`, nên không được suy diễn thành crash PDF/PikePDF.

### Slide 12: Vùng rủi ro cần kiểm chứng - Decompression Bomb / DoS
- Không có bằng chứng trong các harness hiện tại để kết luận lỗi Decompression Bomb/DoS; nếu kiểm thử OCR/PDF được bổ sung, cần ghi MIME, target, log và artifact riêng.

### Slide 13: Phân tích Nguyên nhân Cốt lõi & Đề xuất Bản vá (RCA & Remediation)
- Phân tích RCA chỉ thực hiện cho crash đã tái hiện và có stack trace tương ứng.
- Các vùng cần theo dõi hiện tại: tương thích constructor của `TextDocumentParser`, regex/matching, serializer boundary và metadata/EXIF.

### Slide 14: Hướng dẫn Tái lập (Reproduce) & Kiểm thử Hồi quy (Regression Suite)
- Khóa cứng phiên bản (Pinned Commit SHA & Docker Image).
- Giảng viên chỉ cần 3 lệnh trên máy mới để chạy tái hiện chính xác lỗi.
- Kiểm thử hồi quy hiện có 4 ca; lần chạy workspace 25/11/2026 đạt 3 passed, 1 failed do lệch constructor ở ca artifact cũ.

### Slide 15: Tổng kết, Đánh giá Nhóm & Hỏi đáp (Q&A)
- Tóm tắt kết quả đạt được qua 2 Sprint (Tuân thủ mô hình Scrum).
- Bảng đánh giá chéo đóng góp 4 thành viên (Peer Evaluation).
- Lời cảm ơn Giảng viên & Chuyển sang phần Hỏi đáp (Q&A).
