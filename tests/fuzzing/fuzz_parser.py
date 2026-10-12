import sys
import os
import tempfile
from pathlib import Path

import atheris

# Thiết lập môi trường Django cho Paperless-ngx để tránh lỗi khi load `django.conf.settings`
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "paperless.settings")
try:
    import django
    django.setup()
except Exception:
    pass  # Bỏ qua nếu môi trường fuzz đã setup sẵn

# Import TextDocumentParser và ParseError theo đúng yêu cầu
from paperless.parsers.text import TextDocumentParser
try:
    from documents.parsers import ParseError
except ImportError:
    from paperless.parsers import ParseError

def TestOneInput(data: bytes):
    """
    Hàm entrypoint cho Atheris Fuzzer.
    Sẽ được gọi lặp lại hàng triệu lần với các input `data` ngẫu nhiên/đột biến.
    """
    # Nếu dữ liệu trống, không cần tiếp tục xử lý
    if len(data) < 1:
        return

    # Sử dụng tempfile để tạo file tạm trên đĩa
    # delete=False để đảm bảo ta có thể truyền Path chính xác vào parser
    fd, temp_path = tempfile.mkstemp(suffix=".txt")

    try:
        # Ghi dữ liệu fuzz (bytes) ra file
        os.write(fd, data)
        os.close(fd)

        # Sử dụng Context Manager để khởi tạo và auto-cleanup các resource bên trong parser
        with TextDocumentParser() as parser:
            # Gọi phương thức parse với đường dẫn tới file tạm
            parser.parse(
                document_path=Path(temp_path),
                mime_type="text/plain",
                produce_archive=False
            )

            # Fuzz thêm các logic trích xuất text
            parser.get_text()

            # Fuzz logic tạo thumbnail
            parser.get_thumbnail(
                document_path=Path(temp_path),
                mime_type="text/plain"
            )

    except (ParseError, UnicodeDecodeError, ValueError):
        # Đây là các lỗi xử lý file không hợp lệ (Expected Exceptions).
        # Catch và return sớm để fuzzer tiếp tục sinh test case mới.
        pass

    # KHÔNG CATCH các Unhandled Exception/Crash nghiêm trọng:
    # MemoryError, RecursionError, IndexError, AttributeError, ZeroDivisionError...
    # Để Atheris ghi nhận và báo cáo lỗi (Crash report).

    finally:
        # Bắt buộc xóa file tạm để không gây tràn ổ đĩa khi fuzzing liên tục
        if os.path.exists(temp_path):
            os.unlink(temp_path)


if __name__ == "__main__":
    # Instrument tất cả các thư viện và module đã import để đo lường coverage
    atheris.instrument_all()

    # Cấu hình Atheris Fuzzer với hàm entrypoint TestOneInput
    atheris.Setup(sys.argv, TestOneInput)

    # Khởi chạy quá trình Fuzzing
    atheris.Fuzz()
