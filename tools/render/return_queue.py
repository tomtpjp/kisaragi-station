"""お戻りの列（2027-01-03）。3番ホームに荷物だけが三十九個。並んでいるはずの人は、影だけが写る。

  KSR_FONT=/tmp/ShipporiMincho-Medium.ttf python return_queue.py out.png     （下見は KSR_DRAFT=1。/tmp に Yuji Syuku を置く）
人影は cutout() を shadow_only() にしたもの。雪の上の影だけを落とす。
"""
import math
import random
import sys

import bpy

import kisaragi3d as k3
from kisaragi3d import *

reset(103)
night_sky(low=(.040, .068, .128), high=(.003, .007, .026), strength=1.0)
mo = bpy.data.lights.new("moon", "SUN")
mo.energy, mo.color, mo.angle = 1.05, (.50, .66, 1), .012
m_ = bpy.data.objects.new("moon", mo)
bpy.context.collection.objects.link(m_)
SUN = Vector((.74, -.40, -.74))
AZ = math.degrees(math.atan2(SUN.y, SUN.x)) + 90                     # 影絵の板が月に正面を向く角度
m_.rotation_euler = SUN.to_track_quat("-Z", "Y").to_euler()

snow_m = mat("snow", (.78, .82, .9), .75, bump=.9, bump_scale=26, vary=.10, vary_scale=2.5)
stone = mat("stone", (.20, .195, .18), .82, vary=.55, vary_scale=2.6, bump=.6, bump_scale=22, color2=(.10, .10, .095))
white = mat("white", (.72, .69, .60), .5, vary=.28, vary_scale=4, bump=.05, bump_scale=8)
ink = mat("ink", (.02, .022, .03), .55)
enamel = mat("enamel", (.03, .085, .065), .28, coat=.6, vary=.2)
iron = mat("iron", (.030, .030, .032), .5, .6, vary=.4, vary_scale=8, bump=.25, bump_scale=70)
rust = mat("rust", (.20, .075, .030), .8, vary=.6, vary_scale=30, bump=.4, bump_scale=90)
rail = mat("rail", (.42, .42, .45), .20, 1)
post_m = wood("post", (.040, .024, .015), (.15, .090, .050), .75, "z")
beam = wood("beam", (.040, .024, .015), (.15, .090, .050), .75, "x")
black = mat("black", (.012, .010, .010), .35, coat=.3)
M = luggage_mats()

EDGE, G = 1.95, .10
N = 39
QX = lambda y: -.62 - .012 * (y - 3) + .06 * math.sin(y * 1.7)
ys = [2.95 + 1.06 * i + (random.uniform(-.06, .06) if i else 0) for i in range(N)]

# ---- 荷物 ----
kinds = [
    group(rucksack, M["olive"], M["tan"], M["brass"]), group(trunk, M["brown"], M["edge"], M["brass"]), group(furoshiki, M["purple"]),
    group(boston, M["navy"], M["tan"], M["brass"]), group(paper_bag, M["white"], M["string"], M["print"], "寿"), group(kori, M["wicker"], M["edge"], M["rope"]),
    group(carton, M["card"], M["tape"], M["string"], M["print"]), group(trunk, M["black"], M["edge"], M["brass"], .54, .37, .18), group(furoshiki, M["green"], .33, .22),
    group(boston, M["wine"], M["edge"], M["brass"], .46, .26, .24), group(trunk, M["tan"], M["edge"], M["brass"], .50, .33, .16), group(paper_bag, M["paper"], M["string"], M["print"], "", .28, .33, .11)]
seq = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
while len(seq) < N:
    c = random.randrange(1, 12)
    if c not in seq[-3:]:
        seq.append(c)
bags = []
turns = [24, 30, 18, 34, 22, 27, 15]
for i, (k, y) in enumerate(zip(seq, ys)):
    bags.append(copy_group(kinds[k]))
    place(bags[-1], QX(y), y, G - .012, turns[i] if i < len(turns) else random.uniform(10, 40))
