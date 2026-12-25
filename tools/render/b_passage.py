"""左手の通路と B出口（2026-12-26）。台帳では六つのはずの灯が七つ点き、閉鎖中の扉が開いている。

  python b_passage.py out.png     （下見は KSR_DRAFT=1）
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(1226)
world((.010, .022, .058), 1)
moonlight(.9, rot=(62, 0, 12))

wall_t = tile("wall_t", (.50, .50, .42), (.10, .085, .06), .152, .152, "yz", dirt_amt=.75)
band_t = tile("band_t", (.030, .105, .080), (.07, .06, .045), .152, .076, "yz", dirt_amt=.4)
end_t = tile("end_t", (.50, .50, .42), (.10, .085, .06), .152, .152, "xz", dirt_amt=.8)
plaster = mat("plaster", (.42, .37, .28), .92, vary=.5, vary_scale=1.1, bump=.5, bump_scale=22, color2=(.20, .15, .095))
stone = wet_floor("stone", amount=.42)
curb = mat("curb", (.12, .115, .105), .5, vary=.5, vary_scale=3, bump=.35, bump_scale=30)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
rust = mat("rust", (.13, .055, .025), .8, .2, vary=.7, vary_scale=9, bump=.5, bump_scale=60)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .3, coat=.4)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
white = mat("white", (.70, .67, .57), .38, vary=.3, vary_scale=5, coat=.35)
paper = mat("paper", (.62, .56, .42), .85, vary=.25, vary_scale=6)
ink = mat("ink", (.02, .022, .03), .6)
red = mat("red", (.36, .035, .02), .6)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
slush = mat("slush", (.62, .68, .76), .45, bump=.8, bump_scale=60)
oak = wood("oak", (.05, .024, .012), (.17, .09, .045), .6, "x")
oak_y = wood("oak_y", (.05, .024, .012), (.16, .085, .042), .6, "y")
oak_z = wood("oak_z", (.045, .022, .012), (.15, .08, .04), .6, "z")

XL, XR, Y0, Y1, H = -1.42, 1.42, -3.2, 15.0, 2.62

# 床: 石張りと両脇の溝
y, j = Y0, 0
while y < Y1:
    x = XL + .16
    n = 5
    w = (XR - XL - .32) / n
    for i in range(n):
        z = random.uniform(-.002, .001)
        box(x + i * w + .003, x + (i + 1) * w - .003, y + .003, min(y + .507, Y1), -.06, z, stone, .004, 2)
    y += .51
box(XL, XR, Y0, Y1, -.12, -.05, iron)
for a, b in ((XL, XL + .05), (XR - .05, XR)):
    box(a, b, Y0, Y1, -.06, .012, curb, .01)

# 壁: 下はタイル、緑の帯、上は染みの出た漆喰。天井は浅いアーチ
for s, x0, x1 in ((-1, XL - .1, XL), (1, XR, XR + .1)):
    box(x0, x1, Y0, Y1, -.06, 1.368, wall_t)
    box(x0, x1 , Y0, Y1, 1.368, 1.444, band_t)
    box(x0, x1, Y0, Y1, 1.444, 1.748, wall_t)
    box(x0 + (.012 if s > 0 else 0), x1 - (.012 if s < 0 else 0), Y0, Y1, 1.748, 2.3, plaster)
arc = [(XR * 1.01 * math.cos(math.pi * k / 28), 2.12 + (H - 2.12) * math.sin(math.pi * k / 28)) for k in range(29)]
ys = [Y0 + (Y1 - Y0) * k / 60 for k in range(61)]
vs = [(x, yy, z) for yy in ys for x, z in arc]
m_ = len(arc)
mesh(vs, [(r * m_ + i, r * m_ + i + 1, (r + 1) * m_ + i + 1, (r + 1) * m_ + i) for r in range(60) for i in range(m_ - 1)], plaster, True)
for yy in (2.6, 6.8, 11.0):                                       # 補強の鉄の輪
    tube([(x * .985, yy, z - .012) for x, z in arc], .022, rust)
    for s in (-1, 1):
        box(s * 1.375 - .02, s * 1.375 + .02, yy - .035, yy + .035, 0, 2.13, rust, .004)
box(XL - .1, XR + .1, Y0 - .1, Y0, 0, 3, plaster)

# 配管と電線
tube([(-1.30, Y0, 2.20), (-1.30, Y1, 2.20)], .034, rust)
tube([(-1.335, Y0, 2.09), (-1.335, Y1, 2.09)], .016, iron)
for k in range(10):
    yy = -2.5 + k * 1.9
    box(-1.42, -1.25, yy - .015, yy + .015, 2.15, 2.165, iron)
    ball((-1.30, yy + .6, 2.20), .045, rust, (1, .7, 1), 16)

# 灯りは七つ（台帳では六つ）。一番奥の一つだけ、色が違う
LY = [1.15 + 2.08 * i for i in range(7)]
for i, ly in enumerate(LY):
    last = i == 6
    col = (1, .64, .36) if not last else (1, .84, .66)
    z = 2.24
    tube([(0, ly, 2.62), (0, ly, z + .1)], .006, black)
    lathe([(.02, .10), (.035, .085), (.08, .05), (.155, 0), (.158, 0), (.085, .056), (.035, .095), (.02, .105)], (0, ly, z), enamel)
    ball((0, ly, z + .006), .034, emit("bulb%d" % i, col, 26 if not last else 34), seg=16)
    point((0, ly, z - .04), (17, 21, 15, 22, 18, 21, 26)[i], col, .04)
tube([(0, Y0, 2.585), (0, Y1, 2.585)], .008, black)

# 吊り看板「B出口」
SY = 3.4
for x in (.50, 1.14):
    tube([(x, SY, 2.45), (x, SY, 2.20)], .006, iron)
box(.40, 1.24, SY - .014, SY + .014, 1.90, 2.20, white, .010)
box(.42, 1.22, SY - .0155, SY - .013, 1.915, 1.935, enamel)
text("B 出口", (.73, SY - .016, 2.065), .165, ink, depth=.001)
text("↑", (1.10, SY - .016, 2.065), .15, ink, depth=.001)

# 壁の掲示
def poster(yy, z0, z1, w, title, lines, side=1, m=paper):
    x = (XR - .004) * side
    pane([(x, yy + w / 2 * side, z0), (x, yy - w / 2 * side, z0), (x, yy - w / 2 * side, z1), (x, yy + w / 2 * side, z1)], m)
    r = (90, 0, -90 * side)
    xx = x - .003 * side
    text(title, (xx, yy, z1 - .085), .075, red, rot=r, depth=.0003)
    for i, s in enumerate(lines):
        text(s, (xx, yy, z1 - .20 - i * .072), .043, ink, rot=r, depth=.0003)


poster(1.75, 1.02, 1.66, .46, "お願い", ["左手の通路は", "深夜0時以降", "ご利用に", "なれません"])
poster(4.9, 1.05, 1.62, .42, "KSR-13", ["B出口は", "長期閉鎖中です"])
poster(3.0, 1.05, 1.62, .42, "点検済", ["灯　六か所", "異状なし"], -1)

# 脇へ寄せられた柵「この先 閉鎖中」
piv = bpy.data.objects.new("gate", None)
bpy.context.collection.objects.link(piv)
g = []
for x in (-.62, .62):
    for s in (-1, 1):
        g.append(box(x - .028, x + .028, s * .14 - .022, s * .14 + .022, 0, .98, oak_z, .006, rot=(s * 15, 0, 0)))
    g.append(box(x - .02, x + .02, -.2, .2, .28, .32, oak_y, .005))
g += [box(-.78, .78, -.052, -.026, .70, .94, white, .006), box(-.78, .78, -.075, -.05, .38, .47, oak, .006)]
g.append(text("この先 閉鎖中", (0, -.054, .82), .155, red, depth=.001))
for x in (-.70, .70):
    g.append(ball((x, -.053, .82), .011, rust, seg=10))
for o in g:
    if o:
        o.parent = piv
piv.location, piv.rotation_euler = (-1.00, 2.35, 0), (0, 0, math.radians(66))

# 濡れた足あと: B出口から手前へ
wet = mat("wet", (.012, .011, .010), .05, coat=1)
for i in range(27):
    yy, x = 14.6 - i * .48, .24 + .16 * math.sin(i * .23) + (.09 if i % 2 else -.09)
    for dy, ry, rx in ((-.05, .088, .050), (.088, .042, .038)):
        lathe([(0, .0032), (1, .0032)], (x, yy + dy, 0), wet).scale = (rx, ry, 1)
    for _ in range(max(16, 46 - i)):                             # 靴底から落ちた雪。奥ほど多く、手前では溶けかけ
        u, v = random.uniform(-1, 1), random.uniform(-1, 1)
        if u * u + v * v < 1:
            heel = random.random() < .3
            ball((x + u * (.034 if heel else .046), yy + (.088 + v * .036 if heel else -.05 + v * .08), .005), random.uniform(.004, .013), slush, (1, 1, .45), 8)
for _ in range(150):                                              # 階段下に吹き込んだ雪
    ball((random.uniform(-1.2, 1.2), 15 - abs(random.gauss(0, .55)), .004), random.uniform(.01, .045), snow_m, (1.3, 1, .4), 10)

# 突き当たり: 階段と B出口
DX, DZ = .98, 2.30
for a, b in ((XL, -DX), (DX, XR)):
    box(a, b, Y1, Y1 + .12, 0, 3.0, end_t)
box(-DX, DX, Y1, Y1 + .12, DZ + .18, 3.0, end_t)
box(-DX - .06, DX + .06, Y1 - .03, Y1 + .14, DZ + .06, DZ + .18, oak, .01)
for i in range(4):
    box(-DX, DX, Y1 + .02 + i * .30, Y1 + 1.4, i * .16, (i + 1) * .16, curb, .012)
    box(-DX, DX, Y1 + .10 + i * .30, Y1 + .33 + i * .30, (i + 1) * .16, (i + 1) * .16 + .022, snow_m, .012)
for s in (-1, 1):
    box(s * DX - .05, s * DX + .05, Y1 + .1, Y1 + 1.5, 0, 3.2, plaster)
    tube([(s * .90, Y1 + .1, .92), (s * .90, Y1 + 1.3, 1.56)], .018, brass)
# 内側から打ち付けてあった板が外れ、扉が外へ開いている
for s in (-1, 1):
    o = box(s * .93 - .02, s * .93 + .02, Y1 + 1.42, Y1 + 2.25, .64, 2.75, oak_z, .006)
for i, (x, yy, a) in enumerate(((-1.06, 14.2, 8), (-1.12, 13.8, -5), (-1.0, 13.9, 16))):
    box(x - .06, x + .06, yy - .75, yy + .75, .01 + i * .026, .034 + i * .026, oak_y, .004, rot=(0, 0, a))
    for q in (-.68, .68):
        tube([(x, yy + q, .034 + i * .026), (x + .004, yy + q, .10 + i * .026)], .0035, rust)
# 外
box(-30, 30, Y1 + 1.4, 140, .2, .66, snow_m)
stars(900, emit("star", (.8, .88, 1), 3.0), az=(-16, 16), el=(.5, 14))
hills(300, mat("hill", (.010, .014, .024), 1), 11, base=.4)
snowfall(90, (-1.4, 1.4, 14.0, 21, .6, 3.4), emit("flake", (.78, .82, .92), .5), (.006, .013), .5)
point((1.7, Y1 + 3.6, 3.6), 260, (.42, .60, 1), .5)              # 雪明かり

uni = mat("uni", (.012, .016, .030), .9, sheen=.08, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
parts, _ = officer(-.40, Y1 + 1.62, .66, uni, mat("shade", (.05, .034, .026), .7), mat("hair", (.010, .010, .013), .7), brass, sit=False, facing=-1, turn=-8)
for o in parts[-3:]:                                             # 制帽はまだない
    o.hide_render = True

camera((.30, -1.75, 1.42), (.02, 9, 1.20), lens=29, fstop=5.6, focus=(0, 7.0, 1.2), roll=.35)
render(sys.argv[1], samples=140, exposure=.85)
