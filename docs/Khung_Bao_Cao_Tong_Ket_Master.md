# KHUNG BÁO CÁO TỔNG KẾT MASTER (DỰ ÁN KIỂM THỬ PHẦN MỀM)
**Đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Người thiết lập khung:** Thành viên A (System Architect & Packager)  
**Người tổng hợp & xuất bản Master PDF:** Thành viên D (Scrum Master & QA Manager)  

---

## MỤC LỤC TỔNG THỂ BÁO CÁO MASTER

- **TRANG BÌA & THÔNG TIN ĐỀ TÀI**
- **LỜI CẢM ƠN & CAM ĐOAN**
- **BẢNG ĐÓNG GÓP & PHÂN CÔNG THÀNH VIÊN (Kèm file Peer_Evaluation.xlsx)**

### PHẦN I: TỔNG QUAN HỆ THỐNG & ĐẶC TẢ NGHIỆP VỤ (Thành viên A phụ trách)
- *Tham chiếu chi tiết:* `docs/01_Phan_A_Tong_Quan_He_Thong.md`
  1. Giới thiệu & Mục tiêu Hệ thống Paperless-ngx
  2. Bối cảnh Nghiệp vụ & Đối tượng Sử dụng (Actors & Personas)
  3. Ánh xạ Mô hình Chữ V (V-Model) trong Kiểm thử Paperless-ngx
  4. Phân biệt Error – Fault (Defect/Bug) – Failure trong Ngữ cảnh Paperless-ngx
  5. Phân tích Các Phân hệ & Ca Sử dụng Chính (Key Use Cases)
  6. Điểm Neo của Bài toán Kiểm thử K09 (Fuzz Testing Target)

### PHẦN II: KIẾN TRÚC HỆ THỐNG & LUỒNG DỮ LIỆU (Thành viên A phụ trách)
- *Tham chiếu chi tiết:* `docs/02_Phan_B_Kien_Truc_He_Thong.md`
  1. Sơ đồ Kiến trúc Mức Container (C4 Container Diagram)
  2. Bảng Mô tả Thành phần Kiến trúc & Công nghệ Sử dụng
  3. Phân tích Luồng Dữ liệu (Data Flow Analysis) cho 3 Kịch bản Chính
  4. Phân tích Luồng Điều khiển (Control Flow Graph - CFG) của Hàm Tiêu điểm
  5. Đánh giá Độ phức tạp Cyclomatic (McCabe Complexity) và Rủi ro Tiềm ẩn

### PHẦN III: HƯỚNG DẪN CÀI ĐẶT & BẰNG CHỨNG DEMO (Thành viên A phụ trách)
- *Tham chiếu chi tiết:* `docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md`
  1. Yêu cầu Môi trường & Bảng Tham số Cấu hình (.env)
  2. Toàn văn File Cấu hình Triển khai `docker-compose.yml`
  3. Quy trình Triển khai Local & Khởi tạo Dữ liệu Ban đầu (Từng bước)
  4. Bằng chứng Thực thi (Execution Evidence) cho 3 Luồng Nghiệp vụ Chính
  5. Kế hoạch Kiểm thử Hệ thống Mức Cao (4 Loại Kiểm thử theo Lab 5)

### PHẦN IV: CƠ SỞ LÝ THUYẾT FUZZING & XÁC ĐỊNH PHẠM VI (Thành viên D phụ trách)
- *Tham chiếu chi tiết:* `docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md`
  1. Cơ sở Lý thuyết về Kỹ thuật Kiểm thử Fuzzing (Fuzz Testing)
  2. Lý do Lựa chọn Kỹ thuật Fuzzing cho Paperless-ngx
  3. Xác định Phạm vi Kiểm thử (Scope: In-Scope & Out-of-Scope)
  4. Các Giả định (Assumptions) & Rủi ro Tiềm ẩn (Risks)
  5. Tiêu chí Đánh giá Pass/Fail (Test Invariants & Failure Criteria)

### PHẦN V: THIẾT KẾ FUZZ TARGET & XÂY DỰNG SEED CORPUS (Thành viên C phụ trách)
- *Tham chiếu chi tiết:* `docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md`
  1. Thiết kế Test Model & Cấu trúc Fuzz Target
  2. Tiêu chuẩn Xây dựng Tập dữ liệu Mầm (Seed Corpus)
  3. Danh mục Tệp tin trong Seed Corpus Ban đầu (`tests/fuzzing/corpus/`)
  4. Phân tích Không gian Đầu vào (Input Space) & Ranh giới (Boundary Analysis)
  5. Ba Pivot Target: matching, serializers, metadata/EXIF
  6. Dictionary-based và structure-aware fuzzing (`tests/fuzzing/dictionaries/`)

### PHẦN VI: HƯỚNG DẪN THỰC THI FUZZING (Thành viên B phụ trách)
- *Tham chiếu chi tiết:* `tests/fuzzing/README.md`
  1. Hướng dẫn Môi trường & Lệnh Chạy Fuzzing với Atheris
  2. Cấu hình Tham số Fuzzer (Max Length, Runs, Timeout, Workers)
  3. Quản lý Bộ nhớ & Giám sát Tiến trình (Resource Monitoring)
  4. Fallback dependency và cách phân biệt chạy Atheris thật/fallback

### PHẦN VII: KẾT QUẢ FUZZING, METRICS & PHÂN TÍCH NGUYÊN NHÂN CỐT LÕI (Thành viên D & B phụ trách)
- *Tham chiếu chi tiết:* `docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md`
  1. Tổng hợp Chỉ số Đo lường Chiến dịch Fuzzing (Fuzzing Metrics)
  2. Bảng Danh mục Lỗi/Artifact được xác nhận bằng log và tái hiện
  3. Phân tích Nguyên nhân Cốt lõi (Root Cause Analysis - RCA)
  4. Đề xuất Bản vá (Patch Recommendation) & Kiểm thử Hồi quy
  5. Trạng thái kiểm thử thực tế, giới hạn kết luận và lỗi còn tồn tại

### PHẦN VIII: HƯỚNG DẪN TÁI LẬP MÔI TRƯỜNG & ĐÓNG GÓI BẢN PHÁT HÀNH (Thành viên A phụ trách)
- *Tham chiếu chi tiết:* `docs/07_Phan_H_Huong_Dan_Reproduce.md`
  1. Khóa Cứng Mã Nguồn & Thông Tin Phiên Bản Đóng Gói (Code & Artifact Pinning)
  2. Quy trình Dành cho Giảng viên / Đánh giá viên Tái Lập trên Máy Mới
  3. Ma trận Truy vết Lỗi (Defect Traceability Matrix)
  4. Kịch bản Kiểm thử Tái hiện Crash Tự động (Automated Reproduction Suite)
  5. Bộ Kiểm thử Hồi quy (Regression Test Suite) Xác nhận Sau khi Vá lỗi
  6. Danh mục Kiểm tra Thành phẩm Cuối cùng (Deliverables Checklist)

---

## HƯỚNG DẪN DÀNH CHO THÀNH VIÊN D ĐỂ XUẤT BẢN MASTER PDF:
1. Dùng công cụ gom tài liệu Markdown (như `pandoc`, `md-to-pdf` hoặc VS Code Markdown PDF Extension).
2. Lần lượt nối nội dung từ `01_Phan_A` đến `07_Phan_H`.
3. Chèn các biểu đồ Mermaid đã xuất thành PNG/SVG vào vị trí tương ứng.
4. Xuất file PDF với tên: `Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09.pdf`.
