# -*- coding: utf-8 -*-
"""2026-12-03 追加の理科5本（プレートの動き・電気分解・静電気と放電・メダカのたんじょう・台風のしくみ）を units.json（/rika/ の単元表）に入れる（冪等）。グループの先頭に置く。
   使い方: python scripts/rika/add_batch14_to_units.py  → その後 python scripts/rika/build.py"""
import io, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "units.json")
U = json.load(io.open(P, encoding="utf-8"))

NEW = [
    ("sho", "5年", "medaka-tanjou", "小5 動物の誕生（魚の誕生）", "たまごの中で体・目・心ぞうができ、血液が流れ、ふ化するまでを1日ずつ進めて観察する。水温を20℃と28℃にして、かえるまでの日数をくらべる。おすとめすの見分け方のクイズも。"),
    ("sho", "5年", "taifuu-shikumi", "小5 天気の変化（台風と天気の変化）", "台風のうずの向きと目、月ごとの進路を見る。町を進路の右側・左側に置きかえて、風の強さと風向の変わり方、雨の変化をグラフでくらべる。"),
    ("chu", "第1分野（物理・化学）", "denki-bunkai", "中3 化学変化とイオン（水溶液とイオン：電気分解）", "砂糖水と塩化銅水溶液をくらべて電解質・非電解質を確かめ、陽イオンが陰極へ・陰イオンが陽極へ動いて電子を受けわたしする様子を拡大図で見て、式にまとめる。うすい塩酸も選べる。"),
    ("chu", "第1分野（物理・化学）", "denki-bunkai", "中2 化学変化と原子・分子（物質の分解：水の電気分解）", "「水」を選び、管にたまる水素と酸素の体積比 2：1 と、2H₂O → 2H₂ ＋ O₂ を結びつける。気体の確かめ方（マッチの火・線香）も。"),
    ("chu", "第1分野（物理・化学）", "seidenki-houden", "中2 電流とその利用（静電気と電流）", "こすると電子が移って帯電する様子、引き合う力・しりぞけ合う力、火花の放電を確かめる。クルックス管の電子線（陰極線）が電極板や磁石で曲がる様子から「電子は−極から＋極へ、電流の向きはその逆」をまとめる。"),
    ("chu", "第2分野（生物・地学）", "plate-ugoki", "中1 大地の成り立ちと変化（火山と地震：地球内部の働き）", "日本付近の4枚のプレートの図で導入し、断面でプレートの速さを変えて、ひずみのたまり方と海溝型地震・津波を観察する。震源の点の色から、地震の起こる場所と深さのちがいを読み取る。"),
    ("chu", "第2分野（生物・地学）", "taifuu-shikumi", "中2 気象とその変化（日本の気象、自然の恵みと気象災害）", "月を変えて台風の進路のちがいを調べ、太平洋高気圧・偏西風と結びつける。断面で、あたたかい海からの水蒸気と上昇気流、陸に上がると弱まるわけを説明する。"),
    ("ko", "地学基礎・地学", "plate-ugoki", "地学基礎 活動する地球（プレートの運動、火山活動と地震）", "海嶺（プレートが生まれる所）としずみこみ帯をつないで、プレートの境界で起こる火山活動と地震を整理する。火山フロントと深い地震の分布も。"),
]
added = 0
for sec_id, gtitle, sid, unit, use in reversed(NEW):
    sec = next(s for s in U["sections"] if s["id"] == sec_id)
    g = next(g for g in sec["groups"] if g["title"] == gtitle)
    if any(it["id"] == sid and it["unit"] == unit for it in g["items"]): continue
    g["items"].insert(0, {"id": sid, "unit": unit, "use": use}); added += 1
json.dump(U, io.open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"追加 {added}か所")
