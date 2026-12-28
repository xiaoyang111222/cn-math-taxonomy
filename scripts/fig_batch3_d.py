#!/usr/bin/env python3
"""P1 批次3 组D：初中数学常规几何模板 + 初中物理基础串并联电路，约25题原创内联SVG。
只画题干给定量；待求量不标注数值。复用 Mac scripts/fig_draw.py 图元。
marker 前缀统一 b3d_ 且每图唯一。
"""
import json, math, os
import fig_draw as F

E = F.edge(2.6)
E2 = F.edge(2.2)
THIN = F.thin(1.8)
DASH = F.hidden(2.0)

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
        m = (m[0] + ux * (i - (count - 1) / 2) * 13, m[1] + uy * (i - (count - 1) / 2) * 13)
        tip = (m[0] + ux * size, m[1] + uy * size)
        b1 = (m[0] - ux * size * 0.4 + px * size * 0.75, m[1] - uy * size * 0.4 + py * size * 0.75)
        b2 = (m[0] - ux * size * 0.4 - px * size * 0.75, m[1] - uy * size * 0.4 - py * size * 0.75)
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
    """等角标记：count 道同心弧。"""
    return "".join(F.angle_arc(a, v, c, r=r + i * 7, sw=2.0) for i in range(count))

def ang_tick(a, v, c, r=34, half=6):
    """等角弧上的单短横记号：沿子角平分方向径向穿过弧线。"""
    ua = F.unit(a[0] - v[0], a[1] - v[1])
    uc = F.unit(c[0] - v[0], c[1] - v[1])
    mx, my = F.unit(ua[0] + uc[0], ua[1] + uc[1])
    return F.line((v[0] + mx * (r - half), v[1] + my * (r - half)),
                  (v[0] + mx * (r + half), v[1] + my * (r + half)), E2)

def pt_circle(o, r, deg):
    """数学角（逆时针为正）转屏幕坐标。"""
    t = math.radians(deg)
    return (o[0] + r * math.cos(t), o[1] - r * math.sin(t))

# ------------------------------------------------------------------ 几何
def g_063_q3():
    A, B, C, D, O = (62, 72), (302, 212), (82, 218), (282, 66), (182, 142)
    body = [seg(A, B), seg(C, D), dot(O),
            ang(A, O, C, 36), ang(B, O, D, 36),
            lab(A, "A", -14, -4), lab(B, "B", 16, 14), lab(C, "C", -16, 14),
            lab(D, "D", 16, -4), lab(O, "O", 0, -14),
            F.text(104, 148, "4x-15°", 15), F.text(262, 140, "2x+35°", 15)]
    return F.svg(360, 270, "".join(body))

def g_069_q1():
    a1, a2 = (48, 82), (322, 82)
    b1, b2 = (48, 204), (322, 204)
    c1, c2 = (218, 34), (132, 252)
    P = (199, 82)   # c 与 a 交点（近似）：右侧内角约 111°（钝角 ∠1）
    Q = (151, 204)  # c 与 b 交点：右侧内角约 69°（锐角 ∠2）
    body = [seg(a1, a2), seg(b1, b2), seg(c1, c2),
            par_mark(a1, a2, 1, 0.72), par_mark(b1, b2, 1, 0.72),
            ang((P[0] + 60, P[1]), P, (Q[0], Q[1]), 30),
            ang((Q[0] + 60, Q[1]), Q, (P[0], P[1]), 30),
            lab(a1, "a", -16, 6), lab(b1, "b", -16, 6), lab(c1, "c", 12, -6),
            F.text(262, 116, "∠1=110°", 15), F.text(212, 180, "∠2", 16)]
    return F.svg(360, 282, "".join(body))

def g_114_q3():
    A, B, C = (210, 48), (52, 238), (280, 238)
    D = (177, 238)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(A, D),
            ang_eq(B, A, D, 1, 34), ang_eq(D, A, C, 1, 34),
            ang_tick(B, A, D, 34), ang_tick(D, A, C, 34),
            ang(A, B, C, 32, "50°"), ang(A, C, B, 30, "70°"),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12), lab(D, "D", 0, 22)]
    return F.svg(340, 282, "".join(body))

