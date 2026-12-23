"""午前2時40分の駅務室（2026-12-24）。椅子には毛布だけ、窓の外のホームに制帽の人影。

  python duty_room.py out.png [場面] [カメラ]     （下見は KSR_DRAFT=1）
  場面: 0239=机に向かう係員 / 0240=椅子は空 / 0437=戻っている   カメラ: hero / fixed（定点写真）
"""
import math
import random
import sys
import time

import bpy

from kisaragi3d import *

OUT, SCENE, CAM = sys.argv[1], (sys.argv[2:] + ["0240"])[0], (sys.argv[3:] + ["hero"])[0]
T0 = time.time()
reset(1224)
world((0.007, 0.014, 0.036), 1)
moonlight(.30, rot=(48, 0, 35))

oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
oak_y = wood("oak_y", (.035, .017, .009), (.12, .062, .030), .5, "y", coat=.12)
oak_z = wood("oak_z", (.04, .019, .010), (.13, .065, .030), .5, "z", coat=.12)
frame = wood("frame", (.05, .028, .016), (.15, .085, .045), .5, "z", coat=.1)
plaster = mat("plaster", (.46, .41, .31), .92, vary=.32, vary_scale=1.6, bump=.35, bump_scale=30, color2=(.30, .25, .18))
iron = mat("iron", (.028, .028, .031), .52, .6, vary=.4, vary_scale=8, bump=.2, bump_scale=70)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .16, coat=.6)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
paper = mat("paper", (.70, .64, .50), .85, vary=.16, vary_scale=8)
ink = mat("ink", (.02, .025, .05), .7)
red = mat("red", (.35, .03, .02), .7)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
uni = mat("uni", (.012, .016, .030), .9, sheen=.08, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
skin = mat("skin", (.30, .19, .13), .62)
capm = mat("capm", (.012, .014, .022), .7, sheen=.2)
wool = mat("wool", (.20, .055, .034), .95, sheen=.15, vary=.35, vary_scale=5, bump=.6, bump_scale=190)

# ---- 椅子・毛布・係員（布の計算が軽いうちに、部屋より先に作る） ----
CX, CY = -.12, -1.16
ch = chair(CX, CY, oak_z)
# 布は桟のすき間に食い込みやすいので、背と座を板に見立てた当たり判定の上に落とす
solid = [box(CX - .20, CX + .20, CY - .30, CY - .19, .46, .925, None, .03, rot=(8, 0, 0)), box(CX - .215, CX + .215, CY - .21, CY + .21, .39, .445, None, .015)]
for o in solid:
    o.hide_render = True
bpy.context.view_layer.update()
if SCENE == "0240":
    drape(CX + .05, CY - .16, .965, .92, 1.15, wool, solid, turn=-12)
else:
    parts, body = officer(CX, CY - .02, .44, uni, skin, capm, brass, lean=.10 if SCENE == "0239" else .16, bow=.03 if SCENE == "0239" else .10)
    if SCENE == "0437":
        bpy.context.view_layer.update()
        drape(CX, CY - .17, .985, 1.05, 1.0, wool, [body] + solid, frames=50)
if SCENE == "0437":                                              # 溶けかけた雪の足あと（戸口から椅子まで）
    wet = mat("wet", (.012, .009, .007), .06, coat=1)
    slush = mat("slush", (.62, .68, .76), .5, bump=.8, bump_scale=60)
    for i in range(7):
        y = -1.62 - i * .37
        x = CX + .62 + .07 * i + (.09 if i % 2 else -.09)
        for dy, ry, rx in ((.05, .085, .048), (-.085, .04, .036)):
            lathe([(0, .0022), (1, .0022)], (x, y + dy, .0), wet).scale = (rx, ry, 1)
        for _ in range(9):
            ball((x + random.gauss(0, .035), y + random.gauss(0, .07), .004), random.uniform(.005, .013), slush, (1, 1, .5), 8)

# ---- 部屋 ----
XL, XR, YB, H = -2.25, 2.35, -4.9, 2.72
WX0, WX1, WZ0, WZ1 = -.95, 1.25, .98, 2.10
for i in range(33):                                              # 床板
    x = XL + i * .14
    c = random.uniform(-3.6, -1.0)
    for a, b in ((YB, c), (c + .003, 0)):
        box(x + .0015, x + .1385, a, b, -.03, random.uniform(-.001, .001), oak_y, .0025, 2)
box(XL, XR, YB, 0, -.06, -.031, iron)


def wall_y(x0, x1, z0, z1, m):
    box(x0, x1, .0, .13, z0, z1, m)


wall_y(XL - .1, WX0, 0, H, plaster)
wall_y(WX1, XR + .1, 0, H, plaster)
wall_y(WX0, WX1, 0, WZ0, plaster)
wall_y(WX0, WX1, WZ1, H, plaster)
box(XL - .13, XL, YB, .13, 0, H, plaster)
box(XR, XR + .13, YB, .13, 0, H, plaster)
box(XL, XR, YB - .1, YB, 0, H, plaster)
box(XL, XR, YB, .13, H, H + .1, plaster)
for y in (-1.1, -2.4, -3.7):
    box(XL, XR, y - .06, y + .06, H - .13, H, frame, .008)
k = XL
while k < XR - .01:                                              # 腰板
    box(k + .001, min(k + .112, XR) - .001, -.018, 0, .10, .94, oak_z, .003, 2)
    k += .112
k = YB
while k < 0:
    for x0, x1 in ((XL, XL + .018), (XR - .018, XR)):
        box(x0, x1, k + .001, min(k + .112, 0) - .001, .10, .94, oak_z, .003, 2)
    k += .112
box(XL, XR, -.026, 0, 0, .10, oak, .004)
box(XL, XR, -.036, 0, .94, .975, oak, .006)
for x0, x1 in ((XL, XL + .036), (XR - .036, XR)):
    box(x0, x1, YB, 0, .94, .975, oak_y, .006)
    box(x0, x1, YB, 0, 0, .10, oak_y, .004)

# 窓（2枚引き違い、各2x3）
glass = window_glass(reflect=.55, frost=.42)
t = .07
box(WX0 - t, WX1 + t, -.03, .1, WZ1, WZ1 + t, oak, .006)
box(WX0 - t - .03, WX1 + t + .03, -.07, .1, WZ0 - .035, WZ0, oak, .008)
for x0, x1 in ((WX0 - t, WX0), (WX1, WX1 + t)):
    box(x0, x1, -.03, .1, WZ0, WZ1, frame, .006)
mid = (WX0 + WX1) / 2
for a, b, y in ((WX0, mid + .025, .03), (mid - .025, WX1, .068)):
    for x0, x1 in ((a, a + .045), (b - .045, b)):
        box(x0, x1, y - .016, y + .016, WZ0, WZ1, frame, .004)
    for z0, z1 in ((WZ0, WZ0 + .06), (WZ1 - .045, WZ1)):
        box(a, b, y - .015, y + .015, z0, z1, oak, .004)
    c = (a + b) / 2
    box(c - .011, c + .011, y - .011, y + .011, WZ0, WZ1, frame, .003)
    for z in (WZ0 + .40, WZ0 + .74):
        box(a, b, y - .011, y + .011, z - .010, z + .010, oak, .003)
    pane([(a, y, WZ0), (b, y, WZ0), (b, y, WZ1), (a, y, WZ1)], glass)
box(WX0 - .1, WX1 + .1, .10, .21, WZ0 - .05, WZ0 + .035, snow_m, .025, 4)     # 外の窓台の雪

# 机
DX0, DX1, DY0, DY1, DZ = -.88, .92, -.80, -.05, .73
for i in range(5):
    w = (DY1 - DY0) / 5
    box(DX0, DX1, DY0 + i * w + .0006, DY0 + (i + 1) * w - .0006, DZ - .03, DZ, oak, .002, 2)
box(DX0 + .04, DX1 - .04, DY0 + .04, DY0 + .06, DZ - .13, DZ - .03, oak, .003)
for x0 in (DX0 + .03, DX1 - .43):
    box(x0, x0 + .40, DY0 + .05, DY1 - .02, .06, DZ - .03, oak_z, .004)
    for j in range(3):
        z = .10 + j * .195
        box(x0 + .02, x0 + .38, DY0 + .034, DY0 + .052, z, z + .18, oak, .006)
        tube([(x0 + .16, DY0 + .03, z + .10), (x0 + .16, DY0 + .015, z + .095), (x0 + .24, DY0 + .015, z + .095), (x0 + .24, DY0 + .03, z + .10)], .004, brass)

desk_lamp(-.62, -.24, DZ, enamel, brass, 24, (.20, -.13))
telephone(.62, -.33, DZ, black, brass, 14)
# 運行記録の綴り・万年筆・乗車券・柚子・湯呑
for j, (a, b) in enumerate(((-.235, 0), (0, .235))):
    box(-.13 + a + .001, -.13 + b - .001, -.70, -.38, DZ, DZ + .012, paper, .002)
    for q in range(11):
        z = DZ + .0124
        yy = -.42 - q * .024
        box(-.13 + a + .02, -.13 + b - .02, yy, yy + .0007, DZ + .012, z, ink)
        if q < (9 if j == 0 else 4):
            text(random.choice(("異状なし", "通過", "発車　乗車 0名", "停止", "日の出")), (-.13 + a + .03, yy + .010, z), .013, ink, rot=(0, 0, 0), depth=.0001, align="LEFT")
tube([(.06, -.60, DZ + .019), (.16, -.52, DZ + .008)], .0055, black)
box(.235, .295, -.62, -.587, DZ, DZ + .0012, mat("tick", (.62, .47, .25), .8), rot=(0, 0, 12))
lathe([(0, 0), (.034, 0), (.037, .02), (.038, .075), (.035, .075), (.033, .055), (0, .055)], (.33, -.27, DZ), mat("cup", (.10, .16, .20), .25, coat=.5, vary=.4, vary_scale=14))
yuzu = mat("yuzu", (.86, .50, .045), .48, bump=.7, bump_scale=130, vary=.2, vary_scale=16)
ball((.40, -.60, DZ + .036), .04, yuzu, (1, 1, .9))
ball((.40, -.60, DZ + .073), .006, mat("stem", (.05, .07, .02), .8), (1, 1, .7), 12)
box(-.86, -.66, -.62, -.36, DZ, DZ + .035, mat("book", (.10, .02, .02), .7, bump=.3, bump_scale=120), .003, rot=(0, 0, 6))
box(-.85, -.67, -.61, -.37, DZ + .035, DZ + .062, mat("book2", (.02, .045, .06), .7, bump=.3, bump_scale=120), .003, rot=(0, 0, -5))

# 壁: 柱時計・時刻表・掲示・鍵・帽子掛け
hh, mm = int(SCENE[:2]), int(SCENE[2:])
wall_clock(-1.50, 0, 1.90, hh, mm, oak, brass)


def notice(x0, x1, z0, z1, title, lines, ts=.05, ls=.026, tilt=0, m=paper):
    box(x0, x1, -.004, -.001, z0, z1, m, rot=(0, tilt, 0))
    c = (x0 + x1) / 2
    text(title, (c, -.0055, z1 - ts * 1.1), ts, red if "当直" in title else ink, depth=.0003)
    for i, s in enumerate(lines):
        text(s, (x0 + .02, -.0055, z1 - ts * 2.2 - i * ls * 1.55), ls, ink, depth=.0002, align="LEFT")
    for px in (x0 + .012, x1 - .012):
        ball((px, -.006, z1 - .012), .005, brass, seg=10)


notice(1.44, 1.80, 1.50, 2.06, "時刻表", ["721M　22:41　比奈", "743M　23:17　比奈", "777M　23:58　比奈", "000M　00:00　回送", "999M　25:00　――"], .052, .031)
notice(1.88, 2.20, 1.56, 2.02, "当直", ["23　二名", "24　二名", "25　二名", "26　一名"], .052, .042, 1.2)
notice(-2.12, -1.84, 1.38, 1.78, "KSR-13", ["左手の通路は", "深夜0時以降", "使えません"], .042, .030, -1.0)
box(-2.14, -1.02, -.03, 0, 1.18, 1.25, oak, .005)                 # 掛け具
for i, x in enumerate((-2.02, -1.78, -1.54, -1.30, -1.10)):
    tube([(x, -.03, 1.215), (x, -.075, 1.20), (x, -.09, 1.225)], .005, brass)
lathe([(.098, 0), (.101, .035), (.128, .062), (.130, .072), (.115, .083), (0, .090)], (-1.78, -.085, 1.13), capm, rot=(76, 0, 0))
for x, n in ((-1.30, 3), (-1.10, 2)):
    lathe([(.017, 0), (.019, .002), (.017, .004)], (x, -.092, 1.187), brass, rot=(90, 0, 0))
    for q in range(n):
        tube([(x + (q - 1) * .006, -.095, 1.17), (x + (q - 1) * .012, -.096, 1.10)], .0022, brass)
        box(x + (q - 1) * .012, x + (q - 1) * .012 + .010, -.097, -.095, 1.098, 1.112, brass)

stove(1.74, -.80, iron)
box(1.42, 1.62, -.40, -.12, 0, .26, mat("bucket", (.10, .10, .11), .5, .8, vary=.4), .02)
for _ in range(14):
    ball((random.uniform(1.45, 1.59), random.uniform(-.37, -.15), .27), random.uniform(.02, .04), mat("coal", (.012, .012, .013), .4, bump=1, bump_scale=60) if "coal" not in bpy.data.materials else bpy.data.materials["coal"], (1, .8, .8), 8)

# 天井の灯り
LX, LY, LZ = -.15, -2.05, 2.16
tube([(LX, LY, H), (LX, LY, LZ + .1)], .004, black)
lathe([(.02, .10), (.035, .085), (.09, .05), (.19, 0), (.193, 0), (.095, .056), (.035, .095), (.02, .105)], (LX, LY, LZ), enamel)
ball((LX, LY, LZ + .01), .032, emit("ceilbulb", (1, .66, .36), 22), seg=16)
point((LX, LY, LZ - .035), 75, (1, .64, .36), .05)

# ---- 窓の外: 雪のホーム ----
box(-14, 14, .14, 8.2, -1.1, -.13, snow_m)
prints = []
if SCENE != "0239":                                              # 線路側から窓へ向かう足跡
    prints = [(.62 + .042 * i + (.09 if i % 2 else -.09), 1.6 + .34 * i, 180) for i in range(9)]
snow_field(-5, 6, .2, 8.2, -.12, snow_m, step=.03, prints=prints)
box(-60, 60, 8.2, 160, -1.6, -1.15, snow_m)
for x, y in ((1.95, 5.3), (-5.2, 5.9), (8.6, 5.9)):
    box(x - .07, x + .07, y - .07, y + .07, -.1, 2.95, post, .012)
    tube([(x, y, 2.70), (x - .4, y, 2.90), (x - .8, y, 2.87)], .02, iron)
    lathe([(.05, .10), (.23, 0), (.235, 0), (.05, .11)], (x - .8, y, 2.75), iron)
    ball((x - .8, y, 2.75), .062, emit("lamp", (1, .66, .34), 30), seg=16)
    point((x - .8, y, 2.63), 260, (1, .56, .24), .05)
sx, sy = -1.75, 6.9                                               # 駅名標
for d in (-.8, .8):
    box(sx + d - .05, sx + d + .05, sy - .05, sy + .05, -.1, 2.05, post, .01)
white = mat("white", (.75, .73, .66), .45, vary=.12)
box(sx - 1, sx + 1, sy - .06, sy + .02, 1.0, 1.85, white, .01)
box(sx - 1, sx + 1, sy - .064, sy - .058, 1.2, 1.235, mat("band", (.05, .16, .12), .5))
text("きさらぎ", (sx, sy - .065, 1.56), .36, ink)
box(sx - 1.03, sx + 1.03, sy - .1, sy + .07, 1.85, 1.94, snow_m, .04, 4)
if SCENE == "0240":
    shade = mat("shade", (.05, .034, .026), .7)                  # 制帽の陰になった顔
    officer(1.02, 4.55, -.10, uni, shade, capm, brass, sit=False, facing=-1)
snowfall(200, (-5, 6, .8, 12, 0, 5), emit("flake", (.80, .76, .76), .5), (.006, .013), .5)
stars(500, emit("star", (.8, .88, 1), 2.2), az=(-50, 50), el=(2, 40))
hills(300, mat("hill", (.010, .014, .024), 1), 26)

if CAM == "hero":
    camera((.86, -3.42, 1.50), (.02, 0, 1.13), lens=27, fstop=4, focus=(CX, CY, .9))
else:                                                            # 天井近くに据えた定点カメラ
    camera((-1.75, -3.55, 2.22), (.22, -.35, 1.03), lens=27, fstop=5.6, focus=(CX, CY, .9), roll=-.8)
print("組み立て %d秒" % (time.time() - T0), flush=True)
if CAM == "hero":
    render(OUT, samples=160, exposure=.8)
else:
    render(OUT, w=1280, h=832, samples=110, exposure=.8)
