#!/usr/bin/env python3
"""P1 补图批次4 D组：地理/生物/科学 25题（地理9、生物9、科学7）。

原创自绘内联 SVG，只画题干已给的空间/关系/数据/实验设置，
不写答案名称、不画待求结论（待求处留「？」）；地理只画教学示意，
不涉国界/行政区划。currentColor + viewBox，marker id 前缀 b4d_
且逐题唯一；无外部引用、无 script/image/use。

默认运行只生成并校验、打印 ID 清单，不改 questions.json：
    python3 scripts/fig_batch4_d.py
确认无误后由整合方显式写入（只加/更新 figure 字段）：
    python3 scripts/fig_batch4_d.py --apply
写入后须再跑 python3 scripts/split_questions.py 同步拆分文件。
"""
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

FONT = ('fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, '
        'sans-serif" font-weight="650"')


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0")


class Fig:
    """360x260 教学示意画布；marker 每题一个、id 全批唯一。"""

    def __init__(self, qid, w=360, h=260):
        self.qid, self.w, self.h = qid, w, h
        self.mid = "b4d_" + qid.replace("_", "")
        self.b = ['<defs><marker id="%s" markerWidth="8" markerHeight="8" '
                  'refX="7" refY="3.2" orient="auto">'
                  '<path d="M0,0.4 L7,3.2 L0,6 Z" fill="currentColor"/>'
                  '</marker></defs>' % self.mid]

    def raw(self, s):
        self.b.append(s)

    def t(self, x, y, s, size=15, anchor="middle"):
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
        """平滑曲线（二次贝塞尔串联），pts 为走向点。"""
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

    def box(self, x, y, w, h, label=None, size=15, fill_op=0.10, sw=2.4,
            dash=False):
        if fill_op:
            self.b.append('<rect x="%s" y="%s" width="%s" height="%s" '
                          'fill="currentColor" fill-opacity="%s"/>'
                          % (n(x), n(y), n(w), n(h), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" '
                      'fill="none" stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(w), n(h), n(sw), extra))
        if label:
            self.t(x + w / 2, y + h / 2 + size * 0.36, label, size)

    def ground(self, x1, x2, y):
        self.ln((x1, y), (x2, y), 2.6)
        x = x1 + 6
        while x < x2 - 4:
            self.ln((x + 8, y), (x, y + 9), 1.4)
            x += 12

    def compass(self, x, y, r=30):
        self.arr((x, y + r), (x, y - r), 2.2)
        self.t(x, y - r - 8, "北", 15)
        self.ln((x - r, y), (x + r, y), 1.6)
        self.t(x + r + 13, y + 5, "东", 14)
        self.t(x, y + r + 20, "南", 14)
        self.t(x - r - 13, y + 5, "西", 14)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" '
                'viewBox="0 0 %s %s">%s</svg>'
                % (n(self.w), n(self.h), "".join(self.b)))


# ------------------------------------------------------------------ 地理 9
def g013q4():
    """北半球近地面：只画给定的气压梯度力（南→北）与方位，不画风向。"""
    f = Fig("cng_h013_q4")
    f.t(180, 34, "北半球 · 近地面", 16)
    # 等压线（水平示意，不标数值）
    for y in (78, 128, 178):
        f.ln((56, y), (304, y), 1.8, dash=True, op=0.65)
    f.t(304, 68, "等压线", 13, "end")
    # 给定梯度力：由南指向北
    f.arr((180, 196), (180, 84), 3.4)
    f.t(196, 146, "水平气压梯度力", 15, "start")
    f.t(196, 168, "由南指向北", 14, "start")
    f.dot(180, 196, 4.5)
    f.t(180, 222, "某地", 14)
    f.compass(62, 200, 20)
    f.t(292, 224, "风向？", 16)
    return f.svg()


def g019q4():
    """甲低纬→高纬、乙高纬→低纬：只画流向与纬度，不写暖流/寒流及气候影响。"""
    f = Fig("cng_h019_q4")
    # 纬度带
    for y, lab in ((58, "高纬"), (128, "中纬"), (198, "低纬")):
        f.ln((36, y), (324, y), 1.6, dash=True, op=0.6)
        f.t(36, y - 9, lab, 13, "start")
    # 海岸示意（无国界）：右侧陆地
    f.path([(268, 36), (252, 92), (266, 150), (254, 224), (324, 224),
            (324, 36)], 2.4, close=True, fill_op=0.10)
    f.t(296, 168, "沿岸", 14)
    f.t(120, 40, "海洋", 14)
    # 甲：低纬流向高纬（向上）；乙：高纬流向低纬（向下）
    f.curve([(112, 204), (104, 150), (112, 96), (108, 62)], 3.2, arrow=True)
    f.t(76, 168, "甲洋流", 15)
    f.curve([(196, 60), (204, 112), (196, 164), (200, 202)], 3.2,
            arrow=True)
    f.t(228, 168, "乙洋流", 15)
    f.t(180, 244, "对沿岸气候的影响？", 15)
    return f.svg()


def g022q4():
    """U 形谷横剖面：只画题干给定的谷形，不画成因。"""
    f = Fig("cng_h022_q4")
    f.t(180, 36, "山区谷地横剖面", 16)
    # 两侧山体 + U 形谷底
    f.path([(28, 74), (104, 74), (126, 150), (146, 190), (214, 190),
            (234, 150), (256, 74), (332, 74)], 3.0)
    f.path([(28, 74), (104, 74), (126, 150), (146, 190), (214, 190),
            (234, 150), (256, 74), (332, 74), (332, 224), (28, 224)],
           1.6, close=True, fill_op=0.08)
    # 谷底小溪（只示意位置，不暗示成因）
    f.curve([(152, 186), (180, 182), (208, 186)], 2.2)
    f.t(180, 246, "谷底宽阔", 14)
    f.t(66, 62, "两壁陡峭", 14)
    f.t(294, 62, "“U”形", 15)
    f.ln((104, 82), (120, 140), 1.5, dash=True, op=0.7)
    f.ln((256, 82), (240, 140), 1.5, dash=True, op=0.7)
    return f.svg()


def g030q4():
    """地震后上游水位上升成新湖：只画现象，下游与湖之间留「？」。"""
    f = Fig("cng_h030_q4")
    f.t(180, 34, "强烈地震后 · 山区河流", 16)
    # 山体
    f.path([(20, 210), (78, 96), (128, 164), (168, 84), (224, 168),
            (272, 104), (340, 210)], 2.8)
    f.path([(20, 210), (78, 96), (128, 164), (168, 84), (224, 168),
            (272, 104), (340, 210)], 1.4, close=True, fill_op=0.07)
    # 上游新湖（水面）与上升箭头（题干给定）
    f.path([(44, 158), (150, 158), (162, 210), (36, 210)], 2.2,
           close=True, fill_op=0.22)
    f.t(104, 200, "新湖泊", 15)
    f.arr((56, 198), (56, 164), 2.6)
    f.t(104, 178, "水位上升", 13)
    # 下游河道
    f.curve([(238, 196), (282, 202), (326, 196)], 2.6)
    f.t(286, 224, "河流下游", 14)
    f.t(196, 196, "？", 24)
    f.t(196, 224, "为何成湖", 13)
    return f.svg()


def g042q3():
    """热岛环流：画给定近地面风（郊区→市区）与近郊污染企业，不画污染物去向。"""
    f = Fig("cng_h042_q3")
    f.ground(24, 336, 208)
    # 郊区工厂（左）
    f.box(38, 150, 62, 58, None, fill_op=0.12)
    f.box(50, 104, 14, 48, None, fill_op=0.18)
    for x, y, r in ((57, 92, 7), (57, 76, 9), (57, 58, 11)):
        f.circ(x, y, r, 1.8, fill_op=0.14)
    f.t(69, 230, "近郊污染企业", 13)
    # 市区楼群（右）
    for x, h in ((238, 92), (272, 122), (306, 78)):
        f.box(x, 208 - h, 28, h, None, fill_op=0.14)
        for wy in range(208 - h + 14, 196, 22):
            f.dot(x + 14, wy, 2.2)
    f.t(286, 230, "市区", 14)
    # 给定近地面风
    f.arr((122, 168), (222, 168), 3.2)
    f.t(172, 154, "近地面风", 14)
    f.t(172, 192, "郊区 → 市区", 13)
    # 市区上方上升气流（热岛环流背景，不画污染物路径）
    f.arr((286, 76), (286, 44), 2.2, dash=True)
    f.t(180, 34, "城市热岛环流", 16)
    f.t(172, 112, "污染物将？", 15)
    return f.svg()


def g064q4():
    """坡面破碎→流水带到山麓→山口扇形堆积：三处编号，不写作用名称。"""
    f = Fig("cng_h064_q4")
    # 山体与坡面裂隙
    f.path([(24, 214), (70, 92), (122, 58), (176, 128), (206, 214)], 2.8)
    f.path([(24, 214), (70, 92), (122, 58), (176, 128), (206, 214)],
           1.4, close=True, fill_op=0.07)
    for a, b in (((104, 84), (92, 108)), ((128, 78), (120, 104)),
                 ((148, 98), (138, 122))):
        f.ln(a, b, 1.8)
    for x, y in ((96, 126), (116, 138), (136, 150)):
        f.dot(x, y, 3)
    f.t(92, 44, "① 坡面岩石破碎", 14)
    f.t(92, 240, "昼夜温差", 13)
    # 流水带碎屑下山
    f.curve([(168, 146), (196, 176), (222, 196)], 2.6, arrow=True)
    f.t(238, 138, "② 流水带碎屑", 14)
    # 山口扇形堆积体（平面扇形示意）
    f.path([(232, 196), (286, 162), (322, 182), (330, 214), (244, 214)],
           2.4, close=True, fill_op=0.16)
    f.ln((238, 198), (300, 174), 1.5, dash=True, op=0.7)
    f.ln((238, 198), (318, 198), 1.5, dash=True, op=0.7)
    f.t(290, 242, "③ 山口扇形堆积体", 13)
    f.ground(24, 336, 214)
    return f.svg()


def g065q1():
    """岩层向上拱起：只画拱形岩层，名称留「？」。"""
    f = Fig("cng_h065_q1")
    f.t(180, 40, "褶皱构造剖面", 16)
    # 三层拱形岩层
    for dy, op in ((0, 0.20), (26, 0.12), (52, 0.06)):
        f.curve([(44, 176 + dy), (112, 176 + dy), (150, 104 + dy),
                 (180, 88 + dy), (210, 104 + dy), (248, 176 + dy),
                 (316, 176 + dy)], 2.8)
    # 层间填充示意
    f.raw('<path d="M 44 176 Q 112 176 131 140 Q 150 104 165 96 '
          'Q 180 88 195 96 Q 210 104 229 140 Q 248 176 282 176 '
          'L 316 176 L 316 228 L 44 228 Z" fill="currentColor" '
          'fill-opacity="0.07" stroke="none"/>')
    f.arr((180, 150), (180, 108), 2.6)
    f.t(180, 68, "岩层向上拱起", 15)
    f.t(180, 248, "这种构造叫？", 15)
    return f.svg()


def g068q1():
    """河流出山口流速骤减、泥沙堆积：画山口与扇形堆积面，不写地貌名。"""
    f = Fig("cng_h068_q1")
    # 两侧山体夹山口
    f.path([(20, 56), (108, 56), (142, 128), (118, 214), (20, 214)],
           2.6, close=True, fill_op=0.10)
    f.path([(340, 56), (252, 56), (218, 128), (242, 214), (340, 214)],
           2.6, close=True, fill_op=0.10)
    f.t(62, 96, "山地", 14)
    f.t(298, 96, "山地", 14)
    # 河流出山口后分汊（示意流速骤减后的堆积面）
    f.curve([(180, 62), (180, 112), (180, 140)], 3.2, arrow=True)
    f.t(180, 50, "河流出山口", 15)
    f.path([(180, 140), (118, 214), (242, 214)], 2.4, close=True,
           fill_op=0.16)
    for x in (128, 158, 202, 232):
        f.curve([(180, 146), ((180 + x) / 2, 180), (x, 208)], 1.8,
                dash=True)
    for x, y in ((150, 190), (180, 198), (212, 190), (166, 208), (196, 208)):
        f.dot(x, y, 2.6)
    f.t(180, 238, "流速骤减 · 泥沙堆积 → 地貌？", 14)
    return f.svg()


def g069q2():
    """暖锋剖面：画冷/暖气团与锋面，不画降水位置。"""
    f = Fig("cng_h069_q2")
    f.ground(28, 332, 212)
    # 冷气团（右下楔形）
    f.path([(196, 212), (332, 212), (332, 96)], 0.1,
           close=True, fill_op=0.16)
    f.ln((196, 212), (332, 212), 2.4)
    f.ln((332, 212), (332, 96), 2.4)
    f.t(292, 188, "冷气团", 15)
    # 暖气团（左上，沿锋面爬升方向为题干背景）
    f.path([(28, 212), (196, 212), (332, 96), (332, 52),
            (28, 52)], 0.1, close=True, fill_op=0.06)
    f.ln((28, 212), (196, 212), 2.0)
    f.ln((28, 212), (28, 52), 2.0)
    f.ln((28, 52), (332, 52), 2.0)
    f.ln((332, 52), (332, 96), 2.0)
    f.t(104, 92, "暖气团", 15)
    f.arr((206, 136), (266, 94), 2.8)
    f.arr((126, 192), (186, 150), 2.8)
    # 锋面线
    f.ln((196, 212), (332, 96), 3.0, dash=True)
    f.t(302, 84, "锋面", 14)
    f.t(180, 36, "暖锋剖面（示意）", 16)
    f.t(180, 240, "降水一般出现在哪里？", 15)
    return f.svg()


# ------------------------------------------------------------------ 生物 9
def b017q3():
    """质壁分离细胞：画细胞壁与收缩的原生质层，「质」所指留「？」不写名。"""
    f = Fig("cnb_h017_q3")
    f.t(180, 34, "洋葱鳞片叶外表皮细胞", 15)
    f.t(180, 56, "0.3 g/mL 蔗糖溶液中", 14)
    # 细胞壁（外框）与收缩的原生质层（内团）
    f.box(86, 78, 172, 128, None, fill_op=0.05, sw=3.0)
    f.ell(180, 142, 62, 42, 2.8, fill_op=0.18)
    f.circ(150, 124, 8.5, 2.2, fill_op=0.25)   # 细胞核示意（边缘薄层）
    f.ell(196, 146, 40, 28, 1.8, dash=True)   # 大液泡示意
    # 壁与质层之间的空隙标注
    f.t(180, 232, "发生质壁分离", 15)
    f.arr((272, 110), (238, 128), 2.2)
    f.t(282, 100, "“质”＝？", 13, "start")
    f.t(66, 142, "细胞壁", 13, "end")
    return f.svg()


def b022q3():
    """淀粉/蔗糖两试管 + 淀粉酶 + 斐林试剂水浴：只画设置，结果留「？」。"""
    f = Fig("cnb_h022_q3")
    f.t(180, 34, "等量淀粉酶 · 适温保温", 15)
    f.t(180, 56, "再加斐林试剂并水浴加热", 14)
    for cx, lab in ((112, "淀粉溶液"), (248, "蔗糖溶液")):
        # 试管
        f.path([(cx - 34, 84), (cx - 34, 196), (cx - 20, 214),
                (cx + 20, 214), (cx + 34, 196), (cx + 34, 84)], 2.8)
        f.ln((cx - 40, 84), (cx + 40, 84), 2.8)
        # 液面（不画沉淀颜色/有无）
        f.path([(cx - 34, 140), (cx + 34, 140), (cx + 34, 196),
                (cx + 20, 214), (cx - 20, 214), (cx - 34, 196)], 1.6,
               close=True, fill_op=0.14)
        f.t(cx, 250, lab, 15)
        f.t(cx, 182, "？", 22)
    # 水浴示意
    f.path([(52, 204), (308, 204), (296, 226), (64, 226)], 1.8,
           dash=True, close=True)
    return f.svg()


def b029q4():
    """突然停止光照：画叶绿体与 C3/C5 两框，变化方向留「？」。"""
    f = Fig("cnb_h029_q4")
    # 太阳与被遮挡的光线
    f.circ(62, 58, 20, 2.4, fill_op=0.16)
    for deg in range(0, 360, 45):
        a = math.radians(deg)
        f.ln((62 + 26 * math.cos(a), 58 + 26 * math.sin(a)),
             (62 + 34 * math.cos(a), 58 + 34 * math.sin(a)), 2.0)
    f.ln((108, 84), (168, 122), 2.0, dash=True, op=0.7)
    f.ln((120, 80), (148, 108), 2.6)
    f.ln((148, 80), (120, 108), 2.6)
    f.t(88, 142, "突然停止光照", 14)
    # 叶绿体
    f.ell(248, 128, 86, 58, 2.8, fill_op=0.08)
    for x in (206, 232, 258, 284):
        f.ell(x, 112, 11, 8, 1.8, fill_op=0.16)
        f.ell(x, 142, 11, 8, 1.8, fill_op=0.16)
    f.t(248, 204, "叶绿体", 14)
    # C3 / C5 含量框（不画升降箭头）
    f.box(150, 214, 92, 34, "C3 含量？", 14, fill_op=0.12)
    f.box(254, 214, 92, 34, "C5 含量？", 14, fill_op=0.12)
    f.t(180, 34, "正常光合作用的植物", 15)
    return f.svg()


def b032q1():
    """着丝粒排列在赤道板上：只画题干描述的排列，时期名留「？」。"""
    f = Fig("cnb_h032_q1")
    f.circ(180, 138, 84, 2.8, fill_op=0.05)
    f.t(180, 36, "细胞分裂（示意）", 15)
    # 纺锤丝两极
    f.dot(180, 62, 4)
    f.dot(180, 214, 4)
    # 赤道板虚线
    f.ln((102, 138), (258, 138), 1.8, dash=True, op=0.75)
    f.ln((260, 132), (272, 108), 1.3, dash=True, op=0.7)
    f.t(276, 104, "赤道板", 13, "start")
    # 染色体：X 形，着丝粒落在赤道板上
    for cx in (126, 162, 198, 234):
        for dx, dy in ((-11, -20), (11, -20), (-11, 20), (11, 20)):
            f.ln((cx, 138), (cx + dx, 138 + dy), 3.4)
        f.dot(cx, 138, 4)
        f.ln((180, 62), (cx, 138), 1.3, dash=True, op=0.6)
        f.ln((180, 214), (cx, 138), 1.3, dash=True, op=0.6)
    f.t(180, 248, "着丝粒排列在赤道板上 · 哪个时期？", 14)
    return f.svg()


def b047q1():
    """15N→14N 培养两代离心：画轻带/中带各半的给定结果，不写复制方式名。"""
    f = Fig("cnb_h047_q1")
    f.t(180, 34, "15N 标记 DNA 转入 14N 培养基", 15)
    f.t(180, 56, "培养两代后离心", 14)
    # 离心管
    f.path([(146, 76), (146, 202), (162, 222), (198, 222), (214, 202),
            (214, 76)], 2.8)
    f.ln((140, 76), (220, 76), 2.8)
    # 轻带（上）与中带（下）：各占一半的给定结果
    f.box(150, 112, 60, 14, None, fill_op=0.32, sw=1.6)
    f.box(150, 162, 60, 14, None, fill_op=0.32, sw=1.6)
    f.t(222, 124, "轻带", 14, "start")
    f.t(222, 174, "中带", 14, "start")
    f.t(116, 124, "占一半", 13, "end")
    f.t(116, 174, "占一半", 13, "end")
    f.t(180, 248, "这一结果支持？", 15)
    return f.svg()


def b071q1():
    """静息膜电位外正内负（题干给定）：画膜与电荷，离子运动留「？」。"""
    f = Fig("cnb_h071_q1")
    f.t(180, 36, "神经纤维 · 静息状态", 16)
    # 膜：双层磷脂示意
    for y in (118, 146):
        for x in range(52, 320, 24):
            f.circ(x, y, 7, 1.8, fill_op=0.14)
    f.ln((40, 118), (328, 118), 1.4, dash=True, op=0.6)
    f.ln((40, 146), (328, 146), 1.4, dash=True, op=0.6)
    f.t(40, 96, "膜外", 14, "start")
    f.t(40, 184, "膜内", 14, "start")
    # 外正内负（题干给定）
    for x in (84, 140, 196, 252, 304):
        f.t(x, 92, "＋", 20)
        f.t(x, 196, "－", 20)
    # 通道蛋白（不标离子种类与流向）
    f.box(162, 104, 36, 56, None, fill_op=0.20)
    f.t(180, 224, "主要与哪种离子的运动有关？", 14)
    f.t(180, 56, "膜电位：外正内负", 14)
    return f.svg()


def b077q3():
    """长期缺碘、甲状腺激素不足：画下丘脑-垂体-甲状腺轴，TRH/TSH 留「？」。"""
    f = Fig("cnb_h077_q3", w=400)
    f.t(200, 32, "长期缺碘 · 甲状腺激素合成不足", 15)
    boxes = [(56, "下丘脑", "TRH ？"), (164, "垂体", "TSH ？"),
             (272, "甲状腺", "甲状腺激素 ↓")]
    for x, name, sub in boxes:
        f.box(x, 96, 84, 58, None, fill_op=0.10)
        f.t(x + 42, 122, name, 15)
        f.t(x + 42, 144, sub, 12)
    f.arr((142, 125), (162, 125), 2.8)
    f.arr((250, 125), (270, 125), 2.8)
    # 血液循环背景箭头（不画反馈方向结论）
    f.curve([(314, 164), (260, 204), (140, 204), (98, 164)], 2.0,
            dash=True, arrow=True)
    f.t(200, 226, "经血液循环", 13)
    f.t(200, 248, "TRH 与 TSH 含量如何变化？", 14)
    return f.svg()


def b087q3():
    """三组胚芽鞘单侧光设置：只画锡箔罩位置与光向，不画生长结果。"""
    f = Fig("cnb_h087_q3")
    f.t(180, 34, "三组均给予单侧光（设置示意）", 15)
    groups = [(72, "甲组", "不处理", None), (180, "乙组", "锡箔罩住尖端", "tip"),
              (288, "丙组", "锡箔罩尖端以下", "below")]
    for cx, name, sub, foil in groups:
        f.ground(cx - 38, cx + 38, 204)
        # 胚芽鞘：直立初始状态
        f.path([(cx - 9, 204), (cx - 9, 118), (cx, 100), (cx + 9, 118),
                (cx + 9, 204)], 2.6, close=True, fill_op=0.12)
        if foil == "tip":
            f.box(cx - 14, 96, 28, 34, None, fill_op=0.45, sw=2.0)
        elif foil == "below":
            f.box(cx - 14, 132, 28, 52, None, fill_op=0.45, sw=2.0)
        # 单侧光箭头（左侧来光）
        f.arr((cx - 44, 92), (cx - 16, 108), 2.2)
        f.t(cx, 228, name, 15)
        f.t(cx, 248, sub, 12)
    f.t(36, 76, "光", 14)
    return f.svg()


def b092q4():
    """光照时长与开花数据（题干给定）：柱状呈现 8/10/12 不开花、14/16 开花。"""
    f = Fig("cnb_h092_q4")
    f.t(180, 34, "每天光照时长与开花情况", 15)
    # 坐标轴
    f.arr((62, 208), (326, 208), 2.2)
    f.arr((62, 208), (62, 58), 2.2)
    f.t(330, 252, "光照/小时", 13, "end")
    f.t(54, 50, "是否开花", 13)
    data = [(8, False), (10, False), (12, False), (14, True), (16, True)]
    for i, (h, bloom) in enumerate(data):
        x = 86 + i * 50
        top = 92 if bloom else 168
        f.box(x, top, 34, 208 - top, None,
              fill_op=0.28 if bloom else 0.10)
        f.t(x + 17, top - 12, "开花" if bloom else "不开花", 12)
        f.t(x + 17, 228, str(h), 14)
    return f.svg()


# ------------------------------------------------------------------ 科学 7
def s085q1():
    """两块磁铁 S 极相对靠近：只画设置，结果留「？」。"""
    f = Fig("cns_p085_q1")
    f.t(180, 44, "两块磁铁的 S 极互相靠近", 16)
    # 左磁铁 N|S，右磁铁 S|N（S 极相对）
    f.box(36, 104, 54, 56, "N", 20, fill_op=0.10)
    f.box(90, 104, 54, 56, "S", 20, fill_op=0.34)
    f.box(216, 104, 54, 56, "S", 20, fill_op=0.34)
    f.box(270, 104, 54, 56, "N", 20, fill_op=0.10)
    f.arr((76, 188), (132, 188), 2.6)
    f.arr((284, 188), (228, 188), 2.6)
    f.t(104, 212, "靠近", 13)
    f.t(256, 212, "靠近", 13)
    f.t(180, 140, "？", 26)
    f.t(180, 242, "会怎样？", 15)
    return f.svg()


def s192q3():
    """三张打孔卡片与烛光：画设置与观察位置，不画对齐结论光线。"""
    f = Fig("cns_p192_q3")
    f.t(180, 36, "三张打了小孔的卡片排成一排", 15)
    # 蜡烛（左）
    f.box(44, 150, 22, 58, None, fill_op=0.14)
    f.curve([(55, 150), (46, 132), (55, 114), (64, 132), (55, 150)], 2.2,
            fill_op=0.30)
    f.t(55, 230, "烛光", 14)
    # 三张卡片（侧视），小孔位置错开示意待调整
    for i, (x, hy) in enumerate(((122, 118), (188, 142), (254, 126))):
        f.box(x, 82, 16, 126, None, fill_op=0.12)
        f.circ(x + 8, hy, 6, 2.4, fill_op=0.0)
        f.t(x + 8, 230, "卡片%d" % (i + 1), 13)
    # 观察者眼睛（右）
    f.ell(322, 132, 18, 11, 2.4)
    f.dot(322, 132, 4)
    f.t(322, 164, "眼睛", 13)
    f.t(180, 252, "小孔怎样时才能看到烛光？", 14)
    return f.svg()


def sj048q3():
    """黑板字从各方向可见（题干给定）：只画黑板与多方位观察者，不画反射光路。"""
    f = Fig("cns_j048_q3")
    # 黑板
    f.box(120, 58, 150, 104, None, fill_op=0.10, sw=3.0)
    f.t(195, 104, "黑板上的字", 16)
    # 光源（只示意有光，不画入射/反射光路，避免图即答案）
    f.circ(52, 56, 15, 2.2, fill_op=0.18)
    f.t(52, 90, "光", 14)
    for x, y in ((84, 200), (196, 218), (320, 200)):
        f.ell(x, y, 15, 9, 2.0)
        f.dot(x, y, 3.2)
    f.t(180, 252, "从各个方向都能看到", 14)
    return f.svg()


def sj050q4():
    """凸透镜成实像、蜡烛靠近透镜（题干给定）：光屏移动留「？」。"""
    f = Fig("cns_j050_q4")
    f.t(180, 36, "凸透镜成实像", 16)
    # 光具座
    f.ln((36, 204), (332, 204), 2.6)
    # 蜡烛 + 靠近透镜的箭头（题干给定）
    f.box(66, 142, 20, 62, None, fill_op=0.14)
    f.curve([(76, 142), (68, 126), (76, 110), (84, 126), (76, 142)], 2.2,
            fill_op=0.30)
    f.t(76, 228, "蜡烛", 14)
    f.arr((96, 122), (138, 122), 2.8)
    f.t(117, 108, "靠近", 13)
    # 凸透镜
    f.ell(178, 138, 16, 62, 2.8, fill_op=0.12)
    f.ln((178, 66), (178, 204), 1.6, dash=True, op=0.6)
    f.t(178, 228, "凸透镜", 14)
    # 光屏（不画像大小、不画移动方向）
    f.box(282, 84, 14, 120, None, fill_op=0.18)
    f.t(289, 228, "光屏？", 14)
    f.ln((46, 138), (282, 138), 1.5, dash=True, op=0.55)
    return f.svg()


def sj066q2():
    """物体浸没后继续下移（未触底）：画两个深度位置，浮力变化留「？」。"""
    f = Fig("cns_j066_q2")
    # 水槽与水面
    f.path([(64, 52), (64, 222), (296, 222), (296, 52)], 2.8)
    f.path([(64, 84), (296, 84), (296, 222), (64, 222)], 1.4,
           close=True, fill_op=0.10)
    f.curve([(64, 84), (110, 76), (156, 84), (202, 76), (248, 84),
             (296, 78)], 2.2)
    f.t(180, 40, "物体浸没在水中", 15)
    # 上方位置（虚线）与下方位置（实线），大小相同
    f.box(146, 98, 68, 44, None, fill_op=0.0, dash=True)
    f.arr((180, 150), (180, 168), 2.6)
    f.t(232, 118, "继续", 13, "start")
    f.t(232, 140, "往下移动", 13, "start")
    f.box(146, 172, 68, 44, "物体", 14, fill_op=0.22)
    f.t(180, 244, "未触底 · 浮力怎样变化？", 14)
    return f.svg()


def sj073q3():
    """红磷/白磷燃烧对比设置：只画题干现象（铜片上白磷燃烧），不写原因。"""
    f = Fig("cns_j073_q3")
    # 烧杯与热水
    f.path([(72, 78), (72, 218), (288, 218), (288, 78)], 2.8)
    f.path([(72, 122), (288, 122), (288, 218), (72, 218)], 1.4,
           close=True, fill_op=0.10)
    f.t(180, 206, "热水", 14)
    # 铜片横跨杯口
    f.box(64, 74, 232, 10, None, fill_op=0.30, sw=2.0)
    f.t(180, 68, "铜片", 13)
    # 铜片上：红磷（左，不燃）白磷（右，燃烧为题干给定）
    f.circ(128, 64, 10, 2.2, fill_op=0.20)
    f.t(128, 44, "红磷", 14)
    f.circ(232, 64, 10, 2.2, fill_op=0.20)
    f.curve([(232, 56), (222, 40), (232, 24), (242, 40), (232, 56)], 2.2,
            fill_op=0.32)
    f.t(264, 48, "白磷", 14)
    # 水中白磷（不燃）
    f.circ(180, 162, 11, 2.2, fill_op=0.20)
    f.t(206, 168, "水中的白磷", 13, "start")
    f.t(180, 244, "只有铜片上的白磷燃烧，为什么？", 14)
    return f.svg()


def sj085q4():
    """闭合电路导体切割磁感线：× 磁场 + 导轨 + 竖直导体棒右移，产生什么留「？」。"""
    f = Fig("cns_j085_q4")
    f.t(180, 34, "闭合电路的一部分导体", 15)
    # 匀强磁场区（× 垂直纸面向里）
    f.box(56, 64, 190, 140, None, fill_op=0.05, sw=1.6)
    f.t(151, 56, "磁场（× 向里）", 13)
    for x in (84, 116, 184, 216):
        for y in (112, 144, 176):
            if (x, y) in ((184, 144), (216, 144)):
                continue  # 给运动箭头留通道
            f.ln((x - 6, y - 6), (x + 6, y + 6), 2.0)
            f.ln((x - 6, y + 6), (x + 6, y - 6), 2.0)
    # 上下导轨右接电表（表盘只留问号，不标 A）
    f.path([(72, 92), (300, 92), (300, 122)], 2.6)
    f.path([(72, 196), (300, 196), (300, 170)], 2.6)
    # 竖直导体棒（与 B、v 两两垂直）向右运动
    f.ln((150, 92), (150, 196), 4.2)
    f.dot(150, 92, 3.6); f.dot(150, 196, 3.6)
    f.arr((168, 138), (212, 138), 3.0)
    f.t(190, 160, "运动", 13)
    f.t(150, 222, "导体", 13)
    f.circ(300, 146, 24, 2.6, fill_op=0.08)
    f.t(300, 153, "？", 18)
    f.t(232, 244, "电路中会产生什么？", 14)
    return f.svg()

FIGURES = {
    # 地理 9：环流 / 地质 / 剖面
    "cng_h013_q4": g013q4,
    "cng_h019_q4": g019q4,
    "cng_h022_q4": g022q4,
    "cng_h030_q4": g030q4,
    "cng_h042_q3": g042q3,
    "cng_h064_q4": g064q4,
    "cng_h065_q1": g065q1,
    "cng_h068_q1": g068q1,
    "cng_h069_q2": g069q2,
    # 生物 9：细胞 / 调节 / 实验与数据
    "cnb_h017_q3": b017q3,
    "cnb_h022_q3": b022q3,
    "cnb_h029_q4": b029q4,
    "cnb_h032_q1": b032q1,
    "cnb_h047_q1": b047q1,
    "cnb_h071_q1": b071q1,
    "cnb_h077_q3": b077q3,
    "cnb_h087_q3": b087q3,
    "cnb_h092_q4": b092q4,
    # 科学 7：原理示意
    "cns_p085_q1": s085q1,
    "cns_p192_q3": s192q3,
    "cns_j048_q3": sj048q3,
    "cns_j050_q4": sj050q4,
    "cns_j066_q2": sj066q2,
    "cns_j073_q3": sj073q3,
    "cns_j085_q4": sj085q4,
}

_BAD_TAGS = {"script", "foreignobject", "image", "iframe", "embed",
             "object", "audio", "video", "link", "use"}


def validate(figs, questions):
    """校验：题存在、SVG 可解析、marker 唯一、currentColor、无外引、
    图中不出现正确选项全文。返回 (errors, notes)。"""
    errors, notes = [], []
    by_id = {q["id"]: q for q in questions}
    markers = []
    for qid, svg in figs.items():
        q = by_id.get(qid)
        if q is None:
            errors.append("%s: questions.json 中不存在" % qid)
            continue
        if q.get("figure"):
            notes.append("%s: 已有 figure（--apply 将覆盖）" % qid)
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as ex:
            errors.append("%s: SVG 不可解析 %s" % (qid, ex))
            continue
        if root.tag.split("}")[-1] != "svg" or not root.attrib.get("viewBox"):
            errors.append("%s: 缺 svg 根节点或 viewBox" % qid)
        for el in root.iter():
            if el.tag.split("}")[-1].lower() in _BAD_TAGS:
                errors.append("%s: 含禁用标签 <%s>" % (qid, el.tag))
        probe = svg.replace('xmlns="http://www.w3.org/2000/svg"', "")
        if re.search(r"https?://", probe, re.I):
            errors.append("%s: 引用外网地址" % qid)
        if "currentColor" not in svg:
            errors.append("%s: 未用 currentColor" % qid)
        mids = re.findall(r'marker id="([^"]+)"', svg)
        if len(mids) != 1 or not mids[0].startswith("b4d_"):
            errors.append("%s: marker 应为唯一 b4d_ 前缀，实得 %s" % (qid, mids))
        markers.extend(mids)
        for ref in re.findall(r"url\(#([^)]+)\)", svg):
            if ref not in mids:
                errors.append("%s: url(#%s) 无对应 marker" % (qid, ref))
        # 正确选项全文不得出现在图中（防泄答案）
        for c in q.get("choices") or []:
            if c.get("key") == q.get("answer") and c.get("text") \
                    and len(c["text"]) >= 3 and c["text"] in svg:
                errors.append("%s: 图中出现正确选项全文「%s」"
                              % (qid, c["text"]))
    if len(markers) != len(set(markers)):
        errors.append("marker id 全批不唯一: %s" % markers)
    return errors, notes


def main(argv):
    apply_ = "--apply" in argv
    figs = {qid: fn() for qid, fn in FIGURES.items()}
    assert len(figs) == 25, len(figs)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qpath = os.path.join(root, "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    errors, notes = validate(figs, questions)
    for qid in figs:
        print("%s  %d chars" % (qid, len(figs[qid])))
    for note in notes:
        print("NOTE:", note)
    if errors:
        for err in errors:
            print("ERROR:", err)
        return 1
    print("校验通过：25 题 SVG 可解析、marker 唯一（b4d_）、"
          "currentColor、无外引、未写正确选项全文")
    if not apply_:
        print("干跑模式：未改 questions.json（写入需加 --apply）")
        return 0
    by_id = {q["id"]: q for q in questions}
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("已写入 %d 道题的 figure -> %s" % (len(figs), qpath))
    print("下一步：python3 scripts/split_questions.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
