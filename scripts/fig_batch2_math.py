#!/usr/bin/env python3
"""P0 批次2补图·初中数学组（33题）：原创自绘内联 SVG，只写 figure 字段。

范围：图形与几何折叠/动点/多交点/方位/尺规/投影 29 题 + 综合与实践停车 4 题。
批次1已补 cnm_135_q3、cnm_179_q3、cnm_179_q4 不在内；cnm_179_q2 纯勾股不补。
红线：只画题干给定构型与给定数值，不标注待求量/答案，不多画隐含等长/垂直关系
（平分线、垂直、中点、对称等题干明示关系才加标记）；角度按真实度数落点，
钝角画钝角；marker id 带 b2m_ 前缀且逐题唯一；currentColor + viewBox，
无外部引用与禁用标签。不改题干/答案，可重复运行：python3 scripts/fig_batch2_math.py，改完须跑 split_questions.py。
运行：python3 fig_batch2_math.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_draw as D

E = D.edge(2.6)          # 主线
E2 = D.edge(2.2)         # 次线
TH = D.thin(1.6)         # 辅助线
DS = D.hidden(2.0)       # 虚线（折痕/投影线/对称连线等）
F1 = D.face("0.10")
F2 = D.face("0.18")


def seg(a, b, attrs=E):
    return D.line(a, b, attrs)


def dot(p, r=3.4):
    return D.circ(p[0], p[1], r, 'fill="currentColor"')


def lab(p, s, dx=0, dy=0, size=17, anchor="middle"):
    return D.text(p[0] + dx, p[1] + dy, s, size, anchor)


def mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def unit(v):
    L = math.hypot(*v) or 1.0
    return (v[0] / L, v[1] / L)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, v, k=1.0):
    return (a[0] + v[0] * k, a[1] + v[1] * k)


def polar(o, deg, r):
    t = math.radians(deg)
    return (o[0] + r * math.cos(t), o[1] + r * math.sin(t))


def bisector_dir(v, p, q):
    """顶点 v 处 ∠pvq 的内平分线方向（单位向量）。"""
    u1 = unit(sub(p, v))
    u2 = unit(sub(q, v))
    return unit((u1[0] + u2[0], u1[1] + u2[1]))


def ray_hit(o, d, a, b):
    """射线 o+t*d 与线段 ab 的交点。"""
    e = sub(b, a)
    den = d[0] * e[1] - d[1] * e[0]
    t = ((a[0] - o[0]) * e[1] - (a[1] - o[1]) * e[0]) / den
    return add(o, d, t)


def line_hit(a, b, c, d):
    return ray_hit(a, sub(b, a), c, d)


def arc_path(o, r, deg1, deg2, attrs=E2):
    p1, p2 = polar(o, deg1, r), polar(o, deg2, r)
    large = 1 if abs(deg2 - deg1) > 180 else 0
    sweep = 1 if deg2 > deg1 else 0
    return '<path d="M %s %s A %s %s 0 %d %d %s %s" %s/>' % (
        D.n(p1[0]), D.n(p1[1]), D.n(r), D.n(r), large, sweep,
        D.n(p2[0]), D.n(p2[1]), attrs)


def arrow(a, b, qid, attrs=E2):
    mid_id = "b2m_" + qid.replace("_", "")
    defs = ('<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" '
            'refY="3.2" orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" '
            'fill="currentColor"/></marker></defs>' % mid_id)
    line = ('<line x1="%s" y1="%s" x2="%s" y2="%s" %s marker-end="url(#%s)"/>'
            % (D.n(a[0]), D.n(a[1]), D.n(b[0]), D.n(b[1]), attrs, mid_id))
    return defs + line


def par_mark(a, b, k=0.5):
    """平行标记：线段中部小箭头形折线。"""
    m = add(a, sub(b, a), k)
    u = unit(sub(b, a))
    p = (-u[1], u[0])
    tip = add(m, u, 7)
    return (seg(add(add(m, u, -5), p, 5), tip, E2)
            + seg(add(add(m, u, -5), p, -5), tip, E2))


def ground(x1, x2, y):
    body = [seg((x1, y), (x2, y), E)]
    x = x1 + 6
    while x < x2 - 4:
        body.append(seg((x, y), (x - 7, y + 9), TH))
        x += 22
    return "".join(body)


def dim_v(x, y1, y2, label):
    """竖直尺寸线（无箭头，端点短横），label 写在左侧。"""
    return (seg((x, y1), (x, y2), TH) + seg((x - 5, y1), (x + 5, y1), TH)
            + seg((x - 5, y2), (x + 5, y2), TH)
            + D.text(x - 9, (y1 + y2) / 2 + 5, label, 15, "end"))


def dim_h(y, x1, x2, label):
    return (seg((x1, y), (x2, y), TH) + seg((x1, y - 5), (x1, y + 5), TH)
            + seg((x2, y - 5), (x2, y + 5), TH)
            + D.text((x1 + x2) / 2, y + 20, label, 15))


# ---------------------------------------------------------------- 平行线与双平分线
def fig_070_q4():
    # AB∥CD，EF 截线，A、D 同侧（A 左上、D 左下），EG/FG 双平分线交于 G
    A, B = (46, 66), (316, 66)
    Dp, C = (66, 206), (336, 206)
    Ept, Fpt = (150, 66), (212, 206)
    g = line_hit(Ept, add(Ept, bisector_dir(Ept, A, Fpt), 10),
                 Fpt, add(Fpt, bisector_dir(Fpt, Ept, Dp), 10))
    body = [seg(A, B), seg(Dp, C), seg((135.8, 34), (226.2, 238)),
            par_mark(A, B, 0.16), par_mark(Dp, C, 0.86),
            seg(Ept, g, E2), seg(Fpt, g, E2),
            dot(Ept), dot(Fpt), dot(g),
            lab(A, "A", -6, -8), lab(B, "B", 8, -8),
            lab(Dp, "D", -8, 18), lab(C, "C", 8, 18),
            lab(Ept, "E", 14, -10), lab(Fpt, "F", 14, -10),
            lab(g, "G", -16, 4)]
    return D.svg(372, 262, "".join(body))


def fig_069_q5():
    # AB∥CD，B、D 同侧，∠EFD=70°（按 70° 落点），EG 平分 ∠BEF
    A, B = (40, 66), (330, 66)
    C, Dp = (56, 206), (346, 206)      # B、D 同在 EF 右侧
    Fpt = (225, 206)
    Ept = (Fpt[0] + 140 / math.tan(math.radians(70)), 66)   # ∠EFD=70°、∠BEF=110°
    gdir = bisector_dir(Ept, B, Fpt)
    g = add(Ept, gdir, 104)
    body = [seg(A, B), seg(C, Dp), seg((289, 30), (212, 242)),
            par_mark(A, B, 0.24), par_mark(C, Dp, 0.78),
            seg(Ept, g, E2), dot(Ept), dot(Fpt), dot(g),
            D.angle_arc(Ept, Fpt, Dp, r=34, label="70°", size=15, extra=20),
            lab(A, "A", -6, -8), lab(B, "B", 8, -8),
            lab(C, "C", -8, 18), lab(Dp, "D", 8, 18),
            lab(Ept, "E", -13, -6), lab(Fpt, "F", 14, 18),
            lab(g, "G", 13, 2)]
    return D.svg(382, 264, "".join(body))


def fig_064_q5():
    # AB 与 CD 交于 O，∠AOC=50°，OE⊥AB 且在 ∠AOD 内部（∠COE 为钝角，照钝角画）
    O = (190, 140)
    A = polar(O, 160, 140)
    B = polar(O, -20, 140)
    C = polar(O, 110, 128)
    Dp = polar(O, -70, 128)
    Ept = polar(O, 250, 118)
    body = [seg(A, B), seg(C, Dp), seg(O, Ept, E2), dot(O),
            D.right_mark(O, B, Ept, 15),
            D.angle_arc(A, O, C, r=40, label="50°", size=15, extra=18),
            lab(A, "A", -10, 2), lab(B, "B", 12, 8),
            lab(C, "C", -4, -12), lab(Dp, "D", 8, 18),
            lab(Ept, "E", -12, 14), lab(O, "O", 16, 16)]
    return D.svg(380, 282, "".join(body))


# ---------------------------------------------------------------- 折叠与动点
def fig_192_q3():
    # 矩形 AB=6、BC=8，折叠使 A 与 C 重合，折痕交 BC 于 E（折痕为 AC 的垂直平分线）
    A, B, C, Dp = (86, 36), (218, 36), (218, 212), (86, 212)
    m = mid(A, C)
    d = unit((-(C[1] - A[1]), C[0] - A[0]))
    e = ray_hit(m, d, B, C)          # 折痕与 BC 交点 E
    f = ray_hit(m, d, Dp, A)         # 折痕另一端（题干未命名，不标字母）
    body = [D.poly([A, B, C, Dp], F1),
            D.poly([e, C, f], F2),
            seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            seg(e, f, DS), seg(e, C, E2), seg(f, C, E2),
            dot(e),
            lab(A, "A", -10, -6), lab(B, "B", 10, -6),
            lab(C, "C", 12, 14), lab(Dp, "D", -12, 14),
            lab(e, "E", 14, 4),
            D.text((A[0] + B[0]) / 2, 22, "6", 15),
            D.text(B[0] + 30, (B[1] + C[1]) / 2 + 5, "BC=8", 15)]
    return D.svg(292, 244, "".join(body))


def fig_192_q4():
    # 矩形 AB=6、BC=10，P 沿 AB、Q 沿 BC 运动（位置取一般时刻，不取面积为 8 的时刻）
    A, B, C, Dp = (70, 40), (202, 40), (202, 260), (70, 260)
    P = (103, 40)      # t=1.5s：AP=1.5（22px/单位）
    Q = (202, 106)     # 同一时刻：BQ=3
    body = [D.poly([P, B, Q], F2),
            seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            seg(P, Q, E2), dot(P), dot(Q),
            arrow((128, 24), (168, 24), "cnm_192_q4a", TH),
            arrow((222, 122), (222, 162), "cnm_192_q4b", TH),
            lab(A, "A", -11, -6), lab(B, "B", 11, -6),
            lab(C, "C", 12, 15), lab(Dp, "D", -12, 15),
            lab(P, "P", 0, -12), lab(Q, "Q", 15, 5),
            D.text((Dp[0] + C[0]) / 2, 284, "6", 15),
            D.text(58, (A[1] + Dp[1]) / 2 + 5, "10", 15, "end")]
    return D.svg(262, 292, "".join(body))


# ---------------------------------------------------------------- 尺规作图
def fig_127_q3():
    # 作 ∠AOB 平分线：以 O 为圆心画弧交 OA、OB 于 C、D，再以 C、D 为圆心画弧交于 P
    O = (64, 216)
    A = polar(O, -72, 196)
    B = polar(O, 0, 268)
    C = polar(O, -72, 104)
    Dp = polar(O, 0, 104)
    r = 96
    # 两圆（C,r）（D,r）在角内的交点 P
    mm = mid(C, Dp)
    half = math.hypot(*sub(Dp, C)) / 2
    hh = math.sqrt(r * r - half * half)
    perp = unit((-(Dp[1] - C[1]), Dp[0] - C[0]))
    cand = [add(mm, perp, hh), add(mm, perp, -hh)]
    bis = bisector_dir(O, A, B)
    P = max(cand, key=lambda p: (p[0] - O[0]) * bis[0] + (p[1] - O[1]) * bis[1])
    aC = math.degrees(math.atan2(P[1] - C[1], P[0] - C[0]))
    aD = math.degrees(math.atan2(P[1] - Dp[1], P[0] - Dp[0]))
    body = [seg(O, A), seg(O, B),
            arc_path(O, 104, -72, 0),
            arc_path(C, r, aC - 42, aC + 42, TH),
            arc_path(Dp, r, aD - 42, aD + 42, TH),
            dot(C), dot(Dp), dot(P),
            lab(O, "O", -13, 14), lab(A, "A", 10, -4), lab(B, "B", 13, 6),
            lab(C, "C", -15, -4), lab(Dp, "D", 2, 22), lab(P, "P", 15, 2)]
    return D.svg(362, 252, "".join(body))


def _perp_bisector_arcs(ab, r, label_ab=None, label_r=None):
    A, B = (70, 150), (70 + ab, 150)
    half = ab / 2
    hh = math.sqrt(r * r - half * half)
    C = (70 + half, 150 - hh)
    Dp = (70 + half, 150 + hh)
    aA = math.degrees(math.atan2(C[1] - A[1], C[0] - A[0]))
    aB = math.degrees(math.atan2(C[1] - B[1], C[0] - B[0]))
    body = [seg(A, B),
            arc_path(A, r, aA - 6, -aA + 6, TH),
            arc_path(B, r, abs(aB) - 6, 360 - abs(aB) + 6, TH),
            seg(C, Dp, E2), dot(A), dot(B), dot(C), dot(Dp),
            lab(A, "A", -13, 5), lab(B, "B", 13, 5),
            lab(C, "C", 0, -13), lab(Dp, "D", 0, 22)]
    if label_ab:
        body.append(dim_h(268, 70, 70 + ab, label_ab))
    if label_r:
        body.append(D.text(70 + half - 44, 150 - hh - 26, label_r, 15))
    return D.svg(70 + ab + 56, 300, "".join(body))


def fig_134_q1():
    # 分别以 A、B 为圆心相同半径画弧交于 C、D，连接 CD（不预标垂直/等长）
    return _perp_bisector_arcs(200, 132)


def fig_134_q4():
    # AB=8 cm，半径 5 cm 画弧交于 C、D（CD 长不标）
    return _perp_bisector_arcs(200, 125, label_ab="8 cm", label_r="半径 5 cm")


# ---------------------------------------------------------------- 三角形多交点
def fig_114_q5():
    # ∠A=80°，BD、CE 双平分线交于 O
    A, B, C = (190, 44), (35, 230), (345, 230)
    Dp = ray_hit(B, bisector_dir(B, A, C), A, C)
    Ept = ray_hit(C, bisector_dir(C, A, B), A, B)
    O = line_hit(B, Dp, C, Ept)
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            seg(B, Dp, E2), seg(C, Ept, E2), dot(O), dot(Dp), dot(Ept),
            D.angle_arc(B, A, C, r=36, label="80°", size=15, extra=20),
            lab(A, "A", 0, -12), lab(B, "B", -12, 14), lab(C, "C", 12, 14),
            lab(Dp, "D", 15, 2), lab(Ept, "E", -15, 2), lab(O, "O", 0, 24)]
    return D.svg(380, 262, "".join(body))


def fig_128_q5():
    # ∠ABC、∠ACB 平分线交于 P，P 到 BC 距离为 3（垂线段为距离定义，标 3）
    A, B, C = (168, 42), (44, 224), (332, 224)
    dB = bisector_dir(B, A, C)
    dC = bisector_dir(C, A, B)
    P = line_hit(B, add(B, dB, 10), C, add(C, dC, 10))
    H = (P[0], B[1])
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            seg(B, P, E2), seg(C, P, E2),
            seg(P, H, DS), D.right_mark(H, P, C, 13), dot(P),
            D.text(P[0] + 14, (P[1] + H[1]) / 2 + 5, "3", 15, "start"),
            lab(A, "A", 0, -12), lab(B, "B", -12, 14), lab(C, "C", 12, 14),
            lab(P, "P", 0, -13)]
    return D.svg(376, 256, "".join(body))


def fig_128_q4():
    # Rt△ABC，∠C=90°，AD 平分 ∠BAC，DE⊥AB，BC=12、BD=7（DE/CD 不标）
    C, B, A = (76, 226), (268, 226), (76, 30)
    Dp = (156, 226)   # 16px/单位：BC=192、BD=112、CD=80、AC=196≈5√6，AD 严格平分
    # E 为 D 到 AB 的垂足
    ab = sub(B, A)
    t = ((Dp[0] - A[0]) * ab[0] + (Dp[1] - A[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)
    Ept = add(A, ab, t)
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            seg(A, Dp, E2), seg(Dp, Ept, E2),
            D.right_mark(C, A, B, 16), D.right_mark(Ept, Dp, B, 13),
            dot(Dp), dot(Ept),
            lab(A, "A", -6, -10), lab(B, "B", 13, 12), lab(C, "C", -13, 14),
            lab(Dp, "D", 0, 22), lab(Ept, "E", 14, -8),
            D.text((Dp[0] + B[0]) / 2, 208, "7", 15),
            dim_h(252, C[0], B[0], "BC=12")]
    return D.svg(356, 290, "".join(body))


def fig_133_q4():
    # AB 的垂直平分线交 AB 于 D、交 BC 于 E，连接 AE；AC=6、BC=10
    A, B, C = (210, 110), (46, 228), (346, 228)
    Dp = mid(A, B)
    d = unit((-(B[1] - A[1]), B[0] - A[0]))
    Ept = ray_hit(Dp, d, B, C)
    top = add(Dp, unit(sub(Ept, Dp)), -42)
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            seg(top, Ept, E2), seg(A, Ept, E2),
            D.right_mark(Dp, A, Ept, 13),
            D.tick(A, Dp, length=7), D.tick(Dp, B, length=7),
            dot(Dp), dot(Ept),
            lab(A, "A", 0, -13), lab(B, "B", -13, 13), lab(C, "C", 13, 13),
            lab(Dp, "D", -22, -4), lab(Ept, "E", 0, 23),
            D.text(292, 150, "AC=6", 15),
            dim_h(262, B[0], C[0], "BC=10")]
    return D.svg(384, 292, "".join(body))


def fig_273_q4():
    # D 在 BC 上 BD:DC=1:2，E 为 AD 中点，BE 延长交 AC 于 F
    A, B, C = (150, 42), (46, 228), (342, 228)
    Dp = (B[0] + (C[0] - B[0]) / 3, 228)
    Ept = mid(A, Dp)
    Fpt = ray_hit(B, sub(Ept, B), A, C)
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            seg(A, Dp, E2), seg(B, Fpt, E2),
            D.tick(A, Ept, length=7), D.tick(Ept, Dp, length=7),
            dot(Dp), dot(Ept), dot(Fpt),
            lab(A, "A", 0, -13), lab(B, "B", -13, 13), lab(C, "C", 13, 13),
            lab(Dp, "D", 0, 23), lab(Ept, "E", -16, 2), lab(Fpt, "F", 16, 0),
            D.text((B[0] + Dp[0]) / 2, 252, "1份", 15),
            D.text((Dp[0] + C[0]) / 2, 252, "2份", 15)]
    return D.svg(380, 268, "".join(body))


def fig_183_q5():
    # ▱ABCD，AB=5、BC=8，AE 平分 ∠BAD 交 BC 于 E（EC 不标）
    A, B = (66, 216), (166, 216)       # AB=5（20px/单位）
    Dp, C = (114, 63), (214, 63)       # BC=8：向量 (48,-153) 长 160
    Ept = ray_hit(A, bisector_dir(A, B, Dp), B, C)
    body = [D.poly([A, B, C, Dp], F1),
            seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            seg(A, Ept, E2), dot(Ept),
            lab(A, "A", -12, 14), lab(B, "B", 10, 16),
            lab(C, "C", 12, -8), lab(Dp, "D", -10, -10),
            lab(Ept, "E", 16, 4),
            D.text((A[0] + B[0]) / 2, 240, "5", 15),
            D.text(74, 144, "8", 15, "end")]
    return D.svg(288, 258, "".join(body))


def fig_186_q5():
    # 矩形对角线交于 O，AE⊥BD 于 E，∠DAE=3∠BAE（矩形比例按此关系落点，不标角度）
    A, B, C, Dp = (96, 30), (186, 30), (186, 247), (96, 247)
    O = mid(A, C)
    bd = sub(Dp, B)
    t = ((A[0] - B[0]) * bd[0] + (A[1] - B[1]) * bd[1]) / (bd[0] ** 2 + bd[1] ** 2)
    Ept = add(B, bd, t)
    body = [D.poly([A, B, C, Dp], F1),
            seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            seg(A, C, TH), seg(B, Dp, TH), seg(A, Ept, E2),
            D.right_mark(Ept, A, Dp, 13), dot(O), dot(Ept),
            lab(A, "A", -11, -6), lab(B, "B", 11, -6),
            lab(C, "C", 12, 15), lab(Dp, "D", -12, 15),
            lab(O, "O", 15, 4), lab(Ept, "E", 24, 14)]
    return D.svg(232, 282, "".join(body))


# ---------------------------------------------------------------- 方位/仰俯角/影长/投影
def fig_279_q5():
    # A 在 B 正西，灯塔 C 在 A 北偏东 45°、B 北偏西 45°，AB=20 海里（距离不标）
    A, B = (86, 216), (306, 216)
    C = (196, 106)
    body = [seg(A, B),
            seg(A, (A[0], 66), TH), seg(B, (B[0], 66), TH),
            arrow((A[0], 92), (A[0], 58), "cnm_279_q5a", TH),
            arrow((B[0], 92), (B[0], 58), "cnm_279_q5b", TH),
            seg(A, C, E2), seg(B, C, E2), dot(A), dot(B), dot(C),
            D.angle_arc((A[0], 120), A, C, r=42, label="45°", size=15, extra=22),
            D.angle_arc(C, B, (B[0], 120), r=42, label="45°", size=15, extra=22),
            D.text(A[0], 44, "北", 16), D.text(B[0], 44, "北", 16),
            lab(A, "A", -13, 14), lab(B, "B", 13, 14), lab(C, "C", 0, -14),
            D.text((A[0] + B[0]) / 2, 242, "20 海里", 15)]
    return D.svg(392, 262, "".join(body))


def fig_279_q3():
    # 眼睛离地 1.6 m，离旗杆 30 m，仰角 45°（旗杆高不标）
    gy = 238
    eye = (84, gy - 34)
    pole_x = 240
    top = (pole_x, eye[1] - (pole_x - eye[0]))   # 仰角严格 45°
    body = [ground(30, 286, gy),
            seg((pole_x, gy), top), D.poly([top, (pole_x + 34, 56), (pole_x, 68)], F2),
            seg((84, gy), eye, E2), dot(eye),
            seg(eye, (pole_x, eye[1]), DS), seg(eye, top, E2),
            D.angle_arc((pole_x, eye[1]), eye, top, r=52, label="45°", size=15, extra=24),
            dim_v(64, eye[1], gy, "1.6 m"),
            dim_h(gy + 18, 84, pole_x, "30 m")]
    return D.svg(306, 292, "".join(body))


def fig_279_q4():
    # 楼高 24 m，楼顶看地面点 A 俯角 α，tanα=3/4（水平距离不标）
    gy = 240
    bx = 112
    top = (bx + 26, 56)          # 视线起于楼顶右角，不穿楼体
    A = (top[0] + 245, gy)       # 184/dx=3/4
    body = [ground(36, 412, gy),
            D.poly([(bx - 34, gy), (bx + 26, gy), (bx + 26, 56), (bx - 34, 56)], F1),
            seg((bx - 34, gy), (bx - 34, 56)), seg((bx - 34, 56), (bx + 26, 56)),
            seg((bx + 26, 56), (bx + 26, gy)),
            seg(top, (396, 56), DS), seg(top, A, E2), dot(top), dot(A),
            D.angle_arc((396, 56), top, A, r=64, label="α", size=17, extra=22),
            dim_v(bx - 52, 56, gy, "24 m"),
            lab(A, "A", 6, 25),
            D.text(278, 96, "tanα=3/4", 15)]
    return D.svg(432, 276, "".join(body))


def fig_274_q4():
    # 旗杆影子落在墙上离地 2 m，杆底到墙 6 m；1 m 竹竿影长 0.5 m（杆高不标）
    gy = 244
    pole_x, wall_x = 92, 308
    top = (pole_x, 44)
    wall_pt = (wall_x, gy - 44)          # 离地 2 m（22px/m）
    body = [ground(34, 362, gy),
            seg((pole_x, gy), top), D.poly([top, (pole_x + 32, 54), (pole_x, 66)], F2),
            seg((wall_x, gy), (wall_x, 84), E),
            seg((wall_x, 84), (wall_x + 30, 84), TH),
            seg((wall_x + 30, 84), (wall_x + 30, gy), TH),
            seg(top, wall_pt, E2), dot(wall_pt),
            D.text(212, 40, "同一时刻：1 m 竹竿影长 0.5 m", 14),
            seg((wall_x + 44, wall_pt[1]), (wall_x + 44, gy), TH) + seg((wall_x + 39, wall_pt[1]), (wall_x + 49, wall_pt[1]), TH) + seg((wall_x + 39, gy), (wall_x + 49, gy), TH) + D.text(wall_x + 53, (wall_pt[1] + gy) / 2 + 5, "2 m", 15, "start"),
            dim_h(gy + 34, pole_x, wall_x, "6 m")]
    return D.svg(402, 306, "".join(body))


def fig_274_q3():
    # 平面镜测树高：眼离地 1.5 m，离镜 3 m，镜到树根 12 m（树高不标）
    gy = 240
    eye = (84, gy - 24)          # 16px/m：眼高 1.5m
    mirror = (132, gy)           # 人镜距 3m
    tree_x = 324                 # 镜树距 12m
    top = (tree_x, gy - 96)      # 入射/反射角相等，光线达树顶
    body = [ground(30, 382, gy),
            seg((84, gy), eye, E2), dot(eye),
            seg((112, gy - 3), (152, gy - 3), E),
            seg(eye, mirror, E2), seg(mirror, top, E2),
            seg((tree_x, gy), (tree_x, 174)),
            D.circ(tree_x, 174, 30, F1), D.circ(tree_x, 174, 30, E2),
            dim_v(60, eye[1], gy, "1.5 m"),
            dim_h(gy + 18, 84, 132, "3 m"),
            dim_h(gy + 18, 132, tree_x, "12 m")]
    return D.svg(412, 288, "".join(body))


def fig_281_q5():
    # 路灯 P 高 6 m，人高 1.5 m，离灯柱底 6 m（影长不标；按比例落点）
    gy = 246
    lamp_x, man_x = 84, 264
    P = (lamp_x, gy - 180)
    head = (man_x, gy - 45)
    shadow_end = (man_x + 60, gy)
    body = [ground(30, 368, gy),
            seg((lamp_x, gy), P), dot(P, 5),
            seg((man_x, gy), head, E), dot(head, 6),
            seg(P, shadow_end, E2),
            seg((man_x, gy), shadow_end, E),
            lab(P, "P", -14, -6),
            dim_v(lamp_x - 26, P[1], gy, "6 m"),
            D.text(man_x - 10, gy - 22, "1.5 m", 15, "end"),
            dim_h(gy + 18, lamp_x, man_x, "6 m")]
    return D.svg(392, 292, "".join(body))


def fig_282_q5():
    # 矩形 AB=4、AD=3，AD∥投影面，AB 与投影面成 60°，投影线⊥投影面（投影面积不标）
    # 投影面为右侧竖直面；原矩形在左前方，虚线为投影线，面上为正投影（宽按 cos60° 收缩）
    # 投影面外框（斜置示意）
    plane = [(238, 36), (356, 62), (356, 252), (238, 226)]
    # 正投影矩形（在投影面内，AD 方向竖直长 3，另一边为 AB 的投影）
    a2, b2, c2, d2 = (262, 96), (322, 108), (322, 204), (262, 192)
    # 原矩形：A、B 沿投影线方向（垂直投影面，图面左下）平移，AB 本身与投影面成 60°
    A = (92, 140)
    Dp = (92, 236)                       # AD=3 竖直（32px/单位）
    B = (196, 96)                        # AB=4，方向与投影面夹角按 60° 示意
    C = (196, 192)
    body = [D.poly(plane, F1), D.poly(plane, TH),
            D.text(330, 44, "投影面", 15),
            D.poly([a2, b2, c2, d2], F2),
            seg(a2, b2, E2), seg(b2, c2, E2), seg(c2, d2, E2), seg(d2, a2, E2),
            seg(A, a2, DS), seg(B, b2, DS), seg(C, c2, DS), seg(Dp, d2, DS),
            D.poly([A, B, C, Dp], F1),
            seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            lab(A, "A", -12, 2), lab(B, "B", 4, -12),
            lab(C, "C", -14, -8), lab(Dp, "D", -12, 14),
            D.text(mid(A, B)[0] - 6, mid(A, B)[1] - 14, "4", 15),
            D.text(A[0] - 16, (A[1] + Dp[1]) / 2 + 5, "3", 15),
            D.text(132, 40, "AB 与投影面成 60°", 15)]
    return D.svg(386, 282, "".join(body))


def fig_141_q3():
    # A、B 在 l 同侧，A′ 为 A 关于 l 的对称点，A′B=9，P 在 l 上运动（P 取非最优一般位置）
    l_y = 168
    A, B = (110, 62), (292, 84)
    Ap = (110, 2 * l_y - 62)
    P = (168, l_y)
    body = [seg((36, l_y), (356, l_y)), lab((356, l_y), "l", 12, 16),
            seg(A, Ap, DS), seg(Ap, B, DS),
            seg(P, A, TH), seg(P, B, TH),
            D.tick(A, (110, l_y), length=7), D.tick((110, l_y), Ap, length=7),
            D.right_mark((110, l_y), A, (200, l_y), 13),
            dot(A), dot(B), dot(Ap), dot(P),
            lab(A, "A", 0, -13), lab(B, "B", 0, -13),
            lab(Ap, "A′", 0, 23), lab(P, "P", 0, 22),
            D.text(228, 238, "A′B=9", 15)]
    return D.svg(392, 308, "".join(body))


# ---------------------------------------------------------------- 旋转/平移/对称/平行线分线段
def fig_244_q4():
    # △ABC 绕 C 旋转得 △A′B′C，A′ 落在 AB 上，∠A=70°（旋转角不标）
    A, B = (58, 222), (348, 222)
    C = polar(A, -70, 192)
    # A′ 在 AB 上且 CA′=CA
    dx = math.sqrt(192 ** 2 - (222 - C[1]) ** 2)
    Ap = (C[0] + dx, 222)
    # B′：B 绕 C 按 ∠ACA′ 同向旋转
    ang = math.atan2(Ap[1] - C[1], Ap[0] - C[0]) - math.atan2(A[1] - C[1], A[0] - C[0])
    v = sub(B, C)
    Bp = (C[0] + v[0] * math.cos(ang) - v[1] * math.sin(ang),
          C[1] + v[0] * math.sin(ang) + v[1] * math.cos(ang))
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            D.poly([Ap, Bp, C], F2), seg(Ap, Bp, DS), seg(Bp, C, DS), seg(C, Ap, E2),
            dot(Ap), dot(Bp),
            D.angle_arc(B, A, C, r=40, label="70°", size=15, extra=22),
            lab(A, "A", -12, 14), lab(B, "B", 12, 14), lab(C, "C", -6, -13),
            lab(Ap, "A′", 0, 23), lab(Bp, "B′", 14, 2)]
    return D.svg(468, 262, "".join(body))


def fig_247_q2():
    # 正方形 ABCD，△ADF 绕 A 旋转 90° 使 AD 与 AB 重合，F 的对应点 F′，DF=3（BF′ 不标）
    A, B, C, Dp = (84, 84), (264, 84), (264, 264), (84, 264)
    F = (84 + 54, 264)                   # DF=3（18px/单位）
    Fp = (264, 84 - 54)
    body = [seg(A, B), seg(B, C), seg(C, Dp), seg(Dp, A),
            D.poly([A, Dp, F], F2), seg(A, F, E2),
            D.poly([A, B, Fp], F1), seg(A, Fp, DS), seg(B, Fp, DS),
            dot(F), dot(Fp),
            lab(A, "A", -12, -8), lab(B, "B", 12, -8),
            lab(C, "C", 12, 15), lab(Dp, "D", -12, 15),
            lab(F, "F", 0, 23), lab(Fp, "F′", 16, 2),
            D.text((Dp[0] + F[0]) / 2, 248, "3", 15)]
    return D.svg(312, 300, "".join(body))


def fig_072_q5():
    # △ABC 沿 BC 平移 3 cm 得 △DEF，B、C、E、F 共线，BC=10 cm（BF/EC 不标）
    B, C = (52, 224), (232, 224)
    Ept, F = (106, 224), (286, 224)
    A, Dp = (112, 72), (166, 72)
    body = [D.poly([A, B, C], F1), seg(A, B), seg(B, C), seg(C, A),
            D.poly([Dp, Ept, F], F2), seg(Dp, Ept, E2), seg(Ept, F, E2), seg(F, Dp, E2),
            arrow((60, 282), (98, 282), "cnm_072_q5", TH),
            D.text(79, 304, "3 cm", 14),
            dim_h(256, B[0], C[0], "BC=10 cm"),
            lab(A, "A", 0, -13), lab(B, "B", -11, 15), lab(C, "C", 0, 23),
            lab(Dp, "D", 0, -13), lab(Ept, "E", 0, 23), lab(F, "F", 11, 15)]
    return D.svg(330, 320, "".join(body))


def fig_269_q3():
    # l1∥l2∥l3，a 交于 A、B、C，b 交于 D、E、F；AB=3、BC=6、DE=4（EF 不标，间距按比例）
    ys = [64, 118, 226]
    A, B, C = (96, ys[0]), (124, ys[1]), (180, ys[2])
    Dp, Ept, F = (252, ys[0]), (282, ys[1]), (342, ys[2])
    body = []
    for i, y in enumerate(ys):
        body.append(seg((40, y), (372, y), E2))
        body.append(lab((372, y), "l%d" % (i + 1), 16, 5, 15, "start"))
        body.append(par_mark((40, y), (372, y), 0.52))
    body += [seg((82.5, 38), (193.5, 252)), seg((238, 38), (356, 252)),
             dot(A), dot(B), dot(C), dot(Dp), dot(Ept), dot(F),
             lab(A, "A", -22, -8), lab(B, "B", 16, -10), lab(C, "C", -14, 16),
             lab(Dp, "D", 14, -6), lab(Ept, "E", 16, -10), lab(F, "F", -16, 18),
             D.text(96, 96, "3", 15), D.text(132, 178, "6", 15),
             D.text(252, 96, "4", 15)]
    return D.svg(416, 272, "".join(body))


def fig_136_q5():
    # A(-2,3)，B/C 为对称点（只画坐标轴与 A，不画网格/B/C，防数格读面积）
    o = (196, 150)
    s = 38
    A = (o[0] - 2 * s, o[1] - 3 * s)
    B = (o[0] - 2 * s, o[1] + 3 * s)
    C = (o[0] + 2 * s, o[1] - 3 * s)
    body = [arrow((36, o[1]), (362, o[1]), "cnm_136_q5x", E2),
             arrow((o[0], 278), (o[0], 16), "cnm_136_q5y", E2),
             seg(A, (A[0], o[1]), DS), seg(A, (o[0], A[1]), DS),
             dot(A),
             lab(A, "A(-2,3)", -8, -12, 15, "end"),
             D.text(366, o[1] + 18, "x", 16), D.text(o[0] + 14, 26, "y", 16),
             lab(o, "O", -15, -8, 15)]
    return D.svg(392, 300, "".join(body))


def fig_058_q5():
    # ∠AOB=70°、∠BOC=30°，OC 在 ∠AOB 外/内两种位置并列（∠AOC 不标）
    body = []
    for k, (ox, oc_deg) in enumerate([(96, 30), (292, -30)]):
        O = (ox, 172)
        A = polar(O, -70, 138)
        B = polar(O, 0, 138)
        C = polar(O, oc_deg, 138)
        body += [seg(O, A), seg(O, B), seg(O, C, E2), dot(O)]
        if k == 0:
            body.append(D.angle_arc(B, O, A, r=44, label="70°", size=14, extra=20))
        else:
            # OC 在角内时弧标易误读，改弧无标+图下注 ∠AOB=70°
            body.append(arc_path(O, 44, -70, 0))
            body.append(D.text(ox + 30, 240, "∠AOB=70°", 14))
        body += [D.angle_arc(C, O, B, r=74, label="30°", size=14, extra=18)]
        body += [
                 lab(O, "O", -12, 16), lab(A, "A", 2, -12),
                 lab(B, "B", 13, 6), lab(C, "C", 10, 14 if k == 0 else -12),
                 D.text(ox + 30, 262, "(%d)" % (k + 1), 15)]
    return D.svg(472, 282, "".join(body))


# ---------------------------------------------------------------- 停车设计
def _parking(angle, line_len_label, qid, perp_label=None, road_label=None, gy=232):
    """斜列式车位：行车道为下方横线，车位线与行车道成 angle°。"""
    dx = 118 * math.cos(math.radians(angle))
    dy = 118 * math.sin(math.radians(angle))
    feet = [86, 86 + 92, 86 + 184]
    body = [seg((30, gy), (392, gy), E),
            D.text(360, gy + 24, "行车道", 15)]
    tops = []
    for fx in feet:
        top = (fx + dx, gy - dy)
        tops.append(top)
        body.append(seg((fx, gy), top))
    body.append(seg(tops[0], tops[-1], TH))
    # 角度标记（第一条车位线与行车道）
    body.append(D.angle_arc((feet[0] + 70, gy), (feet[0], gy), tops[0],
                            r=46, label="%d°" % angle, size=15, extra=16))
    if line_len_label:
        m = mid((feet[1], gy), tops[1])
        body.append(D.text(m[0] + 26, m[1], line_len_label, 15, "start"))
    if perp_label:
        # 相邻车位线间垂直距离：从第二条线足向第一条线作垂线段
        a = (feet[0], gy)
        d = unit(sub(tops[0], a))
        p = (feet[1], gy)
        t = (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]
        foot = add(a, d, t)
        body.append(seg(p, foot, DS))
        body.append(D.right_mark(foot, p, tops[0], 12))
        body.append(D.text(mid(p, foot)[0] - 34, mid(p, foot)[1] - 22,
                           perp_label, 15))
        # 沿行车道占用长度括号（待求，标 ?）
        body.append(dim_h(gy + 16, feet[0], feet[1], "?"))
    if road_label:
        body.append(dim_h(gy + 16, feet[0], feet[-1], road_label))
    return D.svg(422, gy + 54, "".join(body))


def fig_290_q1():
    # 车位线长 5 m，与行车道成 60°（深度不标）
    return _parking(60, "5 m", "cnm_290_q1", gy=176)


def fig_290_q2():
    # 车位线长 6 m，与行车道成 30°（深度不标）
    return _parking(30, "6 m", "cnm_290_q2", gy=150)


def fig_290_q3():
    # 相邻车位线平行，垂直距离 2.5 m，与行车道成 30°（沿道长度不标）
    return _parking(30, None, "cnm_290_q3", perp_label="2.5 m", gy=118)


def fig_290_q5():
    # 40 m 路边：垂直式 vs 斜列式 30°（示意画法，省略号表示未画全，不可数个数）
    gy = 216
    body = [seg((28, gy), (452, gy), E), D.text(420, gy + 26, "行车道", 15),
            D.text(112, 40, "垂直式", 16), D.text(348, 40, "斜列式 30°", 16)]
    for i in range(5):                      # 垂直式车位线（示意）
        x = 52 + i * 40
        body.append(seg((x, gy), (x, gy - 104)))
    body.append(seg((52, gy - 104), (212, gy - 104), TH))
    body.append(D.text(112, gy - 122, "车位宽 2.5 m", 14))
    dx = 118 * math.cos(math.radians(30))
    dy = 118 * math.sin(math.radians(30))
    tops = []
    for i in range(3):                      # 斜列式车位线（示意）
        fx = 252 + i * 52
        top = (fx + dx, gy - dy)
        tops.append(top)
        body.append(seg((fx, gy), top))
    body.append(seg(tops[0], tops[-1], TH))
    body.append(D.text(228, gy - 52, "…", 20))
    body.append(D.text(478, gy - 52, "…", 20))
    body.append(D.text(240, gy + 30, "路边长 40 m", 15))
    return D.svg(504, 282, "".join(body))


FIGURES = {
    "cnm_070_q4": fig_070_q4,
    "cnm_069_q5": fig_069_q5,
    "cnm_192_q3": fig_192_q3,
    "cnm_192_q4": fig_192_q4,
    "cnm_127_q3": fig_127_q3,
    "cnm_134_q1": fig_134_q1,
    "cnm_134_q4": fig_134_q4,
    "cnm_114_q5": fig_114_q5,
    "cnm_128_q5": fig_128_q5,
    "cnm_279_q5": fig_279_q5,
    "cnm_279_q3": fig_279_q3,
    "cnm_279_q4": fig_279_q4,
    "cnm_274_q4": fig_274_q4,
    "cnm_274_q3": fig_274_q3,
    "cnm_281_q5": fig_281_q5,
    "cnm_282_q5": fig_282_q5,
    "cnm_141_q3": fig_141_q3,
    "cnm_064_q5": fig_064_q5,
    "cnm_186_q5": fig_186_q5,
    "cnm_244_q4": fig_244_q4,
    "cnm_247_q2": fig_247_q2,
    "cnm_072_q5": fig_072_q5,
    "cnm_269_q3": fig_269_q3,
    "cnm_273_q4": fig_273_q4,
    "cnm_133_q4": fig_133_q4,
    "cnm_128_q4": fig_128_q4,
    "cnm_183_q5": fig_183_q5,
    "cnm_136_q5": fig_136_q5,
    "cnm_058_q5": fig_058_q5,
    "cnm_290_q1": fig_290_q1,
    "cnm_290_q2": fig_290_q2,
    "cnm_290_q3": fig_290_q3,
    "cnm_290_q5": fig_290_q5,
}


def build_figures():
    return {qid: fn() for qid, fn in FIGURES.items()}



def main():
    figs = build_figures()
    assert len(figs) == 33, len(figs)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qpath = os.path.join(root, "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    missing = [qid for qid in figs if qid not in by_id]
    assert not missing, missing
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write(chr(10))
    print("已写入 %d 道题的 figure（初中数学）" % len(figs))


if __name__ == "__main__":
    main()
