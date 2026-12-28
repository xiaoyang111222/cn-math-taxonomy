#!/usr/bin/env python3
"""P1补图批次3组B（22题）：高中数学函数/三角/导数图象、直线圆/圆锥曲线、统计。

2026-12-28 按 agy-review 组B意见修复：cnm_h036_q4、cnm_h181_q3、
cnm_h226_q4 为概念转化选择题，画出具体形态即泄答案，撤图（不在
FIGURES 内）；cnm_h165_q4 只画坐标系与 120° 角弧，不画直线走势；
cnm_h049_q4 只描给定两点不连曲线；cnm_h215_q4 去掉连线 AB；
cnm_h069_q4 去掉渐近虚线。

原创自绘内联 SVG，只产出同目录 figures.json，不改题库、不部署。
风格同 Mac 公开仓 scripts/fig_draw.py + phy_fig_lib.py（已复制核对至 work/，
md5 一致）：只用 currentColor、viewBox、无外网引用、无 script/image/
foreignObject/use；marker id 带 b3b_ 前缀且逐题唯一。
红线：只画题干给定对象与给定数值，不标注待求量/答案——求渐近线斜率只画
双曲线不画渐近线、求对称轴不画 y=x、求截距切线段不延伸到 y 轴、求弦长
不标交点纵坐标、方差变化只画一条正态曲线不画胖瘦对比，余类推（见
选题清单.md 逐题说明）。曲线按真实函数方程采样落点。
运行：python3 gen.py
"""
import json
import math
import os
import re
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
    """数据坐标 -> SVG 坐标的坐标系画布。"""

    def __init__(self, key, xr, yr, w=360, h=260, ml=38, mr=22, mt=20, mb=34):
        self.key = key
        self.xr, self.yr = xr, yr
        self.w, self.h = w, h
        self.ml, self.mr, self.mt, self.mb = ml, mr, mt, mb
        self.b = []
        self.mid = "b3b_" + key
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

    # ---- 基础图元（像素坐标入参处以 _px 后缀区分）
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
        """数据坐标圆（要求 x/y 单位像素长相等时才是正圆，调用处保证）。"""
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

    def ring_px(self, x, y, r, sw=2.2):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" stroke-width="%s"/>'
                      % (n(x), n(y), n(r), n(sw)))

    def text_px(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def text(self, p, s, dx=0, dy=0, size=15, anchor="middle"):
        x, y = self.P(p)
        self.text_px(x + dx, y + dy, s, size, anchor)

    def rect_px(self, x, y, w, h, fill_op=0.13, sw=2.2):
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                      % (n(x), n(y), n(w), n(h), fill_op))
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="currentColor" stroke-width="%s"/>'
                      % (n(x), n(y), n(w), n(h), n(sw)))

    def axes(self, xticks=(), yticks=(), xlabel="x", ylabel="y", origin=True, yaxis=True,
             origin_dx=-11, origin_dy=17):
        """坐标轴：x 轴在 y=0（不在范围内则贴下边），y 轴在 x=0（不在范围内贴左边）。"""
        y0 = 0.0 if self.yr[0] <= 0 <= self.yr[1] else self.yr[0]
        x0 = 0.0 if self.xr[0] <= 0 <= self.xr[1] else self.xr[0]
        self.line_px((self.ml - 6, self.Y(y0)), (self.w - self.mr + 8, self.Y(y0)), 2.0, arrow=True)
        if yaxis:
            self.line_px((self.X(x0), self.h - self.mb + 6), (self.X(x0), self.mt - 8), 2.0, arrow=True)
        if xlabel:
            self.text_px(self.w - self.mr + 6, self.Y(y0) + 20, xlabel, 15, "end")
        if ylabel:
            # 基线至少 20px，保证字顶距画布上边有足够留白（审查 P2）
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
        """直角标记（像素空间）。v 顶点，p/q 两边方向上的点（数据坐标）。"""
        vx, vy = self.P(v)
        def u(pt):
            px, py = self.P(pt)
            dx, dy = px - vx, py - vy
            L = math.hypot(dx, dy) or 1.0
            return dx / L, dy / L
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


