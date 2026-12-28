#!/usr/bin/env python3
"""P1 补图批次7 组A：数学25题原创内联SVG（自包含，不依赖仓库模块）。

选题：候选池 math 段严筛19题（初中几何/圆/投影/矩形构型）+ 全库无图
数学题按几何专题补充6题（cnm_176_q3 梯子下滑、cnm_274_q2 竹竿影长、
cnm_281_q3 阳光投影、cnm_270_q2 相似多边形、cnm_h182_q2 弦心距求弦长、
cnm_176_q1 梯子靠墙）。候选池中圆与直线/点位置关系、立体滚动、函数
截距交点、全等/相似判定依据、椭圆双曲线纯计算等图即答案/概念判别/
纯读数题全部剔除。25题均已核无 figure。

只画题干构型与给定量，待求量只标字母/问号，不把答案数值/结论画进图；
待求量相关比例一律示意失真（不按真值比例作图）并注明「示意图」，
防按图量出答案。全部 currentColor，字号15-18，viewBox留白。
箭头 marker id 带 b7a_ 前缀，全局唯一。

用法：
  python3 fig_batch7_a.py                 # 干跑：打印清单并校验
  python3 fig_batch7_a.py --preview PATH  # 生成预览HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 Mac 公开仓 questions.json，仅供预览核对，不进 SVG。
META = {
    "cnm_276_q5": ("Rt△ABC 中 ∠C=90°，tanA=3/4，△ABC 的周长为 36，求斜边 AB 的长。", "15"),
    "cnm_187_q2": ("Rt△ABC 中，∠C=90°，斜边 AB 上的中线 CD=6.5，求 AB 的长。", "13"),
    "cnm_278_q1": ("Rt△ABC 中 ∠C=90°，∠A=30°，BC=4，求 AC、AB。请选择正确的一组。", "C"),
    "cnm_276_q3": ("在 Rt△ABC 中，∠C=90°，AB=13，BC=5，下列结论正确的是哪一个？", "D"),
    "cnm_272_q4": ("△ABC∽△DEF，面积分别为 9 cm² 和 25 cm²，△ABC 中某边上的高为 6 cm，求 △DEF 中对应边上的高。（单位：cm）", "10"),
    "cnm_271_q4": ("△ABC 三边长分别为 2，3，4，△DEF 的最短边为 4，且 △DEF 的三边与 △ABC 的三边对应成比例，求 △DEF 的周长。", "18"),
    "cnm_130_q3": ("AD 是 △ABC 的中线，AB=9，AC=5。延长 AD 至 E 使 DE=AD，连接 CE，可得 CE=AB。在 △ACE 中用三边关系得到 AE 的范围后，AD 为整数时，AD 可以取几个值？", "4"),
    "cnm_129_q2": ("点 P 在 ∠AOB 内部，P 到 OA、OB 的距离都是 5，∠AOB=60°，求 ∠AOP 的度数。", "30"),
    "cnm_125_q4": ("Rt△ABC 与 Rt△DEF 中，∠C=∠F=90°，AB=DE，AC=DF，∠A=35°，求 ∠E 的度数。", "55"),
    "cnm_124_q5": ("△ABC 与 △DEF 中，∠A=∠D，∠B=∠E，AC=DF=5，BC=4，求 EF 的长。", "4"),
    "cnm_135_q2": ("点 A 到直线 l 的距离为 3.5 cm，点 A′ 是点 A 关于 l 的对称点，则 AA′ 的长是多少？（单位：cm）", "7"),
    "cnm_245_q2": ("△ABC 绕点 O 旋转得到 △A′B′C′，AB=7，∠A=40°。求 A′B′ 的长，以及 ∠A′ 的度数（依次作答，用逗号隔开）。", "7，40"),
    "cnm_139_q4": ("△ABC 中，AB=AC，∠B=60°，BC=5，求 △ABC 的周长。", "15"),
    "cnm_276_q2": ("Rt△ABC 中 ∠C=90°，AC=4，BC=3，求 tanA。（结果写成最简分数）", "3/4"),
    "cnm_h094_q2": ("斜坡的垂直高度是 3 米，水平距离是 4 米。坡面长度是多少米？", "5"),
    "cnm_199_q5": ("用 50 m 长的篱笆靠墙围成一个矩形菜地（墙足够长，靠墙一面不用篱笆），垂直于墙的两边各长 x m，平行于墙的边长 y m，则 y=50-2x。结合实际意义，x 可取的整数值共有几个？", "24"),
    "cnm_195_q4": ("周长为 20 cm 的矩形，一边长为 x cm，面积 y=x(10-x)。结合实际意义，x 可取的整数值共有几个？", "9"),
    "cnm_228_q1": ("长方形周长 20 cm，面积 24 cm²，求长与宽。（单位：cm，长大于宽，依次写长、宽，用逗号隔开）", "6，4"),
    "cnm_072_q3": ("△ABC 平移后得到 △DEF，点 A 的对应点是 D，点 B 的对应点是 E，若 AD=5 cm，则 BE 的长是多少 cm？", "5"),
    "cnm_176_q3": ("一架 25 m 长的梯子斜靠在竖直的墙上，梯子顶端离地面 24 m。若梯子顶端下滑 4 m，则梯子底端在水平方向向外滑动多少米？（单位：m）", "8"),
    "cnm_274_q2": ("同一时刻，2 m 长的竹竿竖直放置，影长 1.5 m；一棵树的影长为 6 m，求树高。（单位：m）", "8"),
    "cnm_281_q3": ("同一时刻在阳光下，3 m 高的物体影长为 2 m，另一物体的影长为 5 m，求该物体的高度。（单位：m）", "7.5"),
    "cnm_270_q2": ("两个相似多边形的相似比为 2:3，较小多边形的一条边长为 6 cm，求较大多边形的对应边长。（单位：cm）", "9"),
    "cnm_h182_q2": ("半径 10、弦心距 6 时，管道在圆内的那一段长度是多少？", "16"),
    "cnm_176_q1": ("13 m 长梯子斜靠墙，底端离墙 5 m，顶端离地多高？（单位：m）", "12"),
}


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


def thin(a, b, dash=None):
    return line(a, b, 1.8, dash)


def poly(pts, opacity="0.08"):
    return ('<polygon points="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
            % (" ".join("%s,%s" % (n(x), n(y)) for x, y in pts), opacity))


def circ(o, r, sw=2.6, fill="none"):
    return ('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="currentColor" '
            'stroke-width="%s"/>' % (n(o[0]), n(o[1]), n(r), fill, n(sw)))


def dot(p, r=3.6):
    return ('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>'
            % (n(p[0]), n(p[1]), n(r)))


def text(x, y, s, size=17, anchor="middle", rotate=None):
    tr = ' transform="rotate(%s %s %s)"' % (n(rotate), n(x), n(y)) if rotate else ""
    return ('<text x="%s" y="%s" font-size="%s" fill="currentColor" '
            'text-anchor="%s" font-family="sans-serif"%s>%s</text>'
            % (n(x), n(y), n(size), anchor, tr, html.escape(s)))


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
            'stroke-width="2"/>' % (n(p1[0]), n(p1[1]), n(p2[0]), n(p2[1]), n(p3[0]), n(p3[1])))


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


def tri_apex(base_l, base_r, ang_l_deg, ang_r_deg):
    lx, ly = base_l
    rx, ry = base_r
    tl = math.tan(math.radians(ang_l_deg))
    tr = math.tan(math.radians(ang_r_deg))
    x = (ly - ry + tl * lx + tr * rx) / (tl + tr)
    y = ly - tl * (x - lx)
    return (x, y)


def dim_h(x1, x2, y, s, size=15):
    """水平尺寸线（两端小箭头线）+ 上方文字。"""
    return (line((x1, y), (x2, y), 1.8)
            + line((x1, y), (x1 + 11, y - 5), 1.8) + line((x1, y), (x1 + 11, y + 5), 1.8)
            + line((x2, y), (x2 - 11, y - 5), 1.8) + line((x2, y), (x2 - 11, y + 5), 1.8)
            + text((x1 + x2) / 2, y - 8, s, size))


def hatch_wall(x, y1, y2, side=-1):
    """竖直墙：粗线 + 斜纹。side=-1 纹在左侧。"""
    out = [line((x, y1), (x, y2), 3.2)]
    y = y1 + 8
    while y < y2 - 4:
        out.append(line((x, y), (x + side * 13, y + 13), 1.8))
        y += 24
    return "".join(out)



# ------------------------------------------------------------------ 直角三角形
def g_276_q5():
    # tanA=3/4、周长36，AB=?；腿比示意失真（画 BC:AC≈0.55，真值0.75）
    C, A, B = (85, 255), (85, 85), (300, 255)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            right_mark(C, A, B, 15),
            angle_arc(B, A, C, 36, "A", 16, extra=20),
            seg_lab(A, B, "AB=?", 30, side=-1),
            lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            text(195, 305, "tanA=3/4，周长为36（示意图）", 16)]
    return svg(380, 326, "".join(body))


def g_187_q2():
    # CD=6.5 为斜边中线，AB=?；∠C=90°，两直角边比例失真，
    # CD 不与 AD 等长标记（防泄漏中线定理结论）
    C, A, B = (80, 260), (80, 80), (315, 260)
    D = mid(A, B)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(C, D, 3.2), right_mark(C, A, B, 15),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1), dot(D),
            text(130, 192, "CD=6.5", 16),
            seg_lab(A, B, "AB=?", 30, t=0.72, side=-1),
            lab(A, "A", -6, -14), lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            lab(D, "D", 16, -12),
            text(200, 308, "CD为斜边AB上的中线（示意图）", 15)]
    return svg(385, 328, "".join(body))


def g_278_q1():
    # ∠A=30°、BC=4，AC/AB=?；作图∠A约38°失真
    C, A, B = (70, 255), (70, 95), (295, 255)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            right_mark(C, A, B, 15),
            angle_arc(B, A, C, 38, "30°", 15, extra=24),
            seg_lab(B, C, "BC=4", 20, side=1),
            seg_lab(C, A, "AC=?", 36, side=-1),
            seg_lab(A, B, "AB=?", 30, side=-1),
            lab(A, "A", -8, -14),
            lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            text(185, 318, "示意图", 15)]
    return svg(375, 336, "".join(body))


def g_276_q3():
    # AB=13、BC=5，选项为 sin/cos/tan 值；只标给定边与∠A、∠B，AC 不标
    C, A, B = (75, 255), (75, 80), (300, 255)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            right_mark(C, A, B, 15),
            angle_arc(B, A, C, 34, "A", 16, extra=19),
            angle_arc(A, B, C, 34, "B", 16, extra=19),
            seg_lab(A, B, "AB=13", 30, side=-1),
            seg_lab(B, C, "BC=5", 20, side=1),
            lab(C, "C", -16, 14),
            text(190, 318, "示意图", 15)]
    return svg(380, 336, "".join(body))


def g_276_q2():
    # AC=4、BC=3，tanA=?；腿比示意失真（画 BC>AC）
    C, A, B = (80, 260), (80, 110), (305, 260)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            right_mark(C, A, B, 15),
            angle_arc(B, A, C, 36, "A", 16, extra=20),
            seg_lab(C, A, "AC=4", 36, side=-1),
            seg_lab(B, C, "BC=3", 20, side=1),
            lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            text(195, 318, "tanA=?（示意图）", 16)]
    return svg(380, 338, "".join(body))


def g_h094_q2():
    # 垂直高3、水平距4，坡面=?；高宽比示意失真
    A, B, C = (65, 260), (310, 260), (310, 95)
    body = [poly([A, B, C]), line(A, C),
            line(A, B, 2.0, dash="6 5"), line(B, C, 2.0, dash="6 5"),
            line((38, 260), (348, 260)), right_mark(B, C, A, 14),
            seg_lab(A, C, "坡面长度=?", 44, side=-1),
            seg_lab(B, C, "垂直高度3米", 56, side=-1),
            seg_lab(A, B, "水平距离4米", 20, side=1),
            text(120, 70, "示意图", 15)]
    return svg(420, 306, "".join(body))


# ------------------------------------------------------------------ 相似/全等构型
def g_272_q4():
    # 面积9与25，高6与?；两三角形大小比示意失真（画约1:1.25）
    A, B = (40, 250), (170, 250)
    C = (105, 110)
    D, E = (225, 250), (385, 250)
    F = (305, 75)
    h1, h2 = (105, 250), (305, 250)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            line(C, h1, 2.0, dash="6 5"), line(F, h2, 2.0, dash="6 5"),
            right_mark(h1, C, B, 12), right_mark(h2, F, E, 12),
            # 高标注放虚线右侧下部三角形内部空白，避开两斜边
            text(h1[0] + 25, 220, "高=6", 16),
            text(h2[0] + 25, 220, "高=?", 16),
            lab(A, "A", -14, 14), lab(B, "B", 14, 14), lab(C, "C", 0, -14),
            lab(D, "D", -14, 14), lab(E, "E", 14, 14), lab(F, "F", 0, -14),
            text(105, 292, "S△ABC=9", 15), text(305, 292, "S△DEF=25", 15),
            text(215, 324, "△ABC∽△DEF（示意图）", 15)]
    return svg(430, 342, "".join(body))


def g_271_q4():
    # ABC三边2/3/4，DEF最短边4，周长=?；作图边长大小顺序与数字一致
    # （AC<CB<AB、DF<FE<DE）但比例失真（非2:3:4），防按图量出周长
    A, B, C = (50, 245), (190, 245), (110, 150)
    D, E, F = (240, 245), (420, 245), (320, 120)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            seg_lab(A, C, "2", 20, side=-1),
            seg_lab(C, B, "3", 18, side=-1),
            seg_lab(A, B, "4", 18, side=1),
            seg_lab(D, F, "最短边=4", 42, t=0.5, side=-1),
            lab(A, "A", -14, 14), lab(B, "B", 14, 14), lab(C, "C", 0, -14),
            lab(D, "D", -14, 14), lab(E, "E", 14, 14), lab(F, "F", 0, -14),
            text(230, 298, "三边对应成比例，△DEF周长=?（示意图）", 15)]
    return svg(450, 318, "".join(body))


def g_125_q4():
    # AB=DE、AC=DF、∠A=35°，∠E=?；右侧作图∠E约42°失真，不标全等结论
    C, A, B = (70, 250), (70, 105), (185, 250)
    F, D, E = (265, 250), (265, 90), (390, 250)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            right_mark(C, A, B, 14), right_mark(F, D, E, 14),
            eq_ticks(A, B, 1), eq_ticks(D, E, 1),
            eq_ticks(A, C, 2), eq_ticks(D, F, 2),
            angle_arc(B, A, C, 34, "35°", 15, extra=31),
            angle_arc(D, E, F, 32, "?", 16, extra=17),
            lab(A, "A", -6, -14), lab(B, "B", 14, 14), lab(C, "C", -16, 14),
            lab(D, "D", -6, -14), lab(E, "E", 14, 14), lab(F, "F", -16, 14),
            text(230, 300, "AB=DE，AC=DF，∠E=?（示意图）", 15)]
    return svg(440, 320, "".join(body))


def g_124_q5():
    # ∠A=∠D、∠B=∠E、AC=DF=5、BC=4，EF=?；EF作图明显短于BC失真
    A, B, C = (35, 260), (195, 260), (115, 128)
    D, E, F = (260, 260), (368, 260), (314, 162)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            angle_arc(B, A, C, 30, None, tick=True),
            angle_arc(E, D, F, 30, None, tick=True),
            angle_arc(A, B, C, 30, None),
            angle_arc(D, E, F, 30, None),
            seg_lab(A, C, "AC=5", 34, t=0.45, side=-1),
            seg_lab(B, C, "BC=4", 34, t=0.45, side=1),
            seg_lab(D, F, "DF=5", 36, t=0.42, side=-1),
            seg_lab(E, F, "EF=?", 36, t=0.58, side=1),
            lab(A, "A", -14, 14), lab(B, "B", 14, 14), lab(C, "C", 0, -14),
            lab(D, "D", -14, 14), lab(E, "E", 14, 14), lab(F, "F", 0, -14),
            text(215, 308, "∠A=∠D，∠B=∠E（示意图）", 15)]
    return svg(430, 320, "".join(body))


def g_139_q4():
    # AB=AC、∠B=60°、BC=5，周长=?；作图∠B约50°、腰明显短于底失真
    # （非正三角形，防按图量出腰长）
    A, B, C = (190, 115), (70, 260), (310, 260)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            eq_ticks(A, B, 1), eq_ticks(A, C, 1),
            angle_arc(A, B, C, 36, "60°", 15, extra=24),
            seg_lab(B, C, "BC=5", 20, side=1),
            lab(A, "A", 0, -14), lab(B, "B", -15, 14), lab(C, "C", 16, 14),
            text(190, 315, "AB=AC，周长=?（示意图）", 16)]
    return svg(380, 335, "".join(body))


def g_270_q2():
    # 相似比2:3、小边6，大边=?；两五边形大小比示意失真（画约1:1.22）
    small = [(70, 230), (150, 230), (165, 150), (110, 95), (55, 150)]
    big = [(235, 245), (340, 245), (358, 145), (287, 78), (218, 145)]
    body = [poly(small), poly(big)]
    for pts in (small, big):
        for i in range(5):
            body.append(line(pts[i], pts[(i + 1) % 5]))
    body += [line(small[0], small[1], 4.0), line(big[0], big[1], 4.0),
             seg_lab(small[0], small[1], "6 cm", 20, side=1),
             seg_lab(big[0], big[1], "对应边=?", 20, side=1),
             text(215, 300, "相似比为2:3（示意图）", 16)]
    return svg(430, 320, "".join(body))



# ------------------------------------------------------------------ 中线/角平分/对称/变换
def g_130_q3():
    # AD中线延长DE=AD，AB=9、AC=5、CE=AB（题干已给），AD整数个数=?
    A, B, C = (95, 70), (60, 215), (255, 215)
    D = mid(B, C)
    E = (D[0] + (D[0] - A[0]), D[1] + (D[1] - A[1]))
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(A, E), line(C, E, 3.2),
            eq_ticks(A, D, 1), eq_ticks(D, E, 1),
            eq_ticks(B, D, 2), eq_ticks(D, C, 2),
            dot(D), dot(E),
            seg_lab(A, B, "AB=9", 36, side=1),
            seg_lab(A, C, "AC=5", 34, side=-1),
            seg_lab(C, E, "CE=AB", 38, side=-1),
            lab(A, "A", -14, -8), lab(B, "B", -15, 14), lab(C, "C", 16, 10),
            lab(D, "D", -10, 24), lab(E, "E", 14, 14),
            text(180, 408, "AD为中线，DE=AD（示意图）", 16),
            text(180, 434, "AD为整数时可取几个值？", 15)]
    return svg(365, 452, "".join(body))


def g_129_q2():
    # P到OA/OB距离都是5、∠AOB=60°，∠AOP=?；作图∠AOB约72°、
    # P明显偏离角平分线（作图∠AOP约24°），两垂线段明显不等长失真
    O = (80, 255)
    A = (345, 255)
    B = (80 + 222 * math.cos(math.radians(72)), 255 - 222 * math.sin(math.radians(72)))
    P = (80 + 170 * math.cos(math.radians(24)),
         255 - 170 * math.sin(math.radians(24)))
    f1 = (P[0], 255)
    # P 到 OB 的垂足（投影）
    vx, vy = B[0] - O[0], B[1] - O[1]
    t = ((P[0] - O[0]) * vx + (P[1] - O[1]) * vy) / (vx * vx + vy * vy)
    f2 = (O[0] + vx * t, O[1] + vy * t)
    body = [line(O, A), line(O, B), line(O, P, 2.0, dash="7 6"),
            line(P, f1, 2.0, dash="6 5"), line(P, f2, 2.0, dash="6 5"),
            right_mark(f1, P, A, 13), right_mark(f2, P, B, 13),
            angle_arc(A, O, B, 46, "60°", 15, extra=26),
            angle_arc(P, O, A, 78, "?", 16, extra=16),
            dot(P, 4.2), dot(O),
            seg_lab(P, f1, "5", 18, side=-1),
            seg_lab(P, f2, "5", 18, side=-1),
            lab(O, "O", -16, 16), lab(A, "A", 14, 6), lab(B, "B", -6, -14),
            lab(P, "P", 16, -8),
            text(215, 308, "∠AOP=?（示意图）", 16)]
    return svg(385, 328, "".join(body))


def g_135_q2():
    # A到l距离3.5，A′与A关于l对称，AA′=?；不画等长记号/直角记号
    # （AM=MA′、AA′⊥l是待推结论），A′到l的作图距离明显短于A侧失真，
    # 只标A侧给定距离；轴线截断避开AA′=?标注
    A, Ap, M = (95, 150), (275, 150), (200, 150)
    body = [line((200, 45), (200, 188), 2.2, dash="8 6"),
            line(A, Ap, 2.0, dash="6 5"),
            dot(A, 4.2), dot(Ap, 4.2), dot(M),
            seg_lab(A, M, "3.5 cm", 20, side=-1),
            dim_h(95, 275, 222, "AA′=?"),
            lab(A, "A", -16, 4), lab(Ap, "A′", 18, 4),
            text(216, 42, "l", 17),
            text(200, 268, "A′与A关于直线l对称（示意图）", 15)]
    return svg(400, 286, "".join(body))


def g_245_q2():
    # 绕O旋转，AB=7、∠A=40°，A′B′/∠A′=?；像点按绕O顺时针旋转100°
    # 公式计算（保手性、非镜像），整体再缩放0.92失真；半径虚线只画到
    # 旋转弧端点，避开40°/?标签
    mk = "b7a_245_q2_arr"
    O = (210, 195)
    A, B, C = (80, 90), (165, 65), (100, 175)
    th = math.radians(100)
    def rot(p):
        dx, dy = p[0] - O[0], p[1] - O[1]
        return (O[0] + 0.92 * (dx * math.cos(th) - dy * math.sin(th)),
                O[1] + 0.92 * (dx * math.sin(th) + dy * math.cos(th)))
    Ap, Bp, Cp = rot(A), rot(B), rot(C)
    ua = unit(A[0] - O[0], A[1] - O[1])
    uap = unit(Ap[0] - O[0], Ap[1] - O[1])
    arc1 = (O[0] + 70 * ua[0], O[1] + 70 * ua[1])
    arc2 = (O[0] + 70 * uap[0], O[1] + 70 * uap[1])
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([Ap, Bp, Cp]), line(Ap, Bp), line(Bp, Cp), line(Cp, Ap),
            thin(O, arc1, dash="6 5"), thin(O, arc2, dash="6 5"),
            '<path d="M %s %s A 70 70 0 0 1 %s %s" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-dasharray="6 5" '
            'marker-end="url(#%s)"/>'
            % (n(arc1[0]), n(arc1[1]), n(arc2[0]), n(arc2[1]), mk),
            angle_arc(B, A, C, 28),
            text(A[0] + 36, A[1] + 24, "40°", 15),
            angle_arc(Bp, Ap, Cp, 26),
            text(Ap[0] - 29, Ap[1] + 34, "?", 15),
            seg_lab(A, B, "AB=7", 24, side=-1),
            seg_lab(Ap, Bp, "A′B′=?", 42, t=0.5, side=-1),
            dot(O), lab(O, "O", -16, 18),
            lab(A, "A", -15, -6), lab(B, "B", 8, -12), lab(C, "C", -16, 14),
            lab(Ap, "A′", 6, -12), lab(Bp, "B′", 16, 4), lab(Cp, "C′", -18, 4),
            text(215, 272, "绕点O旋转，∠A′=?（示意图）", 15)]
    return svg(430, 292, "".join(body), mk)


def g_072_q3():
    # 平移 A→D、B→E，AD=5cm，BE=?；BE作图明显短于AD失真
    # （AD约191px、BE约168px，防按图量出等长），AD标签在线段上方
    mk = "b7a_072_q3_arr"
    A, B, C = (60, 230), (175, 230), (105, 125)
    D, E, F = (240, 165), (335, 180), (270, 75)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            line(A, D, 2.0, dash="7 6", marker=mk),
            line(B, E, 2.0, dash="7 6", marker=mk),
            seg_lab(A, D, "AD=5 cm", 26, t=0.72, side=-1),
            seg_lab(B, E, "BE=?", 22, t=0.5, side=1),
            lab(A, "A", -14, 14), lab(B, "B", 12, 18), lab(C, "C", 0, -14),
            lab(D, "D", -18, -12), lab(E, "E", 15, 12), lab(F, "F", 0, -14),
            text(215, 282, "△ABC平移得到△DEF（示意图）", 15)]
    return svg(430, 300, "".join(body), mk)


# ------------------------------------------------------------------ 矩形/篱笆
def g_199_q5():
    # 靠墙篱笆50m，垂直边x、平行边y=50-2x，x整数个数=?
    x1, x2, y1, y2 = 85, 335, 95, 240
    body = [line((45, y1), (375, y1), 3.4)]
    for wx in range(60, 376, 26):
        body.append(line((wx, y1), (wx - 12, y1 - 14), 1.8))
    body += [poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)]),
             line((x1, y1), (x1, y2)), line((x2, y1), (x2, y2)),
             line((x1, y2), (x2, y2)),
             right_mark((x1, y2), (x1, y1), (x2, y2), 13),
             right_mark((x2, y2), (x2, y1), (x1, y2), 13),
             seg_lab((x1, y1), (x1, y2), "x m", 30, side=1),
             seg_lab((x2, y1), (x2, y2), "x m", 30, side=-1),
             seg_lab((x1, y2), (x2, y2), "y m", 20, side=1),
             text(210, 62, "墙（靠墙一面不用篱笆）", 15),
             text(210, 300, "篱笆长50 m，y=50-2x", 16),
             text(210, 328, "x可取的整数值共有几个？", 15)]
    return svg(420, 346, "".join(body))


def g_195_q4():
    # 周长20、一边x、面积式y=x(10-x)（题干已给），x整数个数=?；
    # 另一边长不标（题干未显式给出，防替学生推出10-x）
    x1, x2, y1, y2 = 80, 330, 90, 235
    body = [poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)]),
            line((x1, y1), (x2, y1)), line((x2, y1), (x2, y2)),
            line((x2, y2), (x1, y2)), line((x1, y2), (x1, y1)),
            right_mark((x1, y1), (x2, y1), (x1, y2), 13),
            seg_lab((x1, y1), (x2, y1), "x cm", 20, side=-1),
            text(205, 162, "面积 y=x(10-x)", 16),
            text(205, 288, "周长为20 cm", 16),
            text(205, 316, "x可取的整数值共有几个？", 15)]
    return svg(415, 334, "".join(body))


def g_228_q1():
    # 周长20、面积24，长/宽=?；长宽比示意失真（画约1.9:1）
    x1, x2, y1, y2 = 70, 340, 95, 237
    body = [poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)]),
            line((x1, y1), (x2, y1)), line((x2, y1), (x2, y2)),
            line((x2, y2), (x1, y2)), line((x1, y2), (x1, y1)),
            right_mark((x1, y1), (x2, y1), (x1, y2), 13),
            seg_lab((x1, y1), (x2, y1), "长=?", 20, side=-1),
            seg_lab((x2, y1), (x2, y2), "宽=?", 36, side=-1),
            text(205, 166, "周长20 cm，面积24 cm²", 16),
            text(205, 288, "示意图", 15)]
    return svg(430, 306, "".join(body))


# ------------------------------------------------------------------ 梯子/影长/投影/圆
def g_176_q1():
    # 梯子13m、底端离墙5m，顶端高=?；比例示意失真
    gy, wx = 265, 95
    top, bot = (wx, 70), (285, gy)
    body = [hatch_wall(wx, 45, gy, side=-1),
            line((45, gy), (360, gy)),
            line(top, bot, 4.2),
            line((wx + 14, gy), (wx + 14, 74), 2.0, dash="6 5"),
            right_mark((wx, gy), top, bot, 14),
            seg_lab(top, bot, "梯子长13 m", 42, side=-1),
            dim_h(wx, 285, gy + 30, "底端离墙5 m"),
            text(158, 212, "顶端离地=?", 15),
            text(205, 338, "示意图", 15)]
    return svg(385, 356, "".join(body))


def g_176_q3():
    # 梯子25m、顶端高24m、下滑4m，底端外滑=?；两位置比例示意失真，
    # 不标初始底距与下滑后顶高（均为待推量）
    gy, wx = 275, 90
    top1, bot1 = (wx, 55), (245, gy)
    top2, bot2 = (wx, 105), (322, gy)
    body = [hatch_wall(wx, 35, gy, side=-1),
            line((40, gy), (395, gy)),
            line(top1, bot1, 3.0, opacity="0.45"),
            line(top2, bot2, 4.2),
            # 高度虚线延伸至初始顶端，带端标，就近标原高
            line((wx + 16, gy), (wx + 16, 55), 2.0, dash="6 5"),
            thin((wx, 55), (wx + 22, 55)),
            line((wx - 34, 55), (wx - 34, 105), 1.8),
            line((wx - 34, 105), (wx - 40, 93), 1.8),
            line((wx - 34, 105), (wx - 28, 93), 1.8),
            dim_h(bot1[0], bot2[0], gy + 32, "外滑=?"),
            seg_lab(top2, bot2, "梯子长25 m", 40, t=0.55, side=-1),
            text(152, 78, "原高24 m", 15),
            text(44, 42, "下滑4 m", 15),
            dot(bot1), dot(bot2),
            text(215, 352, "示意图（虚影为下滑前位置）", 15)]
    return svg(420, 370, "".join(body))


def _shadow_scene(pole_h, obj_h, obj_shadow,
                  pole_lab, ps_lab, obj_lab, os_lab, title):
    # 平行投影：右物光线取影尖到树冠圆的切线（不穿冠），左物影长
    # 按同一光线斜率反推，两束光线严格平行；影长/高比例失真防量
    gy = 265
    px, ox = 85, 265
    crown = (ox, gy - obj_h - 16)
    tip = (ox + obj_shadow, gy)
    dx, dy = tip[0] - crown[0], tip[1] - crown[1]
    dist = math.hypot(dx, dy)
    a = 17 * 17 / dist
    hh = 17 * math.sqrt(dist * dist - 17 * 17) / dist
    ux, uy = dx / dist, dy / dist
    # 两切点取上方一个
    cand = [(crown[0] + a * ux - hh * uy, crown[1] + a * uy + hh * ux),
            (crown[0] + a * ux + hh * uy, crown[1] + a * uy - hh * ux)]
    tang = min(cand, key=lambda p: p[1])
    slope = (tip[1] - tang[1]) / (tip[0] - tang[0])
    pole_shadow = pole_h / slope
    body = [line((35, gy), (430, gy)),
            line((px, gy), (px, gy - pole_h)),
            line((px, gy), (px + pole_shadow, gy), 4.2),
            line((px, gy - pole_h), (px + pole_shadow, gy), 1.8, dash="6 5"),
            line((ox, gy), (ox, gy - obj_h)),
            circ(crown, 17),
            line((ox, gy), tip, 4.2),
            line(tang, tip, 1.8, dash="6 5"),
            text(px - 34, gy - pole_h / 2, pole_lab, 15),
            text(px + pole_shadow / 2, gy + 24, ps_lab, 15),
            text(ox - 42, gy - obj_h / 2, obj_lab, 15),
            text(ox + obj_shadow / 2, gy + 24, os_lab, 15),
            text(232, 322, title, 15)]
    return svg(465, 340, "".join(body))


def g_274_q2():
    # 竹竿2m影1.5m，树影6m，树高=?；比例示意失真、光线严格平行
    return _shadow_scene(88, 128, 150,
                         "竹竿2 m", "影长1.5 m", "树高=?", "影长6 m",
                         "同一时刻（示意图）")


def g_281_q3():
    # 物体3m影2m，另一影5m，高=?；比例示意失真、光线严格平行
    return _shadow_scene(96, 122, 148,
                         "高3 m", "影长2 m", "高=?", "影长5 m",
                         "同一时刻阳光下（示意图）")


def g_h182_q2():
    # 半径10、弦心距6，弦长（管道在圆内一段）=?；弦心距作图约0.42r失真
    O, r = (175, 170), 118
    A, B, M = (225, 63), (225, 277), (225, 170)
    # 右侧圆外竖直全弦标尺（A→B），弦长标注不压弦/圆周
    sx = 340
    body = [circ(O, r), line(A, B, 3.6), thin(O, A), line(O, M),
            right_mark(M, O, A, 14), dot(O), dot(M),
            thin(A, (sx, A[1]), dash="6 5"), thin(B, (sx, B[1]), dash="6 5"),
            line((sx, A[1]), (sx, B[1]), 1.8),
            line((sx, A[1]), (sx - 5, A[1] + 11), 1.8),
            line((sx, A[1]), (sx + 5, A[1] + 11), 1.8),
            line((sx, B[1]), (sx - 5, B[1] - 11), 1.8),
            line((sx, B[1]), (sx + 5, B[1] - 11), 1.8),
            seg_lab(O, A, "半径10", 40, side=-1),
            text(190, 198, "弦心距6", 16),
            text(sx + 28, 170, "弦长 AB = ?", 15, rotate=-90),
            lab(O, "O", -16, 4), lab(A, "A", 16, -6), lab(B, "B", 16, 20),
            text(200, 322, "示意图", 15)]
    return svg(450, 340, "".join(body))


FIGURES = {
    "cnm_276_q5": g_276_q5,
    "cnm_187_q2": g_187_q2,
    "cnm_278_q1": g_278_q1,
    "cnm_276_q3": g_276_q3,
    "cnm_272_q4": g_272_q4,
    "cnm_271_q4": g_271_q4,
    "cnm_130_q3": g_130_q3,
    "cnm_129_q2": g_129_q2,
    "cnm_125_q4": g_125_q4,
    "cnm_124_q5": g_124_q5,
    "cnm_135_q2": g_135_q2,
    "cnm_245_q2": g_245_q2,
    "cnm_139_q4": g_139_q4,
    "cnm_276_q2": g_276_q2,
    "cnm_h094_q2": g_h094_q2,
    "cnm_199_q5": g_199_q5,
    "cnm_195_q4": g_195_q4,
    "cnm_228_q1": g_228_q1,
    "cnm_072_q3": g_072_q3,
    "cnm_176_q3": g_176_q3,
    "cnm_274_q2": g_274_q2,
    "cnm_281_q3": g_281_q3,
    "cnm_270_q2": g_270_q2,
    "cnm_h182_q2": g_h182_q2,
    "cnm_176_q1": g_176_q1,
}

FORBIDDEN = ("<script", "<image", "<foreignObject", "<use", "http://", "https://",
             "href", "@import", "url(http")

# 答案数值不得出现在 SVG 文本中（给定量除外，逐题白名单为题干给定数）
ANSWER_TOKENS = {
    "cnm_276_q5": ["15"], "cnm_187_q2": ["13"], "cnm_272_q4": ["10"],
    "cnm_271_q4": ["18"], "cnm_129_q2": ["30"], "cnm_125_q4": ["55"],
    "cnm_135_q2": ["7"], "cnm_139_q4": ["15"], "cnm_h094_q2": ["5"],
    "cnm_199_q5": ["24"], "cnm_195_q4": ["9"], "cnm_176_q3": ["8"],
    "cnm_274_q2": ["8"], "cnm_281_q3": ["7.5"], "cnm_270_q2": ["9"],
    "cnm_h182_q2": ["16"], "cnm_176_q1": ["12"],
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验：合法XML、viewBox、无外链/禁用标签、marker id b7a_ 前缀且唯一、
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
        for mid in re.findall(r'<marker id="([^"]+)"', s):
            if not mid.startswith("b7a_"):
                errors.append("%s marker id %s 无 b7a_ 前缀" % (qid, mid))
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
                anchor = el.get("text-anchor", "middle")
                x0 = x - tw / 2 if anchor == "middle" else x
                x1 = x + tw / 2 if anchor == "middle" else x + tw
                if el.get("transform"):
                    x0 = x1 = x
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
           "<title>fig_batch7_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次7组A 数学25题</h1>%s</body></html>" % "".join(cards))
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
          "foreignObject/use、marker id 带 b7a_ 前缀且唯一、文本在 viewBox 内、"
          "答案数值不入图" % len(out))
    if args.preview:
        write_preview(out, args.preview)
