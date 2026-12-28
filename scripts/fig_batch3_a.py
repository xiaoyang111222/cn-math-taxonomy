#!/usr/bin/env python3
"""P1 补图批次3组A：初中数学函数图象/数轴解集/统计图，25 题原创内联 SVG。
风格沿用仓库 fig_draw.py（currentColor、viewBox、虚线辅助线），自包含可复跑：
    python3 gen.py            # 写出同目录 figures.json
只画题干给定信息，不标注待求答案。marker id 带 b3a_ 前缀且全唯一。
"""
import json
import math
import os

FONT = 'fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, sans-serif" font-weight="650"'


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0").rstrip(".")


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Fig:
    def __init__(self, qid, w, h):
        self.qid, self.w, self.h = qid, w, h
        self.b = []
        self.marker_used = False
        self.mid = "b3a_" + qid.replace("cnm_", "").replace("_", "")

    def raw(self, s):
        self.b.append(s)

    def ln(self, a, b, sw=2.4, dash=False, op=None):
        d = ' stroke-dasharray="6 5"' if dash else ""
        o = ' stroke-opacity="%s"' % op if op else ""
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"%s%s stroke-linecap="round"/>' % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), d, o))

    def arr(self, a, b, sw=2.4, dash=False):
        self.marker_used = True
        d = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"%s stroke-linecap="butt" marker-end="url(#%s)"/>'
                      % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), d, self.mid))

    def path(self, pts, sw=2.6, dash=False, close=False, fill_op=None):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        extra = ' stroke-dasharray="7 5"' if dash else ""
        fill = 'fill="currentColor" fill-opacity="%s"' % fill_op if fill_op else 'fill="none"'
        self.b.append('<path d="%s" %s stroke="currentColor" stroke-width="%s"%s '
                      'stroke-linejoin="round" stroke-linecap="round"/>' % (d, fill, n(sw), extra))

    def rect(self, x, y, w, h, fill_op=0.14, sw=2.2):
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" fill-opacity="%s" '
                      'stroke="currentColor" stroke-width="%s"/>' % (n(x), n(y), n(w), n(h), fill_op, n(sw)))

    def dot(self, p, r=5, hollow=False):
        fill = 'fill="none"' if hollow else 'fill="currentColor"'
        self.b.append('<circle cx="%s" cy="%s" r="%s" %s stroke="currentColor" stroke-width="2.4"/>'
                      % (n(p[0]), n(p[1]), n(r), fill))

    def t(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def svg(self):
        defs = ('<defs><marker id="%s" markerWidth="15" markerHeight="13" refX="13" refY="6.5" orient="auto" '
                'markerUnits="userSpaceOnUse"><path d="M0,0.5 L13,6.5 L0,12.5 Z" fill="currentColor"/></marker></defs>' % self.mid) if self.marker_used else "" 
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s%s</svg>' % (
            n(self.w), n(self.h), defs, "".join(self.b))


class Coord:
    """数据坐标 -> 像素坐标；ox,oy 为原点像素，sx,sy 为每单位像素。"""
    def __init__(self, fig, ox, oy, sx, sy):
        self.f, self.ox, self.oy, self.sx, self.sy = fig, ox, oy, sx, sy

    def p(self, x, y):
        return (self.ox + x * self.sx, self.oy - y * self.sy)

    def axes(self, xmin, xmax, ymin, ymax, xlabel="x", ylabel="y", o_dx=-12, o_dy=18):
        f = self.f
        f.arr(self.p(xmin, 0), self.p(xmax, 0), 2.2)
        f.arr(self.p(0, ymin), self.p(0, ymax), 2.2)
        if xlabel:
            f.t(self.p(xmax, 0)[0], self.p(xmax, 0)[1] + 20, xlabel, 15, "end")
        if ylabel:
            top = self.p(0, ymax)[1]
            if len(ylabel) > 1:  # 多字轴名放箭头右侧左对齐，不被 y 轴刺穿
                f.t(self.ox + 10, max(top + 10, 20), ylabel, 15, "start")
            else:
                f.t(self.ox + 14, max(top + 10, 20), ylabel, 15)
        f.t(self.ox + o_dx, self.oy + o_dy, "O", 14)

    def xticks(self, vals, labels=None, size=13, dy=20):
        for i, v in enumerate(vals):
            x, y = self.p(v, 0)
            self.f.ln((x, y - 4), (x, y + 4), 1.8)
            lab = labels[i] if labels else (str(int(v)) if float(v).is_integer() else str(v))
            if lab != "":
                self.f.t(x, y + dy, lab, size)

    def yticks(self, vals, labels=None, size=13):
        for i, v in enumerate(vals):
            x, y = self.p(0, v)
            self.f.ln((x - 4, y), (x + 4, y), 1.8)
            lab = labels[i] if labels else (str(int(v)) if float(v).is_integer() else str(v))
            if lab != "":
                self.f.t(x - 10, y + 5, lab, size, "end")

    def curve(self, fn, xa, xb, steps=90, sw=2.8, dash=False):
        pts = []
        for i in range(steps + 1):
            x = xa + (xb - xa) * i / steps
            pts.append(self.p(x, fn(x)))
        self.f.path(pts, sw, dash)

    def seg(self, a, b, sw=2.8, dash=False):
        self.f.ln(self.p(*a), self.p(*b), sw, dash)

    def vdash(self, x, y1, y2):
        self.f.ln(self.p(x, y1), self.p(x, y2), 1.6, dash=True, op=0.65)

    def hdash(self, y, x1, x2):
        self.f.ln(self.p(x1, y), self.p(x2, y), 1.6, dash=True, op=0.65)


