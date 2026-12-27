#!/usr/bin/env python3
"""P0 批次1补图（60题）：参数化生成原创内联 SVG，只写 figure 字段。

范围：小学编程40（方格地图）+ 高中物理显式图线10 + 游标卡尺/螺旋测微器3
+ 初中数轴画弧/方格对称3 + 初中物理/科学表盘刻度4（天平同题复用同一 SVG）。
红线：编程只画起点/朝向/石头，不画路径与终点；仪器只画题干给定的刻度状态，
不标注读数答案；图线只画题干给定的图线或实验情境，不标注结论。
可重复运行：python3 scripts/fig_batch1.py
改完 questions.json 后须再跑 python3 scripts/split_questions.py 同步拆分文件。
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_draw as D
import phy_fig_lib as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUESTIONS = os.path.join(ROOT, "data", "questions.json")


def uniq(svg, qid):
    """marker id 全局唯一：换成带题号的 id，避免同页箭头串台。"""
    return re.sub(r'ah\d+', 'b1' + qid.replace('_', ''), svg)


# ---------------------------------------------------------------- 编程方格地图
# (列数, 行数, 起点(列,行), 石头[(列,行),...])，逐题按题干核对；朝向均为面向右。
CODING = {
    "cnpr_p001_q1": (5, 4, (1, 4), []),
    "cnpr_p001_q2": (5, 4, (1, 3), []),
    "cnpr_p001_q3": (5, 4, (1, 4), []),
    "cnpr_p001_q4": (5, 4, (1, 4), []),
    "cnpr_p002_q1": (5, 4, (1, 4), [(3, 4), (3, 3)]),
    "cnpr_p002_q2": (5, 4, (1, 4), [(3, 4)]),
    "cnpr_p002_q3": (5, 4, (1, 2), [(3, 2)]),
    "cnpr_p002_q4": (5, 4, (1, 4), [(2, 4)]),
    "cnpr_p003_q1": (5, 5, (1, 3), [(3, 2), (3, 3), (3, 4)]),
    "cnpr_p003_q2": (5, 5, (1, 3), [(3, 2), (3, 3), (3, 4)]),
    "cnpr_p003_q3": (5, 5, (1, 3), [(3, 2), (3, 3), (3, 4)]),
    "cnpr_p003_q4": (5, 5, (1, 3), [(3, 2), (3, 3), (3, 4)]),
    "cnpr_p004_q1": (7, 3, (1, 2), [(3, 1), (5, 3)]),
    "cnpr_p004_q2": (6, 3, (1, 2), []),
    "cnpr_p004_q3": (6, 4, (1, 3), []),
    "cnpr_p004_q4": (8, 3, (1, 2), []),
    "cnpr_p005_q1": (5, 5, (1, 5), []),
    "cnpr_p005_q2": (5, 5, (1, 5), []),
    "cnpr_p005_q3": (5, 5, (1, 5), []),
    "cnpr_p005_q4": (5, 5, (1, 1), []),
    "cnpr_p006_q1": (6, 5, (1, 5), []),
    "cnpr_p006_q2": (6, 6, (1, 6), []),
    "cnpr_p006_q3": (6, 5, (1, 5), []),
    "cnpr_p006_q4": (6, 6, (1, 6), []),
    "cnpr_p007_q1": (5, 4, (1, 4), [(3, 4)]),
    "cnpr_p007_q2": (5, 4, (1, 3), [(2, 3)]),
    "cnpr_p007_q3": (5, 4, (1, 4), [(3, 4)]),
    "cnpr_p007_q4": (5, 4, (1, 3), [(3, 3)]),
    "cnpr_p008_q1": (5, 5, (1, 4), [(2, 4), (3, 3)]),
    "cnpr_p008_q2": (5, 5, (1, 4), [(2, 4), (3, 3)]),
    "cnpr_p008_q3": (5, 5, (1, 4), [(2, 4), (3, 3)]),
    "cnpr_p008_q4": (5, 5, (1, 3), [(2, 3), (3, 2)]),
    "cnpr_p009_q1": (6, 5, (1, 4), [(3, 4), (5, 3)]),
    "cnpr_p009_q2": (6, 5, (1, 4), [(3, 4), (5, 3)]),
    "cnpr_p009_q3": (6, 5, (1, 4), [(3, 4), (5, 3)]),
    "cnpr_p009_q4": (6, 5, (1, 4), [(4, 4)]),
    "cnpr_p010_q1": (6, 5, (1, 5), [(3, 5), (5, 4)]),
    "cnpr_p010_q2": (6, 5, (1, 5), [(3, 5), (5, 4)]),
    "cnpr_p010_q3": (6, 5, (1, 5), [(3, 5), (5, 4)]),
    "cnpr_p010_q4": (6, 5, (1, 5), [(3, 5), (5, 4)]),
}


def grid_map(cols, rows, start, stones):
    cell = min(46, 308 // cols, 300 // rows)
    x0, y0 = 36, 34
    w = x0 + cols * cell + 24
    h = y0 + rows * cell + 22
    f = P.Fig(w, h)
    # 列号（上）与行号（左）：第1列最左、第1行最上
    for c in range(1, cols + 1):
        f.t(x0 + (c - 0.5) * cell, y0 - 10, str(c), 14)
    f.t(x0 + cols * cell + 2, y0 - 10, "列", 12, "start")
    for r in range(1, rows + 1):
        f.t(x0 - 10, y0 + (r - 0.5) * cell + 5, str(r), 14, "end")
    f.t(x0 - 10, y0 + rows * cell + 12, "行", 12, "end")
    # 方格
    for c in range(cols + 1):
        f.thin((x0 + c * cell, y0), (x0 + c * cell, y0 + rows * cell), 1.6)
    for r in range(rows + 1):
        f.thin((x0, y0 + r * cell), (x0 + cols * cell, y0 + r * cell), 1.6)
    f.raw('<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (
        D.n(x0), D.n(y0), D.n(cols * cell), D.n(rows * cell), D.edge(2.6)))
    # 石头格
    for (c, r) in stones:
        cx, cy = x0 + (c - 0.5) * cell, y0 + (r - 0.5) * cell
        s = cell * 0.34
        pts = [(cx - s, cy + s * 0.7), (cx - s * 0.75, cy - s * 0.55),
               (cx - s * 0.1, cy - s), (cx + s * 0.8, cy - s * 0.6),
               (cx + s, cy + s * 0.45), (cx + s * 0.45, cy + s * 0.85)]
        f.poly(pts, 0.32, 2.2)
    # 起点机器人（面向右）：圆头 + 身体 + 朝向箭头，不画路径/终点
    cx, cy = x0 + (start[0] - 0.5) * cell, y0 + (start[1] - 0.5) * cell
    u = cell / 46.0
    f.box(cx - 11 * u, cy - 4 * u, 20 * u, 15 * u, None, 14, 0.16, 2.2)
    f.ring(cx - 1 * u, cy - 11 * u, 8 * u, 2.2, 0.16)
    f.dot(cx + 2 * u, cy - 11 * u, 1.8 * u)
    f.arr((cx + 11 * u, cy + 3 * u), (cx + 20 * u, cy + 3 * u), 2.4)
    return f.svg()


# ---------------------------------------------------------------- 高中物理图线
def decay_curve(f, ox, oy, w, h, tau_frac=0.42):
    pts = P.sample(lambda t: ox + t * w,
                   lambda t: oy - h * math.exp(-t / tau_frac), 0, 1)
    f.path(pts, 2.6)


def fig_it_grid():
    """cnp_h064_q3：放电 I-t 图线 + 小格网格（每小格 0.2 mA × 0.5 s）。
    曲线下约 40 小格：高 8 格、时间常数 5.6 格，面积积分约 40 格。"""
    ox, oy, cell = 58, 208, 21
    gw, gh = 12, 8
    f = P.Fig(360, 248)
    for i in range(gw + 1):
        f.thin((ox + i * cell, oy - gh * cell), (ox + i * cell, oy), 1.0)
    for j in range(gh + 1):
        f.thin((ox, oy - j * cell), (ox + gw * cell, oy - j * cell), 1.0)
    P.axes(f, ox, oy, gw * cell + 38, gh * cell + 22, "t/s", "I/mA")
    decay_curve(f, ox, oy, gw * cell, gh * cell, 5.6 / gw)
    for i in range(2, gw + 1, 2):
        f.t(ox + i * cell, oy + 18, D.n(i * 0.5), 12)
    for j in range(2, gh + 1, 2):
        f.t(ox - 8, oy - j * cell + 4, D.n(j * 0.2), 12, "end")
    return f.svg()


def fig_it_plain():
    """cnp_h064_q4：只画原放电 I-t 图线情境，不画换电阻后的对比曲线。"""
    f = P.Fig(360, 230)
    ox, oy = 62, 188
    P.axes(f, ox, oy, 252, 152, "t", "I")
    decay_curve(f, ox, oy, 228, 138)
    return f.svg()


def fig_iu_bulb():
    """cnp_h068_q2：小灯泡 I-U 图线向 U 轴弯曲（斜率渐小），不标电阻结论。"""
    f = P.Fig(360, 230)
    ox, oy = 62, 188
    P.axes(f, ox, oy, 252, 152, "U", "I")
    pts = P.sample(lambda t: ox + t * 228,
                   lambda t: oy - 138 * (1 - math.exp(-2.2 * t)) / (1 - math.exp(-2.2)), 0, 1)
    f.path(pts, 2.6)
    return f.svg()


def fig_ui_line():
    """cnp_h081_q1：U-I 图线（下降直线），不标截距/斜率的物理意义。"""
    f = P.Fig(360, 230)
    ox, oy = 62, 188
    P.axes(f, ox, oy, 252, 152, "I", "U")
    f.ln((ox, oy - 132), (ox + 210, oy - 34), 2.6)
    return f.svg()


def fig_ui_truncated():
    """cnp_h081_q4：U-I 图纵轴从 1.00 V 起画（截断轴折断符号），
    图线过题干给定的 (0, 1.48 V) 与 (0.40 A, 1.00 V) 两点，不标内阻。"""
    f = P.Fig(360, 246)
    ox, oy = 72, 196          # oy 对应 U=1.00 V
    top = 54                  # 对应 U=1.60 V
    def Y(u):
        return oy - (u - 1.00) / 0.60 * (oy - top)
    def X(i):
        return ox + i / 0.50 * 232
    # 截断的纵轴：原点下方折断符号
    f.arr((ox, oy + 16), (ox, top - 14), 2.0)
    f.arr((ox - 4, oy), (ox + 262, oy), 2.0)
    f.path([(ox - 7, oy + 14), (ox + 7, oy + 6)], 2.0)
    f.path([(ox - 7, oy + 22), (ox + 7, oy + 14)], 2.0)
    f.t(ox + 12, top - 8, "U/V", 14, "start")
    f.t(ox + 266, oy - 8, "I/A", 14, "end")
    for u in (1.00, 1.20, 1.40, 1.60):
        f.thin((ox - 5, Y(u)), (ox, Y(u)), 1.6)
        f.t(ox - 9, Y(u) + 4, "%.2f" % u, 12, "end")
    for i in (0.10, 0.20, 0.30, 0.40, 0.50):
        f.thin((X(i), oy), (X(i), oy + 5), 1.6)
        f.t(X(i), oy + 20, "%.2f" % i, 12)
    f.t(ox + 14, oy + 20, "0", 12, "start")
    p1, p2 = (X(0), Y(1.48)), (X(0.40), Y(1.00))
    f.ln(p1, p2, 2.6)
    f.dot(p1[0], p1[1], 3.6)
    f.dot(p2[0], p2[1], 3.6)
    f.t(p1[0] + 34, p1[1] - 6, "(0, 1.48)", 13)
    f.t(p2[0], oy + 38, "(0.40, 1.00)", 13)
    return f.svg()


def fig_pendulum():
    """cnp_h102_q4：单摆情境，标摆线长 l′ 与摆球半径 r，不画 T²-l′ 图线结论。"""
    f = P.Fig(360, 250)
    px, py = 180, 34
    f.ceiling(px - 70, px + 70, py, 2.4)
    cx, cy, r = 180, 196, 30
    f.ln((px, py), (cx, cy - r), 2.2)
    f.ring(cx, cy, r, 2.4, 0.10)
    f.dot(cx, cy, 3.0)
    f.ln((cx, cy), (cx + r * 0.707, cy + r * 0.707), 1.8)
    f.t(cx + 26, cy + 30, "r", 15)
    f.dim((px - 26, py), (cx - 26, cy - r), "l′", 16)
    f.thin((px, py), (px, cy + r + 16), 1.2, dash=True)
    return f.svg()


def fig_pv_isotherm(single=False):
    """p-V 等温线。single=True 只画一条（cnp_h151_q2 的等温前提情境，
    不画 p-1/V 图线形状）；否则画 T1/T2 两条（cnp_h152_q4，T2 离原点更远，
    只标 T1/T2，不标温度大小结论）。"""
    f = P.Fig(360, 230)
    ox, oy = 62, 188
    P.axes(f, ox, oy, 252, 152, "V", "p")
    def curve(k):
        return P.sample(lambda t: ox + 26 + t * 202,
                        lambda t: oy - k / (26 + t * 202) * 26, 0, 1)
    if single:
        f.path(curve(132), 2.6)
        f.t(ox + 128, oy - 58, "已知 p-V 等温线", 14)
    else:
        f.path(curve(72), 2.6)
        f.path(curve(168), 2.6)
        f.t(ox + 52, oy - 14, "T1", 15)
        f.t(ox + 110, oy - 62, "T2", 15)
    return f.svg()


def fig_vt_segment():
    """cnp_h153_q3：等压变化情境（气缸+可动活塞+恒压砝码+温度计），
    不画 V-t 图线形状，避免直接排除干扰项。"""
    f = P.Fig(360, 240)
    # 气缸
    f.box(96, 92, 128, 112, None, 14, 0.06, 2.4)
    f.box(96, 92, 128, 16, None, 14, 0.30, 2.4)        # 可动活塞
    f.ln((160, 92), (160, 58), 2.4)                    # 活塞杆
    f.box(128, 34, 64, 24, "砝码", 13, 0.16, 2.2)      # 恒压砝码
    f.t(160, 162, "气体", 15)
    f.t(160, 224, "压强不变", 13)
    # 温度计
    f.ring(282, 188, 16, 2.2, 0.16)
    f.box(276, 62, 12, 116, None, 14, 0.05, 2.0)
    f.ln((282, 188), (282, 96), 3.0)
    for i in range(5):
        f.thin((288, 84 + i * 18), (298, 84 + i * 18), 1.4)
    f.t(282, 48, "t/℃", 14)
    return f.svg()


def fig_ek_nu():
    """cnp_h165_q4：只画一条 Ek-ν 关系直线情境，
    不画甲乙两线平行/交点大小的结论。"""
    f = P.Fig(360, 230)
    ox, oy = 62, 188
    P.axes(f, ox, oy, 252, 152, "ν", "Ek")
    f.ln((ox + 74, oy), (ox + 228, oy - 128), 2.6)
    f.dot(ox + 74, oy, 3.4)
    return f.svg()


# ---------------------------------------------------------------- 仪器刻度
def fig_caliper(div, main_read, aligned):
    """游标卡尺刻度：主尺整毫米读数 main_read，游标第 aligned 条刻线对齐。
    div 分度游标每格 (div-1)/div mm；游标零线在 main_read + aligned/div 处，
    与第 aligned 条刻线对齐主尺整毫米刻线自洽。不标注总读数。"""
    f = P.Fig(360, 178)
    if div == 10:
        lo, hi, px = 17, 35, 17.0
        vlabels = {0: "0", 5: "5", 10: "10"}
    else:
        lo, hi, px = 9, 39, 10.5
        vlabels = {0: "0", 10: "10", 20: "20"}
    x0 = (360 - (hi - lo) * px) / 2
    def X(mm):
        return x0 + (mm - lo) * px
    y_main, y_ver = 78, 84
    f.box(14, 34, 332, 44, None, 14, 0.05, 2.0)          # 主尺
    f.box(14, y_ver, 332, 44, None, 14, 0.12, 2.0)      # 游标尺
    f.t(346, 26, "主尺/mm", 13, "end")
    f.t(24, y_ver + 68, "游标（%d 分度）" % div, 13, "start")
    if div == 50:  # 局部窗口右端折断示意
        f.path([(336, 34), (344, 56), (336, 78)], 1.8)
        f.path([(336, y_ver), (344, y_ver + 22), (336, y_ver + 44)], 1.8)
    for mm in range(lo, hi + 1):
        ln = 20 if mm % 10 == 0 else (14 if mm % 5 == 0 else 9)
        f.thin((X(mm), y_main), (X(mm), y_main - ln), 1.6)
        if mm % 10 == 0:
            f.t(X(mm), y_main - 26, str(mm), 13)
    zero = main_read + aligned / div
    step = (div - 1) / div
    k = 0
    while zero + k * step <= hi:
        ln = 20 if k % 10 == 0 else (14 if k % 5 == 0 else 9)
        f.thin((X(zero + k * step), y_ver), (X(zero + k * step), y_ver + ln), 1.6)
        if k in vlabels:
            f.t(X(zero + k * step), y_ver + 36, vlabels[k], 13)
        k += 1
        if k > div:
            break
    return f.svg()


def fig_micrometer():
    """cnp_h070_q4：螺旋测微器，固定刻度 3.5 mm（半毫米线露出）、
    可动刻度 21.7 格。不标注总读数。"""
    f = P.Fig(360, 210)
    y = 100
    x_mm0, px = 66, 34.0
    def X(mm):
        return x_mm0 + mm * px
    edge = X(3.717)                       # 可动套筒边缘位置
    f.box(30, y - 34, edge - 30, 68, None, 14, 0.05, 2.0)     # 固定套筒
    f.box(edge, y - 58, 344 - edge, 116, None, 14, 0.12, 2.2)  # 可动套筒
    f.ln((36, y), (edge, y), 1.8)                          # 基准线
    for mm in range(0, 4):
        f.thin((X(mm), y), (X(mm), y + 18), 1.8)
        f.t(X(mm), y + 52, str(mm), 13)
        if mm < 4:
            f.thin((X(mm + 0.5), y), (X(mm + 0.5), y - 18), 1.8)
    f.t(36, y - 36, "固定刻度/mm", 13, "start")
    # 可动刻度：每格 0.01 mm，21.7 格对基准线
    for k in range(14, 30):
        yy = y + (21.7 - k) * 6.4
        if y - 52 < yy < y + 52:
            ln = 22 if k % 5 == 0 else 13
            f.thin((edge + 2, yy), (edge + 2 + ln, yy), 1.6)
            if k % 5 == 0:
                f.t(edge + 30, yy + 4, str(k), 13, "start")
    f.t(edge + 58, y - 62, "可动刻度", 13, "start")
    return f.svg()


# ---------------------------------------------------------------- 初中数学
def fig_grid_symmetry():
    """cnm_135_q3：方格纸、竖直直线 l 在格线上、A 在 l 左 3 格、B 在 l 右 2 格同高。
    不画对称点 A′/B′。"""
    f = P.Fig(360, 240)
    cell, x0, y0 = 40, 36, 30
    cols, rows = 7, 4
    for c in range(cols + 1):
        f.thin((x0 + c * cell, y0), (x0 + c * cell, y0 + rows * cell), 1.2)
    for r in range(rows + 1):
        f.thin((x0, y0 + r * cell), (x0 + cols * cell, y0 + r * cell), 1.2)
    lx = x0 + 4 * cell
    ay = y0 + 2 * cell
    f.ln((lx, y0 - 8), (lx, y0 + rows * cell + 8), 2.6)
    f.t(lx + 10, y0 + 4, "l", 16, "start")
    ax, bx = lx - 3 * cell, lx + 2 * cell
    f.thin((ax, ay), (bx, ay), 1.4, dash=True)
    f.dot(ax, ay, 4.2)
    f.dot(bx, ay, 4.2)
    f.t(ax - 8, ay - 10, "A", 16, "end")
    f.t(bx + 8, ay - 10, "B", 16, "start")
    return f.svg()


def number_line(f, ox, oy, lo, hi, px):
    f.arr((ox + lo * px - 18, oy), (ox + hi * px + 26, oy), 2.0)
    for v in range(lo, hi + 1):
        f.thin((ox + v * px, oy - 5), (ox + v * px, oy + 5), 1.6)
        f.t(ox + v * px, oy + 22, str(v), 13)


def fig_arc_179q3():
    """cnm_179_q3：O=0、A=3、AB=2 且 AB⊥数轴，以 O 为圆心 OB 为半径画弧。
    弧只画起始段、不落到数轴，避免直接读出 P 所在的整数区间。"""
    f = P.Fig(360, 250)
    ox, oy, px = 72, 196, 52
    number_line(f, ox, oy, -1, 5, px)
    A = (ox + 3 * px, oy)
    B = (ox + 3 * px, oy - 2 * px)
    f.ln((ox, oy), B, 2.2)
    f.ln(A, B, 2.2)
    f.right(A, (ox, oy), B, 12)
    r = math.sqrt(13) * px
    a1 = math.atan2(B[1] - oy, B[0] - ox)
    a2 = a1 + 0.38
    end = (ox + r * math.cos(a2), oy + r * math.sin(a2))
    f.raw('<path d="M %s %s A %s %s 0 0 1 %s %s" %s/>' % (
        D.n(B[0]), D.n(B[1]), D.n(r), D.n(r), D.n(end[0]), D.n(end[1]), D.edge(2.2)))
    f.dot(ox, oy, 3.6)
    f.dot(A[0], A[1], 3.6)
    f.dot(B[0], B[1], 3.6)
    f.t(ox - 4, oy - 12, "O", 15, "end")
    f.t(A[0] - 14, oy - 12, "A", 15, "end")
    f.t(B[0] + 12, B[1] + 5, "B", 15, "start")
    f.t(A[0] + 14, (oy + B[1]) / 2 + 5, "2", 14, "start")
    f.t(180, oy + 44, "以 O 为圆心、OB 为半径画弧交正半轴于 P", 12)
    return f.svg()


def fig_arc_179q4():
    """cnm_179_q4：A=-2，两直角边 1 和 3，以 A 为圆心、斜边长为半径画弧交数轴右侧于 P。"""
    f = P.Fig(360, 250)
    ox, oy, px = 184, 196, 46
    number_line(f, ox, oy, -3, 3, px)
    A = (ox - 2 * px, oy)
    B = (ox - 2 * px, oy - 3 * px)
    C = (ox - 1 * px, oy - 3 * px)
    Ppt = (ox + (-2 + math.sqrt(10)) * px, oy)
    f.ln(A, B, 2.2)
    f.ln(B, C, 2.2)
    f.ln(A, C, 2.2)
    f.right(B, A, C, 12)
    r = math.sqrt(10) * px
    f.raw('<path d="M %s %s A %s %s 0 0 1 %s %s" %s/>' % (
        D.n(C[0]), D.n(C[1]), D.n(r), D.n(r), D.n(Ppt[0]), D.n(Ppt[1]), D.edge(2.2)))
    for pt in (A, B, C, Ppt):
        f.dot(pt[0], pt[1], 3.6)
    f.t(A[0] - 12, oy - 12, "A", 15, "end")
    f.t(B[0] - 10, B[1] + 5, "B", 15, "end")
    f.t(C[0] + 4, C[1] - 10, "C", 15, "start")
    f.t(Ppt[0] + 10, oy - 12, "P", 15, "start")
    f.t(A[0] - 12, (oy + B[1]) / 2 + 5, "3", 14, "end")
    f.t((B[0] + C[0]) / 2, B[1] - 10, "1", 14)
    return f.svg()


# ---------------------------------------------------------------- 表盘/刻度
def fig_balance():
    """cnp_025_q3 / cns_j033_q3 同题复用：右盘砝码 50/20/5 g、游码 2.4 g。
    下方附游码标尺放大图（0.2 g 分度，游码左端对准 2.4 g 处）。
    不标注物体质量。"""
    f = P.Fig(360, 276)
    cx, beam_y = 180, 52
    f.ln((52, beam_y), (308, beam_y), 3.0)
    f.poly([(cx - 16, 196), (cx + 16, 196), (cx, beam_y)], 0.10, 2.2)
    f.ground(96, 264, 196, True, 2.4)
    f.ln((cx, beam_y), (cx, 168), 2.0)                       # 指针
    f.thin((cx - 22, 168), (cx + 22, 168), 1.4)
    for dx in (-14, 0, 14):
        f.thin((cx + dx, 162), (cx + dx, 168), 1.4)
    # 横梁上的游码（位置示意，刻度见下方放大图）
    rx = cx + 44
    f.poly([(rx - 7, beam_y + 2), (rx + 7, beam_y + 2), (rx, beam_y + 16)], 0.35, 2.0)
    f.t(rx, beam_y - 10, "游码", 12)
    # 左右盘（吊绳避开物体/砝码框）
    for px_ in (76, 284):
        f.ln((px_, beam_y), (px_ - 44, 146), 1.8)
        f.ln((px_, beam_y), (px_ + 44, 146), 1.8)
        f.path([(px_ - 46, 146), (px_ - 24, 158), (px_ + 24, 158), (px_ + 46, 146)], 2.4)
    f.box(54, 112, 44, 34, "物体", 13, 0.14, 2.2)
    f.box(254, 122, 60, 24, "50 g", 13, 0.14, 2.2)
    f.box(260, 100, 48, 22, "20 g", 13, 0.14, 2.2)
    f.box(269, 80, 30, 20, "5 g", 12, 0.14, 2.2)
    # 游码标尺放大图：0~5 g，每小格 0.2 g，游码左端对准 2.4 g
    sx0, sy, spx = 70, 244, 44.0
    f.t(sx0, sy - 26, "游码标尺（放大）", 12, "start")
    f.ln((sx0, sy), (sx0 + 5 * spx, sy), 2.0)
    for i in range(26):
        x = sx0 + i * 0.2 * spx
        ln = 14 if i % 5 == 0 else 8
        f.thin((x, sy), (x, sy - ln), 1.4)
        if i % 5 == 0:
            f.t(x, sy + 20, str(i // 5), 12)
    f.t(sx0 + 5 * spx + 8, sy + 20, "g", 12, "start")
    f.box(sx0 + 2.4 * spx, sy - 24, 20, 24, None, 14, 0.35, 2.0)
    return f.svg()


def fig_ammeter():
    """cnp_063_q4：电流表双量程刻度（外圈 0~3 A、内圈 0~0.6 A，
    与教学电流表一致），指针在半量程处（按 0~3 A 读 1.5 A 为题干给定），
    不标注实际电流。"""
    f = P.Fig(360, 262)
    cx, cy, R = 180, 200, 142
    f.box(28, 22, 304, 228, None, 14, 0.04, 2.2)
    def pt(frac, rad):
        a = math.radians(-52 + frac * 104)
        return (cx + rad * math.sin(a), cy - rad * math.cos(a))
    for i in range(31):
        frac = i / 30
        ln = 16 if i % 10 == 0 else (11 if i % 5 == 0 else 7)
        f.thin(pt(frac, R), pt(frac, R - ln), 1.6)
    for i, lab in enumerate(["0", "1", "2", "3"]):
        x, y = pt(i / 3, R + 18)
        f.t(x, y + 5, lab, 14)
    for i, lab in enumerate(["0", "0.2", "0.4", "0.6"]):
        x, y = pt(i / 3, R - 36)
        f.t(x, y + 5, lab, 14)
    f.t(76, 238, "外圈 0~3 A", 12)
    f.t(284, 238, "内圈 0~0.6 A", 12)
    tip = pt(0.5, R - 6)
    f.ln((cx, cy), tip, 2.8)
    f.dot(cx, cy, 5)
    f.t(cx, cy + 28, "A", 18)
    return f.svg()


def fig_steelyard():
    """cnp_050_q4：简易杆秤，提纽到挂钩 5 cm、秤砣 100 g 在提纽另一侧 20 cm 处平衡。
    距离按 1:4 比例画，不标注物体质量。"""
    f = P.Fig(360, 230)
    y = 78
    hook_x, ful_x, wt_x = 64, 114, 314       # 50 px : 200 px = 5 cm : 20 cm
    f.ln((44, y), (344, y), 3.2)
    for x in range(ful_x + 20, 341, 20):     # 秤杆刻度
        f.thin((x, y), (x, y - 8), 1.4)
    # 提纽
    f.ln((ful_x, y), (ful_x, y - 34), 2.2)
    f.ring(ful_x, y - 42, 8, 2.2)
    f.t(ful_x, y - 60, "提纽", 13)
    # 挂钩与物体
    f.ln((hook_x, y), (hook_x, y + 34), 2.2)
    f.box(hook_x - 26, y + 34, 52, 36, "物体", 13, 0.14, 2.2)
    # 秤砣
    f.ln((wt_x, y), (wt_x, y + 30), 2.2)
    f.poly([(wt_x - 20, y + 62), (wt_x + 20, y + 62),
            (wt_x + 12, y + 30), (wt_x - 12, y + 30)], 0.16, 2.2)
    f.t(wt_x, y + 84, "秤砣 100 g", 13)
    # 尺寸标注（题干给定）
    f.dim((hook_x, y + 108), (ful_x, y + 108), "5 cm", 13)
    f.dim((ful_x, y + 108), (wt_x, y + 108), "20 cm", 13)
    return f.svg()


# ---------------------------------------------------------------- 组装
def build_figures():
    figs = {}
    for qid, (cols, rows, start, stones) in CODING.items():
        figs[qid] = grid_map(cols, rows, start, stones)
    figs["cnp_h064_q3"] = fig_it_grid()
    figs["cnp_h064_q4"] = fig_it_plain()
    figs["cnp_h068_q2"] = fig_iu_bulb()
    figs["cnp_h081_q1"] = fig_ui_line()
    figs["cnp_h081_q4"] = fig_ui_truncated()
    figs["cnp_h102_q4"] = fig_pendulum()
    figs["cnp_h151_q2"] = fig_pv_isotherm(single=True)
    figs["cnp_h152_q4"] = fig_pv_isotherm(single=False)
    figs["cnp_h153_q3"] = fig_vt_segment()
    figs["cnp_h165_q4"] = fig_ek_nu()
    figs["cnp_h070_q1"] = fig_caliper(10, 23, 6)
    figs["cnp_h070_q3"] = fig_caliper(50, 12, 23)
    figs["cnp_h070_q4"] = fig_micrometer()
    figs["cnm_135_q3"] = fig_grid_symmetry()
    figs["cnm_179_q3"] = fig_arc_179q3()
    figs["cnm_179_q4"] = fig_arc_179q4()
    balance = fig_balance()
    figs["cnp_025_q3"] = balance
    figs["cns_j033_q3"] = balance
    figs["cnp_063_q4"] = fig_ammeter()
    figs["cnp_050_q4"] = fig_steelyard()
    return {qid: uniq(svg, qid) for qid, svg in figs.items()}


def main():
    figs = build_figures()
    assert len(figs) == 60, len(figs)
    with open(QUESTIONS, encoding="utf-8") as fh:
        questions = json.load(fh)
    by_id = {q["id"]: q for q in questions}
    missing = [qid for qid in figs if qid not in by_id]
    assert not missing, missing
    for qid, svg in figs.items():
        by_id[qid]["figure"] = svg
    with open(QUESTIONS, "w", encoding="utf-8") as fh:
        json.dump(questions, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("已写入 %d 道题的 figure（净 %d 张，天平同题复用 1 张）"
          % (len(figs), len(set(figs.values()))))


if __name__ == "__main__":
    main()
