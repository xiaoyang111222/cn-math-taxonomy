#!/usr/bin/env python3
"""P1补图批次6组B（25题）：数学。

预审与替换（原B组 -> 替换题，均为候选池同科目 math、无图题，
且不与 A/C/D 组 ID 重复）：
- cnm_065_q1 -> cnm_115_q3：垂线段最短概念判别，画出斜线段即见长短，图即答案。
- cnm_112_q5 -> cnm_185_q2：钝角三角形高交点位置，画高即得选项，图即答案。
- cnm_190_q2 -> cnm_188_q3：菱形判定条件判别，通用平行四边形图为装饰图。
- cnm_254_q4 -> cnm_208_q3：圆周角90°判直径，准确作图必然画出直径，图即答案。
- cnm_h107_q2 -> cnm_228_q3：已知共同半径3又问半径，纯读数，硬塞装饰图。
- cnm_h152_q2 -> cnm_255_q2：与保留的 h152_q1 同型空间向量坐标题，重复。
- cnm_h168_q2 -> cnm_256_q4：垂直斜率概念题，画出垂线可直接读斜率关系。
- cnm_h186_q4 -> cnm_273_q2：焦点在x轴问长轴位置，画横椭圆即答案。
- cnm_p234_q3 -> cnm_062_q3：平行线间垂线段长度，画等长垂线段即答案。
- cnm_111_q4 -> cnm_068_q3：等腰边长4/9多情形，单图定死一种情形。
- cnm_135_q2 -> cnm_267_q5：与保留的 132_q2 同型轴对称距离题，重复。
- cnm_137_q5 -> cnm_241_q1：等腰边长4/8多情形，单图定死一种情形。
保留13题：184_q3、276_q4、h152_q1、h151_q5、055_q1、055_q4、
072_q4、073_q5、132_q2、202_q2、245_q3、250_q3、253_q2。

防泄漏：只画题干构型与题干给定数值；待求量只标字母/问号，
不标答案数值与结论。坐标图不标待求截距/交点坐标刻度；
平移题不画未知点 B 的位置；多解题（228_q3）只画通用矩形不标边长解。

风格：只用 currentColor、字号16-18、viewBox留白、无外链、
无 script/image/foreignObject/use；marker id 带 b6b_ 前缀且跨图唯一。

运行：
    python3 fig_batch6_b.py                 # 干跑校验
    python3 fig_batch6_b.py --preview preview_b.html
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
        self.mid = "b6b_" + key
        self._marker_used = False
        self._defs = (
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
            self._marker_used = True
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

    def grid(self):
        x = math.ceil(self.xr[0])
        while x <= self.xr[1]:
            if x != 0:
                self.seg((x, self.yr[0]), (x, self.yr[1]), 1.0, dash=True, op="0.28")
            x += 1
        y = math.ceil(self.yr[0])
        while y <= self.yr[1]:
            if y != 0:
                self.seg((self.xr[0], y), (self.xr[1], y), 1.0, dash=True, op="0.28")
            y += 1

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

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                'viewBox="0 0 %s %s">%s%s</svg>' % (
                    n(self.w), n(self.h),
                    self._defs if self._marker_used else "", "".join(self.b)))


class Fig:
    """像素坐标画布（几何示意图用）。"""

    def __init__(self, key, w=360, h=280):
        self.w, self.h = w, h
        self.b = []
        self.mid = "b6b_" + key
        self._marker_used = False
        self._defs = (
            '<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" '
            'refY="3.2" orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" '
            'fill="currentColor"/></marker></defs>' % self.mid)

    def line(self, a, b, sw=2.4, dash=False, arrow=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            self._marker_used = True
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

    def chevron(self, c):
        """水平线段上的平行标记。"""
        self.line((c[0] - 7, c[1] - 7), (c[0] + 3, c[1]), 2.0)
        self.line((c[0] - 7, c[1] + 7), (c[0] + 3, c[1]), 2.0)

    def tick(self, c, dx, dy):
        self.line((c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy), 2.0)

    def double_tick(self, c, dx, dy, ox, oy):
        """双短线等长标记：两道 tick 沿线段方向错开 (ox, oy)。"""
        self.tick((c[0] - ox, c[1] - oy), dx, dy)
        self.tick((c[0] + ox, c[1] + oy), dx, dy)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                'viewBox="0 0 %s %s">%s%s</svg>' % (
                    n(self.w), n(self.h),
                    self._defs if self._marker_used else "", "".join(self.b)))


# ---------------------------------------------------------------- 替换题/保留题

def f_115_q3():
    """内角比2:3:4，最大内角。三角按40°/60°/80°构型，角只标2x/3x/4x。"""
    f = Fig("115q3")
    a, b, c = (147.5, 55.7), (241, 217.8), (118.9, 217.8)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.text(147, 40, "A", 16)
    f.text(258, 238, "B", 16)
    f.text(102, 238, "C", 16)
    f.text(156, 114, "2x", 16)
    f.text(210, 196, "3x", 16)
    f.text(142, 198, "4x", 16)
    f.text(272, 72, "2 : 3 : 4", 17)
    f.text(180, 264, "最大内角 = ?", 17)
    return f.svg()


def f_185_q2():
    """中位线DE=7求BC。D、E中点等分标记，BC只标问号。"""
    f = Fig("185q2")
    a, b, c = (180, 60), (70, 220), (300, 220)
    d, e = (125, 140), (240, 140)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.line(d, e, 3.4)
    f.tick((152, 100), 6, 4)
    f.tick((97, 180), 6, 4)
    f.double_tick((210, 100), 6, -4, 3, 4)
    f.double_tick((270, 180), 6, -4, 3, 4)
    f.dot(d)
    f.dot(e)
    f.text(180, 42, "A", 16)
    f.text(54, 240, "B", 16)
    f.text(316, 240, "C", 16)
    f.text(106, 134, "D", 16)
    f.text(260, 134, "E", 16)
    f.text(182, 166, "DE = 7", 17)
    f.text(185, 252, "BC = ?", 17)
    return f.svg()


def f_184_q3():
    """AB∥CD，AB=2x+1，CD=3x-4。只标给定表达式，x不标数值。"""
    f = Fig("184q3")
    a, b, c, d = (90, 85), (245, 85), (295, 205), (55, 205)
    f.poly([a, b, c, d], 2.6, close=True, fill_op="0.06")
    f.chevron((167, 85))
    f.chevron((175, 205))
    f.text(74, 78, "A", 16)
    f.text(260, 78, "B", 16)
    f.text(312, 222, "C", 16)
    f.text(38, 222, "D", 16)
    f.text(167, 60, "2x+1", 17)
    f.text(175, 236, "3x−4", 17)
    f.text(180, 150, "AB ∥ CD", 17)
    f.text(180, 264, "x = ?", 17)
    return f.svg()


def f_188_q3():
    """▱ABCD对角线AC=BD=10、AB=6求BC。近矩形构型，BC只标问号。"""
    f = Fig("188q3")
    a, b, c, d = (114, 52), (246, 52), (238, 228), (106, 228)
    f.poly([a, b, c, d], 2.6, close=True, fill_op="0.06")
    f.line(a, c, 2.0, dash=True)
    f.line(b, d, 2.0, dash=True)
    f.text(96, 46, "A", 16)
    f.text(262, 46, "B", 16)
    f.text(252, 246, "C", 16)
    f.text(92, 246, "D", 16)
    f.text(180, 34, "AB = 6", 17)
    f.text(288, 148, "BC = ?", 16)
    f.text(180, 262, "AC = BD = 10", 17)
    return f.svg()


def f_208_q3():
    """y=2x-1与y=-x+5交点。交点只圈、不标坐标刻度。"""
    p = Plot("208q3", (-2.2, 5.2), (-3.2, 7.2))
    p.axes()
    p.func(lambda x: 2 * x - 1, -1.1, 4.0)
    p.func(lambda x: -x + 5, -1.9, 4.6)
    p.ring((2, 3))
    p.dot((2, 3))
    p.text((3.3, 4.2), "y=2x−1", 26, 12, 16)
    p.text((-1.85, 7.0), "y=−x+5", 4, -8, 16)
    p.text_px(180, 268, "交点坐标 = ?", 17)
    return p.svg()


def f_276_q4():
    """Rt△ABC各边扩大2倍，sinA如何变化。两直角三角形按1:2构型，不标边长数值。"""
    f = Fig("276q4")
    a, b, c = (55, 165), (110, 210), (55, 210)
    a2, b2, c2 = (205, 120), (315, 210), (205, 210)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.poly([a2, b2, c2], 2.6, close=True, fill_op="0.06")
    f.right_mark(c, a, b, 10)
    f.right_mark(c2, a2, b2, 12)
    f.arc(a, 20, 39, 90, 1.8)
    f.arc(a2, 26, 39, 90, 1.8)
    f.line((128, 150), (182, 150), 2.4, arrow=True)
    f.text(40, 158, "A", 16)
    f.text(124, 230, "B", 16)
    f.text(40, 230, "C", 16)
    f.text(190, 112, "A′", 16)
    f.text(330, 230, "B′", 16)
    f.text(190, 230, "C′", 16)
    f.text(180, 52, "各边扩大为原来的 2 倍", 17)
    f.text(180, 262, "sin A′ 与 sin A ?", 17)
    return f.svg()


def f_228_q3():
    """20m篱笆靠墙围48m²矩形，垂直墙边长（两解）。通用矩形，边长只标x。"""
    f = Fig("228q3")
    f.line((45, 62), (315, 62), 4.2)
    for x in range(58, 316, 26):
        f.line((x, 62), (x - 11, 44), 1.7)
    f.text(180, 34, "墙", 17)
    f.rect(95, 62, 180, 152, 2.6, fill_op="0.07")
    f.text(68, 144, "x m", 16)
    f.text(185, 144, "面积 48 m²", 17)
    f.text(185, 248, "篱笆共 20 m", 17)
    return f.svg()


def f_h152_q1():
    """A(1,2,0)、B(4,2,5)向量AB横坐标。空间坐标系示意，横坐标只标问号。"""
    f = Fig("h152q1")
    o = (175, 175)
    a, b = (213, 202), (135, 85)
    f.line(o, (45, 250), 2.0, arrow=True)
    f.line(o, (303, 199), 2.0, arrow=True)
    f.line(o, (175, 31), 2.0, arrow=True)
    f.line(b, (135, 247), 1.8, dash=True, op="0.6")
    f.line(a, (135, 247), 1.8, dash=True, op="0.6")
    f.line(a, b, 3.4, arrow=True)
    f.dot(a)
    f.dot(b)
    f.dot((135, 247))
    f.dot(o)
    f.text(40, 262, "x", 16)
    f.text(320, 206, "y", 16)
    f.text(192, 38, "z", 16)
    f.text(158, 168, "O", 16)
    f.text(84, 80, "B(4,2,5)", 16)
    f.text(268, 222, "A(1,2,0)", 16)
    f.text(180, 268, "向量 AB 的横坐标 = ?", 17)
    return f.svg()


def f_255_q2():
    """圆内接四边形∠B=95°求∠D。∠D只标问号。"""
    f = Fig("255q2")
    c = (180, 145)
    # 方位角 A265° B335° C75° D185°：弧 ADC=190°→∠B=95°，弧 ABC=170°→∠D=85°
    a, b, cc, d = (171.3, 45.4), (270.6, 102.7), (205.9, 241.6), (80.4, 136.3)
    f.circle(c, 100)
    f.poly([a, b, cc, d], 2.6, close=True, fill_op="0.07")
    f.text(166, 30, "A", 16)
    f.text(290, 100, "B", 16)
    f.text(216, 264, "C", 16)
    f.text(58, 142, "D", 16)
    f.text(232, 122, "95°", 17)
    f.text(118, 146, "?", 18)
    return f.svg()


def f_256_q4():
    """分针长8cm转45分钟弧长kπ。钟面无数字刻度，k不标数值。"""
    f = Fig("256q4")
    c = (175, 145)
    f.circle(c, 95)
    for ang in (0, 90, 180, 270):
        p1 = (c[0] + 84 * math.cos(math.radians(ang)), c[1] + 84 * math.sin(math.radians(ang)))
        p2 = (c[0] + 95 * math.cos(math.radians(ang)), c[1] + 95 * math.sin(math.radians(ang)))
        f.line(p1, p2, 2.2)
    f.line(c, (175, 58), 2.2, dash=True, op="0.65")
    f.line(c, (88, 145), 3.6, arrow=True)
    f.arc(c, 68, -90, 150, 2.2, dash=True)
    f.line((124, 192), (116, 179), 2.2, arrow=True)
    f.dot(c)
    f.text(210, 44, "出发", 16)
    f.text(128, 128, "8 cm", 16)
    f.text(142, 178, "分针", 16)
    f.text(180, 264, "转 45 分钟，弧长 = kπ cm", 17)
    return f.svg()


def f_273_q2():
    """AC与BD交于O，AB∥CD，OA=3、OC=6、AB=4求CD。CD只标问号。"""
    f = Fig("273q2")
    a, b, o, c, d = (115, 85), (225, 85), (170, 135), (280, 235), (60, 235)
    f.line(a, b, 2.6)
    f.line(d, c, 2.6)
    f.line(a, c, 2.4)
    f.line(b, d, 2.4)
    f.chevron((170, 85))
    f.chevron((170, 235))
    f.dot(o)
    f.text(100, 72, "A", 16)
    f.text(240, 72, "B", 16)
    f.text(194, 141, "O", 16)
    f.text(296, 254, "C", 16)
    f.text(44, 254, "D", 16)
    f.text(170, 60, "AB = 4", 17)
    f.text(106, 118, "OA=3", 16)
    f.text(250, 172, "OC=6", 16)
    f.text(170, 264, "CD = ?", 17)
    return f.svg()


def f_h151_q5():
    """A(1,2,2)与关于原点对称的B，AB长。B坐标与AB长均不标数值。"""
    f = Fig("h151q5")
    o = (180, 150)
    a, b = (216, 114), (144, 186)
    f.line(o, (60, 220), 2.0, arrow=True)
    f.line(o, (300, 174), 2.0, arrow=True)
    f.line(o, (180, 38), 2.0, arrow=True)
    f.line(a, b, 3.4)
    f.dot(a)
    f.dot(b)
    f.dot(o)
    f.text(50, 240, "x", 16)
    f.text(316, 180, "y", 16)
    f.text(196, 44, "z", 16)
    f.text(158, 138, "O", 16)
    f.text(276, 108, "A(1,2,2)", 16)
    f.text(136, 214, "B", 16)
    f.text(180, 264, "AB = ?", 17)
    return f.svg()


def f_062_q3():
    """两直线相交，一角是邻补角2倍。两角只标x与2x。"""
    f = Fig("062q3")
    f.line((55, 160), (305, 160), 2.6)
    f.line((128, 69), (232, 251), 2.6)
    f.arc((180, 160), 26, 180, 240, 1.9)
    f.arc((180, 160), 38, 240, 360, 1.9)
    f.text(122, 134, "x", 17)
    f.text(246, 134, "2x = ?", 17)
    f.text(180, 264, "邻补角", 16)
    return f.svg()


def f_055_q1():
    """M是AB中点、AB=8求AM。AM只标问号。"""
    f = Fig("055q1")
    a, m, b = (60, 150), (180, 150), (300, 150)
    f.line(a, b, 3.0)
    f.line((60, 102), (300, 102), 1.9)
    f.tick((60, 102), 0, 7)
    f.tick((300, 102), 0, 7)
    f.tick((120, 150), 0, 8)
    f.tick((240, 150), 0, 8)
    f.dot(a)
    f.dot(m)
    f.dot(b)
    f.text(180, 86, "AB = 8", 17)
    f.text(60, 132, "A", 16)
    f.text(180, 132, "M", 16)
    f.text(300, 132, "B", 16)
    f.text(120, 192, "AM = ?", 17)
    return f.svg()


def f_055_q4():
    """M是AB中点、N是AM中点、AB=24求NB。NB加粗只标问号。"""
    f = Fig("055q4")
    a, nn, m, b = (50, 150), (117.5, 150), (185, 150), (320, 150)
    f.line(a, b, 2.6)
    f.line(nn, b, 4.2)
    f.line((50, 102), (320, 102), 1.9)
    f.tick((50, 102), 0, 7)
    f.tick((320, 102), 0, 7)
    f.dot(a)
    f.dot(nn)
    f.dot(m)
    f.dot(b)
    f.text(185, 86, "AB = 24 cm", 17)
    f.text(50, 132, "A", 16)
    f.text(117, 132, "N", 16)
    f.text(185, 132, "M", 16)
    f.text(320, 132, "B", 16)
    f.text(218, 192, "NB = ?", 17)
    f.text(185, 232, "N 是 AM 中点，M 是 AB 中点", 16)
    return f.svg()


def f_072_q4():
    """△ABC边5/6/7沿BC平移2cm得△DEF求周长。DEF边长与周长不标数值。"""
    f = Fig("072q4", h=314)
    # 20 px/cm 真实比例：AB=100 BC=120 AC=140，平移 2 cm=40 px 与原图重叠
    a, b, c = (100, 112), (80, 210), (200, 210)
    d, e, ff = (140, 112), (120, 210), (240, 210)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.poly([d, e, ff], 2.6, close=True, fill_op="0.06")
    f.line((100, 68), (140, 68), 2.2, dash=True, arrow=True)
    # BC 跨段尺寸线（B=80 至 C=200），避免底边数字被误读为 EC
    f.line((80, 250), (200, 250), 1.9)
    f.line((80, 244), (80, 256), 1.9)
    f.line((200, 244), (200, 256), 1.9)
    for pt in (a, b, c, d, e, ff):
        f.dot(pt)
    f.text(180, 42, "沿 BC 方向平移 2 cm", 16)
    f.text(84, 104, "A", 16)
    f.text(66, 232, "B", 16)
    f.text(208, 236, "C", 16)
    f.text(156, 104, "D", 16)
    f.text(112, 236, "E", 16)
    f.text(254, 232, "F", 16)
    f.text(68, 166, "5", 16)
    f.text(168, 166, "7", 16)
    f.text(140, 272, "BC = 6", 16)
    f.text(180, 300, "△DEF 周长 = ?", 17)
    return f.svg()


def f_073_q5():
    """A(-1,2)->A'(3,5)，B'为(6,1)求B。不画B的位置。"""
    p = Plot("073q5", (-3.2, 8.2), (-4.2, 7.2))
    p.grid()
    p.axes()
    p.seg((-1, 2), (3, 5), 2.4, dash=True, arrow=True)
    p.dot((-1, 2))
    p.dot((3, 5))
    p.dot((6, 1))
    p.text((-1, 2), "A(-1,2)", -42, -12, 16)
    p.text((3, 5), "A′(3,5)", 6, -16, 16)
    p.text((6, 1), "B′(6,1)", 44, 6, 16)
    p.text_px(180, 268, "点 B 的坐标 = ?", 17)
    return p.svg()


def f_068_q3():
    """a、b被c所截同旁内角∠1=75°，∠2多大时a∥b。∠2只标问号。"""
    f = Fig("068q3")
    f.line((55, 95), (305, 95), 2.6)
    f.line((55, 205), (305, 205), 2.6)
    f.line((193, 45), (137, 255), 2.6)
    f.arc((180, 95), 30, 105, 180, 1.9)
    f.arc((150.5, 205), 30, 180, 285, 1.9)
    f.text(320, 100, "a", 17)
    f.text(320, 210, "b", 17)
    f.text(208, 42, "c", 17)
    f.text(112, 130, "∠1=75°", 16)
    f.text(88, 178, "∠2 = ?", 16)
    return f.svg()


def f_132_q2():
    """A与A'关于l对称、A到l距离4cm求AA'。AA'只标问号。"""
    f = Fig("132q2")
    f.line((180, 45), (180, 158), 2.6)
    f.line((90, 140), (270, 140), 2.4, dash=True)
    f.right_mark((180, 140), (90, 140), (180, 45), 12)
    f.tick((135, 140), 0, 8)
    f.tick((225, 140), 0, 8)
    f.dot((90, 140))
    f.dot((270, 140))
    f.text(196, 58, "l", 17)
    f.text(72, 132, "A", 16)
    f.text(288, 132, "A′", 16)
    f.text(128, 118, "4 cm", 16)
    f.line((90, 166), (270, 166), 1.9)
    f.line((90, 158), (90, 174), 1.9)
    f.line((270, 158), (270, 174), 1.9)
    f.text(180, 196, "AA′ = ?", 17)
    return f.svg()


