"""大掃除の日の奥の部屋（2026-12-30）。札を外した戸の向こうに、支度の済んだ四畳半。

  python back_room.py out.png [hero|window]     （下見は KSR_DRAFT=1）
  hero=廊下から戸口ごしに見た部屋（姿見にだけ人が映る） / window=同じ部屋の窓を拭いたあと（1600×1000）
"""
import math
import random
import sys
import time

import bpy

from kisaragi3d import *
from PIL import ImageFont
import os

OUT, CAM = sys.argv[1], (sys.argv[2:] + ["hero"])[0]
BRUSH = os.environ.get("KSR_BRUSH", "/tmp/YujiSyuku-Regular.ttf")
if not os.path.exists(BRUSH):
    import urllib.request
    urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/yujisyuku/YujiSyuku-Regular.ttf", BRUSH)
T0 = time.time()
reset(1230)
night_sky()
moonlight(.36, rot=(50, 0, 28))

oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
oak_y = wood("oak_y", (.045, .021, .010), (.15, .075, .034), .36, "y", coat=.35)
oak_z = wood("oak_z", (.04, .019, .010), (.13, .065, .030), .5, "z", coat=.12)
door_w = wood("door_w", (.060, .030, .015), (.17, .092, .044), .5, "z", coat=.1)
fresh = wood("fresh", (.17, .098, .048), (.33, .205, .110), .55, "z")
pale = wood("pale", (.12, .066, .032), (.34, .20, .10), .55, "x", coat=.05)
frame = wood("frame", (.05, .028, .016), (.15, .085, .045), .5, "z", coat=.1)
plaster = mat("plaster", (.40, .36, .27), .92, vary=.45, vary_scale=1.3, bump=.5, bump_scale=24, color2=(.24, .20, .135))
clay = mat("clay", (.33, .27, .165), .95, vary=.4, vary_scale=1.7, bump=.6, bump_scale=70, color2=(.22, .17, .10))
tatami = mat("tatami", (.27, .25, .15), .72, vary=.35, vary_scale=2.4, bump=.5, bump_scale=150, stretch=(1, .06, 1), color2=(.33, .27, .155))
tatami_x = mat("tatami_x", (.27, .25, .15), .72, vary=.35, vary_scale=2.4, bump=.5, bump_scale=150, stretch=(.06, 1, 1), color2=(.33, .27, .155))
heri = mat("heri", (.018, .032, .026), .85)
iron = mat("iron", (.028, .028, .031), .5, .6, vary=.4, vary_scale=8, bump=.2, bump_scale=70)
tin = mat("tin", (.36, .37, .38), .38, 1, vary=.45, vary_scale=14, bump=.15, bump_scale=60)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
uni = mat("uni", (.020, .028, .058), .9, sheen=.15, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
skin = mat("skin", (.22, .14, .10), .7)
capm = mat("capm", (.014, .016, .026), .7, sheen=.2)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
quilt = mat("quilt", (.045, .075, .150), .9, sheen=.2, vary=.35, vary_scale=6, bump=.4, bump_scale=120)
linen = mat("linen", (.62, .59, .52), .9, vary=.15, vary_scale=6, bump=.25, bump_scale=140)
cloth = mat("cloth", (.36, .035, .045), .85, sheen=.2, vary=.25, vary_scale=16, bump=.3, bump_scale=200)

XL, XR, Y0, Y1, F, H = -1.365, 1.365, .13, 2.86, .10, 2.42       # 部屋（四畳半）
WX0, WX1, WZ0, WZ1 = -.62, .62, .98, 1.80                          # 窓

# ---- 布の計算（部屋より先に） ----
if CAM == "hero":
    fut = [box(-1.30, -.36, .72, 2.28, F, F + .13, None, .05), box(-1.22, -.44, 1.62, 2.20, F + .10, F + .17, None, .05)]
    for o in fut[:1]:
        o.hide_render = True
    fut[1].hide_render = True
    bpy.context.view_layer.update()
    drape(-.83, 1.18, F + .24, 1.12, 1.06, quilt, fut[:1], turn=2, frames=36, cells=60)

# ---- 部屋 ----
g = .028
for a, b, c, d in ((XL, .455, Y0, 1.04), (.455, XR, Y0, 1.95), (-.455, XR, 1.95, Y1), (XL, -.455, 1.04, Y1), (-.455, .455, 1.04, 1.95)):
    lng = (b - a) > (d - c)
    box(a + .002, b - .002, c + .002, d - .002, F - .05, F + random.uniform(-.001, .001), tatami_x if lng else tatami, .004, 2)
    if abs((b - a) - (d - c)) > .1:
        for u in ((a + .002, a + g), (b - g, b - .002)) if not lng else ():
            box(u[0], u[1], c + .003, d - .003, F - .01, F + .0022, heri)
        for u in ((c + .002, c + g), (d - g, d - .002)) if lng else ():
            box(a + .003, b - .003, u[0], u[1], F - .01, F + .0022, heri)
for a, b, c, d in ((XL - .1, WX0, 0, H), (WX1, XR + .1, 0, H), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, H)):
    box(a, b, Y1, Y1 + .13, c, d, clay)
