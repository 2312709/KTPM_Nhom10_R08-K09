# BÁO CÁO PHẦN B: KIẾN TRÚC HỆ THỐNG & LUỒNG DỮ LIỆU
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên A – System Architect & Packager  

---

## 1. Sơ đồ Kiến trúc Mức Container (Container Diagram)

Kiến trúc triển khai của Paperless-ngx trên môi trường Docker được thiết kế theo mô hình vi dịch vụ phân tán kết hợp kiến trúc hướng sự kiện (Event-Driven Microservices), bảo đảm khả năng chịu tải và tính sẵn sàng cao.

### 1.1. Sơ đồ Kiến trúc Mức Container Tổng thể (C4 Container Diagram)

```mermaid
graph TB
    subgraph Clients ["Tầng Khách (Client Layer)"]
        Browser["Trình duyệt Người dùng (Angular Web UI)"]
        APIClient["Ứng dụng bên ngoài / Mobile (REST API Client)"]
        Scanner["Máy quét / Khay nạp tự động (SMB/NFS Drop)"]
    end

    subgraph DockerHost ["Hệ sinh thái Docker Host (Paperless-ngx Stack)"]
        subgraph WebserverContainer ["Container: paperless_webserver (Port 8000)"]
            SPA["Angular SPA Frontend (Static Assets)"]
            Gunicorn["WSGI Web Server (Gunicorn / Uvicorn)"]
            DjangoAPI["Django Core & REST API Framework"]
            CeleryWorker["Celery Worker & Beat Processes"]
            FileWatcher["Inotify / Consumer Watchdog Process"]
            TesseractLocal["Tesseract OCR 5 Engine (Native C++)"]
            WhooshCore["Whoosh Full-Text Indexing Engine"]
        end

        subgraph BrokerContainer ["Container: paperless_broker (Port 6379)"]
            Redis["Redis In-Memory Key-Value & Message Broker"]
        end

        subgraph DatabaseContainer ["Container: paperless_db (Port 5432)"]
            Postgres["PostgreSQL 16 Relational Database"]
        end

        subgraph VolumeStorage ["Tầng Lưu trữ Đĩa cứng (Persistent Volumes)"]
            VolData["./data: Chỉ mục Whoosh, Cache, Machine Learning models"]
            VolMedia["./media: Tệp gốc (originals), Tệp lưu trữ (archive), Thumbnails"]
            VolConsume["./consume: Thư mục đệm hứng file scan từ bên ngoài"]
            VolExport["./export: Thư mục sao lưu / trích xuất dữ liệu"]
        end
    end

    Browser -->|HTTP / WebSocket :8000| SPA
    SPA -->|JSON REST Requests| Gunicorn
    APIClient -->|HTTP REST / Token Auth :8000| Gunicorn
    Gunicorn --> DjangoAPI
    Scanner -->|Copy file nhị phân| VolConsume

    FileWatcher -->|Phát hiện tệp mới| VolConsume
    FileWatcher -->|Gửi Job `consume_file`| Redis
    DjangoAPI -->|Gửi tác vụ nền / Lấy Session| Redis
    CeleryWorker -->|Lắng nghe & Nhận Job| Redis

    CeleryWorker -->|Đọc file| VolConsume
    CeleryWorker -->|Gọi hàm OCR & Tiền xử lý| TesseractLocal
    CeleryWorker -->|Ghi tệp đã xử lý| VolMedia
    CeleryWorker -->|Đọc/Ghi Metadata & Logs| Postgres
    CeleryWorker -->|Cập nhật FTS Index| WhooshCore
    WhooshCore -->|Lưu chỉ mục| VolData

    DjangoAPI -->|Truy vấn dữ liệu người dùng| Postgres
    DjangoAPI -->|Đọc chỉ mục tìm kiếm| WhooshCore
```

Sơ đồ container ở trên là mô hình logic theo cấu hình Compose. Có thể đối chiếu với sơ đồ khởi tạo artifact đã tồn tại: [docker/init-flow.drawio.png](../docker/init-flow.drawio.png). Compose hiện không khai báo container `worker` riêng; các tiến trình consumer/task queue/scheduler được ánh xạ vào `webserver` theo baseline S1.1.

