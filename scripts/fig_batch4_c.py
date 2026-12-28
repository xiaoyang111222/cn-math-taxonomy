#!/usr/bin/env python3
"""P1 补图批次4 组C：物理（初高中）24题原创内联 SVG。

覆盖电路5 / 电磁5 / 波动3 / 光学4 / 力学4 / 热学3。
（cnp_h107_q1 衍射概念题图即答案，审查后撤图。）
红线：全部自绘，只画题干给定状态与给定量，待求量只留「？」，
不画答案方向/数值/结论；只用 currentColor；marker id 以 b4c_ 为前缀且全批唯一。
复用同目录 fig_draw.py / phy_fig_lib.py。

默认运行只校验并打印 ID 清单，不改 data/questions.json；
整合时显式加 --apply 才把 figure 字段写入 questions.json（只加/更新 figure）。
"""
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_draw as D
from phy_fig_lib import Fig, sample

HERE = os.path.dirname(os.path.abspath(__file__))


def finish(qid, svg):
    """marker id 改 b4c_ 前缀且全批唯一。"""
    ids = re.findall(r'marker id="([^"]+)"', svg)
    for i, mid in enumerate(ids):
        new = "b4c_%s_%d" % (qid, i + 1)
        svg = svg.replace('marker id="%s"' % mid, 'marker id="%s"' % new)
        svg = svg.replace("url(#%s)" % mid, "url(#%s)" % new)
    return svg


# ------------------------------------------------------------------ 小部件
def battery_v(f, x, y, label=None, lx=None):
    """竖直导线上的电源：长线正极在上、短粗线负极在下，中心 (x,y)。"""
    f.ln((x - 20, y - 7), (x + 20, y - 7), 2.6)
    f.raw(D.line((x - 10, y + 7), (x + 10, y + 7),
                 'fill="none" stroke="currentColor" stroke-width="5.2" stroke-linecap="round"'))
    if label:
        f.t(lx if lx is not None else x - 30, y + 6, label, 15, "end")


def battery_h(f, x, y, label=None):
    f.ln((x - 7, y - 20), (x - 7, y + 20), 2.6)
    f.raw(D.line((x + 7, y - 10), (x + 7, y + 10),
                 'fill="none" stroke="currentColor" stroke-width="5.2" stroke-linecap="round"'))
    if label:
        f.t(x, y - 30, label, 15)


def lamp(f, x, y, r=17, broken=False):
    f.ring(x, y, r, 2.4, op=0.08)
    if broken:
        # 灯丝断开：两段残丝中间留空（题干给定状态）
        f.path([(x - 11, y + 6), (x - 6, y - 4), (x - 2, y + 3)], 2.0)
        f.path([(x + 11, y + 6), (x + 6, y - 4), (x + 3, y + 2)], 2.0)
    else:
        d = r * 0.707
        f.ln((x - d, y - d), (x + d, y + d), 2.0)
        f.ln((x - d, y + d), (x + d, y - d), 2.0)


def resistor_h(f, x, y, length=76, label=None, lab_dy=-18):
    bw, bh = min(52, length * 0.66), 20
    bx = x + (length - bw) / 2
    f.ln((x, y), (bx, y), 2.4)
    f.ln((bx + bw, y), (x + length, y), 2.4)
    f.box(bx, y - bh / 2, bw, bh, op=0.12, sw=2.4)
    if label:
        f.t(x + length / 2, y + lab_dy, label, 15)


def resistor_v(f, x, y, length=76, label=None, lab_dx=40):
    bw, bh = 20, min(52, length * 0.66)
    by = y + (length - bh) / 2
    f.ln((x, y), (x, by), 2.4)
    f.ln((x, by + bh), (x, y + length), 2.4)
    f.box(x - bw / 2, by, bw, bh, op=0.12, sw=2.4)
    if label:
        f.t(x + lab_dx, y + length / 2 + 5, label, 15)


def coil_v(f, x, y0, y1, amp=13, turns=6, sw=2.4):
    pts = [(x + amp * math.sin(2 * math.pi * turns * i / 90),
            y0 + (y1 - y0) * i / 90) for i in range(91)]
    f.path(pts, sw)


def coil_h(f, x0, x1, y, amp=13, turns=6, sw=2.4):
    pts = [(x0 + (x1 - x0) * i / 90,
            y + amp * math.sin(2 * math.pi * turns * i / 90)) for i in range(91)]
    f.path(pts, sw)


