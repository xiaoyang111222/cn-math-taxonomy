#!/usr/bin/env python3
"""P1 补图批次7整合：把 fig_batch7_{a,b,c,d}.py 的 100 张原创 SVG
注入 data/questions.json 的 figure 字段（只加 figure，不改其他字段），
随后由整合方跑 split_questions.py 同步拆分文件。
用法：python3 scripts/fig_batch7_apply.py [--apply]（默认干跑）
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(group):
    path = os.path.join(HERE, "fig_batch7_%s.py" % group)
    spec = importlib.util.spec_from_file_location("fig_batch7_%s" % group, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.FIGURES


def main():
    figs = {}
    for g in "abcd":
        part = load(g)
        assert len(part) == 25, (g, len(part))
        for qid, fn in part.items():
            assert qid not in figs, "重复题 " + qid
            figs[qid] = fn() if callable(fn) else fn
    assert len(figs) == 100
    qpath = os.path.join(ROOT, "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    for qid in figs:
        assert qid in by_id, "题库无此题 " + qid
        assert not by_id[qid].get("figure"), "已有图 " + qid
    print("批次7共 %d 题，均为无图题" % len(figs))
    if "--apply" not in sys.argv:
        print("干跑结束，未修改 questions.json（加 --apply 才注入）")
        return
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("已注入 figure 字段 %d 题" % len(figs))


if __name__ == "__main__":
    main()
