# PHẦN E: THIẾT KẾ FUZZ TARGET & XÂY DỰNG SEED CORPUS

**Đề tài:** Paperless-ngx v2.12.1 × Fuzz Testing
**Nhóm thực hiện:** Nhóm 10
**Vai trò phụ trách:** Thành viên C – Corpus & Test Design
**Fuzz targets hiện tại:** parser văn bản, matching engine, serializers và metadata/EXIF (`tests/fuzzing/fuzz_*.py`)

## 1. Mục tiêu và giới hạn của thiết kế

Phần này xác định dữ liệu đầu vào, điều kiện chạy, các bất biến cần theo dõi và danh mục seed cho bốn harness Atheris tại `tests/fuzzing/`.

Theo phân công, corpus ban đầu gồm các tệp PDF/PNG chuẩn, nhỏ hơn 30 KB. Tuy nhiên, harness hiện tại luôn ghi mỗi đầu vào thành tệp `.txt`, truyền MIME `text/plain` và gọi `TextDocumentParser`. Vì vậy, nội dung PDF/PNG trong corpus được xem là **chuỗi byte đầu vào**, không phải tài liệu được xử lý bởi PDF parser hoặc image parser. Corpus này không kiểm thử OCR, giải mã PDF hay giải mã ảnh. Muốn kiểm thử các parser tương ứng cần thay đổi phạm vi/harness và phối hợp với Thành viên B; phần này không tự ý sửa harness.

## 2. Test Model

### 2.1. Input

| Thành phần | Định nghĩa |
| --- | --- |
| Đầu vào của fuzz target | `data: bytes`, được Atheris cung cấp và đột biến từ seed corpus. |
| Biểu diễn trong harness | Mỗi payload khác rỗng được ghi vào tệp tạm có hậu tố `.txt`. |
| MIME truyền cho parser | Cố định là `text/plain`; không được suy ra từ phần mở rộng PDF/PNG của seed. |
| Kích thước chiến dịch đề xuất | `-max_len=30720` byte (30 × 1024); từng seed ban đầu đều nhỏ hơn 30.000 byte. |
| Các lớp dữ liệu cần bao phủ | PDF/PNG hợp lệ làm byte seed, nội dung rỗng, dữ liệu ngắn/biên, byte UTF-8 hợp lệ hoặc lỗi, BOM và byte NUL. Atheris tạo biến thể từ seed trong giới hạn chiến dịch. |

Payload rỗng hiện được `TestOneInput` bỏ qua trước khi khởi tạo parser. Các seed PDF/PNG chỉ cung cấp cấu trúc byte ban đầu; chúng không làm cho target chuyển sang MIME `application/pdf` hoặc `image/png`.

### 2.2. Preconditions

1. Chạy trong môi trường dự án đã khóa phiên bản; tài liệu dự án yêu cầu Python 3.11+, Atheris 2.3.0, Django, Pillow và Docker Engine.
2. Django settings được cấu hình; thư mục scratch của Paperless-ngx có thể ghi được.
3. Pillow và cấu hình font/codec WebP có thể tạo thumbnail; vùng lưu tệp tạm đủ dung lượng.
4. Thư mục corpus tồn tại và có thể đọc được bởi container `webserver`.
5. Mỗi seed ban đầu là PDF hoặc PNG theo chữ ký định dạng và có kích thước dưới 30 KB. Đầu vào do fuzzer sinh sau đó bị giới hạn bằng `-max_len`.
6. Chiến dịch chạy trong môi trường thử nghiệm cô lập, có giới hạn thời gian/tài nguyên; không dùng tài liệu thật hoặc dữ liệu nhạy cảm.

### 2.3. Invariants kỳ vọng và điều kiện cần phân tích

