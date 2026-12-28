#!/usr/bin/env python3
"""P1 补图批次7 组C：物理25题原创内联 SVG 生成器（自包含，无外部依赖）。

选题：全部出自候选池 physics 段（candidates.txt），已逐题核无 figure。
预筛剔除（见 PRESCREEN）：图即答案/方向增减判别（反电动势、线圈面积趋势、
磁感线方向、衍射条纹宽度、转速增减等）、纯公式代入无构型、同构型重复
（双缝只留测量头一题）。候选池构型题足够，未从全库补充。
红线：只画题干给定构型与给定量，待求量只留「？」；不画答案方向/轨迹/
落点/增减结论（感应电流方向、洛伦兹力方向、粒子轨迹、合电流方向、
变压器电流增减、电容器场强均不画；伏安法内/外接两图并列不标对错）。
电路符号：电源长线正极/短粗线负极、电阻矩形框、电表圆圈字母、
交流电源圆圈波浪；磁场 × 表示垂直纸面向里。
只用 currentColor，字号 15-18，marker id 以 b7c_ 为前缀且全批唯一。

用法：
  python3 fig_batch7_c.py                干跑校验
  python3 fig_batch7_c.py --preview 路径  生成预览 HTML
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

META = {
    "cnp_h126_q4": ("一个 100 匝的线圈，面积 0.02 m²，垂直于线圈平面的磁场的磁感应强度在 0.3 s 内由 0.2 T 均匀增大到 0.8 T。线圈中感应电动势的大小是多少 V？（只填数值）", "4"),
    "cnp_h086_q4": ("匀强磁场的磁感应强度为 0.2 T，一个 100 匝、面积为 0.5 m² 的线圈，原来平面与磁场垂直。把线圈翻转 180°，穿过线圈磁通量的变化量大小是多少 Wb？（只填数值）", "0.2"),
    "cnp_h085_q1": ("长 0.2 m 的直导线通有 5 A 的电流，垂直放在匀强磁场中，受到的磁场力为 0.1 N，磁场的磁感应强度是多少 T？（只填数值）", "0.1"),
    "cnp_h131_q3": ("一个 N = 50 匝的矩形线圈，面积 S = 0.01 m²，在 B = 0.4 T 的匀强磁场中绕垂直于磁场的轴以 ω = 100 rad/s 匀速转动。求感应电动势的峰值 Em（单位 V，只填数值）。", "20"),
    "cnp_h120_q1": ("电荷量为 5×10⁻⁶ C 的带电粒子以 400 m/s 的速度垂直射入磁感应强度为 0.5 T 的匀强磁场，所受洛伦兹力大小是多少 N？（只填数值）", "0.001"),
    "cnp_h085_q3": ("某点有两个互相垂直的磁场，磁感应强度大小分别为 3 mT 和 4 mT，该点的合磁感应强度大小是多少？", "A（5 mT）"),
    "cnp_h071_q1": ("用伏安法测一阻值约为几欧的金属丝电阻，电流表内阻约 0.1 Ω，电压表内阻约几千欧。应采用哪种接法，测量值与真实值相比如何？", "A（外接，偏小）"),
    "cnp_h087_q4": ("一根导体棒在匀强磁场中垂直磁场方向做切割磁感线的运动，棒的两端没有连接成回路。下列判断正确的是哪一个？", "D（回路不闭合，无持续感应电流）"),
    "cnp_h087_q2": ("一个矩形闭合线圈放在范围足够大的匀强磁场中，线圈平面与磁场垂直，使线圈在磁场中平动（未离开磁场）。线圈中有无感应电流？", "C（没有，磁通量不变）"),
    "cnp_h154_q4": ("密封的食品袋在山脚下（温度 27 ℃，大气压 1.0 atm）时体积为 100 mL。带到山顶，山顶温度为 −3 ℃，大气压为 0.6 atm，袋内气体可视为质量不变的理想气体，袋没有破裂。此时袋内体积为多少 mL？", "150"),
    "cnp_h146_q3": ("一滴油酸酒精溶液中含纯油酸 2.5×10⁻⁵ mL（即 2.5×10⁻⁵ cm³），滴在水面上形成的单分子油膜，用坐标纸数得共 250 格，每格面积 1 cm²。估算油酸分子的直径是多少？（以 10⁻¹⁰ m 为单位，只填数值）", "10"),
    "cnp_h135_q3": ("用 U = 20 kV 的电压输送 P = 200 kW 的电功率，输电线的总电阻 R = 10 Ω，求输电线上损失的功率（单位 W，只填数值）。", "1000"),
    "cnp_h127_q2": ("长 0.5 m 的导体棒在 B = 0.4 T 的匀强磁场中以 10 m/s 的速度运动，速度方向与磁场方向夹角为 30°，棒同时垂直于速度方向和磁场方向。棒两端的感应电动势是多少？（取 cos30° ≈ 0.87）", "C（1 V）"),
    "cnp_h123_q2": ("某回旋加速器加速质子时交变电压频率为 20 MHz。保持磁感应强度不变，改为加速氘核（电荷量与质子相同，质量约为质子的 2 倍），交变电压频率应调为多少 MHz？（只填数值）", "10"),
    "cnp_h114_q3": ("测量头读出第 1 条亮条纹中心的位置 a₁ = 0.50 mm，第 6 条亮条纹中心的位置 a₆ = 8.00 mm。已知双缝间距 d = 0.30 mm，双缝到屏的距离 l = 0.90 m。所测单色光的波长是多少 nm？（只填数值）", "500"),
    "cnp_h090_q3": ("质量为 0.2 kg 的小球以 6 m/s 的速度垂直撞向竖直墙壁，被墙以 4 m/s 的速度反向弹回。取碰前速度方向为正方向，小球动量的变化量为多少？", "B（-2.0 kg·m/s）"),
    "cnp_h074_q4": ("某欧姆表内电池电动势 E = 1.5 V，欧姆调零后欧姆表的总内阻为 1500 Ω。接入阻值为 4500 Ω 的电阻 Rx 时，通过表头的电流是多少 mA？（只填数值）", "0.25"),
    "cnp_h073_q3": ("满偏电流 I_g = 10 mA、内阻 R_g = 90 Ω 的表头，要改装成量程为 0.1 A 的电流表，需要并联的分流电阻是多少 Ω？（只填数值）", "10"),
    "cnp_h073_q4": ("把 I_g = 1 mA、R_g = 100 Ω 的表头按量程 3 V 串联了一个分压电阻，与标准电压表校对，发现改装表 2.4 V 时标准表读数为 3.0 V。为使改装表准确，串联电阻应减小多少 Ω？（只填数值）", "750"),
    "cnp_h067_q4": ("某电解液的某一截面上，1 s 内有 2 C 的正离子向右通过，同时有 2 C 的负离子向左通过。这段时间内通过该截面的电流是哪一个？", "A（4 A，向右）"),
    "cnp_080_q1": ("某房间同时使用 1100 W 的空调和 220 W 的电视，干路电流是多少 A？（电压 220 V，只填数值）", "6"),
    "cnp_h133_q4": ("理想变压器的原线圈接在电压不变的交流电源上，副线圈接负载电阻。若将负载电阻的阻值减小，下列判断正确的是哪一个？", "D（副压不变，副流与原流增大）"),
    "cnp_h124_q4": ("实验中发现：磁铁 N 极朝下插入线圈时，电流表指针向右偏。下列操作中指针也向右偏的是哪一个？", "D（S极朝下向上拔出）"),
    "cnp_h063_q3": ("平行板电容器充电后与电源断开，再增大两极板间的距离 d，则下列判断正确的是哪一个？", "D（Q不变，C减小，U增大，E不变）"),
    "cnp_h041_q1": ("卫星绕地球做匀速圆周运动，已知它的轨道半径 r 和周期 T，仅凭这两个量和引力常量 G，能求出下列哪个量？", "A（地球的质量）"),
}

# 预筛剔除（候选池内，未入选理由）
PRESCREEN = [
    "cnp_h136_q2 反电动势影响：画反电动势方向即答案，概念判别，剔除",
    "cnp_h125_q3 线圈面积趋势：画收缩/扩张即答案，剔除",
    "cnp_h084_q1/cnp_h084_q2 磁感线/环内磁场方向判别：画场线即答案，剔除",
    "cnp_h115_q4 单缝衍射条纹宽度变化：画条纹变宽即答案，剔除",
    "cnp_h107_q1 狭缝宽度选择：画各宽度衍射对比即答案，剔除",
    "cnp_h131_q4 转速增大峰值/周期增减判别，剔除",
    "cnp_h086_q2 线圈转到平行磁通量变化判别，与 h086_q4 同构型且更偏概念，剔除",
    "cnp_h114_q2 与 h114_q3 同双缝构型重复，只留测量头一题",
    "纯公式代入无构型（h169/h165/h140/h138/h132 等）一律不选",
    "候选池构型题足够 25 题，未从 Mac 全库补充（已查凸透镜/滑轮/杠杆/斜面等余题多为概念判别）",
]


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b7c_%s_%d" % (self.qid, self._mk)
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

    def curve(self, a, c, b, sw=2.4, dash=None):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        self.raw('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="currentColor" '
                 'stroke-width="%s" stroke-linecap="round"%s/>'
                 % (_fmt(a[0]), _fmt(a[1]), _fmt(c[0]), _fmt(c[1]),
                    _fmt(b[0]), _fmt(b[1]), sw, da))

    def arc(self, cx, cy, r, a0, a1, sw=2.0):
        pts = []
        n = max(8, int(abs(a1 - a0) / 4))
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(t), cy - r * math.sin(t)))
        self.path(pts, sw)

    def arc_arr(self, cx, cy, r, a0, a1, sw=2.2):
        """带箭头的圆弧（角度按数学约定，y 向上为正）。"""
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


def battery_h(f, x, y):
    """水平导线上的电源：长线正极在左、短粗线负极在右，中心 (x,y)。"""
    f.ln((x - 7, y - 20), (x - 7, y + 20), 2.6)
    f.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>'
          % (_fmt(x + 7), _fmt(y - 10), _fmt(x + 7), _fmt(y + 10)))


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


def crosses(f, xs, ys, s=7):
    """垂直纸面向里的磁场标记 ×。"""
    for x in xs:
        for y in ys:
            f.ln((x - s, y - s), (x + s, y + s), 2.0)
            f.ln((x - s, y + s), (x + s, y - s), 2.0)


def dots_field(f, xs, ys):
    """垂直纸面向外的磁场标记 ·。"""
    for x in xs:
        for y in ys:
            f.dot(x, y, 3.2)


def inductor_v(f, x, y0, y1, bumps=4, r=11, side=1):
    pts = []
    h = (y1 - y0) / bumps
    for i in range(bumps):
        cy = y0 + h * (i + 0.5)
        for k in range(9):
            t = math.pi * k / 8
            pts.append((x + side * r * math.sin(t), cy - (h / 2) * math.cos(t)))
    f.path(pts, 2.4)


def ac_source(f, x, y, r=20):
    f.ring(x, y, r, op=0.05)
    pts = [(x - 11 + 22 * k / 20, y - 6 * math.sin(2 * math.pi * k / 20))
           for k in range(21)]
    f.path(pts, 2.0)


# ------------------------------------------------------------------ 磁场与线圈
def fig_h126_q4():
    f = Fig("cnp_h126_q4")
    f.t(210, 42, "B：0.2 T → 0.8 T（0.3 s 内均匀增大）", 15)
    f.box(130, 72, 160, 128)
    f.box(140, 82, 140, 108, sw=1.8)
    crosses(f, [175, 210, 245], [108, 136, 164])
    f.t(84, 142, "100 匝", 15)
    f.t(210, 228, "S = 0.02 m²，B ⊥ 线圈平面")
    caption(f, "线圈中感应电动势 E = ？")
    return f.svg()


def fig_h086_q4():
    f = Fig("cnp_h086_q4")
    f.t(210, 40, "B = 0.2 T，100 匝，S = 0.5 m²", 15)
    f.box(62, 92, 118, 104)
    f.box(70, 100, 102, 88, sw=1.8)
    crosses(f, [98, 121, 144], [122, 144, 166])
    f.box(240, 92, 118, 104)
    f.box(248, 100, 102, 88, sw=1.8)
    crosses(f, [276, 299, 322], [122, 144, 166])
    # ab 边标记：翻转后 ab 边到右侧、线圈面正反互换；空间磁场方向不变（均 ×）
    f.ln((62, 92), (62, 196), 5.0)
    f.ln((358, 92), (358, 196), 5.0)
    f.t(50, 100, "a", 15); f.t(50, 192, "b", 15)
    f.t(370, 100, "a", 15); f.t(370, 192, "b", 15)
    f.arc_arr(210, 144, 30, 150, 30)
    f.t(210, 84, "翻转 180°", 15)
    f.t(121, 224, "初：正面，平面 ⊥ B", 15)
    f.t(299, 224, "翻转后：反面", 15)
    caption(f, "磁通量变化量大小 ΔΦ = ？")
    return f.svg()


def fig_h085_q1():
    f = Fig("cnp_h085_q1")
    crosses(f, [90, 150, 210, 270, 330], [72, 108])
    crosses(f, [90, 330], [186])
    f.t(210, 42, "匀强磁场 B ⊥ 纸面（×），导线 ⊥ B")
    f.ln((90, 150), (330, 150), 4.2)
    f.arr((180, 150), (245, 150), 2.6)
    f.t(210, 132, "I = 5 A")
    f.dim_h(90, 330, 218, "L = 0.2 m", lab_dy=24)
    f.t(210, 200, "磁场力 F = 0.1 N（方向未标）", 15)
    caption(f, "磁感应强度 B = ？")
    return f.svg()


def fig_h131_q3():
    f = Fig("cnp_h131_q3")
    for y in (100, 150, 200):
        f.arr((52, y), (118, y), 2.2)
        f.arr((302, y), (368, y), 2.2)
    f.t(85, 76, "B = 0.4 T", 15)
    f.path([(152, 92), (268, 72), (268, 208), (152, 228)], close=True)
    f.ln((210, 52), (210, 236), 1.8, dash="7 6")
    f.arc_arr(210, 66, 34, 200, -20)
    f.t(118, 40, "ω = 100 rad/s")
    f.t(335, 76, "转轴 ⊥ B", 15)
    f.t(210, 262, "矩形线圈 N = 50 匝，S = 0.01 m²", 15)
    caption(f, "感应电动势峰值 Em = ？", y=286)
    return f.svg()


def fig_h120_q1():
    f = Fig("cnp_h120_q1")
    f.box(190, 62, 182, 168, sw=1.8)
    crosses(f, [228, 278, 328], [100, 146, 192])
    f.t(281, 44, "匀强磁场 B = 0.5 T（×）", 15)
    f.dot(96, 146, 7)
    f.t(96, 118, "q = 5×10⁻⁶ C", 15)
    f.arr((108, 146), (182, 146), 2.6)
    f.t(96, 182, "v = 400 m/s", 15)
    f.t(281, 254, "速度 ⊥ B 射入", 15)
    caption(f, "洛伦兹力大小 F = ？")
    return f.svg()


def fig_h085_q3():
    f = Fig("cnp_h085_q3")
    ox, oy = 140, 216
    f.dot(ox, oy, 5)
    # 仅画两互相垂直箭头；长度刻意失真（118:132，非 3:4），不画合成对角线
    f.arr((ox, oy), (ox + 118, oy), 2.6)
    f.arr((ox, oy), (ox, oy - 132), 2.6)
    f.ln((ox + 18, oy), (ox + 18, oy - 18), 1.8)
    f.ln((ox + 18, oy - 18), (ox, oy - 18), 1.8)
    f.t(ox + 59, oy + 28, "3 mT")
    f.t(ox - 42, oy - 62, "4 mT")
    f.t(300, 120, "合 B = ？")
    f.t(ox - 34, oy + 28, "该点", 15)
    caption(f, "两磁场互相垂直（示意），合磁感应强度 = ？")
    return f.svg()


def fig_h071_q1():
    f = Fig("cnp_h071_q1")
    f.t(210, 36, "Rx 约几欧，RA ≈ 0.1 Ω，RV 约几千欧", 15)
    T, B = 84, 204
    # 甲：电流表外接。电源在左竖边，V 内支路跨 Rx 两端
    # （上节点为 Rx 左端，下节点为底边即 Rx 右端等电位点）。
    f.ln((25, T), (49, T)); f.ln((81, T), (100, T)); f.ln((172, T), (185, T))
    meter(f, 65, T, "A", 16)
    resistor_h(f, 100, T, 72)
    f.t(136, 64, "Rx", 15)
    f.ln((25, T), (25, 137)); f.ln((25, 151), (25, B)); battery_v(f, 25, 144)
    f.ln((185, T), (185, B)); f.ln((25, B), (185, B))
    f.ln((100, T), (100, 128)); f.ln((100, 160), (100, B))
    meter(f, 100, 144, "V", 16)
    f.dot(100, T, 3.5); f.dot(100, B, 3.5)
    f.t(105, 234, "甲：电流表外接", 15)
    # 乙：电流表内接。电源在左竖边，V 内支路跨 A+Rx 两端
    # （上节点在 A 之前，下节点为底边即 Rx 右端等电位点），
    # 导线止于电表圆周外缘，无贯穿、无短路。
    f.ln((210, T), (276, T)); f.ln((308, T), (322, T)); f.ln((388, T), (400, T))
    meter(f, 292, T, "A", 16)
    resistor_h(f, 322, T, 66)
    f.t(355, 64, "Rx", 15)
    f.ln((210, T), (210, 137)); f.ln((210, 151), (210, B)); battery_v(f, 210, 144)
    f.ln((400, T), (400, B)); f.ln((210, B), (400, B))
    f.ln((252, T), (252, 128)); f.ln((252, 160), (252, B))
    meter(f, 252, 144, "V", 16)
    f.dot(252, T, 3.5); f.dot(252, B, 3.5)
    f.t(305, 234, "乙：电流表内接", 15)
    caption(f, "应选哪种接法？测量值偏大还是偏小？")
    return f.svg()


def fig_h087_q4():
    f = Fig("cnp_h087_q4")
    crosses(f, [80, 280, 340], [84, 140, 196])
    crosses(f, [140], [84, 196])
    f.t(210, 44, "匀强磁场（× 向里）")
    f.ln((210, 76), (210, 216), 5.0)
    f.dot(210, 76, 5); f.dot(210, 216, 5)
    f.arr((222, 146), (268, 146), 2.6)
    f.t(245, 128, "v")
    f.t(140, 146, "导体棒", 15)
    f.t(210, 248, "棒两端没有连接成回路", 15)
    caption(f, "有无持续的感应电流？")
    return f.svg()


def fig_h087_q2():
    f = Fig("cnp_h087_q2")
    f.box(48, 58, 324, 164, sw=1.8)
    crosses(f, [84, 120, 300, 336], [92, 140, 188])
    crosses(f, [180, 210, 240], [122, 158])
    f.t(210, 42, "范围足够大的匀强磁场（×）", 15)
    f.box(150, 98, 120, 92)
    f.box(158, 106, 104, 76, sw=1.8)
    f.arr((196, 82), (262, 82), 2.6)
    f.t(284, 76, "平动", 15)
    f.t(210, 248, "闭合线圈平面 ⊥ B，未离开磁场", 15)
    caption(f, "线圈中有无感应电流？")
    return f.svg()


def fig_h154_q4():
    f = Fig("cnp_h154_q4")
    f.path([(36, 232), (170, 232), (252, 160), (384, 160)], sw=2.6)
    f.box(62, 178, 96, 54, op=0.08)
    f.path([(100, 178), (110, 164), (120, 178)], close=True)
    f.box(262, 106, 96, 54, op=0.08)
    f.path([(300, 106), (310, 92), (320, 106)], close=True)
    f.t(110, 210, "密封袋", 15)
    f.t(310, 138, "密封袋", 15)
    f.t(110, 262, "山脚 27 ℃，1.0 atm", 15)
    f.t(110, 284, "V = 100 mL", 15)
    f.t(310, 62, "山顶 −3 ℃，0.6 atm", 15)
    f.t(310, 192, "V = ？", 15)
    return f.svg()


def fig_h146_q3():
    f = Fig("cnp_h146_q3")
    f.t(210, 40, "纯油酸 V = 2.5×10⁻⁵ cm³")
    f.box(90, 64, 240, 150)
    for x in range(120, 330, 30):
        f.ln((x, 64), (x, 214), 1.2, op=0.55)
    for y in range(94, 214, 30):
        f.ln((90, y), (330, y), 1.2, op=0.55)
    blob = [(140, 110), (185, 84), (245, 88), (292, 116), (284, 160),
            (238, 192), (182, 190), (142, 158)]
    f.path(blob, fill_op=0.16, close=True)
    f.t(210, 142, "单分子油膜", 15)
    f.t(210, 240, "坐标纸共 250 格，每格 1 cm²", 15)
    caption(f, "油酸分子直径 d = ？（10⁻¹⁰ m）")
    return f.svg()


def fig_h135_q3():
    f = Fig("cnp_h135_q3")
    ac_source(f, 78, 146, 26)
    f.t(78, 200, "发电站", 15)
    f.t(78, 224, "P = 200 kW", 15)
    f.ln((78, 118), (78, 120)); f.ln((78, 172), (78, 174))
    f.ln((78, 118), (150, 118)); f.ln((78, 174), (150, 174))
    f.ln((150, 118), (182, 118))
    resistor_h(f, 182, 118, 92)
    f.ln((274, 118), (322, 118))
    f.ln((150, 174), (322, 174))
    f.box(322, 118, 58, 56, op=0.08)
    f.t(351, 152, "用户", 15)
    f.t(228, 96, "输电线总电阻 R = 10 Ω", 15)
    f.t(148, 152, "U = 20 kV")
    caption(f, "输电线上损失的功率 = ？")
    return f.svg()


def fig_h127_q2():
    f = Fig("cnp_h127_q2")
    for y in (84, 146, 208):
        f.arr((54, y), (366, y), 1.9)
    f.t(330, 66, "B = 0.4 T", 15)
    ox, oy = 112, 208
    vx, vy = ox + 168 * math.cos(math.radians(30)), oy - 168 * math.sin(math.radians(30))
    f.arr((ox, oy), (vx, vy), 2.8)
    f.arc(ox, oy, 52, 0, 30)
    f.t(ox + 68, oy - 14, "30°", 15)
    f.t(196, 104, "v = 10 m/s", 15)
    mx, my = (ox + vx) / 2, (oy + vy) / 2
    f.ring(mx, my, 13, op=0.10)
    f.dot(mx, my, 3.5)
    f.t(300, 194, "棒 ⊥ 纸面", 15)
    f.t(300, 232, "L = 0.5 m", 15)
    caption(f, "棒两端的感应电动势 E = ？")
    return f.svg()


# ------------------------------------------------------------------ 光学 / 力学 / 电路
def fig_h123_q2():
    f = Fig("cnp_h123_q2")
    f.t(210, 40, "回旋加速器（磁场 × 向里）", 15)
    # 两个 D 形盒
    for sgn in (-1, 1):
        pts = []
        for k in range(25):
            t = math.radians(-90 + 180 * k / 24)
            pts.append((210 + sgn * 10 + sgn * 92 * math.cos(t),
                        142 + 82 * math.sin(t)))
        f.path(pts, sw=2.6)
        f.ln((210 + sgn * 10, 60), (210 + sgn * 10, 224), 2.6)
    crosses(f, [150, 270], [104, 142, 180])
    f.dot(210, 142, 4)
    f.t(210, 250, "D 形盒间加交变电压", 15)
    f.t(96, 66, "质子 f = 20 MHz", 15)
    caption(f, "改加速氘核，频率 f = ？")
    return f.svg()


def fig_h114_q3():
    f = Fig("cnp_h114_q3", h=312)
    f.dot(62, 146, 6)
    f.t(62, 116, "单色光", 15)
    f.arr((74, 146), (140, 146), 2.2)
    # 双缝屏
    f.ln((150, 58), (150, 124), 4.0)
    f.ln((150, 138), (150, 154), 4.0)
    f.ln((150, 168), (150, 234), 4.0)
    f.t(150, 40, "双缝", 15)
    f.t(138, 196, "d = 0.30 mm", 15, anchor="end")
    # 屏与条纹
    f.ln((344, 58), (344, 234), 3.2)
    for i, y in enumerate((96, 116, 136, 156, 176, 196)):
        f.ln((332, y), (344, y), 3.4)
    f.t(368, 100, "屏", 15)
    f.ln((162, 131), (330, 120), 1.6, dash="6 6")
    f.ln((162, 161), (330, 172), 1.6, dash="6 6")
    f.t(246, 80, "a₁ = 0.50，a₆ = 8.00 mm", 15)
    f.dim_h(150, 344, 244, "l = 0.90 m", lab_dy=24)
    caption(f, "单色光波长 λ = ？", y=294)
    return f.svg()


def fig_h090_q3():
    f = Fig("cnp_h090_q3")
    f.ln((322, 58), (322, 234), 3.4)
    for y in range(72, 234, 24):
        f.ln((322, y), (340, y - 12), 1.8)
    f.t(352, 252, "竖直墙壁", 15)
    f.ring(176, 146, 30, op=0.10)
    f.t(176, 152, "0.2 kg", 15)
    f.arr((120, 92), (262, 92), 2.6)
    f.t(191, 74, "碰前 6 m/s（正方向）", 15)
    f.arr((262, 204), (120, 204), 2.6)
    f.t(191, 230, "碰后反向弹回 4 m/s", 15)
    caption(f, "小球动量变化量 Δp = ？")
    return f.svg()


def fig_h074_q4():
    f = Fig("cnp_h074_q4")
    L, R, T, B = 116, 340, 82, 218
    f.ln((L, T), (186, T)); f.ln((234, T), (R, T))
    meter(f, 210, T, "G", 24)
    f.t(210, 44, "表头")
    f.ln((L, T), (L, 143)); f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(88, 156, "E = 1.5 V", 15, anchor="end")
    resistor_v(f, R, T, B - T)
    f.t(382, 156, "Rx", 15)
    f.t(382, 182, "4500 Ω", 15)
    f.ln((L, B), (150, B))
    resistor_h(f, 150, B, 110)
    f.ln((260, B), (R, B))
    f.t(205, 252, "欧姆表总内阻 1500 Ω", 15)
    caption(f, "通过表头的电流 I = ？")
    return f.svg()


def fig_h073_q3():
    f = Fig("cnp_h073_q3")
    T, B = 92, 212
    f.ln((58, T), (292, T)); f.ln((58, B), (292, B))
    f.dot(58, T, 4); f.dot(58, B, 4)
    f.arr((66, T), (128, T), 2.6)
    f.t(97, 68, "I = 0.1 A", 15)
    # 表头支路
    f.ln((170, T), (170, 128)); f.ln((170, 176), (170, B))
    meter(f, 170, 152, "G", 24)
    f.dot(170, T, 3.5); f.dot(170, B, 3.5)
    f.t(170, 242, "Ig = 10 mA，Rg = 90 Ω", 15)
    # 分流支路
    resistor_v(f, 292, T, B - T)
    f.dot(292, T, 3.5); f.dot(292, B, 3.5)
    f.t(352, 146, "分流", 15)
    f.t(352, 172, "Rs = ？", 15)
    caption(f, "改装成 0.1 A 电流表，Rs = ？")
    return f.svg()


def fig_h073_q4():
    f = Fig("cnp_h073_q4")
    T, B = 92, 216
    f.t(210, 40, "量程 3 V，Ig = 1 mA，Rg = 100 Ω", 15)
    f.ln((76, T), (305, T)); f.ln((76, B), (305, B))
    f.ln((76, T), (76, 147)); f.ln((76, 161), (76, B))
    battery_v(f, 76, 154)
    f.t(76, 244, "电源", 15)
    # 改装表支路：表头 G 与分压电阻串联
    f.ln((185, T), (185, 116)); f.ln((185, 164), (185, 176))
    meter(f, 185, 140, "G", 24)
    f.box(175, 176, 20, 30, op=0.12)
    f.ln((185, 206), (185, B))
    f.dot(185, T, 3.5); f.dot(185, B, 3.5)
    f.t(122, 198, "分压电阻", 15)
    f.t(185, 244, "改装表 2.4 V", 15)
    # 标准电压表支路：与改装表并联
    f.ln((305, T), (305, 128)); f.ln((305, 180), (305, B))
    meter(f, 305, 154, "V", 26)
    f.dot(305, T, 3.5); f.dot(305, B, 3.5)
    f.t(305, 244, "标准表 3.0 V", 15)
    caption(f, "串联电阻应减小多少 Ω？")
    return f.svg()


def fig_h067_q4():
    f = Fig("cnp_h067_q4")
    f.box(66, 72, 288, 150, op=0.04)
    f.ln((210, 72), (210, 222), 2.0, dash="8 6")
    f.t(210, 52, "电解液某一截面", 15)
    for y in (112, 182):
        f.ring(118, y, 15, op=0.10)
        f.t(118, y + 6, "+", 17)
        f.arr((140, y), (196, y), 2.4)
        f.ring(302, y, 15, op=0.10)
        f.t(302, y + 6, "−", 17)
        f.arr((280, y), (224, y), 2.4)
    f.t(138, 248, "1 s 内正离子 2 C 向右", 15)
    f.t(300, 248, "负离子 2 C 向左", 15)
    caption(f, "通过该截面的电流 = ？")
    return f.svg()


def fig_080_q1():
    f = Fig("cnp_080_q1")
    T, B = 88, 214
    f.ln((84, T), (322, T)); f.ln((84, B), (322, B))
    f.ln((84, T), (84, 125)); f.ln((84, 177), (84, B))
    ac_source(f, 84, 151, 26)
    f.t(84, 244, "220 V", 15)
    f.arr((108, T), (168, T), 2.6)
    f.t(138, 66, "干路 I = ？", 15)
    for x, name, pw in ((216, "空调", "1100 W"), (322, "电视", "220 W")):
        f.ln((x, T), (x, 122)); f.ln((x, 180), (x, B))
        f.box(x - 30, 122, 60, 58, op=0.08)
        f.t(x, 146, name, 15)
        f.t(x, 170, pw, 15)
        f.dot(x, T, 3.5); f.dot(x, B, 3.5)
    caption(f, "两用电器并联，干路电流 I = ？")
    return f.svg()


def fig_h133_q4():
    f = Fig("cnp_h133_q4")
    # 铁芯（GB/T 4728 双竖线）
    f.ln((196, 66), (196, 226), 3.0)
    f.ln((224, 66), (224, 226), 3.0)
    # 原线圈与交流电源
    inductor_v(f, 168, 104, 188, bumps=4, r=13, side=-1)
    f.ln((168, 104), (92, 104)); f.ln((168, 188), (92, 188))
    f.ln((92, 104), (92, 126)); f.ln((92, 166), (92, 188))
    ac_source(f, 92, 146, 20)
    f.t(92, 222, "交流电源", 15)
    f.t(92, 246, "电压不变", 15)
    f.t(150, 84, "原线圈", 15)
    # 副线圈与负载
    inductor_v(f, 252, 104, 188, bumps=4, r=13, side=1)
    f.ln((252, 104), (336, 104)); f.ln((252, 188), (336, 188))
    resistor_v(f, 336, 104, 84)
    f.t(270, 84, "副线圈", 15)
    f.t(378, 138, "负载", 15)
    f.t(378, 164, "R 减小", 15)
    caption(f, "副压、副流、原流如何变化？")
    return f.svg()


def fig_h124_q4():
    f = Fig("cnp_h124_q4")
    # 磁铁（S 上 N 下，向下插入）
    f.box(182, 44, 56, 44, op=0.16)
    f.box(182, 88, 56, 44, op=0.04)
    f.t(210, 72, "S", 17)
    f.t(210, 116, "N", 17)
    f.arr((158, 62), (158, 128), 2.6)
    f.t(124, 100, "插入", 15)
    # 线圈
    f.box(176, 148, 68, 76)
    for y in (167, 186, 205):
        f.ln((176, y), (244, y), 1.8)
    f.t(140, 196, "线圈", 15)
    # 电流表
    f.ln((244, 164), (308, 164)); f.ln((244, 212), (308, 212))
    meter(f, 318, 188, "G", 26)
    f.t(210, 252, "已知：N 极朝下插入，指针向右偏", 15)
    caption(f, "哪种操作指针也向右偏？")
    return f.svg()


def fig_h063_q3():
    f = Fig("cnp_h063_q3")
    f.t(210, 44, "充电后与电源断开", 15)
    f.ln((168, 76), (168, 216), 4.2)
    f.ln((248, 76), (248, 216), 4.2)
    f.ln((306, 76), (306, 216), 2.0, dash="7 6")
    for y in (104, 146, 188):
        f.t(146, y + 6, "+", 17)
        f.t(270, y + 6, "−", 17)
    f.arr((258, 125), (294, 125), 2.4)
    f.t(316, 152, "右板右移", 15, anchor="start")
    f.dim_h(168, 248, 234, "板距 d 增大", lab_dy=24)
    caption(f, "Q、C、U、E 如何变化？", y=284)
    return f.svg()


def fig_h041_q1():
    f = Fig("cnp_h041_q1")
    cx, cy = 206, 150
    f.ring(cx, cy, 98, sw=1.9, dash="8 6")
    f.ring(cx, cy, 44, op=0.10)
    f.dot(cx, cy, 3.5)
    f.t(cx - 12, cy + 18, "地球", 15)
    sx, sy = cx + 98 * math.cos(math.radians(48)), cy - 98 * math.sin(math.radians(48))
    f.dot(sx, sy, 7)
    f.t(sx + 34, sy - 8, "卫星", 15)
    f.ln((cx, cy), (sx, sy), 1.9)
    f.t((cx + sx) / 2 - 28, (cy + sy) / 2 - 12, "r", 17)
    f.arc_arr(cx, cy, 98, 150, 196)
    f.t(84, 252, "周期 T", 15)
    caption(f, "仅凭 r、T 和 G，能求出什么？")
    return f.svg()


FIGURES = {
    "cnp_h126_q4": fig_h126_q4,
    "cnp_h086_q4": fig_h086_q4,
    "cnp_h085_q1": fig_h085_q1,
    "cnp_h131_q3": fig_h131_q3,
    "cnp_h120_q1": fig_h120_q1,
    "cnp_h085_q3": fig_h085_q3,
    "cnp_h071_q1": fig_h071_q1,
    "cnp_h087_q4": fig_h087_q4,
    "cnp_h087_q2": fig_h087_q2,
    "cnp_h154_q4": fig_h154_q4,
    "cnp_h146_q3": fig_h146_q3,
    "cnp_h135_q3": fig_h135_q3,
    "cnp_h127_q2": fig_h127_q2,
    "cnp_h123_q2": fig_h123_q2,
    "cnp_h114_q3": fig_h114_q3,
    "cnp_h090_q3": fig_h090_q3,
    "cnp_h074_q4": fig_h074_q4,
    "cnp_h073_q3": fig_h073_q3,
    "cnp_h073_q4": fig_h073_q4,
    "cnp_h067_q4": fig_h067_q4,
    "cnp_080_q1": fig_080_q1,
    "cnp_h133_q4": fig_h133_q4,
    "cnp_h124_q4": fig_h124_q4,
    "cnp_h063_q3": fig_h063_q3,
    "cnp_h041_q1": fig_h041_q1,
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
            if not mid.startswith("b7c_"):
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
        note = ""
        cards.append(
            '<section><h2>%s</h2><p>%s</p><p>答案：%s</p>%s'
            '<div class="fig">%s</div></section>'
            % (qid, html.escape(prompt), html.escape(answer),
               ('<p>替换说明：%s</p>' % html.escape(note)) if note else "", svg))
    doc = ("<!DOCTYPE html><html lang=\"zh\"><head><meta charset=\"utf-8\">"
           "<title>补图批次7 组C 物理25题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次7 组C 物理25题预览</h1>"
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
