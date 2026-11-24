# BÁO CÁO PHẦN H: HƯỚNG DẪN TÁI LẬP MÔI TRƯỜNG & ĐÓNG GÓI BẢN PHÁT HÀNH
**Môn học:** Kiểm thử Phần mềm (Software Testing)  
**Giảng viên hướng dẫn:** ThS. Nguyễn Thế Lâm - Khoa CNTT, Trường Đại học Đà Lạt  
**Nhóm thực hiện:** Nhóm 10  
**Tổ hợp đề tài:** [R08: paperless-ngx/paperless-ngx] × [K09: Fuzz Testing]  
**Vai trò phụ trách:** Thành viên A – System Architect & Packager  

---

## 1. Khóa Cứng Mã Nguồn & Thông Tin Phiên Bản Đóng Gói (Code & Artifact Pinning)

Nhằm đảm bảo tính xác định (Determinism), tránh hiện tượng trôi mã nguồn (Code Drift) khi nhánh `main`/`dev` của Paperless-ngx phát hành tính năng mới làm sai lệch kết quả kiểm thử, Thành viên A đã thực hiện khóa cứng (Pin) toàn bộ cấu hình như sau:

| Thông số / Thuộc tính | Giá trị Khóa cứng (Pinned Values) | Ghi chú & Mục đích |
| :--- | :--- | :--- |
| **Kho mã nguồn gốc (Upstream Repo)** | `https://github.com/paperless-ngx/paperless-ngx.git` | Mã nguồn Paperless-ngx chính thức (Tag `v2.12.1`). |
| **Kho mã nguồn kiểm thử của Nhóm 10** | `https://github.com/2312709/KTPM_Nhom10_R08-K09.git` | Branch hiện tại: `2312688_DuongVanMinh` (chứa mã nguồn, Docker, docs A-H và `tests/fuzzing`). Tên `nhom10-qa-fuzzing` chỉ là alias lịch sử. |
| **Thẻ phát hành cố định (Release Tag)** | `v2.12.1` | Phiên bản phát hành ổn định (Production Stable). |
| **Mã băm Commit cố định (Commit SHA)** | `5f416a2b3478bd06569b0fa0d27cb0bb03ef0ecb` | SHA upstream được khai báo cho tag `v2.12.1`; chưa xác minh cục bộ. Commit baseline của repository nhóm nằm trong `tests/fuzzing/artifacts/baseline-manifest.json`. |
| **Hình ảnh Docker Base** | `ghcr.io/paperless-ngx/paperless-ngx:2.12.1` | Image runtime của Compose; Compose không mount trực tiếp `./src` hoặc `tests/fuzzing`, nên phải staging bằng `docker compose cp`. Đây là pinned-image validation; nó không chạy source repo `3.2.1`. |
| **Môi trường Python & Thư viện Fuzzing** | `Python >=3.11`, `atheris==2.3.0` | `atheris` được cài trong `Dockerfile.fuzz`; không khẳng định các pin `pikepdf`/`pillow` cũ khi image runtime chưa được kiểm tra. |

---

## 2. Quy trình Dành cho Giảng viên / Đánh giá viên Tái Lập (Reproduce) trên Máy Mới

Tài liệu này cung cấp quy trình có thể tái lập trên máy sạch với các phiên bản và giới hạn đã khóa. Do Compose hiện chạy image `2.12.1` nhưng source repo là `3.2.1`, tài liệu tách riêng pinned-image validation khỏi repository-source verification; chưa có cơ sở để tuyên bố tái lập 100% giữa hai mã nguồn này.

**Phạm vi phiên bản cần ghi nhận:**

- **Pinned-image validation:** `docker-compose.yml` dùng `ghcr.io/paperless-ngx/paperless-ngx:2.12.1`; lệnh staging chỉ đưa harness/corpus vào container, không mount `./src`.
- **Repository-source verification:** source checkout `3.2.1` tại `src/`; trạng thái `PENDING_RUNTIME` vì Compose hiện không build/use `Dockerfile.fuzz` với source checkout. `Dockerfile.fuzz` chỉ mở rộng image `2.12.1` bằng Atheris, không phải image source-aligned `3.2.1`.

