#!/usr/bin/env python3
"""ページで使っている文字だけを抜き出した明朝体（Shippori Mincho, OFL）を作る。

  pip install fonttools brotli   （初回のみ）
  python3 tools/subset_font.py   → assets/fonts/ksr-mincho.woff2

index.html の文字を変えたら毎回実行する（足りない文字だけ別の書体になるのを防ぐ）。
スマホには明朝体が入っていない機種が多いので、これが無いと雰囲気が崩れる。
"""
import os
import pathlib
import subprocess
import sys
import tempfile
import urllib.request

URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/shipporimincho/ShipporiMincho-Medium.ttf"
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(tempfile.gettempdir()) / "ShipporiMincho-Medium.ttf"
if not src.exists():
    urllib.request.urlretrieve(URL, src)
chars = set((root / "index.html").read_text("utf-8")) | {chr(c) for c in range(0x20, 0x7F)}
chars |= {chr(c) for c in range(0x3041, 0x30FF)} | set("、。「」『』（）・ー―…※／〜０１２３４５６７８９")
out = root / "assets/fonts/ksr-mincho.woff2"
out.parent.mkdir(parents=True, exist_ok=True)
txt = pathlib.Path(tempfile.gettempdir()) / "ksr-chars.txt"
txt.write_text("".join(sorted(c for c in chars if c.isprintable())), "utf-8")
subprocess.run([sys.executable, "-m", "fontTools.subset", str(src), "--text-file=" + str(txt),
                "--flavor=woff2", "--layout-features=*", "--output-file=" + str(out)], check=True)
print(out, os.path.getsize(out) // 1024, "KB")
