# -*- coding: utf-8 -*-
"""自分だけの空港を作るシミュレーター（2026-12-18・リクエスト「自分だけの空港を作るシュミュレーション　飛行機なども自分で作る」）
   sims/kuukou-tsukuru/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kuukou_tsukuru.py
   ① 飛行機を作る：つばさの大きさ・エンジンの数と力・座席数・色 → 重さ・離陸の速さ・必要な滑走路の長さ・飛べる距離（揚力の式 L=½ρV²SC_L）
   ② 空港を作る：上から見たマス目に 滑走路・誘導路・ターミナル・搭乗口・管制塔・駐機場・格納庫・燃料・駐車場 を置く
      → 自分の飛行機が着陸→誘導路→ゲート→乗り降り→離陸。1日の便数・お客さんの数・待ち時間・人気度（100点）
   ※ 空港の数・滑走路の長さ・滑走路番号の決め方・飛ぶしくみ は 国土交通省 航空局・JAXA・NASA の資料（REFS）。
   ※ 飛行機の重さや係数、空港の動き方、人気度の式（CFG）は、このページで決めた設定（めやす）。実在の航空会社・機体の絵は出さない。
   ※ 空港の名前はブラウザの中（localStorage）にしか保存しない。どこにも送らない。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kuukou-tsukuru"
NAME = "自分だけの空港を作るシミュレーター"
CAT = "あそぶ・実験"
REQ = "自分だけの空港を作るシュミュレーション　飛行機なども自分で作る"   # 読者のリクエスト（原文のまま）
TITLE = "自分だけの空港を作るシミュレーター｜飛行機も自分で作って、滑走路・ゲートをならべて着陸から離陸まで｜シミュラボ"
DESC = ("つばさの大きさ・エンジンの数と力・座席数・色をえらんで自分の飛行機を作り、上から見たマス目に滑走路・誘導路・ターミナル・搭乗口・管制塔・駐機場・格納庫・燃料・駐車場を置いて、"
        "自分だけの空港を作るシミュレーター。作った飛行機が着陸して、ゲートでお客さんが乗り降りし、離陸します。必要な滑走路の長さ、1日の便数・お客さんの数・待ち時間・人気度が出ます。計算式も全部のせています。")
OG_T = "自分だけの空港を作るシミュレーター"
OG_D = "飛行機を自分で作って、滑走路とゲートをならべて開港！ 滑走路が短いと大きい飛行機は使えない。ゲートが足りないと空で待つことに。風向きも大事。"
H1 = "自分だけの空港を作る<br>シミュレーター"
LEAD = ("まず自分の飛行機を作り、つぎにマス目に滑走路やゲートを置いて、自分だけの空港を作りましょう。"
        "作った飛行機が着陸して、誘導路を通ってゲートへ行き、お客さんが乗り降りして、また飛び立ちます。")
NOTE = ("日本の空港の数・滑走路の長さ・滑走路の番号の決め方・飛行機が飛ぶしくみは、国土交通省 航空局・JAXA・NASA の資料で確かめたものです。"
        "飛行機の重さや係数、空港の動き方、人気度の計算式は、このページで決めた設定（めやす）で、本当の飛行機や空港の数字ではありません（式は下の解説に全部のせています）。"
        "空港の名前は、この端末の中だけに保存され、どこにも送られません。")

# ---------- 設定（めやす）。JS にそのまま渡す。本文の表もここから作る ----------
COLS, ROWS = 12, 11
K = dict(
    COLS=COLS, ROWS=ROWS, CELL=350,                           # 1マス＝350m（設定）
    RHO=1.225, G=9.80665,                                     # 空気の密度 kg/m³（NASAの大気モデルの式で高さ0mを計算）／重力加速度 m/s²
    CLMAX=2.1, VLO=1.2, ETA=.8, MU=.02, SAFE=1.9,             # 離陸のときの最大揚力係数／離陸の速さ＝失速の速さ×1.2／走っている間の平均の推力は80%／タイヤのころがり抵抗／よゆうの倍率
    M0=4000, M_SEAT=138, M_WING=62, M_ENG=11, M_PAX=92, FUEL_S=148,   # 重さの設定 kg（基本／1席／つばさ1m²／エンジンの力1kN／お客さん1人と荷物／つばさ1m²に入る燃料）
    LD=16.5, TSFC=1.9e-5, FUEL_USE=.9, VCRUISE=250,           # 揚抗比／推力1Nあたり1秒に使う燃料kg／使える燃料の割合／巡航の速さ m/s（＝時速900km。JAXA「航空機ガイドブック」）
    DAY=960, ARR_WIN=900, OPEN_H=6, END=1080,                 # 1日＝6:00〜22:00（960分）。着陸する便は21:00まで
    APPR_V=3.5, ROLL_V=2.4, TAXI_V=1.4, DIVERT=40,            # 動く速さ（マス/分）／空で40分待ったら、ほかの空港へ
    TURN0=18, TURN_SEAT=.09, FUEL_T=14, BREAK_P0=.12, BREAK_P1=.03, BREAK_T=25,   # ゲートにいる時間＝18分＋0.09分×座席数／燃料しせつがないと＋14分／点検のおくれ
    LOAD=.78, TERM_CAP=2600, PARK_CAP=1900,                   # 席のうまる割合／ターミナル1マス・駐車場1マスが1日に受け入れられる人数
    F0=8, F1=.62, POP0=35,                                    # 1日に来たい便の数＝8＋0.62×前の日の人気度
    XW=10, WIND_TEST=12, W_MAX=30, SEAT_FULL=300,             # 横風の上限 m/s／風に強いかを調べる風の強さ／待ち時間の点が0になる分／大きさの点が満点になる座席数
    S_DONE=30, S_WAIT=25, S_TW=5, S_FUEL=5, S_HANG=5, S_TERM=5, S_PARK=5, S_WIND=10, S_SIZE=10,   # 人気度100点のうちわけ
)
assert sum(K[k] for k in ("S_DONE", "S_WAIT", "S_TW", "S_FUEL", "S_HANG", "S_TERM", "S_PARK", "S_WIND", "S_SIZE")) == 100
TY = [
    dict(id="rw", n="滑走路", e="🛫", d="飛行機が着陸・離陸する道。2マス以上、まっすぐ（横か、たて）にならべます。1マス＝350m。長いほど、大きい飛行機が使えます。"),
    dict(id="tw", n="誘導路", e="🟡", d="飛行機が地上を走る道。滑走路とゲートをつなぎます。"),
    dict(id="term", n="ターミナル", e="🏢", d="お客さんが手続きをして、待つ建物。1マスで1日2,600人まで（設定）。"),
    dict(id="gate", n="搭乗口（ゲート）", e="🚪", d="飛行機が止まって、お客さんが乗り降りする所。ターミナルのとなりに置き、誘導路とつなげます。"),
    dict(id="tower", n="管制塔", e="🗼", d="飛行機に「着陸してよい」「離陸してよい」と伝える所。1つ必要です。"),
    dict(id="apron", n="駐機場", e="🛩️", d="ゲートがあくのを地上で待つ場所。誘導路としても通れます。"),
    dict(id="hangar", n="格納庫", e="🔧", d="飛行機を点検・修理する建物。あると、点検のおくれがへります（設定）。"),
    dict(id="fuel", n="燃料しせつ", e="⛽", d="飛行機の燃料をためておく所。あると、出発までの時間が14分短くなります（設定）。"),
    dict(id="park", n="駐車場", e="🚗", d="お客さんの車を止める所。1マスで1日1,900人ぶん（設定）。"),
]
PCOL = [("あか", "#e11d48"), ("あお", "#2563eb"), ("みどり", "#16a34a"), ("きいろ", "#f59e0b"), ("むらさき", "#7c3aed"), ("ピンク", "#ec4899"), ("くろ", "#1f2937")]
P0 = dict(wing=125, eng=2, pow=120, seats=160, col=1)
LIM = dict(wing=(20, 600, 5), pow=(5, 320, 5), seats=(10, 555, 5))
START = [(x, 2, "rw") for x in range(2, 10)] + [(5, 3, "tw")] + [(x, 4, "tw") for x in range(4, 8)] \
    + [(5, 5, "gate"), (5, 6, "term"), (6, 6, "term"), (8, 5, "tower"), (5, 7, "park"), (6, 7, "park")]

# ---------- 公的な資料の数字 ----------
U = dict(
    list="https://www.mlit.go.jp/koku/15_bf_000310.html",
    gaikyo="https://www.mlit.go.jp/koku/content/002021263.pdf",
    kijun="https://www.mlit.go.jp/common/001287526.pdf",
    guide="https://www.jaxa.jp/projects/pr/brochure/pdf/08/kids_05.pdf",
    faq="https://fanfun.jaxa.jp/faq/detail/346.html",
    lift="https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/lift-equation/",
    atmos="https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/earth-atmosphere-equation-metric/",
    relv="https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/relative-velocity/",
    rng="https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/range-constant-velocity/",
)
# 国土交通省 航空局「空港一覧」（令和8年9月1日現在）
AP = [("会社管理空港", 4, "拠点空港"), ("国管理空港", 19, "拠点空港"), ("特定地方管理空港", 5, "拠点空港"), ("地方管理空港", 54, ""), ("その他の空港", 7, ""), ("共用空港", 8, "")]
AP_N = 97
assert sum(n for _, n, _ in AP) == AP_N and sum(n for _, n, k in AP if k) == 28
# 国土交通省 航空局の資料（国管理空港の「空港概況」）の 滑走路（長さ×幅）。(空港, 滑走路, 長さm, 幅m)
RWY = [("東京国際空港（羽田）", "A", 3000, 60), ("東京国際空港（羽田）", "B", 2500, 60), ("東京国際空港（羽田）", "C", 3360, 60), ("東京国際空港（羽田）", "D", 2500, 60),
       ("新千歳空港", "A", 3000, 60), ("新千歳空港", "B", 3000, 60), ("稚内空港", "", 2200, 45), ("釧路空港", "", 2500, 45), ("函館空港", "", 3000, 45),
       ("仙台空港", "A", 1200, 45), ("仙台空港", "B", 3000, 45), ("新潟空港", "A", 1314, 45), ("新潟空港", "B", 2500, 45),
       ("広島空港", "", 3000, 60), ("高松空港", "", 2500, 60), ("鹿児島空港", "", 3000, 45), ("那覇空港", "A", 3000, 45), ("那覇空港", "B", 2700, 60)]
REFBAR = [("羽田 C滑走路", 3360), ("新千歳 A滑走路", 3000), ("釧路空港", 2500), ("稚内空港", 2200), ("新潟 A滑走路", 1314), ("仙台 A滑走路", 1200)]
JX = dict(v_to=270, v_cr=900, alt=10000, a380_len=72.7, a380_span=79.8, a380_mtow=560, a380_seat=555, asuka_ld=439, asuka_to=509)   # JAXA「航空機ガイドブック」
assert LIM["seats"][1] == JX["a380_seat"] and abs(K["VCRUISE"] * 3.6 - JX["v_cr"]) < 1e-9
CFG = dict(k=K, ty=TY, pcol=PCOL, p0=P0, lim=LIM, start=START, ref=REFBAR)


def calc(p, hw=0.0):
    """飛行機の計算（JS の calcPlane と同じ式）"""
    k = K
    T = p["eng"] * p["pow"] * 1000
    empty = k["M0"] + k["M_SEAT"] * p["seats"] + k["M_WING"] * p["wing"] + k["M_ENG"] * T / 1000
    pax, fuel = k["M_PAX"] * p["seats"], k["FUEL_S"] * p["wing"]
    m = empty + pax + fuel
    W = m * k["G"]
    vs = math.sqrt(2 * W / (k["RHO"] * p["wing"] * k["CLMAX"]))
    vlo = k["VLO"] * vs
    a = k["ETA"] * T / m - k["MU"] * k["G"]
    roll = max(vlo - hw, 0) ** 2 / (2 * a) if a > .05 else float("inf")
    D = (m - fuel / 2) * k["G"] / k["LD"]
    burn = k["TSFC"] * D
    hours = fuel * k["FUEL_USE"] / burn / 3600
    return dict(T=T, empty=empty, pax=pax, fuel=fuel, m=m, W=W, vs=vs, vlo=vlo, a=a, roll=roll, need=roll * k["SAFE"], D=D, burn=burn, hours=hours, range=k["VCRUISE"] * hours * 3.6)


C0 = calc(P0)
START_RW = sum(1 for _, _, t in START if t == "rw") * K["CELL"]
assert C0["need"] < START_RW, (C0["need"], START_RW)
RHO_NASA = 101.29 / (.2869 * (15.04 + 273.1))     # NASA Glenn「Earth Atmosphere Equation – Metric」の式に h=0 を入れた値
assert abs(RHO_NASA - K["RHO"]) < 6e-4


def ap_table():
    rows = "".join(f"<tr><td>{a}</td><td>{n}</td><td>{k or '―'}</td></tr>" for a, n, k in AP)
    return ('<div class="tbl-scroll"><table><thead><tr><th>空港の種類</th><th>数</th><th>まとめた呼び名</th></tr></thead>'
            f'<tbody>{rows}<tr><td><b>合計</b></td><td><b>{AP_N}</b></td><td>ヘリポート・非公共用飛行場はのぞく</td></tr></tbody></table></div>')


def rwy_table():
    rows = "".join(f"<tr><td>{a}</td><td>{r or '―'}</td><td>{l:,}m</td><td>{w}m</td><td>{l / K['CELL']:.1f}マス</td></tr>" for a, r, l, w in RWY)
    return ('<div class="tbl-scroll"><table><thead><tr><th>空港</th><th>滑走路</th><th>長さ</th><th>幅</th><th>このページのマス目にすると<br>（1マス350mの設定でわり算）</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def score_table():
    k = K
    rows = [
        ("① 便を受け入れられた割合", k["S_DONE"], f'{k["S_DONE"]}点 ×（着陸して、また離陸できた便の数 ÷ 来たかった便の数）'),
        ("② 待ち時間の短さ", k["S_WAIT"], f'{k["S_WAIT"]}点 ×（1 − 平均の待ち時間 ÷ {k["W_MAX"]}分）。{k["W_MAX"]}分以上で0点'),
        ("③ 管制塔", k["S_TW"], "管制塔があれば満点（ないと開港できません）"),
        ("④ 燃料しせつ", k["S_FUEL"], "燃料しせつがあれば満点"),
        ("⑤ 格納庫", k["S_HANG"], "格納庫があれば満点"),
        ("⑥ ターミナルの広さ", k["S_TERM"], f'{k["S_TERM"]}点 ×（ターミナルのマス数 × {k["TERM_CAP"]:,}人 ÷ 来たいお客さんの数）。1より大きいときは1'),
        ("⑦ 駐車場の広さ", k["S_PARK"], f'{k["S_PARK"]}点 ×（駐車場のマス数 × {k["PARK_CAP"]:,}人 ÷ 来たいお客さんの数）。1より大きいときは1'),
        ("⑧ 風に強い", k["S_WIND"], f'{k["S_WIND"]}点 ×（風速{k["WIND_TEST"]}m/sの風が8つの方位からふいたとき、使える方位の数 ÷ 8）'),
        ("⑨ 飛行機の大きさ", k["S_SIZE"], f'{k["S_SIZE"]}点 ×（座席数 ÷ {k["SEAT_FULL"]}）。{k["SEAT_FULL"]}席以上で満点。開港できないときは0点'),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}点</td><td>{c}</td></tr>" for a, b, c in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>満点</th><th>計算のしかた</th></tr></thead>'
            f'<tbody>{body}<tr><td><b>合計</b></td><td>100点</td><td>★は20点で1つ（★5つで満点）</td></tr></tbody></table></div>')


def set_table():
    k = K
    rows = [
        ("空気の密度 ρ", f'{k["RHO"]} kg/m³', "NASAの大気モデルの式に、高さ0mを入れて計算した値"),
        ("重力加速度 g", f'{k["G"]} m/s²', "標準の値"),
        ("離陸のときの最大揚力係数 C_Lmax", f'{k["CLMAX"]:g}', "設定（めやす）。フラップを出したときを考えた値"),
        ("離陸の速さ", f'失速の速さ × {k["VLO"]:g}', "設定（めやす）"),
        ("走っている間の平均の推力", f'エンジンの力の合計 × {k["ETA"]:g}', "設定（めやす）"),
        ("タイヤのころがり抵抗の係数 μ", f'{k["MU"]:g}', "設定（めやす）"),
        ("よゆうの倍率", f'{k["SAFE"]:g}', "設定（めやす）。とちゅうで離陸をやめて止まる分や、着陸の分のよゆう"),
        ("機体の重さ", f'{k["M0"]:,}kg ＋ {k["M_SEAT"]}kg×座席数 ＋ {k["M_WING"]}kg×つばさの面積(m²) ＋ {k["M_ENG"]}kg×エンジンの力の合計(kN)', "設定（めやす）"),
        ("お客さん1人と荷物", f'{k["M_PAX"]}kg', "設定（めやす）"),
        ("積める燃料", f'{k["FUEL_S"]}kg × つばさの面積(m²)', "設定（めやす）。つばさの中が燃料タンクになっています（JAXA）"),
        ("揚抗比（揚力÷抗力）", f'{k["LD"]:g}', "設定（めやす）"),
        ("燃料の使い方", f'推力1N・1秒あたり {k["TSFC"] * 1e6:g}mg', "設定（めやす）"),
        ("使える燃料の割合", f'{k["FUEL_USE"] * 100:.0f}%', "設定（めやす）。のこりは予備"),
        ("巡航の速さ", f'時速{JX["v_cr"]}km', "JAXA「航空機ガイドブック」の「時速はなんと900km」"),
    ]
    body = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>使う数字</th><th>値</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("滑走路を置いたのに、飛行機が来ません。",
     "次の4つを確かめてください。①管制塔が1つある。②滑走路が2マス以上、まっすぐにならんでいる。③搭乗口（ゲート）がターミナルのとなりにある。"
     "④滑走路とゲートが、誘導路でつながっている。空港の絵の下に、足りないものが文字で出ます。"),
    ("「滑走路が短い」と出ます。どうすればいいですか？",
     f'滑走路を長くするか、飛行機を作り直します。つばさを大きくする、エンジンを強くする、座席をへらして軽くする、のどれでも、必要な滑走路は短くなります。'
     f'このページでは1マスを{K["CELL"]}mとしています（設定）。向かい風のときは、必要な長さが少し短くなります。'),
    ("飛行機は、なぜ飛べるのですか？",
     "つばさのまわりを空気が流れると、飛行機を上に引っぱり上げる力（揚力）がはたらくからです。JAXAの「航空機ガイドブック」は、「前からきた空気を翼で下にうごかすことで飛行機は飛んでいます」と説明しています。"
     "エンジンでスピードを上げて、揚力が重さより大きくなると、うき上がります。"),
    ("滑走路に書いてある数字は、何ですか？",
     "滑走路の向き（方位）です。JAXAは「真北を36として時計回りに方角を数字で示しています。東は09、南は18、西は27」と説明しています。"
     "国土交通省 航空局の基準では、進入する方向から見た滑走路の方位を、磁北から右まわりに測り、その10分の1（小数第1位を四捨五入）の整数にします。"),
    ("日本に空港は、いくつありますか？",
     f"国土交通省 航空局の「空港一覧」（令和8年9月1日現在）では、{AP_N}です（ヘリポートと非公共用飛行場はのぞく）。"
     "会社管理空港4、国管理空港19、特定地方管理空港5、地方管理空港54、その他の空港7、共用空港8です。"),
    ("風向きは、なぜ大事なのですか？",
     "飛行機は、向かい風で離陸・着陸しようとします（NASA）。揚力を生むのは「空気に対する速さ」なので、向かい風があると、地面に対しておそい速さでうき上がれ、滑走が短くてすむからです。"
     f'このページでは、滑走路に対して横からの風が{K["XW"]}m/sをこえると、その滑走路は使えない設定にしています。'),
    ("このシミュレーターは、本当の空港と同じですか？",
     "いいえ。飛行機の重さや係数、便の数、ゲートにいる時間、人気度の式は、このページで決めた設定（めやす）です。"
     "本当の空港は、まわりの土地や音、天気、安全の決まりなど、もっとたくさんのことを考えて作られています。"),
    ("空港の名前は、どこかに送られますか？",
     "送られません。名前と配置は、このブラウザの中（localStorage）だけに保存されます。「はじめから」をおすと消えます。"),
]
REL = [("kami-hikouki", "🛩️", "紙飛行機を飛ばす 揚力と失速のシミュレーター"), ("hakubutsukan-tsukuru", "🏛️", "博物館を作るシミュレーター"),
       ("queue-docchi", "🧍", "行列、1列並び vs レジ別 どっちが速い？"), ("kyou-kaze", "🌬️", "今日、風ヤバい？チェッカー"),
       ("sekai-jisa", "🌏", "世界の時差・いま何時？（日照マップ付き）"), ("rocket-uchiage", "🚀", "次のロケット打ち上げまで")]
QUIZ = [
    ("問1　飛行機を上に持ち上げる力を、何という？", "<b>揚力（ようりょく）</b>。つばさのまわりを空気が流れると生まれます。"),
    ("問2　飛行機にはたらく4つの力は？", "<b>揚力・重力・推力・抗力</b>（JAXA「航空機ガイドブック」）。揚力＝重力、推力＝抗力のとき、一定の高さを一定の速さで飛べます。"),
    ("問3　東に向かって使う滑走路の番号は？", "<b>09</b>。真北を36として、時計回りに数えます。南は18、西は27です（JAXA）。"),
    (f"問4　日本の空港の数は？（令和8年9月1日現在。ヘリポートなどはのぞく）", f"<b>{AP_N}</b>（国土交通省 航空局「空港一覧」）。"),
    ("問5　飛行機は、向かい風と追い風の、どちらで離陸しようとする？", "<b>向かい風</b>。同じ地面の速さでも、空気に対する速さが大きくなり、短い滑走でうき上がれます。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 飛行機を作る</b>：つばさの大きさ、エンジンの数（1〜4）と力、座席の数、色をえらびます。絵の形が変わり、重さ・離陸の速さ・必要な滑走路の長さ・飛べる距離のめやすが出ます。</li>
<li><b>② 空港を作る</b>：下のパレットから置くものをえらび、マス目をタップ（クリック）します。同じものをもう一度タップすると消えます。</li>
<li><b>つなぐ</b>：滑走路は2マス以上まっすぐ。搭乗口（ゲート）はターミナルのとなり。滑走路とゲートは誘導路でつなぎます。管制塔が1つ必要です。</li>
<li><b>開港する</b>：自分の飛行機が、風上に向かって着陸し、誘導路を通ってゲートへ行きます。お客さんが乗り降りしたら、滑走路のはしまで行って離陸します。</li>
<li><b>待ち</b>：ゲートがあいていないと、駐機場で待つか、空をぐるぐる回って待ちます。{K['DIVERT']}分待ってもおりられないと、ほかの空港へ行ってしまいます。</li>
<li><b>風</b>：風向きと強さを変えられます。滑走路に対して横からの風が強すぎると、その滑走路は使えません。</li>
<li><b>保存</b>：飛行機・配置・空港の名前は、このブラウザに自動で保存されます（どこにも送りません。「はじめから」で消せます）。</li>
</ul>

<h2>飛行機の計算式（設定・めやす）</h2>
<p>飛行機の数字は、教科書に出てくる式で計算しています。式はかくさず、全部ここにのせます。<b>式に入れる係数や重さは、このページで決めた設定（めやす）</b>です。本当の飛行機の性能とはちがいます。</p>
<h3>1. 揚力の式</h3>
<p><b>揚力 L ＝ ½ × ρ × V² × S × C<sub>L</sub></b>（ρ：空気の密度、V：速さ、S：つばさの面積、C<sub>L</sub>：揚力係数）。NASAは、揚力は空気の密度、速さの2乗、つばさの面積、揚力係数で決まると説明しています。速さが2倍になると、揚力は4倍になります。</p>
<h3>2. 重さ</h3>
<p>重さ ＝ 機体 ＋ お客さん ＋ 燃料。機体 ＝ {K['M0']:,}kg ＋ {K['M_SEAT']}kg × 座席数 ＋ {K['M_WING']}kg × つばさの面積 ＋ {K['M_ENG']}kg × エンジンの力の合計(kN)。お客さんは1人{K['M_PAX']}kg（荷物こみ）、燃料は つばさの面積1m²あたり{K['FUEL_S']}kg です（どれも設定）。</p>
<h3>3. 離陸の速さ</h3>
<p>揚力がちょうど重さと同じになる、いちばんおそい速さ（失速の速さ）は、<b>V<sub>s</sub> ＝ √（2 × 重さ × g ÷（ρ × S × C<sub>Lmax</sub>））</b>。離陸の速さは、その{K['VLO']:g}倍にしています。</p>
<h3>4. 必要な滑走路の長さ</h3>
<p>加速度 a ＝ {K['ETA']:g} × エンジンの力の合計 ÷ 重さ − {K['MU']:g} × g。走る距離 ＝（離陸の速さ − 向かい風）² ÷（2 × a）。<b>必要な滑走路の長さ ＝ 走る距離 × {K['SAFE']:g}</b>（よゆうの倍率）。走っている間の空気の抵抗は、平均の推力を{K['ETA'] * 100:.0f}%にすることで、おおまかに入れています。</p>
<h3>5. 飛べる距離</h3>
<p>NASAの説明のとおり、<b>飛べる距離 ＝ 速さ × 飛んでいられる時間</b>、飛んでいられる時間 ＝ 燃料 ÷ 1秒に使う燃料 です。まっすぐ同じ速さで飛ぶとき、揚力＝重さ、推力＝抗力なので、抗力 ＝ 重さ × g ÷ 揚抗比（{K['LD']:g}）。1秒に使う燃料 ＝ 抗力(N) × {K['TSFC'] * 1e6:g}mg としています。重さは、燃料を半分使ったときの重さで計算します。</p>
{set_table()}
<h3>はじめの飛行機で計算すると</h3>
<p>つばさ{P0['wing']}m²・エンジン{P0['eng']}つ×{P0['pow']}kN・{P0['seats']}席の飛行機は、重さ約{C0['m'] / 1000:.1f}トン、離陸の速さは時速約{C0['vlo'] * 3.6:.0f}km、走る距離は約{C0['roll']:,.0f}m、必要な滑走路は約{C0['need']:,.0f}m、飛べる距離は約{C0['range']:,.0f}kmになります。JAXAの「航空機ガイドブック」には、大型の旅客機が離陸するとき「スピードはぐんぐん上がり時速{JX['v_to']}kmにまで達します」と書かれています。</p>

<h2>空港の計算式（設定・めやす）</h2>
<p>人気度は100点満点です。<b>この式と点数は、このページで決めた設定（めやす）</b>で、本当の空港の人気を表す決まった式があるわけではありません。</p>
{score_table()}
<h3>1日の便数</h3>
<ul>
<li>1日は6時から22時までです。<b>来たい便の数 ＝ {K['F0']} ＋ {K['F1']:g} × 前の日の人気度</b>（はじめは人気度{K['POP0']}点として計算）。着陸する便は、6時から21時の間に、ほぼ同じ間かくで来ます。</li>
<li>1本の滑走路を使えるのは、1度に1機だけです。交わっている滑走路は、どちらかを使っている間、もう一方も使えません。</li>
<li>ゲートにいる時間 ＝ {K['TURN0']}分 ＋ {K['TURN_SEAT']:g}分 × 座席数。燃料しせつがないと＋{K['FUEL_T']}分。点検で{K['BREAK_T']}分おくれる便が、格納庫がないと{K['BREAK_P0'] * 100:.0f}%、あると{K['BREAK_P1'] * 100:.0f}%あります。</li>
<li>飛行機は、誘導路を1分で{K['TAXI_V']:g}マス走ります。離陸する飛行機は、滑走路の風下のはしまで行ってから走り出します。誘導路が滑走路のはしにつながっていると、滑走路の上を走る時間が短くなります。</li>
<li>地上を走る飛行機どうしは、すれちがえる（ぶつからない）ことにしています。</li>
</ul>
<h3>お客さんの数と待ち時間</h3>
<ul>
<li><b>お客さんの数</b> ＝ 受け入れられた便の数 × 2（おりる人と乗る人）× 座席数 × {K['LOAD']:g}（席のうまる割合・設定）。</li>
<li><b>待ち時間</b> ＝ 空で待った時間 ＋ 駐機場で待った時間 ＋ 滑走路があくのを待った時間。1便あたりの平均を出します。ほかの空港へ行った便は{K['DIVERT']}分として数えます。</li>
</ul>
<h3>風と滑走路</h3>
<ul>
<li>風を、滑走路にそった向き（向かい風）と、横からの向き（横風）に分けます。風向きと滑走路の角度をθとすると、向かい風 ＝ 風速 × cosθ、横風 ＝ 風速 × sinθ です。</li>
<li>飛行機は、向かい風になる向きで滑走路を使います。横風が{K['XW']}m/sをこえる滑走路は使えません（設定）。</li>
<li>このページでは、マス目の上を「磁北」としています。横の滑走路は09と27、たての滑走路は18と36になります。</li>
</ul>

<h2>飛行機は、なぜ飛べるの？</h2>
<p><b>つばさが空気を下に動かし、その反動で上向きの力（揚力）を受けるから</b>です。JAXA（宇宙航空研究開発機構）の「航空機ガイドブック」は、次のように説明しています。</p>
<ul>
<li>つばさのまわりに空気が流れると、飛行機を引っぱり上げようとする力（揚力）がはたらく。</li>
<li>前からきた空気を、つばさで下に動かすことで、飛行機は飛んでいる。</li>
<li>つばさの上側は、下側にくらべて圧力が小さく、下側は圧力が大きい。圧力の大きいほうから小さいほうへ力がはたらき、つばさは上へ持ち上げられる。</li>
<li>エンジンでスピードを上げて、つばさに揚力を受けることで、飛行機は飛び立つことができる。</li>
</ul>
<p>飛行機には、<b>揚力（上におし上げる力）・重力（地球に引っぱられる力）・推力（前に進む力）・抗力（空気がおし返す力）</b>の4つの力がはたらいています。同じガイドブックによると、揚力＝重力で、推力＝抗力のとき、一定の高さを一定の速さで飛ぶことができます。揚力が重力より大きいと上昇し、推力が抗力より大きいと加速します。</p>
<p>着陸のときは、短い距離で止まるために速さを落とします。速さを落とすと揚力がへるので、つばさの後ろのフラップを出して、つばさの形を変え、揚力をおぎないます（JAXA）。このページで「離陸のときの最大揚力係数」を大きめの{K['CLMAX']:g}にしているのは、フラップを出したときを考えているからです（数字は設定）。</p>
<p>同じガイドブックには、世界初の総2階建て旅客機の例として、全長{JX['a380_len']}m、つばさのはしからはしまで{JX['a380_span']}m、最大離陸重量{JX['a380_mtow']}トン、乗客定員{JX['a380_seat']}人という数字がのっています。このページの座席数のいちばん上（{LIM['seats'][1]}席）は、この乗客定員と同じにしました。また、短い距離で離着陸できる実験機「飛鳥」は、着陸距離{JX['asuka_ld']}m、離陸距離{JX['asuka_to']}mだったと紹介されています。</p>

<h2>日本に空港はいくつある？</h2>
<p><b>{AP_N}です</b>（国土交通省 航空局「空港一覧」令和8年9月1日現在。ヘリポートと非公共用飛行場はのぞく）。空港は、だれが作って管理するかで、次のように分けられています。</p>
{ap_table()}
<p>会社管理空港・国管理空港・特定地方管理空港を合わせた28が「拠点空港」です。</p>

<h2>滑走路の長さの例</h2>
<p>国土交通省 航空局の資料（国が管理する空港の「空港概況」）にある、滑走路の長さと幅です。東京国際空港（羽田）には4本の滑走路があり、いちばん長いC滑走路は3,360mです。</p>
{rwy_table()}
<p>同じ資料によると、滑走路は少しずつのばされてきました。たとえば稚内空港は、昭和35年に1,200mで使いはじめ、1,800m、2,000mとのばして、平成21年に2,200mになりました。国土交通省 航空局の基準では、滑走路の長さは、使うと考えられる飛行機の性能に、標高・気温・滑走路のかたむきなどの土地の条件を加えて決めることになっています。</p>

<h2>滑走路の番号（方位）の決め方</h2>
<p><b>滑走路の番号は、滑走路の向き（方位）を表しています。</b>JAXAは「飛行機を無線で誘導する時の東西南北を表しています。真北を36として時計回りに方角を数字で示しています。東は09、南は18、西は27となります」と説明しています。</p>
<ul>
<li>国土交通省 航空局「陸上空港の施設の設置基準と解説」では、番号（指示標識の数字）は、<b>進入方向から見た滑走路の方位を、磁北から右まわりに測ったものの10分の1（小数点以下第1位を四捨五入）の整数</b>とし、1けたのときは前に0をつける、と決められています。</li>
<li>たとえば、磁北から右まわりに164度の向きなら、164 ÷ 10 ＝ 16.4 → <b>16</b>。反対がわから入るときは、180度ちがう344度なので <b>34</b> です（計算の例はこのページで作りました）。1本の滑走路には、両はしにちがう番号が書かれます。</li>
<li>同じ向きの滑走路がならんでいる（平行滑走路の）ときは、進入方向に向かって左から、2本なら L・R、3本なら L・C・R の文字をつけます（同じ基準）。</li>
<li>近くの空港の滑走路と同じ数字になるときは、1を足すか引くかした数字にする、という決まりもあります（同じ基準）。</li>
</ul>

<h2>風向きと滑走路の向き</h2>
<p>NASA（アメリカ航空宇宙局）のグレン研究センターは、「飛行機はいつも、風に向かって離陸・着陸しようとする」と説明しています。揚力を生むのは、地面に対する速さではなく、<b>空気に対する速さ</b>だからです。空気に対する速さは、地面に対する速さと風の速さの差で決まります。</p>
<ul>
<li>向かい風があると、地面に対しておそい速さでも、空気に対する速さは大きくなります。そのぶん、短い滑走でうき上がれます。</li>
<li>このシミュレーターで、風を強くして、滑走路と同じ向きにしてみてください。必要な滑走路の長さが短くなります。</li>
<li>風を滑走路の真横からにして強くすると、「横風が強すぎます」と出て、使えなくなります。向きのちがう滑走路をもう1本作ると、どの風向きでも使える空港になります。</li>
<li>国土交通省 航空局の基準では、風向きを知らせる「風向指示器」（ふき流し）を、すべての空港に置くことになっています。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="kk-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>飛行機の重さ・係数・燃料の使い方は設定（めやす）です。気温や空港の高さ、滑走路のぬれ方、上昇や降下に使う燃料、上空の風は入れていません。</li>
<li>「必要な滑走路の長さ」は、走る距離によゆうの倍率をかけただけのものです。本当は、離陸をとちゅうでやめるときの距離や、着陸の距離など、いくつもの条件で決められます。</li>
<li>滑走路の向きは、横（09・27）と、たて（18・36）の2つだけです。ななめの滑走路は作れません。</li>
<li>来る飛行機は、全部あなたが作った1種類です。本当の空港には、大きさのちがう飛行機が来ます。</li>
<li>お金（建てる費用や着陸料）、音、夜の決まり、天気（雨・雪・きり）、荷物や貨物、バスや電車は入れていません。</li>
<li>実在の空港・航空会社・機体をまねたものではありません。絵は、ふんいきを伝えるための表現です。</li>
</ul>

<h2>まとめ：空港は「滑走路の長さ・ゲートの数・風向き」で決まる</h2>
<p>大きい飛行機を飛ばすには、長い滑走路がいります。便をふやすには、ゲートと、そこまでの誘導路がいります。そして、風に向かって離着陸できるように、滑走路の向きを考えます。日本には{AP_N}の空港があります。飛行機に乗るときや、空港の地図を見るときに、滑走路の番号や、ゲートのならび方を、ぜひ見てみてください。</p>
"""