def switch_open(f, x, y, label=None):
    """水平导线上的开关（刀片抬起、带下压箭头，表示刚要闭合）。"""
    f.dot(x - 18, y, 3.6)
    f.dot(x + 18, y, 3.6)
    f.ln((x - 18, y), (x + 12, y - 22), 2.6)
    f.arr((x + 20, y - 30), (x + 16, y - 12), 2.0)
    if label:
        f.t(x, y - 42, label, 14)


def person(f, x, gy, h=86, label=None):
    r = 11
    f.ring(x, gy - h + r, r, 2.4, op=0.08)
    f.ln((x, gy - h + 2 * r), (x, gy - 34), 2.6)
    f.ln((x, gy - 34), (x - 14, gy), 2.6)
    f.ln((x, gy - 34), (x + 14, gy), 2.6)
    f.ln((x, gy - h + 2 * r + 12), (x - 16, gy - 48), 2.4)
    f.ln((x, gy - h + 2 * r + 12), (x + 16, gy - 48), 2.4)
    if label:
        f.t(x, gy + 22, label, 14)


def caption(f, s, y=248, size=14):
    f.t(f.w / 2, y, s, size)


# ------------------------------------------------------------------ 电路 5
def c_062_q2():
    # 两灯串联、一盏灯丝断了（给定），另一盏不画亮暗
    f = Fig(360, 262)
    L, R, T, Bo = 72, 288, 70, 214
    mid = (T + Bo) / 2
    f.ln((L, T), (133, T)); f.ln((167, T), (221, T)); f.ln((255, T), (R, T))
    lamp(f, 150, T, broken=True)
    lamp(f, 238, T)
    f.t(150, 38, "灯丝断了", 15)
    f.t(238, 38, "另一盏灯", 15)
    f.t(238, 112, "？", 20)
    f.ln((R, T), (R, Bo)); f.ln((R, Bo), (L, Bo))
    f.ln((L, Bo), (L, mid + 7)); f.ln((L, mid - 7), (L, T))
    battery_v(f, L, mid, "电源")
    caption(f, "两盏灯串联")
    return f.svg()


def c_068_q4():
    # 滑动变阻器同时接两个下接线柱，上接线柱空着；滑片可移动（不写阻值结论）
    f = Fig(360, 272)
    # 上方金属杆与上接线柱
    f.ln((90, 84), (270, 84), 2.6)
    f.ring(90, 84, 5, 2.2); f.ring(270, 84, 5, 2.2)
    f.t(90, 66, "上接线柱", 13); f.t(270, 66, "上接线柱", 13)
    # 滑片
    f.box(166, 72, 28, 24, op=0.18, sw=2.4)
    f.ln((180, 96), (180, 128), 2.6)
    f.poly([(170, 128), (190, 128), (180, 142)], op=0.25, sw=2.2)
    f.arr((150, 58), (122, 58), 2.0); f.arr((210, 58), (238, 58), 2.0)
    f.t(180, 52, "移动滑片", 14)
    # 电阻丝筒
    f.box(90, 142, 180, 26, op=0.10, sw=2.4)
    for i in range(13):
        x = 100 + i * 13.3
        f.thin((x, 144), (x, 166), 1.4)
    # 两个下接线柱接入电路
    for x in (90, 270):
        f.ln((x, 168), (x, 196), 2.4)
        f.dot(x, 196, 4)
    f.t(82, 188, "下接线柱", 13, "end"); f.t(278, 188, "下接线柱", 13, "start")
    f.ln((90, 196), (90, 226)); f.ln((90, 226), (123, 226))
    lamp(f, 140, 226, r=15)
    f.ln((155, 226), (196, 226))
    battery_h(f, 203, 226)
    f.ln((210, 226), (270, 226)); f.ln((270, 226), (270, 196))
    f.t(140, 260, "灯", 13)
    return f.svg()


def c_h072_q3():
    # R1 与 (R2∥R3) 串联接 12 V，只标给定阻值，I3 留 ？
    f = Fig(400, 262)
    L, T, Bo = 66, 64, 222
    mid = (T + Bo) / 2
    f.ln((L, T), (112, T))
    resistor_h(f, 112, T, 80, "R₁＝2 Ω", -20)
    f.ln((192, T), (304, T)); f.ln((192, Bo), (304, Bo)); f.ln((L, Bo), (192, Bo))
    f.ln((L, Bo), (L, mid + 7)); f.ln((L, mid - 7), (L, T))
    battery_v(f, L, mid, "12 V")
    for x, lab, dx in ((238, "R₂＝6 Ω", -44), (304, "R₃＝3 Ω", 44)):
        f.ln((x, T), (x, 104)); f.ln((x, 182), (x, Bo))
        resistor_v(f, x, 104, 78, lab, dx)
    f.dot(238, T); f.dot(238, Bo)
    f.t(356, 206, "I₃＝？", 15)
    caption(f, "R₁ 与 R₂、R₃ 的并联部分串联")
    return f.svg()


