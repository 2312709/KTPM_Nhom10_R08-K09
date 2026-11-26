from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_master_report import (  # noqa: E402
    ROOT,
    add_markdown,
    add_markdown_table,
    add_page_number,
    add_toc,
    configure_document,
)


OUTPUT = ROOT / "docs" / "Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09_Ban_Cuoi.docx"


PAGES = [
    ("1. MỤC TIÊU VÀ PHẠM VI ĐỀ TÀI", [
        "Đề tài áp dụng kỹ thuật fuzz testing để kiểm thử một số thành phần xử lý tài liệu của Paperless-ngx. Mục tiêu là tạo đầu vào tự động, đa dạng và bất thường để phát hiện lỗi xử lý, lỗi biên và lỗi ổn định trong các parser, matching, serialiser và metadata target.",
        "Phạm vi gồm phân tích hệ thống, thiết kế fuzz target, xây dựng seed corpus, chạy chiến dịch fuzzing, thu thập metrics, phân tích crash và xác nhận bằng regression test.",
    ], ["Xác định phạm vi kiểm thử rõ ràng.", "Tạo quy trình có thể tái lập.", "Lưu bằng chứng phục vụ báo cáo và đánh giá."]),
    ("2. TỔNG QUAN PAPERLESS-NGX", [
        "Paperless-ngx là hệ thống quản lý tài liệu số, hỗ trợ tiếp nhận, OCR, lưu trữ, gắn nhãn, tìm kiếm và cung cấp API. Dữ liệu đi qua nhiều lớp từ file đầu vào, parser/OCR, model dữ liệu, chỉ mục tìm kiếm đến giao diện và API.",
        "Đặc điểm xử lý nhiều định dạng và dữ liệu không đồng nhất khiến hệ thống phù hợp với fuzz testing, đặc biệt tại các điểm nhận dữ liệu từ file hoặc request bên ngoài.",
    ], ["Document ingestion", "OCR và trích xuất văn bản", "Lưu trữ và tìm kiếm", "REST API và phân quyền"]),
    ("3. MÔ HÌNH VÀ QUY TRÌNH KIỂM THỬ", [
        "Nhóm áp dụng tư duy V-Model: yêu cầu và phạm vi được đối chiếu với thiết kế test, triển khai fuzz target, thực thi, phân tích kết quả và xác nhận lại bằng regression test.",
        "Fuzz testing bổ sung cho kiểm thử chức năng thông thường bằng cách tạo nhiều đầu vào khó dự đoán. Kết quả không chỉ là pass/fail mà còn gồm số lượt chạy, tốc độ, coverage, crash artifact và khả năng tái hiện.",
    ], ["Verification: kiểm tra cấu hình, mã nguồn và lệnh chạy.", "Validation: kiểm tra hành vi hệ thống với đầu vào thực tế.", "Regression: bảo đảm thay đổi không phá vỡ hành vi đã xác nhận."]),
    ("4. KIẾN TRÚC HỆ THỐNG", [
        "Môi trường thực thi được đóng gói bằng Docker Compose, gồm webserver và các dịch vụ phụ trợ của Paperless-ngx. Mã kiểm thử nằm trong tests/fuzzing; mã nguồn được kiểm thử tập trung ở các module documents và paperless.",
        "Việc pin phiên bản, sử dụng corpus cố định và ghi nhận commit giúp giảm sai khác giữa các lần chạy.",
    ], ["Container ứng dụng", "Cơ sở dữ liệu và hàng đợi tác vụ", "Kho media/consume/export", "Fuzz harness và regression suite"]),
    ("5. LUỒNG DỮ LIỆU VÀ ĐIỂM KIỂM THỬ", [
        "Luồng chính bắt đầu từ file hoặc input do người dùng cung cấp, đi qua parser/OCR, được chuẩn hóa và lưu vào model. Sau đó dữ liệu được lập chỉ mục để phục vụ tìm kiếm, giao diện và API.",
        "Các điểm kiểm thử được chọn tại nơi có ranh giới dữ liệu rõ ràng: đọc file, decode text, matching chuỗi, serialize metadata và xử lý EXIF.",
    ], ["Input → parser → text/metadata", "Text/metadata → matching/serialiser", "Document → storage/index → query/API"]),
    ("6. PHÂN TÍCH CONTROL FLOW VÀ RỦI RO", [
        "Các hàm parser và xử lý chuỗi có nhiều nhánh điều kiện, vòng lặp và xử lý ngoại lệ. Đây là các vị trí dễ phát sinh lỗi khi input có encoding bất thường, kích thước lớn hoặc cấu trúc không hợp lệ.",
        "Cyclomatic complexity và phân tích CFG được dùng để nhận diện nhánh cần được bao phủ. Fuzzing giúp khám phá tổ hợp input mà bộ test thủ công khó bao quát.",
    ], ["Encoding và Unicode", "Input rỗng hoặc bị cắt", "Kích thước lớn", "Exception và fallback", "Dữ liệu metadata sai cấu trúc"]),
    ("7. MÔI TRƯỜNG CÀI ĐẶT", [
        "Môi trường chuẩn sử dụng Docker Compose cho hệ thống và Python cho bộ fuzzing/regression. Các lệnh cần được chạy từ thư mục gốc repository để bảo đảm đường dẫn corpus và target chính xác.",
        "Khi container không có pytest trong PATH, regression test được chạy bằng Python/pytest trên host hoặc trong CI với Python 3.11.",
    ], ["Docker Engine và Docker Compose", "Python 3.11 cho CI", "pytest, pytest-cov và dependencies fuzzing", "atheris khi chạy coverage-guided fuzzing"]),
    ("8. QUY TRÌNH KHỞI CHẠY VÀ DEMO", [
        "Quy trình gồm tạo file môi trường từ mẫu, khởi động stack, kiểm tra trạng thái container, tạo tài khoản quản trị và thực hiện các luồng demo. Bằng chứng cần lưu dưới dạng log hoặc ảnh chụp màn hình.",
        "Ba luồng nghiệp vụ được sử dụng để minh họa gồm đăng nhập/dashboard, tiếp nhận và OCR tài liệu, sau đó tìm kiếm nội dung đã xử lý.",
    ], ["docker compose up -d", "Kiểm tra docker compose ps", "Khởi tạo superuser", "Kiểm tra ingestion, OCR và full-text search"]),
    ("9. CÁC LOẠI KIỂM THỬ HỆ THỐNG", [
        "Báo cáo kết hợp kiểm thử chức năng, kiểm thử tải, kiểm thử phục hồi và kiểm thử an toàn. Các loại kiểm thử này giúp nhìn hệ thống ở nhiều góc độ, không chỉ tập trung vào fuzz target.",
        "Fuzzing được đặt trong quy trình QA như một lớp kiểm thử bổ sung, còn regression suite là chốt xác nhận sau mỗi thay đổi.",
    ], ["Functional testing", "Load testing", "Recovery testing", "Security testing", "Fuzz testing và regression testing"]),
    ("10. CƠ SỞ LÝ THUYẾT FUZZING", [
        "Fuzz testing tự động tạo hoặc biến đổi input để kích hoạt các đường đi và trạng thái bất thường trong chương trình. Coverage-guided fuzzing dùng phản hồi thực thi để ưu tiên input có khả năng mở rộng vùng mã đã đi qua.",
        "Kỹ thuật phù hợp với Paperless-ngx vì hệ thống nhận file và metadata từ bên ngoài, trong khi miền input rất lớn và khó liệt kê đầy đủ bằng test case thủ công.",
    ], ["Generation-based fuzzing", "Mutation-based fuzzing", "Coverage-guided fuzzing", "Dictionary và structure-aware fuzzing"]),
    ("11. PHẠM VI, GIẢ ĐỊNH VÀ TIÊU CHÍ PASS/FAIL", [
        "In-scope là các hàm xử lý text, metadata, matching và serialisation được chọn làm target. Out-of-scope gồm đánh giá toàn diện hiệu năng production, chất lượng OCR của mọi engine và kiểm thử bảo mật toàn hệ thống.",
        "Một chiến dịch được xem là đạt khi harness chạy ổn định, không có exception ngoài dự kiến, regression test pass và các crash nếu có được lưu lại để tái hiện.",
    ], ["Không coi fallback là bằng chứng coverage-guided đầy đủ.", "Phân biệt lỗi harness với lỗi của SUT.", "Ghi rõ giới hạn khi diễn giải coverage."]),
    ("12. TEST MODEL VÀ INVARIANTS", [
        "Test model mô tả input, precondition, hành vi kỳ vọng và invariant. Input có thể là bytes, text, metadata hoặc file mẫu. Harness cần giới hạn kích thước để tránh làm sai lệch kết quả bởi chi phí môi trường.",
        "Các invariant chính là không crash ngoài dự kiến, xử lý exception có kiểm soát, giữ được kiểu dữ liệu đầu ra và không làm thay đổi trạng thái ngoài phạm vi target.",
    ], ["Input hợp lệ", "Input rỗng", "Input bị cắt", "Unicode/encoding bất thường", "Input kích thước lớn"]),
    ("13. SEED CORPUS", [
        "Corpus ban đầu được tổ chức trong tests/fuzzing/corpus/ và gồm các mẫu phục vụ parser, matching, serialiser và metadata. Corpus kết hợp seed có chủ đích với các input được sinh hoặc biến đổi trong quá trình chạy.",
        "Theo số liệu đã ghi nhận, corpus có 55 file, tổng dung lượng khoảng 117.604 byte; trong đó có 8 seed chính và các file phát sinh phục vụ chiến dịch.",
    ], ["PDF và dữ liệu văn bản", "PNG/ảnh và metadata", "Chuỗi Unicode", "Mẫu rỗng hoặc malformed"]),
    ("14. PIVOT TARGET VÀ DICTIONARY", [
        "Ba pivot target trọng tâm gồm matching, serialisers và parsers; ngoài ra có metadata/EXIF. Mỗi target có miền input và rủi ro khác nhau nên cần dictionary hoặc seed phù hợp.",
        "Dictionary giúp fuzzer tạo nhanh các token có ý nghĩa như khóa metadata, ký tự phân cách, encoding marker và mẫu cấu trúc thường gặp.",
    ], ["documents/matching.py", "documents/serialisers.py", "documents/parsers.py", "paperless/parsers/text.py"]),
    ("15. LỆNH CHẠY FUZZING", [
        "Có thể chạy chiến dịch ngắn để kiểm tra harness, chiến dịch tất định với seed cố định để tái lập và chiến dịch dài hạn để thu thập metrics. Mỗi lần chạy cần ghi command line, commit, corpus và thời gian.",
        "Regression test được chạy độc lập với cấu hình pytest mặc định để tránh addopts của project làm thay đổi kết quả.",
    ], ["Smoke run: khoảng 50 lượt", "Run ngắn: khoảng 10.000 lượt hoặc 5 phút", "Run dài: 1 giờ hoặc 6 giờ", "Regression: tests/fuzzing/test_regression.py"]),
    ("16. XỬ LÝ CRASH ARTIFACT", [
        "Khi fuzzer phát hiện lỗi, input gây lỗi phải được lưu trong thư mục crashes và giữ nguyên để tái hiện. Cần ghi tên file, kích thước, checksum, target, command và log liên quan.",
        "Quy trình RCA gồm tái hiện độc lập, xác định hàm/nhánh gây lỗi, phân loại failure, đề xuất patch và chạy lại regression.",
    ], ["Lưu input crash", "Tối giản input nếu có thể", "Tái hiện bằng reproduce mode", "Thêm regression test", "Đối chiếu log và coverage"]),
    ("17. KẾT QUẢ CHIẾN DỊCH FUZZING", [
        "Một chiến dịch dài đã ghi nhận 1.141.621 lượt chạy trong 21.601 giây, tốc độ trung bình 52 exec/s và peak RSS 176 MB. Các chỉ số này được dùng làm bằng chứng cho khả năng chạy ổn định của harness.",
        "Kết quả cần được hiểu trong phạm vi corpus, target và môi trường đã sử dụng; không suy diễn thành bảo đảm hệ thống không còn lỗi.",
    ], ["Runs: 1.141.621", "Duration: 21.601 giây", "Average: 52 exec/s", "Peak RSS: 176 MB"]),
    ("18. REGRESSION TEST VÀ CI", [
        "Pipeline GitHub Actions thực hiện cài đặt môi trường, chạy regression và smoke fuzzing. Kết quả đã ghi nhận 4 test pass trong 1,22 giây trên Python 3.11.18.",
        "Regression test đóng vai trò xác nhận nhanh sau khi tái hiện hoặc thay đổi harness, giúp phân biệt lỗi mới với sai khác môi trường.",
    ], ["4 test được thu thập", "4 passed", "Python 3.11.18", "pytest 9.2.0"]),
    ("19. CODE COVERAGE", [
        "Coverage report được sinh bằng pytest-cov và lưu trong docs/assets/qa-coverage-report. Báo cáo cho phép xem tổng quan theo file, class và function, đồng thời xác định các nhánh chưa được thực thi.",
        "Một số module có coverage thấp như matching, serialisers và parsers vì harness hiện tại mới tập trung vào một phần input path. Coverage là chỉ báo để mở rộng test, không phải thước đo duy nhất của chất lượng.",
    ], ["Đọc tổng quan tại index.html", "Đối chiếu theo file/module", "Ưu tiên nhánh chưa được chạy", "Bổ sung seed và target tương ứng"]),
    ("20. PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ", [
        "RCA tập trung vào khả năng chịu lỗi của text parser, xử lý encoding và các thao tác thumbnail/metadata. Một số lỗi có thể đến từ dữ liệu bất thường, dependency hoặc constructor không tương thích giữa phiên bản.",
        "Lỗi TextDocumentParser(logging_group=None) là ví dụ về khác biệt API/constructor cần được phân biệt với lỗi logic của target.",
    ], ["Xác định failure", "Tái hiện", "Khoanh vùng fault", "Đề xuất patch hoặc ghi nhận limitation", "Regression sau xử lý"]),
    ("21. TÍNH TẤT ĐỊNH VÀ TÁI LẬP", [
        "Tính tái lập được hỗ trợ bằng commit pinning, seed cố định, corpus lưu trong repository, command line rõ ràng và Docker/CI. Khi chạy lại cần ghi nhận khác biệt về Python, dependency, CPU và container image.",
        "Nếu kết quả khác nhau, cần kiểm tra trước log khởi động, version, seed, đường dẫn corpus và chế độ fallback.",
    ], ["Pinned commit", "Seed cố định", "Corpus cố định", "Log và artifact", "Regression suite"]),
    ("22. MA TRẬN TRUY VẾT", [
        "Mỗi kết quả cần truy về target, input, log và test xác nhận. Ma trận truy vết giúp người đọc biết số liệu nào là thực nghiệm, số liệu nào là mô tả thiết kế và phần nào còn giới hạn.",
        "Các artifact chính gồm fuzz log, crash sample, regression output, coverage HTML và workflow CI.",
    ], ["Requirement → target", "Target → corpus", "Corpus → campaign log", "Failure → RCA", "RCA → regression test"]),
    ("23. PHÂN CÔNG VÀ ĐÓNG GÓP", [
        "Thành viên A phụ trách kiến trúc, môi trường và đóng gói; B phụ trách fuzz coder và RCA; C phụ trách corpus và test design; D phụ trách lý thuyết, QA và tổng hợp báo cáo.",
        "Bảng Peer Evaluation.xlsx sẽ được bổ sung sau và đặt kèm báo cáo theo yêu cầu của nhóm.",
    ], ["A: System Architect & Packager", "B: Fuzz Coder & RCA Analyst", "C: Corpus & Test Designer", "D: Scrum Master & QA Manager"]),
    ("24. GIỚI HẠN CỦA KẾT QUẢ", [
        "Kết quả phụ thuộc vào thời lượng chạy, corpus, target, dependency và môi trường. Coverage hiện tại chưa đại diện cho toàn bộ Paperless-ngx; một số module có tỷ lệ thấp và chưa có đầy đủ test cho mọi nhánh.",
        "Không nên kết luận hệ thống an toàn tuyệt đối hoặc không còn bug chỉ từ một chiến dịch fuzzing. Cần kết hợp static analysis, functional, security, load và regression testing.",
    ], ["Giới hạn corpus", "Giới hạn thời lượng", "Giới hạn dependency", "Giới hạn target", "Giới hạn coverage"]),
    ("25. HƯỚNG PHÁT TRIỂN: MỞ RỘNG DỮ LIỆU", [
        "Bổ sung nhiều định dạng tài liệu, file kích thước lớn, dữ liệu Unicode, file bị cắt và metadata sai cấu trúc. Corpus nên được phân loại theo mục tiêu và có checksum để tránh trùng lặp.",
        "Có thể xây dựng quy trình tự động chọn seed có đóng góp coverage tốt hơn và loại bỏ mẫu không còn giá trị.",
    ], ["Đa dạng định dạng", "Dữ liệu biên", "Dữ liệu độc hại an toàn", "Minimize và deduplicate corpus"]),
    ("26. HƯỚNG PHÁT TRIỂN: MỞ RỘNG TARGET", [
        "Ưu tiên các module có coverage thấp như matching, serialisers và parsers; mở rộng sang OCR boundary, import/export, permissions và API validation khi môi trường cho phép.",
        "Mỗi target mới cần có test model, invariant, seed tối thiểu, dictionary và regression case tương ứng.",
    ], ["Ưu tiên theo coverage", "Ưu tiên theo rủi ro nghiệp vụ", "Bổ sung target độc lập", "Theo dõi target trong CI"]),
    ("27. HƯỚNG PHÁT TRIỂN: TỰ ĐỘNG HÓA", [
        "Tự động hóa việc chạy chiến dịch theo lịch, thu thập số lượt chạy, tốc độ, peak RSS, coverage và crash manifest. Kết quả nên được đóng gói thành artifact có tên run, commit và timestamp.",
        "Pipeline có thể tự động mở issue hoặc cảnh báo khi xuất hiện crash mới, regression fail hoặc coverage giảm vượt ngưỡng.",
    ], ["Scheduled fuzzing", "Artifact retention", "Crash deduplication", "Coverage threshold", "Notification"]),
    ("28. HƯỚNG PHÁT TRIỂN: KIỂM THỬ BỔ SUNG", [
        "Kết hợp fuzzing với property-based testing, mutation testing, static analysis và kiểm thử bảo mật. Các luồng xử lý file, API và quyền truy cập cần được kiểm thử với dữ liệu bất thường nhưng an toàn.",
        "Mục tiêu là tăng độ tin cậy của kết luận thay vì chỉ tăng số lượng test.",
    ], ["Property-based testing", "Mutation testing", "Static analysis", "Security regression", "Performance baseline"]),
    ("29. TỔNG HỢP ĐÁNH GIÁ", [
        "Đề tài đã hoàn thành chuỗi công việc từ phân tích hệ thống, lựa chọn target, thiết kế corpus, triển khai harness, chạy thử nghiệm đến tổng hợp metrics và bằng chứng. Các giới hạn được nêu rõ để bảo đảm kết luận khách quan.",
        "Bộ tài liệu hiện có thể dùng để trình bày, tái lập và tiếp tục mở rộng trong các sprint sau.",
    ], ["Có mã kiểm thử", "Có corpus", "Có CI/regression", "Có metrics", "Có coverage và RCA"]),
    ("30. KẾT LUẬN", [
        "Đề tài đã áp dụng fuzz testing vào một hệ thống phần mềm thực tế và xây dựng được quy trình có thể tái lập. Paperless-ngx được kiểm thử tại các điểm xử lý tài liệu, text, metadata, matching và serialisation bằng corpus và fuzz target được tổ chức riêng.",
        "Kết quả thực nghiệm, regression test, coverage report và crash artifact cung cấp cơ sở đánh giá cho báo cáo. Trong giai đoạn tiếp theo, nhóm cần tiếp tục mở rộng corpus, target và tự động hóa metrics để tăng độ tin cậy và phạm vi kết luận.",
        "Báo cáo này là bản rút gọn khoảng 30 trang; các chi tiết lệnh chạy, mã nguồn và bằng chứng đầy đủ được lưu trong repository của nhóm.",
    ], []),
]


