# BÁO CÁO PHẦN E: THIẾT KẾ FUZZ TARGET & XÂY DỰNG SEED CORPUS
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên C (Corpus & Test Design) – Khung cấu trúc thiết lập bởi Thành viên A  

---

## 1. Thiết kế Test Model & Cấu trúc Fuzz Target
- **Fuzz Target API:** `tests/fuzzing/fuzz_parser.py:test_one_input(data: bytes)`
- **Đầu vào (Input Domain):** Mảng byte nhị phân ngẫu nhiên có độ dài từ 1 byte đến 1 MB.
- **Tiền điều kiện (Preconditions):** Môi trường có sẵn thư viện giải mã PDF và bộ OCR Tesseract.
- **Bất biến kỳ vọng (Expected Invariants):** Mọi đầu vào không hợp lệ đều phải được đóng gói trong `ParseError`.

## 2. Tiêu chuẩn Xây dựng Tập dữ liệu Mầm (Seed Corpus)
- **Yêu cầu kỹ thuật:**
  - Kích thước mỗi tệp nhỏ (< 30 KB) để tối ưu hóa tốc độ thực thi của Fuzzer (Executions per second).
  - Đa dạng về cấu trúc tệp:
    1. Tệp PDF tối giản chuẩn (`sample_simple.pdf`).
    2. Tệp PDF 2 trang có text layer (`sample_invoice.pdf`).
    3. Tệp ảnh PNG đơn sắc nhỏ gọn.
    4. Tệp ảnh TIFF độ phân giải chuẩn.

## 3. Danh mục Tệp tin trong Seed Corpus Ban đầu
Các tệp tin mầm được lưu trữ tại: `tests/fuzzing/corpus/`
- `sample_simple.pdf` (PDF hợp lệ tối giản chuẩn ISO 32000-1)
- `sample_invoice.pdf` (PDF tài liệu mẫu đại diện cho luồng scan hóa đơn)
