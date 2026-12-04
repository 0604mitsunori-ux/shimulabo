# -*- coding: utf-8 -*-
"""2026-12-04 追加（2回目）の理科5本を、トップ・llms.txt・サイトマップ・share.js・OGP・build_sims.py の MODULES に登録する（冪等）。
   各ページは `python scripts/rika/build_sims.py --module <モジュール>` で生成済みであること（ここではページを作り直さない）。
   登録の処理そのものは _register_rika_1203.py の後半をそのまま使う（MODULES の目印だけ sims_hoshi_isshou に読みかえ）。
   使い方: python -X utf8 scripts/_register_rika_1204b.py          （登録）
           python -X utf8 scripts/_register_rika_1204b.py --dry    （書きこまずに目印だけ確かめる）
   このあと: python scripts/rika/add_batch16_to_units.py → python scripts/rika/build.py"""
import importlib, io, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "rika"))
DRY = "--dry" in sys.argv
rd = lambda p: io.open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, s):
    if DRY:
        print("（--dry）書きこまない:", p, len(s), "字")
        return
    io.open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="\n").write(s)
TODAY = "2026-12-04"
MODS = ["sims_denki_riyou", "sims_mitsudo", "sims_denryoku_netsuryou", "sims_houbutsu_undou", "sims_meneki"]
GRAD = "linear-gradient(135deg,#ecfeff,#cffafe)"
SHO6 = "### 小学校 6年"
CHU1 = "### 中学校 第1分野（物理・化学）"
KO_B = "### 高校 物理基礎・物理"
KO_S = "### 高校 生物基礎・生物"
# llms.txt 用：slug → (説明1文, [(単元の見出し, 「単元名。使い方」), ...])
LL = {
 "denki-riyou": ("手回し発電機の回す速さ・向きと電流、コンデンサーにためた回数と豆電球・発光ダイオードの点灯時間のくらべ（30回で約10秒と約15分）、電気を光・音・熱・運動に変える器具、明るさセンサーと人感センサーで明かりを自動でつけるプログラムを、学校の実験の測定値をもとにした計算で確かめられる小6理科「電気の利用」のシミュレーター。",
   [(SHO6, "小6 電気の利用（発電・蓄電、電気の変換、プログラミング）。手回し発電機と光電池でつくる、コンデンサーにためる、豆電球と発光ダイオードの点灯時間をくらべる、センサーで明かりを自動でつける。")]),
 "mitsudo": ("電子てんびんで質量、メスシリンダーで体積をはかり（液面のへこんだ下の面を真横から0.1 cm³まで読む）、密度＝質量÷体積から正体のわからない金属を見分ける中1理科の密度シミュレーター。同じ体積・同じ質量のくらべ、液体に浮く・沈むの予想、質量と体積のグラフと計算問題つき。",
   [(CHU1, "中1 身の回りの物質（物質のすがた：物質の区別・密度）。メスシリンダーの目盛りの読み方、密度の計算と金属の見分け方、浮く・沈むと密度の大小、質量–体積のグラフの傾き。")]),
 "denryoku-netsuryou": ("6V−6W・9W・18Wの電熱線で水100gをあたためる実験の水温グラフ、P＝VI・Q＝Ptと水が得た熱量（4.2×質量×上昇温度）の計算、電圧と電力の関係、家庭の電気器具の電力量（Wh・kWh・J）を確かめられる、中2理科「電流とその利用」の電力・熱量・電力量シミュレーター。",
   [(CHU1, "中2 電流とその利用（電気とそのエネルギー：電力・熱量・電力量）。電熱線の発熱と水の上昇温度が電力と時間に比例すること、発熱量と水が得た熱量のちがい、Wh・kWh・J の換算。")]),
 "houbutsu-undou": ("水平投射と自由落下が同時に落ちるようすを0.1秒ごとの位置でくらべ、斜方投射は初速度と角度を変えて最高点・滞空時間・水平到達距離（45°で最大、30°と60°で同じ）を計算し、モンキーハンティング、速さに比例する空気抵抗、月・火星・木星の重力での軌道と x–t・y–t・vy–t グラフまで確かめられる高校物理の放物運動シミュレーター。",
   [(KO_B, "物理 様々な運動（平面内の運動：放物運動）／物理基礎 物体の落下運動。水平投射・斜方投射の速度の成分、最高点・滞空時間・水平到達距離の計算、モンキーハンティング、空気抵抗のある軌道。")]),
 "meneki": ("物理的・化学的防御、自然免疫（食作用・NK細胞）、獲得免疫（体液性免疫・細胞性免疫）を細胞の粒の動きと形の合う・合わないで観察でき、一次応答と二次応答の抗体量のグラフ（模式図）、ワクチン、アレルギー・自己免疫疾患・エイズ・血清療法も切りかえて確かめられる、高校 生物基礎の免疫シミュレーター。",
   [(KO_S, "生物基礎 ヒトの体の調節（免疫：免疫の働き）。3つの防御、樹状細胞の抗原提示からヘルパーT細胞・B細胞・キラーT細胞のはたらき、記憶細胞と二次応答、免疫の異常。")]),
}
# 登録の処理は 2026-12-03 版の後半（SIMS = [] から最後まで）をそのまま実行する。MODULES の末尾の目印だけ読みかえる。
_src = rd("scripts/_register_rika_1203.py")
_tail = _src[_src.index("SIMS = []\n"):].replace('"sims_kou_seibutsu_tensha', '"sims_hoshi_isshou')
exec(_tail)
