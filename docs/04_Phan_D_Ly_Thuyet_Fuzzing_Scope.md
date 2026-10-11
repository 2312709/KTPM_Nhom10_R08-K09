# PHẦN D: CƠ SỞ LÝ THUYẾT FUZZING & XÁC ĐỊNH PHẠM VI

**Đề tài:** Paperless-ngx v2.12.1 × Fuzz Testing
**Môn học:** Kiểm thử Phần mềm
**Nhóm thực hiện:** Nhóm 10
**Vai trò phụ trách:** Thành viên D

## 1. Cơ sở lý thuyết

Fuzz testing (fuzzing) là kiểm thử tự động bằng cách đưa vào chương trình nhiều dữ liệu bất thường, không hợp lệ hoặc được biến đổi từ dữ liệu mẫu, rồi theo dõi lỗi thực thi và vi phạm các điều kiện đúng đắn. Khác với kiểm thử ví dụ cố định, fuzzing khám phá nhiều biến thể đầu vào mà người viết test khó liệt kê trước.

Một chiến dịch thường gồm: chuẩn bị seed corpus → tạo/đột biến đầu vào → gọi fuzz target → quan sát phản hồi (như độ phủ và crash) → thu nhỏ, tái hiện và phân tích sự cố. Fuzzing có thể phân loại theo mức hiểu biết mã nguồn (black-box, grey-box, white-box) và cách tạo đầu vào (mutation-based hoặc generation-based).

Dự án dùng **grey-box, coverage-guided fuzzing** với Atheris (dựa trên libFuzzer): harness gọi target lặp lại, còn phản hồi độ phủ giúp hướng các lần sinh dữ liệu tiếp theo tới những đường thực thi mới. Mô hình hiện tại thiên về biến đổi byte; chưa phải fuzzing theo grammar của CSV hay một định dạng tài liệu phức tạp. Sanitizer là kỹ thuật hữu ích khi fuzzing mã native, nhưng không được xem là bằng chứng đã bật hoặc là tiêu chí duy nhất của chiến dịch Python này.

## 2. Lý do lựa chọn cho Paperless-ngx

Paperless-ngx tiếp nhận và xử lý tài liệu từ nhiều nguồn; dữ liệu văn bản lỗi định dạng có thể tác động tới đọc tệp, giải mã, tạo nội dung xem trước và tài nguyên tạm. Fuzzing tập trung vào parser giúp kiểm tra đầu vào biên và bất thường một cách lặp lại, đồng thời giảm phạm vi so với fuzz toàn bộ hệ thống gồm API, hàng đợi, cơ sở dữ liệu và OCR.

Target được chọn là `TextDocumentParser` trong `src/paperless/parsers/text.py`, phù hợp với triển khai hiện có tại `tests/fuzzing/fuzz_parser.py`. Harness ghi bytes vào tệp tạm, gọi `parse()`, `get_text()` và `get_thumbnail()` với MIME `text/plain`; engine Atheris cung cấp vòng lặp fuzz. Đây là phép thử độ bền của parser, không đại diện cho kiểm thử đầy đủ khả năng bảo mật hay độ tin cậy của toàn bộ Paperless-ngx.

## 3. Phạm vi kiểm thử

| Trong phạm vi (In-scope) | Ngoài phạm vi (Out-of-scope) |
| --- | --- |
| Đầu vào bytes cho tệp văn bản; ký tự/byte không chuẩn, nội dung dài hoặc có cấu trúc bất thường trong giới hạn chiến dịch. Harness hiện bỏ qua đầu vào rỗng. | PDF, ảnh, email, tệp nén và các parser khác; OCR/Tesseract, Poppler, Pikepdf. |
| Đường xử lý `TextDocumentParser`: đọc và giải mã tệp, `parse()`, kết quả `get_text()`, tạo thumbnail qua Pillow. | Luồng nghiệp vụ hoàn chỉnh: upload/API, consumer/Celery, Redis, PostgreSQL, giao diện Angular và phân quyền. |
| Xử lý lỗi đầu vào, lỗi thực thi bất ngờ, vòng đời parser và dọn dẹp tệp/thư mục tạm. | Kiểm thử tải/phân tán quy mô lớn, fuzz kernel, kiểm thử xâm nhập, hay kết luận về lỗ hổng của toàn sản phẩm. |

