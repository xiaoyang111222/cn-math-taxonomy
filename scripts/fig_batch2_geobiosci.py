#!/usr/bin/env python3
"""P0 批次2 地理/生物/科学组（18题）：原创自绘内联 SVG，只写 figure 字段。

红线：只画题干已给的空间/关系/状态，不写答案、不画结论箭头；
地理只画教学示意（方位/河流/剖面），不涉国界；currentColor + viewBox，
marker id 前缀 b2g_ 且逐题唯一；无外部引用、无 script/image/use。
可重复运行：python3 scripts/fig_batch2_geobiosci.py，改完须跑 split_questions.py。
"""
import json
import math
import os

FONT = 'fill="currentColor" font-family="Noto Sans CJK SC, Noto Sans SC, sans-serif" font-weight="650"'


def n(x):
    v = round(float(x), 1)
    return str(int(v)) if abs(v - round(v)) < 1e-9 else ("%.1f" % v).rstrip("0")


class Fig:
    def __init__(self, qid, w=360, h=260):
        self.qid, self.w, self.h = qid, w, h
        self.mid = "b2g_" + qid.replace("_", "")
        self.b = ['<defs><marker id="%s" markerWidth="8" markerHeight="8" refX="7" refY="3.2" '
                  'orient="auto"><path d="M0,0.4 L7,3.2 L0,6 Z" fill="currentColor"/></marker></defs>' % self.mid]

    def raw(self, s):
        self.b.append(s)

    def t(self, x, y, s, size=15, anchor="middle"):
        self.b.append('<text x="%s" y="%s" %s font-size="%s" text-anchor="%s">%s</text>'
                      % (n(x), n(y), FONT, n(size), anchor, s))

    def ln(self, a, b, sw=2.4, dash=False, op=None):
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if op:
            extra += ' stroke-opacity="%s"' % op
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s" stroke-linecap="round"%s/>' % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra))

    def arr(self, a, b, sw=2.4, dash=False):
        extra = ' stroke-dasharray="6 4"' if dash else ""
        self.b.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s" stroke-linecap="round"%s marker-end="url(#%s)"/>'
                      % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(sw), extra, self.mid))

    def path(self, pts, sw=2.4, dash=False, close=False, fill_op=None):
        d = "M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in pts) + (" Z" if close else "")
        extra = ' stroke-dasharray="6 5"' if dash else ""
        fill = 'fill="currentColor" fill-opacity="%s"' % fill_op if fill_op else 'fill="none"'
        self.b.append('<path d="%s" %s stroke="currentColor" stroke-width="%s" stroke-linejoin="round" '
                      'stroke-linecap="round"%s/>' % (d, fill, n(sw), extra))

    def curve(self, pts, sw=2.4, dash=False, fill_op=None, arrow=False):
        """平滑曲线（二次贝塞尔串联），pts 为控制走向点。"""
        d = "M %s %s" % (n(pts[0][0]), n(pts[0][1]))
        for i in range(1, len(pts) - 1):
            mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
            d += " Q %s %s %s %s" % (n(pts[i][0]), n(pts[i][1]), n(mx), n(my))
        d += " L %s %s" % (n(pts[-1][0]), n(pts[-1][1]))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        if arrow:
            extra += ' marker-end="url(#%s)"' % self.mid
        fill = 'fill="currentColor" fill-opacity="%s"' % fill_op if fill_op else 'fill="none"'
        self.b.append('<path d="%s" %s stroke="currentColor" stroke-width="%s" stroke-linecap="round"%s/>'
                      % (d, fill, n(sw), extra))

    def circ(self, x, y, r, sw=2.4, fill_op=None, dash=False):
        fill = 'fill="currentColor" fill-opacity="%s"' % fill_op if fill_op else 'fill="none"'
        extra = ' stroke-dasharray="5 4"' if dash else ""
        self.b.append('<circle cx="%s" cy="%s" r="%s" %s stroke="currentColor" stroke-width="%s"%s/>'
                      % (n(x), n(y), n(r), fill, n(sw), extra))

    def dot(self, x, y, r=3.4):
        self.b.append('<circle cx="%s" cy="%s" r="%s" fill="currentColor"/>' % (n(x), n(y), n(r)))

    def box(self, x, y, w, h, label=None, size=15, fill_op=0.10, sw=2.4, dash=False):
        if fill_op:
            self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" fill-opacity="%s"/>'
                          % (n(x), n(y), n(w), n(h), fill_op))
        extra = ' stroke-dasharray="6 5"' if dash else ""
        self.b.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="currentColor" '
                      'stroke-width="%s"%s/>' % (n(x), n(y), n(w), n(h), n(sw), extra))
        if label:
            self.t(x + w / 2, y + h / 2 + size * 0.36, label, size)

    def ground(self, x1, x2, y):
        self.ln((x1, y), (x2, y), 2.6)
        x = x1 + 6
        while x < x2 - 4:
            self.ln((x + 8, y), (x, y + 9), 1.4)
            x += 12

    def compass(self, x, y, r=26):
        self.arr((x, y + r), (x, y - r), 2.0)
        self.t(x, y - r - 6, "北", 14)
        self.arr((x - r, y), (x + r, y), 1.6)
        self.t(x + r + 10, y + 5, "东", 14)

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s">%s</svg>'
                % (n(self.w), n(self.h), "".join(self.b)))


