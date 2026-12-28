#!/usr/bin/env python3
"""P1补图批次4组B（25题）：高中数学。

选题：斜二测/立体几何、直线与圆、圆锥曲线、函数/三角/导数图象、统计。
原创自绘内联 SVG，只画题干给定对象与给定数值，不标注待求量/答案：
求斜率不标增量比、求截距不标截距坐标、求距离/弦长/实轴长只加粗待求段
不标数值、求弧长只标半径与圆心角、求振幅只标给定最大值与最小值、
抛物线定义题只画到焦点的给定距离段、不画到准线的距离段，余类推。
避开纯代数题与“画出具体形态即泄答案”的概念转化选择题。

风格同 scripts/fig_batch3_b.py：只用 currentColor、viewBox、无外网引用、
无 script/image/foreignObject/use；marker id 带 b4b_ 前缀且逐题唯一。

运行（默认只校验、不改题库，避免并行批次冲突）：
    python3 scripts/fig_batch4_b.py
    python3 scripts/fig_batch4_b.py --check-questions   # 另核 ID 存在且尚无 figure
    python3 scripts/fig_batch4_b.py --apply             # 合并时才写入 data/questions.json
写入后须再跑 python3 scripts/check_figures.py 与 python3 scripts/split_questions.py。
"""
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = 'fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, sans-serif" font-weight="650"'


