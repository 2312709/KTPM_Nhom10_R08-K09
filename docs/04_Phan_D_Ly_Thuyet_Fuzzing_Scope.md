# BÁO CÁO PHẦN D: CƠ SỞ LÝ THUYẾT FUZZING & XÁC ĐỊNH PHẠM VI (SCOPE)
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên D (Scrum Master & QA Manager) – Khung cấu trúc thiết lập bởi Thành viên A  

---

## 1. Cơ sở Lý thuyết về Kỹ thuật Kiểm thử Fuzzing (Fuzz Testing)
- **Định nghĩa:** Fuzz Testing (Fuzzing) là kỹ thuật kiểm thử tự động nạp các dữ liệu ngẫu nhiên, không hợp lệ hoặc dữ liệu đột biến (malformed/mutated inputs) với tần suất cực lớn vào chương trình mục tiêu nhằm phát hiện các hành vi bất thường, tràn bộ nhớ, rò rỉ tài nguyên hoặc sập tiến trình (Crash).
- **Phân loại Fuzzing áp dụng:** Coverage-guided Fuzzing sử dụng Atheris / LLVM libFuzzer.

## 2. Lý do Lựa chọn Kỹ thuật Fuzzing cho Paperless-ngx
- Paperless-ngx xử lý các tệp nhị phân phức tạp (PDF, TIFF, Image) do người dùng tải lên.
- Các bộ giải mã (Parsers) phụ thuộc vào các thư viện C/C++ cấp thấp (`pikepdf`, `poppler`, `leptonica`, `tesseract`). Lỗi phân tích cú pháp trong các thư viện này rất khó phát hiện qua kiểm thử đơn vị thông thường nhưng dễ dàng bị phơi bày bởi Fuzzing.

## 3. Xác định Phạm vi Kiểm thử (Scope) & Giới hạn
- **Trong phạm vi (In-Scope):**
  - Lớp `RasterAndPdfParser` tại `src/paperless/parsers/tesseract.py`.
  - Hàm kiểm tra định dạng `is_mime_type_supported` tại `src/documents/parsers.py`.
  - Luồng tiền xử lý tệp PDF và hình ảnh trước khi gọi OCR.
- **Ngoài phạm vi (Out-of-Scope):**
  - Giao diện người dùng Angular (Frontend UI).
  - Kết nối cơ sở dữ liệu và xác thực người dùng.

## 4. Các Giả định (Assumptions) & Rủi ro Tiềm ẩn (Risks)
- **Giả định:** Môi trường kiểm thử có đủ tài nguyên RAM và CPU để chạy Fuzzer liên tục (Overnight Run) mà không gây tắc nghẽn máy tính.
- **Rủi ro:** Fuzzer có thể tạo ra tệp PDF bomb làm cạn kiệt bộ nhớ (OOMKilled) của hệ thống host nếu không giới hạn bộ nhớ chặt chẽ.

## 5. Tiêu chí Đánh giá Pass/Fail (Test Invariants)
- **Pass (Hợp lệ):** Parser xử lý tệp thành công HOẶC phát hiện tệp lỗi và ném ra ngoại lệ `documents.parsers.ParseError` có kiểm soát.
- **Fail (Defect/Crash):** Xảy ra Segmentation Fault, Uncaught System Exception (`MemoryError`, `RecursionError`), hoặc tiến trình bị treo quá thời gian quy định (`Timeout > 10s`).