# ---------------------------------------------------------------- 地理 8
def g005():
    """地层剖面：上砂页岩(陆生植物化石)/下灰岩(珊瑚)，未倒转。不写环境变化结论。"""
    f = Fig("cng_h005_q4")
    f.box(70, 55, 220, 72, None, fill_op=0.07)
    f.box(70, 127, 220, 78, None, fill_op=0.20)
    f.t(180, 78, "上部：砂页岩", 16)
    # 植物化石示意：茎+叶
    for cx in (120, 180, 240):
        f.ln((cx, 118), (cx, 96), 2.0)
        f.curve([(cx, 104), (cx - 12, 98), (cx - 15, 90)], 1.8)
        f.curve([(cx, 100), (cx + 12, 94), (cx + 15, 86)], 1.8)
    f.t(180, 152, "下部：灰岩", 16)
    # 珊瑚示意：分叉枝
    for cx in (120, 180, 240):
        f.ln((cx, 196), (cx, 172), 2.2)
        f.ln((cx, 184), (cx - 13, 170), 2.0)
        f.ln((cx, 180), (cx + 13, 166), 2.0)
        f.dot(cx - 13, 169, 2.6); f.dot(cx + 13, 165, 2.6); f.dot(cx, 171, 2.6)
    f.t(180, 34, "地层剖面（未发生倒转）", 15)
    f.t(180, 232, "上层含陆生植物化石 · 下层含珊瑚等海洋生物化石", 13)
    return f.svg()


def g012():
    """热力环流：只画题干给的近地面风向 甲->乙，高空与冷热留空待判。"""
    f = Fig("cng_h012_q4")
    f.ground(35, 325, 205)
    f.t(95, 232, "甲地", 16)
    f.t(265, 232, "乙地", 16)
    for x in (95, 265):
        f.ln((x, 205), (x, 70), 1.7, dash=True, op=0.65)
    f.ln((95, 70), (265, 70), 1.7, dash=True, op=0.65)
    f.t(180, 56, "高空", 14)
    f.t(180, 92, "?", 20)
    f.arr((120, 182), (240, 182), 3.0)
    f.t(180, 168, "近地面风", 15)
    f.t(180, 252, "甲、乙两地之间形成热力环流", 13)
    return f.svg()


