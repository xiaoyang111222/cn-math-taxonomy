#!/usr/bin/env python3
"""P0 批次2 高中物理补图（13题）：原创自绘内联 SVG，只写 figure 字段。

范围：电磁导轨 cnp_h128_q1~q4、有界磁场 cnp_h121_q4、质谱仪 cnp_h122_q3、
速度选择器 cnp_h122_q4、导体棒 cnp_h127_q3/q4、斜槽碰撞 cnp_h094_q3、
霍尔元件 cnp_h142_q4、水银柱 cnp_h152_q3/cnp_h153_q4。
（批次1已补的显式图线10题与游标/螺旋3题不在内。）

红线：只画题干给定的装置/方向/数值，不画轨迹终点、电势正负、水银移动
方向等答案；题干未指明磁场朝向（只说垂直平面）时统一取 ×（向里）或
·（向外）并在图注标明，所求量与朝向无关。marker id 前缀 b2p_ 且逐题唯一，
只用 currentColor，带 viewBox，无外部引用。
可重复运行：python3 scripts/fig_batch2_physics.py，改完须跑 split_questions.py。
"""
import json
import math
import os

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0").rstrip(".")


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class F:
    """单张图：坐标 x 向右、y 向下；箭头 marker id = b2p_<题号>。"""

    def __init__(self, qid, w, h):
        self.w, self.h = w, h
        self.mid = "b2p_" + qid.replace("_", "")
        self.b = ['<defs><marker id="%s" markerWidth="8" markerHeight="8" '
                  'refX="7" refY="3.2" orient="auto">'
                  '<path d="M0,0.4 L7,3.2 L0,6 Z" fill="currentColor"/>'
                  '</marker></defs>' % self.mid]

    def ln(self, a, b, sw=2.4, dash=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if op:
            extra += ' stroke-opacity="%s"' % op
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s" '
                      'stroke-linecap="round"%s/>' % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra))

    def arr(self, a, b, sw=2.2, dash=False):
        extra = ' stroke-dasharray="6 4"' if dash else ""
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s"%s '
                      'marker-end="url(#%s)"/>' % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra, self.mid))

    def path(self, pts, sw=2.4, dash=False, close=False, fill_op=None, arr_end=False):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arr_end:
            extra += ' marker-end="url(#%s)"' % self.mid
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op) if fill_op else 'fill="none"'
        self.b.append('<path d="%s" %s stroke="currentColor" stroke-width="%s" '
                      'stroke-linejoin="round" stroke-linecap="round"%s/>'
                      % (d, fill, n(sw), extra))

    def arc(self, a, r, b, sweep=1, sw=2.2, dash=False, arr_end=False):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arr_end:
            extra += ' marker-end="url(#%s)"' % self.mid
        self.b.append('<path d="M %s %s A %s %s 0 0 %d %s %s" fill="none" '
                      'stroke="currentColor" stroke-width="%s" '
                      'stroke-linecap="round"%s/>'
                      % (n(a[0]), n(a[1]), n(r), n(r), sweep, n(b[0]), n(b[1]), n(sw), extra))

    def rect(self, x, y, w, h, op=None, sw=2.4, dash=False):
        if op:
            self.b.append('<rect x="%s" y="%s" width="%s" height="%s" '
                          'fill="currentColor" fill-opacity="%s" stroke="none"/>'
                          % (n(x), n(y), n(w), n(h), op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(w), n(h), n(sw), extra))

    def circ(self, x, y, r, op=None, sw=2.2, fill=False):
        if fill:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>'
                          % (n(x), n(y), n(r)))
            return
        if op:
            self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor" '
                          'fill-opacity="%s" stroke="none"/>' % (n(x), n(y), n(r), op))
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s"/>'
                      % (n(x), n(y), n(r), n(sw)))

    def t(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" '
                      'text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, esc(s)))

    def crosses(self, xs, ys, s=5, sw=1.8):
        """磁场向里 × 阵列。"""
        for x in xs:
            for y in ys:
                self.ln((x - s, y - s), (x + s, y + s), sw)
                self.ln((x - s, y + s), (x + s, y - s), sw)

    def dots(self, xs, ys, r=2.6):
        """磁场向外 · 阵列（圆点加小圈）。"""
        for x in xs:
            for y in ys:
                self.circ(x, y, r + 2.4, sw=1.6)
                self.circ(x, y, r, fill=True)

    def resistor_v(self, x, y1, y2, amp=8):
        """竖直电阻锯齿（y1<y2）。"""
        seg = 6
        pts = [(x, y1)]
        for i in range(seg):
            yy = y1 + (y2 - y1) * (i + 0.5) / seg
            pts.append((x + (amp if i % 2 == 0 else -amp), yy))
        pts.append((x, y2))
        self.path(pts, 2.4)

    def dim_v(self, x, y1, y2, label, size=14, side=-1):
        self.ln((x, y1), (x, y2), 1.6)
        self.ln((x - 5, y1), (x + 5, y1), 1.6)
        self.ln((x - 5, y2), (x + 5, y2), 1.6)
        self.t(x + side * 8, (y1 + y2) / 2 + size * 0.35, label, size,
               "end" if side < 0 else "start")

    def dim_h(self, y, x1, x2, label, size=14, above=True):
        self.ln((x1, y), (x2, y), 1.6)
        self.ln((x1, y - 5), (x1, y + 5), 1.6)
        self.ln((x2, y - 5), (x2, y + 5), 1.6)
        self.t((x1 + x2) / 2, y - 8 if above else y + size + 6, label, size)

    def ground(self, x1, x2, y):
        self.ln((x1, y), (x2, y), 2.6)
        x = x1 + 6
        while x < x2 - 4:
            self.ln((x + 8, y), (x, y + 9), 1.4)
            x += 12

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s</svg>'
                % (n(self.w), n(self.h), "".join(self.b)))


