#!/usr/bin/env python3
"""ページで使っている文字だけを抜き出した明朝体（Shippori Mincho, OFL）を作る。

  pip install fonttools brotli   （初回のみ）
  python3 tools/subset_font.py   → assets/fonts/ksr-mincho.woff2
  index.html の <!-- fude ... --> 〜 <!-- /fude --> の中の文字は、筆の書体（Yuji Syuku, OFL）でも作る
                                 → assets/fonts/ksr-fude.woff2

index.html の文字を変えたら毎回実行する（足りない文字だけ別の書体になるのを防ぐ）。
スマホには明朝体が入っていない機種が多いので、これが無いと雰囲気が崩れる。
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request

URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/shipporimincho/ShipporiMincho-Medium.ttf"
FUDE = "https://raw.githubusercontent.com/google/fonts/main/ofl/yujisyuku/YujiSyuku-Regular.ttf"
root = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.gettempdir())


def subset(url, chars, name):
    src = tmp / url.rsplit("/", 1)[1]
    if not src.exists():
        urllib.request.urlretrieve(url, src)
    out = root / "assets/fonts" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    txt = tmp / (name + ".txt")
    txt.write_text("".join(sorted(c for c in chars if c.isprintable())), "utf-8")
    subprocess.run([sys.executable, "-m", "fontTools.subset", str(src), "--text-file=" + str(txt),
                    "--flavor=woff2", "--layout-features=*", "--output-file=" + str(out)], check=True)
    print(out, os.path.getsize(out) // 1024, "KB")


html = (root / "index.html").read_text("utf-8")
chars = set(html) | {chr(c) for c in range(0x20, 0x7F)}
chars |= {chr(c) for c in range(0x3041, 0x30FF)} | set("、。「」『』（）・ー―…※／〜０１２３４５６７８９")
subset(URL, chars, "ksr-mincho.woff2")
fude = "".join(re.findall(r"<!-- fude.*?-->(.*?)<!-- /fude -->", html, re.S))
if fude:
    subset(FUDE, set(re.sub(r"</?[a-z][^>]*?(data-after=\"[^\"]*\")?[^>]*>", r"\1", fude)) | set("0123456789:M"), "ksr-fude.woff2")
