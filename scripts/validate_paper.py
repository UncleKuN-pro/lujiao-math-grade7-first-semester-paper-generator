#!/usr/bin/env python3
"""校验试卷 Markdown 的分值、题量、栏目与草稿标记，支持自定义规格。

用法:
    python validate_paper.py <学生卷.md> [教师卷.md ...] \
        [--total 100] [--duration 90] [--questions 23] [--loose]

退出码: 0 = 全部通过; 1 = 存在错误。

- --total / --duration：期望总分与时长；默认 100 / 90。
- --questions：期望题数；不传则只检查题号从 1 连续。
- --loose：跳过题号连续性检查（用于历年原题卷保留原卷结构）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTION_RE = re.compile(r"^###\s*([一二三四五六七八九十]+)、[^\n]*?共\s*(\d+(?:\.\d+)?)\s*分")
QUESTION_RE = re.compile(r"^\s*(\d{1,2})\s*[．.、]\s*[（(]\s*(\d+(?:\.\d+)?)\s*分\s*[）)]")
TEACHER_MARKERS = ["参考答案", "评分标准", "命题说明"]
STUDENT_FORBIDDEN = ["参考答案", "评分标准", "【解析】"]
DRAFT_MARKERS = ["TODO", "【情境导入", "待补充", "此处省略", "（略）", "……"]


def check_file(path: Path, is_teacher: bool, total: int, duration: int,
               questions: int | None, loose: bool) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")

    if f"{total} 分" not in text and f"{total}分" not in text:
        errors.append(f"缺少满分 {total} 分标识")
    if f"{duration} 分钟" not in text and f"{duration}分钟" not in text:
        errors.append(f"缺少考试时间 {duration} 分钟标识")

    sections: dict[str, int] = {}
    surface_sections: dict[str, int] = {}
    for line in text.splitlines():
        m = SECTION_RE.match(line)
        if m:
            if "书写" in line or "卷面" in line:
                surface_sections[m.group(1)] = float(m.group(2))
            else:
                sections[m.group(1)] = float(m.group(2))

    if not sections and not surface_sections:
        errors.append("未识别到形如 '### 一、…共 X 分' 的部分标题")
    section_total = sum(sections.values()) + sum(surface_sections.values())
    surface_total = sum(surface_sections.values())
    if section_total != total:
        errors.append(f"各部分分值合计 {section_total}，应为 {total}")

    questions_found: dict[int, int] = {}
    for line in text.splitlines():
        m = QUESTION_RE.match(line)
        if m:
            num, score = int(m.group(1)), float(m.group(2))
            if num in questions_found:
                errors.append(f"题号 {num} 重复出现")
            questions_found[num] = score

    nums = sorted(questions_found)
    if not nums:
        errors.append("未识别到形如 '1．（X分）' 的题目行")
    else:
        if not loose and nums != list(range(1, max(nums) + 1)):
            missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
            errors.append(f"题号应从 1 连续；缺少 {missing or '无'}")
        if questions is not None and len(nums) != questions:
            errors.append(f"题数应为 {questions}，实际 {len(nums)}")
        q_total = sum(questions_found.values())
        # 书写/卷面分不设题号：逐题合计 + 书写分 应等于总分
        expected_q_total = total - surface_total
        if q_total != expected_q_total:
            errors.append(f"逐题分值合计 {q_total}，应为 {expected_q_total}（总分 {total} 减书写分 {surface_total:g}）")
        if q_total != section_total - surface_total:
            errors.append(f"逐题合计 {q_total} 与部分合计（不含书写分）{section_total - surface_total} 不一致")

    if is_teacher:
        for marker in TEACHER_MARKERS:
            if marker not in text:
                errors.append(f"教师卷缺少“{marker}”栏目")
    else:
        for marker in STUDENT_FORBIDDEN:
            if marker in text:
                errors.append(f"学生卷不应出现“{marker}”")

    for marker in DRAFT_MARKERS:
        if marker in text:
            errors.append(f"疑似未完成草稿，发现标记“{marker}”")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--total", type=int, default=100)
    ap.add_argument("--duration", type=int, default=90)
    ap.add_argument("--questions", type=int, default=None)
    ap.add_argument("--loose", action="store_true")
    args = ap.parse_args()

    failed = False
    for path in args.files:
        if not path.exists():
            print(f"[错误] 文件不存在: {path}")
            failed = True
            continue
        is_teacher = "教师" in path.name or "答案" in path.name
        errors = check_file(path, is_teacher, args.total, args.duration,
                            args.questions, args.loose)
        if errors:
            failed = True
            print(f"[不通过] {path.name}")
            for e in errors:
                print(f"   - {e}")
        else:
            print(f"[通过] {path.name}：分值合计 {args.total} 分，栏目完整")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
