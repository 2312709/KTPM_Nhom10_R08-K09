# PHẦN E: THIẾT KẾ FUZZ TARGET & XÂY DỰNG SEED CORPUS

**Đề tài:** Paperless-ngx v2.12.1 × Fuzz Testing
**Nhóm thực hiện:** Nhóm 10
**Vai trò phụ trách:** Thành viên C – Corpus & Test Design
**Fuzz target hiện tại:** `TextDocumentParser` (`src/paperless/parsers/text.py`)

## 1. Mục tiêu và giới hạn của thiết kế

Phần này xác định dữ liệu đầu vào, điều kiện chạy, các bất biến cần theo dõi và danh mục seed ban đầu cho harness Atheris tại `tests/fuzzing/fuzz_parser.py`.

Theo phân công, corpus ban đầu gồm các tệp PDF/PNG chuẩn, nhỏ hơn 30 KB. Tuy nhiên, harness hiện tại luôn ghi mỗi đầu vào thành tệp `.txt`, truyền MIME `text/plain` và gọi `TextDocumentParser`. Vì vậy, nội dung PDF/PNG trong corpus được xem là **chuỗi byte đầu vào**, không phải tài liệu được xử lý bởi PDF parser hoặc image parser. Corpus này không kiểm thử OCR, giải mã PDF hay giải mã ảnh. Muốn kiểm thử các parser tương ứng cần thay đổi phạm vi/harness và phối hợp với Thành viên B; phần này không tự ý sửa harness.

**Import precedence của harness:** `tests/fuzzing/fuzz_parser.py` thử import `paperless_text.parsers.TextDocumentParser` trước; nếu nhận `ImportError` thì fallback sang `paperless.parsers.text.TextDocumentParser`. `documents.parsers.ParseError` được import riêng từ `src/documents/parsers.py`.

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
4. Thư mục corpus tồn tại; sau khi hoàn tất bước staging, bản sao tại `/tmp/fuzzing/corpus/` phải đọc được bởi container `webserver`.
5. Mỗi seed ban đầu là PDF hoặc PNG theo chữ ký định dạng và có kích thước dưới 30 KB. Đầu vào do fuzzer sinh sau đó bị giới hạn bằng `-max_len`.
6. Chiến dịch chạy trong môi trường thử nghiệm cô lập, có giới hạn thời gian/tài nguyên; không dùng tài liệu thật hoặc dữ liệu nhạy cảm.

### 2.3. Invariants kỳ vọng và điều kiện cần phân tích

| ID | Invariant kỳ vọng (Pass) | Dấu hiệu Fail / cần phân tích |
| --- | --- | --- |
| INV-01 | Payload rỗng được bỏ qua; payload khác rỗng được xử lý mà không làm tiến trình dừng bất thường. | Crash, tiến trình bị dừng, hoặc treo/timeout. |
| INV-02 | Parser hoàn tất hoặc từ chối dữ liệu bằng ngoại lệ dự kiến (`ParseError`, `UnicodeDecodeError`, `ValueError`, `OSError`) mà harness hiện bắt. | Ngoại lệ không dự kiến thoát khỏi target hoặc lỗi native làm dừng tiến trình. |
| INV-03 | Sau khi parse thành công, `get_text()` trả về `str`. Với dữ liệu văn bản lỗi UTF-8, helper hiện tại thay byte lỗi bằng ký tự thay thế; byte NUL bị loại khỏi nội dung. | Kiểu trả về không phù hợp hoặc lỗi ngoài dự kiến khi truy cập kết quả. |
| INV-04 | Khi tạo thumbnail thành công, đường dẫn trả về tồn tại, là tệp ảnh WebP trong thư mục tạm của parser. | Không tạo được tệp, tệp hỏng/không đúng định dạng, hoặc lỗi không dự kiến. |
| INV-05 | Thư mục tạm của parser được dọn khi thoát context manager; tệp payload tạm được xóa trong `finally`, kể cả khi xảy ra lỗi. | Tài nguyên/tệp tạm còn sót sau lần gọi. |
| INV-06 | Với `produce_archive=False`, target không yêu cầu tạo bản PDF archive. | Phát sinh artifact archive ngoài thiết kế hoặc lỗi khi không có archive. |

Harness hiện gọi `parse()`, `get_text()` và `get_thumbnail()`, đồng thời có khối dọn dẹp. Các điều kiện INV-03–INV-06 là hợp đồng mong đợi cần được quan sát/kiểm chứng; harness hiện chưa có assertion riêng để xác nhận tất cả chúng trong từng lượt fuzz. Một chiến dịch không crash không chứng minh parser hoặc toàn bộ Paperless-ngx không còn lỗi.

## 3. Seed Corpus ban đầu

Các tệp dưới đây được chọn từ fixture kiểm thử đang có trong repository, không tải thêm dữ liệu bên ngoài. Bản sao phục vụ fuzzing được đặt trong `tests/fuzzing/corpus/`; manifest audit đầy đủ MIME, kích thước, SHA-256 và mục đích là [`tests/fuzzing/artifacts/s1-2-corpus-audit.json`](../tests/fuzzing/artifacts/s1-2-corpus-audit.json).