REFS = [
    f'国土交通省 航空局「空港一覧」（令和8年9月1日現在） <a href="{U["list"]}" target="_blank" rel="noopener">{U["list"]}</a> '
    f'（空港の数{AP_N}＝会社管理空港4・国管理空港19・特定地方管理空港5・地方管理空港54・その他の空港7・共用空港8。ヘリポート・非公共用飛行場をのぞく）',
    f'国土交通省 航空局 国管理空港の資料「空港概況」（東京国際空港・新千歳空港・稚内空港・釧路空港・函館空港・仙台空港・新潟空港・広島空港・高松空港・鹿児島空港・那覇空港 ほか） <a href="{U["gaikyo"]}" target="_blank" rel="noopener">{U["gaikyo"]}</a> '
    '（滑走路の長さ×幅、稚内空港の滑走路をのばした年）',
    f'国土交通省 航空局「陸上空港の施設の設置基準と解説」（平成31年3月） <a href="{U["kijun"]}" target="_blank" rel="noopener">{U["kijun"]}</a> '
    '（3.1.2 滑走路の長さ／3.12.3 滑走路標識：指示標識の数字は磁北から右まわりに測った方位の10分の1・平行滑走路のL・C・R／3.12.7 風向指示器はすべての空港に設置）',
    f'JAXA（宇宙航空研究開発機構）広報部「航空機ガイドブック」（2025年7月1日発行） <a href="{U["guide"]}" target="_blank" rel="noopener">{U["guide"]}</a> '
    f'（揚力のしくみ、4つの力、フラップ、離陸のとき時速{JX["v_to"]}km、水平飛行は高度およそ1万m・時速{JX["v_cr"]}km、つばさの中が燃料タンク、航行灯は左が赤・右が緑・尾翼が白、総2階建て旅客機の全長・乗客定員、実験機「飛鳥」の離着陸距離、滑走路の数字）',
    f'JAXA ファン!ファン!JAXA!「滑走路に書かれている数字は何を意味しているのですか？」 <a href="{U["faq"]}" target="_blank" rel="noopener">{U["faq"]}</a>',
    f'NASA Glenn Research Center「Lift Equation」 <a href="{U["lift"]}" target="_blank" rel="noopener">{U["lift"]}</a> （揚力の式。揚力は空気の密度・速さの2乗・つばさの面積・揚力係数で決まる）',
    f'NASA Glenn Research Center「Relative Velocity」 <a href="{U["relv"]}" target="_blank" rel="noopener">{U["relv"]}</a> （空気に対する速さは、地面に対する速さと風の速さの差。飛行機は風に向かって離着陸しようとする）',
    f'NASA Glenn Research Center「Range – Constant Velocity」 <a href="{U["rng"]}" target="_blank" rel="noopener">{U["rng"]}</a> （飛べる距離＝速さ×飛んでいられる時間。巡航では揚力＝重さ、推力＝抗力）',
    f'NASA Glenn Research Center「Earth Atmosphere Equation – Metric」 <a href="{U["atmos"]}" target="_blank" rel="noopener">{U["atmos"]}</a> '
    f'（大気モデルの式。高さ0mを入れると、気温15.04℃・気圧101.29kPa。密度 ＝ 101.29 ÷（0.2869 ×（15.04＋273.1））＝ 約{RHO_NASA:.3f}kg/m³ は、この式からこのページで計算）',
    "滑走路の長さをマス数になおした値、番号の計算の例（164度→16・344度→34）、はじめの飛行機の計算結果は、このページで計算したものです。",
    "飛行機の重さ・係数・燃料の使い方、1マスの長さ、便の数、ゲートにいる時間、横風の上限、お客さんの数、待ち時間、人気度の式は、このページで決めた設定（めやす）です。実在の飛行機・空港の数字ではありません。",
]