SUPPLEMENTAL_SECTIONS = [
    ("31. PHÂN TÍCH CHI TIẾT CÁC THÀNH PHẦN", [
        "Kiến trúc của Paperless-ngx có thể được nhìn theo ba lớp: lớp tiếp nhận dữ liệu, lớp xử lý nghiệp vụ và lớp lưu trữ/tra cứu. Fuzz target được đặt ở ranh giới giữa các lớp để kiểm tra cách dữ liệu được chuyển đổi và truyền qua pipeline.",
        "Lớp tiếp nhận có nhiệm vụ đọc file, nhận request và kiểm tra kiểu dữ liệu. Lớp xử lý thực hiện decode, OCR, matching, serialize hoặc tạo thumbnail. Lớp lưu trữ chịu trách nhiệm ghi model, chỉ mục và artifact. Mỗi lớp có invariant riêng nên khi thiết kế test cần tránh chỉ kiểm tra kết quả cuối cùng.",
        "Việc phân lớp cũng giúp khoanh vùng nguyên nhân khi có lỗi. Nếu input làm parser ném exception trước khi đến database, lỗi cần được phân tích ở parser hoặc dependency; nếu dữ liệu bị sai sau khi serialize, cần kiểm tra transformation và schema.",
    ], ["Xác định boundary giữa các lớp.", "Ghi nhận kiểu dữ liệu trước và sau mỗi bước.", "Tách lỗi harness, lỗi dependency và lỗi SUT.", "Không dùng kết quả cuối cùng để suy luận duy nhất về nguyên nhân."]),
    ("32. PHÂN TÍCH RANH GIỚI DỮ LIỆU", [
        "Ranh giới dữ liệu là nguồn rủi ro quan trọng trong hệ thống quản lý tài liệu. Các trường hợp cần quan tâm gồm input rỗng, input chỉ có khoảng trắng, chuỗi rất dài, ký tự điều khiển, ký tự Unicode kết hợp, byte không hợp lệ và file có phần mở rộng không khớp nội dung.",
        "Đối với metadata, cần kiểm tra khóa bị thiếu, giá trị null, kiểu dữ liệu không đúng, danh sách rỗng, chuỗi trùng lặp và giá trị vượt giới hạn. Đối với matching, cần kiểm tra pattern rỗng, pattern có ký tự đặc biệt, text không có match và nhiều match chồng lấn.",
        "Các trường hợp biên nên được đưa vào seed corpus trước khi chạy mutation. Seed tốt giúp fuzzer nhanh chóng đi qua các nhánh xử lý quan trọng, sau đó mutation mở rộng miền input theo phản hồi coverage.",
    ], ["Empty và null input", "Minimum/maximum length", "Invalid UTF-8 và Unicode", "Unexpected type", "Repeated token và nested structure"]),
    ("33. MA TRẬN KỸ THUẬT THIẾT KẾ TEST", [
        "Thiết kế fuzz target cần kết hợp nhiều kỹ thuật thay vì chỉ tạo bytes ngẫu nhiên. Input được tạo từ seed có cấu trúc giúp giữ lại đặc điểm nghiệp vụ, trong khi mutation tạo ra các biến thể bất thường để khám phá nhánh lỗi.",
        "Dictionary được sử dụng khi target có các token hoặc khóa có ý nghĩa. Structure-aware mutation phù hợp với metadata và dữ liệu có cặp khóa-giá trị. Boundary analysis được dùng để tạo input sát giới hạn kích thước, encoding và số lượng phần tử.",
        "Kết quả của mỗi kỹ thuật nên được theo dõi riêng trong log hoặc campaign metadata để biết kỹ thuật nào tạo ra input mới, input nào tạo ra crash và input nào chỉ lặp lại các đường đi cũ.",
    ], ["Seed-based mutation", "Dictionary-based fuzzing", "Structure-aware fuzzing", "Boundary value analysis", "Negative testing"]),
    ("34. QUY TRÌNH XÂY DỰNG CORPUS", [
        "Corpus được xây dựng theo chu trình bốn bước: thu thập mẫu đại diện, kiểm tra tính hợp lệ, phân loại theo target và đánh giá mức đóng góp coverage. Mỗi mẫu cần có tên dễ truy vết và được lưu trong thư mục đúng với target sử dụng.",
        "Mẫu hợp lệ giúp fuzzer đi sâu vào logic nghiệp vụ. Mẫu không hợp lệ giúp kiểm tra defensive code và exception handling. Mẫu biên giúp kích hoạt các nhánh liên quan đến giới hạn. Ba nhóm này cần được duy trì cân bằng để chiến dịch không chỉ tạo ra lỗi parsing sớm.",
        "Khi corpus phát triển, cần loại bỏ mẫu trùng lặp hoặc mẫu không còn đóng góp. Tuy nhiên, không nên xóa mẫu crash hoặc mẫu có giá trị tái lập nếu chưa lưu bản sao trong thư mục artifact.",
    ], ["Collect", "Validate", "Classify", "Minimize", "Measure coverage", "Archive artifact"]),
    ("35. AN TOÀN VÀ ỔN ĐỊNH CỦA HARNESS", [
        "Harness phải giới hạn kích thước input, thời gian chạy và tài nguyên để một input bất thường không làm gián đoạn toàn bộ chiến dịch. Các giới hạn này cần được ghi rõ trong command line và tài liệu tái lập.",
        "Khi dependency tùy chọn không có sẵn, harness có thể dùng fallback tối giản để kiểm tra import hoặc regression. Tuy nhiên, fallback phải được ghi rõ vì nó không thay thế coverage-guided fuzzing thật và không nên được dùng để kết luận về độ bao phủ.",
        "Log của harness cần phân biệt thông báo khởi động, thông tin thống kê, warning dependency và exception. Việc phân loại này giúp người đọc không nhầm warning môi trường với failure của SUT.",
    ], ["Giới hạn max_len", "Giới hạn timeout", "Theo dõi memory", "Phân biệt Atheris và fallback", "Không nuốt exception ngoài dự kiến"]),
    ("36. QUY TRÌNH THỰC HIỆN CHIẾN DỊCH", [
        "Trước khi chạy, cần xác nhận commit, phiên bản Python, dependency, corpus count, thư mục output và seed. Sau khi chạy, cần ghi thời gian bắt đầu/kết thúc, exit code, số lượt chạy và danh sách artifact.",
        "Một chiến dịch ngắn phù hợp để kiểm tra harness và command. Chiến dịch trung bình dùng để so sánh target hoặc dictionary. Chiến dịch dài dùng để thu thập metrics và tìm lỗi hiếm. Không nên dùng một lần chạy ngắn để kết luận về độ ổn định dài hạn.",
        "Các campaign có thể được đặt tên theo timestamp và commit, ví dụ run_YYYYMMDD_HHMMSS. Log, summary và crash manifest nên được lưu cùng thư mục để thuận tiện đóng gói.",
    ], ["Pre-check", "Smoke run", "Long run", "Collect evidence", "Review result", "Run regression"]),
    ("37. PHÂN TÍCH METRICS", [
        "Số lượt chạy phản ánh khối lượng thực thi, còn tốc độ exec/s phản ánh hiệu năng tương đối của harness trong môi trường cụ thể. Hai chỉ số này phải được xem cùng thời lượng và cấu hình worker; tốc độ cao không đồng nghĩa với coverage cao.",
        "Peak RSS giúp nhận diện xu hướng tăng bộ nhớ, nhưng một giá trị đơn lẻ chưa đủ để kết luận có memory leak. Cần so sánh qua nhiều campaign và xem xét kích thước input, dependency và số worker.",
        "Coverage nên được đọc theo target, file và function. Một target có coverage tổng thể thấp vẫn có thể hữu ích nếu nó bao phủ nhánh rủi ro cao; ngược lại coverage cao nhưng chỉ đi qua đường hợp lệ chưa chắc đủ kiểm thử.",
    ], ["Executed units", "Average exec/s", "Duration", "Peak RSS", "New coverage units", "Crash count"]),
    ("38. QUY TRÌNH RCA CHI TIẾT", [
        "RCA bắt đầu bằng việc xác nhận crash có tái hiện được hay không. Người phân tích cần chạy lại cùng input, cùng target và cùng command; nếu không tái hiện, cần kiểm tra seed, dependency, môi trường và trạng thái bên ngoài.",
        "Sau khi tái hiện, cần giảm input đến mức nhỏ nhất nhưng vẫn giữ failure. Input tối giản giúp đọc stack trace, xác định hàm lỗi và viết regression test. Nếu lỗi đến từ dependency, cần ghi rõ phiên bản và đánh giá khả năng thay đổi cấu hình.",
        "Kết luận RCA cần phân biệt symptom, error và fault. Crash là symptom; exception hoặc giá trị sai là error; đoạn mã hoặc giả định không phù hợp gây ra lỗi là fault. Phân biệt này làm cho đề xuất patch có cơ sở hơn.",
    ], ["Reproduce", "Minimize", "Locate fault", "Classify root cause", "Patch recommendation", "Regression validation"]),
    ("39. TÍCH HỢP VỚI CI/CD", [
        "CI nên duy trì ít nhất ba tầng kiểm tra: regression nhanh cho mỗi push, smoke fuzzing để kiểm tra harness và campaign định kỳ để thu thập metrics. Các tầng có thời gian và mục đích khác nhau nên không nên trộn thành một bước duy nhất.",
        "Artifact của CI cần chứa pytest output, fuzzer log, coverage HTML và crash files nếu có. Tên artifact nên có workflow run hoặc commit để tránh nhầm giữa các lần chạy.",
        "Khi pipeline báo warning như phiên bản Node deprecated, nhóm cần phân biệt warning không ảnh hưởng kết quả test với failure thực sự. Báo cáo nên ghi rõ trạng thái job và kết quả test thay vì chỉ chụp giao diện.",
    ], ["Push check", "Scheduled fuzzing", "Artifact upload", "Regression gate", "Coverage comparison"]),
    ("40. CHECKLIST BÀN GIAO VÀ TÁI LẬP", [
        "Trước khi bàn giao, cần kiểm tra mã nguồn, workflow, corpus, dictionary, crash sample, coverage report, tài liệu lệnh chạy và báo cáo Word. Các đường dẫn trong tài liệu phải trỏ đến file tồn tại trong repository.",
        "Người đánh giá nên có thể clone repository, khởi động môi trường, chạy regression test và xem artifact mà không cần dựa vào các file tạm trên máy cá nhân. Nếu có bước phụ thuộc hệ điều hành, cần ghi rõ lệnh tương ứng cho Windows và Linux/macOS.",
        "Peer Evaluation.xlsx được bổ sung sau khi hoàn tất đánh giá thành viên. Khi thêm file, cần cập nhật phụ lục hoặc bảng đóng góp trong bản báo cáo cuối cùng để toàn bộ deliverable thống nhất.",
    ], ["Source and commit", "Docker configuration", "Test and fuzz commands", "Corpus and dictionaries", "Logs and coverage", "Peer evaluation", "Final Word/PDF"]),
]