def g021():
    """新月形沙丘平面形态：两角指东、西侧弧形凸出。不画风向、不标迎/背风坡。"""
    f = Fig("cng_h021_q4")
    # 外形：北角尖(252,46)->西凸弧(经80,128)->南角尖(252,210)->东凹弧回北角
    west = []
    for i in range(25):
        t = i / 24
        west.append((258 - 172 * math.sin(math.pi * t) ** 0.75, 46 + 164 * t))
    east = []
    for i in range(25):
        t = i / 24
        east.append((258 - 124 * math.sin(math.pi * t) ** 1.4, 210 - 164 * t))
    f.path(west + east[1:], 2.6, close=True, fill_op=0.13)
    ridge = [(244 - 128 * math.sin(math.pi * i / 24) ** 0.8, 58 + 140 * i / 24) for i in range(25)]
    f.path(ridge, 1.8, dash=True)
    f.dot(258, 46, 3.4); f.dot(258, 210, 3.4)
    f.t(272, 42, "角", 14, "start")
    f.t(272, 222, "角", 14, "start")
    f.t(58, 132, "西侧", 14, "end")
    f.t(58, 152, "弧形凸出", 13, "end")
    f.compass(308, 56, 20)
    f.t(180, 248, "新月形沙丘平面形态：两角指向东方", 14)
    return f.svg()


def g040():
    """功能区选址底图：盛行西风+河流自西向东+市区。不标化工园区位置。"""
    f = Fig("cng_h040_q4")
    f.box(125, 78, 110, 104, None, fill_op=0.10)
    f.t(180, 106, "市区", 18)
    for (x, y, w, h) in [(140, 118, 22, 30), (170, 124, 18, 24), (196, 116, 24, 32)]:
        f.box(x, y, w, h, None, fill_op=0.18, sw=1.8)
    # 河流自西向东穿市区（南侧）
    f.curve([(20, 172), (110, 164), (200, 174), (340, 164)], 3.2, arrow=True)
    f.t(180, 204, "河流（自西向东流经市区）", 14)
    # 盛行西风：由西向东的风箭头（北侧）
    for y in (42, 60):
        f.arr((30, y), (150, y), 2.6)
    f.t(90, 28, "常年盛行西风", 15)
    f.compass(316, 52, 22)
    f.t(180, 252, "拟新建化工园区（位置待选）", 13)
    return f.svg()


def g059():
    """时区数轴：东京东九区 6月1日8时已标，纽约西五区时刻留空。"""
    f = Fig("cng_h059_q4", 360, 240)
    x0, x1, y = 42, 330, 150
    # 时区刻度 -5 .. +9
    for tz in range(-5, 10):
        x = x0 + (tz + 5) * (x1 - x0) / 14
        f.ln((x, y - 8), (x, y + 8), 1.8)
        if tz in (-5, 0, 9):
            f.t(x, y + 30, ("西五区" if tz == -5 else "零时区" if tz == 0 else "东九区"), 13)
    f.arr((x0 - 8, y), (x1 + 12, y), 2.4)
    f.t(180, y + 56, "时区（自西向东）", 13)
    # 纽约（左，待求）
    f.dot(x0, y, 4.2)
    f.t(x0 + 6, y - 52, "纽约", 16)
    f.t(x0 + 6, y - 28, "?", 18)
    # 东京（右，已给）
    f.dot(x1, y, 4.2)
    f.t(x1 - 16, y - 52, "东京", 16)
    f.t(x1 - 16, y - 28, "6月1日 8时", 14)
    f.t(180, 42, "两地时区位置", 15)
    return f.svg()


def g065():
    """山岭岩层：中心新、两翼老。不写构造名称与成因。"""
    f = Fig("cng_h065_q4")
    # 山体轮廓
    f.path([(30, 205), (110, 105), (180, 78), (250, 105), (330, 205)], 2.6, fill_op=0.06)
    # 无弯曲示意分带（不预画褶皱形态，只示意新老分布）
    for (yy, xa, xb) in [(130, 90, 270), (155, 70, 290), (180, 50, 310)]:
        f.ln((xa, yy), (xb, yy), 2.0, dash=True, op=0.7)
    f.ln((180, 124), (180, 205), 1.6, dash=True, op=0.6)
    f.t(180, 66, "山岭", 15)
    f.t(180, 112, "中心：岩层较新", 14)
    f.t(66, 96, "两翼", 14)
    f.t(66, 116, "较老", 14)
    f.t(294, 96, "两翼", 14)
    f.t(294, 116, "较老", 14)
    f.ground(25, 335, 205)
    f.t(180, 238, "岩层自中心向两翼由新到老", 14)
    return f.svg()


