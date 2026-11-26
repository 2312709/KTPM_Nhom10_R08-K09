# BÁO CÁO PHẦN H: HƯỚNG DẪN TÁI LẬP MÔI TRƯỜNG & ĐÓNG GÓI BẢN PHÁT HÀNH
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên A – System Architect & Packager  

---

## 1. Khóa Cứng Mã Nguồn & Thông Tin Phiên Bản Đóng Gói (Code & Artifact Pinning)

Nhằm đảm bảo tính xác định (Determinism), tránh hiện tượng trôi mã nguồn (Code Drift) khi nhánh `main`/`dev` của Paperless-ngx phát hành tính năng mới làm sai lệch kết quả kiểm thử, Thành viên A đã thực hiện khóa cứng (Pin) toàn bộ cấu hình như sau:

| Thông số / Thuộc tính | Giá trị Khóa cứng (Pinned Values) | Ghi chú & Mục đích |
| :--- | :--- | :--- |
| **Kho mã nguồn gốc (Upstream Repo)** | `https://github.com/paperless-ngx/paperless-ngx.git` | Mã nguồn Paperless-ngx chính thức (Tag `v2.12.1`). |
| **Kho mã nguồn kiểm thử của Nhóm 10** | `https://github.com/2312709/KTPM_Nhom10_R08-K09.git` | Branch: `nhom10-qa-fuzzing` (Chứa toàn bộ mã nguồn, Docker, docs A-H, tests/fuzzing). |
| **Thẻ phát hành cố định (Release Tag)** | `v2.12.1` | Phiên bản phát hành ổn định (Production Stable). |
| **Mã băm Commit cố định (Commit SHA)** | `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb` | Commit SHA của Tag `v2.12.1` upstream. |
| **Hình ảnh Docker Base** | `ghcr.io/paperless-ngx/paperless-ngx:2.12.1` | Docker image nền, kết hợp mount trực tiếp `./src`. |
| **Môi trường Python & Thư viện Fuzzing** | `Python 3.11+`, `atheris==2.3.0`, `pillow`, `djangorestframework`, `regex`, `rapidfuzz`, `python-magic` | Dependency của parser và ba pivot target; version thực tế cần ghi cùng log chạy. |

---

## 2. Quy trình Dành cho Giảng viên / Đánh giá viên Tái Lập (Reproduce) trên Máy Mới

Tài liệu này được thiết kế để bất kỳ ai (Giảng viên, Đánh giá viên hoặc thành viên nhóm khác) có thể tái lập lại 100% môi trường và kiểm chứng kết quả từ một máy tính hoàn toàn mới (Clean Machine) chỉ trong các bước tiêu chuẩn:

```mermaid
graph TD
    Step1["1. Chuẩn bị Máy sạch<br/>(Git, Docker Engine, Compose)"] --> Step2["2. Clone Repository Kiểm thử<br/>git clone -b nhom10-qa-fuzzing ..."]
    Step2 --> Step3["3. Khởi chạy Hệ thống Container<br/>docker compose up -d"]
    Step3 --> Step4["4. Kiểm tra Trạng thái<br/>docker compose ps"]
    Step4 --> Step5["5. Tái hiện Kiểm thử Fuzzing<br/>Chạy Fuzz Target với Minimized Inputs"]
    Step5 --> Step6["6. Đối chiếu Kết quả Log & Crash<br/>với Báo cáo Phần G"]
```

### Bước 1: Clone Kho Mã Nguồn Kiểm thử của Nhóm 10
Trên máy sạch (đã cài Git và Docker Desktop/Docker Engine), mở Terminal và thực hiện:

```bash
# Clone repository của nhóm tại nhánh kiểm thử chính thức
git clone -b nhom10-qa-fuzzing https://github.com/2312709/KTPM_Nhom10_R08-K09.git paperless-ngx-fuzzing

# Di chuyển vào thư mục dự án
cd paperless-ngx-fuzzing

# Xác nhận mã nguồn hạt nhân và tài liệu đã hiện diện đầy đủ
ls -la src/
ls -la docs/
```

### Bước 2: Thiết lập File Môi trường và Khởi động Container Stack
Nhóm đã đóng gói sẵn file `.env.example` với đầy đủ cấu hình chuẩn xác:

```bash
# Tạo file .env từ file mẫu
cp .env.example .env

# Phân quyền cho các thư mục dữ liệu cục bộ (đối với Linux/macOS)
chmod -R 777 data media consume export

# Khởi chạy toàn bộ hệ thống bằng Docker Compose
docker compose up -d
```

*Kiểm tra trạng thái sẵn sàng của dịch vụ:*
```bash
docker compose ps
```
*Kết quả hiển thị trạng thái `Up`:*
- `paperless_broker` (Up - port 6379)
- `paperless_db` (Up - port 5432)
- `paperless_webserver` (Up - port 8000)

*Truy cập giao diện Web để kiểm chứng:* Mở trình duyệt tại `http://localhost:8000`.

---

## 3. Quy trình Tái Lập Chiến dịch Fuzz Testing & Tái Hiện Lỗi (Defect Reproduction)

### 3.1. Chạy lại Toàn bộ Chiến dịch Fuzzing Tự động (Regression Fuzz Run)
Để kiểm tra tính ổn định của parser văn bản với tập dữ liệu mầm (Seed Corpus) ban đầu:

Image `webserver` trong `docker-compose.yml` là image Paperless production, không chứa thư mục
`tests/fuzzing` và cũng không cài Atheris. Vì vậy, không dùng `docker compose exec webserver`
để chạy fuzz target. Hãy build image fuzz từ `Dockerfile.fuzz`, sau đó mount mã nguồn vào
container và ghi đè entrypoint của image để không khởi động Paperless/Redis.

Trên PowerShell, chạy từ thư mục gốc repository:

```powershell
# Kiểm tra Docker Desktop/Docker Engine đang hoạt động
docker info

# Build image có Atheris (chỉ cần chạy lại khi Dockerfile.fuzz thay đổi)
docker build -f Dockerfile.fuzz -t paperless-fuzz .

# Chạy 1.000 lượt fuzzing; dấu ` là ký hiệu nối dòng của PowerShell
docker run --rm -it `
  --entrypoint python3 `
  -v "${PWD}/tests:/usr/src/paperless/tests" `
  -w /usr/src/paperless `
  paperless-fuzz `
  /usr/src/paperless/tests/fuzzing/fuzz_parser.py `
  /usr/src/paperless/tests/fuzzing/corpus/ `
  -runs=1000
```

Có thể viết trên một dòng:

```powershell
docker run --rm -it --entrypoint python3 -v "${PWD}/tests:/usr/src/paperless/tests" -w /usr/src/paperless paperless-fuzz /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -runs=1000
```

Không dùng dấu `\` cuối lệnh trong PowerShell. Dấu `\` là ký tự thông thường và có thể
làm sai tham số libFuzzer. Nếu image báo đang chờ Redis, kiểm tra lại tùy chọn
`--entrypoint python3`.

- **Kết quả mong đợi:** 
  - Kết thúc với dòng dạng `Done 1000 runs in ... second(s)`.
  - Có thể thấy các chỉ số như `cov`, `ft`, `corp`, `exec/s` và `rss`.
  - Không phát sinh crash đột ngột với các tệp chuẩn trong Corpus ban đầu.
  - Các tệp lỗi nhẹ được bộ parser bắt đúng `ParseError` và xử lý an toàn.

---

### 3.2. Tái hiện Lỗi Crash Độc lập (100% Deterministic Crash Reproduction)
Để kiểm chứng một ca lỗi (Crash / Defect) cụ thể đã được ghi nhận trong Báo cáo Phần G mà không cần phải chờ Fuzzer chạy hàng triệu lượt:

1. **Sử dụng tệp tin gây sập đã được rút gọn tối giản (Minimized Crash Input):**
   Tệp tin nằm tại: [`tests/fuzzing/minimized_inputs/crash_sample_01.bin`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/tests/fuzzing/minimized_inputs/crash_sample_01.bin)

2. **Thực thi lệnh kiểm tra tái hiện:**

Target hiện tại là `fuzz_parser.py` và xử lý input dưới dạng `text/plain`. Không dùng
`$reproduceScript`, `RasterAndPdfParser`, `PYTHONPATH=/workspace/src` hoặc mount toàn bộ
repository vào image. Các lệnh dưới đây chạy độc lập, không cần Redis hay `PAPERLESS_SECRET_KEY`.

Build image:

```powershell
docker build --no-cache -f Dockerfile.fuzz -t paperless-fuzz .
```

Chạy tái hiện một input:

```powershell
docker run --rm -it --entrypoint python3 -v "${PWD}/tests:/usr/src/paperless/tests" -w /usr/src/paperless paperless-fuzz /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin -runs=1000
```

Kết quả hợp lệ là lệnh kết thúc mà không có traceback không được xử lý. Nếu muốn chạy
toàn bộ corpus, thay đường dẫn input cuối bằng:

```powershell
/usr/src/paperless/tests/fuzzing/corpus/ -runs=1000
```
```powershell
# Tạo secret dùng riêng cho container tái hiện cục bộ
> **Legacy block — không thực hiện:** phần dưới đây chỉ được giữ lại để tham chiếu lịch sử.
> Hãy dùng lệnh Docker ở trên; lệnh đó là quy trình tái lập được hỗ trợ.

