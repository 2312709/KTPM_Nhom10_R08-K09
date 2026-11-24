# Sprint 1 Planning and Ownership

## Sprint Goal

Dựng Paperless-ngx local thành công, khóa phiên bản và môi trường, hoàn tất phân tích kiến trúc/thiết kế, đồng thời chuẩn bị Atheris harness và seed corpus cho chiến dịch fuzzing.

## Planning record

- Repository branch hiện tại: `2312688_DuongVanMinh`
- Baseline commit trước thay đổi S1.1: `169b8f2b1c6b0eb34065f18a20a79d5483cbff22`
- Repository-visible planning artifact: file này
- Trello/Jira/Discord board: chưa được cung cấp trong workspace; không giả định board ngoài repository tồn tại.
- Owner mapping được chốt trong file này để có thể audit; nhóm có thể đồng bộ lại lên board thật sau đó.

## Day 1 — S1.1 ownership

| Owner | Responsibility | Deliverable / acceptance evidence |
|---|---|---|
| Owner A — System Architect / Packager | Kiểm tra Git/branch; khóa Paperless tag/image/SHA; kiểm tra Docker Compose và các service thực tế | `tests/fuzzing/artifacts/baseline-manifest.json`; Compose config validation; runtime blocker nếu Docker daemon chưa chạy |
| Owner B — Fuzz Coder / RCA Analyst | Xác nhận parser class, source path và input interface thực tế trước khi sửa harness | Mapping `TextDocumentParser` trong baseline manifest; không sửa harness ở S1.1 |
| Owner C — Corpus & Test Design | Kiểm tra seed corpus hiện có, kích thước và SHA-256; xác nhận input contract | Seed manifest trong baseline manifest; không tạo lại corpus |
| Owner D — Scrum Master / QA Manager / Reporter | Ghi Sprint Goal, ownership và backlog; rà soát traceability | File backlog này; cập nhật board thật nếu nhóm cung cấp quyền truy cập |

## Day 1 checklist

- [x] Ghi branch và baseline commit trước thay đổi S1.1.
- [x] Ghi Paperless release/image, dependency và source-version evidence.
- [x] Validate `docker-compose.yml` bằng `docker compose config --quiet`.
- [x] Liệt kê Compose services và giải thích mapping worker theo kiến trúc thực tế.
- [x] Xác nhận parser source path và input interface.
- [x] Kiểm tra 8 seed hiện có bằng byte count và SHA-256.
- [ ] Chạy container health check sau khi Docker Desktop Linux engine được khởi động.
- [ ] Đồng bộ backlog này lên Trello/Jira/Discord nếu nhóm có board thật.

## Board availability ruling

Không có board ngoài repository trong workspace hiện tại. Vì vậy file này là nguồn planning có thể kiểm tra được cho S1.1; không tuyên bố Trello/Jira đã được tạo hoặc cập nhật. Việc thiếu board không làm mất owner mapping, nhưng nhóm phải bổ sung liên kết board trước Sprint 1 Review nếu yêu cầu môn học bắt buộc bằng chứng board.
