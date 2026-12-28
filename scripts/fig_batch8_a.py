#!/usr/bin/env python3
"""P1 补图批次8 组A：数学25题原创内联SVG（自包含，不依赖仓库模块）。

选题：初中几何/圆/相似/三角/投影/坐标构型为主。只选补图能降空间或
构型理解成本、且只画题干给定信息不泄答案的数值/构型题；概念判别、
位置关系结论、判定依据、纯读数（截距/交点/顶点/象限）、按比例可量出
答案、多解被单图定死（等腰两边分类、勾股两边分类等）、纯公式计算题
全部剔除。25题均已核当前无 figure。

只画题干构型与给定量，待求量只标字母/问号，不把答案数值/结论画进图；
待求量相关长度与角度一律示意失真（不按真值比例作图，如中线、角平分
线距离、旋转对应边等在图中故意不等长/不等角）并注明「示意图」，
防按图量出答案。全部 currentColor，字号15-18，viewBox留白。
箭头 marker id 带 b8a_ 前缀，全局唯一。

用法：
  python3 fig_batch8_a.py                 # 干跑：打印清单并校验
  python3 fig_batch8_a.py --preview PATH  # 生成预览 HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 Mac 公开仓 questions.json，仅供预览核对，不进 SVG。
META = {
    "cnm_255_q1": ("圆内接四边形 ∠A=70°，∠C 是多少？（单位：度）", "110"),
    "cnm_250_q4": ("圆上有 6 个点，任意两点连线最多可得到几条不同的弦？", "15"),
    "cnm_270_q4": ("四边形 ABCD∽四边形 A'B'C'D'（顶点依次对应），∠A=80°，∠B=95°，∠C=100°，求 ∠D' 的度数。", "85"),
    "cnm_278_q4": ("Rt△ABC 中 ∠C=90°，AC=3，AB=6，求 ∠A 的度数。", "60"),
    "cnm_280_q2": ("某斜坡的铅直高度为 6 m，水平宽度为 8 m。把坡度写成 1:m 的形式，求 m。（结果写成最简分数）", "4/3"),
    "cnm_290_q4": ("场地在垂直于行车道方向上的深度只有 4 m，车位线长 5 m。下列车位摆放角度（车位线与行车道所成锐角）中，能放得下的是哪一个？", "A"),
    "cnm_267_q3": ("用 24 m 篱笆靠一面足够长的墙围成矩形（只围三边，墙作为第四边），面积最大是多少？（单位：m^2）", "72"),
    "cnm_275_q2": ("以原点 O 为位似中心，把点 A(2，−3) 放大到原来的 2 倍（对应点与 A 在位似中心同侧），求对应点 A' 的坐标。依次填写横坐标、纵坐标，用逗号隔开。", "4，-6"),
    "cnm_136_q3": ("点 P(2m-1,3) 与点 Q(5,n+1) 关于 y 轴对称，求 m、n 的值（依次作答，用逗号隔开）。", "-2，2"),
    "cnm_184_q5": ("四边形 ABCD 中，AB∥CD，AB=CD=7，BC=4，求四边形 ABCD 的周长。", "22"),
    "cnm_281_q4": ("在路灯下，一根直立的竹竿从离路灯较近处移到较远处（竹竿始终比路灯矮），它的影子长度如何变化？", "D"),
    "cnm_187_q1": ("Rt△ABC 中斜边 AB=10，斜边中线 CD 多长？（只填数字）", "5"),
    "cnm_140_q4": ("Rt△ABC 中，∠C=90°，∠A=30°，AB+BC=18，求 BC 的长。", "6"),
    "cnm_138_q4": ("△ABC 中，∠A=40°，∠B=70°，AB=6，求 AC 的长。", "6"),
    "cnm_126_q4": ("△ABC 中，AB=AC，D 是 BC 的中点，求 ∠ADB 的度数。", "90"),
    "cnm_128_q1": ("点 P 在 ∠AOB 平分线上，P 到 OA 距离为 3，到 OB 距离？", "3"),
    "cnm_129_q4": ("点 P 在 ∠AOB 内，PD⊥OA 于 D，PE⊥OB 于 E，PD=PE，∠DOP=25°，求 ∠AOB 的度数。", "50"),
    "cnm_133_q1": ("点 P 在 AB 的垂直平分线上，PA=5，PB？（填数值）", "5"),
    "cnm_121_q5": ("△ABC≌△DEF，AB=2x+1，DE=4x-7，求 x 的值。", "4"),
    "cnm_124_q4": ("△ABC 与 △DEF 中，∠A=∠D=50°，∠B=∠E=60°，则 ∠F 是多少度？", "70"),
    "cnm_246_q2": ("把 △ABC 绕点 C 逆时针旋转 90° 得 △A′B′C′，已知 CA=6 cm，求 CA′ 的长（单位：cm）。", "6"),
    "cnm_248_q2": ("点 A 与点 A′ 关于点 O 成中心对称，OA=3.5，求 AA′ 的长。", "7"),
    "cnm_069_q4": ("a∥b，直线 c 与 a、b 相交，∠1 与 ∠2 是同旁内角，且 ∠1 是 ∠2 的 3 倍，则 ∠1 是多少度？", "135"),
    "cnm_180_q2": ("从十边形的一个顶点出发，可以引出几条对角线？", "7"),
    "cnm_065_q3": ("点 P 在直线 l 外，A、B、C 是 l 上的三点，PA=5 cm，PB=3 cm，PC=4 cm，则点 P 到直线 l 的距离", "D"),
}

# 答案数值不得出现在 SVG 文本中（题干已给的数值不在此列）。
ANSWER_TOKENS = {
    "cnm_255_q1": ["110"], "cnm_250_q4": ["15"], "cnm_270_q4": ["85"],
    "cnm_278_q4": ["60"], "cnm_280_q2": ["4/3"], "cnm_290_q4": ["45"],
    "cnm_267_q3": ["72"], "cnm_275_q2": ["-6", "−6"],
    "cnm_184_q5": ["22"], "cnm_187_q1": ["5"], "cnm_140_q4": ["6"],
    "cnm_126_q4": ["90"], "cnm_129_q4": ["50"], "cnm_124_q4": ["70"],
    "cnm_248_q2": ["7"], "cnm_069_q4": ["135"], "cnm_180_q2": ["7"],
    "cnm_281_q4": ["越长"], "cnm_065_q3": ["不大于"],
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


def par_mark(a, b, t=0.5):
    """平行标记：边上一个小箭头形。"""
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


def axes(o, x1, x2, y1, y2, marker):
    return (thin((x1, o[1]), (x2, o[1]), marker=marker)
            + thin((o[0], y2), (o[0], y1), marker=marker)
            + text(x2 - 4, o[1] + 22, "x", 16)
            + text(o[0] + 16, y1 + 14, "y", 16)
            + lab(o, "O", -14, 20, 17))


def caption(w, h, s):
    return text(w / 2, h - 12, s, 16)


# ------------------------------------------------------------------ 圆
def g_255_q1():
    # 圆内接四边形 ∠A=70°，∠C=?；图中 ∠C 画成约85°失真
    o, r = (200, 148), 108
    A, B, C, D = (polar(o, r, d) for d in (155, 62, -28, 232))
    body = [circ(o, r), poly([A, B, C, D]), outline([A, B, C, D]),
            angle_arc(D, A, B, 30, "70°", 15, extra=24),
            angle_arc(B, C, D, 30, "?", 17, extra=22),
            lab(A, "A", -18, -4), lab(B, "B", 8, -14),
            lab(C, "C", 20, 8), lab(D, "D", -12, 24),
            caption(400, 306, "∠A=70°，∠C=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_250_q4():
    # 圆上6个点，不画任何弦（画了即数出答案），只标点
    o, r = (200, 142), 104
    pts = [polar(o, r, d) for d in (95, 38, -22, -88, -148, 152)]
    body = [circ(o, r)] + [dot(p, 4.6) for p in pts] + [
        caption(400, 300, "任意两点连线，弦共？条（示意图）")]
    return svg(400, 300, "".join(body))


# ------------------------------------------------------------------ 相似/全等
def g_270_q4():
    # 相似四边形已知三角，∠D'=?；两四边形角度均失真
    A, B, C, D = (52, 238), (168, 248), (182, 96), (66, 76)
    A2, B2, C2, D2 = (248, 238), (348, 246), (358, 128), (260, 112)
    body = [poly([A, B, C, D]), outline([A, B, C, D]),
            poly([A2, B2, C2, D2]), outline([A2, B2, C2, D2]),
            angle_arc(D, A, B, 26, "80°", 15, extra=22),
            angle_arc(A, B, C, 26, "95°", 15, extra=24),
            angle_arc(B, C, D, 26, "100°", 15, extra=26),
            angle_arc(C2, D2, A2, 26, "?", 17, extra=22),
            lab(A, "A", -16, 14), lab(B, "B", 6, 24),
            lab(C, "C", 18, -6), lab(D, "D", -16, -8),
            lab(A2, "A′", -14, 16), lab(B2, "B′", 10, 24),
            lab(C2, "C′", 20, -4), lab(D2, "D′", -18, -8),
            caption(400, 312, "ABCD∽A′B′C′D′，∠D′=？（示意图）")]
    return svg(400, 312, "".join(body))


def g_121_q5():
    # 全等对应边表达式，x=?；右三角形画得略小失真
    A, B, C = (58, 248), (178, 248), (92, 92)
    D, E, F = (238, 248), (338, 248), (264, 118)
    body = [poly([A, B, C]), outline([A, B, C]),
            poly([D, E, F]), outline([D, E, F]),
            seg_lab(A, B, "AB=2x+1", 24, side=1),
            seg_lab(D, E, "DE=4x-7", 24, side=1),
            lab(A, "A", -16, 10), lab(B, "B", 16, 10), lab(C, "C", -6, -14),
            lab(D, "D", -16, 10), lab(E, "E", 16, 10), lab(F, "F", -6, -14),
            caption(400, 318, "△ABC≌△DEF，x=？（示意图）")]
    return svg(400, 318, "".join(body))


def g_124_q4():
    # 两三角形已知两角，∠F=?；图中角度失真
    A, B, C = (52, 248), (178, 248), (96, 96)
    D, E, F = (232, 248), (352, 248), (282, 108)
    body = [poly([A, B, C]), outline([A, B, C]),
            poly([D, E, F]), outline([D, E, F]),
            angle_arc(B, A, C, 30, "50°", 15, extra=24),
            angle_arc(C, B, A, 30, "60°", 15, extra=24),
            angle_arc(E, D, F, 30, "50°", 15, extra=24),
            angle_arc(F, E, D, 30, "60°", 15, extra=24),
            angle_arc(D, F, E, 28, "?", 17, extra=22),
            lab(A, "A", -16, 10), lab(B, "B", 16, 10), lab(C, "C", 0, -14),
            lab(D, "D", -16, 10), lab(E, "E", 16, 10), lab(F, "F", 0, -14),
            caption(400, 300, "∠F=？（示意图）")]
    return svg(400, 300, "".join(body))


# ------------------------------------------------------------------ 三角/应用
def g_278_q4():
    # Rt△ AC=3、AB=6，∠A=?；图中 ∠A 约38°失真（真值60°）
    C, A, B = (112, 258), (112, 68), (262, 258)
    body = [poly([A, B, C]), outline([A, B, C]), right_mark(C, A, B, 15),
            seg_lab(C, A, "AC=3", 30, side=-1),
            seg_lab(A, B, "AB=6", 26, side=-1),
            angle_arc(B, A, C, 38, "?", 17, extra=22),
            lab(A, "A", -16, -8), lab(B, "B", 18, 12), lab(C, "C", -18, 14),
            caption(400, 308, "∠C=90°，∠A=？（示意图）")]
    return svg(400, 308, "".join(body))


def g_280_q2():
    # 斜坡高6宽8，坡度1:m，m=?；高宽比画成约0.6失真
    foot, top = (46, 252), (268, 112)
    body = [thin((40, 252), (368, 252)),
            line(foot, top, 3.2),
            thin(top, (268, 252), dash="6 5"),
            thin(foot, (268, 252), dash="6 5"),
            right_mark((268, 252), top, foot, 14),
            text(278, 186, "铅直高度 6 m", 15, anchor="start"),
            text(157, 282, "水平宽度 8 m", 16),
            caption(400, 322, "坡度=1:m，m=？（示意图）")]
    return svg(400, 322, "".join(body))


def g_290_q4():
    # 车位线长5、深度4，θ=?能放下；图中 θ 约52°，不标选项角度
    base, tip = (96, 258), (96 + 196 * math.cos(math.radians(52)),
                           258 - 196 * math.sin(math.radians(52)))
    body = [thin((36, 258), (372, 258)),
            thin((36, 282), (372, 282), dash="3 6"),
            text(66, 244, "行车道", 15),
            line(base, tip, 3.4),
            thin(tip, (tip[0], 258), dash="6 5"),
            angle_arc((372, 258), base, tip, 44, "θ", 17, extra=24),
            seg_lab(base, tip, "车位线 5 m", 44, side=-1),
            right_mark((tip[0], 258), tip, base, 14),
            thin((344, 258), (344, 96)),
            thin((334, 258), (354, 258)), thin((334, 96), (354, 96)),
            text(344, 82, "深度 4 m", 16),
            caption(400, 322, "θ 取何值能放得下？（示意图）")]
    return svg(400, 322, "".join(body))


def g_267_q3():
    # 靠墙篱笆24m围矩形，面积最大=?；矩形画得宽扁失真，不标最优边长
    x1, x2, ytop, ybot = 78, 330, 92, 238
    body = [line((44, ytop), (364, ytop), 3.4)]
    for x in range(58, 360, 26):
        body.append(thin((x, ytop), (x - 13, ytop - 15)))
    body += [text(204, 52, "墙", 17),
             poly([(x1, ytop), (x2, ytop), (x2, ybot), (x1, ybot)]),
             line((x1, ytop), (x1, ybot), 3.2),
             line((x1, ybot), (x2, ybot), 3.2),
             line((x2, ybot), (x2, ytop), 3.2),
             seg_lab((x1, ytop), (x1, ybot), "x", 22, side=1),
             text(204, 272, "篱笆总长 24 m（只围三边）", 16),
             caption(400, 308, "面积最大=？（示意图）")]
    return svg(400, 308, "".join(body))


# ------------------------------------------------------------------ 投影/坐标
def g_281_q4():
    # 路灯下竹竿远离，影长如何变化；只画近处影子，远处不画影（画了即泄结论）
    lamp_top, ground = (74, 62), 262
    near_x, far_x, pole_h = 176, 300, 88
    shadow_end = 235.6  # 与灯(104,68)、竿顶(176,174)严格共线
    body = [thin((30, ground), (376, ground)),
            line((74, ground), lamp_top, 3.2),
            line((74, 62), (104, 62), 3.2),
            dot((104, 68), 6),
            thin((104, 68), (shadow_end, ground), dash="5 5"),
            line((near_x, ground), (near_x, ground - pole_h), 3.4),
            line((near_x, ground), (shadow_end, ground), 5),
            text((near_x + shadow_end) / 2, ground + 22, "影子", 15),
            line((far_x, ground), (far_x, ground - pole_h), 2.6, dash="7 6"),
            thin((210, 126), (258, 126), marker="b8a_281"),
            text(312, 158, "移到远处", 15),
            caption(400, 330, "影子长度如何变化？（不按比例，示意图）")]
    return svg(400, 330, "".join(body), marker_id="b8a_281")


def g_275_q2():
    # 位似 A(2,-3) 同侧放大2倍，A'坐标=?；只画射线方向，不落 A' 点、无网格
    o = (138, 84)
    A = (200, 164)  # 在射线 OA 上（方向向量 (62,80)）
    ray_end = (o[0] + 62 * 2.35, o[1] + 80 * 2.35)
    body = [axes(o, 36, 368, 30, 288, "b8a_275"),
            thin(o, ray_end, dash="7 6", marker="b8a_275"),
            dot(A, 4.6), lab(A, "A(2,-3)", 48, -14, 16),
            text(312, 252, "A′=？", 17),
            caption(400, 324, "同侧放大到原来的 2 倍（示意图）")]
    return svg(400, 324, "".join(body), marker_id="b8a_275")


def g_136_q3():
    # P、Q 关于 y 轴对称，m、n=?；两点高度画得不等失真、无网格读数
    o = (200, 238)
    P, Q = (104, 104), (302, 142)
    body = [axes(o, 36, 368, 36, 262, "b8a_136"),
            dot(P, 4.6), dot(Q, 4.6),
            text(P[0] - 6, P[1] - 18, "P(2m-1,3)", 16),
            text(Q[0] + 2, Q[1] - 18, "Q(5,n+1)", 16),
            caption(400, 300, "关于 y 轴对称，m、n=？（示意图）")]
    return svg(400, 300, "".join(body), marker_id="b8a_136")


# ------------------------------------------------------------------ 四边形/三角形
def g_184_q5():
    # AB∥CD 且 AB=CD=7、BC=4，周长=?；CD、AD 画得与真值不等长失真
    A, B, C, D = (72, 244), (312, 244), (342, 108), (182, 108)
    body = [poly([A, B, C, D]), outline([A, B, C, D]),
            par_mark(A, B), par_mark(D, C),
            seg_lab(A, B, "AB=7", 24, side=1),
            seg_lab(D, C, "CD=7", 24, side=-1),
            seg_lab(B, C, "BC=4", 30, side=1),
            seg_lab(A, D, "AD=？", 30, side=1),
            lab(A, "A", -16, 12), lab(B, "B", 16, 12),
            lab(C, "C", 18, -8), lab(D, "D", -16, -10),
            caption(400, 312, "AB∥CD，周长=？（示意图）")]
    return svg(400, 312, "".join(body))


def g_187_q1():
    # Rt△ 斜边AB=10，中线CD=?；D 画在斜边约38%处，CD 不与半斜边等长
    C, A, B = (88, 258), (88, 66), (330, 258)
    D = mid(A, B, 0.38)
    body = [poly([A, B, C]), outline([A, B, C]), right_mark(C, A, B, 15),
            line(C, D, 3.0), dot(D),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1),
            seg_lab(A, B, "AB=10", 34, t=0.56, side=-1),
            text(176, 214, "CD=？", 16),
            lab(A, "A", -16, -8), lab(B, "B", 18, 12),
            lab(C, "C", -18, 14), lab(D, "D", 14, -14),
            caption(400, 306, "D 为斜边中点，CD=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_140_q4():
    # Rt△ ∠A=30°、AB+BC=18，BC=?；图中 ∠A 约48°失真
    C, A, B = (96, 258), (96, 72), (306, 258)
    body = [poly([A, B, C]), outline([A, B, C]), right_mark(C, A, B, 15),
            angle_arc(B, A, C, 38, "30°", 15, extra=26),
            seg_lab(C, B, "BC=？", 24, side=1),
            lab(A, "A", -16, -8), lab(B, "B", 18, 12), lab(C, "C", -18, 14),
            caption(400, 328, "AB+BC=18，BC=？（示意图）")]
    return svg(400, 328, "".join(body))


def g_138_q4():
    # ∠A=40°、∠B=70°、AB=6，AC=?；AC 画得明显长于 AB 失真
    A, B, C = (168, 66), (72, 256), (336, 256)
    body = [poly([A, B, C]), outline([A, B, C]),
            angle_arc(B, A, C, 34, "40°", 15, extra=26),
            angle_arc(C, B, A, 34, "70°", 15, extra=26),
            seg_lab(A, B, "AB=6", 28, side=1),
            seg_lab(A, C, "AC=？", 28, side=-1),
            lab(A, "A", 0, -16), lab(B, "B", -18, 12), lab(C, "C", 18, 12),
            caption(400, 306, "AC=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_126_q4():
    # AB=AC、D 为 BC 中点，∠ADB=?；D 画偏、AD 不垂直 BC 失真
    A, B, C, D = (196, 64), (66, 256), (338, 256), (232, 256)
    body = [poly([A, B, C]), outline([A, B, C]), line(A, D, 3.0), dot(D),
            eq_ticks(A, B, 1), eq_ticks(A, C, 1),
            eq_ticks(B, D, 2), eq_ticks(D, C, 2),
            angle_arc(A, D, B, 34, "?", 17, extra=24),
            lab(A, "A", 0, -16), lab(B, "B", -18, 12),
            lab(C, "C", 18, 12), lab(D, "D", 4, 26),
            caption(400, 324, "AB=AC，D 为 BC 中点，∠ADB=？（示意图）")]
    return svg(400, 324, "".join(body))


# ------------------------------------------------------------------ 角平分线/垂平
def _angle_setup():
    O = (74, 252)
    A = (150, 58)    # OA 方向
    B = (356, 196)   # OB 方向
    return O, A, B


def _foot(P, O, X):
    ux, uy = unit(X[0] - O[0], X[1] - O[1])
    t = (P[0] - O[0]) * ux + (P[1] - O[1]) * uy
    return (O[0] + ux * t, O[1] + uy * t)


def g_128_q1():
    # P 在平分线上，P 到 OA 距离3，到 OB 距离=?；PE 画得明显短于 PD 失真
    O, A, B = _angle_setup()
    # P 画偏向 OB 一侧失真，使 PE 明显短于 PD，垂足仍落在两边上
    P = (246, 176)
    D, E = _foot(P, O, A), _foot(P, O, B)
    E2 = E
    body = [line(O, A), line(O, B), thin(O, P, dash="7 6"),
            angle_arc(A, O, P, 40, None, tick=True),
            angle_arc(P, O, B, 40, None, tick=True),
            line(P, D, 2.4), line(P, E2, 2.4),
            right_mark(D, P, O, 12), right_mark(E2, P, O, 12),
            dot(P), dot(D, 3.2), dot(E2, 3.2),
            seg_lab(P, D, "3", 18, side=1),
            seg_lab(P, E2, "？", 18, side=-1),
            lab(O, "O", -18, 14), lab(A, "A", -8, -14),
            lab(B, "B", 18, 8), lab(P, "P", 16, -12),
            caption(400, 306, "OP 平分 ∠AOB，到 OB 的距离=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_129_q4():
    # PD⊥OA、PE⊥OB、PD=PE、∠DOP=25°，∠AOB=?；图中 ∠DOP 约14°失真
    O, A, B = _angle_setup()
    P = (252, 138)
    D, E = _foot(P, O, A), _foot(P, O, B)
    body = [line(O, A), line(O, B), thin(O, P, dash="7 6"),
            line(P, D, 2.4), line(P, E, 2.4),
            right_mark(D, P, O, 12), right_mark(E, P, O, 12),
            eq_ticks(P, D, 1), eq_ticks(P, E, 1),
            angle_arc(D, O, P, 52, "25°", 15, extra=26),
            dot(P), dot(D, 3.2), dot(E, 3.2),
            lab(O, "O", -18, 14), lab(A, "A", -8, -14),
            lab(B, "B", 18, 8), lab(P, "P", 16, -12),
            lab(D, "D", -18, -6), lab(E, "E", 10, 26),
            caption(400, 306, "PD=PE，∠AOB=？（示意图）")]
    return svg(400, 306, "".join(body))


def g_133_q1():
    # P 在 AB 垂直平分线上，PA=5，PB=?；垂足画偏离中点，PB 画得更长失真
    A, B, M, P = (66, 256), (342, 256), (176, 256), (176, 84)
    body = [line(A, B), thin(M, (176, 48), dash="8 6"),
            line(P, A, 2.6), line(P, B, 2.6),
            right_mark(M, P, B, 14),
            eq_ticks(A, M, 1), eq_ticks(M, B, 1),
            dot(P), dot(M, 3.2),
            seg_lab(P, A, "PA=5", 26, side=1),
            seg_lab(P, B, "PB=？", 26, side=-1),
            lab(A, "A", -16, 14), lab(B, "B", 18, 14), lab(P, "P", 16, -10),
            caption(400, 310, "P 在 AB 的垂直平分线上，PB=？（示意图）")]
    return svg(400, 310, "".join(body))


# ------------------------------------------------------------------ 旋转/中心对称
def g_246_q2():
    # 绕 C 逆时针旋转90°，CA=6，CA'=?；CA' 画得明显短于 CA 失真
    # 一般锐角三角形（题干未给直角）；A'、B' 为绕 C 逆时针90°方向、距离画短失真
    C = (200, 242)
    A, B = (252, 88), (334, 206)
    A2, B2 = (94, 206), (172, 138)
    body = [poly([A, B, C]), outline([A, B, C]),
            line(C, A2, 2.6, dash="8 6"), line(A2, B2, 2.6, dash="8 6"),
            line(B2, C, 2.6, dash="8 6"),
            seg_lab(C, A, "CA=6", 28, side=1),
            seg_lab(C, A2, "CA′=？", 24, side=-1),
            angle_arc(A, C, A2, 36), text(158, 218, "90°", 15),
            lab(A, "A", 12, -12), lab(B, "B", 18, 10), lab(C, "C", -8, 26),
            lab(A2, "A′", -16, 14), lab(B2, "B′", -24, -10),
            caption(400, 308, "绕 C 逆时针旋转，CA′=？（示意图）")]
    return svg(400, 308, "".join(body))


def g_248_q2():
    # A 与 A' 关于 O 中心对称，OA=3.5，AA'=?；OA' 画得短于 OA 失真
    A, O, A2 = (66, 168), (196, 168), (302, 168)
    body = [line(A, A2), dot(A, 4.6), dot(O, 4.6), dot(A2, 4.6),
            seg_lab(A, O, "OA=3.5", 26, side=-1),
            thin((A[0], 196), (A2[0], 196)),
            thin((A[0], 188), (A[0], 204)), thin((A2[0], 188), (A2[0], 204)),
            text(184, 224, "AA′=？", 16),
            lab(A, "A", 0, -20), lab(O, "O", 0, -20), lab(A2, "A′", 0, -20),
            caption(400, 282, "关于 O 成中心对称，AA′=？（示意图）")]
    return svg(400, 282, "".join(body))


# ------------------------------------------------------------------ 平行线/多边形/距离
def g_069_q4():
    # a∥b，∠1 与 ∠2 同旁内角，∠1=3∠2，∠1=?；图中两角比约1.8失真
    a_y, b_y = 92, 228
    top = (238, a_y)
    bot = (162, b_y)
    body = [line((48, a_y), (356, a_y)), line((48, b_y), (356, b_y)),
            par_mark((48, a_y), (356, a_y), t=0.22),
            par_mark((48, b_y), (356, b_y), t=0.22),
            line((286, 52), (114, 268)),
            angle_arc((356, a_y), top, bot, 38, "∠1", 16, extra=26),
            angle_arc((356, b_y), bot, top, 38, "∠2", 16, extra=26),
            text(366, a_y + 6, "a", 17), text(366, b_y + 6, "b", 17),
            text(292, 46, "c", 17),
            caption(400, 316, "a∥b，∠1 是 ∠2 的 3 倍，∠1=？（示意图）")]
    return svg(400, 316, "".join(body))


def g_180_q2():
    # 十边形一个顶点，不画对角线（画了即数出答案），只高亮该顶点
    o, r = (200, 146), 106
    pts = [polar(o, r, 90 + 36 * i) for i in range(10)]
    body = [poly(pts), outline(pts), dot(pts[0], 6),
            caption(400, 302, "从高亮顶点引对角线，共？条（示意图）")]
    return svg(400, 302, "".join(body))


def g_065_q3():
    # P 到 l 上三点距离5/3/4，P 到 l 的距离?；三段长度画得与数值不符失真，
    # 不画垂线段（画了即暗示最短段/结论）
    P = (196, 66)
    A, B, C = (84, 252), (212, 252), (326, 252)
    body = [line((36, 252), (368, 252)),
            line(P, A, 2.4), line(P, B, 2.4), line(P, C, 2.4),
            dot(P, 4.6), dot(A, 3.6), dot(B, 3.6), dot(C, 3.6),
            seg_lab(P, A, "PA=5", 28, side=1),
            seg_lab(P, B, "PB=3", 26, side=-1),
            seg_lab(P, C, "PC=4", 28, side=-1),
            lab(P, "P", 0, -18), lab(A, "A", -6, 26),
            lab(B, "B", 0, 26), lab(C, "C", 8, 26),
            text(366, 238, "l", 17),
            caption(400, 318, "P 到直线 l 的距离？（示意图）")]
    return svg(400, 318, "".join(body))


FIGURES = {
    "cnm_255_q1": g_255_q1, "cnm_250_q4": g_250_q4, "cnm_270_q4": g_270_q4,
    "cnm_278_q4": g_278_q4, "cnm_280_q2": g_280_q2, "cnm_290_q4": g_290_q4,
    "cnm_267_q3": g_267_q3, "cnm_275_q2": g_275_q2, "cnm_136_q3": g_136_q3,
    "cnm_184_q5": g_184_q5, "cnm_281_q4": g_281_q4, "cnm_187_q1": g_187_q1,
    "cnm_140_q4": g_140_q4, "cnm_138_q4": g_138_q4, "cnm_126_q4": g_126_q4,
    "cnm_128_q1": g_128_q1, "cnm_129_q4": g_129_q4, "cnm_133_q1": g_133_q1,
    "cnm_121_q5": g_121_q5, "cnm_124_q4": g_124_q4, "cnm_246_q2": g_246_q2,
    "cnm_248_q2": g_248_q2, "cnm_069_q4": g_069_q4, "cnm_180_q2": g_180_q2,
    "cnm_065_q3": g_065_q3,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验：合法XML、viewBox、无外链/禁用标签、marker id b8a_ 前缀且唯一、
    文本估算框在 viewBox 内留边距、文本中心两两距离、答案数值不入图。"""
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
        if "示意图" not in s:
            errors.append("%s 未注明示意图" % qid)
        for mid in re.findall(r'<marker id="([^"]+)"', s):
            if not mid.startswith("b8a_"):
                errors.append("%s marker id %s 无 b8a_ 前缀" % (qid, mid))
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
           "<title>fig_batch8_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次8组A 数学25题</h1>%s</body></html>" % "".join(cards))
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
          "foreignObject/use、marker id 带 b8a_ 前缀且唯一、文本在 viewBox 内、"
          "答案数值不入图" % len(out))
    if args.preview:
        write_preview(out, args.preview)
