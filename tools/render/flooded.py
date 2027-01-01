"""初夢の3番ホーム（2027-01-02）。線路に水が張り、到着していない 777M が、水の上にだけ停まっている。

  python flooded.py out.png     （下見は KSR_DRAFT=1。KSR_FONT に Shippori Mincho を渡す）
列車は train_side() で組み、visible_camera を切る（カメラには見えず、水の映り込みにだけ写る）。
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(102)
night_sky(low=(.046, .082, .150), high=(.003, .007, .026), strength=1.0)
moonlight(.55, rot=(52, 0, 28))

W = -.30                                                           # 水面の高さ（ホームの床が 0）
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
stone = mat("stone", (.27, .26, .24), .82, vary=.55, vary_scale=2.6, bump=.6, bump_scale=22, color2=(.10, .10, .095))
white = mat("white", (.74, .71, .62), .36, vary=.25, vary_scale=4, coat=.35, bump=.05, bump_scale=8)
ink = mat("ink", (.02, .022, .03), .55)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
post_m = wood("post", (.040, .024, .015), (.15, .090, .050), .75, "z")
beam = wood("beam", (.040, .024, .015), (.15, .090, .050), .75, "x")
plank = wood("plank", (.055, .030, .017), (.20, .115, .06), .65, "x")
linen = mat("linen", (.80, .78, .72), .9, sheen=.3, bump=.35, bump_scale=70, vary=.10, vary_scale=6)

ar = bpy.data.lights.new("sky", "AREA")                               # 月の側からの青い空あかり
ar.energy, ar.color, ar.shape, ar.size, ar.size_y = 900, (.42, .60, 1), "RECTANGLE", 14, 5
ao = bpy.data.objects.new("sky", ar)
bpy.context.collection.objects.link(ao)
ao.location = (-7, -16, 7)
ao.rotation_euler = (Vector((2, 1, 1)) - Vector(ao.location)).to_track_quat("-Z", "Y").to_euler()
ao.visible_glossy = ao.visible_camera = False

# ---- 水の上にだけ停まっている列車 ----
before = set(bpy.data.objects)
train_side(0, -15, 27, 2.1, people=False)
rnd = random.Random(22)
skin, hair = mat("skin", (.30, .20, .15), .8), mat("hair", (.010, .009, .010), .7)
coats = [mat("coat%d" % i, c, .9) for i, c in enumerate(((.05, .055, .075), (.10, .075, .05), (.055, .075, .07), (.12, .11, .095)))]
wx = [2.1 - .30 - .41 - .98 * i for i in range(14)] + [2.1 + .92 + .30 + .41 + .98 * i for i in range(20)]
for k, x in enumerate(sorted(wx)):                                  # 窓ぎわで眠っている人。頭は硝子のほうへ傾く
    if rnd.random() < .82:
        t = rnd.choice((-1, 1)) * rnd.uniform(.10, .22)
        person(x + rnd.uniform(-.12, .12), .31, rnd.uniform(-.14, -.04), rnd.choice(coats), skin, hair, facing=1, hat=rnd.random() < .2, sit=False, tilt=t)
ghost = set(bpy.data.objects) - before
for o in ghost:
    o.visible_camera = False

# ---- 水面 ----
PX, PY = -1.62, -5.62                                                # 手前に浮かぶ枕
wm = lake(ripples=[(PX, PY, .38, .06)], calm=2.2)
mesh([(-400, -60, W), (400, -60, W), (400, 500, W), (-400, 500, W)], [(0, 1, 2, 3)], wm)

# ---- 3番ホーム（向こう側） ----
E = 3.15
box(-40, 70, E, E + .30, -1.5, .0, stone, .02)
box(-40, 70, E + .25, 9.5, -1.5, -.02, stone)
snow_field(-40, 70, E + .12, 9.6, .07, snow_m, step=.14, drift=.07)
snow_lip(-18, 40, E, .085, snow_m)
icicles(-14, 30, E - .01, -.02, mat("ice", (.55, .68, .82), .08, coat=.6), 150, size=(.03, .15))

# 駅名標
NX, NY, S = .10, 3.95, 1.85
for s in (-1, 1):
    x = NX + s * .84 * S
    box(x - .06, x + .06, NY - .06, NY + .06, 0, 2.25, post_m, .010)
    ball((x, NY, 2.27), .09, snow_m, (1.1, 1.1, .7), 20)
Z = .78
box(NX - 1.02 * S, NX + 1.02 * S, NY - .10, NY - .06, Z, Z + .92 * S, white, .014, 4)
for c in (Z - .02, Z + .92 * S):
    box(NX - 1.04 * S, NX + 1.04 * S, NY - .115, NY - .05, c - .015, c + .03, beam, .006)
box(NX - .97 * S, NX + .97 * S, NY - .104, NY - .099, Z + .27 * S, Z + .31 * S, enamel)
text("きさらぎ", (NX, NY - .104, Z + .60 * S), .38 * S, ink)
text("ひな", (NX + .68 * S, NY - .104, Z + .135 * S), .15 * S, ink)
text("もより", (NX - .64 * S, NY - .104, Z + .135 * S), .15 * S, ink)
c_ = snow_field(NX - 1.07 * S, NX + 1.07 * S, NY - .18, NY + .06, Z + .92 * S + .03, snow_m, step=.03, drift=.03)
for v in c_.data.vertices:
    d = min(v.co.x - NX + 1.07 * S, NX + 1.07 * S - v.co.x, v.co.y - NY + .18, NY + .06 - v.co.y)
    v.co.z += .11 * max(0, min(1, d / .08)) ** .5
md = c_.modifiers.new("s", "SOLIDIFY")
md.thickness, md.offset = .03, -1

point((NX - .6, NY - 1.3, 2.9), 45, (1, .66, .36), .08)
# 灯と、長椅子と、柵
for i, lx in enumerate((-9.2, -2.75, 4.6, 10.5, 17.5, 25, 33, 42)):
    ly, H = 5.1, 3.15
    box(lx - .06, lx + .06, ly - .06, ly + .06, 0, 3.55, post_m, .012)
    tube([(lx, ly, H), (lx + .02, ly - .45, H + .21), (lx + .02, ly - .9, H + .13)], .016, iron)
    L = (lx + .02, ly - .9, H - .01)
    lathe([(.02, .11), (.04, .09), (.10, .05), (.22, -.01), (.224, -.01), (.105, .058), (.045, .10), (.02, .115)], L, enamel)
    lathe([(0, .135), (.05, .128), (.12, .09), (.20, .025), (.23, 0)], L, snow_m)
    ball((L[0], L[1], H - .03), .048, emit("lb%d" % i, (1, .68, .36), 40), seg=16)
    point((L[0], L[1], H - .13), 135, (1, .60, .29), .05)
slat_bench(6.2, 8.2, 5.2, plank, iron)
box(6.15, 8.25, 4.98, 5.40, .44, .49, snow_m, .025, 4)
for i in range(60):
    x = -20 + i * 1.5
    box(x - .05, x + .05, 8.35, 8.45, 0, 1.15, post_m, .01)
    ball((x, 8.4, 1.17), .07, snow_m, (1, 1, .6), 10)
for z in (.55, .98):
    tube([(-20, 8.4, z), (70, 8.4, z)], .03, post_m)
# 電柱が、水の中を遠くまで
for i in range(9):
    x, y = 15 + i * 15, -2.2 + i * .4
    box(x - .10, x + .10, y - .10, y + .10, -1, 5.6, post_m, .02)
    box(x - .05, x + .05, y - .75, y + .75, 5.0, 5.09, beam)

# ---- 手前に浮かぶ枕（濡れていない） ----
pillow(PX, PY, W - .035, linen, L=.56, D=.37, turn=-16, tip=(3, -2))

stars(1500, emit("star", (.8, .88, 1), 2.6), az=(-60, 100), el=(2, 60))
box(-40, 70, E - .004, E + .01, W - .1, W + .10, mat("wet", (.05, .055, .045), .25, vary=.5, vary_scale=5, bump=.5, bump_scale=18))   # 水際の濡れた跡
for i in range(40):                                                 # 石の継ぎ目
    box(-20 + i * 1.2, -19.985 + i * 1.2, E - .003, E + .01, W, -.0, mat("joint", (.03, .03, .03), .9) if i == 0 else bpy.data.materials["joint"])
hills(420, mat("hill", (.010, .016, .030), 1), 20, half=900, seed=5, base=-9)

real = [o for o in bpy.data.objects if o not in ghost and o.type != "LIGHT"]
a2 = bpy.data.lights.new("sky2", "AREA")                              # 空あかりをもう一つ。こちらは本物のホームだけを照らす
a2.energy, a2.color, a2.shape, a2.size, a2.size_y = 620, (.45, .62, 1), "RECTANGLE", 14, 5
a3 = bpy.data.objects.new("sky2", a2)
bpy.context.collection.objects.link(a3)
a3.location, a3.rotation_euler = ao.location, ao.rotation_euler
a3.visible_glossy = a3.visible_camera = False
light_only(a3, real)

camera((-4.2, -8.0, W + 1.30), (.75, 2.4, W + .02), lens=26, fstop=8, focus=(0, 2, 0), roll=0)
render(sys.argv[1], samples=128, exposure=.75)