# ---------------------------------------------------------------- 导轨组
def rails_base(qid, w=402, h=250):
    """水平平行导轨俯视：上轨 y=70、下轨 y=180，左端 x=70，右端 x=330。"""
    f = F(qid, w, h)
    f.crosses([110, 160, 210, 260, 310], [92, 158])
    f.ln((70, 70), (330, 70), 2.8)
    f.ln((70, 180), (330, 180), 2.8)
    return f


def h128_q1():
    # 左端电阻 R=1.5Ω，棒 ab（a上b下）向右 v=5m/s，间距0.5m，B垂直平面（取向里×）
    f = rails_base("cnp_h128_q1")
    f.ln((70, 70), (70, 100), 2.4)
    f.resistor_v(70, 100, 150)
    f.ln((70, 150), (70, 180), 2.4)
    f.t(52, 130, "R", 16, "end")
    f.ln((225, 58), (225, 192), 4.2)          # 金属棒 ab
    f.t(225, 48, "a", 16)
    f.t(225, 214, "b", 16)
    f.arr((245, 125), (300, 125), 2.6)
    f.t(272, 112, "v = 5 m/s", 15)
    f.dim_v(348, 70, 180, "0.5 m", 14, side=1)
    f.t(70, 40, "B = 0.8 T（× 向里）", 14, "start")
    return f.svg()


def h128_q2():
    # 倾斜导轨：棒沿导轨匀速下滑，底端接电阻；磁场方向题干未给，只标区域不画×/·
    f = F("cnp_h128_q2", 380, 270)
    # 磁场区域（虚线框示意）
    f.rect(58, 34, 300, 196, op=0.05, sw=1.6, dash=True)
    f.t(78, 58, "匀强磁场", 14, "start")
    # 两条倾斜导轨（透视：上轨、下轨平行斜向下右）
    f.ln((86, 66), (316, 176), 2.8)
    f.ln((86, 116), (316, 226), 2.8)
    # 底端电阻（右下端连接两轨）
    f.ln((316, 176), (316, 192), 2.4)
    f.resistor_v(316, 192, 216, amp=7)
    f.ln((316, 216), (316, 226), 2.4)
    f.t(332, 210, "R", 16, "start")
    # 导体棒（横跨两轨，中段）
    f.ln((196, 118), (196, 168), 4.2)
    # 沿导轨下滑方向箭头（与导轨平行，斜向下右）
    f.arr((214, 128), (262, 151), 2.6)
    f.t(248, 122, "v 匀速下滑", 15)
    # 坡面示意（导轨下方斜线+阴影线）
    f.ln((86, 140), (298, 241), 1.8)
    for i in range(6):
        x = 110 + i * 38
        y = 140 + (x - 86) * 110 / 230
        f.ln((x, y), (x - 9, y + 10), 1.3)
    return f.svg()


