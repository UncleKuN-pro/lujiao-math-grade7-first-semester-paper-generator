#!/usr/bin/env python3
"""七年级数学试卷答案数值复核助手。

用法:
    python verify_math.py <checks.py>      # 执行自定义断言脚本；全部通过则退出码 0
    python verify_math.py --demo           # 运行内置示例校验（勾股、等腰、坐标、一次函数）

命题者应把本卷关键计算写成断言脚本（如 check_q07.py），执行通过后再把答案写入教师卷。
本模块也可作为库导入，使用 assert_close / pythagorean / triangle_valid / linear_y 等辅助函数。
"""
from __future__ import annotations

import argparse
import math
import runpy
import sys
from pathlib import Path


def assert_close(actual: float, expected: float, tol: float = 1e-9, label: str = "") -> None:
    if abs(actual - expected) > tol:
        raise AssertionError(f"{label or '数值校验'}失败: 实际 {actual}，期望 {expected}")


def pythagorean(a: float, b: float) -> float:
    """已知两直角边，返回斜边。"""
    return math.hypot(a, b)


def leg_from_hypotenuse(c: float, a: float) -> float:
    """已知斜边 c 与一条直角边 a，返回另一条直角边。"""
    assert c > a > 0, "斜边必须大于直角边"
    return math.sqrt(c * c - a * a)


def triangle_valid(a: float, b: float, c: float) -> bool:
    return a > 0 and b > 0 and c > 0 and a + b > c and a + c > b and b + c > a


def isosceles_perimeters(a: float, b: float) -> list[float]:
    """等腰三角形已知两边 a、b，返回所有合法周长（含分类讨论与三边关系检验）。"""
    out = []
    for waist in (a, b):
        other = b if waist == a else a
        if triangle_valid(waist, waist, other):
            out.append(2 * waist + other)
    return sorted(set(out))


def linear_y(k: float, b: float, x: float) -> float:
    return k * x + b


def line_intersection(k1: float, b1: float, k2: float, b2: float) -> tuple[float, float]:
    assert k1 != k2, "两直线平行，无交点"
    x = (b2 - b1) / (k1 - k2)
    return x, linear_y(k1, b1, x)


def demo() -> None:
    assert_close(leg_from_hypotenuse(10, 6), 8, label="梯子 10/6→8")
    assert isosceles_perimeters(4, 9) == [22], "等腰 4、9 只能取 9 为腰"
    assert_close(math.hypot(9, 12), 15, label="圆柱展开 9-12-15")
    assert_close(linear_y(-2, 3, 1), 1, label="一次函数取值")
    assert line_intersection(-1, 6, 1, -2) == (4.0, 2.0)
    assert_close(abs(math.sqrt(3) - 2), 2 - math.sqrt(3), label="绝对值化简")
    m = [v for v in (2, -2) if v - 2 != 0 and v * v - 4 == 0]
    assert m == [-2], "y=(m-2)x+m²-4 为正比例函数仅 m=-2"
    print("[通过] 内置示例校验全部通过")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("checks", nargs="?", type=Path, help="断言脚本路径")
    ap.add_argument("--demo", action="store_true", help="运行内置示例校验")
    args = ap.parse_args()
    if args.demo:
        demo()
        return 0
    if not args.checks:
        ap.print_help()
        return 2
    if not args.checks.exists():
        print(f"文件不存在: {args.checks}")
        return 2
    runpy.run_path(str(args.checks))
    print(f"[通过] {args.checks.name} 全部断言通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
