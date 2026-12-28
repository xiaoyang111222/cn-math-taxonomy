#!/usr/bin/env python3
"""P1 补图批次10 组C：物理15题原创内联 SVG 生成器（自包含，无外部依赖）。

选题：Mac 公开仓 ~/cn-math-taxonomy/data/questions.json 只读核查
（2026-12-28），当前无 figure、选项亦无图；批次1-9 已补题均带
figure 字段自动排除。构成：高中13（力学/实验装置4、电路电磁4、
光电/原子3、波动1、动量含火箭在内）、初中2（热机、大气压装置）。
预筛剔除（见 PRESCREEN）：图即答案/概念判别/可量出答案/纯公式。
红线：只画题干给定装置与给定量，待求量只标字母/「？」；答案数值、
方向与增减结论不进 SVG。逐题防泄要点：
- cnp_h056_q2 两分场强箭头等长失真、不画合场强箭头，防 3-4-5 量图；
- cnp_h062_q1 不标电势高低；cnp_h168_q1 能级间距不按比例、不标各
  能级能量值；cnp_h166_q4 不画反弹方向、最近距离括号失真；
- cnp_h093_q2 / cnp_h097_q3 不画碰后/喷气后速度方向箭头；
- cnp_h105_q1 不画传播方向（题干未给）；cnp_039_q2 高度失真不标值。
电路用国标符号（电表圆圈标 A、电源长短线、线圈绕组），无短路/
断路误画：光电管回路阴极—电流表—电源—阳极串联闭合。
只用 currentColor，字号 15-18，marker id 以 b10c_ 为前缀且全批唯一，
每图注明「示意图」。

用法：
  python3 fig_batch10_c.py                干跑校验
  python3 fig_batch10_c.py --preview 路径  生成预览 HTML
不改任何仓库文件，供整合方合并。
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

META = {
    "cnp_h035_q4": ("实验中小球质量 0.1 kg，转动半径 0.05 m，标尺显示向心力为 2.0 N，则小球的角速度是多少 rad/s？（只填数值）", "20"),
    "cnp_h094_q2": ("滑块上的挡光片宽度为 2.0 cm，滑块通过光电门时挡光时间为 0.010 s，则滑块通过光电门时的速度是多少 m/s？（只填数值）", "2"),
    "cnp_h134_q3": ("实验中原线圈匝数 n1 = 400，副线圈匝数 n2 = 800，原线圈电压 U1 = 2.0 V，测得副线圈电压 U2 = 3.8 V。理论值 U2 = n2U1/n1 = 4.0 V，则实测值比理论值偏低的百分比是多少？（只填数值，不带百分号）", "5"),
    "cnp_h130_q4": ("一个自感系数为 2 H 的线圈，通过的电流在 0.01 s 内由 0.5 A 均匀减小到 0，线圈中自感电动势的大小是多少 V？（只填数值）", "100"),
    "cnp_h056_q2": ("两个点电荷 A、B 在空间某点 P 产生的场强大小分别为 3 N/C 和 4 N/C，方向互相垂直，P 点的合场强大小是多少 N/C？（只填数值）", "5"),
    "cnp_h062_q1": ("在匀强电场中，沿电场方向相距 4 cm 的两点之间的电势差是多少 V？已知电场强度 E = 500 V/m。（只填数值）", "20"),
    "cnp_h065_q1": ("一个 α 粒子（电荷量为 2e）从静止开始，经 500 V 的电压加速后，获得的动能是多少 eV？（只填数值）", "1000"),
    "cnp_h164_q4": ("光电管工作在饱和状态，测得饱和光电流为 3.2 μA，设所有光电子都到达阳极。已知电子电荷量 e = 1.6×10⁻¹⁹ C，则阴极每秒发射的光电子数是多少 ×10¹³ 个？（只填数值）", "2"),
    "cnp_h168_q1": ("氢原子的能级公式为 E_n = −13.6 eV/n²。氢原子从 n = 2 的能级跃迁到 n = 1 的能级时，辐射的光子能量是多少 eV？（只填数值）", "10.2"),
    "cnp_h166_q4": ("α 粒子（电荷数 2）以 7.2 MeV 的动能正对着电荷数 Z = 50 的静止靶核射去（靶核视为固定不动），动能全部转化为电势能时离核最近。已知 ke² = 1.44 MeV·fm（k 为静电力常量，e 为元电荷，1 fm = 10⁻¹⁵ m），则最近距离是多少 fm？（只填数值）", "20"),
    "cnp_h093_q2": ("质量为 60 kg 的人以 4 m/s 的水平速度跳上一辆静止在光滑水平面上、质量为 20 kg 的小车，之后人与车一起运动的速度是多少 m/s？（只填数值）", "3"),
    "cnp_h097_q3": ("总质量为 500 kg 的火箭静止在太空中，瞬间向后喷出 20 kg 的气体，气体相对地面（惯性系）的速度为 240 m/s。喷气后火箭的速度大小是多少 m/s？（只填数值）", "10"),
    "cnp_h105_q1": ("一列波的波长为 2 m，频率为 5 Hz，它的传播速度是多少？（A:0.4 m/s B:10 m/s C:2.5 m/s D:7 m/s）", "B（10 m/s）"),
    "cnp_057_q3": ("某单缸四冲程汽油机飞轮转速为 1800 r/min，它每秒对外做功多少次？（只填数值）", "15"),
    "cnp_039_q2": ("在 1 个标准大气压下，活塞式抽水机最多能把水抽到大约多高？（A:76 cm B:100 m C:10 m D:1 m）", "C（10 m）"),
}

# 答案泄漏禁词：不得出现在对应图的任何文字中（给定量已避开）
ANSWER_TOKENS = {
    "cnp_h035_q4": ["20"],
    "cnp_h094_q2": ["v = 2", "2 m/s"],
    "cnp_h134_q3": ["5"],
    "cnp_h130_q4": ["100"],
    "cnp_h056_q2": ["5"],
    "cnp_h062_q1": ["20"],
    "cnp_h065_q1": ["1000"],
    "cnp_h164_q4": ["2×10¹³", "N = 2"],
    "cnp_h168_q1": ["10.2"],
    "cnp_h166_q4": ["20"],
    "cnp_h093_q2": ["v = 3", "3 m/s"],
    "cnp_h097_q3": ["v = 10", "10 m/s"],
    "cnp_h105_q1": ["10"],
    "cnp_057_q3": ["15"],
    "cnp_039_q2": ["10 m", "10m"],
}

PRESCREEN = [
    "图即答案/概念判别剔除：串并联与家庭电路接法判别、螺线管磁极、安培力/洛伦兹力方向、楞次定律趋势、凸透镜成像判别、浮力增减、双缝条纹偏大偏小（cnp_h114_q4）等",
    "按比例可量出答案剔除：质子与α粒子磁场轨道半径比（cnp_h121_q3，画两轨道即量出比值）、电容器耐压峰值波形（cnp_h132_q4）、三电荷平衡位置（cnp_h054_q4）、半衰期衰变曲线类",
    "纯公式代入无构型剔除：单位换算、密度/重力/焦耳热直算、电磁波波长直算（cnp_h138_q3 等）、光子能量直算、核反应质量亏损直算等无装置无场景题",
    "方向/结论即待求剔除：感应电流方向、合力方向、试探电荷场强变化判别（cnp_h055_q4）、气体状态量增减判别（cnp_h154_q3 等）未选",
]


def _fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Fig:
    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.parts, self.defs, self._mk = [], [], 0

    def _marker(self):
        self._mk += 1
        mid = "b10c_%s_%d" % (self.qid, self._mk)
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


# ------------------------------------------------------------------ 实验装置/力学
def fig_h035_q4():
    f = Fig("cnp_h035_q4")
    f.t(210, 28, "向心力实验（俯视示意图）", 15)
    cx, cy, r = 196, 168, 74
    f.ring(cx, cy, r, sw=2.0, dash="8 6")
    f.dot(cx, cy, 5)
    f.t(cx - 16, cy + 6, "O", 16)
    # 横臂与小球（球在轨道右侧）
    f.ln((cx, cy), (cx + r, cy), 3.0)
    f.ring(cx + r, cy, 17, op=0.12)
    f.t(340, 138, "小球", 15)
    f.t(340, 162, "m = 0.1 kg", 15)
    # 半径尺寸线移到轨道上方圆外，虚线引出线连圆心与球心投影
    f.ln((196, 78), (196, 160), 1.6, dash="5 5", op="0.45")
    f.ln((270, 78), (270, 148), 1.6, dash="5 5", op="0.45")
    f.dim_h(196, 270, 72, "r = 0.05 m", lab_dy=-10)
    # 转动方向示意弧箭头（角速度大小为待求，不标数值）
    f.arc_arr(cx, cy, 92, 145, 110, sw=2.4)
    f.t(96, 84, "转动", 15)
    f.t(94, 254, "标尺显示 F = 2.0 N", 15)
    caption(f, "角速度 ω = ？ rad/s", y=280)
    return f.svg()


def fig_h094_q2():
    f = Fig("cnp_h094_q2")
    f.t(210, 42, "光电门测速（示意图）", 15)
    # 气垫导轨
    f.ln((44, 206), (384, 206), 3.0)
    f.ln((44, 220), (384, 220), 2.2)
    for x in (76, 356):
        f.ln((x, 220), (x, 238), 2.6)
    f.t(104, 256, "导轨", 15)
    # 滑块 + 挡光片（宽度夸大）
    f.box(96, 168, 92, 38, op=0.10)
    f.t(142, 193, "滑块", 15)
    f.box(128, 112, 26, 56, op=0.20)
    f.dim_h(128, 154, 96, "挡光片宽 2.0 cm", lab_dy=-10)
    f.arr((196, 182), (238, 182), 2.8)
    # 光电门：门框两柱 + 光束虚线
    f.ln((282, 206), (282, 104), 3.2)
    f.ln((330, 206), (330, 104), 3.2)
    f.ln((282, 104), (330, 104), 3.2)
    f.ln((306, 112), (306, 198), 1.8, dash="6 5", op=0.7)
    f.t(356, 96, "光电门", 15)
    f.t(306, 256, "挡光时间 0.010 s", 15)
    caption(f, "通过光电门的速度 v = ？", y=284)
    return f.svg()


def fig_h093_q2():
    f = Fig("cnp_h093_q2")
    f.t(210, 42, "人跳上小车（碰前示意图）", 15)
    ground(f, 40, 386, 216)
    f.t(330, 248, "光滑水平面", 15)
    # 小车（静止）
    f.box(252, 158, 104, 34, op=0.10)
    f.ring(276, 204, 12, op=0.10); f.ring(332, 204, 12, op=0.10)
    f.t(304, 180, "小车 20 kg", 15)
    f.t(304, 132, "起初静止", 15)
    # 人（向右跳，方向为题干给定；碰后速度不画箭头）
    person(f, 128, 104)
    f.t(128, 76, "人 60 kg", 15)
    f.arr((152, 128), (216, 128), 2.8)
    f.t(184, 110, "4 m/s", 15)
    f.t(128, 248, "水平跳上小车", 15)
    caption(f, "之后一起运动的速度 v = ？", y=280)
    return f.svg()


def fig_h097_q3():
    f = Fig("cnp_h097_q3")
    f.t(210, 42, "火箭喷气（示意图）", 15)
    for x, y in ((368, 76), (392, 160), (52, 256)):
        f.dot(x, y, 2.5)
    # 火箭（箭头朝右仅为外形，喷气后速度不画箭头）
    f.path([(196, 118), (292, 118), (330, 150), (292, 182), (196, 182)],
           fill_op=0.08, close=True)
    f.path([(216, 118), (196, 92), (232, 118)], fill_op=0.08, close=True)
    f.path([(216, 182), (196, 208), (232, 182)], fill_op=0.08, close=True)
    f.ring(282, 150, 11, op=0.10)
    f.t(252, 108, "火箭", 15)
    # 分两行置于尾翼右侧下方，避开下尾翼尖与左侧文字
    f.t(298, 218, "总质量 500 kg", 15)
    f.t(298, 238, "起初静止", 15)
    # 向后喷出的气体（方向与速度均为题干给定）
    for y in (132, 150, 168):
        f.arr((188, y), (128, y + (y - 150) // 2), 2.4)
    for x, y in ((104, 124), (88, 150), (104, 178), (70, 138), (70, 164)):
        f.ring(x, y, 7, op=0.08, sw=1.8)
    f.t(104, 96, "喷出气体 20 kg", 15)
    f.t(102, 224, "气体速度 240 m/s", 15)
    caption(f, "喷气后火箭速度大小 v = ？", y=276)
    return f.svg()


# ------------------------------------------------------------------ 电路/电磁
def fig_h134_q3():
    f = Fig("cnp_h134_q3")
    f.t(210, 40, "变压器实验（示意图）", 15)
    # 铁芯（口字形）
    f.box(168, 84, 92, 128, op=0.05, sw=3.0)
    f.box(192, 108, 44, 80, sw=2.2)
    # 原、副线圈绕组：连续半圆紧贴铁芯柱（匝数不按图数），
    # 原线圈圆心 (168,103+i*20) r=10，链端 y=93..193；副线圈对称
    for i in range(5):
        f.arc(168, 103 + i * 20, 10, 90, 270, sw=2.4)
        f.arc(260, 103 + i * 20, 10, -90, 90, sw=2.4)
    f.t(128, 76, "原线圈", 15)
    f.t(168, 232, "n₁ = 400", 15)
    f.t(302, 76, "副线圈", 15)
    f.t(302, 232, "n₂ = 800", 15)
    # 左侧交流电源接原线圈（上下端经 (155,92)/(155,193) 接入绕组链端）
    f.ln((155, 92), (168, 93)); f.ln((96, 92), (155, 92)); f.ln((96, 92), (96, 132))
    f.ring(96, 152, 20, op=0.06)
    f.path([(86, 152), (91, 142), (101, 162), (106, 152)], sw=2.2)
    f.ln((96, 172), (96, 193)); f.ln((96, 193), (155, 193)); f.ln((155, 193), (168, 193))
    f.t(58, 140, "交流", 15)
    f.t(58, 164, "电源", 15)
    f.t(96, 214, "U₁ = 2.0 V", 15)
    # 右侧电压表测副线圈电压（对称经 (273,92)/(273,193) 接入）
    f.ln((260, 93), (273, 92)); f.ln((273, 92), (344, 92)); f.ln((344, 92), (344, 132))
    meter(f, 344, 152, "V", 20)
    f.ln((344, 172), (344, 193)); f.ln((344, 193), (273, 193)); f.ln((273, 193), (260, 193))
    f.t(386, 140, "实测", 15)
    f.t(386, 164, "3.8 V", 15)
    f.t(210, 254, "理论值 U₂ = 4.0 V", 15)
    caption(f, "实测偏低的百分比 = ？ %", y=282)
    return f.svg()


def fig_h130_q4():
    f = Fig("cnp_h130_q4")
    f.t(210, 44, "自感线圈（示意图）", 15)
    # 螺线管（侧视绕组）
    x0, y0, w, h = 118, 108, 184, 84
    f.ln((x0, y0), (x0 + w, y0), 2.2, op=0.6)
    f.ln((x0, y0 + h), (x0 + w, y0 + h), 2.2, op=0.6)
    for i in range(7):
        f.ellipse(x0 + 16 + i * 25, y0 + h / 2, 11, h / 2, sw=2.4)
    f.ln((x0 + 5, y0 + h / 2), (64, y0 + h / 2))
    f.ln((x0 + w - 5, y0 + h / 2), (356, y0 + h / 2))
    f.dot(64, y0 + h / 2, 4); f.dot(356, y0 + h / 2, 4)
    f.t(210, 84, "线圈 L = 2 H", 15)
    f.t(210, 226, "电流 I：0.5 A → 0，均匀减小", 15)
    f.t(210, 250, "变化时间 Δt = 0.01 s", 15)
    caption(f, "自感电动势大小 E = ？", y=280)
    return f.svg()


def fig_h056_q2():
    f = Fig("cnp_h056_q2")
    f.t(210, 44, "P 点两分场强（示意图）", 15)
    px, py = 150, 196
    # 两箭头等长失真，防按 3-4-5 量出合场强；不画合场强箭头
    f.arr((px, py), (px + 128, py), 2.8)
    f.arr((px, py), (px, py - 128), 2.8)
    f.path([(px + 22, py), (px + 22, py - 22), (px, py - 22)], sw=1.8)
    f.dot(px, py, 5)
    f.t(px - 18, py + 22, "P", 17)
    f.t(px + 86, py + 28, "E_A = 3 N/C", 15)
    f.t(px + 62, py - 104, "E_B = 4 N/C", 15)
    f.t(330, 96, "两方向互相垂直", 15)
    f.t(330, 122, "箭头长度不按比例", 15)
    f.t(210, 248, "点电荷 A、B 在 P 点的场强", 15)
    caption(f, "P 点合场强大小 E = ？", y=278)
    return f.svg()


def fig_h062_q1():
    f = Fig("cnp_h062_q1")
    f.t(210, 44, "匀强电场（示意图）", 15)
    # 电场线（方向示意），不标电势高低
    for y in (96, 150, 204):
        f.arr((64, y), (356, y), 2.4)
    f.t(96, 76, "E = 500 V/m", 15)
    ax, bx, y = 150, 282, 150
    f.dot(ax, y, 6); f.dot(bx, y, 6)
    f.t(ax, y - 20, "A", 16)
    f.t(bx, y - 20, "B", 16)
    f.dim_h(ax, bx, 238, "沿电场方向相距 4 cm", lab_dy=24)
    caption(f, "两点间电势差 U = ？ V", y=284)
    return f.svg()



# ------------------------------------------------------------------ 光电/原子/波动
def fig_h065_q1():
    f = Fig("cnp_h065_q1")
    f.t(210, 44, "α 粒子电压加速（示意图）", 15)
    # 加速电极板（极性为加速装置给定：正电荷由正极向负极）
    f.ln((120, 84), (120, 216), 5.0)
    f.ln((312, 84), (312, 216), 5.0)
    f.t(120, 68, "+", 18)
    f.t(312, 68, "−", 18)
    f.ring(146, 150, 15, op=0.12)
    f.t(146, 156, "α", 16)
    f.t(132, 190, "q = 2e", 15, anchor="start")
    f.t(132, 212, "初速度为零", 15, anchor="start")
    f.arr((172, 150), (268, 150), 2.8)
    f.t(222, 128, "加速", 15)
    f.dim_h(120, 312, 234, "加速电压 U = 500 V", lab_dy=22)
    caption(f, "获得的动能 Ek = ？ eV", y=286)
    return f.svg()


def fig_h164_q4():
    f = Fig("cnp_h164_q4")
    f.t(210, 40, "光电管（示意图）", 15)
    # 玻璃管壳
    f.ellipse(210, 128, 118, 66, sw=2.4)
    # 阴极（左，弧形极板）与阳极（右，细杆）
    f.arc(190, 128, 40, 118, 242, sw=4.0)
    f.t(128, 216, "阴极", 15)
    f.ln((282, 92), (282, 164), 3.2)
    f.t(300, 216, "阳极", 15)
    # 入射光照阴极
    for dy in (-26, 0, 26):
        f.arr((52, 92 + dy), (146, 118 + dy), 2.2)
    f.t(76, 56, "入射光", 15)
    # 光电子由阴极飞向阳极（题干给定全部到达）
    for y in (104, 128, 152):
        f.dot(196, y, 3.5)
        f.t(208, y + 5, "e", 15)
    # 外电路：阴极—电流表—电源—阳极串联闭合
    f.ln((171, 163), (171, 240))
    f.ln((171, 240), (176, 240))
    meter(f, 196, 240, "A", 20)
    f.ln((216, 240), (238, 240))
    # 电源（水平导线上：左侧接阴极回路为短粗负极，右侧接阳极回路为长细正极）
    f.raw('<line x1="244" y1="231" x2="244" y2="249" stroke="currentColor" '
          'stroke-width="5.2" stroke-linecap="round"/>')
    f.ln((254, 222), (254, 258), 2.6)
    f.ln((238, 240), (244, 240)); f.ln((254, 240), (282, 240))
    f.ln((282, 240), (282, 164))
    f.t(196, 282, "饱和光电流 3.2 μA", 15)
    f.t(322, 64, "e = 1.6×10⁻¹⁹ C", 15)
    f.t(340, 282, "N = ？×10¹³ 个/秒", 15)
    return f.svg()


def fig_h168_q1():
    f = Fig("cnp_h168_q1")
    f.t(210, 42, "氢原子能级（示意图）", 15)
    f.t(210, 68, "E_n = −13.6 eV / n²", 15)
    # 能级线间距不按比例，不标各能级能量值
    for y, lab in ((104, "n = 3"), (158, "n = 2"), (228, "n = 1")):
        f.ln((96, y), (268, y), 3.0)
        f.t(70, y + 6, lab, 15)
    f.dot(150, 158, 6)
    f.arr((150, 166), (150, 218), 2.6)
    f.t(118, 198, "跃迁", 15)
    # 辐射光子（波浪箭头向右）
    pts = [(176 + 118 * k / 36, 196 - 10 * math.sin(2 * math.pi * 3 * k / 36))
           for k in range(37)]
    f.path(pts, 2.4)
    f.arr((294, 196), (316, 196), 2.6)
    f.t(322, 172, "辐射光子", 15)
    f.t(210, 260, "能级间距不按比例", 15)
    caption(f, "光子能量 E = ？ eV", y=284)
    return f.svg()


def fig_h166_q4():
    f = Fig("cnp_h166_q4")
    f.t(210, 42, "α 粒子正对靶核（示意图）", 15)
    # 靶核（静止固定）
    f.ring(322, 150, 34, op=0.12)
    f.t(322, 146, "靶核", 15)
    f.t(322, 170, "Z = 50", 15)
    f.t(322, 212, "静止固定", 15)
    # α 粒子入射（正对核，方向为题干给定；不画反弹）
    f.ring(84, 150, 16, op=0.12)
    f.t(84, 156, "α", 16)
    f.t(84, 196, "电荷数 2", 15)
    f.t(84, 220, "Ek = 7.2 MeV", 15)
    f.arr((108, 150), (196, 150), 2.8)
    f.ln((196, 150), (288, 150), 1.8, dash="7 6")
    # 最近位置（虚线圈，距离括号失真）
    f.ring(252, 150, 16, sw=2.0, dash="6 5")
    f.dim_h(252, 322, 104, "r = ？ fm", lab_dy=-12)
    f.t(160, 262, "ke² = 1.44 MeV·fm", 15)
    caption(f, "最近距离 r = ？ fm", y=286)
    return f.svg()


def fig_h105_q1():
    f = Fig("cnp_h105_q1")
    f.t(210, 44, "一列波（示意图）", 15)
    # 正弦波形（传播方向题干未给，不画方向箭头）
    x0, x1, cy, amp = 52, 372, 152, 52
    pts = []
    for k in range(121):
        x = x0 + (x1 - x0) * k / 120
        y = cy - amp * math.sin(2 * math.pi * 2 * k / 120)
        pts.append((x, y))
    f.path(pts, 2.6)
    f.ln((x0, cy), (x1, cy), 1.6, dash="7 6", op=0.6)
    # 相邻波峰间距即给定波长（波峰在 1/8 与 5/8 处）
    c1 = x0 + (x1 - x0) / 8
    c2 = x0 + (x1 - x0) * 5 / 8
    f.ln((c1, cy - amp - 8), (c1, cy - amp + 14), 1.8)
    f.ln((c2, cy - amp - 8), (c2, cy - amp + 14), 1.8)
    f.dim_h(c1, c2, cy - amp - 22, "λ = 2 m", lab_dy=-10)
    f.t(210, 240, "频率 f = 5 Hz", 15)
    caption(f, "传播速度 v = ？", y=274)
    return f.svg()


# ------------------------------------------------------------------ 初中装置
def fig_057_q3():
    f = Fig("cnp_057_q3")
    f.t(210, 42, "单缸四冲程汽油机（示意图）", 15)
    # 气缸（x=86..158, y=58..134，下端开口）与活塞
    f.ln((86, 58), (86, 134), 3.0)
    f.ln((158, 58), (158, 134), 3.0)
    f.ln((86, 58), (158, 58), 3.0)
    f.box(89, 86, 66, 14, op=0.18)
    f.t(122, 78, "气缸", 15)
    f.t(56, 98, "活塞", 15)
    # 连杆从活塞下端经气缸底口连到正下方曲轴的曲柄销（不穿缸壁）
    f.ln((122, 100), (138, 198), 3.0)
    f.t(94, 162, "连杆", 15)
    # 曲轴（气缸正下方）与曲柄销
    f.ring(122, 206, 22, op=0.05, sw=2.6)
    f.ln((122, 206), (138, 198), 2.6)
    f.dot(122, 206, 5)
    f.dot(138, 198, 4.5)
    f.t(72, 214, "曲轴", 15)
    # 飞轮与曲轴以轴线相连
    f.ln((122, 206), (276, 192), 1.8, op=0.6)
    f.ring(276, 192, 44, op=0.05, sw=3.0)
    f.dot(276, 192, 6)
    f.ln((276, 148), (276, 236), 1.8, op=0.6)
    f.ln((232, 192), (320, 192), 1.8, op=0.6)
    f.arc_arr(276, 192, 54, 130, 70, sw=2.4)
    f.t(276, 118, "飞轮", 15)
    f.t(118, 262, "每秒做功 = ？ 次", 15)
    f.t(300, 262, "飞轮转速 1800 r/min", 15)
    return f.svg()


def fig_039_q2():
    f = Fig("cnp_039_q2")
    f.t(210, 42, "活塞式抽水机（示意图）", 15)
    # 井水
    f.box(56, 216, 220, 44, op=0.07)
    f.ln((56, 216), (276, 216), 2.4)
    # 井水水面微幅波浪（避开进水管两壁 x=168/196 分两段）
    for xa, xb in ((64, 156), (208, 268)):
        pts = [(xa + (xb - xa) * k / 24,
                210 - 3 * math.sin(2 * math.pi * 3 * k / 24))
               for k in range(25)]
        f.path(pts, 1.6)
    f.t(96, 246, "井水", 15)
    # 泵筒 + 活塞 + 手柄
    f.box(150, 84, 64, 76, op=0.06, sw=2.8)
    f.box(153, 112, 58, 12, op=0.20)
    f.ln((182, 112), (182, 66), 3.0)
    f.ln((140, 66), (224, 66), 3.2)
    f.t(112, 104, "泵筒", 15)
    f.t(112, 128, "活塞", 15)
    # 出水口
    f.ln((214, 96), (262, 96), 3.0)
    f.ln((262, 96), (262, 118), 3.0)
    f.t(296, 104, "出水口", 15)
    # 进水管伸入井水
    f.ln((168, 160), (168, 238), 2.8)
    f.ln((196, 160), (196, 238), 2.8)
    # 抽水高度（失真，只标待求）
    f.dim_v(330, 96, 216, "")
    f.ln((276, 216), (324, 216), 1.6, dash="6 5")
    f.t(342, 150, "最多抽高", 15, anchor="start")
    f.t(342, 174, "h = ？ m", 15, anchor="start")
    caption(f, "1 个标准大气压下，最多抽高 h = ？ m", y=284)
    return f.svg()


FIGURES = {
    "cnp_h035_q4": fig_h035_q4,
    "cnp_h094_q2": fig_h094_q2,
    "cnp_h093_q2": fig_h093_q2,
    "cnp_h097_q3": fig_h097_q3,
    "cnp_h134_q3": fig_h134_q3,
    "cnp_h130_q4": fig_h130_q4,
    "cnp_h056_q2": fig_h056_q2,
    "cnp_h062_q1": fig_h062_q1,
    "cnp_h065_q1": fig_h065_q1,
    "cnp_h164_q4": fig_h164_q4,
    "cnp_h168_q1": fig_h168_q1,
    "cnp_h166_q4": fig_h166_q4,
    "cnp_h105_q1": fig_h105_q1,
    "cnp_057_q3": fig_057_q3,
    "cnp_039_q2": fig_039_q2,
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
    if len(figs) != 15:
        errs.append("数量不是 15：%d" % len(figs))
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
            if not mid.startswith("b10c_"):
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
        if not any("示意图" in t for t in texts):
            errs.append("%s 缺「示意图」标注" % qid)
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
           "<title>补图批次10 组C 物理15题预览</title><style>"
           "body{font-family:sans-serif;margin:24px;color:#222;background:#fff}"
           "section{border:1px solid #ccc;border-radius:8px;padding:16px;margin:16px 0}"
           ".fig{width:420px;max-width:100%}svg{width:100%;height:auto;display:block}"
           "</style></head><body><h1>补图批次10 组C 物理15题预览</h1>"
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
