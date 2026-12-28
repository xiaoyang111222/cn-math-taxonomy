#!/usr/bin/env python3
"""P1 补图批次9 组A：初中数学25题原创内联SVG（自包含，不依赖仓库模块）。

选题：七至九年级数学（cnm_数字 topic）当前无 figure、选项亦无图的题，
几何/圆/位似/三角/坐标构型优先。严格预筛剔除：概念判别图即答案
（判定依据、位置关系结论、象限/截距/交点/顶点纯读数）、按比例可量
出答案、多解被单图定死（等腰两边分类、勾股两边分类、共线多值等）、
纯公式计算。相似三角形与锐角三角函数专题剩余无图题均为判定依据/
概念选择或纯公式，故本组以位似（275）与含30°直角三角形（140）代表
该方向，不凑数。

只画题干给定构型与给定量，待求量只标字母/问号，不把答案数值/结论
画进图；待求相关长度与角度示意失真（不按真值比例作图，如中线分点
轻度画偏、角平分线画偏、坐标距离画反比；全等三角形保持同尺寸但
旋转放置、正六边形用透视压缩）并注明「示意图」，防按图量出答案。
计数题不画被数对象（5点不连线、八边形
不画对角线）。全部 currentColor，字号15-18，viewBox留白。
箭头 marker id 带 b9a_ 前缀，全局唯一。

用法：
  python3 fig_batch9_a.py                 # 干跑：打印清单并校验
  python3 fig_batch9_a.py --preview PATH  # 生成预览 HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 Mac 公开仓 questions.json，仅供预览核对，不进 SVG。
META = {
    "cnm_053_q5": ("平面内有 5 个点，其中任意三点都不在同一条直线上，过其中每两点画一条直线，可以画几条直线？", "10"),
    "cnm_054_q5": ("已知 A、B 两点间的距离为 7 cm，点 C 是平面内任意一点，AC+BC 的最小值是多少 cm？", "7"),
    "cnm_055_q2": ("点 C 在线段 AB 上，AC=5 cm，CB=3 cm，则 AB 的长是多少 cm？", "8"),
    "cnm_058_q4": ("∠AOB=100°，射线 OC 在 ∠AOB 的内部，且 ∠AOC=3∠BOC，则 ∠BOC 是多少度？", "25"),
    "cnm_062_q5": ("两直线相交，其中一个角比它的邻补角大 40°，这个角是多少度？", "110"),
    "cnm_082_q3": ("点 P(-3, 4) 到 x 轴、y 轴的距离依次是多少？（用逗号隔开）", "4，3"),
    "cnm_085_q3": ("以学校旗杆为原点，正东为 x 轴正方向，正北为 y 轴正方向，1 个单位长度表示 10 m。教学楼的坐标为 (-2, 3)，它在旗杆的正西方向多少米、正北方向多少米？（单位：m，依次作答，用逗号隔开）", "20，30"),
    "cnm_113_q2": ("AD 是 △ABC 中 BC 边上的中线，BC=10 cm，求 BD 的长（单位：cm）。", "5"),
    "cnm_114_q1": ("△ABC 中 AD 平分 ∠A=60°，∠BAD 多大？（单位：度）", "30"),
    "cnm_121_q1": ("△ABC≌△DEF，AB=5，DE 多长？（顶点按 A↔D，B↔E，C↔F 对应）", "5"),
    "cnm_127_q2": ("用尺规作一个角等于已知角：在已知角两边上截取 OC=OD=4 cm，量得 CD=3 cm；在新角的一边上取 O'C'=4 cm，再作出 O'D'=4 cm，C'D'=CD，则 C'D' 的长是多少（单位：cm）？", "3"),
    "cnm_136_q2": ("点 P(2,-7) 关于 x 轴对称的点的坐标是什么？依次填横坐标、纵坐标，用逗号隔开。", "2，7"),
    "cnm_138_q2": ("△ABC 中，∠B=∠C，AB=7，求 AC 的长。", "7"),
    "cnm_140_q3": ("Rt△ABC 中，∠C=90°，∠B=60°，BC=3，求 AB 的长。", "6"),
    "cnm_177_q3": ("三边长分别为 8、15、k（k 为正整数）的三角形是直角三角形，求 k（只填一个数值）。", "17"),
    "cnm_180_q1": ("八边形共有几条对角线？（只填数字）", "20"),
    "cnm_182_q1": ("正六边形一个外角是多少度？（只填数字）", "60"),
    "cnm_183_q2": ("▱ABCD 中，∠A=65°，求 ∠C 的度数。（只填数字）", "65"),
    "cnm_249_q5": ("点 P(2m+1,3) 与点 Q(-5,n-1) 关于原点对称，求 m·n 的值。", "-4"),
    "cnm_250_q1": ("半径为 5 的圆中最长的弦多长？", "10"),
    "cnm_259_q3": ("⊙O 的半径为 5，点 P 在⊙O 外，OP 的长为整数且小于 8，求 OP 的所有可能值（用逗号隔开）。", "6，7"),
    "cnm_260_q3": ("圆心 O 到直线 l 的距离为 6，⊙O 的半径 r 为整数，且 l 与⊙O 相离，求 r 的最大值。", "5"),
    "cnm_266_q1": ("边长 2 的正六边形外接圆半径是多少？", "2"),
    "cnm_267_q1": ("用 20 m 篱笆围成矩形（四边都用篱笆），面积最大是多少？（单位：m^2）", "25"),
    "cnm_275_q3": ("以原点 O 为位似中心，把点 P(3，−1) 放大到原来的 2 倍，且对应点 P' 与 P 在位似中心的异侧，求 P' 的坐标。依次填写横坐标、纵坐标，用逗号隔开。", "-6，2"),
}

# 答案数值不得出现在 SVG 文本中（题干已给的数值不在此列，如
# 054 的 7、121 的 5、127 的 3、138 的 7、183 的 65、266 的 2、
# 275 的 2 均为题干给定，故不列；082/136 的答案分量亦在坐标中给定）。
ANSWER_TOKENS = {
    "cnm_053_q5": ["10"], "cnm_055_q2": ["8"], "cnm_058_q4": ["25"],
    "cnm_062_q5": ["110"], "cnm_085_q3": ["20", "30"],
    "cnm_113_q2": ["5"], "cnm_114_q1": ["30"], "cnm_140_q3": ["6"],
    "cnm_177_q3": ["17"], "cnm_180_q1": ["20"], "cnm_182_q1": ["60"],
    "cnm_249_q5": ["-4"], "cnm_250_q1": ["10"],
    "cnm_259_q3": ["6", "7"], "cnm_260_q3": ["5"],
    "cnm_267_q1": ["25"], "cnm_275_q3": ["-6", "−6"],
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


def ell(o, rx, ry, sw=2.6):
    return ('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" '
            'stroke="currentColor" stroke-width="%s"/>'
            % (n(o[0]), n(o[1]), n(rx), n(ry), n(sw)))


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


def par_mark(a, b, t=0.5):
    ux, uy = unit(b[0] - a[0], b[1] - a[1])
    m = mid(a, b, t)
    tip = (m[0] + ux * 8, m[1] + uy * 8)
    return (line((m[0] - ux * 6 + uy * 6, m[1] - uy * 6 - ux * 6), tip, 2.0)
            + line((m[0] - ux * 6 - uy * 6, m[1] - uy * 6 + ux * 6), tip, 2.0))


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


# ------------------------------------------------------------------ 点线角（七上）
def g_053_q5():
    # 5个点任意三点不共线，不画任何直线（画了即数出答案），只标点
    pts = [(84, 84), (196, 58), (318, 96), (128, 196), (282, 214)]
    body = [dot(p, 5) for p in pts] + [
        caption(400, 292, "过每两点画直线，共？条（示意图）")]
    return svg(400, 292, "".join(body))


def g_054_q5():
    # AB=7，C为任意一点（画在AB外，不画最小位置），AC+BC最小=?
    A, B, C = (78, 232), (326, 232), (168, 84)
    body = [line(A, B, 3.2), thin(A, C, dash="7 6"), thin(B, C, dash="7 6"),
            dot(A, 4.6), dot(B, 4.6), dot(C, 4.6),
            seg_lab(A, B, "AB=7 cm", 26, side=1),
            lab(A, "A", -16, 12), lab(B, "B", 18, 12), lab(C, "C", 0, -18),
            caption(400, 318, "AC+BC 的最小值=？（示意图）")]
    return svg(400, 318, "".join(body))


def g_055_q2():
    # C在AB上，AC=5画得短于CB=3失真，AB=?
    A, C, B = (62, 168), (176, 168), (338, 168)
    body = [line(A, B, 3.2), dot(A, 4.6), dot(C, 4.6), dot(B, 4.6),
            seg_lab(A, C, "AC=5 cm", 28, side=-1),
            seg_lab(C, B, "CB=3 cm", 28, side=-1),
            thin((A[0], 206), (B[0], 206)),
            thin((A[0], 198), (A[0], 214)), thin((B[0], 198), (B[0], 214)),
            text(200, 238, "AB=？", 17),
            lab(A, "A", -6, -20), lab(C, "C", 0, -20), lab(B, "B", 8, -20),
            caption(400, 292, "AB 的长=？（示意图）")]
    return svg(400, 292, "".join(body))


def g_058_q4():
    # ∠AOB=100°画成114°钝角失真（OA124°、OB10°），
    # ∠AOC:∠BOC=74°:40°≈1.85:1（真值3:1）失真
    O = (150, 260)
    A = polar(O, 170, 124)
    C = polar(O, 170, 50)
    B = polar(O, 210, 10)
    body = [line(O, A), line(O, C, 2.4), line(O, B),
            angle_arc(A, O, C, 58, "3∠BOC", 15, extra=34),
            angle_arc(C, O, B, 58, "?", 17, extra=26),
            lab(O, "O", -18, 14), lab(A, "A", -10, -14),
            lab(C, "C", 14, -16), lab(B, "B", 18, 8),
            caption(400, 316, "∠AOB=100°，∠BOC=？（示意图）")]
    return svg(400, 316, "".join(body))


def g_062_q5():
    # 两直线相交，一角x画成约96°、邻补角x-40°画成约84°失真
    O = (200, 150)
    p1, p2 = (64, 213), (336, 87)    # 一条直线（斜上）
    p3, p4 = (132, 37), (268, 263)   # 另一条直线（斜下）
    body = [line(p1, p2), line(p3, p4), dot(O, 4),
            angle_arc(p3, O, p2, 52, "x", 17, extra=28),
            angle_arc(p2, O, p4, 52, "x-40°", 15, extra=36),
            caption(400, 316, "这个角 x=？（示意图）")]
    return svg(400, 316, "".join(body))


# ------------------------------------------------------------------ 坐标（七下）
def g_082_q3():
    # P(-3,4)，到x轴距离画得短于到y轴距离（真值4>3）反比失真，无网格
    o = (248, 218)
    P = (96, 128)
    body = [axes(o, 40, 368, 36, 252, "b9a_082"),
            thin(P, (P[0], o[1]), dash="6 5"),
            thin(P, (o[0], P[1]), dash="6 5"),
            right_mark((P[0], o[1]), P, o, 13),
            right_mark((o[0], P[1]), P, o, 13),
            dot(P, 4.6), text(P[0] - 8, P[1] - 20, "P(-3,4)", 16),
            text(52, (P[1] + o[1]) / 2, "到x轴=？", 15),
            text((P[0] + o[0]) / 2, P[1] - 16, "到y轴=？", 15),
            caption(400, 306, "到 x 轴、y 轴的距离依次=？（示意图）")]
    return svg(400, 306, "".join(body), marker_id="b9a_082")


def g_085_q3():
    # 旗杆为原点，教学楼(-2,3)，正西距离画得长于正北（真值20<30）失真
    o = (252, 222)
    P = (92, 122)
    body = [axes(o, 40, 368, 36, 256, "b9a_085"),
            thin(P, (P[0], o[1]), dash="6 5"),
            thin(P, (o[0], P[1]), dash="6 5"),
            dot(P, 5), dot(o, 4.6),
            text(P[0] + 6, P[1] - 26, "教学楼(-2,3)", 16),
            text(o[0] + 34, o[1] + 34, "旗杆", 15),
            text(340, o[1] - 14, "东", 15),
            text(o[0] - 20, 52, "北", 15),
            text((P[0] + o[0]) / 2 + 18, P[1] + 24, "正西？m", 15),
            text(P[0] - 40, (P[1] + o[1]) / 2, "正北？m", 15),
            caption(400, 322, "1 个单位长度表示 10 m（示意图）")]
    return svg(400, 322, "".join(body), marker_id="b9a_085")


# ------------------------------------------------------------------ 三角形（八上）
def g_113_q2():
    # AD为中线（不画BD/DC等长杠，免泄中线定义），D轻度画偏
    # 使BD:DC≈1.26:1失真，BD=?
    A, B, C, D = (188, 62), (64, 252), (340, 252), (218, 252)
    body = [poly([A, B, C]), outline([A, B, C]), line(A, D, 3.0), dot(D),
            seg_lab(B, D, "BD=？", 24, t=0.42, side=-1),
            thin((B[0], 292), (C[0], 292)),
            thin((B[0], 262), (B[0], 300), dash="4 4"),
            thin((C[0], 262), (C[0], 300), dash="4 4"),
            text(202, 316, "BC=10 cm", 16),
            lab(A, "A", 0, -16), lab(B, "B", -18, 12),
            lab(C, "C", 18, 12), lab(D, "D", 0, 24),
            caption(400, 352, "AD 是 BC 边上的中线，BD=？（示意图）")]
    return svg(400, 352, "".join(body))


def g_114_q1():
    # AD平分∠A=60°（等角记号为题干给定），AD轻度画偏使
    # ∠BAD:∠DAC≈40.7°:25.9°≈1.57:1失真
    A, B, C, D = (120, 66), (64, 254), (344, 254), (204, 254)
    body = [poly([A, B, C]), outline([A, B, C]), line(A, D, 3.0), dot(D),
            angle_arc(B, A, D, 40, "?", 17, extra=24, tick=True),
            angle_arc(D, A, C, 40, None, tick=True),
            lab(A, "A", -14, -12), lab(B, "B", -18, 12),
            lab(C, "C", 18, 12), lab(D, "D", 2, 26),
            caption(400, 318, "AD 平分 ∠A=60°，∠BAD=？（示意图）")]
    return svg(400, 318, "".join(body))


def g_121_q1():
    # 全等三角形保持尺寸全等，右三角形由左三角形旋转50°得到
    # （DE为斜边，防横向直尺比对），DE=?
    A, B, C = (54, 250), (182, 250), (94, 84)
    D = (222, 176)
    th = math.radians(50)
    def rot(p):
        dx, dy = p[0] - A[0], p[1] - A[1]
        return (D[0] + dx * math.cos(th) - dy * math.sin(th),
                D[1] + dx * math.sin(th) + dy * math.cos(th))
    E, F = rot(B), rot(C)
    body = [poly([A, B, C]), outline([A, B, C]),
            poly([D, E, F]), outline([D, E, F]),
            seg_lab(A, B, "AB=5", 26, side=1),
            seg_lab(D, E, "DE=？", 26, side=-1),
            lab(A, "A", -16, 10), lab(B, "B", 16, 10), lab(C, "C", -6, -14),
            lab(D, "D", -18, 6), lab(E, "E", 16, 12), lab(F, "F", -4, -14),
            caption(400, 322, "△ABC≌△DEF，DE=？（示意图）")]
    return svg(400, 322, "".join(body))


def g_127_q2():
    # 尺规作等角：左已知角OC=OD=4、CD=3，右新角O'C'=O'D'=4
    # （四个4均标角外侧），C'D'画得长于CD失真；整体左移避贴边
    O, C, D = (54, 248), (106, 92), (184, 196)
    O2, C2, D2 = (240, 248), (280, 104), (356, 188)
    body = [line(O, C), line(O, D), line(C, D, 2.4),
            line(O2, C2), line(O2, D2), line(C2, D2, 2.4, dash="7 5"),
            dot(C, 3.6), dot(D, 3.6), dot(C2, 3.6), dot(D2, 3.6),
            seg_lab(O, C, "4", 18, side=-1),
            seg_lab(O, D, "4", 18, side=1),
            seg_lab(C, D, "CD=3", 24, side=-1),
            seg_lab(O2, C2, "4", 18, side=-1),
            seg_lab(O2, D2, "4", 18, side=1),
            seg_lab(C2, D2, "C′D′=？", 32, side=-1),
            lab(O, "O", -16, 14), lab(C, "C", -8, -14), lab(D, "D", 16, 6),
            lab(O2, "O′", -16, 14), lab(C2, "C′", -6, -14), lab(D2, "D′", 15, 6),
            caption(400, 312, "C′D′=CD，C′D′=？（示意图）")]
    return svg(400, 312, "".join(body))


def g_136_q2():
    # P(2,-7)关于x轴对称，对称点画得离x轴更近失真，只标P′=?
    o = (128, 150)
    P, P2 = (248, 248), (248, 96)
    body = [axes(o, 40, 368, 36, 272, "b9a_136"),
            thin(P, P2, dash="6 5"),
            right_mark((248, 150), P, (368, 150), 13),
            dot(P, 4.6), dot(P2, 4.6),
            text(P[0] + 52, P[1] + 6, "P(2,-7)", 16),
            text(P2[0] + 40, P2[1] - 8, "P′=？", 17),
            caption(400, 322, "关于 x 轴对称，P′ 坐标=？（示意图）")]
    return svg(400, 322, "".join(body), marker_id="b9a_136")


def g_138_q2():
    # ∠B=∠C（等角标记），AB=7，AC画得明显长于AB失真，AC=?
    A, B, C = (150, 64), (66, 254), (338, 254)
    body = [poly([A, B, C]), outline([A, B, C]),
            angle_arc(C, B, A, 34, None, tick=True),
            angle_arc(A, C, B, 34, None, tick=True),
            seg_lab(A, B, "AB=7", 28, side=1),
            seg_lab(A, C, "AC=？", 28, side=-1),
            lab(A, "A", 0, -16), lab(B, "B", -18, 12), lab(C, "C", 18, 12),
            caption(400, 314, "∠B=∠C，AC=？（示意图）")]
    return svg(400, 314, "".join(body))


def g_140_q3():
    # Rt△ ∠B=60°画成约38°失真，BC=3，AB=?
    C, B, A = (104, 254), (288, 254), (104, 76)
    body = [poly([A, B, C]), outline([A, B, C]), right_mark(C, A, B, 15),
            angle_arc(C, B, A, 42, "60°", 15, extra=28),
            seg_lab(C, B, "BC=3", 26, side=1),
            seg_lab(A, B, "AB=？", 28, side=-1),
            lab(A, "A", -16, -8), lab(B, "B", 18, 12), lab(C, "C", -18, 14),
            caption(400, 324, "∠C=90°，AB=？（示意图）")]
    return svg(400, 324, "".join(body))


# ------------------------------------------------------------------ 勾股/多边形/四边形（八下）
def g_177_q3():
    # 三边8、15、k的直角三角形，不标直角（标了即定死k为斜边），
    # k边画得短于15边失真
    A, B, C = (110, 244), (316, 244), (190, 84)
    body = [poly([A, B, C]), outline([A, B, C]),
            seg_lab(A, C, "8", 24, side=-1),
            seg_lab(B, C, "15", 26, side=1),
            seg_lab(A, B, "k=？", 26, side=1),
            caption(400, 312, "直角三角形，k 为正整数，k=？（示意图）")]
    return svg(400, 312, "".join(body))


def g_180_q1():
    # 八边形不画对角线（画了即数出答案）
    o, r = (200, 144), 104
    pts = [polar(o, r, 90 + 45 * i) for i in range(8)]
    body = [poly(pts), outline(pts),
            caption(400, 300, "八边形对角线共？条（示意图）")]
    return svg(400, 300, "".join(body))


def g_182_q1():
    # 正六边形透视示意（纵向压扁y*0.72，六边加等长短杠示真等长），
    # 屏幕外角约67°失真（真值60°），延长一边标外角
    o, r = (186, 152), 104
    pts = []
    for d in (90, 30, -30, -90, -150, 150):
        px, py = polar(o, r, d)
        pts.append((px, o[1] + (py - o[1]) * 0.72))
    v, prev, nxt = pts[1], pts[0], pts[2]
    ux, uy = unit(v[0] - prev[0], v[1] - prev[1])
    ext = (v[0] + ux * 64, v[1] + uy * 64)
    body = [poly(pts), outline(pts), thin(v, ext, dash="6 5"),
            "".join(eq_ticks(pts[i], pts[(i + 1) % 6], 1,
                             t=0.72 if i == 1 else 0.5) for i in range(6)),
            angle_arc(ext, v, nxt, 40, "?", 17, extra=26),
            caption(400, 300, "正六边形一个外角=？（透视示意图）")]
    return svg(400, 300, "".join(body))


def g_183_q2():
    # ▱ABCD ∠A=65°画成约84°失真，∠C=?
    A, B, C, D = (84, 248), (316, 248), (348, 104), (116, 104)
    body = [poly([A, B, C, D]), outline([A, B, C, D]),
            par_mark(A, B), par_mark(D, C),
            par_mark(A, D, 0.44), par_mark(A, D, 0.56),
            par_mark(B, C, 0.44), par_mark(B, C, 0.56),
            angle_arc(D, A, B, 38, "65°", 15, extra=28),
            angle_arc(B, C, D, 38, "?", 17, extra=26),
            lab(A, "A", -16, 12), lab(B, "B", 16, 12),
            lab(C, "C", 18, -8), lab(D, "D", -16, -10),
            caption(400, 312, "▱ABCD，∠C=？（示意图）")]
    return svg(400, 312, "".join(body))


# ------------------------------------------------------------------ 圆/位似/优化（九年级）
def g_249_q5():
    # P、Q关于原点对称（共线为给定），OQ画得短于OP失真，m·n=?
    o = (200, 158)
    P = (316, 84)
    Q = (128, 204)  # 与P、O共线（方向向量(116,-74)的反向约0.62倍）
    body = [axes(o, 40, 368, 36, 268, "b9a_249", o_dx=14, o_dy=20),
            thin(P, Q, dash="7 6"),
            dot(P, 4.6), dot(Q, 4.6),
            text(P[0] - 6, P[1] - 20, "P(2m+1,3)", 15),
            text(Q[0] - 16, Q[1] + 30, "Q(-5,n-1)", 15),
            caption(400, 318, "关于原点对称，m·n=？（示意图）")]
    return svg(400, 318, "".join(body), marker_id="b9a_249")


def g_250_q1():
    # 半径5的圆，不画弦（画直径即泄概念步），最长的弦=?
    o, r = (200, 142), 104
    tip = polar(o, r, 38)
    body = [circ(o, r), line(o, tip, 2.4), dot(o, 4.2), dot(tip, 4.2),
            seg_lab(o, tip, "半径 5", 26, side=-1),
            lab(o, "O", -16, 16),
            caption(400, 300, "最长的弦=？（示意图）")]
    return svg(400, 300, "".join(body))


def g_259_q3():
    # P在⊙O外，OP画得约为半径1.7倍失真，OP整数且<8的可能值=?
    o, r = (150, 146), 92
    tip = polar(o, r, 128)
    P = (330, 96)
    body = [circ(o, r), line(o, tip, 2.4), thin(o, P, dash="7 6"),
            dot(o, 4.2), dot(P, 4.6),
            seg_lab(o, tip, "半径 5", 26, side=1),
            seg_lab(o, P, "OP=？", 28, t=0.70, side=-1),
            lab(o, "O", -8, 24), lab(P, "P", 16, -10),
            caption(400, 302, "OP 为整数且小于 8，可能值=？（示意图）")]
    return svg(400, 302, "".join(body))


def g_260_q3():
    # l与⊙O相离（给定），圆心到l距离6，半径r画得约为距离0.67倍失真
    o, r = (168, 128), 62
    lx = 322
    foot = (lx, o[1])
    tip = polar(o, r, 140)
    body = [circ(o, r), line((lx, 40), (lx, 238), 2.6),
            thin(o, foot, dash="7 6"), line(o, tip, 2.4),
            right_mark(foot, o, (lx, 40), 13),
            dot(o, 4.2),
            seg_lab(o, foot, "距离 6", 24, t=0.58, side=-1),
            seg_lab(o, tip, "r=？", 24, side=1),
            lab(o, "O", 4, 26), text(lx + 20, 52, "l", 17),
            caption(400, 300, "l 与 ⊙O 相离，r 为整数，r 最大=？（示意图）")]
    return svg(400, 300, "".join(body))


def g_266_q1():
    # 正六边形透视示意（纵向压扁y*0.72，外接圆成椭圆），边长2标于
    # 椭圆外侧，屏幕半径明显长于该边失真，R=?
    o, r = (200, 148), 104
    pts = []
    for d in (90, 30, -30, -90, -150, 150):
        px, py = polar(o, r, d)
        pts.append((px, o[1] + (py - o[1]) * 0.72))
    body = [ell(o, r, r * 0.72), poly(pts), outline(pts),
            line(o, pts[1], 2.4), dot(o, 4.2),
            seg_lab(pts[1], pts[2], "边长 2", 48, side=-1),
            seg_lab(o, pts[1], "R=？", 24, side=1),
            lab(o, "O", -16, 18),
            caption(400, 298, "正六边形外接圆半径 R=？（透视示意图）")]
    return svg(400, 298, "".join(body))


def g_267_q1():
    # 20m篱笆围矩形四边，矩形画得宽扁（最优为正方形）失真，面积最大=?
    x1, x2, ytop, ybot = 72, 332, 92, 230
    body = [poly([(x1, ytop), (x2, ytop), (x2, ybot), (x1, ybot)]),
            outline([(x1, ytop), (x2, ytop), (x2, ybot), (x1, ybot)]),
            seg_lab((x1, ytop), (x1, ybot), "x", 22, side=1),
            text(202, 264, "篱笆总长 20 m（围四边）", 16),
            caption(400, 306, "面积最大=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_275_q3():
    # 位似异侧：P(3,-1)，射线过原点指向异侧，不落P′点、无网格，P′=?
    o = (196, 128)
    P = (292, 176)  # 方向向量(96,48)，示意失真
    ray_end = (o[0] - 96 * 1.45, o[1] - 48 * 1.45)
    body = [axes(o, 36, 368, 32, 268, "b9a_275"),
            thin(P, ray_end, dash="7 6", marker="b9a_275"),
            dot(P, 4.6), text(P[0] + 34, P[1] + 24, "P(3,-1)", 16),
            text(102, 46, "P′=？", 17),
            caption(400, 318, "异侧放大到原来的 2 倍，P′=？（示意图）")]
    return svg(400, 318, "".join(body), marker_id="b9a_275")


FIGURES = {
    "cnm_053_q5": g_053_q5, "cnm_054_q5": g_054_q5, "cnm_055_q2": g_055_q2,
    "cnm_058_q4": g_058_q4, "cnm_062_q5": g_062_q5, "cnm_082_q3": g_082_q3,
    "cnm_085_q3": g_085_q3, "cnm_113_q2": g_113_q2, "cnm_114_q1": g_114_q1,
    "cnm_121_q1": g_121_q1, "cnm_127_q2": g_127_q2, "cnm_136_q2": g_136_q2,
    "cnm_138_q2": g_138_q2, "cnm_140_q3": g_140_q3, "cnm_177_q3": g_177_q3,
    "cnm_180_q1": g_180_q1, "cnm_182_q1": g_182_q1, "cnm_183_q2": g_183_q2,
    "cnm_249_q5": g_249_q5, "cnm_250_q1": g_250_q1, "cnm_259_q3": g_259_q3,
    "cnm_260_q3": g_260_q3, "cnm_266_q1": g_266_q1, "cnm_267_q1": g_267_q1,
    "cnm_275_q3": g_275_q3,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验（lint思路）：合法XML、viewBox、无外链/禁用标签、无硬编码
    颜色、marker id b9a_ 前缀且唯一且引用有定义、字号15-18、文本估算
    框在 viewBox 内留边距、文本中心两两距离、答案数值不入图、注明示意图。"""
    errors, warnings = [], []
    seen_markers = {}
    min_dist = None
    if len(out) != 25:
        errors.append("题数 %d != 25" % len(out))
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
            if not mid.startswith("b9a_"):
                errors.append("%s marker id %s 无 b9a_ 前缀" % (qid, mid))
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
           "<title>fig_batch9_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次9组A 初中数学25题</h1>%s</body></html>" % "".join(cards))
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
          "foreignObject/use、无硬编码颜色、marker id 带 b9a_ 前缀且唯一、"
          "字号15-18、文本在 viewBox 内、答案数值不入图、均注明示意图"
          % len(out))
    if args.preview:
        write_preview(out, args.preview)
