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
| **Commit SHA (Nhánh Nhóm)** | `ca63c4b19` (nhánh `main`, cập nhật 25/11/2026) |
| **Docker Image** | `ghcr.io/paperless-ngx/paperless-ngx:2.12.1` |
| **Python** | `3.11+` |
| **Fuzz Engine** | `atheris==2.3.0` (dựa trên LLVM libFuzzer) |

---

## 📁 2. Cấu trúc Thư mục Dự án

```text
paperless-ngx/                              ← Thư mục gốc dự án (Root SUT)
│
├── docs/                                   ← Báo cáo chuyên môn (Phần A → H)
│   ├── 01_Phan_A_Tong_Quan_He_Thong.md    ← [Thành viên A] Tổng quan, V-Model, Use Cases & Ảnh nghiệp vụ
│   ├── 02_Phan_B_Kien_Truc_He_Thong.md    ← [Thành viên A] Kiến trúc, CFG, McCabe, Data Flow
│   ├── 03_Phan_C_Huong_Dan_Cai_Dat_Demo.md ← [Thành viên A] Cài đặt, Demo, 4 loại kiểm thử & Ảnh minh chứng
│   ├── 07_Phan_H_Huong_Dan_Reproduce.md   ← [Thành viên A - Sprint 2] Hướng dẫn Tái lập Môi trường, Truy vết & Hồi quy
│   ├── Dan_Y_Slide_Thuyet_Trinh.md        ← [Thành viên A - Sprint 2] Khung dàn ý 15 slide thuyết trình
│   ├── Khung_Bao_Cao_Tong_Ket_Master.md   ← [Thành viên A - Sprint 2] Khung cấu trúc Báo cáo Master
│   │
│   ├── 04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md ← [Thành viên D] Cơ sở lý thuyết Fuzzing & Scope
│   ├── 05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md ← [Thành viên C] Thiết kế Test Model & Seed Corpus
│   └── 06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md ← [Thành viên D & B - Sprint 2] Kết quả Fuzzing & RCA
│
├── tests/
│   └── fuzzing/                            ← Mã kiểm thử Fuzzing tự động
│       ├── fuzz_parser.py                  ← Parser text target
│       ├── fuzz_matching.py                ← Pivot target: matching engine
│       ├── fuzz_serializers.py             ← Pivot target: DRF serializers
│       ├── fuzz_metadata.py                ← Pivot target: metadata/EXIF
│       ├── dictionaries/                   ← text/PDF/PNG/JSON dictionaries
│       ├── README.md                       ← [Thành viên B] Hướng dẫn chạy Fuzzing (Phần F)
│       ├── corpus/                         ← [Thành viên C] Seed Corpus ban đầu (PDF, PNG...)
│       ├── crashes/                        ← [Sprint 2] Thư mục thu hoạch crash
│       └── minimized_inputs/               ← [Sprint 2] Tệp gây crash rút gọn (crash_sample_01.bin)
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
git clone https://github.com/2312709/KTPM_Nhom10_R08-K09.git

```

### Bước 2: Thiết lập môi trường và khởi chạy
```bash
#Tái khởi động cụm container để hệ thống tự động tải gói OCR Tiếng Việt (vie):
docker compose down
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

### Bộ fuzz target và hồi quy
```bash
# Hồi quy của nhóm (4 test chức năng; chạy tại máy host hoặc CI)
python -m pytest -c /dev/null -o addopts="" tests/fuzzing/test_regression.py -q

# Parser target
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  -runs=10000 -max_len=30720 /usr/src/paperless/tests/fuzzing/corpus/

# Các pivot target (dùng dictionary tương ứng)
python tests/fuzzing/fuzz_matching.py tests/fuzzing/corpus/ \
  -dict=tests/fuzzing/dictionaries/text.dict -runs=1000
python tests/fuzzing/fuzz_serializers.py tests/fuzzing/corpus/ \
  -dict=tests/fuzzing/dictionaries/json_api.dict -runs=1000
python tests/fuzzing/fuzz_metadata.py tests/fuzzing/corpus/ \
  -dict=tests/fuzzing/dictionaries/png.dict -runs=1000
```

Các harness có fallback tối giản khi môi trường thiếu Atheris hoặc dependency native; fallback giúp kiểm tra import/regression, không thay thế coverage-guided fuzzing thật. Chi tiết xem [Phần F](tests/fuzzing/README.md).

---

## 📊 5. Bản đồ Tài liệu Báo cáo

| Phần | File | Người phụ trách | Trạng thái |
| :---: | :--- | :--- | :--- |
| **A** | [`docs/01_Phan_A_Tong_Quan_He_Thong.md`](docs/01_Phan_A_Tong_Quan_He_Thong.md) | **Thành viên A** | ✅ Đã hoàn thành |
| **B** | [`docs/02_Phan_B_Kien_Truc_He_Thong.md`](docs/02_Phan_B_Kien_Truc_He_Thong.md) | **Thành viên A** | ✅ Đã hoàn thành |
| **C** | [`docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md`](docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md) | **Thành viên A** | ✅ Đã hoàn thành |
| **H** | [`docs/07_Phan_H_Huong_Dan_Reproduce.md`](docs/07_Phan_H_Huong_Dan_Reproduce.md) | **Thành viên A** | ✅ Đã hoàn thành |
| **Slide** | [`docs/Dan_Y_Slide_Thuyet_Trinh.md`](docs/Dan_Y_Slide_Thuyet_Trinh.md) | **Thành viên A** (Hỗ trợ) | ✅ Đã hoàn thành |
| **Master** | [`docs/Khung_Bao_Cao_Tong_Ket_Master.md`](docs/Khung_Bao_Cao_Tong_Ket_Master.md) | **Thành viên A** (Thiết lập khung) | ✅ Đã hoàn thành |
| **D** | `docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md` | **Thành viên D** | ✅ Đã hoàn thành |
| **E** | [`docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md`](docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md) | **Thành viên C** | ✅ Đã hoàn thành |
| **F** | [`tests/fuzzing/README.md`](tests/fuzzing/README.md) | **Thành viên B** | ✅ Đã hoàn thành |
| **G** | [`docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md`](docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md) | **Thành viên D/B** | ✅ Đã hoàn thành |
| **Coverage** | [`coverage.html`](coverage.html) / [`docs/assets/qa-coverage-report/`](docs/assets/qa-coverage-report/index.html) | **Nhóm 10 QA Team** | ✅ 21% tổng thể theo artifact đã lưu |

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
