#!/usr/bin/env python3
"""把预测卷 Markdown 直接渲染为逐页 A4 JPG 图片。

用法:
    python render_paper_images.py <input.md> <output_dir> [--prefix 学生卷] [--dpi 150]

依赖: Pillow  (python -m pip install pillow)
字体: 自动探测系统中文字体（Windows/macOS/Linux），可用 --font 或环境变量 LUJIAO_CN_FONT 指定。
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from font_utils import find_font

DEFAULT_FONT = find_font("cn")
A4_W_IN, A4_H_IN = 8.27, 11.69


def clean_text(line: str) -> str:
    text = line.strip()
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = text.replace("`", "")
    return text


def preprocess(lines: list[str]) -> list[tuple[str, int, int, int]]:
    """返回 (文本, 字号基准比例, 段前空白, 段后空白)。"""
    items: list[tuple[str, int, int, int]] = []
    in_comment = False
    for raw in lines:
        if "<!--" in raw:
            if "-->" not in raw:
                in_comment = True
            continue
        if in_comment:
            if "-->" in raw:
                in_comment = False
            continue
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped == "---":
            items.append(("", 1, 0, 6))
            continue
        img = re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", stripped)
        if img:
            items.append(("__IMG__" + img.group(1), 10, 2, 6))
            continue
        if stripped.startswith("# "):
            items.append((clean_text(stripped[2:]), 16, 4, 14))
        elif stripped.startswith("## "):
            items.append((clean_text(stripped[3:]), 13, 12, 6))
        elif stripped.startswith("### "):
            items.append((clean_text(stripped[4:]), 12, 8, 4))
        elif stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not re.match(r"^[\s\-:]+$", "".join(cells)):
                items.append(("    ".join(cells), 9, 0, 2))
        else:
            items.append((clean_text(stripped), 10, 0, 4))
    return items


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size, index=0)
    except OSError:
        return ImageFont.load_default()


def wrap(text: str, font, max_width: float, draw: ImageDraw.ImageDraw) -> list[str]:
    if not text:
        return [""]
    lines: list[str] = []
    current = ""
    for ch in text:
        candidate = current + ch
        if draw.textlength(candidate, font=font) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def render(md_path: Path, out_dir: Path, prefix: str, dpi: int, font_path: str) -> list[Path]:
    items = preprocess(md_path.read_text(encoding="utf-8").splitlines())
    w, h = round(A4_W_IN * dpi), round(A4_H_IN * dpi)
    ml = mr = round(0.7 * dpi)
    mt = round(0.6 * dpi)
    mb = round(0.6 * dpi)
    max_width = w - ml - mr
    scale = dpi / 72

    fonts: dict[int, ImageFont.FreeTypeFont] = {}
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    laid_out: list[list[tuple]] = []
    page: list[tuple] = []
    y = mt
    target_img_w = min(max_width * 0.72, round(7.4 / 2.54 * dpi))
    for text, pt, before, after in items:
        if text.startswith("__IMG__"):
            src = md_path.parent / text[len("__IMG__"):]
            if not src.exists():
                continue
            with Image.open(src) as im:
                im = im.convert("RGB")
                iw, ih = im.size
                dw = target_img_w
                dh = max(1, round(ih * dw / iw))
                pic = im.resize((dw, dh), Image.Resampling.LANCZOS)
            block_h = before + dh + after
            if y + block_h > h - mb and page:
                laid_out.append(page)
                page = []
                y = mt
            y += before
            page.append(("__PIC__", y, pic))
            y += dh + after
            continue
        size = max(14, round(pt * scale))
        font = fonts.setdefault(size, load_font(font_path, size))
        wrapped = wrap(text, font, max_width, probe)
        line_h = round(size * 1.5)
        block_h = before + len(wrapped) * line_h + after
        if y + block_h > h - mb and page:
            laid_out.append(page)
            page = []
            y = mt
        y += before
        for line_text in wrapped:
            page.append((line_text, y, line_h, font))
            y += line_h
        y += after
    if page:
        laid_out.append(page)

    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    total = len(laid_out)
    for idx, page_items in enumerate(laid_out, 1):
        img = Image.new("RGB", (w, h), "white")
        draw = ImageDraw.Draw(img)
        for item in page_items:
            if item[0] == "__PIC__":
                pic = item[2]
                img.paste(pic, (ml + round((max_width - pic.width) / 2), item[1]))
            else:
                text, yy, line_h, font = item
                draw.text((ml, yy), text, font=font, fill=(0, 0, 0))
        footer_font = fonts.setdefault(12, load_font(font_path, 12))
        footer = f"第 {idx} 页 共 {total} 页"
        fw = draw.textlength(footer, font=footer_font)
        draw.text(((w - fw) / 2, h - mb + round(0.15 * dpi)), footer, font=footer_font, fill=(80, 80, 80))
        out = out_dir / f"{prefix}_{idx:02d}.jpg"
        img.save(out, "JPEG", quality=92)
        outputs.append(out)
    return outputs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--prefix", default="试卷")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--font", default=DEFAULT_FONT or "")
    args = ap.parse_args()
    if not args.input.exists():
        print(f"文件不存在: {args.input}")
        return 2
    files = render(args.input, args.output_dir, args.prefix, args.dpi, args.font)
    for f in files:
        print(f"已生成: {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
