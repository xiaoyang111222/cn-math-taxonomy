#!/usr/bin/env python3
"""P1 补图批次10 组A：初中数学15题原创内联SVG（自包含，不依赖仓库模块）。

选题：七至九年级数学（cnm_数字 topic）当前无 figure、选项亦无图的题，
几何/圆/坐标/函数构型优先。严格预筛剔除：概念判别图即答案
（判定依据、位置关系结论、象限/截距/交点/顶点纯读数）、按比例可量
出答案、多解被单图定死（等腰两边分类、共线多值、内角分类等）、
纯公式计算、计数题画被数对象（如公共点个数、对称轴条数不画出）。

只画题干给定构型与给定量，待求量只标字母/问号，不把答案数值/结论
画进图；待求相关长度与角度示意失真（角平分线两侧画得不等、给定角
度数与屏幕角度不符、坐标距离不成比例、正方形透视压扁、矩形长宽比
失真、跑道/圆的线距失真）并注明「示意图」，防按图量出答案。
174 不标直角位置，保留第三边平方的两种可能，不被单图定死。
全部 currentColor，字号15-18，viewBox留白。
箭头 marker id 带 b10a_ 前缀，全局唯一。

用法：
  python3 fig_batch10_a.py                 # 干跑：打印清单并校验
  python3 fig_batch10_a.py --preview PATH  # 生成预览 HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 Mac 公开仓 questions.json，仅供预览核对，不进 SVG。
META = {
    "cnm_058_q1": ("OC 平分 ∠AOB=80°，∠AOC 多大？（单位：度，只填数值）", "40"),
    "cnm_058_q2": ("∠AOB=30°，∠BOC=45°，射线 OB 在 ∠AOC 的内部，则 ∠AOC 是多少度？", "75"),
    "cnm_061_q1": ("400 m 跑道一圈，直道长 100 m，两个弯道合计长度？（一圈由两段相同的直道和两个相同的弯道组成，每段直道长 100 m；单位：m，只填数值）", "200"),
    "cnm_062_q1": ("两条直线相交，若一个角为 70°，它的邻补角是多少？（单位：度，只填数值）", "110"),
    "cnm_073_q2": ("点 A(1,2) 向右平移 3 个单位得到点 A′，求 A′ 的坐标。（依次填横坐标、纵坐标，用逗号隔开）", "4，2"),
    "cnm_086_q3": ("点 A(3, -2) 平移后得到点 A'(-1, 1)，这是先向左平移 a 个单位，再向上平移 b 个单位（a、b 均为正数），求 a，b（依次写 a、b，用逗号隔开）。", "4，3"),
    "cnm_121_q2": ("△ABC≌△DEF，∠B=70°，则 ∠E 是多少度？", "70"),
    "cnm_174_q4": ("直角三角形的两边长分别为 3 和 4，求第三边长的平方的所有可能值，从小到大依次作答，用逗号隔开。", "7，25"),
    "cnm_175_q4": ("在用 (a+b)² 的拼图证明勾股定理时，若 a+b=7，ab=12，则 c²=a²+b² 的值是多少？", "25"),
    "cnm_191_q2": ("正方形的一条对角线与它的一边所成的角是多少度？（只填数字）", "45"),
    "cnm_230_q2": ("点 (2,m) 在抛物线 y=-2x² 上，求 m 的值。", "-8"),
    "cnm_237_q1": ("y=k/x 的图象过点 (2,3)，k 是多少？", "6"),
    "cnm_249_q3": ("点 P(a,3) 与点 Q(-2,b) 关于原点对称，求 a+b 的值。", "-1"),
    "cnm_260_q5": ("⊙O 的半径为 5，圆心 O 到直线 l 的距离 d=2m+1（m 为整数，且 d≥0），若 l 与⊙O 相交，求 m 的最大值。", "1"),
    "cnm_291_q3": ("图纸的比例尺为 1∶200，图上一块矩形空地长 5 cm、宽 3 cm，则实际面积是多少 m²？", "60"),
}

# 答案数值不得出现在 SVG 文本中（题干已给的数值不在此列，如
# 073 的 2、086 的 3、121 的 70、260 的 1（在 d=2m+1 中给定）
# 均为题干给定，故不列）。
ANSWER_TOKENS = {
    "cnm_058_q1": ["40"], "cnm_058_q2": ["75"], "cnm_061_q1": ["200"],
    "cnm_062_q1": ["110"], "cnm_073_q2": ["4"], "cnm_086_q3": ["4"],
    "cnm_174_q4": ["7", "25"], "cnm_175_q4": ["25"],
    "cnm_191_q2": ["45"], "cnm_230_q2": ["-8", "−8"],
    "cnm_237_q1": ["6"], "cnm_249_q3": ["-1", "−1"],
    "cnm_291_q3": ["60"],
}
FORBIDDEN = ["<script", "<image", "<foreignobject", "<use", "href", "xlink"]


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def svg(w, h, body, marker_id=None):
    defs = ""
    if marker_id:
        defs = ('<defs><marker id="%s" viewBox="0 0 10 10" refX="8" refY="5" '
                'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>'
                % marker_id)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" '
            'role="img">%s%s</svg>' % (n(w), n(h), defs, body))


def line(a, b, sw=2.6, dash=None, marker=None, opacity=None):
    s = ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor" '
         'stroke-width="%s" stroke-linecap="round"'
         % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw)))
    if dash:
        s += ' stroke-dasharray="%s"' % dash
    if opacity:
        s += ' stroke-opacity="%s"' % opacity
    if marker:
        s += ' marker-end="url(#%s)"' % marker
    return s + "/>"


def thin(a, b, dash=None, marker=None):
    return line(a, b, 1.8, dash, marker)


def poly(pts, opacity="0.08"):
    return ('<polygon points="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
            % (" ".join("%s,%s" % (n(x), n(y)) for x, y in pts), opacity))


def outline(pts, close=True):
    seq = list(pts) + ([pts[0]] if close else [])
    return "".join(line(seq[i], seq[i + 1]) for i in range(len(seq) - 1))


def circ(o, r, sw=2.6):
    return ('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" '
            'stroke-width="%s"/>' % (n(o[0]), n(o[1]), n(r), n(sw)))


def dot(p, r=3.8):
    return ('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>'
            % (n(p[0]), n(p[1]), n(r)))


def text(x, y, s, size=16, anchor="middle"):
    return ('<text x="%s" y="%s" font-size="%s" fill="currentColor" '
            'text-anchor="%s" font-family="sans-serif">%s</text>'
            % (n(x), n(y), n(size), anchor, html.escape(s)))


def lab(p, s, dx=0, dy=0, size=18):
    return text(p[0] + dx, p[1] + dy, s, size)


def unit(dx, dy):
    d = math.hypot(dx, dy)
    return (dx / d, dy / d)


def mid(a, b, t=0.5):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def seg_lab(a, b, s, dist=20, t=0.5, size=16, side=1):
    ux, uy = unit(b[0] - a[0], b[1] - a[1])
    m = mid(a, b, t)
    return text(m[0] - uy * side * dist, m[1] + ux * side * dist + size * 0.35, s, size)


def eq_ticks(a, b, count=1, t=0.5):
    ux, uy = unit(b[0] - a[0], b[1] - a[1])
    out = []
    for i in range(count):
        m = mid(a, b, t)
        cx, cy = m[0] + ux * (i - (count - 1) / 2) * 9, m[1] + uy * (i - (count - 1) / 2) * 9
        out.append(line((cx + uy * 7, cy - ux * 7), (cx - uy * 7, cy + ux * 7), 2.2))
    return "".join(out)


def right_mark(v, a, b, s=14):
    ua = unit(a[0] - v[0], a[1] - v[1])
    ub = unit(b[0] - v[0], b[1] - v[1])
    p1 = (v[0] + ua[0] * s, v[1] + ua[1] * s)
    p2 = (p1[0] + ub[0] * s, p1[1] + ub[1] * s)
    p3 = (v[0] + ub[0] * s, v[1] + ub[1] * s)
    return ('<polyline points="%s,%s %s,%s %s,%s" fill="none" stroke="currentColor" '
            'stroke-width="2"/>' % (n(p1[0]), n(p1[1]), n(p2[0]), n(p2[1]),
                                    n(p3[0]), n(p3[1])))


def angle_arc(a, v, c, r=30, label=None, size=16, extra=20, tick=False):
    a1 = math.atan2(a[1] - v[1], a[0] - v[0])
    a2 = math.atan2(c[1] - v[1], c[0] - v[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    p1 = (v[0] + r * math.cos(a1), v[1] + r * math.sin(a1))
    p2 = (v[0] + r * math.cos(a1 + d), v[1] + r * math.sin(a1 + d))
    sweep = 1 if d > 0 else 0
    out = ('<path d="M %s %s A %s %s 0 0 %d %s %s" fill="none" '
           'stroke="currentColor" stroke-width="2"/>'
           % (n(p1[0]), n(p1[1]), n(r), n(r), sweep, n(p2[0]), n(p2[1])))
    am = a1 + d / 2
    if tick:
        out += line((v[0] + (r - 6) * math.cos(am), v[1] + (r - 6) * math.sin(am)),
                    (v[0] + (r + 6) * math.cos(am), v[1] + (r + 6) * math.sin(am)), 2.2)
    if label:
        out += text(v[0] + (r + extra) * math.cos(am),
                    v[1] + (r + extra) * math.sin(am) + size * 0.35, label, size)
    return out


def polar(o, r, deg):
    a = math.radians(deg)
    return (o[0] + r * math.cos(a), o[1] - r * math.sin(a))


def axes(o, x1, x2, y1, y2, marker, o_dx=-14, o_dy=20):
    return (thin((x1, o[1]), (x2, o[1]), marker=marker)
            + thin((o[0], y2), (o[0], y1), marker=marker)
            + text(x2 - 4, o[1] + 22, "x", 16)
            + text(o[0] + 16, y1 + 14, "y", 16)
            + lab(o, "O", o_dx, o_dy, 17))


def caption(w, h, s):
    return text(w / 2, h - 12, s, 16)


def curve(d, sw=2.6):
    return ('<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" '
            'stroke-linecap="round"/>' % (d, n(sw)))


# ------------------------------------------------------------------ 角与跑道（七上）
def g_058_q1():
    # OC平分∠AOB=80°（等角记号为题干给定），屏幕总角68°为锐角、
    # ∠AOC=38°≠∠COB=30°失真，∠AOC=?
    O = (130, 258)
    A = polar(O, 172, 79)
    C = polar(O, 172, 41)
    B = polar(O, 208, 11)
    body = [line(O, A), line(O, C, 2.4), line(O, B),
            angle_arc(A, O, C, 56, "?", 17, extra=26, tick=True),
            angle_arc(C, O, B, 56, None, tick=True),
            lab(O, "O", -18, 14), lab(A, "A", -10, -14),
            lab(C, "C", 12, -16), lab(B, "B", 10, 8),
            caption(400, 316, "OC 平分 ∠AOB=80°，∠AOC=？（示意图）")]
    return svg(400, 316, "".join(body))


def g_058_q2():
    # ∠AOB=30°屏幕36°、∠BOC=45°屏幕50°失真，总角86°为锐角，
    # OB在∠AOC内，∠AOC=?
    O = (140, 256)
    A = polar(O, 178, 92)
    B = polar(O, 188, 56)
    C = polar(O, 208, 6)
    body = [line(O, A), line(O, B, 2.4), line(O, C),
            angle_arc(A, O, B, 60, "30°", 15, extra=30),
            angle_arc(B, O, C, 60, "45°", 15, extra=30),
            lab(O, "O", -18, 14), lab(A, "A", -12, -12),
            lab(B, "B", -4, -18), lab(C, "C", 18, 6),
            caption(400, 318, "OB 在 ∠AOC 内部，∠AOC=？（示意图）")]
    return svg(400, 318, "".join(body))


def g_061_q1():
    # 跑道：两段直道各100m、两弯道合计=?，一圈400m；直道与弯道
    # 屏幕长度不成真值比例失真
    body = [curve("M110,92 L290,92 A58,58 0 0 1 290,208 L110,208 "
                  "A58,58 0 0 1 110,92 Z", 3.0),
            text(200, 78, "直道 100 m", 16),
            text(200, 234, "直道 100 m", 16),
            text(200, 156, "弯道合计=？", 17),
            caption(400, 292, "跑道一圈 400 m（示意图）")]
    return svg(400, 292, "".join(body))


def g_062_q1():
    # 两直线相交，一角70°屏幕约58°（锐角）、邻补角屏幕约122°
    # （钝角）失真，邻补角=?
    O = (200, 150)
    p1, p2 = (64, 200), (336, 100)
    p3, p4 = (226, 28), (174, 272)
    body = [line(p1, p2), line(p3, p4), dot(O, 4),
            angle_arc(p3, O, p2, 52, "70°", 15, extra=32),
            angle_arc(p2, O, p4, 52, "?", 17, extra=28),
            caption(400, 316, "邻补角=？（示意图）")]
    return svg(400, 316, "".join(body))


# ------------------------------------------------------------------ 坐标平移（七下）
def g_073_q2():
    # A(1,2)向右平移3个单位，坐标距离不成比例失真、无网格，A′=?
    o = (120, 232)
    A, A2 = (190, 122), (302, 122)
    body = [axes(o, 40, 368, 36, 256, "b10a_073"),
            thin(A, (A2[0] - 8, A2[1]), dash="7 6", marker="b10a_073"),
            dot(A, 4.6), dot(A2, 4.6),
            text(A[0], A[1] + 26, "A(1,2)", 16),
            text(246, 102, "向右 3 个单位", 15),
            text(A2[0] + 6, A2[1] + 26, "A′=？", 17),
            caption(400, 306, "A′ 的坐标=？（示意图）")]
    return svg(400, 306, "".join(body), marker_id="b10a_073")


def g_086_q3():
    # A(3,-2)先向左a再向上b到A′(-1,1)，坐标距离不成比例失真、无网格
    o = (232, 152)
    A, M, A2 = (322, 238), (168, 238), (168, 78)
    body = [axes(o, 40, 368, 34, 272, "b10a_086"),
            thin(A, (M[0] + 7, M[1]), dash="7 6", marker="b10a_086"),
            thin(M, (A2[0], A2[1] + 7), dash="7 6", marker="b10a_086"),
            dot(A, 4.6), dot(A2, 4.6),
            text(A[0] - 8, A[1] + 30, "A(3,-2)", 15),
            text(276, 224, "向左 a", 15),
            text(124, 122, "向上 b", 15),
            text(168, 58, "A′(-1,1)", 15),
            caption(400, 322, "a=？，b=？（示意图）")]
    return svg(400, 322, "".join(body), marker_id="b10a_086")


# ------------------------------------------------------------------ 全等/勾股（八上、八下）
def g_121_q2():
    # 全等三角形保持尺寸全等，右三角形旋转50°放置，∠B=70°屏幕约62°
    # 失真，∠E=?
    A, B, C = (54, 252), (182, 252), (94, 86)
    D = (224, 166)
    th = math.radians(50)
    def rot(p):
        dx, dy = p[0] - A[0], p[1] - A[1]
        return (D[0] + dx * math.cos(th) - dy * math.sin(th),
                D[1] + dx * math.sin(th) + dy * math.cos(th))
    E, F = rot(B), rot(C)
    body = [poly([A, B, C]), outline([A, B, C]),
            poly([D, E, F]), outline([D, E, F]),
            angle_arc(C, B, A, 36, "70°", 15, extra=30),
            angle_arc(F, E, D, 36, "?", 17, extra=26),
            lab(A, "A", -16, 10), lab(B, "B", 16, 14), lab(C, "C", -6, -14),
            lab(D, "D", -18, 6), lab(E, "E", 18, 14), lab(F, "F", -4, -14),
            caption(400, 324, "△ABC≌△DEF，∠E=？（示意图）")]
    return svg(400, 324, "".join(body))


def g_174_q4():
    # 直角三角形两边3、4，不标直角位置（标了即定死哪边为斜边），
    # 3边画得长于4边失真，第三边平方的可能值=?
    A, B, C = (104, 246), (320, 246), (196, 82)
    body = [poly([A, B, C]), outline([A, B, C]),
            seg_lab(A, C, "3", 24, side=-1),
            seg_lab(B, C, "4", 26, side=1),
            seg_lab(A, B, "第三边=？", 26, side=1),
            caption(400, 314, "直角三角形，第三边长的平方=？（示意图）")]
    return svg(400, 314, "".join(body))


def g_175_q4():
    # (a+b)²拼图：外框边长a+b、内倾斜正方形边长c，a段画得约为b段
    # 两倍失真（不按a+b与ab的真值比例），c²=?
    sq = [(90, 48), (310, 48), (310, 268), (90, 268)]
    inner = [(240, 48), (310, 198), (160, 268), (90, 118)]
    body = [poly(sq), outline(sq), poly(inner, "0.14"), outline(inner),
            text(165, 36, "a", 17), text(275, 36, "b", 17),
            seg_lab(inner[0], inner[1], "c", 22, side=-1),
            caption(400, 322, "a+b=7，ab=12，c²=？（示意图）")]
    return svg(400, 322, "".join(body))


def g_191_q2():
    # 正方形透视斜置平行四边形（顶边右移38px，四边等长短杠示真
    # 等长），对角线与一边夹角屏幕约29°（非45°）失真，夹角=?
    A, B, C, D = (70, 242), (320, 242), (358, 82), (108, 82)
    body = [poly([A, B, C, D]), outline([A, B, C, D]), line(A, C, 2.4),
            eq_ticks(A, B), eq_ticks(B, C), eq_ticks(C, D), eq_ticks(D, A),
            angle_arc(B, A, C, 44, "?", 17, extra=26),
            caption(400, 306, "正方形对角线与一边所成的角=？（透视示意图）")]
    return svg(400, 306, "".join(body))


# ------------------------------------------------------------------ 函数（八下、九上）
def g_230_q2():
    # 抛物线y=-2x²开口向下（给定），点(2,m)在图象上，坐标距离不成
    # 比例失真、无网格，m=?
    o = (200, 92)
    P = (286, 166)  # 精确落在采样曲线 y=92+0.01*(x-200)**2 上
    pts = [(x, 92 + 0.01 * (x - 200) ** 2) for x in range(70, 331, 10)]
    path = "M" + " L".join("%s,%s" % (n(x), n(y)) for x, y in pts)
    body = [axes(o, 40, 368, 34, 272, "b10a_230"),
            curve(path, 3.0),
            thin(P, (P[0], o[1]), dash="6 5"),
            thin(P, (o[0], P[1]), dash="6 5"),
            dot(P, 4.6),
            text(86, 146, "y=-2x²", 16),
            text(322, 172, "(2,m)", 16),
            text(P[0], o[1] - 14, "2", 15),
            text(180, 172, "m", 16),
            caption(400, 322, "点在抛物线上，m=？（示意图）")]
    return svg(400, 322, "".join(body), marker_id="b10a_230")


def g_237_q1():
    # y=k/x图象过点(2,3)，双曲线位置示意失真、无网格，k=?
    o = (200, 160)
    P = (290, 110)
    body = [axes(o, 40, 368, 34, 282, "b10a_237"),
            curve("M228,42 C245,80 262,100 290,110 C315,119 340,126 358,130", 3.0),
            curve("M42,190 C82,194 128,208 158,238 C168,248 174,262 176,278", 3.0),
            dot(P, 4.6),
            text(P[0] + 34, P[1] - 14, "(2,3)", 16),
            text(104, 84, "y=k/x", 16),
            caption(400, 332, "图象过点 (2,3)，k=？（示意图）")]
    return svg(400, 332, "".join(body), marker_id="b10a_237")


# ------------------------------------------------------------------ 中心对称/圆/比例尺（九年级）
def g_249_q3():
    # P(a,3)与Q(-2,b)关于原点对称（共线为给定），OQ画得短于OP失真，
    # a+b=?
    o = (200, 156)
    P, Q = (306, 84), (140, 198)
    body = [axes(o, 40, 368, 34, 268, "b10a_249", o_dx=14, o_dy=20),
            thin(P, Q, dash="7 6"),
            dot(P, 4.6), dot(Q, 4.6),
            text(P[0] - 8, P[1] - 22, "P(a,3)", 15),
            text(Q[0] - 18, Q[1] + 32, "Q(-2,b)", 15),
            caption(400, 318, "关于原点对称，a+b=？（示意图）")]
    return svg(400, 318, "".join(body), marker_id="b10a_249")


def g_260_q5():
    # l与⊙O相交（给定）：lx=218穿圆（弦端约(218,69)/(218,223)），
    # 半径5，圆心到l距离d=2m+1屏幕54px、半径94px失真，m最大=?
    o, r = (152, 146), 94
    lx = 222
    foot = (lx, o[1])
    tip = polar(o, r, 215)
    body = [circ(o, r), line((lx, 36), (lx, 256), 2.6),
            thin(o, foot, dash="7 6"), line(o, tip, 2.4),
            right_mark(foot, o, (lx, 256), 12),
            dot(o, 4.2),
            text(186, 132, "d=2m+1", 15),
            seg_lab(o, tip, "半径 5", 26, side=1),
            lab(o, "O", 4, 28), text(236, 50, "l", 17),
            caption(400, 302, "l 与 ⊙O 相交，m 为整数，m 最大=？（示意图）")]
    return svg(400, 302, "".join(body))


def g_291_q3():
    # 图上矩形长5cm、宽3cm，屏幕长宽比约2.2:1（真值5:3）失真，
    # 比例尺1∶200，实际面积=?
    rect = [(76, 94), (288, 94), (288, 206), (76, 206)]
    body = [poly(rect), outline(rect),
            text(182, 76, "图上长 5 cm", 16),
            text(300, 144, "图上宽", 15, "start"),
            text(300, 166, "3 cm", 15, "start"),
            text(182, 156, "实际面积=？", 17),
            caption(400, 282, "比例尺 1∶200，实际面积=？ m²（示意图）")]
    return svg(400, 282, "".join(body))


FIGURES = {
    "cnm_058_q1": g_058_q1, "cnm_058_q2": g_058_q2, "cnm_061_q1": g_061_q1,
    "cnm_062_q1": g_062_q1, "cnm_073_q2": g_073_q2, "cnm_086_q3": g_086_q3,
    "cnm_121_q2": g_121_q2, "cnm_174_q4": g_174_q4, "cnm_175_q4": g_175_q4,
    "cnm_191_q2": g_191_q2, "cnm_230_q2": g_230_q2, "cnm_237_q1": g_237_q1,
    "cnm_249_q3": g_249_q3, "cnm_260_q5": g_260_q5, "cnm_291_q3": g_291_q3,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验（lint思路）：合法XML、viewBox、无外链/禁用标签、无硬编码
    颜色、marker id b10a_ 前缀且唯一且引用有定义、字号15-18、文本估算
    框在 viewBox 内留边距、文本中心两两距离、答案数值不入图、注明示意图。"""
    errors, warnings = [], []
    seen_markers = {}
    min_dist = None
    if len(out) != 15:
        errors.append("题数 %d != 15" % len(out))
    if set(out) != set(META):
        errors.append("FIGURES 与 META id 不一致")
    for qid, s in out.items():
        try:
            root = ET.fromstring(s)
        except ET.ParseError as e:
            errors.append("%s XML 不合法: %s" % (qid, e))
            continue
        vb = root.get("viewBox")
        if not vb:
            errors.append("%s 无 viewBox" % qid)
            continue
        _, _, w, h = (float(v) for v in vb.split())
        low = s.lower()
        probe = low.replace("http://www.w3.org/2000/svg", "")
        for bad in FORBIDDEN:
            if bad.lower() in probe:
                errors.append("%s 含禁用内容 %s" % (qid, bad))
        if "currentcolor" not in low:
            errors.append("%s 未用 currentColor" % qid)
        if re.search(r"#[0-9a-f]{3,8}\b|rgb\(|rgba\(", low):
            errors.append("%s 含硬编码颜色" % qid)
        for attr in re.findall(r'(?:stroke|fill)="([^"]+)"', s):
            if attr not in ("currentColor", "none"):
                errors.append("%s 非 currentColor 颜色 %s" % (qid, attr))
        if "示意图" not in s:
            errors.append("%s 未注明示意图" % qid)
        for mid in re.findall(r'<marker id="([^"]+)"', s):
            if not mid.startswith("b10a_"):
                errors.append("%s marker id %s 无 b10a_ 前缀" % (qid, mid))
            if mid in seen_markers:
                errors.append("marker id %s 重复（%s 与 %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r'url\(#([^)]+)\)', s):
            if 'id="%s"' % ref not in s:
                errors.append("%s 引用了未定义的 marker %s" % (qid, ref))
        texts = []
        for el in root.iter():
            if el.tag.endswith("}text") or el.tag == "text":
                x, y = float(el.get("x")), float(el.get("y"))
                size = float(el.get("font-size", 16))
                if not 15 <= size <= 18:
                    errors.append("%s 字号 %s 超出15-18" % (qid, size))
                content = el.text or ""
                tw = _text_width(content, size)
                x0, x1 = x - tw / 2, x + tw / 2
                if x0 < 2 or x1 > w - 2 or y - size < 2 or y > h - 2:
                    errors.append("%s 文本「%s」估算框越界 x[%.0f,%.0f] y=%.0f viewBox %.0fx%.0f"
                                  % (qid, content, x0, x1, y, w, h))
                texts.append((x, y, content))
        for tok in ANSWER_TOKENS.get(qid, []):
            for _, _, content in texts:
                if re.search(r'(?<![\d.])%s(?![\d.])' % re.escape(tok), content):
                    errors.append("%s 答案数值 %s 出现在SVG文本「%s」" % (qid, tok, content))
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                d = math.hypot(texts[i][0] - texts[j][0], texts[i][1] - texts[j][1])
                if min_dist is None or d < min_dist[0]:
                    min_dist = (d, qid, texts[i][2], texts[j][2])
                if d < 15:
                    warnings.append("%s 文本「%s」与「%s」中心距 %.1f"
                                    % (qid, texts[i][2], texts[j][2], d))
    return errors, warnings, min_dist


def write_preview(out, path):
    cards = []
    for qid, s in out.items():
        prompt, answer = META[qid]
        cards.append(
            '<figure style="display:inline-block;width:480px;vertical-align:top;'
            'margin:8px;border:1px solid #999;padding:10px;color:#111">'
            "<figcaption><b>%s</b><br>%s<br>答案：%s</figcaption>%s</figure>"
            % (qid, html.escape(prompt), html.escape(answer), s))
    doc = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
           "<title>fig_batch10_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次10组A 初中数学15题</h1>%s</body></html>" % "".join(cards))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", metavar="PATH", help="生成预览 HTML")
    args = ap.parse_args()
    out = build()
    errors, warnings, min_dist = validate(out)
    for qid, s in out.items():
        print(qid, len(s))
    if min_dist:
        print("文本中心最小距: %.1f (%s 「%s」/「%s」)" % min_dist)
    for warn in warnings:
        print("警告:", warn)
    if errors:
        print("校验失败：")
        for e in errors:
            print(" ", e)
        sys.exit(1)
    print("校验通过：%d 题，SVG 合法XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、无硬编码颜色、marker id 带 b10a_ 前缀且唯一、"
          "字号15-18、文本在 viewBox 内、答案数值不入图、均注明示意图"
          % len(out))
    if args.preview:
        write_preview(out, args.preview)
