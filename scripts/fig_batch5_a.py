#!/usr/bin/env python3
"""P1 补图批次5 组A：初中数学几何25题原创内联SVG（自包含，不依赖仓库模块）。

只画题干给定量（边长/角度/平行相等垂直关系可用记号），待求量不标数值、
不写答案/结论词；不画题干未给的等长/垂直/平行。全部 currentColor，
字号16-18（坐标刻度13-14），viewBox留白。箭头 marker id 带 b5a_ 前缀。

用法：
  python3 fig_batch5_a.py                 # 干跑：打印清单并校验
  python3 fig_batch5_a.py --preview PATH  # 生成预览HTML（id+题干+答案+SVG）
"""
import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 candidates.json，仅供预览核对，不进 SVG。
META = {
    "cnm_063_q4": ("直线 AB、CD 相交于点 O，∠AOC+∠BOD=100°，则 ∠AOD 是多少度？", "130"),
    "cnm_065_q5": ("在 △ABC 中，∠C=90°，AC=3 cm，BC=4 cm，AB=5 cm，则点 C 到直线 AB 的距离是多少 cm？（写成小数）", "2.4"),
    "cnm_068_q4": ("直线 a、b 被直线 c 所截，∠1 与 ∠2 是内错角，∠1=3x+10°，∠2=5x-30°，若 a∥b，求 x 的值。", "20"),
    "cnm_069_q3": ("a∥b，直线 c 与 a、b 相交，∠1 与 ∠2 是同旁内角，∠1=2x+20°，∠2=3x-10°，求 ∠1 的度数。", "88"),
    "cnm_073_q4": ("△ABC 的顶点为 A(0,0)、B(4,0)、C(0,3)，平移后点 A 的对应点为 A′(2,1)，求点 C 的对应点 C′ 的坐标。（依次填横、纵坐标，用逗号隔开）", "2，4"),
    "cnm_085_q4": ("以学校旗杆为原点，正东为 x 轴正方向，正北为 y 轴正方向，1 个单位长度表示 10 m。食堂的坐标为 (3, -4)，宿舍的坐标为 (3, 2)，两地相距多少米？（单位：m）", "60"),
    "cnm_114_q2": ("AD 是 △ABC 的角平分线，∠BAD=25°，则 ∠BAC 是多少度？", "50"),
    "cnm_117_q4": ("三角形的一个外角为 120°，与它不相邻的两个内角之比为 1:3，求其中较大的那个内角的度数。", "90"),
    "cnm_122_q3": ("△ABC 与 △DEF 中，AB=DE，AC=DF，BC=2x+1，EF=13。若要用 SSS 判定它们全等，则 x 应等于多少？", "6"),
    "cnm_127_q4": ("用尺规作 ∠AOB 的平分线 OP（OC=OD，CP=DP，P 在角内）。若 ∠AOB=70°，求 ∠AOP 的度数。", "35"),
    "cnm_133_q3": ("点 P 在线段 AB 的垂直平分线上，PA=2x+1，PB=3x-4，求 x 的值。", "5"),
    "cnm_134_q5": ("线段 AB=6 cm，点 P 在 AB 的垂直平分线上，且 PA=5 cm，求点 P 到直线 AB 的距离。（单位：cm）", "4"),
    "cnm_135_q4": ("矩形 ABCD 中，AB=6，BC=8。作矩形 ABCD 关于直线 AB 的对称图形，点 C 的对称点为 C′，求 C、C′ 两点之间的距离。", "16"),
    "cnm_178_q3": ("两艘船从港口 A 同时出发，甲船向正东航行，每小时 16 海里，乙船沿另一方向每小时 12 海里，2 小时后两船相距 40 海里。两船航行方向所成的角是多少度？", "90"),
    "cnm_188_q4": ("▱ABCD 的对角线交于点 O，OA=OB=5，AB=6，求 ▱ABCD 的面积。", "48"),
    "cnm_245_q4": ("△ABC 绕点 C 旋转得到 △A′B′C，点 A′ 恰好落在 AB 边上，且 ∠A=65°。求旋转角 ∠ACA′ 的度数（单位：度）。", "50"),
    "cnm_251_q3": ("⊙O 的弦 AB=24，圆心 O 到 AB 的距离为 5，求⊙O 的半径。", "13"),
    "cnm_253_q1": ("圆心角 100° 所对弧上的圆周角是多少？（圆周角的顶点在该弧所对的优弧上，单位：度）", "50"),
    "cnm_255_q4": ("圆内接四边形 ABCD 中，∠A∶∠B∶∠C=3∶4∶6，求 ∠D 的度数。", "100"),
    "cnm_270_q5": ("四边形 ABCD∽四边形 A'B'C'D'（顶点依次对应），AB=4，BC=6，CD=8，DA=10，A'B'=6，求四边形 A'B'C'D' 的周长。", "42"),
    "cnm_272_q3": ("△ABC∽△DEF，相似比为 2:3，△ABC 的面积为 24 cm²，求 △DEF 的面积。（单位：cm²）", "54"),
    "cnm_275_q5": ("以点 P(1，1) 为位似中心，把点 A(3，2) 放大到原来的 3 倍，对应点 A' 与 A 在位似中心的同侧，求 A' 的坐标。依次填写横坐标、纵坐标，用逗号隔开。", "7，4"),
    "cnm_279_q2": ("在地面某点测得楼顶的仰角为 45°，该点到楼底的水平距离为 40 m，不计目高，求楼高。（单位：m）", "40"),
    "cnm_280_q4": ("某斜坡的坡度为 1:√3，求坡角的度数。", "30"),
    "cnm_282_q3": ("线段 AB 长 10 cm，与投影面所成的角为 60°，投影线垂直于投影面，求 AB 的正投影的长度。（单位：cm）", "5"),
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


def par_mark(a, b, count=1, t=0.5, size=9):
    ux, uy = unit(b[0] - a[0], b[1] - a[1])
    px, py = -uy, ux
    out = []
    for i in range(count):
        m = mid(a, b, t)
        m = (m[0] + ux * (i - (count - 1) / 2) * 13,
             m[1] + uy * (i - (count - 1) / 2) * 13)
        tip = (m[0] + ux * size, m[1] + uy * size)
        out.append(line((m[0] - ux * size * 0.4 + px * size * 0.75,
                         m[1] - uy * size * 0.4 + py * size * 0.75), tip, 2.2))
        out.append(line((m[0] - ux * size * 0.4 - px * size * 0.75,
                         m[1] - uy * size * 0.4 - py * size * 0.75), tip, 2.2))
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
    """在顶点 v 处画 ∠avc 的小弧（取小角），可选标签/等角短线。"""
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


def arc_seg(o, r, deg1, deg2, sw=1.8, dash=None):
    """以 o 为圆心、数学角 deg1->deg2 的圆弧（取小弧方向由起止决定）。"""
    p1, p2 = pt_circle(o, r, deg1), pt_circle(o, r, deg2)
    sweep_deg = (deg2 - deg1) % 360
    large = 1 if sweep_deg > 180 else 0
    s = ('<path d="M %s %s A %s %s 0 %d 0 %s %s" fill="none" stroke="currentColor" '
         'stroke-width="%s"' % (n(p1[0]), n(p1[1]), n(r), n(r), large,
                                n(p2[0]), n(p2[1]), n(sw)))
    if dash:
        s += ' stroke-dasharray="%s"' % dash
    return s + "/>"


def axes_grid(origin, unit_px, xr, yr, marker, xlab="x", ylab="y"):
    """浅网格 + 坐标轴箭头。xr/yr 为 (min,max) 整数范围。"""
    ox, oy = origin
    out = []
    for gx in range(xr[0], xr[1] + 1):
        x = ox + gx * unit_px
        out.append(line((x, oy - yr[1] * unit_px), (x, oy - yr[0] * unit_px),
                        1, opacity="0.18"))
    for gy in range(yr[0], yr[1] + 1):
        y = oy - gy * unit_px
        out.append(line((ox + xr[0] * unit_px, y), (ox + xr[1] * unit_px, y),
                        1, opacity="0.18"))
    out.append(line((ox + xr[0] * unit_px, oy), (ox + xr[1] * unit_px + 14, oy),
                    2.2, marker=marker))
    out.append(line((ox, oy - yr[0] * unit_px), (ox, oy - yr[1] * unit_px - 14),
                    2.2, marker=marker))
    out.append(text(ox + xr[1] * unit_px + 22, oy + 6, xlab, 16))
    out.append(text(ox + 14, oy - yr[1] * unit_px - 16, ylab, 16))
    out.append(text(ox - 14, oy + 20, "O", 15))
    return "".join(out)


def P(origin, unit_px, x, y):
    return (origin[0] + x * unit_px, origin[1] - y * unit_px)


# ------------------------------------------------------------------ 七年级
def g_063_q4():
    # AB、CD 交于 O，∠AOC=∠BOD=50°（和100°），∠AOD 不标
    O = (190, 155)
    A, B = pt_circle(O, 150, 155), pt_circle(O, 150, -25)
    C, D = pt_circle(O, 140, 205), pt_circle(O, 140, 25)
    body = [line(A, B), line(C, D),
            angle_arc(A, O, C, 34), angle_arc(B, O, D, 34),
            dot(O), lab(A, "A", -16, 2), lab(B, "B", 16, 14),
            lab(C, "C", -16, 14), lab(D, "D", 16, 2), lab(O, "O", 0, -16),
            text(190, 302, "∠AOC+∠BOD=100°", 16)]
    return svg(380, 320, "".join(body))


def g_065_q5():
    # Rt△ABC，AC=3，BC=4，AB=5，C 到 AB 的垂线段虚线不标长
    C, A, B = (80, 250), (80, 70), (320, 250)
    H = foot(C, A, B)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(C, H, 2.2, dash="6 5"), right_mark(C, A, B, 15),
            right_mark(H, C, B, 13), dot(H),
            seg_lab(C, A, "AC=3 cm", 40, side=-1),
            seg_lab(C, B, "BC=4 cm", 20, side=1),
            seg_lab(A, B, "AB=5 cm", 36, t=0.62, side=-1),
            lab(A, "A", -6, -12), lab(B, "B", 16, 12), lab(C, "C", -16, 12)]
    return svg(380, 300, "".join(body))


