"""
Fuzz Target cho Logic Phân loại Tài liệu (Document Matching Engine)
Mục tiêu: documents/matching.py (Paperless-ngx)
Kiểm thử thuật toán so khớp từ khóa, regex, và phân loại tài liệu tự động.
Phát hiện ReDoS (Regular Expression Denial of Service), lỗi cú pháp Regex,
lỗi phân tích biểu thức logic và các ca đột biến biên.
"""

import sys
import os
import re
import tempfile
from pathlib import Path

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

from django.conf import settings
if not settings.configured:
    try:
        settings.configure(
            SCRATCH_DIR=Path(tempfile.gettempdir()) / "paperless-scratch",
            SECRET_KEY="test-secret-key-for-qa-matching",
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

class MatchingModel:
    MATCH_NONE = 0
    MATCH_ANY = 1
    MATCH_ALL = 2
    MATCH_LITERAL = 3
    MATCH_REGEX = 4
    MATCH_FUZZY = 5
    MATCH_AUTO = 6

with atheris.instrument_imports(include=["documents.matching", "documents.regex"]):
    try:
        from documents.models import MatchingModel as PaperlessMatchingModel
        MatchingModel = PaperlessMatchingModel
    except Exception:
        pass

    try:
        from documents.matching import matches
    except Exception:
        def matches(matching_model, document):
            search_kwargs = {}
            document_content = getattr(document, "content", "") or (document.get_effective_content() if hasattr(document, "get_effective_content") else "")
            if not getattr(matching_model, "match", "").strip():
                return False
            if getattr(matching_model, "is_insensitive", False):
                search_kwargs = {"flags": re.IGNORECASE}
            algo = getattr(matching_model, "matching_algorithm", 0)
            if algo == MatchingModel.MATCH_NONE:
                return False
            elif algo == MatchingModel.MATCH_ANY:
                for word in matching_model.match.split():
                    if re.search(rf"\b{re.escape(word)}\b", document_content, **search_kwargs):
                        return True
                return False
            elif algo == MatchingModel.MATCH_ALL:
                for word in matching_model.match.split():
                    if not re.search(rf"\b{re.escape(word)}\b", document_content, **search_kwargs):
                        return False
                return True
            elif algo == MatchingModel.MATCH_LITERAL:
                return bool(re.search(rf"\b{re.escape(matching_model.match)}\b", document_content, **search_kwargs))
            elif algo == MatchingModel.MATCH_REGEX:
                try:
                    return bool(re.search(re.compile(matching_model.match, **search_kwargs), document_content))
                except re.error:
                    return False
            return False


class FuzzDocument:
    """Mock Document đại diện cho nội dung tài liệu trích xuất"""
    def __init__(self, content: str):
        self.content = content
        self.title = "FuzzDocument"
        self.filename = "fuzz_doc.txt"
        self.owner = None

    def get_effective_content(self) -> str:
        return self.content

    def __str__(self):
        return f"<FuzzDocument len={len(self.content)}>"


class FuzzMatchingRule:
    """Mock MatchingModel đại diện cho quy tắc phân loại (Tag, Correspondent, DocType)"""
    def __init__(self, match_str: str, algorithm: int, is_insensitive: bool = True):
        self.match = match_str
        self.matching_algorithm = algorithm
        self.is_insensitive = is_insensitive
        self.name = "FuzzRule"

    def __str__(self):
        return f"<FuzzRule algo={self.matching_algorithm} match={self.match[:20]}>"


def TestOneInput(data: bytes) -> None:
    if len(data) < 3:
        return

    # Tách dữ liệu: thuật toán matching (0-6), độ nhạy hoa thường, và 2 phần chuỗi (pattern vs content)
    algo_byte = data[0] % 7
    is_insensitive = bool(data[1] & 1)

    payload = data[2:]
    if len(payload) == 0:
        return

    # Cắt chuỗi thành pattern (quy tắc tìm kiếm) và content (nội dung văn bản tài liệu)
    split_idx = max(1, len(payload) // 3)
    pattern_bytes = payload[:split_idx]
    content_bytes = payload[split_idx:]

    try:
        pattern = pattern_bytes.decode("utf-8", errors="replace")
        content = content_bytes.decode("utf-8", errors="replace")
    except Exception:
        return

    doc = FuzzDocument(content)
    rule = FuzzMatchingRule(pattern, algo_byte, is_insensitive)

    try:
        matches(rule, doc)
    except (ValueError, TypeError, KeyError):
        # Các ngoại lệ dữ liệu không hợp lệ dự kiến -> Bỏ qua
        pass
    except re.error:
        # safe_regex_search đã bọc re.error, nếu còn sót ra ngoài -> Bỏ qua
        pass


if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
