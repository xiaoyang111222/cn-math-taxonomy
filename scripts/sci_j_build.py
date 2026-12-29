#!/usr/bin/env python3
"""把初中科学（浙教版）草稿编译进 data/topics.json、dependencies.json、questions.json、课标文件。

只动 cns_j 知识点、以 cns_j 为 topicId 的先修边和题目、css-2022:4.* 课标条目；可重复运行。
先运行 sci_build.py（小学，cns_p），再运行本脚本；之后运行 split_questions.py。

用法：python3 scripts/sci_j_build.py
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sci_j_g7a  # noqa: E402,F401
import sci_j_g7b  # noqa: E402,F401
import sci_j_g8a  # noqa: E402,F401
import sci_j_g8b  # noqa: E402,F401
import sci_j_g9a  # noqa: E402,F401
import sci_j_g9b  # noqa: E402,F401
from sci_j_lib import CODE_OF, EDGES, NOTE, NOTE_G9B, RETIRED, STD_PAGES, STD_ROWS, TOPICS, UNITS  # noqa: E402
from verify_questions import verify_all  # noqa: E402

GRADE_WORD = {7: "七", 8: "八", 9: "九"}
CHAPTER_UNIT_NO = {1: "第1章", 2: "第2章", 3: "第3章", 4: "第4章", 5: "第5章"}
STD_TEXT_STATUS = ("摘自教育部官网公布的《义务教育科学课程标准（2022年版）》PDF 中第四学段（7~9年级）内容要求条款（七上条款 2026-12-09 抄录，"
                   "七下、八上、八下、九上、九下条款 2026-12-10 对照 PDF 页面图抄录，该 PDF 无文字层），按条款逐字抄录，条款前【】内为课标小节名；"
                   "2026-12-15 对照教育部官网课标 PDF 印刷页码定位（跨页连续只记起始页）。verbatim 仍为 false（库存按条款摘编，非整段原文）。")
SCIENCE_STAGE = "第一至第四学段（1–2、3–4、5–6、7–9年级）"
SCIENCE_NOTE_TAIL = ("第四学段（7~9年级）条目 css-2022:4.* 于 2026-12-09（七上）、2026-12-10（七下、八上、八下、九上、九下）补入，抄自教育部官网课标 PDF，"
                     "2026-12-15 对照同一教育部官网课标 PDF 定位全部 83 条印刷页码；"
                     "初中科学按浙教版《科学》七年级上册（2024 审定新版，5 章 17 节）、七年级下册（2024 审定新版，5 章 18 节）、八年级上册（2025 年 8 月第 1 版，5 章 21 节）、八年级下册（2024 审定，5 章 20 节）、九年级上册（2026 年第 1 版，5 章 17 节）编排，"
                     "九年级下册为 2022 课标修订新版（5 章 16 节），目录据 2026-2027 学年教学资源多家交叉整理、国家平台原书尚未上架待核；"
                     "七上至九上五册 2026-12-15 经同版教材全本内部核对副本复核目录与末节页码，九下新版不在该次复核范围内。")
BANNED_START = re.compile(r"^(同一|上题|该题|同上)")
BANNED_META = re.compile(r"本知识点|课标|是否要求")
SUBJECT_WORDS = re.compile(r"物理课|化学课|生物课|地理课|教材|本节|本课|课本")


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def dump(name, data):
    with open(os.path.join(ROOT, "data", name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def is_j(tid):
    return str(tid).startswith("cns_j")


def is_science(tid):
    return str(tid).startswith("cns_")


def splice_after(original, is_anchor, new_items):
    """把 new_items 插到最后一个满足 is_anchor 的条目之后；没有锚点时追加到末尾。"""
    last = max((i for i, x in enumerate(original) if is_anchor(x)), default=None)
    if last is None:
        return original + list(new_items)
    return original[:last + 1] + list(new_items) + original[last + 1:]


def reaches(adj, src, dst, hard_only):
    seen = {src}
    stack = [src]
    while stack:
        node = stack.pop()
        for pre, strength in adj.get(node, []):
            if hard_only and strength != "hard":
                continue
            if pre == dst:
                return True
            if pre not in seen:
                seen.add(pre)
                stack.append(pre)
    return False


def reduce_new_edges(sci_edges, new_edges):
    """只在科学边图里删冗余的新边：hard 仅当另有全 hard 路径时删；soft 只要另有路径就删。"""
    adj = defaultdict(list)
    for e in sci_edges + new_edges:
        adj[e["topicId"]].append([e["prerequisiteId"], e["strength"]])
    kept, dropped = [], []
    for e in new_edges:
        lst = adj[e["topicId"]]
        idx = next(i for i, (p, s) in enumerate(lst) if p == e["prerequisiteId"] and s == e["strength"])
        lst.pop(idx)
        if reaches(adj, e["topicId"], e["prerequisiteId"], e["strength"] == "hard"):
            dropped.append(e)
            continue
        lst.append([e["prerequisiteId"], e["strength"]])
        kept.append(e)
    return kept, dropped


def choice_question(tid, n, spec, slot):
    texts = list(spec["w"])
    texts.insert(slot % 4, spec["a"])
    keys = list("ABCD")
    return {
        "id": "%s_q%d" % (tid, n), "topicId": tid, "difficulty": spec["d"], "type": "choice",
        "prompt": spec["p"].strip(),
        "choices": [{"key": keys[i], "text": texts[i]} for i in range(4)],
        "answer": keys[texts.index(spec["a"])],
        "explanation": spec["e"].strip(),
        "verify": json.dumps(spec["a"], ensure_ascii=False),
    }


def main():
    topics = load("topics.json")
    deps = load("dependencies.json")
    questions = load("questions.json")
    standards = load("cn-curriculum-standards.json")

    by_id_q = {q["id"]: q for q in questions}
    prim_ids = {t["id"] for t in topics if str(t["id"]).startswith("cns_p")}

    base_topics = [t for t in topics if not is_j(t["id"])]
    base_deps = [e for e in deps if not is_j(e["topicId"])]
    base_questions = [q for q in questions if not is_j(q["topicId"])]
    base_items = [it for it in standards["items"] if not str(it["id"]).startswith("css-2022:4.")]

    # ---- 课标条目
    counters, std_id = {}, {}
    new_items = []
    for symbol, code, section, text in STD_ROWS:
        counters[code] = counters.get(code, 0) + 1
        sid = "css-2022:4.%s.%02d" % (code, counters[code])
        std_id[symbol] = sid
        page_ref = ("课标印刷页码 %s" % STD_PAGES[symbol]) if STD_PAGES.get(symbol) else "待核"
        new_items.append({
            "id": sid, "domain": CODE_OF[code], "section": section, "clause": "(%d)" % counters[code],
            "text": text, "page_or_ref": page_ref, "verbatim": False, "text_status": STD_TEXT_STATUS,
        })
    used = {s for t in TOPICS for s in t["stds"]}
    unused = [s for s in std_id if s not in used]
    if unused:
        print("课标条目没有被任何知识点引用：%s" % "、".join(unused), file=sys.stderr)
        return 1

    # ---- 知识点与题目
    _keys = [t["key"] for t in TOPICS]
    _clash = [k for k in _keys if k in RETIRED]
    if _clash:
        print("退役 key 不得再登记：%s" % "、".join(_clash), file=sys.stderr)
        return 1
    _full = list(_keys)
    for _rk, _rn in sorted(RETIRED.items(), key=lambda kv: kv[1]):
        _full.insert(_rn - 1, _rk)
    id_of = {k: "cns_j%03d" % i for i, k in enumerate(_full, start=1) if k not in RETIRED}
    for _rk, _rn in RETIRED.items():
        if _full[_rn - 1] != _rk:
            print("退役编号错位：%s 应为第 %d 号" % (_rk, _rn), file=sys.stderr)
            return 1
    new_topics, new_questions, import_log = [], [], []
    used_src = {}
    for i, spec in enumerate(TOPICS, start=1):
        tid = id_of[spec["key"]]
        i = int(tid[5:])  # 选项位置按稳定编号算，删点后其余题的选项位置不变
        built = []
        for n, item in enumerate(spec["qs"], start=1):
            kind = item["kind"]
            if kind == "imp":
                src = by_id_q.get(item["src"])
                if src is None or str(src["topicId"]).startswith("cns_"):
                    print("导入源不存在或是科学题：%s" % item["src"], file=sys.stderr)
                    return 1
                if item["src"] in used_src:
                    print("源题重复导入：%s（%s、%s）" % (item["src"], used_src[item["src"]], tid), file=sys.stderr)
                    return 1
                used_src[item["src"]] = tid
                q = {"id": "%s_q%d" % (tid, n), "topicId": tid}
                for k, v in src.items():
                    if k not in ("id", "topicId", "percent"):
                        q[k] = copy.deepcopy(v)
                changes = []
                if item["prompt"]:
                    changes.append("prompt")
                    q["prompt"] = item["prompt"]
                if item["explanation"]:
                    changes.append("explanation")
                    q["explanation"] = item["explanation"]
                if item.get("difficulty"):
                    changes.append("difficulty")
                    q["difficulty"] = item["difficulty"]
                import_log.append((q["id"], item["src"], src["topicId"], changes))
            elif kind == "choice":
                q = choice_question(tid, n, item, slot=i + n)
            elif kind == "numeric":
                q = {"id": "%s_q%d" % (tid, n), "topicId": tid, "difficulty": item["d"], "type": "numeric",
                     "prompt": item["p"], "answer": item["a"], "explanation": item["e"], "verify": item["v"]}
            elif kind == "short":
                q = {"id": "%s_q%d" % (tid, n), "topicId": tid, "difficulty": item["d"], "type": "short",
                     "prompt": item["p"], "answer": item["a"], "accept": item["acc"], "explanation": item["e"]}
            else:
                print("未知题型：%s" % kind, file=sys.stderr)
                return 1
            if BANNED_START.match(q["prompt"]) or BANNED_META.search(q["prompt"] + q["explanation"]):
                print("题目含禁用用语：%s" % q["id"], file=sys.stderr)
                return 1
            if kind == "imp" and SUBJECT_WORDS.search(q["prompt"] + q["explanation"] + json.dumps(q.get("choices", []), ensure_ascii=False)):
                print("导入题带原学科语境词，需要微调：%s" % q["id"], file=sys.stderr)
                return 1
            built.append(q)
        q1 = built[0]
        if q1["type"] != "choice":
            print("%s 的 _q1 必须是选择题（诊断题）" % tid, file=sys.stderr)
            return 1
        diag = next(c["text"] for c in q1["choices"] if c["key"] == q1["answer"])
        vol = spec["vol"]
        gr = spec["grade"]
        ch = "%s年级%s册 %s %s" % (GRADE_WORD[gr], vol, CHAPTER_UNIT_NO[spec["unit"]], UNITS[(gr, vol, spec["unit"])][0])
        topic = {
            "id": tid, "name": spec["name"], "domain": spec["domain"], "grade": gr, "semester": vol,
            "chapter": ch, "type": spec["type"], "description": spec["description"],
            "mastery_criteria": spec["mastery_criteria"],
            "diagnostic_question": {"question": q1["prompt"], "answer": diag},
            "external": False, "subject": "science",
            "standards": [{"id": std_id[s], "confidence": "inferred", "note": NOTE_G9B if (gr, vol) == (9, "下") else NOTE} for s in spec["stds"]],
        }
        if spec["root"]:
            topic["root_reason"] = spec["root"]
        new_topics.append(topic)
        new_questions.extend(built)

    _vol_rank = {"上": 0, "下": 1}
    _seq_of = {t["key"]: t.get("seq", 0) for t in TOPICS}
    _key_of_id = {v: k for k, v in id_of.items()}
    new_topics = [t for _i, t in sorted(enumerate(new_topics),
                  key=lambda p: (p[1]["grade"], _vol_rank.get(p[1]["semester"], 0),
                                 int(re.search(r"第(\d+)章", p[1]["chapter"]).group(1)),
                                 _seq_of.get(_key_of_id.get(p[1]["id"]), 0), p[0]))]

    # ---- 先修边
    raw = []
    seen = set()
    for key, pre, strength, reason in EDGES:
        if key not in id_of:
            print("边的起点未登记：%s" % key, file=sys.stderr)
            return 1
        pid = id_of.get(pre, pre)
        if pid not in prim_ids and pid not in id_of.values():
            print("先修点不存在：%s → %s" % (key, pre), file=sys.stderr)
            return 1
        if (key, pid) in seen:
            print("重复边 %s → %s" % (key, pre), file=sys.stderr)
            return 1
        seen.add((key, pid))
        raw.append({"topicId": id_of[key], "prerequisiteId": pid, "strength": strength, "reason": reason})
    # 册内先修必须排在后面
    order = {t["key"]: i for i, t in enumerate(TOPICS)}
    for key, pre, _s, _r in EDGES:
        if pre in order and order[pre] >= order[key]:
            print("册内先修不早于后续：%s 依赖 %s" % (key, pre), file=sys.stderr)
            return 1
    sci_old = [e for e in base_deps if is_science(e["topicId"])]
    kept, dropped = reduce_new_edges(sci_old, raw)
    covered = {e["topicId"] for e in kept}
    missing = [t["id"] for t in new_topics if t["id"] not in covered and "root_reason" not in t]
    if missing:
        print("约简后仍无先修：%s" % "、".join(missing), file=sys.stderr)
        return 1

    # ---- 全库 id 与题干唯一性
    src_of = {x[0]: x[1] for x in import_log}
    all_ids = [q["id"] for q in base_questions] + [q["id"] for q in new_questions]
    dup_ids = [k for k, v in Counter(all_ids).items() if v > 1]
    if dup_ids:
        print("题目 id 全库重复：%s" % "、".join(dup_ids[:20]), file=sys.stderr)
        return 1
    by_prompt = defaultdict(list)
    for q in base_questions:
        by_prompt[q["prompt"].strip()].append(q["id"])
    new_prompt = defaultdict(list)
    for q in new_questions:
        new_prompt[q["prompt"].strip()].append(q["id"])
    bad = []
    for pr, ids in new_prompt.items():
        if len(ids) > 1:
            bad.append("新题之间题干相同：%s" % "、".join(ids))
        for qid in ids:
            others = [o for o in by_prompt.get(pr, []) if o != src_of.get(qid)]
            if others:
                bad.append("%s 的题干与已有题相同：%s" % (qid, "、".join(others[:3])))
    if bad:
        for b in bad[:40]:
            print(b, file=sys.stderr)
        return 1
    print("全库唯一性：题 id %d 个无重复；新增初中科学题题干与已有题不重复（导入题只可与自己的源题相同）" % len(all_ids))

    # ---- 题目核验
    checked = verify_all(new_questions)
    if checked["mismatch"]:
        for m in checked["mismatch"][:40]:
            print("题目核对失败 %s：%s" % (m["id"], m.get("detail")), file=sys.stderr)
        return 1

    # ---- 写回
    std_out = dict(standards)
    std_out["items"] = splice_after(base_items, lambda it: str(it["id"]).startswith("css-2022:"), new_items)
    sci = dict(standards["science"])
    sci["stage"] = SCIENCE_STAGE
    note = re.sub(r"第四学段（7~9年级）条目.*$", "", sci["note"]).rstrip()
    sci["note"] = note + SCIENCE_NOTE_TAIL
    std_out["science"] = sci
    dump("topics.json", splice_after(base_topics, lambda t: str(t["id"]).startswith("cns_p"), new_topics))
    dump("dependencies.json", splice_after(base_deps, lambda e: str(e["topicId"]).startswith("cns_p"), kept))
    dump("questions.json", splice_after(base_questions, lambda q: str(q["topicId"]).startswith("cns_p"), new_questions))
    dump("cn-curriculum-standards.json", std_out)

    n_imp = sum(1 for q in new_questions if q["id"] in {x[0] for x in import_log})
    cross = [e for e in kept if str(e["prerequisiteId"]).startswith("cns_p")]
    print("初中科学知识点 %d；课标条目 %d" % (len(new_topics), len(new_items)))
    print("先修边 %d（册内 %d，跨段 %d；约简删去 %d；hard %d，soft %d）" % (
        len(kept), len(kept) - len(cross), len(cross), len(dropped),
        sum(1 for e in kept if e["strength"] == "hard"), sum(1 for e in kept if e["strength"] == "soft")))
    print("题目 %d（导入 %d，新出 %d）；类型 %s" % (
        len(new_questions), n_imp, len(new_questions) - n_imp, dict(Counter(q["type"] for q in new_questions))))
    print("verify：auto_verified %s mismatch %d" % (len(checked["auto_verified"]), len(checked["mismatch"])))
    for e in dropped:
        print("  约简删去：%s ← %s（%s）" % (e["topicId"], e["prerequisiteId"], e["strength"]))
    with open("/tmp/sci_j_import_log.json", "w", encoding="utf-8") as f:
        json.dump({"imports": import_log, "ids": id_of, "std": std_id}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