def g_116_q5():
    A, C, B = (62, 38), (62, 256), (216, 256)
    # D = C 在 AB 上的垂足
    vx, vy = B[0] - A[0], B[1] - A[1]
    t = ((C[0] - A[0]) * vx + (C[1] - A[1]) * vy) / (vx * vx + vy * vy)
    D = (A[0] + vx * t, A[1] + vy * t)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(C, D),
            F.right_mark(C, A, B, 15), F.right_mark(D, C, B, 13),
            ang(B, A, C, 40, "35°", extra=20),
            lab(A, "A", -4, -12), lab(B, "B", 16, 12), lab(C, "C", -16, 12),
            lab(D, "D", 16, -8)]
    return F.svg(292, 288, "".join(body))

def g_117_q3():
    # 外角 130° => 内角 C=50°；正弦定理 BC=AC*sin50/sin80≈154，使 ∠A=50°、∠B=80°
    B, C, D = (112, 238), (266, 238), (354, 238)
    A = pt_circle(C, 198, 130)
    body = [seg(B, D), seg(A, B), seg(A, C),
            ang(B, A, C, 34, "50°"), ang(A, C, D, 38, "130°", extra=22),
            lab(A, "A", -6, -12), lab(B, "B", -14, 12), lab(C, "C", -4, 24), lab(D, "D", 12, 12)]
    return F.svg(386, 282, "".join(body))

def g_122_q5():
    A, B, C, D = (142, 56), (330, 56), (276, 228), (88, 228)
    body = [F.poly([A, B, C, D], F.face("0.08")), seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            eq_ticks(A, B, 1), eq_ticks(C, D, 1), eq_ticks(A, D, 2), eq_ticks(B, C, 2),
            ang(A, B, C, 34, "70°"),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14), lab(D, "D", -16, 14)]
    return F.svg(372, 272, "".join(body))

def g_123_q4():
    A, B, C, D, O = (72, 62), (310, 66), (298, 214), (62, 210), (185, 138)
    body = [seg(A, C), seg(B, D), seg(A, B), seg(C, D), dot(O),
            eq_ticks(A, O, 1), eq_ticks(O, C, 1), eq_ticks(B, O, 2), eq_ticks(O, D, 2),
            seg_lab(A, B, "AB=7", 18, side=-1),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14),
            lab(D, "D", -16, 14), lab(O, "O", 0, -14)]
    return F.svg(356, 256, "".join(body))

def g_137_q4():
    A, B, C, D = (182, 42), (96, 242), (268, 242), (182, 242)  # AB:BC≈1.27（真值 13:10）
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(A, D),
            eq_ticks(A, B, 1), eq_ticks(A, C, 1), F.right_mark(D, A, C, 14),
            seg_lab(A, B, "13", 18, t=0.58, side=1), seg_lab(A, C, "13", 18, t=0.58, side=-1),
            seg_lab(B, C, "BC=10", 20, t=0.5, side=1),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12), lab(D, "D", -16, -10)]
    return F.svg(364, 292, "".join(body))

def g_140_q5():
    A = (152, 96)
    B = (A[0] + 182 * math.cos(math.radians(-20)), A[1] + 182 * math.sin(math.radians(-20)))
    C = (A[0] + 182 * math.cos(math.radians(100)), A[1] + 182 * math.sin(math.radians(100)))
    # AD 方向与 AB 垂直（顺时针转 90°：方向角 70°），与 BC 求交
    d = (math.cos(math.radians(70)), math.sin(math.radians(70)))
    e = (C[0] - B[0], C[1] - B[1])
    # A + t d = B + s e
    det = d[0] * (-e[1]) - d[1] * (-e[0])
    rhs = (B[0] - A[0], B[1] - A[1])
    t = (rhs[0] * (-e[1]) - rhs[1] * (-e[0])) / det
    D = (A[0] + t * d[0], A[1] + t * d[1])
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(A, D),
            eq_ticks(A, B, 1), eq_ticks(A, C, 1),
            F.right_mark(A, B, D, 15),
            ang(B, A, C, 44, "120°", extra=24),
            seg_lab(D, C, "DC=4", 26, t=0.62, side=-1),
            lab(A, "A", -16, -8), lab(B, "B", 16, -4), lab(C, "C", -8, 24), lab(D, "D", 18, 6)]
    return F.svg(372, 312, "".join(body))

