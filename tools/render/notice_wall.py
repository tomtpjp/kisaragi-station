"""貼り替えたばかりの時刻表（2026-12-29）。五行目だけ、紙の帯で隠してある。

  python notice_wall.py out.png [hero|layers]     （下見は KSR_DRAFT=1）
  hero=掲示板の前（貼り替えの直後） / layers=貼る前の壁の寄り（1600×760。破れた時刻表が五枚重なる）
文字は 佑字 肅（Yuji Syuku, OFL）。KSR_BRUSH に ttf の場所を渡す。
"""
import math
import os
import random
import sys
import time

import bpy
from PIL import ImageFont

from kisaragi3d import *

OUT, CAM = sys.argv[1], (sys.argv[2:] + ["hero"])[0]
BRUSH = os.environ.get("KSR_BRUSH", "/tmp/YujiSyuku-Regular.ttf")
if not os.path.exists(BRUSH):
    import urllib.request
    urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/ofl/yujisyuku/YujiSyuku-Regular.ttf", BRUSH)
T0 = time.time()
reset(1229)
world((.008, .017, .044), 1)
moonlight(.34, rot=(50, 0, 30))

oak = wood("oak", (.05, .022, .010), (.17, .085, .038), .42, "x", coat=.25)
oak_y = wood("oak_y", (.05, .022, .010), (.17, .085, .038), .42, "y", coat=.25)
oak_z = wood("oak_z", (.04, .019, .010), (.13, .065, .030), .5, "z", coat=.12)
pale = wood("pale", (.12, .066, .032), (.34, .20, .10), .55, "x", coat=.05)
frame = wood("frame", (.05, .028, .016), (.15, .085, .045), .5, "z", coat=.1)
plaster = mat("plaster", (.40, .36, .27), .92, vary=.45, vary_scale=1.3, bump=.5, bump_scale=24, color2=(.24, .20, .135))
stone = wet_floor("stone", dark=(.045, .040, .034), light=(.18, .16, .13), amount=.22, scale=1.1)
iron = mat("iron", (.028, .028, .031), .5, .6, vary=.4, vary_scale=8, bump=.2, bump_scale=70)
tin = mat("tin", (.36, .37, .38), .38, 1, vary=.45, vary_scale=14, bump=.15, bump_scale=60)
brass = mat("brass", (.50, .33, .12), .32, 1, vary=.4, vary_scale=20)
black = mat("black", (.010, .010, .012), .2, coat=.6)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
white = mat("white", (.70, .67, .57), .38, vary=.3, vary_scale=5, coat=.35)
ink_m = mat("ink", (.02, .022, .03), .6)
snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
paste = mat("paste", (.70, .66, .55), .3, coat=.4)
bristle = mat("bristle", (.10, .07, .045), .9, stretch=(9, 9, .5), vary=.6, vary_scale=30, bump=.8, bump_scale=60)
uni = mat("uni", (.016, .021, .040), .9, sheen=.12, vary=.25, vary_scale=30, bump=.25, bump_scale=260)
skin = mat("skin", (.30, .19, .13), .62)
capm = mat("capm", (.014, .016, .026), .7, sheen=.2)

# ---- 貼り紙の絵 ----
INK, RED = (30, 27, 34), (150, 38, 24)
F = lambda s: ImageFont.truetype(BRUSH, s)


def table(title, rows, ink=INK, foot=None, cols=(.07, .39, .665), top=.30, gap=.125, size=104, tsize=150):
    """時刻表を筆で書く。rows=[(列車, 発車, 行先), ...]"""
    def go(d, im):
        w, h = im.size
        d.text((w / 2, h * .13), title, font=F(tsize), fill=ink, anchor="mm")
        d.line([(w * .05, h * .225), (w * .95, h * .225)], fill=ink, width=7)
        d.line([(w * .05, h * .236), (w * .95, h * .236)], fill=ink, width=2)
        for i, r in enumerate(rows):
            y = h * (top + gap * i)
            for c, s in zip(cols, r):
                d.text((w * c, y + random.uniform(-4, 4)), s, font=F(size), fill=ink, anchor="lm")
            d.line([(w * .05, y + h * gap / 2), (w * .95, y + h * gap / 2)], fill=ink, width=2)
        if foot:
            d.text((w * .95, h * .945), foot, font=F(50), fill=ink, anchor="rm")
    return go


