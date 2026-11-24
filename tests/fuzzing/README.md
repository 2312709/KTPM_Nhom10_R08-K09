# PHẦN F: HƯỚNG DẪN THỰC THI FUZZ TESTING TỰ ĐỘNG & KIỂM THỬ HỒI QUY

**Đề tài:** Paperless-ngx v2.12.1 × Fuzz Testing  
**Nhóm thực hiện:** Nhóm 10  
**Vai trò phụ trách:** Thành viên B – Fuzz Coder & RCA Analyst  

---

## 1. Tổng quan Fuzz Target (`fuzz_parser.py`)
- **Mục tiêu:** Kiểm thử độ tin cậy, an toàn bộ nhớ và khả năng xử lý ngoại lệ của `TextDocumentParser` (`paperless_text.parsers`).
- **Cơ chế:** Coverage-guided Mutational Fuzzing sử dụng thư viện `atheris` (v2.3.0) dựa trên LLVM `libFuzzer`.
- **Phạm vi kiểm tra:** Tự động đột biến chuỗi byte nạp vào 3 phương thức cốt lõi: `parse()`, `get_text()`, `get_thumbnail()`.

---

## 2. Yêu cầu Môi trường & Dependency
- **Runtimes & Tools:** Python 3.11+, Clang/LLVM, Docker Engine, Docker Compose v2.20+.
- **Python Packages:** `atheris==2.3.0`, `django`, `pillow`, `pytest`.

---

## 3. Hướng dẫn Lệnh Chạy Thực Thi (Execution Commands)

### 3.1. Chạy Fuzzing Cơ bản & Đột biến (5 phút / 10.000 lượt)
```cmd
:: Chạy theo giới hạn thời gian (5 phút = 300s):
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -max_total_time=300

:: Chạy theo số lượng lượt thử (10.000 runs):
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -runs=10000
```

### 3.2. Chạy Chiến dịch Fuzzing Dài Hạn (1 Tiếng / 6 Tiếng Qua Đêm - Tự Động)

#### Cách 1: Sử dụng Kịch bản Tự động hóa 1-Click (Khuyên dùng khi cắm máy qua đêm)
Nhóm đã tạo sẵn 2 script tự động: chống máy tính bị Sleep khi cắm đêm, tự động ghi toàn bộ log ra file `fuzz_overnight_6h.log`, và tự động copy file crash về máy khi hoàn thành:

- **Nếu dùng CMD (hoặc nhấp đúp chuột vào file):**
  ```cmd
  tests\fuzzing\run_overnight.bat
  ```
- **Nếu dùng PowerShell (có tính năng Anti-Sleep qua Win32 API):**
  ```powershell
  # Chạy mặc định 6 tiếng:
  .\tests\fuzzing\run_overnight.ps1

  # Hoặc tùy chỉnh số tiếng (ví dụ 5 tiếng):
  .\tests\fuzzing\run_overnight.ps1 -Hours 5
  ```

#### Cách 2: Lệnh Thủ công (1 Tiếng / 6 Tiếng)
```cmd
:: Chạy 6 tiếng (21.600 giây) và tự động ghi log ra file fuzz_overnight_6h.log:
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -max_total_time=21600 -print_final_stats=1 -artifact_prefix=/usr/src/paperless/tests/fuzzing/crashes/ > fuzz_overnight_6h.log 2>&1
```

### 3.3. Chạy Fuzzing Tất định với Seed Cố định (Deterministic Reproducibility)
Đảm bảo kết quả sinh đột biến giữa các kiểm thử viên (Tester A, B, C, D) hoàn toàn trùng khớp 100%:
```cmd
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -runs=2000 -seed=1337
```

### 3.4. Chạy Tái hiện Lỗi Đơn lẻ (Reproduce Mode)
Kiểm tra trực tiếp một tệp nghi vấn hoặc tệp mẫu trong thư mục `minimized_inputs/`:
```cmd
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
```

### 3.5. Chạy Bộ Kiểm thử Hồi quy Tự động (Regression Testing Suite)
Chạy toàn bộ các test case hồi quy đối với các tệp lỗi trong quá khứ qua Pytest:
```cmd
docker compose exec webserver pytest /usr/src/paperless/tests/fuzzing/test_regression.py -v
```

---

## 4. Bảng Tham Số Cấu Hình libFuzzer

| Tham số | Ý nghĩa & Mục đích sử dụng | Giá trị khuyến nghị |
| :--- | :--- | :--- |
| `-max_total_time=<N>` | Giới hạn thời gian chạy tối đa (tính theo giây). | `300` (5 phút) hoặc `3600` (1 tiếng) |
| `-runs=<N>` | Giới hạn tổng số lượt thử nghiệm đột biến. | `10000` hoặc `50000` |
| `-max_len=<bytes>` | Giới hạn dung lượng byte tối đa của payload đầu vào. | `30720` (30 KB) |
| `-seed=<N>` | Cố định seed ngẫu nhiên nhằm tái lập chuỗi đột biến 100%. | `1337` |
| `-print_final_stats=1`| In bảng tổng kết hiệu năng, số lượt thử, bộ nhớ khi kết thúc. | `1` |
| `-artifact_prefix=<dir>` | Đường dẫn tự động ghi file crash khi phát hiện sự cố. | `/usr/src/paperless/tests/fuzzing/crashes/` |
| `-minimize_crash=1` | Kích hoạt thuật toán rút gọn tệp gây crash về dung lượng nhỏ nhất. | `1` |

---

## 5. Quy Trình Xử Lý Crash (6 Bước Chuẩn Mực)

Khi Fuzzer phát hiện ra lỗi (Crash, Exception, Memory Leak):
```text
[Crash Detected] ➔ [1. Triage & Deduplicate] ➔ [2. Minimize Input] ➔ [3. RCA Analysis] ➔ [4. Log Issue] ➔ [5. Regression Test] ➔ [6. Verify & Close]
```

1. **Bắt lỗi & Gom nhóm (Triage & Deduplication):** Trích xuất Stack Trace từ fuzzer log. Loại bỏ các crash trùng lặp dựa trên Hash của Call Stack để xác định danh sách Unique Crashes.
2. **Thu nhỏ tệp gây sập (Minimization):**
   ```cmd
   docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py -minimize_crash=1 -exact_artifact_path=/usr/src/paperless/tests/fuzzing/minimized_inputs/crash_minimized.bin /usr/src/paperless/tests/fuzzing/crashes/crash-<hash>
   ```
3. **Phân tích Nguyên nhân Gốc rễ (Root Cause Analysis - RCA):** Truy vết ngược call stack vào file `documents/parsers.py` hoặc `paperless_text/parsers.py` để định vị chính xác dòng code gây lỗi.
4. **Ghi nhận Issue:** Tạo issue kỹ thuật mô tả Commit SHA, call stack, mức độ nghiêm trọng (Severity) và tệp minimized.
5. **Đưa vào Bộ Kiểm thử Hồi quy:** Tệp crash rút gọn được tự động đưa vào `tests/fuzzing/minimized_inputs/` và xác nhận bởi `tests/fuzzing/test_regression.py`.
6. **Xác minh qua CI/CD Pipeline:** Tự động xác minh trên GitHub Actions workflow (`.github/workflows/ci-fuzzing.yml`).