def hyperbola(p, a, b_, tmax=1.15, sw=2.6):
    for sgn in (1, -1):
        pts = [(sgn * a * math.cosh(t), b_ * math.sinh(t))
               for t in [-tmax + 2 * tmax * i / 60 for i in range(61)]]
        p.curve(pts, sw)


def parabola_x(p, c, ymax, sw=2.6):
    """y^2 = c*x（c>0，开口向右），按 y 采样。"""
    pts = [(y * y / c, y) for y in [-ymax + 2 * ymax * i / 80 for i in range(81)]]
    p.curve(pts, sw)



# ---------------------------------------------------------------- 函数/三角/导数

def f_h048_q4():
    # y=2^x 与 y=log2x，只画两条曲线，不画对称轴 y=x。
    # 等比例正方形画布（sx==sy），肉眼关于 y=x 对称不失真（审查 P1）。
    p = Plot("h048q4", (-2.4, 4.2), (-2.4, 4.2), w=320, h=320,
             ml=34, mr=34, mt=34, mb=34)
    p.axes(xticks=[(1, "1")])
    p.seg((-0.12, 1), (0.12, 1), 1.8)
    p.text((0, 1), "1", -26, -12, 14)
    p.func(lambda x: 2 ** x, -2.1, 2.05)
    p.func(lambda x: math.log2(x), 0.24, 3.9)
    p.dot((0, 1), 3.2)
    p.dot((1, 0), 3.2)
    p.text((-1.2, 3.4), "y=2ˣ", 0, 0, 16)
    p.text((3.2, 2.3), "y=log₂x", 0, 0, 16)
    return p.svg()


def f_h049_q4():
    # 只描给定两点 (1,-3)、(3,5) 及到 x 轴的虚引线，不连曲线，
    # 不画穿轴过程（审查 P0 错轴越界 + P1 边界提示）。
    # xr 含原点，y 轴落在 x=0；两点与标签均在画框内留白。
    p = Plot("h049q4", (-0.4, 3.8), (-4.6, 6.2), mt=24)
    p.axes()
    p.seg((1, -0.35), (1, 0.35), 1.8)
    p.seg((3, -0.35), (3, 0.35), 1.8)
    p.text((1, 0), "1", -15, 20, 14)
    p.text((3, 0), "3", -15, 20, 14)
    p.seg((1, 0), (1, -3), 1.5, dash=True)
    p.seg((3, 0), (3, 5), 1.5, dash=True)
    p.dot((1, -3))
    p.dot((3, 5))
    p.text((1, -3), "f(1)=−3", 52, 5, 15)
    p.text((3, 5), "f(3)=5", -52, 5, 15)
    return p.svg()


def f_h034_q1():
    # f(x)=x^2 只画区间 [-1,2] 一段，端点横坐标给定、不标纵坐标/最大值
    p = Plot("h034q1", (-1.9, 2.9), (-0.7, 4.9))
    p.axes(xticks=[(-1, "−1"), (2, "2")])
    p.seg((-1, 0), (-1, 1), 1.6, dash=True)
    p.seg((2, 0), (2, 4), 1.6, dash=True)
    p.func(lambda x: x * x, -1, 2)
    p.dot((-1, 1))
    p.dot((2, 4))
    p.text((0.85, 2.7), "f(x)=x²", 0, 0, 16)
    return p.svg()


def f_h060_q4():
    # 单位圆上一点 P 及到两轴的投影（同等样式），不标 sin/cos
    p = Plot("h060q4", (-1.45, 1.45), (-1.45, 1.45), w=320, h=320, ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 1)
    ang = math.radians(50)
    P = (math.cos(ang), math.sin(ang))
    p.seg((0, 0), P, 2.2)
    p.seg(P, (P[0], 0), 1.6, dash=True)
    p.seg(P, (0, P[1]), 1.6, dash=True)
    p.dot(P)
    p.text(P, "P", 14, -10, 17)
    return p.svg()


