# PHẦN F: HƯỚNG DẪN THỰC THI FUZZ TESTING TỰ ĐỘNG

## 1. Tổng quan Fuzz Target (`fuzz_parser.py`)
- Mục tiêu: Kiểm thử độ tin cậy và khả năng xử lý ngoại lệ của `TextDocumentParser` (thuộc package `paperless.parsers.text`).
- Cơ chế: Coverage-guided Fuzzing sử dụng thư viện `atheris` (v2.3.0) kết hợp LLVM libFuzzer.

## 2. Yêu cầu Môi trường & Dependency
- Runtimes & Tools: Python 3.11+, Clang/LLVM, Docker Engine.
- Packages: `atheris==2.3.0`, `django`, `pillow`.

## 3. Hướng dẫn Lệnh Chạy Thực Thi (Execution Commands)
- Seed corpus chuẩn gồm 8 file `seed-*` trong `tests/fuzzing/corpus/`, mỗi file là PDF/PNG dưới 30 KB. Các file hash-named còn lại trong thư mục là generated inputs và không được xem là seed mới; chi tiết MIME, SHA-256 và mục đích xem trong `tests/fuzzing/artifacts/s1-2-corpus-audit.json`.
- **Chạy Fuzzing Harness với bộ Seed Corpus:**
  `docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/`
- **Chạy Tái hiện Lỗi (Reproduce Crash Sample) từ Input Tối giản:**
  `docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin`

## 4. Bảng Tham Số Cấu Hình libFuzzer
- `-runs=<N>`: Giới hạn tổng số lượt thử (ví dụ: `-runs=100000`).
- `-max_len=<bytes>`: Kích thước payload tối đa truyền vào `TestOneInput` (mặc định 30KB cho corpus).
- `-workers=<N>`: Số luồng thực thi fuzzing song song.

## 5. Quy Trình Trích Xuất Log & Thu Hoạch Crash
- Khi phát hiện crash, Atheris sẽ tự động ghi file artifact `crash-<hash>` hoặc `leak-<hash>`.
- Hướng dẫn đưa file crash vào thư mục `tests/fuzzing/crashes/` và chạy tính năng minimize để chuyển giao cho phân tích Root Cause (Phần G).

