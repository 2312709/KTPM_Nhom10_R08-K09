# BÁO CÁO TIẾN ĐỘ DỰ ÁN (PROGRESS REPORT) - SPRINT 1
**HỌC PHẦN:** KIỂM THỬ PHẦN MỀM (SOFTWARE TESTING)  
**KHOA CÔNG NGHỆ THÔNG TIN - ĐẠI HỌC ĐÀ LẠT**  
**GIẢNG VIÊN HƯỚNG DẪN:** ThS. Nguyễn Thế Lâm  

---

## 📌 THÔNG TIN CHUNG DỰ ÁN
* **Tên nhóm:** Nhóm 10
* **Đề tài được giao:** Tổ hợp `[R08] paperless-ngx/paperless-ngx` × `[K09] Fuzz Testing (Atheris / libFuzzer)`
* **Giai đoạn báo cáo:** Đóng gói Sprint 1 (Ngày 1 – Ngày 7) & Kế hoạch Sprint 2 (Ngày 8 – Ngày 14)
* **Kho lưu trữ (Repository):** `https://github.com/2312709/KTPM_Nhom10_R08-K09.git`
* **Nhánh làm việc chính:** `main` (và nhánh tích hợp `sprint-1-fuzz-harness`, `nhom10-qa-fuzzing`)
* **Phiên bản hệ thống chốt cứng (Version Pinning):**
  * **Release Tag:** `v2.12.1`
  * **Commit SHA Tag:** `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb`
  * **Docker Image:** `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`
  * **Công cụ Fuzzing:** `Atheris v2.3.0` (dựa trên LLVM libFuzzer engine cho Python)

---

## 👥 THÀNH VIÊN & PHÂN CÔNG VAI TRÒ (NHÓM 10)
| STT | Họ và tên | MSSV | Vai trò chính | Nhiệm vụ đảm trách |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **Lê Thị Ánh Nhung** | *Thành viên A* | **System Architect & Packager** | Khởi tạo Git/Trello board; Chốt Commit SHA; Dựng Docker Compose đa container; Soạn thảo Phần A, B, C; Viết Phần H (Tái lập) & Dàn ý Slide. |
| **2** | **Lý Ngọc Thảo Nguyên** | *Thành viên B* | **Fuzz Coder & RCA Analyst** | Nghiên cứu Coverage-guided Fuzzing; Lập trình Fuzz Target `tests/fuzzing/fuzz_parser.py` (Atheris); Viết tài liệu hướng dẫn thực thi Phần F (`tests/fuzzing/README.md`). |
| **3** | **Phan Thành Huy** | *Thành viên C* | **Corpus & Test Design** | Thu thập, chuẩn hóa 8 tệp Seed Corpus chuẩn (<30KB); Xây dựng Test Model, xác định Preconditions, Input Space, Invariants (Phần E). |
| **4** | **Dương Văn Minh** | *Thành viên D* | **Scrum Master & QA Manager** | Điều phối Agile Scrum hàng ngày; Nghiên cứu lý thuyết Fuzzing, xác định phạm vi In/Out of Scope, rủi ro và tiêu chí Pass/Fail (Phần D); Rà soát tài liệu Master. |

---

## 🎯 1. MỤC TIÊU SPRINT 1 (SPRINT GOAL)
> *"Dựng thành công môi trường Paperless-ngx trên Local bằng Docker Compose, hoàn thành phân tích toàn diện kiến trúc hệ thống và luồng dữ liệu, thiết kế và cài đặt thành công Fuzz Target (Atheris Harness) cùng bộ Seed Corpus chuẩn, sẵn sàng 100% cho chiến dịch Fuzzing diện rộng ở Sprint 2."*

---

## 📊 2. KẾT QUẢ THỰC HIỆN CHI TIẾT THEO TỪNG THÀNH VIÊN (SPRINT 1)

### 2.1. Thành viên A – Lê Thị Ánh Nhung (System Architect)
* **Khởi tạo và Quản trị Dự án:**
  * Thiết lập Git repository, cấu hình nhánh làm việc, quản lý bảng Scrum Sprint Backlog trên Jira/Trello với đầy đủ Definition of Done (DoD).
  * Chốt cố định phiên bản `Paperless-ngx v2.12.1` nhằm loại trừ rủi ro mã nguồn upstream cập nhật làm sai lệch kết quả kiểm thử.
* **Triển khai Hạ tầng Docker đa container:**
  * Xây dựng `docker-compose.yml` gồm 3 service: `webserver` (Django 4.2 / Angular), `broker` (Redis 7), `db` (PostgreSQL 15) cùng Persistent Volumes (`data`, `media`, `consume`, `export`).
  * Cấu hình chi tiết `docker-compose.env` chuẩn hóa môi trường OCR và bảo mật.
