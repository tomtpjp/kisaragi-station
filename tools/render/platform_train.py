"""雪の3番ホームに停車中の 777M を、ホームの端から（2026-12-23）。窓という窓に人影。

  python platform_train.py out.png     （下見は KSR_DRAFT=1 を付ける）
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(1223)
world((0.008, 0.015, 0.036), 1)
moonlight(.22)

snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
trod = mat("trod", (.42, .43, .46), .6, vary=.5, vary_scale=6, bump=.7, bump_scale=22)
conc = mat("conc", (.17, .165, .16), .8, vary=.4, vary_scale=3, bump=.3, bump_scale=30)
green = mat("green", (.035, .085, .065), .3, vary=.3, vary_scale=3, coat=.5, bump=.04, bump_scale=9)
cream = mat("cream", (.55, .46, .30), .32, vary=.25, vary_scale=3, coat=.5, bump=.04, bump_scale=9)
iron = mat("iron", (.03, .03, .033), .5, .5, bump=.1)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
white = mat("white", (.75, .73, .66), .45, vary=.12)
black = mat("black", (.012, .012, .014), .5)
inside = mat("inside", (.62, .40, .20), .7)
lampm = emit("lamp", (1, .66, .34), 34)
bulb = emit("bulb", (1, .66, .34), 10)
dim = emit("dim", (1, .40, .12), 1.1)

# ホーム（左）: 縁の白線と、除雪された細い通り道
box(-14, 0, -4, 95, -1.05, -.02, conc)
box(-14, -4.0, -4, 95, -.02, .10, snow_m, .03)
box(-4.1, -.62, 13, 95, -.02, .10, snow_m, .03)
box(-4.1, -.62, -4, .3, -.02, .10, snow_m)
box(-.62, -.12, -4, 95, -.02, .025, trod, .01)
box(-.5, -.34, -4, 95, .025, .029, white)
box(-.1, 0.04, -4, 95, -.1, .02, conc, .015)
box(-60, 60, -10, 140, -1.5, -1.12, snow_m)
random.seed(5)
for _ in range(120):                                # 縁に残った雪の塊
    y = random.uniform(-1, 26)
    ball((-.64 + random.gauss(0, .05), y, .07), random.uniform(.03, .09), snow_m, (1, 1.5, .6), 10)

# 足跡: 三つ目の扉の前まで続き、そこで終わる
steps = [(-1.42 + .03 * i ** .9 + (.095 if i % 2 else -.095), 1.35 + .33 * i, random.uniform(-9, 4)) for i in range(30)]
snow_field(-4.05, -.60, .25, 13.1, .10, snow_m, prints=steps)

# 777M
X0, X1 = .14, 2.95
glass = window_glass(reflect=.22, frost=.28)
coats = [mat("c%d" % i, c, .9) for i, c in enumerate(((.02, .022, .03), (.04, .03, .022), (.022, .03, .028), (.05, .045, .04)))]
skin = mat("skin", (.18, .12, .09), .8)
hair = mat("hair", (.008, .008, .009), .7)
wb, wt = 1.02, 1.80
for car in range(4):
    a0 = 1.9 + car * 20.4 - 7
    a1 = a0 + 19.6
    doors = [a0 + 1.5, a0 + 9.3, a1 - 2.5]
    wins = []
    y = a0 + .5
    while y < a1 - 1.0:
        d = [q for q in doors if y + .98 > q - .12 and y < q + 1.12]
        if d:
            y = d[0] + 1.2
            continue
        wins.append((y, y + .82))
        y += .98
    # 側板（窓と扉をよけて張る）
    box(X0, X0 + .05, a0, a1, -.12, wb - .06, green, .01)
    box(X0, X0 + .05, a0, a1, wb - .06, wb, cream)
    box(X0, X0 + .05, a0, a1, wt, 2.22, cream)
    ed = [a0] + sorted(e for w in wins + [(q, q + 1.0) for q in doors] for e in w) + [a1]
    for p, q in zip(ed[::2], ed[1::2]):
        if q - p > .01:
            box(X0, X0 + .05, p, q, wb, wt, cream)
    for z in (.93, .3, 1.9):
        tube([(X0 - .004, a0 + .03, z), (X0 - .004, a1 - .03, z)], .011, green if z < 1 else cream)
    for p, q in wins:
        pane([(X0 + .035, p, wb), (X0 + .035, q, wb), (X0 + .035, q, wt), (X0 + .035, p, wt)], glass)
        box(X0 + .012, X0 + .05, p, q, 1.40, 1.43, post)
        for u, w_ in ((p, p + .025), (q - .025, q)):
            box(X0 + .005, X0 + .05, u, w_, wb, wt, post)
        box(X0 - .02, X0 + .03, p - .03, q + .03, wb - .03, wb, cream, .006)
        box(X0 - .024, X0 + .02, p - .02, q + .02, wb - .002, wb + .02, snow_m, .008)
    for q in doors:
        box(X0 + .02, X0 + .06, q, q + 1.0, .02, wb, green, .01)
        for u in (q, q + .72):
            box(X0 + .02, X0 + .06, u, u + .28, wb, wt, green)
        pane([(X0 + .04, q + .28, wb), (X0 + .04, q + .72, wb), (X0 + .04, q + .72, wt), (X0 + .04, q + .28, wt)], glass)
        tube([(X0 - .03, q + .1, .75), (X0 - .03, q + .1, 1.35)], .014, mat("br", (.6, .42, .18), .3, 1))
        box(X0 - .16, X0 + .02, q - .02, q + 1.02, -.10, -.06, iron, .006)
    # 屋根
    sec = [(X0 + .0 + (X1 - X0) * (1 - math.cos(t)) / 2, 2.2 + .5 * math.sin(t)) for t in [math.pi * k / 24 for k in range(25)]]
    n = len(sec)
    vs = [(x, y_, z) for y_ in (a0, a1) for x, z in sec]
    mesh(vs, [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], iron, True)
    top = [(x, z + .07) for x, z in sec[3:-3]]
    m_ = len(top)
    vs = [(x, y_, z) for y_ in (a0 + .05, a1 - .05) for x, z in top]
    mesh(vs, [(i, i + 1, i + 1 + m_, i + m_) for i in range(m_ - 1)], snow_m, True, .1)
    for y_ in [a0 + 2.4 + 3.6 * j for j in range(5)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=.24, location=(1.55, y_, 2.86))
        bpy.context.object.data.materials.append(iron)
    # 内装・乗客・灯り
    box(X1 - .1, X1, a0, a1, -.1, 2.25, inside)
    box(X0 + .06, X1, a0, a1, -.06, .0, post)
    for e in (a0, a1 - .05):
        box(X0, X1, e, e + .05, -.1, 2.25, iron)
    box(X0 + .1, X1 - .1, a0 + .3, a1 - .3, -.95, -.2, black)
    if car < 3:
        for y_ in [a0 + 1.6 + 2.4 * j for j in range(8)]:
            off = (car == 0 and 11 < y_ < 13)
            ball((1.55, y_, 2.36), .1, dim if off else bulb, (1, 1, .6), 16)
            if not off:
                point((1.55, y_, 2.2), 60, (1, .66, .34), .1)
        for j, (p, q) in enumerate(wins):
            empty = car == 0 and j == 9             # 一席だけ空いている窓
            box(X0 + .1, X0 + 1.0, q - .16, q - .04, .45, 1.22, mat("seat", (.22, .02, .025), .9) if j == 0 and car == 0 else bpy.data.materials["seat"], .05)
            if not empty:
                hgt = random.uniform(.93, 1.05)
                person(X0 + .33, q - .36, .60, random.choice(coats), skin, hair, facing=-1, hat=random.random() < .3, h=hgt, tilt=random.uniform(-.05, .05))
            if random.random() < .7:
                person(X0 + .82, q - .36, .60, random.choice(coats), skin, hair, facing=-1, hat=random.random() < .3, h=random.uniform(.95, 1.05))

# 行先札
box(X0 - .03, X0 - .01, 5.45, 6.2, .50, .70, white, .005)
text("777M　比 奈", (X0 - .032, 5.825, .60), .115, black, rot=(90, 0, -90))

# ホームの灯り・上屋なし・駅名標・柵
for i, y in enumerate((-1.2, 8.8, 18.2, 27.6, 37, 46.4)):
    x = -2.9
    box(x - .07, x + .07, y - .07, y + .07, 0, 3.7, post, .012)
    tube([(x, y, 3.45), (x + .5, y, 3.68), (x + .95, y, 3.66)], .02, iron)
    bpy.ops.mesh.primitive_cone_add(radius1=.23, radius2=.05, depth=.14, location=(x + .95, y, 3.6))
    bpy.context.object.data.materials.append(iron)
    ball((x + .95, y, 3.52), .062, lampm, seg=16)
    point((x + .95, y, 3.42), 170, (1, .56, .24), .05)
    ball((x, y, 3.73), .12, snow_m, (1, 1, .5), 16)
sx, sy = -3.7, 6.6
for d in (-.85, .85):
    box(sx + d - .05, sx + d + .05, sy - .05, sy + .05, 0, 2.05, post, .01)
box(sx - 1, sx + 1, sy - .06, sy + .02, 1.0, 1.85, white, .01)
box(sx - 1, sx + 1, sy - .064, sy - .058, 1.2, 1.235, mat("band", (.05, .16, .12), .5))
text("きさらぎ", (sx, sy - .065, 1.56), .36, black)
text("やみ", (sx - .68, sy - .065, 1.1), .1, black)
text("ひな", (sx + .68, sy - .065, 1.1), .1, black)
box(sx - 1.03, sx + 1.03, sy - .1, sy + .07, 1.85, 1.94, snow_m, .04, 4)
for y in [2 + 2.2 * i for i in range(26)]:
    box(-6.05, -5.95, y - .05, y + .05, 0, 1.05, post, .01)
for z in (.5, .95):
    tube([(-6, 0, z), (-6, 60, z)], .03, post)

# 奥の係員: 灯りの下に立って、車窓を見ている
person(-1.7, 18.6, .1, mat("uni", (.015, .02, .035), .8), skin, hair, facing=1, hat=True, sit=False, h=1.0)

# 前照灯は写さない。遠くの赤い尾灯だけ
ball((-.6, 90, 3.4), .13, emit("red", (1, .04, .02), 60), seg=12)

flake = emit("flake", (.80, .74, .72), .5)
snowfall(330, (-7, 1, 2.2, 32, 0.1, 5), flake, (.006, .014), .8)
snowfall(7, (-1.6, .1, .7, 1.7, .9, 2.4), flake, (.004, .008), .4)

stars(700, emit("star", (.8, .88, 1), 2.2))
hills(300, mat("hill", (.010, .014, .024), 1), 26)

camera((-1.72, -.55, 1.66), (-.80, 9.5, 1.40), lens=27, fstop=2.8, focus=(.14, 6.0, 1.4), roll=.5)
render(sys.argv[1], samples=72, exposure=.6)
