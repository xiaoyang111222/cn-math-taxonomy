#!/usr/bin/env python3
"""P1 补图批次6 D组：地理7 + 生物7 + 科学7 + 化学4 = 25题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划；
角度/比例示意不按真实值绘制。currentColor + viewBox，
marker id 前缀 b6d_ 且逐题唯一；无外链、无 script/image/foreignObject/use。

预审替换（2题）：
- cng_j013_q3（亚洲东部季风降水季节）纯概念、画季风即泄答，
  换 cng_h010_q4（山地气温与海拔计算，剖面构型明确）。
- cnk_h029_q2（原电池电极要求）纯概念、画异种金属即泄答，
  换 cnk_h060_q4（电解池阴极析铜，装置构型明确）。

用法：
    python3 fig_batch6_d.py                  # 干跑：打印清单并校验
    python3 fig_batch6_d.py --preview preview_d.html
"""
import html
import math
import re
import sys
import xml.etree.ElementTree as ET

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0")


class Fig:
    """420x300 教学示意画布；每题一个 marker，id 全批唯一。"""

    def __init__(self, qid, w=420, h=300):
        self.qid, self.w, self.h = qid, w, h
        self.mid = "b6d_" + qid.replace("_", "")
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
        """角度为数学角（度，逆时针为正，y 向下取反）。"""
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

    def sun(self, x, y, r=17):
        self.circ(x, y, r, fill_op=0.18)
        for k in range(8):
            a = math.radians(k * 45 + 12)
            self.ln((x + (r + 5) * math.cos(a), y + (r + 5) * math.sin(a)),
                    (x + (r + 14) * math.cos(a), y + (r + 14) * math.sin(a)),
                    sw=2.2)

    def waves(self, x1, x2, y, step=34, amp=5):
        pts = []
        x = x1
        while x <= x2:
            pts.append((x, y + (amp if (len(pts) % 2) else -amp)))
            x += step / 2
        self.curve(pts, sw=2.0)

    def done(self):
        body = "".join(self.b[1:])
        defs = self.b[0] if "marker-end" in body else ""
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" '
                'role="img">%s%s</svg>'
                % (n(self.w), n(self.h), defs, body))


# ---------------------------------------------------------------- 小部件


def resistor_h(f, x1, x2, y):
    """水平电阻（GB/T 4728 矩形框），引线端点 (x1,y)-(x2,y) 接牢。"""
    rx1, rx2 = x1 + 8, x2 - 8
    f.ln((x1, y), (rx1, y), sw=2.6)
    f.rect(rx1, y - 10, rx2 - rx1, 20, fill_op=0.06, sw=2.6)
    f.ln((rx2, y), (x2, y), sw=2.6)


def lamp(f, x, y, r=17):
    f.circ(x, y, r, fill_op=0.08)
    f.path([(x - r * 0.62, y - r * 0.62), (x + r * 0.62, y + r * 0.62)], sw=2.0)
    f.path([(x + r * 0.62, y - r * 0.62), (x - r * 0.62, y + r * 0.62)], sw=2.0)


def battery_v(f, x, y):
    """竖直导线上的电池：长线（正极）在上 y-8、短粗线（负极）在下 y+8。

    调用方导线必须分别接牢至 y-8 与 y+8，不得留断口。
    """
    f.ln((x - 18, y - 8), (x + 18, y - 8), sw=3.0)
    f.ln((x - 10, y + 8), (x + 10, y + 8), sw=5.0)


def chrom_x(f, x, y, s=15):
    """中期染色体（X 形示意）。"""
    f.path([(x - s, y - s), (x + s, y + s)], sw=3.4)
    f.path([(x + s, y - s), (x - s, y + s)], sw=3.4)
    f.dot(x, y, 3.6)


def chrom_v(f, x, y, flip=1, s=14):
    """后期染色体（V 形示意），flip=1 开口向右。"""
    f.path([(x, y), (x + flip * s, y - s)], sw=3.4)
    f.path([(x, y), (x + flip * s, y + s)], sw=3.4)
    f.dot(x, y, 3.4)


# ---------------------------------------------------------------- 地理 7


def f_cng_h072_q1():
    f = Fig("cng_h072_q1")
    f.t(210, 34, "北半球夏季（7月）", 17)
    # 气压带/风带交替条带（不标具体名称位置，不画移动箭头）
    bands = ["风带", "气压带", "风带", "气压带", "风带"]
    for i, lab in enumerate(bands):
        y = 66 + i * 38
        f.rect(96, y, 212, 38, fill_op=0.14 if i % 2 else 0.05)
        f.t(202, y + 25, lab, 16)
    # 纬度方向
    f.arr((62, 240), (62, 80), sw=2.2)
    f.t(62, 66, "北", 15)
    f.t(62, 262, "南", 15)
    # 整体移动方向待判（虚线避开问号圆，分上下两段）
    f.ln((348, 84), (348, 144), sw=2.2, dash=True)
    f.ln((348, 178), (348, 238), sw=2.2, dash=True)
    f.qmark(348, 161, 16)
    f.t(210, 288, "气压带和风带整体移动方向 = ？", 15)
    return f.done()