def c_h130_q3():
    # 灯A串线圈L、灯B串电阻R，两支路并联；刚闭合开关，不画亮暗先后
    f = Fig(380, 262)
    L, T, Bo = 72, 66, 222
    mid = (T + Bo) / 2
    f.ln((L, T), (96, T)); f.ln((140, T), (282, T))
    switch_open(f, 118, T, "刚闭合开关")
    f.ln((L, Bo), (282, Bo))
    f.ln((L, Bo), (L, mid + 7)); f.ln((L, mid - 7), (L, T))
    battery_v(f, L, mid, "电源", lx=42)
    for x, name in ((150, "灯 A"), (282, "灯 B")):
        f.ln((x, T), (x, 92)); lamp(f, x, 109)
        f.t(x - 34, 114, name, 14, "end")
        f.ln((x, 126), (x, 146)); f.ln((x, 198), (x, Bo))
        f.dot(x, T); f.dot(x, Bo)
    coil_v(f, 150, 146, 198, amp=14, turns=5)
    f.t(116, 176, "线圈 L", 14, "end")
    resistor_v(f, 282, 146, 52, "电阻 R", 42)
    caption(f, "两灯相同，L 的直流电阻与 R 相等")
    return f.svg()


def c_h064_q1():
    # 电容器经电阻接恒压电源开始充电，不画电流/电压变化曲线
    f = Fig(360, 262)
    L, R, T, Bo = 66, 286, 70, 218
    mid = (T + Bo) / 2
    f.ln((L, T), (118, T))
    resistor_h(f, 118, T, 76, "电阻 R", -20)
    f.ln((194, T), (R, T))
    f.ln((R, T), (R, mid - 10)); f.ln((R, mid + 10), (R, Bo))
    # 电容器两极板（水平极板、竖直支路）
    f.ln((R - 30, mid - 10), (R + 30, mid - 10), 3.0)
    f.ln((R - 30, mid + 10), (R + 30, mid + 10), 3.0)
    f.t(R - 38, mid + 5, "电容器", 15, "end")
    f.ln((R, Bo), (150, Bo)); f.ln((104, Bo), (L, Bo))
    switch_open(f, 127, Bo)
    f.t(127, Bo + 34, "闭合开关开始充电", 14)
    f.ln((L, Bo), (L, mid + 7)); f.ln((L, mid - 7), (L, T))
    battery_v(f, L, mid)
    f.t(40, mid - 2, "恒压", 15, "end")
    f.t(40, mid + 20, "电源", 15, "end")
    return f.svg()


# ------------------------------------------------------------------ 电磁 5
def em_083_q1():
    # 电磁铁装置（铁芯+线圈+电源），不标增强磁性的方法
    f = Fig(380, 262)
    f.box(84, 92, 176, 38, op=0.14, sw=2.6)
    f.t(112, 116, "铁芯", 15)
    for i in range(8):
        cx = 150 + i * 14
        f.raw('<ellipse cx="%s" cy="111" rx="9" ry="34" %s/>' % (D.n(cx), D.edge(2.2)))
    f.t(196, 62, "线圈", 15)
    f.thin((196, 70), (196, 78), 1.4, dash=True)
    # 铁钉被吸引在右端（磁性存在的给定现象）
    for dy, ang in ((-14, -0.28), (0, -0.05), (14, 0.22)):
        x0, y0 = 268, 111 + dy
        x1, y1 = x0 + 34 * math.cos(ang), y0 + 34 * math.sin(ang)
        f.ln((x0, y0), (x1, y1), 2.6)
        f.ln((x1 - 5, y1 - 7), (x1 + 5, y1 + 7), 2.6)
    f.t(312, 76, "铁钉", 14)
    # 线圈两端接电源与开关
    f.ln((150, 145), (150, 196)); f.ln((150, 196), (196, 196))
    battery_h(f, 203, 196, "电源")
    f.ln((210, 196), (248, 196))
    f.dot(248, 196, 3.6); f.dot(282, 196, 3.6)
    f.ln((248, 196), (282, 196), 2.6)
    f.path([(248, 144), (282, 144), (282, 196)], 2.4)
    f.t(265, 224, "开关", 14)
    caption(f, "怎样增强电磁铁的磁性？")
    return f.svg()


