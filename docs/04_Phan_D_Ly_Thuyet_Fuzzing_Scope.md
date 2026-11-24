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

## 3. Chức năng kiểm thử, số lượng đầu vào và lý do chọn kỹ thuật

### 3.1. Các chức năng được kiểm thử

Harness `tests/fuzzing/fuzz_parser.py` ghi từng đầu vào bytes vào một tệp `.txt` tạm, rồi gọi các thao tác sau trên `TextDocumentParser`:

| Thao tác | Nội dung được kiểm tra | Rủi ro fuzzing hướng tới |
| --- | --- | --- |
| `parse(document_path, mime_type="text/plain", ...)` | Đọc và giải mã nội dung tệp văn bản theo đường xử lý của parser. Ở nhánh context manager, harness truyền `produce_archive=False`; ở nhánh fallback dùng `cleanup()`, harness gọi `parse()` không có tham số này vì triển khai cũ không hỗ trợ nó. | Byte không hợp lệ, nội dung biên hoặc bất thường làm phát sinh lỗi ngoài dự kiến khi đọc/giải mã. |
| `get_text()` | Lấy nội dung văn bản parser đã xử lý. | Lỗi khi truy cập kết quả sau parse hoặc kết quả không đúng kiểu mong đợi. |
| `get_thumbnail(document_path, mime_type="text/plain")` | Đọc nội dung để dựng ảnh xem trước bằng Pillow và ghi thumbnail WebP. | Lỗi khi đọc nội dung cho thumbnail, dựng ảnh, ghi ảnh hoặc xử lý trường hợp tệp lớn. |

Đây là kiểm thử độ bền của ba thao tác trên với cùng một nội dung đầu vào, không phải ba đầu vào độc lập. Harness bỏ qua đầu vào rỗng, coi `ParseError`, `UnicodeDecodeError`, `ValueError` và `OSError` là các trường hợp đầu vào không hợp lệ hoặc lỗi I/O đã dự kiến, đồng thời để lỗi ngoài danh sách này nổi lên để Atheris ghi nhận. Với triển khai hiện tại, parser được dùng qua context manager (`with TextDocumentParser()`); nhánh fallback của harness vẫn hỗ trợ triển khai cũ dùng `cleanup()`. Mỗi lần gọi đều tạo tệp tạm và xóa tệp trong `finally`.

### 3.2. Có bao nhiêu đầu vào?

- **Số tham số đầu vào của fuzz target:** 1 — `data: bytes` truyền vào `TestOneInput(data)`.
- **Số lần thử trong một chiến dịch:** không có con số cố định; do `-runs=N` giới hạn. README fuzzing đưa `-runs=100000` làm ví dụ, không khẳng định đó là số lượt đã chạy hay số testcase khác nhau.
- **Số đầu vào khác nhau:** không thể suy ra chỉ từ `-runs`. Fuzzer có thể tạo biến thể giống nhau hoặc lặp lại; số lượt chạy là số lần thực thi target, không phải số lượng đầu vào duy nhất.
- **Độ dài đầu vào:** giới hạn bằng `-max_len`; chọn giới hạn phù hợp với tài nguyên và mục tiêu của chiến dịch. Bộ corpus hiện được README ghi nhận giới hạn 30 KB. Đầu vào rỗng bị harness bỏ qua.

Để chạy minh họa có kiểm soát, có thể bắt đầu với `-runs=10000 -max_len=30720 -workers=1`, rồi chỉ tăng số lượt/worker khi thời gian và tài nguyên cho phép. Đây là cấu hình đề xuất để lập kế hoạch, không phải kết quả benchmark; thời gian thực tế phụ thuộc máy, dependency và corpus. Khi báo cáo kết quả, cần ghi lệnh/cấu hình thực tế, số lượt hoàn tất, thời lượng và input gây lỗi nếu có.

### 3.3. Vì sao dùng fuzzing và kỹ thuật này giúp gì?

Parser nhận nội dung tệp do bên ngoài cung cấp, trong khi không thể liệt kê thủ công hết tổ hợp byte, độ dài và ký tự Unicode bất thường. Coverage-guided fuzzing phù hợp để tự động sinh/đột biến nhiều biến thể, rồi ưu tiên những biến thể đưa chương trình tới nhánh thực thi mới. Cách này bổ sung cho unit test với ví dụ cố định; nó không thay thế kiểm thử chức năng hoặc kiểm thử toàn luồng.

Lựa chọn grey-box, coverage-guided bằng Atheris/libFuzzer được chứng minh ở mức **phù hợp với target và có thể quan sát được trong triển khai**:

1. Harness gọi `atheris.Setup(sys.argv, TestOneInput)` và `atheris.Fuzz()`, đồng thời dùng `atheris.instrument_imports(include=["paperless_text", "paperless.parsers", "documents"])` để instrument có giới hạn trong các module target liên quan. Harness không gọi `instrument_all()`.
2. `TestOneInput` cấp dữ liệu bytes cho đúng parser văn bản được chọn và gọi tuần tự `parse()`, `get_text()` và `get_thumbnail()`. Do đó, kết luận của chiến dịch có thể truy về các thao tác cụ thể, thay vì fuzz toàn hệ thống không giới hạn.
3. Lỗi bất ngờ không bị nuốt trong handler các lỗi đầu vào dự kiến; Atheris có thể dừng và lưu artifact để tái hiện, thu nhỏ và phân tích.
4. Việc giới hạn `-runs`, `-max_len` và `-workers` cho phép cân bằng độ sâu khám phá với CPU, bộ nhớ, thời gian và artifact phát sinh.

Các điểm trên chứng minh harness thực sự dùng cơ chế coverage-guided và nhắm tới đường xử lý đã nêu; chúng **không chứng minh** chiến dịch đã tìm thấy lỗi, đạt một độ phủ cụ thể, hay parser an toàn tuyệt đối. Muốn chứng minh kết quả thực nghiệm cần có log chiến dịch và số liệu tương ứng.

### 3.4. Kiểm thử biên của `TextDocumentParser`
Target hiện tại không duyệt trang PDF và không gọi OCR; vì vậy các ca lặp theo số trang hoặc `PAPERLESS_OCR_MAX_PAGES` không được tính là độ phủ của S1.3. Các biên phù hợp với mã nguồn hiện tại là:
- **0 byte:** `TestOneInput` bỏ qua input rỗng trước khi khởi tạo parser.
- **1 byte và UTF-8 hợp lệ:** `parse()` hoàn tất, `get_text()` trả về chuỗi và `get_thumbnail()` có thể tạo WebP.
- **UTF-8 không hợp lệ:** lỗi giải mã dự kiến được harness bắt dưới dạng `UnicodeDecodeError`.
- **Trên 100.000 ký tự:** `get_thumbnail()` chỉ đọc phần đầu theo giới hạn `max_chars` của parser. Đây là kiểm tra parser-level ngoài chiến dịch fuzz chuẩn 30 KiB; không thể chạy bằng cấu hình `-max_len=30720`.
- **Trên 50 MiB:** parser chuyển sang thông báo preview tệp quá lớn; đây là kiểm tra parser-level ngoài chiến dịch fuzz chuẩn 30 KiB, không phải giới hạn `-max_len` của fuzzer.

### 3.5. Ưu điểm và nhược điểm

| Khía cạnh | Đánh giá |
| --- | --- |
| Ưu điểm | Tự động tạo nhiều biến thể mà khó viết tay; hướng tìm kiếm theo độ phủ; có thể phát hiện crash/exception bất ngờ; artifact có thể được lưu, thu nhỏ và chạy tái hiện; phù hợp với parser nhận bytes từ tệp. |
| Nhược điểm | Có thể tốn CPU, bộ nhớ, thời gian và dung lượng corpus/artifact; cần cấu hình giới hạn và môi trường ổn định; không đảm bảo bao phủ hết đầu vào/nhánh hoặc tìm được lỗi trong mọi lần chạy; kết quả có thể phụ thuộc seed, phiên bản và cấu hình. |
| Giới hạn phạm vi | Target chỉ là parser `text/plain` và các thao tác nêu trên; không kiểm tra PDF/ảnh/OCR, API upload, hàng đợi, cơ sở dữ liệu, phân quyền hay tích hợp của toàn Paperless-ngx. |
| Giới hạn kết luận | Không crash trong số lượt hữu hạn chỉ cho thấy chưa quan sát thấy crash với cấu hình/corpus đó; không phải bằng chứng không có lỗi hay chứng nhận an toàn bảo mật. |

Vì kỹ thuật tiêu tốn tài nguyên, chiến dịch nên tăng dần: chạy thử ít lượt với một worker, xác nhận harness hoạt động và dọn tệp tạm, sau đó mới tăng `-runs` hoặc số worker nếu có ngân sách. Giới hạn kích thước đầu vào và thời gian chạy, theo dõi mức dùng tài nguyên, lưu lại cấu hình/log cần thiết và chỉ giữ artifact cần điều tra.

## 4. Phạm vi kiểm thử

| Trong phạm vi (In-scope) | Ngoài phạm vi (Out-of-scope) |
| --- | --- |
| Đầu vào bytes cho tệp văn bản; ký tự/byte không chuẩn, nội dung dài hoặc có cấu trúc bất thường trong giới hạn chiến dịch. Harness hiện bỏ qua đầu vào rỗng. | PDF, ảnh, email, tệp nén và các parser khác; OCR/Tesseract, Poppler, Pikepdf. |
| Đường xử lý `TextDocumentParser`: đọc và giải mã tệp, `parse()`, kết quả `get_text()`, tạo thumbnail qua Pillow. | Luồng nghiệp vụ hoàn chỉnh: upload/API, consumer/Celery, Redis, PostgreSQL, giao diện Angular và phân quyền. |
| Xử lý lỗi đầu vào, lỗi thực thi bất ngờ, vòng đời parser và dọn dẹp tệp/thư mục tạm. | Kiểm thử tải/phân tán quy mô lớn, fuzz kernel, kiểm thử xâm nhập, hay kết luận về lỗ hổng của toàn sản phẩm. |