def h128_q3():
    # 水平导轨，恒定拉力 F 向右，间距0.4m，B垂直平面（取×），回路总电阻0.8Ω
    f = rails_base("cnp_h128_q3")
    f.ln((70, 70), (70, 180), 2.4)
    f.t(60, 130, "回路", 13, "end")
    f.ln((185, 58), (185, 192), 4.2)
    f.arr((192, 125), (262, 125), 2.8)
    f.t(227, 148, "F = 0.8 N", 15)
    f.t(204, 56, "金属棒", 14, "start")
    f.dim_v(348, 70, 180, "0.4 m", 14, side=1)
    f.t(70, 34, "B = 1.0 T（× 向里）", 14, "start")
    f.t(185, 228, "回路总电阻 0.8 Ω，不计摩擦", 14)
    return f.svg()


def h128_q4():
    # 水平导轨，棒滑动 0.5m：虚线为起始位置，实线为现位置，间距0.4m，B取×
    f = rails_base("cnp_h128_q4")
    f.ln((70, 70), (70, 180), 2.4)
    f.t(60, 130, "回路", 13, "end")
    f.ln((150, 62), (150, 188), 3.0, dash=True, op=0.55)
    f.t(140, 58, "起始", 13, "end")
    f.ln((285, 58), (285, 192), 4.2)
    f.t(294, 52, "金属棒", 14, "start")
    f.arr((292, 125), (326, 125), 2.6)
    f.t(312, 112, "外力", 14)
    f.dim_h(212, 150, 285, "滑动 0.5 m", 14, above=False)
    f.dim_v(348, 70, 180, "0.4 m", 14, side=1)
    f.t(70, 40, "B = 0.5 T（× 向里）", 14, "start")
    return f.svg()


# ---------------------------------------------------------------- 磁场中粒子
def h121_q4():
    # 有界磁场：竖直边界，右侧磁场区（B垂直平面，取×向里），
    # 正粒子自边界 P 点以与边界成30°射入；不画轨迹与射出点。
    f = F("cnp_h121_q4", 380, 270)
    f.rect(150, 30, 205, 210, op=0.05, sw=1.6)
    f.crosses([190, 235, 280, 325], [65, 110, 200])
    f.crosses([235, 280, 325], [155])
    f.ln((150, 30), (150, 240), 2.8)
    f.t(252, 52, "匀强磁场 B = 0.1 T（× 向里）", 14)
    f.t(132, 52, "无磁场", 14, "end")
    # P 点与速度（与边界成30°，指向磁场内右下方）
    px, py = 150, 105
    f.circ(px, py, 4.5, fill=True)
    f.t(px - 14, py + 5, "P", 17, "end")
    vx, vy = px + 78 * math.sin(math.radians(30)), py + 78 * math.cos(math.radians(30))
    f.arr((px, py), (vx, vy), 2.8)
    f.t(vx + 16, vy + 4, "v", 17, "start")
    f.t(px - 40, py - 16, "正电粒子", 14, "end")
    # 30°角：边界向下方向与 v 之间
    f.arc((px, py + 46), 46, (px + 23, py + 39.8), sweep=0, sw=1.8)
    f.t(px + 6, py + 92, "30°", 15, "start")
    return f.svg()