def g_183_q4():
    A, B, C, D = (122, 66), (342, 66), (302, 228), (82, 228)  # BD≈306px > AC≈242px（14>10）
    O = (212, 147)
    body = [F.poly([A, B, C, D], F.face("0.08")), seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, THIN), seg(B, D, THIN), dot(O),
            par_mark(A, B, 1, 0.80), par_mark(D, C, 1, 0.5),
            par_mark(A, D, 2, 0.5), par_mark(B, C, 2, 0.5),
            seg_lab(A, B, "AB=6", 18, side=-1),
            seg_lab(A, C, "AC=10", 22, t=0.24, side=-1),
            seg_lab(B, D, "BD=14", 22, t=0.24, side=1),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14),
            lab(D, "D", -16, 14), lab(O, "O", 0, 24)]
    return F.svg(382, 272, "".join(body))

def g_185_q4():
    A, B, C, D = (72, 62), (298, 46), (334, 224), (96, 246)
    E, Ff, G, H = mid(A, B), mid(B, C), mid(C, D), mid(D, A)
    body = [seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, DASH), seg(B, D, DASH),
            F.poly([E, Ff, G, H], F.face("0.10")),
            seg(E, Ff), seg(Ff, G), seg(G, H), seg(H, E),
            dot(E), dot(Ff), dot(G), dot(H),
            seg_lab(A, C, "AC=8", 22, t=0.16, side=1),
            seg_lab(B, D, "BD=6", 34, t=0.30, side=-1),
            lab(A, "A", -14, -6), lab(B, "B", 14, -8), lab(C, "C", 16, 12), lab(D, "D", -16, 14),
            lab(E, "E", 0, -14), lab(Ff, "F", 18, 6), lab(G, "G", 0, 26), lab(H, "H", -18, 6)]
    return F.svg(376, 292, "".join(body))

def g_186_q3():
    A, B, C, D = (118, 38), (250, 38), (250, 258), (118, 258)
    O = (184, 148)
    body = [F.poly([A, B, C, D], F.face("0.08")), seg(A, B), seg(B, C), seg(C, D), seg(D, A),
            seg(A, C, THIN), seg(B, D, THIN), dot(O),
            F.right_mark(A, B, D, 14), F.right_mark(C, B, D, 14),
            ang(A, O, B, 34, "60°"),
            seg_lab(A, C, "AC=8", 26, t=0.60, side=-1),
            lab(A, "A", -14, -6), lab(B, "B", 16, -6), lab(C, "C", 16, 14),
            lab(D, "D", -16, 14), lab(O, "O", -20, 6)]
    return F.svg(316, 300, "".join(body))

def g_251_q5():
    O = (182, 148); r = 106
    A, B = (119, 64), (245, 64)      # 弦 AB=6，距圆心 4（比例 21px/单位）
    C, D = (98, 212), (266, 212)     # 弦 CD=8，距圆心 3，位于圆心另一侧
    body = [F.circ(O[0], O[1], r, E), seg(A, B), seg(C, D), seg(O, A, THIN), dot(O),
            par_mark(A, B, 1, 0.80), par_mark(C, D, 1, 0.80),
            seg_lab(A, B, "AB=6", 42, t=0.32, side=-1), seg_lab(C, D, "CD=8", 20, t=0.36, side=1),
            seg_lab(O, A, "5", 14, side=1),
            lab(A, "A", -14, -4), lab(B, "B", 16, -4), lab(C, "C", -16, 12),
            lab(D, "D", 16, 12), lab(O, "O", 16, 6)]
    return F.svg(364, 296, "".join(body))

def g_253_q5():
    O = (182, 162); r = 106
    A, B, C = pt_circle(O, r, 140), pt_circle(O, r, 40), pt_circle(O, r, 90)
    body = [F.circ(O[0], O[1], r, E), seg(O, A, THIN), seg(O, B, THIN),
            seg(A, C), seg(C, B), dot(O),
            ang(A, O, B, 38, "100°", extra=22),
            lab(A, "A", -16, 4), lab(B, "B", 18, 4), lab(C, "C", 0, -14), lab(O, "O", 0, 24)]
    return F.svg(364, 300, "".join(body))

def g_255_q3():
    O = (178, 146); r = 104
    A, B, C, D = (pt_circle(O, r, 110), pt_circle(O, r, 190),
                  pt_circle(O, r, 300), pt_circle(O, r, 0))
    ux, uy = F.unit(C[0] - B[0], C[1] - B[1])
    Ept = (C[0] + ux * 92, C[1] + uy * 92)
    body = [F.circ(O[0], O[1], r, E), seg(A, B), seg(B, Ept), seg(C, D), seg(D, A),
            ang(D, C, Ept, 36, "80°", extra=22),
            lab(A, "A", -8, -14), lab(B, "B", -18, 8), lab(C, "C", -6, 26),
            lab(D, "D", 18, 4), lab(Ept, "E", 14, 14)]
    return F.svg(376, 316, "".join(body))

