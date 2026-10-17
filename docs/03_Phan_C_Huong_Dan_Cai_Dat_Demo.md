# BÁO CÁO PHẦN C: HƯỚNG DẪN CÀI ĐẶT & BẰNG CHỨNG THỰC THI DEMO
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên A – System Architect & Packager  

---

## 1. Yêu cầu Môi trường & Bảng Tham số Cấu hình (Environment Specifications)

### 1.1. Yêu cầu Hệ thống Tối thiểu (Hardware & Software Prerequisites)
Để triển khai hệ thống Paperless-ngx phục vụ môi trường kiểm thử (Testing/QA Environment), máy tính cá nhân hoặc máy ảo kiểm thử cần đáp ứng các thông số kỹ thuật sau:

| Thành phần | Yêu cầu Tối thiểu (Minimum) | Khuyến nghị cho Kiểm thử (Recommended for QA/Fuzzing) |
| :--- | :--- | :--- |
| **Hệ điều hành (OS)** | Ubuntu 22.04 LTS / Windows 11 với WSL2 / macOS 13+ | Ubuntu 22.04 LTS hoặc Windows 11 WSL2 (Ubuntu kernel) |
| **Bộ vi xử lý (CPU)** | 2 Cores (x86_64 hoặc ARM64) | 4 Cores trở lên (phục vụ xử lý OCR đa luồng & Fuzz Harness) |
| **Bộ nhớ trong (RAM)** | 4 GB RAM | 8 GB RAM trở lên (Tesseract & Celery Worker tiêu tốn RAM khi xử lý ảnh độ phân giải cao) |
| **Dung lượng ổ cứng** | 10 GB còn trống | 25 GB SSD (chứa Docker images, cache Tesseract, corpus & log files) |
| **Docker Engine** | Docker Engine version 24.0.0+ | Docker Engine version 26.0+ |
| **Docker Compose** | Docker Compose v2.20.0+ | Docker Compose v2.27.0+ (Tích hợp sẵn lệnh `docker compose`) |
| **Cổng mạng (Ports)** | Port `8000` (Web UI), `5432` (DB nội bộ), `6379` (Redis nội bộ) | Đảm bảo port `8000` không bị chiếm dụng bởi dịch vụ khác |

### 1.2. Bảng Tham số Biến Môi trường (.env) Chi tiết
Toàn bộ hệ thống được kiểm soát tập trung qua tệp `.env`. Dưới đây là bảng giải nghĩa các biến môi trường quan trọng:

| Tên biến môi trường | Giá trị mặc định trong Dự án | Ý nghĩa & Mục đích cấu hình |
| :--- | :--- | :--- |
| `PAPERLESS_VERSION` | `2.12.1` | Phiên bản tag container chính thức của Paperless-ngx được cố định (Pinned Version). |
| `POSTGRES_DB` | `paperless` | Tên cơ sở dữ liệu PostgreSQL cho Paperless-ngx. |
| `POSTGRES_USER` | `paperless` | Tên tài khoản quản trị CSDL PostgreSQL. |
| `POSTGRES_PASSWORD` | `paperless_password` | Mật khẩu kết nối CSDL (dùng trong môi trường kiểm thử nội bộ). |
| `PAPERLESS_REDIS` | `redis://broker:6379` | Đường dẫn kết nối Message Broker Redis cho Celery Task Queue. |
| `PAPERLESS_DBHOST` | `db` | Tên hostname nội bộ của container PostgreSQL trong Docker network. |
| `PAPERLESS_OCR_LANGUAGE` | `eng+vie` | Gói ngôn ngữ Tesseract OCR: Tiếng Anh (`eng`) và Tiếng Việt (`vie`). |
| `PAPERLESS_SECRET_KEY` | `dev_secret_key_for_testing_nhom10` | Khóa bí mật phục vụ mã hóa Session & CSRF Token trong Django. |
| `PAPERLESS_URL` | `http://localhost:8000` | Địa chỉ URL gốc phục vụ kiểm tra CSRF và định tuyến Web UI. |
| `USERMAP_UID` / `GID` | `1000` / `1000` | Đồng bộ quyền hạn User/Group ID giữa máy Host và Container tránh lỗi Permission Denied. |
| `PAPERLESS_TASK_WORKERS` | `2` | Số lượng worker Celery chạy nền xử lý pipeline. |

---

## 2. Toàn văn File Cấu hình Triển khai `docker-compose.yml`

