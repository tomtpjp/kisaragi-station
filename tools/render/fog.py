#!/usr/bin/env python3
"""窓の写真から、同じ窓が曇ったときの絵を作る（ガラスの部分だけ。ページ側で canvas に重ねて拭き取る）。

  python fog.py in.png ../../assets/back-window-fog.webp
PANES はガラスの四隅、RAIL は桟（元の写真を 1 とした比。写真を撮り直したら合わせ直す）
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PANES = [((.0905, .049), (.4785, .037), (.4785, .903), (.103, .890)), ((.5275, .037), (.9545, .025), (.9425, .917), (.5290, .908))]
RAILS = [((.090, .4745), (.480, .4755), (.478, .497), (.098, .492)), ((.526, .476), (.952, .4805), (.947, .504), (.527, .499))]
im = Image.open(sys.argv[1]).convert("RGB").resize((1000, 625), Image.LANCZOS)
w, h = im.size
m = Image.new("L", (w * 2, h * 2), 0)
d = ImageDraw.Draw(m)
for ps, c in ((PANES, 255), (RAILS, 0)):
    for p in ps:
        d.polygon([(x * w * 2, y * h * 2) for x, y in p], fill=c)
m = np.asarray(m.resize((w, h), Image.LANCZOS), "float32")[..., None] / 255
sharp = np.asarray(im, "float32") / 255
inner = Image.composite(im, Image.new("RGB", (w, h), (46, 56, 82)), Image.fromarray((m[..., 0] * 255).astype("uint8")))
soft = np.asarray(inner.filter(ImageFilter.GaussianBlur(20)), "float32") / 255
rng = np.random.default_rng(30)


def noise(c):
    return np.asarray(Image.fromarray((rng.random((c * h // w, c)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), "float32")[..., None] / 255 - .5


mist = np.array([.50, .57, .70], "float32")
k = np.clip(.50 + noise(6) * .22 + noise(40) * .07, 0, 1)
x = soft * .9 * (1 - k) + mist * k * (.55 + .75 * soft.mean(2, keepdims=True))
x += noise(500) * .05                                             # 細かな水滴
lay = Image.new("L", (w, h), 0)                                   # 流れ落ちた水の筋
d = ImageDraw.Draw(lay)
for _ in range(26):
    px, py = rng.uniform(.1, .95) * w, rng.uniform(.05, .7) * h
    for _ in range(int(rng.uniform(15, 80))):
        d.line([(px, py), (px + rng.normal(0, .5), py + 3)], fill=int(rng.uniform(70, 150)), width=2)
        py += 3
    d.ellipse([px - 2, py - 2, px + 3, py + 4], fill=190)
s = np.asarray(lay.filter(ImageFilter.GaussianBlur(.8)), "float32")[..., None] / 255
x = x * (1 - s * .6) + sharp * s * .6
out = np.dstack([np.clip(x, 0, 1), m[..., 0]])
Image.fromarray((out * 255 + .5).astype("uint8"), "RGBA").save(sys.argv[2], quality=80, method=6)
