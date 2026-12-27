"""待合室と、一本多い傘（2026-12-28）。外は雪なのに、床だけが雨で濡れている。

  python waiting_room.py out.png [hero|rack]     （下見は KSR_DRAFT=1）
  hero=待合室全景 / rack=傘掛けの正面（1600×760。六本の間隔は写真の幅の約 15%）
"""
import math
import random
import sys
import time

import bpy

from kisaragi3d import *

OUT, CAM = sys.argv[1], (sys.argv[2:] + ["hero"])[0]
T0 = time.time()
reset(1228)
world((.008, .017, .044), 1)
moonlight(.32, rot=(50, 0, 30))

oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
oak_y = wood("oak_y", (.05, .022, .010), (.17, .085, .038), .42, "y", coat=.25)
oak_z = wood("oak_z", (.04, .019, .010), (.13, .065, .030), .5, "z", coat=.12)
bench_w = wood("bench_w", (.075, .036, .016), (.25, .13, .058), .36, "x", coat=.35)
frame = wood("frame", (.05, .028, .016), (.15, .085, .045), .5, "z", coat=.1)
plaster = mat("plaster", (.46, .41, .31), .92, vary=.42, vary_scale=1.4, bump=.4, bump_scale=26, color2=(.27, .22, .15))
stone = wet_floor("stone", dark=(.045, .040, .034), light=(.20, .175, .145), amount=.26, scale=1.1)
iron = mat("iron", (.028, .028, .031), .5, .6, vary=.4, vary_scale=8, bump=.2, bump_scale=70)
steel = mat("steel", (.42, .42, .43), .3, 1, vary=.3, vary_scale=20)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .2, coat=.6)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
white = mat("white", (.70, .67, .57), .38, vary=.3, vary_scale=5, coat=.35)
paper = mat("paper", (.66, .59, .44), .85, vary=.22, vary_scale=9)
ink = mat("ink", (.02, .022, .03), .6)
red = mat("red", (.36, .035, .02), .6)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
string = mat("string", (.45, .33, .19), .9)
bamboo = mat("bamboo", (.30, .17, .065), .35, vary=.5, vary_scale=22, coat=.5)
XL, XR, YB, H = -2.62, 2.78, -6.0, 2.95
WX0, WX1, WZ0, WZ1 = .30, 2.20, 1.06, 2.24

# 床: 石張り
x = XL
while x < XR:
    y = YB - random.uniform(0, .4)
    while y < 0:
        box(x + .003, min(x + .597, XR) - .003, y + .003, min(y + .597, 0) - .003, -.06, random.uniform(-.0015, .0005), stone, .004, 2)
        y += .6
    x += .6
box(XL, XR, YB, 0, -.1, -.05, iron)
# 壁・天井・腰板
for a, b, c, d in ((XL - .1, WX0, 0, H), (WX1, XR + .1, 0, H), (WX0, WX1, 0, WZ0), (WX0, WX1, WZ1, H)):
    box(a, b, 0, .13, c, d, plaster)
box(XL - .13, XL, YB, .13, 0, H, plaster)
box(XR, XR + .13, YB, .13, 0, H, plaster)
box(XL, XR, YB - .1, YB, 0, H, plaster)
k = XL
while k < XR:                                                    # 板張りの天井
    box(k + .002, k + .178, YB, .13, H, H + .03, oak_y, .003)
    k += .18
for y in (-1.5, -3.2):
    box(XL, XR, y - .06, y + .06, H - .15, H, frame, .008)
k = XL
while k < XR - .01:
    box(k + .001, min(k + .112, XR) - .001, -.018, 0, .10, .90, oak_z, .003, 2)
    k += .112
k = YB
while k < 0:
    for a, b in ((XL, XL + .018), (XR - .018, XR)):
        box(a, b, k + .001, min(k + .112, 0) - .001, .10, .90, oak_z, .003, 2)
    k += .112
box(XL, XR, -.026, 0, 0, .10, oak, .004)
box(XL, XR, -.036, 0, .90, .935, oak, .006)
for a, b in ((XL, XL + .036), (XR - .036, XR)):
    box(a, b, YB, 0, .90, .935, oak_y, .006)
    box(a, b, YB, 0, 0, .10, oak_y, .004)