def h122_q3():
    # 质谱仪：离子经400V加速后垂直进入 B（取·向外，轨迹向下弯），
    # 虚线半圆为装置示意轨迹（半径题干已给），底片在下方；不标落点距离。
    f = F("cnp_h122_q3", 390, 280)
    # 离子源与加速电极
    f.rect(36, 78, 34, 44, op=0.10)
    f.t(53, 140, "离子源", 13)
    f.ln((92, 66), (92, 134), 3.0)
    f.ln((118, 66), (118, 134), 3.0)
    f.t(105, 56, "400 V 加速", 14)
    f.circ(105, 100, 3.5, fill=True)
    # 入口缝与入射箭头
    f.arr((122, 100), (168, 100), 2.6)
    f.t(145, 88, "离子", 14)
    # 磁场区
    f.rect(170, 36, 196, 208, op=0.05, sw=1.6)
    f.dots([205, 250, 295, 340], [66, 150, 205])
    f.t(268, 56, "B = 0.1 T（· 向外）", 14)
    # 虚线轨迹：自 (178,100) 向右进入，向下弯成半圆，回到 x=178 朝左
    f.arc((178, 100), 62, (178, 224), sweep=1, sw=2.2, dash=True)
    # 照相底片（磁场区左侧下方竖直）
    f.ln((176, 196), (176, 244), 4.0)
    f.t(162, 252, "照相底片", 13, "end")
    f.ln((178, 162), (222, 118), 1.6, dash=True)
    f.t(204, 175, "r = 0.2 m", 13)
    return f.svg()


def h122_q4():
    # 速度选择器：上板正、下板负（E向下），B垂直纸面向里（×），
    # 正粒子以 v 自左射入；不画通过轨迹、不画力箭头。
    f = F("cnp_h122_q4", 380, 260)
    f.crosses([150, 200, 250, 300], [92, 130, 168])
    # 极板
    f.ln((110, 62), (330, 62), 4.0)
    f.ln((110, 198), (330, 198), 4.0)
    for x in (140, 190, 240, 290):
        f.t(x, 52, "+", 17)
        f.t(x, 224, "−", 17)
    # 电场方向
    f.arr((322, 78), (322, 118), 2.2)
    f.t(334, 104, "E", 16, "start")
    f.t(300, 150, "B（× 向里）", 14)
    # 粒子入射
    f.circ(58, 130, 9, op=0.15)
    f.t(58, 136, "+", 15)
    f.arr((70, 130), (122, 130), 2.8)
    f.t(96, 154, "v", 17)
    f.t(58, 104, "正电粒子", 13)
    return f.svg()


# ---------------------------------------------------------------- 导体棒
def h127_q3():
    # 棒 ab 竖直（a上b下）向右平动，B垂直纸面向里（题干给定×）；不标电势正负。
    f = F("cnp_h127_q3", 360, 260)
    f.crosses([90, 140, 240, 290], [60, 160, 210])
    f.crosses([90, 140, 290], [110])
    f.ln((190, 52), (190, 208), 4.4)
    f.t(204, 58, "a", 18, "start")
    f.t(204, 208, "b", 18, "start")
    f.arr((202, 130), (268, 130), 2.8)
    f.t(238, 114, "向右平动", 15)
    f.t(48, 34, "B 垂直纸面向里（×）", 14, "start")
    f.t(48, 246, "棒未接入闭合回路", 14, "start")
    return f.svg()


def h127_q4():
    # 金属棒一端固定 O，在垂直 B 的平面内转动；B取×向里；
    # 虚线为另一时刻位置示意转动，不标电动势方向。
    f = F("cnp_h127_q4", 370, 270)
    f.crosses([70, 120, 270, 320], [55, 215])
    f.crosses([320], [110, 160])
    ox, oy = 110, 160
    # 虚线位置（转过一角度）
    ex, ey = ox + 150 * math.cos(math.radians(-58)), oy + 150 * math.sin(math.radians(-58))
    f.ln((ox, oy), (ex, ey), 3.0, dash=True, op=0.55)
    # 当前棒（向右上方）
    bx, by = ox + 150 * math.cos(math.radians(-24)), oy + 150 * math.sin(math.radians(-24))
    f.ln((ox, oy), (bx, by), 4.4)
    f.circ(ox, oy, 5, fill=True)
    f.t(ox - 14, oy + 18, "O", 17, "end")
    f.t(186, 158, "棒长 0.4 m", 14)
    # 转动方向弧箭头
    pts = []
    for deg in range(-58, -27, 4):
        pts.append((ox + 108 * math.cos(math.radians(deg)),
                    oy + 108 * math.sin(math.radians(deg))))
    f.path(pts, 2.2, arr_end=True)
    f.t(238, 92, "ω = 50 rad/s", 15, "start")
    f.t(185, 252, "B = 0.5 T（× 向里，棒在垂直于 B 的平面内转动）", 14)
    return f.svg()