```mermaid
graph TD
    Step1["1. Chuẩn bị Máy sạch<br/>(Git, Docker Engine, Compose)"] --> Step2["2. Clone Repository Kiểm thử<br/>git clone -b 2312688_DuongVanMinh ..."]
    Step2 --> Step3["3. Khởi chạy Hệ thống Container<br/>docker compose up -d"]
    Step3 --> Step4["4. Kiểm tra Trạng thái<br/>docker compose ps"]
    Step4 --> Step5["5. Tái hiện Kiểm thử Fuzzing<br/>Chạy Fuzz Target với Minimized Inputs"]
    Step5 --> Step6["6. Đối chiếu Kết quả Log & Crash<br/>với Báo cáo Phần G"]
```

### Bước 1: Clone Kho Mã Nguồn Kiểm thử của Nhóm 10
Trên máy sạch (đã cài Git và Docker Desktop/Docker Engine), mở Terminal và thực hiện:

```bash
# Clone repository của nhóm tại nhánh kiểm thử chính thức
git clone -b 2312688_DuongVanMinh https://github.com/2312709/KTPM_Nhom10_R08-K09.git paperless-ngx-fuzzing

# Di chuyển vào thư mục dự án
cd paperless-ngx-fuzzing

# Xác nhận mã nguồn hạt nhân và tài liệu đã hiện diện đầy đủ
ls -la src/
ls -la docs/
```

### Bước 2: Thiết lập File Môi trường và Khởi động Container Stack
Nhóm đã đóng gói sẵn file `.env.example` với đầy đủ cấu hình chuẩn xác:

```bash
# Tạo file .env từ file mẫu
cp .env.example .env

# Phân quyền cho các thư mục dữ liệu cục bộ (đối với Linux/macOS)
chmod -R 777 data media consume export

# Khởi chạy toàn bộ hệ thống bằng Docker Compose
docker compose up -d
```

*Kiểm tra trạng thái sẵn sàng của dịch vụ:*
```bash
docker compose ps
```
*Kết quả cần đối chiếu khi Docker runtime khả dụng:*
- service `broker` — Redis, không publish port host
- service `db` — PostgreSQL, không publish port host
- service `webserver` — Paperless API/UI tại `http://localhost:8000`
- service `seed-samples` — job Alpine chạy một lần rồi có thể ở trạng thái `Exited (0)`

Tên service dùng trong lệnh là `broker`, `db`, `webserver`, `seed-samples`; tên container cố định tương ứng là `paperless-broker`, `paperless-db`, `paperless-webserver`, `paperless-seed`.

*Truy cập giao diện Web để kiểm chứng:* Mở trình duyệt tại `http://localhost:8000`.

---

## 3. Quy trình Tái Lập Chiến dịch Fuzz Testing & Tái Hiện Lỗi (Defect Reproduction)

### 3.1. Chạy lại Toàn bộ Chiến dịch Fuzzing Tự động (Regression Fuzz Run)
Để kiểm tra bounded target hiện tại `TextDocumentParser`, trước tiên phải staging harness/corpus vì Compose không mount repository vào `webserver`:

```bash
# Chạy sau khi stack đã sẵn sàng; không sửa corpus trong repository
docker compose exec webserver mkdir -p /tmp/fuzzing
docker compose cp tests/fuzzing/. webserver:/tmp/fuzzing/
# Seed-only: tám file seed-* đã audit, giới hạn chiến dịch 30 KiB
docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py -max_len=30720 /tmp/fuzzing/corpus/seed-01-simple.pdf /tmp/fuzzing/corpus/seed-02-even-page.pdf /tmp/fuzzing/corpus/seed-03-rtl.pdf /tmp/fuzzing/corpus/seed-04-simple.png /tmp/fuzzing/corpus/seed-05-noalpha.png /tmp/fuzzing/corpus/seed-06-mail-first.pdf /tmp/fuzzing/corpus/seed-07-mail-sample.png /tmp/fuzzing/corpus/seed-08-no-dpi.png
# Merged corpus tùy chọn: 8 seed + 47 generated = 55 file
docker compose exec webserver python3 /tmp/fuzzing/fuzz_parser.py -max_len=30720 /tmp/fuzzing/corpus/
```

- **Kết quả cần ghi sau runtime:** lưu raw log, exit code, thời gian chạy và checksum theo `tests/fuzzing/artifacts/s2-2-campaign-metrics-schema.json`. Hiện Docker engine không khả dụng, nên chưa có exec/sec, crash count, coverage hay kết luận zero-crash nào được xác nhận.