def _transversal(angle1, label1, label2, same_side, ext_len=55, schematic=False):
    # a∥b 被 c 所截；∠1 在 a 下方右侧，∠2 同旁在 b 上方右侧/内错在 b 上方左侧
    a_y, b_y = 80, 220
    top = (175, a_y)
    dx = (b_y - a_y) / math.tan(math.radians(angle1))
    bot = (175 + dx, b_y)
    ext = unit(bot[0] - top[0], bot[1] - top[1])
    c1 = (top[0] - ext[0] * ext_len, top[1] - ext[1] * ext_len)
    c2 = (bot[0] + ext[0] * ext_len, bot[1] + ext[1] * ext_len)
    body = [line((45, a_y), (335, a_y)), line((45, b_y), (335, b_y)),
            line(c1, c2), par_mark((45, a_y), (335, a_y), 1, t=0.18),
            par_mark((45, b_y), (335, b_y), 1, t=0.18),
            angle_arc((335, a_y), top, bot, 28, "1", 16, extra=16),
            text(38, a_y - 10, "a", 17), text(38, b_y - 10, "b", 17),
            lab(c1, "c", -12, -6)]
    if same_side:
        body.append(angle_arc((335, b_y), bot, top, 28, "2", 16, extra=16))
    else:
        body.append(angle_arc((45, b_y), bot, top, 28, "2", 16, extra=16))
    suffix = "（示意）" if schematic else ""
    body.append(text(190, 298, "∠1=%s，∠2=%s%s" % (label1, label2, suffix), 16))
    return svg(380, 318, "".join(body))


