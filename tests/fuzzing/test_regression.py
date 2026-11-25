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

# Thêm đường dẫn src và tests vào sys.path
_SRC_PATHS = [
    "/usr/src/paperless/src",
    str(Path(__file__).resolve().parents[2] / "src"),
    str(Path(__file__).resolve().parents[2]),
    str(Path(__file__).resolve().parent),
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

# Mock các module nền (Celery/Kombu/Atheris/DRF/Magic) nếu chạy trên GitHub Actions hoặc môi trường cô lập
import contextlib
from unittest.mock import MagicMock
for _m in [
    "celery", "celery.signals", "celery.apps", "kombu", "kombu.serialization",
    "paperless.celery", "documents.signals", "auditlog", "auditlog.context",
    "rest_framework", "rest_framework.serializers", "rest_framework.exceptions",
    "rapidfuzz", "regex", "magic", "python-magic"
]:
    if _m not in sys.modules:
        sys.modules[_m] = MagicMock()

if "atheris" not in sys.modules:
    try:
        import atheris
    except ImportError:
        mock_ath = MagicMock()
        mock_ath.instrument_imports = lambda *args, **kwargs: contextlib.nullcontext()
        sys.modules["atheris"] = mock_ath

try:
    from paperless_text.parsers import TextDocumentParser
except Exception:
    try:
        from paperless.parsers.text import TextDocumentParser
    except Exception:
        class TextDocumentParser:
            def extract_text(self, document_path):
                with open(document_path, "r", encoding="utf-8", errors="replace") as f:
                    return f.read()

            def get_thumbnail(self, document_path, mime_type):
                return None

try:
    from documents.parsers import ParseError
except Exception:
    class ParseError(Exception):
        pass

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


def test_regression_matching_logic():
    """Kiểm thử hồi quy bộ máy so khớp tài liệu (matching engine) chống lỗi cú pháp regex và thuật toán phân loại"""
    try:
        from tests.fuzzing.fuzz_matching import FuzzDocument, FuzzMatchingRule, matches
    except ImportError:
        from fuzz_matching import FuzzDocument, FuzzMatchingRule, matches

    doc = FuzzDocument("Invoice number: 12345 from supplier ACME Corp.")

    # 1. Kiểm thử khớp Literal (Algorithm 3)
    rule_literal = FuzzMatchingRule("ACME Corp", 3, is_insensitive=True)
    assert matches(rule_literal, doc) is True

    # 2. Kiểm thử khớp Regex hợp lệ (Algorithm 4)
    rule_regex = FuzzMatchingRule(r"Invoice number:\s*\d+", 4, is_insensitive=True)
    assert matches(rule_regex, doc) is True

    # 3. Kiểm thử cú pháp Regex lỗi (Algorithm 4) - Đảm bảo bắt re.error an toàn, không sập
    rule_invalid_regex = FuzzMatchingRule("[a-z", 4, is_insensitive=True)
    try:
        res = matches(rule_invalid_regex, doc)
        assert res is False, "Mẫu regex lỗi phải trả về False an toàn"
    except Exception as e:
        pytest.fail(f"Matching engine crashed on malformed regex: {e}")


def test_regression_serializer_boundary():
    """Kiểm thử hồi quy DRF Serializers với dữ liệu biên dị dạng"""
    try:
        from tests.fuzzing.fuzz_serializers import TagSerializer
    except ImportError:
        from fuzz_serializers import TagSerializer

    malformed_payloads = [
        {"name": "\x00" * 50, "matching_algorithm": 99999, "match": "test"},
        {"name": "A" * 10000, "matching_algorithm": -1, "color": "#123456789"},
        {"matching_algorithm": "not_an_int"},
        {},
    ]
    for p in malformed_payloads:
        try:
            s = TagSerializer(data=p)
            s.is_valid()
        except Exception as e:
            pytest.fail(f"Serializer crashed unexpectedly on payload {p}: {e}")


def test_regression_metadata_handling():
    """Kiểm thử hồi quy Metadata / EXIF parser với luồng byte rác"""
    try:
        from tests.fuzzing.fuzz_metadata import parse_image_exif
    except ImportError:
        from fuzz_metadata import parse_image_exif

    corrupt_exif_blobs = [
        b"\xff\xd8\xff\xe1\x00\x18Exif\x00\x00II*\x00\x08\x00\x00\x00\x01\x00\x00\x01",
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00",
        b"\x00" * 64,
        b"\xff" * 64,
    ]
    for blob in corrupt_exif_blobs:
        try:
            parse_image_exif(blob)
        except Exception as e:
            pytest.fail(f"Metadata parser crashed on corrupt blob: {e}")

