#!/usr/bin/env python3
"""对数底数写法：题面文字不得出现 `log_(…)` 这种原始下标写法。

题库里对数统一用 Unicode 下标写底数（log₂x、log₁₀1000、log₄(1/16)），只有字母底数沿用 log_a。
`log_(1/2) x` 这种写法在网站上会原样显示成下划线加括号，学生看到的是错的符号
（见 cnm_h047_q2 的纠错反馈）。本测试扫描题库源数据、分学科文件和批次文件的所有文字字段。
verify 是 Python 表达式，不在检查范围内。
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = re.compile(r"log_\(")
TEXT_FIELDS = ("prompt", "answer", "explanation")


def texts(q):
    for f in TEXT_FIELDS:
        v = q.get(f)
        if isinstance(v, str):
            yield f, v
    for ch in q.get("choices") or []:
        if isinstance(ch, dict) and isinstance(ch.get("text"), str):
            yield "choices." + str(ch.get("key")), ch["text"]


def main():
    files = [os.path.join(ROOT, "data", "questions.json")]
    files += sorted(glob.glob(os.path.join(ROOT, "data", "questions", "*.json")))
    files += sorted(glob.glob(os.path.join(ROOT, "data", "_qbatches", "*.json")))
    bad = []
    for path in files:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            continue
        for q in data:
            if not isinstance(q, dict):
                continue
            for field, text in texts(q):
                if BAD.search(text):
                    bad.append(f"{os.path.relpath(path, ROOT)}: {q.get('id')} {field}: {text}")
    if bad:
        print("FAIL: 对数底数用了 log_(…) 原始写法，请改用 Unicode 下标或 ½ 这类字符，必要时注明底数：")
        for line in bad:
            print("  " + line)
        sys.exit(1)
    print(f"OK: {len(files)} 个题库文件无 log_(…) 写法")


if __name__ == "__main__":
    main()
