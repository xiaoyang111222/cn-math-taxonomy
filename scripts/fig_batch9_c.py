#!/usr/bin/env python3
"""P1 补图批次9 组C：物理25题原创内联 SVG 生成器（自包含，无外部依赖）。

选题：Mac 公开仓 ~/cn-math-taxonomy/data/questions.json + topics.json
只读核查（2026-12-28），当前无 figure、且未被批次1-8 组C/D 选过。
构成：高中20（力学6/电路电磁8/光学波动3/热学3），初中5。
预筛剔除（见 PRESCREEN）：图即答案/概念判别/纯公式代入无构型题。
红线：只画题干给定装置与给定量，待求量只留「？」；不标答案数值与
方向/增减结论。逐题防泄要点：
- cnp_h054_q1 电荷符号题干未给，只标 q，不标正负；
- cnp_h093_q4 / cnp_h097_q2 不画碰后/反冲速度方向箭头；
- cnp_h056_q3 不画中点合场强箭头；cnp_035_q3 阻力方向为考点，不画受力箭头；
- 电路国标符号（电阻矩形、电表圆圈标 A/V、电源长短线、滑片箭头），
  无短路/断路误画：电压表并联、电流表串联、多用电表测电阻断电外接。
只用 currentColor，字号 15-18，marker id 以 b9c_ 为前缀且全批唯一。

用法：
  python3 fig_batch9_c.py                干跑校验
  python3 fig_batch9_c.py --preview 路径  生成预览 HTML
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

META = {
    "cnp_h008_q1": ("飞机从静止开始在跑道上以 3 m/s² 的加速度做匀加速直线运动，起飞速度为 60 m/s，跑道至少多长？（单位 m，只填数值）", "600"),
    "cnp_h050_q4": ("质量为 0.5 kg 的小球从 20 m 高处由静止下落，落地时速度为 16 m/s，则下落过程中小球克服空气阻力做的功是多少 J？（g 取 10 m/s²，只填数值）", "36"),
    "cnp_h093_q4": ("光滑水平面上，质量 2 kg 的物块甲以 5 m/s 向右运动，质量 3 kg 的物块乙以 2 m/s 向左运动，两者相碰后粘在一起。取向右为正方向，碰后共同速度是多少 m/s？（只填数值）", "0.8"),
    "cnp_h097_q2": ("质量为 50 kg 的人静止在光滑冰面上，沿水平方向向前抛出一个质量为 2 kg 的物体，物体对地速度为 10 m/s。人（不含物体）获得的反冲速度大小是多少 m/s？（只填数值）", "0.4"),
    "cnp_h042_q3": ("已知地球半径 R = 6.4×10⁶ m，地面附近重力加速度 g = 10 m/s²，近地卫星的环绕速度是多少 m/s？（只填数值）", "8000"),
    "cnp_h082_q4": ("某小型水电站上下游落差 50 m，每秒有 20 m³ 的水流过水轮机，水的重力势能转化为电能的效率为 80%。发电功率是多少 kW？（水的密度 1×10³ kg/m³，g 取 10 m/s²，只填数值）", "8000"),
    "cnp_h054_q1": ("真空中有两个静止的点电荷，电荷量都是 2×10⁻⁶ C，相距 0.2 m，它们间库仑力的大小是多少 N？（k = 9×10⁹ N·m²/C²，只填数值）", "0.9"),
    "cnp_h056_q3": ("真空中两个等量异种点电荷，电荷量分别为 +2×10⁻⁹ C 和 −2×10⁻⁹ C，它们连线的中点距每个电荷都是 0.3 m，中点处合场强的大小是多少 N/C？（k = 9×10⁹ N·m²/C²，只填数值）", "400"),
    "cnp_h067_q1": ("30 s 内通过导体某一横截面的电荷量是 12 C，导体中的电流是多少 A？（只填数值）", "0.4"),
    "cnp_h074_q2": ("用多用电表的欧姆挡测量电阻，选择『×100』倍率，指针指在表盘刻度 15 处。被测电阻是多少 Ω？（只填数值）", "1500"),
    "cnp_h081_q2": ("测量干电池时得到两组数据：I₁ = 0.10 A 时 U₁ = 1.45 V，I₂ = 0.50 A 时 U₂ = 1.25 V。电池的内阻是多少 Ω？（只填数值）", "0.5"),
    "cnp_h086_q1": ("匀强磁场的磁感应强度为 0.5 T，一个面积为 0.04 m² 的线圈平面与磁场垂直，穿过线圈的磁通量是多少 Wb？（只填数值）", "0.02"),
    "cnp_h126_q1": ("一个 50 匝的线圈，穿过它的磁通量在 0.2 s 内由 0.01 Wb 均匀增加到 0.05 Wb，线圈中感应电动势的大小是多少 V？（只填数值）", "10"),
    "cnp_h135_q1": ("发电站输出功率 P = 100 kW，用 U = 10 kV 的电压输电，输电线中的电流是多少 A？（只填数值）", "10"),
    "cnp_h114_q2": ("双缝间距 d = 0.20 mm，双缝到屏的距离 l = 0.80 m，测得相邻两条亮条纹中心的间距 Δx = 2.4 mm。所用单色光的波长是多少 nm？（只填数值）", "600"),
    "cnp_h165_q1": ("某金属的逸出功为 2.3 eV，用光子能量为 4.1 eV 的光照射它，逸出光电子的最大初动能是多少 eV？（只填数值）", "1.8"),
    "cnp_h102_q2": ("测周期时，让单摆摆动 30 次全振动，用停表测得总时间为 54.0 s，则单摆的周期是多少 s？（只填数值）", "1.8"),
    "cnp_h153_q2": ("容积不变的钢瓶内装有一定质量的气体，27 ℃ 时压强为 3.0×10⁵ Pa。瓶被阳光晒热到 57 ℃，瓶内气体压强变为多少 Pa？（T = t + 273 K，只填数值）", "330000"),
    "cnp_h154_q2": ("一定质量的理想气体，初状态 p1 = 1.0×10⁵ Pa，V1 = 3.0 L，T1 = 300 K；末状态 p2 = 2.0×10⁵ Pa，V2 = 2.0 L。末状态的热力学温度 T2 为多少 K？（只填数值）", "400"),
    "cnp_h159_q3": ("气体被压缩，外界对气体做功 1.5×10³ J，同时气体向外界放出热量 2.0×10³ J，则气体内能的变化量 ΔU 为多少 J？（增加为正，减少为负，只填数值）", "-500"),
    "cnp_003_q3": ("声音在空气中以 340 m/s 传播，听到雷声比看到闪电晚 3 s，打雷处离人约多少 m？（只填数值）", "1020"),
    "cnp_035_q3": ("竖直向上抛出一个重 2 N 的小球，上升时受到的空气阻力是 0.5 N，小球受到的合力是多少 N？（只填数值）", "2.5"),
    "cnp_045_q3": ("把重 20 N 的书包从地面提到 1.5 m 高的桌面上，人对书包至少做功多少 J？（只填数值）", "30"),
    "cnp_053_q1": ("质量为 2 kg 的水温度升高 10 ℃，吸收多少 J 的热量？（c水 = 4.2×10³ J/(kg·℃)，只填数值）", "84000"),
    "cnp_042_q4": ("一个物体浸没在水中受到 5 N 的浮力，它的体积是多少？（g 取 10 N/kg）", "D（5×10⁻⁴ m³）"),
}

# 答案泄漏禁词：不得出现在对应图的任何文字中（给定量除外已避开）
ANSWER_TOKENS = {
    "cnp_h008_q1": ["600"],
    "cnp_h050_q4": ["36"],
    "cnp_h093_q4": ["0.8"],
    "cnp_h097_q2": ["0.4"],
    "cnp_h042_q3": ["8000", "8×10³"],
    "cnp_h082_q4": ["8000"],
    "cnp_h054_q1": ["0.9"],
    "cnp_h056_q3": ["400"],
    "cnp_h067_q1": ["0.4"],
    "cnp_h074_q2": ["1500"],
    "cnp_h081_q2": ["r = 0.5", "0.5 Ω"],
    "cnp_h086_q1": ["0.02"],
    "cnp_h126_q1": ["E = 10", "10 V"],
    "cnp_h135_q1": ["I = 10", "10 A"],
    "cnp_h114_q2": ["600"],
    "cnp_h165_q1": ["1.8"],
    "cnp_h102_q2": ["1.8"],
    "cnp_h153_q2": ["330000", "3.3×10⁵", "3.3"],
    "cnp_h154_q2": ["400"],
    "cnp_h159_q3": ["-500", "−500", "500"],
    "cnp_003_q3": ["1020"],
    "cnp_035_q3": ["2.5"],
    "cnp_045_q3": ["30"],
    "cnp_053_q1": ["84000"],
    "cnp_042_q4": ["5×10⁻⁴", "0.0005"],
}

PRESCREEN = [
    "图即答案/概念判别剔除：平面镜像大小、池水变浅、凸透镜光心光线、串并联判别、螺线管磁极、楞次定律趋势、浮力方向/增减、家庭电路接法判别等",
    "纯公式代入无构型剔除：单位换算、密度/重力直算、光速波长直算、焦耳热直算等无装置无场景题",
    "方向即待求剔除：安培力/洛伦兹力方向、感应电流方向、合力方向类题目不画结论箭头，故未选",
    "位置即待求剔除：三电荷平衡点位置类（画出位置即泄答案）未选",
]


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b9c_%s_%d" % (self.qid, self._mk)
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

    def arc(self, cx, cy, r, a0, a1, sw=2.0, dash=None):
        pts = []
        n = max(8, int(abs(a1 - a0) / 4))
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(t), cy - r * math.sin(t)))
        self.path(pts, sw, dash=dash)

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

    def ellipse(self, x, y, rx, ry, sw=2.2, dash=None, op=None):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        fill = ('fill="currentColor" fill-opacity="%s"' % op
                if op is not None else 'fill="none"')
        self.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s '
                 'stroke="currentColor" stroke-width="%s"%s/>'
                 % (_fmt(x), _fmt(y), _fmt(rx), _fmt(ry), fill, sw, da))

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


def person(f, x, y, s=1.0):
    """简笔人：头心 (x,y)，总高约 78*s。"""
    f.ring(x, y, 12 * s, op=0.06)
    f.ln((x, y + 12 * s), (x, y + 46 * s), 2.8)
    f.ln((x, y + 24 * s), (x - 16 * s, y + 40 * s), 2.4)
    f.ln((x, y + 24 * s), (x + 16 * s, y + 40 * s), 2.4)
    f.ln((x, y + 46 * s), (x - 13 * s, y + 78 * s), 2.8)
    f.ln((x, y + 46 * s), (x + 13 * s, y + 78 * s), 2.8)


def piston_cyl(f, x, y_top, w, gas_h, label_lines, cyl_h=130):
    y_bot = y_top + cyl_h
    f.ln((x, y_top), (x, y_bot), 2.6)
    f.ln((x + w, y_top), (x + w, y_bot), 2.6)
    f.ln((x, y_bot), (x + w, y_bot), 2.6)
    py = y_bot - gas_h
    f.box(x + 3, py, w - 6, 12, op=0.18)
    f.ln((x + w / 2, py), (x + w / 2, py - 24), 2.6)
    for i, s in enumerate(label_lines):
        f.t(x + w / 2, y_bot + 26 + i * 22, s, 15)


# ------------------------------------------------------------------ 高中力学
def fig_h008_q1():
    f = Fig("cnp_h008_q1")
    ground(f, 36, 390, 196)
    # 飞机（示意，机头向右）
    f.path([(64, 170), (120, 158), (188, 160), (206, 170), (188, 180),
            (96, 180)], fill_op=0.08, close=True)
    f.path([(84, 162), (66, 134), (84, 134), (102, 160)], fill_op=0.08, close=True)
    f.path([(128, 178), (150, 196), (168, 196), (152, 178)], fill_op=0.08, close=True)
    f.ring(104, 188, 8, op=0.10); f.ring(172, 188, 8, op=0.10)
    f.arr((216, 168), (258, 168), 2.6)
    f.t(128, 104, "飞机由静止加速", 15)
    f.t(240, 128, "a = 3 m/s²", 15)
    f.t(316, 140, "起飞速度", 15)
    f.t(316, 164, "60 m/s", 15)
    f.dim_h(70, 356, 232, "跑道至少长 x = ？", lab_dy=24)
    caption(f, "跑道长度 x = ？ m", y=284)
    return f.svg()


def fig_h050_q4():
    f = Fig("cnp_h050_q4")
    ground(f, 60, 366, 228)
    f.ln((120, 228), (120, 62), 2.2, dash="7 6")
    f.ring(120, 56, 13, op=0.10)
    f.t(120, 38, "由静止释放", 15)
    f.arr((158, 76), (158, 128), 2.6)
    f.t(196, 106, "下落", 15, anchor="start")
    f.dim_v(84, 56, 228, "")
    f.t(76, 148, "h = 20 m", 15, anchor="end")
    f.ring(120, 212, 13, op=0.10)
    f.arr((150, 196), (150, 224), 2.4)
    f.t(228, 216, "落地 v = 16 m/s", 15)
    f.t(272, 96, "m = 0.5 kg", 15)
    f.t(272, 120, "g = 10 m/s²", 15)
    f.t(272, 152, "有空气阻力", 15)
    caption(f, "克服阻力做功 W = ？")
    return f.svg()


def fig_h093_q4():
    f = Fig("cnp_h093_q4")
    ground(f, 40, 386, 204)
    f.t(210, 44, "光滑水平面（碰前）", 15)
    f.box(66, 140, 72, 64, op=0.10)
    f.t(102, 168, "甲", 16)
    f.t(102, 192, "2 kg", 15)
    f.arr((146, 156), (196, 156), 2.8)
    f.t(124, 122, "5 m/s 向右", 15)
    f.box(282, 140, 72, 64, op=0.16)
    f.t(318, 168, "乙", 16)
    f.t(318, 192, "3 kg", 15)
    f.arr((274, 156), (224, 156), 2.8)
    f.t(298, 122, "2 m/s 向左", 15)
    f.t(210, 240, "碰后粘在一起，向右为正", 15)
    caption(f, "碰后共同速度 v = ？", y=272)
    return f.svg()


def fig_h097_q2():
    f = Fig("cnp_h097_q2")
    f.ln((40, 218), (386, 218), 2.6)
    for x in range(60, 380, 34):
        f.ln((x, 218), (x + 14, 218), 1.8, op=0.6)
    f.t(210, 248, "光滑冰面", 15)
    person(f, 150, 116)
    f.t(150, 72, "人 50 kg", 15)
    f.t(150, 94, "起初静止", 15)
    # 抛出物体向前（向右为示意前方），人不画反冲方向箭头
    f.ring(252, 132, 14, op=0.12)
    f.t(252, 106, "2 kg", 15)
    f.arr((272, 132), (332, 132), 2.8)
    f.t(306, 112, "10 m/s", 15)
    f.t(306, 168, "向前抛出", 15)
    caption(f, "人的反冲速度大小 v = ？", y=282)
    return f.svg()


def fig_h042_q3():
    f = Fig("cnp_h042_q3")
    cx, cy = 196, 152
    f.ring(cx, cy, 62, op=0.07)
    f.t(cx, 134, "地球", 16)
    f.ring(cx, cy, 96, sw=2.0, dash="8 6")
    f.t(330, 66, "近地轨道", 15)
    # 卫星在轨道右上，切向速度箭头（方向示意）
    sx, sy = cx + 68, cy - 68
    f.box(sx - 11, sy - 8, 22, 16, op=0.16)
    f.ln((sx - 26, sy), (sx - 11, sy), 2.2)
    f.ln((sx + 11, sy), (sx + 26, sy), 2.2)
    f.arr((sx + 10, sy + 12), (sx + 34, sy + 36), 2.6)
    f.t(352, 140, "卫星", 15)
    f.ln((cx, cy), (cx, cy + 62), 2.0)
    f.t(212, 188, "R", 16)
    f.t(96, 262, "R = 6.4×10⁶ m", 15)
    f.t(300, 262, "g = 10 m/s²", 15)
    caption(f, "环绕速度 v = ？", y=288)
    return f.svg()


def fig_h082_q4():
    f = Fig("cnp_h082_q4")
    # 上游高水位、坝体、下游低水位
    f.box(44, 96, 118, 108, op=0.07)
    f.ln((44, 96), (162, 96), 2.4)
    f.t(103, 78, "上游", 15)
    f.path([(162, 204), (162, 76), (196, 76), (226, 204)], fill_op=0.12, close=True)
    f.t(194, 58, "坝", 15)
    f.box(226, 168, 150, 36, op=0.07)
    f.ln((226, 168), (376, 168), 2.4)
    f.t(316, 150, "下游", 15)
    # 水轮机
    f.ring(212, 182, 17, op=0.10)
    for a in (0, 60, 120):
        t = math.radians(a)
        f.ln((212 - 13 * math.cos(t), 182 - 13 * math.sin(t)),
             (212 + 13 * math.cos(t), 182 + 13 * math.sin(t)), 2.0)
    f.t(268, 196, "水轮机", 15)
    f.dim_v(398, 96, 168, "")
    f.ln((240, 96), (392, 96), 1.6, dash="6 5")
    f.ln((376, 168), (392, 168), 1.6, dash="6 5")
    f.t(384, 86, "落差 50 m", 15, anchor="end")
    f.t(150, 238, "每秒流量 20 m³，效率 80%", 15)
    f.t(330, 238, "ρ = 1×10³ kg/m³", 15)
    caption(f, "发电功率 P = ？ kW", y=274)
    return f.svg()


# ------------------------------------------------------------------ 高中电路/电磁
def fig_h054_q1():
    f = Fig("cnp_h054_q1")
    f.t(210, 48, "真空中两个静止点电荷", 15)
    f.t(210, 74, "两电荷量相等", 15)
    for x in (128, 292):
        f.ring(x, 152, 20, op=0.10)
        f.t(x, 158, "q", 17)
        f.t(x, 198, "2×10⁻⁶ C", 15)
    f.dim_h(128, 292, 118, "r = 0.2 m", lab_dy=-10)
    f.t(210, 238, "k = 9×10⁹ N·m²/C²", 15)
    caption(f, "库仑力大小 F = ？", y=272)
    return f.svg()


def fig_h056_q3():
    f = Fig("cnp_h056_q3")
    f.t(210, 48, "等量异种点电荷（真空）", 15)
    f.ring(104, 150, 21, op=0.10)
    f.t(104, 157, "+", 18)
    f.t(104, 198, "+2×10⁻⁹ C", 15)
    f.ring(316, 150, 21, op=0.10)
    f.t(316, 157, "−", 18)
    f.t(316, 198, "−2×10⁻⁹ C", 15)
    f.ln((125, 150), (295, 150), 1.8, dash="7 6")
    f.dot(210, 150, 5)
    f.t(210, 128, "中点 P", 15)
    f.dim_h(104, 210, 222, "0.3 m", lab_dy=22)
    f.dim_h(210, 316, 222, "0.3 m", lab_dy=22)
    caption(f, "中点合场强大小 E = ？", y=282)
    return f.svg()


def fig_h067_q1():
    f = Fig("cnp_h067_q1")
    # 导体圆柱（示意），虚线椭圆为某一横截面，不画电流方向
    f.ln((76, 104), (344, 104), 2.6)
    f.ln((76, 196), (344, 196), 2.6)
    f.ellipse(76, 150, 16, 46)
    f.ellipse(344, 150, 16, 46)
    f.ellipse(210, 150, 16, 46, dash="7 6")
    f.ln((210, 196), (210, 226), 1.8)
    f.t(210, 248, "某一横截面", 15)
    for x, y in ((130, 132), (160, 166), (262, 130), (292, 168)):
        f.dot(x, y, 4)
        f.t(x + 14, y + 5, "+", 15)
    f.t(210, 66, "导体（示意）", 15)
    f.t(210, 90, "30 s 内通过电荷量 12 C", 15)
    caption(f, "电流 I = ？", y=282)
    return f.svg()


def fig_h074_q2():
    f = Fig("cnp_h074_q2")
    # 多用电表表盘（示意）：刻度弧 + 指针指 15
    f.box(96, 52, 168, 168, op=0.04)
    cx, cy = 180, 168
    f.arc(cx, cy, 78, 32, 148, sw=2.2)
    for a in (38, 52, 68, 84, 98, 110, 120, 129, 137, 144):
        t = math.radians(a)
        f.ln((cx + 68 * math.cos(t), cy - 68 * math.sin(t)),
             (cx + 78 * math.cos(t), cy - 78 * math.sin(t)), 1.8)
    # 指针（示意位置，对应刻度 15，不标读数结果）
    t = math.radians(96)
    f.arr((cx, cy), (cx + 66 * math.cos(t), cy - 66 * math.sin(t)), 2.6)
    f.dot(cx, cy, 5)
    f.t(cx, 76, "Ω 挡", 16)
    f.t(cx, 206, "×100 倍率", 15)
    f.t(300, 96, "指针指", 15)
    f.t(300, 120, "刻度 15", 15)
    f.t(300, 144, "表盘示意", 15)
    # 表笔接被测电阻（断电外接）
    f.ln((132, 220), (132, 252)); f.ln((228, 220), (228, 252))
    resistor_h(f, 132, 252, 96)
    f.t(316, 258, "被测电阻", 15)
    caption(f, "被测电阻 R = ？ Ω", y=288)
    return f.svg()


def fig_h081_q2():
    f = Fig("cnp_h081_q2")
    T, B = 78, 196
    # 主回路：电池(左) — 电流表 — 滑动变阻器(右)，电压表并联在变阻器两端
    f.ln((84, T), (150, T)); f.ln((190, T), (300, T))
    meter(f, 170, T, "A", 20)
    f.ln((84, T), (84, 130)); f.ln((84, 144), (84, B)); battery_v(f, 84, 137)
    f.t(112, 132, "干电池", 15, anchor="start")
    f.t(112, 158, "E, r = ？", 15, anchor="start")
    # 滑动变阻器（竖直，滑片箭头）
    f.box(288, 108, 24, 62, op=0.10)
    f.ln((300, T), (300, 108)); f.ln((300, 170), (300, B))
    f.arr((282, 176), (320, 102), 2.2)
    f.t(276, 140, "滑动变阻器", 15, anchor="end")
    f.ln((84, B), (300, B))
    # 电压表支路并联跨接变阻器上下端
    f.ln((300, T), (368, T)); f.ln((368, T), (368, 117))
    meter(f, 368, 137, "V", 20)
    f.ln((368, 157), (368, B)); f.ln((368, B), (300, B))
    f.dot(300, T, 3.5); f.dot(300, B, 3.5)
    f.t(210, 44, "测电动势和内阻（示意电路）", 15)
    f.t(210, 232, "I₁=0.10 A，U₁=1.45 V", 15)
    f.t(210, 256, "I₂=0.50 A，U₂=1.25 V", 15)
    caption(f, "电池内阻 r = ？", y=282)
    return f.svg()


def fig_h086_q1():
    f = Fig("cnp_h086_q1")
    f.t(210, 44, "线圈平面与磁场垂直（侧视）", 15)
    # B 水平向右（方向示意），线圈平面竖直（侧视成线），B 垂直穿过平面
    for y in (96, 140, 184):
        f.arr((64, y), (356, y), 2.4)
    f.t(84, 78, "B = 0.5 T", 15)
    f.ln((210, 74), (210, 206), 5.0)
    f.ln((222, 74), (222, 206), 2.2)
    f.ln((198, 74), (198, 206), 2.2)
    f.t(210, 232, "线圈 S = 0.04 m²", 15)
    f.t(316, 232, "匀强磁场", 15)
    caption(f, "磁通量 Φ = ？", y=268)
    return f.svg()


def fig_h126_q1():
    f = Fig("cnp_h126_q1")
    # 透视斜置线圈（多匝示意），磁通箭头穿过线圈面，不画感应电流方向
    base = [(166, 186), (288, 186), (314, 92), (192, 92)]
    for i in (2, 1, 0):
        pts = [(x - 8 * i, y + 6 * i) for x, y in base]
        f.path(pts, 2.4, fill_op=0.04 if i == 0 else None, close=True)
    f.t(210, 52, "线圈 50 匝", 15)
    for y in (122, 148, 174):
        f.arr((70, y), (348, y), 2.2)
    f.t(92, 100, "磁通量", 15)
    f.t(210, 224, "Φ：0.01 Wb → 0.05 Wb", 15)
    f.t(210, 248, "均匀变化，Δt = 0.2 s", 15)
    caption(f, "感应电动势大小 E = ？", y=282)
    return f.svg()


def fig_h135_q1():
    f = Fig("cnp_h135_q1")
    # 发电站 — 输电线杆塔 — 用电端
    f.box(44, 116, 84, 90, op=0.08)
    f.path([(44, 116), (86, 88), (128, 116)], fill_op=0.08, close=True)
    f.t(86, 172, "发电站", 15)
    f.t(86, 232, "P = 100 kW", 15)
    for x in (196, 292):
        f.ln((x, 206), (x, 104), 2.6)
        f.ln((x - 30, 124), (x + 30, 124), 2.4)
        f.ln((x - 22, 206), (x, 158), 1.8)
        f.ln((x + 22, 206), (x, 158), 1.8)
    f.ln((128, 124), (340, 124), 2.2)
    f.ln((128, 140), (340, 140), 2.2)
    f.box(340, 116, 56, 90, op=0.08)
    f.t(368, 172, "用户", 15)
    f.t(244, 84, "输电电压 U = 10 kV", 15)
    f.t(244, 240, "输电线（示意）", 15)
    caption(f, "输电线中电流 I = ？", y=276)
    return f.svg()


# ------------------------------------------------------------------ 高中光学/波动
def fig_h114_q2():
    f = Fig("cnp_h114_q2")
    # 光源 — 双缝 — 屏；d 夸大示意，条纹间距 Δx 标在屏上
    f.dot(58, 150, 7)
    f.t(58, 118, "单色光", 15)
    for dy in (-34, 0, 34):
        f.ln((68, 150 + dy * 0.4), (140, 150 + dy), 1.8, op=0.7)
    f.ln((150, 62), (150, 132), 4.0)
    f.ln((150, 144), (150, 156), 4.0)
    f.ln((150, 168), (150, 238), 4.0)
    f.t(150, 44, "双缝", 15)
    f.t(100, 212, "d = 0.20 mm", 15)
    f.t(100, 236, "（间距夸大）", 15)
    for dy in (-68, -34, 0, 34, 68):
        f.ln((162, 150 + dy * 0.28), (324, 150 + dy), 1.6, op=0.55)
    f.ln((332, 56), (332, 244), 4.0)
    f.t(332, 40, "屏", 15)
    for y in (82, 116, 150, 184, 218):
        f.box(320, y - 5, 8, 10, op=0.35, sw=1.6)
    f.ln((338, 116), (378, 116), 1.6, dash="6 5")
    f.ln((338, 150), (378, 150), 1.6, dash="6 5")
    f.arr((368, 94), (368, 113), 1.8)
    f.arr((368, 172), (368, 153), 1.8)
    f.t(368, 86, "Δx", 15)
    f.t(348, 198, "2.4 mm", 15, anchor="start")
    f.dim_h(150, 332, 252, "l = 0.80 m", lab_dy=-10)
    caption(f, "波长 λ = ？ nm", y=286)
    return f.svg()


def fig_h165_q1():
    f = Fig("cnp_h165_q1")
    # 金属板，光子入射、光电子逸出（方向示意）
    f.box(238, 76, 26, 148, op=0.14)
    f.t(280, 104, "金属", 15, anchor="start")
    f.t(280, 128, "逸出功", 15, anchor="start")
    f.t(280, 152, "W₀ = 2.3 eV", 15, anchor="start")
    pts = [(66 + 150 * k / 40, 116 - 13 * math.sin(2 * math.pi * 3 * k / 40))
           for k in range(41)]
    f.path(pts, 2.4)
    f.arr((216, 116), (234, 116), 2.6)
    f.t(130, 84, "光子能量 4.1 eV", 15)
    f.ring(196, 188, 11, op=0.10)
    f.t(196, 194, "e", 15)
    f.arr((182, 196), (132, 222), 2.6)
    f.t(116, 196, "光电子", 15)
    caption(f, "最大初动能 Ek,max = ？", y=268)
    return f.svg()


def fig_h102_q2():
    f = Fig("cnp_h102_q2")
    f.ln((120, 54), (280, 54), 3.0)
    for x in range(132, 280, 24):
        f.ln((x, 54), (x - 9, 42), 1.8)
    px, py = 200, 54
    bx, by = 252, 196
    f.ln((px, py), (bx, by), 2.4)
    f.ln((px, py), (px, 210), 1.8, dash="7 6")
    f.ring(bx, by, 17, op=0.12)
    f.t(bx + 34, by + 6, "摆球", 15)
    f.arc(px, py, 128, -90, -70, sw=1.8, dash="6 5")
    # 停表
    f.ring(96, 196, 30, op=0.05)
    f.ln((96, 196), (96, 176), 2.2)
    f.ln((96, 196), (110, 204), 2.2)
    f.ln((88, 162), (104, 162), 2.6)
    f.t(96, 248, "停表", 15)
    f.t(242, 96, "30 次全振动", 15, anchor="start")
    f.t(242, 120, "总时间 54.0 s", 15, anchor="start")
    caption(f, "单摆周期 T = ？", y=282)
    return f.svg()


# ------------------------------------------------------------------ 高中热学
def fig_h153_q2():
    f = Fig("cnp_h153_q2")
    # 同一钢瓶两状态：容积不变，阳光晒热
    for x, tlab, plab in ((78, "27 ℃", "p₁ = 3.0×10⁵ Pa"),
                          (262, "57 ℃", "p₂ = ？")):
        f.box(x, 96, 76, 116, op=0.07)
        f.box(x + 26, 76, 24, 20, op=0.12)
        f.t(x + 38, 158, "气体", 15)
        f.t(x + 38, 62, tlab, 15)
        f.t(x + 38, 238, plab, 15)
    f.ring(382, 46, 13, op=0.10)
    for a in range(0, 360, 45):
        t = math.radians(a)
        f.ln((382 + 17 * math.cos(t), 46 - 17 * math.sin(t)),
             (382 + 23 * math.cos(t), 46 - 23 * math.sin(t)), 2.0)
    f.t(382, 86, "阳光", 15)
    f.arr((168, 150), (248, 150), 2.6)
    f.t(208, 128, "晒热", 15)
    f.t(210, 262, "钢瓶容积不变，T = t + 273 K", 15)
    caption(f, "晒热后压强 p₂ = ？", y=284)
    return f.svg()


def fig_h154_q2():
    f = Fig("cnp_h154_q2")
    f.t(210, 40, "一定质量理想气体两状态", 15)
    # 气体柱高按 V1:V2 = 3:2 示意
    piston_cyl(f, 66, 70, 92, 99, ["p₁=1.0×10⁵ Pa", "V₁=3.0 L，T₁=300 K"])
    piston_cyl(f, 262, 70, 92, 66, ["p₂=2.0×10⁵ Pa", "V₂=2.0 L，T₂=？"])
    f.arr((172, 136), (248, 136), 2.6)
    caption(f, "末状态温度 T₂ = ？", y=284)
    return f.svg()


def fig_h159_q3():
    f = Fig("cnp_h159_q3")
    # 气缸活塞下压（外界做功给定），热量向外放出（给定）
    x, w, y_top, y_bot = 150, 120, 84, 214
    f.ln((x, y_top), (x, y_bot), 2.6)
    f.ln((x + w, y_top), (x + w, y_bot), 2.6)
    f.ln((x, y_bot), (x + w, y_bot), 2.6)
    f.box(x + 3, 128, w - 6, 12, op=0.18)
    f.ln((x + w / 2, 128), (x + w / 2, 92), 2.6)
    f.arr((x + w / 2, 62), (x + w / 2, 88), 2.8)
    f.t(210, 48, "外界压缩做功", 15)
    f.t(210, 182, "气体", 16)
    for y in (150, 182):
        f.arr((x + w + 8, y), (x + w + 52, y), 2.4)
    f.t(356, 140, "放热", 15)
    f.t(210, 240, "做功 1.5×10³ J，放热 2.0×10³ J", 15)
    caption(f, "内能变化量 ΔU = ？", y=272)
    return f.svg()


# ------------------------------------------------------------------ 初中
def fig_003_q3():
    f = Fig("cnp_003_q3")
    ground(f, 40, 386, 214)
    # 云与闪电
    f.arc(104, 84, 34, 0, 180, sw=2.4)
    f.arc(140, 84, 28, 0, 180, sw=2.4)
    f.ln((70, 84), (168, 84), 2.4)
    f.path([(118, 88), (102, 124), (118, 124), (100, 162)], sw=2.8)
    f.t(118, 40, "打雷处", 15)
    for r in (52, 84):
        f.arc(118, 130, r, -38, 38, sw=1.9)
    person(f, 330, 118)
    f.t(330, 94, "人", 15)
    f.t(256, 96, "声速 340 m/s", 15)
    f.t(256, 120, "雷声晚到 3 s", 15)
    f.dim_h(118, 330, 252, "距离 s = ？", lab_dy=-8)
    caption(f, "打雷处离人 s = ？ m", y=282)
    return f.svg()


def fig_035_q3():
    f = Fig("cnp_035_q3")
    f.ring(210, 150, 24, op=0.10)
    f.t(210, 156, "球", 15)
    f.arr((210, 118), (210, 66), 2.8)
    f.t(248, 96, "上升", 15, anchor="start")
    # 阻力方向为考点：不画受力箭头，只给纯文字条件，由学生做受力分析
    f.t(210, 212, "重 2 N", 15)
    f.t(210, 238, "上升时空气阻力 0.5 N", 15)
    f.t(210, 44, "竖直上抛，上升中", 15)
    caption(f, "所受合力 F合 = ？", y=274)
    return f.svg()


def fig_045_q3():
    f = Fig("cnp_045_q3")
    ground(f, 44, 380, 228)
    # 桌面
    f.ln((238, 128), (376, 128), 3.0)
    f.ln((256, 128), (256, 228), 2.6)
    f.ln((358, 128), (358, 228), 2.6)
    f.t(307, 160, "桌面", 15)
    # 书包：地面处与桌面处（虚线为提升路径示意）
    f.box(92, 186, 52, 42, op=0.12)
    f.arc(118, 186, 16, 0, 180, sw=2.2)
    f.t(118, 160, "书包 20 N", 15)
    f.box(281, 86, 52, 42, op=0.12)
    f.arc(307, 86, 16, 0, 180, sw=2.2)
    f.path([(150, 196), (210, 140), (274, 104)], sw=2.0, dash="7 6")
    f.dim_v(398, 128, 228, "")
    f.t(386, 112, "1.5 m", 15)
    caption(f, "人对书包至少做功 W = ？", y=276)
    return f.svg()


def fig_053_q1():
    f = Fig("cnp_053_q1")
    # 烧杯水 + 温度计 + 加热（吸热给定）
    f.path([(128, 96), (140, 216), (280, 216), (292, 96)], sw=2.6)
    f.ln((136, 132), (284, 132), 2.2)
    for x in range(150, 280, 26):
        f.arc(x, 132, 10, 180, 360, sw=1.6)
    f.t(210, 182, "水 2 kg", 16)
    f.ln((252, 66), (252, 168), 2.6)
    f.ring(252, 180, 10, op=0.12)
    f.t(252, 52, "温度计", 15)
    for y in (238, 252):
        pts = [(150 + 120 * k / 24, y - 5 * math.sin(2 * math.pi * 3 * k / 24))
               for k in range(25)]
        f.path(pts, 2.0)
    f.t(330, 158, "温度升高", 15)
    f.t(330, 182, "10 ℃", 15)
    f.t(164, 72, "c水 = 4.2×10³", 15)
    f.t(164, 94, "J/(kg·℃)", 15)
    caption(f, "吸收的热量 Q = ？", y=284)
    return f.svg()


def fig_042_q4():
    f = Fig("cnp_042_q4")
    f.box(96, 58, 228, 168, op=0.05)
    f.ln((96, 84), (324, 84), 2.2)
    for x in range(112, 310, 26):
        f.arc(x, 84, 10, 180, 360, sw=1.6)
    f.t(210, 76, "水", 15)
    f.box(148, 128, 68, 56, op=0.16)
    f.t(182, 162, "物体", 15)
    f.t(182, 202, "浸没", 15)
    f.arr((242, 168), (242, 112), 2.8)
    f.t(248, 144, "F浮 = 5 N", 15, anchor="start")
    f.t(210, 252, "g 取 10 N/kg", 15)
    caption(f, "物体体积 V = ？", y=282)
    return f.svg()


FIGURES = {
    "cnp_h008_q1": fig_h008_q1,
    "cnp_h050_q4": fig_h050_q4,
    "cnp_h093_q4": fig_h093_q4,
    "cnp_h097_q2": fig_h097_q2,
    "cnp_h042_q3": fig_h042_q3,
    "cnp_h082_q4": fig_h082_q4,
    "cnp_h054_q1": fig_h054_q1,
    "cnp_h056_q3": fig_h056_q3,
    "cnp_h067_q1": fig_h067_q1,
    "cnp_h074_q2": fig_h074_q2,
    "cnp_h081_q2": fig_h081_q2,
    "cnp_h086_q1": fig_h086_q1,
    "cnp_h126_q1": fig_h126_q1,
    "cnp_h135_q1": fig_h135_q1,
    "cnp_h114_q2": fig_h114_q2,
    "cnp_h165_q1": fig_h165_q1,
    "cnp_h102_q2": fig_h102_q2,
    "cnp_h153_q2": fig_h153_q2,
    "cnp_h154_q2": fig_h154_q2,
    "cnp_h159_q3": fig_h159_q3,
    "cnp_003_q3": fig_003_q3,
    "cnp_035_q3": fig_035_q3,
    "cnp_045_q3": fig_045_q3,
    "cnp_053_q1": fig_053_q1,
    "cnp_042_q4": fig_042_q4,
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
    if set(ANSWER_TOKENS) != set(META):
        errs.append("ANSWER_TOKENS 与 META 的 id 不一致")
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
            if not mid.startswith("b9c_"):
                errs.append("%s marker 前缀不对：%s" % (qid, mid))
            if mid in seen_markers:
                errs.append("marker 重复：%s（%s / %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            if ref not in mids:
                errs.append("%s marker 引用无定义：%s" % (qid, ref))
        texts = re.findall(r">([^<]+)</text>", svg)
        if not any("？" in t for t in texts):
            errs.append("%s 缺待求「？」" % qid)
        for tok in ANSWER_TOKENS.get(qid, []):
            for t in texts:
                if tok in t:
                    errs.append("%s 答案泄漏：禁词 %r 出现在文字 %r" % (qid, tok, t))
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
           "<title>补图批次9 组C 物理25题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次9 组C 物理25题预览</h1>"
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