def f_cng_h059_q2():
    f = Fig("cng_h059_q2")
    f.t(210, 36, "时区与区时（示意）", 17)
    f.box(108, 96, 140, 64, None)
    f.t(108, 88, "中时区（0°经线）", 15)
    f.t(108, 118, "？时", 18)
    f.box(312, 96, 140, 64, None)
    f.t(312, 88, "东八区（北京）", 15)
    f.t(312, 118, "20时", 18)
    f.t(324, 156, "6月1日", 15, anchor="start")
    # 经度轴：两时区之间等分刻度（不标每格数值）
    f.arr((52, 196), (378, 196), sw=2.2)
    f.t(382, 176, "东", 15)
    for i in range(9):
        x = 108 + i * 25.5
        f.ln((x, 186), (x, 206), sw=2.0)
    f.ln((108, 128), (108, 186), sw=2.0, dash=True)
    f.ln((312, 128), (312, 186), sw=2.0, dash=True)
    f.t(210, 240, "中时区区时 = ？时", 16)
    f.t(210, 274, "不考虑夏令时", 15)
    return f.done()


def f_cng_h058_q2():
    f = Fig("cng_h058_q2")
    f.t(210, 36, "同一条纬线上的两点", 17)
    f.sun(210, 92, 17)
    # 纬线（箭头只表方位向东）
    f.arr((48, 206), (372, 206), sw=2.4)
    f.t(382, 186, "东", 15)
    f.t(44, 186, "西", 15)
    for x, lab in ((128, "西侧一点"), (292, "东侧一点")):
        f.dot(x, 206, 5)
        f.ln((x, 206), (x, 168), sw=2.0, dash=True)
        f.t(x, 156, lab, 16)
        f.t(x, 240, "地方时 ？", 15)
    f.qmark(210, 240, 15)
    f.t(210, 288, "东侧与西侧地方时相比 = ？", 15)
    return f.done()


def f_cng_h072_q3():
    f = Fig("cng_h072_q3")
    f.t(210, 36, "某地受气压带、风带交替控制", 16)
    f.box(112, 112, 168, 92, None)
    f.t(112, 92, "夏季", 17)
    f.t(112, 128, "赤道低压带控制", 15)
    f.box(308, 112, 168, 92, None)
    f.t(308, 92, "冬季", 17)
    f.t(308, 128, "信风带控制", 15)
    f.arr((150, 164), (188, 204), sw=2.4)
    f.arr((270, 164), (232, 204), sw=2.4)
    f.box(210, 232, 190, 48, "气候类型 = ？", 16)
    return f.done()


def f_cng_h010_q4():
    f = Fig("cng_h010_q4")
    f.t(210, 34, "山地气温与海拔（示意）", 17)
    # 山体剖面
    f.path([(52, 246), (238, 96), (368, 246)], fill_op=0.08)
    f.ln((40, 246), (392, 246), sw=2.4)
    f.dot(238, 96, 4)
    f.dot(52, 246, 4)
    # 山脚 / 山顶数据（题干给定，山顶海拔待求）
    f.t(52, 224, "山脚", 15)
    f.t(96, 276, "海拔500米 · 20℃", 15)
    f.t(300, 84, "山顶 -4℃", 16)
    f.t(300, 112, "海拔？米", 16)
    # 高差虚线（不标数值）
    f.ln((238, 96), (238, 246), sw=2.0, dash=True)
    f.t(262, 289, "每升高1000米降温约6℃", 14)
    return f.done()


def f_cng_h061_q1():
    f = Fig("cng_h061_q1")
    f.t(210, 32, "6月22日前后 · 地球（示意）", 16)
    cx, cy, r = 180, 152, 78
    f.circ(cx, cy, r, fill_op=0.05)
    # 防泄漏：不画地轴倾斜与昼夜分布，地轴竖直、纬线与之垂直
    f.ln((cx, cy - 88), (cx, cy + 88), sw=2.2, dash=True)
    f.t(cx + 16, cy - 80, "北极", 15, anchor="start")
    f.t(cx + 16, cy + 94, "南极", 15, anchor="start")
    # 纬线示意：赤道与南北回归线（水平椭圆，不标数值）
    for dy, rx in ((-38, 68), (0, 78), (38, 68)):
        f.ell(cx, cy + dy, rx, 12, sw=1.8, dash=True)
    f.t(cx - r - 10, cy - 28, "北半球", 15, anchor="end")
    f.t(cx - r - 10, cy + 44, "南半球", 15, anchor="end")
    # 太阳在正右，平行光线水平向左（止于地球边缘外）
    f.sun(364, cy, 17)
    for dy in (-44, 0, 44):
        f.arr((326, cy + dy), (cx + r + 14, cy + dy), sw=2.0)
    f.t(210, 268, "北半球昼夜长短状况 = ？", 16)
    f.t(210, 290, "示意：未画地轴倾斜与昼夜分布", 13)
    return f.done()