box(XL - .1, XL, Y0, Y1 + .13, 0, H, clay)
box(XR, XR + .1, Y0, Y1 + .13, 0, H, clay)
box(XL - .1, XR + .1, Y0, Y1 + .13, H, H + .08, pale)
for x in (XL + .045, XR - .045):
    box(x - .045, x + .045, Y1 - .05, Y1, F, H, frame, .006)
box(XL, XR, Y1 - .035, Y1, 2.02, 2.10, oak, .005)                # 長押
box(XL, XR, Y1 - .02, Y1, F, F + .05, oak, .003)

# 窓: 四枚のガラス
t = .06
box(WX0 - t, WX1 + t, Y1 - .035, Y1 + .1, WZ1, WZ1 + t, oak, .006)
box(WX0 - t - .02, WX1 + t + .02, Y1 - .07, Y1 + .1, WZ0 - .04, WZ0, oak, .008)
for a, b in ((WX0 - t, WX0), (WX1, WX1 + t)):
    box(a, b, Y1 - .034, Y1 + .1, WZ0, WZ1, frame, .006)
yw = Y1 + .04
clear = window_glass("clear", reflect=.35, frost=.14)
fog = bpy.data.materials.new("fog")
fog.use_nodes = True
n, l = fog.node_tree.nodes, fog.node_tree.links
tr, tl, mx = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfTranslucent"), n.new("ShaderNodeMixShader")
tl.inputs[0].default_value = (.34, .50, .88, 1)
tr.inputs[0].default_value = (.62, .78, 1, 1)
mx.inputs[0].default_value = .88
l.new(tr.outputs[0], mx.inputs[1])
l.new(tl.outputs[0], mx.inputs[2])
l.new(mx.outputs[0], n["Material Output"].inputs[0])
zm = (WZ0 + WZ1) / 2
for a, b in ((WX0, 0), (0, WX1)):
    for u, v in ((a, a + .035), (b - .035, b)):
        box(u, v, yw - .016, yw + .016, WZ0, WZ1, frame, .004)
    for u, v in ((WZ0, WZ0 + .045), (WZ1 - .035, WZ1)):
        box(a, b, yw - .015, yw + .015, u, v, oak, .004)
    box(a + .03, b - .03, yw - .010, yw + .010, zm - .010, zm + .010, oak, .003)
    pane([(a, yw, WZ0), (b, yw, WZ0), (b, yw, WZ1), (a, yw, WZ1)], fog if CAM == "hero" else clear)
box(-.02, .02, yw - .028, yw - .016, zm - .05, zm + .05, brass, .004)
box(WX0 - .1, WX1 + .1, Y1 + .10, Y1 + .19, WZ0 - .07, WZ0 + .012, snow_m, .02, 4)

