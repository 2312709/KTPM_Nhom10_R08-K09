# -*- coding: utf-8 -*-
import docx

doc = docx.Document("docs/Bao_Cao_Tong_Ket_KTPM_Nhom10_R08_K09_Ban_Cuoi.docx")
artifacts = ["**", "`", "-->", "###", "## "]
found = []

for idx, p in enumerate(doc.paragraphs):
    text = p.text
    # Skip separator line on cover
    if "-----------------------***-----------------------" in text:
        continue
    for a in artifacts:
        if a in text:
            found.append((f"P{idx}", a, text[:60]))

for t_idx, table in enumerate(doc.tables):
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            for a in artifacts:
                if a in cell.text:
                    found.append((f"T{t_idx}_R{r_idx}_C{c_idx}", a, cell.text[:60]))

if found:
    print(f"Found {len(found)} artifacts:")
    for item in found:
        print(" ", item)
else:
    print("PERFECT: 100% CLEAN! No markdown artifacts found anywhere in paragraphs or tables!")