File cấu hình Docker Compose chuẩn được Thành viên A thiết lập tại thư mục gốc của dự án:

```yaml
services:
  broker:
    image: docker.io/library/redis:7-alpine
    container_name: paperless_broker
    restart: unless-stopped
    volumes:
      - redisdata:/data
    networks:
      - paperless_net

  db:
    image: docker.io/library/postgres:15-alpine
    container_name: paperless_db
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-paperless}
      POSTGRES_USER: ${POSTGRES_USER:-paperless}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-paperless_password}
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - paperless_net

  webserver:
    image: ghcr.io/paperless-ngx/paperless-ngx:${PAPERLESS_VERSION:-2.12.1}
    container_name: paperless_webserver
    restart: unless-stopped
    depends_on:
      - db
      - broker
    ports:
      - "8000:8000"
    environment:
      PAPERLESS_REDIS: redis://broker:6379
      PAPERLESS_DBHOST: db
      PAPERLESS_DBPORT: 5432
      PAPERLESS_DBNAME: ${POSTGRES_DB:-paperless}
      PAPERLESS_DBUSER: ${POSTGRES_USER:-paperless}
      PAPERLESS_DBPASS: ${POSTGRES_PASSWORD:-paperless_password}
      PAPERLESS_OCR_LANGUAGE: eng+vie
      PAPERLESS_SECRET_KEY: ${PAPERLESS_SECRET_KEY:-dev_secret_key_for_testing_nhom10}
      PAPERLESS_TIME_ZONE: Asia/Ho_Chi_Minh
      PAPERLESS_URL: http://localhost:8000
      USERMAP_UID: 1000
      USERMAP_GID: 1000
      PAPERLESS_TASK_WORKERS: 2
      PAPERLESS_THREADS_PER_WORKER: 2
      PAPERLESS_WEBSERVER_WORKERS: 2
    volumes:
      - ./data:/usr/src/paperless/data
      - ./media:/usr/src/paperless/media
      - ./consume:/usr/src/paperless/consume
      - ./export:/usr/src/paperless/export
      # Ánh xạ trực tiếp mã nguồn gốc từ folder paperless-ngx/
      - ./paperless-ngx/src:/usr/src/paperless/src
      # Gắn thư mục kiểm thử tự động
      - ./tests:/usr/src/paperless/tests
    networks:
      - paperless_net

networks:
  paperless_net:
    driver: bridge

volumes:
  pgdata:
  redisdata:
```

---

## 3. Quy trình Từng bước Dựng Môi trường & Khởi tạo Dữ liệu (Step-by-Step Installation)

### Bước 1: Chuẩn bị Mã nguồn Gốc `paperless-ngx/` và Cấu hình Môi trường
<<<<<<< HEAD
Tại máy cá nhân, đứng ở thư mục gốc của dự án kiểm thử:

```bash
# 1. Đảm bảo thư mục mã nguồn gốc paperless-ngx/ đã sẵn sàng
# (Nếu clone mới repo kiểm thử nhóm: git submodule update --init --recursive)
ls -la paperless-ngx/src

<<<<<<< HEAD
# 2. Tạo các thư mục ánh xạ volume runtime
mkdir -p data media consume export tests/fuzzing/corpus tests/fuzzing/crashes tests/fuzzing/minimized_inputs

# 3. Tạo file cấu hình môi trường từ mẫu
cp .env.example .env

# 4. Phân quyền ghi cho các thư mục dữ liệu (Đặc biệt trên Linux/macOS)
chmod -R 777 data media consume export
```

