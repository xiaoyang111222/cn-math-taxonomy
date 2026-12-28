#!/usr/bin/env python3
"""P1补图批次8组B（25题）：数学（高中20＋初中5）。

构成：高中函数/模型4（细菌指数、水位一次、温度正弦、弦长反比例为初中）、
三角与向量2、立体/斜二测与二面角2、直线圆与圆锥曲线3、数列2、
导数/变化率2、优化1、计数1、概率统计4；初中函数1、统计3、概率1。
避开组A初中平面几何专题。

选题预筛（2026-12-28 逐题读 prompt/choices/answer/explanation 并核对
Mac 公开仓 figure 为空）：剔除图即答案题——位置关系判别（两圆公共点、
直线与圆）、象限/单调/奇偶结论、截距交点顶点直读、纯参数读写
（如椭圆 b、双曲线 a 的直接读数）；保留题只画题干给定构型与数值，
待求量标问号。函数图为无刻度示意形态，不标待求交点/顶点/极值数值，
曲线不按可量比例绘制并注「示意」；统计图只呈现给定数据，
均值/中位数/频率/概率结论不标注；未知柱/未知扇区用虚线且高度不按比例。

风格：100%原创自绘 SVG；只用 currentColor；字号15-18；viewBox留白；
marker id 带 b8b_ 前缀且跨图唯一；无 script/image/foreignObject/use、
无外链；立体图不可见棱虚线（本组二面角示意中棱后法向量段虚线辅助）。

运行：
    python3 fig_batch8_b.py                 # 干跑校验
    python3 fig_batch8_b.py --preview preview_b.html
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
    """像素坐标画布。"""

    def __init__(self, key, w=360, h=280):
        self.w, self.h = w, h
        self.b = []
        self.mid = "b8b_" + key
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
        self.text(340, oy + 24, xlabel, 16, "end")
        if ylabel:
            self.text(ox - 18, 46, ylabel, 16)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                'viewBox="0 0 %s %s">%s%s</svg>' % (
                    n(self.w), n(self.h),
                    self._defs if self._marker_used else "", "".join(self.b)))


# ---------------------------------------------------------------- 25 题

def f_h051_q1():
    """细菌每小时翻倍、开始100，3小时后只标问号，曲线无纵轴刻度示意。"""
    f = Fig("h051q1")
    f.axes(70, 225, "t", "")
    f.text(38, 34, "数量", 16)
    pts = []
    for i in range(61):
        t = i / 60
        pts.append((70 + 225 * t, 225 - 28 - 132 * (math.exp(2.2 * t) - 1) / (math.exp(2.2) - 1)))
    f.poly(pts, 2.6)
    f.dot(pts[0], 5)
    f.text(146, 214, "开始 100 个", 15)
    px, py = pts[-1]
    f.line((px, 225), (px, py), 1.8, dash=True, op="0.65")
    f.ring((px, py), 8)
    f.text(px, 252, "3 小时", 16)
    f.text(238, 48, "3 小时后 = ? 个", 17)
    f.text(150, 80, "每小时变为原来的 2 倍", 15)
    f.text(322, 96, "示意", 15)
    return f.svg()


def f_h054_q1():
    """水位开始20cm、每小时升3cm，水箱示意不按比例，4小时后标问号。"""
    f = Fig("h054q1")
    # 水箱：外框 + 水面（虚线为开始水位，实线为后来水位，间距不按比例）
    f.poly([(95, 55), (95, 235), (265, 235), (265, 55)], 2.6)
    f.line((95, 185), (265, 185), 2.0, dash=True, op="0.7")
    f.line((95, 128), (265, 128), 2.6)
    f.rect(95, 128, 170, 107, 0.1, fill_op="0.08")
    f.line((292, 185), (292, 128), 2.0, arrow=True)
    f.text(180, 38, "每小时上升 3 cm", 17)
    f.text(180, 212, "开始 20 cm", 16)
    f.text(180, 112, "4 小时后 = ? cm", 17)
    f.text(180, 264, "水位示意图（不按比例）", 15)
    return f.svg()


def f_h078_q2():
    """温度正弦波无刻度，只标解析式与最低温度问号。"""
    f = Fig("h078q2")
    f.axes(55, 232, "t", "y")
    mid = 145
    pts = [(65 + 255 * i / 120, mid - 66 * math.sin(2 * math.pi * i / 120)) for i in range(121)]
    f.poly(pts, 2.6)
    trough = (65 + 255 * 0.75, mid + 66)
    f.ring(trough, 8)
    f.text(trough[0], 252, "最低温度 = ?", 17)
    f.text(180, 40, "y = 10 + 8sin(ωt)（示意）", 16)
    return f.svg()


def f_h090_q1():
    """向量(3,4)分量虚线标注，模只标问号、无网格刻度。"""
    f = Fig("h090q1")
    o, p = (85, 215), (275, 82)
    f.line((55, 215), (332, 215), 1.8, arrow=True, op="0.7")
    f.line((85, 242), (85, 40), 1.8, arrow=True, op="0.7")
    f.line((p[0], 215), p, 1.8, dash=True, op="0.65")
    f.line((85, p[1]), p, 1.8, dash=True, op="0.65")
    f.line(o, p, 3.0, arrow=True)
    f.dot(o, 4)
    f.text(180, 240, "横分量 3", 16)
    f.text(48, 116, "纵", 16)
    f.text(48, 140, "分", 16)
    f.text(48, 164, "量", 16)
    f.text(48, 188, "4", 16)
    f.text(150, 122, "向量 (3，4)", 16)
    f.text(180, 40, "模 = ?", 18)
    f.text(318, 262, "示意", 15)
    return f.svg()


def f_h092_q3():
    """直角三角形外接圆，斜边a=10给定，半径R只标问号。"""
    f = Fig("h092q3")
    c = (180, 152)
    a, b = (88, 152), (272, 152)          # 斜边为直径（构型给定）
    ang = math.radians(122)
    p = (180 + 92 * math.cos(ang), 152 - 92 * math.sin(ang))  # A 严格在圆上，∠A=90°
    f.circle(c, 92)
    f.poly([a, p, b], 2.6, close=True, fill_op="0.05")
    f.right_mark(p, a, b, 13)
    f.line(c, p, 2.2, dash=True)
    f.dot(c)
    f.text(76, 176, "B", 16)
    f.text(284, 176, "C", 16)
    f.text(118, 52, "A（90°）", 16)
    f.text(180, 178, "a = 10", 17)
    f.text(180, 218, "R = ?", 17)
    f.text(180, 264, "外接圆（示意）", 15)
    return f.svg()


def f_h108_q3():
    """斜二测：纵轴方向线段直观图长3给定，原长只标问号。"""
    f = Fig("h108q3")
    o = (95, 215)
    f.line(o, (320, 215), 2.0, arrow=True)
    f.line(o, (95 + 120 * math.cos(math.radians(45)), 215 - 120 * math.sin(math.radians(45))),
           2.0, arrow=True)
    f.text(322, 240, "x′", 16)
    f.text(196, 118, "y′", 16)
    # 平行于 y′ 的线段（直观图长 3），画在右侧
    s = (202, 215)
    e = (257, 160)
    f.line(s, e, 3.2)
    f.dot(s, 4)
    f.dot(e, 4)
    f.text(262, 194, "直观图长 3", 15, "start")
    f.text(180, 52, "原图形中平行于纵轴", 16)
    f.text(180, 264, "原来的长度 = ?", 17)
    return f.svg()


def f_h137_q1():
    """袋中5红3蓝（深浅区分并文字标注），摸2个全红概率标问号。"""
    f = Fig("h137q1")
    f.poly([(105, 70), (88, 235), (272, 235), (255, 70)], 2.6)
    f.line((105, 70), (255, 70), 2.6)
    for x in (125, 177, 229):
        f.circle((x, 110), 16, 2.4, fill_op="0.55")
    for x in (140, 200):
        f.circle((x, 154), 16, 2.4, fill_op="0.55")
    for x in (125, 177, 229):
        f.circle((x, 198), 16, 2.4, fill_op="0.08")
    f.text(180, 42, "红球 5 个 · 蓝球 3 个", 17)
    f.text(180, 264, "随机摸 2 个，都是红球：P = ?", 16)
    return f.svg()


def f_h162_q5():
    """两半平面二面角示意，法向量给定，锐二面角余弦标问号，角度不按比例。"""
    f = Fig("h162q5")
    # 棱为竖线，两半平面向左右下方展开（示意）
    top, bot = (180, 70), (180, 225)
    f.poly([top, (70, 105), (70, 245), bot], 2.4, close=True, fill_op="0.03")
    f.poly([top, (292, 105), (292, 245), bot], 2.4, close=True, fill_op="0.07")
    f.line(top, bot, 3.0)
    f.line((138, 155), (72, 78), 2.6, arrow=True)
    f.line((222, 155), (290, 78), 2.6, arrow=True)
    f.text(58, 70, "n1", 16)
    f.text(306, 70, "n2", 16)
    f.text(180, 40, "n1=(1，1，0)，n2=(0，1，1)", 15)
    f.text(180, 268, "锐二面角的余弦 = ?（示意）", 16)
    return f.svg()


def f_h178_q1():
    """圆心原点、过点(3,4)，半径段标问号，坐标轴无刻度。"""
    f = Fig("h178q1")
    o = (170, 134)
    p = (236, 68)   # 在圆上示意位置，不按 3:4 精确比例量读
    f.circle(o, math.hypot(p[0] - o[0], p[1] - o[1]))
    f.line((48, 134), (328, 134), 1.8, arrow=True, op="0.7")
    f.line((170, 238), (170, 24), 1.8, arrow=True, op="0.7")
    f.line(o, p, 2.8)
    f.dot(o)
    f.dot(p, 5)
    f.text(152, 158, "O", 16)
    f.text(268, 60, "(3，4)", 17)
    f.text(227, 126, "半径 = ?", 15)
    f.text(180, 266, "圆心在原点（示意）", 15)
    return f.svg()


def f_h187_q3():
    """椭圆镜片 a=10、b=8 线段标注，c 只标问号，轴长不按比例。"""
    f = Fig("h187q3")
    cx, cy = 180, 140
    pts = [(cx + 125 * math.cos(math.radians(t)), cy + 72 * math.sin(math.radians(t)))
           for t in range(0, 361, 4)]
    f.poly(pts, 2.6, close=True, fill_op="0.05")
    f.line((55, cy), (305, cy), 1.8, dash=True, op="0.55")
    f.dot((cx, cy))
    f.dot((cx + 68, cy))
    f.dot((305, cy))
    f.text(164, 158, "O", 16)
    f.text(cx + 68, cy - 16, "焦点", 15)
    f.line((cx, cy + 92), (305, cy + 92), 1.9)
    f.line((cx, cy + 85), (cx, cy + 99), 1.9)
    f.line((305, cy + 85), (305, cy + 99), 1.9)
    f.text(242, cy + 118, "a = 10", 16)
    f.line((cx, cy), (cx, cy - 72), 1.9, dash=True, op="0.7")
    f.text(cx + 52, cy - 40, "b = 8", 16)
    f.line((cx, cy + 26), (cx + 68, cy + 26), 1.9)
    f.text(cx + 34, cy + 50, "c = ?", 17)
    f.text(180, 40, "椭圆镜片（示意）", 16)
    return f.svg()


def f_h190_q1():
    """双曲线两支与渐近线示意，a=3、b=4 标注，c 只标问号。"""
    f = Fig("h190q1")
    cx, cy = 180, 145
    f.line((45, cy), (332, cy), 1.8, arrow=True, op="0.7")
    f.line((cx, 245), (cx, 52), 1.8, arrow=True, op="0.7")
    for sgn in (1, -1):
        pts = []
        for i in range(41):
            t = -1.15 + 2.3 * i / 40
            pts.append((cx + sgn * 52 * math.cosh(t), cy - 62 * math.sinh(t)))
        f.poly(pts, 2.6)
        f.line((cx - 84, cy + sgn * 100), (cx + 84, cy - sgn * 100), 1.7, dash=True, op="0.55")
    f.dot((cx + 52, cy))
    f.dot((cx - 52, cy))
    f.line((cx, cy + 22), (cx + 52, cy + 22), 1.9)
    f.text(264, 162, "a = 3", 16)
    f.text(180, 30, "双曲线 a = 3，b = 4（示意）", 16)
    f.text(180, 264, "c = ?", 18)
    return f.svg()


def f_h202_q3():
    """等差数列 a3=8 到 a7=20 四步箭头，公差只标问号。"""
    f = Fig("h202q3")
    labels = ["a3=8", "a4", "a5", "a6", "a7=20"]
    for i, s in enumerate(labels):
        x = 42 + i * 69
        f.rect(x - 30, 118, 60, 44, 2.4, fill_op="0.07")
        f.text(x, 146, s, 15)
        if i < 4:
            f.line((x + 30, 140), (x + 69 - 30, 140), 2.2, arrow=True)
            f.text(x + 34, 112, "+d", 15)
    f.text(180, 64, "等差数列", 17)
    f.text(180, 222, "公差 d = ?", 18)
    return f.svg()


def f_h208_q3():
    """等比数列 a2=6 到 a5=48 三步乘 q 箭头，q 只标问号。"""
    f = Fig("h208q3")
    labels = ["a2=6", "a3", "a4", "a5=48"]
    for i, s in enumerate(labels):
        x = 62 + i * 80
        f.rect(x - 34, 118, 68, 44, 2.4, fill_op="0.07")
        f.text(x, 146, s, 15)
        if i < 3:
            f.line((x + 34, 140), (x + 80 - 34, 140), 2.2, arrow=True)
            f.text(x + 40, 110, "×q", 16)
    f.text(180, 64, "等比数列（q > 0）", 17)
    f.text(180, 222, "公比 q = ?", 18)
    return f.svg()


def f_h215_q3():
    """路程-时间图两端点给定，平均速度只标问号，无中间刻度。"""
    f = Fig("h215q3")
    f.axes(70, 225, "t", "")
    f.text(18, 28, "路程（米）", 15, "start")
    a, b = (70, 225), (285, 80)
    f.line(a, b, 2.8)
    f.dot(a, 5)
    f.dot(b, 5)
    f.line((285, 225), b, 1.8, dash=True, op="0.65")
    f.line((70, 80), b, 1.8, dash=True, op="0.65")
    f.text(285, 252, "5", 16)
    f.text(46, 86, "20", 16)
    f.text(218, 44, "平均速度 = ? 米/秒", 17)
    f.text(210, 198, "示意", 15)
    return f.svg()


def f_h216_q4():
    """f(x)=x² 在 x=1 附近增量 h=1，割线示意，平均变化率标问号、无纵轴刻度。"""
    f = Fig("h216q4")
    f.axes(80, 228, "x", "y")
    pts = [(80 + 220 * i / 60, 228 - 168 * (i / 60) ** 2) for i in range(61)]
    f.poly(pts, 2.6)
    p1, p2 = (185, 190), (262, 112)   # 示意位置，不按比例量读斜率
    f.line((150, 226), (300, 74), 2.2, dash=True)
    f.line((p1[0], 228), p1, 1.8, dash=True, op="0.65")
    f.line((p2[0], 228), p2, 1.8, dash=True, op="0.65")
    f.dot(p1, 5)
    f.dot(p2, 5)
    f.text(p1[0], 254, "1", 16)
    f.text(p2[0], 254, "1+h", 16)
    f.text(128, 84, "f(x) = x²", 16)
    f.text(205, 40, "h = 1，平均变化率 = ?", 16)
    return f.svg()


def f_h222_q1():
    """f(x)=x²+3x 曲线与 x=1 处切线示意（斜率不按比例），f'(1) 标问号。"""
    f = Fig("h222q1")
    f.axes(80, 228, "x", "y")
    pts = [(80 + 215 * i / 60, 228 - 175 * (i / 60) ** 1.7) for i in range(61)]
    f.poly(pts, 2.6)
    p = (205, 158)
    f.line((140, 222), (282, 82), 2.2, dash=True)
    f.line((p[0], 228), p, 1.8, dash=True, op="0.65")
    f.dot(p, 5)
    f.text(p[0], 254, "1", 16)
    f.text(132, 80, "f(x) = x² + 3x", 15)
    f.text(225, 44, "f′(1) = ?", 18)
    f.text(300, 190, "切线", 15)
    f.text(300, 214, "示意", 15)
    return f.svg()


