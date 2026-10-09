# HƯỚNG DẪN THỰC THI KIỂM THỬ TỰ ĐỘNG FUZZ TESTING (PHẦN F)
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Tổ hợp đề tài:** [R08: Paperless-ngx] × [K09: Fuzz Testing]  
**Nhóm thực hiện:** Nhóm 10  
**Người phụ trách chính:** Thành viên B (Fuzz Coder) & Thành viên A (Hạ tầng Packager)  

---

## 1. Mục tiêu & Cơ chế Hoạt động (Fuzzing Mechanism)
Thư mục này chứa mã nguồn kiểm thử Fuzzing tự động cho module bóc tách tài liệu (`RasterAndPdfParser`) của Paperless-ngx. Fuzzer sử dụng thư viện **Atheris** (dựa trên LLVM libFuzzer Engine) để sinh các chuỗi byte biến dạng (mutated inputs), đưa vào parser và theo dõi độ bao phủ mã (Coverage-guided Fuzzing) nhằm phát hiện các lỗi Crash, Unhandled Exceptions hoặc Memory Leaks.

## 2. Cấu trúc Thư mục
```text
tests/fuzzing/
├── corpus/                 # Chứa các file mầm ban đầu (Seed files: .pdf, .png, .jpg < 30KB)
├── crashes/                # Chứa các tệp nhị phân kích hoạt lỗi crash trong quá trình fuzzing
├── minimized_inputs/       # Chứa các tệp gây crash đã được thu nhỏ tối giản (Minimized Artifacts)
├── fuzz_parser.py          # Kịch bản Fuzz Target Harness chính
└── README.md               # Tài liệu hướng dẫn thực thi (Phần F)
```

## 3. Hướng dẫn Chạy Kiểm thử Tự động (Execution Command)

### Cách 1: Chạy trực tiếp bên trong Docker Container (Khuyến nghị)
```bash
# Đứng tại thư mục gốc dự án
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  /usr/src/paperless/tests/fuzzing/corpus/ \
  -max_total_time=1800 \
  -timeout=10
```

### Cách 2: Chạy kiểm tra nhanh với 1 tệp cụ thể (Reproduce Run)
```bash
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
```

## 4. Các Tham số Fuzzer Quan trọng
- `-max_total_time=1800`: Giới hạn thời gian chạy Fuzzer (ví dụ 1800 giây = 30 phút cho một đợt test).
- `-timeout=10`: Ngắt mỗi lượt thử nếu quá 10 giây (ngăn ngừa treo vô hạn - Hang / Infinite loop).
- `-artifact_prefix=/usr/src/paperless/tests/fuzzing/crashes/`: Lưu tệp gây sập vào thư mục crashes.
