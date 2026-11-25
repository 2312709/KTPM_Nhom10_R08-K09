# TÀI LIỆU ONBOARDING NHÓM 10

- **Dự án:** Paperless-ngx (R08) × Fuzz Testing (K09)
- **Repo kiểm thử:** `2312709/KTPM_Nhom10_R08-K09`
- **Phiên bản upstream:** Paperless-ngx `v2.12.1`

## 1. Mục tiêu

Tài liệu giúp thành viên mới dựng môi trường, hiểu cấu trúc dự án và biết vị trí thực hiện kiểm thử fuzz. Phạm vi hiện tại gồm parser văn bản `TextDocumentParser` và ba pivot target (matching, serializers, metadata/EXIF); vẫn không phải kiểm thử toàn bộ pipeline PDF/OCR của Paperless-ngx.

## 2. Công nghệ và yêu cầu

- Docker Engine và Docker Compose v2; Windows cần Docker Desktop/WSL2.
- Git; máy nên có ít nhất 4 CPU, 8 GB RAM và khoảng 25 GB dung lượng trống để chạy đầy đủ stack.
- Stack gồm Django/Python, Angular, PostgreSQL, Redis/Celery và các thành phần OCR của Paperless-ngx.
- Fuzz harness dùng Python 3.11+, Atheris 2.3.0 và Pillow trong container dự án.

Chi tiết biến môi trường và cấu hình xem [hướng dẫn cài đặt](./03_Phan_C_Huong_Dan_Cai_Dat_Demo.md). Không đưa `.env`, mật khẩu hoặc dữ liệu tài liệu thật vào Git.

## 3. Lấy mã nguồn và khởi động

Tại terminal:

```bash
git clone https://github.com/2312709/KTPM_Nhom10_R08-K09.git
cd KTPM_Nhom10_R08-K09
```

Tạo file môi trường từ mẫu nếu chưa có:

```bash
cp .env.example .env
```

Khởi động và kiểm tra dịch vụ:

```bash
docker compose up -d
docker compose ps
```

Khi `webserver`, `db` và `broker` hoạt động, mở `http://localhost:8000`. Tạo tài khoản quản trị lần đầu nếu môi trường yêu cầu:

```bash
docker compose exec webserver python3 manage.py createsuperuser
```

Không dùng mật khẩu mẫu trong môi trường công khai. Nếu khởi động lỗi, xem log bằng `docker compose logs --tail=100 webserver db broker`; hướng dẫn tái lập đầy đủ nằm tại [Phần H](./07_Phan_H_Huong_Dan_Reproduce.md).

## 4. Cấu trúc cần biết

| Đường dẫn | Vai trò |
| --- | --- |
| `src/` | Backend Django và parser Paperless-ngx. |
| `src-ui/` | Frontend Angular. |
| `tests/fuzzing/fuzz_parser.py` | Harness Atheris gọi parser với input bytes. |
| `tests/fuzzing/fuzz_matching.py` | Harness matching engine/regex. |
| `tests/fuzzing/fuzz_serializers.py` | Harness serializer với payload có cấu trúc. |
| `tests/fuzzing/fuzz_metadata.py` | Harness metadata/EXIF với byte ảnh dị dạng. |
| `tests/fuzzing/dictionaries/` | Từ điển token cho text, PDF, PNG và JSON API. |
| `tests/fuzzing/corpus/` | Seed ban đầu và các input corpus do fuzzer lưu. |
| `tests/fuzzing/crashes/`, `minimized_inputs/` | Lưu crash và input rút gọn phục vụ tái hiện. |
| `docs/` | Báo cáo và hướng dẫn của đề tài. |

Luồng fuzz hiện tại: Atheris → harness ghi bytes thành tệp `.txt` → `TextDocumentParser.parse()` → `get_text()` và `get_thumbnail()` → dọn tệp/thư mục tạm. Các seed PDF/PNG trong corpus được dùng như chuỗi bytes; do MIME cố định là `text/plain`, chúng **không** kiểm thử PDF parser, image parser hoặc OCR.

## 5. Chạy thử fuzz có giới hạn

Sau khi stack đã khởi động:

```bash
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  -runs=1000 \
  -max_len=30720 \
  /usr/src/paperless/tests/fuzzing/corpus/
```

Để chạy pivot target, xem các lệnh và dependency trong [README fuzzing](../tests/fuzzing/README.md). Nếu Atheris hoặc thư viện native không có, harness có fallback để kiểm tra import/regression; không dùng fallback để báo cáo coverage-guided fuzzing.

Giới hạn này dùng để kiểm tra harness, không phải kết quả chiến dịch đầy đủ. Ghi lại commit, lệnh/tham số, log, số lượt chạy và mọi artifact. Khi thấy crash: giữ nguyên input và log, tái hiện độc lập, tối giản testcase rồi chuyển cho người phụ trách RCA. Không xóa artifact trước khi lưu bằng chứng.

## 6. Nghiệp vụ demo và bằng chứng

Ba luồng demo theo tài liệu dự án:

1. Đăng nhập và xem dashboard.
2. Nạp tài liệu và kiểm tra kết quả OCR.
3. Tìm kiếm toàn văn và mở kết quả.

Ảnh tham khảo hiện có trong [`docs/assets/screenshots/`](./assets/screenshots/): `dashboard.png`, `documents-table.png`, `search-results.png`. Thành viên demo cần xác nhận stack thực sự chạy trên máy trình bày; ảnh chụp không thay thế việc kiểm tra trực tiếp.

## 7. Phân công và đầu mối công việc

| Thành viên | Vai trò | Phần việc |
| --- | --- | --- |
| A | System Architect & Packager | Docker, Phần A/B/C/H, triển khai và đóng gói. |
| B | Fuzz Coder & RCA Analyst | Harness `fuzz_parser.py`, Phần F, phân tích crash cùng D. |
| C | Corpus & Test Designer | Seed corpus và thiết kế test model, Phần E. |
| D | Scrum Master & QA Manager | Phần D/G, tiến độ và tổng hợp báo cáo. |

Tên cá nhân không được ghi trong bản phân công đang có; xác nhận người nhận việc trong nhóm trước khi giao hoặc đổi đầu việc.

## 8. Tài liệu khởi đầu

- [README nhóm](../README_NHOM10.md)
- [Phần A — Tổng quan hệ thống](./01_Phan_A_Tong_Quan_He_Thong.md)
- [Phần B — Kiến trúc](./02_Phan_B_Kien_Truc_He_Thong.md)
- [Phần C — Cài đặt và demo](./03_Phan_C_Huong_Dan_Cai_Dat_Demo.md)
- [Phần D — Lý thuyết và phạm vi fuzzing](./04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md)
- [Phần E — Fuzz target và corpus](./05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md)
- [Phần F — Chạy fuzzing](../tests/fuzzing/README.md)
- [Bản phân công và hướng dẫn đề tài](./assets/ban_phan_cong_de_tai.md)
