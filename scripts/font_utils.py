#!/usr/bin/env python3
"""跨平台字体自动探测（Windows / macOS / Linux）。

优先使用环境变量 LUJIAO_CN_FONT / LUJIAO_LATIN_FONT / LUJIAO_ITALIC_FONT，
其次按常见系统字体路径逐个探测；找不到时返回 None，由调用方回退到 Pillow 默认字体。
"""
from __future__ import annotations

import os
from pathlib import Path

CN_CANDIDATES = [
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
]
LATIN_CANDIDATES = [
    "C:/Windows/Fonts/cambria.ttc",
    "C:/Windows/Fonts/times.ttf",
    "/System/Library/Fonts/Times.ttc",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
]
ITALIC_CANDIDATES = [
    "C:/Windows/Fonts/timesi.ttf",
    "C:/Windows/Fonts/cambriai.ttf",
    "/System/Library/Fonts/Times Italic.ttc",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
]


def find_font(kind: str = "cn") -> str | None:
    """kind: cn | latin | italic；返回首个可用字体文件绝对路径。"""
    env = {"cn": "LUJIAO_CN_FONT", "latin": "LUJIAO_LATIN_FONT",
           "italic": "LUJIAO_ITALIC_FONT"}.get(kind)
    if env and os.environ.get(env) and Path(os.environ[env]).is_file():
        return os.environ[env]
    pools = {"cn": CN_CANDIDATES, "latin": LATIN_CANDIDATES,
             "italic": ITALIC_CANDIDATES}.get(kind, CN_CANDIDATES)
    for p in pools:
        if Path(p).is_file():
            return p
    return None