# ---------------------------------------------------------------- 斜槽碰撞
def h094_q3():
    # 斜槽平抛验证动量守恒：入射球 m1 自斜槽滚下，被碰球 m2 在槽口，
    # 地面 O（槽口投影）、M、P、N 依次标出；不画抛物线轨迹、不标距离。
    f = F("cnp_h094_q3", 390, 292)
    # 斜槽：斜面段 + 水平槽口段
    f.path([(52, 62), (128, 138), (168, 138)], 3.2)
    f.path([(52, 78), (120, 146), (168, 146)], 2.0)
    f.ln((52, 62), (52, 78), 2.0)
    # 支架
    f.ln((84, 112), (84, 228), 2.0)
    f.ln((150, 146), (150, 228), 2.0)
    # 入射球 m1（斜槽上）与被碰球 m2（槽口）
    f.circ(88, 94, 11, op=0.14)
    f.t(88, 72, "m1", 15)
    f.circ(168, 127, 11, op=0.14)
    f.t(168, 106, "m2", 15)
    f.t(70, 48, "斜槽", 14, "start")
    # 槽口投影虚线到 O
    f.ln((168, 140), (168, 228), 1.7, dash=True)
    # 地面与落点
    f.ground(36, 368, 228)
    for x, lab in ((168, "O"), (238, "M"), (292, "P"), (348, "N")):
        f.circ(x, 228, 3.6, fill=True)
        f.t(x, 254, lab, 16)
    f.t(168, 274, "槽口投影", 12)
    return f.svg()


# ---------------------------------------------------------------- 霍尔元件
def h142_q4():
    # 霍尔元件立体示意：B 垂直上、下表面（向下穿入），电流 I 沿长度方向，
    # 宽度 d 沿垂直于 B 与 I 的方向（深度方向）；两侧标 U，不标正负极性。
    f = F("cnp_h142_q4", 390, 280)
    # 长方体：正面 (110,120)-(300,190)，深度偏移 (+52,-38)
    dx, dy = 52, -38
    A, B, C, D = (110, 190), (300, 190), (300, 120), (110, 120)
    A2, B2, C2, D2 = [(x + dx, y + dy) for x, y in (A, B, C, D)]
    f.path([D, C, C2, D2], 2.2, close=True, fill_op=0.16)   # 上表面
    f.path([B, C, C2, B2], 2.2, close=True, fill_op=0.10)   # 右侧面
    f.path([A, B, C, D], 2.6, close=True, fill_op=0.06)     # 正面
    f.ln(A, A2, 1.8, dash=True)
    # B 箭头向下穿过上表面
    f.arr((232, 30), (232, 92), 2.8)
    f.t(244, 52, "B = 0.5 T", 15, "start")
    f.t(196, 112, "垂直上、下表面", 13)
    # 电流 I 沿长度方向（正面内向右）
    f.arr((128, 155), (282, 155), 2.6)
    f.t(205, 144, "电流 I（载流子 v 沿此向）", 14)
    # 宽度 d：上表面深度方向边
    f.t(124, 92, "d = 2 mm", 14, "end")
    f.ln((128, 96), (140, 100), 1.5)
    # 两侧霍尔电压 U（正面与背面），不标极性
    f.t(205, 216, "前、后两侧间霍尔电压 U", 14)
    f.ln((205, 200), (205, 192), 1.5)
    return f.svg()


# ---------------------------------------------------------------- 水银柱
def tube(f, x, top, bottom, closed_top):
    """竖直玻璃管轮廓：closed_top=True 上端封闭下端开口，反之。"""
    w = 34
    f.ln((x, top), (x, bottom), 2.6)
    f.ln((x + w, top), (x + w, bottom), 2.6)
    if closed_top:
        f.ln((x, top), (x + w, top), 2.6)
    else:
        f.ln((x, bottom), (x + w, bottom), 2.6)
    return w