- **Determinism/reproducibility khi cần đánh giá 0-crash:** dùng protocol hai lần chạy độc lập của [S2.9 determinism/reproducibility](../tests/fuzzing/artifacts/s2-9-determinism-reproducibility.json). Protocol bắt buộc giữ nguyên commit, image/source mode, corpus, command/config và provenance; kết quả hiện vẫn `PENDING_RUNTIME`/`NOT_OBSERVED` vì chưa có hai campaign runtime.
- **Thu provenance cho S2.9:** sau khi A và B hoàn tất, chạy `manifest_collection.powershell` trên PowerShell hoặc `manifest_collection.bash` trên Bash trong artifact S2.9. Các lệnh tạo thư mục, thu commit/image/corpus hashes, lưu `start_time`, `end_time`, `duration_seconds`, seed status, crash-inventory hash, exact command, per-run config hash, raw-log/coverage hashes và exit code rồi ghi `s2-9-run-a-manifest.json`/`s2-9-run-b-manifest.json`. Mỗi run tạo `campaign-config.txt` từ exact command sau khi chỉ chuẩn hóa hậu tố `run-a`/`run-b` thành `run-X`; collection kiểm tra lại hash config và so sánh normalized command SHA-256, mismatch làm collection thất bại. Manifest suy ra `OBSERVED_COMPLETED`, `OBSERVED_NONZERO_EXIT` hoặc lỗi evidence từ các file đã thu; khi chưa có runtime, trạng thái cấp artifact vẫn giữ `PENDING_RUNTIME`/`NOT_OBSERVED`.
- Harness thử import `paperless_text.parsers.TextDocumentParser` trước, rồi fallback sang `paperless.parsers.text.TextDocumentParser`; input được ghi thành file tạm và truyền với MIME `text/plain`.

---

### 3.2. Tái hiện Lỗi Crash Độc lập (Bounded Crash Reproduction Contract)
Để kiểm chứng một ca lỗi (Crash / Defect) cụ thể đã được ghi nhận trong Báo cáo Phần G mà không cần phải chờ Fuzzer chạy hàng triệu lượt:

1. **Candidate hiện có (chưa xác minh):**
   Tệp inventory nằm tại [`tests/fuzzing/minimized_inputs/crash_sample_01.bin`](../tests/fuzzing/minimized_inputs/crash_sample_01.bin). S2.3/S2.5 phân loại file 305 byte này là `UNVERIFIED_CANDIDATE_INVENTORY_ONLY`, không phải crash đã xác nhận.

2. **Thực thi lệnh kiểm tra tái hiện:**
   ```bash
   # Đây là contract/pseudocode, chưa chạy vì harness hiện không có single-input replay.
   # Candidate phải được hash trước, wrapper gọi TestOneInput(candidate_bytes),
   # có timeout 60 giây và lưu stdout/stderr/exit code riêng.
   docker compose cp tests/fuzzing/minimized_inputs/crash_sample_01.bin webserver:/tmp/fuzzing/candidate.bin
   ```

3. **Quan sát kết quả tái hiện:**
   - Chỉ đánh dấu `VERIFIED_REPRODUCED` khi wrapper candidate-specific tạo được exit code/stack trace có provenance. Không được suy diễn `NOT_OBSERVED`, `PENDING_RUNTIME` hoặc lỗi khi copy thành zero crash.
   - Quy trình bounded replay, hash và disposition đầy đủ nằm tại [`s2-3-crash-triage.json`](../tests/fuzzing/artifacts/s2-3-crash-triage.json); RCA hiện tại là source-grounded và `NO_VERIFIED_CRASH` tại [`s2-5-root-cause-analysis.json`](../tests/fuzzing/artifacts/s2-5-root-cause-analysis.json).

---

## 4. Bảng Truy Vết Căn Nguyên Lỗi (Defect Traceability Matrix: Failure → Error → Fault)

Áp dụng phương pháp luận gỡ rối và truy vết căn nguyên chuẩn từ **Bài thực hành 1 & Bài thực hành 2**:

| Tiêu chí phân tích | Trạng thái hiện tại của candidate/parser target |
| :--- | :--- |
| **Mô tả Hỏng hóc quan sát được (Failure)** | Chưa có failure runtime đã xác minh. `crash_sample_01.bin` chỉ là candidate inventory 305 byte; Docker runtime và candidate-specific replay chưa chạy. |
| **Sai lệch trạng thái hệ thống (State Error)** | `NOT_OBSERVED`: chưa có stack trace, exit code, ingestion record hoặc worker failure được thu từ runtime. Không diễn giải trạng thái này thành zero crash. |
| **Khiếm khuyết trong mã nguồn (Fault)** | Chưa thiết lập fault cho candidate. Target hiện tại là `TextDocumentParser` tại `src/paperless/parsers/text.py`; source-grounded behavior (decode/BOM/NUL/thumbnail) được ghi tại `tests/fuzzing/artifacts/s2-5-root-cause-analysis.json`. |
| **Đề xuất khắc phục (Remediation)** | Không sửa source khi chưa có reproduced failure. Nếu runtime xác minh crash, giữ input/log/hash, trích xuất stack bounded, deduplicate theo error mechanism + call-stack hash rồi mới mở ticket/remediation. |

