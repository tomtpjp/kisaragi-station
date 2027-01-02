"""駅務室で行った手荷物の透視（2027-01-03）。同じ七つの荷物を、ふつうの写真と透視写真の二枚に撮る。

  KSR_FONT=/tmp/ShipporiMincho-Medium.ttf python luggage_row.py out.png photo|xray     （2000×560。下見は KSR_DRAFT=1）
透視は、荷物の材質を xray() に差し替え、中身（ふだんは作らない）を足して、灯りなしで撮る。カメラは同じなので二枚がぴたりと重なる。
"""
import math
import random
import sys

import bpy

import kisaragi3d as k3
from kisaragi3d import *

MODE = sys.argv[2] if len(sys.argv) > 2 else "photo"
X = MODE == "xray"
reset(1033)
world((.0006, .0012, .0035) if X else (.010, .016, .034), 1)
M = luggage_mats()
P = .70
XS = [(i - 3) * P for i in range(7)]

made = [
    group(trunk, M["brown"], M["edge"], M["brass"], .60, .42, .19), group(furoshiki, M["purple"], .40, .29), group(boston, M["navy"], M["tan"], M["brass"], .56, .31, .27),
    group(paper_bag, M["white"], M["string"], M["print"], "寿", .36, .42, .15), group(kori, M["wicker"], M["edge"], M["rope"], .54, .32, .34),
    group(carton, M["card"], M["tape"], M["string"], M["print"], "みかん", .46, .31, .30), group(rucksack, M["olive"], M["tan"], M["brass"], .38, .48, .22)]
turn = [7, -12, 9, -8, 6, -7, 8]
for g, x, t in zip(made, XS, turn):
    place(g, x, 0, 0, t)

NUM = "一二三四五六七"
TAG = [(-.02, -.135, .33, -.01, 0, .44), (.0, -.215, .28, 0, -.03, .33), (-.02, -.175, .30, -.02, -.10, .36), (.10, -.10, .37, .065, -.06, .43), (.02, -.20, .27, .0, -.16, .34), (.12, -.172, .27, .16, -.155, .31), (.0, -.175, .375, .0, -.10, .46)]
tags = set(bpy.data.objects)
for (dx, dy, z, tx, ty, tz), x, n in zip(TAG, XS, NUM):
    luggage_tag(x + dx, dy, z, M["tag"], M["ink"], M["string"], n, top=(x + tx, ty, tz), w=.056, h=.105)
tags = set(bpy.data.objects) - tags

if not X:
    ox = wood("ox", (.045, .022, .011), (.19, .10, .05), .42, "x", coat=.2)
    back = wood("back", (.030, .020, .012), (.115, .072, .038), .65, "z")
    plaster = mat("plaster", (.30, .29, .24), .9, vary=.35, vary_scale=3, bump=.25, bump_scale=18)
    for a, b in ((-.30, -.155), (-.15, -.005), (0, .145), (.15, .30)):
        box(-4, 4, a, b, -.045, 0, ox, .006)
    box(-4, 4, -.305, -.285, -.14, -.02, ox, .004)
    box(-4, 4, .62, .66, .52, 3, plaster)
    for i in range(46):
        a = -4 + i * .175
        box(a + .001, a + .174, .605, .625, -.6, .50, back, .003)
    box(-4, 4, .58, .625, .50, .545, ox, .006)
    sh, iron = mat("sh", (.03, .085, .065), .28, coat=.6, vary=.2), mat("iron", (.03, .03, .032), .5, .6)
    for i, x in enumerate((-1.75, 0, 1.75)):
        ar = bpy.data.lights.new("k", "AREA")
        ar.energy, ar.color, ar.shape, ar.size = 17, (1, .66, .36), "DISK", .22
        o = bpy.data.objects.new("k", ar)
        bpy.context.collection.objects.link(o)
        o.location = (x + .25, -.55, 1.45)
        o.rotation_euler = (Vector((x, .05, .1)) - o.location).to_track_quat("-Z", "Y").to_euler()
    ar = bpy.data.lights.new("w", "AREA")                          # 左の窓からの雪あかり
    ar.energy, ar.color, ar.size = 42, (.42, .60, 1), 1.2
    o = bpy.data.objects.new("w", ar)
    bpy.context.collection.objects.link(o)
    o.location = (-3.6, -2.2, 1.6)
    o.rotation_euler = (Vector((0, 0, .2)) - o.location).to_track_quat("-Z", "Y").to_euler()
