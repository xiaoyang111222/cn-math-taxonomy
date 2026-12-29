# -*- coding: utf-8 -*-
"""初中科学（浙教版）数据的登记接口。由 scripts/sci_j_build.py 调用，内容在 sci_j_g7a.py（七上）/ sci_j_g7b.py（七下）/ sci_j_g8a.py（八上）/ sci_j_g8b.py（八下）/ sci_j_g9a.py（九上）/ sci_j_g9b.py（九下）。

目录依据：六册（七上至九上为 2022 课标修订版、九下为 2022 课标修订新版（目录据 2026-2027 学年教学资源交叉、平台原书待核））目录最初于 2026-12-09/10 直读国家中小学智慧教育平台公开预览图，
2026-12-15 经同版教材全本内部核对副本（不公开链接）逐册复核版次、全书目录、末节页数及七上四个拆点节内小标题。
课标依据：《义务教育科学课程标准（2022年版）》第四学段（7~9 年级）内容要求，抄自教育部官网 PDF；
七上条款 2026-12-09 抄录，七下、八上、八下、九上、九下条款 2026-12-10 对照 PDF 页面图逐条抄录（该 PDF 无文字层），
2026-12-15 对照同一教育部官网课标 PDF 页面图全部 83 条定位印刷页码（STD_PAGES）。
"""

TOPICS = []
EDGES = []   # (key, prereq, strength, reason)；prereq 可为本册 key，或以 cns_p 开头的小学科学 id
RETIRED = {"j_dianneng": 86,
           # 2026-12-29 九下换新版：旧版第1章演化的自然 7 点退役，编号永不复用
           "j9b_xiandai": 122, "j9b_xingyun": 123, "j9b_hengxing": 124,
           "j9b_dizhi": 125, "j9b_renlei": 126, "j9b_dna": 127, "j9b_keleng": 128}   # 退役知识点 key → 原 cns_j 编号：删点时在此登记，编号永不复用，保证其余点编号稳定
STD_ROWS = []

# 第四学段（7~9 年级）83 条课标印刷页码（2026-12-15 对照教育部官网《义务教育科学课程标准（2022年版）》PDF 实读页脚定位；跨页连续条目记起始页）
STD_PAGES = {
    # 七上（12 条）
    "wz4_mot": "36",
    "sm4_obs": "50",
    "sm4_cell": "51",
    "sm4_div": "50",
    "sm4_env": "62",
    "dq4_earth": "74",
    "dq4_moon": "74",
    "dq4_cosmos": "74",
    "dq4_sys": "80",
    "dq4_hum": "85",
    "jg4_tech": "92",
    "jg4_eng": "103",
    # 七下（12 条）
    "sm4_str": "51",
    "sm4_plant": "68",
    "sm4_ani": "68",
    "sm4_hum": "68",
    "sm4_micro": "68",
    "wz4_prop": "21",
    "wz4_ele": "22",
    "wz4_micro": "22",
    "wz4_state": "29",
    "wz4_chg": "30",
    "dq4_soil": "80",
    "dq4_envsoil": "86",
    # 八上（17 条）
    "wz4_force": "36",
    "wz4_newton": "36",
    "wz4_press": "37",
    "wz4_buoy": "37",
    "wz4_charge": "37",
    "wz4_circuit": "37",
    "wz4_resist": "37",
    "wz4_ohm": "37",
    "wz4_sound1": "38",
    "wz4_sound2": "38",
    "wz4_light": "38",
    "wz4_lens": "38",
    "wz4_sol": "29",
    "sm4_organ": "51",
    "dq4_water": "80",
    "dq4_waterres": "85",
    "dq4_envwater": "86",
    # 八下（19 条）
    "wz4_burn": "30",
    "wz4_mass": "30",
    "wz4_mag": "37",
    "wz4_cm": "37",
    "wz4_motor": "37",
    "wz4_induct": "37",
    "wz4_epower": "44",
    "wz4_safe": "44",
    "sm4_photo": "58",
    "sm4_digest": "58",
    "sm4_breath": "51",
    "sm4_blood": "51",
    "sm4_excr": "51",
    "sm4_move": "51",
    "sm4_nutri": "63",
    "dq4_weather": "80",
    "dq4_climate": "80",
    "dq4_air": "86",
    "dq4_carbon": "86",
    # 九上（17 条）
    "wz4_react": "30",
    "wz4_form": "44",
    "wz4_mech": "44",
    "wz4_work": "44",
    "wz4_inner": "44",
    "wz4_nuclear": "44",
    "wz4_dir": "44",
    "wz4_conserv": "44",
    "wz4_src": "45",
    "wz4_sust": "45",
    "sm4_nerve": "58",
    "sm4_horm": "58",
    "sm4_vary": "68",
    "sm4_gene": "68",
    "sm4_gdis": "69",
    "sm4_origin": "69",
    "sm4_darwin": "69",
    # 九下（6 条）
    "sm4_flow": "62",
    "sm4_health": "63",
    "sm4_ncd": "63",
    "sm4_infect": "63",
    "sm4_immune": "58",
    "dq4_popcap": "86",
}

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
    (9, "下", 1): ("材料及其利用", "物质科学"),
    (9, "下", 2): ("机械与动力工程", "物质科学"),
    (9, "下", 3): ("生态系统的结构与稳定", "生命科学"),
    (9, "下", 4): ("健康地生活", "生命科学"),
    (9, "下", 5): ("人与自然和谐共生", "地球与宇宙科学"),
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


NOTE_G9B = ("浙教版九年级下册新版该节的常见教学内容；目录据 2026-2027 学年教学资源多家交叉整理，国家平台原书尚未上架、待原书核对；"
          "课标对应按节名和 2022 课标 7~9 学段内容要求推断，未读到节内正文。条目是公开转述，不是逐页核对的原文。")


def std(symbol, code, section, text):
    """登记一条第四学段课标条目。符号在本册内唯一；编号由构建脚本按 (学段, 领域) 顺序分配。"""
    if code not in CODE_OF:
        raise SystemExit("课标领域代码非法：%s" % code)
    STD_ROWS.append((symbol, code, section, text))


def T(key, name, unit, typ, desc, qs, stds=(), root=None, domain=None, vol="上", grade=7, seq=0):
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
                   "stds": list(stds), "root": root, "qs": qs, "seq": seq})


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