def number_line(f, y, x0, x1, scale, ticks, labels=None):
    """水平数轴：x0 为最左数据值像素由调用方给 origin。返回 数据值->像素x 函数。"""
    f.arr((x0, y), (x1, y), 2.2)
    def X(v):
        return x0 + (v - ticks[0]) * scale
    for i, v in enumerate(ticks):
        f.ln((X(v), y - 4), (X(v), y + 4), 1.8)
        lab = labels[i] if labels else str(v)
        if lab != "":
            f.t(X(v), y + 22, lab, 14)
    return X


# ---------------------------------------------------------------- 数轴/坐标
def f_095_q4():
    f = Fig("cnm_095_q4", 380, 140)
    X = number_line(f, 78, 46, 356, 35, list(range(-3, 6)))  # 末刻度 5 在 x=326，距箭头尖 30px
    f.ln((X(-1) + 8, 62), (X(3) - 2, 62), 5)          # 给定解集区间（题干已给）
    f.dot((X(-1), 62), 7, hollow=True)                 # -1 空心圈（题干已给）
    f.dot((X(3), 62), 6)                               # 3 实心点（题干已给）
    f.t((X(-1) + X(3)) / 2, 36, "-1 < x ≤ 3", 16)
    return f.svg()


def f_095_q3():
    f = Fig("cnm_095_q3", 380, 140)
    X = number_line(f, 82, 52, 356, 38, list(range(-5, 3)),
                    ["", "-4", "-3", "-2", "-1", "0", "1", "2"])  # 去掉与箭头重合的末刻度 3
    f.arr((X(-2), 64), (348, 64), 5)                   # x≥-2 的射线（题干已给）
    f.dot((X(-2), 64), 6)
    f.t(X(1), 36, "x ≥ -2", 16)
    return f.svg()


def f_099_q1():
    f = Fig("cnm_099_q1", 390, 190)
    ticks = list(range(-1, 7))
    X = number_line(f, 62, 96, 372, 36, ticks)
    f.arr((X(1) + 8, 44), (364, 44), 5)                # x>1（题干已给）
    f.dot((X(1), 44), 7, hollow=True)
    f.t(48, 50, "x > 1", 16)
    X2 = number_line(f, 146, 96, 372, 36, ticks)
    f.arr((X2(4) - 8, 128), (104, 128), 5)             # x≤4（题干已给）
    f.dot((X2(4), 128), 6)
    f.t(48, 134, "x ≤ 4", 16)
    return f.svg()                                     # 不画公共部分（答案）


def f_007_q4():
    f = Fig("cnm_007_q4", 380, 150)
    number_line(f, 86, 46, 356, 35, list(range(-4, 5)))  # 只留数轴，不画解集区间/空心圈；末刻度 4 距箭头尖 30px
    f.t(190, 38, "到原点的距离小于 3", 16)
    return f.svg()