Tham số chiến dịch như số lượt chạy, độ dài đầu vào tối đa, timeout và số worker phải được giới hạn, ghi nhận và tái lập theo hướng dẫn thực thi tại `tests/fuzzing/README.md`. Giới hạn `-max_len` là giới hạn chiến dịch, không phải bảo đảm parser an toàn với mọi kích thước tệp.

## 5. Giả định và rủi ro

- Môi trường chạy dùng phiên bản Paperless-ngx và dependency đã khóa theo tài liệu dự án; môi trường fuzz được cô lập, không dùng dữ liệu tài liệu thật hoặc bí mật.
- Fuzzing có thể tốn CPU, bộ nhớ và dung lượng do vòng lặp dài hoặc tạo artifact. Cần giới hạn thời gian, kích thước đầu vào và tài nguyên; theo dõi tiến trình, dọn corpus/crash sau khi lưu bằng chứng cần thiết.
- Thay đổi phiên bản Python, Atheris, Pillow hoặc mã parser có thể làm khác độ phủ và khả năng tái hiện; cần ghi commit, cấu hình, seed corpus và lệnh chạy.
- Atheris phát hiện lỗi thực thi mà target bộc lộ; một chiến dịch không crash không chứng minh không có lỗi. Rò rỉ bộ nhớ/tài nguyên cần được theo dõi riêng, không suy ra chỉ từ việc không có crash.
- Crash có thể phụ thuộc môi trường hoặc không ổn định. Lưu input gây lỗi, lệnh và log; thu nhỏ testcase rồi tái hiện độc lập trước khi kết luận nguyên nhân.

## 6. Tiêu chí đánh giá Pass/Fail

**Tiêu chí tự động do harness kiểm tra:**

1. Với đầu vào trong chiến dịch, parser hoàn tất hoặc từ chối dữ liệu không hợp lệ bằng lỗi xử lý dự kiến; không phát sinh exception ngoài dự kiến hay tiến trình bị dừng bất thường.
2. Harness thực sự gọi tuần tự `parse()`, `get_text()` và `get_thumbnail()` theo nhánh parser tương ứng; các exception dự kiến được bỏ qua và exception khác được để Atheris ghi nhận.

**Tiêu chí thủ công/oracle cần kiểm tra bổ sung:**

1. Kết quả trích xuất có kiểu dữ liệu phù hợp; khi tạo được thumbnail, đường dẫn đầu ra tồn tại và ảnh được ghi ở định dạng WebP.
2. Parser và harness dọn dẹp tài nguyên tạm sau mỗi lần gọi, kể cả khi có lỗi.
3. Chiến dịch chạy theo giới hạn đã công bố, lưu cấu hình/log cần thiết và các input gây lỗi để có thể tái hiện.
4. Artifact crash/minimized input được bảo toàn và có thể chạy lại bằng đúng cấu hình.

**Fail / cần phân tích:** đối với harness là crash hoặc exception ngoài danh sách xử lý dự kiến, treo/timeout hoặc cạn tài nguyên; đối với oracle thủ công là thumbnail hỏng, kiểu kết quả không phù hợp, tài nguyên tạm không được dọn dẹp hoặc artifact không thể tái hiện. Mỗi phát hiện cần được lưu, tối giản và tái hiện trước khi phân loại.

Kết luận Pass chỉ áp dụng cho target, corpus, cấu hình và số lượt chạy đã ghi nhận. Không có crash trong một lần chạy hữu hạn không phải bằng chứng tuyệt đối rằng parser hay toàn hệ thống không còn lỗi. Tài liệu này nêu tiêu chí đánh giá, không báo cáo kết quả chiến dịch; số liệu và phân tích crash thuộc Phần G.

## Tài liệu tham chiếu

- `docs/Khung_Bao_Cao_Tong_Ket_Master.md` — cấu trúc và yêu cầu Phần IV.
- `docs/01_Phan_A_Tong_Quan_He_Thong.md`, `docs/02_Phan_B_Kien_Truc_He_Thong.md` — hệ thống và vị trí xử lý tài liệu.
- `tests/fuzzing/README.md`, `tests/fuzzing/fuzz_parser.py` — công cụ, cách chạy và fuzz target.
- `src/paperless/parsers/text.py` — hành vi `TextDocumentParser`.
- `fuzz_testing_guide.md` — tài liệu fuzzing do người dùng cung cấp.