---

## 5. Xây dựng Bộ Kiểm thử Hồi quy (Regression Test Suite)

Dựa trên nguyên tắc xây dựng bộ kiểm thử hồi quy trong **Bài thực hành 3 (Kiểm thử Hộp đen)**, sau khi lỗi đã được phát hiện và sửa chữa (Bug Fix), nhóm thiết lập bộ **5 ca kiểm thử hồi quy trọng tâm** nhằm xác minh tính ổn định của hệ thống mà không làm gãy các tính năng cũ:

| Mã Test ID | Tệp đầu vào (Input File) | Mục tiêu kiểm định (Verification Goal) | Kết quả kỳ vọng (Expected Invariant) |
| :---: | :--- | :--- | :--- |
| **TC_REG_01** | `src/documents/tests/samples/simple.pdf` | Kiểm tra sample PDF có tồn tại cho parser/integration regression. | Chỉ đánh giá sau runtime; không thuộc target `TextDocumentParser` nếu chạy trực tiếp bằng harness. |
| **TC_REG_02** | `src/documents/tests/samples/simple.png` | Kiểm tra sample PNG có tồn tại cho parser/integration regression. | Chỉ đánh giá sau runtime; không claim OCR/thumbnail trước khi có evidence. |
| **TC_REG_03** | `tests/fuzzing/minimized_inputs/crash_sample_01.bin` | Candidate inventory cần candidate-specific replay. | `UNVERIFIED` cho đến khi có input hash, exit code và stack trace provenance. |
| **TC_REG_04** | `src/documents/tests/samples/password-is-test.pdf` | Kiểm tra sample PDF có mật khẩu bảo vệ. | Runtime evidence pending; không phải test tự động của `fuzz_parser.py`. |
| **TC_REG_05** | `src/documents/tests/samples/double-sided-odd.pdf` | Kiểm tra sample PDF hai mặt có số trang lẻ. | Runtime evidence pending; không phải test tự động của `fuzz_parser.py`. |

*Lệnh kiểm tra hồi quy trên source checkout:*
```bash
python -m pytest src/documents/tests/test_parsers.py src/paperless/tests/parsers -q
```

Lệnh này bám theo test layout hiện tại trong repository (`src/documents/tests/test_parsers.py` và `src/paperless/tests/parsers`). Đây là repository-source verification cho source `3.2.1`, trạng thái `PENDING_RUNTIME`; chưa có kết quả pass được ghi nhận. Nó không thay thế fuzz harness.

Compose hiện không dùng `Dockerfile.fuzz` để build `webserver`, và `Dockerfile.fuzz` cũng không copy/mount source checkout. Vì vậy không được chạy lệnh pytest trên như thể nó kiểm tra image `2.12.1`; nếu cần image/source-aligned runtime, phải tạo và kiểm chứng một build riêng trước khi nâng trạng thái khỏi `PENDING_RUNTIME`.

## 6. Trạng thái kiểm chứng, Dọn dẹp và Xử lý sự cố

Tại thời điểm khóa Part H, các kiểm tra clone→env→compose→staging→fuzz/reproduce mới được kiểm tra tĩnh. Docker Desktop Linux engine không khả dụng (`npipe:////./pipe/dockerDesktopLinuxEngine`), vì vậy tài liệu này không tuyên bố clean reproduce, fuzz campaign, crash reproduction, coverage hay zero-crash thành công. Artifact kiểm chứng tĩnh là [`s2-7-part-h-verification.json`](../tests/fuzzing/artifacts/s2-7-part-h-verification.json).

Sau khi hoàn tất runtime verification, dọn stack và dữ liệu tạm bằng các lệnh có phạm vi rõ ràng:

```bash
docker compose exec webserver rm -rf /tmp/fuzzing
docker compose down --remove-orphans
```

Nếu stack đã dừng, bỏ qua lệnh `exec` và chạy `docker compose down --remove-orphans`; không dùng `docker compose down -v` trừ khi chủ động muốn xóa database/Redis volumes.

