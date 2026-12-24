"""改札口から見た3番ホームの 777M（2026-12-25）。同じ場所の二場面。

  python ticket_gate.py out.png [0240|2359]     （下見は KSR_DRAFT=1）
  0240=扉を開けて待つ 777M と係員 / 2359=発車のあと。台の上に制帽
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

OUT, SCENE = sys.argv[1], (sys.argv[2:] + ["0240"])[0]
GONE = SCENE == "2359"
reset(1225)
world((.007, .014, .036), 1)
moonlight(.55, rot=(70, 0, 62))

oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
oak_y = wood("oak_y", (.05, .022, .010), (.18, .09, .04), .40, "y", coat=.3)
oak_z = wood("oak_z", (.04, .019, .010), (.13, .065, .030), .5, "z", coat=.12)
plaster = mat("plaster", (.46, .41, .31), .92, vary=.32, vary_scale=1.6, bump=.35, bump_scale=30, color2=(.30, .25, .18))
stone = mat("stone", (.15, .14, .125), .42, vary=.55, vary_scale=2.2, bump=.35, bump_scale=24, coat=.25)
iron = mat("iron", (.028, .028, .031), .52, .6, vary=.4, vary_scale=8, bump=.2, bump_scale=70)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .3, coat=.4)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
white = mat("white", (.72, .69, .60), .4, vary=.15, coat=.3)
paper = mat("paper", (.70, .64, .50), .85, vary=.16, vary_scale=8)
ink = mat("ink", (.02, .022, .03), .6)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
uni = mat("uni", (.012, .016, .030), .9, sheen=.08, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
capm = mat("capm", (.018, .022, .036), .7, sheen=.25)
shade = mat("shade", (.10, .065, .045), .7)
knit = mat("knit", (.095, .10, .115), .95, sheen=.3, vary=.25, vary_scale=60, bump=.9, bump_scale=420)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)

XL, XR, YB, H = -2.7, 2.9, -5.2, 3.05
OX0, OX1, OZ = -1.35, 1.75, 2.36                                  # 改札の開口

# 床: 四角い石張り
for i in range(12):
    for j in range(12):
        a, b = XL + i * .47, YB + j * .4334
        z = random.uniform(-.0015, .0015)
        box(a + .003, a + .467, b + .003, b + .4304, -.05, z, stone, .004, 2)
box(XL, XR, YB, .2, -.08, -.045, iron)
for _ in range(60):                                              # 敷居ぎわに吹き込んだ雪
    ball((random.uniform(OX0 + .05, .5), -abs(random.gauss(0, .16)), .002), random.uniform(.008, .03), snow_m, (1.4, 1, .35), 10)

# 壁と開口、腰板、梁
for x0, x1, z0, z1 in ((XL, OX0, 0, H), (OX1, XR, 0, H), (OX0, OX1, OZ, H)):
    box(x0, x1, 0, .14, z0, z1, plaster)
box(XL - .1, XL, YB, .14, 0, H, plaster)
box(XR, XR + .1, YB, .14, 0, H, plaster)
box(XL, XR, YB - .1, YB, 0, H, plaster)
box(XL, XR, YB, .14, H, H + .1, plaster)
for y in (-.9, -2.2, -3.5):
    box(XL, XR, y - .07, y + .07, H - .16, H, oak, .01)
for a, b in ((XL, OX0 - .09), (OX1 + .09, XR)):
    k = a
    while k < b - .01:
        box(k + .001, min(k + .112, b) - .001, -.018, 0, .10, 1.0, oak_z, .003, 2)
        k += .112
    box(a, b, -.03, 0, 0, .10, oak, .004)
    box(a, b, -.04, 0, 1.0, 1.04, oak, .006)
k = YB
while k < 0:
    for x0, x1 in ((XL, XL + .018), (XR - .018, XR)):
        box(x0, x1, k + .001, min(k + .112, 0) - .001, .1, 1.0, oak_z, .003, 2)
    k += .112
for x0, x1 in ((XL, XL + .04), (XR - .04, XR)):
    box(x0, x1, YB, 0, 1.0, 1.04, oak_y, .006)
for x0 in (OX0 - .10, OX1):                                      # 柱と鴨居
    box(x0, x0 + .10, -.05, .19, 0, OZ + .02, oak_z, .010)
box(OX0 - .16, OX1 + .16, -.06, .20, OZ, OZ + .13, oak, .012)
box(OX0, OX1, .0, .18, -.02, .022, stone, .008)

# 「改札口」の琺瑯板
box(-.42, .82, -.095, -.07, OZ + .19, OZ + .47, white, .012)
box(-.40, .80, -.0965, -.094, OZ + .205, OZ + .217, enamel)
text("改 札 口", (.20, -.097, OZ + .35), .185, ink, depth=.001)
for x in (-.36, .76):
    ball((x, -.097, OZ + .43), .008, brass, seg=12)

# 改札の台（右、手前へ伸びる）と柵（左）
BX0, BX1, BY0, BY1, BZ = .60, 1.28, -2.16, -.34, .98
for i in range(4):
    w = (BX1 - BX0 + .08) / 4
    box(BX0 - .04 + i * w + .0008, BX0 - .04 + (i + 1) * w - .0008, BY0 - .05, BY1 + .04, BZ - .038, BZ, oak_y, .005)
for x in (BX0, BX1 - .06):
    for y in (BY0, (BY0 + BY1) / 2 - .03, BY1 - .06):
        box(x, x + .06, y, y + .06, 0, BZ - .038, oak_z, .006)
k = BY0 + .06
while k < BY1 - .07:
    box(BX0 + .014, BX0 + .034, k + .001, min(k + .098, BY1 - .06) - .001, .09, BZ - .06, oak_z, .003, 2)
    k += .098
k = BX0 + .06
while k < BX1 - .07:
    box(k + .001, min(k + .096, BX1 - .06) - .001, BY0 + .014, BY0 + .034, .09, BZ - .06, oak_z, .003, 2)
    k += .096
box(BX0 - .012, BX1, BY0 - .012, BY1, .0, .09, oak_y, .005)
tube([(BX0 - .045, BY0 - .02, BZ - .018), (BX0 - .045, BY1 + .02, BZ - .018)], .012, brass)   # 擦れた真鍮の縁
for y in (-2.1, -1.15, -.2):
    box(-1.05, -.97, y - .04, y + .04, 0, 1.02, oak_z, .010)
    ball((-1.01, y, 1.045), .042, oak_z, (1, 1, .7), 24)
for z in (.93, .52, .15):
    box(-1.035, -.985, -2.1, -.2, z - .025, z + .025, oak_y, .008)
k = -2.0
while k < -.25:
    box(-1.02, -1.0, k, k + .03, .17, .91, oak_z, .004)
    k += .118

# 台の上: 改札鋏、乗車券、手袋。発車のあとは制帽と、手袋が片方
box(.68, .93, -2.06, -1.66, BZ, BZ + .006, mat("felt", (.022, .07, .045), .95, vary=.3, vary_scale=12, bump=.5, bump_scale=300), .003)
if GONE:
    cap(.84, -1.52, BZ + .022, mat("capn", (.012, .017, .038), .85, bump=.3, bump_scale=300), brass, -38, 9)
    box(.76, .92, -1.50, -1.38, BZ, BZ + .036, mat("book3", (.02, .045, .06), .7), .003, rot=(0, 0, -30))
    glove(.81, -1.83, BZ + .006, knit, 196)
else:
    glove(.755, -1.80, BZ + .006, knit, 190)
    glove(.875, -1.86, BZ + .006, knit, 164)
    ticket(.80, -2.025, BZ + .006, 8)
tube([(1.02, -1.98, BZ + .012), (1.06, -1.90, BZ + .018), (1.08, -1.83, BZ + .012)], .007, iron)     # 改札鋏
tube([(1.07, -1.99, BZ + .012), (1.055, -1.90, BZ + .018), (1.03, -1.82, BZ + .012)], .007, iron)
box(.98, 1.20, -1.42, -1.12, BZ, BZ + .03, mat("book", (.10, .02, .02), .7, bump=.3, bump_scale=120), .003, rot=(0, 0, 9))
box(.99, 1.19, -1.41, -1.13, BZ + .03, BZ + .034, paper, rot=(0, 0, 6))

# 台の上の灯り
LX, LY, LZ = .82, -1.55, 2.02
tube([(LX, LY, H), (LX, LY, LZ + .1)], .005, black)
lathe([(.02, .10), (.035, .085), (.09, .05), (.19, 0), (.193, 0), (.095, .056), (.035, .095), (.02, .105)], (LX, LY, LZ), enamel)
ball((LX, LY, LZ + .008), .034, emit("ceilbulb", (1, .66, .36), 22), seg=16)
point((LX, LY, LZ - .035), 40, (1, .64, .36), .05)
point((-1.7, -3.7, 2.6), 34, (1, .62, .34), .15)                 # 待合室側の弱い灯り

# 壁: 柱時計と掲示
wall_clock(-1.98, 0, 1.98, 2 if not GONE else 23, 40 if not GONE else 59, oak, brass, r=.19)


def notice(x0, x1, z0, z1, title, lines, ts, ls, tilt=0):
    box(x0, x1, -.005, -.001, z0, z1, paper, rot=(0, tilt, 0))
    text(title, ((x0 + x1) / 2, -.0065, z1 - ts), ts, ink, depth=.0003)
    for i, s in enumerate(lines):
        text(s, (x0 + .035, -.0065, z1 - ts * 2.3 - i * ls * 1.6), ls, ink, depth=.0002, align="LEFT")
    for x in (x0 + .015, x1 - .015):
        ball((x, -.007, z1 - .014), .006, brass, seg=10)


notice(2.02, 2.62, 1.32, 2.06, "時刻表", ["721M　22:41　比奈", "743M　23:17　比奈", "777M　23:58　比奈"], .075, .047, .7)

# ---- ホーム ----
box(-16, 16, .19, 5.40, -1.1, -.11, snow_m)
random.seed(8)
path = []                                                        # 改札から扉まで、一人分
N = 16 if GONE else 13
for i in range(N):
    y = .62 + i * .315
    path.append((-.18 + .46 * min(1, i / 12) + (.09 if i % 2 else -.09), y, random.uniform(-9, 1)))
fresh = mat("fresh", (.78, .82, .9), .75, bump=.4, bump_scale=30, vary=.08, vary_scale=2.5)
snow_field(-7, 8, .2, 5.28, -.10, fresh, step=.026, prints=[p for p in path if p[1] < 5.1])
box(-16, 16, 5.27, 5.56, -.4, -.035, stone, .012)                # ホームの縁
box(-16, 16, 5.36, 5.45, -.035, -.032, white)
box(-60, 60, 5.6, 160, -1.7, -1.2, snow_m)
for y in (6.55, 7.65):                                           # 線路
    box(-60, 60, y - .03, y + .03, -1.2, -1.06, mat("rail", (.30, .29, .28), .25, 1) if "rail" not in bpy.data.materials else bpy.data.materials["rail"], .008)
for x in (-3.3, 5.2):                                            # ホームの灯り
    box(x - .07, x + .07, 2.93, 3.07, -.1, 3.4, post, .012)
    tube([(x, 3, 3.1), (x + .4, 3, 3.3), (x + .8, 3, 3.27)], .02, iron)
    lathe([(.05, .10), (.23, 0), (.235, 0), (.05, .11)], (x + .8, 3, 3.15), iron)
    ball((x + .8, 3, 3.15), .062, emit("lampm", (1, .66, .34), 30), seg=16)
    point((x + .8, 3, 3.03), 120, (1, .56, .24), .05)

if GONE:
    point((-3.1, 3.5, .55), 42, (1, .60, .28), .04)             # 画面の外、雪の上に置かれた合図灯。足跡に影を付ける
    for x in (-3.6, 2.6):                                        # 向こう側の柵。列車がいないと見える
        box(x - .05, x + .05, 11.95, 12.05, -1.2, .1, post, .01)
    for z in (-.55, -.05):
        tube([(-30, 12, z), (30, 12, z)], .03, post)
    ball((-9.5, 60, 2.2), .14, emit("tail", (1, .05, .02), 60), seg=12)
else:
    train_side(5.72, -6.5, 7.6, -.16)
    officer(1.12, 4.62, -.10, uni, shade, capm, brass, sit=False, facing=1, turn=42)

flake = emit("flake", (.80, .76, .76), .45)
snowfall(260, (-5, 6, .7, 5.4, 0, 4), flake, (.004, .010), .5)
stars(600, emit("star", (.8, .88, 1), 2.2), az=(-50, 50), el=(2, 40))
hills(300, mat("hill", (.010, .014, .024), 1), 26)

camera((-.30, -4.2, 1.62), (.17, .5, 1.22), lens=28.5, fstop=4, focus=(.4, 2.2, 1.0), roll=-.4)
render(OUT, samples=140, exposure=.75)
