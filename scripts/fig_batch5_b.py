#!/usr/bin/env python3
"""P1补图批次5组B（25题）：高中数学 + 初中函数/统计。

选题：subj=math、grade 8-12，函数图象/坐标系/圆锥曲线/直线与圆/三角/
向量/立体几何/统计类无图题。原创自绘内联 SVG，自包含、不 import 仓库模块。

防泄漏原则（逐题执行）：
- 只画题干给定对象与给定数值；待求量只以加粗段/圆圈/问号标记位置，
  不标数值、不写答案/结论词。
- 函数按真实方程绘制坐标轴与曲线，但坐标刻度只标题干给定点，
  不标待求的截距/交点/顶点/焦点坐标数值。
- 避开概念判别题（图即答案）与多解题单图定死一解的题；
  平移题不画平移后的直线，位似题不标对应点，平衡位置题不画中线。

风格：只用 currentColor、字号 16-18、viewBox 留白、无外链、
无 script/image/foreignObject/use；marker id 带 b5b_ 前缀且跨图唯一。

运行：
    python3 fig_batch5_b.py                 # 干跑：打印清单并校验
    python3 fig_batch5_b.py --preview out.html
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x) + 0.0, 1)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return ("%.1f" % v).rstrip("0").rstrip(".")


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Plot:
    """数据坐标 -> SVG 坐标的坐标系画布。"""

    def __init__(self, key, xr, yr, w=360, h=280, ml=46, mr=26, mt=26, mb=42):
        self.key, self.xr, self.yr = key, xr, yr
        self.w, self.h, self.ml, self.mr, self.mt, self.mb = w, h, ml, mr, mt, mb
        self.b = []
        self.mid = "b5b_" + key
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
            self.b.append('<path d="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (d, fill_op))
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
            if y is not None and math.isfinite(y):
                pts.append((x, y))
        self.curve(pts, sw, dash)

    def dot(self, p, r=3.8):
        x, y = self.P(p)
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (n(x), n(y), n(r)))

    def ring(self, p, r=8, sw=2.2):
        x, y = self.P(p)
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"/>' % (n(x), n(y), n(r), n(sw)))

    def text_px(self, x, y, s, size=16, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def text(self, p, s, dx=0, dy=0, size=16, anchor="middle"):
        x, y = self.P(p)
        self.text_px(x + dx, y + dy, s, size, anchor)

    def axes(self, xticks=(), yticks=(), xlabel="x", ylabel="y", origin=True):
        y0 = 0.0 if self.yr[0] <= 0 <= self.yr[1] else self.yr[0]
        x0 = 0.0 if self.xr[0] <= 0 <= self.xr[1] else self.xr[0]
        self.line_px((self.ml - 8, self.Y(y0)), (self.w - self.mr + 10, self.Y(y0)), 2.0, arrow=True)
        self.line_px((self.X(x0), self.h - self.mb + 8), (self.X(x0), self.mt - 10), 2.0, arrow=True)
        if xlabel:
            self.text_px(self.w - self.mr + 8, self.Y(y0) + 22, xlabel, 16, "end")
        if ylabel:
            self.text_px(self.X(x0) - 10, max(self.mt - 4, 18), ylabel, 16, "end")
        if origin and self.xr[0] < 0 < self.xr[1] and self.yr[0] < 0 < self.yr[1]:
            self.text((0, 0), "O", -12, 19, 16)
        for val, lab in xticks:
            self.line_px((self.X(val), self.Y(y0) - 4), (self.X(val), self.Y(y0) + 4), 1.8)
            self.text_px(self.X(val), self.Y(y0) + 21, lab, 16)
        for val, lab in yticks:
            self.line_px((self.X(x0) - 4, self.Y(val)), (self.X(x0) + 4, self.Y(val)), 1.8)
            self.text_px(self.X(x0) - 10, self.Y(val) + 6, lab, 16, "end")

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
    """像素坐标画布（几何/统计/立体示意图用）。"""

    def __init__(self, key, w=360, h=280):
        self.w, self.h = w, h
        self.b = []
        self.mid = "b5b_" + key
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
            self.b.append('<path d="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (d, fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append(
            '<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>' % (d, n(sw), extra))

    def arc(self, c, r, a0, a1, sw=2.6, dash=False):
        pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 48)),
                c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 48)))
               for i in range(49)]
        self.poly(pts, sw, dash)

    def circle(self, c, r, sw=2.6, dash=False, fill_op=None):
        if fill_op is not None:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor" '
                          'fill-opacity="%s" stroke="none"/>' % (n(c[0]), n(c[1]), n(r), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"%s/>' % (n(c[0]), n(c[1]), n(r), n(sw), extra))

    def rect(self, x, y, w, h, sw=2.4, fill_op=None):
        if fill_op is not None:
            self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" '
                          'fill-opacity="%s" stroke="none"/>' % (n(x), n(y), n(w), n(h), fill_op))
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s"/>' % (n(x), n(y), n(w), n(h), n(sw)))

    def dot(self, p, r=3.8):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (n(p[0]), n(p[1]), n(r)))

    def text(self, x, y, s, size=16, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def right_mark(self, v, p, q, s=12):
        def u(pt):
            dx, dy = pt[0] - v[0], pt[1] - v[1]
            length = math.hypot(dx, dy) or 1.0
            return dx / length, dy / length

        ux, uy = u(p)
        wx, wy = u(q)
        a = (v[0] + ux * s, v[1] + uy * s)
        c = (v[0] + wx * s, v[1] + wy * s)
        b = (a[0] + wx * s, a[1] + wy * s)
        self.line(a, b, 1.8)
        self.line(b, c, 1.8)

    def svg(self):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s</svg>' % (
            n(self.w), n(self.h), "".join(self.b))


# ---------------------------------------------------------------- 8 年级

def f_208_q4():
    """y=2x+1 与 y=-x+m 交点横坐标为 1，求 m。只标给定横坐标 1。"""
    p = Plot("208q4", (-1.6, 3.1), (-1.2, 7.2))
    p.axes(xticks=[(1, "1")])
    p.func(lambda x: 2 * x + 1, -1.0, 2.7)
    p.func(lambda x: -x + 4, -1.4, 3.0)
    p.seg((1, 0), (1, 3), 1.8, dash=True)
    p.dot((1, 3))
    p.text((2.0, 6.75), "y=2x+1", 24, 0, 16)
    p.text((-1.3, 6.35), "y=-x+m", 4, 0, 16)
    return p.svg()


def f_204_q3():
    """y=3x+2 向下平移 5 个单位。不画平移后的直线。"""
    p = Plot("204q3", (-2.1, 2.6), (-4.2, 8.2))
    p.axes()
    p.func(lambda x: 3 * x + 2, -1.9, 1.9)
    p.seg((1.25, 5.75), (1.25, 0.75), 2.4, dash=True, arrow=True)
    p.text((-1.55, 3.4), "y=3x+2", -6, 0, 16)
    p.text((1.95, 3.4), "向下平移", 22, -4, 17)
    p.text((1.95, 3.4), "5 个单位", 22, 20, 17)
    return p.svg()


def f_197_q5():
    """过 (1,3)、(3,7) 求与 y 轴交点纵坐标。交点只圈不标数值。"""
    p = Plot("197q5", (-1.1, 4.2), (-1.2, 8.8))
    p.axes()
    p.func(lambda x: 2 * x + 1, -0.35, 3.65)
    p.dot((1, 3))
    p.dot((3, 7))
    p.ring((0, 1))
    p.text((1, 3), "(1,3)", 34, 20, 16)
    p.text((3, 7), "(3,7)", -32, -12, 16)
    p.text((2.45, 1.05), "y=kx+b", 10, 0, 16)
    return p.svg()


# ---------------------------------------------------------------- 9 年级

def f_234_q4():
    """y=x²-2x+m 一个 x 轴交点 (3,0)，求 m 与另一交点。另一交点不标。"""
    p = Plot("234q4", (-2.6, 4.6), (-4.6, 5.2))
    p.axes(xticks=[(3, "3")])
    p.func(lambda x: x * x - 2 * x - 3, -1.85, 3.85)
    p.dot((3, 0))
    p.dot((-1, 0))
    p.text((3, 0), "(3,0)", 42, -16, 16)
    p.text((2.7, 4.85), "y=x²-2x+m", 0, 0, 16)
    return p.svg()


def f_233_q3():
    """顶点 (-1,2) 过 (1,-6)，求 a、b、c。只标给定顶点与给定点。"""
    p = Plot("233q3", (-3.1, 2.6), (-8.4, 4.2))
    p.axes()
    p.func(lambda x: -2 * (x + 1) ** 2 + 2, -2.85, 1.45)
    p.dot((-1, 2))
    p.dot((1, -6))
    p.text((-1, 2), "顶点 (-1,2)", -52, -14, 16)
    p.text((1, -6), "(1,-6)", 34, 6, 16)
    p.text((-2.2, -6.8), "y=ax²+bx+c", 20, 0, 16)
    return p.svg()


def f_236_q2():
    """h=-5t²+20t 最大高度。峰值只圈不标数值、无刻度。"""
    p = Plot("236q2", (-0.45, 4.7), (-2.4, 25.5), ml=42)
    p.axes(xlabel="t", ylabel="h")
    p.func(lambda t: -5 * t * t + 20 * t, 0, 4)
    p.seg((2, 0), (2, 20), 1.8, dash=True)
    p.ring((2, 20))
    p.text((3.62, 20.5), "h=-5t²+20t", 0, 0, 16)
    return p.svg()


def f_236_q3():
    """30 m 篱笆靠墙围矩形，垂直墙边 x。只标给定总长与 x，不标面积。"""
    f = Fig("236q3")
    f.line((45, 62), (315, 62), 4.2)
    for x in range(58, 316, 26):
        f.line((x, 62), (x - 11, 44), 1.7)
    f.text(180, 34, "墙", 17)
    f.rect(85, 62, 190, 150, 2.6, fill_op="0.07")
    f.text(62, 145, "x m", 16)
    f.text(298, 145, "x m", 16)
    f.text(180, 145, "菜园", 17)
    f.text(180, 246, "篱笆共 30 m", 17)
    return f.svg()


def f_241_q2():
    """y=k/x 与 y=x+1 交于 A(2,m)，求 m、k。A 只标给定形式。"""
    p = Plot("241q2", (-4.2, 4.2), (-4.4, 5.4))
    p.axes()
    p.func(lambda x: x + 1, -3.9, 3.9)
    p.func(lambda x: 6 / x, 1.15, 4.0)
    p.func(lambda x: 6 / x, -4.0, -1.43)
    p.dot((2, 3))
    p.text((2, 3), "A(2,m)", 52, 10, 16)
    p.text((-3.3, 4.6), "y=x+1", 18, 0, 16)
    p.text((-3.3, -3.6), "y=k/x", 18, 0, 16)
    return p.svg()


def f_233_q2():
    """y=ax²+2 过点 (2,10)，求 a。只标给定点，a 不标。"""
    p = Plot("233q2", (-3.2, 3.2), (-1.5, 12.5))
    p.axes()
    p.func(lambda x: 2 * x * x + 2, -2.25, 2.25)
    p.dot((2, 10))
    p.seg((2, 0), (2, 10), 1.8, dash=True)
    p.seg((0, 10), (2, 10), 1.8, dash=True)
    p.text((2, 10), "(2,10)", 34, -12, 16)
    p.text((-0.9, 8.2), "y=ax²+2", 0, 0, 17)
    return p.svg()


def f_256_q3():
    """弧长 4π、半径 6，求圆心角。角只标问号。"""
    f = Fig("256q3")
    c = (180, 202)
    r = 112
    p1 = (c[0] + r * math.cos(math.radians(-150)), c[1] + r * math.sin(math.radians(-150)))
    p2 = (c[0] + r * math.cos(math.radians(-30)), c[1] + r * math.sin(math.radians(-30)))
    f.line(c, p1, 2.6)
    f.line(c, p2, 2.6)
    f.arc(c, r, -150, -30, 3.2)
    f.arc(c, 34, -150, -30, 2.0)
    f.dot(c)
    f.text(180, 228, "O", 16)
    f.text(252, 192, "6", 16)
    f.text(180, 66, "弧长 4π", 17)
    f.text(180, 154, "?", 18)
    return f.svg()


def f_272_q5():
    """相似三角形面积 16 与 36、周长差 10，求大三角形周长。不标周长。"""
    f = Fig("272q5")
    f.poly([(52, 202), (132, 202), (97, 132)], 2.6, close=True, fill_op="0.07")
    f.poly([(192, 202), (312, 202), (244.5, 97)], 2.6, close=True, fill_op="0.07")
    f.text(92, 118, "16 cm²", 16)
    f.text(252, 82, "36 cm²", 16)
    f.text(92, 230, "△ABC", 16)
    f.text(252, 230, "△DEF", 16)
    f.text(180, 262, "周长相差 10 cm", 16)
    return f.svg()


def f_240_q4():
    """y=k/x 过 A(2,m)、B(-3,6)，求 m。m 数值不标。"""
    p = Plot("240q4", (-5.2, 5.2), (-10.8, 8.8))
    p.axes()
    p.func(lambda x: -18 / x, -5, -2.2)
    p.func(lambda x: -18 / x, 1.8, 5)
    p.dot((-3, 6))
    p.dot((2, -9))
    p.seg((2, 0), (2, -9), 1.8, dash=True)
    p.text((-3, 6), "B(-3,6)", -18, -16, 16)
    p.text((2, -9), "A(2,m)", 42, 6, 16)
    p.text((3.6, 3.4), "y=k/x", 0, 0, 17)
    return p.svg()


# --------------------------------------------------------------- 10 年级

def f_h037_q4():
    """y=√x，x=9 时函数值。只标给定 x=9，函数值不标。"""
    p = Plot("h037q4", (-1.2, 11.4), (-0.8, 4.4))
    p.axes(xticks=[(9, "9")])
    p.func(lambda x: math.sqrt(x), 0, 10.8)
    p.seg((9, 0), (9, 3), 1.8, dash=True)
    p.seg((0, 3), (9, 3), 1.8, dash=True)
    p.ring((9, 3))
    p.text((3.1, 2.45), "y=√x", 0, 0, 17)
    return p.svg()


def f_h077_q2():
    """正弦型函数最大值 5、最小值 -1，求平衡位置。不画中线。"""
    p = Plot("h077q2", (-0.5, 6.8), (-2.7, 6.9), ml=52)
    p.axes(yticks=[(5, "5"), (-1, "-1")], origin=False)
    p.seg((0, 5), (6.4, 5), 1.8, dash=True, op="0.55")
    p.seg((0, -1), (6.4, -1), 1.8, dash=True, op="0.55")
    p.func(lambda x: 2 + 3 * math.sin(x), 0, 6.4)
    p.text((5.55, 5), "最大值", 18, -12, 16)
    p.text((5.55, -1), "最小值", 18, 24, 16)
    return p.svg()


def f_h076_q2():
    """y=sin(ωx+φ)，ω=2，求最小正周期/π。周期段只标 T、无刻度。"""
    p = Plot("h076q2", (-0.4, 7.0), (-1.85, 1.85), ml=42)
    p.axes()
    p.func(lambda x: math.sin(2 * x), 0, 6.6)
    x1, x2 = math.pi / 4, 5 * math.pi / 4
    p.seg((x1, 1), (x1, -1.42), 1.7, dash=True, op="0.6")
    p.seg((x2, 1), (x2, -1.42), 1.7, dash=True, op="0.6")
    p.seg((x1, -1.42), (x2, -1.42), 2.2)
    p.line_px((p.X(x1), p.Y(-1.42) - 5), (p.X(x1), p.Y(-1.42) + 5), 2.0)
    p.line_px((p.X(x2), p.Y(-1.42) - 5), (p.X(x2), p.Y(-1.42) + 5), 2.0)
    p.text(((x1 + x2) / 2, -1.42), "T", 0, 24, 17)
    p.text((5.35, 1.35), "y=sin(ωx+φ)", 8, 0, 16)
    p.text((5.35, 0.72), "ω=2", 8, 0, 16)
    return p.svg()


# --------------------------------------------------------------- 11 年级

def f_h090_q2():
    """向量 (5,12) 的模。分量虚线标给定坐标，模不标数值。"""
    p = Plot("h090q2", (-1.1, 7.2), (-2.2, 14.6), ml=42)
    p.axes(xticks=[(5, "5")], yticks=[(12, "12")])
    p.seg((5, 0), (5, 12), 1.8, dash=True)
    p.seg((0, 12), (5, 12), 1.8, dash=True)
    p.seg((0, 0), (5, 12), 3.4, arrow=True)
    p.text((5, 12), "(5,12)", 34, -8, 16)
    return p.svg()


def f_h091_q1():
    """两边 2、3 夹角余弦 1/2，求第三边平方。第三边加粗不标。"""
    f = Fig("h091q1")
    c, b = (92, 212), (202, 212)
    a = (92 + 165 * math.cos(math.radians(-60)), 212 + 165 * math.sin(math.radians(-60)))
    f.poly([c, b, a], 2.6, close=True, fill_op="0.06")
    f.line(a, b, 3.8)
    f.arc(c, 36, -60, 0, 2.0)
    f.text(a[0], a[1] - 14, "A", 16)
    f.text(216, 218, "B", 16)
    f.text(76, 230, "C", 16)
    f.text(147, 238, "2", 16)
    f.text(104, 128, "3", 16)
    f.text(155, 264, "cos C=1/2", 16)
    return f.svg()


def f_h094_q1():
    """船先行 12 千米再垂直行 5 千米，求离出发点距离。斜边不标。"""
    f = Fig("h094q1")
    s, m, e = (118, 236), (118, 68), (188, 68)
    f.line(s, m, 2.8, arrow=True)
    f.line(m, e, 2.8, arrow=True)
    f.line(s, e, 3.6, dash=True)
    f.right_mark(m, s, e)
    f.dot(s)
    f.dot(e)
    f.text(88, 156, "12 千米", 16)
    f.text(153, 50, "5 千米", 16)
    f.text(118, 262, "出发点", 16)
    f.text(224, 74, "终点", 16, "start")
    return f.svg()


def f_h127_q3():
    """组距 10、频数 20、样本容量 100，求频率/组距。柱高不标数值。"""
    f = Fig("h127q3")
    f.line((72, 222), (322, 222), 2.0, arrow=True)
    f.line((72, 222), (72, 42), 2.0, arrow=True)
    f.rect(150, 92, 104, 130, 2.6, fill_op="0.12")
    f.text(202, 78, "频数 20", 16)
    f.text(202, 162, "某一组", 16)
    f.line((150, 238), (254, 238), 2.0)
    f.line((150, 232), (150, 244), 2.0)
    f.line((254, 232), (254, 244), 2.0)
    f.text(202, 264, "组距 10", 16)
    f.text(118, 34, "频率/组距", 16)
    f.text(272, 44, "样本容量 100", 16)
    return f.svg()


def f_h128_q1():
    """样本容量 40、某组频率 0.25，求频数。占比条只标给定频率。"""
    f = Fig("h128q1")
    f.rect(58, 104, 244, 58, 2.6)
    f.rect(58, 104, 61, 58, 2.6, fill_op="0.22")
    f.text(88, 140, "0.25", 16)
    f.text(88, 190, "该组", 16)
    f.text(210, 140, "其余", 16)
    f.line((58, 216), (302, 216), 2.0)
    f.line((58, 210), (58, 222), 2.0)
    f.line((302, 210), (302, 222), 2.0)
    f.text(180, 244, "样本容量 40", 17)
    f.text(180, 76, "频率", 16)
    return f.svg()


# --------------------------------------------------------------- 12 年级

def f_h163_q2():
    """平面 x+2y+2z-6=0，原点到平面距离。垂线段加粗不标数值。"""
    f = Fig("h163q2")
    o = (104, 216)
    plane = [(178, 84), (304, 122), (268, 222), (142, 184)]
    f.poly(plane, 2.6, close=True, fill_op="0.08")
    foot = (222, 152)
    f.line(o, foot, 3.6, dash=True)
    f.dot(o)
    f.dot(foot)
    f.line(o, (104, 150), 2.0, arrow=True)
    f.line(o, (168, 238), 2.0, arrow=True)
    f.line(o, (52, 248), 2.0, arrow=True)
    f.text(104, 140, "z", 16)
    f.text(178, 248, "y", 16)
    f.text(42, 262, "x", 16)
    f.text(84, 206, "原点 O", 16, "end")
    f.text(222, 58, "x+2y+2z-6=0", 16)
    return f.svg()


def f_h175_q4():
    """平行直线 5x+12y+1=0 与 5x+12y-25=0 的距离。垂线段不标数值。"""
    p = Plot("h175q4", (-4.2, 6.2), (-4.2, 4.4))
    p.axes()
    p.func(lambda x: (-5 * x - 1) / 12, -3.9, 5.9)
    p.func(lambda x: (-5 * x + 25) / 12, -3.9, 5.9)
    a, b = (1.0, -0.5), (1.0 + 10 / 13, -0.5 + 24 / 13)
    p.seg(a, b, 3.8)
    p.right_mark(a, (-3, 13 / 12), b)
    p.text((-2.6, -0.4), "5x+12y+1=0", 26, 30, 16)
    p.text((3.4, 2.6), "5x+12y-25=0", 20, -14, 16)
    return p.svg()


def f_h185_q3():
    """椭圆 a=13、b=5，求焦距 2c。焦距段加粗不标数值。"""
    p = Plot("h185q3", (-15.5, 15.5), (-7.6, 7.6), ml=34, mr=34)
    p.axes()
    pts = [(13 * math.cos(t), 5 * math.sin(t))
           for t in [2 * math.pi * i / 96 for i in range(97)]]
    p.curve(pts)
    p.seg((-12, 0), (12, 0), 3.8)
    p.dot((-12, 0))
    p.dot((12, 0))
    p.seg((0, -6.4), (13, -6.4), 2.0, dash=True)
    p.seg((14.2, 0), (14.2, 5), 2.0, dash=True)
    p.text((6.5, -6.4), "a=13", 0, 22, 16)
    p.text((14.2, 5), "b=5", -26, -18, 16)
    return p.svg()


def f_h191_q4():
    """渐近线 y=±2x、a=3，求 b。只标给定渐近线与 a，不画 b。"""
    p = Plot("h191q4", (-5.2, 5.2), (-7.4, 7.4), ml=40, mr=40)
    p.axes(origin=False)
    p.line_px((p.X(3), p.Y(0) - 4), (p.X(3), p.Y(0) + 4), 1.8)
    p.func(lambda x: 2 * x, -3.4, 3.4, dash=True, sw=2.0)
    p.func(lambda x: -2 * x, -3.4, 3.4, dash=True, sw=2.0)
    for sgn in (1, -1):
        pts = []
        for i in range(61):
            y = -6.8 + 13.6 * i / 60
            x = sgn * 3 * math.sqrt(1 + y * y / 36)
            pts.append((x, y))
        p.curve(pts)
    p.dot((3, 0))
    p.text((0, 0), "O", -30, 20, 16)
    p.text((3, 0), "a=3", 30, 28, 16)
    p.text((1.55, 5.6), "y=2x", 0, 0, 16)
    p.text((-1.55, 5.6), "y=-2x", 0, 0, 16)
    return p.svg()


def f_h193_q1():
    """抛物线 y²=8x 焦点横坐标。焦点只标 F、不标坐标。"""
    p = Plot("h193q1", (-1.6, 5.4), (-5.4, 5.4), ml=42)
    p.axes()
    pts = [(y * y / 8, y) for y in [-4.9 + 9.8 * i / 80 for i in range(81)]]
    p.curve(pts)
    p.dot((2, 0))
    p.text((2, 0), "F", 0, -16, 17)
    p.text((3.5, 3.9), "y²=8x", 16, 0, 17)
    return p.svg()


FIGURES = {
    "cnm_208_q4": f_208_q4,
    "cnm_204_q3": f_204_q3,
    "cnm_197_q5": f_197_q5,
    "cnm_234_q4": f_234_q4,
    "cnm_233_q3": f_233_q3,
    "cnm_236_q2": f_236_q2,
    "cnm_236_q3": f_236_q3,
    "cnm_241_q2": f_241_q2,
    "cnm_233_q2": f_233_q2,
    "cnm_256_q3": f_256_q3,
    "cnm_272_q5": f_272_q5,
    "cnm_240_q4": f_240_q4,
    "cnm_h037_q4": f_h037_q4,
    "cnm_h077_q2": f_h077_q2,
    "cnm_h076_q2": f_h076_q2,
    "cnm_h090_q2": f_h090_q2,
    "cnm_h091_q1": f_h091_q1,
    "cnm_h094_q1": f_h094_q1,
    "cnm_h127_q3": f_h127_q3,
    "cnm_h128_q1": f_h128_q1,
    "cnm_h163_q2": f_h163_q2,
    "cnm_h175_q4": f_h175_q4,
    "cnm_h185_q3": f_h185_q3,
    "cnm_h191_q4": f_h191_q4,
    "cnm_h193_q1": f_h193_q1,
}

# 预览用题干/答案（抄自 candidates.json，仅供预览核对，不进 SVG）
QUESTIONS = {
    "cnm_208_q4": ("直线 y=2x+1 与 y=-x+m 的交点的横坐标为 1，求 m 的值。", "4"),
    "cnm_204_q3": ("将直线 y=3x+2 向下平移 5 个单位，得到的直线解析式是（ ）"
                   " A. y=3x+7 B. y=3x-5 C. y=3x-3 D. y=-2x+2", "C"),
    "cnm_197_q5": ("一次函数 y=kx+b 的图象经过点 (1,3) 和 (3,7)，求它与 y 轴交点的纵坐标。", "1"),
    "cnm_234_q4": ("抛物线 y=x²-2x+m 与 x 轴的一个交点是 (3,0)，求 m 的值和另一个交点的横坐标。"
                   "（依次作答，用逗号隔开）", "-3，-1"),
    "cnm_233_q3": ("抛物线的顶点为 (-1,2)，且过点 (1,-6)，设其解析式为 y=ax²+bx+c，"
                   "依次写出 a，b，c（用逗号隔开）。", "-2，-4，0"),
    "cnm_236_q2": ("一个球从地面被抛出，t 秒时的高度 h=-5t²+20t（单位：m），"
                   "球能达到的最大高度是多少 m？", "20"),
    "cnm_236_q3": ("用 30 m 长的篱笆，一面靠墙（墙足够长）围成矩形菜园，设垂直于墙的边长为 x m，"
                   "求菜园面积的最大值。（单位：m²，可写成小数）", "112.5"),
    "cnm_241_q2": ("反比例函数 y=k/x 与一次函数 y=x+1 的图象交于点 A(2,m)，"
                   "依次求 m 与 k 的值（用逗号隔开）。", "3，6"),
    "cnm_233_q2": ("二次函数 y=ax²+2 的图象过点 (2,10)，求 a 的值。", "2"),
    "cnm_256_q3": ("一条弧的长为 4π，所在圆的半径为 6，求这条弧所对的圆心角的度数。", "120"),
    "cnm_272_q5": ("△ABC∽△DEF，面积分别为 16 cm² 和 36 cm²，且两个三角形的周长相差 10 cm，"
                   "求较大三角形 △DEF 的周长。（单位：cm）", "30"),
    "cnm_240_q4": ("反比例函数 y=k/x 的图象经过 A(2,m) 和 B(-3,6) 两点，求 m 的值。", "-9"),
    "cnm_h037_q4": ("y=√x，x=9 时函数值是多少？", "3"),
    "cnm_h077_q2": ("一个正弦型函数最大值是 5，最小值是 −1。平衡位置是多少？", "2"),
    "cnm_h076_q2": ("函数 y=sin(ωx+φ)（ω>0）中，ω=2 时，最小正周期除以 π 是多少？", "1"),
    "cnm_h090_q2": ("求向量 (5，12) 的模。", "13"),
    "cnm_h091_q1": ("两边为 2 和 3，夹角的余弦是 1/2。第三边的平方是多少？", "7"),
    "cnm_h094_q1": ("船从岸边垂直驶出 12 千米，再沿垂直方向驶 5 千米。"
                    "离出发点的直线距离是多少千米？", "13"),
    "cnm_h127_q3": ("组距为 10，某一组频数为 20，样本容量为 100。"
                    "这一组的频率除以组距，结果用分数表示。", "1/50"),
    "cnm_h128_q1": ("样本容量 40，某组频率 0.25。这一组的频数是多少？", "10"),
    "cnm_h163_q2": ("平面 x+2y+2z−6=0，原点到平面的距离是多少？", "2"),
    "cnm_h175_q4": ("平行直线 5x+12y+1=0 与 5x+12y−25=0 的距离是多少？", "2"),
    "cnm_h185_q3": ("椭圆 a=13，b=5。焦距 2c 是多少？", "24"),
    "cnm_h191_q4": ("渐近线为 y=±2x 的双曲线若 a=3，则 b 是多少？", "6"),
    "cnm_h193_q1": ("抛物线 y²=8x。焦点的横坐标是多少？", "2"),
}

BANNED_TEXT = ["答案", "结论", "最大值是", "平衡位置", "焦距", "半径是", "周长是"]


def _text_width(s, fs):
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E7F:
            w += fs
        elif ch == " ":
            w += fs * 0.35
        else:
            w += fs * 0.58
    return w


def check(svg, qid):
    errs = []
    probe = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
    if re.search(r"https?://", probe, re.I):
        errs.append("外网引用")
    root = ET.fromstring(svg)  # 合法 XML 校验（解析失败即抛错）
    if root.tag.split("}")[-1] != "svg":
        errs.append("根节点非 svg")
    vb_raw = (root.attrib.get("viewBox") or "").strip()
    if not vb_raw:
        errs.append("缺 viewBox")
        vb = [0, 0, 0, 0]
    else:
        vb = [float(v) for v in vb_raw.split()]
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
    if any(not i.startswith("b5b_") for i in ids):
        errs.append("marker id 缺 b5b_ 前缀: %s" % ids)
    texts = []
    for m in re.finditer(
            r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*font-size="([\d.]+)" '
            r'text-anchor="(\w+)">([^<]+)</text>', svg):
        x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
        anchor, s = m.group(4), m.group(5)
        texts.append(s)
        if not (16 <= fs <= 18):
            errs.append("字号超出 16-18: %s (%s)" % (fs, s))
        w = _text_width(s, fs)
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        x1 = x0 + w
        if x0 < vb[0] - 1 or x1 > vb[0] + vb[2] + 1 or y - fs < vb[1] - 1 or y > vb[1] + vb[3] + 1:
            errs.append("文本疑似越界 %r x=[%.0f,%.0f] y=%.0f viewBox=%s" % (s, x0, x1, y, vb))
        for word in BANNED_TEXT:
            if word in s:
                errs.append("图内出现待求量/结论词 %s（文本 %s）" % (word, s))
    if errs:
        raise SystemExit("%s 检查失败: %s" % (qid, "; ".join(errs)))
    return texts


def build_all():
    out, all_ids = {}, []
    for qid in FIGURES:
        svg = FIGURES[qid]()
        check(svg, qid)
        all_ids += re.findall(r'id="([^"]+)"', svg)
        out[qid] = svg
    if len(all_ids) != len(set(all_ids)):
        raise SystemExit("跨图 marker id 不唯一: %s" % all_ids)
    assert len(out) == 25, len(out)
    assert set(QUESTIONS) == set(FIGURES), "QUESTIONS 与 FIGURES 不一致"
    return out


def write_preview(path, out):
    cards = []
    for qid in FIGURES:
        prompt, answer = QUESTIONS[qid]
        cards.append(
            '<section style="border:1px solid #999;border-radius:10px;'
            'padding:14px;margin:14px 0;color:#222;background:#fff">'
            "<h3>%s</h3><p>%s</p><p>答案：%s</p>"
            '<div style="width:360px;max-width:100%%;color:#222">%s</div></section>'
            % (html.escape(qid), html.escape(prompt), html.escape(answer), out[qid]))
    doc = ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
           "<title>补图批次5组B预览（25题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次5组B预览（25题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b5b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