| ID | Invariant kỳ vọng (Pass) | Dấu hiệu Fail / cần phân tích |
| --- | --- | --- |
| INV-01 | Payload rỗng được bỏ qua; payload khác rỗng được xử lý mà không làm tiến trình dừng bất thường. | Crash, tiến trình bị dừng, hoặc treo/timeout. |
| INV-02 | Parser hoàn tất hoặc từ chối dữ liệu bằng ngoại lệ dự kiến (`ParseError`, `UnicodeDecodeError`, `ValueError`) mà harness hiện bắt. | Ngoại lệ không dự kiến thoát khỏi target hoặc lỗi native làm dừng tiến trình. |
| INV-03 | Sau khi parse thành công, `get_text()` trả về `str`. Với dữ liệu văn bản lỗi UTF-8, helper hiện tại thay byte lỗi bằng ký tự thay thế; byte NUL bị loại khỏi nội dung. | Kiểu trả về không phù hợp hoặc lỗi ngoài dự kiến khi truy cập kết quả. |
| INV-04 | Khi tạo thumbnail thành công, đường dẫn trả về tồn tại, là tệp ảnh WebP trong thư mục tạm của parser. | Không tạo được tệp, tệp hỏng/không đúng định dạng, hoặc lỗi không dự kiến. |
| INV-05 | Thư mục tạm của parser được dọn khi thoát context manager; tệp payload tạm được xóa trong `finally`, kể cả khi xảy ra lỗi. | Tài nguyên/tệp tạm còn sót sau lần gọi. |
| INV-06 | Với `produce_archive=False`, target không yêu cầu tạo bản PDF archive. | Phát sinh artifact archive ngoài thiết kế hoặc lỗi khi không có archive. |

Harness hiện gọi `parse()`, `get_text()` và `get_thumbnail()`, đồng thời có khối dọn dẹp. Các điều kiện INV-03–INV-06 là hợp đồng mong đợi cần được quan sát/kiểm chứng; harness hiện chưa có assertion riêng để xác nhận tất cả chúng trong từng lượt fuzz. Một chiến dịch không crash không chứng minh parser hoặc toàn bộ Paperless-ngx không còn lỗi.

## 3. Seed Corpus ban đầu

Các tệp dưới đây được chọn từ fixture kiểm thử đang có trong repository, không tải thêm dữ liệu bên ngoài. Bản sao phục vụ fuzzing được đặt trong `tests/fuzzing/corpus/`; bảng ghi kích thước tệp nguồn theo byte.

| Seed | Định dạng | Kích thước (byte) | Tệp nguồn trong repository |
| --- | --- | ---: | --- |
| `seed-01-simple.pdf` | PDF | 22.926 | `src/documents/tests/samples/simple.pdf` |
| `seed-02-even-page.pdf` | PDF | 3.386 | `src/documents/tests/samples/double-sided-even.pdf` |
| `seed-03-rtl.pdf` | PDF | 11.911 | `src/paperless/tests/samples/tesseract/rtl-test.pdf` |
| `seed-04-simple.png` | PNG | 7.913 | `src/documents/tests/samples/simple.png` |
| `seed-05-noalpha.png` | PNG | 6.414 | `src/documents/tests/samples/simple-noalpha.png` |
| `seed-06-mail-first.pdf` | PDF | 6.714 | `src/paperless/tests/samples/mail/first.pdf` |
| `seed-07-mail-sample.png` | PNG | 7.057 | `src/paperless/tests/samples/mail/sample.png` |
| `seed-08-no-dpi.png` | PNG | 6.980 | `src/paperless/tests/samples/tesseract/simple-no-dpi.png` |

Tổng cộng có 8 seed PDF/PNG; kích thước lớn nhất là 22.926 byte, nhỏ hơn ngưỡng 30.000 byte. Các fixture được giữ nguyên nội dung khi sao chép. Phần mở rộng giúp nhận biết định dạng seed, nhưng harness không dùng phần mở rộng đó để chọn parser.

### 3.1. Thống kê corpus hiện tại

Tại commit đang được rà soát, thư mục `tests/fuzzing/corpus/` có **55 file / 117.604 byte**, gồm 8 seed ban đầu và 47 input dạng hash do quá trình fuzzing bổ sung:

| Nhóm dữ liệu | Số file | Tổng kích thước | Mục đích |
| --- | ---: | ---: | --- |
| Seed PDF/PNG | 8 | 73.301 byte | Cung cấp cấu trúc đầu vào ban đầu, mỗi file dưới 30 KB |
| Input do fuzzer sinh | 47 | 44.303 byte | Lưu các biến thể giúp tái sử dụng đường thực thi đã khám phá |
| **Tổng cộng** | **55** | **117.604 byte** | Corpus dùng chung cho các campaign có giới hạn kích thước phù hợp |