def g070():
    """气旋：中心+甲地在其正南方+北半球。不画风向、不画旋转箭头。"""
    f = Fig("cng_h070_q4")
    cx, cy = 180, 105
    for r in (46, 68, 90):
        f.circ(cx, cy, r, 1.7, dash=(r == 68))
    f.dot(cx, cy, 4.0)
    f.t(cx, cy - 14, "气旋中心", 15)
    f.t(cx, cy + 24, "低", 15)
    # 甲地正南方
    f.dot(cx, 222, 4.4)
    f.t(cx + 26, 227, "甲地", 16, "start")
    f.ln((cx, cy + 90), (cx, 214), 1.7, dash=True)
    f.compass(312, 48, 20)
    f.t(52, 40, "北半球", 15, "start")
    f.t(180, 252, "甲地位于气旋中心的正南方（近地面）", 13)
    return f.svg()


def g076():
    """河水-地下水：汛期/枯水期两剖面水位高低（题干已给）。不画补给方向箭头。"""
    f = Fig("cng_h076_q4", 360, 260)

    def panel(ox, title, river_y, gw_y):
        f.t(ox + 75, 34, title, 16)
        # 两岸地表与河槽
        f.path([(ox, 92), (ox + 48, 92), (ox + 62, 150), (ox + 88, 150), (ox + 102, 92), (ox + 150, 92)], 2.4)
        def bank(y):   # 河槽斜岸在高度 y 处的左右 x（相对 ox）
            t = (y - 92) / 58
            return 48 + 14 * t, 102 - 14 * t
        # 河水面（端点落在斜岸上）
        bl, br = bank(river_y)
        f.ln((ox + bl, river_y), (ox + br, river_y), 3.0)
        if river_y < gw_y:
            f.t(ox + 75, river_y - 10, "河水位", 12)
        else:   # 枯水期槽窄，标槽口上方加引线
            f.t(ox + 75, 84, "河水位", 12)
            f.ln((ox + 75, 88), (ox + 75, river_y - 4), 1.4, dash=True)
        # 地下水位虚线（两岸，止于斜岸）
        gl, gr = bank(gw_y)
        f.ln((ox + 4, gw_y), (ox + gl, gw_y), 2.2, dash=True)
        f.ln((ox + gr, gw_y), (ox + 146, gw_y), 2.2, dash=True)
        f.t(ox + 26, gw_y + 22, "地下水位", 12)
        f.t(ox + 124, gw_y + 22, "地下水位", 12)
        f.ground(ox, ox + 150, 205)

    panel(18, "汛期", 108, 140)    # 河水位高于地下水位
    panel(192, "枯水期", 140, 112)  # 地下水位高于河水位
    f.ln((180, 48), (180, 212), 1.5, dash=True, op=0.6)
    f.t(180, 242, "同一河段两个时期的水位剖面", 14)
    return f.svg()


# ---------------------------------------------------------------- 生物 6
def b059():
    """白化病系谱：双方父母正常、丈夫弟弟与妻子姐姐患病、夫妇正常。不标基因型/概率。"""
    f = Fig("cnb_h059_q4", 360, 270)

    def male(x, y, sick=False):
        f.box(x - 13, y - 13, 26, 26, None, fill_op=0.85 if sick else 0.06, sw=2.4)

    def female(x, y, sick=False):
        f.circ(x, y, 14, 2.4, fill_op=0.85 if sick else 0.06)

    # 上代：丈夫父母（左） 妻子父母（右）
    male(70, 52); female(118, 52)
    male(242, 52); female(290, 52)
    f.ln((83, 52), (104, 52), 2.2)
    f.ln((255, 52), (276, 52), 2.2)
    f.t(94, 30, "丈夫的父母（正常）", 12)
    f.t(266, 30, "妻子的父母（正常）", 12)
    # 子代连线
    for px, kids in [(94, (62, 126)), (266, (234, 298))]:
        f.ln((px, 52), (px, 86), 2.0)
        f.ln((kids[0], 86), (kids[1], 86), 2.0)
        for kx in kids:
            f.ln((kx, 86), (kx, 108), 2.0)
    male(62, 122, sick=True)    # 丈夫的弟弟（患）
    male(126, 122)              # 丈夫（正常）
    female(234, 122)            # 妻子（正常）
    female(298, 122, sick=True)  # 妻子的姐姐（患）
    f.t(62, 156, "丈夫的弟弟", 12)
    f.t(126, 156, "丈夫", 13)
    f.t(234, 156, "妻子", 13)
    f.t(298, 156, "妻子的姐姐", 12)
    # 夫妇连线 + 子代 ?
    f.ln((140, 122), (219, 122), 2.2)
    f.ln((180, 122), (180, 178), 2.0)
    f.circ(180, 196, 16, 2.2, dash=True)
    f.t(180, 202, "?", 17)
    f.t(180, 238, "■ ● 患白化病　□ ○ 表现型正常", 13)
    return f.svg()


