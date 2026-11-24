# Thư mục lưu trữ Crash Artifacts từ Fuzzing (Sprint 2)

## 1. Mục đích

- Thư mục này dành cho các tệp crash/unhandled exception do Atheris/libFuzzer sinh ra (`crash-<hash>`, `leak-<hash>`) sau khi có raw log và provenance.
- Khi một crash được xác minh, mẫu đầu vào tối giản được lưu tại `tests/fuzzing/minimized_inputs/`.
- Quy trình triage, deduplication và schema unique-crash nằm tại `tests/fuzzing/artifacts/s2-3-crash-triage.json`.

## 2. Trạng thái hiện tại

- **Campaign/runtime**: `PENDING_RUNTIME`; Docker Desktop Linux engine chưa khả dụng.
- **Crash và unique crash**: `NOT_OBSERVED`; chưa có raw campaign log, exit code, stack trace hoặc reproduction evidence được xác minh.
- `tests/fuzzing/minimized_inputs/crash_sample_01.bin` chỉ là **unverified candidate/inventory**, không phải bằng chứng crash và chưa được dùng để kết luận “Zero Crash”.

Không được diễn giải `NOT_OBSERVED` hoặc `PENDING_RUNTIME` thành 0 crash, pass, hay không có lỗi. Chỉ cập nhật README sau khi artifact triage có bằng chứng runtime và checksum tương ứng.