def f_179_q2():
    f = Fig("cnm_179_q2", 390, 220)
    c = Coord(f, 52, 172, 68, 68)
    c.axes(-0.3, 4.6, -0.35, 1.55)
    c.xticks([0, 1, 2, 3, 4], ["", "1", "2", "3", "4"])
    A, B, P = c.p(3, 0), c.p(3, 1), c.p(math.sqrt(10), 0)
    f.ln(c.p(0, 0), B, 2.8)                            # 斜边
    f.ln(A, B, 2.8)                                    # 直角边 1
    # 直角标记
    f.path([(A[0] - 13, A[1]), (A[0] - 13, A[1] - 13), (A[0], A[1] - 13)], 2)
    # 以 O 为圆心、斜边为半径的弧（虚线）
    pts = []
    r = math.sqrt(10)
    a_max = math.atan2(1, 3)
    for i in range(31):
        a = a_max * i / 30
        pts.append(c.p(r * math.cos(a), r * math.sin(a)))
    f.path(pts, 2.6, dash=True)
    f.dot(P, 5)
    f.t(P[0] + 14, P[1] + 22, "P", 16)
    f.t(B[0] + 24, (A[1] + B[1]) / 2 + 5, "1", 15)
    f.t(c.p(1.5, 0)[0], c.p(1.5, 0)[1] - 10, "3", 15)
    f.t(B[0] + 4, B[1] - 10, "B", 15)
    return f.svg()                                     # 不标 P 的数值


def f_082_q4():
    f = Fig("cnm_082_q4", 390, 250)
    c = Coord(f, 92, 82, 40, 40)                       # P 偏移 200:80 = 5:2，与给定距离成比例
    c.axes(-1.2, 6.4, -3.3, 1.55)
    P = c.p(5, -2)
    f.ln((c.ox, P[1]), P, 1.8, dash=True)              # 到 y 轴的距离
    f.ln((P[0], c.oy), P, 1.8, dash=True)              # 到 x 轴的距离
    f.dot(P, 5.5)
    f.t(P[0] + 10, P[1] + 22, "P(a, b)", 16, "start")
    f.t((c.ox + P[0]) / 2, P[1] - 10, "到 y 轴的距离是 5", 14)
    f.t(P[0] - 12, (c.oy + P[1]) / 2 + 5, "到 x 轴的距离是 2", 14, "end")
    f.t(c.p(1.7, -0.55)[0], c.p(1.7, -0.55)[1], "第四象限", 14)
    return f.svg()                                     # 不标坐标数值/符号结论


# ---------------------------------------------------------------- 函数图象
def f_197_q4():
    f = Fig("cnm_197_q4", 360, 260)
    c = Coord(f, 56, 216, 78, 52)
    c.axes(-0.15, 3.7, -0.25, 3.9, xlabel="t", ylabel="s")
    pts = [c.p(0, 0), c.p(1.1, 2.1), c.p(2.3, 2.1), c.p(3.3, 3.5)]
    f.path(pts, 3)
    f.ln(pts[1], pts[2], 5.5)                          # 平行于 t 轴的一段（题干所述）
    return f.svg()


def f_203_q1():
    f = Fig("cnm_203_q1", 340, 280)
    c = Coord(f, 170, 150, 60, 40)
    c.axes(-2.2, 2.2, -2.6, 2.6)                       # 空坐标系，不画直线（增减性/象限是待求）
    c.xticks([-1, 1])
    c.yticks([1], ["1"])
    f.dot(c.p(0, 1), 5.5)                              # 只标截距点 (0,1)（题干方程已给）
    f.t(c.p(0, 1)[0] + 16, c.p(0, 1)[1] - 6, "(0, 1)", 15, "start")
    f.t(52, 40, "y = -3x + 1", 15, "start")
    return f.svg()


def f_204_q2():
    f = Fig("cnm_204_q2", 350, 290)
    c = Coord(f, 152, 196, 46, 32)
    c.axes(-2.4, 4.2, -2.4, 4.9)
    c.seg((-1.6, -2.6), (3.4, 2.4), 3)                 # y=x-1（题干已给）
    c.seg((-1.6, 1.4), (1.85, 4.85), 2.6, dash=True)  # 上移后的直线（不标解析式/截距）
    f.t(c.p(3.1, 0.9)[0], c.p(3.1, 0.9)[1], "y = x - 1", 15)  # 标签移至直线下方空白处
    a, b = c.p(-0.7, -1.7), c.p(-0.7, 2.3)
    f.arr(a, (b[0], b[1] + 8), 2.2)
    f.t(a[0] - 12, (a[1] + b[1]) / 2, "上移 4 个单位", 14, "end")
    return f.svg()