### 1.2. Phân tích Chức năng Các Container Thành phần

1. **`webserver` (`ghcr.io/paperless-ngx/paperless-ngx:2.12.1`):**
   - Đóng vai trò là container hợp nhất (Unified Container) được giám sát bởi hệ thống quản lý tiến trình `s6-overlay`.
   - Vận hành đồng thời:
     - **Web Server:** Gunicorn phục vụ Django REST API và phân phối ứng dụng tĩnh Angular UI.
     - **Consumer Watcher:** Tiến trình giám sát thư mục `consume/` bằng `inotify` để tự động kích hoạt nạp file.
     - **Celery Worker:** Tiến trình xử lý hàng loạt tác vụ nặng: OCR, trích xuất hình ảnh, lập chỉ mục và huấn luyện mô hình học máy.
     - **Native OCR Engine:** Tích hợp sẵn bộ nhị phân `tesseract` phiên bản 5.x cùng các thư viện đồ họa C/C++ (`libpoppler`, `libqpdf`, `ghostscript`).
2. **`broker` (`docker.io/library/redis:7-alpine`):**
   - Đóng vai trò là Message Broker (hàng đợi thông điệp) trung gian và bộ nhớ đệm (Cache) tốc độ cao.
   - Nhận nhiệm vụ điều phối các task từ Web Server sang Celery Worker, lưu trạng thái tác vụ (`TaskResult`), giữ khóa phân tán (Distributed Locks) tránh xung đột xử lý cùng một tài liệu.
3. **`db` (`docker.io/library/postgres:16-alpine`):**
   - Đóng vai trò là Cơ sở dữ liệu quan hệ chính (RDBMS).
   - Lưu trữ toàn bộ siêu dữ liệu: thông tin tài liệu (`Document`), thẻ phân loại (`Tag`), người gửi (`Correspondent`), loại tài liệu (`DocumentType`), lịch sử tác vụ (`Task`), phân quyền người dùng và nhật ký hệ thống (`LogEntry`).
4. **Hệ thống Lưu trữ (Persistent Volumes):**
   - Đảm bảo tính toàn vẹn và bền vững dữ liệu khi container bị tắt hoặc khởi động lại:
     - `./data`: Chứa chỉ mục tìm kiếm Whoosh và dữ liệu huấn luyện học máy.
     - `./media`: Chứa kho tài liệu gốc (`documents/originals`) và tài liệu đã OCR (`documents/archive`).
     - `./consume`: Thư mục giao tiếp với người dùng và thiết bị ngoại vi.

---

## 2. Phân tích Chi tiết 5 Module Liên quan Trực tiếp đến Kiểm thử (Fuzzing Target Focus)

Dự án áp dụng kỹ thuật **K09: Fuzz Testing** để kiểm thử độ bền bỉ (Robustness/Resilience) của hệ thống xử lý tệp nhị phân. Dưới đây là phân tích chi tiết 5 module mã nguồn cốt lõi:

```mermaid
classDiagram
    class DocumentParser {
        <<abstract>>
        +logging_group: str
        +tempdir: Path
        +parse(document_path, mime_type, file_name)*
        +get_thumbnail(path, mime_type)*
        +get_optimised_thumbnail(path, mime_type)
        +cleanup()
    }

    class RasterAndPdfParser {
        +supported_mime_types()
        +parse(document_path, mime_type, file_name)
        +extract_text(pdf_path)
        +generate_pdf_from_image()
        +run_tesseract()
    }

    class Consumer {
        +path: Path
        +filename: str
        +mime_type: str
        +try_consume_file(path, override_filename)
        +pre_check_file()
        +parse_document()
        +post_consume()
    }

    class ParserRegistry {
        -parsers: list
        +register_parser(parser_cls)
        +get_parser_for_file(mime_type, filename)
        +all_parsers()
    }

    class CeleryTasks {
        +consume_file(task_id, file_path, ...)
        +train_classifier()
        +index_optimize()
    }

    DocumentParser <|-- RasterAndPdfParser : Kế thừa & Hiện thực
    ParserRegistry ..> DocumentParser : Quản lý danh sách
    Consumer ..> ParserRegistry : Tra cứu Parser
    Consumer ..> DocumentParser : Khởi tạo & Thực thi parse()
    CeleryTasks ..> Consumer : Gọi điều phối
```

