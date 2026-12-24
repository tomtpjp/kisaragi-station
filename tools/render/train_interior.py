"""777M 3号車の車内（2026-12-23）。座席は無人、窓の映り込みだけが満席。

  python train_interior.py out.png [7a]     （7a=7A 席の寄り、2026-12-25。下見は KSR_DRAFT=1 を付ける）
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

SEAT = sys.argv[2:] == ["7a"]
reset(23)
world((0.003, 0.006, 0.014), 1)

W = 1.36          # 車内の半幅
Y0, Y1 = -5.6, 9.75
wood = mat("wood", (0.23, 0.105, 0.042), 0.34, vary=0.55, vary_scale=5, stretch=(1, 0.35, 7), coat=0.5, bump=0.08, bump_scale=30)
dark = mat("darkwood", (0.095, 0.04, 0.018), 0.36, vary=0.4, vary_scale=6, stretch=(1, 1, 1), coat=0.4)
cream = mat("cream", (0.62, 0.55, 0.41), 0.5, vary=0.16, vary_scale=2.2, bump=0.05, bump_scale=60, coat=0.15)
floor_m = mat("floor", (0.115, 0.075, 0.045), 0.33, vary=0.62, vary_scale=5, stretch=(9, 0.6, 1), bump=0.16, bump_scale=16, coat=0.15)
velvet = mat("velvet", (0.27, 0.017, 0.022), 0.85, vary=0.38, vary_scale=7, bump=0.28, bump_scale=240, sheen=0.55)
linen = mat("linen", (0.76, 0.72, 0.63), 0.9, vary=0.08, bump=0.3, bump_scale=170)
brass = mat("brass", (0.62, 0.41, 0.15), 0.27, 1.0, vary=0.3, vary_scale=14)
iron = mat("iron", (0.03, 0.03, 0.032), 0.5, 0.6)
ink = mat("ink", (0.02, 0.018, 0.016), 0.6)
plate = mat("plate", (0.72, 0.68, 0.56), 0.35, vary=0.1)
globe = emit("globe", (1, 0.66, 0.34), 9)
globe_dim = emit("globe2", (1, 0.45, 0.16), 0.7)

# 床・通路の敷物の擦れ・天井（丸屋根）
box(-W, W, Y0, Y1, -0.05, 0, floor_m)
for i in range(-9, 10):
    box(i * 0.145 - 0.0015, i * 0.145 + 0.0015, Y0, Y1, 0, 0.0008, ink)
sect = [(-W, 1.86)] + [(-W * math.cos(t), 1.92 + 0.42 * math.sin(t)) for t in [math.pi * k / 28 for k in range(1, 28)]] + [(W, 1.86)]
v = [(x, y, z) for y in (Y0, Y1) for x, z in sect]
k = len(sect)
mesh(v, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], cream, smooth=True)
for y in [Y0 + 0.92 * i for i in range(17)]:       # 天井の押さえ縁
    tube([(x * 0.995, y, z - 0.006) for x, z in sect[1:-1]], 0.009, cream)
for x in (-0.62, 0.62):
    tube([(x, Y0, 2.29), (x, Y1, 2.29)], 0.008, cream)

# 側壁と窓
ZB, ZT = 0.8, 1.62
wins = [(1.02, 2.18)] + [(3.32 + 0.98 * i, 4.14 + 0.98 * i) for i in range(6)] + [(-0.3 - 0.98 * i, 0.52 - 0.98 * i) for i in range(5)]
wins.sort()
glass = window_glass(frost=0.75, reflect=3.4)
for s in (-1, 1):
    x0, x1 = sorted((s * W, s * (W + 0.09)))
    box(x0, x1, Y0, Y1, 0, ZB, wood)
    box(x0, x1, Y0, Y1, ZT, 1.9, wood)
    edges = [Y0] + [e for a_, b_ in wins for e in (a_, b_)] + [Y1]
    for a_, b_ in zip(edges[::2], edges[1::2]):
        box(x0, x1, a_, b_, ZB, ZT, wood)
        if b_ - a_ < 0.4:
            box(s * (W - 0.012), s * W, (a_ + b_) / 2 - 0.05, (a_ + b_) / 2 + 0.05, ZB, ZT + 0.2, dark, 0.004)
    for a_, b_ in wins:
        xi, xo = s * (W - 0.018), s * (W + 0.03)
        lo, hi = min(xi, xo), max(xi, xo)
        for (p, q, r, t) in ((a_ - .03, b_ + .03, ZT - .012, ZT + .035), (a_ - .03, a_ + .022, ZB, ZT), (b_ - .022, b_ + .03, ZB, ZT), (a_, b_, 1.2, 1.232)):
            box(lo, hi, p, q, r, t, dark, 0.005)
        box(min(s * (W - 0.075), xo), max(s * (W - 0.075), xo), a_ - .05, b_ + .05, ZB - 0.03, ZB + 0.012, dark, 0.008)
        gx = s * (W + 0.02)
        pane([(gx, a_, ZB), (gx, b_, ZB), (gx, b_, ZT), (gx, a_, ZT)], glass)
        for yy in (a_ + 0.12, b_ - 0.12):         # 窓のつまみ
            box(min(s * (W - .03), xi), max(s * (W - .03), xi), yy - .025, yy + .025, 1.236, 1.254, brass, 0.004)
    box(min(s * (W - .02), s * W), max(s * (W - .02), s * W), Y0, Y1, 0, 0.13, dark, 0.006)
    box(min(s * (W - .02), s * W), max(s * (W - .02), s * W), Y0, Y1, 1.84, 1.885, dark, 0.006)
    # 網棚
    for dx, dz in ((.06, 1.70), (.13, 1.695), (.20, 1.69), (.27, 1.70), (.31, 1.735)):
        tube([(s * (W - dx), Y0, dz), (s * (W - dx), Y1, dz)], 0.0075 if dx < .3 else 0.012, brass)
    for i in range(16):
        y = Y0 + 0.4 + 0.98 * i
        tube([(s * W, y, 1.66), (s * (W - .15), y, 1.672), (s * (W - .31), y, 1.735)], 0.011, brass)

# 奥の仕切りと扉
box(-W, W, Y1, Y1 + .06, 0, 2.4, wood)
box(-0.43, 0.43, Y1 - .03, Y1, 0, 1.98, dark, 0.008)
box(-0.36, 0.36, Y1 - .05, Y1 - .02, 0.02, 1.92, wood, 0.008)
box(-0.24, 0.24, Y1 - .06, Y1 - .045, 0.98, 1.72, dark, 0.006)
pane([(-.2, Y1 - .064, 1.02), (.2, Y1 - .064, 1.02), (.2, Y1 - .064, 1.68), (-.2, Y1 - .064, 1.68)], mat("night", (.004, .006, .012), .05))
ball((0.29, Y1 - .085, 0.95), 0.026, brass)
box(-0.17, 0.17, Y1 - .05, Y1 - .03, 2.04, 2.16, plate, 0.004)
text("３ 号 車", (0, Y1 - .055, 2.1), 0.085, ink)
for s in (-1, 1):
    box(s * .86 - .16, s * .86 + .16, Y1 - .02, Y1, 1.2, 1.62, plate, 0.004)
    for j in range(5):
        box(s * .86 - .12, s * .86 + .12, Y1 - .024, Y1 - .019, 1.27 + j * .06, 1.276 + j * .06, ink)


def seat(cx, y, s):
    """二人掛け。y は背ずりの面、手前(-y)向き。s=-1 が左列。"""
    for i in (-1, 1):
        x = cx + i * 0.245
        o = box(x - .238, x + .238, y - .5, y + .02, .285, .45, velvet, 0.055, 5, rot=(-3, 0, 0))
        b = box(x - .236, x + .236, y - .02, y + .12, .40, 1.10, velvet, 0.055, 5, rot=(-9, 0, 0))
        for q in (o, b):                           # 詰め物のへたり
            d = q.modifiers.new("sub", "SUBSURF")
            d.levels = d.render_levels = 2
        for z in (.60, .73, .86):                  # 背ずりの縫い目
            yy = y - .029 + (z - .75) * .158
            tube([(x - .19, yy, z), (x, yy - .003, z - .004), (x + .19, yy, z)], 0.0035, velvet)
        n = 10                                     # 白い枕カバー
        vs, fs = [], []
        for r in range(7):
            z = .86 + r * .042
            for c in range(n + 1):
                u = c / n
                yy = y - .040 + (z - .75) * .158 + (.03 if r == 6 else 0) + (.012 if c in (0, n) else 0)
                vs.append((x - .2 + .4 * u, yy + .003 * math.sin(u * 17 + r + cx * 9), z + (.006 * math.sin(u * 9 + y * 3) if r == 0 else 0)))
        for r in range(6):
            for c in range(n):
                q = r * (n + 1) + c
                fs.append((q, q + 1, q + n + 2, q + n + 1))
        mesh(vs, fs, linen, smooth=True, solid=.004)
    box(cx - .47, cx + .47, y - .42, y + .06, .07, .29, iron, 0.01)
    ax = cx - s * 0.515                            # 通路側の肘掛け
    box(ax - .024, ax + .024, y - .46, y + .08, .6, .64, dark, 0.014, 4)
    box(ax - .02, ax + .02, y - .43, y + .1, .1, .61, wood, 0.012)
    hx = cx - s * .43
    tube([(hx - .06, y + .12, 1.10), (hx - .05, y + .115, 1.17), (hx + .05, y + .115, 1.17), (hx + .06, y + .12, 1.10)], 0.012, brass)


rows = [2.05] + [3.95 + 0.94 * i for i in range(6)] + [-0.1 - 0.94 * i for i in range(5)]
coats = [mat("coat%d" % i, c, .9) for i, c in enumerate(((.10, .11, .14), (.17, .13, .10), (.10, .13, .12), (.22, .21, .19), (.16, .07, .08)))]
skin = mat("skin", (.55, .42, .34), .7)
hair = mat("hair", (.012, .011, .012), .6)
ghosts = []
for y in rows:
    for s in (-1, 1):
        if y > 0.5:
            seat(s * .82, y, s)
        for i in (-1, 1):
            x = s * .82 + i * .245
            if y == rows[0] and s == -1 and i == -1:
                continue                           # 7A だけは映り込みも空いている
            ghosts += person(x, y - .17, .45, random.choice(coats), skin, hair, hat=random.random() < .3,
                             h=random.uniform(.93, 1.06), tilt=random.uniform(-.05, .05))
if SEAT:                                           # 7A の映り込みにだけ、制帽の係員
    parts, _ = officer(-1.09, 1.90, .45, mat("uni", (.03, .038, .065), .9), mat("shade", (.10, .065, .045), .7), mat("capm", (.022, .027, .045), .7), brass, sit=True, facing=-1)
    ghosts += parts
only_reflection(ghosts)

# 柚子（7A）
yz = mat("yuzu", (.95, .58, .03), .38, vary=.25, vary_scale=14, bump=.7, bump_scale=55)
zy = 0
if SEAT:                                           # たたんだ毛布の上に置く
    zy = .10
    wool = mat("wool", (.34, .12, .07), .95, sheen=.15, vary=.35, vary_scale=5, bump=.6, bump_scale=190)
    for i in range(3):
        box(-1.27 + .004 * i, -.92 - .003 * i, 1.55 + .005 * i, 1.83, .452 + .034 * i, .488 + .034 * i, wool, .017, 5, rot=(0, 0, 1.5 * i - 2))
    ticket(-.99, 1.63, .558, 14)
yo = ball((-1.09, 1.74, .455 + zy + .044), .052, yz, (1, 1, .86), 48)
ball((-1.09, 1.735, .546 + zy), .007, mat("stem", (.09, .13, .03), .7), (1, 1, 1.4), 12)

# 灯り。奥から二つ目は切れかけている
for i in range(8):
    y = -4.2 + 1.9 * i
    dim = i == 6
    ball((0, y, 2.255), .105, globe_dim if dim else globe, (1, 1, .62))
    bpy.ops.mesh.primitive_torus_add(major_radius=.118, minor_radius=.018, location=(0, y, 2.3))
    bpy.context.object.data.materials.append(brass)
    if not dim:
        point((0, y, 2.10), 17 if y < 5 else 12, (1, .70, .40), .1)

# 窓の外: 右は 3番ホーム、左は雪の野
snow_m = mat("snow", (.7, .75, .85), .8, bump=.3, bump_scale=3)
flake = emit("flake", (.65, .75, .95), .55)
box(2.0, 6, Y0 - 5, 40, -.3, -.02, snow_m)
box(-60, -1.7, -20, 60, -1.3, -1.2, snow_m)
for y in (3.5, 13, 22):
    tube([(4.4, y, 0), (4.4, y, 3.1), (3.7, y, 3.2)], .045, iron)
    ball((3.7, y, 3.1), .1, emit("lampo", (1, .62, .28), 30), (1.6, 1, .5))
    point((3.7, y, 2.95), 90, (1, .62, .3), .1)
point((-9, 6, 9), 160, (.4, .55, 1), 2)
snowfall(420, (-6, -1.6, -2, 14, -.3, 3.5), flake, (.005, .011), 1.5)
snowfall(420, (1.7, 6, -2, 14, 0, 3.5), flake, (.005, .011), 1.5)

if SEAT:
    camera((-.34, .42, 1.24), (-1.20, 1.98, .86), lens=27, fstop=4, focus=(-1.05, 1.75, .6), roll=-.5)
    render(sys.argv[1], w=1440, h=936, samples=110, exposure=.7)
else:
    camera((0.42, -0.30, 1.36), (-0.62, 3.2, 0.98), lens=24, fstop=4, focus=(-1.0, 1.8, .7), roll=-0.6)
    render(sys.argv[1], samples=72, exposure=0.6)