def f_h061_q4():
    # 第二象限内单位圆上一点及投影，不标正负号
    p = Plot("h061q4", (-1.45, 1.45), (-1.45, 1.45), w=320, h=320, ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 1)
    ang = math.radians(130)
    P = (math.cos(ang), math.sin(ang))
    p.seg((0, 0), P, 2.2)
    p.seg(P, (P[0], 0), 1.6, dash=True)
    p.seg(P, (0, P[1]), 1.6, dash=True)
    p.dot(P)
    p.text(P, "P", -15, -10, 17)
    return p.svg()



def f_h069_q4():
    # y=tan x（x 以度计）：只画两支曲线并在 x 轴标 90°，
    # 不画 x=90° 渐近虚线、不写"无定义"（审查 P1 边界）。
    p = Plot("h069q4", (-105, 195), (-3.4, 3.4))
    p.axes(xticks=[(90, "90°")], origin_dx=-14, origin_dy=34)
    p.func(lambda d: math.tan(math.radians(d)), -68, 68)
    p.func(lambda d: math.tan(math.radians(d)), 112, 188)
    p.text((-52, 1.15), "y=tan x", -14, -8, 16)
    return p.svg()


def f_h215_q4():
    # 曲线上两点 A、B（横坐标 a、b），不画连线 AB，
    # 不标注"割线/切线"名称（审查 P1：唯一实直线即泄答案）。
    p = Plot("h215q4", (-0.6, 4.2), (-0.7, 5.2))
    p.axes()
    p.func(lambda x: 0.32 * x * x + 0.25, 0.1, 3.9)
    A = (0.8, 0.32 * 0.64 + 0.25)
    B = (3.3, 0.32 * 10.89 + 0.25)
    p.seg((A[0], 0), A, 1.5, dash=True)
    p.seg((B[0], 0), B, 1.5, dash=True)
    p.dot(A)
    p.dot(B)
    p.text(A, "A", -16, -12, 16)
    p.text(B, "B", -20, -14, 16)
    p.text((A[0], 0), "a", 0, 20, 15)
    p.text((B[0], 0), "b", 0, 20, 15)
    p.text((2.05, 0.72), "y=f(x)", 0, 8, 15)
    return p.svg()

def f_h219_q3():
    # 通用曲线（f' 给定、不虚构原函数）在 x=-1 处的切线段，不标斜率值
    p = Plot("h219q3", (-2.6, 1.8), (-0.8, 4.6))
    p.axes(xticks=[(-1, "−1")])
    p.func(lambda x: x * x + 1, -1.85, 1.55)
    T = (-1, 2)
    p.seg((-1, 0), T, 1.5, dash=True)
    # 切线斜率按数据坐标 -2 取短段，不延伸读数
    p.seg((-1.55, 3.1), (-0.45, 0.9), 2.2)
    p.dot(T)
    p.text((-1.55, 3.1), "切线", -26, -10, 15)
    p.text((1.35, 0.9), "y=f(x)", 0, 0, 15)
    return p.svg()


def f_h220_q1():
    # y=x^2 与点 (1,1) 处切线短段，不延伸到 y 轴、不标截距
    p = Plot("h220q1", (-1.7, 2.1), (-0.7, 3.6))
    p.axes(xticks=[(1, "1")], yticks=[(1, "1")])
    p.func(lambda x: x * x, -1.55, 1.85)
    p.seg((0.55, 0.1), (1.65, 2.3), 2.2)
    p.dot((1, 1))
    p.text((1, 1), "(1,1)", 34, 20, 15)
    p.text((-1.32, 0.95), "y=x²", -14, 4, 16)
    p.text((1.65, 2.3), "切线", 32, 24, 15)
    return p.svg()



# ---------------------------------------------------------------- 直线与圆