# 裸電球に近い、琺瑯の笠の灯
LX, LY, LZ = (.10, 1.42, 1.98)
if CAM == "hero":
    tube([(LX, LY, H), (LX, LY, LZ + .1)], .004, iron)
    lathe([(.02, .10), (.035, .085), (.09, .05), (.17, 0), (.173, 0), (.095, .056), (.035, .095), (.02, .105)], (LX, LY, LZ), enamel)
    ball((LX, LY, LZ + .008), .032, emit("roombulb", (1, .66, .36), 20), seg=16)
    point((LX, LY, LZ - .04), 44, (1, .66, .38), .05)

    # 布団の敷布と枕
    box(-1.31, -.35, .70, 2.32, F, F + .07, linen, .03, 4)
    ball((-.83, 2.05, F + .115), .1, linen, (2.0, 1.15, .62))
    box(-1.12, -.54, 1.945, 2.155, F + .06, F + .12, linen, .045, 5)

    # ちゃぶ台と、お弁当の風呂敷・湯呑
    TX, TY, TZ = .74, 1.52, F + .31
    lathe([(0, TZ - .025), (.33, TZ - .025), (.34, TZ - .012), (.335, TZ), (0, TZ)], (TX, TY, 0), oak)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        tube([(TX + .24 * math.cos(a), TY + .24 * math.sin(a), TZ - .02), (TX + .27 * math.cos(a), TY + .27 * math.sin(a), F)], .016, oak_z)
    parts = [box(TX - .16, TX + .02, TY - .09, TY + .09, TZ, TZ + .085, cloth, .03, 4), ball((TX - .07, TY, TZ + .095), .028, cloth)]
    for k in (.15, 3.0):
        parts.append(tube([(TX - .07, TY, TZ + .095), (TX - .07 + .06 * math.cos(k), TY + .05 * math.sin(k), TZ + .118), (TX - .07 + .10 * math.cos(k), TY + .09 * math.sin(k), TZ + .092)], .015, cloth))
    fuse(parts, cloth, .005, 5)
    lathe([(0, 0), (.030, 0), (.034, .02), (.035, .075), (.032, .075), (.030, .055), (0, .055)], (TX + .13, TY - .06, TZ), mat("cup", (.10, .16, .20), .25, coat=.5, vary=.4, vary_scale=14))
    zab = box(.52, 1.0, .78, 1.22, F, F + .06, quilt, .028, 5, rot=(0, 0, 4))     # 座布団

    # 壁に掛けた制服と制帽（誰も着ていない）
    ux, uy, uz = 1.0, Y1 - .11, 1.63
    vs, rows = [], ((.09, .10), (.155, .055), (.185, 0), (.178, -.10), (.166, -.24), (.162, -.36), (.176, -.52), (.196, -.70), (.21, -.86))
    for hw, z in rows:                                           # 肩から裾までひと続きの身頃
        vs += [(ux + hw * math.cos(a), uy + (.055 + .012 * math.sin(3 * a)) * math.sin(a), uz + z) for a in [2 * math.pi * k / 40 for k in range(40)]]
    fs = [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(len(rows) - 1) for i in range(40)]
    p = [mesh(vs, fs + [tuple(range(39, -1, -1)), tuple(range(320, 360))], uni)]
    for s in (-1, 1):
        p.append(tube([(ux, uy, uz + .075), (ux + s * .10, uy, uz + .05), (ux + s * .185, uy, uz)], .042, uni))
        p.append(tube([(ux + s * .185, uy, uz), (ux + s * .225, uy - .01, uz - .28), (ux + s * .218, uy - .025, uz - .56)], .046, uni))
    p.append(tube([(ux - .05, uy - .01, uz + .09), (ux, uy - .035, uz + .075), (ux + .05, uy - .01, uz + .09)], .022, uni))
    b = fuse(p, uni, .008, 7)
    tx = bpy.data.textures.new("fold2", "CLOUDS")
    tx.noise_scale = .10
    dp = b.modifiers.new("d", "DISPLACE")
    dp.texture, dp.strength, dp.mid_level = tx, .022, .5
    for k in range(5):
        ball((ux + .012, uy - .074, uz - .06 - k * .125), .011, brass, (1, .5, 1), 14)
    tube([(ux, uy, uz + .10), (ux, uy, uz + .17), (ux + .02, uy + .01, uz + .195), (ux, uy + .05, uz + .20)], .004, iron)
    cap(ux - .02, Y1 - .15, 2.115, capm, brass, turn=10, tilt=6)
    box(ux - .2, ux + .2, Y1 - .26, Y1 - .035, 2.10, 2.115, oak, .003)

    # 姿見: 廊下の、写真を撮っている側が映る
    mx_, my, turn = -1.02, 2.52, float(os.environ.get("KSR_MIRROR", 8.6))
    silver = mat("silver", (.86, .87, .85), .012, 1)
    root = bpy.data.objects.new("mirror", None)
    bpy.context.collection.objects.link(root)
    ob = [box(-.21, .21, -.004, .0, .30, 1.62, silver)]
    for a, b in ((-.245, -.21), (.21, .245)):
        ob.append(box(a, b, -.016, .016, .05, 1.66, frame, .006))
    ob += [box(-.245, .245, -.016, .016, 1.62, 1.66, oak, .006), box(-.245, .245, -.016, .016, .265, .30, oak, .006), box(-.21, .21, 0, .012, .30, 1.62, oak)]
    for s in (-1, 1):
        ob.append(box(s * .23 - .02, s * .23 + .02, -.17, .17, 0, .045, oak_y, .008))
    for o in ob:
        o.parent = root
    root.location, root.rotation_euler = (mx_, my, F), (0, 0, math.radians(turn))

    # ---- 廊下 ----
    CL, CR, CB, CH = -2.5, 2.4, -4.6, 2.62
    DX0, DX1, DZ1 = -.88, .88, 2.02
    for i in range(int((CR - CL) / .13) + 1):
        x = CL + i * .13
        box(x + .001, x + .129, CB, 0, -.03, random.uniform(-.001, .001), oak_y, .0025, 2)
    for a, b, c, d in ((CL - .1, DX0, 0, CH), (DX1, CR + .1, 0, CH), (DX0, DX1, DZ1, CH)):
        box(a, b, 0, .13, c, d, plaster)
    box(CL - .13, CL, CB, .13, 0, CH, plaster)
    box(CR, CR + .13, CB, .13, 0, CH, plaster)
    box(CL, CR, CB - .1, CB, 0, CH, plaster)
    box(CL, CR, CB, .13, CH, CH + .05, oak_y)
    k = CL
    while k < CR - .01:
        a, b = k + .001, min(k + .112, CR) - .001
        if b < DX0 - .07 or a > DX1 + .07:
            box(a, b, -.018, 0, .10, .84, oak_z, .003, 2)
        k += .112
    for a, b in ((CL, DX0 - .08), (DX1 + .08, CR)):
        box(a, b, -.024, 0, 0, .10, oak, .004)
        box(a, b, -.030, 0, .84, .875, oak, .006)
    for a, b in ((DX0 - .09, DX0), (DX1, DX1 + .09)):
        box(a, b, -.034, .14, 0, DZ1, frame, .007)
    box(-1.98, DX1 + .13, -.095, .14, DZ1, DZ1 + .10, oak, .008)
    box(DX0, DX1, -.02, .135, 0, F, oak, .008)                    # 上がり框
    # 開けた引き戸（左の壁の前）。札のあった所だけ、板が新しい
    d0, d1, yd = -1.92, -.93, -.075
    k = d0 + .07
    while k < d1 - .07:
        box(k + .0008, min(k + .1405, d1 - .07) - .0008, yd + .012, yd + .028, .1, DZ1 - .05, door_w, .002, 2)
        k += .1415
    for a, b in ((d0, d0 + .075), (d1 - .075, d1)):
        box(a, b, yd, yd + .038, .012, DZ1 - .004, frame, .005)
    for a, b in ((.012, .13), (.92, 1.00), (DZ1 - .09, DZ1 - .004)):
        box(d0, d1, yd + .001, yd + .037, a, b, oak, .005)
    zc, cx = 1.50, (d0 + d1) / 2
    for q in range(4):
        box(cx - .115 + q * .0575, cx - .0585 + q * .0575, yd + .0105, yd + .02, zc - .25, zc + .25, fresh)
    for z in (zc - .225, zc + .225):
        ball((cx, yd + .010, z), .005, iron, (1, .5, 1), 10)
    box(d1 - .052, d1 - .022, yd - .006, yd + .004, .98, 1.13, brass, .003)

    # 外した札（裏返して、右の壁に立てかけてある）・踏み台・バケツ・雑巾
    def fuda(d, im):
        w, h = im.size
        for i, ch in enumerate("お客さま"):
            d.text((w / 2, h * (.155 + .23 * i)), ch, font=ImageFont.truetype(BRUSH, 178), fill=(28, 22, 20), anchor="mm")
    sl = stepladder(1.40, -.52, pale, iron, h=.62, w=.46, turn=-10)
    lean = bpy.data.objects.new("lean", None)
    bpy.context.collection.objects.link(lean)
    a = sheet(-.112, .112, .005, .495, -.0135, paper_art(230, 500, None, (214, 184, 134), .2, 3), "fudaback", 0, 0)
    a.hide_render = True
    im = paper_art(456, 1000, fuda, (205, 172, 118), .38, 4)
    for o in (box(-.115, .115, -.012, .012, 0, .50, fresh, .005), sheet(-.112, .112, .004, .496, -.0128, im, "fuda", 0, 0, step=.05)):
        o.parent = lean
    lean.location, lean.rotation_euler = (1.42, -.235, .647), (math.radians(-19), 0, math.radians(-8))
    lathe([(0, 0), (.105, 0), (.135, .21), (.141, .214), (.137, .219), (.129, .21), (.10, .012), (0, .012)], (.86, -.62, 0), tin)
    lathe([(0, .16), (.121, .16)], (.86, -.62, 0), water("pail", mirror=.5))
    tube([(.86 + .137 * math.cos(q), -.62 - .05 * math.sin(q), .205 + .13 * math.sin(q)) for q in [math.pi * k / 16 for k in range(17)]], .003, iron)

    # 写真を撮っている側に立つ人（姿見にだけ映る）
    officer(-.62, -3.55, 0, uni, skin, capm, brass, sit=False, facing=1, turn=-3)
    point((-.75, -2.6, 2.40), 46, (1, .64, .36), .10)            # 廊下の灯（画面の外）