def em_h125_q2():
    # 闭合圆环 + 垂直纸面向里且增大的 B，不画感应电流方向
    f = Fig(360, 262)
    cx, cy, r = 180, 128, 74
    f.ring(cx, cy, r, 3.0, op=0.06)
    for gx in (-44, 0, 44):
        for gy in (-44, 0, 44):
            if gx * gx + gy * gy < 58 * 58:
                x, y = cx + gx, cy + gy
                f.ln((x - 7, y - 7), (x + 7, y + 7), 2.2)
                f.ln((x - 7, y + 7), (x + 7, y - 7), 2.2)
    f.t(cx, 34, "B 垂直纸面向里（×）", 15)
    f.arr((316, 94), (316, 70), 2.4)
    f.t(316, 116, "B 增大", 15)
    caption(f, "闭合圆环中感应电流的方向？")
    return f.svg()


def em_h129_q2():
    # 强磁铁在竖直铜管中下落（给定变慢），不画涡流
    f = Fig(360, 262)
    f.ln((148, 38), (148, 228), 3.2); f.ln((214, 38), (214, 228), 3.2)
    f.thin((148, 38), (214, 38), 1.6, dash=True)
    f.thin((148, 228), (214, 228), 1.6, dash=True)
    for y in range(52, 224, 16):
        f.thin((148, y), (138, y - 8), 1.3)
        f.thin((214, y), (224, y - 8), 1.3)
    f.t(104, 140, "铜管", 16)
    f.box(160, 66, 42, 28, "N", 16, op=0.20)
    f.box(160, 94, 42, 28, "S", 16, op=0.05)
    f.t(181, 26, "强磁铁", 14)
    f.arr((252, 78), (252, 150), 2.6)
    f.t(252, 172, "下落", 15)
    caption(f, "比在塑料管中下落慢得多，原因？")
    return f.svg()


def em_h133_q2():
    # 理想变压器原线圈接恒定直流，副线圈电压留 ？
    f = Fig(400, 262)
    # 铁芯
    f.box(176, 58, 14, 146, op=0.16, sw=2.4)
    f.box(210, 58, 14, 146, op=0.16, sw=2.4)
    f.ln((176, 58), (224, 58), 2.6); f.ln((176, 204), (224, 204), 2.6)
    coil_v(f, 158, 76, 186, amp=15, turns=7)
    coil_v(f, 242, 76, 186, amp=15, turns=7)
    f.t(158, 40, "原线圈", 15); f.t(242, 40, "副线圈", 15)
    # 原边接直流电源
    f.ln((158, 76), (82, 76)); f.ln((158, 186), (82, 186))
    f.ln((82, 76), (82, 124)); f.ln((82, 138), (82, 186))
    battery_v(f, 82, 131)
    f.t(82, 224, "恒定直流电源", 14)
    # 副边接电压表
    f.ln((242, 76), (322, 76)); f.ln((242, 186), (322, 186))
    f.ln((322, 76), (322, 107)); f.ln((322, 155), (322, 186))
    f.ring(322, 131, 24, 2.6, op=0.08)
    f.t(322, 138, "V", 18)
    f.t(322, 224, "电压＝？", 15)
    return f.svg()


def em_h131_q1():
    # 线圈转到中性面：平面与 B 垂直（给定位置），不标磁通量/电动势结论
    f = Fig(380, 262)
    for y in (72, 132, 192):
        f.arr((34, y), (166, y), 2.2)
        f.arr((214, y), (344, y), 2.2)
    f.thin((166, 132), (214, 132), 1.8, dash=True)
    f.t(52, 50, "匀强磁场 B", 15, "start")
    # 线圈（斜透视平行四边形，平面垂直于 B）+ 转轴
    f.poly([(174, 48), (206, 70), (206, 216), (174, 194)], op=0.10, sw=2.8)
    f.thin((190, 34), (190, 230), 1.8, dash=True)
    f.t(190, 28, "转轴", 14)
    f.curve_arr((214, 78), (246, 100), (222, 136), 2.2)
    f.t(252, 96, "匀速转动", 14, "start")
    caption(f, "线圈平面与 B 垂直（中性面）")
    return f.svg()


# ------------------------------------------------------------------ 波动 3
def w_h104_q3():
    # 左端波源先向上、波向右传播；绳上其他质点起振方向留 ？
    f = Fig(380, 262)
    y = 146
    f.box(28, 116, 26, 60, op=0.14, sw=2.4)
    f.t(41, 200, "波源", 14)
    f.ln((54, y), (340, y), 2.8)
    f.dot(62, y, 5)
    f.arr((62, y - 8), (62, y - 58), 2.8)
    f.t(104, y - 52, "先向上振动", 15, "start")
    for x in (122, 182, 242, 302):
        f.dot(x, y, 4.4)
    f.arr((170, 66), (272, 66), 2.6)
    f.t(221, 50, "波向右传播", 15)
    f.t(242, y + 42, "其他质点开始振动的方向？", 15)
    f.t(242, y - 34, "？", 22)
    return f.svg()