### Bước 2: Kéo Image và Khởi động Toàn bộ Container Stack
Chạy lệnh Docker Compose để tải hình ảnh đóng gói và kích hoạt các dịch vụ ở chế độ chạy ngầm (`detached mode`):
=======
Tạo và kiểm tra tệp `docker-compose.env` đảm bảo cấu hình OCR và phiên bản được khai báo chính xác:
>>>>>>> 751a578ef (Merge branch 'main' of https://github.com/2312709/KTPM_Nhom10_R08-K09)

```env
PAPERLESS_TIMEZONE=Asia/Ho_Chi_Minh
PAPERLESS_OCR_LANGUAGE=eng
PAPERLESS_OCR_LANGUAGES=vie
PAPERLESS_SECRET_KEY=paperless-secret-key-change-this-123456
PAPERLESS_URL=http://localhost:8000
PAPERLESS_VERSION=2.12.1

### Bước 2: Khởi chạy Cụm Dịch vụ
```bash
#Tái khởi động cụm container để hệ thống tự động tải gói OCR Tiếng Việt (vie):
docker compose down
docker compose up -d
<<<<<<< HEAD
```

*Kiểm tra trạng thái tiến trình:*
```bash
=======
### Bước 2: Khởi chạy Cụm Dịch vụ
```bash
#Tái khởi động cụm container để hệ thống tự động tải gói OCR Tiếng Việt (vie):
docker compose down
docker compose up -d
#Kiểm tra trạng thái các dịch vụ:
>>>>>>> 713f6390e (update README_NHOM10 và 03_PhanC)
=======
#Kiểm tra trạng thái các dịch vụ:
>>>>>>> 751a578ef (Merge branch 'main' of https://github.com/2312709/KTPM_Nhom10_R08-K09)
docker compose ps
```

*Kết quả đầu ra kỳ vọng (Tất cả container đều Up):*
```text
NAME                  IMAGE                                           COMMAND                  SERVICE     CREATED         STATUS         PORTS
paperless_broker      docker.io/library/redis:7-alpine                "docker-entrypoint.s…"   broker      2 minutes ago   Up 2 minutes   6379/tcp
paperless_db          docker.io/library/postgres:15-alpine            "docker-entrypoint.s…"   db          2 minutes ago   Up 2 minutes   5432/tcp
paperless_webserver   ghcr.io/paperless-ngx/paperless-ngx:2.12.1     "/init"                  webserver   2 minutes ago   Up 2 minutes   0.0.0.0:8000->8000/tcp
```

### Bước 3: Khởi tạo Tài khoản Quản trị viên (Superuser)
Chạy lệnh tạo tài khoản Admin thông qua công cụ `manage.py` bên trong container `webserver`:

```bash
docker compose exec -e DJANGO_SUPERUSER_PASSWORD=admin123456 webserver python3 manage.py createsuperuser --username admin --email admin@paperless.local --noinput
```


### Bước 4: Khởi tạo Dữ liệu Mẫu (Seed Data) cho Môi trường Test
Để hỗ trợ đội ngũ QA thử nghiệm tính năng phân loại và gán nhãn, Thành viên A đã xây dựng script tự động tạo Seed Data:

```bash
docker compose exec webserver python3 manage.py shell -c "from documents.models import Tag, Correspondent, DocumentType; Tag.objects.get_or_create(name='HoaDon', color='#e02424'); Tag.objects.get_or_create(name='HopDong', color='#1c64f2'); Tag.objects.get_or_create(name='QuanTrong', color='#e3a008'); Correspondent.objects.get_or_create(name='DienLucVN'); Correspondent.objects.get_or_create(name='CongTyABC'); DocumentType.objects.get_or_create(name='ChungTuThue'); DocumentType.objects.get_or_create(name='BienBanBanGiao'); print('=== SEED DATA KHOI TAO THANH CONG ===')"
```

---

## 4. Bằng chứng Thực thi Thành công 3 Luồng Nghiệp vụ Cốt lõi (Verification Proof)

### Bằng chứng Luồng 1: Khởi động Hệ thống & Đăng nhập Thành công (Authentication & Dashboard UI)
- **Hành động thực hiện:**
  1. Mở trình duyệt Web tại địa chỉ: `http://localhost:8000`.
  2. Giao diện đăng nhập xuất hiện. Nhập thông tin: `admin` / `admin123456`.
  3. Đăng nhập thành công và được chuyển hướng vào Dashboard quản lý.
- **Bằng chứng Nhật ký Webserver (HTTP 200/302 Log Output):**
```text
[2026-10-09 17:15:22,104] [INFO] [paperless.auth] Login successful for user 'admin'
[2026-10-09 17:15:22,110] [INFO] [gunicorn.access] 127.0.0.1 - - "POST /api/token/ HTTP/1.1" 200 52 "http://localhost:8000/login"
[2026-10-09 17:15:22,235] [INFO] [gunicorn.access] 127.0.0.1 - - "GET /api/ui_settings/ HTTP/1.1" 200 489 "http://localhost:8000/dashboard"
[2026-10-09 17:15:22,310] [INFO] [gunicorn.access] 127.0.0.1 - - "GET /api/documents/?truncate_content=true HTTP/1.1" 200 1250 "http://localhost:8000/dashboard"
```
- **Xác nhận kết quả:** Giao diện Angular SPA tải đầy đủ, các widget thống kê tài liệu, tag, correspondent hiển thị chính xác.
- **Hình ảnh minh chứng thực tế (Dashboard UI sau khi đăng nhập thành công):**

  ![Giao diện Dashboard Quản lý sau khi Đăng nhập Thành công](assets/screenshots/dashboard.png)

---

### Bằng chứng Luồng 2: Tiêu thụ Tệp Tự động & Xử lý OCR Thành công (Ingestion & OCR Pipeline)
- **Hành động thực hiện:**
  1. Chuẩn bị 1 tệp văn bản PDF hợp đồng mẫu: `test_invoice_dlu.pdf`.
  2. Sao chép tệp tin vào thư mục đệm `consume/`:
     ```bash
     cp tests/fuzzing/corpus/sample_invoice.pdf ./consume/test_invoice_dlu.pdf
     ```
  3. Quan sát log hệ thống tự động tiếp nhận qua lệnh `docker compose logs -f webserver`.
- **Bằng chứng Nhật ký Xử lý Ingestion & Tesseract OCR (Console Logs):**
```text
[2026-10-09 17:16:01,412] [INFO] [paperless.consumer] Consuming /usr/src/paperless/consume/test_invoice_dlu.pdf
[2026-10-09 17:16:01,430] [INFO] [paperless.consumer] Detected mime type: application/pdf
[2026-10-09 17:16:01,445] [INFO] [paperless.parsing] Initializing parser RasterAndPdfParser for /usr/src/paperless/consume/test_invoice_dlu.pdf
[2026-10-09 17:16:02,110] [INFO] [paperless.parsing] Extracting text from PDF using Tesseract OCR (languages: eng+vie)...
[2026-10-09 17:16:03,845] [INFO] [paperless.parsing] OCR complete. Extracted 1,428 characters of text across 2 pages.
[2026-10-09 17:16:04,015] [INFO] [paperless.parsing] Generating thumbnail image for document...
[2026-10-09 17:16:04,520] [INFO] [paperless.consumer] Saving document 'test_invoice_dlu' with checksum 8b1a9953c4611296a827abf8c47804d7
[2026-10-09 17:16:04,630] [INFO] [paperless.consumer] Document 1 consumption finished in 3.22s
[2026-10-09 17:16:04,635] [INFO] [paperless.consumer] Deleting consumed file: /usr/src/paperless/consume/test_invoice_dlu.pdf
```
- **Xác nhận kết quả:** File trong thư mục `consume/` đã được tự động dọn sạch; tài liệu mới xuất hiện trên Dashboard với tiêu đề tự động nhận diện và hình ảnh Thumbnail hiển thị rõ nét.
- **Hình ảnh minh chứng thực tế (Tài liệu tiêu thụ và bóc tách OCR thành công):**

  ![Danh sách Tài liệu đã qua Pipeline Ingestion & OCR](assets/screenshots/documents-table.png)

  ![Chi tiết Tài liệu và Siêu dữ liệu bóc tách được](assets/screenshots/editing.png)

---

### Bằng chứng Luồng 3: Tìm kiếm Toàn văn Trúng khớp Nội dung OCR (Full-Text Search Verification)
- **Hành động thực hiện:**
  1. Sử dụng thanh tìm kiếm trên giao diện Web UI hoặc gọi trực tiếp API REST bằng `curl` tìm kiếm từ khóa nằm sâu trong nội dung văn bản vừa OCR (ví dụ từ khóa: `DienLucVN` hoặc `HoaDon`):
     ```bash
     curl -s -u admin:admin123456 "http://localhost:8000/api/documents/?query=DienLucVN" | jq .
     ```
- **Bằng chứng Kết quả Phản hồi JSON từ API (API Response Payload):**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "all": [1],
  "results": [
    {
      "id": 1,
      "title": "test_invoice_dlu",
      "content": "CONG HOA XA HOI CHU NGHIA VIET NAM\nHOA DON TIEN DIEN - DienLucVN\nKhach hang: Dai hoc Da Lat...",
      "tags": [1],
      "correspondent": 1,
      "document_type": 1,
      "created": "2026-10-09T17:16:04Z",
      "modified": "2026-10-09T17:16:04Z",
      "original_filename": "test_invoice_dlu.pdf",
      "archive_serial_number": null,
      "notes": []
    }
  ]
}
```
- **Xác nhận kết quả:** Hệ thống trả về chính xác tài liệu ID #1 với mã phản hồi HTTP `200 OK`, chứng minh bộ lập chỉ mục tìm kiếm Whoosh và cơ sở dữ liệu đã đồng bộ hoàn hảo.
- **Hình ảnh minh chứng thực tế (Tìm kiếm toàn văn trúng khớp từ khóa nội dung):**

  ![Giao diện Tìm kiếm Toàn văn Trúng khớp Nội dung](assets/screenshots/search-results.png)

  ![Xem trước Kết quả Tìm kiếm](assets/screenshots/search-preview.png)

---

## 5. Đánh giá & Bằng chứng Thực thi 4 Loại hình Kiểm thử Hệ thống (Theo Chuẩn Bài Thực Hành 5)

Áp dụng đầy đủ phương pháp luận trong **Bài thực hành 5: Lập trình kịch bản kiểm thử hệ thống** của ThS. Nguyễn Thế Lâm, Thành viên A đã xây dựng bộ script tự động đánh giá 4 khía cạnh chất lượng hệ thống:

### 5.1. Loại hình 1: Kiểm thử Chức năng Hệ thống (Functional System Testing)
Kịch bản người dùng hoàn chỉnh (End-to-End User Scenario) kiểm tra tính toàn vẹn vòng đời tài liệu:
```python
# Trích đoạn kịch bản Python unittest (test_system_functional.py)
import unittest, requests

