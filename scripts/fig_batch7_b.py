#!/usr/bin/env python3
"""P1补图批次7组B（25题）：数学（函数坐标/统计图表/圆锥曲线/三角/导数/概率树）。

选题与预筛：候选池 math 段高分题多为位置关系判别（cnm_260_q4 圆与轴、
cnm_260_q1/q2/q3 直线与圆、cnm_259_q1 点与圆）、概念判别（cnm_p254_q1
滚动、cnm_h259_q1 正态对称轴、cnm_h186_q4 长轴位置、cnm_h195_q4 反射汇聚）
与纯读数（cnm_h183_q2/q4、cnm_h188_q2、cnm_h192_q4、cnm_h107_q2 等），
画出即读出答案或仅为装饰，按红线剔除；候选池中仅保留 cnm_229_q3
（铁丝围长方形）一题，其余 24 题从 Mac 公开仓全库无图数学题自选补充
（2026-12-28 逐题核对 figure 为空），并避开组A已用 ID
（cnm_176_q3、cnm_199_q5、cnm_274_q2、cnm_h182_q2 等，本组改用
cnm_278_q2、cnm_229_q3、cnm_315_q3、cnm_h180_q2 替代同型题）。
另剔除 cnm_232_q4（单调区间）：画出顶点在 y 轴左侧即泄漏阈值符号，
改用 cnm_267_q2（最大值只标问号、无刻度）。
返修替换（2026-12-28 反重力审查 P0）：cnm_240_q3 反比例双支画在
二、四象限，凭象限即可排除其余选项、图即答案，整题替换为
cnm_h267_q2（回归直线 y=−2+3x，x=2 处预测值只标问号、无纵轴刻度；
已核 Mac 全库无 figure 且不与本批其他 99 题重复）。

防泄漏：只画题干构型与给定数值；待求量只标问号。函数图只画示意形态
与给定点，待求截距/交点/顶点/极值不标坐标数值与刻度，必要时注「示意」
且曲线不按精确比例；统计图只呈现给定数据，均值/中位数/百分位数/
概率等结论不标注；截断轴（cnm_214_q4）画折断符号。

风格：只用 currentColor、字号15-18、viewBox留白、无外链、
无 script/image/foreignObject/use；marker id 带 b7b_ 前缀且跨图唯一。

运行：
    python3 fig_batch7_b.py                 # 干跑校验
    python3 fig_batch7_b.py --preview preview_b.html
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
        self.mid = "b7b_" + key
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
        self.mid = "b7b_" + key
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

    def ring(self, p, r=8, sw=2.2):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"/>' % (n(p[0]), n(p[1]), n(r), n(sw)))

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


# ---------------------------------------------------------------- 25 题

def f_278_q2():
    """Rt△ABC ∠C=90° ∠A=30° AB=10，BC 只标问号。"""
    # 实画 ∠A≈40° 失真（真 30° 时 BC/AB=0.5 可直量），注示意
    f = Fig("278q2")
    a, b, c = (70, 215), (275, 43), (275, 215)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.right_mark(c, a, b, 14)
    f.arc(a, 34, -40, 0, 1.9)
    f.text(52, 232, "A", 16)
    f.text(275, 26, "B", 16)
    f.text(293, 232, "C", 16)
    f.text(118, 200, "30°", 16)
    f.text(150, 105, "AB = 10", 17)
    f.text(312, 135, "BC = ?", 16)
    f.text(322, 262, "示意", 15)
    return f.svg()


def f_280_q1():
    """坡度1:2、水平距离10m，铅直高度只标问号。"""
    f = Fig("280q1")
    # 铅直实画 145px（真比例 110px 可直量答案），失真并注示意图
    a, b, c = (65, 215), (285, 215), (285, 70)
    f.poly([a, b, c], 2.6, close=True, fill_op="0.06")
    f.right_mark(b, a, c, 14)
    for x in range(80, 300, 28):
        f.line((x, 215), (x - 10, 230), 1.6)
    f.text(175, 48, "坡度 1 : 2（示意图）", 17)
    f.text(175, 252, "水平距离 10 m", 17)
    f.text(322, 130, "?", 18)
    f.text(322, 156, "m", 16)
    return f.svg()


def f_315_q3():
    """两个三等分转盘标1/2/3，指针示意，和为偶数概率只标问号。"""
    f = Fig("315q3")
    for cx, lab in ((105, "转盘甲"), (255, "转盘乙")):
        f.circle((cx, 125), 68)
        for ang in (-90, 30, 150):
            p = (cx + 68 * math.cos(math.radians(ang)), 125 + 68 * math.sin(math.radians(ang)))
            f.line((cx, 125), p, 2.2)
        for ang, s in ((-30, "1"), (90, "2"), (210, "3")):
            f.text(cx + 42 * math.cos(math.radians(ang)),
                   125 + 42 * math.sin(math.radians(ang)) + 6, s, 17)
        f.line((cx, 125), (cx + 16, 70), 3.0, arrow=True)
        f.dot((cx, 125))
        f.text(cx, 222, lab, 16)
    f.text(180, 258, "数字之和为偶数：P = ?", 17)
    return f.svg()


def f_198_q3():
    """一次函数给定四点，x=10 处只标 y=?，延伸段为示意。"""
    f = Fig("198q3")
    f.line((55, 232), (330, 232), 2.0, arrow=True)
    f.line((55, 232), (55, 38), 2.0, arrow=True)
    f.text(326, 256, "x", 16)
    f.text(38, 48, "y", 16)
    pts = [(95, 198), (135, 164), (175, 130), (215, 96)]
    labs = ["(1,3)", "(2,5)", "(3,7)", "(4,9)"]
    f.poly(pts, 2.4)
    f.line(pts[-1], (298, 58), 2.2, dash=True, arrow=True)
    for p, s in zip(pts, labs):
        f.dot(p)
        f.text(p[0] + 28, p[1] + 18, s, 15)
    f.line((298, 232), (298, 58), 1.8, dash=True, op="0.65")
    f.ring((298, 58), 8)
    f.text(298, 256, "x=10", 16)
    f.text(262, 42, "y = ?", 17)
    f.text(110, 52, "示意", 15)
    return f.svg()


def f_h267_q2():
    """回归直线 y=-2+3x 示意，x=2 处预测值只标问号、无纵轴刻度。

    替换 cnm_240_q3（双支象限泄漏，见文件头说明）。
    """
    f = Fig("h267q2")
    f.line((45, 215), (332, 215), 2.0, arrow=True)
    f.line((85, 240), (85, 36), 2.0, arrow=True)
    f.text(328, 238, "x", 16)
    f.text(63, 46, "y", 16)
    # 示意直线：截距在原点下方、与 x 轴交于原点右侧，不按比例
    f.line((70, 238), (300, 58), 2.6)
    px, py = 225, 117
    f.line((px, 215), (px, py), 1.8, dash=True, op="0.65")
    f.line((85, py), (px, py), 1.8, dash=True, op="0.65")
    f.ring((px, py), 8)
    f.text(68, py + 6, "?", 17)
    f.text(px, 240, "x=2", 16)
    f.text(180, 30, "预测值 = ?", 17)
    f.text(180, 266, "y = −2 + 3x（示意）", 16)
    return f.svg()


def f_242_q3():
    """压强与面积反比例，给定点与 S=0.5 处 p 只标问号，曲线示意。"""
    f = Fig("242q3")
    f.line((62, 228), (332, 228), 2.0, arrow=True)
    f.line((62, 228), (62, 36), 2.0, arrow=True)
    f.text(330, 252, "S", 16)
    f.text(42, 46, "p", 16)
    # 平滑示意曲线（非按比例）；给定点与待求点用同一函数取 y，严格落在线上
    def curve_y(x):
        t = (x - 92) / 220
        return 62 + 136 * (1 - math.exp(-2.6 * t)) / (1 - math.exp(-2.6))
    curve = [(92 + 220 * i / 60, curve_y(92 + 220 * i / 60)) for i in range(61)]
    f.poly(curve, 2.6)
    f.dot((140, curve_y(140)))
    f.text(178, 102, "S=0.2", 16)
    f.text(178, 126, "p=500", 16)
    f.line((245, 228), (245, curve_y(245)), 1.8, dash=True, op="0.65")
    f.line((62, curve_y(245)), (245, curve_y(245)), 1.8, dash=True, op="0.65")
    f.ring((245, curve_y(245)), 8)
    f.text(245, 252, "S=0.5", 16)
    f.text(96, 176, "p = ?", 17)
    f.text(292, 52, "示意", 15)
    return f.svg()


def f_267_q2():
    """y=-x²+6x 开口向下示意，最大值只标问号、无刻度。"""
    f = Fig("267q2")
    f.line((45, 215), (330, 215), 2.0, arrow=True)
    f.line((80, 240), (80, 36), 2.0, arrow=True)
    f.text(326, 238, "x", 16)
    f.text(60, 46, "y", 16)
    # 从原点 (80,215) 出发、再次交 x 轴于 (310,215)，不标零点/顶点刻度
    pts = []
    for i in range(61):
        t = i / 60
        x = 80 + 230 * t
        y = 215 - 150 * (1 - (2 * t - 1) ** 2)
        pts.append((x, y))
    f.poly(pts, 2.6)
    peak = (195, 65)
    f.ring(peak, 8)
    f.line((195, 215), peak, 1.8, dash=True, op="0.6")
    f.text(195, 40, "最大值 = ?", 17)
    f.text(180, 262, "y = −x² + 6x（示意）", 16)
    return f.svg()


def f_229_q3():
    """20cm铁丝围长方形一边x，另一边不标表达式，系数只标问号。"""
    f = Fig("229q3")
    f.rect(85, 80, 195, 125, 2.6, fill_op="0.06")
    f.text(182, 148, "面积 y cm²", 16)
    f.text(182, 58, "铁丝长 20 cm", 17)
    f.text(58, 148, "x cm", 16)
    f.text(182, 236, "y 关于 x 的二次函数系数 = ?", 16)
    return f.svg()


def f_h031_q1():
    """分段函数两段示意，x=-2 处函数值只标问号、无纵轴刻度。"""
    f = Fig("h031q1")
    f.line((40, 170), (332, 170), 2.0, arrow=True)
    f.line((185, 248), (185, 36), 2.0, arrow=True)
    f.text(328, 194, "x", 16)
    f.text(164, 46, "y", 16)
    f.text(168, 194, "O", 16)
    # 左段 x<0：f(x)=x+1，x=0 处空心；右段 x≥0：f(x)=2x（更陡，示意比例）
    f.line((75, 221), (185, 140), 2.6)
    f.ring((185, 140), 6, 2.0)
    f.line((185, 170), (255, 50), 2.6)
    f.dot((185, 170))
    f.text(95, 112, "x<0", 16)
    f.text(95, 136, "f(x)=x+1", 15)
    f.text(290, 120, "x≥0", 16)
    f.text(290, 144, "f(x)=2x", 15)
    # x=-2 竖线，f(-2) 在 x 轴下方
    f.line((115, 170), (115, 191.6), 1.8, dash=True, op="0.7")
    f.dot((115, 191.6), 5)
    f.text(115, 160, "−2", 16)
    f.text(115, 254, "f(−2) = ?", 16)
    f.text(300, 40, "示意", 15)
    return f.svg()


def f_h048_q3():
    """f(x)=2^x 示意，y=8 对应的 x 只标问号、无横轴刻度。"""
    f = Fig("h048q3")
    f.line((45, 222), (332, 222), 2.0, arrow=True)
    f.line((95, 240), (95, 36), 2.0, arrow=True)
    f.text(328, 246, "x", 16)
    f.text(74, 46, "y", 16)
    pts = []
    for i in range(61):
        t = i / 60
        x = 60 + 225 * t
        y = 222 - 165 * (math.exp(2.4 * t) - 1) / (math.exp(2.4) - 1)
        pts.append((x, y))
    f.poly(pts, 2.6)
    px, py = 235, 132
    f.line((95, py), (px, py), 1.8, dash=True, op="0.65")
    f.line((px, 222), (px, py), 1.8, dash=True, op="0.65")
    f.ring((px, py), 8)
    f.text(72, py + 6, "8", 16)
    f.text(px, 248, "f⁻¹(8) = ?", 16)
    f.text(150, 62, "f(x) = 2^x", 16)
    f.text(308, 40, "示意", 15)
    return f.svg()


def f_h050_q3():
    """区间(0,4)二分，左半边保留，中点只标问号。"""
    f = Fig("h050q3")
    y = 150
    f.line((55, y), (344, y), 2.2, arrow=True)
    f.line((70, y), (195, y), 6.0)
    for x, s in ((70, "0"), (320, "4")):
        f.line((x, y - 8), (x, y + 8), 2.0)
        f.text(x, y + 34, s, 17)
    f.line((195, y - 10), (195, y + 10), 2.2)
    f.text(218, y - 24, "中点 = ?", 17)
    f.text(118, y - 52, "零点在左半边", 16)
    f.line((70, 205), (195, 205), 1.9)
    f.line((70, 198), (70, 212), 1.9)
    f.line((195, 198), (195, 212), 1.9)
    f.text(132, 234, "新区间", 16)
    f.text(180, 64, "区间 (0，4) 做一次二分", 17)
    return f.svg()


def f_h011_q2():
    """Venn：全集8、A5、B4、交集2，补集只标问号。"""
    f = Fig("h011q2")
    f.rect(24, 52, 312, 182, 2.2)
    f.circle((145, 150), 64, 2.6, fill_op="0.05")
    f.circle((215, 150), 64, 2.6, fill_op="0.05")
    f.text(180, 36, "全集 8 个", 17)
    # 集合总数标在圆外，避免误读为差集元素数
    f.text(105, 72, "A（5个）", 16)
    f.text(255, 72, "B（4个）", 16)
    f.text(180, 144, "交集", 15)
    f.text(180, 168, "2 个", 16)
    f.text(78, 224, "补集 ? 个", 16)
    f.text(180, 262, "A∪B 的补集有几个元素？", 16)
    return f.svg()


def f_217_q3():
    """分组频数直方图3/5/2，组中值估计平均数只标问号。"""
    f = Fig("217q3")
    base = 214
    f.line((58, base), (332, base), 2.0, arrow=True)
    f.line((58, base), (58, 40), 2.0, arrow=True)
    f.text(30, 52, "频数", 16)
    groups = [("0~10", 3), ("10~20", 5), ("20~30", 2)]
    for i, (lab, v) in enumerate(groups):
        x = 84 + i * 76
        h = v * 30
        f.rect(x, base - h, 76, h, 2.4, fill_op="0.10")
        f.text(x + 38, base - h - 12, str(v), 17)
        f.text(x + 38, base + 26, lab, 16)
    f.text(180, 266, "用组中值估计平均数 = ?", 16)
    return f.svg()


def f_h129_q2():
    """已排序5个数据点列，百分位数只标问号、不标位置结论。"""
    f = Fig("h129q2")
    vals = [2, 4, 6, 8, 10]
    f.line((48, 150), (332, 150), 2.0, arrow=True)
    for i, v in enumerate(vals):
        x = 78 + i * 56
        f.dot((x, 150), 6)
        f.text(x, 118, "第%d个" % (i + 1), 15)
        f.text(x, 188, str(v), 17)
    f.text(180, 64, "已排序数据（n = 5）", 17)
    f.text(180, 240, "第 20 百分位数 = ?", 17)
    return f.svg()


def f_214_q4():
    """零花钱点图含极端值50，轴折断，平均数与中位数均不标。"""
    f = Fig("214q4")
    y = 170
    f.line((42, y), (238, y), 2.0)
    # 折断符号
    f.line((244, y + 10), (256, y - 10), 2.0)
    f.line((254, y + 10), (266, y - 10), 2.0)
    f.line((272, y), (330, y), 2.0, arrow=True)
    data = [(10, 78), (10, 78), (15, 128), (15, 128), (20, 178)]
    seen = {}
    for v, x in data:
        k = seen.get(v, 0)
        seen[v] = k + 1
        f.dot((x, y - 14 - k * 24), 6)
    for v, x in ((10, 78), (15, 128), (20, 178)):
        f.text(x, y + 32, str(v), 16)
    f.dot((302, y - 14), 6)
    f.text(302, y + 32, "50", 16)
    f.text(180, 66, "一周零花钱（元）", 17)
    f.text(180, 96, "共 6 名同学", 16)
    f.text(180, 248, "平均数比中位数大 ? 元", 17)
    return f.svg()


def f_313_q4():
    """上学方式条形图，公交人数x为虚线未知柱，总人数50给定。"""
    f = Fig("313q4")
    base = 214
    f.line((48, base), (336, base), 2.0, arrow=True)
    f.line((48, base), (48, 44), 2.0, arrow=True)
    f.text(180, 32, "全班共 50 人", 17)
    bars = [("步行", 18, False), ("骑车", 12, False), ("乘公交", None, True), ("其他", 5, False)]
    for i, (lab, v, unknown) in enumerate(bars):
        x = 66 + i * 70
        if unknown:
            f.b.append('<rect x="%s" y="%s" width="48" height="82" fill="none" '
                       'stroke="currentColor" stroke-width="2.4" stroke-dasharray="6 5"/>'
                       % (n(x), n(base - 82)))
            f.text(x + 24, base - 96, "x 人", 16)
            f.text(x + 24, base - 34, "?", 18)
        else:
            h = v * 7
            f.rect(x, base - h, 48, h, 2.4, fill_op="0.10")
            f.text(x + 24, base - h - 12, str(v), 16)
        f.text(x + 24, base + 26, lab, 15)
    f.text(180, 266, "P（乘公交）= ?（示意）", 16)
    return f.svg()


def f_h265_q3():
    """散点与拟合直线，残差竖线段示意，标准只标问号。"""
    f = Fig("h265q3")
    f.line((52, 228), (332, 228), 2.0, arrow=True)
    f.line((52, 228), (52, 38), 2.0, arrow=True)
    f.line((78, 198), (308, 72), 2.6)
    pts = [(105, 168), (145, 196), (185, 128), (225, 150), (265, 92), (298, 104)]
    for x, y in pts:
        yline = 198 - (x - 78) * 126 / 230
        f.line((x, y), (x, yline), 1.8, dash=True, op="0.7")
        f.dot((x, y), 5)
    f.text(150, 92, "残差", 16)
    f.text(180, 262, "选择直线的标准 = ?", 17)
    return f.svg()


def f_h266_q1():
    """三点坐标给定，Δx/Δy 只标字母，斜率b只标问号。"""
    p = Plot("h266q1", (0.2, 3.9), (0.2, 6.2))
    p.axes(xticks=[(1, "1"), (2, "2"), (3, "3")],
           yticks=[(1, "1"), (3, "3"), (5, "5")])
    p.seg((1, 1), (3, 5), 2.2, dash=True)
    for pt in ((1, 1), (2, 3), (3, 5)):
        p.dot(pt, 5)
    p.seg((1, 0.85), (3, 0.85), 1.8)
    p.seg((1, 0.72), (1, 0.98), 1.8)
    p.seg((3, 0.72), (3, 0.98), 1.8)
    p.text((2, 0.85), "Δx", 0, -8, 16)
    p.seg((3.45, 1), (3.45, 5), 1.8)
    p.text((3.45, 3), "Δy", 24, 6, 16)
    p.text_px(180, 30, "斜率 b = ?", 17)
    return p.svg()


def f_h180_q2():
    """半径5、弦心距4，半弦长只标问号。"""
    f = Fig("h180q2")
    # 弦心距实画 56px、半弦 70.5px，端点严格在圆上且避开 3:4:5 精确比例
    c = (180, 132)
    a, b = (109.5, 188), (250.5, 188)
    foot = (180, 188)
    f.circle(c, 90)
    f.line(a, b, 3.0)
    f.line(c, a, 2.4)
    f.line(c, foot, 2.2, dash=True)
    f.right_mark(foot, a, c, 12)
    f.dot(c)
    f.dot(a)
    f.dot(b)
    f.text(162, 124, "O", 16)
    f.text(92, 208, "A", 16)
    f.text(268, 208, "B", 16)
    f.text(118, 152, "半径 5", 16)
    f.text(222, 172, "弦心距 4", 16)
    f.line((109.5, 232), (180, 232), 1.9)
    f.line((109.5, 225), (109.5, 239), 1.9)
    f.line((180, 225), (180, 239), 1.9)
    f.text(145, 258, "半弦长 = ?", 17)
    f.text(322, 262, "示意", 15)
    return f.svg()


def f_h185_q2():
    """椭圆 a=5、c=3 线段标注，离心率只标问号。"""
    f = Fig("h185q2")
    cx, cy = 180, 140
    pts = [(cx + 122 * math.cos(math.radians(t)), cy + 76 * math.sin(math.radians(t)))
           for t in range(0, 361, 4)]
    f.poly(pts, 2.6, close=True, fill_op="0.05")
    f.line((58, cy), (302, cy), 1.8, dash=True, op="0.55")
    f.dot((cx, cy))
    f.dot((cx - 73, cy))
    f.dot((cx + 73, cy))
    f.dot((302, cy))
    f.text(cx - 14, cy - 14, "O", 16)
    f.text(cx - 73, cy - 16, "F1", 15)
    f.text(cx + 73, cy - 16, "F2", 15)
    f.line((cx, cy + 96), (302, cy + 96), 1.9)
    f.line((cx, cy + 89), (cx, cy + 103), 1.9)
    f.line((302, cy + 89), (302, cy + 103), 1.9)
    f.text(241, cy + 122, "a = 5", 16)
    f.line((cx, cy + 28), (cx + 73, cy + 28), 1.9)
    f.text(cx + 37, cy + 52, "c = 3", 16)
    f.text(180, 40, "离心率 e = ?", 17)
    return f.svg()


def f_h195_q1():
    """天线抛物线截面示意，顶点到焦点距离只标问号。"""
    f = Fig("h195q1")
    cy = 145
    f.line((52, cy), (330, cy), 1.8, dash=True, op="0.6", arrow=True)
    pts = []
    for i in range(61):
        t = -1 + 2 * i / 60
        pts.append((105 + 185 * t * t, cy + 95 * t))
    f.poly(pts, 2.8)
    f.dot((105, cy))
    f.dot((205, cy))
    # 顶点-焦点尺寸线落在对称轴上，? m 置轴上方开口内部，不穿抛物线
    f.line((105, cy), (205, cy), 2.2)
    f.line((205, cy - 7), (205, cy + 7), 1.9)
    f.text(78, cy - 18, "顶点", 16)
    f.text(205, cy - 18, "焦点", 16)
    f.text(155, cy - 19, "? m", 17)
    f.text(205, 42, "y² = 16x", 17)
    f.text(306, 262, "示意", 15)
    return f.svg()


def f_h216_q1():
    """y=x² 上 x=2 与 2.5 两点割线，平均变化率只标问号。"""
    f = Fig("h216q1")
    f.line((45, 228), (332, 228), 2.0, arrow=True)
    f.line((80, 244), (80, 36), 2.0, arrow=True)
    f.text(328, 252, "x", 16)
    f.text(58, 46, "y", 16)
    pts = []
    for i in range(61):
        t = i / 60
        x = 80 + 227 * t
        y = 228 - 175 * t * t
        pts.append((x, y))
    f.poly(pts, 2.6)
    p1, p2 = (210, 171), (238, 143)
    f.line((182, 199), (286, 95), 2.2, dash=True)
    f.line((210, 228), p1, 1.8, dash=True, op="0.65")
    f.line((238, 228), p2, 1.8, dash=True, op="0.65")
    f.dot(p1, 5)
    f.dot(p2, 5)
    f.text(210, 252, "2", 16)
    f.text(244, 252, "2.5", 16)
    f.text(128, 84, "f(x) = x²", 16)
    f.text(180, 30, "平均变化率 = ?", 17)
    return f.svg()


def f_h227_q1():
    """[0,3] 上抛物线段示意，最大值只标问号、无纵轴刻度。"""
    f = Fig("h227q1")
    f.line((45, 222), (332, 222), 2.0, arrow=True)
    f.line((85, 240), (85, 36), 2.0, arrow=True)
    f.text(328, 246, "x", 16)
    f.text(63, 46, "y", 16)
    # 原点 (85,222) 出发，(0,2) 下探 x 轴下方再回升；端点同式小点，不特标最大值点
    pts = []
    for i in range(61):
        x = 3 * i / 60
        pts.append((85 + 70 * x, 222 - 38 * (x * x - 2 * x)))
    f.poly(pts, 2.6)
    f.dot(pts[0], 4)
    f.dot(pts[-1], 4)
    f.line((295, 222), pts[-1], 1.8, dash=True, op="0.6")
    f.text(68, 244, "0", 16)
    f.text(295, 248, "3", 16)
    f.text(180, 30, "最大值 = ?", 17)
    f.text(215, 54, "f(x) = x² − 2x，x∈[0，3]（示意）", 15)
    return f.svg()


def f_h078_q1():
    """温度正弦波无刻度，只标解析式与最高温度问号（不拆中线/振幅）。"""
    f = Fig("h078q1")
    f.line((52, 232), (332, 232), 2.0, arrow=True)
    f.line((52, 232), (52, 36), 2.0, arrow=True)
    f.text(328, 256, "t", 16)
    f.text(32, 46, "y", 16)
    mid = 150
    pts = []
    for i in range(121):
        t = i / 120
        x = 62 + 258 * t
        y = mid - 68 * math.sin(2 * math.pi * t)
        pts.append((x, y))
    f.poly(pts, 2.6)
    peak = (62 + 258 / 4, mid - 68)
    f.ring(peak, 8)
    f.text(peak[0] + 62, 40, "最高温度 = ?", 17)
    f.text(238, 262, "y = 10 + 8sin(ωt)", 15)
    return f.svg()


def f_h247_q1():
    """两台机器树状图，次品支路圈出，来自A概率只标问号。"""
    f = Fig("h247q1")
    root = (52, 140)
    a, b = (150, 78), (150, 202)
    f.line(root, a, 2.2)
    f.line(root, b, 2.2)
    f.dot(root, 5)
    f.text(52, 116, "任取一件", 15)
    f.text(101, 92, "3/5", 16)
    f.text(101, 196, "2/5", 16)
    f.text(128, 60, "机器 A", 16)
    f.text(150, 228, "机器 B", 16)
    ends = [(268, 52, "次品", "1/10", True), (268, 108, "非次品", "", False),
            (268, 172, "次品", "1/5", True), (268, 232, "非次品", "", False)]
    starts = [a, a, b, b]
    for (x, y, lab, prob, hot), s in zip(ends, starts):
        f.line(s, (x - 36, y), 2.0)
        if prob:
            f.text((s[0] + x - 36) / 2, (s[1] + y) / 2 - 8, prob, 15)
        if hot:
            f.ring((x, y - 6), 23, 2.0)
        f.text(x, y, lab, 16)
    f.text(180, 266, "已知是次品，来自 A 的概率 = ?", 16)
    return f.svg()


FIGURES = {
    "cnm_278_q2": f_278_q2,
    "cnm_280_q1": f_280_q1,
    "cnm_315_q3": f_315_q3,
    "cnm_198_q3": f_198_q3,
    "cnm_h267_q2": f_h267_q2,
    "cnm_242_q3": f_242_q3,
    "cnm_267_q2": f_267_q2,
    "cnm_229_q3": f_229_q3,
    "cnm_h031_q1": f_h031_q1,
    "cnm_h048_q3": f_h048_q3,
    "cnm_h050_q3": f_h050_q3,
    "cnm_h011_q2": f_h011_q2,
    "cnm_217_q3": f_217_q3,
    "cnm_h129_q2": f_h129_q2,
    "cnm_214_q4": f_214_q4,
    "cnm_313_q4": f_313_q4,
    "cnm_h265_q3": f_h265_q3,
    "cnm_h266_q1": f_h266_q1,
    "cnm_h180_q2": f_h180_q2,
    "cnm_h185_q2": f_h185_q2,
    "cnm_h195_q1": f_h195_q1,
    "cnm_h216_q1": f_h216_q1,
    "cnm_h227_q1": f_h227_q1,
    "cnm_h078_q1": f_h078_q1,
    "cnm_h247_q1": f_h247_q1,
}

# 预览用题干与答案（取自 Mac 公开仓 questions.json，2026-12-28 核对无 figure）
QUESTIONS = {
    "cnm_278_q2": ("Rt△ABC 中 ∠C=90°，∠A=30°，AB=10，求 BC 的长。", "5"),
    "cnm_280_q1": ("坡度 1:2，水平距离 10 m，铅直高度多少？（单位：m）", "5"),
    "cnm_315_q3": ("两个转盘各被等分成 3 份，分别标有数字 1、2、3。同时转动两个转盘，两个指针所指数字之和为偶数时甲胜，为奇数时乙胜。甲获胜的概率是多少？（结果写成最简分数）", "5/9"),
    "cnm_198_q3": ("函数 y 与 x 的对应值：x=1,2,3,4 时，y=3,5,7,9。若 y 是 x 的一次函数，求 x=10 时 y 的值。", "21"),
    "cnm_h267_q2": ("回归直线是 y=−2+3x。x=2 时，预测值是多少？", "4"),
    "cnm_242_q3": ("压力一定时，压强 p（Pa）与受力面积 S（m²）成反比例。当 S=0.2 时 p=500，求 S=0.5 时 p 的值。（单位：Pa）", "200"),
    "cnm_267_q2": ("二次函数 y=-x^2+6x 的最大值是多少？", "9"),
    "cnm_229_q3": ("用长 20 cm 的铁丝围成一个长方形，设一边长为 x cm，面积为 y cm²，则 y 是 x 的二次函数。依次写出它的二次项系数、一次项系数（用逗号隔开）。", "-1，10"),
    "cnm_h031_q1": ("x<0 时 f(x)=x+1，x≥0 时 f(x)=2x。求 f(−2)。", "-1"),
    "cnm_h048_q3": ("若 f(x)=2^x，f⁻¹(8) 是多少？", "3"),
    "cnm_h050_q3": ("区间 (0，4) 做一次二分后，若零点在左半边，新区间右端点是多少？", "2"),
    "cnm_h011_q2": ("全集有 8 个元素，A 有 5 个，B 有 4 个，A∩B 有 2 个。A∪B 在全集里的补集有几个元素？", "1"),
    "cnm_217_q3": ("分组 0~10、10~20、20~30 的频数依次为 3、5、2，用组中值估计这组数据的平均数是多少？", "14"),
    "cnm_h129_q2": ("数据 2，4，6，8，10 已排好，n=5。求第 20 百分位数。i=n×20% 若是整数，取第 i 个和第 i+1 个的平均数。", "3"),
    "cnm_214_q4": ("某班 6 名同学一周零花钱（元）为 10、10、15、15、20、50，平均数比中位数大多少元？", "5"),
    "cnm_313_q4": ("某班共 50 人，上学方式统计：步行 18 人，骑车 12 人，乘公交 x 人，其他 5 人。随机抽一名同学，是乘公交上学的概率是多少？（结果写成最简分数）", "3/10"),
    "cnm_h265_q3": ("最小二乘法选择直线的标准是什么？ A.残差平方和达到最小 B.残差的个数达到最小 C.斜率必须是 1 D.截距必须是 0", "A"),
    "cnm_h266_q1": ("点 (1，1)、(2，3)、(3，5)。用最小二乘公式，斜率 b 是多少？", "2"),
    "cnm_h180_q2": ("半径 5，弦心距 4。半弦长是多少？", "3"),
    "cnm_h185_q2": ("椭圆 a=5，c=3。离心率是多少？", "3/5"),
    "cnm_h195_q1": ("天线截面是 y²=16x，单位为米。焦点到顶点的距离是多少？", "4"),
    "cnm_h216_q1": ("f(x)=x²。从 2 到 2.5 的平均变化率是多少？", "9/2"),
    "cnm_h227_q1": ("f(x)=x²−2x 在 [0，3] 上的最大值是多少？", "3"),
    "cnm_h078_q1": ("温度按 y=10+8sin(ωt) 变化。最高温度是多少？", "18"),
    "cnm_h247_q1": ("机器 A 生产 3/5，次品率 1/10；机器 B 生产 2/5，次品率 1/5。已知取出的 1 件是次品，它来自 A 的概率是多少？", "3/7"),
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
    if any(not i.startswith("b7b_") for i in ids):
        errs.append("marker id 缺 b7b_ 前缀: %s" % ids)
    texts = []
    for m in re.finditer(
            r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*font-size="([\d.]+)" '
            r'text-anchor="(\w+)">([^<]+)</text>', svg):
        x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
        anchor, s = m.group(4), m.group(5)
        texts.append(s)
        if not (15 <= fs <= 18):
            errs.append("字号超出 15-18: %s (%s)" % (fs, s))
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
           "<title>补图批次7组B预览（25题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次7组B预览（25题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b7b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
