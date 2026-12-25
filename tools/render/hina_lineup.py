"""比奈駅のホームで出迎える人の列（2026-12-26 の絵葉書）。47人と、一人分の空き。

  python hina_lineup.py out.png     （下見は KSR_DRAFT=1）。現像のあと単色刷りにする（README 参照）
"""
import random
import sys

import bpy

from kisaragi3d import *

reset(1220)
world((.20, .22, .25), 1)
moonlight(1.5, (1, .86, .68), rot=(66, 0, 150))

snow_m = mat("snow", (.78, .80, .82), .75, bump=.9, bump_scale=26, vary=.12, vary_scale=2.5)
conc = mat("conc", (.20, .195, .18), .8, vary=.5, vary_scale=3, bump=.4, bump_scale=30)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
iron = mat("iron", (.03, .03, .033), .5, .5, bump=.1)
white = mat("white", (.75, .73, .66), .45, vary=.15)
black = mat("black", (.012, .012, .014), .5)
clap = wood("clap", (.14, .11, .085), (.34, .27, .20), .8, "x")
rail = mat("rail", (.30, .29, .28), .25, 1)
glow = emit("glow", (1, .74, .44), 2.2)
skin = mat("skin", (.17, .13, .105), .85)
hair = mat("hair", (.010, .010, .011), .8)
coats = [mat("c%d" % i, c, .92, vary=.3, vary_scale=14, bump=.3, bump_scale=160) for i, c in enumerate(((.022, .023, .028), (.05, .04, .03), (.03, .035, .034), (.075, .068, .06), (.015, .015, .018)))]

box(-40, 60, 0, 6.0, -1.1, 0, conc)
box(-40, 60, .55, 6.0, 0, .05, snow_m, .02)
box(-40, 60, -.06, .04, -.12, .015, conc, .01)
box(-60, 90, -40, 0, -1.7, -1.12, snow_m)
for y in (-1.35, -2.45):
    box(-60, 90, y - .03, y + .03, -1.12, -.97, rail, .008)
for i in range(110):
    box(-20 + i * .62, -19.78 + i * .62, -2.95, -.85, -1.14, -1.09, post, .01)

k = 0
for i in range(48):
    if i == 7:                                                   # 一人分の空き
        continue
    x = -5.2 + i * .62 + (.25 if i > 7 else 0)
    c = random.choice(coats)
    parts, _ = officer(x + random.uniform(-.03, .03), .98 + random.uniform(-.05, .05), .05, c, skin, hair, iron, sit=False, facing=-1, turn=random.uniform(-7, 7), bow=random.uniform(0, .03))
    parts[0].parent.scale = [random.uniform(.92, 1.04)] * 3
    hat = random.random()
    for o in parts[-3:] if hat > .28 else []:                     # 制帽は二割ほど。あとはたいてい中折れ帽
        o.hide_render = True
    if hat > .4:
        lathe([(.165, .012), (.16, .004), (.105, .010), (.104, .07), (.092, .118), (.05, .128), (0, .112)], (0, .04, 1.595), hair).parent = parts[0].parent
    k += 1
print("人数", k)

# 駅舎: 下見板張り、灯った窓、雪の載った庇
box(-9, 34, 5.2, 5.5, 0, 3.4, clap)
for j in range(17):
    box(-9, 34, 5.17, 5.2, .2 * j, .2 * j + .012, black)
for i in range(13):
    x = -7.6 + i * 3.2
    box(x, x + 1.5, 5.15, 5.19, 1.0, 2.25, glow)
    for q in (0, .5, 1.0, 1.5):
        box(x + q - .025, x + q + .025, 5.10, 5.17, .98, 2.27, white)
    for z in (1.0, 1.62, 2.25):
        box(x, x + 1.5, 5.10, 5.17, z - .025, z + .025, white)
box(-10, 35, 2.6, 6.4, 3.40, 3.52, post)
box(-10, 35, 2.55, 6.4, 3.52, 3.74, snow_m, .06, 4)
for i in range(12):
    x = -8.8 + i * 3.7
    box(x - .07, x + .07, 2.73, 2.87, 0, 3.4, post, .01)
sx, sy = 3.2, 2.5
for d in (-.95, .95):
    box(sx + d - .05, sx + d + .05, sy - .05, sy + .05, 0, 3.05, post, .01)
box(sx - 1.15, sx + 1.15, sy - .06, sy + .02, 2.05, 3.0, white, .01)
text("ひ な", (sx, sy - .065, 2.66), .44, black)
text("きさらぎ", (sx - .66, sy - .065, 2.19), .13, black)
box(sx - 1.15, sx + 1.15, sy - .064, sy - .058, 2.31, 2.345, black)
hills(260, mat("hill", (.16, .17, .19), 1), 40)

camera((-6.3, -5.6, 1.15), (1.6, 1.0, 1.02), lens=30, fstop=5.6, focus=(-1.5, 1, 1), roll=-.3)
render(sys.argv[1], w=1440, h=936, samples=110, exposure=1.15)