* **Hoàn thành 3 tập tài liệu chuyên môn cốt lõi:**
  * **Phần A (`docs/01_Phan_A_Tong_Quan_He_Thong.md`):** Mục tiêu hệ thống DMS; Mô hình chữ V (V-Model); 4 Actors; 4 Use Cases nghiệp vụ; Bảng thuật ngữ Error - Fault - Failure.
  * **Phần B (`docs/02_Phan_B_Kien_Truc_He_Thong.md`):** Sơ đồ kiến trúc Container Diagram & Component Diagram (chuẩn C4 bằng Mermaid); Phân tích chi tiết 4 module Parser đích; Đồ thị dòng điều khiển (CFG) và đo lường độ phức tạp Cyclomatic McCabe ($V(G) = 6$).
  * **Phần C (`docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md`):** Onboarding từng bước; Bằng chứng nghiệm thu 3 luồng chức năng với Log và cURL (`POST /api/token/` $\rightarrow$ 200 OK, `POST /api/documents/post_document/` $\rightarrow$ 200 OK, `GET /api/documents/?query=...` $\rightarrow$ 200 OK).

### 2.2. Thành viên B – Lý Ngọc Thảo Nguyên (Fuzz Coder)
* **Nghiên cứu Kỹ thuật:** Nghiên cứu cơ chế **Coverage-guided Fuzzing** kết hợp giữa LLVM libFuzzer và Python bytecode instrumentation thông qua thư viện Google Atheris.
* **Hiện thực Fuzz Target Harness (`tests/fuzzing/fuzz_parser.py`):**
  * Định vị chính xác module mục tiêu: `TextDocumentParser` (thuộc package `paperless.parsers.text`).
  * Viết hàm `TestOneInput(data: bytes)` tiếp nhận byte dữ liệu ngẫu nhiên từ Fuzzer, tự động ghi ra tệp tạm, gọi luồng `parse()`, trích xuất `get_text()` và tạo ảnh xem trước `get_thumbnail()`.
  * Thiết lập cơ chế lọc ngoại lệ hợp lệ (`ParseError`, `UnicodeDecodeError`, `ValueError`) và giữ nguyên Unhandled Exceptions/Crash để Atheris bắt lỗi.
  * Đảm bảo tính cô lập và giải phóng tài nguyên: Sử dụng Context Manager và khối `finally` xóa sạch tệp tạm sau mỗi lần lặp.
* **Soạn thảo Hướng dẫn Thực thi Phần F (`tests/fuzzing/README.md`):**
  * Cung cấp cú pháp chạy Fuzzing trực tiếp trong container `webserver`.
  * Bảng giải thích chi tiết các tham số Fuzzer: `-max_len=30720`, `-runs`, `-max_total_time`, `-workers`.

### 2.3. Thành viên C – Phan Thành Huy (Corpus & Test Design)
* **Xây dựng Bộ dữ liệu mầm (Seed Corpus) chuẩn:**
  * Thu thập và chuẩn hóa **8 tệp seed** từ fixture nội bộ của hệ thống (kích thước đều < 30KB):
    * `seed-01-simple.pdf` (22.9 KB), `seed-02-even-page.pdf` (3.3 KB), `seed-03-rtl.pdf` (11.9 KB)
    * `seed-04-simple.png` (7.9 KB), `seed-05-noalpha.png` (6.4 KB), `seed-06-mail-first.pdf` (6.7 KB)
    * `seed-07-mail-sample.png` (7.0 KB), `seed-08-no-dpi.png` (6.9 KB)
  * Lưu trữ đồng bộ tại thư mục `tests/fuzzing/corpus/`.
* **Soạn thảo Phần E (`docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md`):**
  * Thiết kế **Test Model**: Phân tích không gian đầu vào (Input Space), điều kiện tiên quyết (Preconditions).
  * Định nghĩa **6 Test Invariants cốt lõi (INV-01 đến INV-06)** để giám sát hành vi của Parser khi tiếp nhận payload dị dạng (bảo đảm trả về đúng kiểu dữ liệu, ảnh WebP hợp lệ, không rò rỉ tệp tạm).

### 2.4. Thành viên D – Dương Văn Minh (Scrum Master & QA Manager)
* **Điều hành Quy trình Scrum:**
  * Duy trì các cuộc họp Daily Standup ngắn hàng ngày qua Discord/Zalo; Giám sát tiến độ chuyển trạng thái các thẻ bài trên Trello board từ *To Do* $\rightarrow$ *Doing* $\rightarrow$ *Done*.
* **Nghiên cứu & Soạn thảo Phần D (`docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md`):**
  * Tổng hợp cơ sở lý thuyết Grey-box Coverage-guided Fuzzing; Phân tích lý do áp dụng cho bộ parser của Paperless-ngx.
  * Phân định ranh giới kiểm thử: **In-Scope** (Xử lý chuỗi byte vào `TextDocumentParser`, tạo thumbnail qua Pillow, dọn dẹp file tạm) vs **Out-of-Scope** (Mạng, API Gateway, Celery, Database).
  * Thiết lập bảng tiêu chí Pass/Fail và nhận diện rủi ro hệ thống (rủi ro cạn kiệt CPU/RAM do vòng lặp vô tận hoặc tệp giải nén khổng lồ).
