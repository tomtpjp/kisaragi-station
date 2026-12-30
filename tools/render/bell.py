"""3番ホームの端の鐘楼（2026-12-31）。普段は雪囲いの中にある、第十三列車の鐘。

  python bell.py out.png hero            ホームの端の全景
  python bell.py out.png near [after]    鐘の寄り。after=撞いたあと（108 個目の乳が付いている）
  下見は KSR_DRAFT=1。乳は 107 個しかなく、一つ分だけ座が空いている。
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

CAM = sys.argv[2] if len(sys.argv) > 2 else "hero"
AFTER = "after" in sys.argv[3:]
MIN, FUDE = "/tmp/ShipporiMincho-Medium.ttf", "/tmp/YujiSyuku-Regular.ttf"

reset(1231)
night_sky((.026, .040, .078), (.002, .005, .016))
moonlight(.40, rot=(62, 0, -48))

snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
bronze = mat("bronze", (.105, .098, .062), .40, .72, vary=.75, vary_scale=5, bump=.28, bump_scale=48, color2=(.045, .085, .068))
rub = mat("rub", (.62, .42, .19), .42, .75, vary=.5, vary_scale=22, bump=.15, bump_scale=60)
newb = mat("newb", (.92, .56, .22), .20, 1, vary=.1, vary_scale=30)
oak = wood("oak", (.040, .024, .015), (.15, .090, .050), .72, "x")
oak_y = wood("oak_y", (.036, .021, .013), (.13, .078, .044), .74, "y")
oak_z = wood("oak_z", (.040, .024, .015), (.15, .090, .050), .72, "z")
pale = wood("pale", (.20, .125, .065), (.40, .275, .155), .62, "x")
stone = mat("stone", (.20, .195, .18), .82, vary=.55, vary_scale=2.6, bump=.6, bump_scale=22, color2=(.10, .10, .095))
rope = mat("rope", (.42, .31, .17), .92, vary=.35, vary_scale=60, bump=.4, bump_scale=300)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
rail = mat("rail", (.30, .31, .34), .22, 1)
black = mat("black", (.012, .010, .010), .35, coat=.3)
white = mat("white", (.70, .67, .57), .38, vary=.3, vary_scale=5, coat=.35)
ink = mat("ink", (.02, .022, .03), .6)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
post_m = mat("post", (.12, .075, .045), .8, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
ice = mat("ice", (.75, .85, .95), .08, coat=.5)
ice.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .85

G, S = .0, .24                                                    # 雪面、石の台の高さ
X0, X1, Y0, Y1, TOP = -1.12, 2.10, -.98, .98, 2.62                # 柱の位置と桁の高さ
MZ = S + .74                                                      # 鐘の口の高さ

# ---- 石の台と柱 ----
for i in range(5):
    a = X0 - .38 + i * (X1 - X0 + .76) / 5
    for j in range(3):
        b = Y0 - .36 + j * (Y1 - Y0 + .72) / 3
        box(a + .004, a + (X1 - X0 + .76) / 5 - .004, b + .004, b + (Y1 - Y0 + .72) / 3 - .004, -.3, S + random.uniform(-.004, .004), stone, .014)
for x in (X0, X1):
    for y in (Y0, Y1):
        box(x - .13, x + .13, y - .13, y + .13, S, S + .10, stone, .02)
        box(x - .078, x + .078, y - .078, y + .078, S + .10, TOP, oak_z, .010)
for y in (Y0, Y1):
    box(X0 - .42, X1 + .42, y - .065, y + .065, TOP - .02, TOP + .17, oak, .010)
    box(X0, X1, y - .028, y + .028, TOP - .38, TOP - .27, oak, .006)
for x in (X0, X1):
    box(x - .06, x + .06, Y0 - .40, Y1 + .40, TOP + .10, TOP + .25, oak_y, .010)
    box(x - .028, x + .028, Y0, Y1, TOP - .38, TOP - .27, oak_y, .006)
box(X0 - .1, X1 + .1, -.085, .085, TOP + .04, TOP + .24, oak, .012)       # 鐘を吊る梁
for y in (-.13, .13):
    box(.60, X1, y - .035, y + .035, TOP - .06, TOP + .04, oak, .006)     # 撞木を吊る桁
for x in (.62, X1 - .1):
    box(x - .04, x + .04, Y0, Y1, TOP + .03, TOP + .12, oak_y, .006)

# ---- 切妻の屋根と雪 ----
RX0, RX1, EY, RZ, EZ = X0 - .72, X1 + .72, 1.72, TOP + 1.05, TOP + .10
ang = math.degrees(math.atan2(RZ - EZ, EY))
Lr = math.hypot(EY, RZ - EZ)
for s in (-1, 1):
    n = 15
    for i in range(n):                                              # 垂木
        x = RX0 + .06 + i * (RX1 - RX0 - .12) / (n - 1)
        box(x - .024, x + .024, s * EY / 2 - Lr / 2, s * EY / 2 + Lr / 2, (RZ + EZ) / 2 - .035, (RZ + EZ) / 2 + .035, oak_y, .004, rot=(-s * ang, 0, 0))
    for k in range(9):                                              # 野地板
        c = (k + .5) / 9
        box(RX0, RX1, s * EY * c - Lr / 18 - .012, s * EY * c + Lr / 18 + .012, RZ + .055 - (RZ - EZ) * c - .012, RZ + .055 - (RZ - EZ) * c + .012, oak, .003, rot=(-s * ang, 0, 0))
    box(RX0 - .01, RX1 + .01, s * EY - .02, s * EY + .02, EZ - .045, EZ + .07, oak, .006)
    r = snow_field(RX0 - .05, RX1 + .05, -.02, Lr + .10, 0, snow_m, step=.045, drift=.07)
    for v in r.data.vertices:
        d = min(v.co.x - RX0 + .05, RX1 + .05 - v.co.x, Lr + .10 - v.co.y)
        q, h = v.co.y, .30 + v.co.z - .20 * max(0, 1 - d / .22) ** 2.2
        cs, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        v.co = (v.co.x, s * (q * cs + h * sn * .6), RZ + .06 - q * sn + h * cs)
    so = r.modifiers.new("s", "SOLIDIFY")
    so.thickness, so.offset = .20, -1 if s > 0 else 1
icicles(RX0 + .1, RX1 - .1, -EY - .01, EZ - .04, ice, 34, "x", (.03, .20))
for x in (RX0 + .02, RX1 - .02):                                    # 妻の板
    for s in (-1, 1):
        box(x - .02, x + .02, s * EY / 2 - Lr / 2, s * EY / 2 + Lr / 2, (RZ + EZ) / 2 - .09, (RZ + EZ) / 2 + .07, oak_y, .006, rot=(-s * ang, 0, 0))

# ---- 鐘と撞木 ----
tube([(0, 0, TOP + .06), (0, 0, MZ + 1.29)], .022, iron)
tube([(.05 * math.sin(a), 0, MZ + 1.255 + .05 * math.cos(a)) for a in [2 * math.pi * k / 24 for k in range(25)]], .013, iron)
HOLE = (3, 1, 3)                                                    # 手前右の区画（中心 -45 度）の、下から二段目
temple_bell(0, 0, MZ, bronze, newb, rub, HOLE, AFTER, [(3, ["第十三列車", "如月驛之鐘"]), (2, ["百八名様迄", "御一打一名"])], MIN)
striker(.415, 0, MZ + .335, TOP - .05, pale, rope, iron, back=.0 if AFTER else .20)

# ---- 提灯・貼り紙 ----
paper_lantern(-.72 if CAM == "hero" else -.66, Y0 + .10, 2.02, TOP - .38, "きさらぎ駅", FUDE, black, turn=-6, watts=34)
point((1.45, -.55, 2.40), 13, (1, .60, .30), .12)                   # 梁の陰の裸電球（右）
ball((1.45, -.55, 2.44), .032, emit("bulb", (1, .66, .36), 26), seg=16)
tube([(1.45, -.55, 2.46), (1.45, -.55, TOP + .1)], .005, black)


def bill(d, im):
    from PIL import ImageFont
    w, h = im.size
    for body, x, s, c in (("除夜の鐘", .70, 118, (30, 22, 20)), ("百七回まで", .30, 104, (142, 30, 20))):
        for i, ch in enumerate(body):
            d.text((w * x, h * .10 + s * (i + .5) * 1.12), ch, font=ImageFont.truetype(FUDE, s), fill=c, anchor="mm")


box(X1 - .20, X1 + .20, Y0 - .112, Y0 - .082, 1.10, 1.86, pale, .006)
sheet(X1 - .165, X1 + .165, 1.15, 1.81, Y0 - .116, paper_art(400, 800, bill, (236, 226, 196), .14, 4), "bill", .005, 0, tilt=.8, seed=3)

# ---- 雪のホーム ----
def walk(p, q, bend=0):
    n = int(math.dist(p, q) / .56)
    dx, dy = (q[0] - p[0]) / n, (q[1] - p[1]) / n
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return [(p[0] + dx * i + nx * ((.085 if i % 2 else -.085) + bend * math.sin(math.pi * i / n)), p[1] + dy * i + ny * ((.085 if i % 2 else -.085) + bend * math.sin(math.pi * i / n)),
             math.degrees(math.atan2(dy, dx)) - 90 + random.uniform(-7, 7)) for i in range(n + 1)]


pr = walk((-2.6, 9.5), (-1.75, -.9), -.25) + walk((-1.7, -1.1), (1.15, -1.62), -.12)
EDGE = 3.15                                                         # ホームの縁
if CAM == "hero":
    snow_field(-6.2, EDGE, -4.6, 11, G + .10, snow_m, step=.026, prints=pr, drift=.06, depth=.12)
else:
    snow_field(-6.2, EDGE, -2.2, 11, G + .10, snow_m, step=.05, drift=.06)
snow_field(-6.2, EDGE, 10.9, 60, G + .09, snow_m, step=.25, drift=.10)
snow_field(-60, -6.1, -6, 130, G - .1, snow_m, step=.6, drift=.25)
box(EDGE - .30, EDGE + .03, -6, 60, -1.1, G + .06, stone, .03)
snow_field(EDGE + .05, 70, -6, 130, -.92, snow_m, step=.5, drift=.10)
for x in (4.35, 5.42):
    tube([(x, -5, -.76), (x, 128, -.76)], .034, rail, 2)
for i in range(11):                                                 # 電柱
    yy, x = 9 + i * 11, 7.0
    box(x - .10, x + .10, yy - .10, yy + .10, -1, 6.0, post_m, .02)
    box(x - .75, x + .75, yy - .05, yy + .05, 5.3, 5.39, post_m)
    box(x - .75, x + .75, yy - .05, yy + .05, 5.39, 5.43, snow_m)
for u in (-.65, .65):
    tube([(7.0 + u, 9 + t / 10 * 11, 5.46 - .9 * (t / 10 % 1) * (1 - t / 10 % 1)) for t in range(100)], .010, black, 2)

# 遠くで待っている前照灯（記録では「線路上に列車なし」）
ty = 74
for x, r in ((4.88, .17),):
    ball((x, ty, 1.95), r, emit("head", (1, .80, .50), 260), seg=16)
box(3.6, 6.16, ty + .1, ty + 9, -.3, 2.95, mat("dk", (.02, .03, .028), .5), .1)
for x in (4.0, 5.36):
    box(x, x + .42, ty + .04, ty + .12, 1.65, 2.3, emit("cab", (1, .68, .36), .9))
sp = bpy.data.lights.new("s", "SPOT")
sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 5200, (1, .78, .50), math.radians(26), .6, .2
so = bpy.data.objects.new("s", sp)
bpy.context.collection.objects.link(so)
so.location, so.rotation_euler = (4.88, ty - .4, 1.95), (math.radians(-88), 0, 0)

# 駅名標とホームの灯
NX, NY = -3.70, 4.6
for x in (NX - .72, NX + .72):
    box(x - .04, x + .04, NY - .04, NY + .04, -.2, 1.95, post_m, .008)
box(NX - .86, NX + .86, NY - .05, NY - .02, 1.02, 1.86, white, .012)
box(NX - .82, NX + .82, NY - .054, NY - .049, 1.24, 1.275, enamel)
text("きさらぎ", (NX, NY - .054, 1.58), .30, ink)
text("ひな", (NX + .52, NY - .054, 1.13), .115, ink)
box(NX - .90, NX + .90, NY - .08, NY + .03, 1.86, 1.99, snow_m, .05)
for i, (lx, ly, w) in enumerate(((-5.15, 4.5, 110), (-2.95, 17, 95), (-2.95, 30, 95), (-2.95, 45, 95))):
    box(lx - .055, lx + .055, ly - .055, ly + .055, -.2, 3.5, post_m, .012)
    tube([(lx, ly, 3.2), (lx + .4, ly - .12, 3.38), (lx + .8, ly - .24, 3.30)], .015, iron)
    lathe([(.02, .11), (.04, .09), (.10, .05), (.20, -.01), (.204, -.01), (.105, .058), (.045, .10), (.02, .115)], (lx + .8, ly - .24, 3.16), enamel)
    lathe([(0, .125), (.05, .118), (.12, .085), (.20, .02), (.21, 0)], (lx + .8, ly - .24, 3.16), snow_m)
    ball((lx + .8, ly - .24, 3.14), .042, emit("lb%d" % i, (1, .68, .36), 34), seg=16)
    point((lx + .8, ly - .24, 3.06), w, (1, .60, .29), .05)

grass = mat("grass", (.20, .14, .07), .9)
for x, y, h in ((-3.9, 1.0, .5), (-4.1, 2.6, .4), (-3.7, -1.2, .35), (7.8, 6, .6), (6.6, 4, .5), (8.4, 11, .6)):
    dry_grass(x, y, .05 if x < 0 else -.9, grass, 10, h)
stars(1000, emit("star", (.8, .88, 1), 2.6), el=(1, 45))
hills(260, mat("hill", (.010, .015, .027), 1), 19, half=620, base=-1)
snowfall(90 if CAM == "hero" else 50, (-3.5, 4.5, -2.8, 12, .3, 4.4), emit("flake", (.80, .76, .74), .5), (.005, .011), .5)

if CAM == "hero":
    point((-.35, -2.6, 2.3), 26, (1, .64, .36), .15)                # 記録係の手燭（画面の外）
    camera((.98, -4.05, 1.64), (.40, 0, 1.70), lens=26, fstop=5.0, focus=(.1, -.35, 1.5), roll=.2)
    render(sys.argv[1], samples=128, exposure=.80)
else:
    point((.95, -3.1, 1.3), 9, (1, .70, .45), .3)
    point((-.55, -1.75, 2.25), 30, (1, .66, .38), .10)                  # 記録係の手燭（画面の外）
    camera((1.02, -1.86, 1.50), (.30, 0, 1.53), lens=30, fstop=5.6, focus=(.2, -.3, 1.55))
    render(sys.argv[1], h=1040, samples=128, exposure=.85)