def w_h108_q2():
    # 同相双波源与 P 点距离给定，不标加强/减弱
    f = Fig(380, 262)
    s1, s2, p = (78, 68), (78, 218), (236, 68)
    f.thin(s1, p, 1.8, dash=True); f.thin(s2, p, 1.8, dash=True)
    for s, lab in ((s1, "S₁"), (s2, "S₂")):
        f.ring(s[0], s[1], 13, 2.4, op=0.14)
        f.dot(s[0], s[1], 3.6)
        f.t(s[0] - 30, s[1] + 6, lab, 17)
    f.dot(p[0], p[1], 5)
    f.t(p[0] + 22, p[1] + 6, "P", 18, "start")
    f.t(157, 52, "8 m", 16)
    f.t(172, 162, "11 m", 16)
    caption(f, "两波源同相，波长 λ＝2 m")
    f.t(190, 26, "P 点振动怎样？", 15)
    return f.svg()


def w_h109_q2():
    # 救护车鸣笛驶过行人后远离（给定），声波弧等距示意不画波长变化
    f = Fig(400, 262)
    f.ground(24, 376, 214)
    person(f, 62, 214, 92, "行人")
    for r in (34, 58, 82):
        pts = [(196 - r * math.cos(a), 138 + r * math.sin(a) * 0.82)
               for a in [i * math.pi / 2 / 20 - math.pi / 4 for i in range(21)]]
        f.path(pts, 2.0)
    # 车身
    f.box(196, 104, 104, 72, op=0.08, sw=2.6)
    f.poly([(300, 128), (338, 150), (338, 176), (300, 176)], op=0.08, sw=2.6)
    f.box(306, 134, 24, 22, op=0.16, sw=2.0)
    f.ln((232, 122), (264, 122), 3.4); f.ln((248, 106), (248, 138), 3.4)
    for x in (228, 316):
        f.ring(x, 186, 17, 2.6, op=0.16)
        f.dot(x, 186, 4)
    f.arr((252, 66), (340, 66), 2.8)
    f.t(296, 48, "远离行人", 15)
    caption(f, "救护车鸣笛，发出声音的频率恒定", y=246)
    return f.svg()


# ------------------------------------------------------------------ 光学 4
def o_016_q1():
    # 入射角 40° 给定，只画入射光线与法线，反射角留 ？
    f = Fig(360, 262)
    ox, oy = 190, 192
    f.ground(64, 316, oy)
    f.t(292, oy + 30, "平面镜", 14)
    f.thin((ox, 52), (ox, oy), 1.8, dash=True)
    f.t(ox + 12, 66, "法线", 14, "start")
    a = math.radians(40)
    sx, sy = ox - 150 * math.sin(a), oy - 150 * math.cos(a)
    f.arr((sx, sy), (ox - 4, oy - 5), 2.8)
    f.t(sx - 6, sy - 14, "入射光线", 15)
    f.angle((sx, sy), (ox, oy), (ox, 52), r=52, label="40°", size=16, extra=26)
    f.dot(ox, oy, 4)
    f.t(272, 104, "反射角＝？", 16)
    return f.svg()


def o_018_q3():
    # 光从空气垂直射入玻璃（沿法线入射给定），折射光线不画、折射角留 ？
    f = Fig(360, 262)
    f.fillpath([(56, 142), (304, 142), (304, 232), (56, 232)], op=0.12)
    f.ln((56, 142), (304, 142), 3.0)
    f.t(88, 122, "空气", 16)
    f.t(88, 208, "玻璃", 16)
    f.thin((180, 40), (180, 232), 1.8, dash=True)
    f.t(196, 56, "法线", 14, "start")
    f.arr((180, 52), (180, 134), 3.0)
    f.t(132, 84, "入射光线", 15, "end")
    f.t(180, 30, "垂直射入界面", 15)
    f.dot(180, 142, 4)
    f.t(252, 196, "折射角＝？", 16)
    return f.svg()


