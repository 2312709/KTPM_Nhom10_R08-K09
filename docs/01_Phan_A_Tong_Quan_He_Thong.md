# BÁO CÁO PHẦN A: TỔNG QUAN HỆ THỐNG PAPERLESS-NGX
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên A – System Architect & Packager  

---

## 1. Giới thiệu & Mục tiêu Hệ thống Paperless-ngx

### 1.1. Bối cảnh và Mục tiêu Tổng thể
**Paperless-ngx** là một hệ thống quản lý tài liệu điện tử mã nguồn mở (Open-source Document Management System - DMS) được phát triển và cộng đồng hóa dựa trên dự án gốc *Paperless* (và nhánh kế thừa *Paperless-ng*). Sứ mệnh của Paperless-ngx là giải quyết triệt để bài toán văn phòng không giấy tờ (Paperless Office): lập chỉ mục số hóa toàn bộ hóa đơn, hợp đồng, chứng từ và thư từ giấy thông qua quy trình nhận dạng quang học (OCR) tự động, phân tích máy học (Machine Learning) và lưu trữ tập trung có khả năng tra cứu tức thời.

Hệ thống cung cấp một giải pháp toàn diện bao gồm:
- **Tiếp nhận tài liệu đa kênh (Multi-channel Ingestion):** Tự động quét thư mục đệm (`consume/`), lắng nghe webhook upload từ Web UI/Mobile App qua REST API, hoặc tự động tải email định kỳ qua giao thức IMAP.
- **Quy trình OCR & Tiền xử lý thông minh (OCR & Document Pipeline):** Tích hợp công cụ Tesseract OCR, Poppler, Pikepdf và ImageMagick để chuyển hóa các tài liệu scan (PDF, TIFF, PNG, JPEG) thành tệp PDF/A lưu trữ chuẩn có lớp văn bản (text layer) khả tích.
- **Học máy phân loại tự động (Automated Classification):** Sử dụng thuật toán học máy (Scikit-learn) để tự động học hỏi từ thói quen của người dùng, từ đó tự động gán Người gửi (Correspondent), Loại tài liệu (Document Type), và Thẻ (Tags).
- **Tìm kiếm toàn văn (Full-Text Search - FTS):** Tích hợp công cụ lập chỉ mục tìm kiếm (Whoosh) cho phép tìm kiếm chính xác theo từng từ ngữ xuất hiện trong nội dung OCR, siêu dữ liệu (metadata), ngày tháng và người gửi.
- **Phân quyền và bảo mật (RBAC & Multi-user):** Hỗ trợ quản lý người dùng, nhóm người dùng, xác thực hai lớp (2FA), phân quyền chi tiết trên từng tài liệu và đối tượng quản lý.

```mermaid
graph LR
    subgraph Input ["Kênh tiếp nhận (Ingestion)"]
        Scanner["Máy quét / Folder: consume/"]
        WebUser["Người dùng Web UI / REST API"]
        Email["Hộp thư điện tử (IMAP)"]
    end

    subgraph Core ["Hạt nhân Paperless-ngx Engine"]
        Consumer["Consumer & Pipeline Dispatcher"]
        ParserOCR["Parsers & Tesseract OCR Engine"]
        MLClassifier["Machine Learning Classifier"]
        SearchIndex["Whoosh FTS Search Index"]
    end

    subgraph Storage ["Tầng Lưu trữ Bền vững"]
        MediaFiles[("Kho tệp tin: media/ (Archive & Original)")]
        DB[("PostgreSQL Database (Metadata, Users, Logs)")]
    end

    Scanner --> Consumer
    WebUser --> Consumer
    Email --> Consumer

    Consumer --> ParserOCR
    ParserOCR --> MLClassifier
    MLClassifier --> SearchIndex
    
    ParserOCR --> MediaFiles
    MLClassifier --> DB
    SearchIndex --> DB
```

---

## 2. Định vị Hệ thống trong Quy trình Kiểm thử Phần mềm Chuẩn mực

Dựa trên cơ sở lý thuyết **Chương 1 (Giới thiệu về Kiểm thử Phần mềm)** và **Bài thực hành 1 & 2**, hệ thống Paperless-ngx được nhóm phân tích theo các chuẩn mực kỹ thuật sau:

