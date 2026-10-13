# THIẾT KẾ SLIDE BÁO CÁO TIẾN ĐỘ BẰNG CANVA (NHÓM 10)
**HỌC PHẦN:** KIỂM THỬ PHẦN MỀM (SOFTWARE TESTING)  
**ĐỀ TÀI:** `[R08] paperless-ngx/paperless-ngx` × `[K09] Fuzz Testing (Atheris / libFuzzer)`  
**GIẢNG VIÊN HƯỚNG DẪN:** ThS. Nguyễn Thế Lâm  

---

> 💡 **HƯỚNG DẪN DÀNH CHO BẠN KHI LÀM TRÊN CANVA:**  
> 1. Truy cập [Canva.com](https://www.canva.com) $\rightarrow$ Chọn mẫu **Thuyết trình (Presentation 16:9)**.  
> 2. Chọn phong cách thiết kế (Theme): **Technology / Software Engineering / Modern Clean** với tông màu chủ đạo: **Xanh Navy (#0A192F), Xanh Cyan (#00E5FF) hoặc Trắng / Xám tối**.  
> 3. Tạo đúng **10 Slide** tương ứng với 10 trang nội dung chuẩn mực dưới đây, chỉ cần copy các khối văn bản, số liệu và bảng vào từng Slide.

---

## 🖥️ SLIDE 1: TRANG TIÊU ĐỀ (TITLE SLIDE)
* **Tiêu đề chính (Title):** BÁO CÁO TIẾN ĐỘ DỰ ÁN KIỂM THỬ PHẦN MỀM
* **Tiêu đề phụ (Subtitle):** Tổ hợp đề tài: [R08: Paperless-ngx] × [K09: Fuzz Testing với Atheris/libFuzzer]
* **Giai đoạn (Sprint):** Báo cáo Đóng gói Sprint 1 & Kế hoạch Thực thi Sprint 2
* **Nhóm thực hiện:** **NHÓM 10**
  * **Lê Thị Ánh Nhung** – Thành viên A (System Architect & Packager)
  * **Lý Ngọc Thảo Nguyên** – Thành viên B (Fuzz Coder & RCA Analyst)
  * **Phan Thành Huy** – Thành viên C (Corpus & Test Design)
  * **Dương Văn Minh** – Thành viên D (Scrum Master & QA Manager)
* **Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm
* **Đơn vị:** Khoa Công nghệ Thông tin – Trường Đại học Đà Lạt

---

## 🖥️ SLIDE 2: MỤC TIÊU VÀ BỐI CẢNH DỰ ÁN
* **Tiêu đề Slide:** Bối cảnh Hệ thống & Mục tiêu Sprint 1
* **Bối cảnh SUT (Paperless-ngx):**
  * Hệ thống quản lý tài liệu mã nguồn mở hàng đầu, xử lý tiếp nhận tài liệu số hóa quy mô lớn.
  * Thách thức: Bộ Parser tiếp nhận các định dạng tệp đa dạng tiềm ẩn rủi ro treo, sập hệ thống hoặc tràn bộ nhớ khi gặp tệp dị dạng.
* **Mục tiêu kỹ thuật (Sprint 1 Goal):**
  * Dựng hoàn chỉnh môi trường Paperless-ngx trên Local bằng Docker Compose.
  * Phân tích sâu kiến trúc hệ thống, luồng dữ liệu (Data Flow) và độ phức tạp mã nguồn (CFG & McCabe).
  * Thiết kế và cài đặt thành công Fuzz Target (Atheris Harness) kết hợp bộ Seed Corpus chuẩn hóa (< 30KB).
* **Phiên bản cố định (Version Pinning):**
  * Tag: `v2.12.1` | Commit SHA: `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb`
  * Docker Image: `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`

---

## 🖥️ SLIDE 3: MÔ HÌNH VẬN HÀNH AGILE SCRUM & PHÂN CÔNG VAI TRÒ
* **Tiêu đề Slide:** Cơ cấu Tổ chức Nhóm 10 & Nghi thức Scrum
* **Bảng phân công 4 thành viên (Ma trận RACI):**
  * 👤 **Lê Thị Ánh Nhung (TV A - System Architect):** Setup Git, Docker Compose, viết Phần A, B, C; đóng gói tái lập (Phần H).
  * 👤 **Lý Ngọc Thảo Nguyên (TV B - Fuzz Coder):** Lập trình Fuzz Harness `fuzz_parser.py` (Atheris), viết hướng dẫn Phần F.
  * 👤 **Phan Thành Huy (TV C - Test Designer):** Xây dựng bộ Seed Corpus (8 tệp), thiết kế Test Model & 6 Invariants (Phần E).
  * 👤 **Dương Văn Minh (TV D - Scrum Master):** Quản lý tiến độ Trello, lý thuyết Fuzzing, Scope, rủi ro, tiêu chí Pass/Fail (Phần D).
* **Nghi thức Scrum thực hiện:**
  * **Daily Standup:** Họp nhanh 10 phút/ngày qua Discord/Zalo (3 câu hỏi Scrum).
  * **Sprint Planning & Review:** Chốt Sprint Backlog và Definition of Done (DoD).

---

## 🖥️ SLIDE 4: KẾT QUẢ THÀNH VIÊN A – KIẾN TRÚC & HẠ TẦNG DOCKER
* **Tiêu đề Slide:** Thành viên A: Thiết lập Hạ tầng & Tài liệu Kiến trúc
* **Sản phẩm bàn giao:**
  * 🐳 **Docker Compose Multi-Container:** Triển khai cụm dịch vụ `webserver` (Django/Angular), `broker` (Redis 7), `db` (PostgreSQL 15), quản lý Persistent Volumes an toàn.
* **Tài liệu hoàn thành (Phần A, B, C):**
  * **Phần A:** Bản đồ V-Model, 4 Actors, 4 Use Cases cốt lõi, bảng thuật ngữ Error - Fault - Failure.
  * **Phần B:** Sơ đồ C4 Container Diagram & Component Diagram (Mermaid); Đồ thị dòng điều khiển (CFG) của Parser với độ phức tạp McCabe $V(G) = 6$.
  * **Phần C:** Minh chứng 3 luồng nghiệp vụ chạy thành công 100% kèm Log & cURL:
    1. Đăng nhập API & cấp Token: `POST /api/token/` $\rightarrow$ 200 OK.
    2. Nạp tài liệu & Ingestion: `POST /api/documents/post_document/` $\rightarrow$ 200 OK.
    3. Tìm kiếm toàn văn: `GET /api/documents/?query=...` $\rightarrow$ 200 OK.

---

## 🖥️ SLIDE 5: KẾT QUẢ THÀNH VIÊN B – LẬP TRÌNH FUZZ TARGET (ATHERIS)
* **Tiêu đề Slide:** Thành viên B: Hiện thực Fuzz Target Harness
* **Công nghệ hạt nhân:**
  * Thư viện **Google Atheris v2.3.0** (LLVM libFuzzer engine cho Python).
  * Cơ chế: **Coverage-guided Fuzzing** (dẫn đường bởi độ phủ nhánh/bytecode).
* **Mã nguồn Fuzz Target (`tests/fuzzing/fuzz_parser.py`):**
  * Module tiêu điểm: `TextDocumentParser` (thuộc package `paperless.parsers.text`).
  * Hàm entrypoint `TestOneInput(data: bytes)`: Tiếp nhận chuỗi byte dị dạng, ghi vào file tạm, gọi luồng `parse()`, trích xuất `get_text()` và tạo ảnh xem trước `get_thumbnail()`.
  * **Xử lý Ngoại lệ Thông minh:**
    * Catch ngoại lệ dự kiến: `ParseError`, `UnicodeDecodeError`, `ValueError` $\rightarrow$ return để sinh tiếp case mới.
    * Giữ nguyên Unhandled Exceptions (`MemoryError`, `RecursionError`, Crash native) để libFuzzer phát hiện và ghi nhận crash artifact.
* **Tài liệu Phần F (`tests/fuzzing/README.md`):** Đầy đủ cú pháp lệnh chạy trong container.

---

## 🖥️ SLIDE 6: KẾT QUẢ THÀNH VIÊN C – TEST MODEL & SEED CORPUS
* **Tiêu đề Slide:** Thành viên C: Thiết kế Test Model & Chuẩn hóa Seed Corpus
* **Chuẩn hóa 8 tệp Seed Corpus ban đầu (`tests/fuzzing/corpus/`):**
  * `seed-01-simple.pdf` (22.9 KB), `seed-02-even-page.pdf` (3.3 KB), `seed-03-rtl.pdf` (11.9 KB)
  * `seed-04-simple.png` (7.9 KB), `seed-05-noalpha.png` (6.4 KB), `seed-06-mail-first.pdf` (6.7 KB)
  * `seed-07-mail-sample.png` (7.0 KB), `seed-08-no-dpi.png` (6.9 KB)
  * *(Đảm bảo tiêu chuẩn khắt khe: 100% tệp hợp lệ cấu trúc và dung lượng < 30KB)*.
* **Thiết kế Test Model & 6 Invariants (Phần E):**
  * `INV-01`: Payload khác rỗng không làm tiến trình dừng bất thường.
  * `INV-02`: Từ chối dữ liệu rác bằng ngoại lệ an toàn dự kiến.
  * `INV-03`: `get_text()` trả về `str`, lọc sạch ký tự NUL.
  * `INV-04`: `get_thumbnail()` tạo ảnh đúng chuẩn định dạng WebP.
  * `INV-05`: Tự động dọn sạch file tạm trong mọi tình huống (tránh tràn đĩa).
  * `INV-06`: Không phát sinh archive ngoài thiết kế.

---

## 🖥️ SLIDE 7: KẾT QUẢ THÀNH VIÊN D – LÝ THUYẾT, PHẠM VI & TIÊU CHÍ ĐÁNH GIÁ
* **Tiêu đề Slide:** Thành viên D: Cơ sở Lý thuyết, Scope & Tiêu chí Pass/Fail
* **Xác định ranh giới kiểm thử (Phần D):**
  * **In-Scope (Trọng tâm):** Luồng xử lý chuỗi byte vào `TextDocumentParser`, các hàm trích xuất text, thumbnail qua Pillow, giải phóng bộ nhớ và tệp tạm.
  * **Out-of-Scope:** Toàn bộ tầng mạng bên ngoài, Gateway, Celery broker, Postgres DB.
* **Tiêu chí Đánh giá Pass/Fail:**
  * **PASS:** Parser xử lý trơn tru hoặc ném ngoại lệ có kiểm soát; tệp tạm được giải phóng hoàn toàn; không xuất hiện crash/hang.
  * **FAIL:** Xuất hiện unhandled exception, tiến trình bị kill (OOM), vòng lặp vô tận (Timeout), hoặc rò rỉ tài nguyên.
* **Đóng góp Quản trị:** Duy trì nhịp độ làm việc của cả 4 thành viên, rà soát tính thống nhất của toàn bộ tài liệu Markdown.

---

## 🖥️ SLIDE 8: BẢNG TỔNG HỢP TIẾN ĐỘ SẢN PHẨM SPRINT 1 (CHECKLIST)
* **Tiêu đề Slide:** Bảng Tổng hợp Sản phẩm Bàn giao Sprint 1
* **Bảng đối soát (Tất cả đều đạt 100%):**
  | Mã tài liệu / Sản phẩm | Tên sản phẩm bàn giao | Người làm | Trạng thái |
  | :--- | :--- | :---: | :---: |
  | `docs/01_Phan_A...` | Phần A: Tổng quan hệ thống & V-Model | Lê Thị Ánh Nhung | ✅ **Hoàn thành 100%** |
  | `docs/02_Phan_B...` | Phần B: Kiến trúc Container, CFG & McCabe | Lê Thị Ánh Nhung | ✅ **Hoàn thành 100%** |
  | `docs/03_Phan_C...` | Phần C: Hướng dẫn cài đặt & 3 Luồng demo | Lê Thị Ánh Nhung | ✅ **Hoàn thành 100%** |
  | `docs/04_Phan_D...` | Phần D: Lý thuyết Fuzzing, Scope & Rủi ro | Dương Văn Minh | ✅ **Hoàn thành 100%** |
  | `docs/05_Phan_E...` | Phần E: Thiết kế Fuzz Target & 6 Invariants | Phan Thành Huy | ✅ **Hoàn thành 100%** |
  | `tests/fuzzing/README.md` | Phần F: Hướng dẫn thực thi Fuzzing Atheris | Lý Ngọc Thảo Nguyên | ✅ **Hoàn thành 100%** |
  | `tests/fuzzing/fuzz_parser.py` | Mã nguồn Fuzz Target Harness hoàn chỉnh | Lý Ngọc Thảo Nguyên | ✅ **Hoàn thành 100%** |
  | `tests/fuzzing/corpus/` | Bộ 8 tệp Seed Corpus chuẩn (<30KB) | Phan Thành Huy | ✅ **Hoàn thành 100%** |
  | `docker-compose.yml` | Cụm dịch vụ Docker Compose ghim v2.12.1 | Lê Thị Ánh Nhung | ✅ **Hoàn thành 100%** |
  | `docs/07_Phan_H...` | Tài liệu hướng dẫn tái lập độc lập cho GV | Lê Thị Ánh Nhung | ✅ **Hoàn thành 100%** |

---

## 🖥️ SLIDE 9: KẾ HOẠCH HÀNH ĐỘNG SPRINT 2 (NGÀY 8 – NGÀY 14)
* **Tiêu đề Slide:** Kế hoạch Chi tiết Sprint 2 (Chiến dịch Fuzzing & RCA)
* **Mục tiêu Sprint 2:** Thực thi Fuzzing diện rộng, thu hoạch Crash, đo Code Coverage, phân tích Root Cause, đóng gói Báo cáo Master và Slide bảo vệ.
* **Lộ trình từng ngày (Day-by-Day Roadmap):**
  * **Ngày 8 – 9:** Treo chạy Fuzzing tự động qua đêm (Overnight Run); Đo lường Code Coverage và tổng số lượt thử (`exec/sec`).
  * **Ngày 10 – 11:** Trích xuất file gây sập, chạy tính năng Testcase Minimization (`tests/fuzzing/minimized_inputs/`); Tiến hành phân tích nguyên nhân gốc rễ (RCA) và viết **Phần G**.
  * **Ngày 12 – 13:** Kiểm tra kịch bản tái lập trên máy sạch độc lập (**Phần H**); Tổng hợp Báo cáo Master hoàn chỉnh từ Phần A $\rightarrow$ H; Hoàn thiện Slide thuyết trình.
  * **Ngày 14:** Họp Sprint Retrospective, đánh giá chéo thành viên (Peer Evaluation) và bảo vệ trước Hội đồng.

---

## 🖥️ SLIDE 10: TỔNG KẾT & CAM KẾT TIẾN ĐỘ (Q&A)
* **Tiêu đề Slide:** Tổng kết Sprint 1 & Lời Cảm ơn
* **Các điểm nổi bật đã đạt được:**
  * 🎯 **Đúng hạn 100%:** Toàn bộ công việc cam kết trong Sprint 1 được hoàn thành xuất sắc.
  * 🔒 **Tính độc lập & Tái lập cao:** Toàn bộ môi trường và mã nguồn được đóng gói khép kín trong Docker và Git.
  * 🤝 **Phối hợp nhóm hiệu quả:** Phân công trách nhiệm rõ ràng, chuẩn bị đầy đủ bệ phóng vững chắc cho Sprint 2.
* **Lời cảm ơn:** Trân trọng cảm ơn ThS. Nguyễn Thế Lâm đã tận tình hướng dẫn!
* **Q&A:** Nhóm 10 sẵn sàng lắng nghe ý kiến đóng góp từ Thầy và các bạn.