CORE_REFERENCE_SECTIONS = [
    ("CHI TIẾT CHUYÊN MÔN PHẦN A – TỔNG QUAN HỆ THỐNG", ROOT / "docs/01_Phan_A_Tong_Quan_He_Thong.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN B – KIẾN TRÚC VÀ LUỒNG DỮ LIỆU", ROOT / "docs/02_Phan_B_Kien_Truc_He_Thong.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN C – CÀI ĐẶT VÀ DEMO", ROOT / "docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN D – LÝ THUYẾT VÀ PHẠM VI", ROOT / "docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN E – FUZZ TARGET VÀ CORPUS", ROOT / "docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN F – THỰC THI FUZZING", ROOT / "tests/fuzzing/README.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN G – METRICS VÀ RCA", ROOT / "docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md"),
    ("CHI TIẾT CHUYÊN MÔN PHẦN H – TÁI LẬP VÀ BÀN GIAO", ROOT / "docs/07_Phan_H_Huong_Dan_Reproduce.md"),
]




def add_cover(document):
    for _ in range(4):
        document.add_paragraph()
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TRƯỜNG ĐẠI HỌC ĐÀ LẠT\nKHOA CÔNG NGHỆ THÔNG TIN")
    r.bold = True
    r.font.size = Pt(14)
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("BÁO CÁO TỔNG KẾT\nKIỂM THỬ PHẦN MỀM")
    r.bold = True
    r.font.size = Pt(22)
    r.font.color.rgb = RGBColor(31, 78, 121)
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Paperless-ngx × Fuzz Testing\n\nNhóm 10\n\nĐà Lạt, 2026").font.size = Pt(14)
 