### 2.1. Chuỗi Nhân quả Lỗi trong Hệ thống (Fault → Error → Failure)
Theo chuẩn Hệ thống tin cậy (Reliability Systems), sự cố phần mềm trong Paperless-ngx tuân theo chuỗi nhân quả 3 mắt xích:
- **Sai sót (Human Error):** Lập trình viên hiểu nhầm đặc tả tệp PDF (ví dụ: giả định cấu trúc bảng chéo XRef luôn tuân thủ chuẩn ISO 32000-1) hoặc lập trình thiếu kiểm tra kích thước bộ đệm phân tích ảnh trong C++.
- **Khiếm khuyết / Lỗi tĩnh (Fault / Defect):** Đây là ví dụ rủi ro ở parser PDF/ảnh; không phải kết quả đã quan sát. Fuzz target hiện tại của repository là `TextDocumentParser` trong `src/paperless/parsers/text.py`, được gọi bởi `tests/fuzzing/fuzz_parser.py` với MIME `text/plain`.
- **Sai lệch trạng thái (State Error):** Trong quá trình thực thi, tiến trình bóc tách tệp bị tràn bộ đệm (Buffer Overflow), rò rỉ bộ nhớ (Memory Leak), hoặc nhận đối tượng rỗng `None` thay vì đối tượng văn bản.
- **Hỏng hóc quan sát được (Failure):** Celery Worker bị sập đột ngột (Worker Crash), tiến trình bị `SIGSEGV` (Segmentation Fault), hệ thống phản hồi HTTP 500 Internal Server Error hoặc treo vô hạn (Hung/Denial of Service).

### 2.2. Phân định Xác minh (Verification) và Thẩm định (Validation)
Theo định nghĩa chuẩn:
- **Xác minh (Verification - "Chúng ta có xây dựng đúng sản phẩm không?"):**
  - Đảm bảo mã nguồn bóc tách tài liệu thực thi đúng theo thiết kế kỹ thuật: trong phạm vi fuzz hiện tại, `TextDocumentParser.parse()` đọc text UTF-8, `get_text()` trả về text và `get_thumbnail()` sinh WebP; các luồng `RasterAndPdfParser`/OCR là phạm vi tích hợp riêng.
  - Được thực hiện thông qua: Unit Testing, Static Code Analysis (Mypy, Ruff), Fuzz Testing trên các module độc lập.
- **Thẩm định (Validation - "Chúng ta có xây dựng sản phẩm đúng không?"):**
  - Đảm bảo hệ thống đáp ứng đúng nhu cầu nghiệp vụ thực tế của người dùng: Văn phòng số hóa tài liệu có thể tìm kiếm lại các hóa đơn tiền điện, hợp đồng mua bán với độ chính xác OCR tiếng Việt cao, giảm thiểu thao tác nhập liệu thủ công.
  - Được thực hiện thông qua: Acceptance Testing, User Scenario Testing, Demo trực tiếp trên giao diện Angular UI.

### 2.3. Ánh xạ Hệ thống theo Mô hình chữ V (V-Model) & 4 Cấp độ Kiểm thử

```mermaid
graph TD
    subgraph PhatTrien ["Pha Phát triển (Development)"]
        Req["Đặc tả Yêu cầu Nghiệp vụ (DMS Requirements)"]
        Arch["Thiết kế Kiến trúc Hệ thống (Container Architecture)"]
        Detail["Thiết kế Chi tiết Module (Parsers, Consumer, Models)"]
        Code["Mã hóa (Python/Django & Angular)"]
    end

    subgraph KiemThu ["Pha Kiểm thử (Testing)"]
        Acceptance["Kiểm thử Chấp nhận (Acceptance Testing)"]
        SystemTest["Kiểm thử Hệ thống (System Testing - Functional, Load, Recovery, Security)"]
        IntegrationTest["Kiểm thử Tích hợp (Integration Testing - Django + Redis + Celery + DB)"]
        UnitTest["Kiểm thử Đơn vị & Fuzz Testing (Unit & Parser Fuzzing)"]
    end

    Req -.->|Thẩm định (Validation)| Acceptance
    Arch -.->|Kiểm định (Verification)| SystemTest
    Detail -.->|Kiểm định (Verification)| IntegrationTest
    Code -.->|Kiểm định (Verification)| UnitTest

    Req --> Arch --> Detail --> Code
    Code --> UnitTest --> IntegrationTest --> SystemTest --> Acceptance
```