NOW = [("普通 721M", "22:41", "比奈"), ("普通 743M", "23:17", "比奈"), ("最終 777M", "23:58", "比奈"), ("回送 000M", "00:00", "終点"), ("", "", "")]
PX0, PX1, PZ0, PZ1 = -1.0, .90, 1.02, 2.32                        # 掲示の範囲（1.90 × 1.30 m）
AW, AH = 2280, 1560
OLD = [   # 上から: 昨日まで / その前 / さらに前 / 駅名が漢字のころ
    dict(draw=table("時刻表", NOW[:4]), tone=(228, 216, 182), age=.30, hole=(.50, .50, .37, .35), seed=11),
    dict(draw=table("時刻表", NOW[:3] + [("特別 999M", "25:00", "当駅止まり")], top=.265, gap=.118), tone=(176, 176, 160), age=.40, hole=(.50, .51, .285, .255), seed=22),
    dict(draw=table("時刻表（上り）", [("普通 720M", "21:06", "やみ"), ("普通 742M", "22:39", "やみ"), ("最初 777M", "02:41", "きさらぎ"), ("臨時 XM-0", "未定", "未定")], ink=(36, 44, 92), cols=(.20, .47, .66), top=.31, gap=.135), tone=(208, 180, 128), age=.6, hole=(.50, .52, .205, .158), seed=33),
    dict(draw=table("如月驛 列車時刻", [("第七列車", "二二時", "比奈"), ("第九列車", "二三時", "比奈"), ("第十一列車", "零時", "比奈"), ("第十三列車", "二時", "比奈")], ink=(48, 28, 18), cols=(.285, .50, .665), top=.345, gap=.118, size=86), tone=(140, 106, 68), age=.8, hole=(.50, .525, .140, .086), seed=44),
]


def old_layers():
    for i, o in enumerate(reversed(OLD)):
        k = len(OLD) - 1 - i
        a = paper_art(AW, AH, o["draw"], o["tone"], o["age"], o["seed"], o["hole"], edge=.018 + .004 * k, ragged=10)
        g = .035 * (k % 2) - .012 * k
        sheet(PX0 - .085 + g, PX1 + .085 + g, PZ0 - .085, PZ1 + .085, -.002 - .0035 * i, a, "old%d" % i, .0022, .028, tilt=(.5, -.7, .4, -.3)[i], seed=o["seed"])


# ---- 床・壁 ----
XL, XR, YB, H = -2.75, 2.95, -6.4, 3.05
DX0, DX1, DZ1 = 1.42, 2.40, 2.12                                  # ホームへ出る引き戸
x = XL
while x < XR:
    y = YB - random.uniform(0, .4)
    while y < 0:
        box(x + .003, min(x + .597, XR) - .003, y + .003, min(y + .597, 0) - .003, -.06, random.uniform(-.0015, .0005), stone, .004, 2)
        y += .6
    x += .6
box(XL, XR, YB, 0, -.1, -.05, iron)
for a, b, c, d in ((XL - .1, DX0, 0, H), (DX1, XR + .1, 0, H), (DX0, DX1, DZ1, H)):
    box(a, b, 0, .13, c, d, plaster)
box(XL - .13, XL, YB, .13, 0, H, plaster)
box(XR, XR + .13, YB, .13, 0, H, plaster)
box(XL, XR, YB - .1, YB, 0, H, plaster)
k = XL
while k < XR:
    box(k + .002, k + .178, YB, .13, H, H + .03, oak_y, .003)
    k += .18
for y in (-1.5, -3.4):
    box(XL, XR, y - .06, y + .06, H - .15, H, frame, .008)
k = XL
while k < XR - .01:
    a, b = k + .001, min(k + .112, XR) - .001
    if b < DX0 - .07 or a > DX1 + .07:
        box(a, b, -.018, 0, .10, .84, oak_z, .003, 2)
    k += .112
k = YB
while k < 0:
    for a, b in ((XL, XL + .018), (XR - .018, XR)):
        box(a, b, k + .001, min(k + .112, 0) - .001, .10, .84, oak_z, .003, 2)
    k += .112
for a, b in ((XL, DX0 - .07), (DX1 + .07, XR)):
    box(a, b, -.026, 0, 0, .10, oak, .004)
    box(a, b, -.036, 0, .84, .875, oak, .006)
for a, b in ((XL, XL + .036), (XR - .036, XR)):
    box(a, b, YB, 0, .84, .875, oak_y, .006)
    box(a, b, YB, 0, 0, .10, oak_y, .004)