def o_022_q3():
    # 蜡烛向凸透镜靠近（给定动作），光屏移动方向留 ？，不画成像光线
    f = Fig(380, 262)
    f.ln((32, 212), (352, 212), 2.6)
    f.thin((40, 142), (344, 142), 1.5, dash=True)
    # 蜡烛
    f.box(70, 156, 26, 56, op=0.14, sw=2.4)
    f.raw('<ellipse cx="83" cy="138" rx="8" ry="15" %s/>' % D.face(0.22))
    f.raw('<ellipse cx="83" cy="138" rx="8" ry="15" %s/>' % D.edge(2.2))
    f.arr((96, 104), (140, 104), 2.8)
    f.t(118, 86, "蜡烛靠近", 15)
    f.t(83, 236, "蜡烛", 14)
    # 凸透镜
    pts = [(196 + 17 * math.sin(math.pi * i / 24), 78 + 128 * i / 24) for i in range(25)]
    pts += [(196 - 17 * math.sin(math.pi * i / 24), 206 - 128 * i / 24) for i in range(25)]
    f.path(pts, 2.8, close=True)
    f.t(196, 236, "凸透镜", 14)
    # 光屏
    f.box(292, 88, 14, 124, op=0.16, sw=2.6)
    f.t(299, 236, "光屏", 14)
    f.arr((282, 64), (252, 64), 2.2); f.arr((316, 64), (346, 64), 2.2)
    f.t(299, 46, "光屏怎样移动？", 15)
    return f.svg()


def o_h113_q2():
    # 双缝干涉：λ 与 P 点路程差给定，屏上不画条纹
    f = Fig(400, 262)
    f.arr((34, 131), (104, 131), 2.8)
    f.t(54, 104, "单色光", 15)
    f.t(66, 188, "λ＝600 nm", 14)
    for y0, y1 in ((46, 104), (120, 142), (158, 216)):
        f.raw(D.line((128, y0), (128, y1), D.edge(6)))
    f.t(128, 34, "双缝", 15)
    s1, s2, p = (128, 112), (128, 150), (322, 94)
    f.thin(s1, p, 1.8, dash=True); f.thin(s2, p, 1.8, dash=True)
    f.t(112, 108, "S₁", 15, "end"); f.t(112, 166, "S₂", 15, "end")
    f.raw(D.line((322, 46), (322, 216), D.edge(5)))
    f.dot(p[0], p[1], 5)
    f.t(340, 90, "P", 17, "start")
    f.t(338, 150, "屏", 14, "start")
    caption(f, "P 到两缝的距离之差为 0.9 μm，P 处是？", y=248)
    return f.svg()


# ------------------------------------------------------------------ 力学 4
def m_040_q4():
    # 向两张下垂的纸中间吹气（给定动作），纸保持下垂、不画靠拢结果
    f = Fig(360, 272)
    f.t(193, 26, "向中间吹气", 15)
    f.ring(193, 56, 16, 2.4, op=0.08)
    f.arr((186, 78), (186, 140), 2.6)
    f.arr((200, 78), (200, 140), 2.6)
    for x in (138, 214):
        f.ln((x - 10, 108), (x + 40, 108), 2.8)
        f.box(x, 108, 34, 124, op=0.10, sw=2.4)
    f.t(155, 175, "纸", 14); f.t(231, 175, "纸", 14)
    f.t(193, 190, "？", 24)
    caption(f, "两张纸自然下垂", y=256)
    return f.svg()


def m_043_q2():
    # 潜水艇在水中，上浮/下沉留 ？，不标水舱等内部结构
    f = Fig(380, 262)
    pts = [(24 + i * 8, 52 + 5 * math.sin(i * 1.4)) for i in range(43)]
    f.path(pts, 2.4)
    f.t(52, 36, "水面", 14)
    for y in (206, 228):
        f.thin((36, y), (120, y), 1.4, dash=True)
        f.thin((250, y), (344, y), 1.4, dash=True)
    f.raw('<ellipse cx="190" cy="142" rx="108" ry="36" %s/>' % D.face(0.10))
    f.raw('<ellipse cx="190" cy="142" rx="108" ry="36" %s/>' % D.edge(2.8))
    f.box(168, 88, 48, 26, op=0.14, sw=2.4)
    f.ln((192, 88), (192, 70), 2.6); f.ln((192, 70), (208, 70), 2.6)
    f.poly([(292, 142), (322, 122), (322, 162)], op=0.14, sw=2.4)
    f.ln((84, 142), (62, 122), 2.6); f.ln((84, 142), (62, 162), 2.6)
    for x in (140, 176, 212, 248):
        f.ring(x, 142, 8, 2.0, op=0.18)
    f.arr((338, 108), (338, 76), 2.4); f.arr((338, 176), (338, 208), 2.4)
    f.t(338, 148, "？", 20)
    caption(f, "潜水艇靠改变什么实现上浮和下沉？")
    return f.svg()