def f_cng_h061_q3():
    f = Fig("cng_h061_q3")
    f.t(210, 34, "冬至日 · 北纬30°正午", 17)
    f.sun(324, 76, 18)
    f.ln((46, 246), (384, 246), sw=2.6)
    for x in range(66, 380, 36):
        f.ln((x, 246), (x - 12, 260), sw=1.8, op=0.55)
    px, py = 164, 246
    f.dot(px, py, 4)
    f.t(px - 14, py - 12, "观测点", 15, anchor="end")
    f.ln((px, py), (px, 132), sw=2.0, dash=True)
    f.t(px - 8, 124, "天顶", 15, anchor="end")
    # 光线角度为示意，不按真实高度角绘制
    f.arr((304, 94), (px + 10, py - 12), sw=2.6)
    f.t(322, 152, "太阳光线", 15)
    # 角弧终点与光线实际倾角一致：atan2(152, 140) ≈ 47.4°
    f.arc(px, py, 54, 0, 47.4)
    f.t(286, 230, "正午太阳高度 = ？", 15)
    f.t(210, 290, "直射南纬23.5°（示意，不按比例量角）", 14)
    return f.done()


# ---------------------------------------------------------------- 生物 7


def f_cnb_h032_q3():
    f = Fig("cnb_h032_q3")
    f.t(210, 34, "植物细胞有丝分裂中期（示意）", 16)
    cx, cy = 146, 162
    # 植物细胞：外层圆角矩形为细胞壁，内层为细胞膜；中期核膜已解体，不画
    f.rect(cx - 104, cy - 84, 208, 168, fill_op=0.05, rx=28)
    f.rect(cx - 94, cy - 74, 188, 148, sw=1.8, rx=22)
    f.t(58, 66, "细胞壁", 13)
    f.ln((74, 70), (86, 80), sw=1.8)
    # 纺锤丝与赤道板（虚线）
    f.ln((cx, 84), (cx, 240), sw=1.8, dash=True)
    for y in (112, 162, 212):
        f.ln((cx - 88, cy), (cx, y), sw=1.6, op=0.5)
        f.ln((cx + 88, cy), (cx, y), sw=1.6, op=0.5)
        chrom_x(f, cx, y, 14)
    f.t(cx, 272, "染色体仅示意画出部分", 14)
    f.box(340, 162, 136, 128, None)
    f.t(340, 122, "体细胞", 15)
    f.t(340, 150, "12条染色体", 15)
    f.t(340, 186, "核DNA数", 15)
    f.t(340, 214, "= ？", 17)
    return f.done()


def _anaphase(qid, title, somatic, countable=True):
    f = Fig(qid)
    f.t(210, 34, title, 16)
    cx, cy = 210, 138
    f.ell(cx, cy, 150, 78, fill_op=0.05)
    f.dot(cx - 122, cy, 4)
    f.dot(cx + 122, cy, 4)
    f.t(cx - 122, cy - 66, "一极", 14)
    f.t(cx + 122, cy - 66, "一极", 14)
    if countable:
        # 后期：着丝粒被纺锤丝牵引朝向两极，V 形开口背向两极
        # 左半 flip=1（<，尖端朝左极），右半 flip=-1（>，尖端朝右极）
        left = [(-78, -34), (-92, 6), (-74, 40)]
        right = [(78, -34), (92, 6), (74, 40)]
        for dx, dy in left:
            f.ln((cx - 122, cy), (cx + dx, cy + dy), sw=1.6, op=0.5)
        for dx, dy in right:
            f.ln((cx + 122, cy), (cx + dx, cy + dy), sw=1.6, op=0.5)
        for dx, dy in left:
            chrom_v(f, cx + dx, cy + dy, flip=1, s=13)
        for dx, dy in right:
            chrom_v(f, cx + dx, cy + dy, flip=-1, s=13)
    else:
        # 不画可数条数：两组染色体以示意团块表示，不代表实际条数
        for sgn in (-1, 1):
            gx = cx + sgn * 82
            for dy in (-30, 0, 30):
                f.ln((cx + sgn * 122, cy), (gx + sgn * 30, cy + dy),
                     sw=1.6, op=0.5)
            f.ell(gx, cy, 38, 44, fill_op=0.12, dash=True)
            f.t(gx, cy + 7, "…", 20)
    f.t(210, 238, somatic, 13)
    for x, lab in ((74, "染色体数 ？"), (210, "染色单体数 ？"),
                   (346, "核DNA数 ？")):
        f.box(x, 272, 116, 36, lab, 14)
    return f.done()


def f_cnb_h032_q4():
    return _anaphase("cnb_h032_q4", "有丝分裂后期（示意）",
                     "二倍体生物 · 体细胞含8条染色体（仅示意画出部分）")


def f_cnb_h040_q4():
    return _anaphase("cnb_h040_q4", "减数分裂Ⅱ后期（示意）",
                     "二倍体生物 · 体细胞含4条染色体（仅示意过程，不代表条数）",
                     countable=False)


def f_cnb_h048_q3():
    f = Fig("cnb_h048_q3")
    f.t(210, 36, "双链DNA片段（4个碱基对）", 16)
    # 两条链骨架
    f.ln((66, 104), (354, 104), sw=3.0)
    f.ln((66, 196), (354, 196), sw=3.0)
    f.t(52, 110, "链", 15)
    f.t(52, 202, "链", 15)
    for i in range(4):
        x = 108 + i * 68
        f.box(x, 150, 52, 72, None, fill_op=0.06)
        f.t(x, 142, "？", 17)
        f.ln((x - 14, 150), (x + 14, 150), sw=2.0)
        f.t(x, 172, "？", 17)
        f.t(x, 232, "碱基对%d" % (i + 1), 14)
    f.t(210, 278, "碱基排列顺序最多有？种", 16)
    return f.done()