def f_h228_q1():
    """周长20的矩形长宽相等时，面积只标问号，边长不标注。"""
    f = Fig("h228q1")
    f.rect(105, 65, 150, 150, 2.8, fill_op="0.06")
    for cx, cy in ((180, 65), (180, 215)):
        f.line((cx, cy - 7), (cx, cy + 7), 2.0)
    for cx, cy in ((105, 140), (255, 140)):
        f.line((cx - 7, cy), (cx + 7, cy), 2.0)
    f.text(180, 146, "面积 = ?", 18)
    f.text(180, 42, "矩形周长 20，长 = 宽", 17)
    f.text(180, 252, "最大面积是多少？", 16)
    return f.svg()


def f_h231_q2():
    """A到B两条路、B到C三条路的路线图，走法数只标问号。"""
    f = Fig("h231q2")
    a, b, c = (60, 145), (180, 145), (300, 145)
    def shrink(p, q, r=18):
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy)
        return (p[0] + dx / ln * r, p[1] + dy / ln * r)
    for dy in (-42, 42):
        m = (120, 145 + dy)
        f.poly([shrink(a, m), m, shrink(b, m)], 2.4)
    for dy in (-58, 0, 58):
        m = (240, 145 + dy)
        f.poly([shrink(b, m), m, shrink(c, m)], 2.4)
    for p, s in ((a, "A"), (b, "B"), (c, "C")):
        f.circle(p, 17, 2.4, fill_op="0.10")
        f.text(p[0], p[1] + 6, s, 17)
    f.text(120, 72, "2 条路", 16)
    f.text(240, 56, "3 条路", 16)
    f.text(180, 250, "A 经 B 到 C：共 ? 种走法", 17)
    return f.svg()


