#!/usr/bin/env python3
"""レンダリングした PNG を「記録写真」に現像し、WebP にする。

  python finish.py in.png out.webp [--grain 0.011] [--bloom 0.35] [--quality 86] [--lift 0.88] [--mono] [--width 1200]
  --mono=古い絵葉書の単色刷り（褪せた黒と生成りの紙）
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
a.add_argument("--lift", type=float, default=1.0)                  # 1より小さいと中間調を起こす（暗すぎた屋内に .88 など）
a.add_argument("--quality", type=int, default=86)
a.add_argument("--mono", action="store_true")
a.add_argument("--width", type=int, default=0)
o = a.parse_args()

im = Image.open(o.src).convert("RGB")
w, h = im.size
# 灯りのにじみ（1/4 の大きさでぼかす）
small = im.resize((w // 4, h // 4), Image.BILINEAR).point(lambda v: max(0, v - 165) * 255 // 90)
glow = Image.blend(small.filter(ImageFilter.GaussianBlur(w / 320)), small.filter(ImageFilter.GaussianBlur(w / 70)), 0.6)
g = np.asarray(glow.resize((w, h), Image.BICUBIC), np.float32) / 255
x = np.asarray(im, np.float32) / 255
x = 1 - (1 - x) * (1 - g * o.bloom * np.array([1, 0.86, 0.66], np.float32))
x = np.clip(x, 0, 1) ** o.lift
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
if o.mono:                                                       # 明るさだけを取り出し、褪せた墨色〜紙色に置き換える
    g = x @ np.array([.3, .59, .11], np.float32)
    lo, hi = np.percentile(g, (.5, 99.5))
    g = np.clip((g - lo) / (hi - lo), 0, 1)[..., None] ** .82
    x = np.array([.15, .125, .105], np.float32) * (1 - g) + np.array([.90, .84, .70], np.float32) * g
out = Image.fromarray((x * 255 + 0.5).astype(np.uint8))
if o.width:
    out = out.resize((o.width, round(h * o.width / w)), Image.LANCZOS)
out.save(o.dst, quality=o.quality, method=6)