def f_cnb_h027_q4():
    f = Fig("cnb_h027_q4")
    f.t(210, 36, "酵母菌的呼吸（底物为葡萄糖）", 16)
    # 培养瓶
    f.path([(182, 84), (182, 116), (152, 196), (152, 238), (268, 238),
            (268, 196), (238, 116), (238, 84)], close=True, fill_op=0.07)
    f.ln((166, 204), (254, 204), sw=2.0)
    for x, y in ((188, 222), (214, 214), (238, 224)):
        f.circ(x, y, 7, fill_op=0.18, sw=1.8)
    f.t(210, 262, "酵母菌", 15)
    # 气体进出（题干给定量）
    f.box(84, 104, 128, 52, None)
    f.t(84, 98, "吸收 O₂", 15)
    f.t(84, 124, "3 mol", 16)
    # 气体经瓶口进出：左箭头入瓶口、右箭头出瓶口，不穿玻璃壁
    f.path([(148, 96), (188, 62), (200, 84)], sw=2.4, arrow=True)
    f.box(336, 104, 128, 52, None)
    f.t(336, 98, "释放 CO₂", 15)
    f.t(336, 124, "9 mol", 16)
    f.path([(220, 84), (232, 62), (272, 96)], sw=2.4, arrow=True)
    f.t(210, 286, "无氧呼吸耗糖是有氧呼吸的？倍", 15)
    return f.done()


def f_cnb_h044_q3():
    f = Fig("cnb_h044_q3")
    f.t(210, 36, "肺炎链球菌转化实验（示意）", 16)
    f.box(96, 96, 152, 56, None)
    f.t(96, 90, "S型菌的DNA", 15)
    f.t(96, 118, "经DNA酶处理", 15)
    f.arr((178, 96), (206, 96), sw=2.4)
    f.box(286, 96, 152, 56, None)
    f.t(286, 90, "与R型菌混合", 15)
    f.t(286, 118, "培养", 15)
    f.arr((286, 128), (286, 162), sw=2.4)
    # 培养皿与菌落（只出现R型，题干给定结果）
    f.ell(286, 206, 72, 34, fill_op=0.06)
    for x, y in ((248, 198), (282, 214), (316, 196), (296, 190)):
        f.circ(x, y, 8, fill_op=0.20, sw=1.8)
    f.t(120, 212, "只出现", 16)
    f.t(120, 240, "R型菌落", 16)
    f.t(210, 286, "这说明什么？", 16)
    return f.done()


def f_cnb_h046_q3():
    f = Fig("cnb_h046_q3")
    f.t(210, 36, "双链DNA分子（示意）", 16)
    # 双螺旋示意：两条波浪链 + 横档（不表示碱基比例）
    pts1, pts2 = [], []
    for i in range(25):
        x = 62 + i * 7.5
        y = 150 + 52 * math.sin(i * math.pi / 6)
        pts1.append((x, y))
        pts2.append((x, 300 - y))
    # 横档与双链同相位公式，严格起止于两条链之间；波节处跳过
    for k in range(13):
        x = 66 + k * 14.5
        phi = ((x - 62) / 7.5) * math.pi / 6
        y1 = 150 + 52 * math.sin(phi)
        if abs(y1 - 150) < 8:
            continue
        f.ln((x, y1), (x, 300 - y1), sw=1.8, op=0.55)
    f.curve(pts1, sw=2.8)
    f.curve(pts2, sw=2.8)
    f.t(146, 262, "不表示碱基比例", 14)
    f.box(336, 150, 140, 140, None)
    f.t(336, 104, "1000个碱基对", 15)
    f.t(336, 140, "A占全部碱基", 15)
    f.t(336, 166, "20%", 17)
    f.t(336, 202, "G有？个", 16)
    return f.done()


# ---------------------------------------------------------------- 科学 7


def _loop(f, x1=96, x2=324, y1=92, y2=224):
    """矩形回路骨架（上边留给元件分段绘制时不用此函数）。"""
    f.ln((x1, y1), (x2, y1), sw=2.6)
    f.ln((x2, y1), (x2, y2), sw=2.6)
    f.ln((x2, y2), (x1, y2), sw=2.6)
    f.ln((x1, y2), (x1, y1), sw=2.6)


def f_cns_j060_q3():
    f = Fig("cns_j060_q3")
    f.t(210, 36, "两电阻串联", 17)
    # 回路：上边两电阻，下边电源
    f.ln((96, 92), (122, 92), sw=2.6)
    resistor_h(f, 122, 186, 92)
    f.ln((186, 92), (234, 92), sw=2.6)
    resistor_h(f, 234, 298, 92)
    f.ln((298, 92), (324, 92), sw=2.6)
    f.ln((324, 92), (324, 224), sw=2.6)
    f.ln((324, 224), (224, 224), sw=2.6)
    f.ln((196, 224), (96, 224), sw=2.6)
    f.ln((96, 224), (96, 92), sw=2.6)
    # 电源（下边中部，长/短极板竖直，导线接牢至极板 x=196/224）
    f.ln((196, 206), (196, 242), sw=3.2)
    f.ln((224, 214), (224, 234), sw=5.0)
    f.t(210, 272, "电源 6 V", 16)
    f.t(154, 66, "U₁ = 2 V", 16)
    f.t(266, 66, "U₂ = ？ V", 16)
    f.t(154, 126, "电阻1", 14)
    f.t(266, 126, "电阻2", 14)
    return f.done()


