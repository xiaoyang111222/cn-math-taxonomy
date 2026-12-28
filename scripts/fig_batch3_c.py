#!/usr/bin/env python3
"""P1 补图批次3 组C：生物/物理标准曲线 + 小学数学点阵线段观察物体（25题）。
原创自绘内联 SVG，只画题干给定，不画待求答案。复用同目录 fig_draw.py / phy_fig_lib.py
（自 Mac 公开仓 scripts/ 复制）。运行：python3 gen.py -> figures.json
"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_draw as D
from phy_fig_lib import Fig, axes, sample

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures.json")


def finish(qid, svg):
    """marker id 改 b3c_ 前缀且全批唯一。"""
    ids = re.findall(r'marker id="([^"]+)"', svg)
    for i, mid in enumerate(ids):
        new = "b3c_%s_%d" % (qid, i + 1)
        svg = svg.replace('marker id="%s"' % mid, 'marker id="%s"' % new)
        svg = svg.replace("url(#%s)" % mid, "url(#%s)" % new)
    return svg


def chart(w=360, h=262, ox=86, oy=216, aw=228, ah=168, xl="", yl=""):
    f = Fig(w, h)
    axes(f, ox, oy, aw, ah, xl=xl, yl=yl)
    return f, ox, oy, aw, ah


def curve(f, pts, sw=2.6, dash=False):
    f.path(pts, sw, dash=dash)


def smooth(f, fx, fy, t0, t1, sw=2.6, dash=False, k=60):
    curve(f, sample(fx, fy, t0, t1, k), sw, dash)


def ctrl_curve(f, ctrl, x0, x1, ybase, yamp, sw=2.6, dash=False):
    """控制点 (t,v) 线性插值后滑动平均平滑，避免余弦插值的波浪感。"""
    pts = []
    for (t0, v0), (t1, v1) in zip(ctrl, ctrl[1:]):
        for i in range(20):
            u = i / 20
            pts.append((t0 + (t1 - t0) * u, v0 + (v1 - v0) * u))
    pts.append(ctrl[-1])
    for _ in range(6):
        pts = [pts[0]] + [(pts[i][0], (pts[i-1][1] + 2*pts[i][1] + pts[i+1][1]) / 4)
                          for i in range(1, len(pts)-1)] + [pts[-1]]
    curve(f, [(x0 + t * (x1 - x0), ybase - yamp * v) for t, v in pts], sw, dash)


# ---------------------------------------------------------------- 生物 10
def bio_h018_q3():
    # 跨膜运输速率随浓度差增大后不再增加（题干给定趋势，不写方式名称）
    f, ox, oy, aw, ah = chart(xl="膜两侧浓度差", yl="运输速率")
    # 起点过原点：浓度差为 0 时运输速率为 0
    smooth(f, lambda t: ox + t * 228, lambda t: oy - 138 * (1 - math.exp(-3.2 * t)), 0, 1)
    f.t(ox + 196, oy - 152, "速率不再增加", 14)
    return f.svg()


def bio_h023_q4():
    # 酶：20/40/60℃ 速率 2/8/0 三个给定数据点，连成趋势；不画降温后结果
    f, ox, oy, aw, ah = chart(xl="", yl="反应速率")
    f.t(ox + aw, oy + 40, "温度/℃", 14, "end")
    # x: 0℃->ox+16, 70℃->ox+236 ; y: 0->oy, 9->oy-150
    X = lambda c: ox + 16 + c / 70 * 220
    Y = lambda v: oy - v / 9 * 150
    def _enz(c):
        sig = 17 if c <= 40 else 9
        return 8 * math.exp(-((c - 40) / sig) ** 2)
    smooth(f, lambda t: X(6 + 54 * t), lambda t: Y(_enz(6 + 54 * t)), 0, 1)
    for c, v in [(20, 2), (40, 8), (60, 0)]:
        f.dot(X(c), Y(v), 4)
        f.thin((X(c), oy), (X(c), Y(v)), 1.3, dash=True)
        f.t(X(c), oy + 20, str(c), 14)
    f.t(X(20) - 16, Y(2) - 8, "2", 14)
    f.t(X(40) + 14, Y(8) - 4, "8", 14)
    f.t(X(60) + 12, Y(0) - 8, "0", 14)
    # 标签移至下降曲线右上方空白区，避免被曲线穿字
    f.t(ox + 248, oy - 52, "60℃已失活", 13, "end")
    return f.svg()


def bio_h030_q1():
    # 净光合速率-光照强度曲线，过光补偿点（只标点名，不标数值、不写大小关系）
    # 横轴即净光合速率＝0 线，纵轴向下延伸到暗呼吸负值区；
    # 补偿点横坐标由曲线方程精确反解，保证黑点落在曲线与横轴交点上。
    f = Fig(360, 262)
    ox, zy, aw = 86, 156, 228  # zy 为横轴（净光合速率＝0）所在高度
    f.arr((ox - 4, zy), (ox + aw, zy), 2.0)
    f.arr((ox, zy + 68), (ox, 48), 2.0)
    f.t(ox + aw + 4, zy + 20, "光照强度", 14, "end")
    f.t(ox - 8, 54, "净光合速率", 14, "end")
    f.t(ox - 8, zy + 16, "O", 14, "end")
    # 曲线 y = zy + 48 - 138*(1-exp(-2.2t))，t=0 时在横轴下方（暗呼吸）
    tc = -math.log(1 - 48 / 138) / 2.2  # y=zy 的精确解
    cx = ox + tc * aw
    smooth(f, lambda t: ox + t * aw,
           lambda t: zy + 48 - 138 * (1 - math.exp(-2.2 * t)), 0, 1)
    f.dot(cx, zy, 4)
    f.thin((cx, zy), (cx, zy + 46), 1.3, dash=True)
    f.t(cx, zy + 64, "光补偿点", 14)
    f.t(ox + 156, 66, "饱和后趋平", 13)
    return f.svg()


def bio_h061_q3():
    # 污染后黑色个体比例逐渐增加（给定趋势，不写原因）
    f, ox, oy, aw, ah = chart(xl="时间", yl="黑色比例")
    smooth(f, lambda t: ox + 12 + t * 222,
           lambda t: oy - 18 - 118 / (1 + math.exp(-(t - 0.45) * 7)), 0, 1)
    f.t(ox + 62, oy - 138, "树干变黑后", 14)
    f.thin((ox + 62, oy - 128), (ox + 96, oy - 92), 1.3, dash=True)
    return f.svg()


def bio_h089_q4():
    # 预实验生根数柱状：清水3、10⁻⁹ 与 10⁻⁷ 均为12（给定数据，不标最适浓度）
    f = Fig(360, 262)
    ox, oy = 86, 216
    axes(f, ox, oy, 228, 168, xl="", yl="生根数/条")
    f.t(ox + 228, oy + 40, "NAA 浓度（mol/L）", 13, "end")
    data = [("清水", 3), ("10⁻⁹", 12), ("10⁻⁷", 12)]
    for i, (lab, v) in enumerate(data):
        x = ox + 26 + i * 72
        hh = v / 14 * 140
        f.box(x, oy - hh, 44, hh, None, op=0.16)
        f.t(x + 22, oy - hh - 9, str(v), 15)
        f.t(x + 22, oy + 21, lab, 13)
    return f.svg()


def bio_h095_q3():
    # S 形增长与 K=10000 虚线（不标 K/2、不标应保留数量）
    f, ox, oy, aw, ah = chart(xl="时间", yl="种群数量")
    ky = oy - 132
    f.thin((ox, ky), (ox + aw - 6, ky), 1.5, dash=True)
    f.t(ox + aw - 8, ky - 9, "K＝10000 条", 14, "end")
    smooth(f, lambda t: ox + 12 + t * 226,
           lambda t: oy - 8 - 124 / (1 + math.exp(-(t - 0.42) * 8)), 0, 1)
    return f.svg()


def bio_h095_q4():
    # 5 年 λ 值柱状 + λ=1 参考线（只画给定 λ，不画累计数量、不标最多时点）
    f = Fig(360, 262)
    ox, oy = 86, 216
    axes(f, ox, oy, 228, 168, xl="", yl="λ 值")
    f.t(ox + 228, oy + 40, "年份", 13, "end")
    vals = [1.5, 1.2, 1.1, 0.9, 0.8]
    Y = lambda v: oy - v / 1.7 * 148
    f.thin((ox, Y(1.0)), (ox + 222, Y(1.0)), 1.5, dash=True)
    f.t(ox + 220, Y(1.0) - 8, "λ＝1", 13, "end")
    for i, v in enumerate(vals):
        x = ox + 16 + i * 44
        f.box(x, Y(v), 32, oy - Y(v), None, op=0.16)
        f.t(x + 16, Y(v) - 8 if v > 1 else Y(v) + 18, str(v), 13)
        f.t(x + 16, oy + 20, "第%d年" % (i + 1), 12)
    return f.svg()


def bio_h096_q4():
    # 数量过多->回落->缓慢上升（题干给定过程，不画 K 线、不写调节名称）
    f, ox, oy, aw, ah = chart(xl="时间", yl="动物数量")
    ctrl_curve(f, [(0, 0.32), (0.22, 0.82), (0.42, 0.94), (0.64, 0.42),
                   (0.84, 0.54), (1, 0.72)], ox + 12, ox + 216, oy - 14, 132)
    f.t(ox + 84, oy - 156, "数量过多", 13)
    f.t(ox + 140, oy - 52, "回落", 13)
    f.t(ox + 196, oy - 128, "缓慢上升", 13)
    return f.svg()


def bio_h097_q3():
    # 混合培养：双小核增长、大草履虫消失（给定结果，不写种间关系名称）
    f, ox, oy, aw, ah = chart(xl="时间", yl="种群数量")
    smooth(f, lambda t: ox + 12 + t * 224,
           lambda t: oy - 10 - 128 / (1 + math.exp(-(t - 0.4) * 7)), 0, 1)
    # 大草履虫：平滑升起后平滑衰减至消失，无平台与折角
    smooth(f, lambda t: ox + 12 + t * 224,
           lambda t: oy - 6 - 92 * math.sin(math.pi * t) ** 1.5, 0, 1, dash=True)
    f.t(ox + 222, oy - 150, "双小核草履虫", 13, "end")
    f.t(ox + 58, oy - 116, "大草履虫", 13)
    f.t(ox + 58, oy - 156, "混合培养", 14)
    return f.svg()


def bio_h111_q4():
    # 外来植物蔓延、本地植物减少（给定趋势，不写多样性结论）
    f, ox, oy, aw, ah = chart(xl="时间", yl="数量")
    smooth(f, lambda t: ox + 12 + t * 224,
           lambda t: oy - 14 - 122 / (1 + math.exp(-(t - 0.48) * 7)), 0, 1)
    smooth(f, lambda t: ox + 12 + t * 224,
           lambda t: oy - 128 + 104 / (1 + math.exp(-(t - 0.5) * 6.5)), 0, 1, dash=True)
    f.t(ox + 222, oy - 150, "外来植物（实线）", 13, "end")
    f.t(ox + 222, oy - 8, "本地植物（虚线）", 13, "end")
    return f.svg()


# ---------------------------------------------------------------- 物理 5
def phy_h006_q4():
    # v-t 线段只画给定两点 (2s,6) (5s,12) 之间，不延长到 t=0（不泄初速度）
    f, ox, oy, aw, ah = chart(xl="t/s", yl="v/(m/s)")
    X = lambda t: ox + t / 6 * 228
    Y = lambda v: oy - v / 14 * 152
    for t, v in [(2, 6), (5, 12)]:
        f.thin((X(t), oy), (X(t), Y(v)), 1.3, dash=True)
        f.thin((ox, Y(v)), (X(t), Y(v)), 1.3, dash=True)
        f.dot(X(t), Y(v), 4)
        f.t(X(t), oy + 20, str(t), 14)
        f.t(ox - 10, Y(v) + 5, str(v), 14, "end")
    f.ln((X(2), Y(6)), (X(5), Y(12)), 2.8)
    return f.svg()


def phy_h068_q3():
    # 小灯泡两组给定数据点 (2V,0.25A)(6V,0.5A)，只描点不标电阻值
    f, ox, oy, aw, ah = chart(xl="U/V", yl="I/A")
    X = lambda u: ox + u / 7 * 228
    Y = lambda i: oy - i / 0.6 * 152
    # 过两点的弯曲趋势（斜率渐小），仅作点间示意
    smooth(f, lambda t: X(6.8 * t), lambda t: Y(6.8 * t / (6.8 * t + 6)), 0, 1)
    for u, i in [(2, 0.25), (6, 0.5)]:
        f.thin((X(u), oy), (X(u), Y(i)), 1.3, dash=True)
        f.thin((ox, Y(i)), (X(u), Y(i)), 1.3, dash=True)
        f.dot(X(u), Y(i), 4.5)
        f.t(X(u), oy + 20, str(u), 14)
        f.t(ox - 10, Y(i) + 5, str(i), 13, "end")
    f.t(ox + 150, oy - 156, "小灯泡", 14)
    return f.svg()


def phy_h080_q2():
    # 输出功率随外电阻变化的峰形曲线（无刻度、不标峰值位置与数值）
    f, ox, oy, aw, ah = chart(xl="外电阻 R", yl="输出功率 P")
    def _p(t):
        R = 0.05 + (t ** 1.6) * 9
        return oy - 142 * (4 * R * 2) / (R + 2) ** 2
    smooth(f, lambda t: ox + 12 + t * 204, _p, 0, 1)
    f.t(ox + 216, oy - 152, "E＝6 V，r＝2 Ω", 14, "end")
    return f.svg()


def phy_h091_q3():
    # F-t 图：t=0 时 F=0，t=4s 时 F=10N 的直线（不涂面积、不标冲量值）
    f, ox, oy, aw, ah = chart(xl="t/s", yl="F/N")
    X = lambda t: ox + t / 4.8 * 228
    Y = lambda v: oy - v / 12 * 152
    f.thin((X(4), oy), (X(4), Y(10)), 1.3, dash=True)
    f.thin((ox, Y(10)), (X(4), Y(10)), 1.3, dash=True)
    f.ln((X(0), Y(0)), (X(4), Y(10)), 2.8)
    f.dot(X(4), Y(10), 4)
    f.t(X(4), oy + 20, "4", 14)
    f.t(ox - 10, Y(10) + 5, "10", 14, "end")
    return f.svg()


def phy_h103_q2():
    # 共振曲线：振幅随驱动力频率的峰形（峰位不标数值；固有周期为题干给定）
    f, ox, oy, aw, ah = chart(xl="驱动力频率 f", yl="振幅 A")
    smooth(f, lambda t: ox + 12 + t * 226,
           lambda t: oy - 10 - 138 * math.exp(-((t - 0.52) ** 2) / 0.012), 0, 1)
    f.t(ox + 128, oy - 158, "单摆固有周期 0.8 s", 14)
    return f.svg()


# ---------------------------------------------------------------- 小学 10
def prim_p113_q1():
    # 同一积木组合体 + 正面/侧面/上面观察箭头（不画各方向看到的形状）
    f = Fig(360, 262)
    cells = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 0, 1)]
    # 复用 fig_draw.cubes 思路：手动摆位需偏移，借其 svg 内容平移
    inner = D.cubes(cells, s=40)
    body = re.sub(r'^<svg[^>]*>|</svg>$', '', inner)
    f.raw('<g transform="translate(112 58)">%s</g>' % body)
    f.arr((180, 238), (180, 196), 2.2); f.t(180, 254, "从正面看", 14)
    f.arr((52, 140), (104, 140), 2.2); f.t(52, 128, "从侧面看", 14)
    f.arr((180, 18), (180, 52), 2.2); f.t(238, 26, "从上面看", 14)
    return f.svg()


def prim_p123_q3():
    # 四组线段按长度比例画成横条（选项给定长度，不拼三角形、不标哪组能围成）
    f = Fig(360, 262)
    groups = [("A", [2, 3, 6]), ("B", [3, 4, 5]), ("C", [1, 2, 3]), ("D", [4, 4, 9])]
    scale = 14
    for gi, (lab, lens) in enumerate(groups):
        y = 36 + gi * 56
        f.t(30, y + 16, lab, 17)
        x = 58
        for L in lens:
            f.ln((x, y + 10), (x + L * scale, y + 10), 3.0)
            f.ln((x, y + 3), (x, y + 17), 2.0)
            f.ln((x + L * scale, y + 3), (x + L * scale, y + 17), 2.0)
            f.t(x + L * scale / 2, y - 4, "%d厘米" % L, 12)
            x += L * scale + 16
    return f.svg()


def prim_p151_q4():
    # 植树：60米路、原每隔5米/改每隔10米，两端都种；中段省略号防数棵数
    f = Fig(360, 262)
    def row(y, xs, spacing_lab, title, title_dy=62):
        f.t(14, y - title_dy, title, 14, "start")
        for x in xs:
            f.ln((x, y), (x, y - 22), 2.6)
            f.ring(x, y - 32, 11, 2.2, op=0.14)
        f.ln((36, y), (324, y), 2.4)
        f.t(238, y - 28, "……", 20)
        f.dim((xs[0], y + 14), (xs[1], y + 14), spacing_lab, 13, lp=(0, 20))
    row(92, [44, 86, 128, 170, 316], "5米", "原来：每隔 5 米种一棵（两端都种）", title_dy=58)
    row(196, [44, 128, 316], "10米", "改成：每隔 10 米种一棵（两端都种）", title_dy=48)
    # 底尺寸线下移，与「10米」标签拉开纵向间距
    f.dim((44, 244), (316, 244), "路长 60 米", 13, lp=(0, -8))
    return f.svg()


def _view_grid(f, ox, oy, cols_heights, cell=30):
    """正方形视图：cols_heights 每列层数（自下而上画）。"""
    for c, hh in enumerate(cols_heights):
        for r in range(hh):
            x = ox + c * cell
            y = oy - (r + 1) * cell
            f.box(x, y, cell, cell, None, op=0.12)


def prim_p152_q3():
    # 只画题干给定的上面/正面视图（各4个正方形一横行），不画立体摆法
    f = Fig(360, 262)
    f.t(96, 52, "从上面看", 15)
    _view_grid(f, 36, 118, [1, 1, 1, 1])
    f.t(264, 52, "从正面看", 15)
    _view_grid(f, 204, 118, [1, 1, 1, 1])
    f.t(180, 176, "用 4 个同样的小正方体摆", 15)
    f.t(180, 206, "是怎样摆的？", 15)
    return f.svg()


def prim_p200_q3():
    # 正方形点阵只画第1、2、3个图 + 省略号（不画第6个图）
    f = Fig(360, 262)
    bases = [(36, 150, 1), (108, 150, 2), (204, 150, 3)]
    for bx, by, n in bases:
        for r in range(n):
            for c in range(n):
                f.dot(bx + c * 26, by - r * 26, 5)
        f.t(bx + (n - 1) * 13, by + 38, "第%d个图" % n, 14)
    f.t(316, 142, "……", 22)
    f.t(180, 52, "正方形点阵", 16)
    return f.svg()


def prim_p200_q4():
    # 奇数层 L 形点阵只画前三层（1、3、5）+ ＋7＋9 省略，不画完整第5个图
    f = Fig(360, 262)
    bx, by, s = 74, 196, 34
    # 层: 第1层 (0,0); 第2层 L 形3点; 第3层 L 形5点（r 自下而上, c 自左而右）
    layers = [[(0, 0)], [(1, 0), (1, 1), (0, 1)],
              [(2, 0), (2, 1), (2, 2), (1, 2), (0, 2)]]
    ops = [0.85, 0.45, 0.18]
    for li, pts in enumerate(layers):
        for c, r in pts:
            f.raw(D.circ(bx + c * s, by - r * s, 8, D.face(str(ops[li]))))
            f.ring(bx + c * s, by - r * s, 8, 2.0)
    f.t(bx, by + 36, "1", 15)
    # L 层引导线：＋3 引向第二层 L 形底点、＋5 引向第三层 L 形右端点，
    # 避免 ＋3 标在最外层右侧被误读为最外层
    f.thin((bx + 2 * s + 20, by - s), (bx + s + 8, by - 6), 1.3, dash=True)
    f.thin((bx + 2 * s + 20, by - 2 * s), (bx + 2 * s + 9, by - 2 * s), 1.3, dash=True)
    f.t(bx + 2 * s + 24, by - s + 5, "＋3", 15, "start")
    f.t(bx + 2 * s + 24, by - 2 * s + 5, "＋5", 15, "start")
    f.t(252, 108, "＋7＋9 ……", 17)
    f.t(180, 44, "一层一层往外加", 15)
    return f.svg()


def prim_p235_q2():
    # 面向北 + 向右转的弯箭头，终点留「?」，不标转后方向名
    f = Fig(360, 262)
    cx, cy = 150, 140
    f.arr((cx, cy), (cx, cy - 78), 2.6)
    f.t(cx, cy - 94, "北", 18)
    f.dot(cx, cy, 5)
    f.t(cx - 34, cy + 6, "面向北站好", 14, "end")
    # 右转弧线（顺时针 90°）+ 由中心向右的射线表示转后朝向，不写方向名；
    # 弧线末端落在射线上，不再叠加斜箭头造成分叉
    pts = [(cx + 56 * math.sin(a), cy - 56 * math.cos(a))
           for a in [i * math.pi / 2 / 24 for i in range(25)]]
    f.path(pts, 2.4)
    f.arr((cx, cy), (cx + 74, cy), 2.4)
    f.t(cx + 96, cy + 6, "向右转后？", 15, "start")
    return f.svg()


def prim_p244_q1():
    # 1 个棱长1厘米小正方体 ×8 → 无网格大正方体，大棱长留「?」
    # 不画拼好的 2×2×2 网格，避免沿棱直接数出答案
    f = Fig(360, 262)
    inner = D.cubes([(0, 0, 0)], s=52)
    body = re.sub(r'^<svg[^>]*>|</svg>$', '', inner)
    f.raw('<g transform="translate(18 58)">%s</g>' % body)
    f.t(72, 176, "小正方体", 14)
    f.t(72, 202, "棱长 1 厘米", 14)
    f.t(158, 112, "× 8", 20)
    f.arr((128, 140), (208, 140), 2.4)
    inner = D.cuboid(72, 72, 72)
    body = re.sub(r'^<svg[^>]*>|</svg>$', '', inner)
    f.raw('<g transform="translate(196 42)">%s</g>' % body)
    f.t(270, 204, "大正方体", 14)
    f.t(270, 230, "棱长＝？", 14)
    return f.svg()


def prim_p274_q4():
    # 只画给定视图：上面3列×2行、正面中间高两边矮，不画立体实物
    f = Fig(360, 262)
    f.t(84, 48, "从上面看", 15)
    for r in range(2):
        _view_grid(f, 39, 108 + r * 30, [1, 1, 1])
    f.t(252, 48, "从正面看", 15)
    _view_grid(f, 207, 138, [1, 2, 1])
    f.t(180, 196, "3 列、每列 2 个正方形", 14)
    f.t(180, 224, "正面中间高、两边矮", 14)
    return f.svg()


def prim_p277_q4():
    # 圆规两脚对准甲两端后放到乙上、张得比乙宽（给定状态，不写长短结论）
    f = Fig(360, 262)
    # 线段乙
    f.t(174, 224, "线段乙", 14)
    f.ln((96, 190), (252, 190), 3.2)
    f.ln((96, 182), (96, 198), 2.2); f.ln((252, 182), (252, 198), 2.2)
    # 圆规：铰链在上方，两脚落在乙两端外侧
    hx, hy = 174, 52
    f.ring(hx, hy, 7, 2.4, op=0.2)
    f.ln((hx, hy), (76, 190), 2.8)
    f.ln((hx, hy), (272, 190), 2.8)
    f.dot(76, 190, 4); f.dot(272, 190, 4)
    f.t(hx, 34, "圆规两脚（对准甲的两端）", 14)
    f.t(76, 220, "脚", 13); f.t(272, 220, "脚", 13)
    return f.svg()


FIGURES = {
    "cnb_h018_q3": bio_h018_q3,
    "cnb_h023_q4": bio_h023_q4,
    "cnb_h030_q1": bio_h030_q1,
    "cnb_h061_q3": bio_h061_q3,
    "cnb_h089_q4": bio_h089_q4,
    "cnb_h095_q3": bio_h095_q3,
    "cnb_h095_q4": bio_h095_q4,
    "cnb_h096_q4": bio_h096_q4,
    "cnb_h097_q3": bio_h097_q3,
    "cnb_h111_q4": bio_h111_q4,
    "cnp_h006_q4": phy_h006_q4,
    "cnp_h068_q3": phy_h068_q3,
    "cnp_h080_q2": phy_h080_q2,
    "cnp_h091_q3": phy_h091_q3,
    "cnp_h103_q2": phy_h103_q2,
    "cnm_p113_q1": prim_p113_q1,
    "cnm_p123_q3": prim_p123_q3,
    "cnm_p151_q4": prim_p151_q4,
    "cnm_p152_q3": prim_p152_q3,
    "cnm_p200_q3": prim_p200_q3,
    "cnm_p200_q4": prim_p200_q4,
    "cnm_p235_q2": prim_p235_q2,
    "cnm_p244_q1": prim_p244_q1,
    "cnm_p274_q4": prim_p274_q4,
    "cnm_p277_q4": prim_p277_q4,
}


def apply_to_questions(out):
    """把本组 figure 写入 ../data/questions.json（只加/更新 figure 字段）。"""
    qpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "questions.json")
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
    figs = {qid: finish(qid, fn()) for qid, fn in FIGURES.items()}
    apply_to_questions(figs)