def g_068_q4():
    # 内错角 ∠1=3x+10°，∠2=5x-30°，a∥b（x=20 时两角70°，按此构图）
    return _transversal(70, "3x+10°", "5x-30°", same_side=False)


def g_069_q3():
    # 同旁内角 ∠1=2x+20°，∠2=3x-10°，a∥b；截线72°示意倾角（不按88°真值画，
    # 避免近竖直误读垂直），缩短上端使 c 顶留白充足
    return _transversal(72, "2x+20°", "3x-10°", same_side=True,
                        ext_len=38, schematic=True)


def g_073_q4():
    # △ABC 坐标给定，A′(2,1) 给定；不画平移后的三角形（C′ 待求）
    origin, u = (80, 270), 48
    A, B, C = P(origin, u, 0, 0), P(origin, u, 4, 0), P(origin, u, 0, 3)
    Ap = P(origin, u, 2, 1)
    mk = "b5a_073_q4_arr"
    body = [axes_grid(origin, u, (-1, 5), (-1, 4), mk),
            poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            line(A, Ap, 2.2, dash="6 5", marker=mk),
            dot(A), dot(B), dot(C), dot(Ap, 4.2),
            lab(A, "A(0,0)", 40, 26, 15), lab(B, "B(4,0)", 8, 24, 15),
            lab(C, "C(0,3)", 30, -8, 15), lab(Ap, "A′(2,1)", 8, 32, 15)]
    return svg(380, 330, "".join(body), mk)


