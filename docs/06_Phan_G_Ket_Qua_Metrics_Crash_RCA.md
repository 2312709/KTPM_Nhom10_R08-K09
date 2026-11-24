# PHẦN G: KẾT QUẢ FUZZING, METRICS & PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ (RCA)

**Đề tài:** Paperless-ngx v2.12.1 × Fuzz Testing  
**Nhóm thực hiện:** Nhóm 10  
**Vai trò phụ trách:** Thành viên B (Fuzz Coder & RCA Analyst) phối hợp Thành viên D (QA Manager)  
**Mục tiêu kiểm thử (SUT):** `TextDocumentParser` (`paperless_text.parsers`)  

---

## 1. Tổng quan Chiến dịch Fuzz Testing

Chiến dịch Fuzz Testing được triển khai nhằm đánh giá độ tin cậy, tính toàn vẹn bộ nhớ và khả năng xử lý ngoại lệ của thành phần `TextDocumentParser` thuộc hệ thống Paperless-ngx v2.12.1 khi tiếp nhận các luồng byte bất thường, đột biến ngẫu nhiên hoặc các định dạng nhị phân bị giả mạo.

| Thông số cấu hình | Chi tiết môi trường thực thi |
| :--- | :--- |
| **Công cụ Fuzzing dự kiến/cấu hình** | `Atheris v2.3.0` kết hợp LLVM `libFuzzer`, **PENDING_RUNTIME** — phiên bản runtime chưa được xác nhận |
| **Môi trường dự kiến/cấu hình** | Docker Container `paperless-webserver` (Python 3.11.8 on Linux x86_64), **PENDING_RUNTIME** — chưa xác nhận bằng runtime |
| **Merged corpus dự kiến** | 55 tệp: 8 seed + 47 generated (kích thước từ 1 byte đến 22.926 bytes, tổng dung lượng 117.604 bytes); đây là cấu hình corpus được audit tĩnh, chưa phải kết quả campaign runtime |
| **Harness thực thi** | `tests/fuzzing/fuzz_parser.py` |
| **Phạm vi kiểm thử** | Gọi liên tục 3 phương thức nghiệp vụ: `parse()`, `get_text()`, `get_thumbnail()` |
| **Chiến lược đột biến** | Coverage-guided mutational fuzzing qua Atheris/libFuzzer; custom mutator là **STATIC_HARNESS_OBSERVATION** (không thấy đăng ký trong harness), entropic schedule **NOT_CONFIGURED/NOT_OBSERVED** |

---

## 2. Báo cáo Số liệu Thực thi (Execution Metrics)

Tại thời điểm S2.2, Docker runtime chưa khả dụng nên chiến dịch 48 giờ chưa được thực thi. Schema và quy trình thu thập bắt buộc được ghi tại [S2.2 campaign metrics schema](../tests/fuzzing/artifacts/s2-2-campaign-metrics-schema.json). Mọi trường chưa có bằng chứng runtime dùng trạng thái `PENDING_RUNTIME` và giá trị `NOT_OBSERVED`; không được diễn giải thành 0, pass hoặc “không có crash”.

### 2.1. Bảng tổng hợp số liệu các đợt chạy

| Đợt kiểm thử | Cấu hình tham số | Thời gian chạy | Tổng số lượt thử (Runs) | Tốc độ trung bình (exec/s) | Mức tiêu thụ RAM (RSS) | Kết quả ghi nhận |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **S2.2 — merged** | `-max_total_time=172800 -max_len=30720` | `PENDING_RUNTIME` | `NOT_OBSERVED` | `NOT_OBSERVED` | `NOT_OBSERVED` | `PENDING_RUNTIME` |
| **S2.2 — seed-only fallback** | `-max_total_time=172800 -max_len=30720` | `PENDING_RUNTIME` | `NOT_OBSERVED` | `NOT_OBSERVED` | `NOT_OBSERVED` | `PENDING_RUNTIME` |