def f_cns_j061_q3():
    f = Fig("cns_j061_q3")
    f.t(210, 36, "电阻两端的电压与电流", 16)
    f.ln((96, 96), (162, 96), sw=2.6)
    resistor_h(f, 162, 258, 96)
    f.ln((258, 96), (324, 96), sw=2.6)
    f.ln((324, 96), (324, 224), sw=2.6)
    f.ln((324, 224), (96, 224), sw=2.6)
    f.ln((96, 224), (96, 162), sw=2.6)
    f.ln((96, 146), (96, 96), sw=2.6)
    battery_v(f, 96, 154)
    f.t(56, 160, "电源", 15)
    f.t(210, 66, "R = 10 Ω", 16)
    f.t(210, 132, "两端电压 3 V", 15)
    # 正极在上：下导线常规电流向左回负极
    f.arr((196, 224), (150, 224), sw=2.6)
    f.t(210, 252, "I = ？ A", 16)
    f.t(210, 280, "通过电阻的电流是多少？", 15)
    return f.done()


def f_cns_j058_q4():
    f = Fig("cns_j058_q4")
    f.t(210, 28, "两盏灯并联", 17)
    # 干路与两支路（导线接牢至电池极板 y=194/210）
    f.ln((84, 84), (84, 194), sw=2.6)          # 左干路
    f.ln((84, 210), (84, 232), sw=2.6)
    battery_v(f, 84, 202)
    f.t(48, 208, "电源", 14)
    f.ln((84, 84), (176, 84), sw=2.6)
    f.ln((212, 84), (336, 84), sw=2.6)
    f.ln((84, 160), (176, 160), sw=2.6)
    f.ln((212, 160), (336, 160), sw=2.6)
    f.ln((336, 84), (336, 232), sw=2.6)        # 右汇合
    f.ln((336, 232), (84, 232), sw=2.6)
    lamp(f, 194, 84)
    lamp(f, 194, 160)
    f.t(194, 60, "灯1", 15)
    f.t(194, 196, "灯2", 15)
    f.t(282, 66, "0.3 A", 15)
    f.t(282, 142, "0.5 A", 15)
    f.dot(84, 160, 4)
    f.dot(336, 160, 4)
    # 正极在上：下干线常规电流向左回负极
    f.arr((222, 232), (176, 232), sw=2.6)
    f.t(210, 268, "干路电流 I = ？ A", 16)
    return f.done()


def f_cns_j060_q2():
    f = Fig("cns_j060_q2")
    f.t(210, 36, "3节新干电池串联", 17)
    # 上边三节干电池国标串联 —|┃—|┃—|┃—，下边小灯泡
    # 每节长线（正极）在左、短粗线（负极）在右，导线接牢至极板
    for a, b in ((72, 140), (160, 200), (220, 260), (280, 348)):
        f.ln((a, 96), (b, 96), sw=2.6)
    f.ln((348, 96), (348, 216), sw=2.6)
    f.ln((348, 216), (228, 216), sw=2.6)
    f.ln((192, 216), (72, 216), sw=2.6)
    f.ln((72, 216), (72, 96), sw=2.6)
    for cx in (150, 210, 270):
        f.ln((cx - 10, 78), (cx - 10, 114), sw=3.2)   # 长线极板
        f.ln((cx + 10, 86), (cx + 10, 106), sw=5.0)   # 短粗极板
    lamp(f, 210, 216)
    f.t(210, 258, "电池组电压 = ？ V", 16)
    return f.done()


def f_cns_j106_q2():
    f = Fig("cns_j106_q2")
    f.t(210, 36, "电流通过电阻发热", 17)
    # 电阻丝（螺旋示意）在方框内
    f.rect(126, 96, 168, 96, fill_op=0.06, rx=8)
    pts = []
    for i in range(13):
        pts.append((146 + i * 10.6, 144 + (26 if i % 2 else -26)))
    f.curve(pts, sw=2.8)
    f.ln((64, 144), (126, 144), sw=2.6)
    f.ln((294, 144), (356, 144), sw=2.6)
    f.arr((76, 144), (112, 144), sw=2.6)
    f.t(94, 122, "I = 2 A", 15)
    f.t(210, 222, "R = 10 Ω · 通电 60 s", 15)
    # 热量示意波纹（不标数值结论）
    for x in (168, 210, 252):
        f.curve([(x, 84), (x - 7, 68), (x + 7, 52)], sw=2.2)
    f.t(210, 262, "产生的热量 Q = ？ J", 16)
    return f.done()