# 引き戸: 上はガラス四枚、下は板
glass = window_glass(reflect=.5, frost=.35)
for a, b in ((DX0 - .08, DX0), (DX1, DX1 + .08)):
    box(a, b, -.04, .12, 0, DZ1, frame, .007)
box(DX0 - .12, DX1 + .12, -.05, .12, DZ1, DZ1 + .09, oak, .007)
box(DX0, DX1, .0, .12, -.01, .012, iron)
for a, b in ((DX0, DX0 + .075), (DX1 - .075, DX1)):
    box(a, b, .035, .07, .012, DZ1, frame, .005)
for z0, z1 in ((.012, .12), (.78, .86), (DZ1 - .07, DZ1)):
    box(DX0, DX1, .036, .069, z0, z1, oak, .005)
k = DX0 + .075
while k < DX1 - .08:
    box(k + .001, min(k + .104, DX1 - .075), .045, .058, .12, .78, oak_z, .003, 2)
    k += .104
mid = (DX0 + DX1) / 2
box(mid - .013, mid + .013, .040, .064, .86, DZ1 - .07, frame, .003)
for z in (1.27, 1.66):
    box(DX0 + .07, DX1 - .07, .040, .064, z - .012, z + .012, oak, .003)
pane([(DX0 + .07, .052, .85), (DX1 - .07, .052, .85), (DX1 - .07, .052, DZ1 - .06), (DX0 + .07, .052, DZ1 - .06)], glass)
box(DX0 + .022, DX0 + .052, .028, .036, .98, 1.12, brass, .003)

# 掲示板の枠と札
old_layers()
m = .13
for a, b, c, d in ((PX0 - m - .07, PX1 + m + .07, PZ1 + m, PZ1 + m + .07), (PX0 - m - .07, PX1 + m + .07, PZ0 - m - .02, PZ0 - m + .05)):
    box(a, b, -.045, 0, c, d, oak, .007)
for a, b in ((PX0 - m - .07, PX0 - m), (PX1 + m, PX1 + m + .07)):
    box(a, b, -.043, 0, PZ0 - m + .05, PZ1 + m, oak_z, .007)
if CAM == "hero":
    new = paper_art(AW, AH, table("時刻表", NOW, foot="十二月二十九日 改"), (232, 219, 184), .16, 5)
    sheet(PX0, PX1, PZ0, PZ1, -.022, new, "new", .0065, 0, tilt=-.5, seed=3)
    # 五行目を隠す帯（両端だけ糊で留め、下の縁が少し浮く）
    def slip(d, im):
        w, h = im.size
        d.text((w / 2, h * .5), "この行は お読みにならないでください", font=F(88), fill=RED, anchor="mm")
    zc = PZ1 - (PZ1 - PZ0) * (.30 + .125 * 4)
    sheet(PX0 + .06, PX1 - .06, zc - .082, zc + .082, -.040, paper_art(2100, 184, slip, (246, 240, 226), .06, 9), "slip", .014, 0, tilt=.9, seed=8)
else:                                                            # いちばん下、壁に直に書いた一行
    def wall_text(d, im):
        w, h = im.size
        d.text((w * .5, h * .40), "臨時 108M", font=F(118), fill=(26, 20, 18), anchor="mm")
        d.text((w * .5, h * .72), "二時四十分", font=F(104), fill=(26, 20, 18), anchor="mm")
    art = paper_art(1000, 480, wall_text, (255, 255, 255), .0, 7)
    import numpy as np
    from PIL import Image
    q = np.asarray(art).copy()
    q[..., 3] = np.where(q[..., 0] < 150, 215, 0)
    sheet(PX0 + .95 - .36, PX0 + .95 + .36, 1.495, 1.835, -.0012, Image.fromarray(q), "direct", 0, 0, seed=1)

LXc = (PX0 + PX1) / 2
wall_lamp(LXc - .12, 0, 2.78, enamel, iron, .72, 56)