# 窓（2枚引き違い）。内側だけに雨粒
glass = window_glass(reflect=.55, frost=.35)
drop = bpy.data.materials.new("drop")
drop.use_nodes = True
p_ = drop.node_tree.nodes["Principled BSDF"]
p_.inputs["Base Color"].default_value, p_.inputs["Roughness"].default_value = (.95, .97, 1, 1), .02
p_.inputs["Transmission Weight"].default_value, p_.inputs["IOR"].default_value = 1, 1.33
t = .07
box(WX0 - t, WX1 + t, -.03, .1, WZ1, WZ1 + t, oak, .006)
box(WX0 - t - .03, WX1 + t + .03, -.08, .1, WZ0 - .035, WZ0, oak, .008)
for a, b in ((WX0 - t, WX0), (WX1, WX1 + t)):
    box(a, b, -.03, .1, WZ0, WZ1, frame, .006)
mid = (WX0 + WX1) / 2
for a, b, y in ((WX0, mid + .025, .03), (mid - .025, WX1, .068)):
    for u, v in ((a, a + .045), (b - .045, b)):
        box(u, v, y - .016, y + .016, WZ0, WZ1, frame, .004)
    for u, v in ((WZ0, WZ0 + .06), (WZ1 - .045, WZ1)):
        box(a, b, y - .015, y + .015, u, v, oak, .004)
    c = (a + b) / 2
    box(c - .011, c + .011, y - .011, y + .011, WZ0, WZ1, frame, .003)
    for z in (WZ0 + .42, WZ0 + .78):
        box(a, b, y - .011, y + .011, z - .010, z + .010, oak, .003)
    pane([(a, y, WZ0), (b, y, WZ0), (b, y, WZ1), (a, y, WZ1)], glass)
    for _ in range(170):
        bead((random.uniform(a + .05, b - .05), y - .002, random.uniform(WZ0 + .07, WZ1 - .05)), random.triangular(.002, .0065, .0025), drop, (1, .5, random.choice((1, 1.2, 1.9))), 10)
box(WX0 - .1, WX1 + .1, .10, .21, WZ0 - .05, WZ0 + .035, snow_m, .025, 4)

# 柱時計（2時55分）と掲示
wall_clock(-.02, 0, 2.23, 2, 55, oak, brass)
RC, PIT = -1.36, .36                                             # 傘掛けの中心と間隔


def notice(x0, x1, z0, z1, title, lines, ts=.05, ls=.03, tilt=0, tm=None):
    box(x0, x1, -.004, -.001, z0, z1, paper, rot=(0, tilt, 0))
    c = (x0 + x1) / 2
    text(title, (c, -.0055, z1 - ts * 1.1), ts, tm or ink, depth=.0003)
    for i, s in enumerate(lines):
        text(s, (x0 + .02, -.0055, z1 - ts * 2.3 - i * ls * 1.55), ls, ink, depth=.0002, align="LEFT")
    for px in (x0 + .012, x1 - .012):
        ball((px, -.006, z1 - .012), .005, brass, seg=10)


box(RC - .52, RC + .52, -.020, -.002, 2.02, 2.24, white, .010)
box(RC - .50, RC + .50, -.0215, -.019, 2.035, 2.052, enamel)
text("お忘れもの", (RC, -.022, 2.14), .13, ink, depth=.001)
notice(2.36, 2.68, 1.50, 1.98, "お願い", ["待合室は", "22時に", "閉めます"], .056, .046, .8, red)
notice(-2.52, -2.26, 1.98, 2.34, "KSR-13", ["傘は", "六本です"], .046, .042, -1)

