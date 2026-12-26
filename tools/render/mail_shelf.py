"""駅務室の郵便の棚（2026-12-27）。六つの仕切りに、届いた物と届かない物。

  python mail_shelf.py out.png     （下見は KSR_DRAFT=1）
"""
import math
import random
import sys

import bpy

from kisaragi3d import *

reset(12270)
world((.006, .008, .014), 1)
FONT_L = ["当 直", "奥", "配達できず", "比奈ゆき", "十二月三十一日", "お客さま"]

ox = wood("ox", (.045, .022, .011), (.19, .10, .05), .45, "x", coat=.15)
oz = wood("oz", (.042, .020, .010), (.17, .09, .045), .45, "z", coat=.15)
back = wood("back", (.035, .018, .010), (.12, .065, .034), .65, "z")
plaster = mat("plaster", (.40, .36, .27), .92, vary=.5, vary_scale=1.6, bump=.5, bump_scale=22, color2=(.22, .18, .12))
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
papers = [mat("p%d" % i, c, .85, vary=.16, vary_scale=14) for i, c in enumerate(((.66, .60, .46), (.70, .65, .52), (.60, .53, .39), (.68, .61, .45)))]
label = mat("label", (.62, .55, .40), .85, vary=.35, vary_scale=16)
kraft = mat("kraft", (.33, .21, .11), .85, vary=.25, vary_scale=16, bump=.2, bump_scale=120)
ink = mat("ink", (.02, .022, .03), .6)
blue = mat("blue", (.02, .05, .17), .6)
red = mat("red", (.40, .035, .02), .6)
string = mat("string", (.42, .30, .17), .9)
yuzu = mat("yuzu", (.72, .42, .035), .42, bump=.35, bump_scale=420, vary=.25, vary_scale=6)
leaf = mat("leaf", (.03, .08, .02), .5)
cloth = mat("cloth", (.018, .026, .05), .85, vary=.4, vary_scale=30, bump=.5, bump_scale=300)

W, HH, D, T = .40, .305, .30, .018                               # 一つの仕切り
X = [(-1.5 + i) * W for i in range(4)]
Z0 = 1.02
box(-2.5, 2.5, .02, .10, 0, 3, plaster)
box(-2.5, 2.5, -.62, .02, Z0 - .075, Z0 - .02, ox, .008)          # 台
for i, x in enumerate(X):
    box(x - T / 2, x + T / 2, -D, 0, Z0 - .02, Z0 + 2 * HH + .02, oz, .003)
for k in range(3):
    z = Z0 + k * HH
    box(X[0] - T / 2, X[3] + T / 2, -D + .001, 0, z - T / 2, z + T / 2, ox, .003)
box(X[0] - .05, X[3] + .05, -D - .03, .01, Z0 + 2 * HH + .009, Z0 + 2 * HH + .035, ox, .007)
for k in range(9):
    a = X[0] + k * (3 * W) / 9
    box(a + .001, a + 3 * W / 9 - .001, -.012, .0, Z0, Z0 + 2 * HH, back, .002)