def f_h245_q2():
    """5红5蓝不放回依次抽2，先红后蓝树状图，概率标问号、第二步概率不标注。"""
    f = Fig("h245q2")
    root = (55, 149)
    r1, b1 = (155, 94), (155, 204)
    f.line(root, r1, 2.2)
    f.line(root, b1, 2.2)
    f.dot(root, 5)
    f.text(55, 121, "第 1 次", 15)
    f.text(120, 84, "红", 16)
    f.text(120, 228, "蓝", 16)
    ends = [(272, 66, "红", False), (272, 120, "蓝", True),
            (272, 178, "红", False), (272, 232, "蓝", False)]
    for (x, y, s, hot), st in zip(ends, [r1, r1, b1, b1]):
        f.line(st, (x - 24, y), 2.0)
        if hot:
            f.ring((x, y - 6), 20, 2.0)
        f.text(x, y, s, 16)
    f.text(180, 26, "5 红 5 蓝，不放回抽 2 个", 16)
    f.text(180, 268, "先红后蓝：P = ?", 17)
    return f.svg()


def f_h252_q1():
    """X分布列条形图（概率给定），均值只标问号。"""
    f = Fig("h252q1")
    base = 215
    f.line((55, base), (332, base), 2.0, arrow=True)
    f.line((55, base), (55, 42), 2.0, arrow=True)
    f.text(34, 54, "P", 16)
    bars = [("X=1", "1/2", 130), ("X=2", "1/3", 87), ("X=3", "1/6", 43)]
    for i, (lab, prob, h) in enumerate(bars):
        x = 82 + i * 82
        f.rect(x, base - h, 54, h, 2.4, fill_op="0.10")
        f.text(x + 27, base - h - 12, prob, 16)
        f.text(x + 27, base + 26, lab, 16)
    f.text(180, 268, "均值 E(X) = ?", 17)
    return f.svg()