# 傘掛け: 板・番号札・掛け具
RZ = 1.70
box(RC - 3 * PIT - .02, RC + 3 * PIT + .02, -.035, 0, RZ - .055, RZ + .065, oak, .007)
cl = lambda n, c, g=.12, w=0: cloth_umbrella(n, c, w, g)
U = [(cl("u1", (.012, .012, .015)), bamboo, .90, 1.05), (cl("u2", (.018, .035, .105)), black, .88, 1.0), (cl("u3", (.56, .55, .50)), oak_z, .84, .95),
     (cl("u4", (.62, .36, .025)), red, .62, .92), (cl("u5", (.17, .075, .030)), bamboo, .86, 1.0), (cl("u6", (.018, .085, .045)), oak_z, .88, 1.1)]
for i, (m, hd, L, fat) in enumerate(U):
    x = RC + (i - 2.5) * PIT
    lathe([(.021, 0), (.023, .003), (.021, .005)], (x, -.035, RZ + .036), brass, 24, rot=(90, 0, 0))
    text(str(i + 1), (x, -.041, RZ + .036), .026, ink, depth=.0003)
    tube([(x, -.035, RZ - .005), (x, -.095, RZ - .012), (x, -.108, RZ + .012)], .0055, brass)
    ball((x, -.108, RZ + .014), .009, brass, seg=14)
    umbrella_hung(x + .004, -.078, RZ - .003, m, steel, hd, L, turn=random.uniform(-14, 14), twist=random.uniform(.8, 1.4), fat=fat * 1.32, tag="一二三四五六"[i], m_tag=paper, m_ink=ink, m_string=string, swing=random.uniform(-1, 1))
sx = RC + 2.5 * PIT                                               # 六番の傘の下には、溶けない雪
for _ in range(170):
    r = abs(random.gauss(0, .09))
    a = random.uniform(0, 6.28)
    bead((sx + r * math.cos(a), -.14 + r * math.sin(a) * .8 if -.14 + r * math.sin(a) * .8 < -.03 else -.06, .004 + max(0, .035 - r * .3)), random.uniform(.008, .026), snow_m, (1.2, 1, .6), 10)

# 長椅子と、荷札の付いた忘れ物
slat_bench(.20, 2.30, -.40, bench_w, iron)
BY, BZ = -.42, .43


def tagged(x, y, z, no):
    o = box(x - .022, x + .022, y - .036, y + .036, z, z + .001, paper, rot=(0, 0, 14))
    text(no, (x, y, z + .0015), .032, ink, rot=(0, 0, 14), depth=.0002)
    tube([(x + .004, y + .03, z + .001), (x + .02, y + .07, z + .006), (x + .01, y + .10, z + .02)], .001, string, 2)


furo = mat("furo", (.10, .035, .10), .85, vary=.4, vary_scale=12, bump=.4, bump_scale=260)
b_ = fuse([ball((0, 0, .062), .10, furo, (1.25, 1, .62)), ball((0, 0, .125), .034, furo, (1.1, .9, .9)), tube([(-.02, 0, .13), (-.075, -.012, .165), (-.10, -.02, .135)], .015, furo), tube([(.02, 0, .13), (.075, .012, .168), (.105, .015, .138)], .015, furo)], furo, .005, 7)
b_.location = (.52, BY + .02, BZ)                                 # 風呂敷包み
tagged(.52, BY - .13, BZ, "七")
for i, (w, d, h, c) in enumerate(((.105, .15, .022, (.16, .025, .02)), (.10, .145, .018, (.03, .06, .05)))):
    z = BZ + (0, .023)[i]
    box(1.62 - w, 1.62 + w - .07, BY - d / 2, BY + d / 2, z, z + h, mat("bk%d" % i, c, .7, bump=.3, bump_scale=120), .003, rot=(0, 0, (5, -9)[i]))
tagged(1.60, BY - .125, BZ, "八")
hat = mat("felt", (.13, .10, .075), .92, sheen=.2, vary=.3, vary_scale=20, bump=.4, bump_scale=240)
lathe([(.155, .010), (.150, .004), (.10, .002), (.088, .010), (.085, .07), (.076, .105), (.05, .118), (0, .108)], (2.02, BY, BZ), hat)   # 中折れ帽
lathe([(.0885, .012), (.0895, .014), (.0875, .036), (.0865, .037)], (2.02, BY, BZ), black)
tagged(1.99, BY - .175, BZ, "九")