def b077():
    """分级调节链：下丘脑-TRH->垂体-TSH->甲状腺-甲状腺激素；标注题干的偏低/注射。不标病变部位。"""
    f = Fig("cnb_h077_q4", 360, 250)
    boxes = [(22, "下丘脑"), (141, "垂体"), (260, "甲状腺")]
    for x, label in boxes:
        f.box(x, 92, 78, 48, label, 17, fill_op=0.10)
    f.arr((102, 116), (139, 116), 2.6)
    f.t(120, 84, "TRH", 13)
    f.arr((221, 116), (258, 116), 2.6)
    f.t(239, 84, "TSH", 13)
    f.arr((299, 140), (299, 178), 2.6)
    f.t(299, 202, "甲状腺激素", 15)
    f.t(120, 52, "注射适量 TRH", 13)
    f.ln((120, 58), (120, 68), 1.7, dash=True)
    f.t(185, 160, "血液中 TSH 偏低", 13)
    f.t(180, 232, "血液中甲状腺激素偏低", 13)
    return f.svg()


def b097():
    """甲乙种群周期波动：甲先升、乙随升、甲降、乙随降（题干时序）。不标种间关系。"""
    f = Fig("cnb_h097_q4", 360, 260)
    ox, oy = 52, 212
    f.arr((ox - 6, oy), (338, oy), 2.2)
    f.arr((ox, oy + 6), (ox, 34), 2.2)
    f.t(330, oy + 24, "时间", 14)
    f.t(ox + 26, 28, "种群数量", 13)
    # 甲：先升先降；乙：滞后
    jia = [(ox + 8, 168), (ox + 62, 72), (ox + 122, 158), (ox + 182, 70), (ox + 242, 160), (ox + 278, 96)]
    yi = [(ox + 8, 188), (ox + 92, 96), (ox + 152, 182), (ox + 212, 94), (ox + 268, 184)]
    f.curve(jia, 3.0)
    f.curve(yi, 2.4, dash=True)
    f.t(ox + 62, 58, "甲", 17)
    f.t(ox + 96, 84, "乙", 17)
    f.t(196, 244, "实线为甲种群，虚线为乙种群", 13)
    return f.svg()


def b103():
    """草原食物网（题干关系，箭头指向捕食者）；蛇标大量捕杀。不画后续变化。"""
    f = Fig("cnb_h103_q4", 360, 270)
    nodes = {"草": (52, 196), "兔": (150, 228), "鼠": (150, 150),
             "狐": (268, 218), "鹰": (268, 82), "蛇": (268, 150)}
    for label, (x, y) in nodes.items():
        f.box(x - 30, y - 19, 60, 38, label, 17, fill_op=0.10)
    f.arr((84, 206), (116, 222), 2.4)    # 草->兔
    f.arr((84, 186), (116, 160), 2.4)    # 草->鼠
    f.arr((182, 164), (234, 208), 2.4)   # 鼠->狐
    f.arr((182, 136), (234, 94), 2.4)    # 鼠->鹰
    f.arr((182, 150), (234, 150), 2.4)   # 鼠->蛇
    f.arr((268, 129), (268, 104), 2.4)   # 蛇->鹰
    f.box(232, 122, 72, 72, None, fill_op=0.0, sw=2.0, dash=True)
    f.t(268, 186, "大量捕杀", 12)
    f.t(180, 36, "草原食物网（箭头指向捕食者）", 14)
    return f.svg()