if CAM == "hero":
    # 貼り終えて、眺めている後任の係員
    officer(-1.60, -1.0, 0, uni, skin, capm, brass, sit=False, facing=1, turn=9)
    stepladder(1.02, -.62, pale, iron, turn=14)
    paste_pail(1.03, -.68, .886, tin, paste, oak_z, bristle, iron)
    # 床に落ちた古い時刻表
    for i, (a, b, t, rr) in enumerate(((-.62, -1.35, 62, (.050, 1.25)), (.10, -1.02, 104, (.042, 1.5)), (.42, -1.75, 20, (.060, .95)))):
        c = OLD[i]
        o = sheet(0, .62, 0, .44, 0, paper_art(900, 640, c["draw"] and table("時刻表", NOW[i:i + 3], size=60, tsize=80), c["tone"], c["age"], 60 + i, edge=.03), "drop%d" % i, .006, 0, step=.012, seed=i + 20, roll=rr)
        o.location, o.rotation_euler = (a, b, .004), (0, 0, math.radians(t))
    random.seed(9)
    for i in range(16):                                          # 紙くず
        o = sheet(0, .07, 0, .06, 0, paper_art(120, 100, None, OLD[i % 4]["tone"], .5, 80 + i, edge=.12, ragged=3), "bit%d" % i, .012, 0, step=.01, seed=i + 40)
        o.location, o.rotation_euler = (random.uniform(-1.0, 1.5), random.uniform(-1.9, -.2), .006), (math.radians(-90), 0, random.uniform(0, 6))
    point((-.6, -5.2, 2.75), 38, (1, .66, .40), .12)              # 手前の通路の灯（画面の外、弱く）
    # 掲示板の左の札
    box(-2.42, -1.42, -.020, -.002, 2.44, 2.66, white, .010)
    box(-2.40, -1.44, -.0215, -.019, 2.455, 2.472, enamel)
    text("発車のご案内", (-1.92, -.022, 2.56), .125, ink_m, depth=.001)
    wall_clock(1.91, 0, 2.62, 2, 41, oak, brass, r=.15)

# ---- 戸の外: 雪のホームと、こちらを見ている人 ----
box(-14, 14, .14, 8.2, -1.1, -.13, snow_m)
snow_field(-3, 8, .2, 8.2, -.12, snow_m, step=.035)
box(-60, 60, 8.2, 160, -1.6, -1.15, snow_m)
post = mat("post", (.12, .075, .045), .75, vary=.5, vary_scale=5, stretch=(6, 6, .7), bump=.4, bump_scale=25)
if CAM == "hero":
    shade = mat("shade", (.022, .017, .015), .9)
    who, _ = officer(2.52, 2.5, -.10, mat("coat", (.055, .050, .058), .9, sheen=.1), shade, mat("hair", (.010, .009, .009), .6), brass, sit=False, facing=-1)
    for o in who[-3:]:                                           # 制帽は無し
        o.hide_render = True
    felt = mat("felt", (.085, .066, .052), .92, sheen=.1, bump=.4, bump_scale=240)   # 待合室の九番と同じ、中折れ帽
    lathe([(.155, .010), (.150, .004), (.10, .002), (.092, .010), (.090, .07), (.080, .115), (.05, .128), (0, .116)], (2.52, 2.47, 1.515), felt)
    for x, y in ((5.0, 5.2), (1.3, 6.2)):
        box(x - .07, x + .07, y - .07, y + .07, -.1, 3.2, post, .012)
        tube([(x, y, 2.80), (x - .4, y, 3.0), (x - .8, y, 2.97)], .02, iron)
        lathe([(.05, .10), (.23, 0), (.235, 0), (.05, .11)], (x - .8, y, 2.85), iron)
        ball((x - .8, y, 2.85), .062, emit("lamp", (1, .66, .34), 30), seg=16)
        point((x - .8, y, 2.72), 300, (1, .56, .24), .05)
    snowfall(200, (0, 6, .8, 12, 0, 5), emit("flake", (.80, .76, .76), .6), (.006, .013), .5)
    stars(400, emit("star", (.8, .88, 1), 2.2), az=(-30, 60), el=(2, 40))
    hills(300, mat("hill", (.010, .014, .024), 1), 26)

print("組み立て %d秒" % (time.time() - T0), flush=True)
if CAM == "hero":
    camera((.13, -4.55, 1.52), (.07, 0, 1.27), lens=30, fstop=5.6, focus=(0, 0, 1.6), roll=0)
    render(OUT, samples=150, exposure=1.35)
else:
    c = (PX0 + PX1) / 2
    camera((c - .25, -2.35, 1.60), (c, 0, 1.655), lens=44, fstop=5.6, focus=(c, 0, 1.65))
    render(OUT, h=760, samples=130, exposure=.7)