def m_h021_q4():
    # 光滑车厢内小球随车匀速、车突然加速；地面观察者视角，不画小球轨迹
    f = Fig(400, 262)
    f.ground(20, 380, 222)
    person(f, 54, 222, 96, "地面观察者")
    # 车厢（敞口）
    f.path([(128, 118), (128, 200), (316, 200), (316, 118)], 3.0)
    f.ln((128, 200), (316, 200), 3.0)
    for x in (168, 276):
        f.ring(x, 208, 14, 2.6, op=0.14)
    f.ring(222, 180, 20, 2.6, op=0.14)
    f.t(222, 150, "小球", 14)
    f.arr((176, 78), (286, 78), 3.0)
    f.t(231, 56, "车突然加速", 16)
    caption(f, "光滑地板，小球原随车匀速运动", y=250)
    return f.svg()


def m_h028_q1():
    # 曲线轨迹上一点 P，速度方向留 ？，不画切线箭头
    f = Fig(380, 262)
    p0, p1, p2, p3 = (52, 202), (120, 52), (252, 52), (330, 168)
    pts = []
    for i in range(61):
        t = i / 60
        x = ((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0]
             + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0])
        y = ((1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1]
             + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1])
        pts.append((x, y))
    f.path(pts, 3.0)
    f.dot(p0[0], p0[1], 4.4)
    px, py = pts[34]
    f.dot(px, py, 5.4)
    f.t(px + 18, py - 16, "P", 18, "start")
    f.t(px, py + 52, "速度方向？", 16)
    caption(f, "质点沿曲线运动")
    return f.svg()


# ------------------------------------------------------------------ 热学 3
def t_057_q2():
    # 汽油机压缩冲程（活塞上行给定），不标能量转化方向
    f = Fig(360, 262)
    f.ln((128, 52), (128, 196), 3.2); f.ln((232, 52), (232, 196), 3.2)
    f.ln((112, 52), (248, 52), 3.2)
    f.box(128, 148, 104, 22, op=0.20, sw=2.6)
    f.t(180, 164, "活塞", 14)
    for x, y in ((152, 84), (186, 72), (212, 92), (164, 116), (204, 124), (146, 132)):
        f.dot(x, y, 3.0)
    f.t(180, 104, "混合气", 14)
    f.ln((180, 52), (180, 34), 2.6); f.dot(180, 30, 4)
    f.t(196, 36, "火花塞", 13, "start")
    f.ln((180, 170), (180, 210), 2.8)
    f.ring(180, 222, 12, 2.6, op=0.12)
    f.arr((268, 168), (268, 104), 3.0)
    f.t(292, 140, "活塞上行", 15, "start")
    f.t(292, 164, "压缩冲程", 15, "start")
    caption(f, "能量怎样转化？", y=254)
    return f.svg()


def t_h157_q2():
    # 毛细玻璃管分别插入水与水银，管内液面高度留 ？（不画高低结论）
    f = Fig(380, 262)
    for cx, lab in ((102, "水"), (278, "水银")):
        f.path([(cx - 50, 96), (cx - 50, 220), (cx + 50, 220), (cx + 50, 96)], 2.8)
        f.fillpath([(cx - 50, 152), (cx + 50, 152), (cx + 50, 220), (cx - 50, 220)], op=0.13)
        f.ln((cx - 50, 152), (cx - 8, 152), 2.4)
        f.ln((cx + 8, 152), (cx + 50, 152), 2.4)
        # 毛细管（管内不涂液面）
        f.ln((cx - 8, 52), (cx - 8, 196), 2.6)
        f.ln((cx + 8, 52), (cx + 8, 196), 2.6)
        f.t(cx, 120, "？", 12)
        f.t(cx, 244, lab, 16)
    f.t(190, 36, "内径很小的玻璃管", 15)
    f.t(190, 140, "管内液面", 14)
    f.t(190, 162, "比管外？", 14)
    return f.svg()


def t_h159_q4():
    # 绝热汽缸中活塞迅速压缩气体（给定），不标内能/温度结论
    f = Fig(360, 262)
    # 绝热壁（双线+斜纹）
    f.ln((118, 58), (118, 218), 3.2); f.ln((242, 58), (242, 218), 3.2)
    f.ln((104, 58), (104, 218), 2.0); f.ln((256, 58), (256, 218), 2.0)
    f.ln((104, 218), (256, 218), 3.2)
    for y in range(70, 214, 16):
        f.thin((104, y), (118, y - 10), 1.3)
        f.thin((256, y), (242, y - 10), 1.3)
    f.box(118, 108, 124, 24, op=0.20, sw=2.6)
    f.t(180, 125, "活塞", 14)
    f.ln((180, 108), (180, 70), 2.8)
    f.arr((180, 34), (180, 66), 3.0)
    f.t(196, 52, "迅速压缩", 15, "start")
    for x, y in ((146, 162), (180, 150), (214, 166), (158, 196), (198, 202), (226, 194)):
        f.dot(x, y, 3.2)
    f.t(180, 180, "气体", 15)
    f.t(66, 140, "绝热汽缸", 15)
    caption(f, "气体内能与温度怎样？", y=248)
    return f.svg()


