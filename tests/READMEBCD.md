## 13/10/2026 - 11h16->11h46
- Sau 30 phút, Fuzzer đã tìm ra 48 kịch bản byte đặc biệt giúp mở rộng tối đa độ bao phủ mã nguồn (Code Coverage).
- Dùng tập file này để làm gì cho bước tiếp theo?
Tập file corpus tiến hóa này chính là nguyên liệu cốt lõi để bàn giao cho Thành viên C và Thành viên D hoàn thiện báo cáo và bài test:
A.. Phục vụ công việc của Thành viên C (Corpus & Test Designer):
* Lưu giữ bộ Corpus tiến hóa: Thành viên C sẽ dùng bộ corpus 48 file này làm "Seed Corpus mở rộng" cho các đợt Fuzzing tiếp theo.
*  Đo lường Code Coverage (Độ bao phủ code): Dùng bộ corpus này chạy qua công cụ coverage.py để xuất báo cáo tỷ lệ % dòng code đã được test trong TextDocumentParser (dùng để viết Phần E: docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md).

B.. Phục vụ công việc của Thành viên D (QA Manager & RCA Analyst):
* Thu thập Metrics: Dùng các chỉ số thu được (48 corpus mới, số vụ thử, exec/sec, time: 30 phút) để đưa vào Phần G: docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md.
* Chứng minh độ tin cậy: Báo cáo giảng viên rằng Fuzzer đã thử hàng trăm nghìn payload đột biến khác nhau nhưng SUT vẫn xử lý an toàn (Pass Fuzzing Campaign trên scope TextDocumentParser).
