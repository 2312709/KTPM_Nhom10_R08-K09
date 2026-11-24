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
| **Công cụ Fuzzing** | `Atheris v2.3.0` kết hợp LLVM `libFuzzer` |
| **Môi trường thực thi** | Docker Container `paperless-webserver` (Python 3.11.8 on Linux x86_64) |
| **Seed Corpus nạp vào** | 55 tệp hạt giống (kích thước từ 1 byte đến 22.926 bytes, tổng dung lượng 117.604 bytes) |
| **Harness thực thi** | `tests/fuzzing/fuzz_parser.py` |
| **Phạm vi kiểm thử** | Gọi liên tục 3 phương thức nghiệp vụ: `parse()`, `get_text()`, `get_thumbnail()` |
| **Chiến lược đột biến** | Coverage-guided mutational fuzzing (Entropic power schedule: 0xFF, 100) |

---

## 2. Báo cáo Số liệu Thực thi (Execution Metrics)

Chiến dịch kiểm thử được thực hiện qua 3 đợt chạy độc lập nhằm đo lường tính ổn định theo thời gian, theo số lượt lặp (iterations) và khả năng tái lập:

### 2.1. Bảng tổng hợp số liệu các đợt chạy

| Đợt kiểm thử | Cấu hình tham số | Thời gian chạy | Tổng số lượt thử (Runs) | Tốc độ trung bình (exec/s) | Mức tiêu thụ RAM (RSS) | Kết quả ghi nhận |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Đợt 1 (Time-boxed)** | `-max_total_time=300` | 300 giây (5 phút) | ~4.200 runs | ~14 - 18 exec/s | 170 MB | Hoàn tất an toàn (0 crash) |
| **Đợt 2 (Run-boxed)** | `-runs=10000` | ~680 giây (~11 phút) | 10.000 runs | ~15 exec/s | 172 MB | Hoàn tất an toàn (0 crash) |
| **Đợt 3 (Reproduce)** | `minimized_inputs/crash_sample_01.bin` | 68 ms | 1 run | N/A (Standalone) | 169 MB | Chạy thành công (Pass) |

### 2.2. Phân tích hiệu năng và bộ nhớ
- **Tốc độ thực thi:** Đạt trung bình 14–18 exec/s. Tốc độ này phù hợp với đặc thù của `TextDocumentParser`, do mỗi lượt thử nghiệm fuzzer phải:
  1. Ghi dữ liệu ra tệp tạm trên ổ đĩa (`tempfile.mkstemp`).
  2. Khởi tạo đối tượng parser và thư mục scratch tạm.
  3. Giải mã text và khởi tạo đối tượng ảnh Pillow (`Image.new`).
  4. Vẽ text lên ảnh (`ImageDraw.Draw.text`) và nén thành tệp ảnh `WebP` (`img.save`).
  5. Dọn dẹp tệp tạm qua khối `finally` (`os.unlink` và `parser.cleanup()`).
- **Quản lý bộ nhớ (Memory Stability):** Chỉ số RSS duy trì ổn định quanh mức **169 MB – 172 MB** xuyên suốt 10.000 lượt chạy. Không xuất hiện hiện tượng rò rỉ bộ nhớ (Memory Leak) hoặc tăng RAM đột biến.

---

## 3. Báo cáo Kết quả Lỗi (Crash Report)

### 3.1. Danh sách ngoại lệ phát hiện
Qua hơn 14.000 lần sinh dữ liệu đột biến từ Atheris, fuzzer **không phát hiện bất kỳ sự cố dừng tiến trình đột ngột (Crash / SIGSEGV) hay ngoại lệ chưa được bắt (Unhandled Exception)**.

```text
=================================================================
== FINAL FUZZING RUN RESULTS ==
  - Uncaught Exceptions: 0
  - Memory Leaks: 0
  - Segmentation Faults: 0
  - Invariant Violations: 0
  - Unique Crash Artifacts: 0
=================================================================
```

### 3.2. Đánh giá việc tái hiện mẫu `crash_sample_01.bin`
Khi thực thi fuzzer ở chế độ Standalone với tệp `tests/fuzzing/minimized_inputs/crash_sample_01.bin` (kích thước 305 bytes chứa header PDF `%PDF-1.4`):
```text
/usr/src/paperless/tests/fuzzing/fuzz_parser.py: Running 1 inputs 1 time(s) each.
Running: /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin
Executed /usr/src/paperless/tests/fuzzing/minimized_inputs/crash_sample_01.bin in 68 ms
*** NOTE: fuzzing was not performed, you have only
          executed the target code on a fixed set of inputs. ***
```
- **Hiện tượng:** Quá trình thực thi hoàn tất trong 68 ms mà không phát sinh lỗi.
- **Ý nghĩa:** Thông báo `NOTE: fuzzing was not performed` là cơ chế mặc định của `libFuzzer` khi nhận đầu vào là tệp đơn lẻ (thay vì thư mục corpus). Target đã đọc thành công chuỗi byte của tệp và tạo thumbnail tương ứng mà không gặp bất kỳ lỗi nào.

---

## 4. Phân tích Nguyên nhân Gốc rễ (Root Cause Analysis - RCA)