| Seed | MIME | Kích thước (byte) | SHA-256 (abbrev.; full in manifest) | Mục đích |
| --- | --- | ---: | --- | --- |
| `seed-01-simple.pdf` | `application/pdf` | 22.926 | `1093cf6e...d1ff2ab` | PDF cơ sở một trang |
| `seed-02-even-page.pdf` | `application/pdf` | 3.386 | `56ccc378...d2f1c5d6` | Biên PDF nhiều trang/chẵn |
| `seed-03-rtl.pdf` | `application/pdf` | 11.911 | `57560ca0...f801e687` | Văn bản RTL/Unicode |
| `seed-04-simple.png` | `image/png` | 7.913 | `1f29412f...a949821` | Ảnh PNG cơ sở |
| `seed-05-noalpha.png` | `image/png` | 6.414 | `08b1f932...e866c31d` | PNG không alpha |
| `seed-06-mail-first.pdf` | `application/pdf` | 6.714 | `0083afa8...64cdbef` | PDF mẫu thư |
| `seed-07-mail-sample.png` | `image/png` | 7.057 | `fd9f82d7...52b094ac` | Ảnh mẫu thư |
| `seed-08-no-dpi.png` | `image/png` | 6.980 | `9203f9ec...e69c1d6d` | PNG không metadata DPI |

Tổng cộng có 8 seed PDF/PNG; kích thước lớn nhất là 22.926 byte, nhỏ hơn ngưỡng 30.000 byte. SHA-256 trong bảng được viết rút gọn để dễ đọc; giá trị đầy đủ nằm trong manifest audit. Ngoài 8 seed, thư mục hiện có 47 file generated hash-named từ các phiên trước; chúng được giữ nguyên và không được tính vào seed manifest. Các fixture được giữ nguyên nội dung khi sao chép. Phần mở rộng giúp nhận biết định dạng seed, nhưng harness không dùng phần mở rộng đó để chọn parser.

## 4. Phân tích biên và quy trình chạy ổn định

### 4.1. Các điểm biên

- Đầu vào rỗng: harness bỏ qua, không đi vào parser.
- Đầu vào rất ngắn (1 byte) và dữ liệu nhị phân: kiểm tra luồng giải mã/đọc tệp; PDF/PNG được coi là byte của tệp văn bản.
- UTF-8 không hợp lệ, BOM UTF-8/UTF-16 và byte NUL: kiểm tra nhánh chuẩn hóa văn bản của `read_file_handle_unicode_errors`.
- Biên chiều dài: giữ seed ban đầu dưới 30 KB và giới hạn payload fuzz bằng `-max_len=30720`.
- Đầu vào lặp lại/đột biến: theo dõi crash, treo, tăng tài nguyên và việc dọn tệp tạm.

### 4.2. Chạy thử harness trong 30 phút

Điều kiện chạy theo hướng dẫn Phần F: Docker Compose đã khởi động và container `webserver` đang hoạt động. Vì `docker-compose.yml` không mount repository vào `webserver`, trước khi chạy phải stage harness và corpus vào vùng tạm của container (các lệnh này chỉ sao chép artifact hiện có, không sửa 55 file corpus trong repository):

```bash
docker compose exec webserver mkdir -p /tmp/fuzzing
docker compose cp tests/fuzzing/. webserver:/tmp/fuzzing/
```

Lệnh seed-only 30 phút dưới đây truyền trực tiếp đúng 8 file `seed-*`, không truyền 47 generated input; `-max_len=30720` giới hạn mọi payload do fuzzer sinh ở 30 KiB (30 × 1024), phù hợp với yêu cầu kích thước seed/campaign:

```bash
docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py \
  -max_total_time=1800 \
  -max_len=30720 \
  /tmp/fuzzing/corpus/seed-01-simple.pdf \
  /tmp/fuzzing/corpus/seed-02-even-page.pdf \
  /tmp/fuzzing/corpus/seed-03-rtl.pdf \
  /tmp/fuzzing/corpus/seed-04-simple.png \
  /tmp/fuzzing/corpus/seed-05-noalpha.png \
  /tmp/fuzzing/corpus/seed-06-mail-first.pdf \
  /tmp/fuzzing/corpus/seed-07-mail-sample.png \
  /tmp/fuzzing/corpus/seed-08-no-dpi.png
```

Để chạy merged corpus (8 seed + 47 generated input), dùng đầy đủ lệnh sau với thư mục đã stage. Lệnh này truyền cả 8 seed và 47 generated input hiện có trong `/tmp/fuzzing/corpus/`:

```bash
docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py \
  -max_total_time=1800 \
  -max_len=30720 \
  /tmp/fuzzing/corpus/
```

Hai chế độ chỉ tham chiếu file hiện có; không tạo bản sao seed hay viết lại generated input.

Ghi nhận phiên chạy riêng: thời điểm bắt đầu/kết thúc, commit đang kiểm thử, lệnh và tham số, trạng thái container, lượt chạy/coverage do Atheris báo cáo, CPU/bộ nhớ nếu theo dõi được, cùng mọi crash/timeout/artifact. Chỉ kết luận ổn định trong phạm vi target, corpus và cấu hình đã chạy; không diễn giải việc không có crash thành bằng chứng tuyệt đối về độ an toàn.

**Trạng thái phiên chạy 30 phút:** Chưa ghi nhận kết quả trong tài liệu này. Cần chạy lệnh trên trong môi trường Docker và lưu kết quả quan sát; không tự điền kết luận khi chưa có bằng chứng.

## 5. Tài liệu liên quan

- `docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md` – phạm vi, giả định và tiêu chí Pass/Fail.
- `tests/fuzzing/fuzz_parser.py` – cách harness chuyển payload vào `TextDocumentParser`.
- `tests/fuzzing/README.md` – môi trường, lệnh chạy và tham số Atheris.
- `src/paperless/parsers/text.py`, `src/paperless/parsers/utils.py` – hành vi parser văn bản và giải mã byte.
- `src/paperless/tests/parsers/test_text_parser.py` – kiểm thử hợp đồng parser văn bản.
