#!/usr/bin/env python3
"""P1 补图批次6 组C：物理25题原创内联 SVG 生成器（自包含，无外部依赖）。

预审替换（原组25题中8题替换，理由见文件末 REPLACEMENTS）：
概念判别/图即答案、纯公式无构型、同构型重复者，换候选池电路/场/运动构型题。
红线：只画题干给定构型与给定量，待求量只留「？」；
不画答案方向/轨迹/落点（如感应带电正负、射线偏转、碰撞后速度方向、
粒子偏转轨迹、磁场中圆轨道、断开后电流方向均不画）。
电路符号：电源长线正极/短粗线负极、电阻矩形框、电表圆圈字母、
灯泡圆圈叉、交流电源圆圈波浪、开关状态与题干一致。
只用 currentColor，字号 16-18，marker id 以 b6c_ 为前缀且全批唯一。

用法：
  python3 fig_batch6_c.py                干跑校验
  python3 fig_batch6_c.py --preview 路径  生成预览 HTML
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

META = {
    "cnp_h137_q4": ("LC 振荡电路中，若把线圈的自感系数变为原来的 4 倍，同时把电容变为原来的 1/4，则振荡周期变为原来的多少？", "D（不变）"),
    "cnp_h036_q2": ("质点做匀速圆周运动，线速度为 6 m/s，半径为 3 m，向心加速度大小是多少 m/s²？（只填数值）", "12"),
    "cnp_h096_q3": ("光滑水平面上，质量 1 kg 的小球以 6 m/s 的速度向右与静止的质量 2 kg 的小球发生弹性正碰。取向右为正方向，碰后质量 1 kg 的小球速度是多少 m/s？（只填数值，向左用负数）", "-2"),
    "cnp_h053_q3": ("把带正电的小球 C 靠近（不接触）原来不带电、彼此接触的金属球 A、B（A 靠近 C），先把 A、B 分开，再移走 C，则 A、B 的带电情况是什么？", "B（A负B正）"),
    "cnp_070_q4": ("某定值电阻两端电压为 2 V 时电流为 0.2 A，电压增大到 6 V 时，电流是多少 A？（只填数值）", "0.6"),
    "cnp_h076_q4": ("额定电压 6 V 的电动机，线圈电阻 0.5 Ω，正常工作时电流为 1 A。若电动机被卡住不能转动（堵转），此时通过它的电流为多少？", "A（12 A）"),
    "cnp_h008_q3": ("物体做匀变速直线运动，连续相邻的两个 2 s 内位移分别为 8 m 和 12 m，加速度是多少 m/s²？（只填数值）", "1"),
    "cnp_h060_q1": ("把电荷量 q = 2×10⁻⁶ C 的正电荷从电场中的 A 点移到 B 点，静电力做功 6×10⁻⁴ J。A、B 两点的电势差 U_AB 是多少 V？（只填数值）", "300"),
    "cnp_h170_q3": ("天然放射性物质放出的射线自下向上射入垂直于纸面向里的匀强磁场（忽略重力），则 α 射线、β 射线、γ 射线的偏转情况依次是哪一个？", "D（左、右、不偏）"),
    "cnp_h130_q2": ("线圈 L（直流电阻远小于灯泡 A 的电阻）与灯泡 A 并联后接在电源两端，开关闭合足够长时间后断开。断开开关的瞬间，灯泡 A 的亮度和电流方向是哪一个？", "D（先更亮，方向相反）"),
    "cnp_h007_q1": ("物体从静止开始以 2 m/s² 的加速度做匀加速直线运动，前 5 s 内的位移是多少 m？（只填数值）", "25"),
    "cnp_h007_q3": ("汽车的初速度为 10 m/s，以 2 m/s² 的加速度做匀加速直线运动，第 3 s 内的位移是多少 m？（只填数值）", "15"),
    "cnp_h041_q2": ("某行星可视为质量均匀的球体，其 GM = 4×10¹⁴ m³/s²，半径 R = 1×10⁷ m，忽略自转，该行星表面的重力加速度是多少 m/s²？（只填数值）", "4"),
    "cnp_h065_q4": ("带电粒子（不计重力）在两块平行金属板之间被匀强电场从静止加速，恰好到达另一块板。保持两板间电压不变，只把两板间距离增大为原来的 2 倍，粒子到达另一板时的速度怎样变化？", "A（不变）"),
    "cnp_h066_q3": ("条件同上：粒子以 v₀ = 2×10⁶ m/s 垂直射入长 L = 0.1 m 的匀强电场，加速度大小为 4×10¹² m/s²。粒子射出电场时，速度方向与初速度方向夹角的正切值 tanθ 是多少？（只填数值）", "0.1"),
    "cnp_h071_q4": ("用伏安法测电阻时，电流表内阻 R_A = 1 Ω，电压表内阻 R_V = 900 Ω。当待测电阻大于多少 Ω 时，采用电流表内接法比外接法的误差更小？（临界值 R = √(R_A·R_V)，只填数值）", "30"),
    "cnp_h127_q1": ("长 0.4 m 的导体棒在磁感应强度为 0.5 T 的匀强磁场中，以 10 m/s 的速度垂直于磁感线、垂直于棒的方向匀速运动，棒两端的感应电动势是多少 V？（只填数值）", "2"),
    "cnp_h077_q2": ("某家庭同时使用 1.2 kW 的空调、0.8 kW 的电热水壶和 0.2 kW 的电视机，家庭电路电压为 220 V，干路电流是多少 A？（只填数值）", "10"),
    "cnp_h133_q3": ("理想变压器的原、副线圈匝数比 n1:n2 = 10:1，原线圈接 U1 = 220 V 的交流电，副线圈接 R = 11 Ω 的负载电阻。求原线圈中的电流 I1（单位 A，只填数值）。", "0.2"),
    "cnp_h080_q3": ("电源 E = 12 V，r = 2 Ω，定值电阻 R₀ = 3 Ω 与阻值范围 0 ~ 10 Ω 的滑动变阻器 R 串联接在电源两端。要使 R₀ 消耗的功率最大，R 应调到多大？", "B（0 Ω）"),
    "cnp_h104_q4": ("水平弹性绳上的波以 4 m/s 的速度向右传播，绳上 A、B 两点相距 10 m（B 在 A 右侧）。B 点比 A 点晚多少秒开始振动？（只填数值）", "2.5"),
    "cnp_h084_q4": ("两根相互平行的长直导线垂直纸面放置，通有大小相等、方向相同的电流。它们连线中点处的合磁感应强度是多少？", "D（为零）"),
    "cnp_h101_q4": ("一个单摆在静止的电梯里周期为 2 s。现电梯以 7.5 m/s² 的加速度向下加速运动，g 取 10 m/s²，摆角很小，此时该单摆的周期是多少 s？（只填数值）", "4"),
    "cnp_h110_q4": ("频率一定的单色光在空气中的波长为 600 nm，射入折射率为 1.5 的玻璃后，它在玻璃中的波长是多少？", "B（400 nm）"),
    "cnp_h121_q1": ("一个质量为 6.4×10⁻²⁷ kg、电荷量为 3.2×10⁻¹⁹ C 的粒子，以 5×10⁵ m/s 的速度垂直射入磁感应强度为 0.1 T 的匀强磁场，它做圆周运动的半径是多少 m？（只填数值）", "0.1"),
}

# 原组被替换的8题及理由（新题 -> 原题）
REPLACEMENTS = {
    "cnp_h096_q3": "替 cnp_h036_q4：与 h036_q2 同为匀速圆周向心加速度纯公式、同构型重复，换弹性正碰构型",
    "cnp_h053_q3": "替 cnp_h136_q2：反电动势概念判别，画反电动势方向即答案，换静电感应构型",
    "cnp_h170_q3": "替 cnp_h088_q2：电磁波频率波长纯公式无构型，换射线入磁场构型",
    "cnp_h130_q2": "替 cnp_h139_q2：调谐名称概念题，画接收电路纯装饰，换电感灯泡并联电路",
    "cnp_h127_q1": "替 cnp_h076_q2：电动机发热功率公式判别、与 h076_q4 同电路重复，换导体棒切割磁感线",
    "cnp_h133_q3": "替 cnp_h077_q4：与 h077_q2 同家庭电路纯功率公式重复，换变压器电路",
    "cnp_h084_q4": "替 cnp_h105_q1：波长频率纯公式、与 h104_q4 波动重复，换平行导线磁场构型",
    "cnp_h101_q4": "替 cnp_h107_q1：衍射狭缝宽度选择，画各宽度对比即答案，换电梯单摆构型",
}


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b6c_%s_%d" % (self.qid, self._mk)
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


def inductor_h(f, x0, x1, y, bumps=4, r=11):
    """水平导线上的电感线圈（半圆弧向上）。"""
    pts = []
    w = (x1 - x0) / bumps
    for i in range(bumps):
        cx = x0 + w * (i + 0.5)
        for k in range(9):
            t = math.pi * k / 8
            pts.append((cx - (w / 2) * math.cos(t), y - r * math.sin(t)))
    f.path(pts, 2.4)


def inductor_v(f, x, y0, y1, bumps=4, r=11, side=1):
    """竖直导线上的电感线圈（半圆弧向 side 侧，+1 右 / -1 左）。"""
    pts = []
    h = (y1 - y0) / bumps
    for i in range(bumps):
        cy = y0 + h * (i + 0.5)
        for k in range(9):
            t = math.pi * k / 8
            pts.append((x + side * r * math.sin(t), cy - (h / 2) * math.cos(t)))
    f.path(pts, 2.4)


def lamp(f, x, y, r=20):
    f.ring(x, y, r, op=0.05)
    d = r * 0.62
    f.ln((x - d, y - d), (x + d, y + d), 2.0)
    f.ln((x - d, y + d), (x + d, y - d), 2.0)


def ac_source(f, x, y, r=20):
    f.ring(x, y, r, op=0.05)
    pts = [(x - 11 + 22 * k / 20, y - 6 * math.sin(2 * math.pi * k / 20))
           for k in range(21)]
    f.path(pts, 2.0)


# ------------------------------------------------------------------ 电路
def fig_h137_q4():
    f = Fig("cnp_h137_q4")
    L, R, T, B = 84, 336, 84, 216
    f.ln((L, T), (164, T))
    inductor_h(f, 164, 256, T)
    f.ln((256, T), (R, T))
    f.ln((L, T), (L, B))
    f.ln((R, T), (R, B))
    f.ln((L, B), (202, B))
    f.ln((218, B), (R, B))
    f.ln((202, B - 24), (202, B + 24), 3.6)   # 电容器左极板
    f.ln((218, B - 24), (218, B + 24), 3.6)   # 右极板
    f.t(210, 44, "线圈 L → 4L")
    f.t(210, B + 40, "电容器 C → C/4")
    caption(f, "LC 振荡电路，周期变为原来的 ？")
    return f.svg()


def fig_070_q4():
    f = Fig("cnp_070_q4")
    L, R, T, B = 84, 316, 76, 224
    f.ln((L, T), (R, T))
    f.ln((L, B), (R, B))
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(L, 256, "电源 U")
    resistor_v(f, R, T, B - T)
    f.t(R, 58, "定值电阻 R")
    f.t(188, 128, "① U = 2 V，I = 0.2 A")
    f.t(188, 164, "② U = 6 V，I = ？")
    f.arr((150, T), (210, T), 2.6)
    caption(f, "同一电阻，电压增大后电流 = ？")
    return f.svg()


def fig_h076_q4():
    f = Fig("cnp_h076_q4")
    L, R, T, B = 84, 300, 76, 224
    f.ln((L, T), (R, T))
    f.ln((L, B), (R, B))
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(L, 256, "U = 6 V")
    f.ln((R, T), (R, 124))
    f.ln((R, 176), (R, B))
    meter(f, R, 150, "M", 26)
    f.t(336, 128, "电动机", 16, "start")
    f.t(336, 156, "线圈电阻", 16, "start")
    f.t(336, 184, "0.5 Ω", 16, "start")
    f.t(192, 132, "正常工作 I = 1 A")
    f.t(192, 168, "被卡住不能转动")
    caption(f, "堵转时通过电动机的电流 = ？")
    return f.svg()


def fig_h130_q2():
    f = Fig("cnp_h130_q2")
    # 并联支路：L 支路 x=170，灯泡 A 支路 x=300，上下横轨
    T, B = 84, 216
    f.ln((120, T), (336, T))
    f.ln((120, B), (336, B))
    f.ln((170, T), (170, 116))
    inductor_v(f, 170, 116, 184, bumps=4, r=13)
    f.ln((170, 184), (170, B))
    f.t(140, 156, "L", 17, "end")
    f.dot(170, T, 4)
    f.dot(170, B, 4)
    f.ln((300, T), (300, 130))
    lamp(f, 300, 150, 20)
    f.ln((300, 170), (300, B))
    f.dot(300, T, 4)
    f.dot(300, B, 4)
    f.t(330, 156, "灯泡 A", 16, "start")
    # 主回路：左端电源 + 开关（断开瞬间，刀片抬起）
    f.ln((64, T), (64, 143))
    f.ln((64, 157), (64, B))
    battery_v(f, 64, 150)
    f.t(64, 252, "电源")
    f.ln((64, T), (92, T))
    f.dot(92, T, 4)
    f.dot(120, T, 4)
    f.ln((92, T), (116, T - 26), 2.6)         # 开关刀片抬起
    f.t(104, 44, "开关 S")
    f.ln((64, B), (120, B))
    f.t(235, 44, "L 与灯泡 A 并联")
    caption(f, "闭合足够久后断开 S，灯泡亮度与电流方向 = ？")
    return f.svg()


def fig_h071_q4():
    f = Fig("cnp_h071_q4")
    # 左：电流表内接（V 跨 A+R）；右：外接（V 只跨 R，A 在干路）
    y = 108
    f.t(112, 52, "电流表内接法", 17)
    f.dot(28, y, 4)
    f.dot(196, y, 4)
    f.ln((28, y), (48, y))
    meter(f, 66, y, "A", 18)
    f.ln((84, y), (112, y))
    resistor_h(f, 112, y, 64)
    f.ln((176, y), (196, y))
    f.t(144, y - 22, "R")
    f.ln((28, y), (28, 188))
    f.ln((196, y), (196, 188))
    f.ln((28, 188), (94, 188))
    meter(f, 112, 188, "V", 18)
    f.ln((130, 188), (196, 188))
    # 右面板
    f.t(316, 52, "电流表外接法", 17)
    f.dot(228, y, 4)
    f.dot(404, y, 4)
    f.ln((228, y), (248, y))
    meter(f, 266, y, "A", 18)
    f.ln((284, y), (316, y))
    f.dot(316, y, 4)
    resistor_h(f, 316, y, 64)
    f.ln((380, y), (404, y))
    f.t(348, y - 22, "R")
    f.ln((316, y), (316, 188))
    f.ln((404, y), (404, 188))
    f.ln((316, 188), (342, 188))
    meter(f, 360, 188, "V", 18)
    f.ln((378, 188), (404, 188))
    f.t(210, 238, "R_A = 1 Ω，R_V = 900 Ω")
    caption(f, "待测 R 大于多少时内接误差更小 = ？")
    return f.svg()


def fig_h077_q2():
    f = Fig("cnp_h077_q2")
    # 左电源支路，上下干线，右竖轨，三条并联支路
    T, B = 64, 232
    f.ln((70, T), (70, 130))
    ac_source(f, 70, 148, 18)
    f.ln((70, 166), (70, B))
    f.t(70, 262, "220 V")
    f.ln((70, T), (140, T))
    f.ln((70, B), (356, B))
    f.ln((356, 100), (356, B))
    f.ln((140, T), (140, 196))
    f.arr((82, T), (128, T), 2.6)
    f.t(105, 44, "干路电流 I = ？")
    rows = [(100, "空调 1.2 kW"), (148, "电热水壶 0.8 kW"), (196, "电视机 0.2 kW")]
    for yy, lab in rows:
        f.dot(140, yy, 4)
        f.dot(356, yy, 4)
        f.ln((140, yy), (176, yy))
        f.box(176, yy - 17, 144, 34, op=0.10)
        f.ln((320, yy), (356, yy))
        f.t(248, yy + 6, lab)
    caption(f, "三件用电器同时使用（并联）")
    return f.svg()


def fig_h133_q3():
    f = Fig("cnp_h133_q3")
    # 铁芯
    f.ln((196, 66), (196, 234), 3.0)
    f.ln((224, 66), (224, 234), 3.0)
    inductor_v(f, 188, 92, 208, bumps=6, r=15, side=-1)   # 原线圈（与铁芯留 8 px 间隙）
    inductor_v(f, 232, 92, 208, bumps=3, r=15, side=1)    # 副线圈（匝数示意 6:3）
    # 原边回路：交流电源
    f.ln((188, 92), (84, 92))
    f.ln((84, 92), (84, 130))
    ac_source(f, 84, 150, 20)
    f.ln((84, 170), (84, 208))
    f.ln((84, 208), (188, 208))
    f.t(84, 248, "U₁ = 220 V")
    f.arr((118, 92), (160, 92), 2.6)
    f.t(139, 72, "I₁ = ？")
    f.t(128, 196, "原线圈")
    # 副边回路：负载电阻
    f.ln((232, 92), (336, 92))
    f.ln((232, 208), (336, 208))
    resistor_v(f, 336, 92, 116)
    f.t(336, 70, "R = 11 Ω")
    f.t(336, 248, "负载")
    f.t(270, 156, "副线圈", 16, "start")
    caption(f, "理想变压器 n₁∶n₂ = 10∶1，原线圈电流 = ？")
    return f.svg()


def fig_h080_q3():
    f = Fig("cnp_h080_q3")
    L, R, T, B = 92, 300, 76, 224
    f.ln((L, T), (140, T))
    resistor_h(f, 140, T, 92, "R₀ = 3 Ω", lab_dy=-18)
    f.ln((232, T), (R, T))
    f.ln((L, B), (344, B))
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(L, 256, "E = 12 V，r = 2 Ω")
    f.ln((R, T), (R, 104))
    f.box(R - 11, 104, 22, 92, op=0.12)
    f.ln((R, 196), (R, 210))                  # 下固定端悬空
    f.ln((344, B), (344, 162))
    f.arr((344, 162), (R + 13, 162), 2.4)     # 滑片触电阻右侧边
    f.t(276, 112, "R", 16, "end")
    f.t(276, 140, "0~10 Ω", 16, "end")
    f.t(276, 168, "滑动", 16, "end")
    f.t(276, 194, "变阻器", 16, "end")
    caption(f, "要使 R₀ 功率最大，R 应调到 = ？")
    return f.svg()


# ------------------------------------------------------------------ 力学/运动
def fig_h036_q2():
    f = Fig("cnp_h036_q2")
    cx, cy, r = 176, 152, 96
    f.ring(cx, cy, r, 2.0, dash="7 6")
    bx, by = cx + r * 0.64, cy - r * 0.77
    f.ln((cx, cy), (bx, by), 2.0)
    f.dot(cx, cy, 4)
    f.t(cx - 16, cy + 22, "O")
    f.ring(bx, by, 13, op=0.16)
    tx, ty = -0.77, -0.64
    f.arr((bx, by), (bx + 74 * tx, by + 74 * ty), 2.6)
    f.t(124, 44, "v = 6 m/s")
    f.t(194, 118, "r = 3 m", 16, "end")
    f.t(292, 140, "匀速圆周运动", 16, "start")
    caption(f, "向心加速度大小 a = ？")
    return f.svg()


def fig_h096_q3():
    f = Fig("cnp_h096_q3")
    ground(f, 36, 396, 224)
    f.ring(132, 198, 26, op=0.14)
    f.t(132, 204, "1 kg")
    f.ring(300, 190, 34, op=0.14)
    f.t(300, 196, "2 kg")
    f.arr((96, 150), (168, 150), 2.8)
    f.t(132, 128, "v = 6 m/s 向右")
    f.t(300, 128, "原来静止")
    caption(f, "光滑水平面弹性正碰，碰后 1 kg 球速度 = ？")
    return f.svg()


def fig_h008_q3():
    f = Fig("cnp_h008_q3")
    y = 168
    f.arr((52, y - 64), (368, y - 64), 2.4)
    f.t(210, y - 84, "匀变速直线运动方向")
    for x in (60, 176, 350):
        f.dot(x, y, 6)
        f.ln((x, y - 14), (x, y + 14), 2.2)
    f.dim_h(60, 176, y + 44, "8 m", lab_dy=-10)
    f.dim_h(176, 350, y + 44, "12 m", lab_dy=-10)
    f.t(118, y - 28, "第 1 个 2 s")
    f.t(263, y - 28, "第 2 个 2 s")
    caption(f, "连续相邻两个 2 s，加速度 a = ？")
    return f.svg()


def fig_h007_q1():
    f = Fig("cnp_h007_q1")
    ground(f, 36, 396, 208)
    f.box(84, 148, 72, 60, op=0.14)
    f.t(120, 184, "物体")
    f.t(120, 116, "由静止开始")
    f.arr((164, 166), (250, 166), 2.8)
    f.t(240, 140, "a = 2 m/s²", 16, "start")
    f.dim_h(120, 330, 248, "x = ?", lab_dy=-8)
    caption(f, "匀加速运动，前 5 s 内位移 x = ？")
    return f.svg()


def fig_h007_q3():
    f = Fig("cnp_h007_q3")
    # 汽车示意
    f.box(72, 92, 120, 38, op=0.10)
    f.box(100, 66, 62, 26, op=0.10)
    for wx in (100, 164):
        f.ring(wx, 140, 13, op=0.08)
        f.dot(wx, 140, 3.5)
    f.arr((204, 104), (282, 104), 2.8)
    f.t(300, 88, "v₀ = 10 m/s", 16, "start")
    f.t(300, 118, "a = 2 m/s²", 16, "start")
    # 时间轴（等距为时间刻度，非位移）
    y = 206
    f.arr((64, y), (376, y), 2.4)
    for i, x in enumerate((84, 172, 260, 348)):
        f.ln((x, y - 9), (x, y + 9), 2.2)
        f.t(x, y + 32, "%d s" % i)
    f.ln((260, y - 22), (348, y - 22), 3.2)
    f.t(304, y - 34, "第 3 s 内")
    caption(f, "匀加速运动，第 3 s 内的位移 = ？")
    return f.svg()


def fig_h041_q2():
    f = Fig("cnp_h041_q2")
    cx, cy, r = 182, 150, 96
    f.ring(cx, cy, r, 2.6, op=0.06)
    f.dot(cx, cy, 4)
    f.t(cx - 18, cy + 6, "O", 16, "end")
    px, py = cx + r, cy
    f.ln((cx, cy), (px, py), 2.0)
    f.dot(px, py, 5)
    f.t(220, 128, "R = 1×10⁷ m")
    f.t(px + 10, py - 12, "表面", 16, "start")
    f.t(292, 176, "GM = 4×10¹⁴", 16, "start")
    f.t(292, 204, "m³/s²", 16, "start")
    caption(f, "质量均匀球体，忽略自转，表面 g = ？")
    return f.svg()


def fig_h101_q4():
    f = Fig("cnp_h101_q4")
    f.box(76, 48, 196, 204, op=0.04)          # 电梯轿厢
    f.t(108, 76, "电梯", 16, "start")
    f.ln((144, 48), (204, 48), 4.0)
    f.dot(174, 52, 4)
    f.ln((174, 52), (174, 188), 2.2)
    f.ring(174, 204, 16, op=0.16)
    f.t(186, 160, "单摆", 16, "start")
    f.arr((348, 96), (348, 176), 2.8)
    f.t(344, 72, "a = 7.5 m/s²")
    f.t(344, 204, "向下加速")
    caption(f, "静止时周期 2 s，此时周期 T = ？")
    return f.svg()


def fig_h104_q4():
    f = Fig("cnp_h104_q4")
    pts = [(36 + 8 * k, 150 + 34 * math.sin(2 * math.pi * (8 * k) / 116))
           for k in range(45)]
    f.path(pts, 2.4)
    ax, bx = 110, 310
    for x, name in ((ax, "A"), (bx, "B")):
        yy = 150 + 34 * math.sin(2 * math.pi * (x - 36) / 116)
        f.dot(x, yy, 6)
        f.t(x, 92, name, 17)
        f.ln((x, 100), (x, yy - 10), 1.6, dash="5 5")
    f.arr((250, 64), (330, 64), 2.6)
    f.t(210, 58, "波向右传播 v = 4 m/s", 16, "end")
    f.dim_h(ax, bx, 228, "A、B 相距 10 m", lab_dy=-10)
    caption(f, "水平弹性绳，B 比 A 晚开始振动 = ？")
    return f.svg()


# ------------------------------------------------------------------ 电磁场
def fig_h053_q3():
    f = Fig("cnp_h053_q3")
    f.ring(88, 146, 34, op=0.12)
    f.t(88, 140, "C", 17)
    f.t(88, 164, "+")
    f.t(88, 92, "带正电")
    f.ring(212, 146, 36, op=0.06)
    f.ring(284, 146, 36, op=0.06)
    f.t(212, 153, "A", 17)
    f.t(284, 153, "B", 17)
    f.t(248, 92, "原来不带电、彼此接触")
    for x in (88, 212, 284):
        f.ln((x, 182), (x, 216), 2.2)
        f.ln((x - 20, 216), (x + 20, 216), 2.6)
    f.t(248, 244, "绝缘支架")
    caption(f, "先分开 A、B 再移走 C，A、B 带电情况 = ？")
    return f.svg()


def fig_h060_q1():
    f = Fig("cnp_h060_q1")
    ax, ay, bx, by = 110, 190, 310, 104
    f.dot(ax, ay, 6)
    f.dot(bx, by, 6)
    f.t(ax - 24, ay + 6, "A", 17, "end")
    f.t(bx + 24, by + 6, "B", 17, "start")
    f.curve((ax + 10, ay - 8), (151, 146), (180, 128), 2.4, dash="7 5")
    f.curve((218, 109), (237, 100), (252, 102), 2.4, dash="7 5")
    f.arr((252, 102), (292, 104), 2.4, dash="7 5")
    f.ring(198, 117, 19, op=0.14)
    f.t(198, 124, "+q")
    f.t(210, 66, "正电荷由 A 移到 B")
    f.t(210, 238, "q = 2×10⁻⁶ C，静电力做功 6×10⁻⁴ J")
    caption(f, "A、B 两点电势差 U_AB = ？")
    return f.svg()


def fig_h170_q3():
    f = Fig("cnp_h170_q3")
    f.box(64, 48, 292, 138, op=0.03, sw=1.8)  # 磁场区域
    crosses(f, (104, 152, 200, 248, 296), (80, 118, 156))
    f.t(364, 72, "磁场", 16, "start")
    f.t(364, 100, "垂直", 16, "start")
    f.t(364, 128, "向里", 16, "start")
    f.box(150, 232, 120, 32, op=0.14)         # 放射源
    f.t(210, 254, "放射源")
    for x, lab in ((170, "α"), (210, "β"), (250, "γ")):
        f.arr((x, 228), (x, 196), 2.6)        # 只画入射方向，不画偏转轨迹
        f.t(x - 8, 220, lab, 16, "end")
    caption(f, "射线自下向上射入，α、β、γ 偏转情况 = ？")
    return f.svg()


def fig_h065_q4():
    f = Fig("cnp_h065_q4")
    f.ln((150, 66), (150, 222), 4.2)          # 左极板（极性题干未给，不标）
    f.ln((300, 66), (300, 222), 4.2)          # 右极板
    f.t(225, 44, "平行金属板，电压 U 不变")
    f.ring(184, 144, 12, op=0.16)
    f.t(202, 112, "带电粒子")
    f.t(202, 188, "由静止加速")
    f.arr((200, 144), (272, 144), 2.8)
    f.dim_h(150, 300, 246, "板距 d → 2d", lab_dy=-10)
    caption(f, "到达另一板时的速度怎样变化 = ？")
    return f.svg()


def fig_h066_q3():
    f = Fig("cnp_h066_q3")
    x0, x1 = 156, 336
    f.ln((x0, 82), (x1, 82), 4.2)
    f.ln((x0, 218), (x1, 218), 4.2)
    f.t(246, 60, "匀强电场（极板长 L）")
    f.ln((x0, 150), (386, 150), 1.8, dash="7 6")   # 入射方向延长线，非轨迹
    f.ring(92, 150, 10, op=0.18)
    f.t(92, 122, "带电粒子")
    f.arr((104, 150), (150, 150), 2.8)
    f.t(92, 188, "v₀ = 2×10⁶ m/s")
    f.dim_h(x0, x1, 244, "L = 0.1 m", lab_dy=-8)
    caption(f, "加速度 4×10¹² m/s²，射出时 tanθ = ？")
    return f.svg()


def fig_h127_q1():
    f = Fig("cnp_h127_q1")
    crosses(f, (84, 140, 336), (76, 124, 172, 220))
    crosses(f, (280,), (76, 172, 220))
    f.t(210, 40, "匀强磁场 B = 0.5 T（垂直纸面向里）")
    f.ln((210, 76), (210, 224), 4.2)          # 导体棒
    f.t(196, 152, "导体棒", 16, "end")
    f.t(198, 196, "0.4 m", 16, "end")
    f.arr((222, 150), (292, 150), 2.8)
    f.t(257, 134, "v = 10 m/s")
    caption(f, "棒垂直切割磁感线，棒两端感应电动势 = ？")
    return f.svg()


def fig_h084_q4():
    f = Fig("cnp_h084_q4")
    for x in (140, 280):
        f.ring(x, 150, 24, op=0.08)
        f.ln((x - 9, 141), (x + 9, 159), 2.4)   # ⊗ 电流垂直纸面向里
        f.ln((x - 9, 159), (x + 9, 141), 2.4)
    f.ln((164, 150), (256, 150), 1.8, dash="7 6")
    f.dot(210, 150, 5)
    f.t(210, 122, "中点 M")
    f.t(140, 206, "长直导线")
    f.t(280, 206, "长直导线")
    f.t(210, 66, "两导线电流大小相等、方向相同")
    caption(f, "连线中点 M 处合磁感应强度 = ？")
    return f.svg()


def fig_h121_q1():
    f = Fig("cnp_h121_q1")
    f.box(150, 52, 226, 176, op=0.03, sw=1.8)  # 磁场区域
    crosses(f, (190, 242, 294, 346), (88, 140, 192))
    f.t(263, 36, "匀强磁场 B = 0.1 T")
    f.ring(84, 140, 12, op=0.16)
    f.t(84, 106, "带电粒子")
    f.arr((98, 140), (146, 140), 2.8)          # 只画入射，不画圆轨道
    f.t(84, 182, "v = 5×10⁵ m/s")
    f.t(210, 256, "m = 6.4×10⁻²⁷ kg，q = 3.2×10⁻¹⁹ C")
    caption(f, "垂直射入磁场，圆周运动半径 r = ？")
    return f.svg()


# ------------------------------------------------------------------ 光学
def fig_h110_q4():
    f = Fig("cnp_h110_q4")
    f.box(44, 156, 332, 98, op=0.10)          # 玻璃
    f.ln((44, 156), (376, 156), 3.0)          # 界面
    f.t(70, 132, "空气")
    f.t(100, 190, "玻璃 n = 1.5")
    ox, oy = 230, 156
    f.ln((ox, 62), (ox, 244), 1.8, dash="7 6")   # 法线
    f.t(ox + 12, 74, "法线", 16, "start")
    f.arr((138, 72), (ox - 6, oy - 6), 2.8)      # 入射光线
    f.arr((ox + 4, oy + 4), (282, 238), 2.8)     # 折射光线（示意）
    f.t(118, 64, "单色光", 16, "end")
    f.t(118, 92, "λ = 600 nm", 16, "end")
    f.t(364, 224, "λ玻璃 = ？", 16, "end")
    caption(f, "频率一定的单色光射入玻璃")
    return f.svg()


FIGURES = {
    "cnp_h137_q4": fig_h137_q4,
    "cnp_h036_q2": fig_h036_q2,
    "cnp_h096_q3": fig_h096_q3,
    "cnp_h053_q3": fig_h053_q3,
    "cnp_070_q4": fig_070_q4,
    "cnp_h076_q4": fig_h076_q4,
    "cnp_h008_q3": fig_h008_q3,
    "cnp_h060_q1": fig_h060_q1,
    "cnp_h170_q3": fig_h170_q3,
    "cnp_h130_q2": fig_h130_q2,
    "cnp_h007_q1": fig_h007_q1,
    "cnp_h007_q3": fig_h007_q3,
    "cnp_h041_q2": fig_h041_q2,
    "cnp_h065_q4": fig_h065_q4,
    "cnp_h066_q3": fig_h066_q3,
    "cnp_h071_q4": fig_h071_q4,
    "cnp_h127_q1": fig_h127_q1,
    "cnp_h077_q2": fig_h077_q2,
    "cnp_h133_q3": fig_h133_q3,
    "cnp_h080_q3": fig_h080_q3,
    "cnp_h104_q4": fig_h104_q4,
    "cnp_h084_q4": fig_h084_q4,
    "cnp_h101_q4": fig_h101_q4,
    "cnp_h110_q4": fig_h110_q4,
    "cnp_h121_q1": fig_h121_q1,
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
            if not mid.startswith("b6c_"):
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
        note = REPLACEMENTS.get(qid, "")
        cards.append(
            '<section><h2>%s</h2><p>%s</p><p>答案：%s</p>%s'
            '<div class="fig">%s</div></section>'
            % (qid, html.escape(prompt), html.escape(answer),
               ('<p>替换说明：%s</p>' % html.escape(note)) if note else "", svg))
    doc = ("<!DOCTYPE html><html lang=\"zh\"><head><meta charset=\"utf-8\">"
           "<title>补图批次6 组C 物理25题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次6 组C 物理25题预览</h1>"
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