def f_207_q4():
    f = Fig("cnm_207_q4", 360, 280)
    c = Coord(f, 78, 140, 62, 42)
    c.axes(-0.7, 4.3, -3.1, 3.1)
    c.xticks([1, 3])  # 不标刻度 2，避免直读临界值 a
    c.yticks([-2, 2])
    c.seg((0.45, 3.1), (3.55, -3.1), 3)                          # 过给定两点的直线（截距不标注）
    for pt, lab, dx, dy in [((1, 2), "(1, 2)", 34, -10), ((3, -2), "(3, -2)", 52, -14)]:
        f.dot(c.p(*pt), 5.5)
        f.t(c.p(*pt)[0] + dx, c.p(*pt)[1] + dy, lab, 15)
    return f.svg()


def f_209_q4():
    f = Fig("cnm_209_q4", 380, 280)
    c = Coord(f, 58, 232, 18.5, 1.18)
    c.axes(-0.6, 16.6, -8, 178, xlabel="", ylabel="总费用/元")
    f.t(c.p(16.6, 0)[0], c.p(16.6, 0)[1] - 12, "次数", 14, "end")
    c.xticks([5, 15])  # 不标 10（与 O 也不再挤撞 0）
    c.yticks([50, 150])  # 不标 100，避免直读交点
    c.seg((0, 0), (16, 160), 3)                        # 不办卡：每次 10 元
    c.seg((0, 50), (16, 130), 3, dash=True)            # 办卡：50 元 + 每次 5 元
    f.t(306, 58, "不办卡", 15)  # 上移至实线右上方空白处
    f.t(c.p(13.4, 117)[0], c.p(13.4, 117)[1] + 34, "办卡", 15)
    return f.svg()                                     # 不标交点/最少次数


def f_199_q3():
    f = Fig("cnm_199_q3", 380, 270)
    c = Coord(f, 58, 224, 27, 7.6)
    c.axes(-0.5, 11.6, -1.2, 27, xlabel="", ylabel="车费/元")
    f.t(c.p(10, 0)[0] - 10, c.p(10, 0)[1] - 12, "路程/km", 14, "end")  # 放在 x=10 虚线左侧
    c.xticks([3, 10], ["3", "10"])
    c.yticks([8], ["8"])
    f.path([c.p(0, 8), c.p(3, 8), c.p(10.6, 23.2)], 3)  # 起步价段 + 超出段（规则为题干已给）
    f.dot(c.p(10, 22), 5)
    c.vdash(10, 0, 22)                                 # 行驶 10 km（题干已给），车费不标注
    f.t(c.p(1.5, 8)[0], c.p(1.5, 8)[1] - 12, "起步价 8 元", 14)
    f.t(66, 64, "超过部分每 km", 13, "start")  # 拆行移至左上空白区，避开折线与虚线
    f.t(66, 86, "加收 2 元", 13, "start")
    return f.svg()


def f_230_q4():
    f = Fig("cnm_230_q4", 370, 280)
    c = Coord(f, 196, 52, 44, 21)
    c.axes(-3.9, 3.7, -10.2, 1.5)
    c.curve(lambda x: -x * x, -3.15, 3.15)             # 只画抛物线，不描 A/B/C（高低即答案）
    f.t(c.p(-1.95, -1.25)[0], c.p(-1.95, -1.25)[1], "y = -x²", 15)
    return f.svg()


def f_231_q3():
    f = Fig("cnm_231_q3", 370, 300)
    c = Coord(f, 212, 108, 42, 30)
    c.axes(-4.4, 3.4, -5.6, 2.6, o_dx=12)  # O 移右下，避开虚抛物线
    for gx in range(-4, 4):                            # 整数网格，便于数平移单位
        f.ln(c.p(gx, -5.2), c.p(gx, 2.2), 1, op=0.18)
    for gy in range(-5, 3):
        f.ln(c.p(-4.2, gy), c.p(3.2, gy), 1, op=0.18)
    c.curve(lambda x: x * x, -1.82, 1.82)              # y=x²（题干已给）
    c.curve(lambda x: (x + 2) ** 2 - 3, -4.0, 0.05, dash=True)  # 平移后（不标解析式）
    f.t(c.p(1.9, 2.0)[0] + 26, c.p(1.9, 2.0)[1], "y = x²", 15)
    f.arr(c.p(0, 0), (c.p(-2, 0)[0] + 8, c.p(-2, 0)[1]), 2.2)
    f.t(c.p(-1.71, 0.55)[0], c.p(-1.71, 0.55)[1], "左移 2", 14)  # 左移避开实抛物线
    f.arr(c.p(-2, 0), (c.p(-2, -3)[0], c.p(-2, -3)[1] - 8), 2.2)
    f.t(c.p(-2, -3)[0], c.p(-2, -3)[1] + 26, "下移 3", 14)  # 放顶点下方，避开虚抛物线两支
    return f.svg()


