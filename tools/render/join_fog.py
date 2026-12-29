#!/usr/bin/env python3
"""back_room.py の仕上げ: 撮り直した部分（KSR_BORDER）を重ね、曇った窓の奥に車両の明かりだけをにじませる。

  python join_fog.py full.png part.png out.png    part は KSR_BORDER=.39,.71,.35,.77
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

full, part = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
w, h = full.size
box = (int(.39 * w) + 4, int(.23 * h) + 4, int(.71 * w) - 4, int(.65 * h) - 4)
edge = Image.new("L", (w, h), 0)
ImageDraw.Draw(edge).rectangle([box[0] + 6, box[1] + 6, box[2] - 6, box[3] - 6], fill=255)
edge = edge.filter(ImageFilter.GaussianBlur(3))
out = Image.composite(part, full, edge)
panes = Image.new("L", (w, h), 0)
for p in ((674, 285, 792, 363), (674, 370, 792, 444), (808, 285, 927, 363), (808, 370, 927, 444)):
    ImageDraw.Draw(panes).rectangle(p, fill=150)
glow = np.asarray(full.crop((674, 285, 928, 445)).filter(ImageFilter.GaussianBlur(11)))
soft = full.copy()
soft.paste(Image.fromarray(glow), (674, 285))
Image.composite(soft, out, panes.filter(ImageFilter.GaussianBlur(.7))).save(sys.argv[3])
