#!/usr/bin/env python3
"""P1 补图批次6 组A：数学25题原创内联SVG（自包含，不依赖仓库模块）。

只画题干构型与给定量，待求量只标字母/问号，不把答案数值/结论画进图；
未知角/未知长用示意比例并在图中注明「示意」。全部 currentColor，
字号15-18，viewBox留白。箭头 marker id 带 b6a_ 前缀，全局唯一。

预审替换（原组A 12题图即答案/概念判别，换候选池同科目构型题）：
  cnm_134_q2 半径应大于一半：画弧相交即泄选项 -> cnm_113_q3 中线面积
  cnm_h196_q1/q2 直线与椭圆交点个数：准确作图即数出答案 -> cnm_174_q3 / cnm_185_q1
  cnm_p014_q4、cnm_p254_q1 哪种立体会滚动：概念判别 -> cnm_187_q3 / cnm_244_q3
  cnm_p255_q4 七巧板几种图形：画出即数出种类 -> cnm_252_q2 等圆心角弦长
  cnm_119_q4 悬线交点判别：画到中点即泄选项 -> cnm_274_q1 影长测旗杆
  cnm_202_q3 一次函数截距选项：准确画线即泄选项 -> cnm_239_q1 反比例函数面积
  cnm_252_q1 等圆心角弧弦关系：概念判别 -> cnm_280_q3 坡度求铅直高度
  cnm_260_q4 圆与坐标轴位置关系：准确作图即泄选项 -> cnm_259_q5 点到圆最远距离
  cnm_h144_q4 向量纵坐标：纯读数、图为装饰 -> cnm_130_q5 中线倍长
  cnm_056_q3 平角概念：画出平角即泄选项 -> cnm_121_q3 全等三角形求角

用法：
  python3 fig_batch6_a.py                 # 干跑：打印清单并校验
  python3 fig_batch6_a.py --preview PATH  # 生成预览HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 candidates.json，仅供预览核对，不进 SVG。
META = {
    "cnm_252_q3": ("⊙O 的半径为 4，点 A、B、C、D、E、F 把圆周六等分，求弦 AB 的长。", "4"),
    "cnm_257_q3": ("一个扇形的面积为 12π，半径为 6，求它的圆心角的度数。", "120"),
    "cnm_282_q2": ("线段 AB 长 6 cm，平行于投影面，投影线垂直于投影面，则 AB 的正投影的长度是多少？（单位：cm）", "6"),
    "cnm_134_q3": ("用尺规作出线段 AB 的垂直平分线，它与 AB 的交点为 M。若 AB=7.6 cm，则 AM 的长是多少？（单位：cm）", "3.8"),
    "cnm_132_q4": ("△ABC 与 △A′B′C′ 关于直线 l 对称，AB=5，△ABC 的周长为 16，B′C′=7，求 A′C′ 的长。", "4"),
    "cnm_257_q4": ("扇形的弧长为 4π，半径为 5，它的面积为 kπ，求 k 的值。", "10"),
    "cnm_h182_q4": ("半径 5 的圆，一条弦的弦心距是 3。弦长比直径少多少？", "2"),
    "cnm_256_q1": ("半径 6，圆心角 60° 的弧长？（弧长可写成 kπ 的形式，只填 k 的值）", "2"),
    "cnm_256_q5": ("半径为 2 的圆中，长度为 π 的弧所对的圆心角是多少度？", "A"),
    "cnm_271_q2": ("△ABC 中 ∠A=50°，∠B=60°；△DEF 中 ∠D=50°，∠F=70°。这两个三角形怎么样？", "A"),
    "cnm_h059_q2": ("半径为 4、弧长为 8，圆心角是多少弧度？", "2"),
    "cnm_h059_q3": ("半径为 3、圆心角为 1 弧度，弧长是多少？", "3"),
    "cnm_h178_q3": ("圆心 (2，0)，半径 5。圆与 x 轴正半轴交点的横坐标是多少？", "7"),
    "cnm_113_q3": ("AD 是 △ABC 中 BC 边上的中线，△ABC 的面积为 30 cm²，求 △ABD 的面积（单位：cm²）。", "15"),
    "cnm_174_q3": ("在 Rt△ABC 中，∠C=90°，AB=17，AC=8，求 △ABC 的面积。", "60"),
    "cnm_185_q1": ("△ABC 中 D、E 分别是 AB、AC 的中点，BC=10，DE 多长？（只填 DE 的长）", "5"),
    "cnm_187_q3": ("Rt△ABC 中，∠C=90°，AC=6，BC=8，求斜边 AB 上的中线 CD 的长。", "5"),
    "cnm_252_q2": ("在同一个圆中，∠AOB=∠COD=50°，弦 AB=6，求弦 CD 的长。", "6"),
    "cnm_274_q1": ("身高 1.6 m 的人影长 2 m，同一时刻旗杆影长 15 m，旗杆多高？（单位：m）", "12"),
    "cnm_239_q1": ("点 P 在 y=6/x 上，PA⊥x 轴于 A，△POA 面积是多少？", "3"),
    "cnm_280_q3": ("斜坡的坡度为 3:4，斜坡长（坡面长度）为 50 m，求铅直高度。（单位：m）", "30"),
    "cnm_259_q5": ("⊙O 的半径为 5，点 P 在⊙O 外，点 P 到⊙O 上各点的最短距离为 3，求点 P 到⊙O 上各点的最长距离。", "13"),
    "cnm_130_q5": ("AD 是 △ABC 的中线，延长 AD 至 E 使 DE=AD，连接 CE。若 AB=7，求 CE 的长。", "7"),
    "cnm_244_q3": ("点 O 为旋转中心，点 A 绕点 O 旋转后得到点 A′，已知 OA=5，∠AOA′=90°，求 AA′ 的平方（即 AA′^2 的值）。", "50"),
    "cnm_121_q3": ("△ABC≌△DEF，∠A=40°，∠E=60°，求 ∠C 的度数。", "80"),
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


def pt_circle(o, r, deg):
    t = math.radians(deg)
    return (o[0] + r * math.cos(t), o[1] - r * math.sin(t))


def foot(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy)
    return (a[0] + vx * t, a[1] + vy * t)


def arc_path(o, r, deg1, deg2, sw=2.6):
    """数学角 deg1->deg2 的圆弧（逆时针为正，deg2>deg1 时取该向弧）。"""
    p1, p2 = pt_circle(o, r, deg1), pt_circle(o, r, deg2)
    sweep_deg = (deg2 - deg1) % 360
    large = 1 if sweep_deg > 180 else 0
    return ('<path d="M %s %s A %s %s 0 %d 0 %s %s" fill="none" stroke="currentColor" '
            'stroke-width="%s"/>' % (n(p1[0]), n(p1[1]), n(r), n(r), large,
                                     n(p2[0]), n(p2[1]), n(sw)))


def sector(o, r, deg1, deg2):
    """扇形：两半径 + 弧 + 浅填充。"""
    p1, p2 = pt_circle(o, r, deg1), pt_circle(o, r, deg2)
    sweep_deg = (deg2 - deg1) % 360
    large = 1 if sweep_deg > 180 else 0
    fill = ('<path d="M %s %s L %s %s A %s %s 0 %d 0 %s %s z" fill="currentColor" '
            'fill-opacity="0.08" stroke="none"/>'
            % (n(o[0]), n(o[1]), n(p1[0]), n(p1[1]), n(r), n(r), large,
               n(p2[0]), n(p2[1])))
    return fill + line(o, p1) + line(o, p2) + arc_path(o, r, deg1, deg2)


def tri_apex(base_l, base_r, ang_l_deg, ang_r_deg):
    """底边两端内角给定，求顶点坐标（屏幕坐标，y 向下）。"""
    lx, ly = base_l
    rx, ry = base_r
    tl = math.tan(math.radians(ang_l_deg))
    tr = math.tan(math.radians(ang_r_deg))
    # 左射线 y = ly - tl (x-lx)；右射线 y = ry - tr (rx-x)
    x = (ly - ry + tl * lx + tr * rx) / (tl + tr)
    y = ly - tl * (x - lx)
    return (x, y)


# ------------------------------------------------------------------ 保留题
def g_252_q3():
    # 六等分圆周，半径4，弦 AB 待求（不标数值）
    O, r = (190, 165), 112
    names = "ABCDEF"
    pts = [pt_circle(O, r, 90 - 60 * i) for i in range(6)]
    body = [circ(O, r)]
    for i in range(6):
        body.append(thin(pts[i], pts[(i + 1) % 6]))
    body += [line(pts[0], pts[1], 3.6), thin(O, pts[0]), thin(O, pts[1]), dot(O)]
    offs = [(0, -16), (18, -6), (18, 16), (0, 24), (-18, 16), (-18, -6)]
    for p, nm, (dx, dy) in zip(pts, names, offs):
        body.append(dot(p))
        body.append(lab(p, nm, dx, dy))
    body += [lab(O, "O", -17, 20),
             seg_lab(pts[0], pts[1], "AB=?", 38, side=-1),
             text(190, 330, "半径为4，六等分圆周", 16)]
    return svg(380, 348, "".join(body))


def g_257_q3():
    # 扇形面积12π、半径6，圆心角 θ 待求；示意角80°不按真值画
    O, r = (105, 245), 155
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, 80)
    body = [sector(O, r, 0, 80),
            angle_arc(p1, O, p2, 42, "θ=?", 16, extra=26),
            seg_lab(O, p1, "6", 18, side=1),
            dot(O), lab(O, "O", -16, 14),
            text(268, 112, "扇形面积=12π", 16),
            text(205, 300, "示意图", 15)]
    return svg(360, 322, "".join(body))


def g_282_q2():
    # AB=6cm 平行于投影面，投影线垂直于投影面，A′B′ 不标长
    A, B = (85, 85), (295, 85)
    Ap, Bp = (85, 245), (295, 245)
    body = [line((35, 245), (355, 245)), line(A, B),
            line(A, Ap, 2.0, dash="6 5"), line(B, Bp, 2.0, dash="6 5"),
            line(Ap, Bp, 4.2),
            right_mark(Ap, A, Bp, 13), right_mark(Bp, B, Ap, 13),
            seg_lab(A, B, "AB=6 cm", 20, side=-1),
            seg_lab(Ap, Bp, "A′B′=?", 22, side=1),
            lab(A, "A", -15, 4), lab(B, "B", 16, 4),
            lab(Ap, "A′", -14, -12), lab(Bp, "B′", 15, -12),
            text(322, 278, "投影面", 15)]
    return svg(390, 296, "".join(body))


def g_134_q3():
    # AB=7.6cm，垂直平分线交 AB 于 M，AM 待求
    A, B, M = (70, 190), (320, 190), (195, 190)
    body = [line(A, B), line((195, 55), (195, 232), 2.0, dash="7 6"),
            right_mark(M, (195, 55), B, 14),
            eq_ticks(A, M, 1), eq_ticks(M, B, 1),
            line((70, 218), (320, 218), 1.8),
            line((70, 208), (70, 228), 1.8), line((320, 208), (320, 228), 1.8),
            line((70, 218), (82, 212), 1.8), line((70, 218), (82, 224), 1.8),
            line((320, 218), (308, 212), 1.8), line((320, 218), (308, 224), 1.8),
            dot(M), lab(A, "A", -15, 12), lab(B, "B", 16, 12), lab(M, "M", 17, 20),
            seg_lab(A, M, "AM=?", 20, side=-1),
            text(195, 252, "AB=7.6 cm", 16),
            text(195, 40, "垂直平分线", 15)]
    return svg(390, 300, "".join(body))


def g_132_q4():
    # 关于直线 l 对称，AB=5，B′C′=7，周长16，A′C′ 待求
    A, B, C = (92, 179), (175, 235), (35, 235)
    Ap, Bp, Cp = (308, 179), (225, 235), (365, 235)
    body = [line((200, 95), (200, 272), 2.0, dash="7 6"),
            poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([Ap, Bp, Cp]), line(Ap, Bp), line(Bp, Cp), line(Cp, Ap),
            seg_lab(A, B, "AB=5", 24, side=-1),
            seg_lab(Bp, Cp, "B′C′=7", 20, side=1),
            seg_lab(Ap, Cp, "A′C′=?", 34, side=-1),
            lab(A, "A", -14, -12), lab(B, "B", 8, 22), lab(C, "C", -15, 14),
            lab(Ap, "A′", 14, -12), lab(Bp, "B′", -8, 22), lab(Cp, "C′", 16, 14),
            text(212, 88, "l", 17),
            text(200, 300, "△ABC的周长为16", 16)]
    return svg(432, 318, "".join(body))


def g_257_q4():
    # 弧长4π、半径5，面积 kπ，k 待求；示意角100°
    O, r = (115, 250), 150
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, 100)
    mid_arc = pt_circle(O, r + 26, 50)
    body = [sector(O, r, 0, 100),
            seg_lab(O, p1, "5", 18, side=1),
            text(mid_arc[0] + 18, mid_arc[1], "弧长=4π", 16),
            text(150, 185, "面积=kπ", 16),
            dot(O), lab(O, "O", -16, 14),
            text(270, 300, "k=?（示意图）", 15)]
    return svg(370, 322, "".join(body))


def g_182_q4():
    # 半径5、弦心距3，弦长比直径少多少（弦长/直径均不标数值）
    O, r = (165, 165), 118
    A, B, M = (236, 70), (236, 260), (236, 165)
    body = [circ(O, r), line(A, B), thin(O, A), line(O, M),
            right_mark(M, O, A, 14), dot(O), dot(M),
            seg_lab(O, A, "5", 18, side=-1),
            seg_lab(O, M, "3", 17, side=1),
            line((244, 128), (292, 128), 1.8),
            text(330, 135, "弦长=?", 16),
            lab(O, "O", -16, 4), lab(A, "A", 16, -6), lab(B, "B", 16, 16),
            lab(M, "M", 17, 20),
            text(200, 318, "弦长比直径少 ?", 16)]
    return svg(400, 336, "".join(body))


def g_256_q1():
    # 半径6、圆心角60°，弧长 kπ，k 待求
    O, r = (95, 250), 165
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, 60)
    mid_arc = pt_circle(O, r + 28, 30)
    body = [sector(O, r, 0, 60),
            angle_arc(p1, O, p2, 44, "60°", 16, extra=26),
            seg_lab(O, p1, "6", 18, side=1),
            text(mid_arc[0] + 22, mid_arc[1] + 6, "弧长=kπ", 16),
            dot(O), lab(O, "O", -16, 14),
            text(280, 302, "k=?", 16)]
    return svg(380, 324, "".join(body))


def g_256_q5():
    # 半径2、弧长π，圆心角待求；示意角55°不按真值画
    O, r = (105, 240), 145
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, 55)
    mid_arc = pt_circle(O, r + 26, 28)
    body = [sector(O, r, 0, 55),
            angle_arc(p1, O, p2, 42, "θ=?", 16, extra=26),
            seg_lab(O, p1, "2", 18, side=1),
            text(mid_arc[0] + 20, mid_arc[1], "弧长=π", 16),
            dot(O), lab(O, "O", -16, 14),
            text(240, 292, "示意图", 15)]
    return svg(370, 314, "".join(body))


def g_271_q2():
    # 两三角形只标题干给定角，不写相似/不相似结论；右侧略失真
    # （底边 132≠左侧 150、作图角 63°/43°≠标注 70°/50°）防目视全等提示，注「示意图」
    A, B = (35, 245), (185, 245)
    C = tri_apex(A, B, 50, 60)
    F, D = (245, 245), (377, 245)
    E = tri_apex(F, D, 63, 43)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, F, E]), line(D, F), line(F, E), line(E, D),
            angle_arc(B, A, C, 34, "50°", 15, extra=22),
            angle_arc(A, B, C, 34, "60°", 15, extra=22),
            angle_arc(F, D, E, 34, "50°", 15, extra=22),
            angle_arc(D, F, E, 34, "70°", 15, extra=22),
            lab(A, "A", -14, 14), lab(B, "B", 14, 14), lab(C, "C", 0, -14),
            lab(D, "D", 14, 14), lab(F, "F", -14, 14), lab(E, "E", 0, -14),
            text(215, 300, "示意图", 15)]
    return svg(430, 316, "".join(body))


def g_h059_q2():
    # 半径4、弧长8，圆心角（弧度）待求；示意角70°
    O, r = (105, 240), 145
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, 70)
    mid_arc = pt_circle(O, r + 26, 35)
    body = [sector(O, r, 0, 70),
            angle_arc(p1, O, p2, 42, "θ=?", 16, extra=26),
            seg_lab(O, p1, "4", 18, side=1),
            text(mid_arc[0] + 20, mid_arc[1], "弧长=8", 16),
            dot(O), lab(O, "O", -16, 14),
            text(250, 292, "示意图", 15)]
    return svg(370, 314, "".join(body))


def g_h059_q3():
    # 半径3、圆心角1弧度，弧长待求
    O, r = (105, 240), 145
    deg = math.degrees(1)
    p1, p2 = pt_circle(O, r, 0), pt_circle(O, r, deg)
    mid_arc = pt_circle(O, r + 26, deg / 2)
    body = [sector(O, r, 0, deg),
            angle_arc(p1, O, p2, 42, "1弧度", 15, extra=30),
            seg_lab(O, p1, "3", 18, side=1),
            text(mid_arc[0] + 24, mid_arc[1], "弧长=?", 16),
            dot(O), lab(O, "O", -16, 14)]
    return svg(370, 290, "".join(body))


def g_h178_q3():
    # 圆心(2,0)、半径5，与 x 轴正半轴交点横坐标待求；无刻度、示意比例
    mk = "b6a_h178_q3_arr"
    O = (85, 185)
    C, r = (185, 185), 108
    P = (C[0] + r, 185)
    body = [line((35, 185), (365, 185), 2.2, marker=mk),
            line((85, 300), (85, 45), 2.2, marker=mk),
            circ(C, r), line(C, P), dot(C), dot(P, 4.2), dot(O),
            seg_lab(C, P, "5", 17, side=-1),
            lab(C, "C(2,0)", -6, 26, 15),
            lab(P, "?", 12, -14),
            text(372, 178, "x", 16), text(100, 42, "y", 16),
            lab(O, "O", 14, 20, 15),
            text(200, 330, "示意图（不按比例）", 15)]
    return svg(400, 348, "".join(body), mk)


# ------------------------------------------------------------------ 替换题
def g_113_q3():
    # AD 中线，S△ABC=30，S△ABD 待求
    A, B, C = (172, 55), (65, 255), (315, 255)
    D = (190, 255)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A), line(A, D),
            eq_ticks(B, D, 1), eq_ticks(D, C, 1),
            lab(A, "A", 0, -14), lab(B, "B", -15, 14), lab(C, "C", 16, 14),
            lab(D, "D", 0, 24),
            text(136, 214, "S△ABD=?", 15),
            text(190, 308, "S△ABC=30 cm²，AD为中线", 16)]
    return svg(380, 326, "".join(body))


def g_174_q3():
    # Rt△ABC，∠C=90°，AB=17，AC=8，面积待求（8-15-17 比例）
    C, A, B = (70, 260), (70, 132), (310, 260)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            right_mark(C, A, B, 15),
            seg_lab(C, A, "AC=8", 38, side=-1),
            seg_lab(A, B, "AB=17", 30, side=-1),
            lab(A, "A", -6, -14), lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            text(190, 308, "S△ABC=?", 16)]
    return svg(380, 326, "".join(body))


def g_185_q1():
    # D、E 为 AB、AC 中点，BC=10，DE 待求
    A, B, C = (190, 50), (60, 260), (320, 260)
    D, E = mid(A, B), mid(A, C)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(D, E, 3.4),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1),
            eq_ticks(A, E, 2), eq_ticks(E, C, 2),
            dot(D), dot(E),
            seg_lab(B, C, "BC=10", 20, side=1),
            seg_lab(D, E, "DE=?", 20, side=-1),
            lab(A, "A", 0, -14), lab(B, "B", -15, 14), lab(C, "C", 16, 14),
            lab(D, "D", -17, 2), lab(E, "E", 17, 2)]
    return svg(380, 306, "".join(body))


def g_187_q3():
    # Rt△ABC，AC=6，BC=8，斜边中线 CD 待求（6-8-10 比例）
    C, A, B = (80, 260), (80, 116), (272, 260)
    D = mid(A, B)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(C, D, 3.2), right_mark(C, A, B, 15),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1), dot(D),
            seg_lab(C, A, "AC=6", 38, side=-1),
            seg_lab(C, B, "BC=8", 20, side=1),
            seg_lab(C, D, "CD=?", 30, t=0.45, side=-1),
            lab(A, "A", -6, -14), lab(B, "B", 16, 12), lab(C, "C", -16, 14),
            lab(D, "D", 14, -12)]
    return svg(360, 306, "".join(body))


def g_252_q2():
    # 同圆 ∠AOB=∠COD=50°，弦 AB=6，弦 CD 待求
    O, r = (190, 170), 118
    A, B = pt_circle(O, r, 140), pt_circle(O, r, 90)
    C, D = pt_circle(O, r, -10), pt_circle(O, r, -60)
    body = [circ(O, r), thin(O, A), thin(O, B), thin(O, C), thin(O, D),
            line(A, B, 3.4), line(C, D, 3.4),
            angle_arc(A, O, B, 40, "50°", 15, extra=24),
            angle_arc(C, O, D, 40, "50°", 15, extra=24),
            dot(O), lab(O, "O", -18, 18),
            seg_lab(A, B, "AB=6", 32, side=-1),
            seg_lab(C, D, "CD=?", 34, side=-1),
            lab(A, "A", -17, -4), lab(B, "B", 0, -16),
            lab(C, "C", 17, 8), lab(D, "D", 10, 20)]
    return svg(380, 330, "".join(body))


def g_274_q1():
    # 人高1.6影长2，旗杆影长15，旗杆高待求；示意比例、光线平行
    gy = 265
    px, ph, ps = 85, 72, 120     # 人：含头高96、影120（斜率0.8，与旗杆平行）
    fx, fh, fs = 245, 128, 160   # 旗杆示意高128、影160（同斜率）
    body = [line((35, gy), (425, gy)),
            circ((px, gy - ph - 13), 11), line((px, gy - ph), (px, gy)),
            line((px - 16, gy - ph + 26), (px + 16, gy - ph + 26), 2.2),
            line((px, gy), (px + ps, gy), 4.0),
            line((px, gy - ph - 24), (px + ps, gy), 1.8, dash="6 5"),
            line((fx, gy), (fx, gy - fh)), line((fx, gy - fh), (fx + 34, gy - fh + 12), 2.2),
            line((fx + 34, gy - fh + 12), (fx, gy - fh + 26), 2.2),
            line((fx, gy), (fx + fs, gy), 4.0),
            line((fx, gy - fh), (fx + fs, gy), 1.8, dash="6 5"),
            text(px - 38, gy - 34, "1.6 m", 15),
            text(px + ps / 2, gy + 24, "影长2 m", 15),
            text(fx - 42, gy - 58, "旗杆高=?", 15),
            text(fx + fs / 2, gy + 24, "影长15 m", 15),
            text(225, 322, "示意图（不按比例）", 15)]
    return svg(450, 340, "".join(body))


def g_239_q1():
    # P 在 y=6/x 上，PA⊥x 轴，S△POA 待求；无刻度
    mk = "b6a_239_q1_arr"
    O = (75, 275)
    u = 46
    pts = []
    x = 0.75
    while x <= 5.01:
        pts.append((O[0] + x * u, O[1] - (6.0 / x) * u * 0.62))
        x += 0.25
    curve = ('<path d="M %s" fill="none" stroke="currentColor" stroke-width="2.6"/>'
             % " L ".join("%s %s" % (n(px), n(py)) for px, py in pts))
    P = (O[0] + 2 * u, O[1] - 3 * u * 0.62)
    A = (P[0], O[1])
    body = [line((35, O[1]), (345, O[1]), 2.2, marker=mk),
            line((O[0], 305), (O[0], 35), 2.2, marker=mk),
            poly([O, P, A]), curve, thin(O, P),
            line(P, A, 2.0, dash="6 5"), right_mark(A, P, (345, O[1]), 13),
            dot(P, 4.2), dot(A), dot(O),
            lab(P, "P", 14, -10), lab(A, "A", 6, 24), lab(O, "O", -15, 20, 15),
            text(300, 205, "y=6/x", 16),
            text(352, 268, "x", 16), text(92, 38, "y", 16),
            text(215, 322, "S△POA=?", 16)]
    return svg(380, 340, "".join(body), mk)


def g_280_q3():
    # 坡度3:4，坡面长50m，铅直高度待求（3-4-5 比例）
    A, B, C = (60, 260), (300, 260), (300, 80)
    body = [poly([A, B, C]), line(A, C),
            line(A, B, 2.0, dash="6 5"), line(B, C, 2.0, dash="6 5"),
            line((35, 260), (345, 260)), right_mark(B, C, A, 14),
            seg_lab(A, C, "坡面长=50 m", 42, side=-1),
            seg_lab(B, C, "铅直高度=?", 52, side=-1),
            lab(A, "A", -15, 24), lab(B, "B", 8, 24), lab(C, "C", 16, -6),
            text(150, 70, "坡度为3:4", 16)]
    return svg(410, 308, "".join(body))


def g_259_q5():
    # ⊙O 半径5，P 在圆外，最短距离3，最长距离待求
    O, r = (150, 170), 105
    near, far, P = (255, 170), (45, 170), (335, 170)
    body = [circ(O, r), line(far, P, 2.0, dash="7 6"),
            line((45, 184), (45, 308), 1.8, dash="5 5"),
            line((335, 184), (335, 308), 1.8, dash="5 5"),
            line((45, 300), (335, 300), 1.8),
            line((45, 300), (57, 294), 1.8), line((45, 300), (57, 306), 1.8),
            line((335, 300), (323, 294), 1.8), line((335, 300), (323, 306), 1.8),
            dot(O), dot(near), dot(far), dot(P, 4.2),
            seg_lab(O, near, "r=5", 20, t=0.5, side=-1),
            seg_lab(near, P, "最短=3", 22, side=-1),
            text(190, 330, "最长距离=?", 16),
            lab(O, "O", -6, -16), lab(P, "P", 16, 6)]
    return svg(380, 346, "".join(body))


def g_130_q5():
    # AD 中线，延长至 E 使 DE=AD，AB=7，CE 待求
    A, B, C = (90, 75), (60, 220), (250, 220)
    D = mid(B, C)
    E = (D[0] + (D[0] - A[0]), D[1] + (D[1] - A[1]))
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(A, E), line(C, E, 3.2),
            eq_ticks(A, D, 1), eq_ticks(D, E, 1),
            eq_ticks(B, D, 2), eq_ticks(D, C, 2),
            dot(D), dot(E),
            seg_lab(A, B, "AB=7", 36, side=1),
            seg_lab(C, E, "CE=?", 34, side=-1),
            lab(A, "A", -14, -8), lab(B, "B", -15, 14), lab(C, "C", 16, 10),
            lab(D, "D", -8, 24), lab(E, "E", 14, 14),
            text(170, 410, "AD为中线，DE=AD", 16)]
    return svg(360, 428, "".join(body))


def g_244_q3():
    # OA=5，∠AOA′=90°，AA′² 待求
    O, A, Ap = (110, 245), (110, 95), (260, 245)
    body = [poly([O, A, Ap]), line(O, A), line(O, Ap),
            line(A, Ap, 2.2, dash="7 6"),
            right_mark(O, A, Ap, 15), dot(O), dot(A), dot(Ap),
            seg_lab(O, A, "OA=5", 38, side=-1),
            seg_lab(A, Ap, "AA′²=?", 32, side=-1),
            lab(O, "O", -16, 16), lab(A, "A", -6, -14), lab(Ap, "A′", 16, 12),
            text(185, 300, "∠AOA′=90°", 16)]
    return svg(350, 318, "".join(body))


def g_121_q3():
    # △ABC≌△DEF，∠A=40°，∠E=60°，∠C 待求
    A, B = (35, 250), (175, 250)
    C = tri_apex(A, B, 40, 60)
    D, E = (235, 250), (375, 250)
    F = tri_apex(D, E, 40, 60)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            angle_arc(B, A, C, 34, "40°", 15, extra=22),
            angle_arc(A, C, B, 28, "?", 16, extra=18),
            angle_arc(D, E, F, 34, "60°", 15, extra=22),
            lab(A, "A", -14, 14), lab(B, "B", 14, 14), lab(C, "C", 0, -14),
            lab(D, "D", -14, 14), lab(E, "E", 14, 14), lab(F, "F", 0, -14),
            text(205, 300, "△ABC≌△DEF，∠C=?", 16)]
    return svg(410, 318, "".join(body))


FIGURES = {
    "cnm_252_q3": g_252_q3,
    "cnm_257_q3": g_257_q3,
    "cnm_282_q2": g_282_q2,
    "cnm_134_q3": g_134_q3,
    "cnm_132_q4": g_132_q4,
    "cnm_257_q4": g_257_q4,
    "cnm_h182_q4": g_182_q4,
    "cnm_256_q1": g_256_q1,
    "cnm_256_q5": g_256_q5,
    "cnm_271_q2": g_271_q2,
    "cnm_h059_q2": g_h059_q2,
    "cnm_h059_q3": g_h059_q3,
    "cnm_h178_q3": g_h178_q3,
    "cnm_113_q3": g_113_q3,
    "cnm_174_q3": g_174_q3,
    "cnm_185_q1": g_185_q1,
    "cnm_187_q3": g_187_q3,
    "cnm_252_q2": g_252_q2,
    "cnm_274_q1": g_274_q1,
    "cnm_239_q1": g_239_q1,
    "cnm_280_q3": g_280_q3,
    "cnm_259_q5": g_259_q5,
    "cnm_130_q5": g_130_q5,
    "cnm_244_q3": g_244_q3,
    "cnm_121_q3": g_121_q3,
}

FORBIDDEN = ("<script", "<image", "<foreignObject", "<use", "http://", "https://",
             "href", "@import", "url(http")


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验：合法XML、viewBox、无外链/禁用标签、marker id b6a_ 前缀且唯一、
    文本估算框在 viewBox 内、文本中心两两距离。返回 (errors, warnings, min_dist)。"""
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
            if not mid.startswith("b6a_"):
                errors.append("%s marker id %s 无 b6a_ 前缀" % (qid, mid))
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
                content = el.text or ""
                tw = _text_width(content, size)
                anchor = el.get("text-anchor", "middle")
                x0 = x - tw / 2 if anchor == "middle" else x
                x1 = x + tw / 2 if anchor == "middle" else x + tw
                if el.get("transform"):
                    x0 = x1 = x
                if x0 < 0 or x1 > w or y - size < 0 or y > h:
                    errors.append("%s 文本「%s」估算框越界 x[%.0f,%.0f] y=%.0f viewBox %.0fx%.0f"
                                  % (qid, content, x0, x1, y, w, h))
                texts.append((x, y, content))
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
            '<figure style="display:inline-block;width:460px;vertical-align:top;'
            'margin:8px;border:1px solid #999;padding:10px;color:#111">'
            "<figcaption><b>%s</b><br>%s<br>答案：%s</figcaption>%s</figure>"
            % (qid, html.escape(prompt), html.escape(answer), s))
    doc = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
           "<title>fig_batch6_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次6组A 数学25题</h1>%s</body></html>" % "".join(cards))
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
          "foreignObject/use、marker id 带 b6a_ 前缀且唯一、文本在 viewBox 内"
          % len(out))
    if args.preview:
        write_preview(out, args.preview)
