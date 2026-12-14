#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给 numeric 题标注答案个数声明：max_items 与 single_value。

口径见 docs/questions.md「答案个数与顺序」：
- max_items：numeric 题必填，等于 answer 用全角「，」分隔后的数值个数，
  即作答时最多可填的数值个数（前端据此限制输入项数）。
- single_value：单答案 numeric 题为 true（等价于 max_items == 1 的显式声明）；
  多答案题不写这个字段。
- unordered 口径不变：多答案且顺序无关才写 true，没有该字段按顺序比较。

各 *_build.py 重新生成 data/questions.json 后字段会丢失，跑一遍本脚本补回，
再跑 scripts/split_questions.py 同步拆分文件。本脚本同时把这几个字段同步到
data/_qbatches/ 里同 id 的批次副本，避免副本与源数据不一致。
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "data", "questions.json")
# 批次副本只同步派生声明字段；题面/解析/verify 的内容改动按改题惯例手动同步副本。
SYNC_FIELDS = ("unordered", "max_items", "single_value")


def arity(answer):
    return len([p for p in re.split(r"[，,]", str(answer)) if p.strip()])


def annotate(q):
    """按 answer 派生声明字段；返回是否有改动。"""
    if q.get("type") != "numeric":
        changed = any(f in q for f in ("max_items", "single_value"))
        q.pop("max_items", None)
        q.pop("single_value", None)
        return changed
    n = arity(q.get("answer", ""))
    before = (q.get("max_items"), q.get("single_value"))
    q["max_items"] = n
    if n == 1:
        q["single_value"] = True
    else:
        q.pop("single_value", None)
    return before != (q.get("max_items"), q.get("single_value"))


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    # 保留文件原有排版（questions.json 与部分批次是 indent=2，个别批次是 indent=1），
    # 避免整文件重排把 diff 膨胀成全文件改动。
    try:
        with open(path, encoding="utf-8") as f:
            original = f.read()
    except OSError:
        original = ""
    candidates = []
    for indent in (2, 1):
        candidates.append(json.dumps(data, ensure_ascii=False, indent=indent) + "\n")
    candidates.append(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    text = candidates[0]
    if original:
        try:
            before = json.loads(original)
        except ValueError:
            before = None
        if before is not None:
            for indent in (2, 1):
                if json.dumps(before, ensure_ascii=False, indent=indent) + "\n" == original:
                    text = json.dumps(data, ensure_ascii=False, indent=indent) + "\n"
                    break
            else:
                if json.dumps(before, ensure_ascii=False, separators=(",", ":")) + "\n" == original:
                    text = candidates[2]
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    questions = load(MAIN)
    changed = sum(1 for q in questions if annotate(q))
    save(MAIN, questions)
    by_id = {q["id"]: q for q in questions}
    batch_changed = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "_qbatches", "*.json"))):
        rows = load(path)
        if not isinstance(rows, list):
            continue
        dirty = False
        for q in rows:
            src = by_id.get(q.get("id"))
            if src is None:
                continue
            for field in SYNC_FIELDS:
                if field in src:
                    if q.get(field) != src[field]:
                        q[field] = src[field]
                        dirty = True
                elif field in q:
                    del q[field]
                    dirty = True
        if dirty:
            save(path, rows)
            batch_changed += 1
    numeric = [q for q in questions if q.get("type") == "numeric"]
    single = [q for q in numeric if q.get("single_value") is True]
    multi = [q for q in numeric if q.get("max_items", 1) > 1]
    unordered = [q for q in multi if q.get("unordered") is True]
    print("numeric %d：单值 %d、多答案 %d（其中 unordered %d）；本次改动 %d 题，同步批次文件 %d 个"
          % (len(numeric), len(single), len(multi), len(unordered), changed, batch_changed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