def h152_q3():
    # 左：开口向上，空气柱20cm（下）+水银柱12cm（上）；
    # 右：开口向下，空气柱（上，长度待求标?）+水银柱12cm（下）；不按比例。
    f = F("cnp_h152_q3", 380, 310)
    # 左管
    x, top, bot = 92, 52, 252
    tube(f, x, top, bot, closed_top=False)
    # 水银柱（上段，y 92~140）与空气柱（140~252）
    f.rect(x + 2, 94, 30, 46, op=0.38, sw=1.6)
    f.t(x + 17, 122, "水银", 13)
    f.t(x + 17, 200, "空气", 14)
    f.dim_v(x - 14, 94, 140, "12 cm", 14, side=-1)
    f.dim_v(x + 48, 140, 252, "20 cm", 14, side=1)
    f.t(x + 17, 40, "开口向上", 14)
    f.t(x + 17, 276, "封闭端在下", 13)
    # 转向箭头
    f.arr((196, 150), (238, 150), 2.6)
    f.t(217, 136, "缓慢转到", 14)
    # 右管
    x2, top2, bot2 = 272, 52, 252
    tube(f, x2, top2, bot2, closed_top=True)
    # 空气柱（上段，待求）与水银柱（下段 12cm）
    f.t(x2 + 17, 112, "空气", 14)
    f.t(x2 + 48, 112, "长度 ?", 14, "start")
    f.rect(x2 + 2, 168, 30, 46, op=0.38, sw=1.6)
    f.t(x2 + 17, 196, "水银", 13)
    f.dim_v(x2 + 48, 168, 214, "12 cm", 14, side=1)
    f.t(x2 + 17, 40, "开口向下", 14)
    f.t(x2 + 17, 276, "封闭端在上", 13)
    f.t(190, 294, "p0 = 76 cmHg，温度不变（示意，不按比例）", 13)
    return f.svg()


def h153_q4():
    # 水平两端封闭玻璃管，水银柱分隔左右气体：左27℃、右57℃，
    # 初态压强相等、水银静止；不画移动方向（答案）。
    f = F("cnp_h153_q4", 390, 240)
    x, y, w, h = 48, 96, 294, 44
    f.rect(x, y, w, h, sw=2.8)
    # 水银柱（略左于中部：同压下右侧温度高、体积大；不标尺寸）
    hx = 168
    f.rect(hx, y + 2, 34, h - 4, op=0.38, sw=1.6)
    f.t(hx + 17, y + h + 24, "水银柱", 14)
    f.ln((hx + 17, y + h + 4), (hx + 17, y + h + 8), 1.5)
    f.t(108, y + 29, "空气", 15)
    f.t(108, y - 16, "左侧 27 ℃", 15)
    f.t(272, y + 29, "空气", 15)
    f.t(272, y - 16, "右侧 57 ℃", 15)
    f.t(195, 52, "两端封闭，水平放置", 14)
    f.t(195, 196, "初态两部分压强相等，水银柱静止；两侧各升温 10 ℃", 14)
    return f.svg()


FIGURES = {
    "cnp_h128_q1": h128_q1,
    "cnp_h128_q2": h128_q2,
    "cnp_h128_q3": h128_q3,
    "cnp_h128_q4": h128_q4,
    "cnp_h121_q4": h121_q4,
    "cnp_h122_q3": h122_q3,
    "cnp_h122_q4": h122_q4,
    "cnp_h127_q3": h127_q3,
    "cnp_h127_q4": h127_q4,
    "cnp_h094_q3": h094_q3,
    "cnp_h142_q4": h142_q4,
    "cnp_h152_q3": h152_q3,
    "cnp_h153_q4": h153_q4,
}



def main():
    figs = {qid: fn() for qid, fn in FIGURES.items()}
    assert len(figs) == 13, len(figs)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qpath = os.path.join(root, "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    missing = [qid for qid in figs if qid not in by_id]
    assert not missing, missing
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write(chr(10))
    print("已写入 %d 道题的 figure（高中物理）" % len(figs))


if __name__ == "__main__":
    main()