def f_210_q4():
    """弦长-频率反比例示意，给定点(60,200)，f=300处弦长标问号、无刻度比例。"""
    f = Fig("210q4")
    f.axes(88, 228, "弦长 L（cm）", "")
    f.text(18, 28, "频率 f（Hz）", 15, "start")
    pts = []
    for i in range(61):
        t = i / 60
        x = 95 + 215 * t
        y = 70 + 138 * (1 - math.exp(-2.4 * t)) / (1 - math.exp(-2.4))
        pts.append((x, y))
    f.poly(pts, 2.6)
    given = (225, 70 + 138 * (1 - math.exp(-2.4 * 130 / 215)) / (1 - math.exp(-2.4)))
    f.dot(given, 5)
    f.text(262, given[1] - 34, "L=60", 15)
    f.text(262, given[1] - 14, "f=200", 15)
    px, py = 150, 70 + 138 * (1 - math.exp(-2.4 * 55 / 215)) / (1 - math.exp(-2.4))
    f.line((px, 228), (px, py), 1.8, dash=True, op="0.65")
    f.line((88, py), (px, py), 1.8, dash=True, op="0.65")
    f.text(44, py + 5, "300", 16)
    f.ring((px, py), 8)
    f.text(px, 254, "L = ?", 16)
    f.text(300, 60, "示意", 15)
    return f.svg()