Các trường bắt buộc khác — thời điểm bắt đầu/kết thúc, duration, commit, image digest, corpus/config hash, mutator, crash/unique-crash, exit code, coverage reference và log SHA-256 — được định nghĩa trong artifact schema. Chỉ bổ sung giá trị sau khi có raw log và artifact được copy từ container. Lệnh thu provenance được ghi trong `provenance_collection.commands`; hiện chúng chỉ là **STATIC_CONFIGURATION**, chưa thực thi. Chi tiết corpus được truy nguyên về [baseline manifest](../tests/fuzzing/artifacts/baseline-manifest.json) và [S1.2 corpus audit](../tests/fuzzing/artifacts/s1-2-corpus-audit.json).

### 2.2. Phân tích hiệu năng và bộ nhớ
- **Cách diễn giải sau khi có dữ liệu:** `exec/s` chỉ lấy từ raw log của Atheris/libFuzzer. Tốc độ dự kiến phụ thuộc môi trường và không được suy ra từ tài liệu tĩnh. Mỗi lượt thử nghiệm có thể:
  1. Ghi dữ liệu ra tệp tạm trên ổ đĩa (`tempfile.mkstemp`).
  2. Khởi tạo đối tượng parser và thư mục scratch tạm.
  3. Giải mã text và khởi tạo đối tượng ảnh Pillow (`Image.new`).
  4. Vẽ text lên ảnh bằng `draw.multiline_text(...)` và nén thành tệp ảnh `WebP` (`img.save`).
  5. Dọn dẹp tệp tạm qua khối `finally` (`os.unlink` và `parser.cleanup()`).
- **Quản lý bộ nhớ (Memory Stability):** `NOT_OBSERVED` cho S2.2; chỉ kết luận sau khi có log/telemetry runtime.

---

## 3. Báo cáo Kết quả Lỗi (Crash Report)

### 3.1. Danh sách ngoại lệ phát hiện
Số lần chạy, crash và unique crash của S2.2 hiện là `PENDING_RUNTIME`/`NOT_OBSERVED`. Không có kết luận 0-crash cho đến khi campaign hoàn tất, exit code và thư mục crash được kiểm tra. Quy trình triage, deduplication và bằng chứng cần có được ghi trong [S2.3 crash triage](../tests/fuzzing/artifacts/s2-3-crash-triage.json).

Không ghi log kết quả mẫu tại thời điểm này; raw log thật phải được lưu ở `tests/fuzzing/artifacts/raw/s2-2-48h.log` hoặc tên seed-only tương ứng.

### 3.2. Tái hiện crash
Chưa có crash runtime được xác minh trong S2.2; trạng thái này là `NOT_OBSERVED`, không phải kết luận 0-crash. Nếu campaign tạo artifact, phải sao chép input, ghi hash, chạy reproduction bounded và cập nhật `crash_count`/`unique_crash_count` từ bằng chứng thực tế. Artifact tồn tại sẵn trong repository chỉ là inventory cho đến khi được tái hiện. Nhánh minimization hoặc coverage chỉ được chọn theo điều kiện trong [S2.4 minimize-or-coverage](../tests/fuzzing/artifacts/s2-4-minimize-or-coverage.json).

---

## 4. Phân tích Nguyên nhân Gốc rễ (Root Cause Analysis - RCA)

Câu hỏi phân tích tĩnh: *Cơ chế nào trong `TextDocumentParser` được kỳ vọng xử lý luồng byte bất thường mà không tự biến lỗi giải mã thành crash?* Đây không phải kết luận rằng campaign đã chạy hoặc không phát hiện crash.

Đội ngũ QA đã đối chiếu mã nguồn triển khai thực tế của Paperless-ngx để mô tả cơ chế này; bằng chứng runtime vẫn `PENDING_RUNTIME`.

### 4.1. Cơ chế phòng thủ giải mã văn bản (`read_file_handle_unicode_errors`)
Trong `src/paperless/parsers/text.py:164-187`, `TextDocumentParser.parse()` gọi `paperless.parsers.utils.read_file_handle_unicode_errors` (chi tiết được ghi trong [S2.5 RCA](../tests/fuzzing/artifacts/s2-5-root-cause-analysis.json)):

