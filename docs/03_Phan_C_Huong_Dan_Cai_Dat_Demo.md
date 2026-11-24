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
    image: docker.io/library/postgres:16-alpine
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
Tạo và kiểm tra tệp `docker-compose.env` đảm bảo cấu hình OCR và phiên bản được khai báo chính xác:

```env
PAPERLESS_TIMEZONE=Asia/Ho_Chi_Minh
PAPERLESS_OCR_LANGUAGE=eng
PAPERLESS_OCR_LANGUAGES=vie
PAPERLESS_SECRET_KEY=paperless-secret-key-change-this-123456
PAPERLESS_URL=http://localhost:8000
PAPERLESS_VERSION=2.12.1
```

### Bước 2: Khởi chạy Cụm Dịch vụ
```bash
#Tái khởi động cụm container để hệ thống tự động tải gói OCR Tiếng Việt (vie):
docker compose down
docker compose up -d
#Kiểm tra trạng thái các dịch vụ:
docker compose ps
```

*Kết quả đầu ra kỳ vọng (Tất cả container đều Up):*
```text
NAME                  IMAGE                                           COMMAND                  SERVICE     CREATED         STATUS         PORTS
paperless_broker      docker.io/library/redis:7-alpine                "docker-entrypoint.s…"   broker      2 minutes ago   Up 2 minutes   6379/tcp
paperless_db          docker.io/library/postgres:16-alpine            "docker-entrypoint.s…"   db          2 minutes ago   Up 2 minutes   5432/tcp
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

## 4. Bằng chứng thực thi 3 luồng nghiệp vụ cốt lõi (trạng thái S1.3)

### 4.1. Quy tắc bằng chứng

Các log, JSON response và ảnh được gọi là “bằng chứng thành công” chỉ khi truy nguyên được tới một lần chạy Docker cụ thể (lệnh, thời điểm, container và output). Các ảnh trong `docs/assets/screenshots/` là ảnh tham khảo giao diện của repository; chúng không được dùng để khẳng định một lần chạy local của nhóm.

Tại lần kiểm tra S1.3 ngày 24/11/2026, Docker CLI có trong môi trường nhưng Docker Desktop Linux engine chưa cung cấp runtime. Vì vậy không được kết luận thành công và không được tạo screenshot giả. Chi tiết blocker đã được ghi trong `tests/fuzzing/artifacts/baseline-manifest.json`.

### 4.2. Luồng 1 — Đăng nhập và Dashboard

**Trạng thái: BLOCKED — chờ Docker runtime.** Chưa có bằng chứng runtime truy nguyên cho `http://localhost:8000`, đăng nhập hoặc tải Dashboard. Ảnh `assets/screenshots/dashboard.png` chỉ là ảnh tham khảo, không phải bằng chứng S1.3.

Lệnh cần chạy khi Docker engine hoạt động:

```bash
docker compose up -d
docker compose ps --all
# Bằng chứng đăng nhập phải đến từ browser đã đăng nhập hoặc session/token hợp lệ.
# Request unauthenticated dưới đây chỉ kiểm tra endpoint có phản hồi, không chứng minh login.
curl -i http://localhost:8000/api/ui_settings/
# Pending browser/session evidence:
# 1. Mở http://localhost:8000, đăng nhập bằng tài khoản test.
# 2. Lưu screenshot Dashboard sau đăng nhập, kèm thời điểm và URL.
# 3. Hoặc dùng token/session hợp lệ để gọi endpoint yêu cầu xác thực và lưu status/response.
```

### 4.3. Luồng 2 — Ingestion/OCR

**Trạng thái: BLOCKED — chờ Docker runtime.** Chưa có bằng chứng log thật cho việc nạp PDF/ảnh, xử lý Tesseract hoặc lưu tài liệu. Không sử dụng các log mẫu trước đây trong tài liệu này làm kết quả thực thi.

Lệnh cần chạy khi Docker engine hoạt động:

```bash
docker compose cp tests/fuzzing/corpus/seed-01-simple.pdf webserver:/usr/src/paperless/consume/s1-3-ingestion.pdf
docker compose logs --since 5m webserver
docker compose exec webserver sh -lc "test ! -e /usr/src/paperless/consume/s1-3-ingestion.pdf"
# Pending oracle checks after ingestion:
# - xác nhận extracted text/content chứa dữ liệu kỳ vọng;
# - xác nhận original/archive document tồn tại;
# - xác nhận thumbnail được tạo và có thể mở;
# - xác nhận document record xuất hiện qua API hoặc trong database.
```

Lưu stdout/stderr và thời điểm chạy; chỉ gắn ảnh `documents-table.png` hoặc `editing.png` sau khi có screenshot local tương ứng. Việc file consume biến mất chỉ chứng minh worker đã xử lý hoặc loại bỏ input, chưa chứng minh OCR/ingestion thành công nếu thiếu các oracle bên trên.

### 4.4. Luồng 3 — Full-text search

**Trạng thái: BLOCKED — phụ thuộc luồng ingestion và Docker runtime.** Chưa có response API hoặc screenshot local chứng minh tài liệu được lập chỉ mục và tìm thấy theo nội dung. Ảnh `search-results.png` và `search-preview.png` chỉ là ảnh tham khảo.

Lệnh cần chạy sau khi luồng 2 hoàn tất và đã có tài khoản/token hợp lệ:

```bash
curl -i -u admin:admin123456 "http://localhost:8000/api/documents/?query=s1-3-ingestion"
```

Pending evidence item: bổ sung command output, HTTP status, document id/query và screenshot local cho cả 3 flow trước Sprint 1 Review/S1.5. Không coi trạng thái blocked là pass.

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
- **Kết quả S1.3:** Chưa thực thi được do Docker runtime bị block; đoạn trên là kịch bản và tiêu chí kỳ vọng, không phải output đã xác nhận.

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
- **Output kỳ vọng, chưa được xác nhận trong S1.3:**
```text
--- Chạy Kiểm thử Chịu tải: 50 luồng đồng thời ---
[Thread-01..50] Đang gửi đồng thời 50 HTTP GET /api/documents/ ...
Kỳ vọng: hệ thống xử lý thành công 50/50 yêu cầu đồng thời; thời gian phản hồi phải được đo và ghi từ lần chạy thật.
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
- **Kết quả S1.3:** Chưa thực thi được do Docker runtime bị block. Chỉ ghi nhận kết quả sau khi có output `curl`, kiểm tra file và log từ cùng một lần chạy.

---

### 5.4. Loại hình 4: Kiểm thử An toàn (Security Testing - Bảo vệ API Nhạy cảm)
Kiểm tra cơ chế phòng vệ của các API quản trị (`/api/users/`, `/api/token/`):
1. **Ca 1 (Không có Token/Auth):**
   ```bash
   curl -s -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi: 401 Unauthorized (hoặc 403 Forbidden); chưa có runtime evidence
   ```
2. **Ca 2 (Sử dụng Token giả mạo/sai):**
   ```bash
   curl -s -H "Authorization: Token invalid_secret_123" -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi: 401 Unauthorized; chưa có runtime evidence
   ```
3. **Ca 3 (Sử dụng Token Quản trị viên hợp lệ):**
   ```bash
   curl -s -u admin:admin123456 -o /dev/null -w "%{http_code}" "http://localhost:8000/api/users/"
   # Kết quả mong đợi: 200 OK; chưa có runtime evidence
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
