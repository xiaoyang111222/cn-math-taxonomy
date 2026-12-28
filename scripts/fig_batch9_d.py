#!/usr/bin/env python3
"""P1 补图批次9 D组：地理7 + 生物7 + 科学7 + 化学4 = 25题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划，
方向（自转/偏转/风向/季风）按题干给定绘制、待判方向不画箭头；
比例/液面/电子数等可能泄漏答案的量一律不按真实比例并注明示意。
currentColor + viewBox，marker id 前缀 b9d_ 且逐题唯一；
无外链、无 script/image/foreignObject/use。字号统一 15-18。

选题：Mac 公开仓 data/questions.json / topics.json 只读核对
（2026-12-28，题库17856题），25题当前均无 figure。
预筛排除：图即答案、概念判别（下列/属于/正确的是等）、纯文字常识；
入选均为给定数据/场景/实验装置可画、待求留？的题。
跨学科同题干4题：cng_j035_q3=cns_j077_q3、cns_j002_q4=cnp_001_q4、
cns_j105_q2=cnp_074_q2、cns_j121_q2=cnp_092_q1，其余21题全库无同题干。

用法：
    python3 fig_batch9_d.py                  # 干跑：打印清单并校验
    python3 fig_batch9_d.py --preview preview_d.html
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
        self.mid = "b9d_" + qid.replace("_", "")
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


# ---------------------------------------------------------------- 地理 7


def f_cng_h034_q2():
    f = Fig("cng_h034_q2")
    f.t(210, 32, "某区域人口与面积（示意）", 17)
    f.path([(70, 76), (210, 58), (330, 92), (348, 190), (240, 226),
            (96, 214), (58, 140)], close=True, fill_op=0.07)
    for x, y in ((130, 120), (190, 104), (258, 124), (150, 176),
                 (224, 168), (292, 176)):
        f.circ(x, y, 9, fill_op=0.18, sw=2.0)
        f.dot(x, y - 1, 2.6)
    f.t(210, 254, "面积2.5万平方千米·人口500万", 15)
    f.t(210, 282, "人口密度 = ？人/平方千米", 16)
    return f.done()


def f_cng_h036_q3():
    f = Fig("cng_h036_q3")
    f.t(210, 32, "某城市人口迁移（示意）", 17)
    f.box(210, 140, 150, 104, None)
    for x, h in ((168, 56), (204, 78), (240, 44)):
        f.rect(x, 188 - h, 26, h, fill_op=0.16)
    f.t(210, 214, "年初总人口400万", 15)
    f.arr((52, 96), (128, 116), sw=2.8)
    f.t(78, 78, "迁入12万", 15)
    f.arr((292, 116), (368, 96), sw=2.8)
    f.t(342, 78, "迁出4万", 15)
    f.t(210, 256, "全年迁入与迁出如图所示", 15)
    f.t(210, 284, "当年人口净迁入率 = ？%", 16)
    return f.done()


def f_cng_h041_q2():
    f = Fig("cng_h041_q2")
    f.t(210, 32, "某国城镇人口（示意）", 17)
    # 两框等大，不按比例绘制，防量读城镇化水平
    for cx, name, val in ((112, "总人口", "1.2亿"),
                          (308, "城镇人口", "7200万")):
        f.box(cx, 138, 168, 112, None)
        f.t(cx, 118, name, 17)
        f.t(cx, 156, val, 17)
    f.t(210, 232, "两框大小不表示比例", 15)
    f.t(210, 268, "城镇化水平 = ？%", 17)
    return f.done()


def f_cng_h056_q1():
    f = Fig("cng_h056_q1")
    f.t(210, 32, "从北极上空俯视（示意）", 17)
    cx, cy = 210, 152
    for r in (88, 60, 32):
        f.circ(cx, cy, r, sw=2.0, fill_op=0.04 if r == 88 else None)
    for a in range(0, 360, 45):
        f.ln((cx, cy), (cx + 88 * math.cos(math.radians(a)),
                        cy + 88 * math.sin(math.radians(a))), sw=1.8, op=0.6)
    f.dot(cx, cy, 5)
    # 北极标签移至球外右侧，虚引线指向极点，避开内纬圈与经线
    f.ln((cx + 8, cy - 4), (318, 140), sw=1.8, dash=True)
    f.t(342, 146, "北极", 15)
    # 不画旋转箭头：方向为待判项
    f.qmark(352, 84, 16)
    f.t(210, 272, "地球自转的方向 = ？", 17)
    return f.done()


def f_cng_h060_q4():
    f = Fig("cng_h060_q4")
    f.t(210, 32, "南半球气流运动（示意）", 17)
    f.ln((56, 72), (364, 72), sw=2.6)
    f.t(210, 60, "赤道（北）", 15)
    f.ln((56, 228), (364, 228), sw=2.0, dash=True)
    f.t(210, 252, "高纬度（南）", 15)
    # 只画题干给定的初始运动（自南向北），偏转后方向不画；
    # ？置于箭头顶端上方居中，不暗示左右偏转
    f.arr((210, 214), (210, 118), sw=3.0)
    f.t(128, 164, "初始运动", 15)
    f.t(128, 190, "自南向北", 15)
    f.qmark(210, 92, 16)
    f.t(234, 98, "偏转后风向", 15, anchor="start")
    f.t(210, 284, "经偏转后形成的风向 = ？", 16)
    return f.done()


def f_cng_h013_q3():
    f = Fig("cng_h013_q3")
    f.t(210, 32, "北半球高空等压线（示意）", 17)
    for y in (92, 140, 188):
        f.curve([(56, y), (150, y - 10), (270, y + 10), (364, y)], sw=2.6)
    f.t(96, 78, "等压线", 15)
    # 不画风向箭头：与等压线的关系为待判项；？置于上、中等压线之间空白
    f.qmark(210, 116, 17)
    f.t(210, 238, "高空风向与等压线", 15)
    f.t(210, 268, "二者的关系 = ？", 16)
    return f.done()


def f_cng_j035_q3():
    f = Fig("cng_j035_q3")
    f.t(210, 32, "夏季风与我国东部（示意）", 16)
    # 西陆东海教学示意，无具体海岸线/国界；不画雨滴（降水为待判结论）
    f.path([(44, 60), (196, 60), (182, 140), (198, 232), (44, 232)],
           close=True, fill_op=0.10)
    f.t(118, 130, "陆地", 16)
    f.t(118, 162, "我国东部", 15)
    f.t(312, 130, "海洋", 16)
    f.waves(248, 372, 196)
    f.waves(248, 372, 216)
    # 夏季风由海洋吹向陆地为题干给定，微倾为东南→西北
    f.arr((348, 112), (232, 72), sw=3.0)
    f.t(306, 70, "夏季风", 15)
    f.north(388, 84)
    f.t(210, 260, "夏季风从海洋吹向陆地", 15)
    f.t(210, 284, "使我国东部 = ？", 16)
    return f.done()


# ---------------------------------------------------------------- 生物 7


def f_cnb_h036_q3():
    f = Fig("cnb_h036_q3")
    f.t(210, 32, "豌豆杂交实验（示意）", 17)
    # 高茎/矮茎植株高度差为题干给定性状，不标F2各表现型株数
    for cx, h, lab in ((92, 96, "纯种高茎"), (196, 48, "矮茎")):
        f.ln((cx, 176), (cx, 176 - h), sw=3.0)
        for dy in (0.35, 0.65, 0.95):
            y = 176 - h * dy
            f.ell(cx - 16, y, 15, 7, fill_op=0.18, sw=1.8)
            f.ell(cx + 16, y, 15, 7, fill_op=0.18, sw=1.8)
        f.t(cx, 202, lab, 15)
    f.t(144, 118, "×", 18)
    f.arr((244, 140), (282, 140), sw=2.8)
    f.box(336, 140, 104, 84, None)
    f.t(336, 128, "F1自交", 15)
    f.t(336, 156, "F2共2000株", 15)
    f.ln((56, 232), (364, 232), sw=2.2)
    f.t(210, 260, "F2理论比 3∶1", 16)
    f.t(210, 288, "其中矮茎约？株", 16)
    return f.done()


def f_cnb_h040_q3():
    f = Fig("cnb_h040_q3")
    f.t(210, 32, "动物细胞染色体（示意）", 17)
    f.circ(128, 146, 76, fill_op=0.06)
    # 体细胞8条染色体为题干给定，散布不配对，防数出四分体个数
    rods = ((92, 104, 30), (140, 96, -20), (176, 122, 55), (104, 150, -45),
            (152, 148, 15), (84, 190, 20), (132, 194, -35), (170, 176, 40))
    for x, y, a in rods:
        dx, dy = 13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a))
        f.ln((x - dx, y - dy), (x + dx, y + dy), sw=5.0)
    f.t(128, 244, "体细胞含8条染色体", 15)
    f.arr((218, 146), (258, 146), sw=2.8)
    f.box(330, 146, 116, 96, None)
    f.t(330, 126, "初级精母细胞", 15)
    f.t(330, 160, "四分体？个", 16)
    f.t(210, 282, "其初级精母细胞中四分体 = ？", 15)
    return f.done()


def f_cnb_h043_q3():
    f = Fig("cnb_h043_q3")
    f.t(210, 32, "红绿色盲遗传（示意）", 17)
    for cx, who, geno in ((118, "母亲（携带者）", "XBXb"),
                          (302, "父亲（色觉正常）", "XBY")):
        f.circ(cx, 96, 20, fill_op=0.10)
        f.ln((cx, 118), (cx, 162), sw=3.0)
        f.ln((cx, 132), (cx - 28, 156), sw=2.6)
        f.ln((cx, 132), (cx + 28, 156), sw=2.6)
        f.t(cx, 192, who, 15)
        f.t(cx, 220, geno, 16)
    f.ln((138, 140), (282, 140), sw=2.0, dash=True)
    f.t(210, 256, "生出一个色盲男孩的概率", 15)
    f.t(210, 284, "占全部子女 = ？", 16)
    return f.done()


def f_cnb_h057_q3():
    f = Fig("cnb_h057_q3")
    f.t(210, 32, "小麦花药离体培养（示意）", 16)
    # 麦穗示意
    f.ln((84, 216), (84, 108), sw=3.0)
    for i in range(5):
        y = 196 - i * 20
        f.ell(66, y, 16, 8, fill_op=0.18, sw=1.8)
        f.ell(102, y - 8, 16, 8, fill_op=0.18, sw=1.8)
    f.t(84, 244, "普通小麦", 15)
    f.t(84, 270, "体细胞42条染色体", 15)
    f.arr((128, 150), (168, 150), sw=2.8)
    f.t(148, 132, "花药", 15)
    f.ell(216, 176, 44, 18, fill_op=0.10)
    f.ln((172, 176), (260, 176), sw=2.4)
    for x in (192, 216, 240):
        f.dot(x, 168, 4)
    f.t(216, 214, "离体培养", 15)
    f.arr((268, 150), (306, 150), sw=2.8)
    f.ln((344, 216), (344, 150), sw=3.0)
    f.ell(326, 146, 17, 8, fill_op=0.18, sw=1.8)
    f.ell(362, 134, 17, 8, fill_op=0.18, sw=1.8)
    f.t(344, 244, "单倍体植株", 15)
    f.t(344, 270, "体细胞？条", 15)
    return f.done()


def f_cnb_h094_q4():
    f = Fig("cnb_h094_q4")
    f.t(210, 32, "岛上动物种群（示意）", 17)
    f.ell(210, 142, 150, 66, fill_op=0.08)
    f.waves(84, 336, 222)
    for x, y in ((140, 130), (196, 112), (258, 132), (172, 162),
                 (236, 164)):
        f.ell(x, y, 20, 9, fill_op=0.18, sw=2.0)
        f.dot(x - 12, y - 2, 2.6)
    f.t(210, 96, "年初2000只", 15)
    f.t(112, 258, "出生260·死亡140", 15)
    f.t(308, 258, "迁出20·无迁入", 15)
    f.t(210, 288, "这一年的增长率 = ？个百分点", 15)
    return f.done()


def f_cnb_h115_q3():
    f = Fig("cnb_h115_q3")
    f.t(210, 32, "平板划线法（示意）", 17)
    cx, cy, r = 150, 152, 84
    f.circ(cx, cy, r, fill_op=0.05)
    f.circ(cx, cy, r - 10, sw=1.8)
    # 4个划线区域为题干给定，区内折线示意划线
    f.ln((cx, cy - r + 10), (cx, cy + r - 10), sw=1.8, dash=True)
    f.ln((cx - r + 10, cy), (cx + r - 10, cy), sw=1.8, dash=True)
    # 区标签置于各象限内侧空白（划线与中心虚线之间），不压内外圈/虚线；
    # 划线收在内圈之内
    for dx, dy, lab_y, lab in ((-36, -40, cy - 14, "1"), (36, -40, cy - 14, "2"),
                               (-36, 40, cy + 22, "3"), (36, 40, cy + 22, "4")):
        pts = [(cx + dx - 16 + i * 8, cy + dy + (7 if i % 2 else -7))
               for i in range(5)]
        f.curve(pts, sw=2.0)
        f.t(cx + dx, lab_y, "区" + lab, 15)
    # 接种环左移，灼烧标签置于环柄右侧，互不压线
    f.ln((286, 84), (286, 168), sw=3.0)
    f.circ(286, 184, 15, sw=2.6)
    f.t(286, 226, "接种环", 15)
    f.t(354, 136, "灼烧？次", 15)
    f.t(210, 276, "划线4个区域·至少灼烧接种环？次", 15)
    return f.done()


def f_cnb_h116_q3():
    f = Fig("cnb_h116_q3")
    f.t(210, 32, "稀释涂布平板计数（示意）", 16)
    # 菌落点数仅示意，不代表118/120/122的实际个数
    for cx, cnt in ((92, "118"), (210, "120"), (328, "122")):
        f.circ(cx, 128, 52, fill_op=0.05)
        for dx, dy in ((-24, -16), (6, -26), (26, -4), (-12, 12),
                       (18, 22), (-30, 24)):
            f.dot(cx + dx, 128 + dy, 4)
        f.t(cx, 208, "菌落" + cnt, 15)
    f.t(210, 240, "菌液稀释10⁴倍·每平板涂布0.1 mL", 15)
    f.t(210, 272, "原菌液每毫升活菌数约？×10⁶个", 15)
    return f.done()


# ---------------------------------------------------------------- 科学 7


def f_cns_j002_q4():
    f = Fig("cns_j002_q4")
    f.t(210, 32, "测量书的宽度（示意）", 17)
    f.rect(66, 76, 190, 128, fill_op=0.08, rx=6)
    f.ln((92, 76), (92, 204), sw=2.0)
    f.t(174, 146, "书", 18)
    # 直尺
    f.rect(66, 216, 190, 24, fill_op=0.14)
    for i in range(11):
        x = 76 + i * 17
        f.ln((x, 216), (x, 228 if i % 5 else 234), sw=1.8)
    f.t(330, 104, "四次测量/cm", 15)
    for i, v in enumerate(("18.52", "18.51", "18.53", "18.52")):
        f.t(330, 136 + i * 28, v, 16)
    f.t(210, 276, "取平均值作为结果 = ？cm", 16)
    return f.done()


def f_cns_j044_q3():
    f = Fig("cns_j044_q3")
    f.t(210, 32, "制作模型用木条（示意）", 17)
    for i in range(4):
        y = 78 + i * 40
        f.rect(72, y, 276, 24, fill_op=0.14, rx=4)
        f.ln((72, y + 12), (348, y + 12), sw=1.6, op=0.5)
    f.arr((72, 252), (348, 252), sw=2.2, dash=True)
    f.t(210, 240, "每根长25 cm", 15)
    f.t(210, 284, "4根·至少需要购买？米木条", 16)
    return f.done()


def f_cns_j070_q4():
    f = Fig("cns_j070_q4")
    f.t(210, 26, "测试桥梁模型（示意）", 17)
    # 桥面与左右桥墩（跨中受弯，中央不设墩）；桥面中央砝码个数仅示意堆放
    f.rect(56, 162, 308, 16, fill_op=0.16)
    for x in (92, 328):
        f.rect(x - 14, 178, 28, 52, fill_op=0.12)
    f.ln((44, 232), (376, 232), sw=2.6)
    # 砝码画成整堆不逐个计数，防数出断裂前个数
    f.rect(168, 102, 84, 60, fill_op=0.24, rx=6)
    f.t(210, 138, "砝码堆", 15)
    f.t(118, 84, "每个0.5 kg·逐个加", 15)
    f.rect(210 - 15, 46, 30, 24, fill_op=0.06, rx=4, dash=True)
    f.t(286, 64, "第6个", 15)
    f.arr((210, 74), (210, 96), sw=2.2, dash=True)
    f.t(210, 260, "加到第6个时桥面断裂", 15)
    f.t(210, 284, "断裂前最多承受？kg", 16)
    return f.done()


def f_cns_j076_q4():
    f = Fig("cns_j076_q4")
    f.t(210, 32, "一天的气温变化（示意）", 17)
    # 温度计：刻度位置仅示意高低，不按比例量读较差
    f.rect(186, 58, 26, 150, fill_op=0.08, rx=12)
    f.circ(199, 224, 24, fill_op=0.20)
    f.rect(195, 96, 8, 118, fill_op=0.35, sw=0)
    f.ln((212, 84), (252, 84), sw=2.0, dash=True)
    f.t(306, 90, "最高28 ℃", 16)
    f.ln((212, 176), (252, 176), sw=2.0, dash=True)
    f.t(306, 182, "最低16 ℃", 16)
    f.t(112, 130, "温度计", 15)
    f.t(210, 276, "这一天的气温日较差 = ？℃", 16)
    return f.done()


def f_cns_j095_q4():
    f = Fig("cns_j095_q4")
    f.t(210, 32, "恒温箱控制器（示意）", 17)
    f.box(150, 146, 190, 150, None)
    f.t(150, 96, "恒温箱", 16)
    # 加热丝折线（加热为题干给定）
    pts = [(92 + i * 16, 196 + (12 if i % 2 else -12)) for i in range(8)]
    f.curve(pts, sw=2.6)
    f.t(150, 238, "加热", 15)
    f.box(322, 116, 140, 62, None)
    f.t(322, 106, "降到36 ℃", 15)
    f.t(322, 134, "开始加热", 15)
    f.box(322, 196, 140, 62, None)
    f.t(322, 186, "升到40 ℃", 15)
    f.t(322, 214, "停止加热", 15)
    f.t(210, 284, "一次加热要升高？℃才停止", 16)
    return f.done()


def f_cns_j105_q2():
    f = Fig("cns_j105_q2")
    f.t(210, 32, "电能表读数（示意）", 17)
    f.box(210, 138, 250, 140, None)
    f.rect(128, 92, 164, 44, fill_op=0.14, rx=6)
    f.t(210, 122, "电能表", 17)
    f.t(210, 168, "月初1235.6 kW·h", 15)
    f.t(210, 198, "月末1335.6 kW·h", 15)
    f.t(210, 252, "这个月用电 = ？kW·h", 16)
    return f.done()


def f_cns_j121_q2():
    f = Fig("cns_j121_q2")
    f.t(210, 32, "学校日光灯节电（示意）", 17)
    # 灯管根数仅示意，不代表50盏
    for i in range(3):
        y = 78 + i * 44
        f.rect(70, y, 220, 20, fill_op=0.16, rx=10)
        f.ln((96, y), (96, y - 14), sw=2.0)
        f.ln((264, y), (264, y - 14), sw=2.0)
    f.t(180, 232, "共50盏·每盏40 W", 15)
    f.circ(338, 116, 34, fill_op=0.06)
    f.ln((338, 116), (338, 92), sw=2.6)
    f.ln((338, 116), (356, 106), sw=2.6)
    f.t(338, 176, "少开2 h", 15)
    f.t(210, 272, "每天可节约？kW·h电能", 16)
    return f.done()


# ---------------------------------------------------------------- 化学 4


def f_cnk_j036_q4():
    f = Fig("cnk_j036_q4")
    f.t(210, 32, "量取水（示意）", 17)
    # 量筒：竖直平行壁圆柱筒身，刻度无数值，液面高度不表示待求体积
    f.path([(184, 66), (184, 232), (256, 232), (256, 66)], sw=2.6)
    f.ln((176, 232), (264, 232), sw=3.0)
    f.path([(186, 128), (254, 128), (254, 230), (186, 230)],
           close=True, fill_op=0.12, sw=0)
    f.waves(192, 248, 128, step=28, amp=3)
    for i in range(5):
        y = 92 + i * 28
        f.ln((236, y), (252, y), sw=1.8)
    f.t(220, 182, "水", 17)
    f.t(104, 120, "需要水90 g", 15)
    f.t(104, 150, "密度1 g/mL", 15)
    f.t(330, 140, "应量取？mL", 15)
    f.t(210, 272, "液面高度仅示意", 15)
    return f.done()


def f_cnk_h008_q3():
    f = Fig("cnk_h008_q3")
    f.t(210, 32, "水的物质的量（示意）", 17)
    f.path([(150, 84), (162, 232), (300, 232), (312, 84)], sw=2.6)
    f.path([(158, 140), (304, 140), (300, 230), (162, 230)],
           close=True, fill_op=0.12, sw=0)
    f.waves(168, 294, 140)
    f.t(231, 188, "水36 g", 17)
    f.t(84, 120, "相对原子质量", 15)
    f.t(84, 150, "H 1·O 16", 15)
    f.t(210, 272, "物质的量 = ？摩尔", 16)
    return f.done()


def f_cnk_h044_q3():
    f = Fig("cnk_h044_q3")
    f.t(210, 32, "氢气燃烧放热（示意）", 17)
    # 燃烧装置：气瓶—导管—火焰—烧杯（液态水为题干给定产物）
    f.rect(58, 120, 64, 112, fill_op=0.12, rx=10)
    f.t(90, 168, "氢气", 15)
    f.t(90, 196, "4 g", 15)
    # 导管自气瓶下部引至喷口（196,176），喷口外画水滴状向上火焰
    f.path([(122, 196), (196, 196), (196, 176)], sw=2.6)
    f.ln((196, 186), (196, 176), sw=5.0)
    f.curve([(196, 176), (182, 156), (196, 128), (210, 156), (196, 176)],
            sw=2.4, fill_op=0.28)
    f.path([(244, 128), (254, 232), (346, 232), (356, 128)], sw=2.6)
    f.path([(252, 186), (348, 186), (346, 230), (254, 230)],
           close=True, fill_op=0.12, sw=0)
    f.t(300, 214, "液态水", 15)
    f.t(210, 76, "焓变 -286 kJ/mol", 15)
    f.t(210, 102, "H2(g)＋1/2 O2(g)＝H2O(l)", 15)
    f.t(210, 272, "完全燃烧放出热量 = ？千焦", 16)
    return f.done()


def f_cnk_h066_q3():
    f = Fig("cnk_h066_q3")
    f.t(210, 32, "原子能层（示意）", 17)
    cx, cy = 168, 152
    # 只画能层轨道，不画电子，防数出最多容纳数
    for r in (30, 58, 86):
        f.circ(cx, cy, r, sw=2.2, dash=(r == 86))
    f.circ(cx, cy, 14, fill_op=0.24)
    f.t(cx, cy + 6, "核", 15)
    f.t(330, 84, "第3能层", 15)
    f.ln((292, 90), (244, 96), sw=1.8, dash=True)
    f.t(330, 140, "n＝3", 16)
    f.t(330, 172, "最多容纳？个电子", 15)
    f.t(210, 272, "每层最多电子数按2n²计算", 15)
    return f.done()


FIGURES = {
    "cng_h034_q2": f_cng_h034_q2,
    "cng_h036_q3": f_cng_h036_q3,
    "cng_h041_q2": f_cng_h041_q2,
    "cng_h056_q1": f_cng_h056_q1,
    "cng_h060_q4": f_cng_h060_q4,
    "cng_h013_q3": f_cng_h013_q3,
    "cng_j035_q3": f_cng_j035_q3,
    "cnb_h036_q3": f_cnb_h036_q3,
    "cnb_h040_q3": f_cnb_h040_q3,
    "cnb_h043_q3": f_cnb_h043_q3,
    "cnb_h057_q3": f_cnb_h057_q3,
    "cnb_h094_q4": f_cnb_h094_q4,
    "cnb_h115_q3": f_cnb_h115_q3,
    "cnb_h116_q3": f_cnb_h116_q3,
    "cns_j002_q4": f_cns_j002_q4,
    "cns_j044_q3": f_cns_j044_q3,
    "cns_j070_q4": f_cns_j070_q4,
    "cns_j076_q4": f_cns_j076_q4,
    "cns_j095_q4": f_cns_j095_q4,
    "cns_j105_q2": f_cns_j105_q2,
    "cns_j121_q2": f_cns_j121_q2,
    "cnk_j036_q4": f_cnk_j036_q4,
    "cnk_h008_q3": f_cnk_h008_q3,
    "cnk_h044_q3": f_cnk_h044_q3,
    "cnk_h066_q3": f_cnk_h066_q3,
}

# 预览用题干/答案（抄自 Mac 题库，仅供预览核对，不进 SVG）
META = {
    'cng_h034_q2': ('geography', '某区域面积 2.5 万平方千米，总人口 500 万。该区域的人口密度是多少人/平方千米？', '200'),
    'cng_h036_q3': ('geography', '某城市年初总人口 400 万人，全年迁入 12 万人，迁出 4 万人。该城市当年人口净迁入率是多少（%）？', '2'),
    'cng_h041_q2': ('geography', '某国总人口 1.2 亿，其中城镇人口 7200 万。该国城镇化水平是多少（%）？', '60'),
    'cng_h056_q1': ('geography', '从北极上空俯视，地球自转的方向是？', 'B 逆时针'),
    'cng_h060_q4': ('geography', '南半球一股自南向北（由高纬向赤道）运动的气流，经偏转后形成的风向是？', 'A 东南风'),
    'cng_h013_q3': ('geography', '在北半球，高空风向与等压线的关系是？', 'A 与等压线平行'),
    'cng_j035_q3': ('geography', '夏季风从海洋吹向陆地，使我国东部？', 'C 降水较多，且集中在夏季'),
    'cnb_h036_q3': ('biology', '纯种高茎豌豆与矮茎豌豆杂交，F1 自交，F2 共收获 2000 株，按 3∶1 的理论比，矮茎约有多少株？', '500'),
    'cnb_h040_q3': ('biology', '某动物体细胞含 8 条染色体，其初级精母细胞中含有多少个四分体？', '4'),
    'cnb_h043_q3': ('biology', '红绿色盲基因携带者女性（XBXb）与色觉正常的男性（XBY）婚配，生出一个色盲男孩的概率（占全部子女）是多少？请用分数表示。', '1/4'),
    'cnb_h057_q3': ('biology', '六倍体普通小麦的体细胞含 42 条染色体，用它的花药离体培养得到的单倍体植株，体细胞含有多少条染色体？', '21'),
    'cnb_h094_q4': ('biology', '某岛上一种动物种群年初有 2000 只，一年中出生 260 只，死亡 140 只，迁出 20 只，没有迁入。该种群这一年的增长率是多少个百分点（填数值，不带百分号）？', '5'),
    'cnb_h115_q3': ('biology', '用平板划线法分离某种细菌，在一个平板上共划线 4 个区域，则整个操作中至少需要灼烧接种环多少次？', '5'),
    'cnb_h116_q3': ('biology', '将某菌液稀释 10⁴ 倍后，每个平板涂布 0.1 mL，培养后三个平板上的菌落数分别为 118、120、122。则原菌液中每毫升的活菌数约为多少个（以 10⁶ 为单位，填数值）？', '12'),
    'cns_j002_q4': ('science', '四次测得同一本书的宽度分别为 18.52 cm、18.51 cm、18.53 cm、18.52 cm，取平均值作为结果是多少 cm？（只填数值）', '18.52'),
    'cns_j044_q3': ('science', '制作模型需要 4 根木条，每根长 25 cm，至少需要购买多少米木条？（只填数值）', '1'),
    'cns_j070_q4': ('science', '测试桥梁模型时，在桥面中央逐个加 0.5 kg 的砝码，加到第 6 个时桥面断裂，断裂前桥面最多承受了多少 kg 的砝码？（只填数值）', '2.5'),
    'cns_j076_q4': ('science', '某地一天中的最高气温为 28 ℃，最低气温为 16 ℃，这一天的气温日较差是多少 ℃？（只填数值）', '12'),
    'cns_j095_q4': ('science', '某恒温箱的控制器设定：温度降到 36 ℃ 时开始加热，升到 40 ℃ 时停止加热。一次加热过程中，箱内温度要升高多少 ℃ 才会停止加热？（只填数值）', '4'),
    'cns_j105_q2': ('science', '电能表月初示数 1235.6 kW·h，月末示数 1335.6 kW·h，这个月用电多少 kW·h？（只填数值）', '100'),
    'cns_j121_q2': ('science', '学校 50 盏 40 W 的日光灯，课间每天少开 2 h，每天可节约多少 kW·h 的电能？（只填数值）', '4'),
    'cnk_j036_q4': ('chemistry', '计算需要 90 g 水。若水的密度按 1 g/mL 计，应量取水多少毫升？', '90'),
    'cnk_h008_q3': ('chemistry', '36 g 水的物质的量是多少摩尔？相对原子质量取 H 为 1、O 为 16。', '2'),
    'cnk_h044_q3': ('chemistry', '热化学方程式 H2(g)＋1/2 O2(g)＝H2O(l) 的焓变为 -286 kJ/mol。4 g 氢气完全燃烧生成液态水，放出的热量是多少千焦？相对原子质量 H 取 1。', '572'),
    'cnk_h066_q3': ('chemistry', '第 n 能层最多容纳的电子数按 2n² 计算。n＝3 时，这一能层最多容纳多少个电子？', '18'),
}

# 答案泄漏词：不得出现在对应 SVG 中（带语境，避免与题干给定数误撞）
ANSWER_TOKENS = {
    'cng_h034_q2': ('200人', '密度200', '=200'),
    'cng_h036_q3': ('净迁入率2', '率 = 2', '2%'),
    'cng_h041_q2': ('60%', '水平60'),
    'cng_h056_q1': ('逆时针', '顺时针'),
    'cng_h060_q4': ('东南风', '西南风', '东北风', '西北风', '向左偏'),
    'cng_h013_q3': ('平行', '垂直', '斜交'),
    'cng_j035_q3': ('降水较多', '雨季', '集中在夏季'),
    'cnb_h036_q3': ('500株', '矮茎约500'),
    'cnb_h040_q3': ('四分体4', '4个四分体'),
    'cnb_h043_q3': ('1/4', '四分之一'),
    'cnb_h057_q3': ('21条', '？21'),
    'cnb_h094_q4': ('5个百分点', '增长率5'),
    'cnb_h115_q3': ('5次', '灼烧5'),
    'cnb_h116_q3': ('12×10', '约12'),
    'cns_j002_q4': ('平均值18', '结果18', '= ？18'),
    'cns_j044_q3': ('1米', '购买1'),
    'cns_j070_q4': ('2.5 kg', '承受2.5'),
    'cns_j076_q4': ('较差12', '12 ℃'),
    'cns_j095_q4': ('升高4', '4 ℃才'),
    'cns_j105_q2': ('用电100', '100 kW'),
    'cns_j121_q2': ('节约4', '4 kW'),
    'cnk_j036_q4': ('90 mL', '量取90'),
    'cnk_h008_q3': ('2摩尔', '量2'),
    'cnk_h044_q3': ('572',),
    'cnk_h066_q3': ('18个', '容纳18'),
}

EXPECTED = {"geography": 7, "biology": 7, "science": 7, "chemistry": 4}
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
            if not i.startswith("b9d_"):
                problems.append("%s: id %s 无 b9d_ 前缀" % (qid, i))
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
    if len(FIGURES) != 25:
        problems.append("题数 %d != 25" % len(FIGURES))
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
           '<title>补图批次9 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次9 D组 · 地理/生物/科学/化学 25题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    print("批次9 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b9d_ 前缀且唯一、坐标/文本不越界、"
          "每题含待求？、ANSWER_TOKENS 无泄漏、构成7/7/7/4。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
