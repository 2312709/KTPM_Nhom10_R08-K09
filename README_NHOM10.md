# 📋 DỰ ÁN KIỂM THỬ PAPERLESS-NGX (R08) × FUZZ TESTING (K09)
**Khoa Công nghệ Thông tin – Trường Đại học Đà Lạt**  
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm  
**Nhóm thực hiện:** Nhóm 10 | **Nhánh làm việc:** `nhom10-qa-fuzzing`  

> 🔔 **Đây là thư mục gốc duy nhất (Root SUT) của toàn bộ dự án kiểm thử.**  
> Tất cả tài liệu báo cáo, mã kiểm thử, cấu hình Docker và corpus đều nằm trong thư mục này.

---

## 🎯 1. Thông tin Phiên bản Đóng gói (Version Pinning)

| Thuộc tính | Giá trị Cố định (Pinned) |
| :--- | :--- |
| **Upstream Repository** | `https://github.com/paperless-ngx/paperless-ngx.git` |
| **Release Tag** | `v2.12.1` |
| **Commit SHA (Tag)** | `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb` |
| **Commit SHA (Nhánh Nhóm)** | `68858b8bf` (nhánh `nhom10-qa-fuzzing`) |
| **Docker Image** | `ghcr.io/paperless-ngx/paperless-ngx:2.12.1` |
| **Python** | `3.11+` |
| **Fuzz Engine** | `atheris==2.3.0` (dựa trên LLVM libFuzzer) |

---

## 📁 2. Cấu trúc Thư mục Dự án

```text
paperless-ngx/                              ← Thư mục gốc dự án (Root SUT)
│
├── docs/                                   ← Báo cáo chuyên môn (Phần A → H)
│   ├── 01_Phan_A_Tong_Quan_He_Thong.md    ← [Thành viên A] Tổng quan, V-Model, Use Cases
│   ├── 02_Phan_B_Kien_Truc_He_Thong.md    ← [Thành viên A] Kiến trúc, CFG, McCabe, Data Flow
│   ├── 03_Phan_C_Huong_Dan_Cai_Dat_Demo.md ← [Thành viên A] Cài đặt, Demo, 4 loại kiểm thử
│   ├── 04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md ← [Thành viên D] Lý thuyết Fuzzing & Scope
│   ├── 05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md ← [Thành viên C] Thiết kế Fuzz Target
│   ├── 06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md ← [Thành viên D/B] Kết quả & RCA
│   └── 07_Phan_H_Huong_Dan_Reproduce.md   ← [Thành viên A] Tái lập & Hồi quy
│
├── tests/
│   └── fuzzing/                            ← Mã kiểm thử Fuzzing tự động
│       ├── corpus/                         ← Bộ Seed Corpus (sample_simple.pdf, ...)
│       ├── crashes/                        ← Tệp nhị phân gây crash
│       ├── minimized_inputs/               ← Tệp crash đã rút gọn tối giản
│       ├── fuzz_parser.py                  ← Fuzz Target Harness (Atheris)
│       └── README.md                       ← Hướng dẫn chạy Fuzzing (Phần F)
│
├── src/                                    ← Mã nguồn Django backend (SUT)
├── src-ui/                                 ← Mã nguồn Angular frontend
├── docker/                                 ← Docker build configs
├── docker-compose.yml                      ← [Thành viên A] Cấu hình môi trường chuẩn
├── .env.example                            ← [Thành viên A] Mẫu biến môi trường
├── .env                                    ← File môi trường thực thi (không commit)
├── .gitignore                              ← [Thành viên A] Loại trừ file rác
└── README_NHOM10.md                        ← File này - Hướng dẫn chính của Nhóm 10
```

---

## 🚀 3. Khởi động Nhanh (Quick Start)

### Bước 1: Chuẩn bị môi trường
```bash
# Yêu cầu: Git, Docker Engine 24.0+, Docker Compose v2.20+

# Clone repo (nếu chưa có)
git clone https://github.com/KTPM-Nhom10/paperless-ngx-fuzzing.git
cd paperless-ngx-fuzzing/paperless-ngx

# Kiểm tra đang ở đúng nhánh
git checkout nhom10-qa-fuzzing
git log --oneline -3
```

### Bước 2: Thiết lập môi trường và khởi chạy
```bash
# Tạo file .env từ mẫu (nếu chưa có)
cp .env.example .env

# Tạo thư mục dữ liệu runtime cần thiết
mkdir -p data media consume export

# Phân quyền (Linux/macOS)
chmod -R 777 data media consume export

# Khởi động toàn bộ stack Docker
docker compose up -d
```

