#!/usr/bin/env python3
"""从数学学生卷 Markdown 自动生成答题卡 Markdown。

用法:
    python generate_answer_sheet.py <学生卷.md> <答题卡.md> [--title 卷名]

规则：
- 从 "### 一、..." 这类小节标题识别题型；
- 从 "1．（3分）" 这类题号行提取题号与分值；
- 选择题（一、选择题）生成 A—D 填涂表；填空题按题留答案横线；
  解答题按分值预留多行作答横线；卷面书写段单独提示；
- 卷首含密封线、考场信息栏与注意事项；答题卡不含任何答案。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTION_RE = re.compile(r"^###\s*([一二三四五六七八九十]+)、([^\n]*?)(?:共\s*(\d+)\s*分)?\s*$")
QUESTION_RE = re.compile(r"^\s*(\d{1,2})\s*[．.、]\s*(?:[（(]\s*(\d+(?:\.\d+)?)\s*分\s*[）)])?")


def detect_kind(title: str, numbers: list[int]) -> str:
    t = title
    if "选择" in t:
        return "choice"
    if "填空" in t:
        return "fill"
    if "卷面" in t or "书写" in t:
        return "writing"
    if "解答" in t:
        return "solve"
    # 序号推断：1—10 选择，11—16 填空，17+ 解答
    if numbers and max(numbers) <= 10:
        return "choice"
    if numbers and min(numbers) >= 11 and max(numbers) <= 16:
        return "fill"
    return "solve"


def parse_sections(text: str) -> list[dict]:
    sections: list[dict] = []
    current = None
    for line in text.splitlines():
        m = SECTION_RE.match(line.strip())
        if m:
            current = {
                "index": m.group(1),
                "title": m.group(2).strip(),
                "questions": [],
            }
            sections.append(current)
            continue
        if current is None:
            continue
        qm = QUESTION_RE.match(line.strip())
        if qm:
            try:
                score = float(qm.group(2)) if qm.group(2) else 0.0
            except ValueError:
                score = 0.0
            current["questions"].append((int(qm.group(1)), score))
    return [s for s in sections if s["questions"]]


def build_choice_table(numbers: list[int], per_row: int = 2) -> list[str]:
    head = ["题号", "A", "B", "C", "D"] * per_row
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for i in range(0, len(numbers), per_row):
        chunk = numbers[i:i + per_row]
        cells: list[str] = []
        for n in chunk:
            cells.extend([str(n), "□", "□", "□", "□"])
        while len(cells) < len(head):
            cells.extend(["", "", "", "", ""])
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def build_answer_lines(score: float, kind: str) -> list[str]:
    if kind == "fill":
        return ["_" * 60]
    # 解答题：按分值预留横线（每 2 分约 1 行，最少 2 行，最多 10 行）
    n = max(3, min(10, int(round(score / 2)) + 2))
    return ["_" * 60 for _ in range(n)]


def generate(md_path: Path, out_path: Path, title: str | None) -> int:
    text = md_path.read_text(encoding="utf-8")
    sections = parse_sections(text)
    if not sections:
        print("未识别到题目，答题卡生成失败", file=sys.stderr)
        return 1

    if not title:
        m = re.search(r"^#\s+(.+)$", text, re.M)
        title = m.group(1).strip() if m else md_path.stem
    title = re.sub(r"[（(]学生卷[）)]", "", title).strip()

    out: list[str] = [
        f"# {title} 答题卡",
        "",
        "**密封线内不要答题**：学校________________　班级________________　姓名________________　考号________________　座位号________",
        "",
        "**注意事项：**",
        "1. 答题前请将学校、班级、姓名、考号、座位号填写清楚。",
        "2. 选择题答案必须用 2B 铅笔填涂，修改时用橡皮擦干净；非选择题用 0.5 毫米黑色签字笔作答。",
        "3. 保持卡面清洁，不要折叠、破损。",
        "4. 解答题必须写出必要的计算步骤或文字说明，只在指定区域内作答，超出区域无效。",
        "",
    ]

    for sec in sections:
        numbers = [n for n, _ in sec["questions"]]
        kind = detect_kind(sec["title"], numbers)
        out.append(f"## {sec['index']}、{sec['title']}（共 {len(numbers)} 题）")
        out.append("")
        if kind == "choice":
            out.append("（请用 2B 铅笔将对应选项涂黑）")
            out.append("")
            out.extend(build_choice_table(numbers))
        else:
            for n, score in sec["questions"]:
                score_txt = f"{score:g}" if score else "　"
                out.append(f"{n}．（{score_txt}分）")
                out.extend(build_answer_lines(score, kind))
                out.append("")
        out.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(out), encoding="utf-8")
    print(f"已生成: {out_path}（{len(sections)} 个部分）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--title", default=None)
    args = ap.parse_args()
    if not args.input.exists():
        print(f"文件不存在: {args.input}", file=sys.stderr)
        return 2
    return generate(args.input, args.output, args.title)


if __name__ == "__main__":
    raise SystemExit(main())