def f_233_q4():
    f = Fig("cnm_233_q4", 370, 290)
    c = Coord(f, 92, 138, 44, 24)
    c.axes(-1.5, 6.15, -5.9, 5.2)
    c.xticks([1, 5], ["", ""])
    c.yticks([-5], [""])
    c.curve(lambda x: -(x - 1) * (x - 5), -0.1, 6.1)  # 收采样，底不越界
    for pt, lab, dx, dy in [((1, 0), "(1, 0)", 24, 20), ((5, 0), "(5, 0)", 30, -14),
                            ((0, -5), "(0, -5)", -14, 20)]:
        f.dot(c.p(*pt), 5.5)
        anchor = "end" if pt[0] == 0 else "middle"
        f.t(c.p(*pt)[0] + dx, c.p(*pt)[1] + dy, lab, 14, anchor)
    f.dot(c.p(3, 4), 5)                                # 顶点位置可见，纵坐标不标注
    return f.svg()


def f_238_q3():
    f = Fig("cnm_238_q3", 370, 290)
    c = Coord(f, 186, 158, 44, 19)
    c.axes(-4.0, 4.0, -6.4, 6.6)
    c.curve(lambda x: 6 / x, 0.95, 3.9)                # 只画曲线，不描 A/B/C（高低即答案）
    c.curve(lambda x: 6 / x, -3.9, -0.95)              # 收分支，底不越界
    f.t(c.p(3.0, 4.8)[0], c.p(3.0, 4.8)[1], "y = 6/x", 15)
    return f.svg()


def f_241_q4():
    f = Fig("cnm_241_q4", 380, 300)
    c = Coord(f, 196, 176, 39, 31)
    c.axes(-4.6, 4.4, -3.6, 5.0)  # 上下留边，y 不越界
    c.seg((-4.3, -3.3), (3.7, 4.7), 3)                 # y=x+1（题干已给）
    c.curve(lambda x: 6 / x, 1.25, 4.3)
    c.curve(lambda x: 6 / x, -4.3, -1.75)
    f.t(c.p(3.35, 2.75)[0], c.p(3.35, 2.75)[1], "y = x + 1", 14)  # 移至两线之间空白处
    f.t(c.p(3.6, 1.67)[0] + 6, c.p(3.6, 1.67)[1] + 30, "y = 6/x", 14)
    for x, dx in ((2, 17), (-3, -17)):                 # 交点横坐标为题干已给；标签错开虚线
        p = c.p(x, x + 1)
        c.vdash(x, x + 1, 0)
        f.dot(p, 5.5)
        f.t(c.p(x, 0)[0] + dx, c.p(x, 0)[1] - 10, str(x), 14)
    return f.svg()                                     # 不涂不等式成立的区间


# ---------------------------------------------------------------- 统计/概率
def f_106_q4():
    data = [3, 7, 12, 8, 15, 9, 14, 6, 11, 13, 5, 10]
    f = Fig("cnm_106_q4", 400, 200)
    x0, scale, y = 36, 16.6, 138
    def X(v):
        return x0 + v * scale
    for b in (0, 5, 10, 15, 20):                       # 分组边界（题干已给）
        f.ln((X(b), 52), (X(b), y), 1.6, dash=True, op=0.6)
        f.t(X(b), y + 22, str(b), 14)
    f.arr((x0 - 8, y), (X(20) + 16, y), 2.2)
    for i, lab in enumerate(["[0, 5)", "[5, 10)", "[10, 15)", "[15, 20)"]):
        f.t(X(2.5 + 5 * i), y + 46, lab, 13)
    for i, v in enumerate(sorted(data)):               # 原始数据点，不画频数柱（频数是答案）
        dy = 96 if i % 2 == 0 else 68
        f.dot((X(v), dy), 5.5)
        f.t(X(v) + (14 if v in (5, 10, 15) else 0), dy - 12, str(v), 12)  # 错开分组虚线
    return f.svg()