def g_269_q1():
    A, B, C = (84, 44), (64, 248), (330, 248)  # AC≈320px > AB≈205px（10>5）
    D = mid(A, B, 0.4)          # AD:DB=2:3
    Ept = mid(A, C, 0.4)        # DE∥BC 决定 E 位置；EC 不标注
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(D, Ept),
            par_mark(D, Ept, 1), par_mark(B, C, 1),
            seg_lab(A, D, "2", 20, side=-1), seg_lab(D, B, "3", 16, side=-1),
            seg_lab(A, Ept, "4", 20, side=-1),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12),
            lab(D, "D", -16, 4), lab(Ept, "E", 18, 4)]
    return F.svg(364, 290, "".join(body))

def g_271_q5():
    # AB=306px、AC≈204px（AC/AB=2/3）、AD=4/9*AB => △ACD∽△ABC，∠ACD=∠B
    # 三角形整体下移 12px，给外推的尺寸线端线留 viewBox 顶余量
    A, B, C = (100, 56), (328, 260), (92, 260)
    D = mid(A, B, 4 / 9)        # AD=4，AB=9
    ux, uy = F.unit(B[0] - A[0], B[1] - A[1])
    nx, ny = uy, -ux            # AB 外侧（东北）法向
    da = (A[0] + nx * 50, A[1] + ny * 50)
    db = (B[0] + nx * 50, B[1] + ny * 50)
    dm = mid(da, db)
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(C, D),
            ang_eq(A, C, D, 1, 40), ang_eq(A, B, C, 1, 40),
            seg(da, db, THIN),
            seg((A[0] + nx * 42, A[1] + ny * 42), (A[0] + nx * 58, A[1] + ny * 58), THIN),
            seg((B[0] + nx * 42, B[1] + ny * 42), (B[0] + nx * 58, B[1] + ny * 58), THIN),
            F.text(dm[0] + nx * 24, dm[1] + ny * 24 + 5, "AB=9", 16),
            seg_lab(A, D, "AD=4", 18, side=-1),
            lab(A, "A", -6, -12), lab(B, "B", 16, 12), lab(C, "C", -16, 12), lab(D, "D", 18, -6)]
    return F.svg(386, 298, "".join(body))

def g_278_q5():
    B, C, D = (56, 242), (336, 242), (176, 242)
    A = (176, 122)              # AD=120px，BD=120（∠B=45°），DC=160（tanC=3/4）
    body = [F.poly([A, B, C], F.face("0.08")), seg(A, B), seg(B, C), seg(C, A), seg(A, D),
            F.right_mark(D, A, C, 14),
            ang(A, B, C, 34, "45°"),
            seg_lab(A, D, "AD=6", 30, side=-1),
            F.text(266, 230, "tanC=3/4", 15),
            lab(A, "A", 0, -12), lab(B, "B", -14, 12), lab(C, "C", 16, 12), lab(D, "D", 0, 24)]
    return F.svg(378, 288, "".join(body))

# ------------------------------------------------------------------ 电路
def marker(mid_):
    return ('<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" refY="3.2" '
            'orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" fill="currentColor"/></marker></defs>' % mid_)

def wire(a, b):
    return seg(a, b, F.edge(2.4))

