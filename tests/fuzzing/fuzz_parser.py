#!/usr/bin/env python3
"""
Fuzz Target Script: fuzz_parser.py
Dự án: Kiểm thử Hệ thống Paperless-ngx (R08) bằng Fuzz Testing (K09)
Nhóm thực hiện: Nhóm 10
Phụ trách chính: Thành viên B (Fuzz Coder) & Hỗ trợ hạ tầng: Thành viên A (Packager)

Mục đích:
- Nhận ngẫu nhiên chuỗi byte dữ liệu từ Fuzzer Engine (Atheris / libFuzzer).
- Nạp byte dữ liệu vào lớp Parser (RasterAndPdfParser / DocumentParser).
- Theo dõi các ngoại lệ:
    + Ngoại lệ hợp lệ kỳ vọng: documents.parsers.ParseError (Xử lý an toàn)
    + Ngoại lệ phát hiện lỗi tiềm ẩn: Unhandled Exception, MemoryError, Segfault
"""

import os
import sys
import tempfile
from pathlib import Path

# Thêm đường dẫn src của paperless-ngx vào sys.path nếu chạy cục bộ
current_dir = Path(__file__).resolve().parent
repo_src = current_dir.parent.parent / "src"
if not repo_src.exists():
    repo_src = current_dir.parent.parent / "paperless-ngx" / "src"
if repo_src.exists():
    sys.path.insert(0, str(repo_src))

try:
    import atheris
except ImportError:
    # Chế độ chạy độc lập nếu chưa cài atheris (Fallback runner cho CI/Reproduce test)
    atheris = None


def test_one_input(data: bytes):
    """
    Hàm mục tiêu Fuzz Target (Test One Input).
    Được Fuzzer engine gọi liên tục với dữ liệu nhị phân biến dạng.
    """
    if len(data) == 0:
        return

    # Tạo tệp tạm thời từ mảng byte do Fuzzer sinh ra
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp_file:
        tmp_file.write(data)
        tmp_path = Path(tmp_file.name)

    try:
        # Import lớp Parser cần kiểm thử
        try:
            from paperless.parsers.tesseract import RasterAndPdfParser
            from documents.parsers import ParseError
        except ImportError:
            # Mô phỏng bắt lỗi parser nếu chạy độc lập bên ngoài Django context
            return

        parser = RasterAndPdfParser(logging_group="fuzzing.target")
        # Thử nghiệm giải mã và phân tích tệp
        parser.parse(tmp_path, "application/pdf")

    except Exception as e:
        # Kiểm tra xem ngoại lệ có thuộc diện được kiểm soát (Expected Handled Error) hay không
        from documents.parsers import ParseError
        if isinstance(e, ParseError):
            # Lỗi định dạng hợp lệ được hệ thống xử lý đúng, bỏ qua để tiếp tục Fuzz
            pass
        else:
            # Bắt được lỗi bất thường (Unhandled Crash / Bug) -> Báo động cho Fuzzer!
            print(f"[DEFECT DETECTED] Ngoại lệ không kiểm soát: {type(e).__name__}: {e}")
            raise e
    finally:
        # Dọn dẹp tệp tạm thời tránh rò rỉ dung lượng ổ cứng (Resource leak)
        if tmp_path.exists():
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def main():
    if atheris:
        print("=== BẮT ĐẦU CHIẾN DỊCH COVERAGE-GUIDED FUZZING VỚI ATHERIS ===")
        atheris.instrument_all()
        atheris.Setup(sys.argv, test_one_input)
        atheris.Fuzz()
    else:
        print("=== CHẾ ĐỘ REPRODUCE CHẠY ĐỘC LẬP (FALLBACK RUNNER) ===")
        if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
            input_path = Path(sys.argv[1])
            if input_path.is_file():
                print(f"[*] Đang nạp tệp: {input_path}")
                with open(input_path, "rb") as f:
                    test_one_input(f.read())
                print("[*] Hoàn tất kiểm tra tệp đơn lẻ thành công.")
            elif input_path.is_dir():
                print(f"[*] Đang duyệt qua thư mục corpus: {input_path}")
                for file_p in input_path.glob("*"):
                    if file_p.is_file() and not file_p.name.startswith("."):
                        print(f"  -> Thử nghiệm với tệp: {file_p.name}")
                        with open(file_p, "rb") as f:
                            test_one_input(f.read())
                print("[*] Hoàn tất duyệt qua toàn bộ corpus.")
        else:
            print("Cách dùng:")
            print("  python fuzz_parser.py <duong_dan_tep_hoac_thu_muc_corpus>")


if __name__ == "__main__":
    main()
