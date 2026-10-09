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
| **Kho mã nguồn gốc (Upstream Repo)** | `https://github.com/paperless-ngx/paperless-ngx.git` | Mã nguồn Paperless-ngx chính thức (Submodule `paperless-ngx/`). |
| **Thư mục mã nguồn cục bộ (Local SUT)** | `./paperless-ngx/` | Thư mục chứa toàn bộ mã nguồn hạt nhân được dùng làm đối tượng kiểm thử. |
| **Thẻ phát hành cố định (Release Tag)** | `v2.12.1` | Phiên bản phát hành ổn định (Production Stable). |
| **Mã băm Commit cố định (Commit SHA)** | `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb` | Commit SHA của Tag `v2.12.1` (hoặc `138160cbda` tại nhánh làm việc). |
| **Hình ảnh Docker Base** | `ghcr.io/paperless-ngx/paperless-ngx:2.12.1` | Docker image nền, kết hợp mount trực tiếp `./paperless-ngx/src`. |
| **Kho mã nguồn kiểm thử của Nhóm** | `https://github.com/KTPM-Nhom10/paperless-ngx-fuzzing.git` | Chứa tài liệu từ Phần A đến H, bộ Harness Fuzzing, Corpus và Crashes. |
| **Môi trường Python & Thư viện Fuzzing** | `Python 3.11+`, `atheris==2.3.0`, `pikepdf==8.15.1`, `pillow==10.3.0` | Khóa môi trường thực thi bộ Fuzz Target. |

---

## 2. Quy trình Dành cho Giảng viên / Đánh giá viên Tái Lập (Reproduce) trên Máy Mới

Tài liệu này được thiết kế để bất kỳ ai (Giảng viên, Đánh giá viên hoặc thành viên nhóm khác) có thể tái lập lại 100% môi trường và kiểm chứng kết quả từ một máy tính hoàn toàn mới (Clean Machine) chỉ trong 3 bước tiêu chuẩn:

```mermaid
graph TD
    Step1["1. Chuẩn bị Máy sạch<br/>(Git, Docker Engine, Compose)"] --> Step2["2. Clone Repository Kiểm thử & Submodule<br/>git clone --recurse-submodules ..."]
    Step2 --> Step3["3. Khởi chạy Hệ thống Mount Mã nguồn Gốc<br/>docker compose up -d"]
    Step3 --> Step4["4. Kiểm tra Trạng thái<br/>docker compose ps"]
    Step4 --> Step5["5. Tái hiện Kiểm thử Fuzzing<br/>Chạy Fuzz Target với Minimized Inputs"]
    Step5 --> Step6["6. Đối chiếu Kết quả Log & Crash<br/>với Báo cáo Phần G"]
```

### Bước 1: Clone Kho Mã Nguồn Kiểm thử Kèm Mã Nguồn Gốc `paperless-ngx/`
Trên máy sạch (đã cài Git và Docker Desktop/Docker Engine), mở Terminal và thực hiện:

```bash
# Clone repository của nhóm kèm toàn bộ mã nguồn gốc paperless-ngx
git clone --recurse-submodules https://github.com/KTPM-Nhom10/paperless-ngx-fuzzing.git

# Di chuyển vào thư mục dự án
cd paperless-ngx-fuzzing

# Xác nhận thư mục mã nguồn gốc paperless-ngx/ đã hiện diện đầy đủ
ls -la paperless-ngx/src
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
Để kiểm tra tính ổn định của bộ giải mã tệp (Parser) với tập dữ liệu mầm (Seed Corpus) ban đầu:

```bash
# Chạy Fuzz Harness bên trong môi trường container với bộ Seed Corpus
docker compose exec webserver python3 -m tests.fuzzing.fuzz_parser /usr/src/paperless/tests/fuzzing/corpus/
```

- **Kết quả mong đợi:** 
  - Fuzzer thực thi với tốc độ trung bình **500 - 1.200 exec/sec**.
  - Không phát sinh crash đột ngột với các tệp chuẩn trong Corpus ban đầu.
  - Các tệp lỗi nhẹ được bộ parser bắt đúng `ParseError` và xử lý an toàn.

---

### 3.2. Tái hiện Lỗi Crash Độc lập (100% Deterministic Crash Reproduction)
Để kiểm chứng một ca lỗi (Crash / Defect) cụ thể đã được ghi nhận trong Báo cáo Phần G mà không cần phải chờ Fuzzer chạy hàng triệu lượt:

1. **Sử dụng tệp tin gây sập đã được rút gọn tối giản (Minimized Crash Input):**
   Tệp tin nằm tại: [`tests/fuzzing/minimized_inputs/crash_sample_01.bin`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/tests/fuzzing/minimized_inputs/crash_sample_01.bin)

2. **Thực thi lệnh kiểm tra tái hiện:**
   ```bash
   docker compose exec webserver python3 -c "
   from pathlib import Path
   from paperless.parsers.tesseract import RasterAndPdfParser

   crash_file = Path('/usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin')
   parser = RasterAndPdfParser(logging_group='fuzz.reproduce')
   print('--> Nạp tệp gây sập vào parser...')
   try:
       parser.parse(crash_file, 'application/pdf')
   except Exception as e:
       print('--> Bắt được ngoại lệ:', type(e), e)
       import traceback
       traceback.print_exc()
   "
   ```

3. **Quan sát kết quả tái hiện:**
   - Hệ thống tái hiện chính xác Stack Trace được ghi nhận tại Báo cáo Phần G (ví dụ: `pikepdf._qpdf.PdfError`), chứng minh lỗi hoàn toàn có khả năng tái lập độc lập trên mọi môi trường chuẩn.

---

## 4. Bảng Truy Vết Căn Nguyên Lỗi (Defect Traceability Matrix: Failure → Error → Fault)

Áp dụng phương pháp luận gỡ rối và truy vết căn nguyên chuẩn từ **Bài thực hành 1 & Bài thực hành 2**:

| Tiêu chí phân tích | Chi tiết Ca lỗi DEF-01 (Crash khi xử lý PDF hỏng XRef Table) |
| :--- | :--- |
| **Mô tả Hỏng hóc quan sát được (Failure)** | **Console / Celery Worker Crash:** Khi đưa tệp PDF bị lỗi bảng chỉ mục tham chiếu chéo (XRef Table) vào xử lý, tiến trình Celery Task bị thoát bất thường với mã lỗi thoát `Process exited abnormally (Exit Code 1)`. Tác vụ ingestion bị đánh dấu `FAILURE`, người dùng không nhận được thông báo lỗi thân thiện. |
| **Sai lệch trạng thái hệ thống (State Error)** | **Ngoại lệ cấp thấp thoát ra ngoài tầm kiểm soát:** Thư viện C++ QPDF ném ngoại lệ `pikepdf._qpdf.PdfError: trailer not found`. Đối tượng kết quả bóc tách `document` không được khởi tạo, luồng điều khiển của `Consumer` bị ngắt quãng trước khi vào khối dọn dẹp tài nguyên (Resource Cleanup). |
| **Khiếm khuyết trong mã nguồn (Fault)** | **Thiếu khối xử lý ngoại lệ đặc thù trong `RasterAndPdfParser`:** Tại `src/paperless/parsers/tesseract.py:L142`, lệnh gọi `pikepdf.open()` chỉ được bọc chung hoặc thiếu bắt ngoại lệ `(pikepdf.PdfError, pikepdf.DataDecodingError)` để ánh xạ về ngoại lệ chuẩn `documents.parsers.ParseError`. |
| **Đề xuất khắc phục (Remediation)** | Bổ sung khối bắt ngoại lệ cục bộ quanh lời gọi `pikepdf.open()` và chuyển đổi thành `raise ParseError(f"Corrupted PDF structure: {e}") from e`. |

---

## 5. Xây dựng Bộ Kiểm thử Hồi quy (Regression Test Suite)

Dựa trên nguyên tắc xây dựng bộ kiểm thử hồi quy trong **Bài thực hành 3 (Kiểm thử Hộp đen)**, sau khi lỗi đã được phát hiện và sửa chữa (Bug Fix), nhóm thiết lập bộ **5 ca kiểm thử hồi quy trọng tâm** nhằm xác minh tính ổn định của hệ thống mà không làm gãy các tính năng cũ:

| Mã Test ID | Tệp đầu vào (Input File) | Mục tiêu kiểm định (Verification Goal) | Kết quả kỳ vọng (Expected Invariant) |
| :---: | :--- | :--- | :--- |
| **TC_REG_01** | `corpus/sample_simple.pdf` | Kiểm tra tài liệu PDF đơn giản 1 trang chuẩn ISO. | Xử lý OCR thành công, trích xuất text, HTTP 200. |
| **TC_REG_02** | `corpus/sample_invoice.pdf` | Kiểm tra tài liệu 2 trang chứa văn bản và bảng biểu. | OCR đầy đủ 2 trang, sinh thumbnail chính xác. |
| **TC_REG_03** | `minimized_inputs/crash_sample_01.bin` | **Ca kiểm tra hồi quy lỗi DEF-01 vừa sửa.** | Bắt đúng `ParseError`, dọn sạch file tạm, không sập worker. |
| **TC_REG_04** | `paperless-ngx/.../password-is-test.pdf` | Kiểm tra PDF có mật khẩu bảo vệ. | Nhận diện tệp mã hóa, thông báo yêu cầu mật khẩu. |
| **TC_REG_05** | `paperless-ngx/.../double-sided-odd.pdf` | Kiểm tra tài liệu quét hai mặt có số trang lẻ. | Ghép trang đúng thứ tự, không mất trang cuối. |

*Lệnh thực thi Bộ kiểm thử hồi quy:*
```bash
docker compose exec webserver python3 -m unittest discover -s /usr/src/paperless/tests -p "test_parsers*.py"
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