def f_267_q5():
    """36m篱笆围矩形并中间隔开求最大面积。面积只标问号。"""
    f = Fig("267q5")
    f.rect(70, 75, 230, 140, 2.6, fill_op="0.06")
    f.line((185, 75), (185, 215), 2.6)
    f.text(127, 150, "小矩形", 16)
    f.text(242, 150, "小矩形", 16)
    f.text(185, 52, "最大面积 = ?", 17)
    f.text(185, 250, "篱笆总长 36 m（含隔墙）", 16)
    return f.svg()


def f_241_q1():
    """y=x与y=4/x交点横坐标。交点只圈、不标坐标刻度。"""
    p = Plot("241q1", (-4.2, 4.2), (-4.2, 4.2))
    p.axes(origin=False)
    p.text((0, 0), "O", 14, 18, 16)
    p.func(lambda x: x, -3.9, 3.9)
    p.func(lambda x: 4 / x, 1.05, 3.4)
    p.func(lambda x: 4 / x, -3.4, -1.05)
    p.ring((2, 2))
    p.ring((-2, -2))
    p.dot((2, 2))
    p.dot((-2, -2))
    p.text((2.5, 3.75), "y=x", 12, 0, 16)
    p.text_px(332, 124, "y=4/x", 16, "end")
    p.text_px(180, 268, "交点横坐标 = ?", 17)
    return p.svg()