STAGE = r"""
<style>
.panel h2.kk-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.kk-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#e0f2fe;border:1.5px solid #7dd3fc;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.kk-req b{color:#075985;font-size:12.5px;white-space:nowrap}
.kk-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.kk-about{font-size:13px;color:var(--ink-2);background:#f0f9ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7}
.kk-tabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0 0 14px}
.kk-tabs button{border:2px solid #bae6fd;background:#fff;border-radius:14px;padding:12px 8px;font:inherit;font-size:15px;font-weight:800;cursor:pointer;color:#075985;min-height:50px;line-height:1.35}
.kk-tabs button.on{background:#0284c7;border-color:#0284c7;color:#fff}
.kk-cv{display:block;width:100%;border-radius:14px;border:1px solid #bae6fd;background:#dbeafe}
#kkPlane{aspect-ratio:16/10}
#kkLift{aspect-ratio:16/8;background:#fff}
#kkCv{touch-action:manipulation;cursor:pointer;aspect-ratio:12/11;background:#86c988}
#kkHist{aspect-ratio:16/6;background:#fff}
.kk-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.kk-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.kk-ctrl .btn{width:auto;padding:11px 16px;min-height:44px}
.kk-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.kk-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 12px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.kk-chips button.on{background:#e0f2fe;border-color:#0284c7;color:#075985}
.kk-chips button i{display:inline-block;width:14px;height:14px;border-radius:50%;vertical-align:-2px;margin-right:4px;border:1px solid rgba(0,0,0,.2)}
.kk-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);flex:0 0 100%}
.kk-slider{margin-top:12px}
.kk-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.kk-slider label b{font-size:19px;color:#0369a1;font-variant-numeric:tabular-nums;text-align:right}
.kk-slider input[type=range]{width:100%;height:34px;accent-color:#0284c7}
.kk-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:12px 0}
.kk-sum div{background:#e0f2fe;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.kk-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.kk-sum b{display:block;font-size:17px;color:#0c4a6e;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.kk-sum b.kk-star{color:#d97706}
.kk-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.kk-note{font-size:13.5px;color:var(--ink);background:#e0f2fe;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7}
.kk-note.ng{background:#fee2e2;color:#7f1d1d}
.kk-tool{font-size:13px;line-height:1.6;margin:8px 0 0;color:var(--ink)}
.kk-name{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 4px}
.kk-name label{font-weight:800;font-size:14px}
.kk-name input{flex:1 1 180px;min-width:0;font:inherit;font-size:16px;padding:10px 12px;border:1.5px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}
.kk-bars{margin:10px 0 0;padding:0;list-style:none}
.kk-bars li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;font-size:12.5px;padding:5px 0;align-items:center}
.kk-bars li b{font-variant-numeric:tabular-nums}
.kk-bars .bar{grid-column:1/-1;height:10px;border-radius:6px;background:#f1f5f9;overflow:hidden}
.kk-bars .bar u{display:block;height:100%;border-radius:6px;background:#94a3b8;text-decoration:none}
.kk-bars li.me .bar u{background:linear-gradient(90deg,#38bdf8,#0284c7)}
.kk-bars li.ap .bar u{background:linear-gradient(90deg,#86efac,#16a34a)}
.kk-bars li.ng .bar u{background:linear-gradient(90deg,#fca5a5,#dc2626)}
.kk-tbl{overflow-x:auto;margin-top:10px}
.kk-tbl table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:280px}
.kk-tbl th,.kk-tbl td{border:1px solid var(--line);padding:6px 8px;text-align:center}
.kk-tbl th{background:#f0f9ff}
.kk-tbl td:first-child{text-align:left}
.kk-end{background:linear-gradient(135deg,#e0f2fe,#dcfce7);border:1px solid #bae6fd;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.kk-end b{color:#0369a1}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.kk-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.kk-quiz summary{cursor:pointer;font-weight:700}
.kk-quiz p{margin:8px 0 2px}
@media (max-width:760px){.kk-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#kkPlane{aspect-ratio:4/3}#kkLift{aspect-ratio:4/3}#kkHist{aspect-ratio:16/10}.kk-sum b{font-size:15.5px}.kk-ctrl .btn{padding:11px 13px}.kk-slider label b{font-size:16.5px}.kk-chips button{padding:8px 10px}.kk-tabs button{font-size:13.5px;padding:10px 4px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="kk-tabs" role="tablist" aria-label="画面を切りかえる">
      <button type="button" id="tabP" role="tab">✈ ① 飛行機を作る</button>
      <button type="button" id="tabA" role="tab">🛬 ② 空港を作る</button>
    </div>

    <div id="pnlP">
      <canvas class="kk-cv" id="kkPlane" aria-label="上から見た、あなたの飛行機。つばさの大きさ・エンジンの数・機体の大きさ・色が、えらんだとおりに変わります"></canvas>
      <div class="kk-chips" id="kkCol" role="group" aria-label="色をえらぶ"><span class="kk-lab">🎨 色</span></div>
      <div class="kk-slider">
        <label for="kkWing"><span>🪽 つばさの大きさ（面積）</span><b id="kkWingV"></b></label>
        <input type="range" id="kkWing" aria-label="つばさの面積">
      </div>
      <div class="kk-chips" id="kkEng" role="group" aria-label="エンジンの数"><span class="kk-lab">🔥 エンジンの数</span></div>
      <div class="kk-slider">
        <label for="kkPow"><span>💪 エンジン1つの力（推力）</span><b id="kkPowV"></b></label>
        <input type="range" id="kkPow" aria-label="エンジン1つの推力">
      </div>
      <div class="kk-slider">
        <label for="kkSeat"><span>💺 機体の大きさ（座席の数）</span><b id="kkSeatV"></b></label>
        <input type="range" id="kkSeat" aria-label="座席の数">
      </div>
      <div class="kk-sum">
        <div><span>重さ（離陸のとき）</span><b id="pMass"></b><small id="pMassS"></small></div>
        <div><span>離陸の速さ</span><b id="pVlo"></b><small id="pVloS"></small></div>
        <div><span>必要な滑走路の長さ</span><b id="pNeed"></b><small id="pNeedS"></small></div>
        <div><span>飛べる距離（めやす）</span><b id="pRange"></b><small id="pRangeS"></small></div>
      </div>
      <p class="kk-note" id="pNote" aria-live="polite"></p>

      <h2 class="kk-h">速さと揚力（ようりょく）</h2>
      <canvas class="kk-cv" id="kkLift" aria-label="速さと揚力のグラフ。速くなるほど揚力が大きくなり、重さの線をこえると、うき上がります"></canvas>
      <p class="kk-hint">揚力 L ＝ ½ × ρ × V² × S × C<sub>L</sub>。速さVが2倍になると、揚力は4倍になります。揚力が重さをこえると、うき上がります（係数は設定・めやす）。</p>

      <h2 class="kk-h">滑走路の長さくらべ</h2>
      <ul class="kk-bars" id="kkBars"></ul>
      <p class="kk-hint">日本の空港の滑走路の長さは、国土交通省 航空局の資料の数字です。「必要な滑走路の長さ」は、このページの式で計算しためやすです。</p>
      <div class="kk-ctrl"><button class="btn btn-primary" id="kkGoA" type="button">この飛行機で、空港を作る →</button></div>
    </div>

    <div id="pnlA" hidden>
      <div class="kk-name"><label for="kkName">🏷 空港の名前</label><input type="text" id="kkName" maxlength="16" placeholder="例：ひまわり空港" autocomplete="off" enterkeyhint="done"></div>
      <p class="kk-hint" style="margin-top:2px">名前は、この端末の中だけに保存されます（どこにも送りません）。</p>
      <div class="kk-sum">
        <div><span>人気度</span><b class="kk-star" id="sPop"></b><small id="sPopS"></small></div>
        <div><span>1日の便数</span><b id="sFl"></b><small id="sFlS"></small></div>
        <div><span>お客さんの数</span><b id="sPax"></b><small id="sPaxS"></small></div>
        <div><span>待ち時間</span><b id="sWait"></b><small id="sWaitS"></small></div>
      </div>
      <canvas class="kk-cv" id="kkCv" aria-label="上から見た空港。マス目に滑走路・誘導路・ターミナル・ゲートなどがならび、飛行機が着陸して、ゲートへ行き、また離陸します"></canvas>
      <p class="kk-note" id="aNote" aria-live="polite"></p>
      <p class="kk-hint">下のパレットで置くものをえらんで、<b>マス目をタップ</b>すると置けます。同じものをもう一度タップすると消えます。<b>滑走路</b>は2マス以上まっすぐに、<b>ゲート</b>は<b>ターミナル</b>のとなりに置き、滑走路とゲートを<b>誘導路</b>でつなげてください。</p>
      <div class="kk-chips" id="kkTools" role="group" aria-label="置くものをえらぶ"></div>
      <p class="kk-tool" id="kkToolInfo"></p>

      <div class="kk-ctrl">
        <button class="btn btn-primary" id="kkPlay" type="button">▶ 開港する</button>
        <button class="btn btn-ghost" id="kkD1" type="button">＋1日</button>
        <button class="btn btn-ghost" id="kkD7" type="button">＋7日</button>
      </div>
      <div class="kk-chips" id="kkSpeed"><button type="button" data-v="1.2">ゆっくり</button><button type="button" data-v="3">ふつう</button><button type="button" data-v="12">はやい</button><button type="button" data-v="60">とてもはやい</button></div>

      <div class="kk-chips" id="kkWd" role="group" aria-label="風向き"><span class="kk-lab">🌬 風向き（風がふいてくる方位）</span></div>
      <div class="kk-slider">
        <label for="kkWs"><span>風の強さ</span><b id="kkWsV"></b></label>
        <input type="range" id="kkWs" min="0" max="18" step="1" aria-label="風の強さ">
      </div>
      <div class="kk-ctrl">
        <button class="btn btn-ghost" id="kkGoP" type="button">← 飛行機を作り直す</button>
        <button class="btn btn-ghost" id="kkClear" type="button">🧹 ぜんぶ消す</button>
        <button class="btn btn-ghost" id="kkRe" type="button">↩ はじめから</button>
      </div>

      <h2 class="kk-h">人気度のうちわけ</h2>
      <div class="kk-tbl" id="kkBreak"></div>
      <p class="kk-hint">人気度は100点満点。★は20点で1つです。「1日ためした結果」は、今の空港・飛行機・風で1日動かしたときの数字です。式は下の解説に全部のせています（このページで決めた設定・めやす）。</p>

      <h2 class="kk-h">これまでの記録（便数と人気度）</h2>
      <canvas class="kk-cv" id="kkHist" aria-label="日ごとの便数のぼうグラフと、人気度の折れ線グラフ"></canvas>
    </div>

    <div class="kk-end" id="kkEnd"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, PI = Math.PI;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const fmt = n => Math.round(n).toLocaleString('ja-JP');

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = /*CFG*/;
  const K = CFG.k, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, LIM = CFG.lim;
  const TY = {}; CFG.ty.forEach(t => { TY[t.id] = t; });
  const KEY = 'shimulabo-kuukou-tsukuru-v1';
  const WDN = ['北', '北東', '東', '南東', '南', '南西', '西', '北西'];
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }
  const cc = c => [c % COLS + .5, ((c / COLS) | 0) + .5];

  // ---------- 状態 ----------
  const st = { tab: 'plane', p: Object.assign({}, CFG.p0), g: [], name: '', wd: 6, ws: 4, dayNo: 0, pop: K.POP0, hist: [], seed: 1218, tool: 'rw', play: !RM, speed: 3 };
  let A = null, P = null, TR = null, D = null, dirty = true, acc = 0, TT = 0, last = 0, domKey = '', hover = -1, fx = [];
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); return g; }
  function fixPlane(o) {
    const q = Object.assign({}, CFG.p0, o || {}), r = (v, k) => { const [a, b, s] = LIM[k]; v = +v; if (!isFinite(v)) v = CFG.p0[k]; return clamp(Math.round(v / s) * s, a, b); };
    return { wing: r(q.wing, 'wing'), eng: clamp(Math.round(+q.eng) || 2, 1, 4), pow: r(q.pow, 'pow'), seats: r(q.seats, 'seats'), col: clamp((+q.col) | 0, 0, CFG.pcol.length - 1) };
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify({ v: 1, p: st.p, g: st.g, name: st.name, wd: st.wd, ws: st.ws, dayNo: st.dayNo, pop: st.pop, hist: st.hist.slice(-60), seed: st.seed })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.p = fixPlane(o.p); st.name = String(o.name || '').slice(0, 16);
      st.wd = clamp((+o.wd) | 0, 0, 7); st.ws = clamp(Math.round(+o.ws) || 0, 0, 18); st.dayNo = Math.max(0, o.dayNo | 0); st.pop = clamp(+o.pop || K.POP0, 0, 100);
      st.hist = Array.isArray(o.hist) ? o.hist.filter(h => h && isFinite(h.n) && isFinite(h.pop)).slice(-60) : []; st.seed = (o.seed | 0) || 1218; return true;
    } catch (_) { return false; }
  }

  // ---------- ① 飛行機の計算（式は解説にのせているものと同じ） ----------
  function calcPlane(p) {
    const T = p.eng * p.pow * 1000, empty = K.M0 + K.M_SEAT * p.seats + K.M_WING * p.wing + K.M_ENG * T / 1000, pax = K.M_PAX * p.seats, fuel = K.FUEL_S * p.wing;
    const m = empty + pax + fuel, W = m * K.G;
    const vs = Math.sqrt(2 * W / (K.RHO * p.wing * K.CLMAX)), vlo = K.VLO * vs;      // 揚力 L=½ρV²S·C_L が重さと同じになる速さ（失速の速さ）→ その1.2倍で離陸
    const a = K.ETA * T / m - K.MU * K.G, ok = a > .05;
    const rollAt = hw => ok ? Math.pow(Math.max(vlo - hw, 0), 2) / (2 * a) : Infinity, needAt = hw => rollAt(hw) * K.SAFE;
    const Dg = (m - fuel / 2) * K.G / K.LD, burn = K.TSFC * Dg, hours = fuel * K.FUEL_USE / burn / 3600, range = K.VCRUISE * hours * 3.6;
    const clLo = K.CLMAX / (K.VLO * K.VLO), liftAt = v => .5 * K.RHO * v * v * p.wing * clLo;   // 離陸のときの揚力係数（離陸の速さで揚力＝重さ）
    return { T, empty, pax, fuel, m, W, vs, vlo, a, ok, roll: rollAt(0), need: needAt(0), rollAt, needAt, D: Dg, burn, hours, range, liftAt };
  }

  // ---------- ② 空港のつながりを調べる ----------
  const pass = t => t === 'tw' || t === 'apron';
  function field(c) {   // マス c から、誘導路・駐機場を通って行けるマスまでの歩数
    if (A.fc[c]) return A.fc[c];
    const d = new Int16Array(NC).fill(-1), par = new Int16Array(NC).fill(-1), q = [c]; d[c] = 0;
    for (let i = 0; i < q.length; i++) { const u = q[i]; for (const n of NB[u]) if (d[n] < 0 && pass(st.g[n])) { d[n] = d[u] + 1; par[n] = u; q.push(n); } }
    return (A.fc[c] = { d, par });
  }
  function chain(f, from, to) { const a = [from]; let c = from, k = 0; while (c !== to && k++ < NC) { c = f.par[c]; if (c < 0) return null; a.push(c); } return a; }
  function route(ri, c) {   // 滑走路 ri からマス c までの道 [滑走路のマス, …, c]
    const key = ri + ':' + c; if (key in A.rc) return A.rc[key];
    const f = field(c); let best = null, bc = 1e9;
    for (const rcl of A.R[ri].cells) for (const n of NB[rcl]) { if (st.g[n] === 'rw') continue; const cost = n === c ? 0 : (pass(st.g[n]) ? f.d[n] : -1); if (cost >= 0 && cost < bc) { bc = cost; best = [rcl, n]; } }
    let path = null; if (best) { const ch = chain(f, best[1], c); if (ch) path = [best[0]].concat(ch); }
    return (A.rc[key] = path);
  }
  function windOn(r, wd, ws) {   // 滑走路にそった風と、横からの風
    const th = wd * PI / 4, e = ws * Math.sin(th), n = ws * Math.cos(th);   // 東から・北からふく分
    if (r.dir === 'h') return { head: Math.abs(e), cross: Math.abs(n), fwd: e >= -1e-9, num: e >= -1e-9 ? '09' : '27' };
    return { head: Math.abs(n), cross: Math.abs(e), fwd: n < -1e-9, num: n < -1e-9 ? '18' : '36' };
  }
  function analyze() {
    const g = st.g, R = []; P = calcPlane(st.p);
    for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS;) { if (g[y * COLS + x] !== 'rw') { x++; continue; } const cs = []; while (x < COLS && g[y * COLS + x] === 'rw') cs.push(y * COLS + x++); if (cs.length >= 2) R.push({ dir: 'h', cells: cs }); }
    for (let x = 0; x < COLS; x++) for (let y = 0; y < ROWS;) { if (g[y * COLS + x] !== 'rw') { y++; continue; } const cs = []; while (y < ROWS && g[y * COLS + x] === 'rw') cs.push(COLS * y++ + x); if (cs.length >= 2) R.push({ dir: 'v', cells: cs }); }
    const inR = new Uint8Array(NC), cnt = {}; CFG.ty.forEach(t => { cnt[t.id] = 0; });
    R.forEach((r, i) => { r.len = r.cells.length * K.CELL; r.x = []; R.forEach((q, j) => { if (j !== i && q.cells.some(c => r.cells.includes(c))) r.x.push(j); }); r.cells.forEach(c => { inR[c] = 1; }); });
    const gates = [], badGates = [], aprons = [];
    for (let c = 0; c < NC; c++) { const t = g[c]; if (!t) continue; cnt[t]++; if (t === 'gate') (NB[c].some(n => g[n] === 'term') ? gates : badGates).push(c); if (t === 'apron') aprons.push(c); }
    A = { R, inR, cnt, gates, badGates, aprons, fc: {}, rc: {} };
    R.forEach((r, i) => {
      r.gates = gates.filter(c => route(i, c)); r.link = r.gates.length > 0;
      const w = windOn(r, st.wd, st.ws); Object.assign(r, w); r.ord = w.fwd ? r.cells.slice() : r.cells.slice().reverse(); r.need = P.needAt(w.head);
      r.fit = r.len >= r.need; r.xok = w.cross <= K.XW + 1e-9; r.use = r.link && r.fit && r.xok && cnt.tower > 0;
    });
    A.useIdx = R.map((r, i) => i).filter(i => R[i].use).sort((a, b) => R[a].cross - R[b].cross || R[b].len - R[a].len);
    A.open = A.useIdx.length > 0; A.maxLen = R.reduce((m, r) => Math.max(m, r.len), 0);
    let wok = 0; for (let d = 0; d < 8; d++) if (cnt.tower > 0 && R.some(r => { const w = windOn(r, d, K.WIND_TEST); return r.link && w.cross <= K.XW + 1e-9 && r.len >= P.needAt(w.head); })) wok++;
    A.windOK = wok;
    // 足りないもののメッセージ
    const m = [];
    if (!P.ok) m.push('✈ エンジンの力が足りなくて、飛行機が走り出せません。「① 飛行機を作る」でエンジンを強くしてください。');
    else if (!cnt.tower) m.push('🗼 管制塔を1つ置いてください。管制塔がないと、開港できません。');
    else if (!R.length) m.push('🛫 滑走路を2マス以上、まっすぐ（横か、たて）にならべてください。');
    else if (!gates.length) m.push(badGates.length ? '🚪 搭乗口（ゲート）のとなりに、ターミナルを置いてください。' : '🚪 搭乗口（ゲート）を、ターミナルのとなりに置いてください。');
    else if (!R.some(r => r.link)) m.push('🟡 滑走路とゲートを、誘導路でつなげてください。');
    else if (!R.some(r => r.link && r.fit)) { const r = R.filter(q => q.link).sort((a, b) => (a.need - a.len) - (b.need - b.len))[0]; m.push(`📏 滑走路が短くて、あなたの飛行機は使えません。必要な長さは${fmt(r.need)}m、今は${fmt(r.len)}m。あと${Math.ceil((r.need - r.len) / K.CELL)}マスのばすか、飛行機を作り直してください。`); }
    else if (!A.open) m.push(`🌬 横風が強すぎます（${WDN[st.wd]}の風 ${st.ws}m/s。横風の上限は${K.XW}m/s）。風向きを変えるか、向きのちがう滑走路を作ってください。`);
    A.err = m[0] || '';
  }

  // ---------- 1日の動き（0.25分きざみ） ----------
  const wantN = () => Math.round(K.F0 + K.F1 * st.pop);
  function newDay(seed, N) {
    const r = rng(seed), sched = []; for (let i = 0; i < N; i++) sched.push((i + .15 + .7 * r()) * K.ARR_WIN / N);
    return { t: 0, r, sched, si: 0, pl: [], busy: A.R.map(() => 0), res: {}, N, done: 0, div: 0, cancel: 0, waitSum: 0, id: 1, over: false, land: 0 };
  }
  function mkLeg(pts, v) { const d = [0]; for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return { pts, d, len: d[d.length - 1], u: 0, v }; }
  function legPos(p) {
    const l = p.leg, u = clamp(l.u, 0, l.len); let i = 1; while (i < l.d.length - 1 && l.d[i] < u) i++;
    const a = l.pts[i - 1], b = l.pts[i] || a, seg = (l.d[i] - l.d[i - 1]) || 0, t = seg ? clamp((u - l.d[i - 1]) / seg, 0, 1) : 0;
    if (seg > 1e-6) p.ang = Math.atan2(b[1] - a[1], b[0] - a[0]); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
  }
  const rwFree = (Dd, ri) => !Dd.busy[ri] && A.R[ri].x.every(j => !Dd.busy[j]);
  function findSpot(Dd, ri) {
    let best = null; for (const c of A.R[ri].gates) { if (Dd.res[c]) continue; const p = route(ri, c); if (p && (!best || p.length < best.path.length)) best = { c, path: p, kind: 'gate' }; }
    if (best) return best;
    for (const c of A.aprons) { if (Dd.res[c]) continue; const p = route(ri, c); if (!p) continue; if (!A.gates.some(gc => field(gc).d[c] >= 0)) continue; if (!best || p.length < best.path.length) best = { c, path: p, kind: 'apron' }; }
    return best;
  }
  const turnTime = (Dd) => K.TURN0 + K.TURN_SEAT * st.p.seats + (A.cnt.fuel ? 0 : K.FUEL_T) + (Dd.r() < (A.cnt.hangar ? K.BREAK_P1 : K.BREAK_P0) ? K.BREAK_T : 0);
  function step(Dd, dt, live) {
    Dd.t += dt;
    while (Dd.si < Dd.sched.length && Dd.sched[Dd.si] <= Dd.t) { Dd.si++; if (!A.open) { Dd.cancel++; continue; } Dd.pl.push({ id: Dd.id++, s: 'hold', w: 0, ph: Dd.r() * TAU, ang: 0, alt: 1 }); }
    for (let i = Dd.pl.length - 1; i >= 0; i--) {
      const p = Dd.pl[i]; let gone = false;
      if (p.s === 'hold') {
        let ok = false;
        for (const ri of A.useIdx) {
          if (!rwFree(Dd, ri)) continue; const sp = findSpot(Dd, ri); if (!sp) continue;
          const r = A.R[ri], o = r.ord, a = cc(o[0]), b = cc(o[1]), dx = b[0] - a[0], dy = b[1] - a[1];
          Dd.busy[ri] = p.id; Dd.res[sp.c] = p.id; p.r = ri; p.dst = sp.c; p.kind = sp.kind; p.path = sp.path;
          p.leg = mkLeg([[a[0] - dx * 7, a[1] - dy * 7], a], K.APPR_V); p.s = 'appr'; ok = true; break;
        }
        if (!ok) { p.w += dt; if (p.w >= K.DIVERT || Dd.t >= K.DAY) { Dd.div++; gone = true; } }
      } else if (p.s === 'appr') {
        p.leg.u += p.leg.v * dt; p.alt = 1 - clamp(p.leg.u / p.leg.len, 0, 1);
        if (p.leg.u >= p.leg.len) {
          const o = A.R[p.r].ord, ei = o.indexOf(p.path[0]), mi = Math.min(o.length - 1, Math.ceil(o.length * .55)), end = Math.max(ei, mi), pts = [cc(o[0]), cc(o[end])]; if (end !== ei) pts.push(cc(o[ei]));
          p.leg = mkLeg(pts, K.ROLL_V); p.s = 'roll'; p.alt = 0; Dd.land++; if (live) { const q = cc(o[0]); fx.push({ x: q[0], y: q[1], t: TT, k: 'smoke' }); }
        }
      } else if (p.s === 'roll') {
        p.leg.u += p.leg.v * dt * (1 - .45 * clamp(p.leg.u / (p.leg.len || 1), 0, 1));
        if (p.leg.u >= p.leg.len - 1e-6) { if (Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0; p.leg = mkLeg(p.path.map(cc), K.TAXI_V); p.s = 'taxi'; }
      } else if (p.s === 'taxi') {
        p.leg.u += p.leg.v * dt;
        if (p.leg.u >= p.leg.len) { if (p.kind === 'gate') { p.s = 'gate'; p.tt = p.tt0 = turnTime(Dd); } else p.s = 'apw'; }
      } else if (p.s === 'apw') {
        p.w += dt; let best = null, bd = 1e9;
        for (const gc of A.gates) { if (Dd.res[gc]) continue; const f = field(gc); if (f.d[p.dst] >= 0 && f.d[p.dst] < bd) { bd = f.d[p.dst]; best = gc; } }
        if (best != null) { const ch = chain(field(best), p.dst, best); if (ch) { Dd.res[best] = p.id; delete Dd.res[p.dst]; p.dst = best; p.kind = 'gate'; p.leg = mkLeg(ch.map(cc), K.TAXI_V); p.s = 'taxi'; } }
      } else if (p.s === 'gate') {
        p.tt -= dt;
        if (p.tt <= 0) {
          let best = null; for (const ri of A.useIdx) { const pth = route(ri, p.dst); if (pth && (!best || pth.length < best.path.length)) best = { ri, path: pth }; }
          if (best) { const out = best.path.slice().reverse(); delete Dd.res[p.dst]; p.r = best.ri; p.rc = out[out.length - 1]; p.leg = mkLeg(out.slice(0, -1).map(cc), K.TAXI_V); p.s = 'taxo'; }
        }
      } else if (p.s === 'taxo') {
        p.leg.u += p.leg.v * dt; if (p.leg.u >= p.leg.len) p.s = 'rwq';
      } else if (p.s === 'rwq') {
        if (rwFree(Dd, p.r)) { Dd.busy[p.r] = p.id; const o = A.R[p.r].ord, pts = [legPos(p), cc(p.rc)]; if (p.rc !== o[0]) pts.push(cc(o[0])); p.leg = mkLeg(pts, K.TAXI_V * 1.5); p.s = 'line'; }
        else p.w += dt;
      } else if (p.s === 'line') {
        p.leg.u += p.leg.v * dt;
        if (p.leg.u >= p.leg.len) { const o = A.R[p.r].ord, a = cc(o[0]), b = cc(o[o.length - 1]), n = o.length - 1, dx = (b[0] - a[0]) / n, dy = (b[1] - a[1]) / n; p.leg = mkLeg([a, b, [b[0] + dx * 7, b[1] + dy * 7]], .8); p.rl = n; p.s = 'toff'; }
      } else if (p.s === 'toff') {
        p.leg.v = Math.min(7, p.leg.v + 2.4 * dt); p.leg.u += p.leg.v * dt; p.alt = clamp((p.leg.u - .6 * p.rl) / (p.leg.len - .6 * p.rl), 0, 1);
        if (p.leg.u >= p.rl && Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0;
        if (p.leg.u >= p.leg.len) { Dd.done++; Dd.waitSum += p.w; gone = true; }
      }
      if (gone) { if (Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0; Dd.pl.splice(i, 1); }
    }
    if ((Dd.t >= K.DAY && !Dd.pl.length && Dd.si >= Dd.sched.length) || Dd.t >= K.END) Dd.over = true;
  }
  function scoreOf(res) {
    const N = res.N, seats = st.p.seats, need = Math.max(1, N * 2 * seats * K.LOAD), c = A.cnt;
    const s = { done: K.S_DONE * (N ? res.done / N : 0), wait: res.done ? K.S_WAIT * clamp(1 - res.wait / K.W_MAX, 0, 1) : 0, tower: c.tower ? K.S_TW : 0, fuel: c.fuel ? K.S_FUEL : 0, hangar: c.hangar ? K.S_HANG : 0,
      term: K.S_TERM * Math.min(1, c.term * K.TERM_CAP / need), park: K.S_PARK * Math.min(1, c.park * K.PARK_CAP / need), wind: K.S_WIND * A.windOK / 8, size: A.open ? K.S_SIZE * Math.min(1, seats / K.SEAT_FULL) : 0 };
    s.total = s.done + s.wait + s.tower + s.fuel + s.hangar + s.term + s.park + s.wind + s.size; s.stars = s.total / 20; return s;
  }
  function result(Dd) {
    const n = Dd.done + Dd.div, res = { N: Dd.N, done: Dd.done, div: Dd.div, cancel: Dd.cancel + (Dd.N - Dd.done - Dd.div - Dd.cancel), wait: n ? (Dd.waitSum + Dd.div * K.DIVERT) / n : 0, pax: Math.round(Dd.done * 2 * st.p.seats * K.LOAD) };
    res.cancel = Math.max(0, Dd.N - Dd.done - Dd.div); res.score = scoreOf(res); res.pop = res.score.total; return res;
  }
  function simDay(seed, N) { const Dd = newDay(seed, N); let k = 0; while (!Dd.over && k++ < 8000) step(Dd, .25, false); return result(Dd); }
  const trial = () => simDay(st.seed * 7 + 1, wantN());
  function commit(res) { st.dayNo++; st.pop = clamp(res.pop, 0, 100); st.hist.push({ n: res.done, want: res.N, pop: +res.pop.toFixed(1), wait: +res.wait.toFixed(1), pax: res.pax }); if (st.hist.length > 60) st.hist.shift(); dirty = true; save(); }
  function sync() { analyze(); TR = trial(); dirty = false; D = null; acc = 0; domKey = ''; }
  function placeAt(c, type, force) {
    if (c < 0 || c >= NC) return false;
    if (type === 'erase') { if (!st.g[c]) return false; st.g[c] = ''; }
    else { if (!TY[type]) return false; if (st.g[c] === type) { if (force) return true; st.g[c] = ''; } else st.g[c] = type; }
    dirty = true; save(); return true;
  }
  function resetAll() { st.g = startGrid(); st.p = fixPlane(CFG.p0); st.name = ''; st.wd = 6; st.ws = 4; st.dayNo = 0; st.pop = K.POP0; st.hist = []; try { localStorage.removeItem(KEY); } catch (_) { } $('kkName').value = ''; dirty = true; domKey = ''; ctlSync(); }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function geom(p) { const q = Math.sqrt(p.seats / LIM.seats[1]), w = Math.sqrt(p.wing / LIM.wing[1]), e = Math.sqrt(p.pow / LIM.pow[1]); return { fl: .5 + .5 * q, fw: .062 + .075 * q, sp: .4 + .82 * w, cr: .1 + .13 * w, es: .024 + .034 * e }; }
  function engPos(p, G, L) {   // エンジンの位置（機首が +x）
    const sp = G.sp * L, cr = G.cr * L, hx = G.fl * L / 2, le = y => cr * .6 - Math.abs(y) / (sp / 2) * cr * .95 + G.es * L * .75, w = y => [le(y), y], tail = [-hx * .8, 0];
    if (p.eng === 1) return [tail]; if (p.eng === 2) return [w(-sp * .2), w(sp * .2)]; if (p.eng === 3) return [w(-sp * .2), w(sp * .2), tail];
    return [w(-sp * .15), w(-sp * .3), w(sp * .15), w(sp * .3)];
  }
  function planeBody(g, L, p, sil, glow) {
    const G = geom(p), fl = G.fl * L, fw = G.fw * L, sp = G.sp * L, cr = G.cr * L, hx = fl / 2, col = CFG.pcol[p.col][1], es = G.es * L;
    const fill = (c, s) => { g.fillStyle = sil ? '#000' : c; g.fill(); if (!sil && s) { g.strokeStyle = s; g.lineWidth = Math.max(.6, L * .008); g.stroke(); } };
    // エンジン（つばさの下にあるので先にかく。尾のエンジンは胴体の上）
    const eg = engPos(p, G, L), drawEng = ([ex, ey]) => {
      if (!sil && glow) { const gl = es * (2 + 3.5 * glow); const gr = g.createLinearGradient(ex - es * 1.3, 0, ex - es * 1.3 - gl, 0); gr.addColorStop(0, 'rgba(255,255,255,.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(ex - es * 1.3 - gl, ey - es * .35, gl, es * .7); }
      rr(g, ex - es * 1.3, ey - es * .5, es * 2.6, es, es * .45); fill('#475569', '#1e293b');
      if (!sil) { g.fillStyle = '#cbd5e1'; g.fillRect(ex + es * .95, ey - es * .5, es * .25, es); }
    };
    eg.filter(q => q[1] !== 0).forEach(drawEng);
    // 主翼
    g.beginPath(); g.moveTo(cr * .6, 0); g.lineTo(-cr * .35, -sp / 2); g.lineTo(-cr * .78, -sp / 2); g.lineTo(-cr * .5, 0); g.lineTo(-cr * .78, sp / 2); g.lineTo(-cr * .35, sp / 2); g.closePath(); fill('#e5ebf2', '#94a3b8');
    // 水平尾翼
    const tx = -hx * .86, ts = sp * .34, tc = cr * .5; g.beginPath(); g.moveTo(tx + tc * .7, 0); g.lineTo(tx - tc * .2, -ts / 2); g.lineTo(tx - tc * .6, -ts / 2); g.lineTo(tx - tc * .3, 0); g.lineTo(tx - tc * .6, ts / 2); g.lineTo(tx - tc * .2, ts / 2); g.closePath(); fill('#e5ebf2', '#94a3b8');
    // 胴体
    g.beginPath(); g.moveTo(hx, 0); g.quadraticCurveTo(hx * .86, -fw / 2, hx * .6, -fw / 2); g.lineTo(-hx * .7, -fw / 2); g.quadraticCurveTo(-hx * .95, -fw * .3, -hx, 0); g.quadraticCurveTo(-hx * .95, fw * .3, -hx * .7, fw / 2); g.lineTo(hx * .6, fw / 2); g.quadraticCurveTo(hx * .86, fw / 2, hx, 0); g.closePath(); fill('#f8fafc', '#94a3b8');
    eg.filter(q => q[1] === 0).forEach(drawEng);
    if (sil) return;
    g.fillStyle = col; g.fillRect(-hx * .66, -fw * .1, hx * 1.3, fw * .2);                                     // 色の線
    g.beginPath(); g.moveTo(-hx * .6, 0); g.lineTo(-hx * .98, -fw * .16); g.lineTo(-hx * .98, fw * .16); g.closePath(); g.fill();   // 垂直尾翼（上から見ると細い）
    g.fillStyle = col; g.globalAlpha = .85; g.beginPath(); g.moveTo(-cr * .5, -sp / 2); g.lineTo(-cr * .35, -sp / 2); g.lineTo(-cr * .2, -sp * .42); g.lineTo(-cr * .42, -sp * .42); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(-cr * .5, sp / 2); g.lineTo(-cr * .35, sp / 2); g.lineTo(-cr * .2, sp * .42); g.lineTo(-cr * .42, sp * .42); g.closePath(); g.fill(); g.globalAlpha = 1;
    g.fillStyle = '#0f172a'; g.beginPath(); g.moveTo(hx * .9, -fw * .2); g.quadraticCurveTo(hx * .97, 0, hx * .9, fw * .2); g.lineTo(hx * .82, fw * .3); g.quadraticCurveTo(hx * .86, 0, hx * .82, -fw * .3); g.closePath(); g.fill();   // 操縦席のまど
    if (L > 70) { g.fillStyle = 'rgba(30,41,59,.55)'; const n = Math.round(6 + 26 * Math.sqrt(p.seats / LIM.seats[1])); for (let i = 0; i < n; i++) { const x = lerp(-hx * .6, hx * .7, i / (n - 1)); g.fillRect(x, -fw * .36, L * .006 + .6, L * .006 + .6); g.fillRect(x, fw * .36 - L * .006 - .6, L * .006 + .6, L * .006 + .6); } }
    // 航行灯：左のつばさが赤、右のつばさが緑、尾が白（JAXA「航空機ガイドブック」）
    const lr = Math.max(1, L * .013); g.fillStyle = '#ef4444'; g.beginPath(); g.arc(-cr * .45, -sp / 2, lr, 0, TAU); g.fill(); g.fillStyle = '#22c55e'; g.beginPath(); g.arc(-cr * .45, sp / 2, lr, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(-hx, 0, lr * .8, 0, TAU); g.fill();
  }
  function drawPlane(g, x, y, ang, L, p, alt, glow) {
    const sc = 1 + alt * .32;
    g.save(); g.translate(x + L * (.03 + alt * .22), y + L * (.04 + alt * .3)); g.rotate(ang); g.scale(sc * .97, sc * .97); g.globalAlpha = .24 - alt * .1; planeBody(g, L, p, true); g.restore();
    g.save(); g.translate(x, y); g.rotate(ang); g.scale(sc, sc); planeBody(g, L, p, false, glow); g.restore();
  }

  // --- ① 飛行機の画面 ---
  const CLOUD = (() => { const r = rng(77), a = []; for (let i = 0; i < 16; i++) a.push({ x: r(), y: r(), s: .5 + r(), v: .02 + r() * .05, k: r() < .3 }); return a; })();
  function drawBuilder() {
    const [W, Hh, g] = fit($('kkPlane')), t = RM ? 0 : TT;
    const sky = g.createLinearGradient(0, 0, 0, Hh); sky.addColorStop(0, '#0ea5e9'); sky.addColorStop(1, '#7dd3fc'); g.fillStyle = sky; g.fillRect(0, 0, W, Hh);
    CLOUD.forEach(c => {   // 下を流れる島と雲
      const x = ((c.x - t * c.v * (c.k ? .5 : 1)) % 1 + 1) % 1 * (W + 200) - 100, y = c.y * Hh, s = c.s * Math.min(W, Hh) * .16;
      if (c.k) { g.fillStyle = 'rgba(22,163,74,.55)'; g.beginPath(); g.ellipse(x, y, s * 1.3, s * .7, c.s, 0, TAU); g.fill(); g.fillStyle = 'rgba(250,204,21,.35)'; g.beginPath(); g.ellipse(x, y, s * 1.45, s * .82, c.s, 0, TAU); g.fill(); }
      else { g.fillStyle = 'rgba(255,255,255,.55)'; for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(x + (i - 1.5) * s * .55, y + Math.sin(i * 2.1 + c.s * 9) * s * .18, s * (.42 + .1 * Math.cos(i * 1.7 + c.s)), 0, TAU); g.fill(); } }
    });
    const G = geom(st.p), L = Math.min(W / Math.max(G.fl, .6) * .62, Hh / Math.max(G.sp, .5) * .6), bob = RM ? 0 : Math.sin(t * 1.3) * Hh * .012, glow = clamp(st.p.pow / LIM.pow[1], .12, 1) * (.8 + (RM ? 0 : .2 * Math.sin(t * 9)));
    // ひこうき雲
    if (P.ok) { const eg = engPos(st.p, G, L), cx = W * .54, cy = Hh * .52 + bob; eg.forEach(([ex, ey]) => { const gr = g.createLinearGradient(cx + ex, 0, 0, 0); gr.addColorStop(0, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, cy + ey - L * .008 - 1, cx + ex, L * .016 + 2); }); }
    drawPlane(g, W * .54, Hh * .52 + bob, 0, L, st.p, .55, glow);
    // ラベル
    g.font = `800 ${W < 420 ? 11.5 : 13.5}px ${FONT}`; const lab = `つばさ ${st.p.wing}m²・エンジン ${st.p.eng}つ × ${st.p.pow}kN・${st.p.seats}席`, tw = g.measureText(lab).width + 18;
    g.fillStyle = 'rgba(255,255,255,.88)'; rr(g, 8, 8, tw, 26, 13); g.fill(); g.fillStyle = '#0c4a6e'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(lab, 17, 21.5);
    if (st.name) { g.font = `700 ${W < 420 ? 11 : 12.5}px ${FONT}`; const s = `✈ ${st.name} の飛行機`, w2 = g.measureText(s).width + 18; g.fillStyle = 'rgba(12,74,110,.75)'; rr(g, 8, Hh - 34, w2, 26, 13); g.fill(); g.fillStyle = '#fff'; g.fillText(s, 17, Hh - 20.5); }
  }
  function drawLift() {
    const [W, Hh, g] = fit($('kkLift')); g.clearRect(0, 0, W, Hh);
    const sm = W < 420, ml = sm ? 40 : 52, mr = 12, mt = 16, mb = sm ? 34 : 38, pw = W - ml - mr, ph = Hh - mt - mb;
    g.font = `700 ${sm ? 10.5 : 12}px ${FONT}`; g.textBaseline = 'middle';
    if (!P.ok) { g.fillStyle = '#7f1d1d'; g.textAlign = 'center'; g.fillText('エンジンの力が足りなくて、走り出せません', W / 2, Hh / 2); return; }
    const vmax = P.vlo * 1.35, fmax = P.W * 1.9, X = v => ml + v / vmax * pw, Y = f => mt + ph - f / fmax * ph;
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.fillStyle = '#64748b';
    for (let i = 0; i <= 4; i++) { const f = fmax * i / 4, y = Y(f); g.beginPath(); g.moveTo(ml, y); g.lineTo(W - mr, y); g.stroke(); g.textAlign = 'right'; g.fillText(fmt(f / 1000), ml - 5, y); }
    for (let i = 0; i <= 4; i++) { const v = vmax * i / 4, x = X(v); g.textAlign = 'center'; g.fillText(fmt(v * 3.6), x, mt + ph + 11); }
    g.textAlign = 'center'; g.fillText('速さ（時速 km）', ml + pw / 2, Hh - 9); g.save(); g.translate(sm ? 9 : 11, mt + ph / 2); g.rotate(-PI / 2); g.fillText('力（kN）', 0, 0); g.restore();
    // 重さ
    g.strokeStyle = '#dc2626'; g.setLineDash([6, 4]); g.lineWidth = 2; g.beginPath(); g.moveTo(ml, Y(P.W)); g.lineTo(W - mr, Y(P.W)); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#dc2626'; g.textAlign = 'left'; g.fillText(`重さ ${fmt(P.W / 1000)}kN`, ml + 6, Y(P.W) - 10);
    // 揚力の曲線
    g.strokeStyle = '#0284c7'; g.lineWidth = 3; g.beginPath(); for (let i = 0; i <= 60; i++) { const v = vmax * i / 60, x = X(v), y = Y(Math.min(fmax, P.liftAt(v))); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    g.fillStyle = '#0284c7'; g.textAlign = 'right'; g.fillText('揚力', X(vmax * .98), Y(Math.min(fmax, P.liftAt(vmax * .98))) + 14);
    // 離陸の速さ
    g.strokeStyle = '#16a34a'; g.lineWidth = 1.5; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(X(P.vlo), mt); g.lineTo(X(P.vlo), mt + ph); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#15803d'; g.textAlign = 'center'; g.fillText(`ここで、うく（時速${fmt(P.vlo * 3.6)}km）`, clamp(X(P.vlo), ml + 80, W - mr - 80), mt + 8);
    // 動く点と、小さい飛行機
    const u = RM ? 1 : clamp((TT % 6) / 4.2, 0, 1), v = P.vlo * 1.2 * u * u * (3 - 2 * u), L = P.liftAt(v), up = clamp((L - P.W) / P.W, 0, .45);
    g.fillStyle = '#0284c7'; g.beginPath(); g.arc(X(v), Y(Math.min(fmax, L)), 6, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
    g.strokeStyle = '#94a3b8'; g.lineWidth = 3; g.beginPath(); g.moveTo(ml, mt + ph - 2); g.lineTo(W - mr, mt + ph - 2); g.stroke();
    drawPlane(g, X(v), mt + ph - 12 - up * ph * .5, -up * .5, sm ? 34 : 44, st.p, up * 1.4, .4);
  }

  // --- ② 空港の画面 ---
  const TUFT = (() => { const r = rng(5), a = []; for (let i = 0; i < 150; i++) a.push([r(), r(), r()]); return a; })();
  const CARC = ['#ef4444', '#3b82f6', '#f8fafc', '#facc15', '#1f2937', '#22c55e'];
  function drawTile(g, c, cs, t) {
    const x = (c % COLS) * cs, y = ((c / COLS) | 0) * cs, ty = st.g[c], r = rng(c * 97 + 3), cx = x + cs / 2, cy = y + cs / 2;
    const link = k => NB[c].filter(n => k.includes(st.g[n]));
    if (ty === 'rw') { g.fillStyle = A.inR[c] ? '#3b4252' : '#6b7280'; g.fillRect(x, y, cs + .5, cs + .5); if (!A.inR[c]) { g.fillStyle = '#fecaca'; g.font = `800 ${cs * .5}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('？', cx, cy); } return; }
    if (ty === 'tw' || ty === 'apron' || ty === 'gate') {
      g.fillStyle = ty === 'tw' ? '#8a93a3' : '#aeb6c2'; g.fillRect(x, y, cs + .5, cs + .5);
      g.strokeStyle = '#facc15'; g.lineWidth = Math.max(1, cs * .06); g.lineCap = 'round';
      const ns = link(['tw', 'apron', 'gate', 'rw']); ns.forEach(n => { const q = cc(n); g.beginPath(); g.moveTo(cx, cy); g.lineTo(lerp(cx, q[0] * cs, .5), lerp(cy, q[1] * cs, .5)); g.stroke(); });
      if (ty === 'apron') { g.strokeStyle = '#fff'; g.lineWidth = 1; g.setLineDash([3, 3]); g.strokeRect(x + cs * .12, y + cs * .12, cs * .76, cs * .76); g.setLineDash([]); }
      if (ty === 'gate') {
        const tm = NB[c].find(n => st.g[n] === 'term');
        if (tm != null) { const q = cc(tm); g.strokeStyle = '#e2e8f0'; g.lineWidth = cs * .2; g.lineCap = 'butt'; g.beginPath(); g.moveTo(lerp(cx, q[0] * cs, .28), lerp(cy, q[1] * cs, .28)); g.lineTo(lerp(cx, q[0] * cs, .55), lerp(cy, q[1] * cs, .55)); g.stroke(); g.strokeStyle = '#64748b'; g.lineWidth = 1; g.stroke(); }
        g.fillStyle = tm != null ? '#0ea5e9' : '#dc2626'; g.beginPath(); g.arc(x + cs * .2, y + cs * .2, cs * .15, 0, TAU); g.fill();
        g.fillStyle = '#fff'; g.font = `800 ${cs * .2}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(tm != null ? String(A.gates.indexOf(c) + 1) : '！', x + cs * .2, y + cs * .21);
      }
      return;
    }
    if (ty === 'term') {
      g.fillStyle = '#cbd5e1'; g.fillRect(x, y, cs + .5, cs + .5); const ns = link(['term']), pad = cs * .08;
      let x0 = x + pad, y0 = y + pad, x1 = x + cs - pad, y1 = y + cs - pad; ns.forEach(n => { if (n === c - 1) x0 = x; if (n === c + 1) x1 = x + cs + .5; if (n === c - COLS) y0 = y; if (n === c + COLS) y1 = y + cs + .5; });
      const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, '#38bdf8'); gr.addColorStop(1, '#0369a1'); g.fillStyle = gr; g.fillRect(x0, y0, x1 - x0, y1 - y0);
      g.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 0; i < 3; i++) g.fillRect(x + cs * (.2 + i * .23), y + cs * .22, cs * .13, cs * .56);
      return;
    }
    if (ty === 'tower') {
      g.fillStyle = '#d1d5db'; g.beginPath(); g.arc(cx, cy, cs * .4, 0, TAU); g.fill();
      if (!RM) { g.fillStyle = 'rgba(34,197,94,.3)'; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, cs * .95, t * 1.6, t * 1.6 + .7); g.closePath(); g.fill(); }
      g.fillStyle = '#f8fafc'; g.beginPath(); g.arc(cx, cy, cs * .3, 0, TAU); g.fill(); g.strokeStyle = '#475569'; g.lineWidth = 1.2; g.stroke();
      g.fillStyle = '#0f766e'; g.beginPath(); g.arc(cx, cy, cs * .19, 0, TAU); g.fill(); g.fillStyle = '#ef4444'; g.beginPath(); g.arc(cx, cy, cs * .06, 0, TAU); g.fill();
      return;
    }
    if (ty === 'hangar') {
      g.fillStyle = '#9ca3af'; g.fillRect(x, y, cs + .5, cs + .5); const gr = g.createLinearGradient(x, y, x, y + cs); gr.addColorStop(0, '#f1f5f9'); gr.addColorStop(.5, '#94a3b8'); gr.addColorStop(1, '#e2e8f0'); g.fillStyle = gr; rr(g, x + cs * .08, y + cs * .1, cs * .84, cs * .8, cs * .12); g.fill();
      g.strokeStyle = 'rgba(71,85,105,.5)'; g.lineWidth = 1; for (let i = 1; i < 5; i++) { g.beginPath(); g.moveTo(x + cs * .08, y + cs * (.1 + i * .16)); g.lineTo(x + cs * .92, y + cs * (.1 + i * .16)); g.stroke(); }
      g.fillStyle = '#334155'; g.font = `800 ${cs * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🔧', cx, cy);
      return;
    }
    if (ty === 'fuel') {
      g.fillStyle = '#a8a29e'; g.fillRect(x, y, cs + .5, cs + .5);
      [[.3, .32], [.7, .32], [.5, .7]].forEach(([a, b]) => { const gr = g.createRadialGradient(x + cs * (a - .06), y + cs * (b - .06), 1, x + cs * a, y + cs * b, cs * .2); gr.addColorStop(0, '#fff'); gr.addColorStop(1, '#cbd5e1'); g.fillStyle = gr; g.beginPath(); g.arc(x + cs * a, y + cs * b, cs * .19, 0, TAU); g.fill(); g.strokeStyle = '#78716c'; g.lineWidth = 1; g.stroke(); });
      g.fillStyle = '#ea580c'; g.fillRect(x + cs * .44, y + cs * .28, cs * .12, cs * .08);
      return;
    }
    if (ty === 'park') {
      g.fillStyle = '#57606f'; g.fillRect(x, y, cs + .5, cs + .5); g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 1;
      for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(x + cs * (.1 + i * .2), y + cs * .1); g.lineTo(x + cs * (.1 + i * .2), y + cs * .42); g.moveTo(x + cs * (.1 + i * .2), y + cs * .58); g.lineTo(x + cs * (.1 + i * .2), y + cs * .9); g.stroke(); }
      for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) if (r() < .72) { g.fillStyle = CARC[(r() * CARC.length) | 0]; rr(g, x + cs * (.13 + i * .2), y + cs * (j ? .62 : .14), cs * .14, cs * .25, 1.5); g.fill(); }
    }
  }
  function drawAir() {
    const c = $('kkCv'), w0 = c.clientWidth || 600, cs = w0 / COLS, [W, Hh, g] = fit(c, cs * ROWS), t = RM ? 0 : TT;
    // 草地
    g.fillStyle = '#7fc47f'; g.fillRect(0, 0, W, Hh);
    for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) if ((x + y) % 2) { g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(x * cs, y * cs, cs, cs); }
    g.fillStyle = 'rgba(21,128,61,.35)'; TUFT.forEach(([a, b, s]) => { g.fillRect(a * W, b * Hh, 1.5 + s * 2, 1.5 + s); });
    for (let i = 0; i < NC; i++) if (st.g[i]) drawTile(g, i, cs, t);
    // 滑走路のしるし（中心線・はしのしま・番号）
    A.R.forEach(r => {
      const a = cc(r.cells[0]), b = cc(r.cells[r.cells.length - 1]), h = r.dir === 'h';
      g.save(); g.strokeStyle = r.use ? '#fff' : 'rgba(255,255,255,.55)'; g.lineWidth = Math.max(1.2, cs * .07); g.setLineDash([cs * .32, cs * .22]);
      g.beginPath(); if (h) { g.moveTo((a[0] + .45) * cs, a[1] * cs); g.lineTo((b[0] - .45) * cs, b[1] * cs); } else { g.moveTo(a[0] * cs, (a[1] + .45) * cs); g.lineTo(b[0] * cs, (b[1] - .45) * cs); } g.stroke(); g.setLineDash([]);
      g.fillStyle = '#fff'; [[a, -1], [b, 1]].forEach(([q, s]) => { for (let i = 0; i < 4; i++) { const o = (-.33 + i * .22) * cs; if (h) g.fillRect((q[0] + s * .44) * cs - cs * .05, q[1] * cs + o - cs * .04, cs * .1, cs * .08); else g.fillRect(q[0] * cs + o - cs * .04, (q[1] + s * .44) * cs - cs * .05, cs * .08, cs * .1); } });
      g.font = `800 ${cs * .36}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';   // 番号は読みやすいように、まっすぐ書く（本物は進入する向きから読める向きに書かれている）
      const lab = (q, s, tx) => { g.save(); g.translate(h ? (q[0] + s * .12) * cs : q[0] * cs, h ? q[1] * cs : (q[1] + s * .12) * cs); g.fillStyle = (r.use && r.num === tx) ? '#fde047' : '#fff'; g.fillText(tx, 0, 0); g.restore(); };
      if (h) { lab(a, -1, '09'); lab(b, 1, '27'); } else { lab(a, -1, '18'); lab(b, 1, '36'); }
      if (!r.use) { g.fillStyle = 'rgba(220,38,38,.9)'; const m = cc(r.cells[(r.cells.length / 2) | 0]); g.font = `800 ${cs * .3}px ${FONT}`; g.fillText(!r.link ? 'つながっていない' : !r.fit ? '短い' : !r.xok ? '横風' : '', m[0] * cs, m[1] * cs - cs * .3); }
      g.restore();
    });
    if (hover >= 0) { g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 2; g.strokeRect((hover % COLS) * cs + 1, ((hover / COLS) | 0) * cs + 1, cs - 2, cs - 2); }
    // 風のすじ
    if (st.ws > 0 && !RM) { const th = st.wd * PI / 4, vx = -Math.sin(th), vy = Math.cos(th), n = 6 + st.ws; g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 1.2; for (let i = 0; i < n; i++) { const s = TUFT[i * 3], u = ((s[2] + t * (.05 + st.ws * .012)) % 1), x = ((s[0] + vx * u) % 1 + 1) % 1 * W, y = ((s[1] + vy * u) % 1 + 1) % 1 * Hh, l = cs * (.3 + st.ws * .03); g.globalAlpha = Math.sin(u * PI) * .7; g.beginPath(); g.moveTo(x, y); g.lineTo(x + vx * l, y + vy * l); g.stroke(); } g.globalAlpha = 1; }
    // 夕方〜夜の色と、滑走路のあかり
    const tm = D ? D.t : 0, dusk = clamp((tm - 690) / 180, 0, 1) * (D ? 1 : 0);
    if (dusk > 0) { g.fillStyle = `rgba(15,23,60,${.42 * dusk})`; g.fillRect(0, 0, W, Hh); A.R.forEach(r => { g.fillStyle = `rgba(253,224,71,${.9 * dusk})`; r.cells.forEach(c2 => { const q = cc(c2); for (const s of [-1, 1]) { g.beginPath(); if (r.dir === 'h') g.arc(q[0] * cs, (q[1] + s * .46) * cs, 1.6, 0, TAU); else g.arc((q[0] + s * .46) * cs, q[1] * cs, 1.6, 0, TAU); g.fill(); } }); }); }
    // 飛行機と、お客さん
    const PL = cs * 1.25;
    if (D) {
      const list = D.pl.slice().sort((a, b) => (a.alt || 0) - (b.alt || 0)); let hi = 0;
      list.forEach(p => {
        let x, y, alt = 0, glow = 0;
        if (p.s === 'hold') { const k = hi++, a = t * .9 + p.ph, ox = (k % 2 ? W - cs * 1.6 : cs * 1.6), oy = cs * 1.5 + ((k / 2) | 0) % 3 * cs * 1.2; x = ox + Math.cos(a) * cs * .9; y = oy + Math.sin(a) * cs * .6; p.ang = a + PI / 2; alt = 1; glow = .3; }
        else if (p.s === 'gate' || p.s === 'apw') { const q = cc(p.dst); x = q[0] * cs; y = q[1] * cs; }
        else { const q = legPos(p); x = q[0] * cs; y = q[1] * cs; alt = (p.s === 'appr' || p.s === 'toff') ? p.alt : 0; glow = p.s === 'toff' ? 1 : p.s === 'appr' ? .3 : .15; }
        if (p.s === 'gate') {   // 乗り降りするお客さん
          const tmc = NB[p.dst].find(n => st.g[n] === 'term'); if (tmc != null) { const q = cc(tmc), f = 1 - p.tt / p.tt0, off = f < .5; for (let i = 0; i < 6; i++) { const u = ((t * .7 + i / 6) % 1), v = off ? u : 1 - u; g.fillStyle = off ? '#fde68a' : '#bbf7d0'; g.beginPath(); g.arc(lerp(x, q[0] * cs, .2 + v * .7) + Math.sin(i * 5) * cs * .05, lerp(y, q[1] * cs, .2 + v * .7) + Math.cos(i * 7) * cs * .05, Math.max(1.3, cs * .05), 0, TAU); g.fill(); } }
          g.fillStyle = 'rgba(15,23,42,.35)'; g.fillRect(x - cs * .35, y + cs * .36, cs * .7, 3); g.fillStyle = '#22c55e'; g.fillRect(x - cs * .35, y + cs * .36, cs * .7 * clamp(1 - p.tt / p.tt0, 0, 1), 3);
        }
        if (p.s === 'apw' || p.s === 'rwq') { g.fillStyle = '#f59e0b'; g.font = `800 ${cs * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('⏳', x, y - cs * .45); }
        drawPlane(g, x, y, p.ang || 0, PL, st.p, alt, glow);
      });
      if (hi) { g.font = `800 ${Math.max(10.5, cs * .32)}px ${FONT}`; const s = `空で待っている：${hi}機`, w2 = g.measureText(s).width + 14; g.fillStyle = 'rgba(180,83,9,.9)'; rr(g, W / 2 - w2 / 2, cs * .15, w2, cs * .6 + 4, 8); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, W / 2, cs * .45 + 2); }
    }
    fx = fx.filter(f => TT - f.t < 1.2); fx.forEach(f => { const u = (TT - f.t) / 1.2; g.fillStyle = `rgba(255,255,255,${.6 * (1 - u)})`; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(f.x * cs + (i - 1) * cs * .18, f.y * cs + Math.sin(i * 3) * cs * .1, cs * (.1 + u * .3), 0, TAU); g.fill(); } });
    // 名前・時計・方位と、ふき流し
    const fs = Math.max(10.5, Math.min(14, cs * .38)); g.font = `800 ${fs}px ${FONT}`; g.textBaseline = 'middle';
    const nm = `✈ ${st.name || 'なまえのない空港'}`, nw = g.measureText(nm).width + 16; g.fillStyle = 'rgba(12,74,110,.82)'; rr(g, 6, Hh - fs - 16, nw, fs + 10, 8); g.fill(); g.fillStyle = '#fff'; g.textAlign = 'left'; g.fillText(nm, 14, Hh - fs / 2 - 10.5);
    const mm = K.OPEN_H * 60 + Math.floor(tm), ck = `${st.dayNo + 1}日目 ${String((mm / 60) | 0).padStart(2, '0')}:${String(mm % 60).padStart(2, '0')}`, cw = g.measureText(ck).width + 16; g.fillStyle = 'rgba(15,23,42,.72)'; rr(g, W - cw - 6, Hh - fs - 16, cw, fs + 10, 8); g.fill(); g.fillStyle = '#fff'; g.fillText(ck, W - cw + 2, Hh - fs / 2 - 10.5);
    const bx = W - cs * .75, by = cs * .75, br = cs * .5; g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(bx, by, br, 0, TAU); g.fill(); g.fillStyle = '#dc2626'; g.beginPath(); g.moveTo(bx, by - br * .85); g.lineTo(bx - br * .28, by); g.lineTo(bx + br * .28, by); g.closePath(); g.fill(); g.fillStyle = '#64748b'; g.beginPath(); g.moveTo(bx, by + br * .85); g.lineTo(bx - br * .28, by); g.lineTo(bx + br * .28, by); g.closePath(); g.fill();
    g.fillStyle = '#0f172a'; g.font = `800 ${Math.max(8, br * .5)}px ${FONT}`; g.textAlign = 'center'; g.fillText('北', bx, by - br * .2);
    const sx = cs * .7, sy = cs * .75; g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(sx, sy, br, 0, TAU); g.fill();
    if (st.ws > 0) { const th = st.wd * PI / 4, a = Math.atan2(Math.cos(th), -Math.sin(th)) + (RM ? 0 : Math.sin(t * 6) * .08), l = br * (.45 + st.ws / 18 * .45); g.save(); g.translate(sx, sy); g.rotate(a); g.fillStyle = '#f97316'; g.beginPath(); g.moveTo(-l * .6, -br * .26); g.lineTo(l, -br * .1); g.lineTo(l, br * .1); g.lineTo(-l * .6, br * .26); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.fillRect(-l * .1, -br * .2, l * .28, br * .4); g.restore(); }
    g.fillStyle = '#334155'; g.beginPath(); g.arc(sx, sy, 2, 0, TAU); g.fill();
  }
  function drawHist() {
    const [W, Hh, g] = fit($('kkHist')); g.clearRect(0, 0, W, Hh); const sm = W < 420, ml = 30, mr = 30, mt = 14, mb = 22, pw = W - ml - mr, ph = Hh - mt - mb, h = st.hist.slice(-30);
    g.font = `700 ${sm ? 10.5 : 12}px ${FONT}`; g.textBaseline = 'middle';
    if (!h.length) { g.fillStyle = '#64748b'; g.textAlign = 'center'; g.fillText('「▶ 開港する」か「＋1日」で、1日が終わると記録されます', W / 2, Hh / 2); return; }
    const mx = Math.max(10, ...h.map(d => d.want || d.n)), bw = pw / Math.max(h.length, 8);
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; for (let i = 0; i <= 2; i++) { const y = mt + ph - ph * i / 2; g.beginPath(); g.moveTo(ml, y); g.lineTo(W - mr, y); g.stroke(); g.fillStyle = '#0369a1'; g.textAlign = 'right'; g.fillText(fmt(mx * i / 2), ml - 4, y); g.fillStyle = '#d97706'; g.textAlign = 'left'; g.fillText(String(i * 50), W - mr + 4, y); }
    h.forEach((d, i) => { const x = ml + i * bw; g.fillStyle = '#e0f2fe'; g.fillRect(x + bw * .15, mt + ph - (d.want || d.n) / mx * ph, bw * .7, (d.want || d.n) / mx * ph); g.fillStyle = '#38bdf8'; g.fillRect(x + bw * .15, mt + ph - d.n / mx * ph, bw * .7, d.n / mx * ph); });
    g.strokeStyle = '#f59e0b'; g.lineWidth = 2.5; g.beginPath(); h.forEach((d, i) => { const x = ml + (i + .5) * bw, y = mt + ph - d.pop / 100 * ph; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
    g.fillStyle = '#f59e0b'; h.forEach((d, i) => { g.beginPath(); g.arc(ml + (i + .5) * bw, mt + ph - d.pop / 100 * ph, 3, 0, TAU); g.fill(); });
    g.fillStyle = '#64748b'; g.textAlign = 'center'; g.fillText('■ 便数（うすい色は来たかった便）　● 人気度', W / 2, Hh - 9);
  }

  // ---------- 文字のところ ----------
  const starTxt = v => { const n = clamp(Math.round(v / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  function el(tag, txt, cls) { const e = document.createElement(tag); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; }
  function updateDOM() {
    const s = TR.score, key = [st.tab, JSON.stringify(st.p), st.g.join(','), st.wd, st.ws, st.dayNo, st.pop, st.tool, st.play, st.speed, st.name].join('|'); if (key === domKey) return; domKey = key;
    $('tabP').classList.toggle('on', st.tab === 'plane'); $('tabA').classList.toggle('on', st.tab === 'air'); $('tabP').setAttribute('aria-selected', st.tab === 'plane'); $('tabA').setAttribute('aria-selected', st.tab === 'air');
    $('pnlP').hidden = st.tab !== 'plane'; $('pnlA').hidden = st.tab !== 'air';
    // ① 飛行機
    $('kkWingV').textContent = `${st.p.wing} m²`; $('kkPowV').textContent = `${st.p.pow} kN`; $('kkSeatV').textContent = `${st.p.seats} 席`;
    [...$('kkEng').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.p.eng)); [...$('kkCol').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.p.col));
    $('pMass').textContent = `${(P.m / 1000).toFixed(1)}トン`; $('pMassS').textContent = `機体${(P.empty / 1000).toFixed(1)}＋お客さん${(P.pax / 1000).toFixed(1)}＋燃料${(P.fuel / 1000).toFixed(1)}`;
    $('pVlo').textContent = `時速${fmt(P.vlo * 3.6)}km`; $('pVloS').textContent = `このとき揚力 ${fmt(P.liftAt(P.vlo) / 1000)}kN ＝ 重さ`;
    $('pNeed').textContent = P.ok ? `${fmt(P.need)}m` : '走れない'; $('pNeedS').textContent = P.ok ? `走る距離${fmt(P.roll)}m × ${K.SAFE}` : 'エンジンの力が足りません';
    $('pRange').textContent = `${fmt(P.range)}km`; $('pRangeS').textContent = `時速${fmt(K.VCRUISE * 3.6)}kmで 約${P.hours.toFixed(1)}時間`;
    const pn = $('pNote'), okLen = A.maxLen >= P.need; pn.className = 'kk-note' + (P.ok && (okLen || !A.maxLen) ? '' : ' ng');
    pn.textContent = !P.ok ? '✈ エンジンの力が足りなくて、走り出せません。エンジンを強くするか、数をふやすか、機体を軽くしてください。'
      : !A.maxLen ? `この飛行機には、${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）以上の滑走路が必要です。「② 空港を作る」で滑走路を置いてください。`
        : okLen ? `✅ あなたの空港のいちばん長い滑走路（${fmt(A.maxLen)}m）で使えます。必要な長さは${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）です。`
          : `📏 あなたの空港のいちばん長い滑走路は${fmt(A.maxLen)}m。この飛行機には${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）必要です。滑走路をのばすか、つばさを大きく・エンジンを強く・座席を少なくしてください。`;
    const bars = $('kkBars'), rows = [['me' + (P.ok ? '' : ' ng'), 'あなたの飛行機に必要な長さ', P.ok ? P.need : 0], ['ap' + (okLen ? '' : ' ng'), 'あなたの空港のいちばん長い滑走路', A.maxLen]].concat(CFG.ref.map(([n, l]) => ['', n, l]));
    const mx = Math.max(4000, ...rows.map(r => r[2])); bars.textContent = '';
    rows.forEach(([cls, n, l]) => { const li = el('li', null, cls); li.appendChild(el('span', n)); li.appendChild(el('b', l ? `${fmt(l)}m` : '―')); const bar = el('div', null, 'bar'), u = el('u'); u.style.width = (clamp(l / mx, 0, 1) * 100).toFixed(1) + '%'; bar.appendChild(u); li.appendChild(bar); bars.appendChild(li); });
    // ② 空港
    $('sPop').textContent = `${starTxt(s.total)} ${s.total.toFixed(0)}点`; $('sPopS').textContent = '1日ためした結果';
    $('sFl').textContent = `${TR.done}／${TR.N}便`; $('sFlS').textContent = !A.open ? '開港できません' : TR.div ? `${TR.div}便は、ほかの空港へ` : TR.done >= TR.N ? 'ぜんぶ受け入れ' : `${TR.N - TR.done}便は受け入れられず`;
    $('sPax').textContent = `${fmt(TR.pax)}人`; $('sPaxS').textContent = `1便に${Math.round(st.p.seats * K.LOAD)}人（${st.p.seats}席）`;
    $('sWait').textContent = `${TR.wait.toFixed(1)}分`; $('sWaitS').textContent = '1便あたりの平均';
    const an = $('aNote'); an.className = 'kk-note' + (A.open ? '' : ' ng');
    if (!A.open) an.textContent = A.err;
    else { const r = A.R[A.useIdx[0]]; an.textContent = `✅ 開港できます。使う滑走路は ${r.num}（長さ${fmt(r.len)}m・必要${fmt(r.need)}m・向かい風${r.head.toFixed(1)}m/s・横風${r.cross.toFixed(1)}m/s）。` + (TR.div ? `ゲートが足りず、${TR.div}便がほかの空港へ行きました。ゲートや駐機場をふやしましょう。` : TR.wait > 8 ? '待ち時間が長めです。ゲートをふやすか、誘導路を滑走路のはしにつなげましょう。' : !A.cnt.fuel ? '燃料しせつを置くと、出発が早くなります。' : !A.cnt.hangar ? '格納庫を置くと、点検のおくれがへります。' : A.windOK < 8 ? '向きのちがう滑走路があると、風に強くなります。' : 'いい空港です！'); }
    [...$('kkTools').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.v === st.tool));
    $('kkToolInfo').textContent = st.tool === 'erase' ? '🧽 けす：タップしたマスを空き地にもどします。' : `${TY[st.tool].e} ${TY[st.tool].n}：${TY[st.tool].d}`;
    $('kkPlay').textContent = st.play ? '⏸ 止める' : '▶ 開港する'; [...$('kkSpeed').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    [...$('kkWd').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.wd)); $('kkWsV').textContent = st.ws ? `${st.ws} m/s` : '風なし';
    const rowsB = [['① 便を受け入れられた割合', s.done, K.S_DONE], ['② 待ち時間の短さ', s.wait, K.S_WAIT], ['③ 管制塔', s.tower, K.S_TW], ['④ 燃料しせつ', s.fuel, K.S_FUEL], ['⑤ 格納庫', s.hangar, K.S_HANG], ['⑥ ターミナルの広さ', s.term, K.S_TERM], ['⑦ 駐車場の広さ', s.park, K.S_PARK], [`⑧ 風に強い（8方位のうち${A.windOK}）`, s.wind, K.S_WIND], ['⑨ 飛行機の大きさ', s.size, K.S_SIZE]];
    const tb = el('table'), th = el('tr'); ['項目', '点', '満点'].forEach(x => th.appendChild(el('th', x))); tb.appendChild(th);
    rowsB.forEach(([n, v, m]) => { const tr = el('tr'); tr.appendChild(el('td', n)); tr.appendChild(el('td', v.toFixed(1))); tr.appendChild(el('td', String(m))); tb.appendChild(tr); });
    const tr = el('tr'); tr.appendChild(el('td', '合計')); tr.appendChild(el('td', s.total.toFixed(1))); tr.appendChild(el('td', '100')); tb.appendChild(tr); const bk = $('kkBreak'); bk.textContent = ''; bk.appendChild(tb);
    const end = $('kkEnd'); end.textContent = ''; end.appendChild(el('b', `${st.name || 'あなたの空港'}`)); end.appendChild(document.createTextNode(`：人気度 ${starTxt(s.total)} ${s.total.toFixed(0)}点。1日に${TR.done}便、お客さん${fmt(TR.pax)}人、待ち時間は平均${TR.wait.toFixed(1)}分。飛行機は ${st.p.seats}席・重さ${(P.m / 1000).toFixed(1)}トンで、${P.ok ? fmt(P.need) + 'm' : '―'}の滑走路が必要です（どれもこのページの設定・めやす）。`));
  }
  function ctlSync() { const set = (id, k) => { const e = $(id), [a, b, s] = LIM[k]; e.min = a; e.max = b; e.step = s; e.value = st.p[k]; }; set('kkWing', 'wing'); set('kkPow', 'pow'); set('kkSeat', 'seats'); $('kkWs').value = st.ws; $('kkName').value = st.name; }

  // ---------- 操作 ----------
  (() => {
    const col = $('kkCol'); CFG.pcol.forEach(([n, c], i) => { const b = el('button'); b.type = 'button'; b.dataset.v = i; const dot = el('i'); dot.style.background = c; b.appendChild(dot); b.appendChild(document.createTextNode(n)); b.addEventListener('click', () => { st.p.col = i; domKey = ''; save(); }); col.appendChild(b); });
    const eg = $('kkEng'); [1, 2, 3, 4].forEach(n => { const b = el('button', `${n}つ`); b.type = 'button'; b.dataset.v = n; b.addEventListener('click', () => { st.p.eng = n; dirty = true; save(); }); eg.appendChild(b); });
    const tl = $('kkTools'); CFG.ty.map(t => [t.id, `${t.e} ${t.n}`]).concat([['erase', '🧽 けす']]).forEach(([id, n]) => { const b = el('button', n); b.type = 'button'; b.dataset.v = id; b.addEventListener('click', () => { st.tool = id; domKey = ''; }); tl.appendChild(b); });
    const wd = $('kkWd'); WDN.forEach((n, i) => { const b = el('button', n); b.type = 'button'; b.dataset.v = i; b.addEventListener('click', () => { st.wd = i; dirty = true; save(); }); wd.appendChild(b); });
    [['kkWing', 'wing'], ['kkPow', 'pow'], ['kkSeat', 'seats']].forEach(([id, k]) => $(id).addEventListener('input', e => { st.p[k] = +e.target.value; st.p = fixPlane(st.p); dirty = true; save(); }));
    $('kkWs').addEventListener('input', e => { st.ws = clamp(+e.target.value | 0, 0, 18); dirty = true; save(); });
    $('kkName').addEventListener('input', e => { st.name = String(e.target.value || '').slice(0, 16); domKey = ''; save(); });
    const tab = t => { st.tab = t; domKey = ''; if (t === 'air') hover = -1; };
    $('tabP').addEventListener('click', () => tab('plane')); $('tabA').addEventListener('click', () => tab('air')); $('kkGoA').addEventListener('click', () => { tab('air'); $('resultPanel').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); }); $('kkGoP').addEventListener('click', () => { tab('plane'); $('resultPanel').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); });
    $('kkPlay').addEventListener('click', () => { st.play = !st.play; domKey = ''; });
    const days = n => { if (!A.open) { $('aNote').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); return; } for (let i = 0; i < n; i++) { sync(); commit(simDay(st.seed + st.dayNo * 31, wantN())); } sync(); };
    $('kkD1').addEventListener('click', () => days(1)); $('kkD7').addEventListener('click', () => days(7));
    [...$('kkSpeed').querySelectorAll('button')].forEach(b => b.addEventListener('click', () => { st.speed = +b.dataset.v; domKey = ''; }));
    $('kkClear').addEventListener('click', () => { st.g = new Array(NC).fill(''); dirty = true; save(); });
    $('kkRe').addEventListener('click', resetAll);
    const cv = $('kkCv'), cellAt = e => { const r = cv.getBoundingClientRect(), x = Math.floor((e.clientX - r.left) / (r.width / COLS)), y = Math.floor((e.clientY - r.top) / (r.height / ROWS)); return (x < 0 || y < 0 || x >= COLS || y >= ROWS) ? -1 : y * COLS + x; };
    let drag = false, lastC = -1;
    cv.addEventListener('pointerdown', e => { const c = cellAt(e); if (c < 0) return; placeAt(c, st.tool, false); lastC = c; drag = e.pointerType === 'mouse'; });
    cv.addEventListener('pointermove', e => { const c = cellAt(e); if (e.pointerType === 'mouse') hover = c; if (drag && c >= 0 && c !== lastC) { placeAt(c, st.tool, true); lastC = c; } });
    window.addEventListener('pointerup', () => { drag = false; }); cv.addEventListener('pointerleave', () => { hover = -1; });
    const shareText = () => { const s = TR.score; return `✈ ${st.name || 'わたしの空港'}：人気度${starTxt(s.total)} ${s.total.toFixed(0)}点・1日${TR.done}便・お客さん${fmt(TR.pax)}人・待ち時間${TR.wait.toFixed(1)}分。${st.p.seats}席の飛行機（必要な滑走路${P.ok ? fmt(P.need) : '―'}m）も自分で作ったよ！`; };
    st._share = shareText;
    function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
    $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
    $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });
  })();

  // ---------- 毎フレーム ----------
  function loop(now) {
    const dt = Math.min(.1, (now - (last || now)) / 1000); last = now; TT += dt;
    if (dirty) sync();
    updateDOM();
    if (st.tab === 'air') {
      if (st.play && A.open) {
        if (!D) D = newDay(st.seed + st.dayNo * 31, wantN());
        acc += dt * st.speed; let k = 0;
        while (acc >= .25 && k++ < 400) { step(D, .25, true); acc -= .25; if (D.over) { commit(result(D)); D = null; acc = 0; break; } }
      }
      drawAir(); drawHist();
    } else { drawBuilder(); drawLift(); }
    requestAnimationFrame(loop);
  }

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  ctlSync(); sync(); updateDOM();
  requestAnimationFrame(loop);
  const brk = () => { const s = TR.score, o = {}; Object.keys(s).forEach(k => { o[k] = +s[k].toFixed(2); }); return Object.assign(o, { flights: TR.done, wanted: TR.N, diverted: TR.div, passengers: TR.pax, waitMin: +TR.wait.toFixed(2), open: A.open, windOK: A.windOK }); };
  const pinfo = () => ({ ok: P.ok, mass_t: +(P.m / 1000).toFixed(2), weight_kN: +(P.W / 1000).toFixed(1), stall_kmh: +(P.vs * 3.6).toFixed(1), liftoff_kmh: +(P.vlo * 3.6).toFixed(1), lift_kN: +(P.liftAt(P.vlo) / 1000).toFixed(1), accel: +P.a.toFixed(3), roll_m: Math.round(P.roll), runway_m: Math.round(P.need), range_km: Math.round(P.range), hours: +P.hours.toFixed(2) });
  window.__t = {
    CFG,
    // plane({wing, engine, power, size, color})：飛行機を作りかえて、計算結果を返す。runway_m が必要な滑走路の長さ（m）
    plane(o) { o = o || {}; const q = Object.assign({}, st.p); if (o.wing != null) q.wing = o.wing; if (o.engine != null) q.eng = o.engine; if (o.power != null) q.pow = o.power; if (o.size != null) q.seats = o.size; if (o.color != null) q.col = o.color; st.p = fixPlane(q); ctlSync(); sync(); save(); return Object.assign({ wing: st.p.wing, engine: st.p.eng, power: st.p.pow, size: st.p.seats }, pinfo()); },
    // place(type, x, y)：type は 'rw' 'tw' 'term' 'gate' 'tower' 'apron' 'hangar' 'fuel' 'park'。'erase' で消す
    place(type, x, y) { const ok = placeAt(y * COLS + x, type, true); sync(); return ok; },
    remove(x, y) { const ok = placeAt(y * COLS + x, 'erase', true); sync(); return ok; },
    clear() { st.g = new Array(NC).fill(''); sync(); save(); return this.s; },
    wind(dir, speed) { st.wd = clamp(dir | 0, 0, 7); st.ws = clamp(Math.round(+speed) || 0, 0, 18); ctlSync(); sync(); save(); return A.R.map(r => ({ dir: r.dir, len: r.len, num: r.num, head: +r.head.toFixed(2), cross: +r.cross.toFixed(2), need: Math.round(r.need), use: r.use })); },
    name(s) { st.name = String(s == null ? '' : s).slice(0, 16); ctlSync(); domKey = ''; save(); return st.name; },
    tab(t) { st.tab = t === 'air' || t === 'airport' ? 'air' : 'plane'; domKey = ''; return st.tab; },
    set(o) { o = o || {}; if (o.play != null) st.play = !!o.play; if (o.speed != null) st.speed = +o.speed; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.pop != null) { st.pop = clamp(+o.pop, 0, 100); sync(); } domKey = ''; return this.s; },
    // run(days)：早送り。1日ごとの結果を返す
    run(days) { st.play = false; const out = []; for (let i = 0; i < Math.max(1, days | 0); i++) { sync(); const r = simDay(st.seed + st.dayNo * 31, wantN()); commit(r); out.push({ wanted: r.N, flights: r.done, diverted: r.div, passengers: r.pax, wait: +r.wait.toFixed(2), popularity: +r.pop.toFixed(2) }); } sync(); return { last: out[out.length - 1], days: out, score: brk() }; },
    score() { if (dirty) sync(); return brk(); },
    reset() { resetAll(); sync(); return this.s; },
    get s() { if (dirty) sync(); return { tab: st.tab, plane: Object.assign({}, st.p), info: pinfo(), name: st.name, wind: { dir: st.wd, speed: st.ws }, day: st.dayNo + 1, pop: st.pop, play: st.play, speed: st.speed, tool: st.tool, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS,
      runways: A.R.map(r => ({ dir: r.dir, len: r.len, num: r.num, link: r.link, fit: r.fit, xok: r.xok, use: r.use, need: Math.round(r.need) })), gates: A.gates.length, badGates: A.badGates.length, count: Object.assign({}, A.cnt), open: A.open, err: A.err,
      live: D ? { t: +D.t.toFixed(2), planes: D.pl.map(p => p.s), done: D.done, div: D.div } : null, hist: st.hist.slice(), score: brk(), share: st._share() }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "EducationalApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a}</dd>" for q, a in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("/*CFG*/", json.dumps(CFG, ensure_ascii=False, separators=(",", ":")))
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
<meta property="og:title" content="{esc(OG_T)}">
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
    <h1>{H1}</h1>
    <p class="lead">{esc(LEAD)}</p>
    <p class="kk-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="kk-about">{esc(NOTE)}</p>
  </div>
{BODY}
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
    for s, _, _ in REL:
        assert os.path.isdir(os.path.join(ROOT, "sims", s)), f"関連シミュが見つかりません: {s}"
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  はじめの飛行機: 重さ {C0['m'] / 1000:.2f}t / 離陸 {C0['vlo'] * 3.6:.1f}km/h / 走る {C0['roll']:.0f}m / 必要な滑走路 {C0['need']:.0f}m / 飛べる距離 {C0['range']:.0f}km / はじめの滑走路 {START_RW}m")
