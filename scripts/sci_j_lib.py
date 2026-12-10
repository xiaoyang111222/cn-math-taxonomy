# -*- coding: utf-8 -*-
"""初中科学（浙教版）数据的登记接口。由 scripts/sci_j_build.py 调用，内容在 sci_j_g7a.py（七上）/ sci_j_g7b.py（七下）/ sci_j_g8a.py（八上）/ sci_j_g8b.py（八下）/ sci_j_g9a.py（九上）。

目录依据：2026-12-09 直读国家中小学智慧教育平台公开预览图（「（根据2022年版课程标准修订）义务教育教科书·科学七年级上册」，
浙江教育出版社，封面印「国家教材委员会专家委员会审核通过 2024」），目录页共 5 章 17 节，只列到节一级，没有读到节内小标题。
七下目录依据：2026-12-10 直读同一平台「（根据2022年版课程标准修订）义务教育教科书·科学七年级下册」公开预览图，5 章 18 节，
同样只列到节一级（见 docs/science-zhejiao-g7b-catalog-20261210.md）。
八上目录依据：2026-12-10 直读同一平台「（根据2022年版课程标准修订）义务教育教科书·科学八年级上册」公开预览图，5 章 21 节，
同样只列到节一级（见 docs/science-zhejiao-g8a-catalog-20261210.md）。
八下目录依据：2026-12-10 直读同一平台「（根据2022年版课程标准修订）义务教育教科书·科学八年级下册」公开预览图，5 章 20 节，
同样只列到节一级（见 docs/science-zhejiao-g8b-catalog-20261210.md）。
九上目录依据：2026-12-10 直读同一平台「（根据2022年版课程标准修订）义务教育教科书·科学九年级上册」公开预览图，5 章 17 节，
同样只列到节一级（见 docs/science-zhejiao-g9a-catalog-20261210.md）。
九下目录依据：2026-12-10 直读同一平台「科学九年级下册」（浙江教育出版社，封面印「教育部审定 2013」，主编朱清时）公开预览图，4 章 20 节，
本册是 2013 审定旧版（新版九下尚未上平台），只建与新版九上不重复的旧版独有内容（见 docs/science-zhejiao-g9b-catalog-20261210.md）。
课标依据：《义务教育科学课程标准（2022年版）》第四学段（7~9 年级）内容要求，抄自教育部官网 PDF；
七上条款 2026-12-09 抄录，七下、八上、八下、九上、九下条款 2026-12-10 对照 PDF 页面图逐条抄录（该 PDF 无文字层），页码未核。
"""

TOPICS = []
EDGES = []   # (key, prereq, strength, reason)；prereq 可为本册 key，或以 cns_p 开头的小学科学 id
RETIRED = {"j_dianneng": 86}   # 退役知识点 key → 原 cns_j 编号：删点时在此登记，编号永不复用，保证其余点编号稳定
STD_ROWS = []

