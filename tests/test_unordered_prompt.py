#!/usr/bin/env python3
"""unordered 与题面一致：题面要求按顺序作答（依次 / 从小到大 / 从大到小 / 按顺序）的 numeric 题不能写 unordered。

unordered: true 表示多个答案顺序无关，判分器会把调换顺序的作答也判对；题面却要求「依次」或「从小到大」写出时，
两者矛盾（如等腰三角形顶角题要求「按从小到大依次写出」，答 80，20 也会被判对）。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import validate as V  # noqa: E402

MARK = "题面要求按顺序作答"


def order_errors(questions):
    topics = {q["topicId"]: {} for q in questions}
    errs, _ = V.question_errors(questions, topics, require_coverage=False)
    return [e for e in errs if MARK in e]


def make(prompt):
    return {"id": "cnm_115_q9", "topicId": "cnm_115", "difficulty": "standard", "type": "numeric",
            "prompt": prompt, "answer": "20，80", "explanation": "略。", "unordered": True}


def main():
    passed = 0

    errs = order_errors([make("顶角可能是多少度？（把所有可能值按从小到大依次写出，用逗号隔开）")])
    assert len(errs) == 1, errs
    passed += 1
    print("  ok   题面写「从小到大依次」时 unordered 报错")

    errs = order_errors([make("方程 x²-100x+1600=0 的两个根是？（用逗号隔开，顺序不限）")])
    assert errs == [], errs
    passed += 1
    print("  ok   题面未要求顺序时 unordered 不报错")

    with open(os.path.join(ROOT, "data", "questions.json"), encoding="utf-8") as f:
        questions = json.load(f)
    bad = [q["id"] for q in questions
           if q.get("unordered") is True and V.prompt_requires_order(q.get("prompt"))]
    assert bad == [], "题面要求按顺序作答却写了 unordered：%s" % bad
    passed += 1
    print("  ok   题库中没有题面要求顺序却写 unordered 的题")

    print("%d passed" % passed)


if __name__ == "__main__":
    main()
