# -*- coding: utf-8 -*-
"""溶岩は何度？シミュレーター（2026-12-18・リクエスト「溶岩は何度？」）
   sims/yougan-ondo/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_yougan_ondo.py
   ① 大きな温度計で身近な温度とくらべる ② 山の斜面に溶岩を流す（種類・温度・かたむき） ③ 物をのせたら、とける？燃える？
   溶岩の温度＝気象庁「防災メモ【溶岩流】」・USGS（アメリカ地質調査所）・産総研 地質調査総合センター。
   とける温度＝PubChem（アメリカ国立衛生研究所）。ほかの温度も REFS にある資料で確かめたものだけ。
   流れ方の計算（流れやすさ・止まる角度・冷える速さ・固まる温度）は、このページで決めた設定（めやす）。
   数字はこのファイルの SRC / K から、本文と JS の両方に入れる。既存の sims/kazan-kaseigan（火山の形と火成岩）とは中身を分けている。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "yougan-ondo"
NAME = "溶岩は何度？シミュレーター"
CAT = "ふしぎ・現象"
REQ = "溶岩は何度？"
TITLE = "溶岩は何度？シミュレーター｜800〜1,200℃の溶岩を流して、鉄や金がとけるか確かめる｜シミュラボ"
DESC = ("溶岩の温度は、ふき出したときに800〜1,200℃くらい（気象庁の資料）。玄武岩質・安山岩質・流紋岩質でちがいます。"
        "大きな温度計でお風呂・ピザがま・ろうそくの炎・鉄がとける温度・太陽の表面とくらべ、山の斜面に溶岩を流して、速さ・広がり・色の変わり方を見て、"
        "水・木・金・鉄をのせたらどうなるかを確かめられます。気象庁・産総研・USGSなどの出典つきで、やさしく解説します。")
OG_T = "溶岩は何度？\n流して、くらべて、とかしてみる"
OG_D = "溶岩は800〜1,200℃くらい。温度計でくらべて、山に流して、金や鉄をのせてみよう。気象庁・USGSなどの数字で確かめます。"
H1 = "溶岩は何度？"

# ---------- 出どころのある数字（REFS を見て確かめたもの） ----------
KELVIN = 273.15


def k2c(k):
    """PubChem の融点（ケルビン）→ ℃。もとの小数のけた数を引きつぐ（最大2けた）"""
    s = str(k); dec = min(2, len(s.split(".")[1])) if "." in s else 0
    return round(float(k) - KELVIN, dec), dec


def fmt(v, dec=0):
    return f"{v:,.{dec}f}"


MELT_K = dict(tin="505.08", lead="600.61", aluminum="933.437", silver="1234.93", gold="1337.33", copper="1357.77", iron="1811", tungsten="3695")   # PubChem 周期表
MELT = {k: k2c(v) for k, v in MELT_K.items()}
MT = {k: ("" if d else "約") + fmt(v, d) for k, (v, d) in MELT.items()}     # 表示用「1,064.18」「約1,538」

SRC = dict(
    JMA_LO=800, JMA_HI=1200,                    # 気象庁 防災メモ【溶岩流】「噴出時の温度が800℃～1200℃程度」
    KIL=1170, KIL_TUBE=1250, KIL_SEA=1140,      # USGS FAQ：キラウエアの溶岩（噴出時・溶岩トンネルの中・海に着いたとき）
    COL=[("黄色", 1000, 1200), ("オレンジ色", 800, 1000), ("赤色", 600, 800)],   # USGS FAQ：光る岩の色と温度
    BAS=(1100, 1250),                           # USGS CalVO：玄武岩〜玄武岩質安山岩のマグマの噴火温度（高いとき）
    AND=(900, 1100),                            # USGS 用語集 Andesite
    RHY_USGS=(800, 1000), RHY_GSJ=(700, 800),   # USGS CalVO：ケイ素の多いマグマ（流紋岩）の噴火温度／産総研：流紋岩質マグマ
    BAS_GSJ=1200, MAGMA_DEEP=1500,              # 産総研：玄武岩質マグマ 約1200℃／地下で発生したマグマ 1500℃以上
    V_BAS_STEEP=10, V_BAS_GENTLE=1, V_BAS_CH=30, AND_KM=8, DOME_M=30,     # USGS 溶岩流のページ（km/h・km・m）
    PF=800,                                     # USGS 用語集：火砕流は typically >800℃
    PF_KMH=100,                                 # 気象庁：火砕流は時速100km以上になることがある
    BATH=41, BOIL=99.974, OVEN=260, PIZZA=(370, 540), HAIR=93, GLASS=1320, GLASS_WORK=(870, 1040),
    WOOD=(420, 460), CANDLE=1400, QUARTZ=(1710, 1736), SUN=5500, SUN_CORE=15000000,
)
RHY = (SRC["RHY_GSJ"][0], SRC["RHY_USGS"][1])   # 700〜1,000℃（2つの資料を合わせたはば）

# 溶岩の種類（温度のはば＝上の資料。t0 は、はじめの温度）
TYPES = [
    dict(id="basalt", name="玄武岩質", nick="さらさら", lo=SRC["BAS"][0], hi=SRC["BAS"][1], t0=SRC["KIL"], t0src="ハワイ・キラウエア火山の溶岩（USGS）",
         visc="弱い", shape="たて状火山", shapeD="うすく広がって、平たい山になりやすい",
         speed=f"急な斜面で先の速さは最大で時速{SRC['V_BAS_STEEP']}kmほど、ゆるい斜面ではふつう時速{SRC['V_BAS_GENTLE']}kmより遅い（USGS）",
         src="USGS カリフォルニア火山観測所"),
    dict(id="andesite", name="安山岩質", nick="中くらい", lo=SRC["AND"][0], hi=SRC["AND"][1], t0=(SRC["AND"][0] + SRC["AND"][1]) // 2, t0src="はばのまん中（設定）",
         visc="中くらい", shape="成層火山", shapeD="あつい流れになり、円すいの形の山になりやすい",
         speed=f"1時間に数kmほどで、火口から{SRC['AND_KM']}kmより先まで流れることは、めったにない（USGS）",
         src="USGS 火山ハザードプログラム用語集"),
    dict(id="rhyolite", name="流紋岩質", nick="ねばねば", lo=RHY[0], hi=RHY[1], t0=SRC["RHY_USGS"][0], t0src="2つの資料のはばのさかい目（設定）",
         visc="強い", shape="溶岩ドーム", shapeD="ほとんど流れず、火口の上にもり上がる",
         speed=f"溶岩ドームをつくる流れは、ふつう1時間に数mより遅い（USGS）",
         src="産総研 地質調査総合センター／USGS"),
]
TYPE = {t["id"]: t for t in TYPES}

# 温度計にならべるもの［id, 絵文字, 名前, 下, 上, 表示, 出どころ, ひとこと, 種類］
TH = [
    ("bath", "🛁", "おふろのお湯", SRC["BATH"], SRC["BATH"], f"{SRC['BATH']}℃以下", "消費者庁", "消費者庁は、おふろのお湯は41度以下をめやすに、とよびかけています。", "life"),
    ("boil", "🫖", "ふっとうするお湯", SRC["BOIL"], SRC["BOIL"], "約100℃", "PubChem", f"水がふっとうする温度は{SRC['BOIL']}℃（1気圧）。約100℃です。", "life"),
    ("oven", "🍪", "家のオーブン", SRC["OVEN"], SRC["OVEN"], f"{SRC['OVEN']}℃ほど", "USGS", f"USGSの記事では、ふつうのオーブンは{SRC['OVEN']}℃ほどまで、と紹介されています。", "life"),
    ("pizza", "🍕", "まきのピザがま", SRC["PIZZA"][0], SRC["PIZZA"][1], f"{SRC['PIZZA'][0]}〜{SRC['PIZZA'][1]}℃", "USGS", f"USGSの記事では、まきで焼くピザがまは{SRC['PIZZA'][0]}〜{SRC['PIZZA'][1]}℃ではたらき、1〜2分でピザが焼ける、と紹介されています。", "life"),
    ("wood", "🪵", "木が燃え出す", SRC["WOOD"][0], SRC["WOOD"][1], f"約{SRC['WOOD'][0]}〜{SRC['WOOD'][1]}℃", "林野庁の資料", f"木は、火を近づけなくても、約{SRC['WOOD'][0]}〜{SRC['WOOD'][1]}℃前後まで熱くなると燃え出します（発火点）。", "life"),
    ("aluminum", "🥫", "アルミニウムがとける", MELT["aluminum"][0], MELT["aluminum"][0], f"{MT['aluminum']}℃", "PubChem", f"アルミニウムがとける温度（融点）は{MT['aluminum']}℃です。", "metal"),
    ("rhyolite", "🌋", "流紋岩質の溶岩", RHY[0], RHY[1], f"{fmt(RHY[0])}〜{fmt(RHY[1])}℃", "産総研・USGS", f"ねばねばの溶岩。産総研は流紋岩質マグマを{SRC['RHY_GSJ'][1]}〜{SRC['RHY_GSJ'][0]}℃、USGSはケイ素の多いマグマの噴火温度を{SRC['RHY_USGS'][0]}〜{fmt(SRC['RHY_USGS'][1])}℃くらいとしています。", "lava"),
    ("andesite", "🌋", "安山岩質の溶岩", SRC["AND"][0], SRC["AND"][1], f"{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃", "USGS", f"中くらいのねばりけ。USGSの用語集では、安山岩は{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃でふき出します。", "lava"),
    ("gold", "🥇", "金がとける", MELT["gold"][0], MELT["gold"][0], f"{MT['gold']}℃", "PubChem", f"金がとける温度（融点）は{MT['gold']}℃です。", "metal"),
    ("basalt", "🌋", "玄武岩質の溶岩", SRC["BAS"][0], SRC["BAS"][1], f"{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃", "USGS", f"さらさらの溶岩。USGSによると、玄武岩などのマグマの噴火温度は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃にもなります。ハワイのキラウエア火山の溶岩は約{fmt(SRC['KIL'])}℃です。", "lava"),
    ("glass", "🫙", "ガラスの原料をとかす", SRC["GLASS"], SRC["GLASS"], f"約{fmt(SRC['GLASS'])}℃", "USGS", f"USGSの記事では、原料をとかしてガラスにするのは約{fmt(SRC['GLASS'])}℃、と紹介されています。", "life"),
    ("candle", "🕯️", "ろうそくの炎", SRC["CANDLE"], SRC["CANDLE"], f"最高{fmt(SRC['CANDLE'])}℃", "NISTの論文", f"ろうそくの炎のいちばん熱い所は{fmt(SRC['CANDLE'])}℃（NISTの研究者の論文にある表の数字）。溶岩より熱いのです。", "life"),
    ("iron", "🔩", "鉄がとける", MELT["iron"][0], MELT["iron"][0], f"{MT['iron']}℃", "PubChem", f"鉄がとける温度（融点）は{MT['iron']}℃です。", "metal"),
    ("quartz", "💎", "石英（水晶）がとける", SRC["QUARTZ"][0], SRC["QUARTZ"][1], f"約{fmt(SRC['QUARTZ'][0])}〜{fmt(SRC['QUARTZ'][1])}℃", "PubChem", f"砂や水晶のおもな成分の二酸化ケイ素（石英）がとける温度は、約{fmt(SRC['QUARTZ'][0])}〜{fmt(SRC['QUARTZ'][1])}℃（結晶の形でちがいます）。", "metal"),
    ("tungsten", "💡", "タングステンがとける", MELT["tungsten"][0], MELT["tungsten"][0], f"{MT['tungsten']}℃", "PubChem", f"タングステンという金属がとける温度（融点）は{MT['tungsten']}℃です。", "metal"),
    ("sun", "☀️", "太陽の表面", SRC["SUN"], SRC["SUN"], f"約{fmt(SRC['SUN'])}℃", "NASA", f"NASAによると、太陽の表面（光球）は約{fmt(SRC['SUN'])}℃です。", "life"),
]
# ③ 物をのせたら［id, 絵文字, 名前, くらべる温度（下）, 上, 種類, 表示, 出どころ］
ITEMS = [
    ("water", "💧", "水", SRC["BOIL"], SRC["BOIL"], "boil", f"ふっとうする温度 {SRC['BOIL']}℃（約100℃）", "PubChem"),
    ("wood", "🪵", "木", SRC["WOOD"][0], SRC["WOOD"][1], "burn", f"燃え出す温度 約{SRC['WOOD'][0]}〜{SRC['WOOD'][1]}℃", "林野庁の資料"),
    ("tin", "🥄", "すず", MELT["tin"][0], MELT["tin"][0], "melt", f"とける温度 {MT['tin']}℃", "PubChem"),
    ("lead", "⚓", "なまり", MELT["lead"][0], MELT["lead"][0], "melt", f"とける温度 {MT['lead']}℃", "PubChem"),
    ("aluminum", "🥫", "アルミニウム", MELT["aluminum"][0], MELT["aluminum"][0], "melt", f"とける温度 {MT['aluminum']}℃", "PubChem"),
    ("silver", "🥈", "銀", MELT["silver"][0], MELT["silver"][0], "melt", f"とける温度 {MT['silver']}℃", "PubChem"),
    ("gold", "🥇", "金", MELT["gold"][0], MELT["gold"][0], "melt", f"とける温度 {MT['gold']}℃", "PubChem"),
    ("copper", "🥉", "銅", MELT["copper"][0], MELT["copper"][0], "melt", f"とける温度 {MT['copper']}℃", "PubChem"),
    ("iron", "🔩", "鉄", MELT["iron"][0], MELT["iron"][0], "melt", f"とける温度 {MT['iron']}℃", "PubChem"),
    ("quartz", "💎", "石英（石の成分）", SRC["QUARTZ"][0], SRC["QUARTZ"][1], "melt", f"とける温度 約{fmt(SRC['QUARTZ'][0])}〜{fmt(SRC['QUARTZ'][1])}℃", "PubChem"),
    ("tungsten", "💡", "タングステン", MELT["tungsten"][0], MELT["tungsten"][0], "melt", f"とける温度 {MT['tungsten']}℃", "PubChem"),
]

# ---------- このページで決めた設定（めやす） ----------
K = dict(
    N=200,                       # 設定：山を横に分けるます目の数
    DT=1 / 240,                  # 設定：計算の1歩（秒）
    Q=0.00072,                   # 設定：1秒にふき出す溶岩の量（画面のはば=1 としたときの面積）
    ERUPT=13.0,                  # 設定：1回にふき出しつづける長さ（アニメの秒）
    FREEZE=600,                  # 設定：この温度より下がったら「固まった岩」としてあつかう（USGSの「赤く光る」温度の下のはし）
    COOL=24.0,                   # 設定：冷える速さのもとの数字（℃/秒・アニメの中）。うすい所ほど速く冷える
    CBASE=0.35,                  # 設定：あつい所の冷え方の割合
    HREF=0.012,                  # 設定：「うすい」のめやすの厚さ
    G=150.0,                     # 設定：流れの速さの係数
    MOB=dict(basalt=1.0, andesite=0.5, rhyolite=0.4),      # 設定：流れやすさ（玄武岩質を1として）
    YIELD=dict(basalt=0.03, andesite=0.15, rhyolite=0.32),    # 設定：これより急なかたむきでないと流れない（高さ÷横）
    HMIN=dict(basalt=0.0035, andesite=0.008, rhyolite=0.014),  # 設定：流れの先の、いちばんうすい厚さ
    FOUNT=dict(basalt=1.0, andesite=0.42, rhyolite=0.1),       # 設定：火口の火花の多さ（絵）
    SLOPES=dict(gentle=0.055, steep=0.2),                      # 設定：はじめの山の高さ（はば1に対して）
    SLOPE0="steep",
    VXMAX=1.5,                   # 設定：絵を、たて方向に最大で何倍に引きのばすか
    CRUST=170,                   # 設定：表面を、中より何℃ぶん暗くえがくか（絵）
    GLOW=7.0,                    # 設定：固まった岩の赤みが消えるまでの秒（絵）
    TH_NEAR=1600, TH_FAR=6000,   # 設定：温度計の目もりの上のはし
    T3_MIN=RHY[0], T3_MAX=SRC["BAS"][1],
)

LEAD = (f"答えから言うと、溶岩の温度は、ふき出したときに{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃くらいです（気象庁の資料）。"
        f"さらさらの玄武岩質は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃、安山岩質は{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃、ねばねばの流紋岩質は{RHY[0]}〜{fmt(RHY[1])}℃くらい。"
        f"金（{MT['gold']}℃）はとかせても、鉄（{MT['iron']}℃）はとかせない温度です。下で、くらべて、流して、確かめてみましょう。")
NOTE = ("溶岩の温度は、気象庁・産業技術総合研究所 地質調査総合センター・USGS（アメリカ地質調査所）の資料の数字です。"
        "物がとける温度は PubChem（アメリカ国立衛生研究所）などの数字です。溶岩の流れ方の計算と絵は、このページで決めた設定（めやす）で、本物の速さや大きさではありません（くわしくは下の解説と参考資料）。")


def type_table():
    rows = ""
    for t in TYPES:
        rows += (f"<tr><td><b>{t['name']}</b>（{t['nick']}）</td><td>{fmt(t['lo'])}〜{fmt(t['hi'])}℃</td><td>{t['visc']}</td>"
                 f"<td>{t['speed']}</td><td>{t['shape']}（{t['shapeD']}）</td><td>{t['src']}</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>溶岩の種類</th><th>ふき出す温度</th><th>ねばりけ</th><th>流れ方</th><th>できやすい火山の形</th><th>温度の出どころ</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def th_table():
    rows = "".join(f"<tr><td>{e} {n}</td><td>{t}</td><td>{s}</td></tr>" for _, e, n, lo, hi, t, s, d, k in sorted(TH, key=lambda x: (x[3] + x[4]) / 2))
    return f'<div class="tbl-scroll"><table><thead><tr><th>くらべるもの</th><th>温度</th><th>出どころ</th></tr></thead><tbody>{rows}</tbody></table></div>'


def verdict(item, T):
    """③ の判定（JS の melts と同じ）"""
    _, _, _, lo, hi, kind, _, _ = item
    if kind == "boil": return "ふっとうして水蒸気になる"
    if kind == "burn": return "燃える" if T >= hi else ("燃え出すかもしれない" if T >= lo else "燃えない")
    return "とける" if T >= hi else ("とけはじめる" if T >= lo else "とけない")


def item_table():
    head = "".join(f"<th>{t['name']}<br>{fmt(t['t0'])}℃</th>" for t in TYPES)
    rows = ""
    for it in ITEMS:
        rows += f"<tr><td>{it[1]} {it[2]}</td><td>{it[6]}</td>" + "".join(f"<td>{verdict(it, t['t0'])}</td>" for t in TYPES) + f"<td>{it[7]}</td></tr>"
    return (f'<div class="tbl-scroll"><table><thead><tr><th>のせる物</th><th>くらべる温度</th>{head}<th>出どころ</th></tr></thead><tbody>{rows}</tbody></table></div>')


def const_table():
    rows = [
        ("溶岩流の温度（ふき出したとき）", f"{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃程度", "気象庁 防災メモ【溶岩流】"),
        ("玄武岩質（玄武岩〜玄武岩質安山岩）の噴火温度", f"高いときで {fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃", "USGS カリフォルニア火山観測所"),
        ("キラウエア火山の溶岩", f"ふき出すとき約{fmt(SRC['KIL'])}℃・溶岩トンネルの中 約{fmt(SRC['KIL_TUBE'])}℃・海に着いたとき {fmt(SRC['KIL_SEA'])}℃", "USGS FAQ"),
        ("安山岩がふき出す温度", f"{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃", "USGS 用語集"),
        ("流紋岩質", f"マグマ {SRC['RHY_GSJ'][1]}〜{SRC['RHY_GSJ'][0]}℃（産総研）／ケイ素の多いマグマの噴火温度 {SRC['RHY_USGS'][0]}〜{fmt(SRC['RHY_USGS'][1])}℃くらい（USGS）", "産総研・USGS"),
        ("光る岩の色と温度", "・".join(f"{n} {fmt(a)}〜{fmt(b)}℃" for n, a, b in SRC["COL"]), "USGS FAQ"),
        ("金属がとける温度", "・".join(f"{n} {MT[k]}℃" for k, n in (("tin", "すず"), ("lead", "なまり"), ("aluminum", "アルミニウム"), ("silver", "銀"), ("gold", "金"), ("copper", "銅"), ("iron", "鉄"), ("tungsten", "タングステン"))), "PubChem（ケルビンの数字から273.15を引いた）"),
        ("石英（二酸化ケイ素）がとける温度", f"約{fmt(SRC['QUARTZ'][0])}〜{fmt(SRC['QUARTZ'][1])}℃", "PubChem"),
        ("水がふっとうする温度", f"{SRC['BOIL']}℃", "PubChem"),
        ("木が燃え出す温度（発火点）", f"約{SRC['WOOD'][0]}〜{SRC['WOOD'][1]}℃前後", "林野庁の資料"),
        ("ろうそくの炎（いちばん熱い所）", f"{fmt(SRC['CANDLE'])}℃", "NISTの研究者の論文"),
        ("太陽の表面", f"約{fmt(SRC['SUN'])}℃", "NASA"),
        ("固まった岩としてあつかう温度", f"{K['FREEZE']}℃より下", "設定（めやす）"),
        ("流れやすさ（玄武岩質を1として）", f"安山岩質 {K['MOB']['andesite']}・流紋岩質 {K['MOB']['rhyolite']}", "設定（めやす）"),
        ("流れ出すかたむき（高さ÷横）", f"玄武岩質 {K['YIELD']['basalt']}・安山岩質 {K['YIELD']['andesite']}・流紋岩質 {K['YIELD']['rhyolite']}", "設定（めやす）"),
        ("冷える速さ（アニメの中）", f"1秒に{K['COOL'] * K['CBASE']:.2f}〜{K['COOL'] * (K['CBASE'] + 1):.2f}℃（うすい所ほど速い）", "設定（めやす）"),
        ("1回にふき出す長さ・はじめの山の高さ", f"{K['ERUPT']:.0f}秒・はばの{K['SLOPES']['gentle'] * 100:.1f}%（ゆるい）／{K['SLOPES']['steep'] * 100:.0f}%（急）", "設定（めやす）"),
        ("安山岩質・流紋岩質の「はじめの温度」", f"{fmt(TYPE['andesite']['t0'])}℃・{fmt(TYPE['rhyolite']['t0'])}℃", "設定（はばの中から選んだ）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{d}</td></tr>" for a, b, d in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("溶岩は何度ですか？",
     f"気象庁の資料では、溶岩流は、ふき出したときの温度が{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃程度です。種類でちがい、玄武岩質は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃、安山岩質は{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃（どちらもUSGS）、"
     f"流紋岩質は{RHY[0]}〜{fmt(RHY[1])}℃くらい（産総研とUSGS）です。ハワイのキラウエア火山の溶岩は、ふき出すときに約{fmt(SRC['KIL'])}℃です（USGS）。"),
    ("マグマと溶岩は、何がちがうのですか？",
     "場所がちがいます。USGSの説明では、地下にある、とけた岩が「マグマ」。地表に出てきた、とけた岩が「溶岩」です。溶岩は、冷えて固まったあとの岩のことも指します。"),
    ("溶岩で鉄はとけますか？",
     f"とけません。鉄がとける温度は{MT['iron']}℃（PubChem）で、いちばん熱い玄武岩質の溶岩（{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃）よりも高いからです。"
     f"金（{MT['gold']}℃）や銅（{MT['copper']}℃）は、熱い玄武岩質の溶岩の温度より低いので、とける計算になります。"),
    ("溶岩の色で、温度が分かるのですか？",
     "おおまかに分かります。USGSによると、光っている岩の色は、" + "、".join(f"{n}が約{fmt(a)}〜{fmt(b)}℃" for n, a, b in SRC["COL"]) + "です。"
     "ふき出した溶岩の表面は、空気にふれると1秒に何百℃も冷えるので、すぐに暗い色の皮ができます。"),
    ("溶岩は、太陽より熱いのですか？",
     f"いいえ。NASAによると、太陽の表面は約{fmt(SRC['SUN'])}℃です。溶岩（{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃程度）よりずっと熱いのです。身近なものでは、ろうそくの炎のいちばん熱い所（{fmt(SRC['CANDLE'])}℃）も、溶岩より熱くなります。"),
    ("溶岩の流れは、歩いてにげられますか？",
     "気象庁は、溶岩流は比較的ゆっくり流れるので、歩いて避難できる場合もある、と説明しています。"
     f"ただし、USGSによると、玄武岩質の溶岩は急な斜面で先の速さが時速{SRC['V_BAS_STEEP']}kmほど、みぞや溶岩トンネルの中では時速{SRC['V_BAS_CH']}kmをこえることもあります。"
     "火山ガスや、水とふれたときの爆発もあぶないので、近づかず、気象庁の噴火警報や、立ち入りの決まりにしたがいましょう。"),
    ("ねばりけと火山の形には、どんな関係がありますか？",
     "ねばりけが弱い溶岩は、うすく遠くまで流れて、平たい「たて状火山」をつくります。ねばりけが強い溶岩は、流れずにもり上がって「溶岩ドーム」になります。そのあいだが、円すい形の「成層火山」です。"
     "このページの②で形のちがいを見られます。岩石の種類やつくりは、「火山の形と火成岩シミュレーター」でくわしく学べます。"),
]
REL = [("kazan-kaseigan", "🌋", "火山の形と火成岩シミュレーター（マグマのねばりけ・冷え方）"), ("joutai-henka", "🧊", "状態変化（固体・液体・気体と融点・沸点）"),
       ("plate-ugoki", "🌏", "プレートの動きと地震・火山"), ("takibi-honoo", "🔥", "たき火と燃える3つの条件"),
       ("nenshou", "🕯️", "ものの燃え方と空気"), ("taiyou-made-iku", "☀️", "太陽まで行ってみる")]

QUIZ = [
    ("問1　溶岩流の、ふき出したときの温度は？（気象庁の資料）",
     f"<b>{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃程度</b>。ふっとうするお湯（約100℃）より、ずっと熱い温度です。"),
    ("問2　さらさらの玄武岩質と、ねばねばの流紋岩質。熱いのはどちら？",
     f"<b>玄武岩質</b>。玄武岩質は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃、流紋岩質は{RHY[0]}〜{fmt(RHY[1])}℃くらいです。熱いほうが、さらさらしています。"),
    ("問3　オレンジ色に光っている溶岩は、およそ何℃？",
     f"<b>約{SRC['COL'][1][1]}〜{fmt(SRC['COL'][1][2])}℃</b>（USGS）。黄色はもっと熱く、赤色はもっと冷えています。"),
    ("問4　溶岩に鉄をのせたら、とける？",
     f"<b>とけない</b>。鉄がとける温度は{MT['iron']}℃で、溶岩より高いからです。"),
    ("問5　地下にある、とけた岩を何という？",
     "<b>マグマ</b>。地表に出てくると「溶岩」とよばれます（USGS）。"),
]

ARTICLE = f"""
<h2>結論：溶岩は{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃くらい。種類でちがう</h2>
<ul>
<li><b>溶岩の温度</b>：気象庁の資料では、溶岩流は「噴出時の温度が{SRC['JMA_LO']}℃〜{SRC['JMA_HI']}℃程度」です。</li>
<li><b>種類でちがう</b>：さらさらの玄武岩質は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃、安山岩質は{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃、ねばねばの流紋岩質は{RHY[0]}〜{fmt(RHY[1])}℃くらい。熱い溶岩ほど、さらさらです。</li>
<li><b>とかせるもの</b>：金（{MT['gold']}℃）や銅（{MT['copper']}℃）は、熱い玄武岩質の溶岩ならとける温度。鉄（{MT['iron']}℃）は、どの溶岩でもとけません。</li>
<li><b>もっと熱いもの</b>：ろうそくの炎のいちばん熱い所（{fmt(SRC['CANDLE'])}℃）や、太陽の表面（約{fmt(SRC['SUN'])}℃）は、溶岩より熱いのです。</li>
</ul>

<h2>① 溶岩の種類と温度</h2>
<p>溶岩は、とけた岩です。中にふくまれる成分で、「玄武岩質」「安山岩質」「流紋岩質」などに分かれます。USGS（アメリカ地質調査所）の用語集によると、二酸化ケイ素という成分が多いほど、ねばりけが強くなります。玄武岩質は少なく、流紋岩質は多い溶岩です。</p>
{type_table()}
<p>表の温度は、資料によって少しずつちがいます。たとえば流紋岩質は、産業技術総合研究所（産総研）の地質調査総合センターの記事では「マグマは{SRC['RHY_GSJ'][1]}〜{SRC['RHY_GSJ'][0]}℃」、USGSの記事では「ケイ素の多いマグマの噴火温度は{SRC['RHY_USGS'][0]}〜{fmt(SRC['RHY_USGS'][1])}℃くらい」です。このページでは、2つを合わせて{RHY[0]}〜{fmt(RHY[1])}℃としました。産総研の同じ記事には、玄武岩質マグマは約{fmt(SRC['BAS_GSJ'])}℃でさらさらしている、とも書かれています。</p>
<p>気象庁の資料によると、日本で見られる溶岩流の多くは、ねばりけの強い安山岩質です。</p>

<h3>実際にはかった温度：ハワイのキラウエア火山</h3>
<p>USGSによると、ハワイのキラウエア火山の溶岩は、ふき出すときに約<b>{fmt(SRC['KIL'])}℃</b>です。溶岩が、冷えて固まった岩のトンネル（溶岩トンネル）の中を流れるときは約{fmt(SRC['KIL_TUBE'])}℃。トンネルは熱をにがしにくいので、海に着いたときも、まだ{fmt(SRC['KIL_SEA'])}℃あったそうです。</p>

<h2>② 色で分かる温度：黄色→オレンジ色→赤色→黒</h2>
<p>熱い物は、温度によって光の色が変わります。USGSは、光っている岩の色から、おおまかな温度が分かると説明しています。</p>
<ul>
{"".join(f"<li><b>{n}</b>：約{fmt(a)}〜{fmt(b)}℃</li>" for n, a, b in SRC["COL"])}
</ul>
<p>ふき出したばかりの溶岩の表面は、空気にふれると、1秒に何百℃という速さで冷えます（USGS）。だから、流れている溶岩の表面には、すぐに暗い色の皮ができます。中はまだ熱いので、皮がわれると、黄色やオレンジ色が見えます。上のアニメで、溶岩が黄色から赤色、そして黒へ変わっていくのは、このためです。{K['FREEZE']}℃より下の色と、固まる温度は、このページの設定です。</p>

<h2>③ 身近な温度とくらべる</h2>
<p>上の温度計にならべたものを、低い順にまとめます。どれも、出どころを確かめた数字です。</p>
{th_table()}
<p>USGSの記事は、溶岩の熱さを身近な物でたとえています。ドライヤーは高くても{SRC['HAIR']}℃、家のオーブンは{SRC['OVEN']}℃ほど。まきのピザがま（{SRC['PIZZA'][0]}〜{SRC['PIZZA'][1]}℃）でも、まだ溶岩にはとどきません。ガラスをつくる工房の温度（とかすとき約{fmt(SRC['GLASS'])}℃、形をつくるとき{SRC['GLASS_WORK'][0]}〜{fmt(SRC['GLASS_WORK'][1])}℃）が、とけた溶岩に近い、と書かれています。</p>

<h2>④ 溶岩に物をのせたら、どうなる？</h2>
<p>物がとける温度（融点）や、燃え出す温度（発火点）を、溶岩の温度とくらべます。溶岩の温度のほうが高ければ、とけたり、燃えたりします。3つの溶岩の「はじめの温度」でくらべると、下の表になります。</p>
{item_table()}
<ul>
<li><b>水</b>：USGSによると、溶岩が水に入ると、水がはげしくふっとうして、とけた溶岩のしぶきが広く飛びちることがあります。とてもあぶない現象です。</li>
<li><b>木</b>：木は約{SRC['WOOD'][0]}〜{SRC['WOOD'][1]}℃前後で燃え出します（林野庁の資料）。どの溶岩も、それより熱いので、木は燃えます。USGSも、溶岩の通り道にあるものは、たおされ、かこまれ、うめられ、または火がつく、と書いています。</li>
<li><b>金・銀・銅</b>：とける温度が、溶岩の温度のはばの中にあります。熱い玄武岩質ならとけて、流紋岩質ではとけない、ということが起こります。</li>
<li><b>鉄・石英・タングステン</b>：とける温度が、溶岩より高いので、とけません。</li>
<li><b>石</b>：石は、いろいろな成分がまざっているので、とける温度は石によってちがいます。ここでは、砂や水晶のおもな成分の「石英」だけをのせました。そもそも溶岩は、石がとけたものです。</li>
</ul>
<p>このくらべ方は、「溶岩の温度がそのまま変わらない」と考えた、かんたんなものです。本当は、物をのせると溶岩のほうも冷えます。とけるまでの時間も、計算していません。</p>

<h2>⑤ ねばりけと、流れ方・火山の形</h2>
<p>溶岩の流れ方は、ねばりけで大きく変わります。USGSの説明をまとめます。</p>
<ul>
<li><b>玄武岩質（さらさら）</b>：火口から何十kmも流れることがあります。先の速さは、急な斜面で最大時速{SRC['V_BAS_STEEP']}kmほど。ゆるい斜面では、ふつう時速{SRC['V_BAS_GENTLE']}kmより遅くなります。急な斜面のみぞや溶岩トンネルの中では、時速{SRC['V_BAS_CH']}kmをこえることもあります。うすく広がる流れが重なって、平たい<b>たて状火山</b>ができます。</li>
<li><b>安山岩質（中くらい）</b>：1時間に数kmほどしか進まず、火口から{SRC['AND_KM']}kmより先まで流れることは、めったにありません。あつい溶岩の流れと、火山灰などが積み重なって、円すい形の<b>成層火山</b>ができます。</li>
<li><b>流紋岩質・デイサイト質（ねばねば）</b>：ほとんど流れずに、火口の上にもり上がって、急ながけをもつ<b>溶岩ドーム</b>をつくります。ドームをつくる流れは厚さが{SRC['DOME_M']}mをこえ、ふつう1時間に数mより遅い動きです。</li>
</ul>
<p>上のアニメでは、溶岩だけを流して、形のちがいを見せています。本物の成層火山は、溶岩のほかに、火山灰や火砕流でできた層も重なっています。岩石の色や結晶のつくりまで知りたいときは、<a href="../kazan-kaseigan/">火山の形と火成岩シミュレーター</a>を見てください。</p>

<h2>⑥ マグマと溶岩のちがい</h2>
<p>USGSの説明では、<b>地下にある、とけた岩がマグマ</b>、<b>地表に出てきた、とけた岩が溶岩</b>です。同じものが、いる場所で名前を変えます。溶岩は、冷えて固まった岩のことも指します。</p>
<p>産総研の地質調査総合センターによると、地下で発生したマグマの温度は{fmt(SRC['MAGMA_DEEP'])}℃以上にもなると考えられています。地表に出てくるまでに、少しずつ冷えているのです。</p>

<h2>⑦ 近づくと、なぜあぶないの？</h2>
<p>溶岩は、ゆっくり流れているように見えても、近づいてはいけません。理由は、熱だけではありません。</p>
<ul>
<li><b>熱</b>：溶岩は{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃程度。気象庁の資料によると、通り道の建物・道路・畑・森などを焼き、うめてしまいます。</li>
<li><b>火山ガス</b>：気象庁によると、火山ガスは、水、二酸化硫黄、硫化水素、二酸化炭素などがおもな成分です。すいこむと、二酸化硫黄で気管支などをいためたり、硫化水素で中毒になったりするおそれがあります。USGSによると、冷えた二酸化炭素は空気より重く、低い場所に流れこんでたまります。</li>
<li><b>水とふれたときの爆発</b>：溶岩が水に入ると、水がはげしくふっとうして、とけた溶岩のしぶきが飛びちることがあります（USGS）。</li>
<li><b>地面の下のガス</b>：溶岩が草や木をうめると、メタンというガスができ、地面のすきまにたまって、熱くなると爆発することがあります（USGS）。</li>
<li><b>くずれる溶岩ドーム</b>：ねばねばの溶岩がつくるドームや、あつい溶岩の流れは、くずれて「火砕流」になることがあります（USGS）。火砕流は、気象庁によると、時速{SRC['PF_KMH']}km以上になることがあり、温度は数百℃になることもあります。走ってもにげられません。</li>
</ul>
<p>火山に行くときは、気象庁の噴火警報や噴火警戒レベル、地元の市町村が決めた立ち入りの決まりを、かならず確かめましょう。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="yo-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>溶岩を流すアニメは、山を横から切った形で計算しています。流れやすさ、流れ出すかたむき、冷える速さ、固まる温度（{K['FREEZE']}℃）は、形のちがいが分かるように、このページで決めた設定です。</li>
<li>アニメの中の速さ・時間・大きさは、本物とはちがいます。本物の速さは、USGSの数字（上の表）を見てください。</li>
<li>温度を上げると、より遠くまで流れるようにしています。これは「熱いほどさらさら」という向きだけを取り入れたもので、どのくらい変わるかは設定です。</li>
<li>火口の火花、けむり、木が燃える絵は、かざりです。けむりの量や火花の高さに、意味はありません。</li>
<li>山の絵は、見やすいように、たて方向に最大{K['VXMAX']}倍に引きのばしています。本物の山のかたむきとは、ちがいます。</li>
<li>本物の成層火山は、溶岩と火山灰などが交互に重なってできますが、アニメでは溶岩だけを流しています。</li>
<li>物をのせる実験は、とける温度・燃え出す温度と、溶岩の温度をくらべただけです。とけるまでの時間、溶岩が冷えること、うくかしずむかは、計算していません。</li>
<li>金属がとける温度は、PubChem にのっているケルビンの数字から 273.15 を引いて、℃になおしました。</li>
<li>安山岩質と流紋岩質の「はじめの温度」は、資料のはばの中から、このページで選んだものです。</li>
</ul>

<h2>まとめ：溶岩は「鉄はとかせないが、金はとかせる」熱さ</h2>
<p>溶岩の温度は、ふき出したときに{SRC['JMA_LO']}〜{fmt(SRC['JMA_HI'])}℃くらい。熱くてさらさらの玄武岩質は、うすく遠くまで流れ、冷たくてねばねばの流紋岩質は、もり上がってドームになります。色は、黄色からオレンジ色、赤色、そして黒へ。温度計でくらべると、ピザがまよりずっと熱く、ろうそくの炎や太陽よりは低い温度だと分かります。本物の溶岩には、けっして近づかないでください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "気象庁「防災メモ【溶岩流】」（気象庁ウェブサイトの火山活動解説資料にある資料） " + a("https://www.data.jma.go.jp/vois/data/report/monthly_v-act_doc/sapporo/02m11/100_02m11memo.pdf") +
    f" （溶岩流は噴出時の温度が{SRC['JMA_LO']}℃〜{SRC['JMA_HI']}℃程度。玄武岩質は粘性が低く流れやすく、安山岩質〜流紋岩質は粘性が高く流れにくい。日本で見られる溶岩流の多くは安山岩質。通り道の建物・森林などを焼き、うめる）",
    "気象庁「火山災害の種類」 " + a("https://www.jma.go.jp/jma/kishou/know/kazan/volsaigai/saigai.html") +
    f" （溶岩流は比較的ゆっくり流れるので歩行による避難が可能な場合もある。火山ガスのおもな成分と害。火砕流は時速{SRC['PF_KMH']}km以上・数百℃になることがある）",
    "U.S. Geological Survey（USGS・アメリカ地質調査所）FAQ “How hot is a Hawaiian volcano?” " + a("https://www.usgs.gov/faqs/how-hot-a-hawaiian-volcano") +
    f" （キラウエアの溶岩は噴出時に約{fmt(SRC['KIL'])}℃、溶岩トンネルの中は約{fmt(SRC['KIL_TUBE'])}℃、海に着いたとき{fmt(SRC['KIL_SEA'])}℃。色と温度：黄色 約1,000〜1,200℃、オレンジ色 約800〜1,000℃、赤色 約600〜800℃。表面は1秒に何百℃も冷える）",
    "USGS California Volcano Observatory “How hot is hot when it comes to volcanoes?”（2024年10月1日） " + a("https://www.usgs.gov/observatories/calvo/news/how-hot-hot-when-it-comes-volcanoes") +
    f" （ケイ素の多いマグマの噴火温度は{SRC['RHY_USGS'][0]}〜{fmt(SRC['RHY_USGS'][1])}℃くらい、玄武岩〜玄武岩質安山岩は{fmt(SRC['BAS'][0])}〜{fmt(SRC['BAS'][1])}℃にもなる。ドライヤー{SRC['HAIR']}℃、オーブン{SRC['OVEN']}℃、まきのピザがま{SRC['PIZZA'][0]}〜{SRC['PIZZA'][1]}℃、ガラスをとかす約{fmt(SRC['GLASS'])}℃）",
    "USGS Volcano Hazards Program Glossary “Andesite” " + a("https://volcanoes.usgs.gov/vsc/glossary/andesite.html") + f" （安山岩は{SRC['AND'][0]}〜{fmt(SRC['AND'][1])}℃でふき出す）／用語集 " + a("https://www.usgs.gov/glossary/volcano-hazards-program-glossary") +
    " （Lava・Magma・Silica・Shield volcano・Stratovolcano・Dome・Dacite・Rhyolite の説明。火砕流はふつう800℃より高い）",
    "USGS Volcano Hazards Program “Lava flows destroy everything in their path” " + a("https://www.usgs.gov/programs/VHP/lava-flows-destroy-everything-their-path") +
    f" （玄武岩の溶岩流の先は急な斜面で最大時速{SRC['V_BAS_STEEP']}km、ゆるい斜面ではふつう時速{SRC['V_BAS_GENTLE']}km未満、みぞや溶岩トンネルでは時速{SRC['V_BAS_CH']}km超。安山岩の流れは1時間に数kmで、{SRC['AND_KM']}kmより先へはめったに流れない。溶岩ドームをつくる流れは厚さ{SRC['DOME_M']}m超で、1時間に数m未満。水に入ると激しくふっとうする。メタンの爆発）",
    "USGS FAQ “What is the difference between magma and lava?” " + a("https://www.usgs.gov/faqs/what-difference-between-magma-and-lava") + " （地下にあるのがマグマ、地表に出たものが溶岩）",
    "USGS Volcano Hazards Program “Volcanic gases can be harmful to health, vegetation and infrastructure” " + a("https://www.usgs.gov/programs/VHP/volcanic-gases-can-be-harmful-health-vegetation-and-infrastructure") + " （冷えた二酸化炭素は空気より重く、低い場所に流れこむ）",
    "産業技術総合研究所 地質調査総合センター「岩石や地層のでき方」（地質を学ぶ、地球を知る） " + a("https://www.gsj.jp/geology/fault-fold/formation/R-formationJ.html") + f" （地下で発生したマグマの温度は{fmt(SRC['MAGMA_DEEP'])}℃以上にもなると考えられている。玄武岩は高温のマグマ、流紋岩はそれより低温のマグマからできる）",
    "産業技術総合研究所 地質調査総合センター「GSJ 地質ニュース」Vol.14 No.1（2025年1月）3〜9ページ（山崎 徹 著の記事） " + a("https://www.gsj.jp/data/gcn/gsj_cn_vol14.no1_p3-9.pdf") +
    f" （玄武岩質マグマは約{fmt(SRC['BAS_GSJ'])}℃程度でさらさら、流紋岩質マグマは{SRC['RHY_GSJ'][1]}〜{SRC['RHY_GSJ'][0]}℃で粘度が高い）",
    "National Institutes of Health（アメリカ国立衛生研究所）PubChem “Periodic Table of Elements” " + a("https://pubchem.ncbi.nlm.nih.gov/ptable/melting-point/") +
    " （融点：すず 505.08K、なまり 600.61K、アルミニウム 933.437K、銀 1234.93K、金 1337.33K、銅 1357.77K、鉄 1811K、タングステン 3695K）／Water " + a("https://pubchem.ncbi.nlm.nih.gov/compound/962") +
    f" （沸点 {SRC['BOIL']}℃）／Silicon Dioxide " + a("https://pubchem.ncbi.nlm.nih.gov/compound/24261") + f" （融点 {fmt(SRC['QUARTZ'][0])}℃〜{fmt(SRC['QUARTZ'][1])}℃の数字がのっている）",
    "A. Hamins, M. Bundy（National Institute of Standards and Technology・アメリカ国立標準技術研究所）, S. E. Dillon “Characterization of Candle Flames” " + a("https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=101159") +
    f" （ろうそくの性質の表：炎の最高温度 {fmt(SRC['CANDLE'])}℃。ほかの文献からの引用として、のっている数字）",
    "林野庁 木材産業課「木材産業における労働安全・火災について」 " + a("https://www.rinya.maff.go.jp/j/mokusan/ryutsu/attach/pdf/kyougikai-334.pdf") + f" （参考：木材の発火点は約{SRC['WOOD'][0]}℃〜{SRC['WOOD'][1]}℃前後）",
    "NASA “Sun: Facts” " + a("https://science.nasa.gov/sun/facts/") + f" （太陽の表面＝光球は約{fmt(SRC['SUN'])}℃）",
    "消費者庁「冬季に多発する高齢者の入浴中の事故に御注意ください！」 " + a("https://www.caa.go.jp/policies/policy/consumer_safety/caution/caution_042") + f" （湯温は{SRC['BATH']}度以下、湯につかる時間は10分までをめやすに）",
    f"溶岩を流す計算（流れやすさ・流れ出すかたむき・冷える速さ・固まる温度{K['FREEZE']}℃・1回にふき出す長さ・はじめの山の形）、安山岩質と流紋岩質の「はじめの温度」、{K['FREEZE']}℃より下の色、火花・けむり・木の絵、温度計の目もりの上のはしは、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.yo-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.yo-h:first-child{margin-top:0}
.yo-req{border:1.5px solid #fdba74;background:#fff7ed;border-radius:14px;padding:12px 14px;margin:14px 0 0}
.yo-req b{display:block;font-size:12.5px;color:#9a3412;letter-spacing:.04em}
.yo-req blockquote{margin:6px 0 0;padding:0 0 0 12px;border-left:4px solid #fb923c;font-size:17px;font-weight:800;color:#431407;line-height:1.5;overflow-wrap:anywhere}
.yo-note{font-size:13.5px;color:var(--ink);background:#fff7ed;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.yo-ans{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0 0 6px}
.yo-ans div{border-radius:12px;padding:10px 10px;min-width:0;text-align:center;border:1.5px solid #fdba74;background:linear-gradient(180deg,#fff7ed,#ffedd5);overflow-wrap:anywhere}
.yo-ans small{display:block;font-size:12px;font-weight:800;color:#9a3412;line-height:1.4}
.yo-ans b{display:block;font-size:17px;color:#7c2d12;font-variant-numeric:tabular-nums;line-height:1.35}
.yo-ans i{display:block;font-style:normal;font-size:11.5px;color:var(--ink-2);line-height:1.4}
.yo-cv{position:relative;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#14100f}
#yoTh{display:block;width:100%;height:540px;background:#fffdf9;touch-action:pan-y}
#yoFlow{display:block;width:100%;aspect-ratio:16/9;touch-action:pan-y;cursor:crosshair}
#yoDrop{display:block;width:100%;aspect-ratio:16/8}
.yo-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7;overflow-wrap:anywhere}
.yo-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.yo-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.yo-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.yo-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.yo-chips button.on{background:#ffedd5;border-color:#ea580c;color:#7c2d12}
.yo-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.yo-sl{margin-top:10px}
.yo-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.yo-sl label b{font-size:14px;color:#9a3412;font-variant-numeric:tabular-nums;text-align:right}
.yo-sl input[type=range]{width:100%;height:32px;accent-color:#ea580c}
.yo-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin-top:10px}
.yo-stats div{border:1px solid var(--line);border-radius:10px;padding:7px 8px;min-width:0;background:#fff}
.yo-stats small{display:block;font-size:11.5px;font-weight:700;color:var(--ink-2);line-height:1.35}
.yo-stats b{display:block;font-size:14.5px;font-variant-numeric:tabular-nums;line-height:1.4;overflow-wrap:anywhere}
.yo-bar{height:16px;border-radius:8px;margin:10px 0 2px;background:linear-gradient(90deg,#1c1817 0%,#5c1410 25%,#ba1e18 37.5%,#ec4616 50%,#ff7a1a 62.5%,#ffac2c 75%,#ffd648 87.5%,#fff4aa 100%)}
.yo-bart{display:flex;justify-content:space-between;font-size:11px;font-weight:700;color:var(--ink-2);font-variant-numeric:tabular-nums}
.yo-res{border:2px solid #fdba74;border-radius:14px;padding:12px 14px;margin-top:10px;background:#fffaf3}
.yo-res .v{font-size:20px;font-weight:900;color:#7c2d12;line-height:1.4;overflow-wrap:anywhere}
.yo-res .v.no{color:#1d4ed8}
.yo-res p{margin:4px 0 0;font-size:13.5px;line-height:1.7;overflow-wrap:anywhere}
.yo-two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:0 0 4px}
.yo-two div{border-radius:12px;padding:10px 12px;min-width:0;font-size:13px;line-height:1.65;overflow-wrap:anywhere}
.yo-two .a{background:#fef2f2;border:1.5px solid #fca5a5}.yo-two .b{background:#fff7ed;border:1.5px solid #fdba74}
.yo-two b{display:block;font-size:14px}
.yo-warn{margin:8px 0 0;padding:0 0 0 1.2em;font-size:13.5px;line-height:1.75}
.yo-warn li{overflow-wrap:anywhere}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:560px}
.article h3{font-size:15px;margin:18px 0 6px}
.yo-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.yo-quiz summary{cursor:pointer;font-weight:700}
.yo-quiz p{margin:8px 0 2px}
@media (max-width:640px){#yoFlow{aspect-ratio:1/1}#yoDrop{aspect-ratio:4/3}#yoTh{height:560px}.yo-ctrl .btn{padding:11px 13px}.yo-chips button{padding:8px 11px}
.yo-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.yo-two{grid-template-columns:1fr}.yo-ans{gap:5px}.yo-ans div{padding:8px 4px}.yo-ans b{font-size:14px}.yo-ans small{font-size:11px}.yo-ans i{font-size:10.5px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="yo-h">答え：溶岩は 800〜1,200℃くらい</h2>
    <div class="yo-ans">__ANS__</div>
    <p class="yo-hint">気象庁の資料では、溶岩流は「噴出時の温度が800℃〜1200℃程度」。種類ごとの数字は、USGS（アメリカ地質調査所）と産総研 地質調査総合センターの資料のものです。</p>

    <h2 class="yo-h">① 温度くらべ：大きな温度計</h2>
    <div class="yo-cv" style="background:#fffdf9"><canvas id="yoTh" role="img" aria-label="大きな温度計。おふろのお湯、ふっとうするお湯、ピザがま、溶岩、金や鉄がとける温度、ろうそくの炎、太陽の表面を、温度の順にならべています"></canvas></div>
    <div class="yo-chips" id="yoThMode" role="group" aria-label="温度計のはんい"><span class="yo-lab">目もり</span>
      <button type="button" data-m="near">0〜1,600℃（溶岩のあたり）</button><button type="button" data-m="far">0〜6,000℃（太陽まで）</button>
    </div>
    <div class="yo-ctrl">
      <button class="btn btn-ghost" id="yoThPrev" type="button">▼ 低いほうへ</button>
      <button class="btn btn-ghost" id="yoThNext" type="button">▲ 高いほうへ</button>
    </div>
    <p class="yo-note" id="yoThNote" aria-live="polite"></p>
    <p class="yo-hint">名前をタップすると、温度計の赤い線がその温度まで動きます。オレンジ色のおびが、溶岩の温度です。</p>

    <h2 class="yo-h">② 溶岩を流してみる</h2>
    <div class="yo-cv"><canvas id="yoFlow" role="img" aria-label="山を横から見た絵。火口から溶岩がふき出して、斜面を流れます。溶岩は冷えると、黄色からオレンジ色、赤色、黒へと色が変わって固まります"></canvas></div>
    <div class="yo-bar" aria-hidden="true"></div>
    <div class="yo-bart" aria-hidden="true"><span>黒（固まる）</span><span>600℃ 赤</span><span>800℃ オレンジ</span><span>1,000℃ 黄</span><span>1,250℃</span></div>
    <p class="yo-hint">絵をなぞる（タップする）と、その場所の温度が出ます。色と温度の関係（600℃より上）は、USGSの説明に合わせています。</p>
    <div class="yo-ctrl">
      <button class="btn btn-primary" id="yoPlay" type="button">▶ ふき出させる</button>
      <button class="btn btn-ghost" id="yoReset" type="button">↩ 山をもとにもどす</button>
    </div>
    <div class="yo-chips" id="yoType" role="group" aria-label="溶岩の種類"><span class="yo-lab">溶岩の種類</span>
      <button type="button" data-t="basalt">玄武岩質（さらさら）</button><button type="button" data-t="andesite">安山岩質（中くらい）</button><button type="button" data-t="rhyolite">流紋岩質（ねばねば）</button>
    </div>
    <div class="yo-sl"><label for="yoTemp"><span>🌡️ ふき出す温度</span><b id="yoTempT"></b></label><input type="range" id="yoTemp" min="1100" max="1250" step="10" value="1170" aria-label="ふき出す溶岩の温度"></div>
    <div class="yo-chips" id="yoSlope" role="group" aria-label="山のかたむき"><span class="yo-lab">はじめの山</span>
      <button type="button" data-s="gentle">ゆるい</button><button type="button" data-s="steep">急</button>
    </div>
    <div class="yo-stats" id="yoStats" aria-live="off"></div>
    <p class="yo-note" id="yoNote" aria-live="polite"></p>
    <p class="yo-hint">※ 流れ方の計算（流れやすさ・冷える速さ・固まる温度など）は、このページで決めた<b>設定（めやす）</b>です。アニメの速さや大きさは、本物とはちがいます。「▶ ふき出させる」を何度もおすと、溶岩が上に重なって、山が育ちます。</p>

    <h2 class="yo-h">③ 物をのせたら、どうなる？</h2>
    <div class="yo-cv"><canvas id="yoDrop" role="img" aria-label="溶岩の上に物をのせた絵。とける温度や燃え出す温度が溶岩より低い物は、とけたり燃えたりします"></canvas></div>
    <div class="yo-chips" id="yoItems" role="group" aria-label="のせる物"><span class="yo-lab">のせる物</span>__ITEMS__</div>
    <div class="yo-sl"><label for="yoT3"><span>🌋 溶岩の温度</span><b id="yoT3T"></b></label><input type="range" id="yoT3" min="__T3MIN__" max="__T3MAX__" step="10" value="1170" aria-label="物をのせる溶岩の温度"></div>
    <div class="yo-res" id="yoRes" aria-live="polite"></div>
    <p class="yo-hint">※ とける温度・燃え出す温度と、溶岩の温度をくらべただけの、かんたんな判定です（設定）。本当は、溶岩も冷えていきます。とけるまでの時間や、うくかしずむかは、計算していません。</p>

    <h2 class="yo-h">④ マグマと溶岩のちがい・近づくとあぶない理由</h2>
    <div class="yo-two">
      <div class="a"><b>🔻 マグマ</b>地下にある、とけた岩。産総研によると、地下で発生したマグマは1,500℃以上にもなると考えられています。</div>
      <div class="b"><b>🌋 溶岩</b>地表に出てきた、とけた岩（USGS）。冷えて固まった岩も、溶岩とよびます。</div>
    </div>
    <ul class="yo-warn">
      <li><b>熱</b>：800〜1,200℃程度。通り道の建物や森を焼き、うめてしまいます（気象庁）。</li>
      <li><b>火山ガス</b>：二酸化硫黄や硫化水素などをすいこむと、気管支をいためたり、中毒になったりするおそれがあります（気象庁）。</li>
      <li><b>水とふれたときの爆発</b>：溶岩が水に入ると、水がはげしくふっとうして、とけたしぶきが飛びちることがあります（USGS）。</li>
    </ul>
    <p class="yo-hint">本物の溶岩には、近づかないでください。火山に行くときは、気象庁の噴火警報や、立ち入りの決まりを確かめましょう。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  'use strict';
  const D = __DATA__, K = D.K, TY = {}; D.TYPES.forEach(t => { TY[t.id] = t; });
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const nf = (v, d) => (+v).toLocaleString('ja-JP', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const hash = n => { let x = (n * 2654435761) >>> 0; x ^= x >>> 15; x = Math.imul(x, 2246822519) >>> 0; x ^= x >>> 13; return (x >>> 0) / 4294967296; };
  function fit(c) { const w = c.clientWidth || 640, h = c.clientHeight || 360, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, h, g]; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

  // ---------- 色と温度（600℃より上は USGS の説明：黄 1000〜1200・オレンジ 800〜1000・赤 600〜800。下は設定） ----------
  const CS = [[450, [28, 24, 23]], [600, [92, 20, 16]], [700, [186, 30, 24]], [800, [236, 70, 22]], [900, [255, 122, 26]], [1000, [255, 172, 44]], [1100, [255, 214, 72]], [1250, [255, 244, 170]]];
  function rgbT(T) { if (T <= CS[0][0]) return CS[0][1]; for (let i = 1; i < CS.length; i++) if (T <= CS[i][0]) { const a = CS[i - 1], b = CS[i], u = (T - a[0]) / (b[0] - a[0]); return a[1].map((v, k) => Math.round(v + (b[1][k] - v) * u)); } return CS[CS.length - 1][1]; }
  const colT = T => { const c = rgbT(T); return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')'; };
  const colName = T => T >= 1000 ? '黄色' : T >= 800 ? 'オレンジ色' : T >= 600 ? '赤色' : '暗い色';

  // =====================================================================
  // ① 温度計
  // =====================================================================
  const TH = D.TH.slice().sort((a, b) => (a.lo + a.hi) - (b.lo + b.hi));
  const th = { mode: 'near', sel: 'basalt', level: 0, target: 0, boxes: [], raf: 0, t: 0 };
  const thItem = id => TH.find(x => x.id === id);
  const thMax = () => th.mode === 'near' ? K.TH_NEAR : K.TH_FAR;
  const cvT = $('yoTh');
  function drawTh() {
    const [w, h, g] = fit(cvT), max = thMax(), padT = 34, padB = 30, tx = 50, tw = 20, y = v => h - padB - clamp(v / max, 0, 1) * (h - padT - padB);
    g.clearRect(0, 0, w, h); g.fillStyle = '#fffdf9'; g.fillRect(0, 0, w, h);
    // 目もり
    const stepT = th.mode === 'near' ? 200 : 1000;
    g.font = '700 11px ' + FONT; g.textAlign = 'right'; g.textBaseline = 'middle';
    for (let v = 0; v <= max; v += stepT) { g.strokeStyle = '#e7e1d8'; g.lineWidth = 1; g.beginPath(); g.moveTo(tx - 4, y(v)); g.lineTo(w - 6, y(v)); g.stroke(); g.fillStyle = '#6b7280'; g.fillText(nf(v), tx - 8, y(v)); }
    g.textAlign = 'left'; g.fillStyle = '#6b7280'; g.fillText('℃', 6, padT - 20);
    // 管
    g.fillStyle = '#f1ede6'; rr(g, tx, padT - 8, tw, h - padT - padB + 16, tw / 2); g.fill(); g.strokeStyle = '#c9c1b4'; g.lineWidth = 1.5; g.stroke();
    const ly = y(th.level), gr = g.createLinearGradient(0, y(0), 0, y(max));
    gr.addColorStop(0, '#60a5fa'); gr.addColorStop(clamp(300 / max, 0, 1), '#f59e0b'); gr.addColorStop(clamp(800 / max, 0, 1), '#ef4444'); gr.addColorStop(clamp(1250 / max, 0, 1), '#fb923c'); gr.addColorStop(1, '#fde047');
    g.save(); rr(g, tx + 3, padT - 5, tw - 6, h - padT - padB + 10, (tw - 6) / 2); g.clip(); g.fillStyle = gr; g.fillRect(tx, ly, tw, h); g.restore();
    g.fillStyle = '#3b82f6'; g.beginPath(); g.arc(tx + tw / 2, h - padB + 10, 13, 0, TAU); g.fill(); g.strokeStyle = '#c9c1b4'; g.stroke();
    // 溶岩のおび
    const pul = RM ? 0.5 : 0.5 + 0.5 * Math.sin(th.t * 3);
    for (const it of TH) if (it.kind === 'lava') { const y1 = y(it.hi), y2 = y(it.lo), on = it.id === th.sel; g.fillStyle = 'rgba(251,146,60,' + (on ? 0.3 + 0.14 * pul : 0.13) + ')'; g.fillRect(tx + tw + 2, y1, w - tx - tw - 8, Math.max(2, y2 - y1)); }
    // ラベルのならべ方
    const bx = tx + tw + 12, lx = bx + 26, gap = 22, items = TH.slice().reverse().map(it => ({ it, vy: y((it.lo + it.hi) / 2), over: it.lo > max }));
    let prev = padT - 12; for (const o of items) { o.ly = Math.max(o.vy, prev + gap); prev = o.ly; }
    let nxt = h - 6; for (let i = items.length - 1; i >= 0; i--) { items[i].ly = Math.min(items[i].ly, nxt - gap); nxt = items[i].ly; }
    th.boxes = [];
    for (const o of items) {
      const it = o.it, on = it.id === th.sel, lava = it.kind === 'lava', col = lava ? '#c2410c' : it.kind === 'metal' ? '#475569' : '#0f766e';
      // はば or 点
      if (!o.over) { if (it.hi > it.lo) { g.fillStyle = col; rr(g, bx - 4, y(it.hi), 6, Math.max(3, y(it.lo) - y(it.hi)), 3); g.fill(); } else { g.fillStyle = col; g.beginPath(); g.arc(bx - 1, o.vy, 3.5, 0, TAU); g.fill(); } }
      g.strokeStyle = on ? col : 'rgba(100,116,139,.45)'; g.lineWidth = on ? 1.8 : 1; g.beginPath(); g.moveTo(bx + 4, o.over ? padT - 6 : o.vy); g.lineTo(lx - 4, o.ly); g.stroke();
      const txt = (o.over ? '↑ ' : '') + it.e + ' ' + it.n + '　' + it.t; g.font = (on ? '900 ' : '700 ') + '12.5px ' + FONT;
      const mw = w - lx - 8, tw2 = Math.min(mw, g.measureText(txt).width);
      if (on) { g.fillStyle = lava ? '#ffedd5' : '#eef2f7'; rr(g, lx - 5, o.ly - 10, tw2 + 10, 20, 8); g.fill(); g.strokeStyle = col; g.lineWidth = 1.5; g.stroke(); }
      g.fillStyle = on ? '#1f2937' : lava ? '#9a3412' : '#374151'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(txt, lx, o.ly + 0.5, mw);
      th.boxes.push({ id: it.id, x: lx - 8, y: o.ly - gap / 2, w: mw + 16, h: gap });
    }
    // えらんだ温度の線
    const s = thItem(th.sel), sv = (s.lo + s.hi) / 2;
    if (s.lo <= max) { g.strokeStyle = '#dc2626'; g.lineWidth = 2; g.beginPath(); g.moveTo(tx - 3, ly); g.lineTo(tx + tw + 3, ly); g.stroke(); }
    g.font = '900 13px ' + FONT; g.fillStyle = '#7c2d12'; g.textAlign = 'right'; g.textBaseline = 'top'; g.fillText(th.mode === 'near' ? '目もり 0〜' + nf(K.TH_NEAR) + '℃' : '目もり 0〜' + nf(K.TH_FAR) + '℃', w - 8, 8);
    return sv;
  }
  function thLoop(ts) { th.raf = 0; const dt = th.last ? Math.min(0.05, (ts - th.last) / 1000) : 1 / 60; th.last = ts; th.t += dt;
    const d = th.target - th.level; th.level = Math.abs(d) < 1 ? th.target : th.level + d * Math.min(1, dt * 6); drawTh();
    if (th.level !== th.target || (!RM && th.t < th.until)) th.raf = requestAnimationFrame(thLoop); else th.last = 0; }
  function thSelect(id, quiet) {
    const it = thItem(id); if (!it) return; th.sel = id; th.target = Math.min((it.lo + it.hi) / 2, thMax()); if (RM) th.level = th.target; th.until = th.t + 2.2;
    $('yoThNote').textContent = it.e + ' ' + it.n + '：' + it.t + '。' + it.d + '（出どころ：' + it.s + '）' + (it.lo > thMax() ? ' 目もりを「太陽まで」にすると、場所が分かります。' : '');
    for (const b of $('yoThMode').querySelectorAll('button')) b.classList.toggle('on', b.dataset.m === th.mode);
    if (!th.raf) th.raf = requestAnimationFrame(thLoop);
  }
  function thMode(m) { th.mode = m === 'far' ? 'far' : 'near'; thSelect(th.sel); }
  cvT.addEventListener('click', e => { const r = cvT.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; for (const b of th.boxes) if (x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) { thSelect(b.id); return; } });
  $('yoThMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) thMode(b.dataset.m); });
  const thStep = d => { const i = TH.findIndex(x => x.id === th.sel); thSelect(TH[clamp(i + d, 0, TH.length - 1)].id); };
  $('yoThPrev').addEventListener('click', () => thStep(-1)); $('yoThNext').addEventListener('click', () => thStep(1));

  // =====================================================================
  // ② 溶岩を流す（山を横から切った形。計算のしかたは設定）
  // =====================================================================
  const N = K.N, dx = 1 / N, C = N >> 1;
  const b0 = new Float32Array(N), b = new Float32Array(N), hh = new Float32Array(N), TT = new Float32Array(N), heat = new Float32Array(N), fl = new Float32Array(N);
  const st = { type: 'basalt', temp: TY.basalt.t0, slope: K.SLOPE0, t: 0, te: 0, erupting: false, run: false, done: false, count: 0, anim: 0, probe: null };
  let trees = [], strata = [], sparks = [], puffs = [];
  function terrain() {
    const Hb = K.SLOPES[st.slope];
    for (let i = 0; i < N; i++) { const x = (i + 0.5) / N, d = Math.abs(x - 0.5) / 0.5; b0[i] = Hb * Math.max(0, 1 - d) + 0.004 * Math.sin(x * 37) * (1 - d) + 0.0025 * Math.sin(x * 91 + 1); if (b0[i] < 0) b0[i] = 0; b[i] = b0[i]; hh[i] = 0; TT[i] = 0; heat[i] = 0; }
    trees = [0.06, 0.12, 0.19, 0.26, 0.33, 0.39, 0.61, 0.67, 0.74, 0.81, 0.88, 0.94].map((x, k) => ({ x, i: Math.floor(x * N), s: 0.75 + hash(k + 3) * 0.5, state: 0, t: 0 }));
    strata = []; sparks = []; puffs = [];
    st.t = 0; st.te = 0; st.erupting = false; st.run = false; st.done = false; st.count = 0;
  }
  const fT = (T, ty) => Math.sqrt(clamp((T - K.FREEZE) / (ty.hi - K.FREEZE), 0, 1));
  function step(dt) {
    const ty = TY[st.type], Y = K.YIELD[st.type] * dx, M = K.MOB[st.type], hmin = K.HMIN[st.type];
    if (st.erupting) {
      const add = K.Q * dt / (3 * dx);
      for (let i = C - 1; i <= C + 1; i++) { const nh = hh[i] + add; TT[i] = (TT[i] * hh[i] + st.temp * add) / nh; hh[i] = nh; }
      st.te += dt; if (st.te >= K.ERUPT) st.erupting = false;
    }
    for (let i = 0; i < N - 1; i++) {
      const d = (b[i] + hh[i]) - (b[i + 1] + hh[i + 1]), up = d > 0 ? i : i + 1, ad = Math.abs(d) - Y; fl[i] = 0;
      if (ad > 0 && hh[up] > hmin) { const a = Math.min((hh[up] - hmin * 0.5) * 0.5, ad * 0.5) * Math.min(1, M * fT(TT[up], ty) * dt * K.G); fl[i] = d > 0 ? a : -a; }
    }
    for (let i = 0; i < N - 1; i++) {
      const a = Math.abs(fl[i]); if (a <= 0) continue; const up = fl[i] > 0 ? i : i + 1, dn = fl[i] > 0 ? i + 1 : i, m = Math.min(a, hh[up]);
      TT[dn] = (TT[dn] * hh[dn] + TT[up] * m) / (hh[dn] + m); hh[dn] += m; hh[up] -= m;
    }
    hh[0] = 0; hh[N - 1] = 0;
    let liquid = 0;
    for (let i = 0; i < N; i++) {
      if (hh[i] > 1e-7) {
        TT[i] -= K.COOL * dt * (K.CBASE + K.HREF / (hh[i] + K.HREF));
        if (TT[i] <= K.FREEZE) { b[i] += hh[i]; hh[i] = 0; heat[i] = 1; } else liquid += hh[i];
      } else { hh[i] = 0; if (heat[i] > 0) heat[i] = Math.max(0, heat[i] - dt / K.GLOW); }
    }
    for (const tr of trees) { if (tr.state === 0 && (hh[tr.i] > 0.0015 || b[tr.i] - b0[tr.i] > 0.0015)) { tr.state = 1; tr.t = 0; } else if (tr.state === 1) { tr.t += dt; if (tr.t > 2.4) tr.state = 2; } }
    st.t += dt;
    if (!st.erupting && liquid < 1e-6) { st.run = false; st.done = true; strata.push(Float32Array.from(b)); if (strata.length > 10) strata.shift(); }
  }
  function measure() {
    let lo = -1, hi = -1, tmax = 0, liquid = 0, top = 0;
    for (let i = 0; i < N; i++) { if (hh[i] > 1e-4 || b[i] - b0[i] > 1e-4) { if (lo < 0) lo = i; hi = i; } if (hh[i] > 1e-4) { liquid += hh[i] * dx; if (TT[i] > tmax) tmax = TT[i]; } }
    for (let i = C - 2; i <= C + 2; i++) top = Math.max(top, b[i] + hh[i] - b0[i]);
    const width = lo < 0 ? 0 : (hi - lo + 1) / N;
    return { width, widthPct: +(width * 100).toFixed(1), top, topPct: +(top * 100).toFixed(1), flat: top > 1e-4 ? +(width / top).toFixed(1) : 0, tmax: Math.round(tmax), liquid, edge: lo >= 0 && (lo <= 1 || hi >= N - 2) };
  }

  // ---------- 絵 ----------
  const cvF = $('yoFlow'); let geo = { s: 1, w: 1, h: 1, y0: 1 };
  function drawFlow() {
    const [w, h, g] = fit(cvF), s = Math.min(w, h * 0.84 / 0.5), y0 = h * 0.9; let mxh = 0.1; for (let i = 0; i < N; i++) if (b[i] + hh[i] > mxh) mxh = b[i] + hh[i];
    const VX = Math.min(K.VXMAX, (y0 - 34) / (mxh * s * 1.25)), X = x => w / 2 + (x - 0.5) * s, Y = v => y0 - v * s * VX; geo = { s, w, h, y0 };
    const ty = TY[st.type], a = st.anim;
    // 空（夕ぐれ）
    const sky = g.createLinearGradient(0, 0, 0, y0); sky.addColorStop(0, '#141a33'); sky.addColorStop(0.55, '#3d2a4d'); sky.addColorStop(0.85, '#8a4a4a'); sky.addColorStop(1, '#e08a4e'); g.fillStyle = sky; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 46; k++) { const sx = hash(k * 3 + 1) * w, sy = hash(k * 3 + 2) * y0 * 0.6, tw = RM ? 0.6 : 0.45 + 0.4 * Math.sin(a * 1.7 + k); g.fillStyle = 'rgba(255,255,255,' + (tw * (1 - sy / (y0 * 0.7))).toFixed(2) + ')'; g.fillRect(sx, sy, 1.4, 1.4); }
    // 遠くの山
    g.fillStyle = 'rgba(40,30,52,.75)'; g.beginPath(); g.moveTo(0, y0); for (let x = 0; x <= w; x += 12) g.lineTo(x, y0 - 14 - 16 * Math.sin(x * 0.011 + 1.3) - 9 * Math.sin(x * 0.031)); g.lineTo(w, y0); g.closePath(); g.fill();
    // 火口の明かり
    const vx = X(0.5), vy = Y(b[C] + hh[C]);
    if (st.erupting || hh[C] > 0.002) { const R = Math.min(w, h) * (0.3 + 0.03 * Math.sin(a * 9)), c = rgbT(Math.max(700, TT[C] || st.temp)), gl = g.createRadialGradient(vx, vy, 0, vx, vy, R); gl.addColorStop(0, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',.5)'); gl.addColorStop(1, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',0)'); g.fillStyle = gl; g.fillRect(vx - R, vy - R, R * 2, R * 2); }
    // けむり（絵）
    for (const p of puffs) { const u = p.life / p.max; g.fillStyle = 'rgba(' + p.c + ',' + (0.3 * (1 - u)).toFixed(2) + ')'; g.beginPath(); g.arc(X(p.x), Y(p.y), p.r * s * (0.5 + u), 0, TAU); g.fill(); }
    // 地面
    g.fillStyle = '#2b2622'; g.fillRect(0, y0, w, h - y0);
    // もとの山
    const mg = g.createLinearGradient(0, Y(0.25), 0, y0); mg.addColorStop(0, '#7b6a5c'); mg.addColorStop(1, '#4a4038'); g.fillStyle = mg;
    g.beginPath(); g.moveTo(0, y0); g.lineTo(X(0), Y(b0[0])); for (let i = 0; i < N; i++) g.lineTo(X((i + 0.5) / N), Y(b0[i])); g.lineTo(X(1), Y(b0[N - 1])); g.lineTo(w, y0); g.closePath(); g.fill();
    // 木（絵）
    for (const tr of trees) {
      const bx = X(tr.x), by = Y(b0[tr.i]), th2 = clamp(s * 0.034, 9, 22) * tr.s; if (b[tr.i] - b0[tr.i] > th2 / (s * VX) * 0.9) continue;
      if (tr.state === 2) { g.strokeStyle = '#17120f'; g.lineWidth = 2; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx, by - th2 * 0.5); g.stroke(); continue; }
      g.fillStyle = '#3b2a1c'; g.fillRect(bx - 1, by - th2 * 0.3, 2, th2 * 0.3);
      g.fillStyle = tr.state === 1 ? '#3a2a16' : '#2f6b3d'; g.beginPath(); g.moveTo(bx, by - th2); g.lineTo(bx - th2 * 0.32, by - th2 * 0.25); g.lineTo(bx + th2 * 0.32, by - th2 * 0.25); g.closePath(); g.fill();
      if (tr.state === 1) for (let q = 0; q < 3; q++) { const fh = th2 * (0.5 + 0.35 * Math.sin(a * 13 + q * 2 + tr.x * 40)); g.fillStyle = q === 1 ? 'rgba(255,220,90,.9)' : 'rgba(255,120,30,.85)'; g.beginPath(); g.moveTo(bx + (q - 1) * th2 * 0.2 - th2 * 0.12, by - th2 * 0.45); g.quadraticCurveTo(bx + (q - 1) * th2 * 0.2, by - th2 * 0.5 - fh, bx + (q - 1) * th2 * 0.2 + th2 * 0.12, by - th2 * 0.45); g.closePath(); g.fill(); }
    }
    // 固まった新しい岩
    g.fillStyle = '#1d1a19'; g.beginPath(); g.moveTo(X(0.5 / N), Y(b0[0])); for (let i = 0; i < N; i++) g.lineTo(X((i + 0.5) / N), Y(b[i])); for (let i = N - 1; i >= 0; i--) g.lineTo(X((i + 0.5) / N), Y(b0[i])); g.closePath(); g.fill();
    g.lineWidth = 1; for (let k = 0; k < strata.length; k++) { const L = strata[k]; g.strokeStyle = 'rgba(120,104,96,' + (0.22 + 0.04 * k) + ')'; g.beginPath(); let pen = false; for (let i = 0; i < N; i++) { if (L[i] - b0[i] > 0.0012) { const px = X((i + 0.5) / N), py = Y(L[i]); if (pen) g.lineTo(px, py); else { g.moveTo(px, py); pen = true; } } else pen = false; } g.stroke(); }
    const cw = s / N + 0.7;
    for (let i = 0; i < N; i++) if (heat[i] > 0.01 && hh[i] <= 0) { g.fillStyle = 'rgba(170,36,22,' + (0.75 * heat[i]).toFixed(2) + ')'; g.fillRect(X(i / N), Y(b[i]), cw, Math.min(4, (b[i] - b0[i]) * s * VX)); }
    // 溶岩
    for (let i = 0; i < N; i++) if (hh[i] > 1e-5) { const px = X(i / N), top = Y(b[i] + hh[i]), ph = Math.max(2.4, hh[i] * s * VX); g.fillStyle = colT(TT[i]); g.fillRect(px, top, cw, ph); const cr = Math.min(2.2, ph * 0.38), fk = RM ? 0 : 40 * Math.sin(a * 5 + i * 0.9); g.fillStyle = colT(TT[i] - K.CRUST + fk); g.fillRect(px, top, cw, cr); }
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 2; i < N; i += 5) if (hh[i] > 2e-4 && TT[i] > 650) { const px = X((i + 0.5) / N), py = Y(b[i] + hh[i] * 0.5), R = 12 + hh[i] * s * VX * 1.6, c = rgbT(TT[i]), al = clamp((TT[i] - 600) / 650, 0, 1) * 0.3, gl = g.createRadialGradient(px, py, 0, px, py, R); gl.addColorStop(0, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + al.toFixed(2) + ')'); gl.addColorStop(1, 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',0)'); g.fillStyle = gl; g.fillRect(px - R, py - R, R * 2, R * 2); }
    // 火花（絵）
    for (const p of sparks) { const u = p.life / p.max; g.fillStyle = colT(p.T - u * 520); g.beginPath(); g.arc(X(p.x), Y(p.y), p.r * (1 - u * 0.5), 0, TAU); g.fill(); }
    g.restore();
    // さぐり
    if (st.probe != null) {
      const i = clamp(Math.floor(st.probe * N), 0, N - 1), px = X((i + 0.5) / N), py = Y(b[i] + hh[i]);
      g.strokeStyle = 'rgba(255,255,255,.75)'; g.setLineDash([4, 4]); g.lineWidth = 1; g.beginPath(); g.moveTo(px, 26); g.lineTo(px, py); g.stroke(); g.setLineDash([]);
      g.fillStyle = '#fff'; g.beginPath(); g.arc(px, py, 3.5, 0, TAU); g.fill();
      const txt = probeText(i); g.font = '800 12.5px ' + FONT; const tw = Math.min(w - 12, g.measureText(txt).width + 16), lx = clamp(px - tw / 2, 6, w - tw - 6);
      g.fillStyle = 'rgba(15,12,11,.86)'; rr(g, lx, 6, tw, 24, 8); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, lx + tw / 2, 18.5, tw - 10);
    }
    // 見出し
    g.font = '900 ' + clamp(w * 0.034, 12, 15) + 'px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'bottom'; g.fillStyle = 'rgba(255,255,255,.92)';
    g.fillText('🌋 ' + ty.name + '（' + ty.nick + '）' + nf(st.temp) + '℃', 8, h - 7, w - 16);
  }
  function probeText(i) { return hh[i] > 1e-4 ? 'ここ：約' + nf(Math.round(TT[i] / 10) * 10) + '℃（' + colName(TT[i]) + '）' : b[i] - b0[i] > 1e-4 ? 'ここ：固まった岩（' + K.FREEZE + '℃より下）' : 'ここ：まだ溶岩は来ていない'; }
  function particles(dt) {
    const f = K.FOUNT[st.type];
    if (st.erupting && !RM) {
      const vy0 = b[C] + hh[C]; let n = f * 70 * dt; n = Math.floor(n) + (Math.random() < n % 1 ? 1 : 0);
      for (let k = 0; k < n && sparks.length < 260; k++) sparks.push({ x: 0.5 + (Math.random() - 0.5) * 0.012, y: vy0, vx: (Math.random() - 0.5) * 0.16 * (0.4 + f), vy: (0.16 + Math.random() * 0.24) * (0.35 + f * 0.65), life: 0, max: 0.7 + Math.random() * 0.9, r: 1.2 + Math.random() * 1.8, T: st.temp });
      if (Math.random() < dt * (5 + (1 - f) * 9) && puffs.length < 70) puffs.push({ x: 0.5 + (Math.random() - 0.5) * 0.03, y: vy0 + 0.01, vx: 0.012 + Math.random() * 0.02, vy: 0.035 + Math.random() * 0.03, r: 0.018 + Math.random() * 0.022, life: 0, max: 2.4 + Math.random() * 2, c: f < 0.3 ? '150,140,135' : '120,104,110' });
    }
    for (const p of sparks) { p.life += dt; p.vy -= 0.5 * dt; p.x += p.vx * dt; p.y += p.vy * dt; const i = clamp(Math.floor(p.x * N), 0, N - 1); if (p.y < b[i] + hh[i]) p.life = p.max; }
    sparks = sparks.filter(p => p.life < p.max);
    for (const p of puffs) { p.life += dt; p.x += p.vx * dt; p.y += p.vy * dt; }
    puffs = puffs.filter(p => p.life < p.max);
  }

  // ---------- 表示 ----------
  let uiKey = '';
  function uiFlow(force) {
    const ty = TY[st.type], m = measure(), key = [st.type, st.temp, st.slope, st.erupting, st.run, st.done, st.count, m.widthPct, m.topPct, Math.round(m.tmax / 10)].join('|');
    if (!force && key === uiKey) return; uiKey = key;
    const stat = (k, v) => '<div><small>' + k + '</small><b>' + v + '</b></div>';
    $('yoStats').innerHTML = stat('いちばん熱い所', m.tmax ? '約' + nf(Math.round(m.tmax / 10) * 10) + '℃（' + colName(m.tmax) + '）' : st.count ? '固まった' : '—') + stat('広がったはば（設定）', '画面の' + m.widthPct + '%') + stat('火口につもった厚さ（設定）', '画面のはばの' + m.topPct + '%') + stat('平たさ（はば÷厚さ）', m.flat ? m.flat + '倍' : '—');
    $('yoTempT').textContent = nf(st.temp) + '℃（' + colName(st.temp) + 'に光る）';
    $('yoPlay').textContent = st.run ? '⏸ 止める' : st.paused ? '▶ つづきから' : st.count ? '▶ もう一度ふき出させる（上に重ねる）' : '▶ ふき出させる';
    for (const bt of $('yoType').querySelectorAll('button')) bt.classList.toggle('on', bt.dataset.t === st.type);
    for (const bt of $('yoSlope').querySelectorAll('button')) bt.classList.toggle('on', bt.dataset.s === st.slope);
    let note;
    if (st.run) note = ty.name + 'の溶岩（' + nf(st.temp) + '℃）が流れています。本物の速さのめやす：' + ty.speed + '。';
    else if (st.done) note = '流れが止まって、固まりました。' + ty.name + '（' + nf(st.temp) + '℃）は、画面のはばの' + m.widthPct + '%まで広がり、火口には' + m.topPct + '%ぶんの厚さでつもりました（' + st.count + '回ぶん・設定での結果）。' + ty.shapeD + '。これが「' + ty.shape + '」のもとになる流れ方です。' + (m.edge ? '溶岩は、画面のはしまでとどきました。' : '');
    else if (st.paused) note = '止めています。「▶ つづきから」で、また流れます。';
    else note = ty.name + '（' + ty.nick + '・ねばりけ ' + ty.visc + '）。ふき出す温度は' + nf(ty.lo) + '〜' + nf(ty.hi) + '℃（' + ty.src + '）。はじめの' + nf(ty.t0) + '℃は、' + ty.t0src + 'です。「▶ ふき出させる」をおしてください。';
    $('yoNote').textContent = note;
  }

  // ---------- ループ ----------
  let raf = 0, last = 0, acc = 0;
  function frame(ts) { raf = 0; const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts;
    if (st.run) { acc += dt; let n = 0; while (acc >= K.DT && n < 16 && st.run) { step(K.DT); acc -= K.DT; n++; } if (n >= 16) acc = 0; }
    st.anim += dt; particles(dt); drawFlow(); uiFlow(!st.run);
    if (st.run || sparks.length || puffs.length) raf = requestAnimationFrame(frame); else { last = 0; } }
  const wake = () => { if (!raf) raf = requestAnimationFrame(frame); };
  function runSync(sec) { let n = Math.round((sec || 60) / K.DT); while (n-- > 0 && st.run) step(K.DT); sparks = []; puffs = []; drawFlow(); uiFlow(true); }
  function erupt() { if (st.run) return; if (!st.paused) { st.erupting = true; st.te = 0; st.count++; st.done = false; } st.paused = false; st.run = true; if (RM) { runSync(90); return; } uiFlow(true); wake(); }
  function pause() { if (!st.run) return; st.run = false; st.paused = true; uiFlow(true); drawFlow(); }
  function resetFlow() { st.paused = false; terrain(); drawFlow(); uiFlow(true); }
  function setType(id, keepTemp) { if (!TY[id]) return; const ty = TY[id]; st.type = id; const sl = $('yoTemp'); sl.min = ty.lo; sl.max = ty.hi; if (!keepTemp) st.temp = ty.t0; st.temp = clamp(st.temp, ty.lo, ty.hi); sl.value = st.temp; st.paused = false; terrain(); drawFlow(); uiFlow(true); setT3(st.temp); if (thItem(id)) thSelect(id, true); }
  function setTemp(v) { const ty = TY[st.type]; st.temp = clamp(Math.round(+v), ty.lo, ty.hi); $('yoTemp').value = st.temp; uiFlow(true); drawFlow(); setT3(st.temp); }
  function setSlope(sn) { if (!(sn in K.SLOPES)) return; st.slope = sn; st.paused = false; terrain(); drawFlow(); uiFlow(true); }
  $('yoPlay').addEventListener('click', () => st.run ? pause() : erupt());
  $('yoReset').addEventListener('click', resetFlow);
  $('yoType').addEventListener('click', e => { const bt = e.target.closest('button'); if (bt) setType(bt.dataset.t); });
  $('yoSlope').addEventListener('click', e => { const bt = e.target.closest('button'); if (bt) setSlope(bt.dataset.s); });
  $('yoTemp').addEventListener('input', e => setTemp(e.target.value));
  const probeAt = e => { const r = cvF.getBoundingClientRect(); st.probe = clamp(0.5 + (e.clientX - r.left - geo.w / 2) / geo.s, 0, 0.9999); if (!raf) drawFlow(); };
  cvF.addEventListener('pointerdown', probeAt); cvF.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || e.buttons) probeAt(e); });
  cvF.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { st.probe = null; if (!raf) drawFlow(); } });
  document.addEventListener('visibilitychange', () => { if (document.hidden && st.run) pause(); });

  // =====================================================================
  // ③ 物をのせたら
  // =====================================================================
  const IT = {}; D.ITEMS.forEach(x => { IT[x.id] = x; });
  const d3 = { item: 'gold', T: TY.basalt.t0, t: 9, raf: 0, last: 0 };
  // 判定：とける温度（燃え出す温度）と、溶岩の温度をくらべるだけ（設定）
  function melts(id, T) {
    const it = IT[id]; if (!it) return null; T = +T;
    let code, verdict;
    if (it.kind === 'boil') { code = 'boil'; verdict = 'ふっとうして水蒸気になる'; }
    else if (it.kind === 'burn') { code = T >= it.hi ? 'burn' : T >= it.lo ? 'maybe' : 'no'; verdict = code === 'burn' ? '燃える' : code === 'maybe' ? '燃え出すかもしれない' : '燃えない'; }
    else { code = T >= it.hi ? 'melt' : T >= it.lo ? 'maybe' : 'no'; verdict = code === 'melt' ? 'とける' : code === 'maybe' ? 'とけはじめる' : 'とけない'; }
    return { id, name: it.n, lava: T, point: it.lo, pointHi: it.hi, diff: +(T - it.hi).toFixed(2), code, verdict, src: it.s };
  }
  const MAT = { water: '#60a5fa', wood: '#a16207', tin: '#cbd5e1', lead: '#64748b', aluminum: '#dfe6ee', silver: '#f1f5f9', gold: '#fbbf24', copper: '#c2713a', iron: '#71717a', quartz: '#dbeafe', tungsten: '#52525b' };
  const cvD = $('yoDrop');
  function drawDrop() {
    const [w, h, g] = fit(cvD), T = d3.T, r = melts(d3.item, T), t = d3.t, a = d3.anim || 0, py = h * 0.62, c = rgbT(T);
    const bg = g.createLinearGradient(0, 0, 0, py); bg.addColorStop(0, '#120e0d'); bg.addColorStop(1, 'rgb(' + Math.round(c[0] * 0.33) + ',' + Math.round(c[1] * 0.2) + ',' + Math.round(c[2] * 0.14) + ')'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // 溶岩の池
    const lg = g.createLinearGradient(0, py, 0, h); lg.addColorStop(0, colT(T)); lg.addColorStop(1, colT(T - 260)); g.fillStyle = lg;
    g.beginPath(); g.moveTo(0, h); g.lineTo(0, py); for (let x = 0; x <= w; x += 8) g.lineTo(x, py + 2.5 * Math.sin(x * 0.03 + a * 1.6) + 1.5 * Math.sin(x * 0.071 - a)); g.lineTo(w, h); g.closePath(); g.fill();
    for (let k = 0; k < 7; k++) { const px = ((hash(k + 11) * w + a * 6 * (0.5 + hash(k + 5))) % (w + 80)) - 40, pyk = py + 14 + hash(k + 21) * (h - py - 22); g.fillStyle = 'rgba(30,22,20,' + (0.3 + 0.3 * hash(k + 31)) + ')'; g.beginPath(); g.ellipse(px, pyk, 22 + 26 * hash(k + 41), 5 + 5 * hash(k + 51), 0, 0, TAU); g.fill(); }
    // 物
    const p = clamp(t / 0.7, 0, 1), q = clamp((t - 0.7) / 2.4, 0, 1), S = clamp(Math.min(w, h) * 0.2, 34, 72), cx = w / 2, col = MAT[d3.item] || '#999';
    const yy = py - S / 2 - (1 - p * p) * (py - S * 0.9);
    g.save();
    if (r.code === 'boil') {
      const sc = 1 - q; if (sc > 0.02) { g.fillStyle = col; g.beginPath(); g.moveTo(cx, yy - S * 0.6 * sc); g.quadraticCurveTo(cx + S * 0.5 * sc, yy + S * 0.1 * sc, cx, yy + S * 0.5 * sc); g.quadraticCurveTo(cx - S * 0.5 * sc, yy + S * 0.1 * sc, cx, yy - S * 0.6 * sc); g.fill(); }
      if (p >= 1) { for (let k = 0; k < 12; k++) { const u = (q * 1.6 + hash(k + 3)) % 1, al = (1 - u) * (q < 1 ? 0.75 : 0.25); g.fillStyle = 'rgba(240,244,248,' + al.toFixed(2) + ')'; g.beginPath(); g.arc(cx + (hash(k + 7) - 0.5) * S * 2.4 * (0.4 + u), py - u * h * 0.5, S * (0.16 + 0.3 * u), 0, TAU); g.fill(); }
        if (q < 0.7) for (let k = 0; k < 10; k++) { const u = clamp(q / 0.7, 0, 1), ang = -Math.PI * (0.15 + 0.7 * hash(k + 61)), d = u * S * (1.2 + 1.6 * hash(k + 71)); g.fillStyle = colT(T - u * 300); g.beginPath(); g.arc(cx + Math.cos(ang) * d, py + Math.sin(ang) * d + u * u * S * 1.1, 2.6, 0, TAU); g.fill(); } }
    } else if (IT[d3.item].kind === 'burn') {
      const ch = q; g.fillStyle = 'rgb(' + Math.round(161 - 135 * ch) + ',' + Math.round(98 - 76 * ch) + ',' + Math.round(7 + 16 * ch) + ')'; rr(g, cx - S * 0.75, yy - S * 0.3, S * 1.5, S * 0.6, S * 0.28); g.fill();
      g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.ellipse(cx + S * 0.75 - S * 0.14, yy, S * 0.12, S * 0.26, 0, 0, TAU); g.fill();
      if (p >= 1) for (let k = 0; k < 6; k++) { const fx = cx + (k - 2.5) * S * 0.24, fh = S * (0.55 + 0.45 * Math.sin(a * 11 + k * 1.9)) * (q < 1 ? 1 : 0.55); g.fillStyle = k % 2 ? 'rgba(255,225,110,.92)' : 'rgba(255,125,35,.88)'; g.beginPath(); g.moveTo(fx - S * 0.14, yy - S * 0.28); g.quadraticCurveTo(fx + S * 0.05 * Math.sin(a * 7 + k), yy - S * 0.3 - fh, fx + S * 0.14, yy - S * 0.28); g.closePath(); g.fill(); }
    } else {
      const m = r.code === 'melt' ? q : r.code === 'maybe' ? q * 0.3 : 0, bw = S * (1 + m * 1.5), bh = S * (1 - m * 0.76), by = py - bh + (1 - p * p) * (-(py - S * 0.9)) + (p < 1 ? 0 : 2);
      g.fillStyle = col; rr(g, cx - bw / 2, by, bw, bh, S * (0.12 + m * 0.3)); g.fill();
      g.fillStyle = 'rgba(255,255,255,.28)'; rr(g, cx - bw / 2 + 4, by + 3, bw - 8, Math.max(2, bh * 0.28), S * 0.1); g.fill();
      if (p >= 1) { g.fillStyle = 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (0.12 + 0.3 * q).toFixed(2) + ')'; rr(g, cx - bw / 2, by, bw, bh, S * (0.12 + m * 0.3)); g.fill(); }
      g.strokeStyle = 'rgba(40,20,10,.7)'; g.lineWidth = 1.6; rr(g, cx - bw / 2, by, bw, bh, S * (0.12 + m * 0.3)); g.stroke();
    }
    g.restore();
    // ラベル
    g.font = '900 ' + clamp(w * 0.04, 13, 17) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'top'; g.fillStyle = '#fff';
    g.fillText(IT[d3.item].e + ' ' + IT[d3.item].n + ' → ' + (p < 1 ? '…' : r.verdict), w / 2, 10, w - 16);
    g.font = '800 12px ' + FONT; g.textBaseline = 'bottom'; g.fillStyle = 'rgba(255,255,255,.9)'; g.fillText('溶岩 ' + nf(T) + '℃（' + colName(T) + '）', w / 2, h - 7, w - 16);
  }
  function dropLoop(ts) { d3.raf = 0; const dt = d3.last ? Math.min(0.05, (ts - d3.last) / 1000) : 1 / 60; d3.last = ts; d3.t += dt; d3.anim = (d3.anim || 0) + dt; drawDrop(); if (d3.t < 3.4) d3.raf = requestAnimationFrame(dropLoop); else d3.last = 0; }
  function uiDrop() {
    const r = melts(d3.item, d3.T), it = IT[d3.item], types = D.TYPES.filter(t => d3.T >= t.lo && d3.T <= t.hi).map(t => t.name).join('・');
    $('yoT3T').textContent = nf(d3.T) + '℃' + (types ? '（' + types + '）' : '');
    for (const b2 of $('yoItems').querySelectorAll('button')) b2.classList.toggle('on', b2.dataset.i === d3.item);
    let why;
    if (r.code === 'boil') why = '水がふっとうする温度（約100℃）より、溶岩はずっと熱いからです。USGSによると、溶岩が水に入ると、水がはげしくふっとうして、とけた溶岩のしぶきが飛びちることがあります。';
    else if (it.kind === 'burn') why = '木が燃え出す温度は約' + nf(it.lo) + '〜' + nf(it.hi) + '℃前後（林野庁の資料）。溶岩の' + nf(d3.T) + '℃は、それより' + nf(d3.T - it.hi) + '℃高い温度です。';
    else if (r.code === 'melt') why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃のほうが、' + nf(r.diff, r.diff % 1 ? 2 : 0) + '℃高いので、とける計算です。';
    else if (r.code === 'maybe') why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃は、そのはばの中です。';
    else why = it.n + 'が' + it.t + '。溶岩の' + nf(d3.T) + '℃は、それより' + nf(-r.diff, r.diff % 1 ? 2 : 0) + '℃低いので、とけません。熱くはなります。';
    $('yoRes').innerHTML = '<div class="v' + (r.code === 'no' ? ' no' : '') + '">' + it.e + ' ' + it.n + ' → ' + r.verdict + '</div><p>' + why + '（出どころ：' + it.s + '）</p>';
  }
  function pick(id) { if (!IT[id]) return; d3.item = id; d3.t = RM ? 9 : 0; uiDrop(); if (RM) drawDrop(); else if (!d3.raf) d3.raf = requestAnimationFrame(dropLoop); }
  function setT3(v) { d3.T = clamp(Math.round(+v), K.T3_MIN, K.T3_MAX); $('yoT3').value = d3.T; uiDrop(); if (!d3.raf) drawDrop(); }
  $('yoItems').addEventListener('click', e => { const b2 = e.target.closest('button'); if (b2) pick(b2.dataset.i); });
  $('yoT3').addEventListener('input', e => setT3(e.target.value));

  // ---------- シェア ----------
  const shareText = () => { const ty = TY[st.type], g1 = melts('gold', st.temp), i1 = melts('iron', st.temp); return '溶岩は何度？ ' + ty.name + 'の溶岩は' + nf(ty.lo) + '〜' + nf(ty.hi) + '℃。' + nf(st.temp) + '℃の溶岩に、金は「' + g1.verdict + '」、鉄は「' + i1.verdict + '」でした｜' + D.NAME; };
  function flashMsg(s) { const b2 = $('copyBtn'), o = b2.textContent; b2.textContent = s; setTimeout(() => b2.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { drawTh(); if (!raf) drawFlow(); if (!d3.raf) drawDrop(); }, 120); });
  terrain(); setType('basalt'); th.level = 0; thSelect('basalt'); pick('gold');

  // ---------- テスト用 ----------
  window.__t = {
    D, melts, colT, colName, measure,
    lava(id, temp) { if (id) setType(id); if (temp != null) setTemp(temp); const ty = TY[st.type]; return { id: ty.id, name: ty.name, lo: ty.lo, hi: ty.hi, t0: ty.t0, temp: st.temp, color: colName(st.temp), visc: ty.visc, shape: ty.shape, speed: ty.speed, mob: K.MOB[ty.id], yield: K.YIELD[ty.id] }; },
    temp(v) { setTemp(v); return st.temp; },
    slope(sn) { setSlope(sn); return st.slope; },
    erupt() { erupt(); return this.s; }, pause() { pause(); return this.s; }, reset() { resetFlow(); return this.s; },
    run(sec) { if (!st.run) { st.paused = false; st.erupting = true; st.te = 0; st.count++; st.done = false; st.run = true; } runSync(sec || 90); return this.s; },
    probe(x) { st.probe = x; drawFlow(); return probeText(clamp(Math.floor(x * N), 0, N - 1)); },
    pick(id, T) { if (T != null) setT3(T); pick(id); d3.t = 9; drawDrop(); return melts(d3.item, d3.T); },
    thermo(id, mode) { if (mode) thMode(mode); if (id) thSelect(id); th.level = th.target; drawTh(); return { sel: th.sel, mode: th.mode, level: th.level, note: $('yoThNote').textContent, boxes: th.boxes.length }; },
    get s() { const m = measure(); return Object.assign({ type: st.type, temp: st.temp, slope: st.slope, t: +st.t.toFixed(2), erupting: st.erupting, run: st.run, done: st.done, count: st.count, reducedMotion: RM, running: !!raf, note: $('yoNote').textContent, stats: $('yoStats').textContent, share: shareText(), res: $('yoRes').textContent }, m); },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    for s, _, _ in REL:
        assert os.path.exists(os.path.join(ROOT, "sims", s, "index.html")), s
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    data = dict(
        NAME=NAME, K=K,
        TYPES=[{k: t[k] for k in ("id", "name", "nick", "lo", "hi", "t0", "t0src", "visc", "shape", "shapeD", "speed", "src")} for t in TYPES],
        TH=[dict(id=i, e=e, n=n, lo=lo, hi=hi, t=t, s=s, d=d, kind=k) for i, e, n, lo, hi, t, s, d, k in TH],
        ITEMS=[dict(id=i, e=e, n=n, lo=lo, hi=hi, kind=k, t=t, s=s) for i, e, n, lo, hi, k, t, s in ITEMS],
    )
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    ans = "".join(f"<div><small>{t['name']}（{t['nick']}）</small><b>{fmt(t['lo'])}〜{fmt(t['hi'])}℃</b><i>{t['shape']}になりやすい</i></div>" for t in TYPES)
    items = "".join(f'<button type="button" data-i="{i}">{e} {n}</button>' for i, e, n, *_ in ITEMS)
    body = BODY.replace("__ANS__", ans).replace("__ITEMS__", items).replace("__T3MIN__", str(K["T3_MIN"])).replace("__T3MAX__", str(K["T3_MAX"]))
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
    <!-- seo-head -->
    <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
    <link rel="icon" type="image/png" sizes="32x32" href="../../favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="../../favicon-16x16.png">
    <link rel="apple-touch-icon" href="../../apple-touch-icon.png">
    <meta property="og:site_name" content="シミュラボ">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{BASE}/ogp/{SLUG}.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="{BASE}/ogp/{SLUG}.png">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(DESC)}">
<meta property="og:title" content="{esc(og_t)}">
<meta property="og:description" content="{esc(OG_D)}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="../../assets/style.css?v=4">
    <!-- seo-internal -->
    <link rel="canonical" href="{url}">
    <meta property="og:locale" content="ja_JP">
    <meta name="robots" content="index,follow">
    <script type="application/ld+json">{json.dumps(ld_app, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_bc, ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
    <!-- ga4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
    <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
    <!-- adsense -->
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4521532459480990"
         crossorigin="anonymous"></script>
{STAGE}
</head>
<body>

<header class="site-header">
  <div class="inner">
    <a class="brand" href="../../">
      <span class="mark">
        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M9 3h6M10 3v5.2L5.4 16.4A2.4 2.4 0 0 0 7.5 20h9a2.4 2.4 0 0 0 2.1-3.6L14 8.2V3" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M7.7 14.5h8.6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>
          <circle cx="10.3" cy="16.7" r="1" fill="#fff"/>
          <circle cx="13.4" cy="17.4" r=".7" fill="#fff"/>
        </svg>
      </span>
      <span class="name">シミュ<b>ラボ</b></span>
    </a>
    <span class="spacer"></span>
    <a class="back" href="../../">← 一覧へ</a>
  </div>
</header>

<main class="wrap">

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>{esc(CAT)}<span>›</span><span class="cur">{esc(NAME)}</span></nav>

  <div class="sim-head">
    <div class="cat">{esc(CAT)}</div>
    <div class="yo-req"><b>💌 リクエストから生まれました</b><blockquote>「{esc(REQ)}」</blockquote></div>
    <h1>{H1}</h1>
    <p class="lead">{esc(LEAD)}</p>
    <p class="yo-note" style="font-weight:400">{esc(NOTE)}</p>
  </div>
{body}
  <article class="article">
{ARTICLE}
    <h2>よくある質問</h2>
    <dl class="faq">{faq}</dl>
    <h2>参考にした資料</h2>
    <ul class="seo-refs">{refs}</ul>
  </article>

  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">{rel}</div>
  </nav>

  <section class="req-banner">
    <h2>💡 こんなシミュレーターも見てみたい？</h2>
    <p>あなたの「これシミュレーションしてみたい」を送ってください。面白い案から実際に作って、できたらお知らせします。</p>
    <a class="btn btn-primary" style="width:auto;display:inline-flex;padding:14px 30px;" href="../../request/">リクエストする →</a>
  </section>

</main>

<footer class="site-footer">
  <div class="inner">
    <p><a href="../../">← シミュラボ トップへ戻る</a></p>
    <p style="margin-top:8px;font-size:.85em"><!-- footer-links --><a href="../../about/">運営者情報</a>　<a href="../../privacy/">プライバシーポリシー</a>　<a href="../../terms/">利用規約</a>　<a href="../../contact/">お問い合わせ</a></p>
    <p style="margin-top:10px;opacity:.7">© 2026 シミュラボ</p>
  </div>
</footer>

<script>{js}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print("  融点（℃）:", {k: MT[k] for k in MELT})
    for t in TYPES:
        print(f"  {t['name']}: {t['lo']}〜{t['hi']}℃ はじめ {t['t0']}℃ / " + "・".join(f"{it[2]}={verdict(it, t['t0'])}" for it in ITEMS))
