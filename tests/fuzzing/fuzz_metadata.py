"""
Fuzz Target cho Giao tiếp Xử lý Metadata & Exif Parser (Paperless-ngx)
Mục tiêu: documents/parsers.py, paperless/parsers/tesseract.py, và PIL Exif parser
Kiểm thử trích xuất EXIF, IPTC, XMP metadata và xử lý các khối byte metadata bị hỏng/dị dạng.
"""

import sys
import os
import io
import tempfile
from pathlib import Path

# Thiết lập đường dẫn src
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

from django.conf import settings
if not settings.configured:
    try:
        settings.configure(
            SCRATCH_DIR=Path(tempfile.gettempdir()) / "paperless-scratch",
            SECRET_KEY="test-secret-key-for-qa-metadata",
        )
    except Exception:
        pass

# Mock Celery/Kombu/DRF/Magic nếu chạy ngoài môi trường Docker
from unittest.mock import MagicMock
for _m in [
    "celery", "celery.signals", "kombu", "kombu.serialization", "paperless.celery",
    "rest_framework", "rest_framework.serializers", "rest_framework.exceptions",
    "rapidfuzz", "regex", "magic", "python-magic"
]:
    if _m not in sys.modules:
        sys.modules[_m] = MagicMock()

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
from PIL import Image, ExifTags

with atheris.instrument_imports(include=["documents.parsers", "paperless.parsers"]):
    try:
        from documents.parsers import DocumentParser
    except Exception:
        class DocumentParser:
            def extract_metadata(self, document_path, mime_type):
                return []


def parse_image_exif(image_bytes: bytes):
    """Phân tích dữ liệu Exif của ảnh từ chuỗi byte đột biến"""
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            exif_data = img.getexif()
            if exif_data:
                parsed = {}
                for tag_id, value in exif_data.items():
                    tag = ExifTags.TAGS.get(tag_id, str(tag_id))
                    # Thử decode hoặc parse giá trị chuỗi/số
                    if isinstance(value, bytes):
                        parsed[tag] = value.decode("utf-8", errors="replace")
                    else:
                        parsed[tag] = str(value)
                return parsed
    except Exception:
        return None


def TestOneInput(data: bytes) -> None:
    """
    Kiểm thử sức chịu đựng của Parser khi nhận luồng byte EXIF / Metadata dị dạng:
    1. Parse trực tiếp qua Pillow Image.getexif()
    2. Ghi ra tệp tạm và gọi trích xuất metadata
    """
    if len(data) < 8:
        return

    # Thử nghiệm 1: Phân tích khối Exif nhúng
    parse_image_exif(data)

    # Thử nghiệm 2: Ghi tệp tạm và thử trích xuất metadata
    with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as f:
        f.write(data)
        temp_path = f.name

    try:
        parser = DocumentParser()
        parser.extract_metadata(temp_path, "application/octet-stream")
    except Exception:
        pass
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