F = [Z0 + HH + T / 2, Z0 + T / 2]                                 # 上段・下段の床
C = [(X[i] + X[i + 1]) / 2 for i in range(3)] * 2
# 名札（真鍮の枠）
for k in range(6):
    cx, z = C[k % 3], F[k // 3] + HH - T - .026
    box(cx - .088, cx + .088, -D - .004, -D + .008, z - .022, z + .024, ox, .003)
    box(cx - .080, cx + .080, -D - .006, -D - .003, z - .017, z + .019, label)
    for a, b, c, d in ((-.085, .085, .018, .023), (-.085, .085, -.021, -.016), (-.085, -.080, -.021, .023), (.080, .085, -.021, .023)):
        box(cx + a, cx + b, -D - .010, -D - .003, z + c, z + d, brass, .001)
    text(FONT_L[k], (cx, -D - .0065, z + .001), .024 if len(FONT_L[k]) < 6 else .0195, ink, depth=.0002)


def letter(cx, y, z, w, h, m, lines=(), lean=14, turn=0, c=ink, stamp=True, size=.017):
    """立て掛けた一枚。宛名は縦書き。"""
    piv = bpy.data.objects.new("l", None)
    bpy.context.collection.objects.link(piv)
    o = [box(-w / 2, w / 2, 0, .0012, 0, h, m)]
    for i, (s, x, top, sz) in enumerate(lines):
        for j, ch in enumerate(s):
            o.append(text(ch, (x, -.0006, top - j * sz * 1.12), sz, c, depth=.0002))
    if stamp:
        o += [box(-w / 2 + .008, -w / 2 + .026, -.0008, 0, h - .031, h - .008, red), box(-w / 2 + .0105, -w / 2 + .0235, -.0011, -.0007, h - .0285, h - .0105, papers[1])]
    for q in o:
        q.parent = piv
    piv.location, piv.rotation_euler = (cx, y, z), (math.radians(-lean), 0, math.radians(turn))


# 一 当直: ひもで括った年賀状 47枚と、立てかけた一枚
z = F[0]
cards(C[0] - .055, -.165, z, 47, papers, turn=8, string=string)
cards(C[0] - .055, -.165, z + 47 * .0011 + .001, 1, papers[1], turn=8)
letter(C[0] + .085, -.13, z, .10, .148, papers[1], [("きさらぎ駅", .030, .118, .0125), ("当直殿", -.002, .112, .024)], turn=-10, lean=20)
# 二 奥: 柚子がひとつだけ
o = lathe([(0, .003), (.012, .001), (.027, .006), (.038, .020), (.0415, .036), (.038, .052), (.026, .064), (.012, .068), (.005, .066), (0, .064)], (C[1] + .02, -.17, F[0]), yuzu)
o.scale = (1.05, 1, 1)
tube([(C[1] + .02, -.17, F[0] + .064), (C[1] + .023, -.172, F[0] + .074)], .0025, leaf)
mesh([(C[1] + .022, -.172, F[0] + .072), (C[1] + .045, -.195, F[0] + .080), (C[1] + .075, -.200, F[0] + .070), (C[1] + .050, -.170, F[0] + .078)], [(0, 1, 2, 3)], leaf, solid=.0008)
# 三 配達できず: 茶封筒の束と、宛名の紙が切り抜かれた一通
for i in range(9):
    box(C[2] - .13, C[2] + .10, -.25 + random.gauss(0, .003), -.13, F[0] + i * .004, F[0] + i * .004 + .003, kraft, rot=(0, 0, -4 + random.gauss(0, 3)))
letter(C[2] + .04, -.10, F[0] + .036, .12, .205, kraft, [("二十日に降りた方", .0, .172, .0165)], lean=12, turn=6, size=.02)
# 四 比奈ゆき: 白い封筒ひとつ、封は開いたまま
box(C[3] - .11, C[3] + .11, -.25, -.14, F[1], F[1] + .0025, papers[1], .0006, rot=(0, 0, 9))
mesh([(C[3] - .115, -.155, F[1] + .003), (C[3] + .100, -.121, F[1] + .003), (C[3] - .020, -.075, F[1] + .040)], [(0, 1, 2)], papers[3], solid=.0005)
for i, s in enumerate(("比 奈 駅　御中",)):
    text(s, (C[3] - .005, -.195, F[1] + .0032), .022, blue, rot=(0, 0, 9), depth=.0002)
tube([(C[3] + .02, -.262, F[1] + .005), (C[3] + .15, -.235, F[1] + .005)], .0042, brass)
# 五 大晦日: 立てた綴り（厚い帳簿）と、しおりの紐
bk = [box(C[4] - .10, C[4] + .10, -.185, -.150, F[1], F[1] + .235, cloth, .004), box(C[4] - .092, C[4] + .098, -.182, -.153, F[1] + .003, F[1] + .238, papers[2], .001)]
box(C[4] - .062, C[4] + .062, -.1875, -.1845, F[1] + .125, F[1] + .205, label, .0005)
text("運行記録", (C[4], -.188, F[1] + .182), .024, ink, depth=.0003)
text("終", (C[4], -.188, F[1] + .147), .030, red, depth=.0003)
tube([(C[4] + .05, -.168, F[1] + .238), (C[4] + .055, -.19, F[1] + .236), (C[4] + .060, -.194, F[1] + .16), (C[4] + .052, -.195, F[1] + .06), (C[4] + .068, -.205, F[1] + .004)], .0018, red, 3)
# 六 お客さま: 裏返しに立てかけた一枚
letter(C[5], -.15, F[1], .10, .148, papers[1], [("この頁をご覧の方", .0, .124, .0128)], lean=16, turn=-7, c=blue)
# 台の上: 封を切る小刀・はさみ代わりの紙片・消印の台
lathe([(0, 0), (.036, 0), (.038, .010), (.030, .016), (.014, .024), (.012, .06), (.020, .075), (.021, .10), (.012, .115), (0, .118)], (-.36, -.46, Z0 - .02), oz)
cards(.38, -.46, Z0 - .02, 5, papers, turn=-22, jitter=.02)
for i in range(5):
    ball((-.17 + i * .021 + random.gauss(0, .005), -.52 + random.gauss(0, .01), Z0 - .0195), .004, mat("wax%d" % i, (.28, .02, .012), .3), (1, 1, .4), 10)

desk_lamp(-.80, -.46, Z0 - .02, enamel, brass, 7, reach=(.17, -.05))
point((-.45, -1.75, 1.72), 25, (1, .66, .38), .12)                # 天井の灯
point((1.9, -1.4, 1.5), 5, (.40, .58, 1), .4)                     # 雪明かりの窓

camera((.04, -1.72, 1.45), (-.045, -.1, 1.29), lens=35, fstop=5.6, focus=(0, -.24, 1.3), roll=-.2)
render(sys.argv[1], h=900, samples=128, exposure=.8)
