#!/usr/bin/env python3
"""P1 补图批次8 组C：物理25题原创内联 SVG 生成器（自包含，无外部依赖）。

选题：Mac 公开仓 questions.json 中当前无 figure 的物理题，逐题核
prompt/choices/answer/explanation。构成：高中16（电路/电磁/波动光学/热学），
初中9（电路/光路/力学）。
预筛剔除（见 PRESCREEN）：图即答案/概念判别/纯公式代入无构型题。
红线：只画题干给定装置与给定量，待求量只留「？」；不标答案数值与
方向/增减结论。电路用国标符号（电阻矩形、电表圆圈标 A/V、电源长短线、
滑动变阻器滑片箭头）；折射角按 sin r = sin i / n 绘制（i=45°、n=1.5）。
只用 currentColor，字号 15-18，marker id 以 b8c_ 为前缀且全批唯一。

用法：
  python3 fig_batch8_c.py                干跑校验
  python3 fig_batch8_c.py --preview 路径  生成预览 HTML
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

META = {
    "cnp_h063_q1": ("某电容器所带电荷量为 4 μC 时，两极板间的电压为 20 V。它的电容是多少 μF？（只填数值）", "0.2"),
    "cnp_h065_q3": ("带电颗粒（重力不计）的电荷量 q = 2×10⁻⁶ C，质量 m = 1×10⁻⁶ kg，从静止开始经 U = 100 V 的电压加速。它获得的速度是多少 m/s？（只填数值）", "20"),
    "cnp_h069_q3": ("一根粗细均匀的电阻丝电阻为 4 Ω，把它均匀拉长到原长的 3 倍（体积不变），它的电阻变为多少 Ω？（只填数值）", "36"),
    "cnp_h072_q4": ("1 Ω 和 99 Ω 的两个电阻并联，总电阻最接近下列哪个数值？", "D（0.99 Ω）"),
    "cnp_h077_q4": ("某家庭进户线上的断路器（空气开关）额定电流为 16 A，家庭电路电压 220 V，同时工作的用电器总功率最大不能超过多少 W？（只填数值）", "3520"),
    "cnp_h078_q2": ("电池内部的非静电力把 2 C 的正电荷从负极移到正极，做功 3 J，这个电池的电动势是多少 V？（只填数值）", "1.5"),
    "cnp_h107_q4": ("一辆汽车以 20 m/s 的速度匀速驶向前方山崖，鸣笛后 3 s 听到回声。已知声速为 340 m/s，鸣笛时汽车离山崖多远？（单位 m，只填数值）", "540"),
    "cnp_h109_q3": ("静止声源发出频率为 400 Hz 的声音，声速为 340 m/s。观察者以 34 m/s 的速度迎着声源运动，他每秒接收到的完整波的个数（即接收频率）是多少 Hz？（只填数值）", "440"),
    "cnp_h110_q2": ("光在真空中的速度为 3×10⁸ m/s，玻璃的折射率为 1.5。光在玻璃中的传播速度是多少？", "D（2×10⁸ m/s）"),
    "cnp_h117_q3": ("向月球发射激光脉冲，从发射到接收到反射回来的激光共用时 2.56 s。取光速为 3.0×10⁸ m/s，月球到地球的距离约为多少 km？（只填数值）", "384000"),
    "cnp_h119_q2": ("某磁电式电流表，通过 2 mA 电流时指针偏转 20°。在量程内通过 6 mA 电流时，指针偏转多少度？（只填数值）", "60"),
    "cnp_h123_q4": ("质子在回旋加速器中被加速到 20 MeV 射出，每次通过狭缝获得的能量都是 0.1 MeV。质子在 D 形盒中共绕行多少圈？（只填数值）", "100"),
    "cnp_h132_q3": ("某交变电流在一个周期内，前半个周期的电流恒为 1 A，后半个周期的电流恒为 -7 A（方向相反）。求该交变电流的有效值（单位 A，只填数值）。", "5"),
    "cnp_h133_q1": ("理想变压器的原线圈匝数 n1 = 1100，副线圈匝数 n2 = 60，原线圈接 220 V 交流电，求副线圈两端的电压（单位 V，只填数值）。", "12"),
    "cnp_h152_q1": ("一定质量的气体做等温压缩，体积由 6.0 L 变为 2.0 L，压强原来为 1.0 atm，则压缩后压强为", "A（3.0 atm）"),
    "cnp_h160_q3": ("一定质量的理想气体在恒定压强 1.0×10⁵ Pa 下膨胀，体积由 0.0020 m³ 增大到 0.0050 m³，同时从外界吸收热量 700 J，则气体内能的变化量 ΔU 为多少 J？（增加为正，减少为负，只填数值）", "400"),
    "cnp_024_q4": ("用两个凸透镜做望远镜，手上有焦距 50 cm 和 5 cm 的透镜，物镜应选哪一个？", "B（焦距 50 cm 的透镜）"),
    "cnp_036_q3": ("一个重 600 N 的人双脚站在水平地面上，每只脚与地面的接触面积为 0.02 m²，他对地面的压强是多少 Pa？（只填数值）", "15000"),
    "cnp_037_q1": ("水深 2 m 处，水产生的压强是多少 Pa？（ρ水 = 1.0×10³ kg/m³，g 取 10 N/kg，只填数值）", "20000"),
    "cnp_042_q2": ("体积为 2×10⁻⁴ m³ 的铁块浸没在水中，受到的浮力是多少 N？（g 取 10 N/kg，只填数值）", "2"),
    "cnp_045_q2": ("用 50 N 的水平推力把箱子沿水平地面推动 4 m，推力做的功是多少 J？（只填数值）", "200"),
    "cnp_068_q2": ("滑动变阻器铭牌上标有“20 Ω 1 A”，“20 Ω”表示什么？", "C（最大阻值为 20 Ω）"),
    "cnp_071_q2": ("通过一个 20 Ω 电阻的电流为 0.5 A，它两端的电压是多少 V？（只填数值）", "10"),
    "cnp_074_q2": ("电能表月初示数 1235.6 kW·h，月末示数 1335.6 kW·h，这个月用电多少 kW·h？（只填数值）", "100"),
    "cnp_075_q4": ("标有“220 V 100 W”的灯泡，正常发光时的电阻是多少？", "C（484 Ω）"),
}

PRESCREEN = [
    "图即答案/概念判别剔除：平面镜像大小、池水变浅、凸透镜光心光线、串并联判别、螺线管磁极、楞次定律趋势、衍射条纹宽窄等",
    "纯公式代入无构型剔除：单位换算、光速/波长直算、焦耳热直算等无装置题",
    "方向即待求剔除：安培力/洛伦兹力方向、感应电流方向、合力方向类题目不画结论箭头，故未选",
]


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b8c_%s_%d" % (self.qid, self._mk)
        self.defs.append(
            '<marker id="%s" viewBox="0 0 10 10" refX="8.5" refY="5" '
            'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker>' % mid)
        return mid

    def raw(self, s):
        self.parts.append(s)

    def ln(self, a, b, sw=2.4, dash=None, op=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        o = ' stroke-opacity="%s"' % op if op is not None else ""
        self.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                 'stroke="currentColor" stroke-width="%s" stroke-linecap="round"%s%s/>'
                 % (_fmt(a[0]), _fmt(a[1]), _fmt(b[0]), _fmt(b[1]), sw, d, o))

    def arr(self, a, b, sw=2.4, dash=None):
        mid = self._marker()
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" '
                 'stroke="currentColor" stroke-width="%s" stroke-linecap="round"%s '
                 'marker-end="url(#%s)"/>'
                 % (_fmt(a[0]), _fmt(a[1]), _fmt(b[0]), _fmt(b[1]), sw, d, mid))

    def path(self, pts, sw=2.4, dash=None, fill_op=None, close=False):
        d = "M" + " L".join("%s,%s" % (_fmt(x), _fmt(y)) for x, y in pts)
        if close:
            d += " Z"
        fill = ('fill="currentColor" fill-opacity="%s"' % fill_op
                if fill_op is not None else 'fill="none"')
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        self.raw('<path d="%s" %s stroke="currentColor" stroke-width="%s" '
                 'stroke-linejoin="round" stroke-linecap="round"%s/>'
                 % (d, fill, sw, da))

    def arc(self, cx, cy, r, a0, a1, sw=2.0):
        pts = []
        n = max(8, int(abs(a1 - a0) / 4))
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(t), cy - r * math.sin(t)))
        self.path(pts, sw)

    def arc_arr(self, cx, cy, r, a0, a1, sw=2.2):
        pts = []
        n = max(10, int(abs(a1 - a0) / 3))
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(t), cy - r * math.sin(t)))
        mid = self._marker()
        d = "M" + " L".join("%s,%s" % (_fmt(x), _fmt(y)) for x, y in pts)
        self.raw('<path d="%s" fill="none" stroke="currentColor" '
                 'stroke-width="%s" stroke-linecap="round" marker-end="url(#%s)"/>'
                 % (d, sw, mid))

    def box(self, x, y, w, h, op=None, sw=2.4):
        fill = ('fill="currentColor" fill-opacity="%s"' % op
                if op is not None else 'fill="none"')
        self.raw('<rect x="%s" y="%s" width="%s" height="%s" %s '
                 'stroke="currentColor" stroke-width="%s"/>'
                 % (_fmt(x), _fmt(y), _fmt(w), _fmt(h), fill, sw))

    def ring(self, x, y, r, sw=2.4, op=None, dash=None):
        fill = ('fill="currentColor" fill-opacity="%s"' % op
                if op is not None else 'fill="none"')
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        self.raw('<circle cx="%s" cy="%s" r="%s" %s stroke="currentColor" '
                 'stroke-width="%s"%s/>' % (_fmt(x), _fmt(y), _fmt(r), fill, sw, da))

    def dot(self, x, y, r=4):
        self.raw('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>'
                 % (_fmt(x), _fmt(y), _fmt(r)))

    def t(self, x, y, s, size=16, anchor="middle"):
        self.raw('<text x="%s" y="%s" font-size="%s" text-anchor="%s" '
                 'fill="currentColor">%s</text>'
                 % (_fmt(x), _fmt(y), size, anchor, html.escape(s)))

    def dim_h(self, x0, x1, y, label, lab_dy=-8):
        self.ln((x0, y - 6), (x0, y + 6), 1.8)
        self.ln((x1, y - 6), (x1, y + 6), 1.8)
        self.arr((x0 + 4, y), (x1 - 4, y), 1.8)
        self.arr((x1 - 4, y), (x0 + 4, y), 1.8)
        if label:
            self.t((x0 + x1) / 2, y + lab_dy, label)

    def dim_v(self, x, y0, y1, label):
        self.ln((x - 6, y0), (x + 6, y0), 1.8)
        self.ln((x - 6, y1), (x + 6, y1), 1.8)
        self.arr((x, y0 + 4), (x, y1 - 4), 1.8)
        self.arr((x, y1 - 4), (x, y0 + 4), 1.8)
        if label:
            self.t(x + 14, (y0 + y1) / 2 + 6, label, 15, anchor="start")

    def svg(self):
        defs = "<defs>%s</defs>" % "".join(self.defs) if self.defs else ""
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
                'role="img">%s%s</svg>'
                % (self.w, self.h, defs, "".join(self.parts)))


# ------------------------------------------------------------------ 小部件
def battery_v(f, x, y):
    """竖直导线上的电源：长线正极在上、短粗线负极在下，中心 (x,y)。"""
    f.ln((x - 20, y - 7), (x + 20, y - 7), 2.6)
    f.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>'
          % (_fmt(x - 10), _fmt(y + 7), _fmt(x + 10), _fmt(y + 7)))


def resistor_h(f, x, y, length=80, label=None, lab_dy=-18):
    bw, bh = 54, 20
    bx = x + (length - bw) / 2
    f.ln((x, y), (bx, y))
    f.ln((bx + bw, y), (x + length, y))
    f.box(bx, y - bh / 2, bw, bh, op=0.12)
    if label:
        f.t(x + length / 2, y + lab_dy, label)


def resistor_v(f, x, y, length=80, label=None, lab_dx=42):
    bw, bh = 20, 54
    by = y + (length - bh) / 2
    f.ln((x, y), (x, by))
    f.ln((x, by + bh), (x, y + length))
    f.box(x - bw / 2, by, bw, bh, op=0.12)
    if label:
        f.t(x + lab_dx, y + length / 2 + 6, label)


def meter(f, x, y, letter, r=20):
    f.ring(x, y, r, op=0.06)
    f.t(x, y + 6, letter, 17)


def ground(f, x0, x1, y):
    f.ln((x0, y), (x1, y), 2.6)
    x = x0 + 8
    while x < x1 - 4:
        f.ln((x, y), (x - 8, y + 10), 1.8)
        x += 22


def caption(f, s, y=282):
    f.t(f.w / 2, y, s, 16)


def ac_source(f, x, y, r=20):
    f.ring(x, y, r, op=0.05)
    pts = [(x - 11 + 22 * k / 20, y - 6 * math.sin(2 * math.pi * k / 20))
           for k in range(21)]
    f.path(pts, 2.0)


def inductor_v(f, x, y0, y1, bumps=4, r=11, side=1):
    pts = []
    h = (y1 - y0) / bumps
    for i in range(bumps):
        cy = y0 + h * (i + 0.5)
        for k in range(9):
            t = math.pi * k / 8
            pts.append((x + side * r * math.sin(t), cy - (h / 2) * math.cos(t)))
    f.path(pts, 2.4)


def piston_cyl(f, x, y_top, w, gas_h, label_lines):
    """竖直气缸：缸壁开口向上，活塞压在气体上方，气体高 gas_h。"""
    y_bot = y_top + 130
    f.ln((x, y_top), (x, y_bot), 2.6)
    f.ln((x + w, y_top), (x + w, y_bot), 2.6)
    f.ln((x, y_bot), (x + w, y_bot), 2.6)
    py = y_bot - gas_h
    f.box(x + 3, py, w - 6, 12, op=0.18)
    f.ln((x + w / 2, py), (x + w / 2, py - 26), 2.6)
    for i, s in enumerate(label_lines):
        f.t(x + w / 2, y_bot + 26 + i * 22, s, 15)


# ------------------------------------------------------------------ 高中电路/电磁
def fig_h063_q1():
    f = Fig("cnp_h063_q1")
    f.ln((168, 70), (168, 210), 4.2)
    f.ln((252, 70), (252, 210), 4.2)
    for y in (102, 140, 178):
        f.t(186, y + 6, "+", 17)
        f.t(234, y + 6, "−", 17)
    f.ln((110, 140), (168, 140)); f.ln((252, 140), (310, 140))
    f.t(210, 44, "平行板电容器（示意）", 15)
    f.t(210, 240, "Q = 4 μC，U = 20 V", 15)
    caption(f, "电容 C = ？ μF")
    return f.svg()


def fig_h065_q3():
    f = Fig("cnp_h065_q3")
    f.ln((150, 66), (150, 214), 4.2)
    f.ln((282, 66), (282, 214), 4.2)
    f.t(128, 84, "+", 17); f.t(304, 84, "−", 17)
    f.t(150, 44, "加速电场 U = 100 V", 15)
    f.ring(188, 140, 13, op=0.10)
    f.t(188, 146, "+", 16)
    f.arr((206, 140), (262, 140), 2.4)
    f.t(216, 118, "由静止加速", 15)
    f.t(210, 240, "q = 2×10⁻⁶ C，m = 1×10⁻⁶ kg", 15)
    caption(f, "获得的速度 v = ？")
    return f.svg()


def fig_h069_q3():
    f = Fig("cnp_h069_q3")
    f.t(210, 40, "电阻丝均匀拉长（体积不变）", 15)
    f.box(80, 76, 110, 22, op=0.12)
    f.t(135, 66, "原长 L，R = 4 Ω", 15)
    # 拉长到 3L、横截面积变为 1/3，厚度按 1/√3 ≈ 0.58 绘制
    f.box(55, 156, 310, 13, op=0.12)
    f.dim_h(55, 365, 196, "拉长后 3L", lab_dy=24)
    f.t(210, 138, "变细", 15)
    caption(f, "拉长后电阻 R′ = ？")
    return f.svg()


def fig_h072_q4():
    f = Fig("cnp_h072_q4")
    T, B = 88, 212
    f.ln((70, T), (330, T)); f.ln((70, B), (330, B))
    f.dot(70, T, 4); f.dot(70, B, 4)
    f.t(52, 156, "两端", 15)
    resistor_v(f, 170, T, B - T)
    f.t(170, 66, "1 Ω", 15)
    resistor_v(f, 290, T, B - T)
    f.t(290, 66, "99 Ω", 15)
    for x in (170, 290):
        f.dot(x, T, 3.5); f.dot(x, B, 3.5)
    caption(f, "两电阻并联，总电阻 R = ？", y=258)
    return f.svg()


def fig_h077_q4():
    f = Fig("cnp_h077_q4")
    T, B = 92, 214
    f.ln((46, T), (74, T)); f.ln((140, T), (356, T)); f.ln((46, B), (356, B))
    f.box(74, T - 16, 66, 32, op=0.10)
    f.t(107, T + 6, "断路器", 15)
    f.t(107, 62, "额定 16 A", 15)
    f.t(46, 156, "进户", 15, anchor="start")
    f.t(46, 180, "220 V", 15, anchor="start")
    for x, name in ((224, "用电器"), (330, "用电器")):
        f.ln((x, T), (x, 124)); f.ln((x, 182), (x, B))
        f.box(x - 32, 124, 64, 58, op=0.08)
        f.t(x, 160, name, 15)
        f.dot(x, T, 3.5); f.dot(x, B, 3.5)
    f.t(277, 62, "各用电器并联", 15)
    caption(f, "总功率最大 P = ？", y=258)
    return f.svg()


def fig_h078_q2():
    f = Fig("cnp_h078_q2")
    f.box(118, 74, 184, 128, op=0.04)
    f.t(210, 52, "电池内部（示意）", 15)
    # 左负极（短粗）、右正极（长线）
    f.raw('<line x1="150" y1="116" x2="150" y2="160" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>')
    f.ln((270, 104), (270, 172), 2.6)
    f.t(150, 192, "负极 −", 15)
    f.t(270, 192, "正极 +", 15)
    f.arr((164, 138), (256, 138), 2.6, dash="7 5")
    f.t(210, 118, "非静电力移送", 15)
    f.t(210, 240, "q = 2 C，做功 W = 3 J", 15)
    caption(f, "电动势 E = ？")
    return f.svg()


def fig_h107_q4():
    f = Fig("cnp_h107_q4")
    ground(f, 40, 386, 216)
    # 汽车（示意）
    f.box(66, 172, 78, 24, op=0.08)
    f.box(86, 154, 40, 18, op=0.08)
    f.ring(86, 206, 10, op=0.10); f.ring(126, 206, 10, op=0.10)
    f.arr((152, 178), (196, 178), 2.6)
    f.t(105, 140, "汽车 20 m/s", 15)
    f.t(105, 248, "鸣笛处", 15)
    # 山崖
    f.path([(330, 216), (330, 84), (362, 64), (386, 84), (386, 216)], fill_op=0.08, close=True)
    f.t(358, 44, "山崖", 15)
    # 声波往返（虚线弧，只示意路径）
    f.arc(318, 150, 42, 115, 245, sw=1.9)
    f.arc(318, 150, 66, 125, 235, sw=1.9)
    f.t(200, 104, "声速 340 m/s", 15)
    f.t(200, 128, "3 s 听到回声", 15)
    f.dim_h(105, 330, 262, "鸣笛时距离 s = ？", lab_dy=-10)
    return f.svg()


def fig_h109_q3():
    f = Fig("cnp_h109_q3")
    f.dot(92, 150, 7)
    f.t(92, 116, "静止声源", 15)
    f.t(74, 198, "f = 400 Hz", 15)
    for r in (34, 62, 90):
        f.arc(92, 150, r, -52, 52, sw=1.9)
    f.t(210, 66, "声速 340 m/s", 15)
    # 观察者
    f.ring(330, 118, 12, op=0.08)
    f.ln((330, 130), (330, 168), 2.6)
    f.ln((330, 168), (316, 196), 2.6)
    f.ln((330, 168), (344, 196), 2.6)
    f.arr((306, 140), (262, 140), 2.6)
    f.t(330, 224, "观察者 34 m/s", 15)
    caption(f, "接收频率 f′ = ？", y=262)
    return f.svg()


def fig_h110_q2():
    f = Fig("cnp_h110_q2")
    # 界面 y=150，上空气下玻璃；入射角 45°，折射角 asin(sin45/1.5)=28.1°
    f.ln((56, 150), (364, 150), 2.6)
    for x in range(76, 364, 28):
        f.ln((x, 150), (x - 10, 162), 1.6, op=0.7)
    f.t(92, 84, "真空（空气）", 15)
    f.t(92, 228, "玻璃 n = 1.5", 15)
    ox, oy = 210, 150
    f.ln((ox, 62), (ox, 238), 1.8, dash="7 6")
    f.t(ox + 30, 76, "法线", 15)
    ix, iy = ox - 88 * math.sin(math.radians(45)), oy - 88 * math.cos(math.radians(45))
    f.arr((ix, iy), (ox - 6, oy - 6), 2.6)
    rx, ry = ox + 92 * math.sin(math.radians(28.1)), oy + 92 * math.cos(math.radians(28.1))
    f.arr((ox + 4, oy + 7), (rx, ry), 2.6)
    f.t(118, 118, "入射光", 15)
    f.t(292, 216, "折射光", 15)
    f.t(210, 40, "c = 3×10⁸ m/s（示意光路）", 15)
    caption(f, "玻璃中光速 v = ？", y=268)
    return f.svg()


def fig_h117_q3():
    f = Fig("cnp_h117_q3")
    f.ring(92, 158, 42, op=0.08)
    f.t(92, 164, "地球", 15)
    f.ring(336, 104, 24, op=0.08)
    f.t(336, 110, "月球", 15)
    f.arr((130, 132), (304, 108), 2.4, dash="8 6")
    f.arr((306, 126), (134, 152), 2.4, dash="8 6")
    f.t(216, 92, "激光脉冲往返", 15)
    f.t(216, 196, "共用时 2.56 s", 15)
    f.t(216, 222, "c = 3.0×10⁸ m/s", 15)
    caption(f, "地月距离 s = ？ km", y=262)
    return f.svg()


def fig_h119_q2():
    f = Fig("cnp_h119_q2")
    cx, cy = 210, 206
    f.arc(cx, cy, 118, 25, 155, sw=2.4)
    for a in range(30, 151, 15):
        t = math.radians(a)
        f.ln((cx + 106 * math.cos(t), cy - 106 * math.sin(t)),
             (cx + 118 * math.cos(t), cy - 118 * math.sin(t)), 1.8)
    # 零位在左端（150°），偏转 20° 指针在 130°
    t0 = math.radians(150)
    f.ln((cx, cy), (cx + 92 * math.cos(t0), cy - 92 * math.sin(t0)), 1.8, dash="6 5")
    f.t(cx + 134 * math.cos(t0), cy - 134 * math.sin(t0) + 5, "0", 15)
    t1 = math.radians(130)
    f.arr((cx, cy), (cx + 100 * math.cos(t1), cy - 100 * math.sin(t1)), 2.6)
    f.dot(cx, cy, 5)
    f.arc(cx, cy, 62, 130, 150, sw=1.8)
    f.t(112, 116, "20°", 15)
    f.t(210, 244, "2 mA 时偏转 20°（示意表盘）", 15)
    caption(f, "6 mA 时偏转 θ = ？", y=272)
    return f.svg()


def fig_h123_q4():
    f = Fig("cnp_h123_q4")
    f.t(210, 26, "回旋加速器（示意）", 15)
    for sgn in (-1, 1):
        pts = []
        for k in range(25):
            t = math.radians(-90 + 180 * k / 24)
            pts.append((210 + sgn * 10 + sgn * 92 * math.cos(t),
                        156 + 76 * math.sin(t)))
        f.path(pts, sw=2.6)
        f.ln((210 + sgn * 10, 80), (210 + sgn * 10, 232), 2.6)
    f.t(154, 162, "D 形盒", 15)
    f.t(266, 162, "D 形盒", 15)
    f.t(210, 56, "狭缝", 15)
    f.ln((210, 62), (210, 76), 1.8)
    f.t(210, 252, "每次过狭缝 +0.1 MeV，射出 20 MeV", 15)
    caption(f, "质子共绕行多少圈？", y=280)
    return f.svg()


def fig_h132_q3():
    f = Fig("cnp_h132_q3")
    ox, oy = 92, 150
    f.arr((ox, 238), (ox, 52), 2.2)
    f.arr((ox, oy), (368, oy), 2.2)
    f.t(58, 60, "i / A", 15)
    f.t(362, 176, "t", 15)
    # 前半周期 +1（小台阶）、后半周期 -7（大台阶），纵轴比例 9 px/A
    f.path([(ox, oy - 9), (ox + 124, oy - 9), (ox + 124, oy + 63),
            (ox + 248, oy + 63)], sw=2.8)
    f.ln((ox + 124, oy - 6), (ox + 124, oy + 6), 1.8)
    f.ln((ox + 248, oy - 6), (ox + 248, oy + 6), 1.8)
    f.t(ox + 62, oy - 28, "+1 A", 15)
    f.t(ox + 186, oy + 90, "−7 A", 15)
    f.t(ox + 104, oy + 28, "T/2", 15)  # 左移避开波形竖直跌落线
    f.t(ox + 248, oy + 28, "T", 15)
    f.t(210, 40, "一个周期内的电流（示意）", 15)
    caption(f, "有效值 I = ？", y=282)
    return f.svg()


def fig_h133_q1():
    f = Fig("cnp_h133_q1")
    f.ln((196, 66), (196, 226), 3.0)
    f.ln((224, 66), (224, 226), 3.0)
    inductor_v(f, 168, 104, 188, bumps=5, r=13, side=-1)
    f.ln((168, 104), (92, 104)); f.ln((168, 188), (92, 188))
    f.ln((92, 104), (92, 126)); f.ln((92, 166), (92, 188))
    ac_source(f, 92, 146, 20)
    f.t(92, 222, "220 V 交流", 15)
    f.t(140, 84, "n1 = 1100", 15)
    inductor_v(f, 252, 118, 174, bumps=3, r=13, side=1)
    f.ln((252, 118), (340, 118)); f.ln((252, 174), (340, 174))
    f.dot(340, 118, 4); f.dot(340, 174, 4)
    f.t(286, 96, "n2 = 60", 15)
    f.t(352, 152, "U2 = ？", 15)
    caption(f, "理想变压器（匝数示意），U2 = ？")
    return f.svg()


def fig_h152_q1():
    f = Fig("cnp_h152_q1")
    f.t(210, 40, "等温压缩（温度不变）", 15)
    piston_cyl(f, 78, 66, 96, 108, ["V1 = 6.0 L", "p1 = 1.0 atm"])
    piston_cyl(f, 252, 66, 96, 36, ["V2 = 2.0 L", "p2 = ？"])
    f.arr((188, 130), (238, 130), 2.6)
    caption(f, "压缩后压强 p2 = ？", y=286)
    return f.svg()


def fig_h160_q3():
    f = Fig("cnp_h160_q3")
    f.t(210, 40, "等压膨胀 p = 1.0×10⁵ Pa", 15)
    piston_cyl(f, 66, 66, 88, 44, ["V1 = 0.0020 m³"])
    piston_cyl(f, 262, 66, 88, 110, ["V2 = 0.0050 m³"])
    f.arr((168, 130), (248, 130), 2.6)
    f.t(208, 112, "膨胀", 15)
    f.arr((208, 224), (208, 196), 2.4)
    f.t(208, 246, "吸热 Q = 700 J", 15)
    caption(f, "内能变化量 ΔU = ？", y=282)
    return f.svg()


# ------------------------------------------------------------------ 初中
def fig_024_q4():
    f = Fig("cnp_024_q4")
    f.t(210, 40, "两块凸透镜（示意，大小不代表焦距）", 15)
    for x, lab in ((162, "f = 50 cm"), (258, "f = 5 cm")):
        f.path([(x, 74), (x + 16, 112), (x, 150), (x - 16, 112)], close=True, fill_op=0.08)
        f.t(x, 178, lab, 15)
    f.box(64, 206, 272, 36, op=0.04)
    f.t(134, 230, "物镜位置 ？", 15)
    f.t(276, 230, "目镜位置", 15)
    f.t(362, 230, "眼", 15)
    caption(f, "物镜应选哪块透镜？", y=272)
    return f.svg()


def fig_036_q3():
    f = Fig("cnp_036_q3")
    ground(f, 60, 360, 226)
    f.ring(210, 76, 18, op=0.06)
    f.ln((210, 94), (210, 158), 3.0)
    f.ln((210, 112), (176, 140), 2.6)
    f.ln((210, 112), (244, 140), 2.6)
    f.ln((210, 158), (188, 222), 3.0)
    f.ln((210, 158), (232, 222), 3.0)
    f.box(166, 218, 36, 8, op=0.15)
    f.box(218, 218, 36, 8, op=0.15)
    f.arr((258, 108), (258, 168), 2.6)
    f.t(302, 142, "G = 600 N", 15)
    f.t(210, 256, "每只脚接触面积 0.02 m²", 15)
    caption(f, "对地面压强 p = ？", y=284)
    return f.svg()


def fig_037_q1():
    f = Fig("cnp_037_q1")
    f.box(110, 54, 190, 172, op=0.05)
    f.ln((110, 86), (300, 86), 2.2)
    for x in range(126, 300, 26):
        f.arc(x, 86, 10, 180, 360, sw=1.6)
    f.t(205, 76, "水面", 15)
    f.dot(205, 196, 5)
    f.t(238, 202, "该点", 15, anchor="start")
    f.dim_v(332, 86, 196, "h = 2 m")
    f.t(205, 252, "ρ水 = 1.0×10³ kg/m³，g = 10 N/kg", 15)
    caption(f, "该点水压强 p = ？", y=282)
    return f.svg()


def fig_042_q2():
    f = Fig("cnp_042_q2")
    f.box(96, 58, 228, 168, op=0.05)
    f.ln((96, 84), (324, 84), 2.2)
    for x in range(112, 310, 26):
        f.arc(x, 84, 10, 180, 360, sw=1.6)
    f.t(210, 76, "水", 15)
    f.box(176, 128, 68, 56, op=0.16)
    f.t(210, 162, "铁块", 15)
    f.t(210, 252, "V = 2×10⁻⁴ m³，浸没，g = 10 N/kg", 15)
    caption(f, "受到的浮力 F浮 = ？", y=282)
    return f.svg()


def fig_045_q2():
    f = Fig("cnp_045_q2")
    ground(f, 48, 380, 200)
    f.box(196, 126, 84, 74, op=0.10)
    f.t(238, 168, "箱子", 15)
    f.arr((110, 154), (188, 154), 2.8)
    f.t(128, 132, "F = 50 N", 15)
    f.dim_h(150, 330, 230, "推动距离 s = 4 m", lab_dy=24)
    caption(f, "推力做的功 W = ？", y=280)
    return f.svg()


def fig_068_q2():
    f = Fig("cnp_068_q2")
    # 滑动变阻器国标符号：电阻矩形 + 滑片箭头接触
    f.ln((70, 150), (130, 150)); f.ln((290, 150), (350, 150))
    f.box(130, 134, 160, 32, op=0.10)
    f.ln((210, 96), (210, 134), 2.6)
    f.arr((210, 110), (210, 130), 2.4)
    f.ln((210, 96), (292, 96)); f.dot(292, 96, 4)
    f.t(210, 78, "滑片 P", 15)
    f.dot(70, 150, 4); f.dot(350, 150, 4)
    f.box(150, 196, 120, 36, op=0.06)
    f.t(210, 220, "铭牌 20 Ω 1 A", 15)
    caption(f, "“20 Ω”表示什么？", y=268)
    return f.svg()


def fig_071_q2():
    f = Fig("cnp_071_q2")
    T, B = 92, 212
    f.ln((84, T), (150, T)); f.ln((190, T), (216, T)); f.ln((296, T), (336, T))
    meter(f, 170, T, "A", 20)
    resistor_h(f, 216, T, 80)
    f.t(256, 66, "R = 20 Ω", 15)
    f.t(170, 66, "0.5 A", 15)
    f.ln((84, T), (84, 145)); f.ln((84, 159), (84, B)); battery_v(f, 84, 152)
    f.ln((336, T), (336, B)); f.ln((84, B), (336, B))
    # 电压表并联支路跨接电阻两端，读数待求
    f.ln((216, T), (216, 152)); f.ln((216, 152), (236, 152))
    meter(f, 256, 152, "V", 20)
    f.ln((276, 152), (296, 152)); f.ln((296, 152), (296, T))
    f.dot(216, T, 3.5); f.dot(296, T, 3.5)
    f.t(256, 194, "U = ？", 15)
    caption(f, "电阻两端电压 U = ？", y=252)
    return f.svg()


def fig_074_q2():
    f = Fig("cnp_074_q2")
    for x, lab, val in ((64, "月初示数", "1235.6"), (238, "月末示数", "1335.6")):
        f.box(x, 84, 118, 96, op=0.05)
        f.ring(x + 59, 118, 20, op=0.06)
        f.ln((x + 59, 118), (x + 72, 106), 2.2)
        f.box(x + 18, 146, 82, 22, op=0.10)
        f.t(x + 59, 162, val, 15)
        f.t(x + 59, 66, lab, 15)
    f.arr((190, 132), (230, 132), 2.6)
    f.t(210, 212, "单位 kW·h", 15)
    caption(f, "这个月用电多少 kW·h？", y=252)
    return f.svg()


def fig_075_q4():
    f = Fig("cnp_075_q4")
    T, B = 96, 210
    f.ln((92, T), (92, 127)); f.ln((92, 179), (92, B))
    ac_source(f, 92, 153, 26)
    f.t(92, 240, "220 V", 15)
    f.ln((92, T), (300, T)); f.ln((92, B), (300, B))
    f.ln((300, T), (300, 127)); f.ln((300, 179), (300, B))
    f.ring(300, 153, 26, op=0.06)
    f.ln((284, 137), (316, 169), 2.2)
    f.ln((316, 137), (284, 169), 2.2)
    f.t(300, 66, "灯泡 220 V 100 W", 15)
    f.t(196, 146, "正常发光", 15)
    caption(f, "正常发光时电阻 R = ？", y=252)
    return f.svg()


FIGURES = {
    "cnp_h063_q1": fig_h063_q1,
    "cnp_h065_q3": fig_h065_q3,
    "cnp_h069_q3": fig_h069_q3,
    "cnp_h072_q4": fig_h072_q4,
    "cnp_h077_q4": fig_h077_q4,
    "cnp_h078_q2": fig_h078_q2,
    "cnp_h107_q4": fig_h107_q4,
    "cnp_h109_q3": fig_h109_q3,
    "cnp_h110_q2": fig_h110_q2,
    "cnp_h117_q3": fig_h117_q3,
    "cnp_h119_q2": fig_h119_q2,
    "cnp_h123_q4": fig_h123_q4,
    "cnp_h132_q3": fig_h132_q3,
    "cnp_h133_q1": fig_h133_q1,
    "cnp_h152_q1": fig_h152_q1,
    "cnp_h160_q3": fig_h160_q3,
    "cnp_024_q4": fig_024_q4,
    "cnp_036_q3": fig_036_q3,
    "cnp_037_q1": fig_037_q1,
    "cnp_042_q2": fig_042_q2,
    "cnp_045_q2": fig_045_q2,
    "cnp_068_q2": fig_068_q2,
    "cnp_071_q2": fig_071_q2,
    "cnp_074_q2": fig_074_q2,
    "cnp_075_q4": fig_075_q4,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    w = 0.0
    for ch in s:
        w += size if ord(ch) > 0x2E7F else size * 0.55
    return w


def validate(figs):
    errs, warns = [], []
    if len(figs) != 25:
        errs.append("数量不是 25：%d" % len(figs))
    if set(figs) != set(META):
        errs.append("FIGURES 与 META 的 id 不一致")
    seen_markers = {}
    for qid, svg in figs.items():
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as ex:
            errs.append("%s SVG 不合法 XML：%s" % (qid, ex))
            continue
        if root.tag.split("}")[-1] != "svg":
            errs.append("%s 根元素不是 svg" % qid)
        vb = (root.attrib.get("viewBox") or "").split()
        if len(vb) != 4:
            errs.append("%s 缺 viewBox" % qid)
            continue
        W, H = float(vb[2]), float(vb[3])
        body = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
        if re.search(r"https?://|href\s*=", body):
            errs.append("%s 含外链" % qid)
        for bad in ("<script", "<image", "<foreignObject", "<use"):
            if bad in svg:
                errs.append("%s 含禁用元素 %s" % (qid, bad))
        if re.search(r"#[0-9a-fA-F]{3,8}\b|rgb\(|fill=\"(?!none|currentColor)", svg):
            errs.append("%s 出现非 currentColor 颜色" % qid)
        mids = re.findall(r'marker id="([^"]+)"', svg)
        for mid in mids:
            if not mid.startswith("b8c_"):
                errs.append("%s marker 前缀不对：%s" % (qid, mid))
            if mid in seen_markers:
                errs.append("marker 重复：%s（%s / %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            if ref not in mids:
                errs.append("%s marker 引用无定义：%s" % (qid, ref))
        boxes = []
        for m in re.finditer(
                r'<text x="([\d.]+)" y="([\d.]+)" font-size="([\d.]+)" '
                r'text-anchor="(\w+)"[^>]*>([^<]*)</text>', svg):
            x, y, size, anchor, s = (float(m.group(1)), float(m.group(2)),
                                     float(m.group(3)), m.group(4), m.group(5))
            if not (15 <= size <= 18):
                errs.append("%s 字号不在 15-18：%s" % (qid, size))
            w = _text_width(s, size)
            x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
            boxes.append((x0, y - size, x0 + w, y + size * 0.25, s))
            if x0 < 2 or x0 + w > W - 2 or y - size < 2 or y + size * 0.25 > H - 2:
                errs.append("%s 文字越界：%r 估算 x[%.0f,%.0f] y[%.0f,%.0f]"
                            % (qid, s, x0, x0 + w, y - size, y))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[0] < b[2] - 2 and b[0] < a[2] - 2 and a[1] < b[3] - 2 and b[1] < a[3] - 2:
                    warns.append("%s 文字可能重叠：%r / %r" % (qid, a[4], b[4]))
    return errs, warns


def write_preview(figs, path):
    cards = []
    for qid, svg in figs.items():
        prompt, answer = META[qid]
        cards.append(
            '<section><h2>%s</h2><p>%s</p><p>答案：%s</p>'
            '<div class="fig">%s</div></section>'
            % (qid, html.escape(prompt), html.escape(answer), svg))
    doc = ("<!DOCTYPE html><html lang=\"zh\"><head><meta charset=\"utf-8\">"
           "<title>补图批次8 组C 物理25题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次8 组C 物理25题预览</h1>"
           + "<p>" + "<br>".join(html.escape(p) for p in PRESCREEN) + "</p>"
           + "".join(cards) + "</body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print("preview ->", path)


if __name__ == "__main__":
    figs = build()
    errs, warns = validate(figs)
    for qid, svg in figs.items():
        texts = re.findall(r">([^<]+)</text>", svg)
        print(qid, len(svg), " | ".join(texts))
    print("total", len(figs))
    for w in warns:
        print("WARN", w)
    if "--preview" in sys.argv:
        i = sys.argv.index("--preview")
        if i + 1 >= len(sys.argv):
            print("usage: --preview <path>")
            sys.exit(2)
        write_preview(figs, sys.argv[i + 1])
    if errs:
        print("VALIDATE FAIL")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("VALIDATE OK")