def f_213_q4():
    """已排序6个数据点列（位置不按数值比例），中位数8给定，a标问号。"""
    f = Fig("213q4")
    vals = ["3", "5", "7", "a", "10", "12"]
    f.line((42, 150), (332, 150), 2.0, arrow=True)
    for i, s in enumerate(vals):
        x = 66 + i * 48
        if s == "a":
            f.ring((x, 150), 11, 2.4)
        else:
            f.dot((x, 150), 6)
        f.text(x, 118, "第%d个" % (i + 1), 15)
        f.text(x, 190, s, 17)
    f.text(180, 64, "已按从小到大排列（示意）", 16)
    f.text(180, 240, "中位数是 8，a = ?", 17)
    return f.svg()


def f_285_q4():
    """袋中3红球与若干白球（白球个数不画实数、虚线示意），P(红)=1/4给定。"""
    f = Fig("285q4")
    f.poly([(105, 70), (88, 235), (272, 235), (255, 70)], 2.6)
    f.line((105, 70), (255, 70), 2.6)
    for i in range(3):
        f.circle((132 + i * 48, 125), 19, 2.4, fill_op="0.55")
    f.circle((150, 184), 19, 2.2, dash=True)
    f.circle((212, 184), 19, 2.2, dash=True)
    f.text(180, 222, "白球 ? 个", 15)
    f.text(180, 42, "红球 3 个，P（红球）= 1/4", 16)
    f.text(180, 264, "袋中白球有多少个？", 16)
    return f.svg()


