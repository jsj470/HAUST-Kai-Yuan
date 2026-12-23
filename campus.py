#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""开元校区 2.0 单文件版的可逆拆包工具。仅使用 Python 3 标准库。"""
import argparse
import base64
from pathlib import Path
import re


BLOCK = re.compile(r"<(script|style)\b([^>]*)>(.*?)</\1>", re.S)
PAYLOAD = re.compile(r"[A-Za-z0-9+/]{1300,}={0,2}")
REF = re.compile(rb"/\*@ky:(text|base64):([\w./-]+)\*/")
CSS = ("main", "search", "weather", "panorama", "touch", "flight")
SCRIPTS = ("panoramas.json", "viewer.js", "assets.js", "game.js", "third-party.txt")


def split(html, root):
    original = html.read_bytes()
    text = original.decode("utf-8")
    if REF.search(original):
        raise ValueError("输入已经包含拆包标记")
    parts = {}

    def save(name, content, kind="text"):
        if name in parts:
            raise ValueError("重复的部件名称 " + name)
        parts[name] = content.encode("utf-8") if kind == "text" else content
        return "/*@ky:" + kind + ":" + name + "*/"

    # 先取出图片、导航数据、几何数据及音轨，保留 data URI 前缀和引号。
    seen = {}
    models = iter(("huatuo", "walker-light", "walker-pose-1",
                   "walker-pose-2", "walker-mesh"))
    panoramas = text.index('<script id="kyData"')
    textures = text.index("window.assets={")
    game = text.index("var Fv=Object.defineProperty")

    def extract(match):
        value = match.group()
        if value in seen:
            return seen[value]
        raw = base64.b64decode(value, validate=True)
        if base64.b64encode(raw).decode("ascii") != value:
            raise ValueError("发现非标准 Base64 编码，无法保证字节一致")
        pos = match.start()
        if pos < textures:
            folder = "preview" if pos < panoramas else "panorama"
            name = "%s/%02d" % (folder, len(seen) + 1)
        elif pos < game:
            key = re.search(r'"(\w+)":"(?:data:image/\w+;base64,)?$', text[pos-96:pos])
            name = "textures/" + key[1]
        elif raw.startswith(b"ID3"):
            name = "audio/dance"
        else:
            name = "models/" + next(models)
        ext = {b"RIFF": "webp", b"\x89PNG": "png", b"\xff\xd8\xff\xe0": "jpg"}
        suffix = "mp3" if raw.startswith(b"ID3") else ext.get(raw[:4], "bin")
        if raw.startswith(b"\xff\xd8"):
            suffix = "jpg"
        token = save("assets/" + name + "." + suffix, raw, "base64")
        seen[value] = token
        return token

    text = PAYLOAD.sub(extract, text)

    def separate_game(js):
        def cut(source, name, start, end):
            left = source.index(start)
            right = source.index(end, left)
            return source[:left] + save(name, source[left:right]) + source[right:]

        js = cut(js, "vendor/three.bundle.js", "var Fv=Object.defineProperty", "const courtProbes=")
        js = cut(js, "data/campus.js", "var N1={boundary:", "var V = n =>")
        js = cut(js, "data/lettering.js", "const campusScript=", "\n")
        js = cut(js, "walker.js", "// 奶蛙", "aR().catch(Rv)")
        sections = [
            ("layout", "// 乾园餐厅。"),
            ("signs", "const qLetterForms="),
            ("posters", "// Dry print stock"),
            ("materials", "// 玻璃、金属"),
            ("vehicles", "// 乾园餐厅外的停车区"),
            ("hall", "function qHall("),
            ("stairs", "// 西北门露天梯"),
            ("square", "function qSquare("),
        ]
        for i, (name, start) in enumerate(sections):
            end = sections[i + 1][1] if i + 1 < len(sections) else "var zr = ["
            js = cut(js, "qianyuan/" + name + ".js", start, end)
        return js

    styles = iter(CSS)
    scripts = iter(SCRIPTS)

    def separate_block(m):
        name = "css/" + next(styles) + ".css" if m[1] == "style" else next(scripts)
        body = separate_game(m[3]) if name == "game.js" else m[3]
        return m[0][:m.start(3)-m.start()] + save(name, body) + "</" + m[1] + ">"

    save("template.html", BLOCK.sub(separate_block, text))
    root.mkdir(parents=True, exist_ok=False)
    for name, data in parts.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if render(root) != original:
        raise ValueError("回读结果与输入不同，请保留原文件")
    print("已生成 %d 个部件，回读结果与原文件逐字节一致。" % len(parts))


def render(root):
    root = root.resolve()

    def read(name, stack=()):
        path = (root / name).resolve(strict=True)
        path.relative_to(root)  # 禁止引用目录外部的文件。
        if path in stack:
            raise ValueError("循环引用 " + name)

        def replace(match):
            target = match[2].decode("ascii")
            if match[1] == b"base64":
                binary = (root / target).resolve(strict=True)
                binary.relative_to(root)
                return base64.b64encode(binary.read_bytes())
            return read(target, stack + (path,))

        return REF.sub(replace, path.read_bytes())

    return read("template.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["split", "build"])
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "split":
            split(args.source, args.destination)
        else:
            data = render(args.source)
            with args.destination.open("xb") as file:
                file.write(data)
            print("已生成 %s，%d 字节。" % (args.destination.name, len(data)))
    except (ValueError, OSError, StopIteration, AttributeError, TypeError) as exc:
        parser.error(str(exc) or "输入的 HTML 结构与此版本不匹配")


if __name__ == "__main__":
    main()
