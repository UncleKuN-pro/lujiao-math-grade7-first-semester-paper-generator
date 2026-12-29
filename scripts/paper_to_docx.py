#!/usr/bin/env python3
"""把试卷 Markdown 转成规范排版 Word .docx（支持配图、密封线、表格、数学字体回退）。"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BODY_CN = "宋体"
HEAD_CN = "黑体"
MATH_LATIN = "Cambria"


def set_run_font(run, cn_font: str = BODY_CN, size: float | None = None,
                 bold: bool | None = None) -> None:
    run.font.name = MATH_LATIN
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), MATH_LATIN)
    rfonts.set(qn("w:hAnsi"), MATH_LATIN)
    rfonts.set(qn("w:eastAsia"), cn_font)
    rfonts.set(qn("w:cs"), MATH_LATIN)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def add_inline(paragraph, text: str, cn_font: str = BODY_CN, size: float = 10.5) -> None:
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        bold = part.startswith("**") and part.endswith("**") and len(part) > 4
        content = part[2:-2] if bold else part
        run = paragraph.add_run(content)
        set_run_font(run, cn_font, size, bold if bold else None)


def add_page_field(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    set_run_font(run, BODY_CN, 9)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)
    run2 = paragraph.add_run(" 页")
    set_run_font(run2, BODY_CN, 9)


def add_sealed_header(section) -> None:
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = header.add_run("密 封 线 内 不 要 答 题    学校：________  班级：________  姓名：________  考号：________")
    set_run_font(run, BODY_CN, 9)
    p_pr = header._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for k, v in [("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "000000")]:
        bottom.set(qn(k), v)
    pbdr.append(bottom)
    p_pr.append(pbdr)


def is_table_sep(line: str) -> bool:
    return bool(re.match(r"^\s*\|[\s\-:|]+\|\s*$", line))


def parse_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert(md_path: Path, docx_path: Path, sealed: bool = False,
            fig_width_cm: float = 7.4) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.9)
    add_page_field(section.footer.paragraphs[0])
    if sealed:
        add_sealed_header(section)

    normal = doc.styles["Normal"]
    normal.font.name = MATH_LATIN
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_CN)
    normal._element.rPr.rFonts.set(qn("w:ascii"), MATH_LATIN)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), MATH_LATIN)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(3)

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped == "---":
            i += 1
            continue

        # 图片
        img = re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", stripped)
        if img:
            img_path = (md_path.parent / img.group(1)).resolve()
            if img_path.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(4)
                p.add_run().add_picture(str(img_path), width=Cm(fig_width_cm))
            i += 1
            continue

        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(10)
            add_inline(p, stripped[2:], HEAD_CN, 16)
            for r in p.runs:
                r.bold = True
            i += 1
            continue
        if stripped.startswith("## "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(5)
            add_inline(p, stripped[3:], HEAD_CN, 13)
            for r in p.runs:
                r.bold = True
            i += 1
            continue
        if stripped.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, stripped[4:], HEAD_CN, 11.5)
            for r in p.runs:
                r.bold = True
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and is_table_sep(lines[i + 1]):
            header = parse_table_row(stripped)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(parse_table_row(lines[i]))
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            table.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for j, cell_text in enumerate(header):
                cell = table.rows[0].cells[j]
                cell.text = ""
                add_inline(cell.paragraphs[0], cell_text, BODY_CN, 9.5)
                for r in cell.paragraphs[0].runs:
                    r.bold = True
            for row in rows:
                cells = table.add_row().cells
                for j in range(min(len(row), len(cells))):
                    cells[j].text = ""
                    add_inline(cells[j].paragraphs[0], row[j], BODY_CN, 9.5)
            continue

        if re.match(r"^\d+\s*[．.、]\s", stripped):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.65)
            p.paragraph_format.first_line_indent = Cm(-0.65)
            add_inline(p, stripped)
            i += 1
            continue

        p = doc.add_paragraph()
        if re.match(r"^\([1-9]\)\s*（\d+分）", stripped) or stripped.endswith("："):
            add_inline(p, stripped, HEAD_CN if stripped.endswith("：") else BODY_CN, 10.5)
            if stripped.endswith("："):
                for r in p.runs:
                    r.bold = True
        else:
            add_inline(p, stripped)
        i += 1

    doc.save(docx_path)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--sealed", action="store_true")
    ap.add_argument("--fig-width", type=float, default=7.4)
    args = ap.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    convert(args.input, args.output, args.sealed, args.fig_width)
    print("已生成:", args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
