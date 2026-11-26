# -*- coding: utf-8 -*-
import docx

doc = docx.Document("docs/Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09_Ban_Cuoi.docx")

chapters = {}
current_ch = "Front Matter"
chapters[current_ch] = {"words": 0, "paras": 0}

for p in doc.paragraphs:
    t = p.text.strip()
    if not t:
        continue
    if t.startswith("MỞ ĐẦU"):
        current_ch = "MỞ ĐẦU"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("CHƯƠNG 1"):
        current_ch = "CHƯƠNG 1"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("CHƯƠNG 2"):
        current_ch = "CHƯƠNG 2"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("CHƯƠNG 3"):
        current_ch = "CHƯƠNG 3"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("CHƯƠNG 4"):
        current_ch = "CHƯƠNG 4"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("CHƯƠNG 5"):
        current_ch = "CHƯƠNG 5"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("KẾT LUẬN"):
        current_ch = "KẾT LUẬN"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("HƯỚNG PHÁT TRIỂN"):
        current_ch = "HƯỚNG PHÁT TRIỂN"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("DANH MỤC TÀI LIỆU THAM KHẢO"):
        current_ch = "TÀI LIỆU THAM KHẢO"
        chapters[current_ch] = {"words": 0, "paras": 0}
    elif t.startswith("HỆ THỐNG PHỤ LỤC"):
        current_ch = "PHỤ LỤC"
        chapters[current_ch] = {"words": 0, "paras": 0}
    
    chapters[current_ch]["words"] += len(t.split())
    chapters[current_ch]["paras"] += 1

print("=== THỐNG KÊ CHI TIẾT TỪNG CHƯƠNG ===")
main_words = 0
for ch, data in chapters.items():
    w = data["words"]
    p = data["paras"]
    print(f"{ch:25}: {w:5} từ | {p:3} đoạn")
    if ch not in ["Front Matter", "TÀI LIỆU THAM KHẢO", "PHỤ LỤC"]:
        main_words += w

print("-" * 50)
print(f"Tổng số từ phần THÂN BÁO CÁO (đoạn văn): {main_words} từ")

# Page count estimation:
# In Times New Roman 13pt, 1.5 line spacing, 6pt after, 3-2-2-2 margins:
# Average words per full page without tables/headings = ~280 words.
# Each Heading 1 forces a page break.
# Each table occupies approximately 0.5 to 1.2 pages.
# Let's calculate page estimate per section:
print("\n=== ƯỚC TÍNH SỐ TRANG THEO QUY CHUẨN ĐỒ ÁN (TNR 13pt, dãn dòng 1.5) ===")
# Front matter: Cover (1p) + Lời cảm ơn (1p) + Lời cam đoan (1p) + Mục lục (2p) + Từ viết tắt (1p) = ~6 pages
# Main body:
# MỞ ĐẦU: 1,300 words -> ~4.5 - 5 pages
# CHƯƠNG 1: 1,900 words + 1 table -> ~7.5 - 8.5 pages
# CHƯƠNG 2: 2,100 words + 1 table -> ~8.5 - 9.5 pages
# CHƯƠNG 3: 2,000 words -> ~7.5 - 8.5 pages
# CHƯƠNG 4: 1,400 words + 3 tables -> ~7.5 - 9 pages
# CHƯƠNG 5: 1,800 words + 3 tables -> ~8.5 - 10 pages
# KẾT LUẬN: 500 words -> ~2 pages
# HƯỚNG PHÁT TRIỂN: 350 words -> ~1.5 pages
# Main body total estimated: ~48 - 54 pages!
