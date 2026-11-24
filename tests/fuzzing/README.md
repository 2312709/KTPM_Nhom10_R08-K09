# PHẦN F: HƯỚNG DẪN THỰC THI FUZZ TESTING TỰ ĐỘNG

## 1. Tổng quan Fuzz Target (`fuzz_parser.py`)
- Mục tiêu: Kiểm thử độ tin cậy và khả năng xử lý ngoại lệ của `TextDocumentParser`.
- Import precedence: harness thử `paperless_text.parsers.TextDocumentParser` trước; nếu import thất bại (`ImportError`) thì fallback sang `paperless.parsers.text.TextDocumentParser`.
- Cơ chế: Coverage-guided Fuzzing sử dụng thư viện `atheris` (v2.3.0) kết hợp LLVM libFuzzer.

## 2. Yêu cầu Môi trường & Dependency
- Runtimes & Tools: Python 3.11+, Clang/LLVM, Docker Engine.
- Packages: `atheris==2.3.0`, `django`, `pillow`.

## 3. Hướng dẫn Lệnh Chạy Thực Thi (Execution Commands)
- Seed corpus chuẩn gồm 8 file `seed-*` trong `tests/fuzzing/corpus/`, mỗi file là PDF/PNG dưới 30 KB. Các file hash-named còn lại trong thư mục là generated inputs và không được xem là seed mới; chi tiết MIME, SHA-256 và mục đích xem trong `tests/fuzzing/artifacts/s1-2-corpus-audit.json`.
- **Chạy seed-only:** truyền trực tiếp 8 file `seed-*`; `-max_len=30720` giới hạn payload ở 30 KiB (30 × 1024), không cho mutation vượt quá giới hạn chiến dịch:
  `docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py -max_len=30720 /usr/src/paperless/tests/fuzzing/corpus/seed-01-simple.pdf /usr/src/paperless/tests/fuzzing/corpus/seed-02-even-page.pdf /usr/src/paperless/tests/fuzzing/corpus/seed-03-rtl.pdf /usr/src/paperless/tests/fuzzing/corpus/seed-04-simple.png /usr/src/paperless/tests/fuzzing/corpus/seed-05-noalpha.png /usr/src/paperless/tests/fuzzing/corpus/seed-06-mail-first.pdf /usr/src/paperless/tests/fuzzing/corpus/seed-07-mail-sample.png /usr/src/paperless/tests/fuzzing/corpus/seed-08-no-dpi.png`
- **Chạy merged corpus (seed + generated):** dùng thư mục `/usr/src/paperless/tests/fuzzing/corpus/`; lệnh này cố ý bao gồm cả 55 file hiện có.
  `docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py -max_len=30720 /usr/src/paperless/tests/fuzzing/corpus/`
- **Chạy Tái hiện Lỗi (Reproduce Crash Sample) từ Input Tối giản:**
  `docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin`

## 4. Bảng Tham Số Cấu Hình libFuzzer
- `-runs=<N>`: Giới hạn tổng số lượt thử (ví dụ: `-runs=100000`).
- `-max_len=<bytes>`: Kích thước payload tối đa truyền vào `TestOneInput` (mặc định 30KB cho corpus).
- `-workers=<N>`: Số luồng thực thi fuzzing song song.
- Expected exceptions được harness bỏ qua có kiểm soát: `ParseError`, `UnicodeDecodeError`, `ValueError` và `OSError`; các exception khác vẫn phải để Atheris ghi nhận.

## 5. Quy Trình Trích Xuất Log & Thu Hoạch Crash
- Khi phát hiện crash, Atheris sẽ tự động ghi file artifact `crash-<hash>` hoặc `leak-<hash>`.
- Hướng dẫn đưa file crash vào thư mục `tests/fuzzing/crashes/` và chạy tính năng minimize để chuyển giao cho phân tích Root Cause (Phần G).

