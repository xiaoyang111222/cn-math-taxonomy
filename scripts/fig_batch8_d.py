#!/usr/bin/env python3
"""P1 补图批次8 D组：地理7 + 生物7 + 科学7 + 化学4 = 25题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划，
方向（南北/经纬/风向/洋流）按题干给定绘制、待判方向不画箭头；
比例/半径/吃水等可能泄漏答案的量一律不按真实比例并注明示意。
currentColor + viewBox，marker id 前缀 b8d_ 且逐题唯一；
无外链、无 script/image/foreignObject/use。字号统一 15-18。

选题：Mac 公开仓 data/questions.json 只读核对，25题当前均无 figure。
跨学科同题干：科学5题与物理同题干（cns_j015_q3=cnp_003_q1、
cns_j054_q2=cnp_036_q3、cns_j047_q3=cnp_006_q3、
cns_j067_q3=cnp_043_q3、cns_j102_q3=cnp_045_q3），其余20题全库无同题干。

用法：
    python3 fig_batch8_d.py                  # 干跑：打印清单并校验
    python3 fig_batch8_d.py --preview preview_d.html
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
        self.mid = "b8d_" + qid.replace("_", "")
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


def f_cng_h056_q3():
    f = Fig("cng_h056_q3")
    f.t(210, 24, "地球自转线速度（示意）", 17)
    cx, cy = 142, 166
    f.circ(cx, cy, 86, fill_op=0.04)
    f.ln((cx, 68), (cx, 262), sw=2.0, dash=True)
    f.t(142, 58, "北极", 15)
    # 赤道与60°N纬圈：半径不按真实比例绘制，防量读比值
    f.ell(cx, cy, 86, 23, sw=2.2)
    f.ell(cx, cy - 58, 62, 16, sw=2.2)
    f.dot(cx + 86, cy, 4.5)
    f.dot(cx + 62, cy - 58, 4.5)
    f.t(322, 102, "60°N 线速度 ？", 15)
    f.ln((262, 98), (210, 106), sw=1.8, dash=True)
    f.t(322, 172, "赤道线速度 v", 15)
    f.ln((262, 168), (234, 166), sw=1.8, dash=True)
    f.t(210, 284, "60°N处约为赤道的？（纬圈不按比例）", 15)
    return f.done()


def f_cng_h060_q3():
    f = Fig("cng_h060_q3")
    f.t(210, 32, "北半球平直河段（示意）", 17)
    # 河道竖直向北流（题干给定），不画偏转/冲刷强弱；
    # 流向箭头拆上下两段，避开河内文字
    f.rect(170, 52, 80, 174, fill_op=0.12, sw=2.4)
    f.arr((210, 132), (210, 74), sw=2.8)
    f.arr((210, 218), (210, 178), sw=2.8)
    f.t(210, 160, "自南向北", 15)
    f.north(356, 84)
    f.t(112, 140, "西岸", 16)
    f.t(308, 140, "东岸", 16)
    f.qmark(112, 178, 15)
    f.qmark(308, 178, 15)
    f.t(210, 256, "仅考虑地转偏向力", 15)
    f.t(210, 282, "冲刷较强的河岸 = ？岸", 15)
    return f.done()


def f_cng_h068_q3():
    f = Fig("cng_h068_q3")
    f.t(210, 32, "河曲河段（示意）", 17)
    # 河流自西向东、向上弯曲：外侧为凹岸、内侧为凸岸（地貌名称，
    # 不标侵蚀/堆积结论）
    f.raw('<path d="M 52 176 Q 128 176 150 140 Q 172 104 210 104 Q 248 104 270 140 Q 292 176 330 176 L 368 176 L 368 216 L 328 216 Q 288 216 261 184 Q 234 152 210 152 Q 186 152 159 184 Q 132 216 52 216 Z" '
          'fill="currentColor" fill-opacity="0.14" stroke="none"/>')
    f.curve([(52, 176), (128, 176), (172, 104), (248, 104), (292, 176),
             (368, 176)], sw=2.4)
    f.curve([(52, 216), (132, 216), (186, 152), (234, 152), (288, 216),
             (368, 216)], sw=2.4)
    f.arr((96, 196), (140, 196), sw=2.6)
    f.arr((286, 196), (330, 196), sw=2.6)
    f.t(210, 88, "凹岸", 16)
    f.t(210, 195, "凸岸", 16)
    f.ln((210, 172), (210, 156), sw=1.8, dash=True)
    f.t(210, 252, "凹岸与凸岸：侵蚀/堆积", 15)
    f.t(210, 278, "分布一般是？", 15)
    return f.done()


def f_cng_h020_q4():
    f = Fig("cng_h020_q4")
    f.t(210, 32, "冲积扇（示意）", 17)
    # 左侧山口、扇面展开；圆点大小一致仅示位置，不示颗粒粗细
    f.path([(36, 238), (96, 96), (150, 238)], fill_op=0.10)
    f.t(94, 84, "山地", 15)
    f.path([(116.5, 150), (356, 92), (372, 168), (356, 238), (134, 196)],
           close=True, fill_op=0.06)
    f.dot(140, 172, 5)
    f.t(142, 128, "扇顶", 15)
    f.t(366, 260, "扇缘", 15)
    for x, y in ((190, 150), (230, 132), (272, 122), (312, 118),
                 (196, 196), (240, 200), (284, 202), (322, 196),
                 (226, 168), (268, 164), (308, 158)):
        f.circ(x, y, 5, sw=1.8)
    f.arr((152, 214), (336, 248), sw=2.4, dash=True)
    f.t(210, 286, "扇顶→扇缘，颗粒大小变化 = ？", 15)
    return f.done()


def f_cng_h078_q2():
    f = Fig("cng_h078_q2")
    f.t(210, 32, "北半球中低纬度大洋（示意）", 16)
    # 两侧为大陆、中间大洋（教学示意，无具体海岸线/国界）；
    # 环流只画虚线圈不带箭头，方向待判
    f.path([(40, 64), (118, 64), (104, 140), (118, 232), (40, 232)],
           close=True, fill_op=0.10)
    f.path([(380, 64), (302, 64), (316, 140), (302, 232), (380, 232)],
           close=True, fill_op=0.10)
    f.t(76, 154, "大陆", 15)
    f.t(344, 154, "大陆", 15)
    f.t(210, 88, "中纬度", 15)
    f.t(210, 222, "低纬度", 15)
    f.ell(210, 152, 72, 52, sw=2.4, dash=True)
    f.qmark(210, 152, 16)
    f.t(210, 268, "大洋环流的方向 = ？", 16)
    return f.done()


def f_cng_h034_q4():
    f = Fig("cng_h034_q4")
    f.t(210, 34, "两区域人口与面积", 17)
    for cx, name, area, pop in ((112, "甲区域", "面积10万平方千米",
                                 "人口2000万"),
                                (308, "乙区域", "面积50万平方千米",
                                 "人口5000万")):
        f.box(cx, 140, 176, 118, None)
        f.t(cx, 108, name, 17)
        f.t(cx, 144, area, 15)
        f.t(cx, 176, pop, 15)
    f.t(210, 240, "甲的人口密度是乙的", 15)
    f.t(210, 268, "多少倍 = ？", 16)
    return f.done()


def f_cng_j011_q4():
    f = Fig("cng_j011_q4")
    f.t(210, 32, "北半球1月等温线（示意）", 16)
    # 西为海洋、东为陆地；等温线在陆地中部向南（下）凸出、
    # 右端回升呈 U 型弯折，为题干给定，不标冷暖结论
    f.raw('<path d="M 44 56 L 176 56 Q 164 110 172 139 Q 180 168 174 200 L 168 232 L 44 232 Z" fill="currentColor" fill-opacity="0.1" stroke="none"/>')
    f.curve([(176, 56), (164, 110), (180, 168), (168, 232)], sw=2.4)
    f.t(104, 96, "海洋", 16)
    f.t(292, 96, "陆地", 16)
    f.north(388, 84)
    for y0 in (128, 176):
        f.curve([(52, y0), (140, y0), (200, y0 + 36), (270, y0 + 40),
                 (340, y0 + 16), (368, y0 + 10)], sw=2.6)
    f.t(104, 160, "等温线", 15)
    f.t(210, 258, "等温线在陆地向南凸出", 15)
    f.t(210, 284, "这主要说明什么 = ？", 16)
    return f.done()


def f_cnb_h009_q3():
    f = Fig("cnb_h009_q3")
    f.t(210, 32, "氨基酸脱水缩合（示意）", 17)
    # 三条肽链以珠串示意，珠数不代表100个氨基酸的计数
    chains = ((86, 6), (146, 5), (206, 7))
    for y, cnt in chains:
        xs = [72 + i * 36 for i in range(cnt)]
        for i in range(len(xs) - 1):
            f.ln((xs[i] + 13, y), (xs[i + 1] - 13, y), sw=2.6)
        for x in xs:
            f.circ(x, y, 13, fill_op=0.16)
    f.t(356, 92, "肽链1", 15)
    f.t(356, 152, "肽链2", 15)
    f.t(356, 212, "肽链3", 15)
    f.t(210, 252, "共100个氨基酸·形成3条肽链", 15)
    f.t(210, 280, "形成的肽键数 = ？", 16)
    return f.done()


def f_cnb_h017_q4():
    f = Fig("cnb_h017_q4")
    f.t(210, 32, "洋葱表皮细胞（示意）", 17)
    for cx, top, bot in ((112, "0.3 g/mL蔗糖溶液", "发生质壁分离"),
                         (308, "换成清水", "不能复原")):
        f.t(cx, 64, top, 15)
        # 细胞壁（外框）与收缩的原生质层（内团），两图同为收缩状态
        f.rect(cx - 62, 82, 124, 104, fill_op=0.05, rx=14)
        f.ell(cx, 134, 38, 30, fill_op=0.20)
        f.t(cx, 140, "原生质层", 15)
        f.t(cx, 216, bot, 15)
    f.arr((186, 134), (234, 134), sw=2.8)
    f.t(210, 256, "细胞壁在外·原生质层收缩", 15)
    f.t(210, 284, "不能复原最可能的原因 = ？", 15)
    return f.done()


def f_cnb_h038_q3():
    f = Fig("cnb_h038_q3")
    f.t(210, 32, "F2种子表现型比例（示意）", 16)
    # 比例条按9∶3∶3∶1分段，只标比例数、不标各段表现型名称
    x = 54
    for part in (9, 3, 3, 1):
        w = part * 19.5
        f.rect(x, 104, w, 52, fill_op=0.08 + part * 0.016)
        f.t(x + w / 2, 138, str(part), 17)
        x += w
    for sx in (96, 150, 204, 258, 312):
        f.ell(sx, 80, 13, 9, fill_op=0.16, sw=2.0)
    f.t(210, 192, "F2共收获1600粒种子", 16)
    f.t(210, 224, "理论比 9∶3∶3∶1", 15)
    f.t(210, 262, "其中绿色圆粒约？粒", 16)
    return f.done()


def f_cnb_h047_q3():
    f = Fig("cnb_h047_q3")
    f.t(210, 32, "DNA复制（示意）", 17)
    # 亲代DNA双链均含15N（深色粗线）；不画子代分子个数
    for k in range(26):
        x = 66 + k * 6.4
        y1 = 118 + 34 * math.sin(k * 0.62)
        y2 = 118 - 34 * math.sin(k * 0.62)
        if k % 3 == 0:
            f.ln((x, y1), (x, y2), sw=1.8, op=0.55)
    pts1 = [(66 + k * 6.4, 118 + 34 * math.sin(k * 0.62)) for k in range(26)]
    pts2 = [(66 + k * 6.4, 118 - 34 * math.sin(k * 0.62)) for k in range(26)]
    f.curve(pts1, sw=3.6)
    f.curve(pts2, sw=3.6)
    f.t(146, 190, "亲代DNA：两条链都含15N", 15)
    f.arr((250, 118), (292, 118), sw=2.8)
    f.box(346, 118, 92, 76, None)
    f.t(346, 106, "子代DNA", 15)
    f.t(346, 136, "含15N ？个", 15)
    f.t(210, 232, "放在含14N的培养基中", 15)
    f.t(210, 262, "连续复制3次", 16)
    return f.done()


def f_cnb_h087_q4():
    f = Fig("cnb_h087_q4")
    f.t(210, 32, "胚芽鞘实验（示意）", 17)
    # 去尖端胚芽鞘平切顶面 (206,102)-(234,114)，主体平缓右弯；
    # 琼脂块底边 (200,100)-(220,108) 紧贴切面左侧，无悬空
    f.raw('<path d="M206 102 L234 114 Q230 176 216 244 L184 244 '
          'Q190 168 206 102 Z" fill="currentColor" fill-opacity="0.10" '
          'stroke="currentColor" stroke-width="2.4" '
          'stroke-linejoin="round"/>')
    f.path([(200, 70), (220, 78), (220, 108), (200, 100)],
           close=True, fill_op=0.28)
    f.t(102, 88, "含尖端物质", 15)
    f.t(102, 114, "的琼脂块", 15)
    f.ln((150, 92), (196, 86), sw=1.8, dash=True)
    f.t(296, 76, "向右弯曲", 15)
    f.ln((262, 84), (240, 102), sw=1.8, dash=True)
    for x in range(120, 284, 24):
        f.ln((x, 244), (x - 10, 256), sw=1.8, op=0.55)
    f.ln((104, 244), (292, 244), sw=2.4)
    f.t(330, 170, "黑暗中培养", 15)
    f.t(210, 282, "为排除琼脂块本身影响，对照 = ？", 15)
    return f.done()


def f_cnb_h093_q2():
    f = Fig("cnb_h093_q2")
    f.t(210, 32, "标记重捕法估算鲫鱼（示意）", 16)
    f.ell(210, 128, 148, 62, fill_op=0.08)
    f.waves(96, 324, 104, step=38, amp=4)
    # 鱼形示意（条数不代表捕获数）
    for x, y, marked in ((130, 140, True), (196, 158, False),
                         (262, 138, False), (226, 116, True)):
        f.ell(x, y, 24, 10, fill_op=0.18, sw=2.0)
        f.path([(x + 24, y), (x + 38, y - 10), (x + 38, y + 10)],
               close=True, fill_op=0.18, sw=2.0)
        f.dot(x - 14, y - 2, 2.6)
        if marked:
            f.circ(x + 2, y, 6, sw=2.2)
    f.t(210, 216, "第一次捕获60条·标记后放回", 15)
    f.t(210, 244, "再捕获50条·其中有标记10条", 15)
    f.t(210, 278, "池塘中鲫鱼总数约？条", 16)
    return f.done()


def f_cnb_h104_q3():
    f = Fig("cnb_h104_q3")
    f.t(210, 34, "初级消费者能量（示意）", 17)
    # 情境流：摄入食物 → 初级消费者，右下虚线引出排出粪便；
    # 不画孤立同化量框、不画分叉减法，同化量只在底部标 ？
    f.box(96, 118, 140, 64, None)
    f.t(96, 108, "摄入食物", 15)
    f.t(96, 138, "300 kJ", 16)
    f.arr((172, 118), (206, 118), sw=2.8)
    f.box(272, 118, 128, 64, "初级消费者", 15)
    f.arr((272, 156), (272, 190), sw=2.6, dash=True)
    f.box(272, 222, 168, 52, "排出粪便 90 kJ", 15)
    f.t(210, 282, "一年内·同化量 = ？ kJ", 15)
    return f.done()


def f_cns_j015_q3():
    f = Fig("cns_j015_q3")
    f.t(210, 34, "汽车行驶（示意）", 17)
    f.ln((44, 196), (376, 196), sw=2.8)
    for x in range(64, 368, 36):
        f.ln((x, 210), (x + 20, 210), sw=2.2, op=0.6)
    # 车身与车轮整体上移，车轮圆心 y=179、r=17 切于路面 y=196
    f.path([(118, 179), (126, 143), (170, 139), (196, 111), (262, 111),
            (292, 139), (322, 145), (326, 179)], close=True, fill_op=0.10)
    f.ln((196, 139), (196, 115), sw=2.0)
    f.ln((262, 139), (262, 115), sw=2.0)
    for x in (162, 282):
        f.circ(x, 179, 17, fill_op=0.20)
        f.dot(x, 179, 4)
    f.arr((84, 96), (336, 96), sw=2.4, dash=True)
    f.t(210, 80, "行驶144 km·用时2 h", 16)
    f.t(210, 252, "平均速度 = ？ km/h", 16)
    return f.done()


def f_cns_j021_q3():
    f = Fig("cns_j021_q3")
    f.t(210, 32, "塔的模型与实际塔（示意）", 16)
    # 模型塔（左）与实际塔（右，虚线轮廓，高度不按比例）
    for cx, top, bot, dash in ((118, 134, 232, False), (300, 60, 232, True)):
        f.path([(cx - 34, bot), (cx - 16, top + 34), (cx, top),
                (cx + 16, top + 34), (cx + 34, bot)], close=True,
               fill_op=0.08, dash=dash)
        f.ln((cx - 24, bot - 34), (cx + 24, bot - 34), sw=2.0, dash=dash)
    f.ln((44, 232), (376, 232), sw=2.6)
    f.t(118, 256, "模型高30 cm", 15)
    f.t(300, 256, "实际塔高？m", 15)
    f.box(178, 84, 140, 44, "比例 1∶20", 16)
    f.t(210, 282, "塔高不按比例绘制", 15)
    return f.done()


def f_cns_j054_q2():
    f = Fig("cns_j054_q2")
    f.t(210, 32, "双脚站在水平地面上", 17)
    # 人体示意：头、躯干、双臂、双腿、双脚
    f.circ(176, 74, 17, fill_op=0.10)
    f.ln((176, 92), (176, 150), sw=3.0)
    f.ln((176, 108), (140, 142), sw=2.8)
    f.ln((176, 108), (212, 142), sw=2.8)
    f.ln((176, 150), (152, 216), sw=3.0)
    f.ln((176, 150), (202, 216), sw=3.0)
    f.rect(128, 216, 42, 12, fill_op=0.22)
    f.rect(182, 216, 42, 12, fill_op=0.22)
    f.ln((56, 230), (364, 230), sw=2.8)
    for x in range(72, 360, 36):
        f.ln((x, 230), (x - 12, 244), sw=1.8, op=0.55)
    # 重力虚线箭头移至人物右侧并标注，不再画在两腿之间
    f.arr((240, 120), (240, 192), sw=2.4, dash=True)
    f.t(306, 112, "G = 600 N", 16)
    f.t(306, 148, "每只脚接触面积", 15)
    f.t(306, 176, "0.02 m²", 16)
    f.t(210, 276, "对地面的压强 = ？ Pa", 16)
    return f.done()


def f_cns_j047_q3():
    f = Fig("cns_j047_q3")
    f.t(210, 32, "拨动钢尺发声（示意）", 17)
    # 两次伸出桌面长度不同（题干给定比较），不画振动快慢
    for y, ext, lab in ((104, 168, "伸出较长"), (188, 84, "伸出较短")):
        f.rect(56, y, 128, 44, fill_op=0.10)          # 桌面
        f.rect(84, y - 12, 100 + ext, 12, fill_op=0.24)  # 钢尺
        f.t(120, y + 28, "桌面", 15)
        f.t(300, y + 28, lab, 15)
        f.arr((84 + 100 + ext, y - 44), (84 + 100 + ext, y - 18), sw=2.4)
    f.t(210, 262, "用相同的力拨动", 15)
    f.t(210, 288, "伸出越短，声音 = ？", 16)
    return f.done()


def f_cns_j067_q3():
    f = Fig("cns_j067_q3")
    f.t(210, 32, "轮船从长江驶入大海", 17)
    f.rect(44, 168, 332, 62, fill_op=0.10, sw=0)
    f.waves(56, 364, 168)
    f.t(92, 148, "长江", 16)
    f.t(332, 148, "大海", 16)
    # 船体（吃水深度仅示意，不按江/海实际差别绘制）
    f.path([(128, 150), (292, 150), (268, 186), (152, 186)], close=True,
           fill_op=0.16)
    f.rect(176, 116, 68, 34, fill_op=0.16)
    f.ln((210, 116), (210, 88), sw=2.6)
    f.path([(210, 88), (238, 96), (210, 104)], close=True, fill_op=0.30)
    f.arr((150, 78), (282, 78), sw=2.6)
    f.t(210, 62, "航行方向", 15)
    f.t(210, 262, "受到的浮力怎样变化 = ？", 16)
    f.t(210, 288, "吃水深度仅示意", 15)
    return f.done()


def f_cns_j102_q3():
    f = Fig("cns_j102_q3")
    f.t(210, 32, "把书包提到桌面上", 17)
    # 桌面左移至 x=206；提升箭头陡升，在桌沿左侧上方通过，
    # 不穿桌面左上角；高度标尺旁直接标 1.5 m
    f.rect(206, 118, 132, 14, fill_op=0.16)
    f.ln((222, 132), (222, 240), sw=2.8)
    f.ln((322, 132), (322, 240), sw=2.8)
    f.ln((44, 240), (384, 240), sw=2.8)
    f.ln((356, 118), (356, 240), sw=2.0, dash=True)
    f.ln((348, 118), (364, 118), sw=2.0)
    f.ln((348, 240), (364, 240), sw=2.0)
    f.t(386, 184, "1.5 m", 15)
    # 书包：地面处实线、桌面处虚线轮廓
    f.rect(104, 186, 56, 54, fill_op=0.18, rx=10)
    f.arc(132, 186, 16, 0, 180, sw=2.4)
    f.t(132, 220, "书包", 15)
    f.rect(242, 64, 56, 54, fill_op=0.06, rx=10, dash=True)
    f.arr((168, 178), (222, 84), sw=2.6, dash=True)
    f.t(104, 132, "重20 N", 16)
    f.t(210, 276, "人对书包至少做功？J", 16)
    return f.done()


def f_cns_j133_q4():
    f = Fig("cns_j133_q4")
    f.t(210, 34, "食物链能量传递（示意）", 16)
    boxes = ((74, "草", "10000 kJ"), (210, "兔", None),
             (346, "狐", "约？kJ"))
    for cx, name, sub in boxes:
        f.box(cx, 132, 92, 84, None)
        f.t(cx, 126, name, 18)
        if sub:
            f.t(cx, 156, sub, 15)
    for x1, x2 in ((124, 160), (260, 296)):
        f.arr((x1, 132), (x2, 132), sw=2.8)
        f.t((x1 + x2) / 2, 104, "10%", 15)
    f.t(210, 216, "相邻营养级传递效率都按10%", 15)
    f.t(210, 254, "狐大约获得多少能量 = ？", 15)
    return f.done()


# ---------------------------------------------------------------- 化学 4


def f_cnk_j008_q2():
    f = Fig("cnk_j008_q2")
    f.t(210, 32, "排水法收集氧气（示意）", 17)
    # 水槽
    f.path([(196, 158), (196, 244), (372, 244), (372, 158)], sw=2.6)
    f.rect(198, 186, 172, 56, fill_op=0.10, sw=0)
    f.waves(208, 268, 186)
    f.ln((356, 186), (370, 186), sw=2.0)
    # 倒置集气瓶右移至 x=[278,354]，瓶内全满水（无液面线/气腔）
    bottle = [(278, 210), (278, 96), (296, 76), (336, 76), (354, 96),
              (354, 210)]
    f.path(bottle, close=True, fill_op=0.10, sw=0)
    f.path(bottle, sw=2.6)
    f.t(316, 112, "集气瓶", 15)
    # 导管末端止于瓶口左侧水槽水中，尚未伸入瓶口；
    # 气泡在导管口两侧水中向上冒出（刚开始冒气泡的待判情境）
    f.path([(64, 120), (244, 120), (244, 206)], sw=2.6)
    f.t(96, 104, "导管", 15)
    for x, y, r in ((230, 200, 4), (256, 198, 5)):
        f.circ(x, y, r, sw=1.8)
    f.t(118, 176, "导管口", 15)
    f.t(118, 204, "开始冒气泡", 15)
    f.t(210, 278, "开始冒出的气泡应怎样 = ？", 15)
    return f.done()


def f_cnk_j035_q4():
    f = Fig("cnk_j035_q4")
    f.t(210, 34, "配制氯化钠溶液", 17)
    # 烧杯与溶液
    f.path([(196, 92), (208, 232), (340, 232), (352, 92)], sw=2.6)
    f.path([(204, 138), (344, 138), (340, 230), (208, 230)], close=True,
           fill_op=0.10, sw=0)
    f.waves(212, 336, 138)
    f.t(274, 186, "溶液150 g", 16)
    f.t(274, 216, "质量分数4%", 15)
    # 氯化钠容器
    f.rect(64, 150, 84, 82, fill_op=0.08, rx=6)
    f.ln((64, 172), (148, 172), sw=2.2)
    f.t(106, 204, "氯化钠", 15)
    f.t(106, 132, "？ g", 16)
    f.arr((156, 150), (191, 132), sw=2.6, dash=True)
    f.t(210, 272, "需要氯化钠多少克 = ？", 16)
    return f.done()


def f_cnk_h008_q4():
    f = Fig("cnk_h008_q4")
    f.t(210, 32, "配制氢氧化钠溶液", 17)
    # 容量瓶（细颈、刻度线）：液体定容至瓶颈刻度线 y=92，
    # 微凹液面最低点与刻度线相切
    f.path([(198, 88), (212, 92), (226, 88), (226, 118), (266, 168),
            (266, 230), (158, 230), (158, 168), (198, 118)],
           close=True, fill_op=0.10, sw=0)
    f.ln((196, 58), (196, 118), sw=2.6)
    f.ln((228, 58), (228, 118), sw=2.6)
    f.ln((190, 58), (234, 58), sw=2.6)
    f.ln((192, 92), (232, 92), sw=2.0)
    f.curve([(198, 88), (212, 93), (226, 88)], sw=2.0)
    f.path([(196, 118), (156, 168), (156, 232), (268, 232), (268, 168),
            (228, 118)], sw=2.6)
    f.t(212, 198, "溶液2 L", 16)
    f.box(330, 108, 140, 58, None)
    f.t(330, 100, "氢氧化钠40 g", 15)
    f.t(330, 128, "溶于水配成", 15)
    f.t(84, 120, "相对原子质量", 15)
    f.t(84, 150, "Na 23·O 16·H 1", 15)
    f.t(210, 272, "物质的量浓度 = ？ mol/L", 15)
    return f.done()


def f_cnk_h062_q3():
    f = Fig("cnk_h062_q3")
    f.t(210, 32, "地下钢铁管道（示意）", 17)
    # 土层
    f.ln((44, 84), (376, 84), sw=2.6)
    for x in range(60, 372, 34):
        f.ln((x, 84), (x - 12, 98), sw=1.8, op=0.55)
    f.t(72, 70, "地面", 15)
    # 钢铁管道（横置）与锌块以导线连接；不标电极名称/电子方向
    f.rect(64, 168, 250, 44, fill_op=0.14, rx=20)
    f.t(188, 196, "钢铁管道", 16)
    f.rect(322, 158, 56, 64, fill_op=0.26, rx=6)
    f.t(350, 196, "锌", 17)
    f.path([(280, 168), (280, 128), (350, 128), (350, 158)], sw=2.4)
    f.t(315, 118, "导线连接", 15)
    f.t(210, 252, "为保护管道而连接一块锌", 15)
    f.t(210, 282, "锌的作用 = ？", 16)
    return f.done()


FIGURES = {
    "cng_h056_q3": f_cng_h056_q3,
    "cng_h060_q3": f_cng_h060_q3,
    "cng_h068_q3": f_cng_h068_q3,
    "cng_h020_q4": f_cng_h020_q4,
    "cng_h078_q2": f_cng_h078_q2,
    "cng_h034_q4": f_cng_h034_q4,
    "cng_j011_q4": f_cng_j011_q4,
    "cnb_h009_q3": f_cnb_h009_q3,
    "cnb_h017_q4": f_cnb_h017_q4,
    "cnb_h038_q3": f_cnb_h038_q3,
    "cnb_h047_q3": f_cnb_h047_q3,
    "cnb_h087_q4": f_cnb_h087_q4,
    "cnb_h093_q2": f_cnb_h093_q2,
    "cnb_h104_q3": f_cnb_h104_q3,
    "cns_j015_q3": f_cns_j015_q3,
    "cns_j021_q3": f_cns_j021_q3,
    "cns_j054_q2": f_cns_j054_q2,
    "cns_j047_q3": f_cns_j047_q3,
    "cns_j067_q3": f_cns_j067_q3,
    "cns_j102_q3": f_cns_j102_q3,
    "cns_j133_q4": f_cns_j133_q4,
    "cnk_j008_q2": f_cnk_j008_q2,
    "cnk_j035_q4": f_cnk_j035_q4,
    "cnk_h008_q4": f_cnk_h008_q4,
    "cnk_h062_q3": f_cnk_h062_q3,
}

# 预览用题干/答案（抄自 Mac 题库，仅供预览核对，不进 SVG）
META = {
    'cng_h056_q3': ('geography', '北纬 60° 处的自转线速度与赤道相比，大约是？', 'D 赤道的一半'),
    'cng_h060_q3': ('geography', '仅考虑地转偏向力，北半球一条自南向北的平直河段，冲刷较强的河岸是？', 'D 东岸（顺流方向的右岸）'),
    'cng_h068_q3': ('geography', '在河曲河段，侵蚀与堆积的分布一般是？', 'D 凹岸侵蚀强，凸岸堆积强'),
    'cng_h020_q4': ('geography', '在一座冲积扇上，自扇顶向扇缘，泥沙堆积物的颗粒大小变化通常是？', 'A 由粗变细'),
    'cng_h078_q2': ('geography', '北半球中低纬度大洋环流的方向是？', 'A 顺时针'),
    'cng_h034_q4': ('geography', '甲区域面积 10 万平方千米，人口 2000 万；乙区域面积 50 万平方千米，人口 5000 万。甲区域的人口密度是乙区域的多少倍？', '2'),
    'cng_j011_q4': ('geography', '等温线在北半球陆地 1 月向南凸出，主要说明？', 'D 同纬度陆地比海洋更冷'),
    'cnb_h009_q3': ('biology', '100 个氨基酸脱水缩合形成 3 条肽链，形成的肽键数是多少？', '97'),
    'cnb_h017_q4': ('biology', '洋葱鳞片叶外表皮细胞在 0.3 g/mL 蔗糖溶液中发生质壁分离后，换成清水却不能复原，最可能的原因是？', 'B 细胞失水过多，已经死亡'),
    'cnb_h038_q3': ('biology', '上述实验中 F2 共收获 1600 粒种子，按 9∶3∶3∶1 的理论比，绿色圆粒种子约有多少粒？', '300'),
    'cnb_h047_q3': ('biology', '一个 DNA 分子的两条链都含 15N，放在含 14N 的培养基中连续复制 3 次，子代 DNA 中含 15N 的 DNA 分子有多少个？', '2'),
    'cnb_h087_q4': ('biology', '把含有胚芽鞘尖端物质的琼脂块放在去掉尖端的胚芽鞘切面左侧，在黑暗中培养，胚芽鞘向右弯曲。为排除琼脂块本身的影响，应设置的对照是？', 'D 把不含尖端物质的空白琼脂块放在去尖端胚芽鞘的同一位置，观察是否弯曲'),
    'cnb_h093_q2': ('biology', '在一个池塘中，研究者捕获 60 条鲫鱼，做标记后放回。一段时间后再捕获 50 条，其中有标记的 10 条。按标记重捕法估算，池塘中鲫鱼的总数约为多少条？', '300'),
    'cnb_h104_q3': ('biology', '某初级消费者一年内摄入的食物所含能量为 300 kJ，其粪便中所含能量为 90 kJ。该初级消费者的同化量是多少 kJ？', '210'),
    'cns_j015_q3': ('science', '一辆汽车 2 h 行驶了 144 km，它的平均速度是多少？', 'B 72 km/h'),
    'cns_j021_q3': ('science', '按 1∶20 的比例制作一座塔的模型，模型高 30 cm，实际塔高多少 m？（只填数值）', '6'),
    'cns_j054_q2': ('science', '一个重 600 N 的人双脚站在水平地面上，每只脚与地面的接触面积为 0.02 m²，他对地面的压强是多少 Pa？（只填数值）', '15000'),
    'cns_j047_q3': ('science', '用相同的力拨动钢尺，伸出桌面的部分越短，声音有什么变化？', 'A 音调越高'),
    'cns_j067_q3': ('science', '一艘轮船从长江驶入大海，它受到的浮力怎样变化？', 'B 不变'),
    'cns_j102_q3': ('science', '把重 20 N 的书包从地面提到 1.5 m 高的桌面上，人对书包至少做功多少 J？（只填数值）', '30'),
    'cns_j133_q4': ('science', '在食物链“草→兔→狐”中，相邻两个营养级之间的能量传递效率都按 10% 计算。若草固定的能量为 10000 kJ，则狐大约获得多少 kJ？（只填数值）', '100'),
    'cnk_j008_q2': ('chemistry', '用排水法收集氧气，导管口开始冒出的气泡应？', 'C 等气泡连续、均匀后再收集'),
    'cnk_j035_q4': ('chemistry', '要配制 150 g 质量分数为 4% 的氯化钠溶液，需要氯化钠多少克？', '6'),
    'cnk_h008_q4': ('chemistry', '40 g 氢氧化钠溶于水，配成 2 L 溶液。物质的量浓度是多少 mol/L？相对原子质量取 Na 为 23、O 为 16、H 为 1。', '1/2'),
    'cnk_h062_q3': ('chemistry', '为了保护地下钢铁管道，连接一块锌。锌的作用是？', 'B 作牺牲阳极，使铁被保护'),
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
        ids = re.findall(r'id="([^"]+)"', svg)
        for i in ids:
            if not i.startswith("b8d_"):
                problems.append("%s: id %s 无 b8d_ 前缀" % (qid, i))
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
           '<title>补图批次8 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次8 D组 · 地理/生物/科学/化学 25题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    print("批次8 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b8d_ 前缀且唯一、坐标/文本不越界、"
          "构成7/7/7/4。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