def g_085_q4():
    # 旗杆为原点，食堂(3,-4)、宿舍(3,2)，连线虚线不标长
    origin, u = (140, 155), 38
    canteen, dorm = P(origin, u, 3, -4), P(origin, u, 3, 2)
    mk = "b5a_085_q4_arr"
    body = [axes_grid(origin, u, (-3, 4), (-5, 3), mk, "东", "北"),
            line(canteen, dorm, 2.2, dash="6 5"),
            dot(origin, 4.2), dot(canteen, 4.2), dot(dorm, 4.2),
            text(origin[0] - 52, origin[1] - 12, "旗杆", 16),
            lab(dorm, "宿舍(3,2)", 52, -10, 15),
            lab(canteen, "食堂(3,-4)", 56, 20, 15),
            text(140, 374, "1个单位长度表示10 m", 15)]
    return svg(410, 388, "".join(body), mk)


# ------------------------------------------------------------------ 八年级
def g_114_q2():
    # AD 平分 ∠BAC，∠BAD=25°（∠BAC 不标）
    A, B, C = (195, 40), (85, 260), (310, 260)
    D = (197, 260)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A), line(A, D),
            angle_arc(B, A, D, 42, "25°", 16, extra=22, tick=True),
            angle_arc(D, A, C, 42, tick=True),
            lab(A, "A", 0, -12), lab(B, "B", -15, 12), lab(C, "C", 16, 12),
            lab(D, "D", 0, 23)]
    return svg(390, 300, "".join(body))


def g_117_q4():
    # 外角120°，不相邻内角比1:3；A 位置示意使 ∠A 明显偏离90°（约86°），
    # 不标直角、不标内角数值
    B, C, A = (60, 250), (320, 250), (225, 115)
    D = (378, 250)
    body = [poly([A, B, C]), line(A, B), line(B, D), line(C, A),
            angle_arc(A, C, D, 36, "120°", 16, extra=24),
            lab(A, "A", 0, -14), lab(B, "B", -15, 12), lab(C, "C", -4, 24),
            lab(D, "D", 6, 24),
            text(205, 306, "与外角不相邻的两个内角之比为1:3", 15)]
    return svg(415, 324, "".join(body))


def g_122_q3():
    # AB=DE、AC=DF 用等长记号；BC=2x+1，EF=13 不打等长记号
    A, B, C = (35, 240), (95, 110), (185, 240)
    D, E, F = (230, 240), (290, 110), (380, 240)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            eq_ticks(A, B, 1), eq_ticks(D, E, 1),
            eq_ticks(A, C, 2, t=0.32), eq_ticks(D, F, 2, t=0.32),
            seg_lab(B, C, "BC=2x+1", 34, side=-1),
            seg_lab(E, F, "EF=13", 30, side=-1),
            lab(A, "A", -13, 14), lab(B, "B", 0, -13), lab(C, "C", 10, 20),
            lab(D, "D", -10, 20), lab(E, "E", 0, -13), lab(F, "F", 14, 14),
            text(207, 288, "AB=DE，AC=DF", 16)]
    return svg(420, 306, "".join(body))


def g_127_q4():
    # 尺规作角平分线：∠AOB=70°，OC=OD，CP=DP，OP 平分（∠AOP 不标）
    O = (80, 165)
    A, B = pt_circle(O, 230, 35), pt_circle(O, 230, -35)
    C, D = pt_circle(O, 150, 35), pt_circle(O, 150, -35)
    Pp = (238, 165)
    r_cp = math.hypot(Pp[0] - C[0], Pp[1] - C[1])
    body = [line(O, A), line(O, B), line(O, (305, 165)),
            thin(C, Pp), thin(D, Pp),
            arc_seg(C, r_cp, -98, -38), arc_seg(D, r_cp, 38, 98),
            eq_ticks(O, C, 1), eq_ticks(O, D, 1),
            eq_ticks(C, Pp, 2), eq_ticks(D, Pp, 2),
            angle_arc(A, O, Pp, 46, tick=True), angle_arc(Pp, O, B, 46, tick=True),
            angle_arc(A, O, B, 95),
            text(180, 328, "∠AOB=70°", 16),
            dot(C), dot(D), dot(Pp),
            lab(O, "O", -16, 6), lab(A, "A", 14, -4), lab(B, "B", 14, 14),
            lab(C, "C", -8, -16), lab(D, "D", -8, 26), lab(Pp, "P", 8, -18)]
    return svg(360, 346, "".join(body))