def f_108_q4():
    times = [6, 8, 10, 12, 14]
    temps = [12, 15, 21, 25, 24]
    f = Fig("cnm_108_q4", 380, 270)
    c = Coord(f, 62, 224, 34, 7.4)
    # 以 6 时为横轴起点平移绘制
    def P(t, v):
        return (62 + (t - 5) * 30, 224 - (v - 8) * 7.4)  # 步长收至 30，14时不与轴名重影
    f.arr((52, 224), (372, 224), 2.2)
    f.arr((62, 232), (62, 26), 2.2)
    f.t(368, 212, "时刻", 14, "end")  # 轴名放箭头上方
    f.t(32, 34, "气温/℃", 13)
    for v in (10, 15, 20, 25):
        y = P(6, v)[1]
        f.ln((58, y), (66, y), 1.8)
        f.t(50, y + 5, str(v), 13, "end")
    pts = [P(t, v) for t, v in zip(times, temps)]
    f.path(pts, 3)
    for (t, v), p in zip(zip(times, temps), pts):
        f.dot(p, 5)
        f.t(p[0], p[1] - 13, str(v), 14)
        f.t(p[0], 246, "%d时" % t, 13)
    return f.svg()                                     # 不标升温最快的时段


def f_216_q3():
    data = [3, 5, 6, 8, 9, 12, 14, 15]
    f = Fig("cnm_216_q3", 400, 190)
    x0, scale, y = 30, 22, 92
    def X(v):
        return x0 + (v - 1) * scale
    f.arr((x0 - 6, y), (X(16) + 14, y), 2.2)
    for v in range(2, 17, 2):
        f.ln((X(v), y - 4), (X(v), y + 4), 1.6)
        f.t(X(v), y + 22, str(v), 12)
    for i, v in enumerate(data):
        dy = 58 if i % 2 == 0 else 34
        f.dot((X(v), dy), 5.5)
        f.t(X(v), dy - 12, str(v), 13)
    for a, b, lab in [(3, 8, "前 4 个数据"), (9, 15, "后 4 个数据")]:  # 分半方法为题干已给
        f.path([(X(a), 128), (X(a), 138), (X(b), 138), (X(b), 128)], 2)
        f.t((X(a) + X(b)) / 2, 160, lab, 14)
    return f.svg()                                     # 不标四分位数/四分位距


def f_217_q4():
    groups = ["40~50", "50~60", "60~70", "70~80"]
    freq = [4, 10, 16, 10]
    f = Fig("cnm_217_q4", 380, 280)
    base, top = 228, 44
    scale = (base - top) / 18.0
    f.arr((52, base), (366, base), 2.2)
    f.arr((62, base + 6), (62, 28), 2.2)
    f.t(40, 38, "频数", 14)
    for v in (0, 5, 10, 15):
        y = base - v * scale
        f.ln((58, y), (66, y), 1.8)
        f.t(50, y + 5, str(v), 13, "end")
    for i, (g, v) in enumerate(zip(groups, freq)):
        x = 82 + i * 70
        f.rect(x, base - v * scale, 70, v * scale)  # 连续分组柱紧贴无缝
        f.t(x + 35, base - v * scale - 10, str(v), 15)
        f.t(x + 35, base + 24, g, 14)
    return f.svg()                                     # 柱高为题干频数，不标组中值/平均数


def f_296_q1():
    f = Fig("cnm_296_q1", 340, 280)
    base = 232
    scale = 52                                        # 纵轴从 48 开始（题干已给）
    f.arr((66, base), (316, base), 2.2)
    f.arr((76, base + 6), (76, 30), 2.2)
    for v in (48, 49, 50, 51):
        y = base - (v - 48) * scale
        f.ln((72, y), (80, y), 1.8)
        f.t(64, y + 5, str(v), 13, "end")
    for i, v in enumerate((49, 51)):
        x = 116 + i * 96
        f.rect(x, base - (v - 48) * scale, 62, (v - 48) * scale)
        f.t(x + 31, base - (v - 48) * scale - 12, str(v), 16)
        f.t(x + 31, base + 26, "第一根" if i == 0 else "第二根", 14)
    f.t(196, 30, "纵轴从 48 开始", 14)
    return f.svg()                                     # 按题干所述画截断轴，不写误导结论