def b104():
    """能量流动：同化量1000及三条已知去向，下一营养级留空。不写传递效率。"""
    f = Fig("cnb_h104_q4", 360, 270)
    f.box(24, 104, 118, 56, None, fill_op=0.12)
    f.t(83, 128, "植食动物", 16)
    f.t(83, 150, "同化量 1000 kJ", 13)
    rows = [(42, "呼吸作用以热能散失", "550 kJ"),
            (104, "遗体残骸等被分解者利用", "100 kJ"),
            (166, "暂时未被利用", "200 kJ"),
            (222, "流入下一营养级", "?")]
    for y, label, val in rows:
        f.box(190, y, 152, 40, None, fill_op=0.08)
        f.t(266, y + 16, label, 12.5)
        f.t(266, y + 34, val, 13)
        f.arr((144, 132), (186, y + 20), 2.2)
    return f.svg()


def b127():
    """环状质粒3个EcoRI位点 vs 线性DNA 2个位点。不切分、不标片段数。"""
    f = Fig("cnb_h127_q4", 360, 260)
    # 环状质粒
    cx, cy, r = 102, 142, 66
    f.circ(cx, cy, r, 3.0)
    for deg in (90, 210, 330):
        a = math.radians(deg)
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        f.dot(x, y, 5.0)
        f.t(x + (24 if math.cos(a) > 0.3 else -24 if math.cos(a) < -0.3 else 0),
            y - (14 if deg == 90 else -4), "EcoRI", 11)
    f.t(cx, 238, "环状质粒（3 个位点）", 14)
    # 线性 DNA
    f.ln((222, 142), (338, 142), 3.2)
    f.ln((222, 132), (222, 152), 2.4)
    f.ln((338, 132), (338, 152), 2.4)
    for x in (262, 308):
        f.dot(x, 142, 5.0)
        f.t(x, 118, "EcoRI", 11)
    f.t(280, 238, "线性 DNA（2 个位点）", 14)
    f.t(180, 26, "酶切位点位置示意（未切分）", 14)
    return f.svg()


# ---------------------------------------------------------------- 科学 4
def s195():
    """潜望镜：两平面镜+镜筒光路（水平-竖直-水平）。不标角度数值。"""
    f = Fig("cns_p195_q2", 360, 270)
    # 镜筒 Z 形轮廓：上横段向右开口、下横段向左开口、竖段居中
    f.raw('<polygon points="312,52 170,52 170,178 64,178 64,218 210,218 210,92 312,92" '
          'fill="currentColor" fill-opacity="0.05" stroke="none"/>')
    f.path([(312, 52), (170, 52), (170, 178), (64, 178)], 2.4)
    f.path([(64, 218), (210, 218), (210, 92), (312, 92)], 2.4)
    # 两面平面镜斜置于转角（镜面相对）
    f.ln((170, 92), (210, 52), 4.2)
    f.ln((170, 218), (210, 178), 4.2)
    for i in range(3):  # 镜背斜纹（背光侧：上镜左上、下镜右下）
        f.ln((176 + i * 12, 86 - i * 12), (171 + i * 12, 81 - i * 12), 1.4)
        f.ln((176 + i * 12, 212 - i * 12), (181 + i * 12, 217 - i * 12), 1.4)
    # 光路：水平入射 -> 竖直向下 -> 水平出射
    f.arr((334, 72), (196, 72), 2.4, dash=True)
    f.arr((190, 78), (190, 192), 2.4, dash=True)
    f.arr((184, 198), (42, 198), 2.4, dash=True)
    f.t(262, 38, "平面镜", 13)
    f.t(104, 244, "平面镜", 13)
    f.t(222, 140, "镜筒", 14, "start")
    f.t(336, 62, "光", 13, "end")
    return f.svg()