* **Rà soát & Đóng gói Tài liệu:** Kiểm tra tính nhất quán giữa các tài liệu Phần A, B, C, D, E và hướng dẫn Phần F.

---

## 📈 3. BẢNG TỔNG HỢP TIẾN ĐỘ SẢN PHẨM (ARTIFACTS CHECKLIST)

| STT | Hạng mục Sản phẩm / Tài liệu | File tương ứng | Phụ trách | Tình trạng |
| :---: | :--- | :--- | :---: | :---: |
| 1 | **Phần A:** Tổng quan Hệ thống DMS & V-Model | `docs/01_Phan_A_Tong_Quan_He_Thong.md` | TV A | ✅ **100% Hoàn thành** |
| 2 | **Phần B:** Kiến trúc Container, CFG & McCabe | `docs/02_Phan_B_Kien_Truc_He_Thong.md` | TV A | ✅ **100% Hoàn thành** |
| 3 | **Phần C:** Cài đặt Docker & Bằng chứng 3 Luồng | `docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md` | TV A | ✅ **100% Hoàn thành** |
| 4 | **Phần D:** Cơ sở Lý thuyết, Scope, Invariant | `docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md` | TV D | ✅ **100% Hoàn thành** |
| 5 | **Phần E:** Thiết kế Test Model & Seed Corpus | `docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md` | TV C | ✅ **100% Hoàn thành** |
| 6 | **Phần F:** Hướng dẫn Lệnh Chạy Fuzzing Tự động | `tests/fuzzing/README.md` | TV B | ✅ **100% Hoàn thành** |
| 7 | **Fuzz Target Code:** Mã nguồn kiểm thử Atheris | `tests/fuzzing/fuzz_parser.py` | TV B | ✅ **100% Hoàn thành** |
| 8 | **Seed Corpus:** Tập 8 file mầm chuẩn hóa | `tests/fuzzing/corpus/*` | TV C | ✅ **100% Hoàn thành** |
| 9 | **Cấu hình Hạ tầng:** Docker Compose & Env | `docker-compose.yml`, `docker/` | TV A | ✅ **100% Hoàn thành** |
| 10 | **Tài liệu Tái lập & Khung Master:** | `docs/07_Phan_H...`, `docs/Khung_Bao_Cao...` | TV A | ✅ **100% Hoàn thành** |

👉 **ĐÁNH GIÁ CHUNG SPRINT 1:** Hoàn thành **100% mục tiêu Sprint Backlog đúng tiến độ**, không có nợ công việc (Zero Backlog Debt).

---

## 🚀 4. KẾ HOẠCH HÀNH ĐỘNG SPRINT 2 (NGÀY 8 – NGÀY 14)
* **Mục tiêu Sprint 2 (Sprint Goal):** Thực thi chiến dịch Fuzzing diện rộng (Overnight Run), thu thập chỉ số metrics và code coverage, cô lập và rút gọn Minimized Crash Inputs, thực hiện Phân tích Nguyên nhân Gốc rễ (RCA), đóng gói Báo cáo Master hoàn chỉnh (A–H) và Slide thuyết trình.
* **Phân công công việc Sprint 2:**
  * **Ngày 8 – 9:** TV B & TV D giám sát chạy Fuzzing qua đêm; TV C thu thập log, đo lường Code Coverage bằng `coverage.py` hoặc chỉ số của Atheris.
  * **Ngày 10 – 11:** TV B & TV C trích xuất tệp gây sập, chạy tính năng testcase minimization lưu vào `tests/fuzzing/minimized_inputs/`; TV B cùng TV D phân tích nguyên nhân gốc rễ (RCA) và soạn thảo **Phần G** (`docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md`).
  * **Ngày 12 – 13:** TV A hoàn thiện kiểm tra tái lập độc lập trên máy sạch (**Phần H**); TV D tổng hợp Báo cáo Master PDF; Toàn nhóm thiết kế Slide bảo vệ đề tài.
  * **Ngày 14:** Họp Sprint Review & Retrospective, nộp toàn bộ sản phẩm lên Git và bảo vệ trước Hội đồng.

---

## 🏆 KẾT LUẬN
Nhóm 10 đã thiết lập một nền tảng vững chắc từ kiến trúc phần mềm, môi trường triển khai thực tế đến bộ khung Fuzz Testing tự động. Mọi thành viên đều phối hợp nhịp nhàng, tuân thủ nghiêm ngặt tiến trình Agile Scrum và sẵn sàng bước vào giai đoạn thử nghiệm chuyên sâu ở Sprint 2.