for r in kinds:
    for c in list(r.children):
        bpy.data.objects.remove(c)
# 荷札: 近くの三つだけ読める。行先は白いまま
luggage_tag(QX(ys[1]) + .03, ys[1] - .165, G + .415, M["tag"], M["ink"], M["string"], top=(QX(ys[1]) + .02, ys[1] - .01, G + .455), turn=30)

# ---- 影だけの人 ----
before = set(bpy.data.objects)
coat = mat("coat", (.05, .05, .05), 1)
KIND = ["hat", "skirt", "coat", "child", "cane", "hat", "coat", "skirt"]
for i, y in enumerate(ys):
    if i == 0:                                                     # いちばんうしろの一つには、影もない
        continue
    k = KIND[i - 1] if i <= len(KIND) else random.choice(KIND)
    g = group(cutout, k, coat)
    place(g, QX(y) - .30, y + .16, G, AZ + random.uniform(-12, 12), (.68 if k == "child" else random.uniform(.94, 1.03)))
ghosts = set(bpy.data.objects) - before
shadow_only(ghosts)

# ---- 足跡: 線路の側から、荷物のところまで。帰りの分はない ----
pr = []
for i, y in enumerate(ys[:9]):
    if i == 0:
        continue
    x0, x1, y0 = EDGE - .15, QX(y) + .42, y - .25 + .10 * (i % 3)
    n = int((x0 - x1) / .48)
    for k in range(n + 1):
        t = k / n
        pr.append((x0 + (x1 - x0) * t, y0 + (y - .05 - y0) * t + (.085 if k % 2 else -.085), 90 + random.uniform(-8, 8)))

nf = snow_field(-6, EDGE + .02, -1.2, 11, G, snow_m, step=.018, prints=pr, drift=.045, depth=.085)
sm = nf.modifiers.new("s", "SMOOTH")                           # 足跡の壁のぎざつきを取る
sm.factor, sm.iterations = .5, 3
snow_field(-6, EDGE + .02, 10.95, 90, G, snow_m, step=.22, drift=.07)
snow_field(-90, -5.95, -4, 170, -.1, snow_m, step=.7, drift=.3)
box(EDGE - .06, EDGE + .07, -3, 90, -1.1, G + .015, stone, .03)
snow_field(EDGE - .02, 90, -4, 170, -.98, snow_m, step=.55, drift=.10)
for x in (3.15, 4.22):
    tube([(x, -3, -.80), (x, 165, -.80)], .036, rail, 3)
    tube([(x, -3, -.845), (x, 165, -.845)], .044, rust, 3)
for i in range(13):
    yy, x = 9 + i * 12, 6.4
    box(x - .10, x + .10, yy - .10, yy + .10, -1, 6.0, post_m, .02)
    box(x - .75, x + .75, yy - .05, yy + .05, 5.3, 5.39, beam)
    for u in (-.65, .65):
        ball((x + u, yy, 5.48), .045, white, (1, 1, 1.4), 12)
for u in (-.65, .65):
    tube([(6.4 + u, 9 + t / 10 * 12, 5.52 - .9 * (t / 10 % 1) * (1 - t / 10 % 1)) for t in range(125)], .011, black, 2)

# ---- 「最後尾」の札 ----
SX, SY = -1.38, 3.55
b4 = set(bpy.data.objects)
box(SX - .022, SX + .022, SY - .018, SY + .018, -.1, 1.50, post_m, .004)


def board(d, im):
    from PIL import ImageFont
    f = ImageFont.truetype("/tmp/YujiSyuku-Regular.ttf", 215)
    for i, c in enumerate("最後尾"):
        d.text((180, 205 + i * 205), c, font=f, fill=(28, 22, 20), anchor="mm")
    f = ImageFont.truetype("/tmp/YujiSyuku-Regular.ttf", 62)
    d.text((180, 62), "お戻りの列", font=f, fill=(150, 36, 24), anchor="mm")


