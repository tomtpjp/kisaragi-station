#!/usr/bin/env python3
"""ヒーロー画像を「正しい一点透視」で描くための下書きスクリプト。

使い方:  python3 tools/hero_perspective.py > assets/generated-hero.svg

考え方:
- 物はすべて 3D 座標（メートル）で置き、カメラ（目の高さ 1.55m）から
  project() で画面に写す。手で座標を決めないので、ホームの縁・線路・架線・
  灯りの列が必ず同じ消失点（VP）に集まり、奥ほど小さく・薄くなる。
- 座標系: x = 右(+)/左(-)、y = 上(+)、z = 奥行き(+)。ホーム面が y=0、
  線路の道床は y=-1.05。
- 遠くほど fog() で霧（夜気）の色に混ぜる（空気遠近法）。
- 描く順番は「遠い → 近い」。
毎日の更新では scene() の中身（天気・時間帯・小物・人影など）を書き換えて使う。
カメラ位置や向きを変えたいときは CAM と F/CX/CY を変える。
"""
import math
import random

W, H = 1200, 780
F = 760.0            # 焦点距離（px）。大きいほど望遠
CX, CY = 560.0, 380.0  # 消失点 = 地平線の高さ
CAM = (-0.6, 1.55, 0.0)  # カメラ位置（ホーム上、目の高さ）
FOG = (58, 54, 52)       # 霧・夜気の色
FOG_DIST = 70.0          # この距離で約63%霧に溶ける

random.seed(20261220)
out = []


def P(x, y, z):
    """3D → 画面座標"""
    dz = max(z - CAM[2], 0.05)
    return CX + F * (x - CAM[0]) / dz, CY - F * (y - CAM[1]) / dz


def scale(z):
    """距離 z で 1m が何 px になるか"""
    return F / max(z - CAM[2], 0.05)


def hexc(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in c)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fog(color, z, fogc=FOG):
    c = rgb(color) if isinstance(color, str) else color
    t = 1 - math.exp(-max(z, 0) / FOG_DIST)
    return hexc(tuple(a + (b - a) * t for a, b in zip(c, fogc)))


def poly(pts3, fill, extra=""):
    pts = " ".join("%.1f,%.1f" % P(*p) for p in pts3)
    out.append('<polygon points="%s" fill="%s" %s/>' % (pts, fill, extra))


def line3(a, b, stroke, w, extra=""):
    (x1, y1), (x2, y2) = P(*a), P(*b)
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f" %s/>'
               % (x1, y1, x2, y2, stroke, w, extra))


def box(x0, x1, y0, y1, z0, z1, top, side, front):
    """軸に沿った直方体。カメラから見える面だけ描く。"""
    cx, cy, _ = CAM
    if cy > y1:  # 上面
        poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top)
    if cx > x1:  # 右側面（線路側）
        poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side)
    elif cx < x0:
        poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], front)  # 手前の面


def glow(x, y, z, r_m, grad, op):
    """grad: "glowA"（ナトリウム灯の琥珀）/ "glowW"（前照灯の白）"""
    sx, sy = P(x, y, z)
    r = r_m * scale(z)
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%s)" opacity="%.2f"/>'
               % (sx, sy, r, grad, op))


def floor_pool(x, z, r_m, op, y=0.0):
    pts = [(x + r_m * math.cos(a), y + 0.001, z + r_m * math.sin(a))
           for a in [i * math.pi / 24 for i in range(48)]]
    poly(pts, "url(#pool)", 'opacity="%.2f"' % op)