def f_cns_j106_q3():
    f = Fig("cns_j106_q3")
    f.t(210, 36, "电流不变，通电时间加倍", 16)
    for cx, tlab, qlab in ((112, "通电时间 t", "热量 Q"),
                           (308, "通电时间 2t", "热量 ？")):
        f.rect(cx - 76, 84, 152, 104, fill_op=0.06, rx=8)
        pts = [(cx - 52 + i * 10.4, 136 + (22 if i % 2 else -22))
               for i in range(11)]
        f.curve(pts, sw=2.6)
        f.t(cx, 106, "I、R 相同", 14)
        f.t(cx, 216, tlab, 15)
        f.t(cx, 244, qlab, 16)
    f.arr((196, 136), (224, 136), sw=2.4)
    f.t(210, 284, "产生的热量变为原来的？倍", 15)
    return f.done()


def f_cns_j062_q2():
    f = Fig("cns_j062_q2")
    f.t(210, 36, "两电阻串联", 17)
    f.ln((96, 96), (120, 96), sw=2.6)
    resistor_h(f, 120, 188, 96)
    f.ln((188, 96), (232, 96), sw=2.6)
    resistor_h(f, 232, 300, 96)
    f.ln((300, 96), (324, 96), sw=2.6)
    f.ln((324, 96), (324, 224), sw=2.6)
    f.ln((324, 224), (96, 224), sw=2.6)
    f.ln((96, 224), (96, 162), sw=2.6)
    f.ln((96, 146), (96, 96), sw=2.6)
    battery_v(f, 96, 154)
    f.t(56, 160, "电源", 15)
    f.t(154, 66, "5 Ω", 16)
    f.t(266, 66, "10 Ω", 16)
    f.t(210, 272, "总电阻 R = ？ Ω", 16)
    return f.done()

# ---------------------------------------------------------------- 化学 4


def f_cnk_j016_q1():
    f = Fig("cnk_j016_q1")
    f.t(210, 30, "电解水实验（示意）", 17)
    # 水槽（底边在电极导线穿出处留口）
    f.path([(70, 134), (70, 230), (142, 230)], sw=2.8)
    f.ln((158, 230), (262, 230), sw=2.8)
    f.path([(278, 230), (350, 230), (350, 134)], sw=2.8)
    f.rect(72, 160, 276, 68, fill_op=0.10, sw=0)
    f.waves(84, 336, 160)
    # 两支倒置集气管：左气体多、右气体少（题干所指较小一端在右）
    # 管内液柱与水槽同为浅灰，气体留白
    for x, gas_h in ((150, 64), (270, 36)):
        gas_bottom = 80 + gas_h
        f.rect(x - 28, gas_bottom, 56, 160 - gas_bottom, fill_op=0.10, sw=0)
        f.path([(x - 30, 198), (x - 30, 78), (x + 30, 78), (x + 30, 198)],
               sw=2.6)
        f.ln((x - 28, gas_bottom), (x + 28, gas_bottom), sw=2.0)
        f.ln((x, 198), (x, 218), sw=3.0)
    f.t(150, 58, "气体较多", 15)
    f.circ(270, 100, 34, sw=2.0, dash=True)
    f.t(270, 58, "气体较少", 15)
    # 电极导线与直流电源
    f.path([(150, 218), (150, 252), (168, 252)], sw=2.4)
    f.path([(270, 218), (270, 252), (252, 252)], sw=2.4)
    f.box(210, 252, 84, 32, "直流电源", 14)
    f.t(210, 286, "体积较小的气体检验现象 = ？", 15)
    return f.done()


def f_cnk_j019_q4():
    f = Fig("cnk_j019_q4")
    f.t(210, 36, "高温煅烧碳酸钙", 17)
    f.box(92, 128, 132, 84, None)
    f.t(92, 118, "CaCO₃", 18)
    f.t(92, 150, "100 g", 16)
    f.arr((166, 128), (224, 128), sw=2.6)
    f.t(195, 110, "高温", 15)
    # 炉火示意（三角火焰轮廓）
    f.path([(182, 158), (195, 136), (208, 158)], fill_op=0.18)
    f.box(316, 92, 132, 60, "CaO", 17)
    f.t(316, 138, "+", 18)
    f.box(316, 182, 132, 60, None)
    f.t(316, 176, "CO₂", 17)
    f.t(316, 202, "？ g", 16)
    f.t(210, 268, "相对原子质量：Ca 40 · C 12 · O 16", 14)
    return f.done()


def f_cnk_h060_q4():
    f = Fig("cnk_h060_q4")
    f.t(210, 36, "电解池阴极析铜（示意）", 16)
    # 电解槽与溶液
    f.path([(84, 118), (84, 250), (336, 250), (336, 118)], sw=2.8)
    f.rect(86, 154, 248, 94, fill_op=0.10, sw=0)
    f.waves(96, 324, 154)
    # 阴极（左）/ 阳极（右）
    f.rect(122, 96, 24, 128, fill_op=0.28)
    f.rect(274, 96, 24, 128, fill_op=0.12)
    f.t(76, 140, "阴极", 15, anchor="end")
    f.t(344, 140, "阳极", 15, anchor="start")
    # 导线与电源
    f.path([(134, 96), (134, 66), (188, 66)], sw=2.4)
    f.path([(286, 96), (286, 66), (232, 66)], sw=2.4)
    f.box(210, 66, 44, 36, "电源", 14)
    # 铜离子向阴极移动（题干阴极反应）
    for x, y in ((196, 186), (232, 214), (196, 230)):
        f.circ(x, y, 16, fill_op=0.16, sw=1.8)
        f.t(x, y + 5, "Cu²⁺", 12)
    f.arr((180, 196), (156, 196), sw=2.2)
    f.t(210, 282, "2 mol 电子通过，析出铜？g（Cu取64）", 14)
    return f.done()


