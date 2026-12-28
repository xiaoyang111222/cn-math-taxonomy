#!/usr/bin/env python3
"""P1补图批次10组B（15题）：高中数学（函数/三角/向量/复数/立几/解析几何/数列/概率）。

选题（2026-12-28 经 mac-ssh 只读核对 Mac ~/cn-math-taxonomy/data/
questions.json）：15题均为 cnm_h* 高中题、当前 figure 为空、选项亦无图
（均为 numeric 题）。逐题读 prompt/answer 后预筛：剔除图即答案（交点个数、
位置关系判别、象限/奇偶/单调结论、渐近线与焦点顶点纯读数、正态胖瘦）、
按比例可量出答案、多解被单图定死、纯公式计算与答案等于给定量的题
（如斜边 c=6 求 c/sinC、直观图原长6求图上长）；保留题只画题干给定构型
与数值，待求量标 ?。坐标/曲线图无可量刻度、示意失真（边长比、角度、
斜率、焦点位置均不按比例），立体图不可见棱用虚线。

风格：100%原创自绘 SVG；只用 currentColor；字号15-18；viewBox留白；
marker id 带 b10b_ 前缀且跨图唯一；无 script/image/foreignObject/use、
无外链。

运行：
    python3 fig_batch10_b.py                 # 干跑校验
    python3 fig_batch10_b.py --preview preview_b.html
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


class Fig:
    def __init__(self, key, w=360, h=280):
        self.w, self.h = w, h
        self.b = []
        self.mid = "b10b_" + key
        self._marker_used = False
        self._defs = (
            '<defs><marker id="%s" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" '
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

    def poly(self, pts, sw=2.6, dash=False, close=False, fill_op=None, op=None):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        if fill_op is not None:
            self.b.append('<path d="%s" fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (d, fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if op is not None:
            extra += ' stroke-opacity="%s"' % op
        self.b.append(
            '<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" '
            'stroke-linejoin="round" stroke-linecap="round"%s/>' % (d, n(sw), extra))

    def arc(self, c, r, a0, a1, sw=2.2, dash=False):
        pts = [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / 40)),
                c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / 40)))
               for i in range(41)]
        self.poly(pts, sw, dash)

    def circle(self, c, r, sw=2.6, dash=False, fill_op=None):
        if fill_op is not None:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor" '
                          'fill-opacity="%s" stroke="none"/>' % (n(c[0]), n(c[1]), n(r), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"%s/>' % (n(c[0]), n(c[1]), n(r), n(sw), extra))

    def ellipse(self, c, rx, ry, sw=2.6, fill_op=None):
        pts = [(c[0] + rx * math.cos(math.radians(t)), c[1] + ry * math.sin(math.radians(t)))
               for t in range(0, 361, 4)]
        self.poly(pts, sw, close=True, fill_op=fill_op)

    def rect(self, x, y, w, h, sw=2.4, fill_op=None, dash=False):
        if fill_op is not None:
            self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" '
                          'fill-opacity="%s" stroke="none"/>' % (n(x), n(y), n(w), n(h), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s"%s/>' % (n(x), n(y), n(w), n(h), n(sw), extra))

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

    def axes(self, ox=70, oy=225, xlabel="x", ylabel="y"):
        self.line((ox - 28, oy), (332, oy), 2.0, arrow=True)
        self.line((ox, oy + 18), (ox, 36), 2.0, arrow=True)
        self.text(338, oy + 26, xlabel, 16, "end")
        if ylabel:
            if len(ylabel) > 1:
                self.text(ox - 10, 48, ylabel, 16, "end")
            else:
                self.text(ox - 18, 46, ylabel, 16)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                'viewBox="0 0 %s %s">%s%s</svg>' % (
                    n(self.w), n(self.h),
                    self._defs if self._marker_used else "", "".join(self.b)))


# ---------------------------------------------------------------- 15 题

def f_h031_q2():
    """分段函数两支，x=3 处函数值标?；无纵轴刻度、斜率示意失真。"""
    f = Fig("h031q2")
    f.axes(150, 200, "x", "y")
    f.line((52, 182), (143.4, 152.2), 2.6)      # x<0 支，停在空心圆边缘
    f.ring((150, 150), 7)                        # 左支端点不取
    f.line((150, 200), (290, 80), 2.6)           # x≥0 支
    f.dot((150, 200), 5)
    p = (240, 122.9)                             # 严格落在右支上，定义域内实点
    f.line((240, 200), p, 1.8, dash=True, op="0.65")
    f.dot(p, 5.5)
    f.text(240, 226, "x = 3", 16)
    f.text(88, 128, "x<0：f(x)=x+1", 15)
    f.text(262, 58, "x≥0：f(x)=2x", 15)
    f.text(180, 264, "f(3) = ?（示意）", 17)
    return f.svg()


def f_h049_q3():
    """抛物线与 x 轴两交点标零点、和标?；无刻度、交点位置失真。
    图内不写方程系数（给定系数与答案同值，避免答案数值进图）。"""
    f = Fig("h049q3")
    f.axes(70, 190, "x", "y")
    pts = []
    for i in range(61):
        x = 90 + 210 * i / 60
        pts.append((x, 225 - 155 * ((x - 195) / 105) ** 2))
    f.poly(pts, 2.6)
    f.dot((145.1, 190), 5)
    f.dot((244.9, 190), 5)
    f.text(112, 218, "零点 x₁", 15)
    f.text(286, 218, "零点 x₂", 15)
    f.text(180, 42, "二次函数 f(x)（示意）", 16)
    f.text(180, 260, "两零点之和 x₁+x₂ = ?", 17)
    return f.svg()


def f_h057_q2():
    """扇形半径与弧长同标 r，圆心角标?弧度；角度画小失真防量图。"""
    f = Fig("h057q2")
    c = (105, 205)
    a0, a1, r = -78, -40, 132                   # 38°，与真实 1 弧度失真
    p0 = (c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0)))
    p1 = (c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1)))
    f.poly([c, p0], 2.6)
    f.poly([c, p1], 2.6)
    f.arc(c, r, a0, a1, 2.8)
    f.arc(c, 42, a0, a1, 2.0)
    f.dot(c, 4.5)
    f.text(88, 128, "r", 17)
    f.text(174, 178, "r", 17)
    f.text(188, 72, "弧长 = r", 16)
    f.text(138, 150, "θ = ?", 15)
    f.text(180, 42, "半径等于弧长（示意）", 16)
    f.text(180, 258, "圆心角 θ = ? 弧度", 17)
    return f.svg()


def f_h062_q2():
    """直角三角形对边3、斜边5、sinθ给定，25cos²θ标?；边长比失真。"""
    f = Fig("h062q2")
    a, c, b = (80, 220), (280, 220), (280, 130)  # 对边/斜边比故意不按3:5
    f.poly([a, c, b], 2.8, close=True, fill_op="0.05")
    f.right_mark(c, a, b, 14)
    f.arc(a, 40, -24.2, 0)
    f.text(138, 208, "θ", 17)
    f.text(306, 180, "3", 17)
    f.text(168, 158, "5", 17)
    f.text(180, 56, "sinθ = 3/5（示意）", 17)
    f.text(180, 262, "25cos²θ = ?", 17)
    return f.svg()


def f_h095_q1():
    """平行四边形两邻边向量给定，数量积标?；夹角画成非直角失真，
    不暗示垂直结论。"""
    f = Fig("h095q1")
    o, a, b = (90, 150), (230, 110), (165, 220)
    d = (305, 180)
    f.poly([o, a, d, b], 2.2, close=True, fill_op="0.05", op="0.75")
    f.line(o, a, 2.8, arrow=True)
    f.line(o, b, 2.8, arrow=True)
    f.dot(o, 4.5)
    f.text(160, 92, "(2，1)", 16)
    f.text(104, 206, "(1，−2)", 16)
    f.text(180, 48, "平行四边形的两条邻边向量", 16)
    f.text(180, 262, "两向量的数量积 = ?（示意）", 16)
    return f.svg()


def f_h098_q1():
    """复平面上点3+4i到原点距离标?；坐标无刻度、距离失真。"""
    f = Fig("h098q1")
    f.axes(90, 215, "实轴", "虚轴")
    p = (240, 105)                               # dx:dy 与 3:4 失真
    f.line((90, 215), p, 2.8)
    f.line(p, (240, 215), 1.8, dash=True, op="0.65")
    f.line(p, (90, 105), 1.8, dash=True, op="0.65")
    f.dot((90, 215), 4.5)
    f.dot(p, 5.5)
    f.text(252, 92, "3+4i", 17, "start")
    f.text(140, 140, "模 = ?", 16)
    f.text(196, 42, "复平面（示意）", 16)
    f.text(180, 262, "|3+4i| = ?", 17)
    return f.svg()


def f_h147_q1():
    """空间向量三坐标分量作长方体棱、体对角线标?；棱长比例失真，
    不可见棱虚线。"""
    f = Fig("h147q1")
    o, x, y, z = (80, 215), (210, 215), (132, 185), (80, 95)
    xy, xz, yz, p = (262, 185), (210, 95), (132, 65), (262, 65)
    for a, b in ((o, x), (x, xy), (xy, p), (p, yz), (yz, z), (z, xz),
                  (xz, p), (x, xz), (z, o)):
        f.line(a, b, 2.0, op="0.7")
    for a, b in ((o, y), (y, xy), (y, yz)):     # 不可见棱
        f.line(a, b, 2.0, dash=True, op="0.7")
    f.line(o, p, 3.0, arrow=True)
    f.dot(o, 4.5)
    f.dot(p, 5)
    f.text(145, 240, "2", 16)
    f.text(108, 212, "3", 16)
    f.text(56, 158, "6", 16)
    f.text(180, 26, "a = (2，3，6)", 16)
    f.text(180, 266, "|a| = ?（示意）", 17)
    return f.svg()


def f_h163_q5():
    """过原点平面、法向量与点P给定，垂线段距离标?；距离失真。"""
    f = Fig("h163q5", h=286)
    f.poly([(60, 200), (200, 155), (315, 200), (175, 245)], 2.6,
           close=True, fill_op="0.07")
    o = (140, 195)
    f.dot(o, 4.5)
    f.text(140, 218, "原点", 15)
    f.line(o, (140, 105), 2.4, arrow=True)
    f.text(140, 88, "n=(1，2，2)", 15)
    p, q = (242, 74), (242, 200)
    f.line(p, q, 2.6, dash=True)
    f.dot(p, 5.5)
    f.dot(q, 4)
    f.right_mark(q, p, (305, 200), 11)
    f.text(262, 64, "P(3，3，3)", 15, "start")
    f.text(292, 132, "距离 = ?", 15)
    f.text(180, 36, "平面过原点（示意）", 16)
    f.text(180, 272, "P 到平面的距离 = ?", 16)
    return f.svg()


def f_h173_q2():
    """两点坐标给定，距离标?；无刻度、坐标差比例失真。"""
    f = Fig("h173q2")
    f.axes(80, 210, "x", "y")
    a, b = (80, 210), (215, 70)                  # dx:dy 与 5:12 失真
    f.line(a, b, 2.8)
    f.line(b, (215, 210), 1.8, dash=True, op="0.65")
    f.line(b, (80, 70), 1.8, dash=True, op="0.65")
    f.dot(a, 5)
    f.dot(b, 5.5)
    f.text(52, 232, "(0，0)", 15)
    f.text(228, 62, "(5，12)", 16, "start")
    f.text(118, 128, "距离 = ?", 16)
    f.text(180, 266, "两点间的距离（示意）", 15)
    return f.svg()


def f_h178_q2():
    """圆心与圆上点给定，半径虚线、r²标?；半径长失真无刻度。"""
    f = Fig("h178q2")
    f.axes(120, 190, "x", "y")
    c = (156, 146)                               # 距 y 轴 36 < 距 x 轴 44 < r=62, 交两轴
    f.circle(c, 62, 2.6, fill_op="0.05")
    p = (156, 84)                                # 严格在圆上（正上方）
    f.line(c, p, 2.2, dash=True)
    f.line((161, 146), (226, 148), 1.8, op="0.65")  # 圆心标注引线
    f.dot(c, 4.5)
    f.dot(p, 5.5)
    f.text(170, 80, "(1，5)", 16, "start")
    f.text(230, 152, "圆心 (1，2)", 15, "start")
    f.text(168, 122, "r", 17)
    f.text(222, 40, "圆 (x−1)²+(y−2)²=r²", 16)
    f.text(180, 266, "r² = ?（示意）", 17)
    return f.svg()


def f_h183_q4():
    """椭圆a=5、焦点在x轴，点到两焦点距离和标?；轴长失真。"""
    f = Fig("h183q4")
    c = (180, 148)
    f.ellipse(c, 125, 70, 2.6, fill_op="0.05")
    f.line((55, 148), (305, 148), 1.7, dash=True, op="0.55")
    f1, f2, p = (125, 148), (235, 148), (260, 94)  # p 严格在椭圆上
    f.line(p, f1, 2.2)
    f.line(p, f2, 2.2)
    f.dot(f1, 4.5)
    f.dot(f2, 4.5)
    f.dot(p, 5.5)
    f.text(125, 174, "焦点", 15)
    f.text(235, 174, "焦点", 15)
    f.text(274, 88, "点", 15)
    f.text(180, 42, "椭圆 a = 5，焦点在 x 轴上", 16)
    f.text(180, 260, "点到两焦点的距离之和 = ?（示意）", 16)
    return f.svg()


def f_h188_q2():
    """双曲线点到两焦点距离差绝对值6给定，a标?；两支位置失真。"""
    f = Fig("h188q2")
    cx, cy = 180, 148
    f.line((42, cy), (330, cy), 1.7, arrow=True, op="0.65")
    for sgn in (1, -1):
        pts = [(cx + sgn * 55 * math.cosh(-1.05 + 2.1 * i / 40),
                cy - 60 * math.sinh(-1.05 + 2.1 * i / 40)) for i in range(41)]
        f.poly(pts, 2.6)
    f1, f2 = (105, cy), (255, cy)
    p = (249, 99.5)                              # 严格在右支上
    f.line(p, f1, 2.0, op="0.8")
    f.line(p, f2, 2.0, op="0.8")
    f.dot(f1, 4.5)
    f.dot(f2, 4.5)
    f.dot(p, 5.5)
    f.text(92, 174, "焦点", 15)
    f.text(274, 174, "焦点", 15)
    f.text(232, 86, "点", 15)
    f.text(180, 42, "距离之差的绝对值 = 6", 16)
    f.text(180, 248, "a = ?（示意）", 17)
    return f.svg()


def f_h193_q4():
    """抛物线顶点原点、焦点(3,0)给定，2p标?；焦点位置失真。"""
    f = Fig("h193_q4")
    f.axes(110, 145, "x", "y")                   # x 轴即对称轴
    pts = [(110 + 170 * (i / 40 * 2 - 1) ** 2, 60 + 170 * i / 40)
           for i in range(41)]                   # y=60..230 关于 145 对称, 顶点 (110,145)
    f.poly(pts, 2.6)
    foc = (185, 145)                             # 焦点严格落在 x 轴上
    f.dot(foc, 5.5)
    f.dot((110, 145), 4.5)
    f.text(192, 174, "焦点 (3，0)", 15)
    f.text(86, 168, "顶点", 15)
    f.text(215, 36, "开口向右的抛物线（示意）", 16)
    f.text(180, 264, "2p = ?", 17)
    return f.svg()


def f_h206_q2():
    """剧场6排、首排20、每排多2，总数标?；排宽示意、不画座位数。"""
    f = Fig("h206_q2")
    for i in range(6):
        w = 128 + i * 22
        x = 180 - w / 2
        y = 58 + i * 29
        f.rect(x, y, w, 24, 2.2, fill_op="0.12" if i in (0, 5) else "0.05")
    f.text(180, 75, "第 1 排 20 个", 15)
    f.text(180, 220, "第 6 排", 15)
    f.text(180, 38, "往后每排多 2 个座位", 16)
    f.text(180, 258, "前 6 排一共 ? 个（示意）", 16)
    return f.svg()


def f_h246_q1():
    """两箱红白球构成给定、等可能选箱抽球，红球概率标?；
    只呈给定构成、不标结论。"""
    f = Fig("h246_q1")
    f.text(180, 38, "等可能地先选一箱", 16)
    # 甲箱：2 红（实心）1 白（空心）；乙箱：1 红 2 白
    for x, lab, reds in ((45, "甲箱：2 红 1 白", 2), (200, "乙箱：1 红 2 白", 1)):
        f.rect(x, 78, 115, 88, 2.6, fill_op="0.05")
        f.line((180, 50), (x + 57, 78), 2.0, arrow=True, op="0.8")
        for i in range(3):
            cx = x + 28 + i * 30
            if i < reds:
                f.dot((cx, 122), 11)
            else:
                f.circle((cx, 122), 11, 2.4)
        f.text(x + 57, 192, lab, 15)
    f.text(180, 232, "再从该箱抽 1 球", 16)
    f.text(180, 264, "抽到红球的概率 P = ?（示意）", 17)
    return f.svg()


FIGURES = {
    "cnm_h031_q2": f_h031_q2,
    "cnm_h049_q3": f_h049_q3,
    "cnm_h057_q2": f_h057_q2,
    "cnm_h062_q2": f_h062_q2,
    "cnm_h095_q1": f_h095_q1,
    "cnm_h098_q1": f_h098_q1,
    "cnm_h147_q1": f_h147_q1,
    "cnm_h163_q5": f_h163_q5,
    "cnm_h173_q2": f_h173_q2,
    "cnm_h178_q2": f_h178_q2,
    "cnm_h183_q4": f_h183_q4,
    "cnm_h188_q2": f_h188_q2,
    "cnm_h193_q4": f_h193_q4,
    "cnm_h206_q2": f_h206_q2,
    "cnm_h246_q1": f_h246_q1,
}

# META 仅供预览（题干与答案取自 Mac 公开仓 questions.json，2026-12-28 核对无 figure）
META = {
    "cnm_h031_q2": ("x<0 时 f(x)=x+1，x≥0 时 f(x)=2x。求 f(3)。", "6"),
    "cnm_h049_q3": ("f(x)=x²−5x+6 的零点之和是多少？", "5"),
    "cnm_h057_q2": ("半径等于弧长时，圆心角是多少弧度？", "1"),
    "cnm_h062_q2": ("sinθ=3/5，求 25cos²θ。", "16"),
    "cnm_h095_q1": ("平行四边形邻边向量为 (2，1) 和 (1，−2)。它们的数量积是多少？", "0"),
    "cnm_h098_q1": ("复数 3+4i 的模是多少？", "5"),
    "cnm_h147_q1": ("a=(2，3，6)。|a| 等于多少？", "7"),
    "cnm_h163_q5": ("平面过原点，法向量 n=(1，2，2)，点 P(3，3，3)。P 到该平面的距离是多少？", "5"),
    "cnm_h173_q2": ("(0，0) 与 (5，12) 的距离是多少？", "13"),
    "cnm_h178_q2": ("圆 (x−1)²+(y−2)²=r² 经过 (1，5)。r² 等于多少？", "9"),
    "cnm_h183_q4": ("焦点在 x 轴上，a=5。椭圆上的点到两焦点的距离之和是多少？", "10"),
    "cnm_h188_q2": ("双曲线上的点到两焦点距离之差的绝对值是 6。2a=6 时，a 是多少？", "3"),
    "cnm_h193_q4": ("焦点为 (3，0)、顶点在原点且开口向右的抛物线，2p 等于多少？", "12"),
    "cnm_h206_q2": ("剧场第 1 排 20 个座位，往后每排多 2 个。前 6 排一共多少个座位？", "150"),
    "cnm_h246_q1": ("甲箱有 2 个红球、1 个白球，乙箱有 1 个红球、2 个白球。等可能地先选一箱，再从该箱抽 1 球。抽到红球的概率是多少？", "1/2"),
}

# 答案 token 不得作为独立数值出现在图内文本（给定数值中的子串不算，
# 用数字边界正则判定）
ANSWER_TOKENS = {qid: [ans] for qid, (_p, ans) in META.items()}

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
    if any(not i.startswith("b10b_") for i in ids):
        errs.append("marker id 缺 b10b_ 前缀: %s" % ids)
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
    if not any("?" in s for s in texts):
        errs.append("待求量未标 ?")
    joined = " ".join(texts)
    for tok in ANSWER_TOKENS.get(qid, []):
        if re.search(r"(?<![0-9/.])" + re.escape(tok) + r"(?![0-9/.])", joined):
            errs.append("答案 token 泄漏进图内: %s" % tok)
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
    assert len(out) == 15, len(out)
    assert set(META) == set(FIGURES) == set(ANSWER_TOKENS), "META/ANSWER_TOKENS 与 FIGURES 不一致"
    return out


def write_preview(path, out):
    cards = []
    for qid in FIGURES:
        prompt, answer = META[qid]
        cards.append(
            '<section style="border:1px solid #999;border-radius:10px;'
            'padding:14px;margin:14px 0;color:#222;background:#fff">'
            "<h3>%s</h3><p>%s</p><p>答案：%s</p>"
            '<div style="width:360px;max-width:100%%;color:#222">%s</div></section>'
            % (html.escape(qid), html.escape(prompt), html.escape(answer), out[qid]))
    doc = ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
           "<title>补图批次10组B预览（15题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次10组B预览（15题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b10b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox/answer-token checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
