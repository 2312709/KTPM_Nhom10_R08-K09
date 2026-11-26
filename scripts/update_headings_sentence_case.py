# -*- coding: utf-8 -*-
from __future__ import annotations

import re
from pathlib import Path
import docx

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "docs" / "Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09_Ban_Cuoi.docx"

# Exact mapping of subsection headings to sentence case
HEADING_MAPPING = {
    "Bảng Tổng Hợp Các Kết Quả Định Lượng Nổi Bật": "Bảng tổng hợp các kết quả định lượng nổi bật",
    "1.1. Bối Cảnh Nghiên Cứu và Mục Tiêu Đề Tài": "1.1. Bối cảnh nghiên cứu và mục tiêu đề tài",
    "1.2. Tổng Quan Hệ Thống Quản Lý Tài Liệu Số Paperless-ngx": "1.2. Tổng quan hệ thống quản lý tài liệu số Paperless-ngx",
    "1.3. Ánh Xạ Mô Hình Chữ V (V-Model) trong Dự Án Kiểm Thử": "1.3. Ánh xạ mô hình chữ V (V-Model) trong dự án kiểm thử",
    "1.4. Phân Biệt Khái Niệm Lỗi (Error - Fault - Failure)": "1.4. Phân biệt khái niệm lỗi (Error - Fault - Failure)",
    "1.5. Đánh Giá Yêu Cầu Phi Chức Năng": "1.5. Đánh giá yêu cầu phi chức năng",
    "2.1. Phân Tích Kiến Trúc Đa Tầng Mức Container C4": "2.1. Phân tích kiến trúc đa tầng mức container C4",
    "2.2. Phân Tích Luồng Dữ Liệu và Xác Định Các Ranh Giới Kiểm Thử": "2.2. Phân tích luồng dữ liệu và xác định các ranh giới kiểm thử",
    "2.3. Đánh Giá Độ Phức Tạp Cyclomatic McCabe và Rủi Ro Phân Nhánh": "2.3. Đánh giá độ phức tạp Cyclomatic McCabe và rủi ro phân nhánh",
    "2.4. Ma Trận Đánh Giá Rủi Ro Ban Đầu": "2.4. Ma trận đánh giá rủi ro ban đầu",
    "3.1. Nguyên Lý Kỹ Thuật Coverage-guided Fuzzing": "3.1. Nguyên lý kỹ thuật Coverage-guided Fuzzing",
    "3.2. Tiêu Chí Đánh Giá Bất Biến Và Điều Kiện Thất Bại": "3.2. Tiêu chí đánh giá bất biến và điều kiện thất bại",
    "3.3. Thiết Kế Tập Dữ Liệu Mầm (Seed Corpus)": "3.3. Thiết kế tập dữ liệu mầm (Seed Corpus)",
    "3.4. Xây Dựng Hệ Thống Từ Điển Token Chuyên Biệt Cho Fuzzing": "3.4. Xây dựng hệ thống từ điển token chuyên biệt cho Fuzzing",
    "4.1. Bảng Tổng Hợp Chi Tiết Các Đợt Thực Nghiệm": "4.1. Bảng tổng hợp chi tiết các đợt thực nghiệm",
    "4.2. Phân Tích Hiệu Năng và Tốc Độ Xử Lý": "4.2. Phân tích hiệu năng và tốc độ xử lý",
    "4.3. Đánh Giá Độ Ổn Định Bộ Nhớ và Phân Tích Hiện Tượng Rò Rỉ": "4.3. Đánh giá độ ổn định bộ nhớ và phân tích hiện tượng rò rỉ",
    "4.4. Đánh Giá Trạng Thái An Toàn Dữ Liệu và Báo Cáo Sự Cố": "4.4. Đánh giá trạng thái an toàn dữ liệu và báo cáo sự cố",
    "5.1. Bảng Tổng Hợp Độ Bao Phủ Mã Nguồn theo Phân Hệ": "5.1. Bảng tổng hợp độ bao phủ mã nguồn theo phân hệ",
    "5.2. Phân Tích Ý Nghĩa Học Thuật của Tỷ Lệ Bao Phủ 21%": "5.2. Phân tích ý nghĩa học thuật của tỷ lệ bao phủ 21%",
    "5.3. Nhận Diện Khoảng Trống Kiểm Thử và Rủi Ro Tiềm Ẩn": "5.3. Nhận diện khoảng trống kiểm thử và rủi ro tiềm ẩn",
    "6.1. Câu Hỏi Nghiên Cứu Trung Tâm": "6.1. Câu hỏi nghiên cứu trung tâm",
    "6.2. Cơ Chế Phòng Vệ Giải Mã Bảng Mã Đa Tầng Đa Tầng": "6.2. Cơ chế phòng vệ giải mã bảng mã đa tầng",
    "6.2. Cơ Chế Phòng Vệ Giải Mã Bảng Mã Đa Tầng": "6.2. Cơ chế phòng vệ giải mã bảng mã đa tầng",
    "6.3. Khả Năng Chịu Lỗi của Module Đồ Họa Khi Tạo Ảnh Thu Nhỏ": "6.3. Khả năng chịu lỗi của module đồ họa khi tạo ảnh thu nhỏ",
    "6.4. Bài Học Thực Nghiệm: Sự Cố Tương Thích Kiến Trúc (logging_group)": "6.4. Bài học thực nghiệm: sự cố tương thích kiến trúc (logging_group)",
    "7.1. Bảng Kết Quả Thực Thi Bộ Kiểm Thử Hồi Quy": "7.1. Bảng kết quả thực thi bộ kiểm thử hồi quy",
    "7.2. Tích Hợp Tự Động Hóa Kiểm Thử vào Quy Trình CI/CD (GitHub Actions)": "7.2. Tích hợp tự động hóa kiểm thử vào quy trình CI/CD (GitHub Actions)",
    "8.1. Đánh Giá Toàn Diện Các Thuộc Tính Chất Lượng Phần Mềm (ISO/IEC 25010)": "8.1. Đánh giá toàn diện các thuộc tính chất lượng phần mềm (ISO/IEC 25010)",
    "8.2. Nhận Diện Rủi Ro Còn Lại": "8.2. Nhận diện rủi ro còn lại",
    "8.3. Khóa Cứng Phiên Bản và Bảo Đảm Tính Tất Định Thực Nghiệm": "8.3. Khóa cứng phiên bản và bảo đảm tính tất định thực nghiệm",
    "8.4. Ma Trận Truy Vết Kiểm Thử Hai Chiều": "8.4. Ma trận truy vết kiểm thử hai chiều",
    "9.1. Bảng Phân Công Vai Trò và Kết Quả Hoàn Thành": "9.1. Bảng phân công vai trò và kết quả hoàn thành",
    "9.2. Biên Bản Đánh Giá Thành Viên": "9.2. Biên bản đánh giá thành viên",
    "10.1. Tổng Kết Các Thành Tựu Đạt Được": "10.1. Tổng kết các thành tựu đạt được",
    "10.2. Hướng Phát Triển Tiếp Theo": "10.2. Hướng phát triển tiếp theo",
    "Phụ Lục A: Biên Bản Ghi Nhận Kết Quả Kiểm Thử Hồi Quy Pytest": "Phụ lục A: Biên bản ghi nhận kết quả kiểm thử hồi quy Pytest",
    "Phụ Lục B: Danh Mục Sản Phẩm Bàn Giao Trong Dự Án": "Phụ lục B: Danh mục sản phẩm bàn giao trong dự án",
}


def main():
    doc = docx.Document(str(DOCX_PATH))
    updated_count = 0

    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if text in HEADING_MAPPING:
            new_text = HEADING_MAPPING[text]
            p.text = new_text
            p.style = doc.styles["Heading 2"]
            updated_count += 1
            print(f"Updated P{i}: {text} -> {new_text}")
        else:
            # Check prefix like 1.1., 1.2., etc.
            match = re.match(r"^(\d+\.\d+\.?\s+)(.*)$", text)
            if match and text not in HEADING_MAPPING:
                prefix = match.group(1)
                rest = match.group(2)
                # Keep proper nouns and acronyms capitalized
                # Just lower first letter of each word if not proper noun
                print(f"Unmapped numbered heading P{i}: {text}")

    doc.save(str(DOCX_PATH))
    print(f"Total updated subsection headings: {updated_count}")


if __name__ == "__main__":
    main()