def configure_short_report_format(document):
    for style_name in ("Normal", "List Bullet", "List Number"):
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(13)
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.space_after = Pt(6)


def add_page(document, title, paragraphs, bullets, level=2):
    document.add_heading(title, level=level)
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    for bullet in bullets:
        document.add_paragraph(bullet, style="List Bullet")


def main():
    document = Document()
    configure_document(document)
    configure_short_report_format(document)
    document.add_page_break = lambda: None
    add_cover(document)

    document.add_heading("THÔNG TIN BÁO CÁO", level=1)
    document.add_paragraph("Đề tài: Paperless-ngx × Fuzz Testing\nMôn học: Kiểm thử Phần mềm\nNhóm thực hiện: Nhóm 10\nGiảng viên hướng dẫn: ThS. Nguyễn Thế Lâm")
    document.add_paragraph("Bản Peer_Evaluation.xlsx sẽ được bổ sung sau khi nhóm hoàn thiện đánh giá thành viên.")
    document.add_page_break()

    document.add_heading("MỤC LỤC", level=1)
    add_toc(document.add_paragraph())
    document.add_page_break()

    document.add_heading("LỜI CẢM ƠN", level=1)
    document.add_paragraph("Nhóm 10 xin bày tỏ lòng biết ơn sâu sắc đến giảng viên hướng dẫn, ThS. Nguyễn Thế Lâm, đã cung cấp những kiến thức nền tảng về kiểm thử phần mềm, định hướng phương pháp thực hiện và góp ý để nhóm hoàn thiện đề tài. Những nội dung về mô hình V-Model, kiểm thử hộp trắng, fuzz testing, phân tích nguyên nhân gốc rễ và kiểm thử hồi quy là cơ sở quan trọng giúp nhóm triển khai đề tài một cách có hệ thống.")
    document.add_paragraph("Nhóm cũng xin cảm ơn Khoa Công nghệ Thông tin, Trường Đại học Đà Lạt, đã tạo điều kiện học tập và cung cấp môi trường để sinh viên tiếp cận các công cụ, quy trình và tình huống kiểm thử gần với thực tế phát triển phần mềm. Việc thực hành trên một dự án mã nguồn mở có quy mô lớn giúp nhóm hiểu rõ hơn mối liên hệ giữa lý thuyết kiểm thử và các vấn đề phát sinh trong hệ thống thực tế.")
    document.add_paragraph("Trong quá trình thực hiện, các thành viên đã phối hợp phân tích hệ thống, nghiên cứu Paperless-ngx, xây dựng môi trường Docker, thiết kế fuzz target, chuẩn bị seed corpus, chạy thử nghiệm, thu thập coverage và tổng hợp kết quả. Sự phân công theo vai trò giúp nhóm có thể hoàn thành đồng thời phần mã kiểm thử, bằng chứng thực thi và tài liệu báo cáo.")
    document.add_paragraph("Nhóm xin cảm ơn các thành viên đã chủ động trao đổi, kiểm tra chéo và hỗ trợ nhau trong những thời điểm gặp khó khăn về dependency, môi trường container, cấu hình pytest và khả năng tái lập kết quả. Những đóng góp đó giúp báo cáo có tính nhất quán hơn và phản ánh đúng quá trình thực hiện của nhóm.")
    document.add_paragraph("Mặc dù đã cố gắng kiểm tra và hoàn thiện, báo cáo vẫn có thể còn hạn chế về thời lượng chiến dịch fuzzing, phạm vi coverage và số lượng target được khảo sát. Nhóm rất mong nhận được nhận xét của giảng viên để tiếp tục cải thiện kỹ năng phân tích, thiết kế kiểm thử và trình bày kết quả trong các dự án sau.")
    document.add_page_break()

    document.add_heading("MỞ ĐẦU", level=1)
    document.add_paragraph("Trong bối cảnh các hệ thống phần mềm ngày càng xử lý nhiều loại dữ liệu và phục vụ nhiều nhóm người dùng, chất lượng và độ ổn định của phần mềm trở thành yếu tố quan trọng. Các lỗi phát sinh từ dữ liệu không hợp lệ, dữ liệu có kích thước lớn, encoding bất thường hoặc cấu trúc không dự đoán được có thể làm gián đoạn quy trình nghiệp vụ và ảnh hưởng đến độ tin cậy của hệ thống.")
    document.add_paragraph("Paperless-ngx là một hệ thống quản lý tài liệu số có nhiều điểm tiếp nhận dữ liệu như file tài liệu, nội dung OCR, metadata, thông tin tìm kiếm và request API. Dữ liệu đi qua nhiều lớp xử lý trước khi được lưu trữ và lập chỉ mục. Vì vậy, việc kiểm thử các hàm parser, matching, serialiser và metadata có ý nghĩa trong việc phát hiện các lỗi ở ranh giới xử lý dữ liệu.")
    document.add_paragraph("Fuzz testing được lựa chọn vì có khả năng tự động tạo và biến đổi một số lượng lớn đầu vào. So với việc chỉ chuẩn bị các test case thủ công, fuzzing có thể khám phá những tổ hợp dữ liệu bất thường mà người kiểm thử khó dự đoán đầy đủ. Khi kết hợp với coverage guidance, fuzzer có thể ưu tiên các input mở rộng đường đi trong mã nguồn và tạo ra các crash artifact để phân tích.")
    document.add_paragraph("Báo cáo trình bày toàn bộ quy trình của nhóm, từ tổng quan hệ thống, phân tích kiến trúc, xác định phạm vi, thiết kế fuzz target và corpus, hướng dẫn thực thi, tổng hợp metrics, phân tích RCA cho đến hướng dẫn tái lập. Các kết quả được đối chiếu với log, coverage report, regression test và workflow CI nhằm làm rõ bằng chứng thực nghiệm.")
    document.add_paragraph("Mục tiêu cuối cùng của đề tài không chỉ là chạy được một chương trình fuzzing, mà còn là xây dựng một quy trình kiểm thử có thể giải thích, tái lập và mở rộng. Thông qua đề tài, nhóm rèn luyện khả năng phân tích rủi ro, thiết kế dữ liệu kiểm thử, đánh giá kết quả và trình bày giới hạn của kết luận một cách khách quan.")
    document.add_heading("CAM ĐOAN", level=2)
    document.add_paragraph("Nhóm cam đoan nội dung báo cáo được tổng hợp từ mã nguồn, tài liệu và kết quả thực nghiệm của dự án trong phạm vi đã nêu. Những số liệu được trình bày đều gắn với chiến dịch, log hoặc artifact tương ứng khi có thể kiểm tra.")
    document.add_page_break()

    document.add_heading("TÓM TẮT ĐIỀU HÀNH", level=1)
    document.add_paragraph("Báo cáo trình bày quá trình nhóm áp dụng fuzz testing cho Paperless-ngx trong học phần Kiểm thử Phần mềm. Nội dung được tổ chức theo chuỗi: phân tích hệ thống, xác định rủi ro, thiết kế fuzz target và corpus, thực thi chiến dịch, thu thập bằng chứng, phân tích kết quả và hướng dẫn tái lập.")
    document.add_paragraph("Kết quả trọng tâm gồm: bộ fuzz target và seed corpus trong tests/fuzzing; pipeline CI chạy regression test; chiến dịch fuzzing dài hạn có log và metrics; coverage report dạng HTML; crash artifact phục vụ RCA; cùng tài liệu hướng dẫn tái lập. Bản báo cáo không chỉ nêu kết quả đạt được mà còn ghi rõ giới hạn để tránh kết luận vượt quá bằng chứng.")
    document.add_heading("KẾT QUẢ ĐỊNH LƯỢNG NỔI BẬT", level=2)
    add_markdown_table(document, [
        "| Chỉ số | Kết quả đã ghi nhận | Bằng chứng/đường dẫn |",
        "|---|---|---|",
        "| Regression test | 4 passed trong 1,22 giây | tests/fuzzing/test_regression.py; CI workflow |",
        "| Chiến dịch fuzzing dài | 1.141.621 lượt trong 21.601 giây | tests/fuzzing/fuzz_overnight_stats.txt |",
        "| Tốc độ và bộ nhớ | 52 exec/s; peak RSS 176 MB | Log chiến dịch fuzzing |",
        "| Seed corpus | 55 file; khoảng 117.604 byte | tests/fuzzing/corpus/; Phần E |",
        "| Coverage | Báo cáo HTML theo file/function | docs/assets/qa-coverage-report/ |",
    ])
    document.add_heading("BẢNG ĐỐI CHIẾU YÊU CẦU VÀ BẰNG CHỨNG", level=2)
    add_markdown_table(document, [
        "| Nội dung cần đánh giá | Nội dung đã thực hiện | Bằng chứng | Trạng thái |",
        "|---|---|---|---|",
        "| Phân tích hệ thống và kiến trúc | Tổng quan Paperless-ngx, C4, data flow, CFG và rủi ro | Chương 1–2; docs/01, docs/02 | Đã có |",
        "| Cài đặt và demo | Docker Compose, môi trường, luồng ingestion/OCR/search | Chương 2; docs/03 | Đã có |",
        "| Cơ sở lý thuyết và phạm vi | Fuzzing, in/out scope, assumptions, pass/fail | Chương 3; docs/04 | Đã có |",
        "| Thiết kế kiểm thử | Test model, invariant, seed corpus, dictionary, pivot target | Chương 3; docs/05 | Đã có |",
        "| Thực thi và regression | Lệnh fuzzing, CI, regression suite, xử lý crash | Chương 4; tests/fuzzing/README.md | Đã có |",
        "| Metrics, coverage và RCA | Runs, exec/s, RSS, coverage, phân tích nguyên nhân | Chương 4; docs/06 | Đã có |",
        "| Tái lập và bàn giao | Pinning, reproduce, traceability, checklist | Chương 4–5; docs/07 | Đã có |",
        "| Đánh giá đóng góp | Phân công A/B/C/D và file đánh giá | Chương 5; Peer_Evaluation.xlsx | Chờ bổ sung file |",
    ])
    document.add_heading("DANH MỤC SẢN PHẨM BÀN GIAO", level=2)
    for item in [
        "Mã fuzz target và regression test trong tests/fuzzing/.",
        "Seed corpus, dictionary và crash artifact phục vụ tái hiện.",
        "Workflow CI tại .github/workflows/ci-fuzzing.yml.",
        "Coverage report tại docs/assets/qa-coverage-report/.",
        "Tài liệu Phần A–H và báo cáo Word tổng kết.",
        "Peer_Evaluation.xlsx sẽ được bổ sung vào phụ lục trước khi nộp bản cuối.",
    ]:
        document.add_paragraph(item, style="List Bullet")

    chapters = {
        0: "CHƯƠNG 1. TỔNG QUAN VÀ MỤC TIÊU KIỂM THỬ",
        3: "CHƯƠNG 2. KIẾN TRÚC, LUỒNG DỮ LIỆU VÀ MÔI TRƯỜNG",
        9: "CHƯƠNG 3. CƠ SỞ FUZZING VÀ THIẾT KẾ KIỂM THỬ",
        14: "CHƯƠNG 4. THỰC THI, KẾT QUẢ VÀ PHÂN TÍCH",
        22: "CHƯƠNG 5. TRUY VẾT, ĐÓNG GÓP VÀ GIỚI HẠN",
        24: "CHƯƠNG 6. HƯỚNG PHÁT TRIỂN VÀ KẾT LUẬN",
    }
    for index, (title, paragraphs, bullets) in enumerate(PAGES):
        if index in chapters:
            document.add_heading(chapters[index], level=1)
        add_page(document, title, paragraphs, bullets, level=2)

    document.add_heading("CHI TIẾT CHUYÊN MÔN THEO PHẦN", level=1)
    for title, source in CORE_REFERENCE_SECTIONS:
        document.add_heading(title, level=2)
        excerpt = source.read_text(encoding="utf-8-sig")[:3500].replace("```", "")
        excerpt = re.sub(
            r"^(#{1,3})\s+",
            lambda match: "#" * min(len(match.group(1)) + 1, 3) + " ",
            excerpt,
            flags=re.MULTILINE,
        )
        add_markdown(document, excerpt)

    document.add_heading("NỘI DUNG PHÂN TÍCH BỔ SUNG", level=1)
    for title, paragraphs, bullets in SUPPLEMENTAL_SECTIONS:
        add_page(document, title, paragraphs, bullets, level=2)

    document.add_heading("PHỤ LỤC: BẰNG CHỨNG THỰC NGHIỆM", level=1)

    document.add_heading("Phụ lục A. Kết quả regression test", level=2)
    document.add_paragraph("Bằng chứng dưới đây được lấy từ workflow CI của nhóm:")
    document.add_paragraph("tests/fuzzing/test_regression.py::test_regression_on_past_crashes[crash_file_path0] PASSED\ntests/fuzzing/test_regression.py::test_regression_matching_logic PASSED\ntests/fuzzing/test_regression.py::test_regression_serializer_boundary PASSED\ntests/fuzzing/test_regression.py::test_regression_metadata_handling PASSED\n\n============================== 4 passed in 1.22s ==============================")
    add_markdown_table(document, [
        "| Test case | Mục tiêu | Kết quả |",
        "|---|---|---|",
        "| Past crash input | Đọc lại input đã tối giản | PASSED |",
        "| Matching logic | Kiểm tra logic so khớp | PASSED |",
        "| Serializer boundary | Kiểm tra dữ liệu sát biên | PASSED |",
        "| Metadata handling | Kiểm tra metadata bất thường | PASSED |",
    ])

    document.add_heading("Phụ lục B. Metrics chiến dịch fuzzing", level=2)
    add_markdown_table(document, [
        "| Chỉ số | Giá trị | Nguồn bằng chứng |",
        "|---|---|---|",
        "| Thời gian chạy | 21.601 giây | tests/fuzzing/fuzz_overnight_stats.txt |",
        "| Số lượt thực thi | 1.141.621 | fuzzing final statistics |",
        "| Tốc độ trung bình | 52 exec/s | fuzzing final statistics |",
        "| Peak RSS | 176 MB | fuzzing final statistics |",
        "| Corpus | 55 file, khoảng 117.604 byte | tests/fuzzing/corpus/ |",
    ])
    document.add_paragraph("Bảng chi tiết các đợt chạy:")
    add_markdown_table(document, [
        "| Đợt | Cấu hình | Thời gian | Runs | Kết quả |",
        "|---|---|---:|---:|---|",
        "| Smoke test | max_total_time=300 | 300 giây | khoảng 4.200 | 0 crash |",
        "| Run-boxed | runs=10000 | khoảng 680 giây | 10.000 | 0 crash |",
        "| Overnight | max_total_time=21600 | 21.601 giây | 1.141.621 | Hoàn tất an toàn |",
        "| Reproduce | crash_sample_01.bin | 68 ms | 1 | Pass |",
        "| Regression | pytest test_regression.py | 1,22 giây | 4 test | 4 passed |",
    ])

    document.add_heading("Phụ lục C. Coverage report", level=2)
    document.add_paragraph("Coverage report được lưu tại docs/assets/qa-coverage-report/index.html. Báo cáo có các trang tổng quan theo file, class và function; giáo viên có thể mở index.html để kiểm tra trực tiếp. Các module cần tiếp tục ưu tiên gồm documents/matching.py, documents/serialisers.py và documents/parsers.py.")
    add_markdown_table(document, [
        "| Thành phần | Statements | Miss | Coverage |",
        "|---|---:|---:|---:|",
        "| documents/models.py | 427 | 95 | 78% |",
        "| documents/serialisers.py | 920 | 612 | 33% |",
        "| documents/parsers.py | 174 | 109 | 37% |",
        "| documents/caching.py | 66 | 30 | 55% |",
        "| tests/fuzzing/test_regression.py | 74 | 2 | 97% |",
        "| Toàn bộ artifact | 7.534 | 5.953 | 21% |",
    ])
    document.add_paragraph("Vị trí chèn hình: Hình C.1 – trang tổng quan coverage; Hình C.2 – chi tiết coverage của target parser; Hình C.3 – chi tiết coverage của matching và serialisers.")

    document.add_heading("Phụ lục D. Crash artifact và RCA", level=2)
    document.add_paragraph("Crash artifact được lưu trong tests/fuzzing/crashes/ và được dùng để tái hiện bằng regression test. Mỗi artifact cần được giữ nguyên tên file, kích thước và checksum khi đóng gói bản nộp.")
    document.add_paragraph("Kết quả cuối chiến dịch: Uncaught Exceptions = 0; Memory Leaks = 0; Segmentation Faults = 0; Invariant Violations = 0; Unique Crash Artifacts = 0. Kết quả này có nghĩa là chưa phát hiện crash trong phạm vi target, corpus và thời lượng đã chạy; không có nghĩa toàn bộ hệ thống không còn lỗi.")
    document.add_paragraph("RCA được trình bày để giải thích cơ chế phòng vệ của parser khi gặp byte rác và Unicode không hợp lệ. Các vấn đề tương thích constructor hoặc dependency được ghi nhận riêng, không gộp nhầm với crash của SUT.")
    document.add_paragraph("Vị trí chèn hình: Hình D.1 – danh sách crash artifact; Hình D.2 – log tái hiện crash; Hình D.3 – kết quả regression sau khi tái hiện.")

    document.add_heading("Phụ lục E. Bằng chứng CI/CD", level=2)
    document.add_paragraph("Workflow .github/workflows/ci-fuzzing.yml thực hiện cài đặt dependency, chạy regression test, smoke fuzzing và tạo coverage artifact. Vị trí chèn hình: Hình E.1 – GitHub Actions job thành công; Hình E.2 – bước pytest 4 passed; Hình E.3 – artifact qa-coverage-report.")

    document.add_heading("Phụ lục F. Bằng chứng môi trường và demo", level=2)
    document.add_paragraph("Các ảnh chụp màn hình cần đặt tại phần này gồm: trạng thái docker compose ps, màn hình đăng nhập/dashboard, tài liệu sau ingestion/OCR và kết quả tìm kiếm toàn văn. Các ảnh phải có chú thích, số thứ tự và liên hệ với bước thực thi trong Chương 2.")

    document.add_heading("Phụ lục G. Peer Evaluation", level=2)
    document.add_paragraph("Đặt file Peer_Evaluation.xlsx hoặc ảnh chụp các sheet đánh giá tại đây sau khi hoàn thiện. Không đưa nội dung đánh giá thành viên vào các chương kỹ thuật của báo cáo.")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(OUTPUT.as_posix().encode("ascii", "backslashreplace").decode("ascii"))


if __name__ == "__main__":
    main()