# ---- 窓の外: 雪の 3番ホームと、一両だけの臨時列車 ----
G = -.12
prints = []
for i in range(12):
    k = i / 11
    prints.append((.62 + 1.15 * k ** 1.5 + (.10 if i % 2 else -.10), Y1 + 2.75 + k * 4.3, 180 - 12 * k))
prints += [(.52, Y1 + 2.42, 180), (.73, Y1 + 2.40, 184)]          # 窓の前で、両足をそろえている
box(-22, 22, Y1 + .14, 10.2, -1.1, G - .02, snow_m)
snow_field(-6.5, 7, Y1 + .2, 10.2, G, snow_m, step=.025, prints=prints, depth=.13)
TYY = 10.35
train_side(TYY, -2.0, 4.9, 1.25, plate="臨 時", people=False)
green, cream = bpy.data.materials["ts_green"], bpy.data.materials["ts_cream"]
for x in (-3.0, 5.9):                                             # 一両だけなので、前後は妻板で終わる
    s = -1 if x < 0 else 1
    box(min(x, x + s * .06), max(x, x + s * .06), TYY, TYY + 2.75, -.12, .98, green, .02)
    box(min(x, x + s * .06), max(x, x + s * .06), TYY, TYY + 2.75, .98, 2.45, cream, .02)
    lathe([(0, .10), (.10, .10), (.12, 0), (.105, 0)], (x + s * .08, TYY + .5, 1.35), iron, rot=(0, 90 * s, 0))
