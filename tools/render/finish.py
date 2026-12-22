#!/usr/bin/env python3
"""レンダリングした PNG を「記録写真」に現像し、WebP にする。

  python finish.py in.png out.webp [--grain 0.011] [--bloom 0.35] [--quality 86]
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter

a = argparse.ArgumentParser()
a.add_argument("src")
a.add_argument("dst")
a.add_argument("--grain", type=float, default=0.011)
a.add_argument("--bloom", type=float, default=0.35)
a.add_argument("--vignette", type=float, default=0.42)
a.add_argument("--quality", type=int, default=86)
o = a.parse_args()

im = Image.open(o.src).convert("RGB")
w, h = im.size
# 灯りのにじみ（1/4 の大きさでぼかす）
small = im.resize((w // 4, h // 4), Image.BILINEAR).point(lambda v: max(0, v - 165) * 255 // 90)
glow = Image.blend(small.filter(ImageFilter.GaussianBlur(w / 320)), small.filter(ImageFilter.GaussianBlur(w / 70)), 0.6)
g = np.asarray(glow.resize((w, h), Image.BICUBIC), np.float32) / 255
x = np.asarray(im, np.float32) / 255
x = 1 - (1 - x) * (1 - g * o.bloom * np.array([1, 0.86, 0.66], np.float32))
# 周辺減光
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
r2 = ((xx / w - 0.5) ** 2 + ((yy / h - 0.5) * h / w) ** 2) / 0.36
x *= (1 - o.vignette * np.clip(r2, 0, 1) ** 1.3)[..., None]
# 粒子（暗部ほど目立つフィルムの粒）
rng = np.random.default_rng(1225)
n = Image.fromarray(rng.normal(128, 50, (h, w)).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
n = (np.asarray(n, np.float32) - 128) / 30
x += (n * o.grain * (1.15 - x.mean(2)))[..., None]
x = np.clip(x, 0, 1)
Image.fromarray((x * 255 + 0.5).astype(np.uint8)).save(o.dst, quality=o.quality, method=6)
