#!/usr/bin/env python3
"""补图送审前门禁（批次5起）：结构/marker唯一/文本包围盒越界与碰撞/答案数值泄漏。
用法：python3 scripts/lint_figures.py fig_batch5_a.py ...（在 scripts 目录或仓根均可）
只读，不改文件。FAIL 阻断送审，WARN 须人工确认。
"""
import importlib.util
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "scripts" else HERE


def est_text_bbox(x, y, s, fs, anchor="start"):
    w = 0.0
    for ch in s:
        if ord(ch) > 127 and ch not in "°′″−×÷±²³√πλΔηΦΩμ":
            w += 1.02 * fs
        elif ch in "WM°%＝":
            w += 0.72 * fs
        elif ch in ".,il1-− ":
            w += 0.36 * fs
        else:
            w += 0.58 * fs
    w *= 1.08
    x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
    return (x0, y - 0.88 * fs, x0 + w, y + 0.28 * fs)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def lint(qid, svg, global_ids, answer=None, prompt=""):
    fails, warns = [], []
    try:
        root = ET.fromstring(svg)
    except Exception as e:
        return [f"XML不可解析 {e}"], warns
    vb = root.attrib.get("viewBox", "")
    try:
        vx, vy, vw, vh = map(float, vb.split())
        assert vw > 0 and vh > 0
    except Exception:
        return ["viewBox缺失或不可解析"], warns
    if re.search(r"https?://(?!www\.w3\.org)", svg):
        fails.append("含外网引用")
    for bad in ("<script", "<image", "<foreignObject", "<use"):
        if bad in svg:
            fails.append("禁用标签 " + bad)
    local_ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for mid in local_ids:
        if mid in global_ids and global_ids[mid] != qid:
            fails.append(f"marker/id全局撞车 {mid} 与 {global_ids[mid]}")
        global_ids[mid] = qid
    for ref in re.findall(r"url\(#([^)]+)\)", svg):
        if ref not in local_ids:
            fails.append(f"悬空引用 url(#{ref})")
    texts = []
    for el in root.iter():
        for attr in ("fill", "stroke"):
            val = el.attrib.get(attr)
            if val and val not in ("currentColor", "none"):
                fails.append(f"非法颜色 {attr}={val}")
        if local(el.tag) == "text":
            s = "".join(el.itertext()).strip()
            try:
                x, y = float(el.attrib.get("x", 0)), float(el.attrib.get("y", 0))
                fs = float(re.sub(r"[^0-9.]", "", el.attrib.get("font-size", "14")) or 14)
            except ValueError:
                warns.append(f"文本坐标不可解析 '{s}'")
                continue
            if fs < 12:
                fails.append(f"字号{fs}<12 '{s}'")
            if "rotate" in el.attrib.get("transform", ""):
                continue  # 旋转文本包围盒另行人工核
            box = est_text_bbox(x, y, s, fs, el.attrib.get("text-anchor", "start"))
            texts.append((s, box))
            m = min(box[0] - vx, box[1] - vy, vx + vw - box[2], vy + vh - box[3])
            if m < 0:
                fails.append(f"文本越界 {m:.1f}px '{s}'")
            elif m < 6:
                warns.append(f"文本贴边 {m:.1f}px '{s}'")
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            (s1, a), (s2, b) = texts[i], texts[j]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 2 and oy > 2:
                warns.append(f"文本碰撞 '{s1}'/'{s2}' 重叠{ox:.0f}x{oy:.0f}")
    # 答案数值泄漏：答案为纯数值且未出现在题干中，却出现在图中文本
    if answer is not None:
        ans = str(answer).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?", ans) and ans not in prompt:
            for s, _ in texts:
                if re.search(r"(?<![\d.])" + re.escape(ans) + r"(?![\d.])", s):
                    warns.append(f"疑似答案数值泄漏 '{ans}' 在文本 '{s}'")
    return fails, warns


def main():
    paths = sys.argv[1:]
    if not paths:
        print("用法: lint_figures.py <fig_batchN_x.py> ...")
        return 2
    qpath = os.path.join(ROOT, "data", "questions.json")
    by_id = {}
    if os.path.exists(qpath):
        with open(qpath, encoding="utf-8") as fh:
            by_id = {q["id"]: q for q in json.load(fh)}
    global_ids = {}
    # 全库已有 marker id（排除本批题，避免自撞误报在 lint 内处理）
    batch_ids = set()
    mods = []
    for path in paths:
        spec = importlib.util.spec_from_file_location("lint_" + os.path.basename(path), path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mods.append(mod)
        batch_ids.update(mod.FIGURES)
    for qid, q in by_id.items():
        if qid in batch_ids:
            continue
        for mid in re.findall(r'\bid="([^"]+)"', q.get("figure") or ""):
            global_ids.setdefault(mid, qid)
    nfail = nwarn = n = 0
    for mod in mods:
        for qid, fn in mod.FIGURES.items():
            svg = fn() if callable(fn) else fn
            q = by_id.get(qid, {})
            fails, warns = lint(qid, svg, global_ids, q.get("answer"), q.get("prompt", ""))
            n += 1
            for f in fails:
                print(f"FAIL {qid} {f}")
                nfail += 1
            for w in warns:
                print(f"WARN {qid} {w}")
                nwarn += 1
    print(f"lint: {n}题 FAIL {nfail} WARN {nwarn}")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
