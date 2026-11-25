# DỰ ÁN KIỂM THỬ NÂNG CAO PAPERLESS-NGX (R08) BẰNG FUZZ TESTING (K09)
**Khoa Công nghệ Thông tin – Trường Đại học Đà Lạt**  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** `[R08] paperless-ngx/paperless-ngx` × `[K09] Fuzz Testing`  

> 📁 **LƯU Ý:** Repository hiện tại là thư mục gốc duy nhất của mã nguồn, cấu hình, test và tài liệu đề tài.

---

## 1. Thông tin Đóng gói & Thư mục Nguồn Gốc (Root SUT)
- **Thư mục mã nguồn gốc của Dự án:** `./`
- **Commit đang được tài liệu hóa:** `ca63c4b19`
- **Upstream Repository:** [https://github.com/paperless-ngx/paperless-ngx.git](https://github.com/paperless-ngx/paperless-ngx.git)
- **Thẻ phát hành cố định (Pinned Tag):** `v2.12.1` (Commit SHA: `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb`)
- **Hình ảnh Docker Base:** `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`
- **File Docker Compose khởi chạy:** [`./docker-compose.yml`](docker-compose.yml)

---

## 2. Bản đồ Tài liệu Báo cáo Tổng kết (Cấu trúc A - H trong `docs/`)

Toàn bộ tài liệu của đề tài được lưu trữ tại [`docs/`](docs/):

- 📄 [**docs/01_Phan_A_Tong_Quan_He_Thong.md**](docs/01_Phan_A_Tong_Quan_He_Thong.md): Mục tiêu hệ thống, V-Model, Verification/Validation, Actors, Use Cases, cấu trúc codebase và luồng dữ liệu.
- 📄 [**docs/02_Phan_B_Kien_Truc_He_Thong.md**](docs/02_Phan_B_Kien_Truc_He_Thong.md): Kiến trúc C4, module kiểm thử, CFG/McCabe, ba pivot target và các luồng dữ liệu cốt lõi.
- 📄 [**docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md**](docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md): Cài đặt, Docker Compose, demo nghiệp vụ và hướng dẫn chạy fuzz target.
- 📄 [**docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md**](docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md): Cơ sở lý thuyết, phạm vi, giả định, rủi ro và tiêu chí Pass/Fail.
- 📄 [**docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md**](docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md): Thiết kế bốn fuzz target, input model, corpus và dictionaries.
- 📄 [**tests/fuzzing/README.md (Phần F)**](tests/fuzzing/README.md): Hướng dẫn lệnh chạy bốn fuzz target, dictionary và môi trường Atheris.
- 📄 [**docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md**](docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md): Metrics, coverage, pivot targets, crash/RCA và giới hạn kết luận.
- 📄 [**docs/07_Phan_H_Huong_Dan_Reproduce.md**](docs/07_Phan_H_Huong_Dan_Reproduce.md): Pinning, tái lập, truy vết và bộ kiểm thử hồi quy hiện hành.

---

## 3. Hướng dẫn Khởi động Nhanh từ thư mục gốc repository

```bash
# Khởi chạy toàn bộ hệ thống bằng Docker Compose
docker compose up -d

# Kiểm tra trạng thái các container
docker compose ps

# Tạo tài khoản Quản trị viên (Superuser)
docker compose exec webserver python3 manage.py createsuperuser

# Truy cập giao diện Web Dashboard tại: http://localhost:8000
```

---

## 4. Hướng dẫn Chạy Kiểm thử Fuzzing Tự động

```bash
# Parser target với bộ Seed Corpus
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/

# Hồi quy của nhóm
python -m pytest -c /dev/null -o addopts="" tests/fuzzing/test_regression.py -q
```

Ba pivot target và dictionary được mô tả tại [`tests/fuzzing/README.md`](tests/fuzzing/README.md). Lần chạy kiểm tra hiện tại: 3 passed, 1 failed do lỗi tương thích constructor ở ca artifact cũ; chưa kết luận bộ hồi quy 100% pass.

---
*Dự án được xây dựng và đóng gói bởi Thành viên A (System Architect & Packager) – Nhóm 10 KTPM.*
