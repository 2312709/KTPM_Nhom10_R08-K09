from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09.docx"
SOURCES = [
    ("PHẦN I: TỔNG QUAN HỆ THỐNG & ĐẶC TẢ NGHIỆP VỤ", ROOT / "docs/01_Phan_A_Tong_Quan_He_Thong.md"),
    ("PHẦN II: KIẾN TRÚC HỆ THỐNG & LUỒNG DỮ LIỆU", ROOT / "docs/02_Phan_B_Kien_Truc_He_Thong.md"),
    ("PHẦN III: HƯỚNG DẪN CÀI ĐẶT & BẰNG CHỨNG THỰC THI DEMO", ROOT / "docs/03_Phan_C_Huong_Dan_Cai_Dat_Demo.md"),
    ("PHẦN IV: CƠ SỞ LÝ THUYẾT FUZZING & XÁC ĐỊNH PHẠM VI", ROOT / "docs/04_Phan_D_Ly_Thuyet_Fuzzing_Scope.md"),
    ("PHẦN V: THIẾT KẾ FUZZ TARGET & XÂY DỰNG SEED CORPUS", ROOT / "docs/05_Phan_E_Thiet_Ke_Fuzz_Target_Corpus.md"),
    ("PHẦN VI: HƯỚNG DẪN THỰC THI FUZZING", ROOT / "tests/fuzzing/README.md"),
    ("PHẦN VII: KẾT QUẢ FUZZING, METRICS & PHÂN TÍCH RCA", ROOT / "docs/06_Phan_G_Ket_Qua_Metrics_Crash_RCA.md"),
    ("PHẦN VIII: HƯỚNG DẪN TÁI LẬP MÔI TRƯỜNG & ĐÓNG GÓI", ROOT / "docs/07_Phan_H_Huong_Dan_Reproduce.md"),
]


def set_cell_shading(cell, fill):
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_text(cell, text, bold=False, color=None):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text.strip())
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.append(field)


