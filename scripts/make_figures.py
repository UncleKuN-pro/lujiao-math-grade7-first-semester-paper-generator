#!/usr/bin/env python3
"""用 Pillow 绘制鲁教版（五四制）七年级上册数学试卷配图（黑白印刷风格）。

用法: python make_figures.py [输出目录]
默认输出到脚本同级的 figures/；传入输出目录时直接写到该目录。
命题时需按新题数据修改各 fig_* 函数中的坐标/角度/标注，并逐张目视核验。
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from font_utils import find_font

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else (Path(__file__).parent / "figures")
OUT.mkdir(parents=True, exist_ok=True)
FONT_PATH = find_font("cn")
FONT_LATIN = find_font("latin") or FONT_PATH
FONT_ITALIC = find_font("italic") or FONT_LATIN
S = 2  # 高分辨率系数


def font(size: int, latin: bool = False, italic: bool = False):
    p = FONT_ITALIC if italic else (FONT_LATIN if latin else FONT_PATH)
    if p:
        return ImageFont.truetype(p, int(size * S))
    return ImageFont.load_default()


def new(w: int, h: int):
    im = Image.new("RGB", (w * S, h * S), "white")
    return im, ImageDraw.Draw(im)


def pt(draw, x, y, r=3.5, fill="black"):
    x, y = x * S, y * S
    draw.ellipse([x - r * S, y - r * S, x + r * S, y + r * S], fill=fill)


def line(draw, p1, p2, width=2, fill="black", dash=None):
    a = (p1[0] * S, p1[1] * S)
    b = (p2[0] * S, p2[1] * S)
    if dash is None:
        draw.line([a, b], fill=fill, width=int(width * S))
    else:
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L == 0:
            return
        ux, uy = dx / L, dy / L
        pos = 0.0
        while pos < L:
            e = min(pos + dash[0] * S, L)
            draw.line([(a[0] + ux * pos, a[1] + uy * pos),
                       (a[0] + ux * e, a[1] + uy * e)], fill=fill, width=int(width * S))
            pos += (dash[0] + dash[1]) * S


def text(draw, x, y, s, size=15, anchor="la", fill="black", latin=False, italic=False):
    draw.text((x * S, y * S), s, font=font(size, latin, italic), fill=fill, anchor=anchor)


def right_angle(draw, o, u, v, size=11):
    """在顶点 o 处，沿单位方向 u、v 画直角符号。"""
    p1 = (o[0] + u[0] * size, o[1] + u[1] * size)
    p2 = (p1[0] + v[0] * size, p1[1] + v[1] * size)
    p3 = (o[0] + v[0] * size, o[1] + v[1] * size)
    line(draw, p1, p2, 1.2)
    line(draw, p2, p3, 1.2)


def arrow(draw, p1, p2, width=1.8):
    line(draw, p1, p2, width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for delta in (2.6, -2.6):
        a = ang + math.pi + delta
        q = (p2[0] + 9 * math.cos(a), p2[1] + 9 * math.sin(a))
        line(draw, p2, q, width)


def save(im, name):
    im.save(OUT / name, dpi=(200, 200))
    print("saved", name)


# ---------- 第7题：Rt△ABC，AB 的垂直平分线交 BC 于 D ----------
def fig_q07():
    im, d = new(360, 210)
    C = (270, 165)
    A = (270, 40)
    B = (70, 165)
    # D 在 BC 上，使 AD = BD；AC=3, AD=√13 → CD=2, BD=√13
    scale = 125.0 / 3.0  # AC=3 对应 125 像素
    D = (270 - 2 * scale, 165)
    B = (D[0] - math.sqrt(13) * scale, 165)
    line(d, A, B, 1.8)
    line(d, A, C, 1.8)
    line(d, B, C, 1.8)
    line(d, A, D, 1.6)
    # AB 中垂线（过 AB 中点且垂直 AB，经过 D）
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy)
    perp = (-dy / L, dx / L)
    line(d, (M[0] - perp[0] * 42, M[1] - perp[1] * 42),
         (M[0] + perp[0] * 42, M[1] + perp[1] * 42), 1.2, dash=(5, 4))
    u = (dx / L, dy / L)
    right_angle(d, M, u, perp, 9)
    right_angle(d, C, (-1, 0), (0, -1), 10)
    for p in (A, B, C, D):
        pt(d, *p)
    text(d, A[0] + 6, A[1] - 8, "A", 14)
    text(d, B[0] - 18, B[1] - 8, "B", 14)
    text(d, C[0] + 8, C[1] - 8, "C", 14)
    text(d, D[0] - 6, D[1] + 10, "D", 14)
    text(d, 285, 100, "3", 13)
    text(d, 180, 95, "√13", 13)
    save(im, "fig_q07.png")


# ---------- 第10题：路程—时间图象 ----------
def fig_q10():
    im, d = new(410, 255)
    O = (65, 210)
    X = (365, 210)
    Y = (65, 25)
    arrow(d, O, X)
    arrow(d, O, Y)
    # t: 0..20 → 65..325 ; s: 0..2400 → 210..50
    def P(t, s):
        return (65 + t * 13, 210 - s * (160 / 2400))
    A = P(20, 2400)
    B = P(6, 0)
    C = P(14, 2400)
    line(d, O, A, 2.0)
    line(d, B, C, 2.0)
    line(d, P(0, 2400), A, 1, dash=(4, 4))
    line(d, P(20, 0), A, 1, dash=(4, 4))
    line(d, C, P(14, 0), 1, dash=(4, 4))
    pt(d, *A, 3); pt(d, *B, 3); pt(d, *C, 3)
    text(d, O[0] - 14, O[1] + 6, "O", 13, latin=True)
    text(d, A[0] + 6, A[1] - 16, "A", 13, latin=True)
    text(d, B[0], B[1] - 20, "B", 13, anchor="ma", latin=True)
    text(d, C[0], C[1] - 20, "C", 13, anchor="ma", latin=True)
    text(d, X[0] + 6, X[1] + 8, "t/min", 12, latin=True)
    text(d, Y[0] + 7, Y[1] - 12, "s/m", 12, latin=True)
    text(d, 12, P(0, 2400)[1] - 8, "2400", 12, latin=True)
    text(d, P(6, 0)[0], 220, "6", 12, anchor="ma", latin=True)
    text(d, P(14, 0)[0], 220, "14", 12, anchor="ma", latin=True)
    text(d, P(20, 0)[0], 220, "20", 12, anchor="ma", latin=True)
    text(d, 112, 148, "哥哥", 13)
    text(d, 265, 112, "妹妹", 13)
    save(im, "fig_q10.png")


# ---------- 第13题：AB 中垂线交 BC 于 D ----------
def fig_q13():
    im, d = new(310, 200)
    by = 165
    B = (45, by)
    C = (255, by)
    # 按 ∠B=40°, ∠C=70° 精确构造：BC 水平，A 由两射线交点确定
    b = math.radians(40)
    c = math.radians(70)
    ax = (C[0] * math.tan(c) + B[0] * math.tan(b)) / (math.tan(b) + math.tan(c))
    A = (ax, by - (ax - B[0]) * math.tan(b))
    # D 在 BC 上且 DA=DB：设 D=(x,by), (x-Bx)^2 = (x-Ax)^2+(by-Ay)^2
    Dx = (A[0] ** 2 - B[0] ** 2 + (by - A[1]) ** 2) / (2 * (A[0] - B[0]))
    D = (Dx, by)
    line(d, A, B, 1.8)
    line(d, A, C, 1.8)
    line(d, B, C, 1.8)
    line(d, A, D, 1.5)
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    dx, dy = B[0] - A[0], B[1] - A[1]
    L2 = math.hypot(dx, dy)
    perp = (-dy / L2, dx / L2)
    line(d, (M[0] - perp[0] * 30, M[1] - perp[1] * 30),
         (M[0] + perp[0] * 30, M[1] + perp[1] * 30), 1.1, dash=(5, 4))
    right_angle(d, M, (dx / L2, dy / L2), perp, 8)
    for p in (A, B, C, D):
        pt(d, *p)
    text(d, A[0] - 5, A[1] - 18, "A", 14, latin=True)
    text(d, B[0] - 16, B[1] - 8, "B", 14, latin=True)
    text(d, C[0] + 6, C[1] - 8, "C", 14, latin=True)
    text(d, D[0] - 5, D[1] + 10, "D", 14, latin=True)
    text(d, B[0] + 30, B[1] - 15, "40°", 12)
    text(d, C[0] - 44, C[1] - 22, "70°", 12)
    save(im, "fig_q13.png")


# ---------- 第15题：圆柱 ----------
def fig_q15():
    im, d = new(260, 230)
    cx, top, bot, rx, ry = 130, 60, 180, 58, 16
    # 侧面
    line(d, (cx - rx, top), (cx - rx, bot), 1.8)
    line(d, (cx + rx, top), (cx + rx, bot), 1.8)
    # 上椭圆（完整）
    d.ellipse([(cx - rx) * S, (top - ry) * S, (cx + rx) * S, (top + ry) * S], outline="black", width=2 * S)
    # 下椭圆前半实线、后半虚线
    d.arc([(cx - rx) * S, (bot - ry) * S, (cx + rx) * S, (bot + ry) * S], 0, 180, fill="black", width=2 * S)
    d.arc([(cx - rx) * S, (bot - ry) * S, (cx + rx) * S, (bot + ry) * S], 180, 360, fill="black", width=2 * S)
    A = (cx - rx, bot)
    B = (cx + rx, top)
    pt(d, *A, 3); pt(d, *B, 3)
    text(d, A[0] - 18, A[1] + 8, "A", 14)
    text(d, B[0] + 8, B[1] - 12, "B", 14)
    text(d, cx + rx + 12, 115, "高 12 cm", 12)
    text(d, 20, 205, "底面周长 18 cm", 12)
    save(im, "fig_q15.png")


# ---------- 第18题：尺规作图已知条件 ----------
def fig_q18():
    im, d = new(360, 160)
    O = (60, 110)
    # 角 α = 50°
    ang = math.radians(50)
    line(d, O, (230, 110), 1.8)
    line(d, O, (O[0] + 170 * math.cos(ang), O[1] - 170 * math.sin(ang)), 1.8)
    d.arc([(O[0] - 30) * S, (O[1] - 30) * S, (O[0] + 30) * S, (O[1] + 30) * S],
          310, 360, fill="black", width=2 * S)
    text(d, O[0] + 33, O[1] - 22, "α", 14)
    text(d, 25, 130, "已知：∠α", 13)
    # 线段 a
    line(d, (250, 105), (335, 105), 2.0)
    pt(d, 250, 105, 2.5); pt(d, 335, 105, 2.5)
    text(d, 285, 82, "a", 14)
    text(d, 250, 130, "线段 a", 13)
    save(im, "fig_q18.png")


# ---------- 第19题：B、E、C、F 共线，AC∥DF ----------
def fig_q19():
    im, d = new(420, 210)
    y = 105
    B, E, C, F = (35, y), (120, y), (235, y), (320, y)
    A = (145, 30)
    Dp = (210, 180)
    line(d, (20, y), (400, y), 1.6)
    for p, q in [(A, B), (A, C), (Dp, E), (Dp, F)]:
        line(d, p, q, 1.8)
    # 在 AC 与 DE 上各画一个平行箭头记号
    def mark_arrow(p1, p2, frac=0.55):
        x = p1[0] + (p2[0] - p1[0]) * frac
        yy = p1[1] + (p2[1] - p1[1]) * frac
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        for sgn in (-1, 1):
            a = ang + sgn * 0.45
            line(d, (x, yy), (x - 9 * math.cos(a), yy - 9 * math.sin(a)), 1.2)
    mark_arrow(A, C)
    mark_arrow(Dp, E)
    for p, lab, off in [(A, "A", (-6, -16)), (B, "B", (-8, -18)), (C, "C", (2, -18)),
                        (F, "F", (4, -18)), (E, "E", (-5, 8)), (Dp, "D", (6, 0))]:
        pt(d, *p, 2.8)
        text(d, p[0] + off[0], p[1] + off[1], lab, 13)
    save(im, "fig_q19.png")


# ---------- 第21题：梯子 ----------
def fig_q21():
    im, d = new(280, 220)
    O = (55, 195)
    line(d, O, (55, 20), 2.4)      # 墙
    line(d, (20, 195), (250, 195), 2.0)  # 地面
    # AB=10, OB=6 → AO=8，比例 16 px/m
    k = 16
    A = (55, 195 - 8 * k)
    B = (55 + 6 * k, 195)
    line(d, A, B, 2.6)
    right_angle(d, O, (1, 0), (0, -1), 10)
    for p in (O, A, B):
        pt(d, *p, 2.8)
    text(d, O[0] - 14, O[1] + 8, "O", 13)
    text(d, A[0] - 16, A[1] - 13, "A", 13)
    text(d, B[0] + 6, B[1] + 5, "B", 13)
    text(d, 128, 108, "10 m", 13)
    text(d, 98, 202, "6 m", 13)
    save(im, "fig_q21.png")


# ---------- 第22题：坐标系与 △ABC ----------
def fig_q22():
    im, d = new(300, 300)
    O = (150, 150)
    step = 24
    for k in range(-5, 6):
        x = O[0] + k * step
        y = O[1] - k * step
        line(d, (x, 25), (x, 275), 0.6, "#cccccc", dash=(3, 3))
        line(d, (25, y), (275, y), 0.6, "#cccccc", dash=(3, 3))
    arrow(d, (25, O[1]), (285, O[1]), 1.5)
    arrow(d, (O[0], 275), (O[0], 15), 1.5)
    def P(x, y):
        return (O[0] + x * step, O[1] - y * step)
    A, B, C = P(-4, 3), P(-1, 3), P(-2, 1)
    line(d, A, B, 1.8); line(d, B, C, 1.8); line(d, C, A, 1.8)
    for p in (A, B, C):
        pt(d, *p, 3)
    text(d, A[0] - 18, A[1] - 16, "A", 13)
    text(d, B[0] + 5, B[1] - 16, "B", 13)
    text(d, C[0] - 16, C[1] + 4, "C", 13)
    text(d, O[0] + 4, O[1] + 4, "O", 12)
    text(d, 282, O[1] + 4, "x", 12)
    text(d, O[0] + 5, 18, "y", 12)
    for k in range(-5, 6):
        if k != 0:
            text(d, O[0] + k * step, O[1] + 5, str(k), 9)
            text(d, O[0] - 12, O[1] - k * step, str(k), 9)
    save(im, "fig_q22.png")


# ---------- 第24题：一次函数与几何综合 ----------
def fig_q24():
    im, d = new(360, 260)
    O = (100, 210)
    step = 24
    arrow(d, (30, O[1]), (340, O[1]), 1.6)
    arrow(d, (O[0], 240), (O[0], 20), 1.6)
    def P(x, y):
        return (O[0] + x * step, O[1] - y * step)
    A, B, C, D = P(6, 0), P(0, 6), P(2, 0), P(4, 2)
    # l1: y=-x+6 从 (0,6) 到 (8,-2)；l2: y=x-2 从 (-1,-3) 到 (8,6)
    line(d, P(-1, 7), P(9, -3), 1.8)
    line(d, P(-2, -4), P(9, 7), 1.8)
    line(d, A, D, 1.8)
    line(d, C, D, 1.8)
    for p in (A, B, C, D, O):
        pt(d, *p, 2.8)
    text(d, A[0] + 5, A[1] + 6, "A", 12, latin=True)
    text(d, B[0] - 14, B[1] - 4, "B", 12, latin=True)
    text(d, C[0] - 4, C[1] + 8, "C", 12, latin=True)
    text(d, D[0] + 10, D[1] - 8, "D", 12, latin=True)
    text(d, O[0] - 13, O[1] + 6, "O", 12, latin=True)
    text(d, 52, 42, "l₁", 14, latin=True, italic=True)
    text(d, 272, 85, "l₂", 14, latin=True, italic=True)
    text(d, 336, O[1] + 5, "x", 12, latin=True)
    text(d, O[0] + 5, 24, "y", 12, latin=True)
    save(im, "fig_q24.png")


# ---------- 第25题：一线三等角（同侧 / 异侧） ----------
def fig_q25a():
    im, d = new(360, 220)
    l_y = 160
    line(d, (20, l_y), (340, l_y), 1.8)
    C = (180, l_y)
    D = (80, l_y)
    E = (270, l_y)
    A = (80, 45)
    B = (270, 95)
    # 按 AC=BC, ∠ACB=90° 校验：取 u=-100, v=115 → A=(80,45), B=(295,45)? 用旋转公式
    # 设 C=(180,160)，A=(80,45) → 向量 CA=(-100,-115)
    # 旋转 -90° 得 CB=(-115,100) 或 +90° 得 (115,-100)
    # 取 CB=(115,-100) → B=(295,60)，但 BE 垂足 E 应在 x=295
    A = (80, 45)
    B = (295, 60)
    D = (80, l_y)
    E = (295, l_y)
    line(d, A, D, 1.8)
    line(d, B, E, 1.8)
    line(d, A, C, 2.0)
    line(d, B, C, 2.0)
    right_angle(d, D, (1, 0), (0, -1), 9)
    right_angle(d, E, (-1, 0), (0, -1), 9)
    # ∠ACB 直角标记
    u = ((A[0] - C[0]) / math.hypot(A[0] - C[0], A[1] - C[1]),
         (A[1] - C[1]) / math.hypot(A[0] - C[0], A[1] - C[1]))
    v = ((B[0] - C[0]) / math.hypot(B[0] - C[0], B[1] - C[1]),
         (B[1] - C[1]) / math.hypot(B[0] - C[0], B[1] - C[1]))
    right_angle(d, C, u, v, 10)
    for p, lab, off in [(A, "A", (-12, -10)), (B, "B", (6, -10)), (C, "C", (-4, 8)),
                        (D, "D", (-4, 8)), (E, "E", (-2, 8))]:
        pt(d, *p, 2.8)
        text(d, p[0] + off[0], p[1] + off[1], lab, 13, latin=True)
    text(d, 320, l_y - 6, "l", 15, latin=True, italic=True)
    save(im, "fig_q25a.png")


def fig_q25b():
    im, d = new(360, 270)
    l_y = 130
    line(d, (20, l_y), (340, l_y), 1.8)
    C = (140, l_y)
    # A 在上方，B 在下方，且 A、B 在 C 同侧（x 均 > C）
    # 取 CA=(100,-70)，旋转 +90° 得 CB=(70,100)
    A = (240, 60)
    B = (210, 230)
    D = (240, l_y)
    E = (210, l_y)
    line(d, A, D, 1.8)
    line(d, B, E, 1.8)
    line(d, A, C, 2.0)
    line(d, B, C, 2.0)
    right_angle(d, D, (-1, 0), (0, -1), 9)
    right_angle(d, E, (1, 0), (0, 1), 9)
    u = ((A[0] - C[0]) / math.hypot(A[0] - C[0], A[1] - C[1]),
         (A[1] - C[1]) / math.hypot(A[0] - C[0], A[1] - C[1]))
    v = ((B[0] - C[0]) / math.hypot(B[0] - C[0], B[1] - C[1]),
         (B[1] - C[1]) / math.hypot(B[0] - C[0], B[1] - C[1]))
    right_angle(d, C, u, v, 10)
    for p, lab, off in [(A, "A", (5, -12)), (B, "B", (6, 0)), (C, "C", (-14, 6)),
                        (D, "D", (-2, 8)), (E, "E", (-6, -20))]:
        pt(d, *p, 2.8)
        text(d, p[0] + off[0], p[1] + off[1], lab, 13, latin=True)
    text(d, 320, l_y - 6, "l", 15, latin=True, italic=True)
    save(im, "fig_q25b.png")


if __name__ == "__main__":
    fig_q07(); fig_q10(); fig_q13(); fig_q15(); fig_q18()
    fig_q19(); fig_q21(); fig_q22(); fig_q24(); fig_q25a(); fig_q25b()