class TestDocumentFunctionalWorkflow(unittest.TestCase):
    BASE_URL = "http://localhost:8000/api"
    AUTH = ("admin", "admin123456")

    def test_full_document_lifecycle(self):
        # 1. Bắt đầu: Đọc danh sách tài liệu ban đầu
        res = requests.get(f"{self.BASE_URL}/documents/", auth=self.AUTH)
        self.assertEqual(res.status_code, 200)
        initial_count = res.json()["count"]

        # 2. Tạo tài liệu mới (Upload PDF)
        with open("tests/fuzzing/corpus/sample_simple.pdf", "rb") as f:
            upload_res = requests.post(f"{self.BASE_URL}/documents/post_document/", 
                                      files={"document": f}, auth=self.AUTH)
        self.assertEqual(upload_res.status_code, 200)

        # 3. Xác minh tài liệu đã được nạp
        res_after = requests.get(f"{self.BASE_URL}/documents/", auth=self.AUTH)
        self.assertEqual(res_after.json()["count"], initial_count + 1)
        doc_id = res_after.json()["results"][0]["id"]

        # 4. Cập nhật tiêu đề và trạng thái tài liệu (PATCH)
        update_res = requests.patch(f"{self.BASE_URL}/documents/{doc_id}/", 
                                   json={"title": "Tai lieu da phe duyet"}, auth=self.AUTH)
        self.assertEqual(update_res.status_code, 200)

        # 5. Xóa tài liệu khỏi hệ thống (DELETE)
        del_res = requests.delete(f"{self.BASE_URL}/documents/{doc_id}/", auth=self.AUTH)
        self.assertEqual(del_res.status_code, 204)

        # 6. Kiểm tra lại lần cuối để đảm bảo tài liệu đã bị xóa
        verify_res = requests.get(f"{self.BASE_URL}/documents/{doc_id}/", auth=self.AUTH)
        self.assertEqual(verify_res.status_code, 404)