def _perp_bisector(p_y, pa_lab, pb_lab, ab_lab):
    A, B = (75, 250), (315, 250)
    M = (195, 250)
    Pp = (195, p_y)
    body = [line(A, B), line((195, 40), (195, 278), 2.0, dash="7 6"),
            line(Pp, A), line(Pp, B),
            right_mark(M, Pp, B, 14), eq_ticks(A, M, 1), eq_ticks(M, B, 1),
            dot(Pp), dot(M), lab(A, "A", -15, 12), lab(B, "B", 16, 12),
            lab(Pp, "P", 17, 2), lab(M, "M", 17, 20)]
    if pa_lab:
        body.append(seg_lab(Pp, A, pa_lab, 44, side=1))
    if pb_lab:
        body.append(seg_lab(Pp, B, pb_lab, 44, side=-1))
    if ab_lab:
        body.append(seg_lab(A, B, ab_lab, 20, t=0.3, side=1))
    return "".join(body)


def g_133_q3():
    # P 在 AB 垂直平分线上，PA=2x+1，PB=3x-4
    return svg(390, 300, _perp_bisector(85, "PA=2x+1", "PB=3x-4", None))


def g_134_q5():
    # AB=6，PA=5，P 到 AB 距离（虚线垂线段）不标长；比例3-4-5
    A, B, M, Pp = (85, 250), (305, 250), (195, 250), (195, 103)
    body = [line(A, B), line((195, 55), (195, 278), 1.8, dash="7 6"),
            line(Pp, A), thin(Pp, B), line(Pp, M, 2.2, dash="6 5"),
            right_mark(M, Pp, B, 14), eq_ticks(A, M, 1), eq_ticks(M, B, 1),
            dot(Pp), dot(M),
            seg_lab(Pp, A, "PA=5 cm", 36, side=1),
            seg_lab(A, B, "AB=6 cm", 20, t=0.28, side=1),
            lab(A, "A", -15, 12), lab(B, "B", 16, 12),
            lab(Pp, "P", 17, 2), lab(M, "M", 17, 20)]
    return svg(390, 300, "".join(body))


def g_135_q4():
    # 矩形 AB=6，BC=8，关于 AB 对称；CC′ 用右侧括号示意、不标长
    A, B, C, D = (95, 185), (203, 185), (203, 41), (95, 41)
    Cp, Dp = (203, 329), (95, 329)
    body = [poly([A, B, C, D]), line(A, B), line(B, C), line(C, D), line(D, A),
            line(B, Cp, 2.2, dash="7 6"), line(Cp, Dp, 2.2, dash="7 6"),
            line(Dp, A, 2.2, dash="7 6"),
            line((256, 41), (256, 329), 1.8),
            line((246, 41), (266, 41), 1.8), line((246, 329), (266, 329), 1.8),
            text(149, 172, "AB=6", 16), text(165, 118, "BC=8", 16),
            lab(A, "A", -16, 6), lab(B, "B", 16, 6), lab(C, "C", 16, 2),
            lab(D, "D", -16, 2), lab(Cp, "C′", 18, 6), lab(Dp, "D′", -18, 6)]
    return svg(320, 368, "".join(body))


def g_178_q3():
    # 港口A，甲向东16海里/时，乙12海里/时，2小时后相距40海里。
    # 乙船方向画成偏离竖直18°的明显非直角示意（∠BAC约72°，注示意不按比例），
    # 待求角只标 ?，不标直角记号、不给数值。
    A, B, C = (85, 250), (325, 250), (142, 74)
    mk = "b5a_178_q3_arr"
    body = [poly([A, B, C]), line(A, (360, 250), 2.6, marker=mk),
            line(A, C), line(C, B),
            angle_arc(B, A, C, 40, "?", 17, extra=20),
            dot(A), dot(B), dot(C),
            text(248, 278, "甲船：16海里/时（向东）", 15),
            text(72, 158, "乙船：12海里/时", 15, rotate=-72),
            text(240, 146, "2小时后相距40海里", 15, anchor="start"),
            text(200, 304, "示意，不按比例", 15),
            lab(A, "A（港口）", -12, 26, 15), lab(B, "B", 4, -14),
            lab(C, "C", 0, -14)]
    return svg(400, 320, "".join(body), mk)