Các file hash không có metadata tên gọi riêng; khi dùng làm bằng chứng cần ghi hash/tên file, kích thước và campaign đã sinh ra file đó. Corpus này không đồng nghĩa tất cả file được mọi harness xử lý cùng một cách.

## 4. Phân tích biên và quy trình chạy ổn định

### 4.1. Các điểm biên

- Đầu vào rỗng: harness bỏ qua, không đi vào parser.
- Đầu vào rất ngắn (1 byte) và dữ liệu nhị phân: kiểm tra luồng giải mã/đọc tệp; PDF/PNG được coi là byte của tệp văn bản.
- UTF-8 không hợp lệ, BOM UTF-8/UTF-16 và byte NUL: kiểm tra nhánh chuẩn hóa văn bản của `read_file_handle_unicode_errors`.
- Biên chiều dài: giữ seed ban đầu dưới 30 KB và giới hạn payload fuzz bằng `-max_len=30720`.
- Đầu vào lặp lại/đột biến: theo dõi crash, treo, tăng tài nguyên và việc dọn tệp tạm.

### 4.2. Chạy thử harness trong 30 phút

Điều kiện chạy theo hướng dẫn Phần F: Docker Compose đã khởi động và container `webserver` đang hoạt động. Lệnh chiến dịch 30 phút với giới hạn đầu vào 30 KiB:

```bash
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  -max_total_time=1800 \
  -max_len=30720 \
  /usr/src/paperless/tests/fuzzing/corpus/
```

Ghi nhận phiên chạy riêng: thời điểm bắt đầu/kết thúc, commit đang kiểm thử, lệnh và tham số, trạng thái container, lượt chạy/coverage do Atheris báo cáo, CPU/bộ nhớ nếu theo dõi được, cùng mọi crash/timeout/artifact. Chỉ kết luận ổn định trong phạm vi target, corpus và cấu hình đã chạy; không diễn giải việc không có crash thành bằng chứng tuyệt đối về độ an toàn.

**Trạng thái phiên chạy 30 phút:** Chưa ghi nhận kết quả trong tài liệu này. Cần chạy lệnh trên trong môi trường Docker và lưu kết quả quan sát; không tự điền kết luận khi chưa có bằng chứng.

## 5. Pivot targets và dữ liệu cấu trúc

Khi mở rộng phạm vi, nhóm dùng ba harness độc lập:

| Harness | Đối tượng | Mô hình dữ liệu |
| --- | --- | --- |
| `fuzz_matching.py` | `documents.matching.matches` | byte đầu: thuật toán/độ nhạy; phần còn lại tách thành pattern và document content |
| `fuzz_serializers.py` | bốn serializer: Tag, Correspondent, DocumentType, CustomField | `FuzzedDataProvider` sinh dict có cấu trúc, chuỗi Unicode và `matching_algorithm` trong `[-5, 15]`; sau đó thử raw JSON |
| `fuzz_metadata.py` | metadata/EXIF | byte blob ảnh dị dạng, MIME và tên tệp biên |

Từ điển tại `tests/fuzzing/dictionaries/` gồm `text.dict`, `pdf.dict`, `png.dict` và `json_api.dict`. Đây là token hỗ trợ mutation; không phải bằng chứng rằng parser PDF/OCR đã được chạy bởi `fuzz_parser.py`.

Các pivot target có fallback thuần Python/mock để CI cô lập không chết vì thiếu Atheris, DRF, `regex`, `rapidfuzz` hoặc `python-magic`. Khi báo cáo kết quả phải ghi rõ đang chạy implementation thật hay fallback.

## 6. Tài liệu liên quan

- `docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md` – phạm vi, giả định và tiêu chí Pass/Fail.
- `tests/fuzzing/fuzz_parser.py` – cách harness chuyển payload vào `TextDocumentParser`.
- `tests/fuzzing/README.md` – môi trường, lệnh chạy và tham số Atheris.
- `src/paperless/parsers/text.py`, `src/paperless/parsers/utils.py` – hành vi parser văn bản và giải mã byte.
- `src/paperless/tests/parsers/test_text_parser.py` – kiểm thử hợp đồng parser văn bản.
- `tests/fuzzing/fuzz_matching.py`, `fuzz_serializers.py`, `fuzz_metadata.py` – pivot harness và chiến lược sinh input.
