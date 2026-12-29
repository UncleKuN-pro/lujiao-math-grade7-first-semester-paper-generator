#!/usr/bin/env python3
"""用 Python 标准库解析带 ToUnicode CMap 的 PDF 文本层（无需第三方库）。

关键点：
1. 页面可包含多个子集字体，必须按 Tf 指令动态切换对应 CMap；
2. CMap 流通常是 FlateDecode 压缩的，需先解压；
3. CID 字体用 4 位十六进制码，简单字体用 2 位，需自动识别；
4. 按 Td/TD/T*/Tm 指令插入换行以保留版面顺序。
"""
import re
import sys
import zlib
from pathlib import Path

src = Path(sys.argv[1])
out = Path(sys.argv[2])
data = src.read_bytes()

objs = {}
for m in re.finditer(rb"(?m)^(\d+)\s+(\d+)\s+obj\b(.*?)\bendobj", data, re.S):
    objs[int(m.group(1))] = m.group(3)
print(f"objects: {len(objs)}", file=sys.stderr)


def stream_of(body: bytes) -> bytes | None:
    m = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.S)
    if not m:
        return None
    raw = m.group(1)
    if b"/FlateDecode" in body.split(b"stream", 1)[0]:
        try:
            return zlib.decompress(raw)
        except zlib.error:
            return raw
    return raw


def parse_cmap(txt: bytes) -> dict[int, str]:
    cmap = {}
    for m in re.finditer(rb"beginbfchar(.*?)endbfchar", txt, re.S):
        for pair in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            cid = int(pair.group(1), 16)
            try:
                cmap[cid] = bytes.fromhex(pair.group(2).decode()).decode("utf-16-be", "ignore")
            except (ValueError, TypeError):
                pass
    for m in re.finditer(rb"beginbfrange(.*?)endbfrange", txt, re.S):
        body = m.group(1)
        for r in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", body):
            lo, hi, base = int(r.group(1), 16), int(r.group(2), 16), int(r.group(3), 16)
            for i in range(lo, min(hi, lo + 65535) + 1):
                cmap[i] = chr(base + i - lo)
        # 数组形式 <lo> <hi> [<dst1><dst2>...]
        for r in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*\[(.*?)\]", body, re.S):
            lo, hi = int(r.group(1), 16), int(r.group(2), 16)
            dsts = re.findall(rb"<([0-9A-Fa-f]+)>", r.group(3))
            for j, d in enumerate(dsts):
                if lo + j <= hi:
                    cmap[lo + j] = bytes.fromhex(d.decode()).decode("utf-16-be", "ignore")
    return cmap


# 字体对象 -> CMap 内容
font_to_cmap = {}
for num, body in objs.items():
    m = re.search(rb"/ToUnicode\s+(\d+)\s+\d+\s+R", body)
    if m:
        font_to_cmap[num] = int(m.group(1))

cmaps = {}
for cid_obj in set(font_to_cmap.values()):
    body = objs.get(cid_obj)
    if not body:
        continue
    txt = stream_of(body)
    if txt and (b"beginbfchar" in txt or b"beginbfrange" in txt):
        cmaps[cid_obj] = parse_cmap(txt)
print(f"cmaps: {len(cmaps)}, fonts with ToUnicode: {len(font_to_cmap)}", file=sys.stderr)


def page_fonts(body: bytes) -> dict[str, dict[int, str]]:
    result = {}
    m = re.search(rb"/Font\s*<<(.*?)>>", body, re.S)
    if not m:
        return result
    for fm in re.finditer(rb"/([A-Za-z0-9_.]+)\s+(\d+)\s+\d+\s+R", m.group(1)):
        name = fm.group(1).decode()
        fobj = int(fm.group(2))
        cmap_id = font_to_cmap.get(fobj)
        if cmap_id and cmap_id in cmaps:
            result[name] = cmaps[cmap_id]
        else:
            result[name] = {}
    return result


TOKEN_RE = re.compile(
    rb"(/(?P<font>[A-Za-z0-9_.]+)\s+(?P<size>-?[\d.]+)\s+Tf)"
    rb"|(?P<array>\[.*?\]\s*TJ)"
    rb"|(?P<hex><[0-9A-Fa-f\s]+>\s*Tj)"
    rb"|(?P<newline>\bTd\b|\bTD\b|\bTm\b|\bT\*\b|\bET\b)",
    re.S,
)


def decode_hex(h: bytes, cmap: dict[int, str]) -> str:
    h = re.sub(rb"\s+", b"", h[1:-1])
    if not cmap:
        return ""
    keys = cmap.keys()
    # CID 字体：4 位一组；简单字体：2 位一组
    if any(k > 255 for k in keys):
        step = 4
    else:
        step = 2
    out = []
    for i in range(0, len(h) - step + 1, step):
        try:
            cid = int(h[i:i + step], 16)
        except ValueError:
            continue
        out.append(cmap.get(cid, ""))
    return "".join(out)


def decode_content(content: bytes, fonts: dict[str, dict[int, str]]) -> str:
    current: dict[int, str] = {}
    pieces = []
    for m in TOKEN_RE.finditer(content):
        if m.group("font"):
            current = fonts.get(m.group("font").decode(), {})
        elif m.group("newline"):
            pieces.append("\n")
        elif m.group("array"):
            for hm in re.finditer(rb"<[0-9A-Fa-f\s]+>", m.group("array")):
                pieces.append(decode_hex(hm.group(0), current))
        elif m.group("hex"):
            pieces.append(decode_hex(m.group("hex").split(b"Tj")[0], current))
    text = "".join(pieces)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


pages = []
for num, body in objs.items():
    if b"/Type/Page" in body and b"/Type/Pages" not in body:
        pages.append((num, body))
print(f"pages: {len(pages)}", file=sys.stderr)

results = []
for idx, (num, body) in enumerate(sorted(pages), 1):
    fonts = page_fonts(body)
    cm = re.search(rb"/Contents\s+(\d+)\s+\d+\s+R", body)
    text = ""
    if cm:
        content_obj = objs.get(int(cm.group(1)))
        if content_obj:
            content = stream_of(content_obj)
            if content:
                text = decode_content(content, fonts)
    results.append(f"===== PAGE {idx} (obj {num}) =====\n{text}\n")

out.write_text("\n".join(results), encoding="utf-8")
print(f"written: {out} ({out.stat().st_size} bytes)", file=sys.stderr)