def f_h165_q4():
    # 只画坐标系与自 +x 轴逆时针转到 120° 的角弧示意，
    # 不画直线本身、不写升降结论（审查 P0：画出下降直线即答案）。
    p = Plot("h165q4", (-3.4, 3.4), (-3.0, 3.0), w=340, h=300,
             ml=36, mr=36, mt=32, mb=32)
    p.axes()
    cx, cy = p.P((0, 0))
    r = 52
    pts = [(cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
           for a in range(0, 121, 4)]
    p.poly_px(pts, 1.8)
    # 弧端径向小刻度（仅标角的终边方向，不延伸成直线）
    a120 = math.radians(120)
    p.line_px((cx + (r - 7) * math.cos(a120), cy - (r - 7) * math.sin(a120)),
              (cx + (r + 7) * math.cos(a120), cy - (r + 7) * math.sin(a120)), 1.8)
    am = math.radians(60)
    p.text_px(cx + 76 * math.cos(am), cy - 76 * math.sin(am) + 5, "120°", 15)
    return p.svg()

def f_h174_q1():
    # 原点、给定直线及垂线段（不标距离值、不标截距刻度）
    p = Plot("h174q1", (-1.6, 4.6), (-1.4, 3.6), h=300, mt=24)  # sx==sy，垂线呈真直角
    p.axes()
    # 3x+4y-10=0：取两端点 (-1, 3.25) 与 (4.2, -0.65)
    p.seg((-1, 3.25), (4.2, -0.65), 2.6)
    foot = (1.2, 1.6)
    p.seg((0, 0), foot, 1.8, dash=True)
    p.right_mark(foot, (0, 0), (4.2, -0.65))
    p.dot((0, 0))
    p.dot(foot, 3.2)
    p.text((3.1, 1.15), "3x+4y−10=0", 20, -18, 15)
    return p.svg()


def f_h180_q1():
    # 圆 x^2+y^2=25 与直线 x=3，弦段加粗，不标交点纵坐标/弦长
    p = Plot("h180q1", (-6.3, 6.3), (-6.3, 6.3), w=320, h=320, ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 5)
    p.seg((3, -5.9), (3, 5.9), 1.8)
    p.seg((3, -4), (3, 4), 3.4)
    p.dot((3, 4), 3.2)
    p.dot((3, -4), 3.2)
    p.text((3, 5.9), "x=3", 22, -2, 15)
    return p.svg()


def f_h182_q1():
    # 喷灌圆（半径 10）与管道直线 x=6，不画距离段、不标距离
    p = Plot("h182q1", (-12.4, 12.4), (-12.4, 12.4), w=320, h=320, ml=34, mr=34, mt=34, mb=34)
    p.axes()
    p.circ_data((0, 0), 10, fill_op=0.07)
    p.seg((6, -11.6), (6, 11.6), 2.4)
    p.text((6, 11.6), "管道 x=6", 48, -2, 15)
    p.text((-5.0, 4.5), "喷灌区", 0, 0, 15)
    return p.svg()



# ---------------------------------------------------------------- 圆锥曲线
def f_h183_q1():
    # 椭圆、两焦点与动点 P 及两条焦半径，不标注距离关系
    p = Plot("h183q1", (-6.2, 6.2), (-4.1, 4.1), w=360, h=260, ml=34, mr=34, mt=26, mb=32)
    p.axes()
    p.ellipse_data((0, 0), 5, 3)
    P = (5 * math.cos(math.radians(50)), 3 * math.sin(math.radians(50)))
    p.seg(P, (-4, 0), 1.8)
    p.seg(P, (4, 0), 1.8)
    p.dot((-4, 0), 3.2)
    p.dot((4, 0), 3.2)
    p.dot(P)
    p.text((-4, 0), "F₁", 0, 24, 16)
    p.text((4, 0), "F₂", 0, 24, 16)
    p.text(P, "P", 15, -10, 16)
    return p.svg()


def f_h186_q1():
    # 椭圆 x^2/25+y^2/9=1，长轴段加粗高亮示意，不标端点坐标/轴长
    p = Plot("h186q1", (-6.4, 6.4), (-4.3, 4.3), w=360, h=260, ml=34, mr=34, mt=32, mb=32)
    p.axes()
    p.ellipse_data((0, 0), 5, 3)
    p.seg((-5, 0), (5, 0), 3.8)
    p.dot((-5, 0), 3.2)
    p.dot((5, 0), 3.2)
    p.text((0, 3), "x²/25+y²/9=1", 64, -14, 15)
    return p.svg()



def f_h188_q1():
    # 双曲线两支、两焦点与右支上一点 P 及焦半径，不标注距离关系。
    # a=2.2、b=2.6 使焦点与顶点拉开，F 标签不压双曲线（审查 P1）。
    p = Plot("h188q1", (-6.4, 6.4), (-4.3, 4.3), w=360, h=260, ml=34, mr=34, mt=26, mb=32)
    p.axes()
    hyperbola(p, 2.2, 2.6, tmax=1.1)
    c = math.sqrt(2.2 ** 2 + 2.6 ** 2)
    t = 0.55
    P = (2.2 * math.cosh(t), 2.6 * math.sinh(t))
    p.seg(P, (-c, 0), 1.7)
    p.seg(P, (c, 0), 1.7)
    p.dot((-c, 0), 3.2)
    p.dot((c, 0), 3.2)
    p.dot(P)
    p.text((-c, 0), "F₁", 0, 24, 16)
    p.text((c, 0), "F₂", 0, 24, 16)
    p.text(P, "P", 26, 20, 16)
    return p.svg()


def f_h191_q1():
    # 双曲线 x^2/9-y^2/16=1 本身，不画渐近线、不标 b。
    # −3/3 标在顶点内侧上方，避开双曲线两支（审查 P1）。
    p = Plot("h191q1", (-7.2, 7.2), (-6.6, 6.6), w=340, h=300, ml=36, mr=36, mt=30, mb=34)
    p.axes()
    hyperbola(p, 3, 4, tmax=1.08)
    p.seg((-3, -0.35), (-3, 0.35), 1.8)
    p.seg((3, -0.35), (3, 0.35), 1.8)
    p.dot((-3, 0), 3.2)
    p.dot((3, 0), 3.2)
    p.text((-3, 0), "−3", 20, -14, 14)
    p.text((3, 0), "3", -20, -14, 14)
    p.text((0, 6.15), "x²/9−y²/16=1", 14, 2, 14, anchor="start")
    return p.svg()

def f_h194_q1():
    # 抛物线 y^2=8x 本身，不画准线/焦点、不标刻度
    p = Plot("h194q1", (-1.8, 5.8), (-7.2, 7.2), w=340, h=300, ml=38, mr=26, mt=28, mb=34)
    p.axes()
    parabola_x(p, 8, 6.4)
    p.text((3.1, 5.35), "y²=8x", 10, -12, 16)
    return p.svg()


def f_h195_q2():
    # 抛物线 y^2=16x、焦点 F、准线与曲线上一点 P，
    # 不画两条距离段、不标焦点/准线坐标与给定距离 9
    p = Plot("h195q2", (-6.2, 7.0), (-10.5, 10.5), w=360, h=280, ml=36, mr=28, mt=28, mb=34)
    p.axes()
    p.seg((-4, -9.6), (-4, 9.6), 1.8, dash=True)
    parabola_x(p, 16, 9.8)
    P = (2.25, 6.0)
    p.dot((4, 0), 3.4)
    p.dot(P)
    p.text((4, 0), "F", 4, 24, 16)
    p.text(P, "P", -18, -8, 16)
    p.text((-4, 9.6), "准线", 0, -10, 15)
    p.text((5.0, -5.5), "y²=16x", 10, 0, 15)
    return p.svg()


# ---------------------------------------------------------------- 统计

def f_h128_q4():
    # 等组距频率直方图（通用数据），矩形无缝紧贴，不标频率数值与结论。
    p = Plot("h128q4", (0, 5), (0, 0.16), w=360, h=260, ml=64, mr=24, mt=24, mb=40)
    heights = [0.05, 0.09, 0.13, 0.08, 0.04]
    for i, hv in enumerate(heights):
        x0 = p.X(i)
        x1 = p.X(i + 1)
        p.rect_px(x0, p.Y(hv), x1 - x0, p.Y(0) - p.Y(hv))
    p.axes(xlabel="分组", ylabel="", origin=False)
    p.text_px(p.ml + 10, 20, "频率/组距", 14, "start")
    return p.svg()

def f_h259_q3():
    # 只画一条正态曲线（均值 μ 处虚线），不画方差胖瘦对比
    p = Plot("h259q3", (-3.8, 3.8), (-0.05, 0.48), w=360, h=240, ml=38, mr=24, mt=24, mb=38)
    p.axes(xlabel="x", ylabel="", origin=False, yaxis=False)
    p.seg((0, 0), (0, 0.42), 1.6, dash=True)
    p.func(lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi), -3.6, 3.6)
    p.text((0, 0), "μ", 13, 20, 16)
    return p.svg()