1. **Cấp độ Kiểm thử Đơn vị (Unit Testing):** Kiểm tra từng hàm độc lập: `is_mime_type_supported()`, kiểm tra biểu thức chính quy tách ngày tháng (`regex.py`), kiểm tra tính hợp lệ của model.
2. **Cấp độ Kiểm thử Tích hợp (Integration Testing):** Kiểm tra sự ăn khớp giữa các khối: Web Server đẩy task vào Redis Broker, Celery Worker tiếp nhận task và đọc/ghi dữ liệu vào PostgreSQL.
3. **Cấp độ Kiểm thử Hệ thống (System Testing - Trọng tâm Lab 5):** Đánh giá toàn bộ hệ thống tích hợp chạy trên Docker:
   - *Kiểm thử chức năng hệ thống (Functional System Testing):* Thực thi trọn vẹn luồng Upload -> OCR -> Index -> Search.
   - *Kiểm thử chịu tải (Load Testing):* Đánh giá 50 yêu cầu đồng thời truy xuất API tài liệu.
   - *Kiểm thử hồi phục (Recovery Testing):* Đánh giá khả năng bảo toàn dữ liệu khi container bị tắt đột ngột.
   - *Kiểm thử an toàn (Security Testing):* Xác thực quyền truy cập API nhạy cảm.
4. **Cấp độ Kiểm thử Chấp nhận (Acceptance Testing):** Người dùng cuối thử nghiệm số hóa tài liệu thực tế trong môi trường sản xuất.

### 2.4. Phân loại Kiểm thử Tĩnh (Static) và Kiểm thử Động (Dynamic)
- **Kiểm thử Tĩnh (Static Testing):** Rà soát đặc tả tài liệu, chạy linter `ruff`, kiểm tra kiểu tĩnh `mypy --strict`, soát lỗi bảo mật bằng `bandit` mà không cần thực thi chương trình.
- **Kiểm thử Động (Dynamic Testing):** Thực thi phần mềm với dữ liệu cụ thể: Chạy bộ unit test của Django (`manage.py test`), kịch bản kiểm thử API bằng Python `requests` (Lab 5), và **chiến dịch Fuzz Testing động có dẫn hướng độ bao phủ (Coverage-guided Dynamic Fuzzing - K09)**.

---

## 3. Các Actors & Use Cases Chính của Hệ thống

### 3.1. Phân loại Actors
Hệ thống Paperless-ngx tương tác với 4 đối tượng tác nhân (Actors) chính:

| STT | Tác nhân (Actor) | Bản chất | Vai trò và Trách nhiệm trong Hệ thống |
| :---: | :--- | :--- | :--- |
| **1** | **User (Standard User)** | Human Actor | Người dùng thông thường: Đăng nhập hệ thống, tải tài liệu lên, tìm kiếm, chỉnh sửa siêu dữ liệu (tags, types), xem trước và tải về tài liệu đã xử lý. |
| **2** | **Admin (System Administrator)** | Human Actor | Quản trị viên cấp cao: Quản lý người dùng, nhóm quyền, cấu hình quy trình tự động hóa (Workflows), kiểm tra nhật ký lỗi (System Logs), quản lý cấu hình hệ thống. |
| **3** | **System Consumer / Worker** | Automated System Actor | Tiến trình nền tự động (Celery Worker / File Watcher): Theo dõi thư mục `consume/`, tải email định kỳ, thực thi pipeline OCR, trích xuất text, sinh thumbnail và cập nhật chỉ mục tìm kiếm. |
| **4** | **Third-party / API Client** | Machine Actor | Ứng dụng di động (Paperless Mobile) hoặc hệ thống bên thứ ba tương tác với Paperless-ngx thông qua REST API (sử dụng Token Authentication hoặc Session). |

### 3.2. Bảng Ma trận Use Cases Chính