def g_188_q4():
    # ▱ABCD，OA=OB=5，AB=6。画斜置一般平行四边形（∠A约75°）示意，
    # 不画成矩形、不标直角/矩形结论；对角线长短不按比例。
    A, B, C, D = (95, 260), (245, 260), (285, 110), (135, 110)
    O = (190, 185)
    body = [poly([A, B, C, D]), line(A, B), line(B, C), line(C, D), line(D, A),
            thin(A, C), thin(B, D), dot(O),
            par_mark(A, B, 1, t=0.78), par_mark(D, C, 1, t=0.78),
            par_mark(A, D, 2), par_mark(B, C, 2),
            text(190, 302, "OA=OB=5，AB=6（示意图，不按比例）", 16),
            lab(A, "A", -16, 14), lab(B, "B", 16, 14), lab(C, "C", 16, -6),
            lab(D, "D", -16, -6), lab(O, "O", 4, -22)]
    return svg(360, 322, "".join(body))


# ------------------------------------------------------------------ 九年级
def g_245_q4():
    # △ABC 绕 C 旋转，A′ 落在 AB 上，∠A=65°；∠ACA′ 不标，CA=CA′ 不打记号（待推）
    C = (90, 235)
    A = pt_circle(C, 160, 100)
    d = (math.cos(math.radians(15)), math.sin(math.radians(15)))
    B = (A[0] + 255 * d[0], A[1] + 255 * d[1])
    t = -2 * (d[0] * (A[0] - C[0]) + d[1] * (A[1] - C[1]))
    Ap = (A[0] + t * d[0], A[1] + t * d[1])
    th = math.radians(50)  # 屏幕坐标顺时针旋转50°（由构图保证∠A=65°）
    bx, by = B[0] - C[0], B[1] - C[1]
    Bp = (C[0] + bx * math.cos(th) - by * math.sin(th),
          C[1] + bx * math.sin(th) + by * math.cos(th))
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A), line(C, Ap),
            line(Ap, Bp, 2.0, dash="7 6"), line(Bp, C, 2.0, dash="7 6"),
            angle_arc(C, A, B, 34, "65°", 16, extra=22),
            angle_arc(A, C, Ap, 40),
            dot(Ap), lab(A, "A", -14, -8), lab(B, "B", 16, 4),
            lab(C, "C", -16, 14), lab(Ap, "A′", 4, -16), lab(Bp, "B′", 16, 12)]
    return svg(380, 375, "".join(body))


def g_251_q3():
    # 弦 AB=24，圆心到弦距离5，半径 OA 不标长；比例5-12-13
    O, r = (190, 155), 125
    A, B, M = (238, 40), (238, 270), (238, 155)
    body = [circ(O, r), line(A, B), thin(O, A), line(O, M),
            right_mark(M, O, A, 14), dot(O), dot(M),
            seg_lab(O, M, "5", 16, side=1),
            seg_lab(A, B, "AB=24", 34, t=0.3, side=-1),
            lab(O, "O", -16, 4), lab(A, "A", 16, -6), lab(B, "B", 16, 16),
            lab(M, "M", 17, 20)]
    return svg(360, 320, "".join(body))


def g_253_q1():
    # 圆心角100°，C 在优弧上，圆周角不标
    O, r = (190, 165), 115
    A, B, C = pt_circle(O, r, 220), pt_circle(O, r, 320), pt_circle(O, r, 90)
    body = [circ(O, r), thin(O, A), thin(O, B), line(C, A), line(C, B),
            angle_arc(A, O, B, 36, "100°", 16, extra=24),
            angle_arc(A, C, B, 30), dot(O),
            lab(A, "A", -16, 16), lab(B, "B", 16, 16), lab(C, "C", 0, -15),
            lab(O, "O", -17, 4)]
    return svg(380, 320, "".join(body))


def g_255_q4():
    # 圆内接四边形，∠A:∠B:∠C=3:4:6（实际60°/80°/120°构图），∠D 不标
    O, r = (190, 160), 115
    A = pt_circle(O, r, 140)
    B = pt_circle(O, r, 0)
    C = pt_circle(O, r, -60)
    D = pt_circle(O, r, -120)
    body = [circ(O, r), poly([A, B, C, D]),
            line(A, B), line(B, C), line(C, D), line(D, A), dot(O),
            lab(A, "A", -16, -8), lab(B, "B", 17, 6), lab(C, "C", 14, 18),
            lab(D, "D", -15, 18),
            text(190, 312, "∠A∶∠B∶∠C=3∶4∶6", 16)]
    return svg(380, 330, "".join(body))


