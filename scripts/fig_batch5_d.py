#!/usr/bin/env python3
"""P1 补图批次5 D组：地理7 + 生物7 + 科学7 + 化学4 = 25题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划；
曲线不标待求数值。currentColor + viewBox，marker id 前缀 b5d_ 且逐题唯一；
无外链、无 script/image/foreignObject/use。

用法：
    python3 fig_batch5_d.py                  # 干跑：打印清单并校验
    python3 fig_batch5_d.py --preview out.html
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0")


class Fig:
    """420x300 教学示意画布；每题一个 marker，id 全批唯一。"""

    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.mid = "b5d_" + qid.replace("_", "")
        self.b = ['<defs><marker id="%s" markerWidth="8" markerHeight="8" '
                  'refX="7" refY="3.2" orient="auto">'
                  '<path d="M0,0.4 L7,3.2 L0,6 Z" fill="currentColor"/>'
                  '</marker></defs>' % self.mid]

    def raw(self, s):
        self.b.append(s)

    def t(self, x, y, s, size=16, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" '
                      'text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, s))

    def ln(self, a, b, sw=2.4, dash=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if op:
            extra += ' stroke-opacity="%s"' % op
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s" '
                      'stroke-linecap="round"%s/>'
                      % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra))

    def arr(self, a, b, sw=2.4, dash=False):
        extra = ' stroke-dasharray="6 4"' if dash else ""
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                      'stroke="currentColor" stroke-width="%s" '
                      'stroke-linecap="round"%s marker-end="url(#%s)"/>'
                      % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra,
                         self.mid))

    def path(self, pts, sw=2.4, dash=False, close=False, fill_op=None,
             arrow=False):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts)
        if close:
            d += " Z"
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op else 'fill="none"')
        self.b.append('<path d="%s" %s stroke="currentColor" '
                      'stroke-width="%s" stroke-linejoin="round" '
                      'stroke-linecap="round"%s/>' % (d, fill, n(sw), extra))

    def curve(self, pts, sw=2.4, dash=False, fill_op=None, arrow=False):
        d = "M %s %s" % (n(pts[0][0]), n(pts[0][1]))
        for i in range(1, len(pts) - 1):
            mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
            d += " Q %s %s %s %s" % (n(pts[i][0]), n(pts[i][1]), n(mx), n(my))
        d += " L %s %s" % (n(pts[-1][0]), n(pts[-1][1]))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op else 'fill="none"')
        self.b.append('<path d="%s" %s stroke="currentColor" '
                      'stroke-width="%s" stroke-linecap="round"%s/>'
                      % (d, fill, n(sw), extra))

    def circ(self, x, y, r, sw=2.4, fill_op=None, dash=False):
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op else 'fill="none"')
        extra = ' stroke-dasharray="5 4"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" %s '
                      'stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(r), fill, n(sw), extra))

    def ell(self, x, y, rx, ry, sw=2.4, fill_op=None, dash=False):
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op else 'fill="none"')
        extra = ' stroke-dasharray="5 4"' if dash else ""
        self.b.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s '
                      'stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(rx), n(ry), fill, n(sw), extra))

    def dot(self, x, y, r=3.4):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>'
                      % (n(x), n(y), n(r)))

    def rect(self, x, y, w, h, fill_op=None, sw=2.4, dash=False, rx=0):
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op else 'fill="none"')
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" %s '
                      'stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(w), n(h), n(rx), fill, n(sw), extra))

    def box(self, x, y, w, h, label=None, size=16, fill_op=0.10):
        """(x,y) 为中心。"""
        self.rect(x - w / 2, y - h / 2, w, h, fill_op=fill_op, rx=8)
        if label:
            self.t(x, y + size * 0.36, label, size)

    def qmark(self, x, y, r=15):
        self.circ(x, y, r, fill_op=0.08, dash=True)
        self.t(x, y + 6, "？", 17)

    def arc(self, cx, cy, r, a1, a2, sw=2.2, dash=False, arrow=False):
        """角度为数学角（度，逆时针为正，y 向下取反）。"""
        p1 = (cx + r * math.cos(math.radians(a1)),
              cy - r * math.sin(math.radians(a1)))
        p2 = (cx + r * math.cos(math.radians(a2)),
              cy - r * math.sin(math.radians(a2)))
        large = 1 if abs(a2 - a1) > 180 else 0
        sweep = 0 if a2 > a1 else 1
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        self.b.append('<path d="M %s %s A %s %s 0 %d %d %s %s" fill="none" '
                      'stroke="currentColor" stroke-width="%s" '
                      'stroke-linecap="round"%s/>'
                      % (n(p1[0]), n(p1[1]), n(r), n(r), large, sweep,
                         n(p2[0]), n(p2[1]), n(sw), extra))

    def sun(self, x, y, r=17):
        self.circ(x, y, r, fill_op=0.18)
        for k in range(8):
            a = math.radians(k * 45 + 12)
            self.ln((x + (r + 5) * math.cos(a), y + (r + 5) * math.sin(a)),
                    (x + (r + 14) * math.cos(a), y + (r + 14) * math.sin(a)),
                    sw=2.2)

    def waves(self, x1, x2, y, step=34, amp=5):
        pts = []
        x = x1
        while x <= x2:
            pts.append((x, y + (amp if (len(pts) % 2) else -amp)))
            x += step / 2
        self.curve(pts, sw=2.0)

    def done(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" '
                'role="img">%s</svg>'
                % (n(self.w), n(self.h), "".join(self.b)))


# ---------------------------------------------------------------- 地理 7


def f_cng_h058_q3():
    f = Fig("cng_h058_q3")
    f.t(210, 36, "经度与地方时（示意）", 17)
    # 经度轴：西经30° x=100，本初子午线 x=170，东经60° x=310
    f.arr((52, 168), (376, 168), sw=2.2)
    f.t(44, 142, "西", 16)
    f.t(382, 142, "东", 16)
    for x, lab in ((100, "西经30°"), (170, "0°"), (310, "东经60°")):
        f.ln((x, 96), (x, 168), sw=2.2, dash=(x == 170))
        f.dot(x, 168)
        f.t(x, 196, lab, 16)
    f.box(100, 72, 104, 40, "B地 ？时")
    f.box(310, 72, 118, 40, "A地 8时")
    f.ln((100, 92), (100, 96), sw=2.2)
    f.ln((310, 92), (310, 96), sw=2.2)
    # 两地经度差：水平标尺（不标数值），文字在标尺下方
    f.ln((100, 220), (310, 220), sw=2.2, dash=True)
    f.ln((100, 212), (100, 228), sw=2.2)
    f.ln((310, 212), (310, 228), sw=2.2)
    f.t(205, 252, "两地经度差 Δλ = ？", 16)
    f.t(210, 288, "同一纬线上比较地方时", 15)
    return f.done()

def f_cng_h061_q2():
    f = Fig("cng_h061_q2")
    f.t(210, 34, "太阳直射赤道 · 北纬30°正午", 17)
    f.sun(322, 78, 18)
    # 地面与观测点
    f.ln((46, 246), (384, 246), sw=2.6)
    for x in range(66, 380, 36):
        f.ln((x, 246), (x - 12, 260), sw=1.8, op=0.55)
    px, py = 168, 246
    f.dot(px, py, 4)
    f.t(px - 14, py - 12, "观测点", 15, anchor="end")
    f.ln((px, py), (px, 128), sw=2.0, dash=True)          # 天顶方向
    f.t(px - 8, 120, "天顶", 15, anchor="end")
    # 太阳光线（示意方向，不标角度数值）
    f.arr((306, 96), (px + 8, py - 10), sw=2.6)
    f.t(320, 152, "太阳光线", 15)
    # 正午太阳高度角弧：地面 -> 光线
    f.arc(px, py, 52, 0, 47)
    f.t(284, 228, "正午太阳高度 = ？", 16)
    f.t(210, 290, "纬度 30°N（示意，不按比例量角）", 15)
    return f.done()



def f_cng_h012_q2():
    f = Fig("cng_h012_q2")
    f.t(210, 34, "晴朗白天 · 滨海地区", 17)
    f.sun(332, 68, 18)
    # 侧视剖面：左海右陆，海面低于陆地台面，海岸为陡坎
    f.path([(44, 192), (198, 192), (198, 258), (44, 258)],
           close=True, fill_op=0.08)
    f.waves(56, 186, 192)
    f.t(112, 152, "海洋", 17)
    f.path([(198, 258), (198, 196), (240, 158), (392, 158), (392, 258)],
           close=True, fill_op=0.08)
    # 陆地上的小山与房屋（侧视轮廓）
    f.path([(244, 158), (272, 120), (300, 158)], fill_op=0.10)
    f.path([(326, 158), (326, 128), (356, 128), (356, 158)], fill_op=0.10)
    f.path([(320, 128), (341, 110), (362, 128)])
    f.t(316, 204, "陆地", 17)
    f.ln((40, 258), (392, 258), sw=2.4)
    # 近地面风向待判：？ 独立放在上方空白处，不画横穿虚线
    f.qmark(206, 102, 15)
    f.t(210, 290, "近地面风向 = ？", 16)
    return f.done()

def f_cng_h012_q3():
    f = Fig("cng_h012_q3")
    f.t(210, 34, "夜间 · 山区", 17)
    # 月亮与星
    f.arc(344, 74, 20, 60, 300)
    f.arc(356, 74, 16, 66, 294)
    for x, y in ((70, 66), (120, 48), (268, 56), (308, 96)):
        f.dot(x, y, 2.2)
    # 两侧山坡与山谷
    f.path([(36, 258), (150, 108), (210, 222), (276, 108), (390, 258)],
           fill_op=0.08)
    f.ln((36, 258), (390, 258), sw=2.4)
    f.t(122, 196, "山坡", 16)
    f.t(304, 196, "山坡", 16)
    f.t(210, 252, "山谷", 16)
    # 近地面风向待判：沿坡虚线无箭头
    f.ln((128, 150), (188, 216), sw=2.4, dash=True)
    f.ln((298, 150), (238, 216), sw=2.4, dash=True)
    f.qmark(210, 168, 15)
    f.t(210, 290, "近地面风向 = ？", 16)
    return f.done()


def f_cng_h070_q1():
    f = Fig("cng_h070_q1")
    f.t(210, 34, "北半球气旋（示意）", 17)
    cx, cy = 196, 162
    for rx, ry in ((150, 92), (112, 68), (78, 48), (52, 30)):
        f.ell(cx, cy, rx, ry, sw=2.2)
    f.t(cx, cy + 6, "气旋中心", 16)
    # 水平气流方向待判：虚线圆弧与径向虚线均无箭头
    f.arc(cx, cy, 96, 150, 250, dash=True)
    f.ln((cx + 128, cy), (cx + 62, cy), sw=2.4, dash=True)
    f.qmark(356, 240, 16)
    f.t(210, 290, "水平气流运动方向 = ？", 16)
    # 指北针
    f.arr((382, 92), (382, 58), sw=2.2)
    f.t(382, 50, "北", 15)
    return f.done()


def f_cng_h071_q1():
    f = Fig("cng_h071_q1")
    f.t(210, 34, "北半球低纬度信风带（示意）", 17)
    # 纬度带：30°N 上界、赤道下界
    f.rect(58, 84, 304, 128, fill_op=0.08)
    f.ln((58, 84), (362, 84), sw=2.4)
    f.ln((58, 212), (362, 212), sw=2.4)
    f.t(70, 76, "30°N", 15, anchor="start")
    f.t(70, 238, "赤道 0°", 15, anchor="start")
    f.t(210, 118, "信风带", 17)
    # 盛行风向待判：水平虚线无箭头
    f.ln((104, 162), (182, 162), sw=2.4, dash=True)
    f.ln((238, 162), (316, 162), sw=2.4, dash=True)
    f.qmark(210, 162, 16)
    f.arr((392, 108), (392, 72), sw=2.2)
    f.t(392, 64, "北", 15)
    f.t(210, 276, "盛行风向 = ？", 16)
    return f.done()



def f_cng_h079_q4():
    f = Fig("cng_h079_q4")
    f.t(210, 34, "海域石油泄漏（示意）", 17)
    f.rect(44, 70, 332, 168, fill_op=0.06)
    f.waves(248, 358, 128)
    f.waves(62, 358, 208)
    # 油污团（左中部）：单一平滑轮廓
    f.raw('<path d="M 82 152 C 82 128 112 118 142 120 C 176 122 202 134 '
          '200 152 C 198 172 168 182 138 180 C 106 178 82 170 82 152 Z" '
          'fill="currentColor" fill-opacity="0.16" stroke="currentColor" '
          'stroke-width="2.4" stroke-linejoin="round"/>')
    f.t(141, 158, "油污", 16)
    # 题干给定洋流方向
    f.arr((84, 96), (300, 96), sw=2.6)
    f.t(316, 102, "洋流", 15, anchor="start")
    f.t(192, 84, "自西向东", 15)
    f.t(210, 274, "污染物将怎样变化？", 16)
    return f.done()

# ---------------------------------------------------------------- 生物 7

def f_cnb_h103_q3():
    f = Fig("cnb_h103_q3")
    f.t(210, 32, "草原食物网（箭头指向捕食者）", 16)
    pos = {"草": (66, 248), "兔": (66, 142), "鼠": (196, 248),
           "狐": (196, 70), "蛇": (322, 176), "鹰": (344, 66)}
    edges = [("草", "兔"), ("草", "鼠"), ("兔", "狐"), ("兔", "鹰"),
             ("鼠", "狐"), ("鼠", "鹰"), ("鼠", "蛇"), ("蛇", "鹰")]
    for a, b in edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        f.arr((x1 + ux * 34, y1 + uy * 22), (x2 - ux * 38, y2 - uy * 24),
              sw=2.2)
    for name, (x, y) in pos.items():
        f.box(x, y, 58, 38, name, 17)
    f.t(210, 292, "共有多少条食物链？", 16)
    return f.done()


def f_cnb_h105_q4():
    f = Fig("cnb_h105_q4")
    f.t(210, 40, "食物链中的能量传递", 17)
    f.box(78, 140, 104, 64, "草", 18)
    f.t(78, 196, "？ kg", 16)
    f.box(210, 140, 88, 64, "兔", 18)
    f.box(336, 140, 104, 64, "狐", 18)
    f.t(336, 196, "增加 1 kg", 16)
    f.arr((134, 140), (162, 140), sw=2.6)
    f.arr((258, 140), (280, 140), sw=2.6)
    f.t(210, 238, "能量传递效率按最高值 20% 计算", 16)
    f.t(210, 272, "至少需要消耗草多少千克？", 16)
    return f.done()


def f_cnb_h058_q3():
    f = Fig("cnb_h058_q3")
    f.t(210, 36, "白化病家系（常染色体隐性）", 16)
    # 父（方框）母（圆）表现型正常
    f.rect(128, 70, 44, 44, fill_op=0.06)
    f.circ(252, 92, 23, fill_op=0.06)
    f.ln((172, 92), (229, 92), sw=2.4)
    f.t(150, 140, "表现型正常", 15)
    f.t(252, 140, "表现型正常", 15)
    # 子代连线
    f.ln((200, 92), (200, 168), sw=2.4)
    f.ln((140, 168), (268, 168), sw=2.4)
    f.ln((140, 168), (140, 188), sw=2.4)
    f.ln((268, 168), (268, 188), sw=2.4)
    # 已生患儿（涂黑菱形，性别未指明）
    f.path([(140, 188), (164, 212), (140, 236), (116, 212)],
           close=True, fill_op=0.75)
    f.t(140, 264, "患白化病", 15)
    # 再生一个：虚线菱形 + ？
    f.path([(268, 188), (292, 212), (268, 236), (244, 212)],
           close=True, dash=True)
    f.t(268, 219, "？", 17)
    f.t(268, 264, "再生一个", 15)
    return f.done()


def f_cnb_h039_q3():
    f = Fig("cnb_h039_q3")
    f.t(210, 36, "两对基因独立遗传的杂交", 16)
    f.box(128, 84, 128, 46, "AaBb", 18)
    f.t(210, 91, "×", 18)
    f.box(292, 84, 128, 46, "aaBb", 18)
    f.arr((160, 112), (178, 140), sw=2.2)
    f.arr((260, 112), (242, 140), sw=2.2)
    # 后代组合空白棋盘（不填基因型）
    gx, gy, cell = 146, 142, 32
    for i in range(5):
        f.ln((gx + i * cell, gy), (gx + i * cell, gy + 4 * cell), sw=1.8)
        f.ln((gx, gy + i * cell), (gx + 4 * cell, gy + i * cell), sw=1.8)
    f.t(118, 212, "后代", 15, anchor="end")
    f.t(210, 292, "后代中 aaBb 所占概率 = ？", 16)
    return f.done()


def f_cnb_h077_q2():
    f = Fig("cnb_h077_q2")
    f.t(196, 34, "甲状腺激素分泌的调节", 16)
    f.box(170, 76, 128, 42, "下丘脑", 16)
    f.box(170, 146, 128, 42, "垂体", 16)
    f.box(170, 216, 128, 42, "甲状腺", 16)
    f.arr((170, 100), (170, 122), sw=2.4)
    f.arr((170, 170), (170, 192), sw=2.4)
    # 激素升高后抑制上游（题干给定），调节方式待判
    f.path([(238, 216), (330, 216), (330, 76), (240, 76)], dash=True,
           arrow=True)
    # 同一抑制反馈另分一支指向垂体（题干给定抑制下丘脑和垂体）
    f.dot(330, 146, 3.2)
    f.arr((330, 146), (242, 146), sw=2.4, dash=True)
    f.t(344, 150, "抑制", 15, anchor="start")
    f.t(150, 272, "血液中甲状腺激素含量升高", 15)
    f.qmark(356, 258, 15)
    f.t(334, 264, "调节方式", 15, anchor="end")
    return f.done()


def f_cnb_h095_q2():
    f = Fig("cnb_h095_q2")
    f.t(210, 34, "理想条件下的种群增长", 16)
    ox, oy = 76, 248
    f.arr((ox, oy), (ox, 62), sw=2.4)
    f.arr((ox, oy), (376, oy), sw=2.4)
    f.t(ox, 52, "种群数量", 15)
    f.t(368, oy + 28, "时间/年", 15)
    # J 形曲线（示意形状，待求点不标数值）
    f.curve([(ox + 6, oy - 34), (150, oy - 44), (220, oy - 66),
             (286, oy - 108), (344, oy - 168)], sw=2.8)
    f.dot(ox + 6, oy - 34)
    f.t(ox + 44, oy - 56, "N₀ = 100", 15)
    # t=3 虚线到曲线
    tx = 286
    f.ln((tx, oy), (tx, oy - 108), sw=2.0, dash=True)
    f.dot(tx, oy - 108)
    f.t(tx, oy + 28, "3", 16)
    f.t(tx + 34, oy - 122, "？", 18)
    f.t(150, 96, "λ = 1.2", 16)
    return f.done()


def f_cnb_h062_q3():
    f = Fig("cnb_h062_q3")
    f.t(210, 36, "种群基因型构成（共 100 个个体）", 16)
    base = 238
    f.ln((56, base), (376, base), sw=2.4)
    data = [("AA", 30, 108), ("Aa", 60, 210), ("aa", 10, 312)]
    for lab, val, x in data:
        h = val * 2.4
        f.rect(x - 34, base - h, 68, h, fill_op=0.16)
        f.t(x, base - h - 12, "%d 个" % val, 16)
        f.t(x, base + 28, lab, 17)
    f.t(210, 290, "A 的基因频率 = ？", 16)
    return f.done()


# ---------------------------------------------------------------- 科学 7


def f_cns_p229_q1():
    f = Fig("cns_p229_q1")
    f.t(210, 38, "简易电路", 17)
    # 导线按元件端点分段：电池（左）/灯泡（上）/开关（下）处均留真断口
    f.ln((96, 96), (186, 96), sw=2.6)          # 上边左段 -> 灯泡左端
    f.ln((234, 96), (324, 96), sw=2.6)         # 灯泡右端 -> 右上角
    f.ln((324, 96), (324, 216), sw=2.6)        # 右边
    f.ln((324, 216), (296, 216), sw=2.6)       # 下边右段 -> 开关右触点
    f.ln((244, 216), (96, 216), sw=2.6)        # 开关左触点 -> 左下角
    f.ln((96, 216), (96, 166), sw=2.6)         # 左边下段 -> 电池短线极板
    f.ln((96, 146), (96, 96), sw=2.6)          # 电池长线极板 -> 左上角
    # 电池极板（长线/短粗线），两极板之间为断口
    f.ln((78, 146), (114, 146), sw=3.2)
    f.ln((86, 166), (106, 166), sw=5.0)
    f.t(50, 162, "电池", 15)
    # 灯泡（上边中部，圆与导线端点相接）
    f.circ(210, 96, 24, fill_op=0.08)
    f.path([(196, 82), (224, 110)])
    f.path([(224, 82), (196, 110)])
    f.t(210, 62, "小灯泡", 15)
    # 开关（下边右侧）：闸刀张开，两触点之间为断口
    f.dot(244, 216, 3.6)
    f.dot(296, 216, 3.6)
    f.ln((244, 216), (290, 184), sw=3.0)
    f.t(270, 252, "开关", 16)
    f.qmark(352, 252, 15)
    f.t(330, 258, "作用", 15, anchor="end")
    return f.done()

def f_cns_p147_q2():
    f = Fig("cns_p147_q2")
    f.t(210, 36, "定滑轮装置", 17)
    # 支架
    f.ln((96, 66), (324, 66), sw=3.0)
    for x in range(116, 330, 36):
        f.ln((x, 66), (x - 12, 52), sw=1.8, op=0.55)
    f.ln((210, 66), (210, 92), sw=2.6)
    # 滑轮
    f.circ(210, 126, 34, fill_op=0.08)
    f.circ(210, 126, 7, fill_op=0.25)
    f.t(210, 196, "定滑轮", 15)
    # 绳：左挂重物，右端自由（不画拉力方向结论）
    f.ln((176, 126), (176, 206), sw=2.6)
    f.ln((244, 126), (244, 206), sw=2.6)
    f.arc(210, 126, 34, 0, 180)
    f.box(176, 232, 76, 46, "重物", 16)
    f.dot(244, 212, 4)
    f.t(282, 218, "绳的自由端", 15, anchor="start")
    f.qmark(344, 262, 15)
    f.t(322, 268, "主要作用", 15, anchor="end")
    return f.done()



def f_cns_p084_q1():
    f = Fig("cns_p084_q1")
    f.t(210, 36, "悬挂的条形磁铁", 17)
    # 方位标（地理方向），北/南居中
    cx, cy = 210, 152
    f.circ(cx, cy, 76, sw=1.8, dash=True)
    f.t(cx, cy - 88, "北", 16)
    f.t(cx, cy + 96, "南", 16)
    f.t(cx + 94, cy + 6, "东", 16)
    f.t(cx - 94, cy + 6, "西", 16)
    # 悬线（起于「北」字下方，不压字）
    f.ln((cx, 74), (cx, cy - 18), sw=2.2, dash=True)
    # 条形磁铁水平东西向（未对准南北），N/S 两端
    f.rect(cx - 66, cy - 18, 132, 36, fill_op=0.10)
    f.ln((cx, cy - 18), (cx, cy + 18), sw=2.2)
    f.t(cx - 33, cy + 6, "N", 17)
    f.t(cx + 33, cy + 6, "S", 17)
    f.t(210, 286, "静止时 N 极指向 = ？", 16)
    return f.done()


def f_cns_p200_q3():
    f = Fig("cns_p200_q3")
    f.t(210, 36, "正午的杆影（示意）", 17)
    # 影端 (96,248)、杆顶 (216,160)、太阳中心 (312,89.6) 三点严格共线
    # （斜率同为 -88/120），光线沿同一直线经杆顶落到影端
    f.sun(312, 89.6, 18)
    f.ln((44, 248), (392, 248), sw=2.6)
    for x in range(64, 390, 38):
        f.ln((x, 248), (x - 12, 262), sw=1.8, op=0.55)
    # 杆
    f.ln((216, 248), (216, 160), sw=4.0)
    f.dot(216, 160, 4)
    f.t(238, 206, "杆", 15)
    # 入射光线（同一直线，箭头指向杆顶）与杆顶到影端的延长虚线
    f.arr((290.9, 105.1), (221.8, 155.8), sw=2.2)
    f.ln((216, 160), (96, 248), sw=2.2, dash=True)
    # 影长括号
    f.ln((96, 248), (216, 248), sw=5.0, op=0.35)
    f.t(150, 234, "影长", 15)
    f.t(210, 290, "正午太阳高度越高，影长怎样变化？", 15)
    return f.done()

def f_cns_j066_q4():
    f = Fig("cns_j066_q4")
    f.t(210, 36, "铁块浸没在水中", 17)
    # 水槽
    f.path([(84, 84), (84, 252), (336, 252), (336, 84)], sw=2.8)
    f.rect(86, 116, 248, 134, fill_op=0.10, sw=0)
    f.waves(96, 324, 116)
    f.t(112, 140, "水", 15)
    # 铁块
    f.box(210, 196, 92, 62, "铁块", 16)
    # 浮力箭头（大小待求）
    f.arr((210, 162), (210, 128), sw=2.8)
    f.t(252, 142, "F浮 = ？ N", 16, anchor="start")
    f.t(210, 284, "V = 2×10⁻⁴ m³，g 取 10 N/kg", 15)
    return f.done()



def f_cns_j048_q1():
    f = Fig("cns_j048_q1")
    f.t(210, 36, "光的反射（示意）", 17)
    # 镜面
    f.ln((64, 238), (356, 238), sw=3.2)
    for x in range(84, 360, 34):
        f.ln((x, 238), (x - 14, 254), sw=1.8, op=0.55)
    f.t(368, 244, "镜面", 15, anchor="start")
    px, py = 210, 238
    f.dot(px, py, 4)
    # 法线
    f.ln((px, py), (px, 84), sw=2.0, dash=True)
    f.t(px + 10, 92, "法线", 15, anchor="start")
    # 入射光线（与法线夹角40°，题干给定）；40° 标在入射线与法线夹角内
    a = math.radians(40)
    ix, iy = px - 150 * math.sin(a), py - 150 * math.cos(a)
    f.arr((ix, iy), (px - 8, py - 10), sw=2.6)
    f.t(ix - 6, iy - 14, "入射光线", 15)
    f.arc(px, py, 66, 90, 130)
    f.t(178, 158, "40°", 16)
    # 反射光线虚线为非对称示意（不按真实角度绘制，角度待求）
    b = math.radians(58)
    rx, ry = px + 140 * math.sin(b), py - 140 * math.cos(b)
    f.ln((px, py), (rx, ry), sw=2.6, dash=True)
    f.t(344, 140, "反射光线", 15)
    f.arc(px, py, 66, 32, 90, dash=True)
    f.t(255, 164, "？", 17)
    f.t(210, 290, "反射角 = ？", 16)
    return f.done()


def f_cns_j054_q3():
    f = Fig("cns_j054_q3")
    f.t(210, 36, "水中的压强（示意）", 17)
    # 水槽与水面
    f.path([(120, 84), (120, 252), (320, 252), (320, 84)], sw=2.8)
    f.rect(122, 106, 196, 144, fill_op=0.10, sw=0)
    f.waves(132, 308, 106)
    f.t(152, 140, "水", 15)
    # 水深 2 m 处的一点，压强待求（不标数值）
    f.dot(220, 228, 4)
    f.t(220, 206, "P = ？", 16)
    # 水深标尺：水面到该点所在深度
    f.ln((352, 106), (352, 228), sw=2.2, dash=True)
    f.ln((342, 106), (362, 106), sw=2.2)
    f.ln((342, 228), (362, 228), sw=2.2)
    f.t(382, 174, "2 m", 15)
    f.t(210, 286, "ρ水 = 1.0×10³ kg/m³，g 取 10", 15)
    return f.done()

# ---------------------------------------------------------------- 化学 4


def f_cnk_j013_q4():
    f = Fig("cnk_j013_q4")
    f.t(210, 36, "电解水装置（示意）", 17)
    # 水槽（整体上移，给下方电源留足空间）
    f.path([(70, 140), (70, 246), (350, 246), (350, 140)], sw=2.8)
    f.rect(72, 166, 276, 78, fill_op=0.10, sw=0)
    f.waves(84, 336, 166)
    # 两支倒置集气管
    for x, gas_h in ((150, 74), (270, 50)):
        f.path([(x - 30, 206), (x - 30, 84), (x + 30, 84), (x + 30, 206)],
               sw=2.6)
        f.rect(x - 28, 86, 56, gas_h, fill_op=0.22, sw=0)
        f.ln((x - 28, 86 + gas_h), (x + 28, 86 + gas_h), sw=2.0)
        f.ln((x, 206), (x, 234), sw=3.0)  # 电极
    f.t(150, 66, "氢气 ？ mL", 16)
    f.t(270, 66, "氧气 16 mL", 16)
    # 电源连线：左短粗线为负极接氢气端，右长线为正极接氧气端
    f.path([(150, 234), (150, 262), (196, 262)], sw=2.2)
    f.path([(270, 234), (270, 262), (224, 262)], sw=2.2)
    f.ln((196, 256), (196, 268), sw=5.0)
    f.ln((224, 252), (224, 272), sw=3.2)
    f.t(210, 292, "电源", 15)
    return f.done()

def f_cnk_h057_q4():
    f = Fig("cnk_h057_q4")
    f.t(210, 36, "酸碱中和滴定（示意）", 17)
    # 滴定管
    f.rect(192, 58, 36, 118, fill_op=0.10)
    for i in range(5):
        y = 76 + i * 22
        f.ln((192, y), (204, y), sw=1.8)
    f.path([(198, 176), (222, 176), (214, 204), (206, 204)], close=True,
           fill_op=0.10)
    f.dot(210, 216, 3.2)
    f.t(150, 100, "氢氧化钠", 15, anchor="end")
    f.t(150, 124, "0.20 mol/L", 15, anchor="end")
    f.t(240, 100, "消耗体积", 15, anchor="start")
    f.t(240, 124, "= ？ mL", 15, anchor="start")
    # 锥形瓶
    f.path([(196, 220), (224, 220), (224, 238), (262, 274), (158, 274),
            (196, 238)], close=True, fill_op=0.08)
    f.ln((182, 260), (238, 260), sw=2.0)
    f.t(210, 292, "盐酸 25 mL，0.10 mol/L（恰好完全反应）", 15)
    return f.done()


def f_cnk_h059_q2():
    f = Fig("cnk_h059_q2")
    f.t(210, 36, "锌铜原电池（示意）", 17)
    # 烧杯与稀硫酸
    f.path([(84, 118), (84, 254), (336, 254), (336, 118)], sw=2.8)
    f.rect(86, 156, 248, 96, fill_op=0.10, sw=0)
    f.waves(96, 324, 156)
    f.t(210, 238, "稀硫酸", 15)
    # 锌片 / 铜片
    f.rect(126, 96, 26, 128, fill_op=0.28)
    f.rect(268, 96, 26, 128, fill_op=0.28)
    f.t(120, 142, "锌片", 16, anchor="end")
    f.t(300, 142, "铜片", 16, anchor="start")
    # 导线与电流表
    f.path([(139, 96), (139, 66), (186, 66)], sw=2.4)
    f.path([(281, 96), (281, 66), (234, 66)], sw=2.4)
    f.circ(210, 66, 24, fill_op=0.06)
    f.t(210, 73, "A", 17)
    f.qmark(105, 198, 16)
    f.t(210, 288, "锌极是正极还是负极？", 16)
    return f.done()


def f_cnk_j034_q3():
    f = Fig("cnk_j034_q3")
    f.t(210, 36, "固体溶解（20 ℃）", 17)
    # 烧杯
    f.path([(118, 92), (118, 252), (302, 252), (302, 92)], sw=2.8)
    f.rect(120, 140, 180, 110, fill_op=0.10, sw=0)
    f.waves(130, 290, 140)
    f.t(168, 196, "水 50 g", 16)
    # 溶质小堆与匙
    f.path([(168, 252), (196, 224), (224, 252)], close=True, fill_op=0.30)
    f.ln((300, 108), (228, 222), sw=3.0)
    f.ell(224, 228, 16, 8, fill_op=0.20)
    f.t(210, 284, "溶解度 36 g，最多溶解 ？ g", 16)
    f.t(330, 100, "某物质", 15)
    return f.done()


FIGURES = {
    "cng_h058_q3": f_cng_h058_q3,
    "cng_h061_q2": f_cng_h061_q2,
    "cng_h012_q2": f_cng_h012_q2,
    "cng_h012_q3": f_cng_h012_q3,
    "cng_h070_q1": f_cng_h070_q1,
    "cng_h071_q1": f_cng_h071_q1,
    "cng_h079_q4": f_cng_h079_q4,
    "cnb_h103_q3": f_cnb_h103_q3,
    "cnb_h105_q4": f_cnb_h105_q4,
    "cnb_h058_q3": f_cnb_h058_q3,
    "cnb_h039_q3": f_cnb_h039_q3,
    "cnb_h077_q2": f_cnb_h077_q2,
    "cnb_h095_q2": f_cnb_h095_q2,
    "cnb_h062_q3": f_cnb_h062_q3,
    "cns_p229_q1": f_cns_p229_q1,
    "cns_p147_q2": f_cns_p147_q2,
    "cns_p084_q1": f_cns_p084_q1,
    "cns_p200_q3": f_cns_p200_q3,
    "cns_j066_q4": f_cns_j066_q4,
    "cns_j048_q1": f_cns_j048_q1,
    "cns_j054_q3": f_cns_j054_q3,
    "cnk_j013_q4": f_cnk_j013_q4,
    "cnk_h057_q4": f_cnk_h057_q4,
    "cnk_h059_q2": f_cnk_h059_q2,
    "cnk_j034_q3": f_cnk_j034_q3,
}

# 预览用题干/答案（抄自候选池，仅供预览核对，不进 SVG）
META = {
    "cng_h058_q3": ("geography", "A 地位于东经 60°，地方时为 8 时；B 地位于西经 30°。B 地的地方时是几时？（按 24 小时制，取整点，当日）", "2"),
    "cng_h061_q2": ("geography", "某日太阳直射赤道，北纬 30° 地方的正午太阳高度是多少度？", "60"),
    "cng_h012_q2": ("geography", "晴朗的白天，滨海地区近地面风向通常是？", "C 从海洋吹向陆地"),
    "cng_h012_q3": ("geography", "夜间山区近地面的风向通常是？", "D 山坡吹向山谷"),
    "cng_h070_q1": ("geography", "北半球气旋的水平气流运动方向是？", "D 逆时针方向向中心辐合"),
    "cng_h071_q1": ("geography", "北半球低纬度地区的信风带，盛行风向是？", "A 东北风"),
    "cng_h079_q4": ("geography", "某海域发生石油泄漏，该海域有一支自西向东的洋流。污染物的变化最可能是？", "D 随洋流向东扩散，污染范围扩大，同时稀释净化加快"),
    "cnb_h103_q3": ("biology", "某草原生态系统中，草被兔和鼠捕食；兔被狐和鹰捕食；鼠被狐、鹰和蛇捕食；蛇被鹰捕食。该食物网中共有多少条食物链？", "5"),
    "cnb_h105_q4": ("biology", "在食物链“草→兔→狐”中，若能量传递效率按最高值 20% 计算，狐要增加 1 kg 体重（能量折算以体重计），至少需要消耗草多少 kg？", "25"),
    "cnb_h058_q3": ("biology", "一对表现型正常的夫妇生了一个患白化病（常染色体隐性遗传）的孩子。他们再生一个孩子患白化病的概率是多少？请用分数表示。", "1/4"),
    "cnb_h039_q3": ("biology", "基因型为 AaBb 与 aaBb 的个体杂交（两对基因独立遗传），后代中基因型为 aaBb 的概率是多少？请用分数表示。", "1/4"),
    "cnb_h077_q2": ("biology", "血液中甲状腺激素含量升高时，会抑制下丘脑和垂体的分泌活动，这种调节方式属于？", "D 负反馈调节"),
    "cnb_h095_q2": ("biology", "某种群在理想条件下呈“J”形增长，初始数量 N0 为 100，λ 为 1.2。按 Nt = N0 × λ^t，3 年后种群数量是多少？", "172.8"),
    "cnb_h062_q3": ("biology", "某种群有 100 个个体，其中基因型 AA 有 30 个，Aa 有 60 个，aa 有 10 个，则 A 的基因频率是多少（用小数表示）？", "0.6"),
    "cns_p229_q1": ("science", "开关在电路中的作用是什么？", "C 控制电路的接通和断开"),
    "cns_p147_q2": ("science", "定滑轮的主要作用是什么？", "B 改变用力方向"),
    "cns_p084_q1": ("science", "把磁铁悬挂起来自由转动，静止时 N 极指向哪里？", "B 北方"),
    "cns_p200_q3": ("science", "正午太阳高度越高，影子会怎样？", "D 越短"),
    "cns_j066_q4": ("science", "体积为 2×10⁻⁴ m³ 的铁块浸没在水中，受到的浮力是多少 N？（g 取 10 N/kg，只填数值）", "2"),
    "cns_j048_q1": ("science", "入射光线与法线的夹角是 40°，反射角是多少？", "C 40°"),
    "cns_j054_q3": ("science", "水深 2 m 处，水产生的压强是多少 Pa？ρ水=1.0×10³ kg/m³，g取10，只填数值", "20000"),
    "cnk_j013_q4": ("chemistry", "电解水得到氧气 16 mL。按体积比，同时得到的氢气约是多少毫升？", "32"),
    "cnk_h057_q4": ("chemistry", "用 0.20 mol/L 的氢氧化钠滴定 25 mL、0.10 mol/L 的盐酸，恰好完全反应时消耗氢氧化钠多少毫升？", "25/2"),
    "cnk_h059_q2": ("chemistry", "在锌铜稀硫酸原电池中，锌极是？", "B 负极，锌失电子被氧化"),
    "cnk_j034_q3": ("chemistry", "20 ℃ 时某物质溶解度为 36 g。该温度下 50 g 水中最多能溶解这种物质多少克？", "18"),
}

BANNED = ("<script", "<image", "<foreignObject", "<use", "http://", "https://",
          "href", "xlink")


def text_width(s, size):
    """粗估文本宽度：全角按字号，半角按 0.55 字号。"""
    w = 0.0
    for ch in s:
        w += size if ord(ch) > 0x2E7F else size * 0.55
    return w


def validate():
    problems = []
    marker_ids = []
    for qid, fn in FIGURES.items():
        svg = fn()
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as e:
            problems.append("%s: XML 解析失败 %s" % (qid, e))
            continue
        vb = root.get("viewBox")
        if not vb:
            problems.append("%s: 缺 viewBox" % qid)
            continue
        _, _, vw, vh = (float(v) for v in vb.split())
        body = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
        for bad in BANNED:
            if bad in body:
                problems.append("%s: 含禁用内容 %s" % (qid, bad))
        ids = re.findall(r'id="([^"]+)"', svg)
        for i in ids:
            if not i.startswith("b5d_"):
                problems.append("%s: id %s 无 b5d_ 前缀" % (qid, i))
        marker_ids += ids
        for m in re.finditer(r'marker-end="url\(#([^)]+)\)"', svg):
            if m.group(1) not in ids:
                problems.append("%s: marker 引用 %s 未定义" % (qid, m.group(1)))
        # 坐标越界检查（元素属性）
        for el in root.iter():
            for attr in ("x", "cx", "x1", "x2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vw + 2):
                    problems.append("%s: %s=%s 横向越界" % (qid, attr, el.get(attr)))
            for attr in ("y", "cy", "y1", "y2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vh + 2):
                    problems.append("%s: %s=%s 纵向越界" % (qid, attr, el.get(attr)))
            if el.tag.endswith("text") and el.text:
                size = float(el.get("font-size", 16))
                tw = text_width(el.text, size)
                x = float(el.get("x"))
                anchor = el.get("text-anchor", "middle")
                left = x - tw / 2 if anchor == "middle" else (
                    x if anchor == "start" else x - tw)
                if left < 2 or left + tw > vw - 2:
                    problems.append("%s: 文本「%s」可能越界 (%.0f..%.0f)"
                                    % (qid, el.text, left, left + tw))
                y = float(el.get("y"))
                if y - size < 0 or y > vh - 1:
                    problems.append("%s: 文本「%s」纵向越界 y=%s"
                                    % (qid, el.text, y))
        # path 坐标越界（粗查 M/L/A 后的数值对）
        for d in re.findall(r'\bd="([^"]+)"', svg):
            nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', d)]
            # A 命令含半径/标志位，只粗查极值
            if nums and (max(nums) > max(vw, vh) + 2 or min(nums) < -2):
                problems.append("%s: path 坐标可能越界 %s" % (qid, d[:60]))
    dup = [i for i in set(marker_ids) if marker_ids.count(i) > 1]
    if dup:
        problems.append("marker id 重复: %s" % dup)
    if len(FIGURES) != 25:
        problems.append("题数 %d != 25" % len(FIGURES))
    if set(META) != set(FIGURES):
        problems.append("META 与 FIGURES id 不一致")
    return problems


def preview(path):
    cards = []
    for qid, fn in FIGURES.items():
        subj, prompt, answer = META[qid]
        cards.append(
            '<section><h2>%s · %s</h2><p>%s</p><p class="ans">答案：%s</p>'
            '<div class="fig">%s</div></section>'
            % (qid, subj, html.escape(prompt), html.escape(answer), fn()))
    doc = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
           '<title>补图批次5 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次5 D组 · 地理/生物/科学/化学 25题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    from collections import Counter
    print("批次5 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b5d_ 前缀且唯一、坐标/文本不越界。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