```python
def read_file_handle_unicode_errors(filepath: Path, log=None) -> str:
    raw = filepath.read_bytes()
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        encoding = "utf-16"
    elif raw.startswith(codecs.BOM_UTF8):
        encoding = "utf-8-sig"
    else:
        encoding = "utf-8"
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError:
        text = raw.decode("utf-8", errors="replace")
    return text.replace("\x00", "")
```

- **Phân tích kỹ thuật:**
  1. Khi fuzzer đưa vào chuỗi byte UTF-8 hợp lệ, hàm giải mã bình thường; BOM UTF-16/UTF-8 được nhận diện trước khi decode.
  2. Khi fuzzer đưa vào byte rác (ví dụ: `0x8a`, `0xfa`, `0xe1`, `0xfe`... không thuộc bảng mã UTF-8 chuẩn), Python ném ra `UnicodeDecodeError`.
  3. Khối `except UnicodeDecodeError` lập tức chặn ngoại lệ này, ghi log cảnh báo và gọi lại cơ chế `decode('utf-8', errors='replace')`.
  4. Mọi byte hỏng đều được chuyển thành ký tự thay thế `\ufffd` (ký hiệu Unicode replacement character: ``).
  5. NUL (`0x00`) được loại bỏ trước khi trả về để tránh dữ liệu không hợp lệ cho PostgreSQL; hàm trả về `str` hoặc vẫn có thể phát sinh lỗi I/O ngoài phạm vi decode.

### 4.2. Khả năng chịu lỗi của thư viện đồ họa Pillow khi tạo Thumbnail
Tại phương thức `get_thumbnail()` trong `src/paperless/parsers/text.py`:

```python
def get_thumbnail(self, document_path: Path, mime_type: str) -> Path:
    max_chars = 100_000
    file_size_limit = 50 * 1024 * 1024
    if document_path.stat().st_size > file_size_limit:
        text = "[File too large to preview]"
    else:
        with Path(document_path).open("r", encoding="utf-8", errors="replace") as f:
            text = f.read(max_chars)

    img = Image.new("RGB", (500, 700), color="white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(
        font=settings.THUMBNAIL_FONT_NAME,
        size=20,
        layout_engine=ImageFont.Layout.BASIC,
    )
    draw.multiline_text((5, 5), text, font=font, fill="black", spacing=4)

    out_path = self._tempdir / "thumb.webp"
    img.save(out_path, format="WEBP")

    return out_path
```

- **Phân tích kỹ thuật:**
  - Thư viện Pillow với layout `ImageFont.Layout.BASIC` xử lý chuỗi đã đọc bằng `errors="replace"`; đây là phân tích tĩnh, không thay thế cho kiểm chứng runtime.
  - Mã nguồn yêu cầu đầu ra `WEBP`; việc tạo ảnh thành công trong runtime vẫn `PENDING_RUNTIME`, không được suy ra từ đoạn code tĩnh.

### 4.3. Đánh giá tính an toàn của vòng đời tài nguyên (Resource Lifecycle)
- Harness tạo tệp tạm và xóa trong `finally: os.unlink(temp_path)`; với implementation hiện tại, `TextDocumentParser` dọn thư mục scratch qua `__exit__` của context manager.
- Nhánh tương thích của harness gọi `parser.cleanup()` chỉ khi parser không hỗ trợ context manager; hành vi đó là fallback của harness và chưa được kiểm chứng runtime trong S2.2.
- Việc giải phóng tài nguyên được mô tả như invariant kỳ vọng từ mã nguồn/harness; việc không rò rỉ file descriptor hoặc bộ nhớ đĩa chưa được đo trong runtime và vẫn `NOT_OBSERVED`.

---

## 5. Kết luận & Khuyến nghị QA