def defs():
    return """<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="%(cy)d" gradientUnits="userSpaceOnUse">
    <stop stop-color="#08090C"/><stop offset="0.55" stop-color="#17171A"/>
    <stop offset="0.75" stop-color="#2A2624"/><stop offset="0.92" stop-color="#3A3430"/><stop offset="1" stop-color="#3E3935"/>
  </linearGradient>
  <linearGradient id="field" x1="0" y1="%(cy)d" x2="0" y2="780" gradientUnits="userSpaceOnUse">
    <stop stop-color="#3E3935"/><stop offset="0.25" stop-color="#5D5955"/><stop offset="1" stop-color="#8A8781"/>
  </linearGradient>
  <linearGradient id="plat" x1="0" y1="%(cy)d" x2="0" y2="780" gradientUnits="userSpaceOnUse">
    <stop stop-color="#47423E"/><stop offset="0.18" stop-color="#7C7770"/><stop offset="1" stop-color="#B7B2AA"/>
  </linearGradient>
  <radialGradient id="glowA"><stop stop-color="#FFE3B0" stop-opacity="1"/>
    <stop offset="0.1" stop-color="#F6BE6A" stop-opacity="0.6"/>
    <stop offset="0.4" stop-color="#E0A050" stop-opacity="0.16"/>
    <stop offset="1" stop-color="#E0A050" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowW"><stop stop-color="#FFF6DC" stop-opacity="1"/>
    <stop offset="0.15" stop-color="#FFE7B0" stop-opacity="0.5"/>
    <stop offset="1" stop-color="#FFE7B0" stop-opacity="0"/></radialGradient>
  <radialGradient id="snowpatch"><stop stop-color="#FFFFFF" stop-opacity="0.18"/>
    <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
  <radialGradient id="pool"><stop stop-color="#FFD9A0" stop-opacity="0.55"/>
    <stop offset="0.6" stop-color="#F2B866" stop-opacity="0.18"/>
    <stop offset="1" stop-color="#F2B866" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx="0.47" cy="0.5" r="0.75">
    <stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.6"/></radialGradient>
  <filter id="b1" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="1.2"/></filter>
  <filter id="b3" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b8" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="8"/></filter>
  <filter id="grain" x="0" y="0" width="100%%" height="100%%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.9 0"/>
  </filter>
</defs>""" % {"cy": CY}