point((-3.6, TYY + .5, 1.35), 90, (1, .74, .44), .06)             # 前照灯が雪を照らす
box(-60, 60, 13.4, 160, -1.6, -1.15, snow_m)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
x, y = -4.35, 8.8
box(x - .07, x + .07, y - .07, y + .07, -.1, 3.3, post, .012)
tube([(x, y, 2.95), (x + .4, y, 3.15), (x + .8, y, 3.12)], .02, iron)
lathe([(.05, .10), (.23, 0), (.235, 0), (.05, .11)], (x + .8, y, 3.0), iron)
ball((x + .8, y, 3.0), .062, emit("lamp", (1, .66, .34), 30), seg=16)
point((x + .8, y, 2.88), 240, (1, .56, .24), .05)
stars(500, emit("star", (.8, .88, 1), 2.4), az=(-40, 40), el=(4, 40))
hills(300, mat("hill", (.010, .014, .024), 1), 26)
if CAM == "window":
    snowfall(260, (-5, 5, 5.5, 12, 0, 5), emit("flake", (.80, .76, .76), .5), (.006, .012), .3)
    point((-1.1, .9, 2.25), 16, (1, .66, .38), .08)
    max((o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT"), key=lambda o: -o.location.y).visible_glossy = False   # ガラスに灯を映さない

print("組み立て %d秒" % (time.time() - T0), flush=True)
if CAM == "hero":
    camera((.20, -2.92, 1.45), (.10, 0, 1.06), lens=28, fstop=7, focus=(0, 1.0, 1.1))
    render(OUT, samples=150, exposure=1.15)
else:
    camera((.10, Y1 - 1.20, 1.47), (.0, Y1, 1.385), lens=33, fstop=9, focus=(0, Y1 + 3.5, 1.4))
    render(OUT, h=1000, samples=130, exposure=1.0)
