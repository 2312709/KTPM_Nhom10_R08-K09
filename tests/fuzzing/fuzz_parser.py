"""
Fuzz Target cho TextDocumentParser — Paperless-ngx
Nhóm 10 | Môn Kiểm thử Phần mềm | KTPM R08-K09

Hỗ trợ cả môi trường Docker v2.12.1 (paperless_text.parsers)
và cấu trúc codebase mới (paperless.parsers.text).
"""

import sys
import os
import tempfile
from pathlib import Path

# Thêm đường dẫn src vào sys.path để luôn tìm thấy module của Paperless
_SRC_PATHS = [
    "/usr/src/paperless/src",
    str(Path(__file__).resolve().parents[2] / "src"),
]
for p in _SRC_PATHS:
    if os.path.exists(p) and p not in sys.path:
        sys.path.insert(0, p)

import contextlib
try:
    import atheris
except ImportError:
    class MockAtheris:
        @staticmethod
        def instrument_imports(*args, **kwargs):
            return contextlib.nullcontext()

        @staticmethod
        def Setup(*args, **kwargs):
            pass

        @staticmethod
        def Fuzz():
            pass

    atheris = MockAtheris()

# Thiết lập Django settings trước khi import bất kỳ module nào của Paperless
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "paperless.settings")
try:
    import django
    django.setup()
except Exception:
    pass

from django.conf import settings
if not settings.configured:
    try:
        settings.configure(
            SCRATCH_DIR=Path(tempfile.gettempdir()) / "paperless-scratch",
            THUMBNAIL_FONT_NAME="",
            SECRET_KEY="test-secret-key-for-qa-testing-nhom10",
        )
    except Exception:
        pass

# Mock Celery/Kombu nếu chạy ngoài môi trường Docker
from unittest.mock import MagicMock
for _m in ["celery", "celery.signals", "kombu", "kombu.serialization", "paperless.celery"]:
    if _m not in sys.modules:
        sys.modules[_m] = MagicMock()

# Sử dụng instrument_imports có phạm vi giới hạn để tránh instrument toàn bộ thư viện ngoài
with atheris.instrument_imports(include=["paperless_text", "paperless.parsers", "documents"]):
    try:
        from paperless_text.parsers import TextDocumentParser
    except ImportError:
        from paperless.parsers.text import TextDocumentParser

    try:
        from documents.parsers import ParseError
    except ImportError:
        from paperless.parsers import ParseError


def TestOneInput(data: bytes) -> None:
    """
    Hàm entrypoint cho Atheris Fuzzer.
    Được gọi lặp lại với các input bytes ngẫu nhiên/đột biến.
    """
    # Bỏ qua input rỗng
    if len(data) < 1:
        return

    # Ghi bytes ra file tạm để truyền vào parser (parser nhận đường dẫn Path)
    fd, temp_path = tempfile.mkstemp(suffix=".txt")

    try:
        os.write(fd, data)
        os.close(fd)

        # Kiểm tra parser hỗ trợ context manager hay cleanup() truyền thống
        if hasattr(TextDocumentParser, "__enter__"):
            with TextDocumentParser() as parser:
                parser.parse(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                    produce_archive=False,
                )
                parser.get_text()
                parser.get_thumbnail(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
        else:
            parser = TextDocumentParser(logging_group=None)
            try:
                parser.parse(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
                parser.get_text()
                parser.get_thumbnail(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
            finally:
                parser.cleanup()

    except (ParseError, UnicodeDecodeError, ValueError, OSError):
        # Các lỗi xử lý file hợp lệ (Expected Exceptions) — bỏ qua để tiếp tục fuzzing
        pass

    # KHÔNG CATCH các ngoại lệ nghiêm trọng: MemoryError, RecursionError,
    # AttributeError, IndexError, ZeroDivisionError... để Atheris ghi nhận crash

    finally:
        # Bắt buộc xóa file tạm để không gây tràn ổ đĩa khi fuzzing liên tục
        try:
            os.unlink(temp_path)
        except OSError:
            pass


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
