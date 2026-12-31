"""元日の奥の部屋（2027-01-01）。火鉢と鏡餅。三方の前に、配達した年賀状が一枚。

  python hibachi.py out.png     （1400×1050。下見は KSR_DRAFT=1）
"""
import math
import random
import sys

import bpy
from mathutils import noise
from PIL import ImageFont

from kisaragi3d import *

FUDE = "/tmp/YujiSyuku-Regular.ttf"
reset(11)
world((.012, .020, .045), 1)

tatami = mat("tatami", (.27, .25, .15), .72, vary=.35, vary_scale=2.4, bump=.5, bump_scale=150, stretch=(.06, 1, 1), color2=(.33, .27, .155))
heri = mat("heri", (.018, .032, .026), .85)
clay = mat("clay", (.33, .27, .165), .95, vary=.4, vary_scale=1.7, bump=.6, bump_scale=70, color2=(.22, .17, .10))
oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
hinoki = wood("hinoki", (.42, .27, .14), (.62, .44, .26), .55, "x", scale=4, bump=.12)
glaze = mat("glaze", (.030, .060, .135), .16, vary=.6, vary_scale=5, coat=.8, color2=(.015, .024, .055), bump=.10, bump_scale=9)
rim = mat("rim", (.30, .23, .15), .35, vary=.5, vary_scale=12, coat=.4)
ash = mat("ash", (.40, .38, .35), .97, vary=.35, vary_scale=12, bump=.9, bump_scale=130)
iron = mat("iron", (.028, .027, .027), .55, .6, vary=.5, vary_scale=14, bump=.4, bump_scale=90)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
mochi = mat("mochi", (.80, .78, .71), .62, vary=.10, vary_scale=5, bump=.22, bump_scale=24)
paper = mat("paper", (.86, .84, .78), .85, bump=.15, bump_scale=90)
red = mat("red", (.55, .03, .02), .7)
quilt = mat("quilt", (.045, .075, .150), .9, sheen=.2, vary=.35, vary_scale=6, bump=.4, bump_scale=120)

for i in range(-2, 3):                                              # 畳（横長の目）
    a = i * .91 + .30
    box(-2, 2, a + .002, a + .908, -.05, 0, tatami, .004, 2)
    for u, v in ((a + .002, a + .028), (a + .88, a + .908)):
        box(-2, 2, u, v, -.01, .0022, heri)
box(-2, 2, 1.55, 1.7, -.05, 2.2, clay)
box(-2, 2, 1.52, 1.55, 0, .07, oak, .004)

# ---- 火鉢 ----
HX, HY, R = -.29, .20, .235
lathe([(0, .02), (.15, .02), (.155, 0), (.17, 0), (.175, .02), (.215, .07), (.248, .15), (.252, .20), (.240, .255), (.232, .275)], (HX, HY, 0), glaze, 96)
lathe([(.232, .275), (.246, .285), (.247, .297), (.238, .303), (.214, .302), (.206, .294), (.205, .27), (.205, .12)], (HX, HY, 0), rim, 96)
N, vs = 90, []
for j in range(N + 1):
    for i in range(N + 1):
        x, y = (i / N * 2 - 1) * .212, (j / N * 2 - 1) * .212
        r = math.hypot(x, y)
        a = math.atan2(y, x)
        z = .218 + .020 * math.exp(-(r / .10) ** 2) + .010 * noise.noise((x * 14, y * 14, 0)) + .004 * noise.noise((x * 60, y * 60, 1))
        z += .0035 * math.sin(a * 64) * (1 if r > .125 else 0)      # 灰ならしの筋
        vs.append((HX + x, HY + y, z))
fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)
      if math.hypot((i + .5) / N * 2 - 1, (j + .5) / N * 2 - 1) < .985]
mesh(vs, fs, ash, True)