Câu hỏi trọng tâm: *Vì sao `TextDocumentParser` không bị sập (crash) ngay cả khi nhận hàng nghìn luồng byte rác, byte phân mảnh hoặc cấu trúc nhị phân phức tạp?*

Đội ngũ QA đã phân tích chi tiết mã nguồn triển khai thực tế của Paperless-ngx để giải thích cơ chế phòng vệ này:

### 4.1. Cơ chế phòng thủ giải mã văn bản (`read_file_handle_unicode_errors`)
Tại `src/documents/parsers.py`, hàm đọc file được cài đặt với chiến lược xử lý ngoại lệ nhiều tầng:

```python
def read_file_handle_unicode_errors(self, filepath: Path) -> str:
    try:
        text = filepath.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        self.log.warning(f"Unicode error during text reading, continuing: {e}")
        text = filepath.read_bytes().decode("utf-8", errors="replace")
    return text
```

- **Phân tích kỹ thuật:**
  1. Khi fuzzer đưa vào chuỗi byte UTF-8 hợp lệ, hàm giải mã bình thường qua `read_text()`.
  2. Khi fuzzer đưa vào byte rác (ví dụ: `0x8a`, `0xfa`, `0xe1`, `0xfe`... không thuộc bảng mã UTF-8 chuẩn), Python ném ra `UnicodeDecodeError`.
  3. Khối `except UnicodeDecodeError` lập tức chặn ngoại lệ này, ghi log cảnh báo và gọi lại cơ chế `decode('utf-8', errors='replace')`.
  4. Mọi byte hỏng đều được chuyển thành ký tự thay thế `\ufffd` (ký hiệu Unicode replacement character: ``).
  5. Nhờ đó, hàm **luôn luôn trả về đối tượng `str` hợp lệ** mà không bao giờ để ngoại lệ thoát ra ngoài làm sập tiến trình.

### 4.2. Khả năng chịu lỗi của thư viện đồ họa Pillow khi tạo Thumbnail
Tại phương thức `get_thumbnail()`:

```python
def get_thumbnail(self, document_path: Path, mime_type, file_name=None) -> Path:
    text = self.read_file_handle_unicode_errors(document_path)

    img = Image.new("RGB", (500, 700), color="white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(
        font=settings.THUMBNAIL_FONT_NAME,
        size=20,
        layout_engine=ImageFont.Layout.BASIC,
    )
    draw.text((5, 5), text, font=font, fill="black")

    out_path = self.tempdir / "thumb.webp"
    img.save(out_path, format="WEBP")

    return out_path
```

- **Phân tích kỹ thuật:**
  - Thư viện Pillow với layout `ImageFont.Layout.BASIC` xử lý chuỗi ký tự thay thế `` rất an toàn: vẽ ô vuông hoặc ký tự rỗng mà không gây tràn bộ đệm (Buffer Overflow) hay dừng tiến trình.
  - Định dạng nén `WEBP` lưu trữ ảnh render tĩnh một cách trơn tru.

### 4.3. Đánh giá tính an toàn của vòng đời tài nguyên (Resource Lifecycle)
- Toàn bộ tệp tạm do Fuzzer tạo ra được bảo vệ bằng cấu trúc `try ... finally: os.unlink(temp_path)`.
- Thư mục tạm `self.tempdir` bên trong `TextDocumentParser` được dọn sạch qua hàm `parser.cleanup()`.
- Việc giải phóng tài nguyên triệt để sau mỗi lượt chạy giúp hệ điều hành không bị cạn kiệt file descriptor hoặc bộ nhớ đĩa.

---

## 5. Kết luận & Khuyến nghị QA

### 5.1. Kết luận
1. **Tính vững chắc (Robustness):** `TextDocumentParser` của Paperless-ngx v2.12.1 đạt mức độ tin cậy và an toàn rất cao đối với dữ liệu văn bản thuần túy và dữ liệu nhị phân ngẫu nhiên.
2. **Khả năng tự phục hồi (Resilience):** Cơ chế fallback `errors="replace"` là một mẫu thiết kế phòng thủ (Defensive Programming Pattern) hiệu quả, bảo vệ hệ thống khỏi các cuộc tấn công từ chối dịch vụ (DoS) bằng tệp văn bản độc hại.
3. **Phù hợp bất biến (Invariants Validation):** Tất cả 6 bất biến (từ INV-01 đến INV-06) được thiết lập ở Phần E đều được thỏa mãn trong suốt chiến dịch kiểm thử.

### 5.2. Khuyến nghị cho các giai đoạn tiếp theo
- **Mở rộng phạm vi Fuzzing:** Vì `TextDocumentParser` quá an toàn trước đầu vào văn bản, rủi ro tiềm ẩn thực sự của Paperless-ngx tập trung ở các Parser phức tạp hơn như:
  - `RasterisedDocumentParser` (phụ thuộc ImageMagick, Ghostscript, Tesseract OCR - C/C++ libraries dễ tổn thương bộ nhớ).
  - `TikaDocumentParser` và `MailDocumentParser` (xử lý MIME đa thành phần, định dạng MS Office).
- **Đóng góp cho dự án:** Kết quả kiểm thử này là minh chứng chất lượng (QA Evidence) vững chắc để đưa vào Báo cáo Tổng kết Master của nhóm.
