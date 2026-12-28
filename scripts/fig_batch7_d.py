#!/usr/bin/env python3
"""P1 补图批次7 D组：地理7 + 生物7 + 科学7 + 化学4 = 25题原创SVG配图。

只画题干已给的场景/关系/数据/装置设置，待求处留「？」，
不写答案名称、数值或结论词；地理只画教学示意，不涉国界/行政区划；
角度/比例示意不按真实值绘制（注明处除外）。currentColor + viewBox，
marker id 前缀 b7d_ 且逐题唯一；无外链、无 script/image/foreignObject/use。
字号统一 15-18。

选题：全部取自候选池 geo/bio/sci/chem 段，经 Mac 全库核对均无 figure，
无预筛替换（候选池内已避开纯概念/图即答案题）。

用法：
    python3 fig_batch7_d.py                  # 干跑：打印清单并校验
    python3 fig_batch7_d.py --preview preview_d.html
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
        self.mid = "b7d_" + qid.replace("_", "")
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


def chrom_x(f, x, y, s=15, hollow=False):
    """中期染色体（X 形示意）；hollow 用细线+空心着丝点区分同源另一条。"""
    sw = 1.7 if hollow else 3.4
    f.path([(x - s, y - s), (x + s, y + s)], sw=sw)
    f.path([(x + s, y - s), (x - s, y + s)], sw=sw)
    if hollow:
        f.circ(x, y, 3.8, sw=1.7)
    else:
        f.dot(x, y, 3.6)


def chrom_v(f, x, y, flip=1, s=14):
    """后期染色体（V 形示意），flip=1 开口向右。"""
    f.path([(x, y), (x + flip * s, y - s)], sw=3.4)
    f.path([(x, y), (x + flip * s, y + s)], sw=3.4)
    f.dot(x, y, 3.4)


# ---------------------------------------------------------------- 地理 7


def f_cng_h070_q3():
    f = Fig("cng_h070_q3")
    f.t(210, 34, "南半球气旋（示意）", 17)
    # 等压线同心圆（不标气压值、不画旋转/辐合箭头，方向待判）
    for r in (80, 55, 30):
        f.circ(150, 158, r, fill_op=0.05 if r == 80 else None)
    f.dot(150, 158, 4)
    f.t(150, 179, "气旋", 15)
    f.arr((44, 92), (44, 62), sw=2.2)
    f.t(44, 52, "北", 15)
    f.box(322, 112, 156, 58, None)
    f.t(322, 106, "水平旋转方向", 15)
    f.t(322, 132, "= ？", 16)
    f.box(322, 192, 156, 58, None)
    f.t(322, 186, "中心垂直运动", 15)
    f.t(322, 212, "= ？", 16)
    f.t(210, 278, "南半球气旋的水平与垂直运动 = ？", 15)
    return f.done()


def f_cng_h072_q4():
    f = Fig("cng_h072_q4")
    f.t(210, 32, "南半球35°S·大陆西岸", 17)
    # 教学示意海岸：西为海洋、东为大陆，不绘具体国界
    f.rect(40, 52, 128, 92, fill_op=0.10)
    f.t(104, 106, "海洋", 16)
    f.path([(168, 52), (380, 52), (380, 144), (206, 144), (180, 112),
            (168, 84)], close=True, fill_op=0.04)
    f.t(292, 106, "大陆", 16)
    f.dot(176, 104, 5)
    f.t(192, 84, "某地", 15, anchor="start")
    f.t(104, 76, "西", 15)
    for cx, mon, ctrl in ((112, "1月", "副热带高压控制"),
                          (308, "7月", "西风带控制")):
        f.box(cx, 208, 176, 84, None)
        f.t(cx, 188, mon, 17)
        f.t(cx, 216, ctrl, 15)
        f.t(cx, 242, "降水 ？", 16)
    f.t(210, 282, "降水的季节分配 = ？", 16)
    return f.done()


def f_cng_h007_q3():
    f = Fig("cng_h007_q3")
    f.t(210, 32, "地球内部·古登堡面", 17)
    cx, cy = 150, 155
    f.circ(cx, cy, 96, fill_op=0.04)
    f.circ(cx, cy, 57, fill_op=0.10)
    f.dot(cx, cy, 4)
    # 地心标签置于西南空白，避开两条半径线
    f.t(124, 180, "地心", 15)
    f.t(48, 76, "地表", 15)
    f.ln((70, 82), (86, 92), sw=1.8, dash=True)
    # 东北半径分段：地表→古登堡面为深度，古登堡面→地心待求
    f.ln((cx, cy), (218, 87), sw=2.4)
    f.dot(190, 115, 4)
    # 东南虚线半径示总半径
    f.ln((cx, cy), (218, 223), sw=2.0, dash=True)
    # 三条标注同在右侧扇区，引线分别指向对应线段中点
    f.t(322, 92, "深度约2900千米", 15)
    f.ln((262, 88), (208, 99), sw=1.8, dash=True)
    f.t(322, 150, "距地心 ？千米", 16)
    f.ln((262, 146), (176, 133), sw=1.8, dash=True)
    f.t(322, 208, "地球半径6371千米", 15)
    f.ln((252, 204), (190, 192), sw=1.8, dash=True)
    f.t(210, 284, "古登堡面（内圈）·深度不按比例", 15)
    return f.done()


def f_cng_h085_q2():
    f = Fig("cng_h085_q2")
    f.t(210, 34, "山地气温随海拔变化", 17)
    f.path([(56, 244), (210, 84), (364, 244)], fill_op=0.08)
    f.ln((40, 244), (392, 244), sw=2.4)
    f.dot(56, 244, 4)
    f.t(112, 272, "山麓500米·20℃", 15)
    # 右坡海拔3500米处（位置示意）
    f.dot(287, 164, 5)
    f.ln((287, 164), (287, 244), sw=2.0, dash=True)
    f.t(336, 132, "海拔3500米", 15)
    f.t(336, 158, "气温？℃", 16)
    f.t(306, 272, "每升高1000米降6℃", 15)
    return f.done()


def f_cng_h001_q4():
    f = Fig("cng_h001_q4")
    f.t(210, 32, "行星轨道距离（示意）", 17)
    cx, cy = 175, 148
    f.circ(cx, cy, 52, dash=True, sw=1.8)
    f.circ(cx, cy, 82, dash=True, sw=1.8)
    f.sun(cx, cy, 23)
    f.t(cx, cy + 5, "太阳", 15)
    # 地球在内轨道右上方，待判行星在外轨道右侧；标签置于轨道外侧
    f.circ(201, 103, 11, fill_op=0.20)
    f.ln((185, 131), (194, 114), sw=2.0, dash=True)
    f.t(332, 92, "地球", 15)
    f.ln((310, 88), (213, 100), sw=1.8, dash=True)
    f.circ(cx + 82, cy, 11, fill_op=0.20)
    f.ln((cx + 24, cy), (cx + 69, cy), sw=2.0, dash=True)
    f.t(332, 154, "？行星", 16)
    f.ln((302, 148), (270, 148), sw=1.8, dash=True)
    f.t(210, 258, "地球距太阳1天文单位·外侧约1.5", 15)
    f.t(210, 282, "外侧行星表面为固态岩石", 15)
    return f.done()


def f_cng_h041_q4():
    f = Fig("cng_h041_q4")
    f.t(210, 30, "某国城镇化水平", 17)
    # 横轴按年份真实间隔，纵轴0-100%
    for pct in (0, 50, 100):
        y = 232 - pct * 1.7
        f.ln((80, y), (372, y), sw=1.6, dash=(pct != 0), op=0.6)
        f.t(66, y + 5, "%d%%" % pct, 15, anchor="end")
    data = [(1950, 12), (1980, 38), (2010, 72), (2020, 78)]
    pts = [(80 + (yr - 1950) * 4, 232 - pct * 1.7) for yr, pct in data]
    f.path(pts, sw=3.0)
    for (yr, pct), (x, y) in zip(data, pts):
        f.dot(x, y, 4.5)
        # 38% 标在点下方，避开 50% 虚线；其余标在点上方
        f.t(x, y + 25 if pct == 38 else y - 14, "%d%%" % pct, 15)
        f.ln((x, 232), (x, 242), sw=2.0)
    for yr, x in ((1950, 80), (1980, 200), (2010, 320), (2020, 360)):
        f.t(x, 260, str(yr), 15)
    f.t(210, 284, "年均提高最快的时期 = ？", 15)
    return f.done()


def f_cng_h061_q4():
    f = Fig("cng_h061_q4")
    f.t(210, 34, "北极点正午太阳高度", 17)
    # 地平线与天顶方向
    f.ln((48, 220), (372, 220), sw=2.6)
    for x in range(66, 368, 36):
        f.ln((x, 220), (x - 12, 234), sw=1.8, op=0.55)
    f.t(70, 206, "地平线", 15)
    px, py = 130, 220
    f.dot(px, py, 5)
    f.t(px, 252, "北极点", 15)
    f.ln((px, py), (px, 96), sw=2.0, dash=True)
    f.t(px, 84, "天顶", 15)
    # 太阳光线与地平线夹角10°（按题干角度绘制）
    sx, sy = px + 207, py - 36
    f.sun(sx, sy, 17)
    f.arr((sx - 24, sy + 4), (px + 12, py - 2), sw=2.6)
    f.arc(px, py, 64, 0, 10)
    f.t(px + 108, py - 26, "10°", 16)
    f.t(210, 286, "太阳直射点所在纬度 = ？", 16)
    return f.done()


# ---------------------------------------------------------------- 生物 7


def f_cnb_h058_q4():
    f = Fig("cnb_h058_q4")
    f.t(210, 32, "白化病遗传系谱（示意）", 16)
    # 双亲表现型正常（不标基因型，避免直接给出推导结果）
    f.rect(128, 64, 44, 44, fill_op=0.05)
    f.circ(250, 86, 23, fill_op=0.05)
    f.t(150, 54, "父亲", 15)
    f.t(250, 54, "母亲", 15)
    f.t(150, 132, "表现型正常", 15)
    f.t(250, 132, "表现型正常", 15)
    f.ln((172, 86), (227, 86), sw=2.4)
    f.ln((200, 86), (200, 150), sw=2.4)
    f.ln((150, 150), (250, 150), sw=2.4)
    f.ln((150, 150), (150, 172), sw=2.4)
    f.ln((250, 150), (250, 172), sw=2.4)
    # 子代性别题干未注明，用菱形；实心为白化病孩子
    f.path([(150, 172), (174, 196), (150, 220), (126, 196)], close=True,
           fill_op=0.55)
    f.path([(250, 172), (274, 196), (250, 220), (226, 196)], close=True,
           fill_op=0.05)
    f.t(150, 244, "白化病孩子", 15)
    f.t(250, 244, "表现型正常", 15)
    f.t(210, 282, "正常孩子携带致病基因概率 = ？", 15)
    return f.done()


def f_cnb_h041_q3():
    f = Fig("cnb_h041_q3")
    f.t(210, 32, "3对同源染色体（示意）", 16)
    f.ell(150, 150, 106, 82, fill_op=0.05)
    f.t(150, 56, "体细胞", 15)
    # 三对大小不同的同源染色体：实线/细线区分父本母本（不枚举组合）
    for y, s in ((100, 17), (150, 14), (200, 11)):
        chrom_x(f, 118, y, s)
        chrom_x(f, 182, y, s, hollow=True)
    f.arr((264, 150), (292, 150), sw=2.6)
    f.circ(340, 150, 46, dash=True, fill_op=0.06)
    f.t(340, 144, "配子", 16)
    f.t(340, 172, "？种组合", 15)
    f.t(150, 258, "实/细线示一对同源·不考虑交叉互换", 15)
    f.t(210, 282, "配子染色体组合类型最多？种", 15)
    return f.done()


def f_cnb_h119_q4():
    f = Fig("cnb_h119_q4")
    f.t(210, 32, "愈伤组织培养（示意）", 16)
    for cx, name, ratio in ((112, "甲培养基", "比值较高"),
                            (308, "乙培养基", "比值较低")):
        f.t(cx, 66, name, 16)
        f.t(cx, 92, "生长素/细胞分裂素", 15)
        f.t(cx, 116, ratio, 15)
        # 培养皿与愈伤组织团块（不画根/芽结果）
        f.ell(cx, 168, 74, 28, fill_op=0.06)
        f.ell(cx, 156, 74, 28)
        for dx, dy in ((-30, -4), (0, -10), (30, -4), (-14, 4), (16, 4)):
            f.circ(cx + dx, 156 + dy, 11, fill_op=0.20, sw=1.8)
        f.box(cx, 232, 132, 42, "分化结果 ？", 15)
    f.t(210, 282, "甲、乙预期结果分别是？", 15)
    return f.done()


def f_cnb_h071_q4():
    f = Fig("cnb_h071_q4")
    f.t(210, 32, "神经纤维与Na+通道", 16)
    # 神经纤维（横管）与膜上被毒素阻断的Na+通道
    f.rect(52, 128, 316, 64, fill_op=0.06, rx=30)
    f.t(210, 168, "神经纤维内部", 15)
    f.t(116, 108, "膜外 Na+", 15)
    for x in (150, 222, 294):
        f.rect(x - 11, 116, 22, 26, fill_op=0.18)
        f.path([(x - 14, 112), (x + 14, 146)], sw=2.6)
        f.path([(x + 14, 112), (x - 14, 146)], sw=2.6)
    f.t(222, 92, "毒素阻断通道", 15)
    # 刺激电极（左端）
    f.ln((70, 76), (70, 132), sw=3.0)
    f.dot(70, 70, 5)
    f.t(82, 56, "适宜电流刺激", 15, anchor="start")
    f.t(210, 232, "静息电位与动作电位结果 = ？", 15)
    f.t(210, 262, "兴奋能否传导 = ？", 15)
    return f.done()


def f_cnb_h105_q2():
    f = Fig("cnb_h105_q2")
    f.t(210, 32, "营养级同化量（示意）", 16)
    # 能量金字塔两层（宽度不按能量比例）
    f.path([(134, 112), (286, 112), (318, 170), (102, 170)], close=True,
           fill_op=0.16)
    f.t(210, 138, "第三营养级", 15)
    f.t(210, 162, "3000 kJ", 15)
    f.path([(102, 178), (318, 178), (350, 238), (70, 238)], close=True,
           fill_op=0.07)
    f.t(210, 206, "第二营养级", 15)
    f.t(210, 230, "20000 kJ", 15)
    f.arr((374, 228), (374, 124), sw=2.4)
    f.t(374, 106, "能量", 15)
    f.t(210, 276, "第二→第三传递效率 = ？%", 15)
    return f.done()


def _fly(f, cx, cy, filled_eye):
    """果蝇示意：椭圆身体+双翅+眼点（实心红眼/空心白眼）。"""
    f.ell(cx - 26, cy - 20, 24, 10, sw=1.8)
    f.ell(cx + 26, cy - 20, 24, 10, sw=1.8)
    f.ell(cx, cy, 17, 26, fill_op=0.10)
    f.circ(cx, cy - 30, 13, fill_op=0.10)
    for dx in (-6, 6):
        if filled_eye:
            f.dot(cx + dx, cy - 32, 4)
        else:
            f.circ(cx + dx, cy - 32, 4, sw=1.8)


def f_cnb_h042_q4():
    f = Fig("cnb_h042_q4")
    f.t(210, 30, "果蝇眼色杂交（示意）", 16)
    _fly(f, 118, 92, True)
    _fly(f, 292, 92, False)
    f.t(205, 92, "×", 18)
    f.t(118, 140, "红眼雌蝇", 15)
    f.t(292, 140, "白眼雄蝇", 15)
    f.ln((205, 146), (205, 158), sw=2.4)
    f.path([(205, 166), (198, 154), (212, 154)], close=True, fill_op=0.6)
    f.box(205, 184, 220, 38, "F1全为红眼·雌雄互交", 15)
    # F2比例条（题干给定3∶1，不标基因位置/显隐性结论）
    f.rect(70, 210, 210, 32, fill_op=0.22)
    f.rect(280, 210, 70, 32, fill_op=0.04)
    f.t(175, 232, "F2红眼", 15)
    f.t(315, 232, "白眼", 15)
    f.t(210, 262, "红眼∶白眼≈3∶1，白眼全为雄蝇", 15)
    f.t(210, 284, "这表明什么？", 15)
    return f.done()


def f_cnb_j041_q4():
    f = Fig("cnb_j041_q4")
    f.t(210, 32, "近视眼成像（示意）", 16)
    # 眼球：晶状体在左、视网膜在右内壁
    f.circ(252, 158, 84, fill_op=0.04)
    f.ell(196, 158, 16, 40, fill_op=0.16)
    f.t(104, 164, "晶状体", 15)
    f.ln((132, 158), (178, 158), sw=1.8, dash=True)
    f.arc(252, 158, 74, -52, 52, sw=3.2)
    f.t(356, 116, "视网膜", 15)
    # 平行光（两入射箭头严格水平）经晶状体汇聚于视网膜前方，
    # 焦点后沿同一直线发散到视网膜（斜率前后一致）
    focus = (296, 158)
    for y in (118, 198):
        f.arr((48, y), (176, y), sw=2.2)
        f.ln((212, y), focus, sw=2.2)
        f.ln(focus, (324, 158 + (158 - y) * 28 / 84), sw=2.0, dash=True)
    f.dot(focus[0], focus[1], 5)
    f.t(282, 212, "物像", 15)
    f.ln((290, 198), (295, 168), sw=1.8, dash=True)
    f.t(210, 262, "物像落在视网膜前方", 15)
    f.t(210, 284, "应佩戴哪种透镜 = ？", 15)
    return f.done()


# ---------------------------------------------------------------- 科学 7


def f_cns_j062_q3():
    f = Fig("cns_j062_q3")
    f.t(210, 32, "两电阻并联", 17)
    # 上支路R1、中支路R2并联，电源在下边（长极板在左为正极）
    f.ln((84, 84), (164, 84), sw=2.6)
    resistor_h(f, 164, 256, 84)
    f.ln((256, 84), (336, 84), sw=2.6)
    f.ln((84, 158), (164, 158), sw=2.6)
    resistor_h(f, 164, 256, 158)
    f.ln((256, 158), (336, 158), sw=2.6)
    f.ln((84, 84), (84, 232), sw=2.6)
    f.ln((336, 84), (336, 232), sw=2.6)
    f.ln((336, 232), (224, 232), sw=2.6)
    f.ln((196, 232), (84, 232), sw=2.6)
    f.ln((196, 214), (196, 250), sw=3.2)
    f.ln((224, 222), (224, 242), sw=5.0)
    f.dot(84, 158, 4)
    f.dot(336, 158, 4)
    f.t(210, 62, "R1 = 6 Ω", 16)
    f.t(210, 136, "R2 = 12 Ω", 16)
    f.t(282, 212, "电源 6 V", 15)
    # 干路电流方向：自正极沿下边向左（支路电流不标注）
    f.arr((168, 232), (124, 232), sw=2.6)
    f.t(130, 274, "干路电流 I = ？ A", 15)
    return f.done()


def f_cns_j071_q3():
    f = Fig("cns_j071_q3")
    f.t(210, 32, "浮筒浸没在水中", 17)
    f.path([(70, 96), (70, 248), (350, 248), (350, 96)], sw=2.8)
    f.rect(72, 132, 276, 114, fill_op=0.10, sw=0)
    f.waves(84, 336, 132)
    f.t(104, 118, "水面", 15)
    # 浮筒完全浸没（题干给定排开水体积）
    f.rect(172, 156, 84, 62, fill_op=0.22, rx=10)
    f.t(198, 194, "浮筒", 16)
    f.arr((234, 208), (234, 164), sw=2.6, dash=True)
    f.t(300, 192, "F浮 = ？ N", 15)
    f.t(122, 196, "V排=0.02 m³", 15)
    f.t(210, 276, "ρ水=1.0×10³ kg/m³·g取10 N/kg", 15)
    return f.done()


def f_cns_j047_q4():
    f = Fig("cns_j047_q4")
    f.t(210, 30, "超声波测海深（示意）", 16)
    f.waves(48, 372, 96)
    f.t(66, 82, "海面", 15)
    # 船体与发射/接收装置
    f.path([(156, 80), (264, 80), (246, 96), (174, 96)], close=True,
           fill_op=0.14)
    f.rect(192, 58, 36, 22, fill_op=0.14)
    f.t(240, 74, "船", 15, anchor="start")
    # 海底
    f.path([(48, 248), (130, 240), (220, 250), (310, 242), (372, 248)],
           sw=2.6)
    for x in range(70, 368, 38):
        f.ln((x, 250), (x - 10, 262), sw=1.8, op=0.55)
    f.t(66, 232, "海底", 15)
    # 发出与回波（只标往返总时间，不标单程）
    f.arr((196, 104), (196, 232), sw=2.6)
    f.t(168, 172, "发出", 15)
    f.arr((228, 232), (228, 104), sw=2.6, dash=True)
    f.t(258, 172, "回波", 15)
    f.t(112, 140, "往返4 s", 15)
    f.t(112, 196, "声速1500 m/s", 15)
    f.ln((322, 96), (322, 248), sw=2.0, dash=True)
    f.ln((312, 96), (332, 96), sw=2.0)
    f.ln((312, 248), (332, 248), sw=2.0)
    f.t(352, 164, "海深", 15)
    f.t(352, 190, "？ m", 15)
    f.t(210, 288, "海水深度 = ？ m", 15)
    return f.done()


def f_cns_p085_q4():
    f = Fig("cns_p085_q4")
    f.t(210, 32, "磁铁N极与地磁极", 16)
    # 指南针：N极指向北方（题干给定）
    f.circ(108, 160, 62, fill_op=0.05)
    f.path([(108, 110), (124, 160), (92, 160)], close=True, fill_op=0.50)
    f.path([(108, 210), (124, 160), (92, 160)], close=True, fill_op=0.08)
    f.t(132, 126, "N", 16)
    f.t(132, 198, "S", 16)
    f.t(108, 246, "指南针", 15)
    f.arr((108, 92), (108, 66), sw=2.2)
    f.t(108, 56, "北", 15)
    # 地球与地理北极附近（地磁极性待判，不标注）
    f.circ(302, 160, 70, fill_op=0.04)
    f.ln((302, 78), (302, 242), sw=2.0, dash=True)
    f.dot(302, 90, 5)
    f.t(302, 66, "地理北极附近", 15)
    f.qmark(280, 128, 17)
    f.t(340, 246, "地球", 15)
    f.t(210, 282, "地理北极附近是地磁？极", 15)
    return f.done()


def f_cns_j130_q4():
    f = Fig("cns_j130_q4")
    f.t(210, 34, "昆虫种群年龄结构", 17)
    f.ln((128, 76), (128, 228), sw=2.4)
    # 只画题干给定的幼年多、老年少（条长示意，不画趋势结论）
    f.rect(128, 92, 214, 40, fill_op=0.26)
    f.t(235, 118, "幼年个体很多", 15)
    f.rect(128, 168, 62, 40, fill_op=0.10)
    f.t(202, 194, "老年个体很少", 15, anchor="start")
    f.t(92, 118, "幼年", 15)
    f.t(92, 194, "老年", 15)
    f.t(210, 252, "条长仅示意多少", 15)
    f.t(210, 282, "今后种群数量趋势 = ？", 15)
    return f.done()


def f_cns_p216_q2():
    f = Fig("cns_p216_q2")
    f.t(210, 34, "日食时日、月、地位置", 16)
    f.ln((48, 152), (378, 152), sw=1.8, dash=True, op=0.6)
    f.sun(74, 152, 24)
    f.t(74, 206, "太阳", 15)
    # 月球位于日地之间（日食几何），浅色绘制，不以深色暗示月相，
    # 不标注月相名称/农历日期
    f.circ(212, 152, 20, fill_op=0.16)
    f.t(212, 206, "月球", 15)
    f.circ(334, 152, 34, fill_op=0.08)
    f.t(334, 206, "地球", 15)
    f.path([(104, 134), (194, 140)], sw=2.0)
    f.path([(104, 170), (194, 164)], sw=2.0)
    f.path([(228, 140), (302, 150)], sw=2.0, dash=True)
    f.path([(228, 164), (302, 154)], sw=2.0, dash=True)
    f.t(262, 122, "影子", 15)
    f.t(210, 252, "距离与大小不按比例", 15)
    f.t(210, 282, "日食通常发生在农历？", 15)
    return f.done()


def f_cns_j059_q4():
    f = Fig("cns_j059_q4")
    f.t(210, 34, "导线均匀拉长（示意）", 16)
    # 原导线与拉长后导线（长度2倍，粗细变化仅示意，不标面积倍数）
    f.rect(70, 84, 140, 34, fill_op=0.20, rx=6)
    f.t(140, 106, "原导线", 15)
    f.ln((70, 136), (210, 136), sw=2.0)
    f.ln((70, 128), (70, 144), sw=2.0)
    f.ln((210, 128), (210, 144), sw=2.0)
    f.t(140, 160, "原长 L", 15)
    f.t(292, 106, "电阻 R", 15)
    # 拉长后厚度仅示意变细（不取减半、也不取 1/√2 精确值，防量读）
    f.rect(70, 186, 280, 26, fill_op=0.20, rx=6)
    f.ln((70, 228), (350, 228), sw=2.0)
    f.ln((70, 220), (70, 236), sw=2.0)
    f.ln((350, 220), (350, 236), sw=2.0)
    f.t(210, 252, "拉长后 2L", 15)
    f.t(210, 282, "电阻变为原来的？倍", 15)
    return f.done()


# ---------------------------------------------------------------- 化学 4


def f_cnk_j019_q3():
    f = Fig("cnk_j019_q3")
    f.t(210, 30, "电解水（示意）", 17)
    # 水槽与两支倒置集气管：管顶 y=72，氢气柱 48px、氧气柱 24px
    # （氢二氧一，液面越低气柱越长）
    f.path([(76, 118), (76, 188), (344, 188), (344, 118)], sw=2.6)
    f.rect(78, 140, 264, 46, fill_op=0.10, sw=0)
    f.waves(88, 332, 140)
    for x, gas_bottom, lab in ((152, 120, "H2"), (268, 96, "O2")):
        f.rect(x - 27, gas_bottom, 54, 140 - gas_bottom, fill_op=0.04, sw=0)
        f.path([(x - 29, 176), (x - 29, 72), (x + 29, 72), (x + 29, 176)],
               sw=2.4)
        f.ln((x - 27, gas_bottom), (x + 27, gas_bottom), sw=2.0)
        f.t(x, 60, lab, 16)
    f.path([(152, 176), (152, 206), (162, 206)], sw=2.2)
    f.path([(268, 176), (268, 206), (258, 206)], sw=2.2)
    f.box(210, 206, 96, 28, "直流电源", 15)
    # 质量关系（不写配平系数，待求氧气质量）
    f.box(96, 248, 132, 36, "水 36 g", 15)
    f.arr((172, 248), (210, 248), sw=2.6)
    f.t(191, 236, "电解", 15)
    f.box(282, 248, 132, 36, "氧气 ？ g", 15)
    f.t(210, 286, "相对原子质量 H取1·O取16", 15)
    return f.done()


def f_cnk_h082_q4():
    f = Fig("cnk_h082_q4")
    f.t(210, 34, "分子式同为 C2H6O", 16)
    # 黑盒对比：题干未给结构简式/官能团，卡片内结构留「？」不画出
    for cx, name in ((112, "乙醇（C2H6O）"), (308, "甲醚（C2H6O）")):
        f.box(cx, 128, 168, 112, None)
        f.t(cx, 104, name, 16)
        f.qmark(cx, 148, 18)
    f.t(210, 216, "两者性质不同", 15)
    f.t(210, 248, "原子连接方式 / 结构 = ？", 15)
    f.t(210, 282, "同时考虑结构，合理结论 = ？", 15)
    return f.done()


def f_cnk_h057_q1():
    f = Fig("cnk_h057_q1")
    f.t(210, 32, "强酸与强碱中和滴定", 16)
    # 滴定管（刻度示意，不标已知/未知浓度）
    f.rect(136, 54, 28, 112, fill_op=0.08)
    for y in range(66, 162, 16):
        f.ln((136, y), (148, y), sw=1.8)
    f.path([(136, 166), (164, 166), (152, 192)], close=True, fill_op=0.08)
    f.circ(150, 204, 5, fill_op=0.30, sw=1.8)
    f.t(96, 116, "滴定管", 15)
    # 锥形瓶
    f.path([(138, 216), (162, 216), (162, 234), (202, 272), (98, 272),
            (138, 234)], close=True, fill_op=0.06)
    f.ln((116, 254), (184, 254), sw=2.0)
    f.t(84, 252, "锥形瓶", 15)
    f.box(306, 132, 156, 84, None)
    f.t(306, 112, "强酸与强碱溶液", 15)
    f.t(306, 140, "主要目的", 15)
    f.t(306, 166, "= ？", 16)
    f.t(306, 232, "逐滴加入", 15)
    f.arr((252, 196), (196, 226), sw=2.2, dash=True)
    return f.done()


def f_cnk_j037_q2():
    f = Fig("cnk_j037_q2")
    f.t(210, 30, "过滤操作（示意）", 17)
    # 倾倒的烧杯：杯口下沿靠玻璃棒，液流沿棒引流（一贴二低三靠）
    f.path([(132, 92), (112, 44), (44, 58), (64, 106)], close=True,
           fill_op=0.08)
    f.ln((70, 92), (124, 76), sw=2.0)
    f.t(72, 36, "烧杯", 15)
    # 玻璃棒：上端承接烧杯口，下端斜靠滤纸三层处（左侧纸面）
    f.ln((132, 92), (198, 160), sw=3.6)
    f.curve([(140, 102), (168, 132), (194, 158)], sw=2.0)
    f.t(96, 150, "玻璃棒", 15)
    f.ln((122, 142), (148, 112), sw=1.8, dash=True)
    # 漏斗与滤纸（虚线为滤纸，边缘已标出；漏斗内不画液面位置，待判）
    f.path([(150, 118), (300, 118), (236, 182), (236, 222)], sw=2.6)
    f.path([(150, 118), (214, 182), (214, 222)], sw=2.6)
    f.path([(164, 130), (286, 130), (230, 176)], sw=2.0, dash=True)
    f.path([(164, 130), (220, 176)], sw=2.0, dash=True)
    f.ln((288, 128), (318, 106), sw=1.8, dash=True)
    f.t(352, 102, "滤纸边缘", 15)
    f.t(330, 168, "漏斗", 15)
    f.qmark(225, 150, 15)
    # 承接烧杯：漏斗下端尖口轻靠烧杯内壁（右壁）
    f.path([(168, 206), (168, 266), (236, 266), (236, 206)], sw=2.6)
    f.rect(170, 240, 64, 24, fill_op=0.12, sw=0)
    f.ln((170, 240), (234, 240), sw=2.0)
    f.circ(233, 231, 3.6, fill_op=0.30, sw=1.8)
    f.t(104, 252, "承接烧杯", 15)
    f.t(210, 286, "过滤时液面应怎样 = ？", 15)
    return f.done()


FIGURES = {
    "cng_h070_q3": f_cng_h070_q3,
    "cng_h072_q4": f_cng_h072_q4,
    "cng_h007_q3": f_cng_h007_q3,
    "cng_h085_q2": f_cng_h085_q2,
    "cng_h001_q4": f_cng_h001_q4,
    "cng_h041_q4": f_cng_h041_q4,
    "cng_h061_q4": f_cng_h061_q4,
    "cnb_h058_q4": f_cnb_h058_q4,
    "cnb_h041_q3": f_cnb_h041_q3,
    "cnb_h119_q4": f_cnb_h119_q4,
    "cnb_h071_q4": f_cnb_h071_q4,
    "cnb_h105_q2": f_cnb_h105_q2,
    "cnb_h042_q4": f_cnb_h042_q4,
    "cnb_j041_q4": f_cnb_j041_q4,
    "cns_j062_q3": f_cns_j062_q3,
    "cns_j071_q3": f_cns_j071_q3,
    "cns_j047_q4": f_cns_j047_q4,
    "cns_p085_q4": f_cns_p085_q4,
    "cns_j130_q4": f_cns_j130_q4,
    "cns_p216_q2": f_cns_p216_q2,
    "cns_j059_q4": f_cns_j059_q4,
    "cnk_j019_q3": f_cnk_j019_q3,
    "cnk_h082_q4": f_cnk_h082_q4,
    "cnk_h057_q1": f_cnk_h057_q1,
    "cnk_j037_q2": f_cnk_j037_q2,
}

# 预览用题干/答案（抄自 Mac 题库，仅供预览核对，不进 SVG）
META = {
    'cng_h070_q3': ('geography', '南半球气旋的水平气流旋转方向和中心气流垂直运动是？', 'B 顺时针辐合，中心气流上升'),
    'cng_h072_q4': ('geography', '南半球 35°S 附近大陆西岸某地，1 月受副热带高压控制，7 月受西风带控制，该地降水的季节分配是？', 'A 7 月前后多雨，1 月前后少雨'),
    'cng_h007_q3': ('geography', '古登堡面平均深度约为 2900 千米，地球平均半径取 6371 千米，古登堡面距地心约多少千米？', '3471'),
    'cng_h085_q2': ('geography', '山麓海拔 500 米，气温 20℃。海拔每升高 1000 米气温下降 6℃，海拔 3500 米处的气温是多少℃？', '2'),
    'cng_h001_q4': ('geography', '地球与太阳的平均距离为 1 天文单位。一颗行星位于地球轨道外侧，距太阳约 1.5 天文单位，表面为固态岩石，这颗行星最可能是？', 'B 火星'),
    'cng_h041_q4': ('geography', '某国城镇化水平：1950 年 12%，1980 年 38%，2010 年 72%，2020 年 78%。年均提高最快的时期是？', 'B 1980—2010 年'),
    'cng_h061_q4': ('geography', '某日北极点在正午时太阳高度为 10°，这一天太阳直射点所在的纬度是？', 'B 北纬 10°'),
    'cnb_h058_q4': ('biology', '一对表现型正常的夫妇已生过一个白化病（常染色体隐性遗传）孩子，他们表现型正常的孩子中，携带白化病致病基因的概率是多少？请用分数表示。', '2/3'),
    'cnb_h041_q3': ('biology', '某二倍体生物的体细胞中有 3 对同源染色体。不考虑交叉互换，该生物产生的配子中，染色体组合的类型最多有多少种？', '8'),
    'cnb_h119_q4': ('biology', '用某植物的愈伤组织分别培养：甲培养基中生长素与细胞分裂素的比值较高，乙培养基中该比值较低。预期的结果是？', 'D 甲培养基中主要长根，乙培养基中主要长芽'),
    'cnb_h071_q4': ('biology', '某毒素能特异性阻断神经纤维膜上的 Na+ 通道，用适宜电流刺激用该毒素处理后的神经纤维，预期结果是？', 'D 静息电位仍存在，但不能产生动作电位，兴奋无法传导'),
    'cnb_h105_q2': ('biology', '某生态系统中，第二营养级的同化量为 20000 kJ，第三营养级的同化量为 3000 kJ。第二营养级到第三营养级的能量传递效率是百分之几（填数值，不带百分号）？', '15'),
    'cnb_h042_q4': ('biology', '红眼雌果蝇与白眼雄果蝇杂交，F1 全为红眼，F1 雌雄互交，F2 中红眼∶白眼约为 3∶1，且白眼全为雄蝇。该结果表明？', 'C 眼色基因位于 X 染色体上，红眼为显性，性状分离与性别相关联'),
    'cnb_j041_q4': ('biology', '近视若是眼球前后径过长或晶状体曲度过大，物像落在视网膜前方，应佩戴？', 'B 凹透镜'),
    'cns_j062_q3': ('science', 'R1 = 6 Ω 和 R2 = 12 Ω 并联在 6 V 电源上，干路电流是多少 A？（只填数值）', '1.5'),
    'cns_j071_q3': ('science', '一个浮筒浸没在水中时排开水的体积为 0.02 m³，它最多能提供多大的浮力？（ρ水 = 1.0×10³ kg/m³，g 取 10 N/kg，只填数值）', '200'),
    'cns_j047_q4': ('science', '向海底发出超声波，经 4 s 收到回波。海水中声速取 1500 m/s，海水深多少 m？（只填数值）', '3000'),
    'cns_p085_q4': ('science', '磁铁的 N 极指向地理北方，说明地球的地理北极附近是地磁的什么极？', 'B S 极'),
    'cns_j130_q4': ('science', '某昆虫种群的年龄结构中，幼年个体很多、老年个体很少。在今后一段时间内，这个种群的数量最可能？', 'C 不断增长'),
    'cns_p216_q2': ('science', '日食通常发生在农历的哪一天？', 'C 初一（新月）'),
    'cns_j059_q4': ('science', '把一根导线均匀拉长到原来的 2 倍，它的电阻怎样变化？', 'A 变为原来的 4 倍'),
    'cnk_j019_q3': ('chemistry', '已知氢的相对原子质量为 1，氧为 16。电解 36 g 水，理论上生成氧气多少克？', '32'),
    'cnk_h082_q4': ('chemistry', '分子式都是 C2H6O 的乙醇和甲醚性质不同。同时用上结构和研究方法，合理的结论是？', 'C 分子式相同仍可能结构不同，所以还要靠官能团信息区分'),
    'cnk_h057_q1': ('chemistry', '强酸与强碱的中和滴定，主要目的是？', 'C 测定未知酸或碱的浓度'),
    'cnk_j037_q2': ('chemistry', '过滤时，液面应？', 'D 低于滤纸边缘'),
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
            if not i.startswith("b7d_"):
                problems.append("%s: id %s 无 b7d_ 前缀" % (qid, i))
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
           '<title>补图批次7 D组预览</title><style>'
           'body{font-family:"Noto Sans CJK SC",sans-serif;margin:24px;'
           'background:#f6f6f4;color:#222}'
           'section{background:#fff;border:1px solid #ddd;border-radius:10px;'
           'padding:16px 20px;margin:0 auto 20px;max-width:560px}'
           'h2{font-size:16px;margin:0 0 8px}p{margin:4px 0}'
           '.ans{color:#a33}.fig{color:#222}.fig svg{width:100%;height:auto}'
           '</style></head><body><h1 style="text-align:center">'
           '补图批次7 D组 · 地理/生物/科学/化学 25题</h1>'
           + "".join(cards) + '</body></html>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


def main(argv):
    problems = validate()
    from collections import Counter
    print("批次7 D组：%d 题 %s" % (len(FIGURES),
          dict(Counter(META[q][0] for q in FIGURES))))
    for qid in FIGURES:
        print("  %s  %s" % (qid, META[qid][0]))
    if problems:
        print("校验失败 %d 项：" % len(problems))
        for p in problems:
            print("  !", p)
        return 1
    print("校验通过：SVG 合法 XML、含 viewBox、无外链/script/image/"
          "foreignObject/use、marker id b7d_ 前缀且唯一、坐标/文本不越界。")
    if "--preview" in argv:
        i = argv.index("--preview")
        if i + 1 >= len(argv):
            print("--preview 需要路径参数")
            return 2
        print("预览已生成：", preview(argv[i + 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
