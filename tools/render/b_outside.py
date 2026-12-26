"""B出口の外（2026-12-27）。雪原に立つ地下通路の出口と、台帳にない郵便ポスト。

  python b_outside.py out.png     （下見は KSR_DRAFT=1）
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(1227)
night_sky()
moonlight(.62, rot=(71, 0, -58))

snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
conc = mat("conc", (.27, .25, .215), .85, vary=.6, vary_scale=1.6, bump=.55, bump_scale=24, color2=(.10, .088, .072))
wall_t = tile("wall_t", (.50, .50, .42), (.10, .085, .06), .152, .152, "yz", dirt_amt=.6)
end_t = tile("end_t", (.50, .50, .42), (.10, .085, .06), .152, .152, "xz", dirt_amt=.7)
curb = mat("curb", (.14, .135, .125), .6, vary=.5, vary_scale=3, bump=.35, bump_scale=30)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
rust = mat("rust", (.13, .055, .025), .8, .2, vary=.7, vary_scale=9, bump=.5, bump_scale=60)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .4)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
inner = mat("inner", (.62, .60, .52), .4)
white = mat("white", (.70, .67, .57), .38, vary=.3, vary_scale=5, coat=.35)
ink = mat("ink", (.02, .022, .03), .6)
red = mat("red", (.44, .030, .016), .42, vary=.42, vary_scale=5, coat=.35, bump=.12, bump_scale=45, color2=(.23, .022, .014))
oak_z = wood("oak_z", (.045, .022, .012), (.15, .08, .04), .7, "z")
post = mat("post", (.12, .075, .045), .8, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
ice = mat("ice", (.75, .85, .95), .08, coat=.5)
ice.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .85

G = .10                                                          # 雪面の高さ
PX, PY = 1.40, 2.75                                              # ポスト

# ---- 出口の上屋。奥へ下りる階段 ----
X0, X1, Y0, Y1, H = -3.05, -.45, 5.2, 9.2, 2.62
for a, b, s in ((X0, X0 + .16, 1), (X1 - .16, X1, -1)):
    box(a, b, Y0, Y1, -.3, H, conc, .012)
    x = b if s > 0 else a
    box(min(x, x + s * .012), max(x, x + s * .012), Y0 + .05, Y1 - .16, -3, 2.30, wall_t)
box(X0, X1, Y1 - .16, Y1, -.3, H, conc)
box(X0 + .16, X1 - .16, Y1 - .18, Y1 - .16, -3, H, end_t)
box(X0 - .006, X1 + .006, Y0 - .008, Y0 + .18, 2.18, H - .002, conc, .012)                    # まぐさ
for a, b in ((X0, X0 + .32), (X1 - .32, X1)):
    box(a, b, Y0 - .03, Y0 + .18, -.3, 2.24, conc, .014)
box(X0 - .22, X1 + .22, Y0 - .30, Y1 + .2, H, H + .13, conc, .02)
# 屋根の雪: 端を丸く、わずかに張り出す
roof = snow_field(X0 - .27, X1 + .27, Y0 - .36, Y1 + .25, H + .40, snow_m, step=.05, drift=.09)
for v in roof.data.vertices:
    d = min(v.co.x - (X0 - .27), X1 + .27 - v.co.x, v.co.y - (Y0 - .36), Y1 + .25 - v.co.y)
    v.co.z -= .27 * max(0, 1 - d / .26) ** 2.2
so = roof.modifiers.new("s", "SOLIDIFY")
so.thickness, so.offset = .24, -1
icicles(X0 - .15, X1 + .18, Y0 - .285, H + .01, ice, 26, "x")
icicles(Y0 - .2, Y1, X1 + .205, H + .01, ice, 22, "y", (.03, .16))
for i in range(12):                                              # 下りる階段
    box(X0 + .16, X1 - .16, Y0 + .1 + i * .29, Y0 + .42 + i * .29, -3, .04 - i * .17, curb, .01)
for x in (X0 + .30, X1 - .30):
    tube([(x, Y0 + .25, .92), (x, Y0 + 3.4, -.95)], .02, brass)
# 看板
box(-2.36, -1.14, Y0 - .045, Y0 - .012, 2.255, 2.555, white, .010)
box(-2.33, -1.17, Y0 - .049, Y0 - .044, 2.275, 2.298, enamel)
text("B 出 口", (-1.75, Y0 - .049, 2.425), .185, ink, depth=.002)
# 外へ開いた扉（左右の壁に沿う）。打ち付けの跡
for s, x in ((-1, X0 + .30), (1, X1 - .30)):
    piv = bpy.data.objects.new("d", None)
    bpy.context.collection.objects.link(piv)
    ps = [box(s * (.02 + k * .158), s * (.17 + k * .158), -.022, .022, .02, 2.10, oak_z, .005) for k in range(6)]
    ps += [box(s * .03, s * .94, -.045, -.02, z, z + .11, oak_z, .005) for z in (.28, 1.02, 1.72)]
    ps += [tube([(s * .82, -.05, .95), (s * .82, -.09, .97), (s * .82, -.09, 1.13), (s * .82, -.05, 1.15)], .009, iron)]
    for o in ps:
        o.parent = piv
    piv.location, piv.rotation_euler = (x + s * .02, Y0 - .06, .10), (0, 0, math.radians(-s * (24 if s < 0 else 62)))
# 側面の小窓と、壁の貼り紙
gl = emit("winlit", (1, .60, .28), 1.5)
box(X1 - .02, X1 + .005, 6.35, 7.15, 1.35, 1.95, gl)
for a, b, c, d in ((6.30, 6.36, 1.3, 2.0), (7.14, 7.20, 1.3, 2.0), (6.73, 6.77, 1.3, 2.0)):
    box(X1 - .02, X1 + .03, a, b, c, d, oak_z, .004)
for z in (1.30, 1.63, 1.95):
    box(X1 - .02, X1 + .032, 6.28, 7.22, z, z + .05, oak_z, .004)
box(X1, X1 + .07, 6.24, 7.26, 1.35, 1.40, snow_m, .02)
# 通路の灯り
for yy, zz, w in ((6.6, 2.10, 30), (8.2, 1.25, 26)):
    ball((-1.75, yy, zz), .045, emit("b%d" % w, (1, .70, .40), 40), seg=16)
    tube([(-1.75, yy, zz), (-1.75, yy, H)], .006, black)
    point((-1.75, yy, zz - .06), w, (1, .60, .30), .06)

# ---- 入口に立つ制帽の人影（奥の係員） ----
uni = mat("uni", (.012, .016, .030), .9, sheen=.08, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
officer(-1.98, Y0 + .30, .04, uni, mat("skin", (.05, .034, .026), .7), mat("hair", (.010, .010, .013), .7), brass, sit=False, facing=-1, turn=6)

# ---- 郵便ポストと街灯 ----
mailbox(PX, PY, G - .05, red, iron, white, ink, snow_m, turn=-14)
LX, LY = 2.62, 3.0
box(LX - .06, LX + .06, LY - .06, LY + .06, 0, 3.3, post, .012)
tube([(LX, LY, 2.78), (LX - .32, LY - .20, 3.0), (LX - .84, LY - .52, 2.97)], .016, iron)
lx, ly, lz = LX - .86, LY - .53, 2.60
tube([(lx, ly, 2.97), (lx, ly, lz + .1)], .010, iron)
lathe([(.02, .11), (.04, .09), (.10, .05), (.20, -.01), (.204, -.01), (.105, .058), (.045, .10), (.02, .115)], (lx, ly, lz), enamel)
lathe([(0, .125), (.05, .118), (.12, .085), (.20, .02), (.21, 0)], (lx, ly, lz), snow_m)
ball((lx, ly, lz - .01), .040, emit("bulb", (1, .68, .36), 34), seg=16)
point((lx, ly, lz - .07), 84, (1, .60, .29), .045)
ball((LX, LY, 3.32), .10, snow_m, (1, 1, .5), 16)

# ---- 雪原と足跡（出口からポストまで。ポストの前で両足をそろえる） ----
def walk(p, q, bend=0, end=True):
    n = int(math.dist(p, q) / .56)
    dx, dy = (q[0] - p[0]) / n, (q[1] - p[1]) / n
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    out = []
    for i in range(n + (0 if end else 1)):
        s = .085 if i % 2 else -.085
        k = bend * math.sin(math.pi * i / n)
        out.append((p[0] + dx * i + nx * (s + k), p[1] + dy * i + ny * (s + k), math.degrees(math.atan2(dy, dx)) - 90 + random.uniform(-7, 7)))
    return out


pr = walk((-1.5, 4.7), (PX - .14, PY - .52), -.75)
pr += [(PX - .23, PY - .47, -14), (PX - .04, PY - .50, -14)]
pr += walk((3.9, 11.5), (-1.25, 4.95), .3)
snow_field(-5.2, 4.8, -.8, 11.6, G, snow_m, step=.024, prints=pr, drift=.05, depth=.13)
snow_field(-60, 60, -4, 130, G - .05, snow_m, step=.6, drift=.12)
for _ in range(60):                                              # 屋根から落ちた雪の塊
    ball((random.uniform(X1 + .1, X1 + .5), random.uniform(5.0, 9), G + .01), random.uniform(.02, .08), snow_m, (1.2, 1, .7), 10)

# ---- 線路と電柱。比奈の方角へ ----
for i in range(11):
    yy = 11 + i * 10.5
    x = 6.0 - i * .16
    box(x - .10, x + .10, yy - .10, yy + .10, -.2, 6.2, post, .02)
    for z in (5.3, 5.75):
        box(x - .75, x + .75, yy - .05, yy + .05, z, z + .09, post)
        box(x - .75, x + .75, yy - .05, yy + .05, z + .09, z + .13, snow_m)
for u in (-.65, -.35, .35, .65):
    for z in (5.45, 5.90):
        w = []
        for i in range(100):
            t = i / 10
            f = t % 1
            w.append((6.0 - t * .16 + u, 11 + t * 10.5, z - .9 * f * (1 - f)))
        tube(w, .010, black, 2)
for x in (3.5, 4.57):
    tube([(x, 12.2, G + .07), (x - 1.0, 128, G + .07)], .035, iron, 2)
ball((2.4, 118, 2.4), .16, emit("hina", (1, .62, .30), 60), seg=12)     # 比奈の灯

grass = mat("grass", (.20, .14, .07), .9)
for x, y, h in ((-2.6, 1.9, .42), (-2.35, 2.15, .3), (2.35, 1.95, .34), (3.3, 5.4, .5), (3.6, 5.7, .4), (.2, 9.0, .5), (-3.9, 4.0, .45), (3.05, 3.9, .3)):
    dry_grass(x, y, G, grass, 10, h)
stars(1000, emit("star", (.8, .88, 1), 2.6), el=(1, 40))
hills(260, mat("hill", (.010, .015, .027), 1), 17, base=.0)
snowfall(60, (-4, 4, 1.2, 12, .2, 4.4), emit("flake", (.80, .76, .74), .5), (.005, .011), .5)

camera((.95, -1.15, 1.45), (.02, 5.0, 1.33), lens=28, fstop=4.5, focus=(PX, PY - .2, 1.0), roll=.3)
render(sys.argv[1], samples=128, exposure=.75)