### Bước 3: Kiểm tra và truy cập
```bash
# Kiểm tra trạng thái container (đảm bảo cả 3 đều Up)
docker compose ps

# Tạo tài khoản quản trị viên lần đầu
docker compose exec webserver python3 manage.py createsuperuser

# Truy cập: http://localhost:8000
```

---

## 🔬 4. Chạy Kiểm thử Fuzzing

### Chiến dịch Fuzzing tự động (Overnight Run)
```bash
# Chạy với bộ Seed Corpus, giới hạn 30 phút
docker compose exec webserver python3 \
  /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  /usr/src/paperless/tests/fuzzing/corpus/ \
  -max_total_time=1800 \
  -timeout=10 \
  -artifact_prefix=/usr/src/paperless/tests/fuzzing/crashes/
```

### Tái hiện lỗi Crash đã phát hiện (Reproduce DEF-01)
```bash
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
```

### Chạy bộ kiểm thử hồi quy (Regression Tests)
```bash
docker compose exec webserver python3 -m unittest discover \
  -s /usr/src/paperless/tests -p "test_parsers*.py"
```

---

## 📊 5. Bản đồ Tài liệu Báo cáo

| Phần | File | Người phụ trách | Nội dung chính |
| :---: | :--- | :--- | :--- |
| **A** | [`docs/01_Phan_A_Tong_Quan_He_Thong.md`](docs/01_Phan_A_Tong_Quan_He_Thong.md) | Thành viên A | Tổng quan, V-Model, Error→Fault→Failure, Actors, Use Cases |
| **B** | [`docs/02_Phan_B_Kien_Truc_He_Thong.md`](docs/02_Phan_B_Kien_Truc_He_Thong.md) | Thành viên A | C4 Container Diagram, CFG, Cyclomatic Complexity, 3 Data Flows |
| **C** | [`docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md`](docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md) | Thành viên A | Cài đặt step-by-step, 4 loại kiểm thử hệ thống (Lab 5) |
| **D** | [`docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md`](docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md) | Thành viên D | Lý thuyết Fuzzing, phạm vi, rủi ro, tiêu chí Pass/Fail |
| **E** | [`docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md`](docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md) | Thành viên C | Thiết kế Test Model, cấu trúc Fuzz Target, Seed Corpus |
| **F** | [`tests/fuzzing/README.md`](tests/fuzzing/README.md) | Thành viên B | Hướng dẫn chạy Atheris, các tham số Fuzzer |
| **G** | [`docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md`](docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md) | Thành viên D/B | Metrics, Defect Summary, Root Cause Analysis |
| **H** | [`docs/07_Phan_H_Huong_Dan_Reproduce.md`](docs/07_Phan_H_Huong_Dan_Reproduce.md) | Thành viên A | Tái lập môi trường, Truy vết lỗi, Regression Suite |

---

## 🐛 6. Tóm tắt Lỗi Phát hiện (Defect Summary)

| Mã Defect | Loại Lỗi | File gây crash | Mức độ |
| :--- | :--- | :--- | :--- |
| **DEF-01** | `Unhandled PdfError` - XRef table hỏng | `crashes/crash_sample_01.bin` (minimized) | 🔴 High |
| **DEF-02** | `Decompression Bomb / Timeout` - Image 65535×65535 | `crashes/crash_sample_02.bin` | 🟡 Medium |

> Chi tiết phân tích RCA và đề xuất sửa lỗi tại: [`docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md`](docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md)

---

## 👥 7. Phân công Thành viên

| Thành viên | Vai trò | Trách nhiệm chính |
| :--- | :--- | :--- |
| **Thành viên A** | System Architect & Packager | Dựng môi trường Docker, viết Phần A/B/C/H, đóng gói & deploy |
| **Thành viên B** | Fuzz Coder & RCA Analyst | Viết `fuzz_parser.py`, phân tích crash, viết Phần F |
| **Thành viên C** | Corpus & Test Designer | Xây dựng Seed Corpus, thiết kế Fuzz Target (Phần E) |
| **Thành viên D** | Scrum Master & QA Manager | Quản lý tiến độ, viết Phần D/G, tổng hợp báo cáo |

---

*📌 Dự án được thiết kế và đóng gói bởi **Thành viên A** – Nhóm 10 KTPM (R08-K09) – Trường Đại học Đà Lạt.*