### 5.1. Kết luận hiện tại
1. **Trạng thái campaign:** `PENDING_RUNTIME`; Docker chưa khả dụng nên chưa có kết luận về 48 giờ fuzzing. Cấu hình và release gate được truy nguyên về [S2.1 planning](../tests/fuzzing/artifacts/s2-1-sprint-planning-overnight-run-2.json) và [S2.2 schema](../tests/fuzzing/artifacts/s2-2-campaign-metrics-schema.json).
2. **Phân tích tĩnh:** Cơ chế fallback `errors="replace"`, yêu cầu tạo thumbnail và cleanup được mô tả từ mã nguồn; đây không phải bằng chứng thay thế cho campaign runtime.
3. **Invariants và crash:** `NOT_OBSERVED` cho đến khi có log, exit code, crash inventory, coverage reference và checksum được review.

### 5.2. Khuyến nghị cho các giai đoạn tiếp theo
- **Mở rộng phạm vi Fuzzing:** Nếu campaign runtime sau này cho thấy `TextDocumentParser` không tạo finding đã xác minh, có thể xem xét các parser phức tạp hơn như:
  - `RasterisedDocumentParser` (phụ thuộc ImageMagick, Ghostscript, Tesseract OCR - C/C++ libraries dễ tổn thương bộ nhớ).
  - `TikaDocumentParser` và `MailDocumentParser` (xử lý MIME đa thành phần, định dạng MS Office).
- **Đóng góp cho dự án:** Chỉ đưa số liệu vào Master report sau khi artifact S2.2 được cập nhật từ runtime evidence và review traceability hoàn tất.

---

## 6. G-lock và truy nguyên artifact

Part G chỉ được xem là **locked** khi các giá trị runtime có nguồn bằng chứng cụ thể. Hiện tại:

- **Metrics/campaign:** [S2.2 schema](../tests/fuzzing/artifacts/s2-2-campaign-metrics-schema.json) — cấu hình đã định nghĩa, dữ liệu 48 giờ `PENDING_RUNTIME`.
- **Corpus/provenance:** [baseline manifest](../tests/fuzzing/artifacts/baseline-manifest.json), [S1.2 audit](../tests/fuzzing/artifacts/s1-2-corpus-audit.json) — merged corpus là 8 seed + 47 generated; không phải 55 seed.
- **Crash triage:** [S2.3 triage](../tests/fuzzing/artifacts/s2-3-crash-triage.json) — `NOT_OBSERVED`; candidate chưa xác minh không được tính là crash.
- **Minimization/coverage:** [S2.4 procedure](../tests/fuzzing/artifacts/s2-4-minimize-or-coverage.json) — chỉ chạy theo nhánh điều kiện; kết quả hiện `NOT_OBSERVED`/`BLOCKED_RUNTIME`.
- **RCA:** [S2.5 RCA](../tests/fuzzing/artifacts/s2-5-root-cause-analysis.json) — source-grounded, `NO_VERIFIED_CRASH`; không phải RCA của một crash runtime.

Verification details and the hashes of the locked inputs are recorded in [S2.6 Part G lock](../tests/fuzzing/artifacts/s2-6-part-g-lock.json). Không có claim runtime, coverage, crash count bằng số 0, hoặc “campaign pass” nào được tạo bởi bản khóa này.

### 6.1. S2.10 — Conditional Testing Scope Pivot

Phạm vi chính `TextDocumentParser` vẫn **LOCKED**. Pivot chỉ được xem xét khi đồng thời có bằng chứng target chính đã chạy 24–48 giờ, không có bug mới đã xác minh sau triage, và đạt coverage threshold do D/E cấu hình/phê duyệt. Docker runtime hiện bị block nên cả ba gate đều `BLOCKED_RUNTIME`/`PENDING_RUNTIME`; không target pivot nào được chạy.

Artifact máy đọc được, owner, decision và evidence contract: [`s2-10-conditional-scope-pivot.json`](../tests/fuzzing/artifacts/s2-10-conditional-scope-pivot.json). Target có điều kiện gồm JSON/FormData REST API tại `documents/serialisers.py` và `documents/views.py`, `documents/matching.py`, Tesseract OCR/Exif, dictionary PDF/PNG header tùy chọn, và structure-aware chỉ khi có parser schema. Mỗi pivot phải có config/log/crash/coverage namespace riêng và không được thay thế kết quả target chính.