| Mã UC | Tên Use Case | Tác nhân chính | Mô tả nghiệp vụ | Module / Tệp nguồn đảm nhiệm | Điểm nhạy cảm với Kiểm thử (QA Focus) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UC01** | **Đăng nhập & Xác thực** | User, Admin | Xác thực danh tính qua username/password hoặc Token API. | `src/paperless/auth.py`, `src/paperless/views.py` | Kiểm tra brute-force, CSRF, Token expiration (Lab 5 Security). |
| **UC02** | **Tải lên Tài liệu (Direct Upload)** | User, API Client | Tải tệp tài liệu lên qua Web UI Form hoặc `POST /api/documents/post_document/`. | `src/documents/views.py`, `src/documents/serialisers.py` | Kiểm tra kích thước tệp, Content-Type giả mạo, multipart parsing. |
| **UC03** | **Tiêu thụ Tệp tự động (File Ingestion)** | System Worker | Nhận diện tệp xuất hiện trong thư mục `consume/`, kiểm tra tính toàn vẹn và nạp vào hàng đợi Celery. | `src/documents/consumer.py`, `src/documents/tasks.py` | Xử lý khóa tệp (file lock), race conditions khi file chưa copy xong. |
| **UC04** | **Phân tích Định dạng & OCR (Parse & OCR)** | System Worker | Nhận diện MIME Type, gọi bộ parser tương ứng, bóc tách trang, gọi Tesseract OCR để rút trích text. | `src/documents/parsers.py`, `src/paperless/parsers/tesseract.py` | Đây là luồng hệ thống liên quan; **fuzz target hiện tại** là `TextDocumentParser` (`src/paperless/parsers/text.py`) với MIME `text/plain`, không phải fuzz trực tiếp PDF/image parser. |
| **UC05** | **Phân loại Học máy (Auto Classification)** | System Worker | Dựa trên văn bản OCR, mô hình Scikit-Learn phân loại và tự gán Correspondent, Document Type, Tags. | `src/documents/classifier.py`, `src/documents/matching.py` | Xử lý chuỗi Unicode dị thường, ký tự đặc biệt, văn bản rỗng. |
| **UC06** | **Tìm kiếm Toàn văn (Full-Text Search)** | User, API Client | Tìm kiếm văn bản theo từ khóa thông qua Whoosh Search Engine, hỗ trợ toán tử AND, OR, NOT. | `src/documents/search/backends/`, `src/documents/views.py` | Injection trong câu truy vấn, hiệu năng tìm kiếm với chuỗi độ dài cực lớn. |
| **UC07** | **Quản lý Siêu dữ liệu (CRUD Metadata)** | User, Admin | Thêm, sửa, xóa nhãn (Tags), Người gửi (Correspondents), Loại tài liệu (Document Types). | `src/documents/views.py`, `src/documents/models.py` | Ràng buộc khóa ngoại, tính toàn vẹn dữ liệu (Data Integrity). |
| **UC08** | **Xem trước & Tải về (Preview/Download)** | User, API Client | Xem trước hình ảnh thumbnail hoặc file PDF gốc/lưu trữ thông qua trình duyệt. | `src/documents/views.py` | Directory Traversal (LFI), MIME Content-Disposition header. |

### 3.3. Sơ đồ Use Case Tổng quan Hệ thống
```mermaid
flowchart TD
    subgraph Actors ["Tác nhân (Actors)"]
        U([User]):::actor
        A([Admin]):::actor
        W([System Worker]):::actor
        C([API Client]):::actor
    end

    subgraph System ["Hệ thống Paperless-ngx"]
        UC01["UC01: Đăng nhập & Xác thực"]
        UC02["UC02: Tải lên Tài liệu (UI/API)"]
        UC03["UC03: Tiêu thụ Tệp đệm (consume/)"]
        UC04["UC04: Phân tích Định dạng & OCR"]
        UC05["UC05: Phân loại Học máy (ML Classifier)"]
        UC06["UC06: Tìm kiếm Toàn văn (Full-Text Search)"]
        UC07["UC07: Quản lý Siêu dữ liệu (Tags, Types)"]
        UC08["UC08: Xem trước & Tải về (Preview)"]
        UC09["UC09: Cấu hình Hệ thống & Quản lý Logs"]
    end

    U --> UC01
    U --> UC02
    U --> UC06
    U --> UC07
    U --> UC08

    A --> UC01
    A --> UC07
    A --> UC09

    C --> UC01
    C --> UC02
    C --> UC06
    C --> UC08

    W --> UC03
    UC03 --> UC04
    UC04 --> UC05
    UC04 --> UC08
    UC05 --> UC06

    classDef actor fill:#f9f0ff,stroke:#6b21a8,stroke-width:2px;
```

### 3.4. Hình ảnh Minh họa Giao diện các Nghiệp vụ Cốt lõi