def s200():
    """竖杆正午测影：杆+影+1-6月记录表（影长留空）。不画趋势。"""
    f = Fig("cns_p200_q4", 360, 270)
    # 太阳（正午）
    f.circ(84, 52, 20, 2.4, fill_op=0.16)
    for deg in range(0, 360, 45):
        a = math.radians(deg)
        f.ln((84 + 26 * math.cos(a), 52 + 26 * math.sin(a)),
             (84 + 34 * math.cos(a), 52 + 34 * math.sin(a)), 2.0)
    f.t(62, 104, "正午太阳", 13)
    # 竖杆与影子
    f.ground(28, 205, 196)
    f.ln((128, 196), (128, 112), 4.2)
    f.ln((128, 196), (190, 196), 5.0, op=0.45)
    f.t(138, 118, "竖杆", 14, "start")
    f.t(168, 218, "影子", 13)
    f.arr((104, 79), (190, 196), 1.8, dash=True)
    # 记录表 1-6 月
    f.box(222, 52, 118, 30, "每月 15 日正午", 13, fill_op=0.14)
    for i in range(6):
        y = 82 + i * 24
        f.box(222, y, 58, 24, "%d 月" % (i + 1), 13, fill_op=0.06, sw=1.8)
        f.box(280, y, 60, 24, "影长 ?", 12, fill_op=0.0, sw=1.8)
    return f.svg()


def s017q3():
    """日食位置：太阳-月球-地球近直线。不写现象名称。"""
    f = Fig("cns_j017_q3", 360, 240)
    f.circ(56, 112, 34, 2.6, fill_op=0.18)
    f.t(56, 168, "太阳", 15)
    f.circ(188, 112, 17, 2.6, fill_op=0.30)
    f.t(188, 152, "月球", 15)
    f.circ(306, 112, 26, 2.6, fill_op=0.10)
    f.t(306, 160, "地球", 15)
    # 光线与影锥
    f.ln((88, 84), (176, 98), 1.8, dash=True)
    f.ln((88, 140), (176, 126), 1.8, dash=True)
    f.path([(202, 100), (282, 106), (282, 118), (202, 124)], 1.6, dash=True, fill_op=0.16)
    f.ln((90, 112), (282, 112), 1.4, dash=True, op=0.6)
    f.t(180, 40, "三者几乎在同一条直线上", 15)
    f.t(180, 214, "月球运行到太阳和地球之间", 14)
    return f.svg()


def s017q4():
    """月食位置：太阳-地球-月球。不写月相名称。"""
    f = Fig("cns_j017_q4", 360, 240)
    f.circ(56, 112, 34, 2.6, fill_op=0.18)
    f.t(56, 168, "太阳", 15)
    f.circ(188, 112, 26, 2.6, fill_op=0.10)
    f.t(188, 160, "地球", 15)
    f.circ(308, 112, 17, 2.6, fill_op=0.30)
    f.t(308, 152, "月球", 15)
    f.ln((88, 84), (170, 92), 1.8, dash=True)
    f.ln((88, 140), (170, 132), 1.8, dash=True)
    f.path([(212, 94), (293, 104), (293, 120), (212, 130)], 1.6, dash=True, fill_op=0.16)
    f.ln((90, 112), (293, 112), 1.4, dash=True, op=0.6)
    f.t(180, 40, "发生月食时的位置关系", 15)
    f.t(180, 214, "地球位于太阳和月球之间", 14)
    return f.svg()


FIGURES = {
    "cng_h005_q4": g005, "cng_h012_q4": g012, "cng_h021_q4": g021, "cng_h040_q4": g040,
    "cng_h059_q4": g059, "cng_h065_q4": g065, "cng_h070_q4": g070, "cng_h076_q4": g076,
    "cnb_h059_q4": b059, "cnb_h077_q4": b077, "cnb_h097_q4": b097, "cnb_h103_q4": b103,
    "cnb_h104_q4": b104, "cnb_h127_q4": b127,
    "cns_p195_q2": s195, "cns_p200_q4": s200, "cns_j017_q3": s017q3, "cns_j017_q4": s017q4,
}



def main():
    figs = {qid: fn() for qid, fn in FIGURES.items()}
    assert len(figs) == 18, len(figs)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qpath = os.path.join(root, "data", "questions.json")
    with open(qpath, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    missing = [qid for qid in figs if qid not in by_id]
    assert not missing, missing
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(qpath, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write(chr(10))
    print("已写入 %d 道题的 figure（地理生物科学）" % len(figs))


if __name__ == "__main__":
    main()