def g_270_q5():
    # ABCD∽A′B′C′D′，AB=4，BC=6，CD=8，DA=10，A′B′=6，其余边不标
    A, B, C, D = (58, 250), (110, 250), (147, 186), (74, 126)
    Ap = (215, 250)
    Bp = (215 + (B[0] - A[0]) * 1.5, 250)
    Cp = (215 + (C[0] - A[0]) * 1.5, 250 + (C[1] - A[1]) * 1.5)
    Dp = (215 + (D[0] - A[0]) * 1.5, 250 + (D[1] - A[1]) * 1.5)
    body = [poly([A, B, C, D]), line(A, B), line(B, C), line(C, D), line(D, A),
            poly([Ap, Bp, Cp, Dp]), line(Ap, Bp), line(Bp, Cp),
            line(Cp, Dp), line(Dp, Ap),
            seg_lab(A, B, "AB=4", 20, side=1),
            seg_lab(B, C, "BC=6", 34, side=1),
            seg_lab(C, D, "CD=8", 30, side=1),
            text(34, 192, "DA=10", 16),
            seg_lab(Ap, Bp, "A′B′=6", 20, side=1),
            lab(A, "A", -14, 12), lab(B, "B", 8, 22), lab(C, "C", 16, 4),
            lab(D, "D", -8, -13), lab(Ap, "A′", -14, 12), lab(Bp, "B′", 12, 16),
            lab(Cp, "C′", 17, 4), lab(Dp, "D′", -6, -14)]
    return svg(400, 298, "".join(body))


def g_272_q3():
    # △ABC∽△DEF，相似比2:3，S△ABC=24，S△DEF 不标
    A, B, C = (40, 240), (90, 120), (160, 240)
    D, E, F = (205, 240), (280, 60), (385, 240)
    body = [poly([A, B, C]), line(A, B), line(B, C), line(C, A),
            poly([D, E, F]), line(D, E), line(E, F), line(F, D),
            text(100, 205, "S=24", 16),
            lab(A, "A", -14, 12), lab(B, "B", 0, -13), lab(C, "C", 10, 20),
            lab(D, "D", -10, 20), lab(E, "E", 0, -13), lab(F, "F", 15, 12),
            text(212, 288, "△ABC∽△DEF，相似比为2:3", 16)]
    return svg(425, 306, "".join(body))


def g_275_q5():
    # 位似中心 P(1,1)，A(3,2)，放大3倍同侧；只画射线方向，不画 A′ 位置
    origin, u = (60, 260), 48
    Pp, A = P(origin, u, 1, 1), P(origin, u, 3, 2)
    end = (Pp[0] + (A[0] - Pp[0]) * 1.65, Pp[1] + (A[1] - Pp[1]) * 1.65)
    mk = "b5a_275_q5_arr"
    body = [axes_grid(origin, u, (0, 5), (0, 4), mk),
            line(Pp, end, 2.2, dash="6 5", marker=mk),
            dot(Pp, 4.2), dot(A, 4.2),
            lab(Pp, "P(1,1)", -6, 26, 15), lab(A, "A(3,2)", 8, -16, 15),
            text(180, 302, "以P为位似中心放大到原来的3倍（同侧）", 15)]
    return svg(380, 320, "".join(body), mk)


def g_279_q2():
    # 仰角45°，水平距离40 m，楼高不标
    Pp, Q, T = (80, 260), (300, 260), (300, 60)
    body = [poly([Q, (338, 260), (338, 60), T], "0.14"),
            line((40, 260), (355, 260)), line(Q, T), line(T, (338, 60)),
            line((338, 60), (338, 260)), line(Pp, T),
            right_mark(Q, T, Pp, 14), dot(Pp),
            angle_arc(T, Pp, Q, 42, "45°", 16, extra=24),
            seg_lab(Pp, Q, "40 m", 20, t=0.45, side=1),
            lab(Pp, "观测点", 0, 26, 15), lab(T, "楼顶", -34, -8, 15),
            lab(Q, "楼底", -30, 24, 15)]
    return svg(395, 308, "".join(body))


def g_280_q4():
    # 坡度1:√3，坡角不标；竖直/水平虚线不标1与√3（不泄坡度定义）
    A, B, C = (60, 250), (320, 250), (320, 100)
    body = [poly([A, B, C]), line(A, C),
            line(A, B, 2.0, dash="6 5"), line(B, C, 2.0, dash="6 5"),
            line((35, 250), (350, 250)), right_mark(B, C, A, 14),
            angle_arc(C, A, B, 44),
            text(110, 82, "坡度为1:√3", 16),
            lab(A, "A", -15, 24), lab(B, "B", 8, 24), lab(C, "C", 16, -6)]
    return svg(385, 300, "".join(body))


