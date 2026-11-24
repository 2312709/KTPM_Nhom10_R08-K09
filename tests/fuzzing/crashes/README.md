# Thư mục lưu trữ Crash Artifacts từ Fuzzing (Sprint 2)

## 1. Mục đích
- Thư mục này dùng để lưu trữ các tệp gây dừng tiến trình (crash/unhandled exception) do Atheris / libFuzzer sinh ra (`crash-<hash>`, `leak-<hash>`).
- Khi phát hiện crash, mẫu đầu vào được tối giản (minimized) sẽ được lưu tại `tests/fuzzing/minimized_inputs/`.

## 2. Kết quả Chiến dịch Fuzz Testing (TextDocumentParser)
- **Tổng số lượt thử nghiệm**: > 10.000 executions + 5 phút fuzzing liên tục với bộ 55 seed files.
- **Trạng thái**: Không phát hiện Unhandled Exception / Memory Leak (Zero Crash).
- **Nguyên nhân kỹ thuật**: `TextDocumentParser` kế thừa từ `DocumentParser`, áp dụng hàm `read_file_handle_unicode_errors()` tự động xử lý ngoại lệ UTF-8 với chế độ fallback `errors="replace"`, giúp module duy trì tính sẵn sàng (Robustness) cao đối với dữ liệu nhị phân ngẫu nhiên.
