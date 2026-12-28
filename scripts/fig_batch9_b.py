#!/usr/bin/env python3
"""P1补图批次9组B（25题）：高中数学（函数/三角/圆锥/立几/数列/导数/统计概率）。

选题（2026-12-28 经 mac-ssh 只读核对 Mac ~/cn-math-taxonomy/data/
questions.json 与 topics.json）：25题均为 cnm_h* 高中题、当前 figure 为空，
且不在批次1-8已选ID中。逐题读 prompt/answer 后预筛：剔除图即答案、
纯读截距/交点/顶点、位置关系判别、象限单调奇偶结论、纯参数直读、
多解未定死与纯公式选择题；保留题只画题干给定构型与数值，待求量标 ?。
坐标/曲线图无可量刻度、示意失真（边长比、角度、斜率、顶点位置均不按
比例），统计图只呈现给定数据、结论不标注，未知量不按比例绘制。

风格：100%原创自绘 SVG；只用 currentColor；字号15-18；viewBox留白；
marker id 带 b9b_ 前缀且跨图唯一；无 script/image/foreignObject/use、
无外链；立体图不可见/辅助线用虚线。

运行：
    python3 fig_batch9_b.py                 # 干跑校验
    python3 fig_batch9_b.py --preview preview_b.html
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
        self.mid = "b9b_" + key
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
            self.text(ox - 18, 46, ylabel, 16)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" role="img" '
                'viewBox="0 0 %s %s">%s%s</svg>' % (
                    n(self.w), n(self.h),
                    self._defs if self._marker_used else "", "".join(self.b)))


# ---------------------------------------------------------------- 25 题

def f_h051_q2():
    """s=40t 匀速，3小时路程标?；直线无纵轴刻度、斜率示意失真。"""
    f = Fig("h051q2")
    f.axes(70, 208, "t", "")
    f.text(80, 44, "路程 s", 15, "start")
    f.line((70, 208), (268, 92), 2.8)
    f.dot((70, 208), 5)
    f.ring((268, 92), 8)
    f.line((268, 208), (268, 92), 1.8, dash=True, op="0.65")
    f.text(268, 232, "3 小时", 16)
    f.text(150, 70, "s = 40t（匀速）", 16)
    f.text(180, 266, "路程 = ?（示意）", 17)
    return f.svg()


def f_h052_q2():
    """N=5·2^t，t=4 值标?；指数曲线无纵轴刻度示意。"""
    f = Fig("h052q2")
    f.axes(70, 208, "t", "")
    f.text(30, 32, "N", 16, "start")
    pts = [(70 + 215 * i / 60, 208 - 26 - 121 * (math.exp(2.1 * i / 60) - 1) / (math.exp(2.1) - 1))
           for i in range(61)]
    f.poly(pts, 2.6)
    f.ring(pts[-1], 8)
    f.line((285, 208), pts[-1], 1.8, dash=True, op="0.65")
    f.text(285, 232, "t = 4", 16)
    f.text(160, 64, "N = 5·2^t", 17)
    f.text(180, 266, "t = 4 时 N = ?（示意）", 16)
    return f.svg()


def f_h054_q2():
    """藻类开始6单位、每天翻倍，3天后标?；水面/数量无刻度示意。"""
    f = Fig("h054q2")
    # 水体贴合梯形内壁的无描边多边形（先填后描，免漏角/盖边）
    f.b.append('<path d="M 91.4 150 L 88 232 L 272 232 L 268.6 150 Z" '
               'fill="currentColor" fill-opacity="0.10" stroke="none"/>')
    f.poly([(95, 62), (88, 232), (272, 232), (265, 62)], 2.6)
    f.line((95, 62), (265, 62), 2.6)
    f.line((92, 150), (268, 150), 2.4)
    for x, y in ((130, 190), (180, 178), (228, 196), (155, 214), (210, 218), (105, 206)):
        f.circle((x, y), 10, 2.0, fill_op="0.35")
    f.text(180, 40, "开始 6 单位，每天变为 2 倍", 16)
    f.text(180, 122, "3 天后 = ? 单位", 17)
    f.text(180, 264, "藻类数量示意（不按比例）", 15)
    return f.svg()


def f_h022_q1():
    """x+y=10、x,y为正，xy最大值标?；矩形边长示意失真、非正方形。"""
    f = Fig("h022q1")
    f.rect(78, 78, 204, 118, 2.8, fill_op="0.06")
    f.text(180, 144, "xy = ?", 18)
    f.text(180, 64, "x", 16)
    f.text(302, 144, "y", 16)
    f.text(180, 40, "x > 0，y > 0，x + y = 10", 16)
    f.text(180, 238, "xy 的最大值 = ?（示意）", 17)
    return f.svg()


def f_h091_q2():
    """两边3、4夹直角，第三边平方标?；两直角边画长短失真不可量。"""
    f = Fig("h091q2")
    a, b, c = (92, 212), (92, 84), (282, 212)  # 边长比故意不按3:4
    f.poly([a, b, c], 2.8, close=True, fill_op="0.05")
    f.right_mark(a, b, c, 14)
    f.text(64, 152, "3", 17)
    f.text(187, 242, "4", 17)
    f.text(224, 120, "第三边² = ?", 17)
    f.text(180, 44, "夹角 90°，余弦为 0", 16)
    f.text(322, 264, "示意", 15)
    return f.svg()


def f_h092_q1():
    """a=2、A=30°，a/sinA标?；三角形角度示意失真。"""
    f = Fig("h092q1")
    a, b, c = (76, 216), (284, 216), (150, 82)
    f.poly([a, b, c], 2.8, close=True, fill_op="0.05")
    f.arc(a, 34, -61.1, 0)
    f.text(142, 200, "A = 30°", 15)
    f.text(66, 240, "A", 16)
    f.text(296, 240, "B", 16)
    f.text(150, 62, "C", 16)
    f.text(244, 132, "a = 2", 17)
    f.text(180, 30, "sin30° = 1/2", 16)
    f.text(180, 268, "a / sinA = ?（示意）", 17)
    return f.svg()


def f_h154_q2():
    """空间两点坐标给定，AB长标?；空间轴与线段长示意失真。"""
    f = Fig("h154q2")
    o = (92, 222)
    f.line(o, (322, 222), 1.8, arrow=True, op="0.7")
    f.line(o, (92, 52), 1.8, arrow=True, op="0.7")
    f.line(o, (178, 160), 1.8, arrow=True, op="0.7")
    f.text(326, 246, "x", 15, "end")
    f.text(72, 58, "z", 15)
    f.text(190, 160, "y", 15)
    a, b = (156, 162), (242, 100)  # AB=(86,-62) 与 y 轴方向严格平行（同 x 同 z）
    f.line(a, b, 3.0)
    f.dot(a, 5)
    f.dot(b, 5)
    f.line(a, (156, 206), 1.7, dash=True, op="0.6")
    f.line(b, (242, 144), 1.7, dash=True, op="0.6")
    f.text(172, 192, "A(1，2，2)", 15, "start")
    f.text(254, 92, "B(1，6，2)", 15, "start")
    f.text(180, 40, "AB 的长度 = ?（示意）", 17)
    return f.svg()


def f_h163_q1():
    """平面方程与点给定，垂线段距离标?；距离长示意失真。"""
    f = Fig("h163q1", h=286)
    f.poly([(62, 196), (196, 146), (312, 196), (178, 246)], 2.6, close=True, fill_op="0.07")
    p, q = (216, 66), (216, 188)
    f.line(p, q, 2.6, dash=True)
    f.dot(p, 5)
    f.dot(q, 4)
    f.right_mark(q, p, (312, 196), 12)
    f.text(232, 60, "点 (1，1，1)", 15, "start")
    f.text(244, 130, "距离 = ?", 16, "start")
    f.text(180, 36, "平面 x+2y+2z−6=0", 16)
    f.text(180, 270, "点到平面的距离（示意）", 15)
    return f.svg()


def f_h187_q2():
    """椭圆长半轴5、短半轴4，焦点到中心距离标?；轴长示意失真。"""
    f = Fig("h187q2")
    c = (180, 142)
    f.ellipse(c, 128, 74, 2.6, fill_op="0.05")
    f.line((52, 142), (308, 142), 1.7, dash=True, op="0.55")
    f.line((180, 68), (180, 216), 1.7, dash=True, op="0.55")
    f.dot(c)
    f.dot((248, 142), 5)
    f.text(154, 164, "中心", 15)
    f.text(248, 122, "焦点", 15)
    f.line((180, 232), (248, 232), 1.9)
    f.text(214, 256, "距离 = ?", 16)
    f.text(180, 42, "长半轴 5，短半轴 4（示意）", 16)
    return f.svg()


def f_h188_q4():
    """双曲线a=4，定义常数标?；两支与焦点位置示意失真。"""
    f = Fig("h188q4")
    cx, cy = 180, 146
    f.line((42, cy), (330, cy), 1.7, arrow=True, op="0.65")
    for sgn in (1, -1):
        pts = [(cx + sgn * 54 * math.cosh(-1.1 + 2.2 * i / 40),
                cy - 64 * math.sinh(-1.1 + 2.2 * i / 40)) for i in range(41)]
        f.poly(pts, 2.6)
        f.dot((cx + sgn * 86, cy), 4)
    f.text(94, 124, "焦点", 15)
    f.text(266, 124, "焦点", 15)
    f.text(180, 44, "双曲线 a = 4（示意）", 17)
    f.text(180, 252, "定义中的常数 = ?", 17)
    return f.svg()


def f_h192_q4():
    """点到焦点、准线距离均给定4，两距离差标?；抛物线示意。"""
    f = Fig("h192q4")
    # 上下对称的右开口抛物线（顶点在左），点严格落在曲线上
    pts = [(130 + 150 * ((i / 40) * 2 - 1) ** 2, 52 + 176 * i / 40) for i in range(41)]
    f.poly(pts, 2.6)
    f.line((84, 42), (84, 240), 2.2, dash=True)
    f.text(84, 262, "准线", 15)
    p, foc = (209, 76), (176, 140)
    f.dot(p, 5)
    f.dot(foc, 5)
    f.line(p, foc, 2.4)
    f.line(p, (84, 76), 2.4, dash=True)
    f.text(202, 62, "点", 15)
    f.text(176, 166, "焦点", 15)
    f.text(206, 112, "4", 16)
    f.text(140, 64, "4", 16)
    f.text(196, 36, "两距离的差 = ?（示意）", 16)
    return f.svg()


def f_h206_q1():
    """剧场第1排20座、每排多2，第6排标?；排宽示意、不画座位数。"""
    f = Fig("h206q1")
    for i in range(6):
        w = 128 + i * 22
        x = 180 - w / 2
        y = 58 + i * 29
        f.rect(x, y, w, 24, 2.2, fill_op="0.12" if i in (0, 5) else "0.05")
    f.text(180, 75, "第 1 排 20 个", 15)
    f.text(180, 220, "第 6 排 = ? 个", 15)
    f.text(180, 38, "往后每排多 2 个座位", 16)
    f.text(322, 264, "示意", 15)
    return f.svg()


def f_h212_q3():
    """纸对折层数翻倍，1次2层给定，4次标?；不画可数层数。"""
    f = Fig("h212q3")
    for x, lab, layers in ((52, "对折 1 次", 2), (196, "对折 4 次", 4)):
        for k in range(layers):
            f.rect(x + k * 6, 96 - k * 6, 92, 104, 2.3, fill_op="0.06")
        f.line((x + 46, 82), (x + 46, 214), 1.8, dash=True, op="0.65")
        f.text(x + 53, 242, lab, 16)
    f.text(270, 158, "…", 18)  # 右侧多层省略，不可数出层数
    f.line((162, 148), (188, 148), 2.4, arrow=True)
    f.text(98, 64, "2 层", 16)
    f.text(242, 64, "? 层", 17)
    f.text(180, 36, "每次对折，层数变为 2 倍", 16)
    return f.svg()


def f_h216_q2():
    """f(x)=x²在x=2处瞬时变化率标?；切线斜率无刻度示意失真。"""
    f = Fig("h216q2")
    f.axes(78, 228, "x", "y")
    pts = [(78 + 222 * i / 60, 228 - 168 * (i / 60) ** 2) for i in range(61)]
    f.poly(pts, 2.6)
    p = (212, 166.8)  # 严格落在曲线上（x=212 处曲线 y=166.8）
    f.line((146, 227.1), (292, 93.7), 2.2, dash=True)  # 该处切线，斜率 -0.914
    f.line((212, 228), p, 1.8, dash=True, op="0.65")
    f.dot(p, 5)
    f.text(212, 254, "2", 16)
    f.text(126, 84, "f(x) = x²", 16)
    f.text(228, 42, "瞬时变化率 = ?", 16)
    f.text(306, 196, "切线示意", 15)
    return f.svg()


def f_h226_q1():
    """f(x)=x²−4x+1极值点横坐标标?；抛物线无刻度、顶点位置失真。"""
    f = Fig("h226q1")
    f.axes(66, 150, "x", "y")
    pts = []
    for i in range(61):
        t = i / 60
        pts.append((86 + 216 * t, 198 - 132 * (2 * t - 1) ** 2))
    f.poly(pts, 2.6)
    v = (194, 198)
    f.ring(v, 8)
    f.line((194, 150), v, 1.8, dash=True, op="0.65")
    f.text(194, 232, "横坐标 = ?", 16)
    f.text(180, 40, "f(x) = x²−4x+1（示意）", 16)
    return f.svg()


def f_h228_q2():
    """矩形周长20、边x与10−x，S'=0时x标?；矩形非正方形示意。"""
    f = Fig("h228q2")
    f.rect(72, 82, 216, 112, 2.8, fill_op="0.06")
    f.text(180, 68, "x", 17)
    f.text(306, 144, "10−x", 15, "start")
    f.text(180, 144, "S = x(10−x)", 16)
    f.text(180, 42, "矩形周长 20（示意）", 16)
    f.text(180, 238, "S′(x) = 0 时，x = ?", 17)
    return f.svg()