FIGURES = {
    # 电路
    "cnp_062_q2": c_062_q2,
    "cnp_068_q4": c_068_q4,
    "cnp_h072_q3": c_h072_q3,
    "cnp_h130_q3": c_h130_q3,
    "cnp_h064_q1": c_h064_q1,
    # 电磁
    "cnp_083_q1": em_083_q1,
    "cnp_h125_q2": em_h125_q2,
    "cnp_h129_q2": em_h129_q2,
    "cnp_h133_q2": em_h133_q2,
    "cnp_h131_q1": em_h131_q1,
    # 波动
    "cnp_h104_q3": w_h104_q3,
    "cnp_h108_q2": w_h108_q2,
    "cnp_h109_q2": w_h109_q2,
    # 光学
    "cnp_016_q1": o_016_q1,
    "cnp_018_q3": o_018_q3,
    "cnp_022_q3": o_022_q3,
    "cnp_h113_q2": o_h113_q2,
    # 力学
    "cnp_040_q4": m_040_q4,
    "cnp_043_q2": m_043_q2,
    "cnp_h021_q4": m_h021_q4,
    "cnp_h028_q1": m_h028_q1,
    # 热学
    "cnp_057_q2": t_057_q2,
    "cnp_h157_q2": t_h157_q2,
    "cnp_h159_q4": t_h159_q4,
}


def build():
    return {qid: finish(qid, fn()) for qid, fn in FIGURES.items()}


def validate(figs):
    """校验：数量、SVG 合法、viewBox、currentColor、marker 全批唯一、无外链。"""
    errs = []
    if len(figs) != 24:
        errs.append("数量不是 24：%d" % len(figs))
    seen_markers = {}
    for qid, svg in figs.items():
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as ex:
            errs.append("%s SVG 不合法：%s" % (qid, ex))
            continue
        if root.tag.split("}")[-1] != "svg" or not (root.attrib.get("viewBox") or "").strip():
            errs.append("%s 缺 viewBox" % qid)
        if re.search(r"https?://", svg.replace('xmlns="http://www.w3.org/2000/svg"', "")):
            errs.append("%s 引用外网" % qid)
        if re.search(r"#[0-9a-fA-F]{3,8}\b|rgb\(|fill=\"(?!none|currentColor)", svg):
            errs.append("%s 出现非 currentColor 颜色" % qid)
        for mid in re.findall(r'marker id="([^"]+)"', svg):
            if not mid.startswith("b4c_"):
                errs.append("%s marker 前缀不对：%s" % (qid, mid))
            if mid in seen_markers:
                errs.append("marker 重复：%s（%s / %s）" % (mid, seen_markers[mid], qid))
            seen_markers[mid] = qid
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            if ref not in re.findall(r'marker id="([^"]+)"', svg):
                errs.append("%s marker 引用无定义：%s" % (qid, ref))
    return errs


def check_questions(figs):
    """只读核对 questions.json：ID 是否存在、当前是否已有 figure。"""
    qpath = os.path.join(HERE, "..", "data", "questions.json")
    if not os.path.exists(qpath):
        return ["未找到 data/questions.json，跳过 ID 核对"]
    with open(qpath, encoding="utf-8") as fh:
        by_id = {q["id"]: q for q in json.load(fh)}
    notes = []
    for qid in figs:
        q = by_id.get(qid)
        if q is None:
            notes.append("%s 不存在！" % qid)
        elif q.get("figure"):
            notes.append("%s 已有 figure，整合前请复核" % qid)
    return notes


def apply_to_questions(out):
    """把本组 figure 写入 ../data/questions.json（只加/更新 figure 字段）。"""
    qpath = os.path.join(HERE, "..", "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    for qid, svg in out.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("applied", len(out), "figures ->", qpath)


if __name__ == "__main__":
    figs = build()
    errs = validate(figs)
    for qid, svg in figs.items():
        texts = re.findall(r">([^<]+)</text>", svg)
        print(qid, len(svg), " ".join(texts))
    print("total", len(figs))
    for note in check_questions(figs):
        print("NOTE", note)
    if errs:
        print("VALIDATE FAIL")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("VALIDATE OK")
    if "--apply" in sys.argv:
        apply_to_questions(figs)
    else:
        print("dry-run only; pass --apply to write figure fields")