def scene():
    X_EDGE = 1.0            # ホームの縁
    X_BACK = -7.0           # ホームの背面（柵）
    RAIL_Y = -0.92
    TRACK_X = 2.4
    GAUGE = 1.067

    out.append('<rect width="%d" height="%d" fill="url(#sky)"/>' % (W, H))
    # 雪雲が街灯りを受けてうっすら明るむ

    # 遠景の山・林（地平線のすぐ上、霧に溶ける）
    pts = []
    for i in range(0, 61):
        x = i * 20
        h = 18 + 14 * math.sin(i * 0.37) + 9 * math.sin(i * 1.3 + 1) + random.uniform(-3, 3)
        pts.append("%d,%.1f" % (x, CY - h))
    out.append('<polygon points="0,%d %s 1200,%d" fill="%s"/>' % (CY + 2, " ".join(pts), CY + 2, fog("#1C1B1C", 160)))
    pts = []
    for i in range(0, 41):
        x = i * 14
        h = 30 + 22 * abs(math.sin(i * 0.9)) + random.uniform(0, 12)
        pts.append("%d,%.1f" % (x, CY - h * (1 - x / 620)))
    out.append('<polygon points="0,%d %s 560,%d" fill="%s"/>' % (CY + 2, " ".join(pts), CY + 2, fog("#141414", 90)))

    # 雪原（線路の向こう側）
    out.append('<rect x="0" y="%d" width="%d" height="%d" fill="url(#field)"/>' % (CY, W, H - CY))

    # 電柱（右の雪原、x=13、40m 間隔）と電線
    poles = [(13.0, z) for z in range(14, 260, 40)]
    for i, (x, z) in enumerate(reversed(poles)):
        c = fog("#151413", z)
        line3((x, -1.05, z), (x, 8.0, z), c, max(0.6, 0.28 * scale(z)))
        line3((x - 0.8, 7.4, z), (x + 0.8, 7.4, z), c, max(0.5, 0.12 * scale(z)))
    for dx in (-0.7, 0.7):
        line3((13 + dx, 7.3, 14), (13 + dx, 7.3, 900), fog("#1A1918", 30), 0.8, 'opacity="0.7"')

    # 雪原の柵杭（x=6.5、3m 間隔）
    for z in range(4, 120, 3):
        c = fog("#24211F", z)
        line3((6.5, -1.05, z), (6.5, -0.15, z), c, max(0.5, 0.08 * scale(z)))
    line3((6.5, -0.3, 4), (6.5, -0.3, 400), fog("#2A2725", 20), 0.7, 'opacity="0.6"')

    # 道床（雪）とレール
    poly([(X_EDGE, -1.05, 1.5), (5.5, -1.05, 1.5), (5.5, -1.05, 2000), (X_EDGE, -1.05, 2000)], "#6F6B66")
    # 枕木の凹凸（雪の下でうっすら）
    for k in range(4, 140):
        z = k * 0.6
        if z < 6:
            continue
        a, b = P(TRACK_X - 1.1, -1.0, z), P(TRACK_X + 1.1, -1.0, z)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>'
                   % (a[0], a[1], b[0], b[1], fog("#4A4642", z), max(0.4, 0.09 * scale(z)), 0.3 * math.exp(-z / 40)))
    for rx in (TRACK_X - GAUGE / 2, TRACK_X + GAUGE / 2):
        # レールの頭はわずかに光る（ナトリウム灯の反射）
        for z0, z1 in [(2, 8), (8, 20), (20, 50), (50, 120), (120, 2000)]:
            line3((rx, RAIL_Y, z0), (rx, RAIL_Y, z1), fog("#2A2623", z0), max(0.6, 0.07 * scale(z0)))
            line3((rx, RAIL_Y + 0.02, z0), (rx, RAIL_Y + 0.02, z1), fog("#C9B48E", z0 * 1.5), max(0.4, 0.02 * scale(z0)), 'opacity="0.6"')

    # 架線柱（線路の向こう側 x=4.3、30m 間隔）と架線
    for z in reversed(range(12, 400, 30)):
        c = fog("#1B1A19", z)
        line3((4.3, -1.05, z), (4.3, 5.4, z), c, max(0.6, 0.22 * scale(z)))
        line3((4.3, 5.2, z), (TRACK_X - 0.2, 5.2, z), c, max(0.5, 0.08 * scale(z)))
        line3((TRACK_X, 5.2, z), (TRACK_X, 4.6, z), c, max(0.4, 0.03 * scale(z)))
        # 腕木に積もった雪
        line3((4.3, 5.25, z), (TRACK_X - 0.2, 5.25, z), fog("#D8D2C8", z), max(0.4, 0.04 * scale(z)), 'opacity="0.8"')
    line3((TRACK_X, 4.6, 6), (TRACK_X, 4.6, 3000), "#2A2826", 1.0, 'opacity="0.8"')
    line3((TRACK_X, 5.2, 6), (TRACK_X, 5.2, 3000), "#2A2826", 0.8, 'opacity="0.6"')

    # 遠くの前照灯（二つ）—線路上、消失点のすぐそば
    for dx in (-0.55, 0.55):
        glow(TRACK_X + dx, -0.2, 260, 9.0, "glowW", 0.6)
        sx, sy = P(TRACK_X + dx, -0.2, 260)
        out.append('<circle cx="%.1f" cy="%.1f" r="1.6" fill="#FFF6DC"/>' % (sx, sy))

    # ホーム面（積雪）
    poly([(X_BACK, 0, 0.6), (X_EDGE, 0, 0.6), (X_EDGE, 0, 150), (X_BACK, 0, 150)], "url(#plat)")
    # ホーム端の傾斜（奥の終端）
    poly([(X_BACK, 0, 150), (X_EDGE, 0, 150), (X_EDGE, -1.05, 162), (X_BACK, -1.05, 162)], fog("#77736D", 150))
    # 雪面のむら（吹きだまり）
    for _ in range(70):
        z = random.uniform(1.5, 60)
        x = random.uniform(X_BACK + 0.5, X_EDGE - 0.4)
        rx, rz = random.uniform(0.4, 1.4), random.uniform(0.8, 3.0)
        pts = [(x + rx * math.cos(a), 0.001, z + rz * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]
        poly(pts, "url(#snowpatch)", 'opacity="%.2f"' % (0.9 * math.exp(-z / 40)))
    # 縁石（白線）と点字ブロック（雪で半分埋まる）
    poly([(X_EDGE - 0.18, 0.002, 0.6), (X_EDGE, 0.002, 0.6), (X_EDGE, 0.002, 150), (X_EDGE - 0.18, 0.002, 150)], "#D9D4CB", 'opacity="0.85"')
    for z0 in [i * 0.6 for i in range(2, 230)]:
        if random.random() < 0.55:
            continue
        z1 = z0 + 0.6 * random.uniform(0.3, 1.0)
        op = 0.55 * math.exp(-z0 / 60)
        poly([(0.05, 0.003, z0), (0.35, 0.003, z0), (0.35, 0.003, z1), (0.05, 0.003, z1)], "#C9A43E", 'opacity="%.2f"' % op)
    # 縁の影（ホームの縁が落ちる線）
    line3((X_EDGE, 0, 0.6), (X_EDGE, 0, 150), "#2C2926", 1.2, 'opacity="0.7"')

    # 背面の柵（x = X_BACK、2m おき）
    for z in reversed([i * 2.0 for i in range(1, 75)]):
        c = fog("#1E1C1B", z)
        line3((X_BACK, 0, z), (X_BACK, 1.1, z), c, max(0.5, 0.06 * scale(z)))
    for y in (0.5, 1.05):
        line3((X_BACK, y, 1.0), (X_BACK, y, 150), "#26231F", 1.2)
        line3((X_BACK, y + 0.03, 1.0), (X_BACK, y + 0.03, 150), "#CFC9BF", 0.8, 'opacity="0.5"')

    # ---- ホーム上の物（遠い順に描く） ----
    lamps = [(-2.6, z) for z in (7.6, 23.6, 39.6, 55.6, 71.6, 87.6, 103.6, 119.6, 135.6)]
    items = []
    for x, z in lamps:
        items.append((z, "lamp", (x, z)))
    items.append((16.0, "office", None))
    items.append((5.4, "bench", None))
    items.append((30.0, "sign", None))
    items.sort(key=lambda t: -t[0])

    # 灯りの溜まり（床に落ちる光）は物より先に
    for x, z in lamps:
        floor_pool(-1.9, z, 3.4, 0.9 * math.exp(-z / 90))

    for z, kind, arg in items:
        if kind == "lamp":
            x, zz = arg
            c = fog("#151312", zz)
            line3((x, 0, zz), (x, 3.7, zz), c, max(0.6, 0.11 * scale(zz)))
            line3((x, 3.7, zz), (x + 0.65, 3.7, zz), c, max(0.5, 0.06 * scale(zz)))
            # 灯具
            box(x + 0.45, x + 0.85, 3.55, 3.68, zz - 0.15, zz + 0.15, c, c, c)
            line3((x + 0.45, 3.71, zz), (x + 0.85, 3.71, zz), fog("#E9E3D8", zz), max(0.4, 0.03 * scale(zz)))
            glow(x + 0.65, 3.5, zz, 3.6, "glowA", 0.85 * math.exp(-zz / 160))
            sx, sy = P(x + 0.65, 3.53, zz)
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#FFE9C2"/>'
                       % (sx, sy, 0.18 * scale(zz), 0.04 * scale(zz)))
        elif kind == "office":
            # 駅務室: x -6.6〜-3.8, z 16〜26, 高さ 3.0
            x0, x1, z0, z1 = -6.6, -3.8, 16.0, 26.0
            box(x0, x1, 0, 3.0, z0, z1, "#000", fog("#2B2724", 21), fog("#211E1C", 16))
            # 屋根のひさしと積雪
            box(x0 - 0.2, x1 + 0.45, 3.0, 3.12, z0 - 0.3, z1 + 0.3, "#000", fog("#1A1817", 21), fog("#1A1817", 16))
            poly([(x1 + 0.45, 3.12, z0 - 0.3), (x1 + 0.45, 3.24, z0 - 0.3), (x1 + 0.45, 3.24, z1 + 0.3), (x1 + 0.45, 3.12, z1 + 0.3)], fog("#E6E0D6", 20))
            poly([(x0 - 0.2, 3.12, z0 - 0.3), (x1 + 0.45, 3.12, z0 - 0.3), (x1 + 0.45, 3.24, z0 - 0.3), (x0 - 0.2, 3.24, z0 - 0.3)], fog("#E6E0D6", 16))
            # 窓（灯りがついている）と貼り紙
            wz0, wz1 = 18.2, 21.4
            poly([(x1 + 0.01, 1.0, wz0), (x1 + 0.01, 2.1, wz0), (x1 + 0.01, 2.1, wz1), (x1 + 0.01, 1.0, wz1)], "#E2A95A")
            poly([(x1 + 0.02, 1.0, wz0 + 1.55), (x1 + 0.02, 2.1, wz0 + 1.55), (x1 + 0.02, 2.1, wz0 + 1.65), (x1 + 0.02, 1.0, wz0 + 1.65)], "#3A2A1C")
            poly([(x1 + 0.02, 1.2, 18.9), (x1 + 0.02, 1.85, 18.9), (x1 + 0.02, 1.85, 19.6), (x1 + 0.02, 1.2, 19.6)], "#F4EEDF")
            for yy in (1.72, 1.62, 1.52, 1.42, 1.32):
                line3((x1 + 0.03, yy, 19.0), (x1 + 0.03, yy, 19.45 if yy > 1.35 else 19.2), "#4A5C86", 0.7, 'opacity="0.8"')
            glow(x1 + 0.4, 1.55, 19.8, 3.0, "glowA", 0.35)
            # 扉
            poly([(x1 + 0.01, 0, 23.2), (x1 + 0.01, 2.0, 23.2), (x1 + 0.01, 2.0, 24.2), (x1 + 0.01, 0, 24.2)], fog("#171514", 23))
            # 窓明かりが雪に落ちる
            poly([(x1, 0.002, wz0), (x1 + 1.6, 0.002, wz0 + 0.6), (x1 + 1.6, 0.002, wz1 + 1.2), (x1, 0.002, wz1)], "#F2B866", 'opacity="0.13"')
        elif kind == "sign":
            # 吊り下げ駅名標（線路と直角、こちらを向く）
            zz, xc = 30.0, -1.6
            c = fog("#1A1817", zz)
            line3((xc - 0.6, 2.4, zz), (xc - 0.6, 3.1, zz), c, max(0.5, 0.03 * scale(zz)))
            line3((xc + 0.6, 2.4, zz), (xc + 0.6, 3.1, zz), c, max(0.5, 0.03 * scale(zz)))
            line3((-2.6, 3.1, zz), (xc + 0.8, 3.1, zz), c, max(0.5, 0.06 * scale(zz)))
            poly([(xc - 0.8, 1.95, zz), (xc + 0.8, 1.95, zz), (xc + 0.8, 2.45, zz), (xc - 0.8, 2.45, zz)], fog("#E8E2D4", zz))
            poly([(xc - 0.8, 2.45, zz), (xc + 0.8, 2.45, zz), (xc + 0.8, 2.52, zz), (xc - 0.8, 2.52, zz)], fog("#F4F0E8", zz))
            sx, sy = P(xc, 2.14, zz)
            out.append('<text x="%.1f" y="%.1f" font-family="\'Hiragino Mincho ProN\',\'Yu Mincho\',\'Noto Serif JP\',serif" font-size="%.1f" text-anchor="middle" fill="%s">きさらぎ</text>'
                       % (sx, sy, 0.3 * scale(zz), fog("#2A2724", zz)))
        elif kind == "bench":
            bx0, bx1 = -2.05, -1.6     # 奥行き（x）
            bz0, bz1 = 5.4, 7.2        # 長さ（z、線路と平行）
            dark, side = "#1C1A19", "#2A2725"
            # 脚
            for lz in (bz1 - 0.12, bz0 + 0.12):
                for lx in (bx0 + 0.04, bx1 - 0.08):
                    box(lx, lx + 0.04, 0, 0.42, lz - 0.02, lz + 0.02, dark, dark, dark)
                box(bx0 + 0.04, bx1 - 0.04, 0.3, 0.34, lz - 0.02, lz + 0.02, dark, dark, dark)
            # ベンチの影（灯りは奥から来るので手前へ伸びる）
            poly([(bx0 - 0.05, 0.002, bz1), (bx1 + 0.05, 0.002, bz1), (bx1 + 0.12, 0.002, bz0 - 0.5), (bx0 - 0.05, 0.002, bz0 - 0.5)], "#2A2622", 'opacity="0.22" filter="url(#b3)"')
            # 背もたれ
            box(bx0 - 0.04, bx0 + 0.02, 0.42, 0.88, bz0, bz1, dark, side, dark)
            # 座面
            box(bx0, bx1, 0.40, 0.45, bz0, bz1, "#3A3632", side, dark)
            # 座面の雪（中央の一人分だけ無い）
            gap0, gap1 = 6.02, 6.58
            for z0, z1 in ((bz0, gap0), (gap1, bz1)):
                box(bx0 + 0.02, bx1 - 0.01, 0.45, 0.52, z0, z1, "#E9E4DB", "#C9C3B8", "#D8D2C8")
            # 背もたれの上の雪
            box(bx0 - 0.05, bx0 + 0.03, 0.88, 0.93, bz0, bz1, "#E9E4DB", "#CFC9BF", "#D8D2C8")
            # 雪をかぶった手袋（左端）
            gx, gy = P(-1.82, 0.535, bz0 + 0.18)
            s = scale(bz0 + 0.18)
            out.append('<path d="M%.1f %.1f q%.1f %.1f %.1f 0 q%.1f %.1f %.1f %.1f z" fill="#3B3F4A"/>'
                       % (gx - 0.09 * s, gy, 0.09 * s, -0.08 * s, 0.18 * s, 0.02 * s, 0.05 * s, -0.04 * s, 0.03 * s))
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#EEE9E0"/>'
                       % (gx - 0.01 * s, gy - 0.035 * s, 0.07 * s, 0.025 * s))

    # 降る雪（3D 空間に散らし、近いほど大きく・ぼける）
    flakes = []
    for _ in range(1600):
        z = random.uniform(1.2, 90) ** 1.0
        x = CAM[0] + random.uniform(-1, 1) * z * (W / 2 / F) * 1.2
        y = CAM[1] + random.uniform(-1, 1) * z * (H / 2 / F) * 1.2
        flakes.append((z, x, y))
    flakes.sort(key=lambda t: -t[0])
    small, mid, big = [], [], []
    for z, x, y in flakes:
        sx, sy = P(x, y, z)
        if not (-20 < sx < W + 20 and -20 < sy < H + 20):
            continue
        r = max(0.45, 0.014 * scale(z))
        op = min(1.0, 1.1 * math.exp(-z / 45))
        el = '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" opacity="%.2f"/>' % (sx, sy, r, r * 1.25, op)
        (big if z < 3 else mid if z < 9 else small).append(el)
    out.append('<g fill="#F2EEE6">%s</g>' % "".join(small))
    out.append('<g fill="#F2EEE6" filter="url(#b1)">%s</g>' % "".join(mid))
    out.append('<g fill="#F2EEE6" filter="url(#b3)" opacity="0.7">%s</g>' % "".join(big))

    # 仕上げ: 周辺減光とフィルム粒子
    out.append('<rect width="%d" height="%d" fill="url(#vig)"/>' % (W, H))
    out.append('<rect width="%d" height="%d" filter="url(#grain)" opacity="0.07" style="mix-blend-mode:overlay"/>' % (W, H))


if __name__ == "__main__":
    scene()
    print('<svg width="%d" height="%d" viewBox="0 0 %d %d" fill="none" xmlns="http://www.w3.org/2000/svg">' % (W, H, W, H))
    print("<!-- 2026-12-20 雪の3番ホーム。tools/hero_perspective.py で一点透視に沿って描画 -->")
    print(defs())
    print("\n".join(out))
    print("</svg>")