Nhằm cung cấp góc nhìn trực quan phục vụ công tác kiểm thử hộp đen và kiểm thử giao diện người dùng, các hình ảnh nghiệp vụ cốt lõi của Paperless-ngx được tổng hợp dưới đây:

#### 1. Giao diện Đăng nhập & Bảng Điều khiển (Dashboard - UC01)
Nơi hiển thị tổng quan số lượng tài liệu, hàng đợi tác vụ nền, và các lối tắt nhanh tới nhãn, người gửi:
![Giao diện Dashboard Quản trị](assets/screenshots/dashboard.png)

#### 2. Giao diện Quản lý & Xem trước Danh sách Tài liệu (UC02, UC04, UC08)
Danh sách tài liệu đã qua pipeline nạp và trích xuất OCR, hỗ trợ các chế độ hiển thị bảng và thẻ xem trước thumbnail:
![Quản lý Danh sách Tài liệu](assets/screenshots/documents-table.png)

#### 3. Giao diện Chỉnh sửa Siêu dữ liệu & Chi tiết Nội dung OCR (UC07)
Màn hình cho phép kiểm tra nội dung văn bản trích xuất được từ OCR, gán thẻ (Tags), phân loại loại tài liệu và người gửi:
![Chỉnh sửa Tài liệu và Nội dung OCR](assets/screenshots/editing.png)

#### 4. Giao diện Tìm kiếm Toàn văn (Full-Text Search - UC06)
Hỗ trợ tìm kiếm theo từ khóa nằm sâu trong tệp PDF/ảnh, hiển thị đoạn trích dẫn (highlighted snippets) tương ứng:
![Giao diện Tìm kiếm Toàn văn](assets/screenshots/search-results.png)

#### 5. Giao diện Tự động hóa Quy trình Nghiệp vụ (Workflows - UC09)
Thiết lập quy trình kích hoạt tự động theo điều kiện (Trigger - Action) khi có tài liệu mới được tiếp nhận:
![Cấu hình Quy trình Nghiệp vụ Tự động](assets/screenshots/workflow.png)

---

## 4. Cấu trúc Thư mục Mã nguồn Gốc `paperless-ngx/` & Bản đồ Module

Toàn bộ mã nguồn hệ thống được nhóm lưu trữ và phân tích trực tiếp tại thư mục **`paperless-ngx/`** (được quản lý như kho mã nguồn gốc System Under Test - SUT). Codebase được tổ chức theo kiến trúc ứng dụng Django chuẩn hóa kết hợp Frontend Single Page Application (SPA) bằng Angular:

```text
paperless-ngx/                 # THƯ MỤC MÃ NGUỒN GỐC CỦA HỆ THỐNG (ROOT SUT CODEBASE)
├── .github/                   # Cấu hình GitHub Actions CI/CD workflows
├── docker/                    # Kịch bản triển khai & compose templates chính thức
│   ├── compose/               # Mẫu docker-compose (postgres, mariadb, sqlite)
│   └── rootfs/                # Cấu hình tiến trình khởi động container (s6-overlay)
├── docs/                      # Tài liệu Sphinx chính thức của dự án Paperless-ngx
├── scripts/                   # Các script bảo trì, build và kiểm tra hệ thống nội bộ
├── src-ui/                    # Toàn bộ mã nguồn Frontend (Angular 17+, TypeScript)
│   ├── src/app/components/    # Các thành phần UI (dashboard, document-list, etc.)
│   └── src/app/services/      # Các dịch vụ gọi API REST Backend
├── src/                       # Mã nguồn Backend hạt nhân (Python / Django)
│   ├── manage.py              # CLI điều khiển chính của Django
│   ├── paperless/             # Cấu hình lõi Django Project & các tiện ích nền
│   │   ├── settings/          # Cài đặt cấu hình môi trường, DB, Redis, Celery
│   │   ├── celery.py          # Khởi tạo Celery Application & Task Queue
│   │   ├── auth.py            # Cơ chế xác thực, token, multi-factor auth
│   │   ├── parsers/           # Sub-package chứa các bộ Parser độc lập
│   │   │   ├── registry.py    # Quản lý đăng ký các lớp Parser được hỗ trợ
│   │   │   ├── tesseract.py   # Lớp RasterAndPdfParser (parser tích hợp/OCR; có thể là target pivot trong tương lai)
│   │   │   ├── text.py        # Phân tích tệp văn bản thuần (Plain text)
│   │   │   └── mail.py        # Phân tích tệp thư điện tử EML/MSG
│   │   └── urls.py            # Định tuyến URL tổng thể
│   ├── documents/             # Ứng dụng Django chính (documents app)
│   │   ├── admin.py           # Quản trị Django Admin site
│   │   ├── classifier.py      # Bộ phân loại tài liệu tự động (Scikit-learn)
│   │   ├── consumer.py        # Lớp Consumer điều phối toàn bộ Ingestion Pipeline
│   │   ├── filters.py         # Bộ lọc tài liệu cho Django REST Framework
│   │   ├── models.py          # Định nghĩa các ORM Models (Document, Tag, etc.)
│   │   ├── parsers.py         # Interface trừu tượng DocumentParser & ParseError
│   │   ├── serialisers.py     # Bộ tuần tự hóa dữ liệu (DRF Serializers)
│   │   ├── tasks.py           # Các Celery Tasks chạy nền (consume_file, index...)
│   │   └── views.py           # API ViewSets xử lý các yêu cầu HTTP từ Client
│   ├── paperless_mail/        # Ứng dụng tích hợp IMAP / Email parsing
│   └── paperless_testing/     # Các fixture và tiện ích phục vụ test nội bộ
├── Dockerfile                 # Đặc tả đóng gói Container đa tầng (Multi-stage build)
├── pyproject.toml             # Đặc tả gói, runtime dependencies và cấu hình linter
└── uv.lock                    # Khóa phiên bản chi tiết của hệ sinh thái Python
```

