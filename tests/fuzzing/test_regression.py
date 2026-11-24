"""
Kiểm thử Hồi quy Tự động (Regression Testing Suite) — Paperless-ngx
Nhóm 10 | Môn Kiểm thử Phần mềm | KTPM R08-K09

Mục tiêu: Đảm bảo các mẫu từng gây lỗi hoặc các mẫu biên trong quá khứ
(lưu tại `tests/fuzzing/minimized_inputs/`) luôn được bắt ngoại lệ an toàn
và KHÔNG BAO GIỜ gây ra sự cố sập tiến trình (Crash / Unhandled Exception).
"""

import sys
import os
import tempfile
from pathlib import Path
import pytest

# Thêm đường dẫn src vào sys.path
_SRC_PATHS = [
    "/usr/src/paperless/src",
    str(Path(__file__).resolve().parents[2] / "src"),
]
for p in _SRC_PATHS:
    if os.path.exists(p) and p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "paperless.settings")
try:
    import django
    django.setup()
except Exception:
    pass

# Đảm bảo Django settings tối thiểu luôn sẵn sàng cả trong Docker lẫn trên GitHub Actions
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

# Mock các module nền (Celery/Kombu) nếu chạy trên GitHub Actions hoặc môi trường cô lập
from unittest.mock import MagicMock
for _m in ["celery", "celery.signals", "kombu", "kombu.serialization", "paperless.celery"]:
    if _m not in sys.modules:
        sys.modules[_m] = MagicMock()

try:
    from paperless_text.parsers import TextDocumentParser
except ImportError:
    from paperless.parsers.text import TextDocumentParser

try:
    from documents.parsers import ParseError
except ImportError:
    from paperless.parsers import ParseError

CRASH_DIR = Path(__file__).resolve().parent / "minimized_inputs"


def get_crash_files():
    """Lấy danh sách tất cả các file từng gây sập hoặc mẫu kiểm thử hồi quy trong minimized_inputs/"""
    if not CRASH_DIR.exists():
        return []
    return [str(f) for f in CRASH_DIR.iterdir() if f.is_file() and not f.name.startswith(".")]


@pytest.mark.parametrize("crash_file_path", get_crash_files())
def test_regression_on_past_crashes(crash_file_path: str):
    """
    Kịch bản Kiểm thử Hồi quy:
    Đảm bảo ứng dụng xử lý ngoại lệ an toàn (Catch Exception)
    và KHÔNG ĐƯỢC BỊ CRASH/UNHANDLED EXCEPTION đối với các file lỗi cũ.
    """
    with open(crash_file_path, "rb") as f:
        input_bytes = f.read()

    # Tạo file tạm thời mô phỏng quá trình ingest tài liệu
    fd, temp_path = tempfile.mkstemp(suffix=".txt")
    try:
        os.write(fd, input_bytes)
        os.close(fd)

        # Khởi tạo và thực thi parser
        if hasattr(TextDocumentParser, "__enter__"):
            with TextDocumentParser() as parser:
                parser.parse(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                    produce_archive=False,
                )
                text = parser.get_text()
                assert isinstance(text, str), "get_text() phải trả về kiểu chuỗi (str)"
                thumb = parser.get_thumbnail(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
                assert Path(thumb).exists(), "Thumbnail tạo ra phải tồn tại trên đĩa"
        else:
            parser = TextDocumentParser(logging_group=None)
            try:
                parser.parse(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
                text = parser.get_text()
                assert isinstance(text, str), "get_text() phải trả về kiểu chuỗi (str)"
                thumb = parser.get_thumbnail(
                    document_path=Path(temp_path),
                    mime_type="text/plain",
                )
                assert Path(thumb).exists(), "Thumbnail tạo ra phải tồn tại trên đĩa"
            finally:
                parser.cleanup()

    except (ParseError, UnicodeDecodeError, ValueError, OSError):
        # Kỳ vọng: Ứng dụng bắt các ngoại lệ dự kiến một cách an toàn -> PASS
        pass
    except Exception as e:
        # Nếu bắn ra unhandled exception / crash ngoài dự kiến -> FAIL Build CI/CD
        pytest.fail(f"Regression detected! File {crash_file_path} caused unhandled exception: {e}")
    finally:
        if os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except OSError:
                pass