def f_202_q2():
    """y=3x-6与x轴交点横坐标。交点只圈、不标刻度。"""
    p = Plot("202q2", (-2.2, 5.2), (-7.2, 5.2))
    p.axes()
    p.func(lambda x: 3 * x - 6, -0.35, 3.65)
    p.ring((2, 0))
    p.dot((2, 0))
    p.text((3.35, 3.55), "y=3x−6", 28, 10, 16)
    p.text_px(180, 268, "交点横坐标 = ?", 17)
    return p.svg()


def f_245_q3():
    """P绕O旋转90°、OP=5求PP'²。PP'只标问号形式。"""
    f = Fig("245q3")
    o, pp, p2 = (110, 205), (110, 85), (230, 205)
    f.arc(o, 120, -90, 0, 2.0, dash=True)
    f.line(o, pp, 2.6)
    f.line(o, p2, 2.6)
    f.line(pp, p2, 3.6)
    f.right_mark(o, pp, p2, 14)
    f.dot(o)
    f.dot(pp)
    f.dot(p2)
    f.text(94, 230, "O", 16)
    f.text(110, 64, "P", 16)
    f.text(250, 222, "P′", 16)
    f.text(72, 148, "OP=5", 16)
    f.text(148, 188, "90°", 16)
    f.text(180, 258, "PP′² = ?", 17)
    return f.svg()