### Module 1: `paperless-ngx/src/documents/parsers.py` (Lớp Cơ sở & Giao diện Trừu tượng)
- **Tập tin:** [`paperless-ngx/src/documents/parsers.py`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/src/documents/parsers.py)
- **Các thành phần cốt lõi:**
  - `class ParseError(Exception)`: Lớp ngoại lệ chuẩn đại diện cho tất cả các lỗi xảy ra trong quá trình bóc tách tệp.
  - `class DocumentParser(LoggingMixin)`: Lớp cơ sở trừu tượng quy định hợp đồng (Contract) mà mọi bộ parser phải tuân thủ.
  - `def is_mime_type_supported(mime_type: str) -> bool`: Hàm kiểm tra xem một MIME type có bộ parser nào xử lý được hay không.
- **Ý nghĩa kiểm thử (QA/Fuzzing Invariant):**
  - Khi Fuzzing nạp bất kỳ dữ liệu nhị phân ngẫu nhiên (malformed bytes) nào vào parser, hệ thống bắt buộc phải bắt được ngoại lệ và ném về `ParseError`.
  - Nếu xuất hiện ngoại lệ không mong muốn (ví dụ `UnicodeDecodeError`, `IndexError`, `ZeroDivisionError` hoặc tệ hơn là C-level `Segmentation Fault` từ thư viện C), thì đó là một lỗi tiềm ẩn (Defect/Crash) cần báo cáo.

### Module 2: `src/paperless/parsers/text.py` (Fuzz target hiện tại)
- **Tập tin:** [`src/paperless/parsers/text.py`](../src/paperless/parsers/text.py)
- **Import precedence:** `tests/fuzzing/fuzz_parser.py` thử `paperless_text.parsers.TextDocumentParser` trước; nếu import đó thất bại (`ImportError`) thì fallback sang `paperless.parsers.text.TextDocumentParser`. `documents.parsers.ParseError` được import riêng.
- **Giới hạn:** Harness ghi bytes vào file `.txt` tạm và truyền MIME `text/plain`, nên seed PDF/PNG hiện là byte seed chứ không kích hoạt PDF/image parser.
- **Các thành phần cốt lõi:**
  - `class TextDocumentParser`: đọc nội dung từ file và cung cấp `parse()`, `get_text()` và `get_thumbnail()` cho contract mà harness đang gọi.
  - `src/paperless/parsers/utils.py`: hỗ trợ đọc/giải mã bytes với xử lý Unicode lỗi.
- **Ý nghĩa kiểm thử:**
  - Các vị trí cần quan sát là giải mã Unicode, đọc file tạm, tạo thumbnail và cleanup tài nguyên; lỗi ngoài nhóm expected exception phải được Atheris ghi nhận.
  - `tesseract.py` thuộc luồng PDF/ảnh/OCR của hệ thống và có thể là target pivot có điều kiện, không phải target chính trong S1.2.

### Module 3: `paperless-ngx/src/documents/consumer.py` (Tiến trình Tiêu thụ & Điều phối Pipeline)
- **Tập tin:** [`paperless-ngx/src/documents/consumer.py`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/src/documents/consumer.py)
- **Các thành phần cốt lõi:**
  - `class Consumer`: Lớp chịu trách nhiệm quản lý vòng đời tiêu thụ của 1 tệp tin.
  - `pre_check_file()`: Kiểm tra quyền đọc file, tính toàn vẹn, kiểm tra tệp trùng lặp dựa trên mã băm MD5 (`Document.objects.filter(checksum=...)`).
  - `parse_document()`: Tra cứu parser từ Registry, tạo thư mục tạm an toàn (`tempfile.TemporaryDirectory`), kích hoạt `parser.parse()`.
  - Quản lý giao dịch cơ sở dữ liệu (`transaction.atomic`): Đảm bảo nếu quá trình OCR hoặc lưu tệp thất bại, toàn bộ bản ghi rác sẽ bị Rollback.
