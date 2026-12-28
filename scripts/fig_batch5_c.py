#!/usr/bin/env python3
"""P1 补图批次5 组C：物理25题原创内联 SVG 生成器（自包含，无外部依赖）。

选图：电路/电磁场/光路/力学受力构型/波动/热学装置类，题干给具体数值或构型者；
避开概念判别题（图即答案）与纯公式代入无构型题。
红线：只画题干给定量与给定状态，待求量只留「？」或不标；
不写答案数值/结论词/答案方向（如充放电电流方向、偏转轨迹、落点 N 位置均不画）。
电路符号：电源长线正极/短粗线负极、电阻矩形框、电表圆圈字母、开关状态与题干一致；
磁场方向、电流方向、光路箭头方向按题干。只用 currentColor，字号 16-18。
marker id 以 b5c_ 为前缀且全批唯一。

用法：
  python3 fig_batch5_c.py              干跑：打印清单并校验（SVG 合法 XML、viewBox、
                                       无外链、无 script/image/foreignObject/use、
                                       marker 前缀与唯一、文字估算不越界）
  python3 fig_batch5_c.py --preview 路径  生成预览 HTML（id+题干+答案+SVG）
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

# 题干/答案抄自 candidates.json（仅供预览核对，不进 SVG）
META = {
    "cnp_007_q3": ("向海底发出超声波，经 4 s 收到回波。海水中声速取 1500 m/s，海水深多少 m？（只填数值）", "3000"),
    "cnp_030_q4": ("两个人同时用 5 N 的力向两端拉一个弹簧测力计，测力计的示数是多少？", "A（5 N）"),
    "cnp_052_q2": ("用滑轮组提升重物，有用功是 600 J，总功是 800 J，机械效率是多少？", "C（75%）"),
    "cnp_h034_q2": ("质量为 0.5 kg 的小球在水平面内做匀速圆周运动，线速度为 4 m/s，半径为 0.8 m，所需向心力大小是多少 N？（只填数值）", "10"),
    "cnp_h048_q1": ("一根轻弹簧的原长为 10 cm，分别被拉长到 12 cm 和被压缩到 8 cm（都在弹性限度内），这两种状态下弹簧的弹性势能的关系是什么？", "C（相等）"),
    "cnp_h055_q3": ("真空中电荷量为 4×10⁻⁹ C 的点电荷 Q 产生电场，距它 0.3 m 处的电场强度大小是多少 N/C？（k = 9×10⁹ N·m²/C²，只填数值）", "400"),
    "cnp_h062_q3": ("匀强电场中 A、B 两点间的距离为 10 cm，连线与电场线方向的夹角为 60°，电场强度 E = 200 V/m，则 A、B 两点间的电势差大小是多少 V？（只填数值）", "10"),
    "cnp_h063_q4": ("平行板电容器的电容 C = 0.5 μF，一直与电压 U = 20 V 的电源相连。在两极板间插入电介质后，电容变为原来的 3 倍。电容器所带电荷量增加了多少 μC？（只填数值）", "20"),
    "cnp_h064_q2": ("实验中先让电容器充电，再通过同一个电阻放电。电阻 R 中的电流方向，在充电和放电时分别是怎样的？", "B（方向相反）"),
    "cnp_h066_q2": ("不计重力的带电粒子以 v₀ = 2×10⁶ m/s 垂直电场方向射入长 L = 0.1 m 的匀强电场，在电场中的加速度大小为 4×10¹² m/s²。粒子射出电场时沿电场方向偏移了多少 mm？（只填数值）", "5"),
    "cnp_h072_q1": ("6 Ω 和 3 Ω 的两个电阻并联，总电阻是多少 Ω？（只填数值）", "2"),
    "cnp_h073_q1": ("满偏电流 I_g = 1 mA、内阻 R_g = 100 Ω 的表头，要改装成量程为 3 V 的电压表，需要串联的分压电阻是多少 Ω？（只填数值）", "2900"),
    "cnp_h076_q3": ("一台电动机接在 220 V 电压下，通过的电流为 5 A，线圈电阻为 2 Ω。它输出的机械功率是多少 W？（只填数值）", "1050"),
    "cnp_h080_q4": ("电源 E = 12 V，r = 2 Ω，定值电阻 R₀ = 3 Ω 与阻值范围 0 ~ 10 Ω 的滑动变阻器 R 串联接在电源两端。调节 R，滑动变阻器消耗的最大功率是多少 W？（只填数值）", "7.2"),
    "cnp_h086_q3": ("匀强磁场的磁感应强度为 0.4 T，面积为 0.5 m² 的线圈平面与磁场方向的夹角为 30°，穿过线圈的磁通量是多少 Wb？（sin30° = 0.5，只填数值）", "0.1"),
    "cnp_h087_q3": ("线圈 A 与电源、开关、滑动变阻器串联，线圈 B 与灵敏电流计组成闭合回路，A 放在 B 内。下列哪种情况电流计指针不偏转？", "C（开关闭合后滑片不动）"),
    "cnp_h091_q4": ("质量为 1 kg 的物体沿倾角为 30° 的光滑固定斜面由静止下滑 2 s。g 取 10 m/s²，sin30° = 0.5，cos30° ≈ 0.87。这段时间内物体所受合外力的冲量大小为多少？", "A（10 N·s）"),
    "cnp_h094_q4": ("平抛法验证动量守恒：m1 = 30 g，m2 = 10 g，OP = 25.0 cm，OM = 15.0 cm。若动量守恒，被碰小球的水平射程 ON 应为多少 cm？（只填数值）", "30"),
    "cnp_h095_q3": ("光滑水平面上，滑块 A 以速度 v 向右运动，与静止的滑块 B 发生相互作用，B 的左侧装有轻弹簧，A 压缩弹簧。弹簧被压缩得最短时，下列说法正确的是哪一个？", "D（A、B 速度相同，弹性势能最大）"),
    "cnp_h103_q4": ("火车车厢（连同弹簧）的固有频率为 2.0 Hz，每根钢轨长 12.5 m，车轮每经过一个接缝就受到一次冲击。火车以多大速度行驶时车厢振动最剧烈？（只填数值，单位 m/s）", "25"),
    "cnp_h108_q3": ("两个同相波源 S₁、S₂ 相距 10 m，发出的波波长均为 4 m。在 S₁S₂ 连线上两波源之间（不含波源位置），振动加强的点共有多少个？（只填数值）", "5"),
    "cnp_h112_q2": ("光从折射率为 2 的介质射向空气，发生全反射的临界角是多少？", "A（30°）"),
    "cnp_h113_q3": ("双缝干涉实验中，双缝间距 d = 0.30 mm，双缝到屏的距离 l = 1.5 m，所用单色光波长为 600 nm。屏上相邻两条亮条纹中心间距为多少 mm？（只填数值）", "3"),
    "cnp_h118_q1": ("一段长 0.6 m 的直导线通有 4 A 的电流，放在磁感应强度为 0.5 T 的匀强磁场中，导线与磁场方向夹角为 30°。导线受到的安培力大小是多少 N？（sin30° = 0.5，只填数值）", "0.6"),
    "cnp_h151_q4": ("某次实验中封闭气体体积为 20 mL 时，压强传感器示数为 1.0×10⁵ Pa。缓慢推动活塞使体积变为 16 mL，不计连接管内气体，温度不变，此时压强应为多少 Pa？（只填数值）", "125000"),
}


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    """极简 SVG 画布：currentColor、marker 带 b5c_<qid>_ 前缀。"""

    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b5c_%s_%d" % (self.qid, self._mk)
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
        """角度以度计、数学方向（y 向上为正）画弧。"""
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

    def dim_v(self, x, y0, y1, label, lab_dx=10, anchor="start"):
        self.ln((x - 6, y0), (x + 6, y0), 1.8)
        self.ln((x - 6, y1), (x + 6, y1), 1.8)
        self.arr((x, y0 + 4), (x, y1 - 4), 1.8)
        self.arr((x, y1 - 4), (x, y0 + 4), 1.8)
        if label:
            self.t(x + lab_dx, (y0 + y1) / 2 + 6, label, 16, anchor)

    def svg(self):
        defs = "<defs>%s</defs>" % "".join(self.defs) if self.defs else ""
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
                'role="img">%s%s</svg>'
                % (self.w, self.h, defs, "".join(self.parts)))


# ------------------------------------------------------------------ 小部件
def battery_v(f, x, y, label=None, lx=None):
    """竖直导线上的电源：长线正极在上、短粗线负极在下，中心 (x,y)。"""
    f.ln((x - 20, y - 7), (x + 20, y - 7), 2.6)
    f.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>'
          % (_fmt(x - 10), _fmt(y + 7), _fmt(x + 10), _fmt(y + 7)))
    if label:
        f.t(lx if lx is not None else x - 28, y + 6, label, 16, "end")


def battery_h(f, x, y, label=None, ly=None):
    """水平导线上的电源：长线正极在左、短粗线负极在右，中心 (x,y)。"""
    f.ln((x - 7, y - 20), (x - 7, y + 20), 2.6)
    f.raw('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>'
          % (_fmt(x + 7), _fmt(y - 10), _fmt(x + 7), _fmt(y + 10)))
    if label:
        f.t(x, ly if ly is not None else y - 30, label)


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


def spring_h(f, x0, x1, y, amp=11, coils=9):
    pts = [(x0, y)]
    n = coils * 2
    for i in range(1, n):
        pts.append((x0 + (x1 - x0) * i / n, y + (amp if i % 2 else -amp)))
    pts.append((x1, y))
    f.path(pts, 2.4)


def ground(f, x0, x1, y):
    f.ln((x0, y), (x1, y), 2.6)
    x = x0 + 8
    while x < x1 - 4:
        f.ln((x, y), (x - 8, y + 10), 1.8)
        x += 22


def caption(f, s, y=282):
    f.t(f.w / 2, y, s, 16)


# ------------------------------------------------------------------ 力学/声/热
def fig_007_q3():
    f = Fig("cnp_007_q3")
    for i, yy in enumerate((78, 88)):
        pts = [(30 + 12 * k, yy + (4 if k % 2 else -4)) for k in range(31)]
        f.path(pts, 1.8)
    f.t(48, 62, "海面")
    # 船
    f.path([(168, 66), (252, 66), (236, 88), (184, 88)], 2.4, fill_op=0.10, close=True)
    f.box(196, 44, 34, 22, op=0.10)
    ground(f, 30, 390, 252)
    f.t(52, 276, "海底")
    f.arr((196, 96), (196, 238), 2.2, dash="7 5")
    f.arr((228, 238), (228, 96), 2.2, dash="7 5")
    f.t(158, 172, "发出", 16, "end")
    f.t(266, 172, "回波", 16, "start")
    f.dim_v(352, 84, 252, "h = ？", lab_dx=12)
    caption(f, "往返 t = 4 s，声速 1500 m/s")
    return f.svg()


def fig_030_q4():
    f = Fig("cnp_030_q4")
    y = 150
    f.box(158, y - 26, 104, 52, op=0.08)
    f.ring(210, y, 19, op=0.05)
    f.t(210, y + 7, "？", 18)
    f.ln((158, y), (128, y))
    f.ln((262, y), (292, y))
    f.ring(118, y, 9)
    f.ring(302, y, 9)
    f.arr((108, y), (44, y), 2.8)
    f.arr((312, y), (376, y), 2.8)
    f.t(76, y - 24, "5 N")
    f.t(344, y - 24, "5 N")
    f.t(76, y + 48, "一个人拉")
    f.t(344, y + 48, "一个人拉")
    f.t(210, y - 48, "弹簧测力计")
    caption(f, "两端同时各用 5 N 拉，示数 = ？")
    return f.svg()


def fig_052_q2():
    f = Fig("cnp_052_q2")
    ground(f, 60, 320, 44)
    # 定滑轮（196,82)、动滑轮（150,182)，半径均为 22
    f.ln((196, 44), (196, 60))
    f.ring(196, 82, 22, op=0.06)
    f.dot(196, 82, 3.5)
    f.t(228, 76, "定滑轮", 16, "start")
    f.ring(150, 182, 22, op=0.06)
    f.dot(150, 182, 3.5)
    f.t(184, 188, "动滑轮", 16, "start")
    # 连续绕绳：固定端挂天花板→下绕动滑轮→上跨定滑轮→自由端引出
    f.dot(128, 44, 3.5)
    f.ln((128, 44), (128, 182))          # 固定端垂到动滑轮左切点
    f.arc(150, 182, 22, 180, 360, sw=2.4)  # 绕过动滑轮下方
    f.ln((172, 182), (174, 82))          # 动滑轮右切点上行至定滑轮左切点
    f.arc(196, 82, 22, 0, 180, sw=2.4)   # 跨过定滑轮上方
    f.arr((218, 82), (292, 138), 2.4)    # 自由端拉力方向
    f.t(300, 148, "拉绳", 16, "start")
    f.ln((150, 204), (150, 222))
    f.box(116, 222, 68, 40, op=0.14)
    f.t(150, 248, "重物")
    f.t(316, 210, "W有 = 600 J")
    f.t(316, 240, "W总 = 800 J")
    caption(f, "机械效率 η = ？")
    return f.svg()


def fig_h034_q2():
    f = Fig("cnp_h034_q2")
    cx, cy, r = 176, 152, 96
    f.ring(cx, cy, r, 2.0, dash="7 6")
    bx, by = cx + r * 0.64, cy - r * 0.77     # 右上点
    f.ln((cx, cy), (bx, by), 2.0)
    f.dot(cx, cy, 4)
    f.t(cx - 16, cy + 22, "O")
    f.ring(bx, by, 13, op=0.16)
    f.t(300, 66, "m = 0.5 kg", 16, "start")
    # 切线方向（逆时针运动时速度指向左上）
    tx, ty = -0.77, -0.64
    f.arr((bx, by), (bx + 74 * tx, by + 74 * ty), 2.6)
    f.t(124, 44, "v = 4 m/s")
    f.t(194, 118, "r = 0.8 m", 16, "end")
    caption(f, "水平面内匀速圆周运动，F向 = ？")
    return f.svg()


def fig_h048_q1():
    f = Fig("cnp_h048_q1")
    rows = [(56, 250, "原长", "10 cm"), (128, 286, "拉长到", "12 cm"),
            (200, 214, "压缩到", "8 cm")]
    for y, x1, name, length in rows:
        f.ln((70, y - 26), (70, y + 26), 3.0)
        for yy in range(y - 20, y + 24, 12):
            f.ln((70, yy), (58, yy + 8), 1.8)
        spring_h(f, 70, x1, y)
        f.ln((x1, y - 24), (x1, y + 24), 2.6)
        f.t(x1 + 14, y + 6, name, 16, "start")
        f.dim_h(70, x1, y + 36, length, lab_dy=-8)
    caption(f, "拉长与压缩两种状态，弹性势能关系 = ？")
    return f.svg()


def fig_h091_q4():
    f = Fig("cnp_h091_q4")
    # 斜面：倾角30°，底边 300，高 173
    ax, ay = 56, 244
    bx, by = 356, 244
    cx, cy = 356, 71
    f.path([(ax, ay), (bx, by), (cx, cy)], 2.6, fill_op=0.07, close=True)
    ground(f, 40, 392, 244)
    f.arc(ax, ay, 62, 0, 30)
    f.t(140, 232, "30°")
    # 物块（沿斜面取向的方块中心在斜面上）
    mx, my = 216, 152
    dx, dy = 0.866, -0.5
    nx, ny = 0.5, 0.866
    s, hgt = 26, 34
    pts = [(mx - s * dx, my - s * dy),
           (mx + s * dx, my + s * dy),
           (mx + s * dx - hgt * nx, my + s * dy - hgt * ny),
           (mx - s * dx - hgt * nx, my - s * dy - hgt * ny)]
    f.path(pts, 2.4, fill_op=0.14, close=True)
    f.t(258, 100, "m = 1 kg")
    f.arr((mx - 44 * dx, my - 44 * dy), (mx - 92 * dx, my - 92 * dy), 2.6)
    f.t(96, 168, "由静止下滑")
    f.t(96, 196, "光滑斜面")
    caption(f, "下滑 t = 2 s，合外力冲量 = ？")
    return f.svg()


def fig_h094_q4():
    f = Fig("cnp_h094_q4", h=340)
    f.box(36, 84, 84, 14, op=0.12)            # 桌面/斜槽末端
    f.t(36, 42, "斜槽末端", 16, "start")      # 左上，避开入射球
    f.ring(96, 72, 11, op=0.16)               # 入射球
    f.ring(122, 72, 9, op=0.16)               # 被碰球
    f.t(70, 122, "m₁=30 g")
    f.t(348, 104, "m₂=10 g")                  # 右侧空白
    f.t(348, 140, "被碰球落点 N")
    f.t(348, 168, "ON = ？")
    ground(f, 36, 396, 240)
    ox = 122
    f.ln((ox, 98), (ox, 240), 1.8, dash="6 6")
    f.t(ox - 14, 232, "O", 16, "end")
    mx, px = ox + 90, ox + 150                # 15cm:25cm 按比例
    for x, name in ((mx, "M"), (px, "P")):
        f.ln((x, 230), (x, 240), 2.4)
        f.t(x + 12, 232, name, 16, "start")
    f.curve((122, 84), (196, 92), (mx, 236), 2.0, dash="7 5")
    f.curve((122, 84), (224, 96), (px, 236), 2.0, dash="7 5")
    # OM/OP 尺寸标注放地面下方错层，避开平抛虚线与铅垂线
    f.dim_h(ox, mx, 276, "OM=15.0 cm", lab_dy=-8)
    f.dim_h(ox, px, 304, "OP=25.0 cm", lab_dy=-8)
    caption(f, "平抛法验证动量守恒（N 位置未画）", y=326)
    return f.svg()


def fig_h095_q3():
    f = Fig("cnp_h095_q3")
    ground(f, 36, 396, 222)
    f.box(84, 156, 66, 66, op=0.12)
    f.t(117, 194, "A", 18)
    f.arr((70, 132), (150, 132), 2.8)
    f.t(110, 112, "v 向右")
    spring_h(f, 150, 252, 189, amp=13, coils=7)
    f.t(201, 152, "轻弹簧")
    f.box(252, 156, 66, 66, op=0.12)
    f.t(285, 194, "B", 18)
    f.t(285, 112, "原来静止")
    f.t(360, 189, "？", 20)
    caption(f, "光滑水平面，弹簧压缩最短时 = ？")
    return f.svg()


def fig_h103_q4():
    f = Fig("cnp_h103_q4")
    f.box(96, 62, 228, 74, op=0.08)           # 车厢
    for x in (140, 180, 220, 260):
        f.box(x, 78, 28, 34, op=0.10)
    f.arr((120, 40), (210, 40), 2.6)
    f.t(262, 46, "v = ？", 16, "start")
    for wx in (140, 280):                     # 弹簧+车轮
        pts = [(wx, 136), (wx - 8, 146), (wx + 8, 156), (wx - 8, 166), (wx, 176)]
        f.path(pts, 2.2)
        f.ring(wx, 192, 16, op=0.08)
        f.dot(wx, 192, 3.5)
    f.ln((36, 208), (396, 208), 3.0)          # 钢轨
    for jx in (76, 216, 356):                 # 接缝
        f.ln((jx, 196), (jx, 220), 2.6)
    f.t(76, 188, "接缝")
    f.dim_h(76, 216, 242, "每根钢轨长 12.5 m", lab_dy=-8)
    caption(f, "车厢固有频率 2.0 Hz，振动最剧烈时 v = ？")
    return f.svg()


def fig_h151_q4():
    f = Fig("cnp_h151_q4")
    f.box(70, 96, 210, 76, op=0.05)           # 注射器筒
    f.box(82, 108, 118, 52, op=0.16)          # 封闭气体
    f.t(141, 140, "封闭气体")
    f.box(200, 102, 18, 64, op=0.22)          # 活塞
    f.ln((218, 134), (286, 134), 3.0)
    f.ln((286, 108), (286, 160), 3.0)
    f.arr((330, 134), (296, 134), 2.8)
    f.t(344, 110, "缓慢推动")
    f.ln((70, 134), (44, 134))
    f.ln((44, 134), (44, 196))
    f.box(44, 196, 150, 44, op=0.08)          # 压强传感器
    f.t(119, 224, "压强传感器")
    f.t(316, 214, "p₁ = 1.0×10⁵ Pa")
    f.t(316, 244, "p₂ = ？")
    caption(f, "温度不变，V：20 mL → 16 mL")
    return f.svg()


# ------------------------------------------------------------------ 电路
def fig_h063_q4():
    f = Fig("cnp_h063_q4")
    # 左侧电源支路
    f.ln((84, 84), (150, 84))
    f.ln((84, 216), (150, 216))
    f.ln((84, 84), (84, 143))
    f.ln((84, 157), (84, 216))
    battery_v(f, 84, 150)
    f.t(84, 252, "U = 20 V")
    # 极板
    f.ln((150, 84), (300, 84), 4.0)
    f.ln((150, 216), (300, 216), 4.0)
    f.t(196, 62, "平行板电容器")
    # 电介质从右侧插入
    f.box(222, 104, 118, 92, op=0.16)
    for x in range(238, 336, 18):
        f.ln((x, 196), (x + 12, 104), 1.4)
    f.arr((372, 150), (348, 150), 2.6)
    f.t(326, 62, "插入电介质")
    f.t(316, 240, "C = 0.5 μF")
    caption(f, "一直与电源相连，插入后 C 变为 3 倍，ΔQ = ？")
    return f.svg()


def _cap_loop(f, ox, with_battery, title):
    """单回路：上边电阻 R，右边电容器，下边（可选电源）。ox 为左边界。"""
    L, R, T, B = ox, ox + 150, 84, 216
    f.ln((L, T), (L + 34, T))
    resistor_h(f, L + 34, T, 82, "R", lab_dy=36)
    f.ln((L + 116, T), (R, T))
    f.ln((R, T), (R, 138))
    f.ln((R - 24, 142), (R + 24, 142), 3.6)    # 电容器上极板
    f.ln((R - 24, 158), (R + 24, 158), 3.6)    # 下极板
    f.ln((R, 162), (R, B))
    f.ln((L, T), (L, B))
    if with_battery:
        f.ln((R, B), (L + 82, B))
        f.ln((L + 68, B), (L, B))
        battery_h(f, L + 75, B)
        f.t(L + 75, B + 38, "电源")
    else:
        f.ln((R, B), (L, B))
    f.t(L + 75, 44, title, 17)
    f.t(R - 34, 156, "C", 16, "end")


def fig_h064_q2():
    f = Fig("cnp_h064_q2")
    _cap_loop(f, 36, True, "① 充电")
    _cap_loop(f, 226, False, "② 通过 R 放电")
    caption(f, "电阻 R 中电流方向：充电时 ？ 放电时 ？")
    return f.svg()


def fig_h072_q1():
    f = Fig("cnp_h072_q1")
    L, T, B = 84, 76, 224
    f.ln((L, T), (348, T))
    f.ln((L, B), (348, B))
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150, "电源")
    for x, lab in ((208, "6 Ω"), (324, "3 Ω")):
        f.dot(x, T, 4)
        f.dot(x, B, 4)
        resistor_v(f, x, T, B - T, lab, lab_dx=40)
    caption(f, "两电阻并联，总电阻 R = ？")
    return f.svg()


def fig_h073_q1():
    f = Fig("cnp_h073_q1")
    y = 138
    f.dot(52, y, 5)
    f.dot(368, y, 5)
    f.ln((52, y), (116, y))
    meter(f, 140, y, "G", 24)
    f.ln((164, y), (196, y))
    resistor_h(f, 196, y, 110, "分压电阻 R = ？", lab_dy=-24)
    f.ln((306, y), (368, y))
    f.t(140, y - 48, "表头")
    f.t(140, y + 58, "Ig = 1 mA")
    f.t(140, y + 84, "Rg = 100 Ω")
    f.dim_h(52, 368, 238, "改装成量程 3 V 的电压表", lab_dy=28)
    return f.svg()


def fig_h076_q3():
    f = Fig("cnp_h076_q3")
    L, R, T, B = 84, 300, 76, 224
    f.ln((L, T), (R, T))
    f.ln((L, B), (R, B))
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(L, 256, "U = 220 V")
    f.ln((R, T), (R, 124))
    f.ln((R, 176), (R, B))
    meter(f, R, 150, "M", 26)
    f.t(336, 144, "电动机", 16, "start")
    f.t(336, 172, "线圈电阻", 16, "start")
    f.t(336, 198, "2 Ω", 16, "start")
    f.arr((170, T), (226, T), 2.6)            # 电流方向（自正极流出）
    f.t(198, T - 18, "I = 5 A")
    caption(f, "电动机输出的机械功率 P = ？")
    return f.svg()


def fig_h080_q4():
    f = Fig("cnp_h080_q4")
    L, R, T, B = 92, 300, 76, 224
    f.ln((L, T), (140, T))
    resistor_h(f, 140, T, 92, "R₀ = 3 Ω", lab_dy=-18)
    f.ln((232, T), (R, T))
    f.ln((L, B), (344, B))                    # 底线延至滑片引线
    f.ln((L, T), (L, 143))
    f.ln((L, 157), (L, B))
    battery_v(f, L, 150)
    f.t(L, 256, "E = 12 V，r = 2 Ω")
    # 右侧滑动变阻器标准接法：上端接固定端，下导线接滑片箭头入电阻侧边，
    # 下固定端悬空（短 stub 不接底线）
    f.ln((R, T), (R, 104))
    f.box(R - 11, 104, 22, 92, op=0.12)
    f.ln((R, 196), (R, 210))                  # 下固定端悬空
    f.ln((344, B), (344, 162))
    f.arr((344, 162), (R + 13, 162), 2.4)     # 滑片箭头触电阻右侧边
    f.t(276, 112, "R", 16, "end")
    f.t(276, 140, "0~10 Ω", 16, "end")
    f.t(276, 168, "滑动", 16, "end")
    f.t(276, 194, "变阻器", 16, "end")
    caption(f, "调节 R，R 消耗的最大功率 = ？")
    return f.svg()


def fig_h087_q3():
    f = Fig("cnp_h087_q3")
    # 外线圈 B（r=36，中心 x=228..312）与内线圈 A（r=21，x=240..303)，同心 cy=88
    for i in range(5):
        f.ring(228 + i * 21, 88, 36, 2.0)
    for i in range(4):
        f.ring(240 + i * 21, 88, 21, 2.4)
    f.t(216, 152, "线圈 B", 16, "end")
    f.t(356, 64, "线圈 A", 16, "start")
    # B 回路：右端（348,88）直下接 G 顶，左端（228,124）下行接 G 左，两端分开
    f.ln((348, 88), (348, 174))
    f.ln((228, 124), (228, 196))
    f.ln((228, 196), (254, 196))
    f.arc(261, 196, 7, 0, 180, sw=2.4)        # 跨线小桥：与 A 引线不相连
    f.ln((268, 196), (326, 196))
    meter(f, 348, 196, "G", 22)
    f.t(348, 240, "灵敏电流计")
    # A 回路：左端接变阻器右固定端；滑片经顶部导线→开关 S→电源→A 下引线
    f.ln((156, 88), (219, 88))
    f.box(100, 76, 56, 24, op=0.12)
    f.ln((88, 88), (100, 88))                 # 左固定端悬空
    f.arr((128, 58), (128, 74), 2.2)          # 滑片箭头触电阻顶边
    f.t(128, 44, "滑动变阻器")
    f.ln((64, 58), (128, 58))
    f.ln((64, 58), (64, 104))
    f.dot(64, 104, 4)
    f.dot(64, 136, 4)
    f.ln((64, 136), (92, 110), 2.6)           # 开关断开（刀片抬起）
    f.t(44, 124, "S")
    f.ln((64, 136), (64, 232))
    f.ln((64, 232), (143, 232))
    battery_h(f, 150, 232)
    f.ln((157, 232), (261, 232))
    f.ln((261, 109), (261, 232))              # A 下引线（与 B 横线跨线不连）
    f.t(104, 262, "电源")
    caption(f, "A 在 B 内，电流计指针何时不偏转 = ？", y=288)
    return f.svg()


# ------------------------------------------------------------------ 电磁场
def fig_h055_q3():
    f = Fig("cnp_h055_q3")
    qx, qy = 112, 148
    for r in (52, 84):
        f.ring(qx, qy, r, 1.6, dash="5 7")
    f.ring(qx, qy, 20, op=0.14)
    f.t(qx, qy + 7, "+Q", 17)
    px = 322
    f.dot(px, qy, 5)
    f.t(px, qy - 24, "P 点")
    f.t(px, qy + 40, "E = ？")
    f.dim_h(qx, px, 238, "0.3 m", lab_dy=-10)
    f.t(qx, 52, "Q = 4×10⁻⁹ C")
    caption(f, "真空中点电荷的电场")
    return f.svg()


def fig_h062_q3():
    f = Fig("cnp_h062_q3")
    for y in (72, 132, 192, 252):
        f.arr((52, y), (150, y), 2.2)
        f.arr((270, y), (368, y), 2.2)
    f.t(210, 44, "匀强电场 E = 200 V/m")
    ax, ay = 150, 238
    bx, by = 240, 82                          # AB 与电场线夹角 60°
    f.ln((ax, ay), (bx, by), 2.6)
    f.dot(ax, ay, 5)
    f.dot(bx, by, 5)
    f.t(ax - 22, ay - 8, "A", 16, "end")
    f.t(bx + 22, by - 6, "B")
    f.ln((ax, ay), (ax + 84, ay), 1.8, dash="6 5")
    f.arc(ax, ay, 54, 0, 60)
    f.t(ax + 66, ay - 26, "60°")
    f.t(150, 108, "AB = 10 cm", 16, "end")
    caption(f, "A、B 两点间电势差 U = ？", y=290)
    return f.svg()


def fig_h066_q2():
    f = Fig("cnp_h066_q2")
    x0, x1 = 156, 336
    f.ln((x0, 82), (x1, 82), 4.2)             # 上极板（极性题干未给，不标）
    f.ln((x0, 218), (x1, 218), 4.2)           # 下极板
    f.t(246, 60, "匀强电场（极板长 L）")
    f.ln((x0, 150), (386, 150), 1.8, dash="7 6")   # 入射方向延长线，非轨迹
    f.ring(92, 150, 10, op=0.18)
    f.t(92, 122, "带电粒子")
    f.arr((104, 150), (150, 150), 2.8)
    f.t(92, 188, "v₀ = 2×10⁶ m/s")
    f.dim_h(x0, x1, 244, "L = 0.1 m", lab_dy=-8)
    f.t(376, 96, "电场", 16, "start")
    f.t(376, 122, "方向", 16, "start")
    f.ln((366, 92), (366, 208), 1.8)          # 电场方向轴（不标指向）
    f.ln((358, 92), (374, 92), 1.8)
    f.ln((358, 208), (374, 208), 1.8)
    caption(f, "加速度 4×10¹² m/s²，射出时偏移量 y = ？")
    return f.svg()


def fig_h086_q3():
    f = Fig("cnp_h086_q3")
    for y in (66, 116, 166, 216):
        f.arr((40, y), (118, y), 2.2)
        f.arr((302, y), (380, y), 2.2)
    f.t(210, 34, "匀强磁场 B = 0.4 T")
    # 线圈平面与 B 夹角 30°（透视矩形）
    corners = [(154, 223), (302, 137), (267, 77), (119, 163)]
    f.path(corners, 2.6, fill_op=0.10, close=True)
    f.t(210, 62, "线圈 S = 0.5 m²")
    f.ln((119, 163), (267, 77), 1.6, dash="6 5")
    f.arc(154, 223, 58, 0, 30)
    f.ln((154, 223), (226, 223), 1.8, dash="6 5")
    f.t(232, 214, "30°", 16, "start")
    caption(f, "穿过线圈的磁通量 Φ = ？")
    return f.svg()


def fig_h118_q1():
    f = Fig("cnp_h118_q1")
    for y in (70, 124, 178, 232):
        f.arr((40, y), (128, y), 2.2)
        f.arr((292, y), (380, y), 2.2)
    f.t(210, 42, "匀强磁场 B = 0.5 T")
    ax, ay = 128, 208
    bx, by = 292, 113                         # 导线与 B 夹角 30°
    f.ln((ax, ay), (bx, by), 3.4)
    f.arr((196, 169), (240, 144), 2.8)        # 电流方向沿导线
    f.t(248, 106, "I = 4 A", 16, "start")
    f.ln((ax, ay), (ax + 96, ay), 1.8, dash="6 5")
    f.arc(ax, ay, 64, 0, 30)
    f.t(ax + 76, ay - 24, "30°")
    f.t(146, 164, "导线长 0.6 m", 16, "end")
    caption(f, "导线所受安培力 F = ？")
    return f.svg()


# ------------------------------------------------------------------ 波动/光学
def fig_h108_q3():
    f = Fig("cnp_h108_q3")
    s1, s2, y = 96, 324, 146
    for cx in (s1, s2):
        for r in (28, 56, 84):
            f.ring(cx, y, r, 1.6, dash="5 7")
        f.dot(cx, y, 6)
    f.t(s1, 40, "S₁")
    f.t(s2, 40, "S₂")
    f.ln((s1, y), (s2, y), 1.8, dash="7 6")
    f.dim_h(s1, s2, 252, "相距 10 m", lab_dy=-8)
    f.t(210, 32, "两同相波源，λ = 4 m")
    caption(f, "连线上振动加强的点有几个 = ？")
    return f.svg()


def fig_h112_q2():
    f = Fig("cnp_h112_q2")
    f.box(44, 150, 332, 104, op=0.10)         # 介质
    f.ln((44, 150), (376, 150), 3.0)          # 界面
    f.t(84, 92, "空气")
    f.t(84, 178, "介质 n = 2")
    ox, oy = 224, 150
    f.ln((ox, 62), (ox, 244), 1.8, dash="7 6")   # 法线
    f.t(ox + 12, 74, "法线", 16, "start")
    f.arr((132, 238), (ox - 6, oy + 6), 2.8)     # 入射光线（临界角待求）
    f.t(124, 232, "入射光线", 16, "end")
    f.arc(ox, oy, 52, 224, 270)
    f.t(198, 222, "临界角")
    f.t(198, 246, "= ？")
    caption(f, "光从介质射向空气（折射光线未画）")
    return f.svg()


def fig_h113_q3():
    f = Fig("cnp_h113_q3")
    f.ring(58, 150, 12, op=0.14)
    f.t(58, 116, "单色光")
    f.t(58, 192, "λ=600 nm")
    f.arr((72, 150), (132, 150), 2.4)
    # 双缝屏
    f.ln((142, 52), (142, 128), 4.0)
    f.ln((142, 140), (142, 160), 4.0)
    f.ln((142, 172), (142, 248), 4.0)
    f.t(142, 36, "双缝")
    f.dim_v(168, 134, 166, None)
    f.t(182, 120, "d = 0.30 mm", 16, "start")
    # 观察屏与条纹（示意等距短线，间距待求）
    f.ln((308, 44), (308, 256), 4.0)
    f.t(308, 30, "屏")
    for yy in range(78, 231, 24):
        f.ln((316, yy), (334, yy), 3.2)
    f.dim_v(344, 126, 150, "Δx=？", lab_dx=6)
    f.dim_h(142, 308, 272, "l = 1.5 m", lab_dy=-8)
    return f.svg()


FIGURES = {
    "cnp_007_q3": fig_007_q3,
    "cnp_030_q4": fig_030_q4,
    "cnp_052_q2": fig_052_q2,
    "cnp_h034_q2": fig_h034_q2,
    "cnp_h048_q1": fig_h048_q1,
    "cnp_h055_q3": fig_h055_q3,
    "cnp_h062_q3": fig_h062_q3,
    "cnp_h063_q4": fig_h063_q4,
    "cnp_h064_q2": fig_h064_q2,
    "cnp_h066_q2": fig_h066_q2,
    "cnp_h072_q1": fig_h072_q1,
    "cnp_h073_q1": fig_h073_q1,
    "cnp_h076_q3": fig_h076_q3,
    "cnp_h080_q4": fig_h080_q4,
    "cnp_h086_q3": fig_h086_q3,
    "cnp_h087_q3": fig_h087_q3,
    "cnp_h091_q4": fig_h091_q4,
    "cnp_h094_q4": fig_h094_q4,
    "cnp_h095_q3": fig_h095_q3,
    "cnp_h103_q4": fig_h103_q4,
    "cnp_h108_q3": fig_h108_q3,
    "cnp_h112_q2": fig_h112_q2,
    "cnp_h113_q3": fig_h113_q3,
    "cnp_h118_q1": fig_h118_q1,
    "cnp_h151_q4": fig_h151_q4,
}


def build():
    return {qid: fn() for qid, fn in FIGURES.items()}


def _text_width(s, size):
    """粗估文字宽度：汉字/全角≈字号，ASCII≈0.55 字号。"""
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
            if not mid.startswith("b5c_"):
                errs.append("%s marker 前缀不对：%s" % (qid, mid))
            if mid in seen_markers:
                errs.append("marker 重复：%s（%s / %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            if ref not in mids:
                errs.append("%s marker 引用无定义：%s" % (qid, ref))
        # 文字估算边界与两两重叠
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
        cards.append(
            '<section><h2>%s</h2><p>%s</p><p>答案：%s</p>'
            '<div class="fig">%s</div></section>'
            % (qid, html.escape(prompt), html.escape(answer), svg))
    doc = ("<!DOCTYPE html><html lang=\"zh\"><head><meta charset=\"utf-8\">"
           "<title>补图批次5 组C 物理25题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次5 组C 物理25题预览</h1>"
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