def f_297_q4():
    """60个数据5组频数条形图，第五组虚线未知柱（高度不按比例），频率标问号。"""
    f = Fig("297q4")
    base = 212
    f.line((48, base), (336, base), 2.0, arrow=True)
    f.line((48, base), (48, 46), 2.0, arrow=True)
    f.text(180, 34, "共 60 个数据，分 5 组", 16)
    bars = [("第1组", 6), ("第2组", 15), ("第3组", 21), ("第4组", 12), ("第5组", None)]
    for i, (lab, v) in enumerate(bars):
        x = 62 + i * 56
        if v is None:
            f.rect(x, base - 74, 42, 74, 2.4, dash=True)
            f.text(x + 21, base - 34, "?", 18)
        else:
            h = v * 6
            f.rect(x, base - h, 42, h, 2.4, fill_op="0.10")
            f.text(x + 21, base - h - 12, str(v), 16)
        f.text(x + 21, base + 26, lab, 15)
    f.text(180, 266, "第五组的频率 = ?（示意）", 16)
    return f.svg()


def f_313_q1():
    """血型人数条形图（给定数据），随机抽O型概率只标问号。"""
    f = Fig("313q1")
    base = 212
    f.line((52, base), (336, base), 2.0, arrow=True)
    f.line((52, base), (52, 44), 2.0, arrow=True)
    f.text(180, 34, "血型统计（人）", 17)
    bars = [("A 型", 20), ("B 型", 15), ("O 型", 10), ("AB 型", 5)]
    for i, (lab, v) in enumerate(bars):
        x = 72 + i * 68
        h = v * 7
        f.rect(x, base - h, 48, h, 2.4, fill_op="0.16" if lab == "O 型" else "0.07")
        f.text(x + 24, base - h - 12, str(v), 16)
        f.text(x + 24, base + 26, lab, 15)
    f.text(180, 266, "随机抽一名，是 O 型：P = ?", 16)
    return f.svg()


FIGURES = {
    "cnm_h051_q1": f_h051_q1,
    "cnm_h054_q1": f_h054_q1,
    "cnm_h078_q2": f_h078_q2,
    "cnm_h090_q1": f_h090_q1,
    "cnm_h092_q3": f_h092_q3,
    "cnm_h108_q3": f_h108_q3,
    "cnm_h137_q1": f_h137_q1,
    "cnm_h162_q5": f_h162_q5,
    "cnm_h178_q1": f_h178_q1,
    "cnm_h187_q3": f_h187_q3,
    "cnm_h190_q1": f_h190_q1,
    "cnm_h202_q3": f_h202_q3,
    "cnm_h208_q3": f_h208_q3,
    "cnm_h215_q3": f_h215_q3,
    "cnm_h216_q4": f_h216_q4,
    "cnm_h222_q1": f_h222_q1,
    "cnm_h228_q1": f_h228_q1,
    "cnm_h231_q2": f_h231_q2,
    "cnm_h245_q2": f_h245_q2,
    "cnm_h252_q1": f_h252_q1,
    "cnm_210_q4": f_210_q4,
    "cnm_213_q4": f_213_q4,
    "cnm_285_q4": f_285_q4,
    "cnm_297_q4": f_297_q4,
    "cnm_313_q1": f_313_q1,
}