def f_h261_q1():
    # 左下到右上的散点（题干给定形态），不画趋势线、不写相关名称
    p = Plot("h261q1", (0, 10), (0, 10), w=340, h=280, ml=40, mr=26, mt=24, mb=38)
    p.axes(origin=False)
    pts = [(1.0, 1.8), (1.8, 1.2), (2.4, 2.9), (3.2, 2.6), (3.9, 4.2),
           (4.6, 3.7), (5.3, 5.4), (6.0, 5.0), (6.7, 6.6), (7.4, 6.1),
           (8.1, 7.8), (8.8, 8.4)]
    for pt in pts:
        p.dot(pt, 4.0)
    return p.svg()


FIGURES = {
    "cnm_h034_q1": f_h034_q1,
    "cnm_h048_q4": f_h048_q4,
    "cnm_h049_q4": f_h049_q4,
    "cnm_h060_q4": f_h060_q4,
    "cnm_h061_q4": f_h061_q4,
    "cnm_h128_q4": f_h128_q4,
    "cnm_h165_q4": f_h165_q4,
    "cnm_h174_q1": f_h174_q1,
    "cnm_h180_q1": f_h180_q1,
    "cnm_h182_q1": f_h182_q1,
    "cnm_h183_q1": f_h183_q1,
    "cnm_h186_q1": f_h186_q1,
    "cnm_h188_q1": f_h188_q1,
    "cnm_h191_q1": f_h191_q1,
    "cnm_h194_q1": f_h194_q1,
    "cnm_h195_q2": f_h195_q2,
    "cnm_h215_q4": f_h215_q4,
    "cnm_h219_q3": f_h219_q3,
    "cnm_h220_q1": f_h220_q1,
    "cnm_h259_q3": f_h259_q3,
    "cnm_h261_q1": f_h261_q1,
}