Các lỗi thường gặp:

- `Cannot connect to the Docker daemon`: khởi động Docker Desktop Linux engine, kiểm tra `docker info`, rồi mới chạy `docker compose up -d`.
- `No such service`: dùng đúng tên service `broker`, `db`, `webserver` hoặc `seed-samples`, không dùng tên container làm service name.
- `fuzz_parser.py`/corpus không tồn tại trong container: chạy lại `docker compose cp tests/fuzzing/. webserver:/tmp/fuzzing/` sau khi tạo `/tmp/fuzzing`.
- Thiếu `atheris`: dừng quy trình và ghi `PENDING_RUNTIME`; không coi lệnh thất bại là fuzz run.
- Candidate không tạo stack trace: giữ trạng thái `UNVERIFIED`/`NOT_OBSERVED`, lưu exit code và raw output; không đổi thành zero crash.

---

## 7. Danh mục Đóng gói Sản phẩm Bàn giao (Deliverables Checklist)

Thành viên A đã hoàn tất đóng gói và cấu trúc toàn bộ gói sản phẩm theo đúng quy định đề tài:

```text
paperless-ngx-fuzzing/
├── docs/                                      # Thư mục Báo cáo Chuyên môn A-H
│   ├── 01_Phan_A_Tong_Quan_He_Thong.md        # [Thành viên A] Tổng quan, V-Model, Actor, Use Case, Module
│   ├── 02_Phan_B_Kien_Truc_He_Thong.md        # [Thành viên A] Container Diagram, CFG, McCabe Complexity, 3 Data Flows
│   ├── 03_Phan_C_Huong_Dan_Cai_Dat_Demo.md    # [Thành viên A] Hướng dẫn cài đặt & 4 loại kiểm thử hệ thống (Lab 5)
│   ├── 04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md   # [Thành viên D] Cơ sở lý thuyết Fuzzing & Phạm vi Scope
│   ├── 05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md # [Thành viên C] Thiết kế Test Model & Seed Corpus
│   ├── 06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md   # [Thành viên D/B] Kết quả Fuzzing, Metrics & Phân tích RCA
│   └── 07_Phan_H_Huong_Dan_Reproduce.md       # [Thành viên A] Hướng dẫn Tái lập Môi trường, Truy vết & Hồi quy
├── tests/
│   └── fuzzing/                               # Mã nguồn và Dữ liệu Kiểm thử Tự động
│       ├── corpus/                            # [Thành viên C] Bộ Seed Corpus ban đầu (PDF, PNG...)
│       ├── crashes/                           # [Thành viên B/C] Nhật ký và tệp tin crash thu được
│       ├── minimized_inputs/                  # [Thành viên C] Tệp tin gây crash đã được rút gọn tối giản
│       ├── fuzz_parser.py                     # [Thành viên B] Fuzz Target Harness Script (Atheris/libFuzzer)
│       └── README.md                          # [Thành viên B] Hướng dẫn chạy Fuzzing tự động (Phần F)
├── docker-compose.yml                         # [Thành viên A] Cấu hình môi trường chuẩn hóa cố định
├── .env.example                               # [Thành viên A] Mẫu biến môi trường kiểm thử
├── .gitignore                                 # [Thành viên A] Khử trừ dữ liệu tạm và file rác
├── README.md                                  # [Thành viên A] Master Readme định hướng dự án
├── Slide_Thuyet_Trinh.pptx                    # [Thành viên A & D] Slide thuyết trình báo cáo đề tài
└── Peer_Evaluation.xlsx                       # [Thành viên D] Bảng đánh giá chéo đóng góp 4 thành viên
```

---
*Tài liệu do Thành viên A (System Architect & Packager) biên soạn – Nhóm 10 KTPM (R08-K09).*

### S2.10 — Pivot gate và phạm vi tái lập

Trước khi mở rộng target, B/C phải đối chiếu [`s2-10-conditional-scope-pivot.json`](../tests/fuzzing/artifacts/s2-10-conditional-scope-pivot.json): target chính phải có run đã xác minh 24–48 giờ, không có bug mới đã xác minh, và coverage đạt threshold được D/E phê duyệt. Nếu thiếu bất kỳ điều kiện nào, giữ `MAIN_SCOPE_LOCKED`; không chạy hoặc diễn giải pivot như kết quả của `TextDocumentParser`. Docker hiện không khả dụng nên quyết định là `PENDING_GATE`/`BLOCKED_RUNTIME`.