def f_250_q3():
    """直径8、弦AB整数长有几种取值。弦长不标数值。"""
    f = Fig("250q3")
    c = (165, 140)
    a, b = (117.5, 57.7), (242.8, 194.5)
    f.circle(c, 95)
    f.line((70, 140), (260, 140), 2.0, dash=True)
    f.line(a, b, 3.4)
    f.dot(c)
    f.dot(a)
    f.dot(b)
    f.text(102, 46, "A", 16)
    f.text(260, 214, "B", 16)
    f.text(147, 128, "O", 16)
    f.text(112, 164, "直径 8", 16)
    f.text(180, 30, "弦 AB（整数长）", 16)
    f.text(180, 264, "AB 的取值有几种？", 17)
    return f.svg()


def f_253_q2():
    """同一弧圆周角35°求圆心角。圆心角只标问号。"""
    f = Fig("253q2")
    c = (180, 150)
    a, b, cc = (125.5, 227.8), (234.5, 227.8), (102.2, 95.5)
    f.circle(c, 95)
    f.arc(c, 95, 55, 125, 4.0)
    f.line(cc, a, 2.4)
    f.line(cc, b, 2.4)
    f.line(c, a, 2.4)
    f.line(c, b, 2.4)
    # ∠ACB（45°~80°）与 ∠AOB（55°~125°）小角弧
    f.arc(cc, 26, 45, 80, 1.9)
    f.arc(c, 24, 55, 125, 1.9)
    f.dot(c)
    f.dot(cc)
    f.text(84, 86, "C", 16)
    f.text(106, 250, "A", 16)
    f.text(254, 250, "B", 16)
    f.text(162, 142, "O", 16)
    f.text(132, 162, "35°", 17)
    f.text(180, 200, "?", 18)
    return f.svg()


