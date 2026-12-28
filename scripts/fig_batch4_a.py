#!/usr/bin/env python3
"""P1 补图批次4 组A：初中数学几何约25题原创内联SVG。

范围：三角形 / 全等 / 四边形 / 圆 / 相似 / 三角函数。
只画题干给定量（边长、角度、平行/相等/垂直关系），待求量不标注数值，
不画答案；避开概念判别类「图即答案」题。复用 scripts/fig_draw.py 图元，
全部 currentColor，无 marker（故无 marker id 冲突），不引用外网。

用法：
  python3 scripts/fig_batch4_a.py            # 干跑：只校验并打印清单，不改 questions.json
  python3 scripts/fig_batch4_a.py --apply    # 幂等注入：只加/更新本组 25 题的 figure 字段
  python3 scripts/fig_batch4_a.py --preview /tmp/b4a.html   # 生成预览页（不改题库）
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_draw as F  # noqa: E402
from check_figures import figure_problems  # noqa: E402

E = F.edge(2.6)
E2 = F.edge(2.2)
THIN = F.thin(1.8)


def seg(a, b, attrs=E):
    return F.line(a, b, attrs)


def dot(p, r=3.4):
    return F.circ(p[0], p[1], r, 'fill="currentColor"')


def lab(p, s, dx=0, dy=0, size=18, anchor="middle"):
    return F.text(p[0] + dx, p[1] + dy, s, size, anchor)


def mid(a, b, t=0.5):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def seg_lab(a, b, s, dist=18, t=0.5, size=16, side=1):
    """沿线段法向偏移放标签。side=+1 取法向 (-uy,ux)。"""
    ux, uy = F.unit(b[0] - a[0], b[1] - a[1])
    px, py = -uy * side, ux * side
    m = mid(a, b, t)
    return F.text(m[0] + px * dist, m[1] + py * dist + size * 0.35, s, size)


def par_mark(a, b, count=1, t=0.5, size=9):
    """平行标记：在线段上画 count 个小箭头形折线。"""
    ux, uy = F.unit(b[0] - a[0], b[1] - a[1])
    px, py = -uy, ux
    out = []
    for i in range(count):
        m = mid(a, b, t)
        m = (m[0] + ux * (i - (count - 1) / 2) * 13,
             m[1] + uy * (i - (count - 1) / 2) * 13)
        tip = (m[0] + ux * size, m[1] + uy * size)
        b1 = (m[0] - ux * size * 0.4 + px * size * 0.75,
              m[1] - uy * size * 0.4 + py * size * 0.75)
        b2 = (m[0] - ux * size * 0.4 - px * size * 0.75,
              m[1] - uy * size * 0.4 - py * size * 0.75)
        out.append(F.line(b1, tip, E2) + F.line(b2, tip, E2))
    return "".join(out)


def eq_ticks(a, b, count=1, t=0.5):
    return "".join(_tick_at(mid(a, b, t), a, b, (i - (count - 1) / 2) * 9)
                   for i in range(count))


def _tick_at(m, a, b, shift):
    ux, uy = F.unit(b[0] - a[0], b[1] - a[1])
    px, py = -uy, ux
    cx, cy = m[0] + ux * shift, m[1] + uy * shift
    return F.line((cx - px * 7, cy - py * 7), (cx + px * 7, cy + py * 7), E2)


def ang(a, v, c, r=30, label=None, size=15, extra=18):
    return F.angle_arc(a, v, c, r=r, label=label, sw=2.0, size=size, extra=extra)


def ang_eq(a, v, c, count=1, r=30):
    return "".join(F.angle_arc(a, v, c, r=r + i * 7, sw=2.0) for i in range(count))


def ang_tick(a, v, c, r=34, half=6):
    ua = F.unit(a[0] - v[0], a[1] - v[1])
    uc = F.unit(c[0] - v[0], c[1] - v[1])
    mx, my = F.unit(ua[0] + uc[0], ua[1] + uc[1])
    return F.line((v[0] + mx * (r - half), v[1] + my * (r - half)),
                  (v[0] + mx * (r + half), v[1] + my * (r + half)), E2)


def pt_circle(o, r, deg):
    """数学角（逆时针为正）转屏幕坐标。"""
    t = math.radians(deg)
    return (o[0] + r * math.cos(t), o[1] - r * math.sin(t))


def foot(p, a, b):
    """点 p 在直线 ab 上的垂足。"""
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / (vx * vx + vy * vy)
    return (a[0] + vx * t, a[1] + vy * t)


def arc_path(o, r, deg1, deg2, attrs):
    """圆弧：数学角 deg1 -> deg2（逆时针为正，屏幕上为逆时针扫过）。"""
    p1, p2 = pt_circle(o, r, deg1), pt_circle(o, r, deg2)
    sweep = (deg2 - deg1) % 360
    large = 1 if sweep > 180 else 0
    # 屏幕坐标 y 向下：数学角增大在屏幕上是逆时针，SVG sweep-flag 取 0
    return ('<path d="M %s %s A %s %s 0 %d 0 %s %s" %s/>'
            % (F.n(p1[0]), F.n(p1[1]), F.n(r), F.n(r), large,
               F.n(p2[0]), F.n(p2[1]), attrs))


def arc_tick(o, r, deg):
    """弧上的等弧记号：径向短线穿过弧。"""
    return seg(pt_circle(o, r - 8, deg), pt_circle(o, r + 8, deg), E2)


# ------------------------------------------------------------------ 三角形
def g_112_q3():
    # S△ABC=24，BC=8，AD 是 BC 边上的高（AD 不标数值）
    A, B, C, D = (170, 45), (60, 240), (300, 240), (170, 240)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(A, D), F.right_mark(D, A, C, 14),
            F.text(212, 168, "S=24", 16), seg_lab(B, C, "BC=8", 22, t=0.74, side=1),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", 0, 22)]
    return F.svg(356, 288, "".join(body))


def g_113_q4():
    # AD 是中线，AB=7，AC=5（周长差不标注）
    A, B, C = (230, 45), (45, 250), (325, 250)
    D = mid(B, C)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(A, D), eq_ticks(B, D, 1), eq_ticks(D, C, 1),
            seg_lab(A, B, "AB=7", 28, side=1), seg_lab(A, C, "AC=5", 32, side=-1),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", 0, 22)]
    return F.svg(372, 290, "".join(body))


def g_117_q5():
    # ∠B=40°，∠C=60°，AD 平分 ∠BAC（∠ADC 不标注）
    A, B, C, D = (240, 96), (45, 260), (335, 260), (211, 260)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(A, D),
            ang_eq(B, A, D, 1, 34), ang_eq(D, A, C, 1, 34),
            ang_tick(B, A, D, 34), ang_tick(D, A, C, 34),
            ang(A, B, C, 34, "40°"), ang(A, C, B, 32, "60°"),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", 0, 22)]
    return F.svg(382, 300, "".join(body))


def g_137_q3():
    # 等腰 AB=AC，∠B=65°（∠A 不标注）
    A, B, C = (180, 40), (85, 250), (275, 250)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            eq_ticks(A, B, 1), eq_ticks(A, C, 1),
            ang(A, B, C, 36, "65°"),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12)]
    return F.svg(332, 288, "".join(body))


def g_139_q3():
    # 等边 △ABC，AD 是中线，BD=4（周长不标注）
    A, B, C = (180, 42), (70, 232), (290, 232)
    D = mid(B, C)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(A, D),
            eq_ticks(A, B, 1), eq_ticks(C, A, 1),
            eq_ticks(B, D, 2), eq_ticks(D, C, 2, t=0.35),
            seg_lab(B, D, "BD=4", 20, side=1),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", 14, -8)]
    return F.svg(348, 282, "".join(body))


# ------------------------------------------------------------------ 全等
def g_121_q4():
    # △ABC≌△DEF，AB=3，BC=4，△DEF 周长 12（AC 不标注）
    A, B, C = (28, 235), (82, 163), (178, 235)
    D, E_, F_ = (236, 235), (290, 163), (386, 235)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            F.poly([D, E_, F_], F.face("0.08")), seg(D, E_), seg(E_, F_), seg(F_, D),
            eq_ticks(A, B, 1), eq_ticks(D, E_, 1),
            eq_ticks(B, C, 2), eq_ticks(E_, F_, 2),
            eq_ticks(C, A, 3), eq_ticks(F_, D, 3),
            seg_lab(A, B, "AB=3", 30, side=-1), seg_lab(B, C, "BC=4", 26, side=-1),
            lab(A, "A", -14, 12), lab(B, "B", 0, -12), lab(C, "C", 8, 18),
            lab(D, "D", -8, 18), lab(E_, "E", 0, -12), lab(F_, "F", 16, 12),
            F.text(205, 272, "△DEF 的周长为 12", 16)]
    return F.svg(412, 296, "".join(body))


def g_123_q5():
    # AB=AC，D、E 分别在 AB、AC 上，AD=AE，BE=6（CD 不标注）
    A, B, C = (180, 40), (70, 250), (290, 250)
    D, E_ = mid(A, B, 0.45), mid(A, C, 0.45)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(B, E_), seg(C, D),
            eq_ticks(A, D, 2), eq_ticks(A, E_, 2),
            F.text(180, 282, "AB=AC", 15),
            seg_lab(B, E_, "BE=6", 18, t=0.30, side=1),
            dot(D), dot(E_),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", -16, -4), lab(E_, "E", 16, -4)]
    return F.svg(348, 298, "".join(body))


def g_125_q5():
    # 四边形 ABCD，∠C=∠D=90°，AC=BD=8，BC=6（AD 不标注）
    A, B, C, D = (125, 50), (295, 50), (295, 250), (125, 250)
    body = [F.poly([A, B, C, D], F.face("0.08")),
            seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, THIN), seg(B, D, THIN),
            F.right_mark(C, B, D, 15), F.right_mark(D, C, A, 15),
            seg_lab(A, C, "AC=8", 24, t=0.25, side=-1),
            seg_lab(B, D, "BD=8", 24, t=0.25, side=-1),
            seg_lab(B, C, "BC=6", 34, side=-1),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14),
            lab(D, "D", -16, 14)]
    return F.svg(368, 292, "".join(body))


def g_128_q3():
    # OP 平分 ∠AOB，PD⊥OA，PE⊥OB，PD=3x-2，PE=x+6（x 不标注）
    O, A, B, P = (70, 150), (320, 55), (320, 245), (215, 150)
    D, E_ = foot(P, O, A), foot(P, O, B)
    body = [seg(O, A), seg(O, B), seg(O, P), seg(P, D), seg(P, E_),
            ang_eq(A, O, P, 1, 40), ang_eq(P, O, B, 1, 40),
            ang_tick(A, O, P, 40), ang_tick(P, O, B, 40),
            F.right_mark(D, P, A, 13), F.right_mark(E_, P, B, 13),
            F.text(262, 122, "PD=3x-2", 16),
            F.text(258, 190, "PE=x+6", 16),
            dot(P), dot(D), dot(E_),
            lab(O, "O", -16, 6), lab(A, "A", 14, -4), lab(B, "B", 14, 14),
            lab(P, "P", 18, 6), lab(D, "D", -6, -14), lab(E_, "E", -6, 24)]
    return F.svg(368, 292, "".join(body))


def g_130_q2():
    # AD 是中线，延长 AD 到 E 使 DE=AD，AD=4（AE 不标注）
    A, B, C = (150, 60), (50, 205), (270, 205)
    D = mid(B, C)
    E_ = (D[0] + (D[0] - A[0]), D[1] + (D[1] - A[1]))
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(A, E_),
            eq_ticks(B, D, 2), eq_ticks(D, C, 2),
            eq_ticks(A, D, 1), eq_ticks(D, E_, 1),
            seg_lab(A, D, "AD=4", 34, t=0.65, side=1),
            dot(D), dot(E_),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", -16, -6), lab(E_, "E", 16, 10)]
    return F.svg(332, 388, "".join(body))


# ------------------------------------------------------------------ 四边形
def g_183_q1():
    # ▱ABCD，∠A=70°，AB=3（∠B、CD 不标注）
    A, B, C, D = (80, 235), (295, 235), (350, 75), (135, 75)
    body = [F.poly([A, B, C, D], F.face("0.08")),
            seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            par_mark(A, B, 1), par_mark(D, C, 1),
            par_mark(A, D, 2), par_mark(B, C, 2),
            ang(D, A, B, 38, "70°"),
            seg_lab(A, B, "AB=3", 20, side=1),
            lab(A, "A", -14, 14), lab(B, "B", 16, 14), lab(C, "C", 16, -6),
            lab(D, "D", -16, -6)]
    return F.svg(396, 286, "".join(body))


def g_185_q3():
    # △ABC 三边 6、8、10，D、E、F 是三边中点（△DEF 周长不标注）
    A, B, C = (95, 65), (95, 245), (335, 65)
    D, E_, F_ = mid(A, B), mid(A, C), mid(B, C)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            F.poly([D, E_, F_], F.face("0.12")),
            seg(D, E_), seg(E_, F_), seg(F_, D),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1),
            eq_ticks(A, E_, 2), eq_ticks(E_, C, 2),
            eq_ticks(B, F_, 3), eq_ticks(F_, C, 3),
            seg_lab(A, B, "AB=6", 34, t=0.35, side=1),
            seg_lab(A, C, "AC=8", 24, t=0.28, side=-1),
            seg_lab(B, C, "BC=10", 26, t=0.65, side=1),
            dot(D), dot(E_), dot(F_),
            lab(A, "A", -14, -8), lab(B, "B", -14, 14), lab(C, "C", 16, -6),
            lab(D, "D", -16, 6), lab(E_, "E", 0, -14), lab(F_, "F", 16, 16)]
    return F.svg(384, 292, "".join(body))


def g_186_q4():
    # 矩形 ABCD，AB=6，BC=8，对角线交于 O（△OAB 面积不标注）
    A, B, C, D = (100, 45), (265, 45), (265, 265), (100, 265)
    O = mid(A, C)
    body = [F.poly([A, B, C, D], F.face("0.06")), F.poly([O, A, B], F.face("0.14")),
            seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, THIN), seg(B, D, THIN), dot(O),
            seg_lab(A, B, "AB=6", 18, side=-1), seg_lab(B, C, "BC=8", 34, side=-1),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14),
            lab(D, "D", -16, 14), lab(O, "O", 0, 24)]
    return F.svg(336, 304, "".join(body))


def g_187_q4():
    # Rt△ABC，∠C=90°，CD 是斜边中线，CD=5，AC=6（面积不标注）
    A, B, C = (85, 65), (325, 245), (85, 245)
    D = mid(A, B)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(C, D), F.right_mark(C, A, B, 15),
            eq_ticks(A, D, 1), eq_ticks(D, B, 1),
            seg_lab(C, A, "AC=6", 34, side=1),
            seg_lab(C, D, "CD=5", 18, t=0.42, side=1),
            dot(D),
            lab(A, "A", -6, -12), lab(B, "B", 16, 12), lab(C, "C", -16, 12),
            lab(D, "D", 14, -10)]
    return F.svg(372, 288, "".join(body))


def g_190_q4():
    # ▱ABCD，AC=6，BD=8，AB=5（面积不标注；不标对角线垂直）
    A, B, C, D = (110, 255), (280, 255), (232, 92), (62, 92)
    O = (171, 173)
    body = [F.poly([A, B, C, D], F.face("0.08")),
            seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, THIN), seg(B, D, THIN), dot(O),
            par_mark(A, B, 1, t=0.72), par_mark(D, C, 1, t=0.72),
            par_mark(B, C, 2, t=0.72), par_mark(A, D, 2, t=0.72),
            seg_lab(A, B, "AB=5", 20, side=1),
            seg_lab(A, C, "AC=6", 20, t=0.28, side=1),
            seg_lab(B, D, "BD=8", 20, t=0.72, side=1),
            lab(A, "A", -16, 14), lab(B, "B", 16, 14), lab(C, "C", 16, -6),
            lab(D, "D", -16, -6), lab(O, "O", 0, -18)]
    return F.svg(360, 304, "".join(body))


# ------------------------------------------------------------------ 圆
def g_251_q2():
    # ⊙O 半径 10，圆心到弦 AB 的距离 6（弦 AB 不标注）
    O, r = (185, 150), 115
    A, B, C = (254, 58), (254, 242), (254, 150)
    body = [F.circ(O[0], O[1], r, E), seg(A, B), seg(O, A, THIN), seg(O, C),
            F.right_mark(C, O, A, 14),
            seg_lab(O, A, "10", 16, t=0.45, side=1),
            seg_lab(O, C, "6", 16, side=1),
            dot(O), dot(C),
            lab(O, "O", -14, -8), lab(A, "A", 16, -6), lab(B, "B", 16, 14),
            lab(C, "C", 16, 20)]
    return F.svg(352, 302, "".join(body))


def g_252_q5():
    # 劣弧 AB 与劣弧 AC 相等，∠ABC=70°（∠BAC 不标注）
    O, r = (185, 155), 115
    A, B, C = pt_circle(O, r, 90), pt_circle(O, r, 230), pt_circle(O, r, -50)
    body = [F.circ(O[0], O[1], r, E),
            F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            arc_tick(O, r, 160), arc_tick(O, r, 20),
            ang(A, B, C, 34, "70°", extra=20),
            dot(O),
            lab(A, "A", 0, -14), lab(B, "B", -16, 14), lab(C, "C", 16, 14),
            lab(O, "O", 14, 18),
            F.text(185, 302, "弧AB＝弧AC", 15)]
    return F.svg(370, 322, "".join(body))


def g_253_q3():
    # C、D 在优弧 AB 上，∠ACB=32°（∠ADB、∠AOB 不标注）
    O, r = (185, 160), 115
    A, B = pt_circle(O, r, 238), pt_circle(O, r, 302)
    C, D = pt_circle(O, r, 142), pt_circle(O, r, 42)
    body = [F.circ(O[0], O[1], r, E),
            seg(C, A), seg(C, B), seg(D, A), seg(D, B),
            seg(O, A, THIN), seg(O, B, THIN),
            ang(A, C, B, 26, "32°", extra=24),
            dot(O),
            lab(A, "A", -14, 16), lab(B, "B", 16, 16),
            lab(C, "C", -14, -10), lab(D, "D", 14, -10), lab(O, "O", -16, 6)]
    return F.svg(370, 312, "".join(body))


def g_255_q5():
    # ABCD 内接于 ⊙O，A 在优弧 BD 上，∠BOD=140°（∠C 不标注）
    O, r = (185, 155), 115
    A = pt_circle(O, r, 90)
    B = pt_circle(O, r, -20)
    C = pt_circle(O, r, 270)
    D = pt_circle(O, r, 200)
    body = [F.circ(O[0], O[1], r, E),
            F.poly([A, B, C, D], F.face("0.08")),
            seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(O, B, THIN), seg(O, D, THIN),
            ang(B, O, D, 36, "140°", extra=22),
            dot(O),
            lab(A, "A", 0, -14), lab(B, "B", 16, 10), lab(C, "C", 0, 24),
            lab(D, "D", -16, 10), lab(O, "O", 0, -14)]
    return F.svg(370, 314, "".join(body))


def g_256_q2():
    # 半径 9，圆心角 120° 的弧（弧长不标注，弧加粗）
    O, r = (180, 165), 110
    A, B = pt_circle(O, r, 150), pt_circle(O, r, 30)
    body = [F.circ(O[0], O[1], r, F.thin(1.8)),
            arc_path(O, r, 30, 150, F.edge(5.0)),
            seg(O, A), seg(O, B),
            ang(A, O, B, 38, "120°", extra=24),
            seg_lab(O, A, "9", 16, t=0.55, side=1),
            dot(O),
            lab(O, "O", 0, 24), lab(A, "A", -16, -6), lab(B, "B", 16, -6)]
    return F.svg(360, 302, "".join(body))


def g_266_q3():
    # 正三角形外接圆半径 6（边心距 OD 不标注）
    O, r = (185, 160), 115
    A = pt_circle(O, r, 90)
    B = pt_circle(O, r, 210)
    C = pt_circle(O, r, 330)
    D = mid(B, C)
    body = [F.circ(O[0], O[1], r, E),
            F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(O, A, THIN), seg(O, D),
            F.right_mark(D, O, C, 14),
            seg_lab(O, A, "6", 16, t=0.5, side=1),
            dot(O), dot(D),
            lab(A, "A", 0, -14), lab(B, "B", -16, 14), lab(C, "C", 16, 14),
            lab(O, "O", -16, 6), lab(D, "D", 16, 18)]
    return F.svg(370, 302, "".join(body))


# ------------------------------------------------------------------ 相似/三角函数
def g_269_q4():
    # D、E 在 AB、AC 上，DE∥BC，AD=4，DB=2，EC=3（AC 不标注）
    A, B, C = (180, 45), (60, 255), (320, 255)
    D, E_ = mid(A, B, 2 / 3), mid(A, C, 2 / 3)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(D, E_),
            par_mark(D, E_, 1), par_mark(B, C, 1, t=0.62),
            seg_lab(A, D, "AD=4", 32, side=1), seg_lab(D, B, "DB=2", 32, side=1),
            seg_lab(E_, C, "EC=3", 27, side=-1),
            dot(D), dot(E_),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", -16, -4), lab(E_, "E", 16, -4)]
    return F.svg(368, 298, "".join(body))


def g_273_q3():
    # Rt△ABC，∠ACB=90°，CD⊥AB，AD=4，BD=9（CD 不标注）
    A, B, C, D = (45, 245), (331, 245), (133, 113), (133, 245)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            seg(C, D), F.right_mark(C, A, B, 15), F.right_mark(D, C, B, 14),
            seg_lab(A, D, "AD=4", 20, side=1), seg_lab(D, B, "BD=9", 20, side=1),
            dot(D),
            lab(A, "A", -14, 12), lab(B, "B", 16, 12), lab(C, "C", -6, -14),
            lab(D, "D", 0, 22)]
    return F.svg(378, 300, "".join(body))


def g_276_q1():
    # Rt△ABC，∠C=90°，BC=3，AB=5（sinA 不标注）
    A, B, C = (95, 44), (275, 284), (95, 284)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            F.right_mark(C, A, B, 15), ang(B, A, C, 40),
            seg_lab(B, C, "BC=3", 20, side=1), seg_lab(A, B, "AB=5", 28, side=-1),
            lab(A, "A", -6, -10), lab(B, "B", 16, 12), lab(C, "C", -16, 12)]
    return F.svg(336, 328, "".join(body))


def g_278_q3():
    # Rt△ABC，∠C=90°，BC=6，tanA=3/4（AC、AB 不标注）
    A, B, C = (300, 44), (120, 284), (300, 284)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A),
            F.right_mark(C, A, B, 15), ang(B, A, C, 40),
            seg_lab(B, C, "BC=6", 20, side=1),
            F.text(242, 188, "tanA=3/4", 14),
            lab(A, "A", 8, -10), lab(B, "B", -16, 12), lab(C, "C", 16, 12)]
    return F.svg(352, 328, "".join(body))


FIGURES = {
    "cnm_112_q3": g_112_q3,
    "cnm_113_q4": g_113_q4,
    "cnm_117_q5": g_117_q5,
    "cnm_137_q3": g_137_q3,
    "cnm_139_q3": g_139_q3,
    "cnm_121_q4": g_121_q4,
    "cnm_123_q5": g_123_q5,
    "cnm_125_q5": g_125_q5,
    "cnm_128_q3": g_128_q3,
    "cnm_130_q2": g_130_q2,
    "cnm_183_q1": g_183_q1,
    "cnm_185_q3": g_185_q3,
    "cnm_186_q4": g_186_q4,
    "cnm_187_q4": g_187_q4,
    "cnm_190_q4": g_190_q4,
    "cnm_251_q2": g_251_q2,
    "cnm_252_q5": g_252_q5,
    "cnm_253_q3": g_253_q3,
    "cnm_255_q5": g_255_q5,
    "cnm_256_q2": g_256_q2,
    "cnm_266_q3": g_266_q3,
    "cnm_269_q4": g_269_q4,
    "cnm_273_q3": g_273_q3,
    "cnm_276_q1": g_276_q1,
    "cnm_278_q3": g_278_q3,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def questions_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "data", "questions.json")


def check(out, allow_overwrite=False):
    """只读校验：id 存在、SVG 合法、无外网、currentColor、无 marker。"""
    with open(questions_path(), encoding="utf-8") as fh:
        by_id = {q["id"]: q for q in json.load(fh)}
    errs = []
    for qid, svg in out.items():
        if qid not in by_id:
            errs.append("%s 不在 questions.json" % qid)
            continue
        errs.extend(figure_problems(svg, qid))
        if "currentColor" not in svg:
            errs.append("%s 未用 currentColor" % qid)
        if "<marker" in svg or "url(#" in svg:
            errs.append("%s 含 marker/url 引用（本组应无）" % qid)
        old = by_id[qid].get("figure")
        if old and old != svg and not allow_overwrite:
            errs.append("%s 已有不同 figure，--apply 会覆盖，请先确认" % qid)
    return errs


def apply_to_questions(out):
    """幂等注入：只加/更新本组 figure 字段，其余字段与题目原样保留。"""
    qpath = questions_path()
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    for qid, svg in out.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("applied", len(out), "figures ->", qpath)


def write_preview(out, path):
    with open(questions_path(), encoding="utf-8") as fh:
        by_id = {q["id"]: q for q in json.load(fh)}
    cards = []
    for qid, svg in out.items():
        prompt = by_id.get(qid, {}).get("prompt", "")
        cards.append(
            '<figure style="display:inline-block;width:400px;vertical-align:top;'
            'margin:8px;border:1px solid #999;padding:8px;color:#111">'
            "<figcaption>%s<br>%s</figcaption>%s</figure>" % (qid, prompt, svg))
    html = ('<!DOCTYPE html><meta charset="utf-8"><title>fig_batch4_a</title>'
            "<body style=\"background:#fff\">%s</body>" % "".join(cards))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("preview ->", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true",
                    help="写入 questions.json（默认干跑，不改题库）")
    ap.add_argument("--preview", metavar="PATH", help="生成预览 HTML")
    args = ap.parse_args()
    out = build()
    errs = check(out, allow_overwrite=args.apply)
    for qid, svg in out.items():
        print(qid, len(svg))
    if errs:
        print("校验失败：")
        for e in errs:
            print(" ", e)
        sys.exit(1)
    print("校验通过：%d 题，SVG 合法、currentColor、无 marker/外网引用" % len(out))
    if args.preview:
        write_preview(out, args.preview)
    if args.apply:
        apply_to_questions(out)
    else:
        print("干跑结束，未修改 questions.json（加 --apply 才注入）")
