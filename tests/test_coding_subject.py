#!/usr/bin/env python3
"""编程学科（coding，前缀 cnpr_）数据完整性测试。"""
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

EXPECTED = [
    ("cnpr_p001", "顺序执行", "顺序与方向", 2, 1),
    ("cnpr_p002", "两次转弯", "顺序与方向", 2, 2),
    ("cnpr_p003", "绕障规划", "顺序与方向", 3, 3),
    ("cnpr_p004", "重复循环", "循环", 3, 4),
    ("cnpr_p005", "循环转弯", "循环", 3, 5),
    ("cnpr_p006", "循环嵌套", "循环", 4, 6),
    ("cnpr_p007", "条件判断", "条件判断", 4, 7),
    ("cnpr_p008", "两次判断", "条件判断", 4, 8),
    ("cnpr_p009", "循环里判断", "条件判断", 5, 9),
    ("cnpr_p010", "综合挑战", "综合应用", 5, 10),
]

passed = 0


def test(name, fn):
    global passed
    fn()
    passed += 1
    print(f"  ok   {name}")


def load(rel):
    with open(os.path.join(DATA, rel), encoding="utf-8") as f:
        return json.load(f)


topics = load("topics.json")
deps = load("dependencies.json")
questions = load("questions.json")
q_coding = load("questions/coding.json")
q_index = load("questions/index.json")
cross = load("coding-cross-links.json")
by_id = {t["id"]: t for t in topics}
coding_topics = [t for t in topics if t.get("subject") == "coding" or str(t.get("id", "")).startswith("cnpr_")]
coding_qs = [q for q in questions if str(q.get("topicId", "")).startswith("cnpr_")]


def t_topics():
    assert len(coding_topics) == 10, len(coding_topics)
    for idx, (tid, name, dom, grade, lv) in enumerate(EXPECTED):
        t = by_id.get(tid)
        assert t is not None, tid
        assert t["name"] == name, (tid, t["name"], name)
        assert t["domain"] == dom, (tid, t["domain"], dom)
        assert t["grade"] == grade, (tid, t["grade"], grade)
        assert t["semester"] == "全", tid
        assert t["chapter"] == f"编程闯关 · 第 {lv} 关", (tid, t["chapter"])
        assert t["subject"] == "coding", tid
        assert t["external"] is False, tid
        assert t["standards"] == [], tid
        assert t["coding_level"] == lv, (tid, t.get("coding_level"))
        if idx == 0:
            assert isinstance(t.get("root_reason"), str) and t["root_reason"].strip()
        assert "根因" not in json.dumps(t, ensure_ascii=False)


def t_deps():
    edges = [d for d in deps if str(d.get("topicId", "")).startswith("cnpr_") or str(d.get("prerequisiteId", "")).startswith("cnpr_")]
    assert len(edges) == 9, len(edges)
    pairs = {(d["prerequisiteId"], d["topicId"]): d for d in edges}
    for lv in range(2, 11):
        pre = f"cnpr_p{lv - 1:03d}"
        cur = f"cnpr_p{lv:03d}"
        assert (pre, cur) in pairs, (pre, cur)
        assert pairs[(pre, cur)]["strength"] == "hard"
        assert pairs[(pre, cur)]["reason"].strip()


def t_questions():
    assert len(coding_qs) == 40, len(coding_qs)
    assert len(q_coding) == 40, len(q_coding)
    assert q_index["subjects"]["coding"]["count"] == 40
    assert q_index["subjects"]["coding"]["file"] == "coding.json"
    assert [q["id"] for q in coding_qs] == [q["id"] for q in q_coding]
    by_t = {}
    for q in coding_qs:
        by_t.setdefault(q["topicId"], []).append(q)
        assert q["type"] == "choice", q["id"]
        assert len(q["choices"]) == 4, q["id"]
        assert "根因" not in json.dumps(q, ensure_ascii=False)
    for tid, _, _, _, _ in EXPECTED:
        qs = by_t[tid]
        assert [q["id"] for q in qs] == [f"{tid}_q{i}" for i in range(1, 5)]
        assert any(q["difficulty"] == "basic" for q in qs[1:]), f"{tid} non-q1 needs basic"
        assert any(q["difficulty"] == "standard" for q in qs), f"{tid} needs standard"
        q1 = qs[0]
        q1_ans = next(c["text"] for c in q1["choices"] if c["key"] == q1["answer"])
        assert by_id[tid]["diagnostic_question"]["question"] == q1["prompt"]
        assert by_id[tid]["diagnostic_question"]["answer"] == q1_ans
    dist = Counter(q["answer"] for q in coding_qs)
    assert len(dist) == 4 and all(v >= 6 for v in dist.values()), dist


def t_cross_links():
    links = cross.get("links") or []
    assert len(links) == 2, links
    pairs = {(lk["codingTopicId"], lk["linkedTopicId"]): lk for lk in links}
    assert ("cnpr_p001", "cnm_p015") in pairs
    assert ("cnpr_p004", "cnm_p060") in pairs
    for (_, target), lk in pairs.items():
        assert target in by_id, target
        assert lk["linkedName"] == by_id[target]["name"]
        assert lk["linkedSubject"] == "数学"


test("10 个编程知识点字段、等级与无「根因」", t_topics)
test("9 条硬先修边构成 1->10 链条", t_deps)
test("40 道编程题、q1 与诊断题同步、拆分文件一致", t_questions)
test("2 条跨学科关联有效且目标存在", t_cross_links)

print(f"\n{passed} passed")