def f_h125_q1():
    """甲40人乙60人按1/10分层抽样，甲层抽取数标?；样本不按比例画。"""
    f = Fig("h125q1")
    base = 208
    f.line((52, base), (332, base), 2.0, arrow=True)
    for x, lab, h in ((86, "甲层 40 人", 96), (208, "乙层 60 人", 144)):
        f.rect(x, base - h, 72, h, 2.4, fill_op="0.10")
        f.text(x + 36, base + 28, lab, 15)
    f.rect(104, 158, 36, 34, 2.2, dash=True)
    f.text(122, 182, "?", 17)
    f.text(180, 40, "按 1/10 分层抽样", 17)
    f.text(180, 266, "甲层应抽 ? 人（示意）", 16)
    return f.svg()


def f_h128_q3():
    """样本容量80、某组频率1/5，该组数据个数标?；柱高只示频率给定。"""
    f = Fig("h128q3")
    base = 210
    f.line((56, base), (332, base), 2.0, arrow=True)
    f.line((56, base), (56, 52), 2.0, arrow=True)
    f.text(36, 62, "频率", 15)
    # 两侧无数值低透明度示意柱；不写运算式、不在频率轴内放数据个数框
    for x, h in ((84, 52), (236, 66)):
        f.b.append('<rect x="%s" y="%s" width="40" height="%s" fill="currentColor" '
                   'fill-opacity="0.04" stroke="currentColor" stroke-width="2.0" '
                   'stroke-opacity="0.35"/>' % (n(x), n(base - h), n(h)))
    f.rect(144, 132, 72, 78, 2.4, fill_op="0.12")
    f.text(180, 116, "1/5", 16)
    f.text(180, base + 28, "这一组", 15)
    f.text(180, 40, "频率分布（示意，样本容量 80）", 17)
    f.text(180, 266, "这一组有 ? 个数据", 16)
    return f.svg()