# 左の壁の長椅子（空席）とストーブ
slat_bench(-3.55 + .0, -1.75, -2.4, wood("bench_y", (.075, .036, .016), (.25, .13, .058), .36, "x", coat=.35), iron, turn=90).location = (XL + .36, -2.15, 0)
stove(2.32, -1.55, iron)

# 灯り
LX, LY, LZ = -.18, -2.25, 2.30
tube([(LX, LY, H), (LX, LY, LZ + .1)], .004, black)
lathe([(.02, .10), (.035, .085), (.09, .05), (.19, 0), (.193, 0), (.095, .056), (.035, .095), (.02, .105)], (LX, LY, LZ), enamel)
ball((LX, LY, LZ + .01), .032, emit("ceilbulb", (1, .66, .36), 24), seg=16)
point((LX, LY, LZ - .035), 78 if CAM == "hero" else 40, (1, .64, .36), .05)
if CAM == "rack":                                                 # 寄りでは手前の灯も点ける
    point((RC - 1.0, -1.25, 2.5), 34, (1, .66, .38), .06)

# 赤い傘と水
UX, UY = -.72, -2.15
silk = cloth_umbrella("silk", (.50, .018, .014), .75, .34)
umbrella_open(UX, UY, 203, silk, steel, bamboo, drop)
wtr = water()
puddle(.42, -2.18, 1.0, .56, .0018, wtr, 3)
puddle(-.80, -2.72, .42, .22, .0016, wtr, 8)
for _ in range(60):
    a, r = random.uniform(0, 6.28), random.uniform(.7, 1.5)
    k = random.uniform(.006, .03)
    puddle(.0 + r * math.cos(a), -2.35 + r * .62 * math.sin(a), k, k * .8, .0014, wtr, random.random() * 9, 18)
# 水の映り込みにだけ、長椅子に掛けた人
uni = mat("coat", (.085, .10, .14), .9, sheen=.1, vary=.3, vary_scale=30, bump=.25, bump_scale=260)
sk, hr = mat("skin", (.13, .09, .07), .6), mat("hair", (.010, .009, .009), .6)
who, _ = officer(1.10, -.42, .43, uni, sk, hr, brass, sit=True, facing=-1)
for o in who[-3:]:
    o.hide_render = True
only_reflection(who[:-3])

# ---- 窓の外: 雪のホーム ----
box(-14, 14, .14, 8.2, -1.1, -.13, snow_m)
snow_field(-5, 7, .2, 8.2, -.12, snow_m, step=.04)
box(-60, 60, 8.2, 160, -1.6, -1.15, snow_m)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
for x, y in ((2.75, 5.0), (-3.2, 5.0)):
    box(x - .07, x + .07, y - .07, y + .07, -.1, 3.2, post, .012)
    tube([(x, y, 2.80), (x - .4, y, 3.0), (x - .8, y, 2.97)], .02, iron)
    lathe([(.05, .10), (.23, 0), (.235, 0), (.05, .11)], (x - .8, y, 2.85), iron)
    ball((x - .8, y, 2.85), .062, emit("lamp", (1, .66, .34), 30), seg=16)
    point((x - .8, y, 2.72), 260, (1, .56, .24), .05)
snowfall(220, (-3, 6, .8, 12, 0, 5), emit("flake", (.80, .76, .76), .6), (.006, .013), .5)
stars(400, emit("star", (.8, .88, 1), 2.2), az=(-50, 50), el=(2, 40))
hills(300, mat("hill", (.010, .014, .024), 1), 26)

print("組み立て %d秒" % (time.time() - T0), flush=True)
if CAM == "hero":
    camera((.16, -5.45, 1.55), (.10, 0, .56), lens=31, fstop=5.6, focus=(UX + .2, UY - .3, .5))
    render(OUT, samples=150, exposure=1.4)
else:
    camera((RC, -2.55, 1.30), (RC, 0, 1.275), lens=38.5, fstop=5.6, focus=(RC, -.1, 1.3))
    render(OUT, h=760, samples=130, exposure=1.0)
