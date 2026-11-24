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
- **Staging vào container:** `docker-compose.yml` không mount thư mục repository vào `webserver`, nên phải chép harness/corpus vào container trước khi chạy. Sau khi `docker compose up -d`, chạy:
  ```bash
  docker compose exec webserver mkdir -p /tmp/fuzzing
  docker compose cp tests/fuzzing/. webserver:/tmp/fuzzing/
  ```
  Các lệnh dưới đây dùng bản đã staging tại `/tmp/fuzzing/`; chúng không sửa corpus trong repository. Nếu image không có `atheris==2.3.0` hoặc dependency tương ứng, phải dừng và ghi blocker thay vì coi là fuzz run thành công.
- **Chạy seed-only:** truyền trực tiếp 8 file `seed-*`; `-max_len=30720` giới hạn payload ở 30 KiB (30 × 1024), không cho mutation vượt quá giới hạn chiến dịch:
  `docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py -max_len=30720 /tmp/fuzzing/corpus/seed-01-simple.pdf /tmp/fuzzing/corpus/seed-02-even-page.pdf /tmp/fuzzing/corpus/seed-03-rtl.pdf /tmp/fuzzing/corpus/seed-04-simple.png /tmp/fuzzing/corpus/seed-05-noalpha.png /tmp/fuzzing/corpus/seed-06-mail-first.pdf /tmp/fuzzing/corpus/seed-07-mail-sample.png /tmp/fuzzing/corpus/seed-08-no-dpi.png`
- **Chạy merged corpus (seed + generated):** dùng thư mục `/tmp/fuzzing/corpus/`; lệnh này cố ý bao gồm cả 55 file hiện có.
  `docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py -max_len=30720 /tmp/fuzzing/corpus/`
- **Candidate/minimized input (inventory only):** `crash_sample_01.bin` chỉ là artifact có sẵn; chưa được xác nhận là crash do S1.3 và không được dùng để tuyên bố đã phát hiện lỗi. `fuzz_parser.py` là Atheris fuzz entrypoint, không có chế độ replay một file; chạy nó với candidate như corpus argument không chứng minh candidate đã gây crash. Quy trình replay candidate-specific có timeout, wrapper contract và bằng chứng yêu cầu được ghi trong `tests/fuzzing/artifacts/s2-3-crash-triage.json`.

## 4. Bảng Tham Số Cấu Hình libFuzzer
- `-runs=<N>`: Giới hạn tổng số lượt thử (ví dụ: `-runs=100000`).
- `-max_len=<bytes>`: Kích thước payload tối đa truyền vào `TestOneInput`; giá trị chiến dịch khuyến nghị là `30720` bytes (30 KiB), không phải mặc định nội tại của corpus hoặc parser.
- `-workers=<N>`: Số luồng thực thi fuzzing song song.
- Expected exceptions được harness bỏ qua có kiểm soát: `ParseError`, `UnicodeDecodeError`, `ValueError` và `OSError`; các exception khác vẫn phải để Atheris ghi nhận.

## 5. Quy Trình Trích Xuất Log & Thu Hoạch Crash
- Khi phát hiện crash, Atheris sẽ tự động ghi file artifact `crash-<hash>` hoặc `leak-<hash>`.
- Hướng dẫn đưa file crash vào thư mục `tests/fuzzing/crashes/` và chạy tính năng minimize để chuyển giao cho phân tích Root Cause (Phần G).

## 6. Conditional scope pivot (S2.10)

Main scope `TextDocumentParser` remains locked. The pivot requires all three verified conditions: a 24–48 hour main-target run, no new verified bugs after triage, and the coverage threshold approved/configured in D/E. The machine-readable decision and owner/evidence contract is [`s2-10-conditional-scope-pivot.json`](artifacts/s2-10-conditional-scope-pivot.json). Current Docker runtime is unavailable, so the artifact records `PENDING_GATE`/`BLOCKED_RUNTIME`; no pivot campaign was executed. Pivot targets are separately scoped to JSON/FormData REST API (`documents/serialisers.py`, `documents/views.py`), `documents/matching.py`, Tesseract OCR/Exif, optional PDF/PNG header dictionaries, and structure-aware fuzzing only when a parser schema exists.

