#!/usr/bin/env python3
"""把带图片链接的题库页面 Markdown 重建为含全部原图的可打印 Word 试卷。

适用场景：组卷网等页面把公式、选项图、几何配图存为独立 ![](url) 图片，
普通文本提取会丢失图片；本脚本下载全部原图并按原题位置嵌回 A4 密封线试卷。

用法:
    python import_paper_images.py <page.md> <output.docx> \
        --title "山东省烟台市……七年级期末数学试卷" \
        --url "https://zujuan.xkw.com/2p3136118.html" \
        [--marks "120 分" --duration "120 分钟"] \
        [--cache ./image_cache] [--source "组卷网"]

依赖: python-docx, Pillow（联网下载图片）
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

BODY_CN, HEAD_CN, MATH_LATIN = "宋体", "黑体", "Cambria"
GRAY = RGBColor(0x66, 0x66, 0x66)
CONTENT_WIDTH_CM = 15.8
IMG_PAT = re.compile(r"!\[\]\((https?://[^)]+)\)")
SKIP_RE = re.compile(
    r"^(?:\[?\d{2}-\d{2}·|名校|真题\s*名校|真题$|标签：|该试题已被下架|相似题|\[相似题\]|关键能力：|"
    r"数学\S*能力|加入试题篮|原始出处：|视频解析|.*zujuan\.xkw\.com/czs.*|\d{4}/\d{2}/\d{2}\s*\||"
    r"单选题\s*\||填空题\s*\||解答题[^\n]*\||"
    r"\*\*标题\*\*|\*\*发布时间\*\*|展开$)"
)


def download_one(url: str, target: Path) -> tuple[str, bool, str]:
    if target.exists():
        try:
            im = Image.open(target)
            return url, True, f"{im.width}x{im.height}"
        except Exception:
            target.unlink(missing_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = resp.read()
        im = Image.open(io.BytesIO(data))
        im.load()
        target.write_bytes(data)
        return url, True, f"{im.width}x{im.height}"
    except Exception as e:
        return url, False, str(e)


def fetch_all(urls: list[str], folder: Path) -> dict[str, tuple[Path, int, int]]:
    folder.mkdir(parents=True, exist_ok=True)
    todo: dict[str, Path] = {}
    for u in urls:
        key = hashlib.md5(u.encode("utf-8")).hexdigest()
        ext = ".jpg" if (".jpg" in u or ".jpeg" in u) else ".png"
        todo[u] = folder / (key + ext)
    meta: dict[str, tuple[Path, int, int]] = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = [ex.submit(download_one, u, p) for u, p in todo.items()]
        for fut in as_completed(futs):
            u, ok, info = fut.result()
            if ok:
                w, h = (int(x) for x in info.split("x"))
                meta[u] = (todo[u], w, h)
            else:
                print("  FAIL", u[:110], info)
    return meta


def set_font(run, cn: str = BODY_CN, size: float = 10.5, bold: bool | None = None,
             color: RGBColor | None = None) -> None:
    run.font.name = MATH_LATIN
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for k, v in [("w:ascii", MATH_LATIN), ("w:hAnsi", MATH_LATIN),
                 ("w:eastAsia", cn), ("w:cs", MATH_LATIN)]:
        rfonts.set(qn(k), v)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_field(paragraph, instr: str) -> None:
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), instr)
    paragraph._p.append(fld)


def add_border(paragraph, side: str = "bottom") -> None:
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{side}")
    for k, v in [("w:val", "single"), ("w:sz", "6"), ("w:space", "2"), ("w:color", "999999")]:
        el.set(qn(k), v)
    pbdr.append(el)
    ppr.append(pbdr)


def clean_text(s: str) -> str:
    s = s.replace("\u00a0", " ").replace("\r", " ").replace("**", "")
    s = re.sub(r"\*([A-Za-z])\*", r"\1", s)
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def parse_segments(line: str, meta: dict) -> list[tuple]:
    segs: list[tuple] = []
    pos = 0
    for m in IMG_PAT.finditer(line):
        if m.start() > pos:
            t = clean_text(line[pos:m.start()])
            if t:
                segs.append(("text", t))
        u = m.group(1)
        if u in meta:
            path, w, h = meta[u]
            kind = "formula" if ("formula/" in u or "Formula" in u) else "figure"
            segs.append(("img", path, w, h, kind))
        pos = m.end()
    if pos < len(line):
        t = clean_text(line[pos:])
        if t:
            segs.append(("text", t))
    return segs


def split_options(line: str) -> list[str]:
    parts = re.split(r"(?<![A-Za-z0-9])(?=[A-D][．.、])", line)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) >= 4 and all(re.match(r"^[A-D][．.、]", p) for p in parts[:4]):
        return parts[:4]
    return [line]


def set_table_noborder(table) -> None:
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    table._tbl.tblPr.append(borders)


def set_run_position(run, half_points: int) -> None:
    pos = OxmlElement("w:position")
    pos.set(qn("w:val"), str(half_points))
    run._element.get_or_add_rPr().append(pos)


def add_option_image_table(doc, opts: list[list[tuple]]) -> int:
    """含图形选项时用无边框表格排版，使 A． 与图片左右对齐。"""
    def fig_w(o):
        for s in o:
            if s[0] == "img" and s[4] == "figure":
                return min(s[2] / 96 * 2.54, 7.5)
        return 0.0
    max_w = max(fig_w(o) for o in opts)
    cols = 4 if max_w <= 3.05 else 2
    rows = (len(opts) + cols - 1) // cols
    table = doc.add_table(rows=rows, cols=cols)
    set_table_noborder(table)
    table.autofit = False
    cell_w = CONTENT_WIDTH_CM / cols
    img_count = 0
    for idx, o in enumerate(opts):
        cell = table.cell(idx // cols, idx % cols)
        cell.width = Cm(cell_w)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        for s in o:
            if s[0] == "text":
                set_font(p.add_run(s[1]), BODY_CN, 10)
            elif s[4] == "formula":
                p.add_run().add_picture(str(s[1]), height=Cm(0.42))
                img_count += 1
            else:
                w = min(s[2] / 96 * 2.54, cell_w - 0.85)
                h = w * s[3] / s[2]
                r = p.add_run()
                r.add_picture(str(s[1]), width=Cm(w))
                set_run_position(r, -round(h * 28.35))
                img_count += 1
    return img_count


def seg_width_cm(segs: list[tuple]) -> float:
    total = 0.0
    for s in segs:
        if s[0] == "text":
            for ch in s[1]:
                total += 0.37 if ord(ch) > 127 else 0.19
        else:
            _, _, w, h, kind = s
            if kind == "formula":
                total += 0.42 * w / max(h, 1)
            else:
                total += min(w / 96 * 2.54, 7.5)
    return total


def add_segments(paragraph, segs: list[tuple], size: float = 10.5) -> None:
    for s in segs:
        if s[0] == "text":
            set_font(paragraph.add_run(s[1]), BODY_CN, size)
        else:
            _, path, w, h, kind = s
            if kind == "formula":
                paragraph.add_run().add_picture(str(path), height=Cm(0.42))
            else:
                width_cm = min(w / 96 * 2.54, 7.5)
                height_cm = h / 96 * 2.54
                if height_cm > 5.5:
                    ratio = 5.5 / height_cm
                    width_cm *= ratio
                    height_cm = 5.5
                paragraph.add_run().add_picture(str(path), width=Cm(width_cm))


def parse_blocks(lines: list[str], meta: dict) -> list[dict]:
    blocks: list[dict] = []
    cur: dict | None = None
    for raw in lines:
        s = clean_text(raw)
        if not s or s == "---":
            continue
        if s.startswith("#### 试卷题型") or s.startswith("#### 试卷结构"):
            break
        m = re.match(r"^####\s*(.+)$", s)
        if m:
            sec = re.sub(r"添加题型下试题", "", m.group(1)).strip().replace("单选题", "选择题")
            blocks.append(dict(type="section", text=sec))
            continue
        if SKIP_RE.search(s) or s.startswith("## "):
            continue
        m = re.match(r"^(\d+)\s*[．.、]\s*(.+)$", s)
        if m:
            cur = dict(type="question", num=int(m.group(1)),
                       stem=parse_segments(m.group(2), meta), body=[], options=[])
            blocks.append(cur)
            continue
        if re.match(r"^[A-D][．.、]", s) and cur is not None:
            cur["options"] = [parse_segments(o, meta) for o in split_options(s)]
            continue
        if cur is not None:
            cur["body"].append(parse_segments(s, meta))
    return blocks


def build_docx(blocks: list[dict], meta: dict, args) -> int:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(2.4), Cm(2.0)
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(1.8)
    sec.header_distance, sec.footer_distance = Cm(1.0), Cm(1.0)

    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(hdr.add_run("密 封 线 内 不 要 答 题    学校：________  班级：________  姓名：________  考号：________"), BODY_CN, 9)
    add_border(hdr)

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(ftr.add_run("第 "), BODY_CN, 9, color=GRAY)
    add_field(ftr, "PAGE")
    set_font(ftr.add_run(" 页  共 "), BODY_CN, 9, color=GRAY)
    add_field(ftr, "NUMPAGES")
    set_font(ftr.add_run(" 页"), BODY_CN, 9, color=GRAY)

    normal = doc.styles["Normal"]
    normal.font.name = MATH_LATIN
    normal.font.size = Pt(10.5)
    rf = normal._element.rPr.rFonts
    for k, v in [("w:eastAsia", BODY_CN), ("w:ascii", MATH_LATIN), ("w:hAnsi", MATH_LATIN)]:
        rf.set(qn(k), v)
    normal.paragraph_format.line_spacing = 1.28
    normal.paragraph_format.space_after = Pt(3)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.25
    set_font(p.add_run(args.title), HEAD_CN, 16, True)

    notes = []
    if args.marks and args.duration:
        notes.append(f"1. 本试卷考试时间 {args.duration}，满分 {args.marks}。")
    notes.append(f"{len(notes) + 1}. 答题前，请将学校、班级、姓名、考号填写在密封线内；选择题答案填涂在答题卡上。")
    for n in notes:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.space_after = Pt(2)
        set_font(p.add_run(n), BODY_CN, 10)

    img_count = 0
    for b in blocks:
        if b["type"] == "section":
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            set_font(p.add_run(b["text"]), HEAD_CN, 12, True)
            continue
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.72)
        p.paragraph_format.first_line_indent = Cm(-0.72)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_together = True
        set_font(p.add_run(f"{b['num']}. "), BODY_CN, 10.5, True)
        add_segments(p, b["stem"])
        img_count += sum(1 for s in b["stem"] if s[0] == "img")
        for body_segs in b["body"]:
            pb = doc.add_paragraph()
            pb.paragraph_format.left_indent = Cm(0.72)
            pb.paragraph_format.space_after = Pt(2)
            pb.paragraph_format.keep_together = True
            if len(body_segs) == 1 and body_segs[0][0] == "img" and body_segs[0][4] == "figure":
                pb.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pb.paragraph_format.left_indent = Cm(0)
            add_segments(pb, body_segs)
            img_count += sum(1 for s in body_segs if s[0] == "img")
        if b["options"]:
            opts = b["options"]
            if any(s[0] == "img" and s[4] == "figure" for o in opts for s in o):
                img_count += add_option_image_table(doc, opts)
                continue
            widths = [seg_width_cm(o) for o in opts]
            if any(w > 5.0 for w in widths):
                lines_opt = [[o] for o in opts]
            else:
                lines_opt = []
                buf, bw = [], 0.0
                for o, w in zip(opts, widths):
                    if buf and bw + w + 0.6 > CONTENT_WIDTH_CM:
                        lines_opt.append(buf)
                        buf, bw = [], 0.0
                    buf.append(o)
                    bw += w + 0.6
                if buf:
                    lines_opt.append(buf)
            po = doc.add_paragraph()
            po.paragraph_format.left_indent = Cm(0.72)
            po.paragraph_format.space_after = Pt(4)
            po.paragraph_format.keep_together = True
            for idx, line_opts in enumerate(lines_opt):
                if idx:
                    po.add_run().add_break()
                for j, o in enumerate(line_opts):
                    if j:
                        set_font(po.add_run("    "), BODY_CN, 10)
                    add_segments(po, o, 10)
                    img_count += sum(1 for s in o if s[0] == "img")

    note = (f"整理说明：题干、公式及配图均取自{args.source}公开页面原图，仅供教研与个人学习参考；"
            f"原题版权归命题单位所有。\n来源：{args.url}")
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(2)
    add_border(p, "top")
    set_font(p.add_run(note), BODY_CN, 8.5, color=GRAY)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.output)
    return img_count


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path, help="含 ![](url) 图片链接的页面 Markdown")
    ap.add_argument("output", type=Path, help="输出 .docx 路径")
    ap.add_argument("--title", required=True, help="试卷标题")
    ap.add_argument("--url", required=True, help="原题来源 URL")
    ap.add_argument("--marks", default="120 分")
    ap.add_argument("--duration", default="120 分钟")
    ap.add_argument("--source", default="题库网站")
    ap.add_argument("--cache", type=Path, default=Path("image_cache"), help="图片缓存目录")
    args = ap.parse_args()
    text = args.input.read_text(encoding="utf-8")
    urls = list(dict.fromkeys(IMG_PAT.findall(text)))
    print(f"发现 {len(urls)} 个原图链接，下载中...")
    meta = fetch_all(urls, args.cache)
    blocks = parse_blocks(text.splitlines(), meta)
    n = build_docx(blocks, meta, args)
    nq = sum(1 for b in blocks if b["type"] == "question")
    print(f"完成：{args.output.name} | {nq} 题 | 嵌入原图 {n} 处 | 下载成功 {len(meta)}/{len(urls)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