- **Ý nghĩa kiểm thử:**
  - Kiểm thử khả năng phục hồi (Resilience): Kiểm tra xem khi một file bị crash ở parser thì Consumer có dọn sạch thư mục tạm hay không, có bị rò rỉ dung lượng ổ cứng (Disk leak) hay không.

### Module 4: `paperless-ngx/src/documents/tasks.py` (Điều phối Bất đồng bộ Celery)
- **Tập tin:** [`paperless-ngx/src/documents/tasks.py`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/src/documents/tasks.py)
- **Các thành phần cốt lõi:**
  - `@shared_task def consume_file(task_id, file_path, ...)`: Tác vụ Celery chính bọc lời gọi tới `Consumer().try_consume_file()`.
  - Cơ chế bắt lỗi và ghi nhận trạng thái vào bảng `PaperlessTask`: Ghi lại lỗi dạng `FAILURE` kèm `error_traceback` để hiển thị trên UI.
- **Ý nghĩa kiểm thử:**
  - Kiểm thử hành vi khi Worker gặp tác vụ gây treo (Hang/Timeout): Xác thực xem timeout cấu hình có ngắt được worker hay khiến toàn bộ hàng đợi bị tắc nghẽn (Denial of Service).

### Module 5: `paperless-ngx/src/documents/models.py` & `paperless-ngx/src/documents/signals/handlers.py` (Tầng Bền vững & Chỉ mục)
- **Tập tin:** [`paperless-ngx/src/documents/models.py`](file:///d:/KTPM/KTPM_Nhom10_R08-K09/paperless-ngx/src/documents/models.py)
- **Các thành phần cốt lõi:**
  - Các model: `Document`, `Correspondent`, `Tag`, `DocumentType`, `StoragePath`, `CustomField`.
  - Django Signal: Khi một `Document` được `post_save`, signal handler sẽ tự động đẩy nội dung vào Whoosh Search Index.
- **Ý nghĩa kiểm thử:**
  - Kiểm thử tính toàn vẹn dữ liệu: Đảm bảo văn bản chứa các byte lỗi hoặc Unicode bất thường sau khi OCR không làm hỏng cú pháp SQL của PostgreSQL hay làm crash bộ chỉ mục Whoosh.

---

## 3. Phân tích Dòng Điều khiển (Control Flow), Độ Phức tạp Chu trình McCabe & Cơ sở Hộp trắng

Dựa trên lý thuyết **Chương 3 (Kiểm thử Hộp trắng)** và **Bài thực hành 3 (Hộp trắng)**, việc phân tích dòng điều khiển logic của module `RasterAndPdfParser.parse()` giúp đội ngũ QA định lượng chính xác độ phức tạp và thiết kế chiến lược kiểm thử.

### 3.1. Đồ thị Dòng Điều khiển (Control Flow Graph - CFG) của Parser
Xét phương thức trọng tâm `parse(document_path, mime_type)` trong `RasterAndPdfParser`:

```mermaid
graph TD
    N1(["Nút 1: Khởi tạo tempdir & kiểm tra tệp"]) --> N2{"Nút 2: mime_type == 'application/pdf'?"}
    N2 -- "True" --> N3["Nút 3: pikepdf.open() kiểm tra cấu trúc PDF"]
    N2 -- "False" --> N4{"Nút 4: mime_type in RASTER_IMAGES?"}
    
    N3 --> N5{"Nút 5: PDF có lớp text sẵn (Digital PDF) & Mode != FORCE_OCR?"}
    N5 -- "True" --> N6["Nút 6: pdf2text trích xuất văn bản trực tiếp"]
    N5 -- "False" --> N7["Nút 7: Chuyển trang PDF thành ảnh (pdf2image)"]
    
    N4 -- "True" --> N8["Nút 8: Tiền xử lý ảnh (PIL.Image.open)"]
    N4 -- "False" --> N9["Nút 9: Ném ngoại lệ ParseError('Unsupported')"]
    
    N7 --> N10{"Nút 10: Vòng lặp duyệt từng trang (for page in pages)"}
    N8 --> N10
    
    N10 -- "Còn trang" --> N11["Nút 11: Gọi tesseract OCR trích xuất text"]
    N11 --> N12["Nút 12: Gom text & cập nhật tiến độ"]
    N12 --> N10
    
    N10 -- "Hết trang" --> N13["Nút 13: Sinh thumbnail & đóng gói kết quả"]
    N6 --> N13
    N13 --> N14(["Nút 14: Kết thúc thành công (Return)"])
    N9 --> N15(["Nút 15: Kết thúc lỗi (Raise ParseError)"])
```

### 3.2. Tính toán Độ Phức tạp Chu trình (Cyclomatic Complexity - McCabe)
Áp dụng 3 phương pháp tính chuẩn theo giáo trình:
1. **Phương pháp 1: Dựa trên số cạnh ($E$) và số nút ($N$):**
   - Đồ thị gồm $N = 15$ nút và $E = 18$ cung.
   - $$V(G) = E - N + 2 = 18 - 15 + 2 = 5$$
2. **Phương pháp 2: Dựa trên số nút vị từ nhị phân ($P$ - Predicate Nodes):**
   - Các nút vị từ gồm: Nút 2, Nút 4, Nút 5, Nút 10 ($P = 4$).
   - $$V(G) = P + 1 = 4 + 1 = 5$$
3. **Phương pháp 3: Dựa trên số miền phẳng ($R$ - Regions):**
   - Đồ thị chia mặt phẳng thành 4 miền phẳng khép kín + 1 miền ngoài cùng bao quanh = 5 miền.
   - $$V(G) = 5$$

$\Rightarrow$ **Kết luận:** Hàm bóc tách tài liệu có độ phức tạp chu trình cơ sở $V(G) = 5$, tương ứng tối thiểu **5 đường thi hành độc lập tuyến tính (Basis Paths)** cần phải kiểm thử để bao phủ toàn bộ logic.

### 3.3. Áp dụng Các Tiêu chuẩn Bao phủ (Coverage Criteria Hierarchy)
Theo phân cấp chuẩn:
$$\text{Multiple Condition Coverage (Phủ đa điều kiện)} \rightarrow \text{Branch Coverage (Phủ nhánh)} \rightarrow \text{Statement Coverage (Phủ câu lệnh)}$$

1. **Bao phủ Câu lệnh (Statement Coverage - Phủ cấp 1):** Yêu cầu tất cả các dòng lệnh từ Nút 1 đến Nút 14 đều phải được chạy ít nhất 1 lần.
2. **Bao phủ Nhánh (Branch Coverage - Phủ cấp 2):** Yêu cầu tất cả các ngã rẽ True/False tại các nút quyết định (Nút 2, 4, 5, 10) đều được kiểm thử.
3. **Bao phủ Điều kiện & Đa điều kiện (Condition / MC Coverage - Phủ cấp 3 & 4):**
   - Tại Nút 5: Biểu thức logic phức hợp $C = \text{has\_text} \land \neg\text{force\_ocr}$.
   - Kiểm thử phải đảm bảo từng điều kiện con nhận đầy đủ giá trị $(True, True)$, $(True, False)$, $(False, True)$, $(False, False)$ để tránh lỗi toán tử logic như trong Bài thực hành 3.

### 3.4. Kiểm thử Vòng lặp (Loop Testing) đối với Chuỗi Trang Tài liệu
Tại Nút 10 (vòng lặp duyệt từng trang tài liệu), áp dụng chiến lược kiểm thử vòng lặp chuẩn (Chương 3):
- **0 lần lặp ($n = 0$):** Tệp PDF rỗng 0 trang $\rightarrow$ Kỳ vọng: Bắt đúng `ParseError` hoặc cảnh báo, không gây sập.
- **1 lần lặp ($n = 1$):** Tài liệu đơn trang (Single-page document).
- **2 lần lặp ($n = 2$):** Tài liệu 2 trang (Double-sided document).
- **$m$ lần lặp ($m < n_{\max}$):** Tài liệu phổ thông 5–10 trang.
- **Biên & Vượt biên ($n_{\max}-1, n_{\max}, n_{\max}+1$):** Đạt ngưỡng `PAPERLESS_OCR_MAX_PAGES = 500` trang để kiểm tra cơ chế ngắt an toàn và quản lý bộ nhớ đệm (RAM/Disk).

### 3.5. Trở ngại "Bùng nổ Tổ hợp" và Lý do Lựa chọn Fuzz Testing (K09)
Trong thực tế, bên trong thư viện `pikepdf` và `pdf2image` tồn tại hàng chục cấu trúc rẽ nhánh lồng nhau phức tạp. Theo bài giảng Chương 3: *"Nếu đoạn code gồm 32 lệnh if-else thì có $2^{32} = 4$ tỷ đường thi hành khác nhau"*. Việc thiết kế test case thủ công là bất khả thi.

**Chiến lược giải quyết:** Kỹ thuật **K09: Coverage-guided Fuzzing (Atheris/libFuzzer)** sử dụng mã nhúng theo dõi nhánh nhị phân (Branch Instrumentation). Fuzzer liên tục quan sát độ bao phủ cạnh (Edge Coverage): Nếu một đột biến sinh ra đường dẫn mới trong CFG, nó sẽ giữ mẫu dữ liệu đó lại làm hạt giống (Seed) để tiếp tục đột biến sâu hơn, từ đó tự động khám phá các "góc chết" (Dark Corners) của bộ parser mà không cần viết tay hàng tỷ test case.

---

## 4. Chi tiết 3 Luồng Dữ liệu (Data Flow) Cốt lõi của Hệ thống

### 4.1. Luồng 1: Tiêu thụ & OCR Tài liệu (Document Ingestion Pipeline Flow)
Đây là luồng nghiệp vụ quan trọng của hệ thống. Nó là **luồng tham chiếu tích hợp**, không phải target fuzz trực tiếp trong S1.3: harness hiện tại chỉ gọi `TextDocumentParser` với MIME `text/plain`, không gọi `RasterAndPdfParser`, Tesseract, Redis hay PostgreSQL.

```mermaid
sequenceDiagram
    autonumber
    actor Client as Người dùng / Scanner
    participant Watcher as Inotify File Watcher
    participant Celery as Celery Queue (Redis)
    participant Worker as Celery Task: consume_file
    participant Consumer as documents.consumer.Consumer
    participant Parser as RasterAndPdfParser (tesseract.py)
    participant Tesseract as Native Tesseract Binary
    participant DB as PostgreSQL (documents_document)
    participant Media as Media Storage (/media/originals & archive)

    Client->>Watcher: 1. Thả file 'sample.pdf' vào thư mục ./consume
    Watcher->>Watcher: 2. Phát hiện sự kiện IN_CLOSE_WRITE (File đã copy xong)
    Watcher->>Celery: 3. Phát sinh task `consume_file.delay(path, ...)`
    Celery->>Worker: 4. Phân phối task tới tiến trình Worker đang rảnh
    Worker->>Consumer: 5. Khởi tạo đối tượng Consumer(path)
    Consumer->>Consumer: 6. Tính mã MD5 Checksum, kiểm tra trùng lặp
    Consumer->>Parser: 7. Xác định MIME type (application/pdf) -> Khởi tạo RasterAndPdfParser
    Parser->>Parser: 8. Trích xuất trang, dùng pdf2image chuyển trang thành raster images
    Parser->>Tesseract: 9. Gọi `tesseract input.png stdout -l eng+vie`
    Tesseract-->>Parser: 10. Trả về luồng văn bản chữ (Extracted Text)
    Parser->>Media: 11. Sinh tệp PDF/A lưu trữ & tạo ảnh Thumbnail (.png)
    Parser-->>Consumer: 12. Trả về kết quả ParsingResult (text, date, archive_path)
    Consumer->>DB: 13. Lưu bản ghi Document mới với Title, Content, Checksum
    Consumer->>Media: 14. Di chuyển file gốc vào `./media/documents/originals/`
    Consumer->>Watcher: 15. Xóa file khỏi thư mục `./consume/`
    Consumer-->>Worker: 16. Báo cáo trạng thái SUCCESS
```

- **Điểm rủi ro cao đối với Fuzz Testing (Fuzz Surface):**
  - **Bước 8 & 9:** Thư viện `pdf2image` và `pikepdf` giải mã file nhị phân. Nếu tệp PDF bị cố tình làm méo mó các bảng đối tượng nhị phân, nó có thể kích hoạt lỗi phân vùng bộ nhớ (Segmentation Fault) hoặc lỗi đệ quy vô hạn trong bộ parser C++.

- **Giới hạn S1.3:** các điểm rủi ro trên thuộc phạm vi kiểm thử tích hợp/OCR và cần một target riêng nếu đội muốn fuzz PDF/ảnh. Chúng không được tính là độ phủ của `tests/fuzzing/fuzz_parser.py` hiện tại.

---

### 4.2. Luồng 2: Tìm kiếm & Tra cứu Toàn văn (Search & Indexing Flow)

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng qua Web UI
    participant Angular as Angular Search Component
    participant API as Django REST API (/api/documents/?query=...)
    participant Whoosh as Whoosh FTS Index Engine
    participant DB as PostgreSQL Database
    
    User->>Angular: 1. Nhập từ khóa tìm kiếm (Ví dụ: "Hóa đơn điện lực")
    Angular->>API: 2. Gửi request `GET /api/documents/?query=Hóa+đơn+điện+lực` (đính kèm Auth Header)
    API->>API: 3. Phân tích cú pháp truy vấn (Query Parser)
    API->>Whoosh: 4. Tìm kiếm từ khóa trong Index Schema (content, title, tags)
    Whoosh-->>API: 5. Trả về danh sách Document IDs tương thích kèm điểm phù hợp (score) & đoạn trích văn bản (snippets/highlights)
    API->>DB: 6. Truy vấn chi tiết các Document IDs từ PostgreSQL (kèm permissions của User)
    DB-->>API: 7. Trả về QuerySet tài liệu đầy đủ metadata
    API-->>Angular: 8. Phản hồi mảng JSON danh sách tài liệu
    Angular-->>User: 9. Hiển thị danh sách kết quả tìm kiếm trên Dashboard kèm đoạn highlight từ khóa
```

- **Đặc điểm kiến trúc:**
  - Tìm kiếm toàn văn được xử lý độc lập thông qua Whoosh Index nằm trong thư mục `./data/index/`, giúp giảm tải truy vấn `LIKE %...%` cho PostgreSQL, mang lại tốc độ phản hồi tính bằng mili-giây.

---

### 4.3. Luồng 3: Xác thực & Phân quyền REST API (Auth & REST API Flow)

```mermaid
sequenceDiagram
    autonumber
    actor Client as Người dùng / API Consumer
    participant Gateway as Django Middleware / URL Router
    participant Auth as Django Authentication Backend
    participant DRF as Django REST Framework ViewSet
    participant Model as Django ORM / PostgreSQL

    Client->>Gateway: 1. Gửi request: `GET /api/documents/` + Header: `Authorization: Token 8f3a9...`
    Gateway->>Auth: 2. Gọi TokenAuthentication Middleware
    Auth->>Model: 3. Truy vấn Token trong bảng `authtoken_token`
    alt Token không hợp lệ hoặc hết hạn
        Model-->>Auth: Không tìm thấy Token
        Auth-->>Gateway: Trả về AuthenticationFailed
        Gateway-->>Client: 4a. Phản hồi HTTP 401 Unauthorized (`{"detail": "Invalid token"}`)
    else Token hợp lệ
        Model-->>Auth: Trả về đối tượng `User`
        Auth->>DRF: 4b. Chuyển tiếp Request đã xác thực (gán `request.user`)
        DRF->>DRF: 5. Kiểm tra quyền hạn `PaperlessObjectPermissions` (RBAC)
        DRF->>Model: 6. Lọc các Document thuộc sở hữu của User hoặc được chia sẻ cho User
        Model-->>DRF: 7. Trả về danh sách Document
        DRF-->>Client: 8. Phản hồi HTTP 200 OK kèm payload dữ liệu JSON
    end
```

- **Đặc điểm kiến trúc:**
  - Cơ chế phân quyền hỗ trợ cả Session-based Auth (dành cho Web UI) và Token-based Auth (dành cho Automation Script, Fuzz Harness và ứng dụng tích hợp).

---
*Tài liệu do Thành viên A (System Architect & Packager) biên soạn – Nhóm 10 KTPM (R08-K09).*
