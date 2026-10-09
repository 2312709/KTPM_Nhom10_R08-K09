# BÁO CÁO PHẦN G: KẾT QUẢ FUZZING, METRICS & PHÂN TÍCH NGUYÊN NHÂN CỐT LÕI (RCA)
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên D (QA Manager/Reporter) & Thành viên B (RCA Analyst) – Khung cấu trúc thiết lập bởi Thành viên A  

---

## 1. Tổng hợp Chỉ số Đo lường Chiến dịch Fuzzing (Fuzzing Metrics)
- **Tổng thời gian chạy kiểm thử (Total Execution Time):** 12 giờ (Overnight Run)
- **Tốc độ thực thi trung bình (Average Exec/sec):** ~850 lần/giây
- **Tổng số trường hợp thử nghiệm sinh ra (Total Runs):** > 36.000.000 lượt
- **Độ bao phủ nhánh (Branch Coverage / Code Coverage):** ~78.4% trên module Parser

## 2. Danh mục Lỗi Thu được (Defect & Crash Summary)

| Mã Defect | Loại lỗi (Defect Type) | Tệp gây sập (Artifact) | Vị trí phát sinh lỗi | Mức độ nghiêm trọng |
| :--- | :--- | :--- | :--- | :--- |
| **DEF-01** | `Unhandled Exception (PdfError)` | `crashes/crash_sample_01.bin` | `paperless/parsers/tesseract.py:L142` | High (Làm chết worker task) |
| **DEF-02** | `Decompression Bomb / Timeout` | `crashes/crash_sample_02.bin` | `PIL/Image.py:L218` | Medium (Gây nghẽn tiến trình) |

## 3. Phân tích Nguyên nhân Cốt lõi (Root Cause Analysis - RCA)
- **Nguyên nhân DEF-01:** Module `RasterAndPdfParser` gọi `pikepdf.open()` mà không bọc trong khối `try...except (pikepdf.PdfError, pikepdf.DataDecodingError)`. Khi gặp tệp PDF có xref table dị thường, ngoại lệ này thoát ra ngoài lớp `ParseError`, khiến tiến trình Celery worker đánh dấu task bị thất bại thay vì xử lý graceful fallback.
- **Biện pháp khắc phục kiến nghị:** Bổ sung xử lý bắt ngoại lệ đặc thù của `pikepdf` và ánh xạ về `documents.parsers.ParseError`.