# 图内严禁出现的答案/结论词（逐题红线的人工清单，脚本兜底扫描）
BANNED_TEXT = ["正相关", "负相关", "外离", "相切", "相交", "相离", "极大", "极小",
               "割线", "渐近线", "非奇非偶", "偶函数", "奇函数",
               "下降", "上升", "更平坦", "更瘦", "没有定义", "纵坐标", "横坐标"]


def check(svg, qid):
    errs = []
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
            if k.split("}")[-1].lower() in ("href", "src") and v and not v.startswith("#"):
                errs.append("外部引用 " + v)
            if re.search(r"url\(\s*(?!#)", str(v), re.I):
                errs.append("非页内 url()")
    ids = re.findall(r'id="([^"]+)"', svg)
    if len(ids) != len(set(ids)):
        errs.append("marker id 重复")
    if any(not i.startswith("b3b_") for i in ids):
        errs.append("marker id 缺 b3b_ 前缀: %s" % ids)
    texts = re.findall(r">([^<]+)</text>", svg)
    for t in texts:
        if t.strip() == "y=x":
            errs.append("图内出现答案词 y=x")
        for w in BANNED_TEXT:
            if w in t:
                errs.append("图内出现答案词 %s（文本 %s）" % (w, t))
    # 文本坐标越界粗检
    vb = [float(v) for v in root.attrib["viewBox"].split()]
    for m in re.finditer(r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*font-size="([\d.]+)"', svg):
        x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if not (-2 <= x <= vb[2] + 2 and fs * 0.6 <= y <= vb[3] + 2):
            errs.append("文本疑似越界 x=%s y=%s" % (x, y))
    if errs:
        raise SystemExit("%s 检查失败: %s" % (qid, "; ".join(errs)))
    return texts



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
    assert len(out) == 21, len(out)
    apply_to_questions(out)


if __name__ == "__main__":
    main()