FIGURES = {
    "cnm_115_q3": f_115_q3,
    "cnm_185_q2": f_185_q2,
    "cnm_184_q3": f_184_q3,
    "cnm_188_q3": f_188_q3,
    "cnm_208_q3": f_208_q3,
    "cnm_276_q4": f_276_q4,
    "cnm_228_q3": f_228_q3,
    "cnm_h152_q1": f_h152_q1,
    "cnm_255_q2": f_255_q2,
    "cnm_256_q4": f_256_q4,
    "cnm_273_q2": f_273_q2,
    "cnm_h151_q5": f_h151_q5,
    "cnm_062_q3": f_062_q3,
    "cnm_055_q1": f_055_q1,
    "cnm_055_q4": f_055_q4,
    "cnm_072_q4": f_072_q4,
    "cnm_073_q5": f_073_q5,
    "cnm_068_q3": f_068_q3,
    "cnm_132_q2": f_132_q2,
    "cnm_267_q5": f_267_q5,
    "cnm_241_q1": f_241_q1,
    "cnm_202_q2": f_202_q2,
    "cnm_245_q3": f_245_q3,
    "cnm_250_q3": f_250_q3,
    "cnm_253_q2": f_253_q2,
}

# 预览用题干与答案（逐字取自候选池 candidates.json）
QUESTIONS = {
    "cnm_115_q3": ("三角形三个内角的度数之比为 2:3:4，求最大内角的度数。", "80"),
    "cnm_185_q2": ("△ABC 中，D、E 分别是 AB、AC 的中点，DE=7，求 BC 的长。", "14"),
    "cnm_184_q3": ("四边形 ABCD 中，AB∥CD，AB=2x+1，CD=3x-4（单位：cm）。要使四边形 ABCD 是平行四边形，x 应取多少？", "5"),
    "cnm_188_q3": ("▱ABCD 中，对角线 AC=BD=10，AB=6，求 BC 的长。", "8"),
    "cnm_208_q3": ("求直线 y=2x-1 与 y=-x+5 的交点坐标。（依次写横坐标、纵坐标，用逗号隔开）", "2，3"),
    "cnm_276_q4": ("把 Rt△ABC 的各边都扩大为原来的 2 倍后，锐角 A 的正弦值如何变化？", "C"),
    "cnm_228_q3": ("用 20 m 长的篱笆，一面靠墙（墙足够长）围成面积为 48 m² 的矩形菜园，求垂直于墙的边长。（单位：m，有两个答案，用逗号隔开）", "4，6"),
    "cnm_h152_q1": ("A(1，2，0)，B(4，2，5)。向量 AB 的横坐标是多少？", "3"),
    "cnm_255_q2": ("圆内接四边形 ABCD 中，∠B=95°，求 ∠D 的度数。", "85"),
    "cnm_256_q4": ("钟面上分针长 8 cm，分针转了 45 分钟（分针每分钟转 6°），针尖走过的弧长为 kπ cm，求 k 的值。", "12"),
    "cnm_273_q2": ("线段 AC 与 BD 相交于点 O，AB∥CD，OA=3，OC=6，AB=4，求 CD 的长。", "8"),
    "cnm_h151_q5": ("点 A(1，2，2)，点 B 与 A 关于原点对称。线段 AB 的长度是多少？", "6"),
    "cnm_062_q3": ("两直线相交，所成的一个角是它的邻补角的 2 倍，这个角是多少度？", "120"),
    "cnm_055_q1": ("点 M 是线段 AB 中点，AB=8，AM 多长？（只填数值）", "4"),
    "cnm_055_q4": ("点 M 是线段 AB 的中点，点 N 是线段 AM 的中点，AB=24 cm，求 NB 的长（单位：cm）。", "18"),
    "cnm_072_q4": ("△ABC 中，AB=5 cm，BC=6 cm，AC=7 cm，把它沿 BC 方向平移 2 cm 得到 △DEF，则 △DEF 的周长是多少 cm？", "18"),
    "cnm_073_q5": ("△ABC 平移后，A(-1,2) 的对应点为 A′(3,5)，点 B 的对应点为 B′(6,1)，求点 B 的坐标。（依次填横、纵坐标，用逗号隔开）", "2，-2"),
    "cnm_068_q3": ("直线 a、b 被直线 c 所截，∠1 与 ∠2 是同旁内角，∠1=75°，当 ∠2 等于多少度时 a∥b？", "105"),
    "cnm_132_q2": ("点 A 与点 A′ 关于直线 l 对称，点 A 到 l 的距离为 4 cm，则 AA′ 的长是多少？（单位：cm）", "8"),
    "cnm_267_q5": ("用 36 m 篱笆围成一个矩形养殖场，并用篱笆在中间平行于矩形的宽隔开成两个小矩形（篱笆总长含隔墙）。求养殖场的最大面积（单位：m^2）。", "54"),
    "cnm_241_q1": ("求 y=x 与 y=4/x 的交点。（只写两个交点的横坐标，用逗号隔开）", "2，-2"),
    "cnm_202_q2": ("直线 y=3x-6 与 x 轴交点的横坐标是多少？", "2"),
    "cnm_245_q3": ("点 P 绕旋转中心 O 旋转后得到点 P′，OP=5，旋转角 ∠POP′=90°，求 PP′ 的平方（即 PP′^2 的值）。", "50"),
    "cnm_250_q3": ("⊙O 的直径为 8，弦 AB 的长度为整数，则 AB 的长度有几种可能的取值？", "8"),
    "cnm_253_q2": ("同一条弧所对的圆周角为 35°，则这条弧所对的圆心角是多少度？", "70"),
}

BANNED_TEXT = ["答案", "结论"]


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
    root = ET.fromstring(svg)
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
    if any(not i.startswith("b6b_") for i in ids):
        errs.append("marker id 缺 b6b_ 前缀: %s" % ids)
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
                errs.append("图内出现结论词 %s（文本 %s）" % (word, s))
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
           "<title>补图批次6组B预览（25题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次6组B预览（25题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b6b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