$fuzzSecret = python -c "import secrets; print(secrets.token_urlsafe(64))"

$reproduceScript = @'
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paperless.settings')

import django
django.setup()

from pathlib import Path
from paperless.parsers.tesseract import RasterAndPdfParser

crash_file = Path('/workspace/tests/fuzzing/minimized_inputs/crash_sample_01.bin')
parser = RasterAndPdfParser(logging_group='fuzz.reproduce')
print('--> Nạp tệp gây sập vào parser...')
try:
    parser.parse(crash_file, 'application/pdf')
except Exception as e:
    print('--> Bắt được ngoại lệ:', type(e), e)
    import traceback
    traceback.print_exc()
'@

# Chạy đúng target fuzzing; không mount src/ của repository vào image Paperless 2.12.1.
docker run --rm -it --entrypoint python3 -v "${PWD}/tests:/usr/src/paperless/tests" -w /usr/src/paperless paperless-fuzz /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin -runs=1
```

3. **Quan sát kết quả tái hiện:**
   - Với target hiện tại, input được chuyển thành MIME `text/plain`; không được suy diễn thành tái hiện lỗi PDF/PikePDF. Nếu tái hiện PDF/OCR, phải dùng harness riêng và ghi rõ MIME/parser thực tế.

---

## 4. Bảng Truy Vết Căn Nguyên Lỗi (Defect Traceability Matrix: Failure → Error → Fault)

Áp dụng phương pháp luận gỡ rối và truy vết căn nguyên chuẩn từ **Bài thực hành 1 & Bài thực hành 2**:

| Tiêu chí phân tích | Chi tiết Ca lỗi DEF-01 (Crash khi xử lý PDF hỏng XRef Table) |
| :--- | :--- |
| **Mô tả Hỏng hóc quan sát được (Failure)** | **Console / Celery Worker Crash:** Khi đưa tệp PDF bị lỗi bảng chỉ mục tham chiếu chéo (XRef Table) vào xử lý, tiến trình Celery Task bị thoát bất thường với mã lỗi thoát `Process exited abnormally (Exit Code 1)`. Tác vụ ingestion bị đánh dấu `FAILURE`, người dùng không nhận được thông báo lỗi thân thiện. |
| **Sai lệch trạng thái hệ thống (State Error)** | **Ngoại lệ cấp thấp thoát ra ngoài tầm kiểm soát:** Thư viện C++ QPDF ném ngoại lệ `pikepdf._qpdf.PdfError: trailer not found`. Đối tượng kết quả bóc tách `document` không được khởi tạo, luồng điều khiển của `Consumer` bị ngắt quãng trước khi vào khối dọn dẹp tài nguyên (Resource Cleanup). |
| **Khiếm khuyết trong mã nguồn (Fault)** | Không ghi nhận unhandled exception trong lần chạy CI chính thức; các giả thuyết về `RasterAndPdfParser`/`pikepdf` vẫn nằm ngoài phạm vi target `text/plain` hiện tại. |
| **Đề xuất khắc phục (Remediation)** | Bổ sung khối bắt ngoại lệ cục bộ quanh lời gọi `pikepdf.open()` và chuyển đổi thành `raise ParseError(f"Corrupted PDF structure: {e}") from e`. |

---

## 5. Xây dựng Bộ Kiểm thử Hồi quy (Regression Test Suite)

Dựa trên nguyên tắc xây dựng bộ kiểm thử hồi quy trong **Bài thực hành 3 (Kiểm thử Hộp đen)**, repository hiện có **4 ca test tự động** trong `tests/fuzzing/test_regression.py`:

| Mã Test ID | Tệp đầu vào (Input File) | Mục tiêu kiểm định (Verification Goal) | Kết quả kỳ vọng (Expected Invariant) |
| :---: | :--- | :--- | :--- |
| **TC_REG_01** | `minimized_inputs/crash_sample_01.bin` | Parser xử lý artifact cũ. | Không unhandled exception; CI pass. |
| **TC_REG_02** | Payload matching | Matching literal/regex và regex lỗi. | Không crash; pass. |
| **TC_REG_03** | Payload serializer | Giá trị enum, Unicode/NUL và kiểu dữ liệu biên. | Không crash; pass. |
| **TC_REG_04** | Blob metadata/EXIF | Byte ảnh hỏng/truncated. | Không crash; pass. |

*Lệnh thực thi Bộ kiểm thử hồi quy:*
```bash
python -m pytest -c /dev/null -o addopts="" tests/fuzzing/test_regression.py -q
```

---

## 6. Danh mục Đóng gói Sản phẩm Bàn giao (Deliverables Checklist)

Thành viên A đã hoàn tất đóng gói và cấu trúc toàn bộ gói sản phẩm theo đúng quy định đề tài:

```text
paperless-ngx-fuzzing/
├── docs/                                      # Thư mục Báo cáo Chuyên môn A-H
│   ├── 01_Phan_A_Tong_Quan_He_Thong.md        # [Thành viên A] Tổng quan, V-Model, Actor, Use Case, Module
│   ├── 02_Phan_B_Kien_Truc_He_Thong.md        # [Thành viên A] Container Diagram, CFG, McCabe Complexity, 3 Data Flows
│   ├── 03_Phan_C_Huong_Dan_Cai_Dat_Demo.md    # [Thành viên A] Hướng dẫn cài đặt & 4 loại kiểm thử hệ thống (Lab 5)
│   ├── 04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md   # [Thành viên D] Cơ sở lý thuyết Fuzzing & Phạm vi Scope
│   ├── 05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md # [Thành viên C] Thiết kế Test Model & Seed Corpus
│   ├── 06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md   # [Thành viên D/B] Kết quả Fuzzing, Metrics & Phân tích RCA
│   └── 07_Phan_H_Huong_Dan_Reproduce.md       # [Thành viên A] Hướng dẫn Tái lập Môi trường, Truy vết & Hồi quy
├── tests/
│   └── fuzzing/                               # Mã nguồn và Dữ liệu Kiểm thử Tự động
│       ├── corpus/                            # [Thành viên C] Bộ Seed Corpus ban đầu (PDF, PNG...)
│       ├── crashes/                           # [Thành viên B/C] Nhật ký và tệp tin crash thu được
│       ├── minimized_inputs/                  # [Thành viên C] Tệp tin gây crash đã được rút gọn tối giản
│       ├── fuzz_parser.py                     # [Thành viên B] Fuzz Target Harness Script (Atheris/libFuzzer)
│       └── README.md                          # [Thành viên B] Hướng dẫn chạy Fuzzing tự động (Phần F)
├── docker-compose.yml                         # [Thành viên A] Cấu hình môi trường chuẩn hóa cố định
├── .env.example                               # [Thành viên A] Mẫu biến môi trường kiểm thử
├── .gitignore                                 # [Thành viên A] Khử trừ dữ liệu tạm và file rác
├── README.md                                  # [Thành viên A] Master Readme định hướng dự án
├── Slide_Thuyet_Trinh.pptx                    # [Thành viên A & D] Slide thuyết trình báo cáo đề tài
└── Peer_Evaluation.xlsx                       # [Thành viên D] Bảng đánh giá chéo đóng góp 4 thành viên
```

---
*Tài liệu do Thành viên A (System Architect & Packager) biên soạn – Nhóm 10 KTPM (R08-K09).*
