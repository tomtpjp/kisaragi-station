"""駅務室の「夢の棚」（2027-01-02）。一晩に届いた夢を、硝子の瓶に一つずつ。九番目の瓶は、栓が抜けて空。

  python dream_shelf.py out.png     （2000×720。下の暗がりを切って 2000×622 にしてから現像する。下見は KSR_DRAFT=1。/tmp に Yuji Syuku を置く）
"""
import math
import random
import sys

import bpy

import kisaragi3d as k3
from kisaragi3d import *

k3.FONT = "/tmp/YujiSyuku-Regular.ttf"
reset(1022)
world((.010, .016, .034), 1)

ox = wood("ox", (.045, .022, .011), (.19, .10, .05), .42, "x", coat=.2)
back = wood("back", (.030, .016, .010), (.105, .058, .030), .65, "z")
oz = wood("oz", (.045, .022, .011), (.17, .09, .045), .45, "z", coat=.15)
cork = mat("cork", (.42, .27, .15), .9, vary=.5, vary_scale=60, bump=.5, bump_scale=160, color2=(.20, .11, .06))
label = mat("label", (.70, .63, .47), .85, vary=.25, vary_scale=16)
ink = mat("ink", (.02, .018, .018), .6)
string = mat("string", (.45, .30, .16), .9)
snow_m = mat("snow", (.80, .84, .92), .8, bump=.6, bump_scale=120)
iron = mat("iron", (.03, .03, .032), .45, .7, vary=.4, vary_scale=12)
red = mat("red", (.52, .022, .015), .35, coat=.4)
white = mat("white", (.75, .73, .66), .5)
bronze = mat("bronze", (.42, .30, .13), .38, .7, vary=.45, vary_scale=40, color2=(.16, .24, .17))

P, N = .168, 9                                                     # 瓶の間隔
X = [(i - 4) * P for i in range(N)]
box(-1.2, 1.2, .13, .16, -.3, 1, back)
for i in range(14):
    a = -1.12 + i * .16
    box(a + .001, a + .159, .118, .131, -.3, 1, back, .002)
box(-1.2, 1.2, -.12, .12, -.024, 0, ox, .005)
box(-1.2, 1.2, -.12, .12, .345, .369, ox, .005)
for s in (-1, 1):
    box(s * .795 - .011, s * .795 + .011, -.115, .12, -.3, 1, oz, .004)


def glass_m():
    """瓶の硝子。影を黒く落とさないよう、影の線は素通しにする。"""
    m = bpy.data.materials.new("bottle")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    g, t, mx, lp = n.new("ShaderNodeBsdfGlass"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLightPath")
    g.inputs["Color"].default_value = (.93, .98, .97, 1)
    g.inputs["Roughness"].default_value, g.inputs["IOR"].default_value = .0, 1.45
    t.inputs[0].default_value = (.90, .95, .94, 1)
    mm = n.new("ShaderNodeMath")
    mm.operation = "MAXIMUM"
    l.new(lp.outputs["Is Shadow Ray"], mm.inputs[0])
    l.new(lp.outputs["Is Diffuse Ray"], mm.inputs[1])
    l.new(mm.outputs[0], mx.inputs[0])
    l.new(g.outputs[0], mx.inputs[1])
    l.new(t.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], n["Material Output"].inputs[0])
    return m