def f_cnk_h031_q3():
    # 画布加宽至 520，保证三分子净距 ≥24px
    f = Fig("cnk_h031_q3", w=520)
    f.t(260, 36, "甲烷、乙烷、丙烷的分子（示意）", 16)

    def alkane(cx, n_c, formula, name):
        cy, rc, rh = 138, 13, 8
        xs = [cx + (i - (n_c - 1) / 2) * 40 for i in range(n_c)]

        def hydrogen(hx, hy):
            f.circ(hx, hy, rh, fill_op=0.10, sw=1.8)
            f.t(hx, hy + 4, "H", 12)

        for x in xs:
            # 氢：端碳3个、中碳2个（上下+外侧）；键线止于圆周外缘
            f.ln((x, cy - rc), (x, cy - 42 + rh), sw=2.0)
            hydrogen(x, cy - 42)
            f.ln((x, cy + rc), (x, cy + 42 - rh), sw=2.0)
            hydrogen(x, cy + 42)
        side = [(xs[0], -1), (xs[-1], 1)] if n_c > 1 else [(xs[0], -1),
                                                            (xs[0], 1)]
        for x, sgn in side:
            f.ln((x + sgn * rc, cy), (x + sgn * (36 - rh), cy), sw=2.0)
            hydrogen(x + sgn * 36, cy)
        for a, b in zip(xs, xs[1:]):
            f.ln((a + rc, cy), (b - rc, cy), sw=2.6)
        for x in xs:
            f.circ(x, cy, rc, fill_op=0.22)
            f.t(x, cy + 6, "C", 15)
        f.t(cx, 222, formula, 16)
        f.t(cx, 248, name, 15)

    alkane(84, 1, "CH₄", "甲烷")
    alkane(252, 2, "C₂H₆", "乙烷")
    alkane(424, 3, "C₃H₈", "丙烷")
    f.t(158, 92, "+CH₂", 14)
    f.t(328, 92, "+CH₂", 14)
    f.t(260, 288, "三者彼此互称为？", 16)
    return f.done()


FIGURES = {
    "cng_h072_q1": f_cng_h072_q1,
    "cng_h059_q2": f_cng_h059_q2,
    "cng_h058_q2": f_cng_h058_q2,
    "cng_h072_q3": f_cng_h072_q3,
    "cng_h010_q4": f_cng_h010_q4,
    "cng_h061_q1": f_cng_h061_q1,
    "cng_h061_q3": f_cng_h061_q3,
    "cnb_h032_q3": f_cnb_h032_q3,
    "cnb_h032_q4": f_cnb_h032_q4,
    "cnb_h040_q4": f_cnb_h040_q4,
    "cnb_h048_q3": f_cnb_h048_q3,
    "cnb_h027_q4": f_cnb_h027_q4,
    "cnb_h044_q3": f_cnb_h044_q3,
    "cnb_h046_q3": f_cnb_h046_q3,
    "cns_j060_q3": f_cns_j060_q3,
    "cns_j061_q3": f_cns_j061_q3,
    "cns_j058_q4": f_cns_j058_q4,
    "cns_j060_q2": f_cns_j060_q2,
    "cns_j106_q2": f_cns_j106_q2,
    "cns_j106_q3": f_cns_j106_q3,
    "cns_j062_q2": f_cns_j062_q2,
    "cnk_j016_q1": f_cnk_j016_q1,
    "cnk_j019_q4": f_cnk_j019_q4,
    "cnk_h060_q4": f_cnk_h060_q4,
    "cnk_h031_q3": f_cnk_h031_q3,
}