UNITS = {
    (7, "上", 1): ("探索自然的科学", "物质科学"),
    (7, "上", 2): ("丰富多彩的生命世界", "生命科学"),
    (7, "上", 3): ("广袤浩瀚的宇宙", "地球与宇宙科学"),
    (7, "上", 4): ("多种多样的运动", "物质科学"),
    (7, "上", 5): ("探索技术与工程的世界", "技术与工程"),
    (7, "下", 1): ("生物的结构与生殖", "生命科学"),
    (7, "下", 2): ("物质的微观结构", "物质科学"),
    (7, "下", 3): ("物质的特性", "物质科学"),
    (7, "下", 4): ("我们生活的大地", "地球与宇宙科学"),
    (7, "下", 5): ("制造技术与工程", "技术与工程"),
    (8, "上", 1): ("对环境的察觉", "生命科学"),
    (8, "上", 2): ("力与空间探索", "物质科学"),
    (8, "上", 3): ("电路探秘", "物质科学"),
    (8, "上", 4): ("水与人类", "地球与宇宙科学"),
    (8, "上", 5): ("建筑结构与工程", "技术与工程"),
    (8, "下", 1): ("我们呼吸的空气", "物质科学"),
    (8, "下", 2): ("大气与气候变化", "地球与宇宙科学"),
    (8, "下", 3): ("电磁及其应用", "物质科学"),
    (8, "下", 4): ("人体的系统", "生命科学"),
    (8, "下", 5): ("控制系统与工程", "技术与工程"),
    (9, "上", 1): ("酸碱盐的性质及其变化", "物质科学"),
    (9, "上", 2): ("能的转化与能量守恒", "物质科学"),
    (9, "上", 3): ("生命的稳态与调节", "生命科学"),
    (9, "上", 4): ("生命的起源与进化", "生命科学"),
    (9, "上", 5): ("能源及其利用", "物质科学"),
    (9, "下", 1): ("演化的自然", "地球与宇宙科学"),
    (9, "下", 2): ("生物与环境", "生命科学"),
    (9, "下", 3): ("人的健康", "生命科学"),
    (9, "下", 4): ("可持续发展", "地球与宇宙科学"),
}
DOMAINS = ("物质科学", "生命科学", "地球与宇宙科学", "技术与工程")
TYPES = ("conceptual", "procedural", "reasoning", "application", "modeling")
CODE_OF = {"WZ": "物质科学", "SM": "生命科学", "DQ": "地球与宇宙科学", "JG": "技术与工程"}
CRIT = {
    "物质科学": ["能说出物体或现象的主要特征", "能用观察或实验的结果解释简单现象"],
    "生命科学": ["能说出生物的主要特征或生命活动", "能把特征和生活环境、功能联系起来"],
    "地球与宇宙科学": ["能描述地球或天体的基本特征和变化", "能用模型或观测记录解释简单现象"],
    "技术与工程": ["能说出工具、结构或作品要解决的问题", "能按设计、制作、测试、改进的顺序完成任务"],
}
NOTE = ("浙教版该节的常见教学内容；课标对应按节名和课标 7~9 学段内容要求推断，未读到节内正文。"
        "条目是公开转述，不是逐页核对的原文。")


NOTE_G9B = ("浙教版 2013 旧版该节的常见教学内容；课标对应按节名和 2022 课标 7~9 学段内容要求推断，未读到节内正文（旧版九下，新版未上平台）。"
          "条目是公开转述，不是逐页核对的原文。")


def std(symbol, code, section, text):
    """登记一条第四学段课标条目。符号在本册内唯一；编号由构建脚本按 (学段, 领域) 顺序分配。"""
    if code not in CODE_OF:
        raise SystemExit("课标领域代码非法：%s" % code)
    STD_ROWS.append((symbol, code, section, text))


def T(key, name, unit, typ, desc, qs, stds=(), root=None, domain=None, vol="上", grade=7):
    if (grade, vol, unit) not in UNITS:
        raise SystemExit("%s 章未登记：%s年级%s 第%s章" % (key, grade, vol, unit))
    if typ not in TYPES:
        raise SystemExit("%s type 非法：%s" % (key, typ))
    if len(qs) != 4:
        raise SystemExit("%s 需要恰好 4 题" % key)
    if any(t["key"] == key for t in TOPICS):
        raise SystemExit("key 重复：%s" % key)
    _u, dom = UNITS[(grade, vol, unit)]
    dom = domain or dom
    if dom not in DOMAINS:
        raise SystemExit("%s 领域非法：%s" % (key, dom))
    TOPICS.append({"key": key, "name": name, "unit": unit, "domain": dom, "type": typ,
                   "vol": vol, "grade": grade, "description": desc, "mastery_criteria": list(CRIT[dom]),
                   "stds": list(stds), "root": root, "qs": qs})


def E(key, prereq, strength, reason):
    EDGES.append((key, prereq, strength, reason))


# 题目条目：导入、选择、数值、简答
def IMP(src_id, prompt=None, explanation=None, difficulty=None):
    return {"kind": "imp", "src": src_id, "prompt": prompt, "explanation": explanation, "difficulty": difficulty}


def CH(difficulty, prompt, answer, wrongs, explanation):
    if len(wrongs) != 3:
        raise SystemExit("干扰项必须 3 个：%s" % prompt[:30])
    return {"kind": "choice", "d": difficulty, "p": prompt, "a": answer, "w": list(wrongs), "e": explanation}


def NUM(difficulty, prompt, answer, verify, explanation):
    return {"kind": "numeric", "d": difficulty, "p": prompt, "a": answer, "v": verify, "e": explanation}


def SHORT(difficulty, prompt, answer, accept, explanation):
    return {"kind": "short", "d": difficulty, "p": prompt, "a": answer, "acc": list(accept), "e": explanation}