glass = glass_m()
R, H = .061, .205
NUM = "一二三四五六七八九"
for i, x in enumerate(X):
    o = [(0, .002), (.050, .002), (.058, .005), (R, .014), (R, .158), (.058, .172), (.046, .184), (.036, .191), (.034, .200), (.039, .204), (.039, .212), (.034, .214)]
    inn = [(.030, .212), (.030, .192), (.041, .181), (.054, .169), (.0578, .156), (.0578, .016), (.053, .009), (0, .008)]
    b = lathe(o + inn, (x, 0, 0), glass, 96)
    b.modifiers.clear()
    if i < 8:
        lathe([(0, .196), (.0295, .196), (.0315, .226), (.030, .230), (0, .230)], (x, 0, 0), cork, 48)
    else:                                                          # 九番: 栓は抜いて、横に倒してある
        lathe([(0, 0), (.0295, 0), (.0315, .030), (.030, .034), (0, .034)], (x - .012, -.088, .0315), cork, 48, rot=(0, 90, 20))
    # 首に結んだ荷札
    tube([(x + .0365 * math.cos(a), .0365 * math.sin(a), .1945 + .0015 * math.sin(3 * a)) for a in [2 * math.pi * k / 40 for k in range(41)]], .0014, string, 2)
    sw = random.uniform(-3, 3)
    tx = x + .004 * sw / 3
    tube([(x, -.037, .194), (x + .001, -.052, .184), (tx, -.0655, .164)], .0011, string, 2)
    w, z1 = .0150, .166
    f = -.0655
    mesh([(tx - w, f, z1 - .046), (tx + w, f, z1 - .046), (tx + w, f, z1 - .007), (tx + w * .55, f, z1), (tx - w * .55, f, z1), (tx - w, f, z1 - .007)], [(0, 1, 2, 3, 4, 5)], label, solid=.0006)
    text(NUM[i], (tx, f - .0012, z1 - .0275), .024, ink, depth=.0002)

B = .0085                                                          # 瓶の底


def floor(x, m, h=.016, r=.0565, lump=.003, seed=0):
    from mathutils import noise
    vs, n = [], 40
    for j in range(n + 1):
        for k in range(60):
            a, q = 2 * math.pi * k / 60, r * j / n
            vs.append((x + q * math.cos(a), q * math.sin(a), B + h + lump * noise.noise((q * math.cos(a) * 40 + seed, q * math.sin(a) * 40, 0))))
    mesh(vs, [(j * 60 + k, j * 60 + (k + 1) % 60, (j + 1) * 60 + (k + 1) % 60, (j + 1) * 60 + k) for j in range(n) for k in range(60)], m, True)
    lathe([(r, 0), (r + .0005, h)], (x, 0, B), m, 60)


def sub(root, x, z, k, turn=0, y=.004):
    """大きな部品を瓶に入る大きさにする。"""
    root.scale = (k, k, k)
    root.location = (x, y, z)
    root.rotation_euler.z = math.radians(turn)


# 一: 水の張ったホームと、灯の点いた窓
wa = water("wa", (.005, .018, .035), .5)
floor(X[0], wa, .030, lump=.0006)
gm = mat("car", (.03, .085, .065), .4)
box(X[0] - .037, X[0] + .037, -.004, .018, B + .032, B + .056, gm, .002)
box(X[0] - .037, X[0] + .037, -.0035, .0175, B + .056, B + .061, iron, .002)
for j in range(6):
    box(X[0] - .033 + j * .0115, X[0] - .0245 + j * .0115, -.0046, -.003, B + .044, B + .053, emit("win", (1, .55, .2), 5))
# 二: 手の届く月
mo = mat("moon", (.95, .74, .42), .95, vary=.55, vary_scale=34, bump=.8, bump_scale=90)
mo.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .60, .25, 1)
mo.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .16
ball((X[1], .0, B + .066), .034, mo, seg=64)
point((X[1] - .034, -.040, B + .105), .22, (1, .80, .52), .006).visible_glossy = False
floor(X[1], mat("dark", (.01, .016, .04), .4), .010)
# 三: 雪と、停まらない駅の灯
floor(X[2], snow_m, .022, lump=.007, seed=3)
box(X[2] + .010, X[2] + .0135, .006, .0095, B + .01, B + .098, iron)
tube([(X[2] + .012, .008, B + .094), (X[2] - .002, .006, B + .101), (X[2] - .012, .004, B + .096)], .0011, iron, 2)
lathe([(.002, .006), (.011, -.002)], (X[2] - .012, .004, B + .091), iron, 32)
ball((X[2] - .012, .004, B + .089), .0038, emit("l3", (1, .62, .28), 60), seg=12)
point((X[2] - .012, .002, B + .083), .05, (1, .6, .28), .004)
for _ in range(46):
    a, q = random.uniform(0, 6.28), .052 * math.sqrt(random.random())
    bead((X[2] + q * math.cos(a), q * math.sin(a), B + random.uniform(.03, .15)), random.uniform(.0006, .0012), snow_m)
