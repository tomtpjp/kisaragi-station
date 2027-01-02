# 記録写真の撮り方（Blender / Cycles）

SVG の手描きではなく、3D の情景を組んで実際に光を計算し、写真として書き出す。

```bash
# 準備（毎回の環境で最初に一度。約1分）
uv venv -q --python 3.13 /tmp/bv && uv pip install -q --python /tmp/bv/bin/python bpy numpy pillow fonttools brotli

cd tools/render
KSR_DRAFT=1 /tmp/bv/bin/python scene.py /tmp/draft.png    # 下見（約30秒）。構図と光が決まるまで繰り返す
/tmp/bv/bin/python scene.py /tmp/full.png                 # 本番（1600×1040、数分）。タイムアウトに注意し、裏で動かす
/tmp/bv/bin/python finish.py /tmp/full.png ../../assets/hero.webp   # 現像（にじみ・周辺減光・粒子）
```

- `kisaragi3d.py` … 部品集（材質、ガラス、雪面と足跡、星空、人影、映り込みだけに写る人、灯り、カメラ）
- `platform_train.py` … 雪の3番ホームと停車中の 777M（屋外の手本）
- `train_interior.py` … 777M の車内（屋内の手本）
- `duty_room.py` … 駅務室（屋内の手本。同じ部屋を場面・カメラ違いで撮れる: `duty_room.py out.png 0437 fixed`）
- `ticket_gate.py` … 改札口（屋内から雪のホームを見通す手本。`ticket_gate.py out.png 0240|2359`）
- `b_passage.py` … 左手の通路と B出口（長い屋内の手本。`tile`＝目地のあるタイル、`wet_floor`＝水たまりの映る石の床）
- `hina_lineup.py` … 比奈駅のホームの人の列。絵葉書は `finish.py in.png ../../assets/postcard-hina.webp --mono --width 1200 --grain .02`
- `b_outside.py` … B出口の外（雪原・建物・街灯の手本。`mailbox`＝丸型ポスト、`night_sky`＝地平が明るい夜空、`icicles`、`dry_grass`）
- `mail_shelf.py` … 駅務室の郵便の棚（小物の寄りの手本。1600×900）
- `waiting_room.py` … 待合室（床の水たまりに映り込む屋内の手本。`umbrella_open` / `umbrella_hung`＝傘、`puddle` と `water`＝水たまり、`slat_bench`＝長椅子。`waiting_room.py out.png hero|rack`）
- `notice_wall.py` … 掲示板の前（貼り紙の手本。`paper_art`＝文字入りの紙の絵を PIL で作る。しみ・破れ・穴つき、`sheet`＝それをしわとめくれのある紙として貼る。`roll=` で床に丸まる。`wall_lamp` / `stepladder` / `paste_pail`。`notice_wall.py out.png hero|layers`）
- `back_room.py` … 奥の部屋（畳・布団・姿見・掛けた制服の手本。`back_room.py out.png hero|window`。鏡に人を映すときは、鏡の向きを1度ずつ変えて下見で合わせる）
- `fog.py` … 窓の写真から、曇ったガラスの絵を作る（ページの canvas で拭き取る用）
- `join_fog.py` … `back_room.py` の部分撮り直しを重ね、曇り窓の奥に車両の明かりをにじませる
- `bell.py` … 3番ホームの端の鐘楼（木の建物と青銅の手本。`temple_bell`＝梵鐘。乳 108個、`missing` で一つ欠け、`fresh` で新しい乳が付く。`striker`＝撞木、`hemp`＝撚った麻縄、`paper_lantern`＝字入りの提灯。`bell.py out.png hero|near [after]`。書体は `/tmp` に置いた Shippori Mincho と Yuji Syuku を使い、`KSR_FONT` にも前者を渡す）
- `new_year.py` … 元日の夜明け前の3番ホーム（`dawn_sky`＝地平の一方だけが明るい空、`kadomatsu`・`bamboo`・`pine`＝門松、`shide`＝紙垂、`yuzu`＝葉つきの柚子）
- `hibachi.py` … 奥の部屋の火鉢と鏡餅（小物の寄り。`coal`＝割れ目の赤い炭。明るすぎると桃色に飛ぶので熱は 1 前後にする）
- `flooded.py` … 水の張った3番ホーム（映り込みの手本。`lake`＝静かな水面と輪の波紋、`snow_lip`＝縁から垂れた雪、`light_only`＝灯りが照らす物を限る、`pillow`＝枕。列車は `visible_camera` を切って、水の中にだけ写す）
- `dream_shelf.py` … 駅務室の夢の棚（硝子の瓶の手本。傘・鐘・ポストなどの部品を、親の `scale` で縮めて瓶に入れる。2000×720）
- `return_queue.py` … 荷物だけが並ぶ3番ホーム（影だけの人の手本。`cutout`＝影絵の人、`shadow_only`＝影だけを落とす、`group` / `place` / `copy_group`＝部品をまとめて写しを並べる。本番は約4分）
- `luggage_row.py` … 台に並ぶ七つの荷物（2000×560。`luggage_row.py out.png photo|xray`。`xray`＝重なるほど明るい透視写真の材質。荷物は `trunk` `boston` `furoshiki` `paper_bag` `kori` `carton` `rucksack`、札は `luggage_tag`、材質は `luggage_mats`）
- `train_interior.py out.png 7a` … 車内 7A 席の寄り

新しい場面は手本をコピーして作る。新しい部品（駅務室、改札、ベンチなど）は `kisaragi3d.py` に関数として足し、翌日以降も使えるようにする。

時間の目安（4コア）: 屋内の 1600×1040 は 1枚約10分。小さな手直しは `KSR_BORDER=左,右,下,上`（0〜1）でその部分だけ撮り直して重ねると 1分で済む。
布（`drape`）は桟や細い棒に食い込むので、板に見立てた見えない箱（`hide_render`）の上に落とす。部屋より先に計算すると速い。
`ball` は 2027-01-02 に作り直し、`bpy.ops` を使わなくした（鋲の多い列車の場面で、下見が 165秒から 10秒に）。本番を2枚同時に撮ると両方が倍以上遅くなるので、1枚ずつ撮る。
雨粒や雪の粒を何百と撒くときは `ball` ではなく `bead` を使う（待合室の組み立てが約1分から 4秒になり、下見は1枚 16秒で済む）。
写真に手書きの字を入れるときは、筆の書体（Yuji Syuku）を `paper_art` の draw で書く。3D の文字（`text`）より、墨として紙になじむ。
影だけの人は、月の向きに肩幅を向けた平らな影絵（`cutout`）にする。立体の人形だと、影では瓶のような形になって人に見えない。月は高さ 40度前後。笠や提灯の丸い影は紛らわしいので `visible_shadow` を切る。
雪の足跡は、細かい目（step .018）で作り、SMOOTH を掛けると壁のぎざつきが出ない。