def f_303_q1():
    vals = [8, 8, 9, 10, 65]
    f = Fig("cnm_303_q1", 380, 280)
    base, scale = 228, 2.75
    f.arr((52, base), (366, base), 2.2)
    f.arr((62, base + 6), (62, 28), 2.2)
    f.t(42, 38, "千元", 13)
    for v in (0, 20, 40, 60):
        y = base - v * scale
        f.ln((58, y), (66, y), 1.8)
        f.t(50, y + 5, str(v), 13, "end")
    for i, v in enumerate(vals):
        x = 88 + i * 56
        f.rect(x, base - v * scale, 40, v * scale)
        f.t(x + 20, base - v * scale - 10, str(v), 15)
        f.t(x + 20, base + 24, "第%d人" % (i + 1), 13)
    return f.svg()                                     # 不标平均数/中位数


def f_305_q4():
    f = Fig("cnm_305_q4", 400, 180)
    x0, scale, y = 40, 5.6, 104
    def X(v):
        return x0 + (v - 20) * scale
    f.arr((x0 - 8, y), (X(76) + 14, y), 2.2)
    for v in range(20, 76, 10):
        f.ln((X(v), y - 4), (X(v), y + 4), 1.6)
        f.t(X(v), y + 24, str(v), 13)
    # 只画题干给出的箱体两端（Q1=35、Q3=60）；中位数/须端题干未给，不虚构
    f.rect(X(35), 44, X(60) - X(35), 40, fill_op=0.16)  # 箱体上浮悬空，不贴数轴
    for v in (35, 60):
        f.ln((X(v), 84), (X(v), y), 1.6, dash=True, op=0.65)  # 虚引线落到 35/60
    f.t((X(35) + X(60)) / 2, 70, "箱体", 15)
    f.t(X(35) - 8, 32, "第一四分位数 35", 13)
    f.t(X(60) + 8, 32, "第三四分位数 60", 13)
    f.t(200, 162, "共 40 个数据", 14)
    return f.svg()                                     # 不标箱内数据个数/占比


def f_287_q3():
    f = Fig("cnm_287_q3", 340, 330)
    gx, gy, cell = 86, 60, 38
    f.t(gx + 3 * cell, 26, "第二枚骰子点数", 15)
    # 竖排标题用逐字排布，避免旋转文字
    for i, ch in enumerate("第一枚骰子点数"):
        f.t(34, gy + 3 * cell - 42 + i * 17, ch, 14)
    for i in range(6):
        f.t(gx + i * cell + cell / 2, gy - 10, str(i + 1), 14)
        f.t(gx - 16, gy + i * cell + cell / 2 + 5, str(i + 1), 14)
    for i in range(7):
        f.ln((gx + i * cell, gy), (gx + i * cell, gy + 6 * cell), 1.8)
        f.ln((gx, gy + i * cell), (gx + 6 * cell, gy + i * cell), 1.8)
    return f.svg()                                     # 空白列表格，不高亮和为 7 的格子


FIGURES = {
    "cnm_095_q4": f_095_q4, "cnm_095_q3": f_095_q3, "cnm_099_q1": f_099_q1,
    "cnm_007_q4": f_007_q4, "cnm_179_q2": f_179_q2, "cnm_082_q4": f_082_q4,
    "cnm_197_q4": f_197_q4, "cnm_203_q1": f_203_q1, "cnm_204_q2": f_204_q2,
    "cnm_207_q4": f_207_q4, "cnm_209_q4": f_209_q4, "cnm_199_q3": f_199_q3,
    "cnm_230_q4": f_230_q4, "cnm_231_q3": f_231_q3, "cnm_233_q4": f_233_q4,
    "cnm_238_q3": f_238_q3, "cnm_241_q4": f_241_q4,
    "cnm_106_q4": f_106_q4, "cnm_108_q4": f_108_q4, "cnm_216_q3": f_216_q3,
    "cnm_217_q4": f_217_q4, "cnm_296_q1": f_296_q1, "cnm_303_q1": f_303_q1,
    "cnm_305_q4": f_305_q4, "cnm_287_q3": f_287_q3,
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

def main():
    out = {qid: fn() for qid, fn in FIGURES.items()}
    apply_to_questions(out)


if __name__ == "__main__":
    main()