# 四: 赤い傘
from kisaragi3d import cloth_umbrella
u = umbrella_open(0, 0, 0, cloth_umbrella("umb", (.55, .02, .015), glow=.3), iron, mat("hd", (.3, .15, .06), .4))
u.rotation_euler = (math.radians(0), math.radians(56), 0)
sub(u, X[3] - .002, B + .046, .083, turn=-62)
floor(X[3], water("wb", (.02, .018, .015), .5), .008, lump=0)
# 五: 鐘
bl = temple_bell(0, 0, 0, bronze)
sub(bl, X[4], B + .040, .062, 20)
box(X[4] - .034, X[4] + .034, .0, .006, B + .122, B + .128, oz, .001)
for s in (-1, 1):
    box(X[4] + s * .031 - .003, X[4] + s * .031 + .003, .0, .006, B + .004, B + .124, oz, .001)
floor(X[4], snow_m, .010, lump=.004, seed=8)
# 六: ポスト
mb = mailbox(0, 0, 0, red, iron, white, ink, snow_m)
sub(mb, X[5], B + .014, .072, 14)
floor(X[5], snow_m, .018, lump=.005, seed=5)
# 七: 柚子
yuzu(X[6] - .003, .002, B + .036, .028)
floor(X[6], mat("tat", (.30, .27, .15), .8, bump=.5, bump_scale=300), .008, lump=.0)
# 八: 掛け時計（2:40）
ck = mat("ivory", (.82, .77, .62), .45)
lathe([(0, 0), (.036, 0), (.036, .010), (.0, .010)], (X[7], .006, B + .066), ck, 64, rot=(90, 0, 0))
tube([(X[7] + .0365 * math.cos(a), -.004, B + .066 + .0365 * math.sin(a)) for a in [2 * math.pi * k / 60 for k in range(61)]], .0035, mat("br", (.55, .36, .13), .3, 1, vary=.3, vary_scale=20), 3)
for h in range(12):
    a = math.radians(h * 30)
    d = (math.sin(a), math.cos(a))
    tube([(X[7] + d[0] * .027, -.0046, B + .066 + d[1] * .027), (X[7] + d[0] * .031, -.0046, B + .066 + d[1] * .031)], .0008, ink, 1)
for a, L, r in ((math.radians(80), .017, .0013), (math.radians(240), .025, .0009)):
    tube([(X[7], -.0056, B + .066), (X[7] + L * math.sin(a), -.0056, B + .066 + L * math.cos(a))], r, ink, 2)
floor(X[7], mat("dark2", (.10, .05, .025), .6), .028, lump=.001)

# 瓶の中と棚の灯り
for i, c, w in ((0, (1, .58, .26), .035), (1, (1, .74, .42), .16), (3, (1, .62, .36), .05), (4, (1, .66, .36), .06), (5, (1, .66, .36), .06), (6, (1, .66, .36), .05), (7, (1, .70, .40), .05)):
    point((X[i] + .012, -.030, B + .150), w * 3, c, .006)
point((-.35, -.72, .52), 15, (1, .66, .36), .10)
ar = bpy.data.lights.new("win", "AREA")
ar.energy, ar.color, ar.shape, ar.size, ar.size_y = 5, (.36, .55, 1), "RECTANGLE", .5, .7
ao = bpy.data.objects.new("win", ar)
bpy.context.collection.objects.link(ao)
ao.location = (1.5, -.7, .5)
ao.rotation_euler = (Vector((.1, 0, .1)) - Vector(ao.location)).to_track_quat("-Z", "Y").to_euler()

camera((0, -1.66, .215), (0, 0, .134), lens=38, fstop=8, focus=(0, -.05, .1))
render(sys.argv[1], w=2000, h=720, samples=200, exposure=.7)