Tham số chiến dịch như số lượt chạy, độ dài đầu vào tối đa, timeout và số worker phải được giới hạn, ghi nhận và tái lập theo hướng dẫn thực thi tại `tests/fuzzing/README.md`. Giới hạn `-max_len` là giới hạn chiến dịch, không phải bảo đảm parser an toàn với mọi kích thước tệp.

## 4. Giả định và rủi ro

- Môi trường chạy dùng phiên bản Paperless-ngx và dependency đã khóa theo tài liệu dự án; môi trường fuzz được cô lập, không dùng dữ liệu tài liệu thật hoặc bí mật.
- Fuzzing có thể tốn CPU, bộ nhớ và dung lượng do vòng lặp dài hoặc tạo artifact. Cần giới hạn thời gian, kích thước đầu vào và tài nguyên; theo dõi tiến trình, dọn corpus/crash sau khi lưu bằng chứng cần thiết.
- Thay đổi phiên bản Python, Atheris, Pillow hoặc mã parser có thể làm khác độ phủ và khả năng tái hiện; cần ghi commit, cấu hình, seed corpus và lệnh chạy.
- Atheris phát hiện lỗi thực thi mà target bộc lộ; một chiến dịch không crash không chứng minh không có lỗi. Rò rỉ bộ nhớ/tài nguyên cần được theo dõi riêng, không suy ra chỉ từ việc không có crash.
- Crash có thể phụ thuộc môi trường hoặc không ổn định. Lưu input gây lỗi, lệnh và log; thu nhỏ testcase rồi tái hiện độc lập trước khi kết luận nguyên nhân.

## 5. Tiêu chí đánh giá Pass/Fail

**Bất biến mong đợi (Pass):**

1. Với đầu vào trong chiến dịch, parser hoàn tất hoặc từ chối dữ liệu không hợp lệ bằng lỗi xử lý dự kiến; không phát sinh exception ngoài dự kiến hay tiến trình bị dừng bất thường.
2. Kết quả trích xuất có kiểu dữ liệu phù hợp; khi tạo được thumbnail, đường dẫn đầu ra tồn tại và ảnh được ghi ở định dạng WebP.
3. Parser và harness dọn dẹp tài nguyên tạm sau mỗi lần gọi, kể cả khi có lỗi.
4. Chiến dịch chạy theo giới hạn đã công bố, lưu cấu hình/log cần thiết và các input gây lỗi để có thể tái hiện.

**Fail / cần phân tích:** crash hoặc exception ngoài danh sách xử lý dự kiến; treo/timeout; cạn tài nguyên; thumbnail hỏng; hoặc tài nguyên tạm không được dọn dẹp. Mỗi phát hiện cần được lưu, tối giản và tái hiện trước khi phân loại.

Kết luận Pass chỉ áp dụng cho target, corpus, cấu hình và số lượt chạy đã ghi nhận. Không có crash trong một lần chạy hữu hạn không phải bằng chứng tuyệt đối rằng parser hay toàn hệ thống không còn lỗi. Tài liệu này nêu tiêu chí đánh giá, không báo cáo kết quả chiến dịch; số liệu và phân tích crash thuộc Phần G.

## Tài liệu tham chiếu

- `docs/Khung_Bao_Cao_Tong_Ket_Master.md` — cấu trúc và yêu cầu Phần IV.
- `docs/01_Phan_A_Tong_Quan_He_Thong.md`, `docs/02_Phan_B_Kien_Truc_He_Thong.md` — hệ thống và vị trí xử lý tài liệu.
- `tests/fuzzing/README.md`, `tests/fuzzing/fuzz_parser.py` — công cụ, cách chạy và fuzz target.
- `src/paperless/parsers/text.py` — hành vi `TextDocumentParser`.
- `fuzz_testing_guide.md` — tài liệu fuzzing do người dùng cung cấp.