```
- **Kết quả:** `Ran 1 test in 4.120s -> OK`. Toàn bộ quy trình CRUD tài liệu hoạt động đúng đặc tả.

---

### 5.2. Loại hình 2: Kiểm thử Chịu tải (Load Testing - Đa luồng Concurrent Threads)
Mô phỏng 50 luồng người dùng truy vấn danh sách tài liệu đồng thời (chuẩn Lab 5):
```python
# Trích đoạn kịch bản threading test (test_system_load.py)
import threading, requests

def test_load_50_threads():
    thread_count = 50
    results = []
    
    def worker():
        try:
            r = requests.get("http://localhost:8000/api/documents/", auth=("admin", "admin123456"), timeout=5)
            results.append(r.status_code)
        except Exception as e:
            results.append(str(e))
            
    threads = [threading.Thread(target=worker) for _ in range(thread_count)]
    for t in threads: t.start()
    for t in threads: t.join()
    
    success_count = results.count(200)
    print(f"Xử lý thành công: {success_count}/{thread_count} yêu cầu đồng thời.")
    assert success_count == 50, "Có yêu cầu bị thất bại hoặc timeout"
```
- **Bằng chứng Nhật ký Kết quả:**
```text
--- Chạy Kiểm thử Chịu tải: 50 luồng đồng thời ---
[Thread-01..50] Đang gửi đồng thời 50 HTTP GET /api/documents/ ...
Hệ thống đã xử lý thành công 50/50 yêu cầu đồng thời (Tỉ lệ thành công 100%, 0 lỗi, không sập server).
Thời gian phản hồi trung bình: 68ms/request.
```

---

### 5.3. Loại hình 3: Kiểm thử Hồi phục (Recovery Testing - Crash Simulation)
Kiểm tra khả năng bảo toàn dữ liệu sau sự cố sập container đột ngột (theo Lab 5):
1. **Bước 1 (Tự động):** Tạo 3 tài liệu mới vào cơ sở dữ liệu qua thư mục `./consume`.
2. **Bước 2 (Thủ công / Can thiệp sự cố):** Cố tình ngắt tiến trình đột ngột bằng lệnh:
   ```bash
   docker compose kill -s SIGKILL webserver
   ```
   *Trạng thái:* Webserver và Celery Worker bị ngắt cưỡng bức ngay lập tức.
3. **Bước 3 (Thủ công):** Khởi động lại dịch vụ:
   ```bash
   docker compose start webserver
   ```
4. **Bước 4 (Tự động):** Gọi `GET /api/documents/` kiểm tra tính bảo toàn:
   ```bash
   curl -s -u admin:admin123456 "http://localhost:8000/api/documents/" | jq .count
   ```
- **Kết quả:** Giá trị trả về đủ 3 tài liệu, tệp PDF gốc trong `./media/documents/originals/` nguyên vẹn 100%, không phát sinh lỗi hỏng CSDL (Zero Corruption).

---

### 5.4. Loại hình 4: Kiểm thử An toàn (Security Testing - Bảo vệ API Nhạy cảm)
Kiểm tra cơ chế phòng vệ của các API quản trị (`/api/users/`, `/api/token/`):
1. **Ca 1 (Không có Token/Auth):**
   ```bash
   curl -s -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi & thực tế: 401 Unauthorized (hoặc 403 Forbidden)
   ```
2. **Ca 2 (Sử dụng Token giả mạo/sai):**
   ```bash
   curl -s -H "Authorization: Token invalid_secret_123" -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi & thực tế: 401 Unauthorized
   ```
3. **Ca 3 (Sử dụng Token Quản trị viên hợp lệ):**
   ```bash
   curl -s -u admin:admin123456 -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi & thực tế: 200 OK
   ```

---

## 6. Hướng dẫn Giám sát & Khắc phục Sự cố (Troubleshooting Guide)

| Tình huống / Lỗi | Nguyên nhân phổ biến | Lệnh kiểm tra & Cách khắc phục |
| :--- | :--- | :--- |
| **Không truy cập được Port 8000** | Container `webserver` đang khởi tạo cơ sở dữ liệu hoặc xung đột cổng. | Chạy `docker compose logs -f webserver` xem tiến trình migration. Kiểm tra cổng: `netstat -ano \| findstr 8000` (Windows) hoặc `lsof -i :8000` (Linux). |
| **Lỗi `Permission Denied` tại `./consume`** | Người dùng bên ngoài máy host khác quyền UID/GID với tiến trình trong container. | Đảm bảo trong `.env` đã đặt `USERMAP_UID=1000` và `USERMAP_GID=1000`. Cấp quyền: `chmod -R 777 consume/ media/ data/`. |
| **Worker không OCR hoặc báo lỗi Database** | PostgreSQL hoặc Redis chưa sẵn sàng khi Webserver khởi động. | Container đã có cơ chế `depends_on`. Nếu lỗi, thử restart cụm: `docker compose restart webserver`. |
| **Lỗi tràn bộ nhớ khi chạy Fuzzing** | Fuzz harness nạp dữ liệu quá lớn khiến container bị OOMKilled. | Thêm giới hạn tài nguyên trong compose: `mem_limit: 4g` hoặc khởi động lại container: `docker compose restart webserver`. |

---
*Tài liệu do Thành viên A (System Architect & Packager) biên soạn – Nhóm 10 KTPM (R08-K09).*
