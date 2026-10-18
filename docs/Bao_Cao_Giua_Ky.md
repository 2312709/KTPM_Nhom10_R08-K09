# BÁO CÁO GIỮA KỲ

## ĐỀ TÀI KIỂM THỬ PHẦN MỀM

### PAPERLESS-NGX (R08) × FUZZ TESTING (K09)

- **Trường:** Đại học Đà Lạt
- **Khoa:** Công nghệ Thông tin
- **Môn học:** Kiểm thử Phần mềm
- **Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm
- **Nhóm thực hiện:** Nhóm 10
- **Mốc báo cáo:** 20/10/2026

---

## Mục lục

1. [Giới thiệu](#1-giới-thiệu)
2. [Mục tiêu và phạm vi báo cáo](#2-mục-tiêu-và-phạm-vi-báo-cáo)
3. [Triển khai và demo hệ thống](#3-triển-khai-và-demo-hệ-thống)
4. [Kiến trúc hệ thống](#4-kiến-trúc-hệ-thống)
5. [Tài liệu onboarding](#5-tài-liệu-onboarding)
6. [Kế hoạch áp dụng Fuzz Testing](#6-kế-hoạch-áp-dụng-fuzz-testing)
7. [Kết luận](#7-kết-luận)
8. [Tài liệu tham khảo](#8-tài-liệu-tham-khảo)

## 1. Giới thiệu

Paperless-ngx là hệ thống quản lý tài liệu điện tử, hỗ trợ tiếp nhận, lưu trữ, xử lý OCR và tìm kiếm toàn văn tài liệu. Đề tài kết hợp dự án R08 Paperless-ngx với kỹ thuật kiểm thử nâng cao K09 Fuzz Testing theo hướng dẫn môn học.

Fuzz testing được giới hạn vào một parser cụ thể để có thể mô tả rõ đầu vào, điều kiện xử lý và kết quả mong đợi; không xem chiến dịch này là kiểm thử toàn bộ ứng dụng hay đánh giá bảo mật tổng thể.

## 2. Mục tiêu và phạm vi báo cáo

Báo cáo giữa kỳ đáp ứng ba nội dung của mốc 20/10:

1. Trình bày demo Paperless-ngx chạy trên máy tính.
2. Giới thiệu kiến trúc hệ thống và hướng dẫn onboarding thành viên.
3. Nêu kế hoạch áp dụng fuzz testing, gồm phạm vi, giả định/rủi ro và tiêu chí đánh giá.

Báo cáo không trình bày kết quả chiến dịch fuzz, số liệu coverage, danh sách defect hoặc phân tích nguyên nhân gốc (RCA); các nội dung đó thuộc giai đoạn tổng kết sau khi có bằng chứng chạy thực tế.

## 3. Triển khai và demo hệ thống

### 3.1. Môi trường triển khai

Môi trường demo sử dụng Docker Compose để khởi động các dịch vụ của dự án. Các phiên bản và yêu cầu nền tảng theo tài liệu cấu hình của nhóm:

| Thành phần | Phiên bản/yêu cầu |
| --- | --- |
| Paperless-ngx | `v2.12.1` |
| Docker Engine | 24.0 trở lên |
| Docker Compose | v2.20 trở lên |
| Hệ điều hành được khuyến nghị | Ubuntu 22.04 LTS hoặc Windows 11 với WSL2 |
| Tài nguyên khuyến nghị | Từ 4 CPU, 8 GB RAM và 25 GB dung lượng trống |
| Cổng giao diện | `8000` |

Trong cấu hình Compose, các dịch vụ chính gồm `webserver`, `db` (PostgreSQL) và `broker` (Redis). Cần tạo cấu hình môi trường cục bộ từ `.env.example` trước khi khởi động; không đưa tệp `.env` hoặc thông tin bí mật vào repository.

### 3.2. Quy trình khởi động

Tại thư mục gốc repository:

```bash
cp .env.example .env
docker compose up -d
docker compose ps
```

Khi các dịch vụ ở trạng thái hoạt động, truy cập `http://localhost:8000`. Nếu đây là môi trường mới chưa có tài khoản quản trị, khởi tạo theo hướng dẫn cài đặt:

```bash
docker compose exec webserver python3 manage.py createsuperuser
```

Quy trình tái lập đầy đủ và các lưu ý cấu hình được trình bày trong [Phần C — Hướng dẫn cài đặt và demo](./03_Phan_C_Huong_Dan_Cai_Dat_Demo.md) và [Phần H — Hướng dẫn reproduce](./07_Phan_H_Huong_Dan_Reproduce.md).

### 3.3. Các luồng nghiệp vụ demo

Nhóm xác nhận hệ thống đã chạy thành công trên máy tính bằng Docker Compose. Trong buổi trình bày, các luồng demo tập trung vào thao tác cơ bản và chức năng quản lý tài liệu:

| STT | Luồng demo | Nội dung trình bày | Kết quả mong đợi |
| --- | --- | --- | --- |
| 1 | Đăng nhập và dashboard | Đăng nhập bằng tài khoản quản trị, mở trang tổng quan. | Truy cập thành công giao diện và hiển thị trang dashboard. |
| 2 | Nạp và xử lý tài liệu | Nạp tài liệu mẫu vào hệ thống, theo dõi quá trình xử lý. | Tài liệu xuất hiện trong danh sách; thông tin và nội dung OCR có thể kiểm tra. |
| 3 | Tìm kiếm toàn văn | Tìm một từ/cụm từ xuất hiện trong tài liệu đã nạp, mở kết quả phù hợp. | Hệ thống trả kết quả liên quan và cho phép mở tài liệu. |

Ảnh giao diện minh họa:

**Dashboard**

![Paperless-ngx dashboard](./assets/screenshots/dashboard.png)

**Danh sách tài liệu**

![Danh sách tài liệu Paperless-ngx](./assets/screenshots/documents-table.png)

**Kết quả tìm kiếm**

![Kết quả tìm kiếm Paperless-ngx](./assets/screenshots/search-results.png)

Các ảnh trên minh họa giao diện cho báo cáo; phần xác nhận chạy thành công dựa trên demo hệ thống của nhóm, không chỉ dựa trên ảnh chụp.

## 4. Kiến trúc hệ thống

### 4.1. Sơ đồ kiến trúc mức khái quát

```mermaid
flowchart LR
    User["Người dùng"] --> Browser["Trình duyệt<br/>Angular UI"]
    Browser -->|"HTTP / REST"| Web["Webserver<br/>Django API"]
    Web -->|"Truy vấn metadata"| DB[("PostgreSQL")]
    Web -->|"Gửi tác vụ nền"| Broker[("Redis Broker")]
    Consume["Thư mục consume"] --> Watcher["Consumer / Watcher"]
    Watcher -->|"Đưa tác vụ vào hàng đợi"| Broker
    Broker --> Worker["Celery Worker"]
    Worker --> Parser["Parser / OCR"]
    Parser --> Media[("Kho tài liệu")]
    Parser --> DB
    Worker -->|"Cập nhật tác vụ"| DB
```

### 4.2. Vai trò các thành phần

| Thành phần | Vai trò |
| --- | --- |
| Angular UI và REST API | Cung cấp giao diện cho người dùng và điểm truy cập của các ứng dụng tích hợp. |
| Django webserver | Xử lý yêu cầu web, xác thực và thao tác metadata của tài liệu. |
| Consumer/Watcher | Theo dõi nguồn tiếp nhận tài liệu và chuyển công việc xử lý vào hàng đợi. |
| Redis và Celery Worker | Redis làm broker; worker nhận tác vụ nền để xử lý tài liệu mà không chặn yêu cầu web. |
| Parser và OCR | Đọc/diễn giải nội dung tài liệu; OCR được áp dụng cho loại tài liệu phù hợp. |
| PostgreSQL và kho media | PostgreSQL lưu metadata/trạng thái; kho media lưu các tệp tài liệu. |

### 4.3. Luồng dữ liệu chính

1. Người dùng đưa tài liệu vào hệ thống qua giao diện hoặc thư mục tiếp nhận.
2. Webserver hoặc consumer tạo tác vụ xử lý; tác vụ nền được đưa qua Redis.
3. Celery Worker nhận công việc, đọc tệp và chuyển cho parser/OCR thích hợp.
4. Kết quả xử lý, metadata và trạng thái được lưu vào cơ sở dữ liệu; tệp được lưu trong media.
5. Người dùng tra cứu tài liệu qua giao diện và chức năng tìm kiếm.

Sơ đồ triển khai và phân tích module chi tiết hơn được trình bày trong [Phần B — Kiến trúc hệ thống và luồng dữ liệu](./02_Phan_B_Kien_Truc_He_Thong.md).

## 5. Tài liệu onboarding

Thành viên mới có thể dùng [Tài liệu Onboarding Nhóm 10](./Onboarding_Nhom10.md) để chuẩn bị môi trường và xác định các thư mục làm việc. Quy trình rút gọn:

1. Cài Git, Docker Engine và Docker Compose v2 (Windows sử dụng Docker Desktop/WSL2).
2. Clone repository, tạo `.env` từ `.env.example`.
3. Chạy `docker compose up -d`, kiểm tra dịch vụ bằng `docker compose ps`.
4. Truy cập `http://localhost:8000`, tạo tài khoản quản trị nếu cần.
5. Đọc các tài liệu kiến trúc, cài đặt và phần fuzzing trước khi chạy thử.

Các vị trí chính trong repository:

| Đường dẫn | Nội dung |
| --- | --- |
| `src/` | Backend Paperless-ngx và các parser. |
| `src-ui/` | Frontend Angular. |
| `tests/fuzzing/fuzz_parser.py` | Harness Atheris cho parser văn bản. |
| `tests/fuzzing/corpus/` | Seed corpus đầu vào. |
| `docs/` | Tài liệu phân tích, cài đặt, kiểm thử và báo cáo. |

## 6. Kế hoạch áp dụng Fuzz Testing

### 6.1. Mục tiêu và cơ sở lựa chọn

Fuzz testing tự động cung cấp cho chương trình nhiều biến thể đầu vào, bao gồm dữ liệu bất thường hoặc không hợp lệ, nhằm quan sát crash, lỗi xử lý, treo hoặc bất thường tài nguyên. Paperless-ngx tiếp nhận tài liệu từ nhiều nguồn; kiểm thử parser là cách tập trung vào ranh giới xử lý đầu vào mà không cần fuzz toàn bộ hệ thống phân tán. Cách làm này bổ sung cho unit test với các ví dụ cố định, không thay thế kiểm thử chức năng hay kiểm thử toàn luồng.

Nhóm chọn Atheris, một grey-box, coverage-guided fuzzer cho Python dựa trên libFuzzer. Lựa chọn này phù hợp với target Python hiện có: harness gọi `atheris.instrument_all()`, đăng ký `TestOneInput` bằng `atheris.Setup(...)`, rồi chạy `atheris.Fuzz()`. Bằng chứng trong mã harness cho thấy mỗi payload được đưa qua `TextDocumentParser` và các thao tác `parse()`, `get_text()` cùng `get_thumbnail()`; phản hồi độ phủ định hướng fuzzer khám phá các đường thực thi. Lỗi đầu vào dự kiến được xử lý riêng, còn lỗi ngoài danh sách này không bị nuốt để có thể được ghi nhận và tái hiện. Đây là bằng chứng về cách triển khai và phạm vi kiểm thử, không phải kết quả cho thấy đã phát hiện lỗi hay đạt độ phủ cụ thể. Cơ sở lý thuyết và giới hạn kỹ thuật được trình bày trong [Phần D](./04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md).

### 6.2. Phạm vi kiểm thử

| Nội dung | Mô tả |
| --- | --- |
| Đối tượng kiểm thử | `TextDocumentParser` tại `src/paperless/parsers/text.py`. |
| Harness | `tests/fuzzing/fuzz_parser.py`. |
| Input mỗi lần gọi | Một tham số `data: bytes` do Atheris cung cấp; harness ghi payload khác rỗng vào tệp tạm `.txt`. Đầu vào rỗng bị bỏ qua. |
| Số lượt và số input khác nhau | `-runs=N` giới hạn số lần thực thi target, không phải số input duy nhất. Lệnh chiến dịch dự kiến ở mục 6.6 hiện giới hạn bằng `-max_total_time=1800` giây; số lượt thực tế sẽ lấy từ log Atheris sau khi chạy. Chưa có số liệu chạy thực tế tại mốc này. |
| MIME | Cố định `text/plain`. |
| Các lời gọi được fuzz | `parse()`, `get_text()` và `get_thumbnail()`. |
| Trong phạm vi | Đọc/giải mã văn bản; byte bất thường; tạo thumbnail; ngoại lệ và dọn dẹp tài nguyên tạm. |
| Ngoài phạm vi | PDF/image parser, OCR, API, Celery end-to-end, cơ sở dữ liệu và fuzz toàn hệ thống. |
| Độ dài đầu vào dự kiến | Tối đa 30 KiB (`-max_len=30720`) cho chiến dịch được mô tả trong Phần E; đây là giới hạn cấu hình dự kiến, không phải kết quả đo. |

Corpus có seed với phần mở rộng PDF/PNG; tuy nhiên harness dùng cùng MIME `text/plain`, nên nội dung các seed này chỉ là chuỗi byte đầu vào của parser văn bản. Chúng không chứng minh PDF parser, image parser hoặc OCR đã được fuzz.

### 6.3. Tiền điều kiện và giả định

- Docker Compose đã khởi động và container `webserver` đang hoạt động.
- Mã nguồn và dependency chạy fuzz đúng phiên bản được tài liệu dự án pin; Atheris và các thư viện cần thiết đã có trong môi trường chạy.
- Thư mục corpus đọc được; thư mục scratch có thể ghi; tài nguyên ổ đĩa đủ cho tệp tạm và artifact.
- Chiến dịch chạy trong môi trường local cô lập, không dùng tài liệu thật, dữ liệu nhạy cảm hoặc dịch vụ công khai.
- Harness hiện bỏ qua payload rỗng và bắt một số ngoại lệ xử lý dự kiến (`ParseError`, `UnicodeDecodeError`, `ValueError`); exception ngoài danh sách không được xem là pass mặc định.

### 6.4. Rủi ro và biện pháp kiểm soát

| Rủi ro | Biện pháp |
| --- | --- |
| CPU/bộ nhớ tăng trong khi fuzz | Giới hạn thời lượng, kích thước input và số worker; theo dõi tài nguyên trong lúc chạy. |
| Tệp tạm hoặc crash artifact chiếm dung lượng | Dùng giới hạn chiến dịch; lưu artifact cần thiết trước khi dọn dữ liệu phát sinh. |
| Khó tái hiện lỗi giữa các môi trường | Ghi commit, phiên bản runtime/dependency, seed corpus, lệnh và tham số; giữ input gây lỗi. |
| Diễn giải quá mức kết quả không crash | Giới hạn kết luận vào target, corpus, cấu hình và thời lượng đã chạy; không xem đó là chứng minh không có lỗi. |
| Nhầm seed PDF/PNG thành kiểm thử parser tương ứng | Ghi rõ MIME thực tế là `text/plain`; không tuyên bố đã kiểm thử PDF/image/OCR. |

### 6.5. Ưu điểm và hạn chế của kỹ thuật

| Khía cạnh | Đánh giá |
| --- | --- |
| Ưu điểm | Tự động tạo/đột biến nhiều dữ liệu biên khó liệt kê thủ công; phản hồi độ phủ ưu tiên nhánh mới; lỗi có thể được lưu thành artifact, thu nhỏ và tái hiện; tập trung vào parser giúp giới hạn phạm vi và tài nguyên so với fuzz toàn hệ thống. |
| Hạn chế | Tốn CPU, bộ nhớ, thời gian và dung lượng cho corpus/artifact; cần giới hạn lượt chạy, độ dài đầu vào và số worker; phụ thuộc môi trường, phiên bản và seed; không đảm bảo bao phủ hết đầu vào/nhánh hoặc tìm thấy lỗi. Một chiến dịch không crash không chứng minh phần mềm không có lỗi. |

### 6.6. Quy trình thực thi dự kiến

Sau khi xác nhận container hoạt động, chạy chiến dịch có giới hạn theo lệnh:

```bash
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py \
  -max_total_time=1800 \
  -max_len=30720 \
  /usr/src/paperless/tests/fuzzing/corpus/
```

Ghi nhận commit, ngày/giờ, lệnh đầy đủ, tham số, số lượt chạy/coverage mà Atheris báo cáo, tài nguyên nếu có theo dõi, cùng crash hoặc timeout. Kết quả chiến dịch sẽ được tổng hợp riêng sau khi chạy; báo cáo giữa kỳ này trình bày kế hoạch chứ không tự tạo số liệu.

### 6.7. Tiêu chí đánh giá

| Đánh giá | Tiêu chí |
| --- | --- |
| **Pass** | Mỗi input trong giới hạn được xử lý hoặc bị từ chối bằng ngoại lệ dự kiến; không có crash, exception bất thường hoặc treo; thumbnail tạo thành công là tệp WebP hợp lệ; tài nguyên tạm được dọn dẹp. |
| **Fail / cần phân tích** | Crash, exception ngoài dự kiến, timeout/treo, cạn tài nguyên, thumbnail không hợp lệ hoặc tệp/thư mục tạm còn sót. |
| **Bằng chứng** | Lưu log, lệnh/tham số, phiên bản và input gây lỗi; tái hiện độc lập và tối giản testcase trước khi phân loại defect. |

Pass chỉ áp dụng cho phiên fuzz, phạm vi input và cấu hình đã ghi nhận. Một chiến dịch hữu hạn không chứng minh parser hay toàn bộ Paperless-ngx hoàn toàn không có lỗi.

## 7. Kết luận

Tại mốc giữa kỳ, nhóm đã triển khai và demo Paperless-ngx chạy thành công trên máy tính. Báo cáo trình bày kiến trúc cùng luồng dữ liệu chính, cung cấp đầu mối onboarding, đồng thời xác định target, phạm vi, giả định/rủi ro và tiêu chí đánh giá cho kế hoạch fuzz testing bằng Atheris. Các kết quả fuzz, metrics và phân tích defect sẽ được báo cáo ở giai đoạn tổng kết sau khi có dữ liệu thực nghiệm.

## 8. Tài liệu tham khảo

1. Bản phân công và hướng dẫn đề tài môn Kiểm thử Phần mềm, [docs/assets/ban_phan_cong_de_tai.md](./assets/ban_phan_cong_de_tai.md).
2. [README nhóm](../README_NHOM10.md) và [README upstream](../README_UPSTREAM.md).
3. [Phần B — Kiến trúc hệ thống](./02_Phan_B_Kien_Truc_He_Thong.md).
4. [Phần C — Hướng dẫn cài đặt và demo](./03_Phan_C_Huong_Dan_Cai_Dat_Demo.md).
5. [Phần D — Cơ sở lý thuyết Fuzzing và Scope](./04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md).
6. [Phần E — Thiết kế Fuzz Target và Seed Corpus](./05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md).
7. [Tài liệu Onboarding Nhóm 10](./Onboarding_Nhom10.md).
8. [README thực thi fuzzing](../tests/fuzzing/README.md) và mã harness [`fuzz_parser.py`](../tests/fuzzing/fuzz_parser.py).
