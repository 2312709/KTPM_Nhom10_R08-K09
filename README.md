# DỰ ÁN KIỂM THỬ NÂNG CAO PAPERLESS-NGX (R08) BẰNG FUZZ TESTING (K09)
**Khoa Công nghệ Thông tin – Trường Đại học Đà Lạt**  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** `[R08] paperless-ngx/paperless-ngx` × `[K09] Fuzz Testing`  

> 📁 **LƯU Ý:** Toàn bộ mã nguồn, cấu hình môi trường, kịch bản kiểm thử và tài liệu báo cáo chuyên môn của đề tài đã được tổ chức tập trung duy nhất tại thư mục:  
> 👉 [**./paperless-ngx/**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/)

---

## 1. Thông tin Đóng gói & Thư mục Nguồn Gốc (Root SUT)
- **Thư mục mã nguồn gốc của Dự án:** [`./paperless-ngx/`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/)
- **Nhánh làm việc Git chính:** `nhom10-qa-fuzzing` (Commit: `2c6a9ab77`)
- **Upstream Repository:** [https://github.com/paperless-ngx/paperless-ngx.git](https://github.com/paperless-ngx/paperless-ngx.git)
- **Thẻ phát hành cố định (Pinned Tag):** `v2.12.1` (Commit SHA: `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb`)
- **Hình ảnh Docker Base:** `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`
- **File Docker Compose khởi chạy:** [`./paperless-ngx/docker-compose.yml`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docker-compose.yml)

---

## 2. Bản đồ Tài liệu Báo cáo Tổng kết (Cấu trúc A - H bên trong `paperless-ngx/docs/`)

Toàn bộ 8 phần tài liệu của đề tài được lưu trữ tại [`paperless-ngx/docs/`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/):

- 📄 [**paperless-ngx/docs/01_Phan_A_Tong_Quan_He_Thong.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/01_Phan_A_Tong_Quan_He_Thong.md): Mục tiêu hệ thống, V-Model, Verification/Validation, Error-Fault-Failure, Actors, Use Cases ma trận, cấu trúc thư mục codebase, công nghệ hạt nhân và luồng dữ liệu tổng quan.
- 📄 [**paperless-ngx/docs/02_Phan_B_Kien_Truc_He_Thong.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/02_Phan_B_Kien_Truc_He_Thong.md): Sơ đồ C4 Container Diagram, phân tích sâu 5 module kiểm thử, Đồ thị dòng CFG & Cyclomatic Complexity McCabe cho Parser, Kiểm thử vòng lặp, chi tiết 3 luồng dữ liệu cốt lõi (Ingestion & OCR, Full-text Search, Auth API).
- 📄 [**paperless-ngx/docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md): Hướng dẫn cài đặt từng bước, tài liệu hóa cấu hình Docker Compose, bằng chứng 3 luồng cốt lõi và 4 loại hình kiểm thử hệ thống theo chuẩn Bài thực hành 5 (Chức năng, Chịu tải 50 luồng, Hồi phục sau crash, An toàn API).
- 📄 [**paperless-ngx/docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md): Cơ sở lý thuyết Fuzzing, lý do chọn phạm vi (Scope), các giả định, rủi ro và tiêu chí Pass/Fail.
- 📄 [**paperless-ngx/docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md): Thiết kế kịch bản Fuzz Target, cấu trúc đầu vào và bộ Seed Corpus ban đầu (kết hợp phân vùng tương đương & BVA).
- 📄 [**paperless-ngx/tests/fuzzing/README.md (Phần F)**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/tests/fuzzing/README.md): Hướng dẫn lệnh chạy mã nguồn Fuzz Target tự động và cài đặt môi trường Atheris.
- 📄 [**paperless-ngx/docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md): Chỉ số thực thi (Metrics), danh sách lỗi phát hiện, phân tích nguyên nhân gốc rễ (Root Cause Analysis - RCA).
- 📄 [**paperless-ngx/docs/07_Phan_H_Huong_Dan_Reproduce.md**](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/docs/07_Phan_H_Huong_Dan_Reproduce.md): Khóa cứng phiên bản, quy trình tái lập (Reproduce) trên máy sạch, Bảng truy vết căn nguyên (Failure $\rightarrow$ Error $\rightarrow$ Fault) và Bộ kiểm thử hồi quy (Regression Test Suite).

---

## 3. Hướng dẫn Khởi động Nhanh từ Thư mục Gốc `paperless-ngx/`

```bash
# 1. Di chuyển vào thư mục gốc của dự án
cd paperless-ngx

# 2. Khởi chạy toàn bộ hệ thống bằng Docker Compose
docker compose up -d

# 3. Kiểm tra trạng thái các container
docker compose ps

# 4. Tạo tài khoản Quản trị viên (Superuser)
docker compose exec webserver python3 manage.py createsuperuser

# 5. Truy cập giao diện Web Dashboard tại: http://localhost:8000
```

---

## 4. Hướng dẫn Chạy Kiểm thử Fuzzing Tự động

```bash
# Di chuyển vào thư mục dự án
cd paperless-ngx

# Chạy Fuzz Harness với bộ Seed Corpus
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/

# Tái hiện lỗi sập cụ thể với tệp gây lỗi tối giản (Minimized Crash Input)
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
```

---
*Dự án được xây dựng và đóng gói bởi Thành viên A (System Architect & Packager) – Nhóm 10 KTPM.*