# META 仅供预览（题干与答案取自 Mac 公开仓 questions.json，2026-12-28 核对无 figure）
META = {
    "cnm_h051_q1": ("某种细菌每小时数量变为原来的 2 倍，开始有 100 个。3 小时后有多少个？", "800"),
    "cnm_h054_q1": ("水位每小时上升 3 厘米，开始时 20 厘米。4 小时后按一次模型是多少厘米？", "32"),
    "cnm_h078_q2": ("温度按 y=10+8sin(ωt) 变化。最低温度是多少？", "2"),
    "cnm_h090_q1": ("求向量 (3，4) 的模。", "5"),
    "cnm_h092_q3": ("A=90°，a=10。外接圆半径 R 满足 2R=a/sinA。R 是多少？", "5"),
    "cnm_h108_q3": ("原图形里平行于纵轴的线段在直观图上长 3。它原来的长度是多少？", "6"),
    "cnm_h137_q1": ("袋中 5 红 3 蓝，共 8 个球，随机摸 2 个。摸到 2 个红球的概率是多少？", "5/14"),
    "cnm_h162_q5": ("两个半平面的法向量是 n1=(1，1，0)、n2=(0，1，1)。它们所成锐二面角的余弦值是多少？", "1/2"),
    "cnm_h178_q1": ("圆心在原点，圆经过 (3，4)。半径是多少？", "5"),
    "cnm_h187_q3": ("椭圆镜片 a=10，b=8。离心率的分子 c 是多少？", "6"),
    "cnm_h190_q1": ("双曲线 a=3，b=4。c 等于多少？", "5"),
    "cnm_h202_q3": ("等差数列 a_3=8，a_7=20。公差是多少？", "3"),
    "cnm_h208_q3": ("等比数列 a_2=6，a_5=48，公比为正。公比是多少？", "2"),
    "cnm_h215_q3": ("路程从 t=0 的 0 米变为 t=5 的 20 米。平均速度是多少？", "4"),
    "cnm_h216_q4": ("f(x)=x² 在 x=1 附近，增量 h=1 时平均变化率是多少？", "3"),
    "cnm_h222_q1": ("f(x)=x²+3x。f'(1) 等于多少？", "5"),
    "cnm_h228_q1": ("矩形周长是 20。当长和宽相等时面积最大。这个最大面积是多少？", "25"),
    "cnm_h231_q2": ("从 A 到 B 有 2 条路，从 B 到 C 有 3 条路。从 A 经过 B 到 C，有多少种走法？", "6"),
    "cnm_h245_q2": ("袋中 5 个红球、5 个蓝球，共 10 个。不放回地依次抽 2 个。先红后蓝的概率是多少？", "5/18"),
    "cnm_h252_q1": ("X 取值 1、2、3，概率分别是 1/2、1/3、1/6。X 的均值是多少？", "5/3"),
    "cnm_210_q4": ("某弦长 60 cm 时频率为 200 Hz。若弦长与频率的乘积为定值，则频率为 300 Hz 时弦长是多少 cm？", "40"),
    "cnm_213_q4": ("6 个数据 3、5、7、a、10、12 已按从小到大排列，中位数是 8，求 a。", "9"),
    "cnm_285_q4": ("袋中有 3 个红球和若干个白球（球除颜色外完全相同），随机摸出一个球，摸到红球的概率为 1/4，则袋中有多少个白球？", "9"),
    "cnm_297_q4": ("60 个数据分成 5 组，前四组的频数依次为 6、15、21、12，第五组的频率是多少？（写成小数）", "0.1"),
    "cnm_313_q1": ("某班血型统计：A 型 20 人、B 型 15 人、O 型 10 人、AB 型 5 人。随机抽一名同学，是 O 型的概率是多少？（结果写成最简分数）", "1/5"),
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
    if any(not i.startswith("b8b_") for i in ids):
        errs.append("marker id 缺 b8b_ 前缀: %s" % ids)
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
    assert set(META) == set(FIGURES), "META 与 FIGURES 不一致"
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
           "<title>补图批次8组B预览（25题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次8组B预览（25题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b8b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