def coal(name, heat):
    """炭: 割れ目と下側が赤く、表は白い灰をかぶる。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = .95
    tc, nz, vo = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexVoronoi")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 26, 8
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 42
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    l.new(tc.outputs["Object"], vo.inputs["Vector"])
    c = n.new("ShaderNodeValToRGB")
    e = c.color_ramp.elements
    e[0].position, e[1].position = .40, .62
    e[0].color, e[1].color = (.012, .010, .010, 1), (.055, .047, .043, 1)
    l.new(nz.outputs[0], c.inputs[0])
    l.new(c.outputs[0], p.inputs["Base Color"])
    k = n.new("ShaderNodeValToRGB")
    e = k.color_ramp.elements
    e[0].position, e[1].position = .0, .16
    e[0].color, e[1].color = (1, 1, 1, 1), (.10, .10, .10, 1)
    l.new(vo.outputs[0], k.inputs[0])
    hot = n.new("ShaderNodeValToRGB")
    e = hot.color_ramp.elements
    e[0].position, e[1].position = .36, .60
    e[0].color, e[1].color = (1, 1, 1, 1), (.02, .02, .02, 1)
    l.new(nz.outputs[0], hot.inputs[0])
    mu = n.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    l.new(k.outputs[0], mu.inputs[0])
    l.new(hot.outputs[0], mu.inputs[1])
    m2 = n.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = heat
    l.new(mu.outputs[0], m2.inputs[0])
    p.inputs["Emission Color"].default_value = (1, .055, .004, 1)
    l.new(m2.outputs[0], p.inputs["Emission Strength"])
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .9, .004
    l.new(nz.outputs[0], b.inputs["Height"])
    l.new(b.outputs[0], p.inputs["Normal"])
    return m


hotc = [coal("coal%d" % i, h) for i, h in enumerate((.95, .5, 1.25))]
for i, (dx, dy, dz, rx, rz, L) in enumerate(((-.045, -.030, .255, 78, 24, .115), (.045, -.022, .255, 80, -38, .11), (.002, .050, .256, 82, 84, .12), (-.002, .000, .285, 74, 55, .095), (.030, .035, .283, 66, -12, .08))):
    seg, rr = 22, .024
    pv, pf = [], []
    for j in range(9):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            q = rr * (1 + .13 * noise.noise((math.cos(a) * 1.6 + i * 5, math.sin(a) * 1.6, j * .35))) * (.94 if j in (0, 8) else 1)
            pv.append((q * math.cos(a), q * math.sin(a), (j / 8 - .5) * L + .003 * noise.noise((a, i, j))))
    pf = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(8) for k in range(seg)]
    pf += [tuple(range(seg - 1, -1, -1)), tuple(range(8 * seg, 9 * seg))]
    o = mesh(pv, pf, hotc[i % 3], True)
    o.location, o.rotation_euler = (HX + dx, HY + dy, dz), (math.radians(rx), 0, math.radians(rz))
    o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(50)
point((HX, HY, .37), 2.6, (1, .30, .07), .07)
for a in (.5, 2.6, 4.7):                                             # 五徳
    ca, sa = math.cos(a), math.sin(a)
    tube([(HX + .112 * ca, HY + .112 * sa, .20), (HX + .112 * ca, HY + .112 * sa, .325), (HX + .104 * ca, HY + .104 * sa, .338), (HX + .066 * ca, HY + .066 * sa, .334)], .0055, iron)
tube([(HX + .112 * math.cos(a), HY + .112 * math.sin(a), .262) for a in [2 * math.pi * k / 60 for k in range(61)]], .006, iron)
for d in (0, .022):                                                  # 火箸
    tube([(HX - .135 + d, HY + .095, .19), (HX - .185 + d * 1.3, HY + .150, .47)], .0032, brass)
    ball((HX - .185 + d * 1.3, HY + .150, .473), .0055, brass, seg=12)

# ---- 三方と鏡餅 ----
SX, SY, T = .30, .40, .235
box(SX - .125, SX + .125, SY - .125, SY + .125, 0, .165, hinoki, .004)
ball((SX, SY - .125, .088), .034, mat("hole", (.015, .010, .007), .9), (1, .06, 1.0), 32)
box(SX - .185, SX + .185, SY - .185, SY + .185, .165, .173, hinoki, .003)
for a, b, c, d in ((-.19, .19, -.19, -.182), (-.19, .19, .182, .19), (-.19, -.182, -.19, .19), (.182, .19, -.19, .19)):
    box(SX + a, SX + b, SY + c, SY + d, .165, .208, hinoki, .002)
box(SX - .165, SX + .165, SY - .165, SY + .165, .1735, .1750, paper)      # 敷き紙と、手前へ垂れる端
mesh([(SX - .12, SY - .165, .176), (SX + .12, SY - .165, .176), (SX + .12, SY - .183, .2095), (SX - .12, SY - .183, .2095), (SX + .115, SY - .197, .2095), (SX - .115, SY - .197, .2095), (SX, SY - .200, .110)],
     [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6)], paper, solid=.0008)


def cake(z, r, h, s):
    n, m_, v = 72, 26, []
    for j in range(m_ + 1):
        t = math.pi * j / m_ - math.pi / 2
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r * (abs(math.cos(t)) ** .62) * (1 + .025 * noise.noise((math.cos(a) * 1.2 + s, math.sin(a) * 1.2, t)))
            v.append((SX + q * math.cos(a), SY + q * math.sin(a), z + h / 2 + (h / 2) * math.sin(t) * (1.0 if t > 0 else .92)))
    mesh(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m_) for i in range(n)], mochi, True)


cake(.177, .128, .078, 1)
cake(.246, .092, .062, 5)
yuzu(SX, SY - .005, .338, .037)

# ---- 年賀状 ----
RED, INK = (176, 38, 26), (30, 24, 22)


def card(d, im):
    w, h = im.size
    f = lambda s: ImageFont.truetype(FUDE, s)
    d.rounded_rectangle((w * .76, h * .045, w * .93, h * .185), 6, outline=RED, width=5)
    for i, c in enumerate("年賀"):
        d.text((w * .845, h * (.085 + .055 * i)), c, font=f(44), fill=RED, anchor="mm")
    for i, c in enumerate("お客さま"):
        d.text((w * .50, h * (.30 + .125 * i)), c, font=f(112), fill=INK, anchor="mm")
    for i, c in enumerate("きさらぎ駅 奥の部屋"):
        d.text((w * .80, h * (.27 + .044 * i)), c, font=f(38), fill=INK, anchor="mm")
    d.line((w * .08, h * .90, w * .92, h * .90), fill=RED, width=3)
    d.text((w * .5, h * .94), "0108", font=f(48), fill=RED, anchor="mm")


c = sheet(-.05, .05, -.074, .074, 0, paper_art(600, 888, card, (238, 230, 208), .10, 2), "card", .0012, 0, step=.004, seed=2)
c.rotation_euler, c.location = (math.radians(-90), 0, math.radians(11)), (.055, -.185, .0035)

# ---- 奥: 障子ごしの青い明かり、湯呑 ----
lathe([(0, 0), (.030, 0), (.034, .02), (.035, .075), (.032, .075), (.030, .055), (0, .055)], (.235, -.02, 0), mat("cup", (.10, .16, .20), .25, coat=.5, vary=.4, vary_scale=14))
lathe([(0, .056), (.0305, .056)], (.235, -.02, 0), mat("tea", (.09, .07, .012), .06))

ar = bpy.data.lights.new("dawn", "AREA")                              # 窓からの夜明け前の光
ar.energy, ar.color, ar.shape, ar.size, ar.size_y = 9, (.38, .56, 1), "RECTANGLE", .9, .8
ao = bpy.data.objects.new("dawn", ar)
bpy.context.collection.objects.link(ao)
ao.location = (1.9, .1, 1.35)
ao.rotation_euler = (Vector((.1, .4, .1)) - Vector(ao.location)).to_track_quat("-Z", "Y").to_euler()
point((-.55, -.75, 1.35), 19, (1, .66, .38), .12)

camera((.04, -.75, .70), (.01, .085, .08), lens=32, fstop=5.6, focus=(.0, .1, .15))
render(sys.argv[1], w=1400, h=1000, samples=150, exposure=.95)