def resistor_h(x, y, length=64, label=None, lab_dy=-16):
    """水平电阻：国标矩形框（同 phy_figs box 风格），居中、两端引线接满 length。"""
    bw, bh = min(52, length * 0.62), 20
    bx = x + (length - bw) / 2
    s = (wire((x, y), (bx, y)) + wire((bx + bw, y), (x + length, y)) +
         '<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (F.n(bx), F.n(y - bh / 2), F.n(bw), F.n(bh), F.face("0.12")) +
         '<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (F.n(bx), F.n(y - bh / 2), F.n(bw), F.n(bh), F.edge(2.4)))
    if label:
        s += F.text(x + length / 2, y + lab_dy, label, 16)
    return s

def resistor_v(x, y, length=64, label=None, lab_dx=34):
    """竖直电阻：国标矩形框，居中、两端引线接满 length。"""
    bw, bh = 20, min(52, length * 0.62)
    by = y + (length - bh) / 2
    s = (wire((x, y), (x, by)) + wire((x, by + bh), (x, y + length)) +
         '<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (F.n(x - bw / 2), F.n(by), F.n(bw), F.n(bh), F.face("0.12")) +
         '<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (F.n(x - bw / 2), F.n(by), F.n(bw), F.n(bh), F.edge(2.4)))
    if label:
        s += F.text(x + lab_dx, y + length / 2 + 5, label, 16)
    return s

def battery_v(x, y, label=None):
    """竖直导线上的电源：长线为正极（上），短粗线为负极（下）。中心 (x,y)。"""
    s = (F.line((x - 20, y - 7), (x + 20, y - 7), F.edge(2.6)) +
         F.line((x - 10, y + 7), (x + 10, y + 7), F.edge(5.2)))
    if label:
        s += F.text(x - 30, y + 6, label, 16, "end")
    return s

def battery_h(x, y, label=None):
    """水平导线上的电源：长线在左，短粗线在右。中心 (x,y)。"""
    s = (F.line((x - 7, y - 20), (x - 7, y + 20), F.edge(2.6)) +
         F.line((x + 7, y - 10), (x + 7, y + 10), F.edge(5.2)))
    if label:
        s += F.text(x, y - 30, label, 16)
    return s

def lamp(x, y, r=17):
    d = r * 0.707
    return (F.circ(x, y, r, F.edge(2.4)) +
            F.line((x - d, y - d), (x + d, y + d), F.edge(2.0)) +
            F.line((x - d, y + d), (x + d, y - d), F.edge(2.0)))

def c_064_q2():
    # 两灯并联，支路电流 0.3A / 0.5A，干路不标注
    L, T, Bo = 66, 62, 222
    x1, x2 = 176, 272
    mid_y = (T + Bo) / 2
    body = [marker("b3d_c064q2"),
            wire((L, T), (x2, T)), wire((L, Bo), (x2, Bo)),
            wire((L, T), (L, mid_y - 7)), wire((L, mid_y + 7), (L, Bo)),
            battery_v(L, mid_y),
            wire((x1, T), (x1, mid_y - 17)), wire((x1, mid_y + 17), (x1, Bo)), lamp(x1, mid_y),
            wire((x2, T), (x2, mid_y - 17)), wire((x2, mid_y + 17), (x2, Bo)), lamp(x2, mid_y),
            dot((x1, T)), dot((x1, Bo)),
            F.line((x1 - 30, T + 26), (x1 - 30, T + 52), F.edge(2.2) + ' marker-end="url(#b3d_c064q2)"'),
            F.line((x2 - 30, T + 26), (x2 - 30, T + 52), F.edge(2.2) + ' marker-end="url(#b3d_c064q2)"'),
            F.text(x1 - 30, T + 18, "0.3 A", 15), F.text(x2 - 30, T + 18, "0.5 A", 15)]
    return F.svg(324, 262, "".join(body))

def c_065_q3():
    # 3 节干电池串联：三组长/短极板沿水平导线串接，两端为端子，不标电压
    y = 110
    body = [wire((36, y), (88, y)), wire((104, y), (170, y)),
            wire((186, y), (252, y)), wire((268, y), (322, y))]
    for cx in (96, 178, 260):
        body.append(F.line((cx - 8, y - 26), (cx - 8, y + 26), F.edge(2.6)))
        body.append(F.line((cx + 8, y - 13), (cx + 8, y + 13), F.edge(5.4)))
    body += [dot((36, y), 4), dot((322, y), 4),
             F.text(179, y + 58, "3 节干电池串联", 16)]
    return F.svg(358, 196, "".join(body))

def c_066_q1():
    # 两电阻串联，电源 6V，其中一个电阻电压 2V，另一个不标注
    L, R, T, Bo = 72, 312, 64, 224
    mid_y = (T + Bo) / 2
    body = [wire((L, T), (128, T)), resistor_h(128, T, 84, "U₁=2 V", -18), wire((212, T), (R, T)),
            wire((R, T), (R, mid_y - 42)), resistor_v(R, mid_y - 42, 84),
            wire((R, mid_y + 42), (R, Bo)), wire((R, Bo), (L, Bo)),
            wire((L, Bo), (L, mid_y + 7)), wire((L, mid_y - 7), (L, T)),
            battery_v(L, mid_y, "6 V")]
    return F.svg(356, 262, "".join(body))

def c_066_q2():
    # 两灯并联，电源 3V，每灯电压不标注
    L, T, Bo = 72, 62, 222
    x1, x2 = 182, 278
    mid_y = (T + Bo) / 2
    body = [wire((L, T), (x2, T)), wire((L, Bo), (x2, Bo)),
            wire((L, T), (L, mid_y - 7)), wire((L, mid_y + 7), (L, Bo)),
            battery_v(L, mid_y, "3 V"),
            wire((x1, T), (x1, mid_y - 17)), wire((x1, mid_y + 17), (x1, Bo)), lamp(x1, mid_y),
            wire((x2, T), (x2, mid_y - 17)), wire((x2, mid_y + 17), (x2, Bo)), lamp(x2, mid_y),
            dot((x1, T)), dot((x1, Bo))]
    return F.svg(330, 262, "".join(body))

def c_071_q1():
    # 10Ω 电阻两端电压 3V，电流不标注（不画电流表）
    L, R, T, Bo = 72, 312, 64, 224
    mid_y = (T + Bo) / 2
    body = [wire((L, T), (140, T)), resistor_h(140, T, 92, "10 Ω", -18), wire((232, T), (R, T)),
            wire((R, T), (R, Bo)), wire((R, Bo), (L, Bo)),
            wire((L, Bo), (L, mid_y + 7)), wire((L, mid_y - 7), (L, T)),
            battery_v(L, mid_y, "3 V")]
    return F.svg(356, 262, "".join(body))

def c_073_q1():
    # 5Ω 与 10Ω 串联（只画串接关系与端子），总电阻不标注
    y = 104
    body = [wire((34, y), (84, y)), resistor_h(84, y, 84, "5 Ω", -20),
            wire((168, y), (196, y)), resistor_h(196, y, 84, "10 Ω", -20),
            wire((280, y), (326, y)), dot((34, y), 4), dot((326, y), 4)]
    return F.svg(360, 176, "".join(body))

def c_073_q3():
    # R1=6Ω、R2=12Ω 并联在 6V 电源上，干路电流不标注
    L, T, Bo = 72, 62, 226
    x1, x2 = 190, 292
    mid_y = (T + Bo) / 2
    body = [wire((L, T), (x2, T)), wire((L, Bo), (x2, Bo)),
            wire((L, T), (L, mid_y - 7)), wire((L, mid_y + 7), (L, Bo)),
            battery_v(L, mid_y, "6 V"),
            wire((x1, T), (x1, mid_y - 42)), resistor_v(x1, mid_y - 42, 84, "R₁=6 Ω", 48),
            wire((x1, mid_y + 42), (x1, Bo)),
            wire((x2, T), (x2, mid_y - 42)), resistor_v(x2, mid_y - 42, 84, "R₂=12 Ω", 50),
            wire((x2, mid_y + 42), (x2, Bo)),
            dot((x1, T)), dot((x1, Bo))]
    return F.svg(392, 266, "".join(body))

FIGURES = {
    "cnm_063_q3": g_063_q3,
    "cnm_069_q1": g_069_q1,
    "cnm_114_q3": g_114_q3,
    "cnm_116_q5": g_116_q5,
    "cnm_117_q3": g_117_q3,
    "cnm_122_q5": g_122_q5,
    "cnm_123_q4": g_123_q4,
    "cnm_137_q4": g_137_q4,
    "cnm_140_q5": g_140_q5,
    "cnm_183_q4": g_183_q4,
    "cnm_185_q4": g_185_q4,
    "cnm_186_q3": g_186_q3,
    "cnm_251_q5": g_251_q5,
    "cnm_253_q5": g_253_q5,
    "cnm_255_q3": g_255_q3,
    "cnm_269_q1": g_269_q1,
    "cnm_271_q5": g_271_q5,
    "cnm_278_q5": g_278_q5,
    "cnp_064_q2": c_064_q2,
    "cnp_065_q3": c_065_q3,
    "cnp_066_q1": c_066_q1,
    "cnp_066_q2": c_066_q2,
    "cnp_071_q1": c_071_q1,
    "cnp_073_q1": c_073_q1,
    "cnp_073_q3": c_073_q3,
}


def apply_to_questions(out):
    """把本组 figure 写入 ../data/questions.json（只加/更新 figure 字段）。"""
    qpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    for qid, svg in out.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("applied", len(out), "figures ->", qpath)

if __name__ == "__main__":
    out = {k: fn() for k, fn in FIGURES.items()}
    apply_to_questions(out)
    for k, v in out.items():
        print(k, len(v))