# 预览用题干/答案（抄自候选池，仅供预览核对，不进 SVG）
META = {
    'cng_h072_q1': ('geography', '北半球夏季（7 月），气压带和风带整体的移动方向是？', 'B 向北移'),
    'cng_h059_q2': ('geography', '北京时间（东八区）为 6 月 1 日 20 时，此时 0° 经线所在的中时区区时是几时？（按 24 小时制，不考虑夏令时）', '12'),
    'cng_h058_q2': ('geography', '在某条纬线上，东侧一点与西侧一点相比，地方时？', 'A 东侧较早，因为东边先迎来日出'),
    'cng_h072_q3': ('geography', '某地夏季受赤道低压带控制，冬季受信风带控制，该地的气候类型最可能是？', 'D 热带草原气候'),
    'cng_h010_q4': ('geography', '某山脚海拔 500 米，气温 20℃，山顶气温 -4℃。若对流层气温平均每升高 1000 米降低 6℃，山顶的海拔约为多少米？', '4500'),
    'cng_h061_q1': ('geography', '6 月 22 日前后，北半球昼夜长短的状况是？', 'C 昼长夜短，纬度越高昼越长'),
    'cng_h061_q3': ('geography', '冬至日太阳直射南纬 23.5°，北纬 30° 某地的正午太阳高度是多少度？', '36.5'),
    'cnb_h032_q3': ('biology', '某植物体细胞含有 12 条染色体，其有丝分裂中期，一个细胞核中的 DNA 分子数是多少？', '24'),
    'cnb_h032_q4': ('biology', '某二倍体生物体细胞含 8 条染色体，其处于有丝分裂后期的细胞中，染色体数、染色单体数、核 DNA 数依次是？', 'A 16、0、16'),
    'cnb_h040_q4': ('biology', '某二倍体生物体细胞含 4 条染色体，其处于减数分裂Ⅱ后期的细胞中，染色体数、染色单体数、核 DNA 数依次是？', 'A 4、0、4'),
    'cnb_h048_q3': ('biology', '一个由 4 个碱基对构成的双链 DNA 片段，理论上最多有多少种不同的碱基排列顺序？', '256'),
    'cnb_h027_q4': ('biology', '酵母菌在某条件下吸收 O2 3 mol，释放 CO2 9 mol（底物只有葡萄糖）。此时无氧呼吸消耗的葡萄糖是有氧呼吸的多少倍？', '6'),
    'cnb_h044_q3': ('biology', '将 S 型菌的 DNA 用 DNA 酶处理后，再与 R 型菌混合培养，结果只出现 R 型菌落。这说明？', 'D DNA 被水解后失去转化作用，说明 DNA 是转化因子'),
    'cnb_h046_q3': ('biology', '某双链 DNA 分子含 1000 个碱基对，其中腺嘌呤（A）占全部碱基的 20%，则该分子中鸟嘌呤（G）有多少个？', '600'),
    'cns_j060_q3': ('science', '两个电阻串联在 6 V 的电源上，其中一个电阻两端的电压为 2 V，另一个电阻两端的电压是多少 V？（只填数值）', '4'),
    'cns_j061_q3': ('science', '一个 10 Ω 的电阻两端电压为 3 V，通过它的电流是多少 A？（只填数值）', '0.3'),
    'cns_j058_q4': ('science', '两盏灯并联，通过它们的电流分别是 0.3 A 和 0.5 A，干路电流是多少 A？（只填数值）', '0.8'),
    'cns_j060_q2': ('science', '3 节新干电池串联组成的电池组，电压是多少 V？（只填数值）', '4.5'),
    'cns_j106_q2': ('science', '电流 2 A 通过 10 Ω 的电阻，通电 60 s 产生多少 J 的热量？（只填数值）', '2400'),
    'cns_j106_q3': ('science', '电流不变时，把电阻丝的通电时间增加到原来的 2 倍，产生的热量变为原来的多少倍？', 'A 2 倍'),
    'cns_j062_q2': ('science', '5 Ω 和 10 Ω 的电阻串联，总电阻是多少 Ω？（只填数值）', '15'),
    'cnk_j016_q1': ('chemistry', '电解水实验中，体积较小的那一端气体能使？', 'B 带火星的木条复燃'),
    'cnk_j019_q4': ('chemistry', '已知钙 40、碳 12、氧 16。高温煅烧 100 g 碳酸钙，化学方程式为 CaCO3 =高温= CaO + CO2。理论上生成二氧化碳多少克？', '44'),
    'cnk_h060_q4': ('chemistry', '阴极反应为铜离子得到 2 个电子生成铜。当有 2 mol 电子通过时，析出铜多少克？相对原子质量 Cu 取 64。', '64'),
    'cnk_h031_q3': ('chemistry', '甲烷、乙烷、丙烷彼此相差一个或几个 CH2，它们互称为？', 'C 同系物'),
}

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
            if not i.startswith("b6d_"):
                problems.append("%s: id %s 无 b6d_ 前缀" % (qid, i))
        marker_ids += ids
        for m in re.finditer(r'marker-end="url\(#([^)]+)\)"', svg):
            if m.group(1) not in ids:
                problems.append("%s: marker 引用 %s 未定义" % (qid, m.group(1)))
        # 坐标越界检查（元素属性）
        for el in root.iter():
            for attr in ("x", "cx", "x1", "x2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vw + 2):
                    problems.append("%s: %s=%s 横向越界" % (qid, attr, el.get(attr)))
            for attr in ("y", "cy", "y1", "y2"):
                if el.get(attr) is not None and not (-2 <= float(el.get(attr)) <= vh + 2):
                    problems.append("%s: %s=%s 纵向越界" % (qid, attr, el.get(attr)))
            if el.tag.endswith("text") and el.text:
                size = float(el.get("font-size", 16))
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
        # path 坐标越界（粗查 M/L/A 后的数值对）
        for d in re.findall(r'\bd="([^"]+)"', svg):
            nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', d)]
            # A 命令含半径/标志位，只粗查极值
            if nums and (max(nums) > max(vw, vh) + 2 or min(nums) < -2):
                problems.append("%s: path 坐标可能越界 %s" % (qid, d[:60]))
    dup = [i for i in set(marker_ids) if marker_ids.count(i) > 1]
    if dup:
        problems.append("marker id 重复: %s" % dup)
    if len(FIGURES) != 25:
        problems.append("题数 %d != 25" % len(FIGURES))
    if set(META) != set(FIGURES):
        problems.append("META 与 FIGURES id 不一致")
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
           '<title>补图批次6 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次6 D组 · 地理/生物/科学/化学 25题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    from collections import Counter
    print("批次6 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b6d_ 前缀且唯一、坐标/文本不越界。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
