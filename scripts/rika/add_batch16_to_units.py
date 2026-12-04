# -*- coding: utf-8 -*-
"""2026-12-04 追加（2回目）の理科5本（電気の利用・密度・電力と熱量・放物運動・免疫）を units.json（/rika/ の単元表）に入れる（冪等）。グループの先頭に置く。
   使い方: python -X utf8 scripts/rika/add_batch16_to_units.py  → その後 python -X utf8 scripts/rika/build.py
           （--dry を付けると書きこまずに、入れ先のグループがあるかだけ確かめる）"""
import io, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "units.json")
U = json.load(io.open(P, encoding="utf-8"))
C1 = "第1分野（物理・化学）"

NEW = [
    ("sho", "6年", "denki-riyou", "小6 電気の利用（発電・蓄電、電気の変換、プログラミング）", "実験の前に「回す回数を増やすと、豆電球がつく時間はどうなるか」を予想させ、実験後に豆電球と発光ダイオードの点灯時間の差を数字で確かめる。単元の終わりには⑤で、センサーの条件を変えると明かりがつく時間がどう変わるかを話し合える。"),
    ("chu", C1, "mitsudo", "中1 身の回りの物質（物質のすがた：物質の区別・密度）", "実験の前に、電子てんびんとメスシリンダーの目盛りの読み方を練習し、密度から金属を見分ける流れを確かめる。実験の後は、班の測定値を質量–体積のグラフの直線とくらべ、浮く・沈むを密度の大小で説明させる。"),
    ("chu", C1, "denryoku-netsuryou", "中2 電流とその利用（電流：電気とそのエネルギー＝電力・熱量・電力量）", "電熱線の実験の前に、3本の電熱線で水温がどう上がるかを予想させてグラフで確かめ、実験後は班の記録と比べて「逃げた熱」を考えさせる。計算問題は「逃げる熱を0%」にして答え合わせに使う。"),
    ("ko", "物理基礎・物理", "houbutsu-undou", "物理 様々な運動（平面内の運動：放物運動）", "初速度を変えずに角度だけ変えて水平到達距離を記録させ、45°で最大・30°と60°で同じになることを見つけさせる。問題演習では初速度・角度・高さを数値で入れて、最高点・滞空時間・到達距離の答え合わせに使える。"),
    ("ko", "物理基礎・物理", "houbutsu-undou", "物理基礎 物体の運動とエネルギー（様々な力とその働き：物体の落下運動）", "「① 水平投射」で、水平に投げた球と真下に落とした球のどちらが先に着くかを予想させてから再生する。0.1秒ごとの位置で、鉛直方向は自由落下と同じ運動だと確かめる。空気抵抗にふれる場面は④。"),
    ("ko", "生物基礎・生物", "meneki", "生物基礎 ヒトの体の調節（免疫：免疫の働き）", "導入で①を映し「病原体はどこで止められるか」を予想させ、展開で②を段階送りしながら形の合うリンパ球だけがはたらくことを確かめる。まとめで③を「同じ抗原」「別の抗原」と切りかえ、二次応答が速く多い理由を記憶細胞で説明させる。"),
]
added = 0
for sec_id, gtitle, sid, unit, use in reversed(NEW):
    sec = next(s for s in U["sections"] if s["id"] == sec_id)
    g = next(g for g in sec["groups"] if g["title"] == gtitle)
    if any(it["id"] == sid and it["unit"] == unit for it in g["items"]): continue
    g["items"].insert(0, {"id": sid, "unit": unit, "use": use}); added += 1
if "--dry" in sys.argv:
    print(f"（--dry）追加の予定 {added}か所。書きこまない")
else:
    json.dump(U, io.open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"追加 {added}か所")