def n(x):
    v = round(float(x) + 0.0, 1)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.1f" % v).rstrip("0").rstrip(".")


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Plot:
    """数据坐标 -> SVG 坐标的坐标系画布（同 fig_batch3_b.py，marker 前缀 b4b_）。"""

    def __init__(self, key, xr, yr, w=360, h=260, ml=38, mr=22, mt=20, mb=34):
        self.key = key
        self.xr, self.yr = xr, yr
        self.w, self.h = w, h
        self.ml, self.mr, self.mt, self.mb = ml, mr, mt, mb
        self.b = []
        self.mid = "b4b_" + key
        self.b.append(
            '<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" '
            'refY="3.2" orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" '
            'fill="currentColor"/></marker></defs>' % self.mid)

    def X(self, x):
        return self.ml + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * (self.w - self.ml - self.mr)

    def Y(self, y):
        return self.h - self.mb - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * (self.h - self.mt - self.mb)

    def P(self, p):
        return (self.X(p[0]), self.Y(p[1]))

    def line_px(self, a, b, sw=2.4, dash=False, arrow=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        if op is not None:
            extra += ' stroke-opacity="%s"' % op
        self.b.append(
            '<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
            'stroke="currentColor" stroke-width="%s" stroke-linecap="round"%s/>'
            % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra))

    def seg(self, a, b, sw=2.4, dash=False, arrow=False, op=None):
        self.line_px(self.P(a), self.P(b), sw, dash, arrow, op)

    def poly_px(self, pts, sw=2.6, dash=False, close=False, fill_op=None):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        if fill_op is not None:
            self.b.append('<path d="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>' % (d, fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append(
            '<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>' % (d, n(sw), extra))

    def curve(self, pts, sw=2.6, dash=False):
        self.poly_px([self.P(p) for p in pts], sw, dash)

    def func(self, f, x0, x1, k=90, sw=2.6, dash=False):
        pts = []
        for i in range(k + 1):
            x = x0 + (x1 - x0) * i / k
            y = f(x)
            if y is None or not math.isfinite(y):
                continue
            pts.append((x, y))
        self.curve(pts, sw, dash)

    def circ_data(self, c, r, sw=2.6, dash=False, fill_op=None):
        cx, cy = self.P(c)
        rp = abs(self.X(c[0] + r) - cx)
        if fill_op is not None:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (n(cx), n(cy), n(rp), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(cx), n(cy), n(rp), n(sw), extra))

    def ellipse_data(self, c, a, b_, sw=2.6):
        pts = [(c[0] + a * math.cos(t), c[1] + b_ * math.sin(t))
               for t in [2 * math.pi * i / 96 for i in range(97)]]
        self.curve(pts, sw)

    def dot(self, p, r=3.6):
        x, y = self.P(p)
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (n(x), n(y), n(r)))

    def ring(self, p, r=8, sw=2.0):
        x, y = self.P(p)
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" stroke-width="%s"/>'
                      % (n(x), n(y), n(r), n(sw)))

    def text_px(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def text(self, p, s, dx=0, dy=0, size=15, anchor="middle"):
        x, y = self.P(p)
        self.text_px(x + dx, y + dy, s, size, anchor)

    def axes(self, xticks=(), yticks=(), xlabel="x", ylabel="y", origin=True,
             origin_dx=-11, origin_dy=17):
        y0 = 0.0 if self.yr[0] <= 0 <= self.yr[1] else self.yr[0]
        x0 = 0.0 if self.xr[0] <= 0 <= self.xr[1] else self.xr[0]
        self.line_px((self.ml - 6, self.Y(y0)), (self.w - self.mr + 8, self.Y(y0)), 2.0, arrow=True)
        self.line_px((self.X(x0), self.h - self.mb + 6), (self.X(x0), self.mt - 8), 2.0, arrow=True)
        if xlabel:
            self.text_px(self.w - self.mr + 6, self.Y(y0) + 20, xlabel, 15, "end")
        if ylabel:
            self.text_px(self.X(x0) - 9, max(self.mt - 2, 20), ylabel, 15, "end")
        if origin and self.xr[0] < 0 < self.xr[1] and self.yr[0] < 0 < self.yr[1]:
            self.text((0, 0), "O", origin_dx, origin_dy, 15)
        for val, lab in xticks:
            self.line_px((self.X(val), self.Y(y0) - 4), (self.X(val), self.Y(y0) + 4), 1.8)
            self.text_px(self.X(val), self.Y(y0) + 19, lab, 14)
        for val, lab in yticks:
            self.line_px((self.X(x0) - 4, self.Y(val)), (self.X(x0) + 4, self.Y(val)), 1.8)
            self.text_px(self.X(x0) - 9, self.Y(val) + 5, lab, 14, "end")

    def right_mark(self, v, p, q, s=11):
        vx, vy = self.P(v)

        def u(pt):
            px, py = self.P(pt)
            dx, dy = px - vx, py - vy
            length = math.hypot(dx, dy) or 1.0
            return dx / length, dy / length

        ux, uy = u(p)
        wx, wy = u(q)
        a = (vx + ux * s, vy + uy * s)
        c = (vx + wx * s, vy + wy * s)
        b = (a[0] + wx * s, a[1] + wy * s)
        self.line_px(a, b, 1.8)
        self.line_px(b, c, 1.8)

    def svg(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s</svg>' % (
            n(self.w), n(self.h), "".join(self.b))


class Fig:
    """像素坐标画布（斜二测、立体、示意图用）。"""

    def __init__(self, key, w=360, h=280):
        self.w, self.h = w, h
        self.b = []
        self.mid = "b4b_" + key
        self.b.append(
            '<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" '
            'refY="3.2" orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" '
            'fill="currentColor"/></marker></defs>' % self.mid)

    def line(self, a, b, sw=2.4, dash=False, arrow=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        if op is not None:
            extra += ' stroke-opacity="%s"' % op
        self.b.append(
            '<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
            'stroke="currentColor" stroke-width="%s" stroke-linecap="round"%s/>'
            % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra))

    def poly(self, pts, sw=2.6, dash=False, close=False, fill_op=None):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        if fill_op is not None:
            self.b.append('<path d="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>' % (d, fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append(
            '<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>' % (d, n(sw), extra))

    def circle(self, c, r, sw=2.6, dash=False, fill_op=None):
        if fill_op is not None:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (n(c[0]), n(c[1]), n(r), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(c[0]), n(c[1]), n(r), n(sw), extra))

    def dot(self, p, r=3.8):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (n(p[0]), n(p[1]), n(r)))

    def ring(self, p, r=9, sw=2.0):
        self.circle(p, r, sw)

    def rect(self, x, y, w, h, fill_op=0.13, sw=2.4):
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                      % (n(x), n(y), n(w), n(h), fill_op))
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="currentColor" stroke-width="%s"/>'
                      % (n(x), n(y), n(w), n(h), n(sw)))

    def text(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def svg(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s</svg>' % (
            n(self.w), n(self.h), "".join(self.b))


def hyperbola(p, a, b_, tmax=1.1, sw=2.6):
    for sgn in (1, -1):
        pts = [(sgn * a * math.cosh(t), b_ * math.sinh(t))
               for t in [-tmax + 2 * tmax * i / 60 for i in range(61)]]
        p.curve(pts, sw)


def parabola_x(p, c, ymax, sw=2.6):
    """y^2 = c*x（c>0，开口向右），按 y 采样。"""
    pts = [(y * y / c, y) for y in [-ymax + 2 * ymax * i / 80 for i in range(81)]]
    p.curve(pts, sw)


# ---------------------------------------------------------------- 函数/三角/导数

def f_h031_q3():
    # 出租车分段计费：3 公里内 10 元的水平段 + 超出后上升段，
    # x=5 处只落点、不标车费数值。
    p = Plot("h031q3", (-0.4, 6.4), (-1.5, 17), mt=24)
    p.axes(xticks=[(3, "3"), (5, "5")], yticks=[(10, "10")],
           xlabel="公里", ylabel="元")
    p.seg((0, 10), (3, 10), 3.0)
    p.seg((3, 10), (5.7, 15.4), 3.0)
    p.seg((3, 0), (3, 10), 1.5, dash=True)
    p.seg((5, 0), (5, 14), 1.5, dash=True)
    p.dot((3, 10))
    p.dot((5, 14))
    p.text((1.5, 10), "3公里内10元", 0, -12, 14)
    p.text((4.1, 14.8), "超出每公里2元", 0, 0, 14, anchor="end")
    return p.svg()


def f_h059_q1():
    # 扇形：半径标给定 5、圆心角标给定 2 rad，弧加粗不标长度。
    f = Fig("h059q1", 360, 280)
    c = (112, 212)
    r = 148
    a_end = (c[0] + r, c[1])
    ang = 2.0
    b_end = (c[0] + r * math.cos(ang), c[1] - r * math.sin(ang))
    arc = [(c[0] + r * math.cos(ang * i / 48), c[1] - r * math.sin(ang * i / 48))
           for i in range(49)]
    f.poly(arc, 4.0)
    f.line(c, a_end, 2.6)
    f.line(c, b_end, 2.6)
    small = [(c[0] + 44 * math.cos(ang * i / 32), c[1] - 44 * math.sin(ang * i / 32))
             for i in range(33)]
    f.poly(small, 1.8)
    f.dot(c)
    f.text((c[0] + a_end[0]) / 2, c[1] + 24, "r=5", 15)
    f.text(c[0] + 78 * math.cos(ang / 2), c[1] - 78 * math.sin(ang / 2) + 5, "2 rad", 15)
    mid = (c[0] + (r + 18) * math.cos(ang / 2), c[1] - (r + 18) * math.sin(ang / 2))
    f.text(mid[0] + 8, mid[1], "l", 17)
    return f.svg()


def f_h065_q1():
    # 单位圆上 150° 的点及到两轴的投影，不标纵坐标数值。
    p = Plot("h065q1", (-1.45, 1.45), (-1.45, 1.45), w=320, h=320,
             ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 1)
    ang = math.radians(150)
    pt = (math.cos(ang), math.sin(ang))
    p.seg((0, 0), pt, 2.2)
    p.seg(pt, (pt[0], 0), 1.6, dash=True)
    p.seg(pt, (0, pt[1]), 1.6, dash=True)
    arc = [(0.4 * math.cos(math.radians(a)), 0.4 * math.sin(math.radians(a)))
           for a in range(0, 151, 5)]
    p.curve(arc, 1.8)
    p.dot(pt)
    p.text(pt, "P", -15, -10, 16)
    p.text((0.34, 0.52), "150°", 8, 0, 15)
    return p.svg()


def f_h077_q1():
    # 正弦型曲线只标给定最大值 5 与最小值 −1 的水平虚线，不画振幅段。
    p = Plot("h077q1", (-0.5, 6.9), (-2.4, 6.4), mt=24)
    p.axes(xlabel="x", ylabel="y", origin=False)
    p.seg((0, 5), (6.3, 5), 1.5, dash=True)
    p.seg((0, -1), (6.3, -1), 1.5, dash=True)
    p.func(lambda x: 2 + 3 * math.sin(x), 0, 2 * math.pi, k=110)
    p.dot((math.pi / 2, 5), 3.4)
    p.dot((3 * math.pi / 2, -1), 3.4)
    p.text((0, 5), "5", -16, 5, 15, anchor="end")
    p.text((0, -1), "−1", -16, 5, 15, anchor="end")
    p.text((5.6, 3.6), "正弦型函数", 0, 0, 14)
    return p.svg()


def f_h078_q3():
    # 摩天轮：中心离地 3 米、半径 2 米均按同一比例画，
    # 左侧总高虚线不标数值。
    f = Fig("h078q3", 380, 300)
    ground = 256
    center = (182, ground - 3 * 42)
    r = 2 * 42
    top = (center[0], center[1] - r)
    f.line((36, ground), (348, ground), 2.6)
    for x in range(52, 341, 24):
        f.line((x, ground), (x - 9, ground + 11), 1.5)
    f.line(center, (138, ground), 2.2)
    f.line(center, (226, ground), 2.2)
    f.circle(center, r, 2.8)
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        f.line(center, (center[0] + r * math.cos(a), center[1] - r * math.sin(a)), 1.5, op=0.55)
        f.dot((center[0] + r * math.cos(a), center[1] - r * math.sin(a)), 4.2)
    f.line(center, top, 3.4)
    f.dot(center)
    f.dot(top, 4.4)
    # 右侧中心高度尺寸（给定 3 米）
    f.line((292, ground), (292, center[1]), 1.8, dash=True)
    f.line((284, ground), (300, ground), 1.8)
    f.line((284, center[1]), (300, center[1]), 1.8)
    f.text(316, (ground + center[1]) / 2 + 5, "3米", 15)
    # 左侧总高尺寸（待求，不标数值）
    f.line((70, ground), (70, top[1]), 1.8, dash=True)
    f.line((62, ground), (78, ground), 1.8)
    f.line((62, top[1]), (78, top[1]), 1.8)
    f.text(center[0] + 24, center[1] - 40, "2米", 15)
    f.text(top[0], top[1] - 14, "最高点", 15)
    return f.svg()


def f_h215_q1():
    # f(x)=x² 上 x=1 与 x=3 两点及连线段，不标纵坐标与比值。
    p = Plot("h215q1", (-0.6, 4.1), (-1.4, 10.8), mt=24)
    p.axes(xticks=[(1, "1"), (3, "3")])
    p.func(lambda x: x * x, 0.25, 3.35)
    a, b = (1, 1), (3, 9)
    p.seg((1, 0), a, 1.5, dash=True)
    p.seg((3, 0), b, 1.5, dash=True)
    p.seg(a, b, 2.8)
    p.dot(a)
    p.dot(b)
    p.text(a, "A", -17, -9, 16)
    p.text(b, "B", 18, 8, 16)
    p.text((0.55, 5.4), "f(x)=x²", -6, 0, 15)
    return p.svg()


def f_h220_q3():
    # y=x³ 在 x=1 处的切线短段，不标斜率数值。
    p = Plot("h220q3", (-1.7, 2.3), (-2.6, 5.6), w=340, h=320, mt=24)
    p.axes(xticks=[(1, "1")])
    p.func(lambda x: x ** 3, -1.25, 1.72)
    p.seg((0.35, -0.95), (1.65, 2.95), 2.4)
    p.seg((1, 0), (1, 1), 1.5, dash=True)
    p.dot((1, 1))
    p.text((1, 1), "(1,1)", 36, 22, 15)
    p.text((-1.05, 1.5), "f(x)=x³", 0, 0, 15)
    p.text((1.65, 2.95), "切线", 10, 4, 15, anchor="start")
    return p.svg()


def f_h228_q3():
    # 一边靠墙的矩形：垂直于墙的边标 x、平行于墙的边标 24−2x（均为题干给定），
    # 不标最优取值。
    f = Fig("h228q3", 380, 285)
    f.line((52, 56), (338, 56), 3.2)
    for x in range(70, 331, 26):
        f.line((x, 56), (x - 11, 40), 1.5)
    f.text(66, 30, "墙", 16)
    f.rect(112, 56, 188, 158, fill_op=0.08, sw=2.8)
    f.text(88, 140, "x", 17)
    f.text(324, 140, "x", 17)
    f.text(206, 240, "24−2x", 16)
    f.text(206, 268, "三边总长24米", 14)
    return f.svg()


# ---------------------------------------------------------------- 斜二测/立体

def f_h108_q2():
    # 左：原图形中平行于纵轴、长 8 的线段；右：只给斜二测坐标轴，
    # 对应段留问号（不按比例画出缩半结果，避免直读答案）。
    f = Fig("h108q2", 380, 285)
    # 原图形
    f.line((58, 220), (152, 220), 2.0, arrow=True)
    f.line((58, 220), (58, 52), 2.0, arrow=True)
    f.line((104, 220), (104, 60), 3.6)
    f.dot((104, 220), 3.4)
    f.dot((104, 60), 3.4)
    f.text(126, 146, "8", 16)
    f.text(150, 240, "x", 15)
    f.text(44, 62, "y", 15)
    f.text(100, 262, "原图形", 15)
    f.line((172, 140), (204, 140), 2.4, arrow=True)
    # 直观图：x′ 水平，y′ 与 x′ 成 45°
    o = (232, 220)
    f.line(o, (338, 220), 2.0, arrow=True)
    f.line(o, (o[0] + 88 * math.cos(math.radians(45)),
               o[1] - 88 * math.sin(math.radians(45))), 2.0, arrow=True)
    f.text(274, 134, "？", 26)
    f.text(336, 240, "x′", 15)
    f.text(308, 158, "y′", 15)
    f.text(282, 262, "直观图", 15)
    return f.svg()


def f_h109_q2():
    # 左：边长 4 的正方形（加粗垂直于横轴的边）；右：只留问号，
    # 不画缩半后的平行四边形，避免按比例直读答案。
    f = Fig("h109q2", 380, 270)
    f.poly([(66, 88), (166, 88), (166, 188), (66, 188)], 2.8, close=True, fill_op=0.07)
    f.line((66, 88), (66, 188), 4.6)
    f.text(116, 212, "边长4", 15)
    f.text(116, 240, "原正方形", 15)
    f.line((182, 138), (208, 138), 2.4, arrow=True)
    f.text(290, 150, "？", 26)
    f.text(290, 216, "直观图", 15)
    return f.svg()


def f_h154_q1():
    # 长方体三条棱长标坐标差 2、3、6（题干给定），空间对角线 AB 加粗不标长。
    f = Fig("h154q1", 380, 300)
    # 前面 (92,142)-(272,232)，背面偏移 (+54,-38)
    flb, frb, frt, flt = (92, 232), (272, 232), (272, 142), (92, 142)
    blb, brb, brt, blt = (146, 194), (326, 194), (326, 104), (146, 104)
    f.line(blb, flb, 1.8, dash=True)
    f.line(blb, brb, 1.8, dash=True)
    f.line(blb, blt, 1.8, dash=True)
    f.poly([flb, frb, frt, flt], 2.7, close=True, fill_op=0.05)
    f.line(flt, blt, 2.7)
    f.line(blt, brt, 2.7)
    f.line(brt, brb, 2.7)
    f.line(brb, frb, 2.7)
    f.line(frt, brt, 2.7)
    f.line(flb, brt, 4.0)
    f.dot(flb, 4.0)
    f.dot(brt, 4.0)
    f.text(76, 254, "A", 17)
    f.text(342, 100, "B", 17)
    f.text(182, 256, "6", 16)
    f.text(342, 152, "3", 16)
    f.text(314, 224, "2", 16)
    return f.svg()


# ---------------------------------------------------------------- 直线与圆

def f_h167_q1():
    # 过给定两点的直线段与投影虚线，不标坐标差与比值。
    p = Plot("h167q1", (-1.0, 5.5), (-1.0, 8.5), w=300, h=400,
             ml=36, mr=26, mt=26, mb=36)
    p.axes()
    a, b = (1, 1), (4, 7)
    p.seg((0.55, 0.1), (4.45, 7.9), 2.2)
    p.seg(a, b, 3.4)
    p.seg(a, (1, 0), 1.5, dash=True)
    p.seg(b, (4, 0), 1.5, dash=True)
    p.dot(a)
    p.dot(b)
    p.text(a, "(1,1)", 28, 14, 15)
    p.text(b, "(4,7)", 34, -10, 15)
    return p.svg()


def f_h170_q1():
    # 截距式直线本身，两个截距点只落点不标坐标。
    p = Plot("h170q1", (-1.3, 3.5), (-1.4, 4.3), w=320, h=340, mt=26)
    p.axes()
    p.seg((-0.45, 3.675), (2.85, -1.275), 2.8)
    p.dot((2, 0), 3.6)
    p.dot((0, 3), 3.6)
    p.text((1.75, 2.35), "x/2+y/3=1", 16, -14, 15)
    return p.svg()


def f_h173_q1():
    # 两给定点连线加粗，水平/竖直虚线构成直角三角形，不标边长。
    p = Plot("h173q1", (-0.7, 5.3), (-0.7, 7.3), w=300, h=380,
             ml=36, mr=26, mt=26, mb=36)
    p.axes()
    a, b, c = (1, 2), (4, 6), (4, 2)
    p.seg(a, c, 1.6, dash=True)
    p.seg(c, b, 1.6, dash=True)
    p.right_mark(c, a, b)
    p.seg(a, b, 3.4)
    p.dot(a)
    p.dot(b)
    p.text(a, "(1,2)", 8, 24, 15)
    p.text(b, "(4,6)", 36, -8, 15)
    return p.svg()


def f_h175_q1():
    # 两条给定平行直线与一条垂线段，垂线段不标长度。
    p = Plot("h175q1", (-2.6, 4.6), (-2.1, 4.1), w=360, h=300, mt=26)
    p.axes()
    p.seg((-2.0, 1.75), (2.6, -1.7), 2.7)
    p.seg((-1.0, 3.5), (4.2, -0.4), 2.7)
    foot_a = (0, 0.25)
    foot_b = (1.2, 1.85)
    p.seg(foot_a, foot_b, 2.2, dash=True)
    p.right_mark(foot_b, foot_a, (4.2, -0.4))
    p.dot(foot_a, 3.2)
    p.dot(foot_b, 3.2)
    p.text((2.1, 2.3), "3x+4y−11=0", 0, 0, 14, anchor="start")
    p.text((1.15, -1.8), "3x+4y−1=0", 20, 16, 14)
    return p.svg()


def f_h176_q1():
    # 圆与圆心到圆上一点的线段，圆心坐标按方程标出，线段不标长。
    p = Plot("h176q1", (-3.9, 7.9), (-6.9, 4.9), w=320, h=320,
             ml=34, mr=34, mt=36, mb=34)
    p.axes()
    center = (2, -1)
    p.circ_data(center, 5)
    pt = (2 + 5 * math.cos(math.radians(35)), -1 + 5 * math.sin(math.radians(35)))
    p.seg(center, pt, 3.0)
    p.dot(center)
    p.dot(pt, 3.4)
    p.text(center, "(2,−1)", -6, 24, 15)
    p.text((4.2, -6.7), "(x−2)²+(y+1)²=25", 0, 0, 14)
    return p.svg()


def f_h180_q3():
    # 圆、弦（加粗不标长）、半径段标给定 13、弦心距段标给定 5。
    p = Plot("h180q3", (-14.6, 14.6), (-14.6, 14.6), w=340, h=340,
             ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 13)
    top, bot, foot = (5, 12), (5, -12), (5, 0)
    p.seg((0, 0), foot, 2.0, dash=True)
    p.right_mark(foot, (0, 0), top)
    p.seg((0, 0), top, 2.4)
    p.seg(bot, top, 4.0)
    p.dot((0, 0), 3.4)
    p.dot(top, 3.4)
    p.dot(bot, 3.4)
    p.dot(foot, 3.0)
    p.text((3.6, 4.6), "13", 0, 0, 16)
    p.text((2.5, 0), "5", 0, 24, 16)
    return p.svg()


# ---------------------------------------------------------------- 圆锥曲线

def f_h184_q1():
    # 椭圆与中心到右顶点的线段，线段只标符号 a、不标数值。
    p = Plot("h184q1", (-6.3, 6.3), (-5.4, 5.4), w=360, h=320, mt=34)
    p.axes()
    p.ellipse_data((0, 0), 5, 4)
    p.seg((0, 0), (5, 0), 3.4)
    p.dot((0, 0), 3.4)
    p.dot((5, 0), 3.6)
    p.text((2.5, 0), "a", 0, 24, 17)
    p.text((0, 4.95), "x²/25+y²/16=1", 72, 0, 15)
    return p.svg()


def f_h190_q2():
    # a=3、b=4 的双曲线两支与两顶点间线段（加粗不标长），不画渐近线。
    p = Plot("h190q2", (-7.1, 7.1), (-6.1, 6.1), w=360, h=300, mt=34)
    p.axes()
    hyperbola(p, 3, 4, tmax=1.05)
    p.seg((-3, 0), (3, 0), 4.0)
    p.dot((-3, 0), 3.6)
    p.dot((3, 0), 3.6)
    p.text((0, 5.55), "a=3，b=4", 52, 0, 15)
    return p.svg()


def f_h192_q2():
    # 抛物线、焦点 F、准线与点 P，只画 P 到焦点的给定距离段并标 6，
    # 不画 P 到准线的距离段。
    p = Plot("h192q2", (-3.6, 6.6), (-7.2, 7.2), w=300, h=380,
             ml=38, mr=26, mt=28, mb=36)
    p.axes()
    p.seg((-2, -6.7), (-2, 6.7), 1.8, dash=True)
    parabola_x(p, 8, 6.9)
    pt = (4, math.sqrt(32))
    p.seg(pt, (2, 0), 3.0)
    p.dot((2, 0), 3.6)
    p.dot(pt, 3.8)
    p.text((2, 0), "F", 4, 24, 16)
    p.text(pt, "P", -16, -12, 16)
    p.text((3, 2.83), "6", 20, 4, 16)
    p.text((-2, 6.7), "准线", 0, -12, 15)
    return p.svg()


def f_h194_q4():
    # y²=12x、焦点 F 与准线，焦点到准线的垂线段加粗不标长。
    p = Plot("h194q4", (-4.6, 6.2), (-8.6, 8.6), w=300, h=410,
             ml=38, mr=26, mt=30, mb=36)
    p.axes()
    p.seg((-3, -8.0), (-3, 8.0), 1.8, dash=True)
    parabola_x(p, 12, 8.2)
    p.seg((-3, 0), (3, 0), 4.0)
    p.right_mark((-3, 0), (3, 0), (-3, 8.0))
    p.dot((3, 0), 3.8)
    p.dot((-3, 0), 3.4)
    p.text((3, 0), "F", 6, 26, 16)
    p.text((-3, 8.0), "准线", 0, -12, 15)
    p.text((4.3, -5.6), "y²=12x", 8, 0, 16)
    return p.svg()


# ---------------------------------------------------------------- 统计

def f_h127_q1():
    # 频率分布直方图中的一组矩形：宽标组距 5、高标频率/组距 0.04，
    # 另标样本容量 50，不标频数。
    f = Fig("h127q1", 380, 295)
    f.line((78, 232), (338, 232), 2.0, arrow=True)
    f.line((78, 232), (78, 52), 2.0, arrow=True)
    f.rect(122, 96, 150, 136, fill_op=0.14, sw=2.8)
    f.text(197, 168, "这一组", 15)
    f.line((122, 250), (272, 250), 1.8)
    f.line((122, 243), (122, 257), 1.8)
    f.line((272, 243), (272, 257), 1.8)
    f.text(197, 276, "组距5", 15)
    f.text(197, 78, "高：0.04", 15)
    f.text(92, 40, "频率/组距", 14, anchor="start")
    f.text(330, 40, "样本容量50", 14, anchor="end")
    f.text(336, 256, "分组", 14, anchor="end")
    return f.svg()


def f_h129_q1():
    # 数轴上已排序的 1、2、3、4 四个点平等呈现，不圈定中间两点。
    f = Fig("h129q1", 380, 215)
    f.line((42, 118), (342, 118), 2.2, arrow=True)
    xs = [88, 162, 236, 310]
    for i, x in enumerate(xs, 1):
        f.line((x, 111), (x, 125), 1.8)
        f.dot((x, 118), 4.4)
        f.text(x, 150, str(i), 16)
        f.text(x, 88, "第%d个" % i, 13)
    f.text(190, 42, "已从小到大排列，n=4", 15)
    return f.svg()


def f_h262_q1():
    # 三个样本点与两条平均数线（x=2、y=4 为题干给定），不标离差乘积。
    p = Plot("h262q1", (-0.5, 4.3), (-0.7, 7.5), w=340, h=320, mt=26)
    p.axes()
    p.seg((2, -0.2), (2, 7.0), 1.6, dash=True)
    p.seg((-0.2, 4), (4.0, 4), 1.6, dash=True)
    for pt in [(1, 2), (2, 4), (3, 6)]:
        p.dot(pt, 4.2)
    p.ring((2, 4), 9)
    p.text((1, 2), "(1,2)", -34, 18, 14)
    p.text((3, 6), "(3,6)", 34, -10, 14)
    p.text((2, 7.0), "x=2", 26, 4, 14)
    p.text((4.0, 4), "y=4", -4, -12, 14, anchor="end")
    p.text((0.55, 6.7), "平均数线", 0, 0, 13)
    return p.svg()


def f_h265_q1():
    # 回归直线、观测点与预测点，竖直段不标长度；
    # 两点只标题干给定的观测值 5 与预测值 3。
    p = Plot("h265q1", (-0.4, 5.8), (-0.6, 6.4), w=360, h=300, mt=26)
    p.axes()
    p.seg((0.4, 0.4), (5.2, 5.2), 2.7)
    p.seg((3, 3), (3, 5), 3.6)
    p.dot((3, 5), 4.2)
    p.dot((3, 3), 4.2)
    x5, y5 = p.P((3, 5))
    x3, y3 = p.P((3, 3))
    p.text_px(x5 + 14, y5 + 5, "观测值5", 15, "start")
    p.text_px(x3 + 14, y3 + 5, "预测值3", 15, "start")
    p.text((4.75, 4.75), "回归直线", 6, 28, 14)
    return p.svg()


FIGURES = {
    "cnm_h031_q3": f_h031_q3,
    "cnm_h059_q1": f_h059_q1,
    "cnm_h065_q1": f_h065_q1,
    "cnm_h077_q1": f_h077_q1,
    "cnm_h078_q3": f_h078_q3,
    "cnm_h108_q2": f_h108_q2,
    "cnm_h109_q2": f_h109_q2,
    "cnm_h127_q1": f_h127_q1,
    "cnm_h129_q1": f_h129_q1,
    "cnm_h154_q1": f_h154_q1,
    "cnm_h167_q1": f_h167_q1,
    "cnm_h170_q1": f_h170_q1,
    "cnm_h173_q1": f_h173_q1,
    "cnm_h175_q1": f_h175_q1,
    "cnm_h176_q1": f_h176_q1,
    "cnm_h180_q3": f_h180_q3,
    "cnm_h184_q1": f_h184_q1,
    "cnm_h190_q2": f_h190_q2,
    "cnm_h192_q2": f_h192_q2,
    "cnm_h194_q4": f_h194_q4,
    "cnm_h215_q1": f_h215_q1,
    "cnm_h220_q3": f_h220_q3,
    "cnm_h228_q3": f_h228_q3,
    "cnm_h262_q1": f_h262_q1,
    "cnm_h265_q1": f_h265_q1,
}

# 图内严禁出现的待求量/结论词（逐题红线的人工清单，脚本兜底扫描）
BANNED_TEXT = ["答案", "斜率", "纵截距", "横截距", "半径", "弦长", "实轴长",
               "振幅", "残差", "弧长", "平均变化率", "百分位数", "频数",
               "极大", "极小", "渐近线", "正相关", "负相关"]


def check(svg, qid):
    errs = []
    # 复用仓库统一校验（check_figures.figure_problems），与本组红线扫描叠加
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    try:
        from check_figures import figure_problems
        errs.extend(figure_problems(svg, qid))
    except ImportError:
        pass
    probe = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
    if re.search(r"https?://", probe, re.I):
        errs.append("外网引用")
    root = ET.fromstring(svg)
    if root.tag.split("}")[-1] != "svg":
        errs.append("根节点非 svg")
    if not (root.attrib.get("viewBox") or "").strip():
        errs.append("缺 viewBox")
    bad = {"script", "foreignobject", "image", "iframe", "embed", "object",
           "audio", "video", "link", "use"}
    for el in root.iter():
        if el.tag.split("}")[-1].lower() in bad:
            errs.append("禁用标签 " + el.tag)
        for k, v in el.attrib.items():
            name = k.split("}")[-1].lower()
            if name in ("href", "src") and v and not v.startswith("#"):
                errs.append("外部引用 " + v)
            if re.search(r"url\(\s*(?!#)", str(v), re.I):
                errs.append("非页内 url()")
            if name in ("fill", "stroke") and v not in ("currentColor", "none"):
                errs.append("非 currentColor 颜色 %s=%s" % (name, v))
    ids = re.findall(r'id="([^"]+)"', svg)
    if len(ids) != len(set(ids)):
        errs.append("marker id 重复")
    if any(not i.startswith("b4b_") for i in ids):
        errs.append("marker id 缺 b4b_ 前缀: %s" % ids)
    texts = re.findall(r">([^<]+)</text>", svg)
    for t in texts:
        for w in BANNED_TEXT:
            if w in t:
                errs.append("图内出现待求量词 %s（文本 %s）" % (w, t))
    vb = [float(v) for v in root.attrib["viewBox"].split()]
    for m in re.finditer(r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*font-size="([\d.]+)"', svg):
        x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if not (-2 <= x <= vb[2] + 2 and fs * 0.6 <= y <= vb[3] + 2):
            errs.append("文本疑似越界 x=%s y=%s" % (x, y))
    if errs:
        raise SystemExit("%s 检查失败: %s" % (qid, "; ".join(errs)))
    return texts


def questions_path():
    return os.path.join(HERE, "..", "data", "questions.json")


def check_questions(out):
    with open(questions_path(), encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    missing = [qid for qid in out if qid not in by_id]
    if missing:
        raise SystemExit("题库中不存在: %s" % missing)
    already = [qid for qid in out if by_id[qid].get("figure")]
    if already:
        raise SystemExit("以下题已有 figure（勿重复覆盖）: %s" % already)
    print("check-questions ok: %d ids exist, none has figure yet" % len(out))


def apply_to_questions(out):
    """把本组 figure 写入 ../data/questions.json（只加/更新 figure 字段）。"""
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


def main(argv):
    out = {}
    all_ids = []
    for qid in sorted(FIGURES):
        svg = FIGURES[qid]()
        texts = check(svg, qid)
        all_ids += re.findall(r'id="([^"]+)"', svg)
        out[qid] = svg
        print(qid, "len", len(svg), "texts", texts)
    if len(all_ids) != len(set(all_ids)):
        raise SystemExit("跨图 marker id 不唯一")
    assert len(out) == 25, len(out)
    print("ok: %d figures, %d unique marker ids" % (len(out), len(all_ids)))
    if "--check-questions" in argv:
        check_questions(out)
    if "--apply" in argv:
        apply_to_questions(out)
    else:
        print("dry-run only: questions.json not modified (use --apply when merging)")


if __name__ == "__main__":
    main(sys.argv[1:])