### Các Tệp Nguồn Trọng Tâm Trực Tiếp Phục Vụ Kiểm Thử Nằm trong `paperless-ngx/`:
1. **`paperless-ngx/src/documents/parsers.py`:**
   - Cung cấp lớp cơ sở trừu tượng `DocumentParser(LoggingMixin)`. Mọi parser chuyên biệt đều phải kế thừa lớp này và hiện thực các phương thức:
     - `get_thumbnail(self, path, mime_type)`
     - `parse(self, document_path, mime_type, file_name=None)`
     - `get_optimised_thumbnail(self, path, mime_type)`
   - Định nghĩa ngoại lệ `ParseError`, được harness xem là expected exception cùng với `UnicodeDecodeError`, `ValueError` và `OSError`. Harness không nuốt các exception khác để Atheris ghi nhận.
2. **Fuzz target hiện tại `src/paperless/parsers/text.py`:**
   - `tests/fuzzing/fuzz_parser.py` thử import theo đúng thứ tự: trước tiên `paperless_text.parsers.TextDocumentParser`, nếu `ImportError` thì fallback sang `paperless.parsers.text.TextDocumentParser`. `documents.parsers.ParseError` được import riêng để nhận diện expected exception.
   - `tesseract.py` vẫn là parser PDF/ảnh của luồng nghiệp vụ và có thể là target pivot có điều kiện; không phải target chính của harness hiện tại.
3. **`paperless-ngx/src/documents/consumer.py`:**
   - Chứa lớp `Consumer`: Thực hiện tiếp nhận tệp, giải mã tên file, xác định MIME Type, khởi tạo parser tương ứng từ `get_parser_registry()`, gọi `parse()`, lưu tài liệu vào thư mục `media/`, tạo bản ghi trong Database và kích hoạt tín hiệu lập chỉ mục.

---

## 5. Danh mục Dependencies & Công nghệ Hạt nhân