def g_282_q3():
    # AB=10 cm，与投影面成60°，正投影 A′B′ 加粗、不标长
    A, B = (85, 215), (175, 59)
    Ap, Bp = (85, 260), (175, 260)
    body = [line((35, 260), (350, 260)),
            line(A, B), line(A, Ap, 2.0, dash="6 5"), line(B, Bp, 2.0, dash="6 5"),
            line(A, (205, 215), 1.8, dash="6 5"),
            line(Ap, Bp, 4.2),
            right_mark(Ap, A, Bp, 13), right_mark(Bp, B, Ap, 13),
            angle_arc(B, A, (205, 215), 36, "60°", 16, extra=22),
            seg_lab(A, B, "AB=10 cm", 36, side=-1),
            lab(A, "A", -16, 4), lab(B, "B", 15, -6),
            lab(Ap, "A′", -8, 24), lab(Bp, "B′", 8, 24),
            text(300, 292, "投影面", 15),
            text(255, 92, "投影线垂直于投影面", 15)]
    return svg(385, 310, "".join(body))


FIGURES = {
    "cnm_063_q4": g_063_q4,
    "cnm_065_q5": g_065_q5,
    "cnm_068_q4": g_068_q4,
    "cnm_069_q3": g_069_q3,
    "cnm_073_q4": g_073_q4,
    "cnm_085_q4": g_085_q4,
    "cnm_114_q2": g_114_q2,
    "cnm_117_q4": g_117_q4,
    "cnm_122_q3": g_122_q3,
    "cnm_127_q4": g_127_q4,
    "cnm_133_q3": g_133_q3,
    "cnm_134_q5": g_134_q5,
    "cnm_135_q4": g_135_q4,
    "cnm_178_q3": g_178_q3,
    "cnm_188_q4": g_188_q4,
    "cnm_245_q4": g_245_q4,
    "cnm_251_q3": g_251_q3,
    "cnm_253_q1": g_253_q1,
    "cnm_255_q4": g_255_q4,
    "cnm_270_q5": g_270_q5,
    "cnm_272_q3": g_272_q3,
    "cnm_275_q5": g_275_q5,
    "cnm_279_q2": g_279_q2,
    "cnm_280_q4": g_280_q4,
    "cnm_282_q3": g_282_q3,
}

FORBIDDEN = ("<script", "<image", "<foreignObject", "<use", "http://", "https://",
             "href", "@import", "url(http")


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    return sum(size if ord(ch) > 0x2E7F else size * 0.58 for ch in s)


def validate(out):
    """校验：合法XML、viewBox、无外链/禁用标签、marker id b5a_ 前缀且唯一、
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
        for bad in FORBIDDEN:
            # xmlns 的 http://www.w3.org 是命名空间声明，非外链
            probe = low.replace("http://www.w3.org/2000/svg", "")
            if bad.lower() in probe:
                errors.append("%s 含禁用内容 %s" % (qid, bad))
        if "currentcolor" not in low:
            errors.append("%s 未用 currentColor" % qid)
        for mid in re.findall(r'<marker id="([^"]+)"', s):
            if not mid.startswith("b5a_"):
                errors.append("%s marker id %s 无 b5a_ 前缀" % (qid, mid))
            if mid in seen_markers:
                errors.append("marker id %s 重复（%s 与 %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r'url\(#([^)]+)\)', s):
            if ref not in seen_markers and 'id="%s"' % ref not in s:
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
                if el.get("transform"):  # 旋转文本只查中心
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
            '<figure style="display:inline-block;width:440px;vertical-align:top;'
            'margin:8px;border:1px solid #999;padding:10px;color:#111">'
            "<figcaption><b>%s</b><br>%s<br>答案：%s</figcaption>%s</figure>"
            % (qid, html.escape(prompt), html.escape(answer), s))
    doc = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
           "<title>fig_batch5_a 预览</title></head>"
           '<body style="background:#fff;font-family:sans-serif">'
           "<h1>批次5组A 初中数学几何25题</h1>%s</body></html>" % "".join(cards))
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
          "foreignObject/use、marker id 带 b5a_ 前缀且唯一、文本在 viewBox 内"
          % len(out))
    if args.preview:
        write_preview(out, args.preview)
