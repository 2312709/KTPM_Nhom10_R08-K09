# DỰ ÁN KIỂM THỬ NÂNG CAO PAPERLESS-NGX (R08) BẰNG FUZZ TESTING (K09)
**Khoa Công nghệ Thông tin – Trường Đại học Đà Lạt**  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** `[R08] paperless-ngx/paperless-ngx` × `[K09] Fuzz Testing`  

---

## 1. Thông tin Đóng gói & Khóa Cứng Phiên bản (Pinned Release)
- **Hệ thống mục tiêu (Target SUT):** Mã nguồn gốc trong thư mục [`./paperless-ngx/`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/) (Upstream: [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx.git)).
- **Mã nguồn hạt nhân thực thi:** Mã nguồn trong folder `paperless-ngx/` được ánh xạ (Bind Mount) trực tiếp vào Docker Container (`./paperless-ngx/src:/usr/src/paperless/src`).
- **Thẻ phát hành cố định (Pinned Tag):** `v2.12.1` (Commit SHA: `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb`).
- **Mã Commit SHA nhánh làm việc cục bộ:** `138160cbda97796ffbc8c7048139c728210c020d` (trong folder `paperless-ngx`).
- **Hình ảnh Docker Base:** `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`.
- **Bảng quản lý công việc nhóm:** [Trello Board / Jira Scrum Dashboard](https://trello.com/b/ktpm-nhom10-paperless-fuzzing).

---

## 2. Bảng Phân Công Nhiệm Vụ 4 Thành Viên (QA Team Agile Roles)

| Thành viên | Vai trò đảm nhiệm | Phạm vi trách nhiệm chính trong 2 Sprint | Sản phẩm bàn giao (Deliverables) |
| :---: | :--- | :--- | :--- |
| **Thành viên A** | **System Architect & Packager** | Dựng Docker Compose, thiết kế kiến trúc hệ thống, tài liệu hóa Phần A, B, C, H; đóng gói tái lập môi trường. | `docs/01_Phan_A...`, `02_Phan_B...`, `03_Phan_C...`, `07_Phan_H...`, `docker-compose.yml`, `.env.example`. |
| **Thành viên B** | **Fuzz Coder & RCA Analyst** | Nghiên cứu thư viện Atheris/libFuzzer, lập trình Fuzz Target `fuzz_parser.py`, giám sát chạy Fuzzing, phân tích RCA. | `tests/fuzzing/fuzz_parser.py`, `tests/fuzzing/README.md` (Phần F), phân tích lỗi tại Phần G. |
| **Thành viên C** | **Corpus & Test Design / Collector** | Thu thập và chuẩn hóa Seed Corpus (<30KB), thiết kế Test Model, trích xuất Minimized Inputs khi có crash. | `docs/05_Phan_E...`, thư mục `corpus/`, `minimized_inputs/`, đo lường Code Coverage. |
| **Thành viên D** | **Scrum Master & QA Manager** | Điều phối tiến độ Scrum/Trello, viết Phần D, Phần G, tổng hợp Báo cáo Master PDF, Slide thuyết trình. | `docs/04_Phan_D...`, `docs/06_Phan_G...`, `Slide_Thuyet_Trinh.pptx`, `Peer_Evaluation.xlsx`. |

---

## 3. Bảng Ánh Xạ Toàn Diện với Khung Đào Tạo Môn Học (Curriculum Alignment Matrix)

Toàn bộ hệ thống tài liệu và sản phẩm thực thi của nhóm được xây dựng bám sát 100% nội dung lý thuyết và bài tập thực hành từ 10 tài liệu bài giảng/lab của ThS. Nguyễn Thế Lâm:

| STT | Tài liệu Học tập của Môn học | Nội dung cốt lõi áp dụng vào Dự án Paperless-ngx | Vị trí thể hiện trong Dự án |
| :---: | :--- | :--- | :--- |
| **1** | **Hướng dẫn Đề tài Môn học** (`huong-dan-thuc-hien-de-tai.pdf`) | Chuẩn hóa cấu trúc báo cáo 8 phần (Phần A đến H); lựa chọn tổ hợp `[R08] x [K09]`; thiết lập quy trình quản lý dự án Agile/Scrum. | Cấu trúc thư mục `docs/`, `tests/`, và Master Report. |
| **2** | **Kế hoạch Triển khai Dự án** (`Ke_Hoach_Trien_Khai_Du_An.pdf`) | Phân chia tiến độ 2 Sprint (Sprint 1: Môi trường & Thiết kế; Sprint 2: Fuzzing & Đóng gói); phân vai 4 thành viên A, B, C, D rõ ràng. | Phân công công việc, lịch trình Day-by-Day và Scrum Ceremonies. |
| **3** | **Chương 1: Giới thiệu KTPM** (`Chuong_1_Gioi_Thieu_KTPM.pdf`) | Định nghĩa Myers & IEEE về testing; chuỗi chi phí sửa lỗi tăng vọt theo thời gian ($1\times \rightarrow 100\times$); tư duy và phẩm chất của Tester. | [docs/01_Phan_A...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/01_Phan_A_Tong_Quan_He_Thong.md) |
| **4** | **Bài Thực hành 1: Giới thiệu KTPM** (`Bai_Thuc_Hanh_1_Gioi_Thieu_KTPM.pdf`) | Phân biệt Error - Fault - Failure; Xác minh (Verification) vs Thẩm định (Validation); 4 cấp độ kiểm thử theo V-Model; Kiểm thử tĩnh vs động. | [docs/01_Phan_A...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/01_Phan_A_Tong_Quan_He_Thong.md) & [docs/07_Phan_H...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/07_Phan_H_Huong_Dan_Reproduce.md) |
| **5** | **Chương 2: Kiểm thử Hộp đen** (`Chuong_2_Kiem_Thu_Hop_Den.pdf`) | Phân vùng tương đương (Equivalence Partitioning); Phân tích giá trị biên (BVA); Bảng quyết định (Decision Table); Pairwise Testing (Mảng trực giao & Allpairs); Đoán lỗi (Error Guessing). | [docs/05_Phan_E...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md) & Thiết kế Seed Corpus |
| **6** | **Bài Thực hành 2: Kiểm thử Động & Truy vết Lỗi** (`Bai_Thuc_Hanh_2_Kiem_Thu_Dong_Truy_Vet_Loi.pdf`) | Lập trình Dynamic Test Script; Bảng truy vết căn nguyên (Failure $\rightarrow$ Error $\rightarrow$ Fault); Sử dụng Debugger/Breakpoint; Lỗi ranh giới biên. | [docs/07_Phan_H...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/07_Phan_H_Huong_Dan_Reproduce.md) (Mục 4) |
| **7** | **Bài Thực hành 3: Kiểm thử Hộp đen** (`Bai_Thuc_Hanh_3_Kiem_Thu_Hop_Den.pdf`) | Áp dụng BVA & Bảng quyết định rút gọn (ký hiệu `-`); Thiết kế bộ kiểm thử hồi quy (Regression Test Suite 5 ca); Đoán lỗi tràn số và lỗi thứ tự logic. | [docs/07_Phan_H...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/07_Phan_H_Huong_Dan_Reproduce.md) (Mục 5) |
| **8** | **Chương 3: Kiểm thử Hộp trắng** (`Chuong_3_Kiem_Thu_Hop_Trang.pdf`) | Vẽ đồ thị dòng (Control Flow Graph); Tính toán Cyclomatic Complexity McCabe: $V(G) = E - N + 2 = P + 1 = \text{Regions}$; Tiêu chuẩn bao phủ dòng lệnh, nhánh, điều kiện, đa điều kiện; Kiểm thử vòng lặp; Phân tích bùng nổ đường đi $2^{32}$. | [docs/02_Phan_B...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/02_Phan_B_Kien_Truc_He_Thong.md) (Mục 3) |
| **9** | **Bài Thực hành 3: Kiểm thử Hộp trắng** (`Bai_Thuc_Hanh_3_Kiem_Thu_Hop_Trang.pdf`) | Phân tích Basis Path; So sánh bao phủ nhánh vs lỗi sai toán tử logic (Logic Mutant); Phân tích đường đi không thể thực thi (Infeasible Path); Kiểm thử vòng lặp các ca $0, 1, 2, m, n-1, n, n+1$. | [docs/02_Phan_B...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/02_Phan_B_Kien_Truc_He_Thong.md) & [docs/04_Phan_D...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md) |
| **10** | **Bài Thực hành 5: Kiểm thử Hệ thống API** (`Bai_Thuc_Hanh_5_Kiem_Thu_He_Thong.pdf`) | Lập trình tự động bằng Python `unittest`, `requests`, `threading`: (1) Kiểm thử chức năng toàn diện (Full User Workflow), (2) Kiểm thử chịu tải (50 concurrent threads), (3) Kiểm thử hồi phục (Crash simulation), (4) Kiểm thử an toàn (Auth token validation). | [docs/03_Phan_C...](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md) (Mục 5) |

---

## 4. Bản đồ Tài liệu Báo cáo Tổng kết (Cấu trúc A - H)

Toàn bộ báo cáo chuyên môn của nhóm được lưu trữ trong thư mục [`docs/`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/):

- 📄 [**docs/01_Phan_A_Tong_Quan_He_Thong.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/01_Phan_A_Tong_Quan_He_Thong.md): Mục tiêu hệ thống, V-Model, Verification/Validation, Error-Fault-Failure, Actors, Use Cases ma trận, cấu trúc thư mục codebase, công nghệ hạt nhân và luồng dữ liệu tổng quan.
- 📄 [**docs/02_Phan_B_Kien_Truc_He_Thong.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/02_Phan_B_Kien_Truc_He_Thong.md): Sơ đồ C4 Container Diagram, phân tích sâu 5 module kiểm thử, Đồ thị dòng CFG & Cyclomatic Complexity McCabe cho Parser, Kiểm thử vòng lặp, chi tiết 3 luồng dữ liệu cốt lõi (Ingestion & OCR, Full-text Search, Auth API).
- 📄 [**docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md): Hướng dẫn cài đặt từng bước, tài liệu hóa cấu hình Docker Compose, bằng chứng 3 luồng cốt lõi và **4 loại hình kiểm thử hệ thống theo chuẩn Bài thực hành 5** (Chức năng, Chịu tải 50 luồng, Hồi phục sau crash, An toàn API).
- 📄 [**docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md): Cơ sở lý thuyết Fuzzing, lý do chọn phạm vi (Scope), các giả định, rủi ro và tiêu chí Pass/Fail.
- 📄 [**docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md): Thiết kế kịch bản Fuzz Target, cấu trúc đầu vào và bộ Seed Corpus ban đầu (kết hợp phân vùng tương đương & BVA).
- 📄 [**tests/fuzzing/README.md (Phần F)**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/tests/fuzzing/README.md): Hướng dẫn lệnh chạy mã nguồn Fuzz Target tự động và cài đặt môi trường Atheris.
- 📄 [**docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md): Chỉ số thực thi (Metrics), danh sách lỗi phát hiện, phân tích nguyên nhân gốc rễ (Root Cause Analysis - RCA).
- 📄 [**docs/07_Phan_H_Huong_Dan_Reproduce.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/docs/07_Phan_H_Huong_Dan_Reproduce.md): Khóa cứng phiên bản, quy trình tái lập (Reproduce) trên máy sạch, Bảng truy vết căn nguyên (Failure $\rightarrow$ Error $\rightarrow$ Fault) và Bộ kiểm thử hồi quy (Regression Test Suite).

---

## 5. Hướng dẫn Khởi động Nhanh (Quick Start)

```bash
# 1. Sao chép file cấu hình môi trường
cp .env.example .env

# 2. Khởi chạy toàn bộ hệ thống Paperless-ngx bằng Docker Compose
docker compose up -d

# 3. Kiểm tra trạng thái các container
docker compose ps

# 4. Tạo tài khoản Quản trị viên (Superuser)
docker compose exec webserver python3 manage.py createsuperuser

# 5. Truy cập giao diện Web Dashboard
# Mở trình duyệt: http://localhost:8000
```

---

## 6. Hướng dẫn Tái hiện Kiểm thử Fuzzing (Reproduce Fuzz Testing)

```bash
# Chạy Fuzz Harness kiểm tra với bộ Seed Corpus
docker exec -it -e PYTHONPATH=/usr/src/paperless/src -e PAPERLESS_SECRET_KEY=dev_secret_key_for_testing_nhom10 paperless_fuzz_runner python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/

# Tái hiện lỗi sập cụ thể với tệp gây lỗi tối giản (Minimized Crash Input)
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
```

---
*Dự án được xây dựng và đóng gói bởi Thành viên A (System Architect & Packager) – Nhóm 10 KTPM.*