| Thành phần kiến trúc | Công nghệ sử dụng | Phiên bản chuẩn | Vai trò & Mục đích sử dụng |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | Python / Django | Python 3.11+ / Django 5.x | Xây dựng kiến trúc MVC, quản lý ORM, xác thực, API REST backend. |
| **API Architecture** | Django REST Framework | DRF 3.15+ | Cung cấp giao diện API RESTful chuẩn định dạng JSON cho Web UI và Client. |
| **Database** | PostgreSQL | PostgreSQL 16-alpine | Hệ cơ sở dữ liệu quan hệ lưu trữ Metadata, Users, Tags, Permissions và logs. |
| **Task Queue & Broker** | Celery & Redis | Celery 5.x / Redis 7-alpine | Xử lý hàng đợi bất đồng bộ: Ingestion, OCR, Re-indexing, ML training. |
| **OCR Engine** | Tesseract OCR | Tesseract 5.x (leptonica) | Rút trích ký tự quang học đa ngôn ngữ từ hình ảnh và tài liệu scan. |
| **PDF Manipulation** | pikepdf & pdf2image | pikepdf 8.x, poppler-utils | Thao tác trên cấu trúc tệp PDF (ghép trang, bóc tách trang, chuyển đổi sang ảnh). |
| **Image Processing** | Pillow (PIL Fork) | Pillow 10.x | Thư viện xử lý ảnh nhị phân: xoay ảnh, tiền xử lý độ tương phản, sinh thumbnail. |
| **Machine Learning** | Scikit-learn | Scikit-learn 1.4+ | Mô hình huấn luyện phân loại tự động tag/correspondent theo nội dung văn bản. |
| **Search Engine** | Whoosh | Whoosh 2.7+ | Bộ máy tìm kiếm toàn văn nhúng (Embedded Full-Text Search Engine). |
| **Frontend Framework** | Angular | Angular 17+ (TypeScript) | Giao diện người dùng Web SPA hiện đại, tương tác mượt mà, phản hồi thời gian thực qua WebSocket. |
| **Supervisor & Packaging** | Docker & s6-overlay | Docker Engine 24+ / Compose v2 | Quản lý vòng đời container, giám sát tiến trình webserver và celery worker song song. |

---

## 6. Luồng Dữ liệu (Data Flow) Tổng Quan của Hệ thống

Luồng dữ liệu tổng quát của Paperless-ngx được mô tả chi tiết qua sơ đồ dưới đây:

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng / Scanner
    participant Ingestion as Ingestion Layer (Folder/API)
    participant Celery as Message Broker (Redis/Celery)
    participant Consumer as Consumer Pipeline
    participant Parser as Parser & Tesseract Engine
    participant Storage as Storage Layer (DB & Media)
    participant Search as Search Index (Whoosh)

    User->>Ingestion: 1. Đưa file vào (Copy vào consume/ hoặc POST API)
    Ingestion->>Celery: 2. Phát sinh Task `consume_file(task_args)`
    Celery->>Consumer: 3. Worker tiếp nhận và khởi tạo Consumer
    Consumer->>Consumer: 4. Kiểm tra khóa file, xác định MIME Type
    Consumer->>Parser: 5. Chọn Parser thích hợp (RasterAndPdfParser)
    Parser->>Parser: 6. Giải nén PDF/Ảnh, chạy OCR trích xuất Text & sinh Thumbnail
    Parser-->>Consumer: 7. Trả về kết quả văn bản trích xuất (Extracted Text, Date, Thumb)
    Consumer->>Storage: 8. Lưu file gốc/file lưu trữ vào `media/`, ghi Metadata vào PostgreSQL
    Consumer->>Search: 9. Đẩy tài liệu và nội dung OCR vào Whoosh Search Index
    Storage-->>User: 10. Tài liệu sẵn sàng hiển thị trên Web Dashboard
```

### Các Giai đoạn Xử lý Dữ liệu Chính:
1. **Giai đoạn Thu nhận (Ingestion Stage):** File được nạp vào qua giao thức HTTP (upload) hoặc tiến trình giám sát thư mục `inotify` bắt được file mới trong `./consume`.
2. **Giai đoạn Điều phối (Dispatching Stage):** File được đẩy vào hàng đợi Celery thông qua Redis Broker để đảm bảo khả năng mở rộng và không làm nghẽn luồng xử lý Web chính.
3. **Giai đoạn Bóc tách & OCR (Parsing & OCR Stage):** Parser được chỉ định phân tích cấu trúc nhị phân của tệp, xử lý hình ảnh và bóc tách nội dung văn bản.
4. **Giai đoạn Bền vững hóa (Persistence Stage):** Tệp tin được mã hóa đường dẫn và ghi xuống đĩa cứng tại `./media/documents/originals/` và `./media/documents/archive/`, trong khi thông tin thuộc tính được ghi vào CSDL PostgreSQL.
5. **Giai đoạn Đánh chỉ mục (Indexing Stage):** Toàn bộ nội dung văn bản được lập chỉ mục tức thời giúp người dùng có thể tìm thấy tài liệu ngay sau khi xử lý hoàn tất.

---
*Tài liệu do Thành viên A (System Architect & Packager) biên soạn – Nhóm 10 KTPM (R08-K09).*