def add_toc(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = 'TOC \\o "1-3" \\h \\z \\u'
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Nhấp chuột phải và chọn Update Field để cập nhật mục lục."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, text, end])


def clean_inline(text):
    text = re.sub(r"!\[([^]]*)\]\([^)]*\)", r"[Hình: \1]", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1", text)
    text = text.replace("**", "").replace("__", "")
    text = text.replace("`", "")
    return text.strip()


def add_markdown_table(document, rows):
    if len(rows) < 2:
        return
    parsed = []
    for row in rows:
        cells = [clean_inline(x) for x in row.strip().strip("|").split("|")]
        parsed.append(cells)
    if len(parsed) > 1 and all(re.fullmatch(r"\s*:?-{3,}:?\s*", c) for c in parsed[1]):
        parsed.pop(1)
    width = max(len(r) for r in parsed)
    table = document.add_table(rows=len(parsed), cols=width)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, row in enumerate(parsed):
        for j in range(width):
            value = row[j] if j < len(row) else ""
            set_cell_text(table.cell(i, j), value, bold=i == 0, color=(255, 255, 255) if i == 0 else None)
            if i == 0:
                set_cell_shading(table.cell(i, j), "1F4E79")
    document.add_paragraph()


def add_markdown(document, text):
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    in_code = False
    code_lines = []
    table_lines = []
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            if in_code:
                paragraph = document.add_paragraph(style="No Spacing")
                paragraph.paragraph_format.left_indent = Inches(0.25)
                run = paragraph.add_run("\n".join(code_lines))
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                code_lines = []
            in_code = not in_code
            i += 1
            continue
        if in_code:
            code_lines.append(line)
            i += 1
            continue
        if line.strip().startswith("|"):
            table_lines.append(line)
            i += 1
            if i == len(lines) or not lines[i].strip().startswith("|"):
                add_markdown_table(document, table_lines)
                table_lines = []
            continue
        if table_lines:
            add_markdown_table(document, table_lines)
            table_lines = []
        heading = re.match(r"^(#{1,4})\s+(.+)$", line)
        if heading:
            level = min(len(heading.group(1)), 3)
            document.add_heading(clean_inline(heading.group(2)), level=level)
        elif re.match(r"^\s*[-*]\s+", line):
            document.add_paragraph(clean_inline(re.sub(r"^\s*[-*]\s+", "", line)), style="List Bullet")
        elif re.match(r"^\s*\d+[.)]\s+", line):
            document.add_paragraph(clean_inline(re.sub(r"^\s*\d+[.)]\s+", "", line)), style="List Number")
        elif line.strip() in {"---", "***"}:
            document.add_paragraph("—" * 45)
        elif line.strip():
            document.add_paragraph(clean_inline(line))
        i += 1


def configure_document(document):
    styles = document.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    styles["Normal"].font.size = Pt(12)
    for name, size, color in [("Title", 20, "1F4E79"), ("Heading 1", 16, "1F4E79"), ("Heading 2", 14, "2F5597"), ("Heading 3", 12, "2F5597")]:
        styles[name].font.name = "Times New Roman"
        styles[name]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        styles[name].font.size = Pt(size)
        styles[name].font.color.rgb = RGBColor.from_string(color)
    for section in document.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(0.8)
        add_page_number(section.footer.paragraphs[0])


def add_cover(document):
    for _ in range(3):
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
    document.add_paragraph()
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Đề tài: Paperless-ngx × Fuzz Testing")
    r.bold = True
    r.font.size = Pt(16)
    document.add_paragraph()
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Môn học: Kiểm thử Phần mềm\nNhóm thực hiện: Nhóm 10\n\nGiảng viên hướng dẫn: ThS. Nguyễn Thế Lâm\nKhoa Công nghệ Thông tin – Trường Đại học Đà Lạt").font.size = Pt(12)
    for _ in range(5):
        document.add_paragraph()
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Đà Lạt, 2026").bold = True
    document.add_page_break()


def add_front_matter(document):
    document.add_heading("LỜI CẢM ƠN", level=1)
    document.add_paragraph("Nhóm 10 xin chân thành cảm ơn giảng viên hướng dẫn đã cung cấp định hướng và kiến thức nền tảng cho việc thực hiện đề tài kiểm thử phần mềm. Nhóm cũng cảm ơn các thành viên đã phối hợp xây dựng mã kiểm thử, corpus, môi trường thực thi và tài liệu báo cáo.")
    document.add_heading("CAM ĐOAN", level=1)
    document.add_paragraph("Nhóm cam đoan nội dung báo cáo được tổng hợp từ mã nguồn, kết quả chạy thử và tài liệu của dự án trong phạm vi đã nêu. Các kết quả được trình bày kèm đường dẫn hoặc bằng chứng tương ứng khi có thể kiểm tra.")
    document.add_heading("BẢNG ĐÓNG GÓP VÀ PHÂN CÔNG", level=1)
    rows = [
        ["Thành viên", "Vai trò", "Nội dung đóng góp"],
        ["A", "System Architect & Packager", "Môi trường Docker, tổng quan, kiến trúc, cài đặt và tái lập"],
        ["B", "Fuzz Coder & RCA Analyst", "Fuzz target, hướng dẫn fuzzing, log và phân tích crash"],
        ["C", "Corpus & Test Designer", "Thiết kế test model, seed corpus và dữ liệu đầu vào"],
        ["D", "Scrum Master & QA Manager", "Lý thuyết fuzzing, tổng hợp metrics, QA và báo cáo Master"],
    ]
    add_markdown_table(document, ["| " + " | ".join(row) + " |" for row in rows])
    document.add_paragraph("Bảng Peer Evaluation sẽ được bổ sung sau khi hoàn thiện file Peer_Evaluation.xlsx.")
    document.add_page_break()
    document.add_heading("MỤC LỤC", level=1)
    add_toc(document.add_paragraph())
    document.add_page_break()


def add_conclusion(document):
    document.add_page_break()
    document.add_heading("HƯỚNG PHÁT TRIỂN", level=1)
    document.add_paragraph("Trong các giai đoạn tiếp theo, nhóm có thể mở rộng phạm vi kiểm thử theo các hướng sau:")
    development_points = [
        "Mở rộng seed corpus với thêm nhiều định dạng tài liệu, dữ liệu Unicode, dữ liệu bị cắt, dữ liệu có kích thước lớn và các trường hợp sai cấu trúc.",
        "Bổ sung fuzz target cho các module có mức coverage thấp như matching, serialisers và parsers; đồng thời thiết kế dictionary riêng cho từng target.",
        "Tăng thời lượng và số worker của các chiến dịch fuzzing dài hạn, lưu đầy đủ log, metrics, crash artifact và checksum để hỗ trợ tái lập.",
        "Tự động hóa việc thu thập coverage, phân tích crash và cập nhật báo cáo thông qua GitHub Actions hoặc một pipeline CI chuyên biệt.",
        "Bổ sung các kiểm thử liên quan đến hiệu năng, bảo mật, xử lý file độc hại và khả năng phục hồi của hệ thống khi gặp đầu vào bất thường.",
    ]
    for point in development_points:
        document.add_paragraph(point, style="List Bullet")
    document.add_heading("KẾT LUẬN", level=1)
    document.add_paragraph("Đề tài đã xây dựng được quy trình kiểm thử fuzzing cho Paperless-ngx, bao gồm xác định phạm vi, phân tích kiến trúc và luồng dữ liệu, thiết kế fuzz target, xây dựng seed corpus, tổ chức chạy thử nghiệm và tổng hợp kết quả. Quy trình được hỗ trợ bởi Docker, Atheris/libFuzzer, bộ kiểm thử hồi quy và pipeline CI để tăng khả năng tái lập.")
    document.add_paragraph("Kết quả thực nghiệm cho thấy các fuzz target có thể thực thi ổn định trên bộ corpus đã chuẩn bị. Chiến dịch fuzzing đã ghi nhận các chỉ số về số lượt chạy, tốc độ thực thi, thời gian và bộ nhớ; các crash artifact và regression test được lưu làm bằng chứng. Báo cáo coverage và các giới hạn của từng target cũng được trình bày để tránh diễn giải quá mức kết quả.")
    document.add_paragraph("Nhìn chung, mục tiêu của đề tài là áp dụng fuzz testing vào một hệ thống phần mềm thực tế và xây dựng quy trình có thể tái lập đã đạt được. Các hướng phát triển tiếp theo gồm mở rộng corpus, tăng thời lượng chiến dịch, bổ sung target cho các module có coverage thấp và tiếp tục tự động hóa việc thu thập metrics, crash artifact và báo cáo.")


def main():
    document = Document()
    configure_document(document)
    add_cover(document)
    add_front_matter(document)
    for title, source in SOURCES:
        document.add_heading(title, level=1)
        add_markdown(document, source.read_text(encoding="utf-8-sig"))
        document.add_page_break()
    add_conclusion(document)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(OUTPUT.as_posix().encode("ascii", "backslashreplace").decode("ascii"))


if __name__ == "__main__":
    main()