else:
    C = (.16, .34, .62)
    shell, hard = xray("shell", C, .34, .030, 1.5), xray("hard", (.45, .62, .85), .9, .22)
    thin = xray("thin", C, .16, .012, 1.4)
    body = xray("body", (.42, .62, .92), .42, .045, 1.3)             # 中身
    warm = xray("warm", (1.0, .50, .14), .9, .30, 1.2)
    hot = xray("hot", (1.0, .42, .09), .9, 1.25, 1.2)
    bold = xray("bold", (.66, .82, 1.0), .7, .34)
    metal = {M["brass"].name}
    soft_ = {M[k].name for k in ("card", "white", "wicker", "tape")}
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "FONT") and o.data.materials:
            nm = o.data.materials[0].name
            new = hard if nm in metal else bold if nm == M["ink"].name else thin if nm in soft_ or o in tags else shell
            o.data = o.data.copy()
            o.data.materials[0] = new
    box(-4, 4, -.30, .30, -.045, 0, thin)
    sys.setrecursionlimit(10000)

    def put(i, fn, x=0, y=0, z=0, t=0, k=1.0, lean=0):
        return place(group(fn), XS[i] + x, y, z, t, k, lean)

    # 一: 同じ鞄が、中に、また中に
    for j, k in enumerate((.74, .53, .36, .22)):
        g = group(trunk, body, body, warm if j == 3 else body, .60, .42, .19)
        place(g, XS[0], 0, .21 - .21 * k, 7, k)
    # 二: 柱時計。二時四十分
    def clock():
        lathe([(0, 0), (.118, 0), (.126, .012), (.118, .05), (0, .05)], (0, .03, .15), body, 72, rot=(90, 0, 0))
        for h in range(12):
            a = math.radians(h * 30)
            box(.098 * math.sin(a) - .003, .098 * math.sin(a) + .003, -.036, -.030, .15 + .098 * math.cos(a) - .009, .15 + .098 * math.cos(a) + .009, bold, rot=(0, math.degrees(a), 0))
        for a, l, w in ((80, .058, .0055), (240, .090, .004)):
            a = math.radians(a)
            tube([(0, -.04, .15), (l * math.sin(a), -.04, .15 + l * math.cos(a))], w, hot, 2)
        ball((0, -.04, .15), .009, hot)
        for j in range(2):
            lathe([(.030 + .02 * j, 0), (.034 + .02 * j, .004), (.030 + .02 * j, .008)], (0, .02, .15), body, 48, rot=(90, 0, 0))
    put(1, clock, t=-4)
    # 三: たたんだ制服と制帽
    def uniform():
        box(-.20, .20, -.085, .085, .020, .060, body, .018, 4)
        box(-.19, .19, -.080, .080, .062, .105, body, .018, 4)
        mesh([(-.075, -.05, .112), (0, .05, .112), (-.02, .06, .112), (-.11, -.03, .112)], [(0, 1, 2, 3)], bold)
        mesh([(.075, -.05, .112), (0, .05, .112), (.02, .06, .112), (.11, -.03, .112)], [(0, 1, 2, 3)], bold)
        for j in range(5):
            ball((-.10 + j * .05, -.088, .083), .0085, warm, (1, .6, 1), 16)
    put(2, uniform, t=5)
    cp = cap(0, 0, 0, body, warm)
    for o in cp.children:
        nm = o.data.materials[0].name
        if nm.startswith(("capband", "peak")):
            o.data.materials[0] = bold
    place(cp, XS[2], .0, .118, 14, .92)
    # 四: 家。窓に灯
    def house():
        box(-.105, .105, -.045, .045, .0, .13, body)
        mesh([(-.135, -.062, .125), (.135, -.062, .125), (.135, 0, .215), (-.135, 0, .215), (.135, .062, .125), (-.135, .062, .125)], [(0, 1, 2, 3), (3, 2, 4, 5)], body, solid=.006)
        for x in (-.062, .012):
            for a, b in ((0, .022), (.025, .047)):
                box(x + a, x + b, -.049, -.046, .052, .092, hot)
        box(.072, .096, -.049, -.046, .004, .075, bold)
        box(.05, .075, .0, .03, .17, .245, body)
    put(3, house, z=.012, t=-10, k=1.1)
    # 五: 靴が一足（つま先は外を向く）
    def shoe(s):
        vs, n, k = [], 28, 30
        for j in range(k + 1):
            t = j / k                                              # 0=かかと 1=つま先
            L = -.135 + .27 * t
            w = .034 + .012 * math.sin(t * 3.1) + .006 * (t > .5) * math.sin((t - .5) * 6.2)
            w *= min(1, ((1 - t) / .10 + .02)) ** .5 * min(1, (t / .08 + .05)) ** .5
            h = .105 - .055 * max(0, min(1, (t - .30) / .32)) - .020 * max(0, (t - .7) / .3)
            for i in range(n):
                a = 2 * math.pi * i / n
                c, d = math.cos(a), math.sin(a)
                vs.append((w * math.copysign(abs(c) ** .7, c), -L, .012 + h / 2 + h / 2 * math.copysign(abs(d) ** .6, d)))
        mesh(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], body, True)
        mesh([(x * 1.06, y * 1.03, z) for z in (0, .012) for x, y in [(.045 * math.sin(a) * (1 - .18 * math.cos(a)), .137 * math.cos(a)) for a in [2 * math.pi * q / 40 for q in range(40)]]],
             [tuple(range(40)), tuple(range(40, 80))] + [(q, (q + 1) % 40, 40 + (q + 1) % 40, 40 + q) for q in range(40)], bold)
        for j in range(4):
            box(-.016, .016, -.030 - j * .017, -.026 - j * .017, .094 - j * .010, .097 - j * .010, warm)
    for s in (-1, 1):
        put(4, lambda: shoe(s), x=s * .062, y=-.01, z=.03, t=s * 7 + 24, k=1.12)
    # 六: 蜜柑が二十二個。一つだけ、灯っている
    c = 0
    for lay, (nx, ny) in enumerate(((5, 2), (4, 2), (4, 1))):
        for ix in range(nx):
            for iy in range(ny):
                lit = lay == 1 and ix == 2 and iy == 0
                p = (XS[5] + (ix - (nx - 1) / 2) * .083 + random.uniform(-.004, .004), (iy - (ny - 1) / 2) * .088, .048 + lay * .070)
                ball(p, .0405, hot if lit else body, (1, 1, .86), 40)
                ball((p[0] + .004, p[1], p[2] + .034), .005, bold, (1, 1, .5), 10)
                c += 1
    assert c == 22, c
    # 七: 板が一枚。光っていて、この頁が開いている
    def phone():
        box(-.047, .047, -.006, .006, 0, .196, body, .008)
        box(-.0425, .0425, -.0085, -.007, .008, .188, xray("scr", (.10, .20, .45), .1, .25))
        text("きさらぎ駅", (0, -.0095, .163), .0135, hot, depth=.0002)
        box(-.036, .036, -.0095, -.009, .098, .146, xray("pic", (1, .38, .07), .1, .8))
        for j, w in enumerate((.072, .060, .068, .045, .066, .052)):
            box(-.036, -.036 + w, -.0095, -.009, .084 - j * .0125, .0875 - j * .0125, hot)
    put(6, phone, x=.0, y=-.02, z=.085, t=6, k=1.28, lean=-4)
    bpy.context.scene.cycles.transparent_max_bounces = 128

camera((0, -6.2, .74), (0, 0, .255), lens=43.5, fstop=16, focus=(0, -.1, .2))
if X:                                                              # render() の中で既定に戻る値を、撮る直前に上書きする
    def deep(*_):
        bpy.context.scene.cycles.transparent_max_bounces = 128
    bpy.app.handlers.render_pre.append(deep)
render(sys.argv[1], 2000, 560, samples=64 if X else 128, exposure=.3 if X else .55)
