#!/usr/bin/env python3
"""P1 补图批次10 D组：地理4 + 生物4 + 科学4 + 化学3 = 15题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划，
待判风向/锋面类型/构造名称不画箭头不标注；比例/染色体根数等可能
泄漏答案的量一律不按真实数量绘制并注明示意。
currentColor + viewBox，marker id 前缀 b10d_ 且逐题唯一；
无外链、无 script/image/foreignObject/use。字号统一 15-18。

选题：Mac 公开仓 data/questions.json 只读核对（2026-12-28），
15题当前均无 figure、选项亦无图。预筛排除：图即答案（沙丘迎风/
背风判别、曲线趋势结论、概念判别下列/属于）、按比例可量出答案、
纯文字常识；入选均为给定数据/场景/实验装置可画、待求留？的题。
跨学科同题干2题：cns_j104_q4=cnp_053_q4、cnk_j035_q3=cns_j064_q4，
其余13题全库无同题干。

用法：
    python3 fig_batch10_d.py                  # 干跑：打印清单并校验
    python3 fig_batch10_d.py --preview preview_d.html
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0")


class Fig:
    """420x300 教学示意画布；每题一个 marker，id 全批唯一。"""

    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.mid = "b10d_" + qid.replace("_", "")
        self.b = ['<defs><marker id="%s" markerUnits="userSpaceOnUse" '
                  'markerWidth="10" markerHeight="10" '
                  'refX="8" refY="5" orient="auto">'
                  '<path d="M0,1 L9,5 L0,9 Z" fill="currentColor"/>'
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

    def waves(self, x1, x2, y, step=34, amp=5):
        pts = []
        x = x1
        while x <= x2:
            pts.append((x, y + (amp if (len(pts) % 2) else -amp)))
            x += step / 2
        self.curve(pts, sw=2.0)

    def north(self, x, y):
        self.arr((x, y + 16), (x, y - 14), sw=2.2)
        self.t(x, y - 24, "北", 15)

    def done(self):
        body = "".join(self.b[1:])
        defs = self.b[0] if "marker-end" in body else ""
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" '
                'role="img">%s%s</svg>'
                % (n(self.w), n(self.h), defs, body))


# ---------------------------------------------------------------- 地理 4


def f_cng_h050_q2():
    f = Fig("cng_h050_q2")
    f.t(210, 32, "某地区铁路网（示意）", 17)
    f.path([(70, 66), (210, 52), (336, 84), (350, 186), (238, 220),
            (94, 208), (56, 132)], close=True, fill_op=0.07)
    # 铁路线仅示意走向，长度不表示2000千米
    f.path([(84, 196), (168, 128), (252, 104), (336, 92)], sw=2.6)
    f.path([(120, 70), (176, 138), (214, 212)], sw=2.6)
    f.path([(84, 104), (196, 160), (322, 178)], sw=2.6)
    for x, y in ((168, 128), (196, 160), (252, 104)):
        f.circ(x, y, 6, fill_op=0.22, sw=2.0)
    f.t(210, 248, "面积4万平方千米·铁路总长2000千米", 15)
    f.t(210, 280, "铁路网密度 = ？千米/百平方千米", 15)
    return f.done()


def f_cng_h065_q3():
    f = Fig("cng_h065_q3")
    f.t(210, 32, "某地岩层分布（俯视示意）", 17)
    # 平面俯视五条带：只呈现自中心向两翼依次变新这一给定关系，
    # 不画剖面弯曲/拱起/地形起伏，构造与地貌均为待判项，不标注
    for x, op in ((66, 0.06), (123.6, 0.16), (181.2, 0.28),
                  (238.8, 0.16), (296.4, 0.06)):
        f.rect(x, 68, 57.6, 140, fill_op=op, sw=2.0)
    f.rect(66, 68, 288, 140, sw=2.6)
    f.t(95, 130, "两翼", 15)
    f.t(95, 154, "较新", 15)
    f.t(210, 130, "中心", 15)
    f.t(210, 154, "较老", 15)
    f.t(325, 130, "两翼", 15)
    f.t(325, 154, "较新", 15)
    f.t(210, 238, "自中心向两翼依次变新", 15)
    f.t(210, 272, "未经长期外力侵蚀，该处构造及一般地貌 = ？", 16)
    return f.done()

def f_cng_h071_q3():
    f = Fig("cng_h071_q3")
    f.t(210, 32, "南半球纬度带（示意）", 17)
    # 只画纬度带位置，不画风向箭头：盛行风向为待判项
    for y, lab in ((76, "赤道 0°"), (128, "30°S"), (196, "60°S"),
                   (244, "南极")):
        f.ln((72, y), (316, y), sw=2.4 if y in (128, 196) else 1.8,
             dash=(y == 76))
        f.t(326, y + 6, lab, 15, anchor="start")
    f.rect(72, 128, 244, 68, fill_op=0.12, sw=0)
    f.qmark(210, 162, 17)
    f.t(150, 104, "低纬度", 15)
    f.t(150, 224, "高纬度", 15)
    f.north(44, 84)
    f.t(196, 282, "30°S–60°S 盛行风向 = ？", 16)
    return f.done()


def f_cng_h069_q3():
    f = Fig("cng_h069_q3")
    f.t(210, 32, "江淮地区初夏（示意）", 17)
    # 梅雨阴雨为题干给定天气；不画冷暖气团箭头，锋面类型为待判项
    for cx, cy, rx in ((150, 96, 58), (216, 82, 66), (282, 98, 54)):
        f.ell(cx, cy, rx, 26, fill_op=0.12)
    for x in range(108, 330, 30):
        f.ln((x, 136), (x - 10, 166), sw=2.2)
        f.ln((x + 12, 172), (x + 2, 202), sw=2.2)
    f.ln((56, 224), (364, 224), sw=2.6)
    for i in range(8):
        x = 76 + i * 38
        f.ln((x, 224), (x - 10, 238), sw=1.8)
    f.t(210, 256, "梅雨天气·阴雨连绵", 15)
    f.t(210, 284, "主要与哪种锋面有关 = ？", 16)
    return f.done()


# ---------------------------------------------------------------- 生物 4


def f_cnb_h037_q3():
    f = Fig("cnb_h037_q3")
    f.t(210, 32, "Aa个体连续自交（示意）", 17)
    stages = ((66, "Aa"), (158, "F1"), (250, "F2"), (342, "F3"))
    for cx, lab in stages:
        f.box(cx, 138, 68, 84, None)
        f.t(cx, 128, lab, 17)
    f.t(66, 158, "亲代", 15)
    f.t(342, 158, "杂合子？", 15)
    for (cx1, _), (cx2, _) in zip(stages, stages[1:]):
        f.arr((cx1 + 36, 138), (cx2 - 36, 138), sw=2.6)
        f.t((cx1 + cx2) / 2, 86, "自交", 15)
    f.t(210, 226, "连续自交3代", 15)
    f.t(210, 262, "F3中杂合子所占比例 = ？", 16)
    return f.done()


def f_cnb_h047_q4():
    f = Fig("cnb_h047_q4")
    f.t(210, 32, "DNA分子复制（示意）", 17)
    # 双螺旋示意：碱基对根数不代表100对，不标胞嘧啶个数
    left, right = [], []
    for i in range(13):
        y = 64 + i * 13
        s = math.sin(i * 0.85) * 34
        left.append((140 + s, y))
        right.append((140 - s, y))
        if i % 2 == 0:
            f.ln((140 + s, y), (140 - s, y), sw=1.8, op=0.65)
    f.curve(left, sw=2.6)
    f.curve(right, sw=2.6)
    f.t(140, 248, "100个碱基对", 15)
    f.t(140, 274, "其中A有30个", 15)
    f.arr((212, 138), (252, 138), sw=2.8)
    f.t(232, 116, "复制", 15)
    f.box(324, 138, 128, 96, None)
    f.t(324, 120, "连续复制3次", 15)
    f.t(324, 152, "需游离胞嘧啶", 15)
    f.t(324, 178, "脱氧核苷酸？个", 15)
    return f.done()


def f_cnb_h120_q3():
    f = Fig("cnb_h120_q3")
    f.t(210, 32, "体细胞杂交（示意）", 17)
    # 染色体短棒仅示意，不按20/18条绘制，防数出总数
    for cx, name, cnt in ((88, "白菜", "体细胞20条"), (220, "甘蓝", "体细胞18条")):
        f.circ(cx, 132, 52, fill_op=0.06)
        f.circ(cx, 132, 30, fill_op=0.10, sw=2.0)
        for dx, dy, a in ((-12, -10, 30), (11, -11, -25), (-13, 10, -40),
                          (12, 11, 45)):
            ddx = 6 * math.cos(math.radians(a))
            ddy = 6 * math.sin(math.radians(a))
            f.ln((cx + dx - ddx, 132 + dy - ddy),
                 (cx + dx + ddx, 132 + dy + ddy), sw=3.4)
        f.t(cx, 212, name, 16)
        f.t(cx, 238, cnt, 15)
    f.t(154, 140, "＋", 18)
    f.arr((280, 132), (312, 132), sw=2.8)
    f.t(296, 108, "融合", 15)
    f.circ(356, 132, 40, fill_op=0.08, dash=True)
    f.t(356, 138, "？", 17)
    f.t(356, 212, "杂种植株", 15)
    f.t(356, 238, "体细胞？条", 15)
    f.t(210, 278, "杂种植株体细胞染色体 = ？条", 15)
    return f.done()


def f_cnb_h128_q2():
    f = Fig("cnb_h128_q2")
    f.t(210, 32, "PCR扩增DNA（示意）", 17)
    # 离心管示意，不画倍增树，防数出分子数
    f.path([(150, 84), (270, 84), (238, 216), (210, 232), (182, 216)],
           close=True, fill_op=0.07)
    f.rect(140, 66, 140, 18, fill_op=0.16, rx=6)
    f.path([(168, 150), (252, 150), (238, 214), (210, 228), (182, 214)],
           close=True, fill_op=0.14, sw=0)
    f.waves(180, 240, 150, step=30, amp=3)
    f.t(210, 192, "反应液", 15)
    f.t(92, 116, "起始1个", 15)
    f.t(92, 144, "DNA分子", 15)
    f.arc(332, 136, 42, 60, 330, sw=2.6, arrow=True)
    f.t(332, 130, "5个", 15)
    f.t(332, 152, "循环", 15)
    f.t(210, 262, "理论上得到的DNA分子数 = ？", 16)
    return f.done()


# ---------------------------------------------------------------- 科学 4


def f_cns_j012_q4():
    f = Fig("cns_j012_q4")
    f.t(210, 32, "地球与赤道（示意）", 17)
    cx, cy, r = 154, 152, 84
    f.circ(cx, cy, r, fill_op=0.06)
    f.ell(cx, cy, r, 26, sw=2.0, dash=True)
    f.dot(cx, cy, 4)
    # 半径线斜向右上至(216.4,95.8)，引线向右外引出标注，避开圆周
    ex = cx + r * math.cos(math.radians(-42))
    ey = cy + r * math.sin(math.radians(-42))
    f.ln((cx, cy), (ex, ey), sw=2.6)
    f.ln((ex, ey), (266, 108), sw=1.8, dash=True)
    f.t(272, 102, "平均半径", 15, anchor="start")
    f.t(272, 126, "约6371 km", 15, anchor="start")
    f.t(130, 172, "赤道", 15)
    f.t(210, 272, "赤道周长约？万千米", 16)
    return f.done()

def f_cns_j069_q4():
    f = Fig("cns_j069_q4")
    f.t(210, 32, "楼房对地面的压强（示意）", 16)
    f.rect(160, 62, 140, 116, fill_op=0.10)
    for row in range(3):
        for col in range(3):
            f.rect(178 + col * 40, 80 + row * 34, 24, 20, fill_op=0.18,
                   sw=1.8)
    f.rect(136, 178, 188, 20, fill_op=0.20)
    f.ln((52, 198), (368, 198), sw=2.8)
    for i in range(9):
        x = 68 + i * 36
        f.ln((x, 198), (x - 10, 212), sw=1.8)
    f.arr((110, 92), (110, 168), sw=3.0)
    f.t(110, 72, "压力", 15)
    f.t(52, 134, "6×10⁶ N", 15)
    # 接触宽度用双向尺寸线表示，两端竖短线标界
    f.arr((230, 232), (136, 232), sw=2.0)
    f.arr((230, 232), (324, 232), sw=2.0)
    f.ln((136, 226), (136, 238), sw=2.0)
    f.ln((324, 226), (324, 238), sw=2.0)
    f.t(230, 258, "接触面积200 m²", 15)
    f.t(210, 286, "对地面的压强 = ？Pa", 16)
    return f.done()

def f_cns_j104_q4():
    f = Fig("cns_j104_q4")
    f.t(210, 32, "金属块吸热升温（示意）", 17)
    f.rect(120, 86, 150, 76, fill_op=0.16, rx=6)
    f.t(195, 118, "金属块", 16)
    f.t(195, 144, "0.5 kg", 15)
    for x in (150, 195, 240):
        f.arr((x, 206), (x, 174), sw=2.6)
    f.t(88, 196, "加热", 15)
    f.t(195, 234, "吸收热量4.6×10³ J", 15)
    # 温度计：液柱高度仅示意，不表示升温数值比例
    f.rect(322, 56, 22, 114, fill_op=0.08, rx=10)
    f.circ(333, 172, 18, fill_op=0.20)
    f.rect(329, 92, 8, 80, fill_op=0.35, sw=0)
    f.t(333, 224, "升高20 ℃", 15)
    f.t(210, 274, "比热容 = ？J/(kg·℃)", 15)
    return f.done()

def f_cns_j106_q4():
    f = Fig("cns_j106_q4")
    f.t(210, 32, "电热水壶工作（示意）", 17)
    # 壶身与壶嘴、壶把
    f.path([(150, 104), (262, 104), (276, 216), (136, 216)], close=True,
           fill_op=0.08)
    f.rect(178, 84, 56, 20, fill_op=0.16, rx=6)
    f.path([(262, 122), (312, 96), (300, 140), (268, 152)], close=True,
           fill_op=0.10)
    f.path([(148, 118), (114, 132), (114, 182), (138, 200)], sw=2.6)
    # 电热丝折线（发热为题干给定）
    pts = [(162 + i * 13, 196 + (9 if i % 2 else -9)) for i in range(8)]
    f.curve(pts, sw=2.4)
    f.t(206, 148, "额定功率800 W", 15)
    f.ln((84, 232), (330, 232), sw=2.6)
    f.t(206, 258, "正常工作5 min", 15)
    f.t(210, 286, "电热丝产生的热量 = ？J", 16)
    return f.done()


# ---------------------------------------------------------------- 化学 3


def f_cnk_j035_q3():
    f = Fig("cnk_j035_q3")
    f.t(210, 32, "配制氯化钠溶液（示意）", 17)
    f.path([(196, 92), (206, 228), (330, 228), (340, 92)], sw=2.6)
    f.path([(203, 146), (333, 146), (330, 226), (206, 226)],
           close=True, fill_op=0.12, sw=0)
    f.waves(214, 322, 146)
    f.t(268, 192, "溶液100 g", 15)
    f.t(268, 218, "质量分数10%", 15)
    # 称量皿中食盐堆大小仅示意，不表示待求克数
    f.path([(56, 196), (152, 196), (132, 222), (76, 222)], close=True,
           fill_op=0.10)
    f.path([(76, 196), (104, 168), (132, 196)], close=True, fill_op=0.22)
    f.t(104, 248, "氯化钠？克", 15)
    f.arr((150, 150), (192, 128), sw=2.6, dash=True)
    f.t(210, 280, "需要氯化钠 = ？克", 16)
    return f.done()


def f_cnk_h053_q3():
    f = Fig("cnk_h053_q3")
    f.t(210, 32, "稀盐酸的pH（示意）", 17)
    f.path([(150, 84), (162, 232), (300, 232), (312, 84)], sw=2.6)
    f.path([(158, 140), (304, 140), (300, 230), (162, 230)],
           close=True, fill_op=0.12, sw=0)
    f.waves(168, 294, 140)
    f.t(231, 180, "稀盐酸", 16)
    f.t(231, 208, "常温", 15)
    f.t(84, 116, "氢离子浓度", 15)
    f.t(84, 144, "1×10⁻⁵ mol/L", 15)
    f.t(84, 184, "强酸完全电离", 15)
    f.t(84, 212, "忽略水的电离", 15)
    f.t(210, 272, "pH = ？", 17)
    return f.done()


def f_cnk_h081_q3():
    f = Fig("cnk_h081_q3")
    f.t(210, 32, "某烃完全燃烧（示意）", 17)
    # 燃烧瓶—导管—集气瓶；不画烃分子结构，防数出碳原子数
    f.circ(104, 168, 52, fill_op=0.07)
    f.rect(88, 96, 32, 26, fill_op=0.12)
    f.curve([(104, 196), (90, 176), (104, 150), (118, 176), (104, 196)],
            sw=2.4, fill_op=0.28)
    f.t(104, 244, "某烃1 mol", 15)
    f.path([(120, 104), (216, 104), (216, 128)], sw=2.6)
    f.path([(180, 128), (188, 228), (288, 228), (296, 128)], sw=2.6)
    f.t(238, 172, "二氧化碳", 15)
    f.t(238, 200, "88 g", 16)
    f.t(362, 100, "相对分子", 15)
    f.t(362, 124, "质量按44", 15)
    f.t(210, 278, "该烃分子中碳原子数 = ？", 16)
    return f.done()

FIGURES = {
    "cng_h050_q2": f_cng_h050_q2,
    "cng_h065_q3": f_cng_h065_q3,
    "cng_h071_q3": f_cng_h071_q3,
    "cng_h069_q3": f_cng_h069_q3,
    "cnb_h037_q3": f_cnb_h037_q3,
    "cnb_h047_q4": f_cnb_h047_q4,
    "cnb_h120_q3": f_cnb_h120_q3,
    "cnb_h128_q2": f_cnb_h128_q2,
    "cns_j012_q4": f_cns_j012_q4,
    "cns_j069_q4": f_cns_j069_q4,
    "cns_j104_q4": f_cns_j104_q4,
    "cns_j106_q4": f_cns_j106_q4,
    "cnk_j035_q3": f_cnk_j035_q3,
    "cnk_h053_q3": f_cnk_h053_q3,
    "cnk_h081_q3": f_cnk_h081_q3,
}

# 预览用题干/答案（抄自 Mac 题库，仅供预览核对，不进 SVG）
META = {
    'cng_h050_q2': ('geography', '某地区面积 4 万平方千米，铁路总长 2000 千米。该地区铁路网密度是多少千米/百平方千米？', '5'),
    'cng_h065_q3': ('geography', '某地岩层自中心向两翼依次变新（未经长期外力侵蚀），该处的构造及一般地貌是？', 'A 背斜，地貌上常为山岭'),
    'cng_h071_q3': ('geography', '南半球 30°S–60°S 之间的盛行风向是？', 'C 西北风'),
    'cng_h069_q3': ('geography', '我国江淮地区初夏的梅雨天气，主要与哪种锋面有关？', 'A 准静止锋'),
    'cnb_h037_q3': ('biology', '基因型为 Aa 的个体连续自交 3 代，F3 中杂合子所占的比例是多少？请用分数表示。', '1/8'),
    'cnb_h047_q4': ('biology', '某 DNA 分子含 100 个碱基对，其中腺嘌呤（A）有 30 个。该 DNA 连续复制 3 次，共需要游离的胞嘧啶脱氧核苷酸多少个？', '490'),
    'cnb_h120_q3': ('biology', '白菜（体细胞含 20 条染色体）与甘蓝（体细胞含 18 条染色体）进行体细胞杂交，所得杂种植株的体细胞含有多少条染色体？', '38'),
    'cnb_h128_q2': ('biology', '用 PCR 扩增 DNA，起始只有 1 个 DNA 分子，经过 5 个循环后，理论上得到的 DNA 分子数是多少？', '32'),
    'cns_j012_q4': ('science', '地球平均半径约为 6371 km，赤道周长约为多少万千米？（取整数，只填数值）', '4'),
    'cns_j069_q4': ('science', '一栋楼房对地基的压力为 6×10⁶ N，基础与地面的接触面积为 200 m²，对地面的压强是多少 Pa？（只填数值）', '30000'),
    'cns_j104_q4': ('science', '质量为 0.5 kg 的某金属吸收 4.6×10³ J 的热量后温度升高 20 ℃，它的比热容是多少 J/(kg·℃)？（只填数值）', '460'),
    'cns_j106_q4': ('science', '一只额定功率为 800 W 的电热水壶（可看作纯电阻）正常工作 5 min，电流通过电热丝产生的热量是多少 J？（只填数值）', '240000'),
    'cnk_j035_q3': ('chemistry', '要配制 100 g 质量分数为 10% 的氯化钠溶液，需要氯化钠多少克？', '10'),
    'cnk_h053_q3': ('chemistry', '常温下某稀盐酸的氢离子浓度为 1×10 的 -5 次方 mol/L，按强酸完全电离、并忽略水的电离，pH 是多少？', '5'),
    'cnk_h081_q3': ('chemistry', '某烃 1 mol 完全燃烧，生成二氧化碳 88 g。二氧化碳的相对分子质量按 44。该烃分子中碳原子数是多少？', '2'),
}

# 答案泄漏词：不得出现在对应 SVG 中（带语境，避免与题干给定数误撞）
ANSWER_TOKENS = {
    'cng_h050_q2': ('密度 = 5', '5千米/百平方'),
    'cng_h065_q3': ('背斜', '向斜', '山岭', '谷地'),
    'cng_h071_q3': ('西北风', '西南风', '东南风', '东北风', '西风带'),
    'cng_h069_q3': ('准静止', '冷锋', '暖锋', '台风', '势均力敌'),
    'cnb_h037_q3': ('1/8', '八分之一'),
    'cnb_h047_q4': ('490',),
    'cnb_h120_q3': ('38条', '= 38'),
    'cnb_h128_q2': ('32个', '数 = 32'),
    'cns_j012_q4': ('约4万', '4万千米', '周长4'),
    'cns_j069_q4': ('30000', '3万Pa'),
    'cns_j104_q4': ('460',),
    'cns_j106_q4': ('240000', '2.4×10'),
    'cnk_j035_q3': ('钠 = 10', '钠10克', '需要10'),
    'cnk_h053_q3': ('pH = 5', 'pH5', 'pH＝5'),
    'cnk_h081_q3': ('2个碳', '碳原子数2', '数 = 2'),
}

EXPECTED = {"geography": 4, "biology": 4, "science": 4, "chemistry": 3}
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
        for tok in ANSWER_TOKENS.get(qid, ()):
            if tok in svg:
                problems.append("%s: 疑似泄漏答案词「%s」" % (qid, tok))
        if "？" not in svg:
            problems.append("%s: 缺待求「？」" % qid)
        ids = re.findall(r'id="([^"]+)"', svg)
        for i in ids:
            if not i.startswith("b10d_"):
                problems.append("%s: id %s 无 b10d_ 前缀" % (qid, i))
        marker_ids += ids
        for m in re.finditer(r'marker-end="url\(#([^)]+)\)"', svg):
            if m.group(1) not in ids:
                problems.append("%s: marker 引用 %s 未定义" % (qid, m.group(1)))
        for el in root.iter():
            for attr in ("x", "cx", "x1", "x2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vw + 2):
                    problems.append("%s: %s=%s 横向越界" % (qid, attr, el.get(attr)))
            for attr in ("y", "cy", "y1", "y2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vh + 2):
                    problems.append("%s: %s=%s 纵向越界" % (qid, attr, el.get(attr)))
            if el.tag.endswith("text") and el.text:
                size = float(el.get("font-size", 16))
                if not (15 <= size <= 18):
                    problems.append("%s: 文本「%s」字号 %s 不在15-18"
                                    % (qid, el.text, size))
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
        for d in re.findall(r'\bd="([^"]+)"', svg):
            nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', d)]
            if nums and (max(nums) > max(vw, vh) + 2 or min(nums) < -2):
                problems.append("%s: path 坐标可能越界 %s" % (qid, d[:60]))
    dup = [i for i in set(marker_ids) if marker_ids.count(i) > 1]
    if dup:
        problems.append("marker id 重复: %s" % dup)
    if len(FIGURES) != 15:
        problems.append("题数 %d != 15" % len(FIGURES))
    if set(META) != set(FIGURES):
        problems.append("META 与 FIGURES id 不一致")
    if set(ANSWER_TOKENS) != set(FIGURES):
        problems.append("ANSWER_TOKENS 与 FIGURES id 不一致")
    counts = Counter(META[q][0] for q in FIGURES)
    if dict(counts) != EXPECTED:
        problems.append("学科构成 %s != %s" % (dict(counts), EXPECTED))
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
           '<title>补图批次10 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次10 D组 · 地理/生物/科学/化学 15题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    print("批次10 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b10d_ 前缀且唯一、坐标/文本不越界、"
          "每题含待求？、ANSWER_TOKENS 无泄漏、构成4/4/4/3。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