def f_h130_q3():
    """样本1、2、9平均数标?；点距故意不按数值比例。"""
    f = Fig("h130q3")
    f.line((48, 150), (332, 150), 2.0, arrow=True)
    for x, lab in ((88, "1"), (168, "2"), (268, "9")):
        f.dot((x, 150), 7)
        f.text(x, 116, lab, 17)
    f.ring((196, 150), 11, 2.2)
    f.text(196, 196, "平均数 = ?", 17)
    f.text(180, 64, "样本数据（位置示意）", 16)
    f.text(180, 242, "用样本估计总体中心", 15)
    return f.svg()


def f_h244_q2():
    """骰子已知偶数，点数大于3概率标?；完整展示1~6面、不作偶数预筛。"""
    f = Fig("h244q2")
    pos = {1: [(31, 31)],
           2: [(18, 18), (44, 44)],
           3: [(16, 16), (31, 31), (46, 46)],
           4: [(18, 18), (44, 18), (18, 44), (44, 44)],
           5: [(16, 16), (46, 16), (31, 31), (16, 46), (46, 46)],
           6: [(18, 14), (44, 14), (18, 31), (44, 31), (18, 48), (44, 48)]}
    for i, v in enumerate((1, 2, 3, 4, 5, 6)):
        x = 52 + (i % 3) * 92
        y = 62 + (i // 3) * 76
        f.rect(x, y, 62, 62, 2.6, fill_op="0.08")
        for dx, dy in pos[v]:
            f.dot((x + dx, y + dy), 5.5)
    f.text(180, 40, "一枚均匀骰子（1～6 点）", 16)
    f.text(180, 242, "已知点数是偶数，点数大于 3：P = ?", 16)
    return f.svg()


def f_h246_q2():
    """两机器产量占比与次品率给定，任取次品概率标?；树状图不标结论。"""
    f = Fig("h246q2")
    root = (52, 148)
    a, b = (150, 92), (150, 204)
    f.dot(root, 5)
    f.line(root, a, 2.2)
    f.line(root, b, 2.2)
    f.text(88, 96, "A 占 3/5", 15)
    f.text(88, 214, "B 占 2/5", 15)
    for st, y, lab in ((a, 66, "次品率 1/10"), (a, 118, "正品"),
                       (b, 178, "次品率 1/5"), (b, 230, "正品")):
        f.line(st, (238, y), 2.0)
        f.text(246, y + 6, lab, 15, "start")
    f.text(180, 36, "任取 1 件是次品：P = ?", 16)
    return f.svg()


def f_h252_q4():
    """X取2、4概率各1/2，均值标?；条形只呈给定概率。"""
    f = Fig("h252q4")
    base = 210
    f.line((56, base), (332, base), 2.0, arrow=True)
    f.line((56, base), (56, 52), 2.0, arrow=True)
    f.text(36, 62, "P", 16)
    for x, lab in ((102, "X = 2"), (212, "X = 4")):
        f.rect(x, 104, 62, 106, 2.4, fill_op="0.10")
        f.text(x + 31, 88, "1/2", 16)
        f.text(x + 31, base + 28, lab, 16)
    f.text(180, 40, "分布列（给定概率）", 16)
    f.text(180, 266, "均值 E(X) = ?", 17)
    return f.svg()


def f_h255_q1():
    """B(4,1/2)恰成功2次概率标?；只画4次试验、不枚举组合。"""
    f = Fig("h255q1")
    for i in range(4):
        x = 62 + i * 66
        f.rect(x - 4, 100, 62, 56, 2.4, fill_op="0.07")
        f.text(x + 27, 122, "第%d次" % (i + 1), 15)
        f.text(x + 27, 146, "成/败", 15)
    f.text(180, 62, "4 次独立重复试验，每次成功概率 1/2", 15)
    f.text(180, 206, "X 表示成功次数", 16)
    f.text(180, 248, "P(X = 2) = ?", 17)
    return f.svg()


def f_h257_q1():
    """10件中4次品不放回抽3，恰1次品概率标?；产品构成给定可数。"""
    f = Fig("h257q1")
    for i in range(10):
        x = 66 + (i % 5) * 52
        y = 92 + (i // 5) * 58
        bad = i < 4
        f.rect(x, y, 40, 40, 2.3, fill_op="0.45" if bad else "0.06")
        if bad:
            f.line((x + 9, y + 9), (x + 31, y + 31), 2.2)
            f.line((x + 31, y + 9), (x + 9, y + 31), 2.2)
    f.text(180, 56, "10 件产品，其中 4 件次品（×）", 16)
    f.text(180, 216, "不放回地抽 3 件", 16)
    f.text(180, 254, "恰有 1 件次品：P = ?", 17)
    return f.svg()


def f_h267_q1():
    """回归直线y=2x−1，x=4预测值标?；散点与直线无纵轴刻度示意。"""
    f = Fig("h267q1")
    f.axes(70, 208, "x", "y")
    f.line((86, 206), (308, 78), 2.6)
    for p in ((112, 182), (150, 176), (186, 140), (224, 132), (276, 86)):
        f.dot(p, 4.5)
    f.line((252, 208), (252, 110.3), 1.8, dash=True, op="0.65")
    f.ring((252, 110.3), 8)  # 直线在 x=252 处 y=110.3，圆环严格落线
    f.text(252, 232, "x = 4", 16)
    f.text(158, 64, "y = 2x−1", 16)
    f.text(180, 266, "预测值 = ?（示意）", 16)
    return f.svg()


FIGURES = {
    "cnm_h051_q2": f_h051_q2,
    "cnm_h052_q2": f_h052_q2,
    "cnm_h054_q2": f_h054_q2,
    "cnm_h022_q1": f_h022_q1,
    "cnm_h091_q2": f_h091_q2,
    "cnm_h092_q1": f_h092_q1,
    "cnm_h154_q2": f_h154_q2,
    "cnm_h163_q1": f_h163_q1,
    "cnm_h187_q2": f_h187_q2,
    "cnm_h188_q4": f_h188_q4,
    "cnm_h192_q4": f_h192_q4,
    "cnm_h206_q1": f_h206_q1,
    "cnm_h212_q3": f_h212_q3,
    "cnm_h216_q2": f_h216_q2,
    "cnm_h226_q1": f_h226_q1,
    "cnm_h228_q2": f_h228_q2,
    "cnm_h125_q1": f_h125_q1,
    "cnm_h128_q3": f_h128_q3,
    "cnm_h130_q3": f_h130_q3,
    "cnm_h244_q2": f_h244_q2,
    "cnm_h246_q2": f_h246_q2,
    "cnm_h252_q4": f_h252_q4,
    "cnm_h255_q1": f_h255_q1,
    "cnm_h257_q1": f_h257_q1,
    "cnm_h267_q1": f_h267_q1,
}

# META 仅供预览（题干与答案取自 Mac 公开仓 questions.json，2026-12-28 核对无 figure）
META = {
    "cnm_h051_q2": ("匀速行驶 s=40t。3 小时的路程是多少？", "120"),
    "cnm_h052_q2": ("按模型 N=5·2^t，t=4 时的值是多少？", "80"),
    "cnm_h054_q2": ("某种藻类每天变为原来的 2 倍，开始 6 单位。3 天后按指数模型是多少？", "48"),
    "cnm_h022_q1": ("正数 x、y 满足 x+y=10。xy 的最大值是多少？", "25"),
    "cnm_h091_q2": ("两边为 3 和 4，夹角为 90°，余弦是 0。第三边的平方是多少？", "25"),
    "cnm_h092_q1": ("a=2，A=30°，sin30°=1/2。a/sinA 等于多少？", "4"),
    "cnm_h154_q2": ("A(1，2，2)，B(1，6，2)。AB 的长度是多少？", "4"),
    "cnm_h163_q1": ("平面 x+2y+2z−6=0，点 (1，1，1) 到平面的距离是多少？", "1/3"),
    "cnm_h187_q2": ("长半轴 5、短半轴 4 的椭圆，焦点到中心的距离是多少？", "3"),
    "cnm_h188_q4": ("a=4 的双曲线，定义中的常数是多少？", "8"),
    "cnm_h192_q4": ("点到焦点的距离是 4，到准线的距离也是 4。这两个距离的差是多少？", "0"),
    "cnm_h206_q1": ("剧场第 1 排 20 个座位，往后每排多 2 个。第 6 排有多少个座位？", "30"),
    "cnm_h212_q3": ("纸每次对折，层数变为 2 倍。对折 1 次是 2 层。对折 4 次是多少层？", "16"),
    "cnm_h216_q2": ("f(x)=x²。从 2 到 2 的右邻点若增量为 0 的极限意义下，瞬时变化率等于 f 在 2 处的导数。2x 在 x=2 的值是多少？", "4"),
    "cnm_h226_q1": ("f(x)=x²−4x+1。可能的极值点横坐标是多少？", "2"),
    "cnm_h228_q2": ("矩形周长是 20，一边长 x，另一边长 10−x。面积 S=x(10−x)。S'(x)=0 时 x 等于多少？", "5"),
    "cnm_h125_q1": ("甲层 40 人、乙层 60 人，按 1/10 分层抽样。甲层应抽多少人？", "4"),
    "cnm_h128_q3": ("样本容量 80，频率 1/5 的组有多少个数据？", "16"),
    "cnm_h130_q3": ("样本 1，2，9 的平均数是多少？", "4"),
    "cnm_h244_q2": ("掷一枚均匀骰子，已知点数是偶数。在这个条件下，点数大于 3 的概率是多少？", "2/3"),
    "cnm_h246_q2": ("机器 A 生产全部产品的 3/5，次品率 1/10；机器 B 生产 2/5，次品率 1/5。任取 1 件是次品的概率是多少？", "7/50"),
    "cnm_h252_q4": ("X 取值 2 和 4，概率都是 1/2。均值是多少？", "3"),
    "cnm_h255_q1": ("X 服从 B(4,1/2)。P(X=2) 是多少？", "3/8"),
    "cnm_h257_q1": ("10 件产品中有 4 件次品，不放回地抽 3 件。恰有 1 件次品的概率是多少？", "1/2"),
    "cnm_h267_q1": ("回归直线是 y=2x−1。x=4 时，y 的预测值是多少？", "7"),
}

# 答案 token 不得作为独立数值出现在图内文本（给定数值中的子串不算，
# 如甲层40人中的4；用数字边界正则判定）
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
    if any(not i.startswith("b9b_") for i in ids):
        errs.append("marker id 缺 b9b_ 前缀: %s" % ids)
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
    assert len(out) == 25, len(out)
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
           "<title>补图批次9组B预览（25题）</title></head>"
           "<body style=\"font-family:sans-serif;max-width:760px;margin:20px auto\">"
           "<h2>补图批次9组B预览（25题）</h2>" + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


def main(argv):
    out = build_all()
    for qid in FIGURES:
        texts = re.findall(r">([^<]+)</text>", out[qid])
        print(qid, "len", len(out[qid]), "texts", texts)
    print("ok: %d figures, marker ids unique with b9b_ prefix, "
          "XML/viewBox/no-external/no-banned-tags/text-in-viewBox/answer-token checks passed" % len(out))
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            raise SystemExit("--preview 需要路径参数")
        write_preview(argv[i + 1], out)


if __name__ == "__main__":
    main(sys.argv[1:])
