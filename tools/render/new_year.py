"""元日の 04:37、3番ホーム（2027-01-01）。日の出より二時間早く、線路の先だけが明るい。

  python new_year.py out.png     （下見は KSR_DRAFT=1。KSR_FONT に Shippori Mincho を渡す）
駅名標の隣駅に「もより」が増えている。足跡は、列車の来ていない線路の側から写真機の前まで一組。
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(101)
dawn_sky(az=2, wide=.36, up=.105, glow=(1.25, .46, .10), low=(.034, .052, .105), high=(.003, .007, .025))
moonlight(.10, rot=(58, 0, 35))

snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
stone = mat("stone", (.20, .195, .18), .82, vary=.55, vary_scale=2.6, bump=.6, bump_scale=22, color2=(.10, .10, .095))
white = mat("white", (.72, .69, .60), .36, vary=.28, vary_scale=4, coat=.35, bump=.05, bump_scale=8)
ink = mat("ink", (.02, .022, .03), .55)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
rust = mat("rust", (.20, .075, .030), .8, vary=.6, vary_scale=30, bump=.4, bump_scale=90)
rail = mat("rail", (.42, .42, .45), .20, 1)
post_m = wood("post", (.040, .024, .015), (.15, .090, .050), .75, "z")
beam = wood("beam", (.040, .024, .015), (.15, .090, .050), .75, "x")
black = mat("black", (.012, .010, .010), .35, coat=.3)
bam = mat("bam", (.13, .27, .075), .30, vary=.45, vary_scale=9, coat=.35, color2=(.23, .27, .10), stretch=(1, 1, .3), bump=.04, bump_scale=60)
cut = mat("cut", (.72, .66, .42), .6, vary=.15, vary_scale=30)
pine_m = mat("pine", (.035, .10, .035), .5, vary=.4, vary_scale=8)
twig = mat("twig", (.11, .06, .03), .85)
straw = mat("straw", (.46, .34, .16), .85, vary=.45, vary_scale=12, bump=.3, bump_scale=160)
rope = mat("rope", (.42, .31, .17), .92, vary=.35, vary_scale=60, bump=.4, bump_scale=300)
paper = mat("paper", (.86, .85, .80), .8)

EDGE = 1.55
G = .10
# 足跡: 線路の側（ホームの縁）から、こちらの正面まで。向きは進む方向
P = [(EDGE - .20, 7.2), (1.18, 6.0), (1.00, 4.9), (.86, 3.9), (.76, 2.75)]
pr, dist, k = [], 0, 0
pts = []
for (x0, y0), (x1, y1) in zip(P, P[1:]):
    n = 40
    pts += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
last = None
for i in range(1, len(pts)):
    dist += math.dist(pts[i], pts[i - 1])
    if last is None or dist - last > .52:
        dx, dy = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
        L = math.hypot(dx, dy)
        s = .085 if k % 2 else -.085
        pr.append((pts[i][0] - dy / L * s, pts[i][1] + dx / L * s, math.degrees(math.atan2(dy, dx)) - 90 + random.uniform(-6, 6)))
        last, k = dist, k + 1
pr += [(.62, 2.26, 174), (.83, 2.24, 187)]                       # 写真機の前で、両足をそろえている

snow_field(-6, EDGE + .02, -1.2, 8.5, G, snow_m, step=.022, prints=pr, drift=.05, depth=.15)
snow_field(-6, EDGE + .02, 8.45, 80, G, snow_m, step=.22, drift=.09)
snow_field(-70, -5.95, -4, 170, -.1, snow_m, step=.7, drift=.3)
box(EDGE - .06, EDGE + .07, -3, 80, -1.1, G + .015, stone, .03)
snow_field(EDGE - .02, 90, -4, 170, -.98, snow_m, step=.55, drift=.10)
for x in (2.75, 3.82):
    tube([(x, -3, -.80), (x, 165, -.80)], .036, rail, 3)
    tube([(x, -3, -.845), (x, 165, -.845)], .044, rust, 3)
for i in range(13):
    yy, x = 7 + i * 12, 5.7
    box(x - .10, x + .10, yy - .10, yy + .10, -1, 6.0, post_m, .02)
    box(x - .75, x + .75, yy - .05, yy + .05, 5.3, 5.39, beam)
    box(x - .75, x + .75, yy - .05, yy + .05, 5.39, 5.43, snow_m)
    for u in (-.65, .65):
        ball((x + u, yy, 5.48), .045, white, (1, 1, 1.4), 12)
for u in (-.65, .65):
    tube([(5.7 + u, 7 + t / 10 * 12, 5.52 - .9 * (t / 10 % 1) * (1 - t / 10 % 1)) for t in range(125)], .011, black, 2)

# 駅名標（左に「もより」、右に「ひな」）
NX, NY = -.98, 3.30
for s in (-1, 1):
    x = NX + s * .82
    box(x - .05, x + .05, NY - .05, NY + .05, -.2, 2.10, post_m, .010)
    ball((x, NY, 2.12), .075, snow_m, (1.1, 1.1, .7), 20)
box(NX - 1.02, NX + 1.02, NY - .085, NY - .05, 1.00, 1.92, white, .014, 4)
for a, b, c, d in ((NX - 1.04, NX + 1.04, .975, 1.005), (NX - 1.04, NX + 1.04, 1.915, 1.945)):
    box(a, b, NY - .095, NY - .04, c, d, beam, .006)
box(NX - .97, NX + .97, NY - .089, NY - .084, 1.27, 1.31, enamel)
text("きさらぎ", (NX, NY - .089, 1.535), .34, ink)
text("ひな", (NX + .66, NY - .089, 1.135), .135, ink)
text("もより", (NX - .62, NY - .089, 1.135), .135, ink)
for x in (NX - .97, NX + .97):
    for z in (1.05, 1.86):
        ball((x, NY - .088, z), .010, rust, (1, .5, 1), 12)
cap_ = snow_field(NX - 1.07, NX + 1.07, NY - .15, NY + .05, 1.945, snow_m, step=.02, drift=.03)
for v in cap_.data.vertices:
    d = min(v.co.x - NX + 1.07, NX + 1.07 - v.co.x, v.co.y - NY + .15, NY + .05 - v.co.y)
    v.co.z += .085 * max(0, min(1, d / .07)) ** .5
md = cap_.modifiers.new("s", "SOLIDIFY")
md.thickness, md.offset = .03, -1

# 注連縄・紙垂・柚子
sp = [(NX - .80 + 1.60 * t, NY - .135, 1.955 - .055 * math.sin(math.pi * t)) for t in [i / 30 for i in range(31)]]
hemp(sp, .026, straw)
hemp([(a, b - .012, c - .006) for a, b, c in sp], .018, straw)
for t in (.16, .38, .62, .84):
    q = sp[round(t * 30)]
    shide(q[0] - .03, q[1] - .03, q[2] - .02, paper, .62)
for i in range(46):
    a = random.uniform(-.5, .5)
    tube([(NX, NY - .15, 1.88), (NX + a * .07, NY - .165, 1.83), (NX + a * .16, NY - .16, 1.90 - random.uniform(.17, .22))], .0022, straw, 1)
yuzu(NX, NY - .19, 1.895, .046)

kadomatsu(NX - 1.02, NY - .42, G - .03, bam, cut, pine_m, twig, straw, rope, snow_m, 1.0, 1)
kadomatsu(NX + 1.04, NY - .46, G - .03, bam, cut, pine_m, twig, straw, rope, snow_m, 1.0, -1)

# ホームの灯
for i, (lx, ly, w) in enumerate(((-2.62, 2.75, 105), (-2.4, 13.5, 110), (-2.4, 25, 110), (-2.4, 38, 110), (-2.4, 52, 110))):
    box(lx - .055, lx + .055, ly - .055, ly + .055, -.2, 3.5, post_m, .012)
    ax = .85 if i == 0 else .8
    H = 2.80 if i == 0 else 3.15
    tube([(lx, ly, H), (lx + ax / 2, ly - .12, H + .21), (lx + ax, ly - .24, H + .13)], .015, iron)
    L = (lx + ax, ly - .24, H - .01)
    lathe([(.02, .11), (.04, .09), (.10, .05), (.20, -.01), (.204, -.01), (.105, .058), (.045, .10), (.02, .115)], L, enamel)
    lathe([(0, .125), (.05, .118), (.12, .085), (.20, .02), (.21, 0)], L, snow_m)
    ball((L[0], L[1], H - .03), .042, emit("lb%d" % i, (1, .68, .36), 34), seg=16)
    point((L[0], L[1], H - .12), w, (1, .60, .29), .05)
for y in [6 + 2.2 * i for i in range(22)]:                          # 柵
    box(-4.05, -3.95, y - .05, y + .05, 0, 1.15, post_m, .01)
    ball((-4, y, 1.17), .07, snow_m, (1, 1, .6), 12)
for z in (.55, .98):
    tube([(-4, 6, z), (-4, 53, z)], .03, post_m)

grass = mat("grass", (.20, .14, .07), .9)
for x, y, h in ((5.2, 4.5, .6), (6.6, 6, .7), (4.9, 9, .5), (7.4, 9, .7), (6.2, 13, .6)):
    dry_grass(x, y, -.96, grass, 12, h)
stars(520, emit("star", (.8, .88, 1), 2.0), el=(13, 50))
hills(420, mat("hill", (.010, .013, .024), 1), 17, half=900, seed=3, base=-9)
snowfall(60, (-3, 4, -.2, 12, .3, 4), emit("flake", (.80, .76, .74), .5), (.004, .009), .4)

point((-.3, -.9, 2.5), 24, (1, .66, .38), .2)                       # 記録係の手燭（画面の外）
camera((.34, -1.30, 1.58), (.02, 3.0, 1.42), lens=26, fstop=5.6, focus=(NX, NY, 1.5), roll=-.2)
render(sys.argv[1], samples=128, exposure=.75)