art = paper_art(360, 740, board, tone=(226, 214, 184), age=.25, seed=3)
box(SX - .185, SX + .185, SY - .034, SY - .018, .80, 1.545, beam, .005)
sheet(SX - .165, SX + .165, .825, 1.52, SY - .036, art, "saikoubi", wrinkle=.002)
box(SX - .19, SX + .19, SY - .045, SY - .005, 1.545, 1.575, snow_m, .013, 4)
box(SX - .05, SX + .46, SY - .012, SY + .012, 1.44, 1.465, post_m, .004)       # 札の腕木に提灯
b5 = set(bpy.data.objects)
paper_lantern(SX + .38, SY, 1.16, 1.44, "お戻り", "/tmp/YujiSyuku-Regular.ttf", black, R=.115, H=.30, strength=2.2, watts=16)
lamps = [o for o in set(bpy.data.objects) - b5 if o.type == "LIGHT"]
for o in set(bpy.data.objects) - b5 - set(lamps):
    o.visible_shadow = False
sign = list(set(bpy.data.objects) - b4)

# ---- 灯・柵 ----
for i, ly in enumerate((5.6, 15.5, 26, 38, 52, 68)):
    lx, H = -2.75, 3.1
    box(lx - .055, lx + .055, ly - .055, ly + .055, -.2, 3.5, post_m, .012)
    tube([(lx, ly, H), (lx + .42, ly - .06, H + .21), (lx + .85, ly - .12, H + .13)], .015, iron)
    L = (lx + .85, ly - .12, H - .01)
    sh = lathe([(.02, .11), (.04, .09), (.10, .05), (.20, -.01), (.204, -.01), (.105, .058), (.045, .10), (.02, .115)], L, enamel)
    sc = lathe([(0, .125), (.05, .118), (.12, .085), (.20, .02), (.21, 0)], L, snow_m)
    sh.visible_shadow = sc.visible_shadow = False                  # 笠の丸い影が、列の影にまぎれるため
    ball((L[0], L[1], H - .03), .042, emit("lb%d" % i, (1, .68, .36), 34), seg=16)
    point((L[0], L[1], H - .12), 16 if i == 0 else 190, (1, .60, .29), .05)
for y in [4 + 2.2 * i for i in range(32)]:
    box(-4.05, -3.95, y - .05, y + .05, 0, 1.15, post_m, .01)
    ball((-4, y, 1.17), .07, snow_m, (1, 1, .6), 12)
for z in (.55, .98):
    tube([(-4, 4, z), (-4, 72, z)], .03, post_m)
grass = mat("grass", (.20, .14, .07), .9)
for x, y, h in ((5.2, 6.5, .6), (7.2, 9, .7), (5.4, 12, .5)):
    dry_grass(x, y, -.96, grass, 12, h)
stars(620, emit("star", (.8, .88, 1), 2.2), el=(5, 50))
hills(420, mat("hill", (.010, .014, .026), 1), 17, half=900, seed=8, base=-9)

near = [o for o in bpy.data.objects if o.parent in bags[:6]] + sign
solid = bpy.data.collections.new("solid")                          # 提灯の灯りでは、影だけの人の影を出さない（影が二重になるため）
for o in bpy.data.objects:
    if o.type != "LIGHT" and o not in ghosts:
        solid.objects.link(o)
for o in lamps:
    o.light_linking.blocker_collection = solid
light_only(point((.55, .9, 2.0), 30, (1, .62, .32), .12), near)         # 記録係の手燭（画面の外）。近くの荷物と札だけを照らす
camera((.60, .66, 1.78), (.06, 5.2, .67), lens=27, fstop=5.6, focus=(QX(3), 3, .4), roll=-.2)
render(sys.argv[1], samples=128, exposure=.75)
