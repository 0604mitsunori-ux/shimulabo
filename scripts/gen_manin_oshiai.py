# -*- coding: utf-8 -*-
"""満員電車の押し合い・圧迫度シミュレーター（2026-12-22・リクエスト第2弾）
   sims/manin-oshiai/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_manin_oshiai.py
   上から見た電車1両の4分の1（ドアまわり＋座席）に、長丸（だ円に近い形）の体の人を、ばね＋減衰の接触・まさつ・足のふんばり・つり革でつめこむ。
   発車・ブレーキ・カーブ・乗り降りの力が、人から人へつたわるようすを計算して、1人ずつが受ける力を N と「○kg分」で出す。
   乗車率（100〜250%）・あなたの体格・まわりの体格・体格差・立ち位置・足のひらき方を変えられる。ゲーム＝いちばんらくな場所をよそう3駅チャレンジ。
   出どころのある数字は SRC と REFS。確かめられない値は K の「設定（めやす）」。
   sims/manin-densha（混雑率と密度）・sims/densha-komiguai（時間・車両ごとの混み具合）とは別のページ。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "manin-oshiai"
NAME = "満員電車の押し合い・圧迫度シミュレーター"
CAT = "クルマ・乗り物"
REQ1 = "満員電車の押し合い・圧迫度シミュレーター"
REQ2 = "乗車率（100%〜200%）と体格差を設定し、ドア付近の人がどれくらいの力を受けているかを物理的に再現する"
TITLE = "満員電車の押し合い・圧迫度シミュレーター｜乗車率100〜200%と体格差で、ドア付近の人が受ける力（N・kg分）を計算｜シミュラボ"
DESC = ("満員電車で、ドア付近の人はどれくらいの力でおされている？ 乗車率（100〜200%、ためしで250%まで）と体格差を設定し、発車・ブレーキ・カーブ・乗り降りの力が人から人へつたわるようすを物理計算で再現。"
        "ドアの前・ドア横のすみ・つり革・まん中と、立つ場所を指で動かして、おされる力（Nと「○kgのふくろの重さ」）をくらべられます。")
OG_T = "満員電車の押し合い\n圧迫度シミュレーター"
OG_D = "ドアの前と、つり革の前。おされる力は、どれだけちがう？ 乗車率と体格差を変えて、力のつたわり方を物理で計算。"
H1 = "満員電車の押し合い<br>圧迫度シミュレーター"

LEAD = ("電車がゆれると、人から人へ、力が波のようにつたわります。下のボタンで電車を動かして、ドア付近の「あなた」がどれくらいおされるかを見てみましょう。"
        "立つ場所を少し変えるだけで、力は大きく変わります。")

# 出どころのある数字（REFS の資料を開いて確かめたもの）
SRC = dict(
    H=1654.7, Hs=84.52,   # AIST 1991-92 B1 身長（若い大人 男女）平均・標準偏差 mm
    M=58.1, Ms=9.09,      # 同 N1 体重 kg
    S=432.8, Ss=32.03,    # 同 D2 肩幅 mm
    C=211.8, Cs=16.9,     # 同 E2・E2-2 胸部厚径：男 211.8（SD16.23）・女 211.7（SD17.54）→ 平均と、2つのSDのまん中
)
K = dict(
    # 出どころのある値
    CAP=38.75, SEATS=14,  # 定員155人（小田急5000形の中間車・乗りものニュース）÷ドア4か所。座席は7人がけ×2（51÷4≒13 を、絵に合わせて14に）
    DH=0.65,              # ドアのはば1.3mの半分（乗りものニュース）
    KN=1.0e4, MU=0.3,     # 接触のばね・まさつ（川口 2015 の線形ばね n=1 の値と、まさつ係数）
    HOLD0=50, HOLD1=500,  # ふんばれる力の上限 N（校條・川口 2023：つかまらない人50N・つり革やポール500N。質量60kg）
    A_GO=0.92, A_BR=1.11, A_EB=1.39,   # 東京メトロ2000系：加速度・常用減速度・非常減速度（m/s2）
    A_CV=0.63,            # カーブ：半径300m・時速65km・カント50mm（設定）から V^2/R - gC/G で計算
    # ここから設定（めやす）
    L=5.0, W=2.8, VH=0.89, SD=0.62, CLOTH=0.015, GAP=0.05, DOORBIAS=0.7, NERVE=0.3,
    CN=420, CT=300, FCAP=2500, KS0=1500, KS1=3000, CS=60, WIDE=2, DRIVE=130, CREEP=0.0006, SPREAD=0.05, HOME=0.25,
    KT=30, TQ=18, CW=4, BUMP=0.06, RAIL=0.80, NSTRAP=11, TAU=0.12, DT=1 / 120,
)
G_ = 9.8
CURVE = (300, 65, 50, 1067)
acv = (CURVE[1] / 3.6) ** 2 / CURVE[0] - G_ * CURVE[2] / CURVE[3]
assert abs(acv - K["A_CV"]) < 0.01, acv

# このシミュレーターの計算結果（ならび方を変えて20回の平均・N）。_analysis で同じ計算式を回して出した値
SPN = ["ドアの前", "ドア横のすみ（前がわ）", "ドア横のすみ（後ろがわ）", "反対のドアの前", "ドアの間のまん中", "座席の前のつり革"]
RES_EV = [[345, 43, 65, 29, 3], [106, 2, 190, 25, 4], [107, 154, 14, 20, 7], [16, 43, 82, 14, 26], [32, 37, 48, 19, 27], [1, 6, 23, 25, 0]]
RES_RATE = {100: [190, 120, 66, 70, 34, 0], 150: [227, 222, 136, 76, 60, 9], 180: [243, 285, 181, 88, 64, 22], 200: [248, 273, 202, 93, 88, 36]}
RES_Z = {-1.6: [212, 256, 63], 0: [243, 285, 64], 1.6: [253, 314, 73]}
RES_WIDE = {0: [65, 82, 48], 1: [32, 51, 89]}


def kgs(n): return f"{n / G_:.0f}" if n >= 98 else f"{n / G_:.1f}"
def cell(n): return f"<td><b>{n} N</b><br><small>約{kgs(n)} kg分</small></td>"


def ev_table():
    head = "".join(f"<th>{t}</th>" for t in ["4人乗ってくる", "発車", "ブレーキ", "左カーブ", "右カーブ"])
    return ('<div class="tbl-scroll"><table><thead><tr><th>立つ場所</th>' + head + "</tr></thead><tbody>"
            + "".join(f"<tr><td>{SPN[i]}</td>" + "".join(cell(v) for v in r) + "</tr>" for i, r in enumerate(RES_EV)) + "</tbody></table></div>")


def rate_table():
    return ('<div class="tbl-scroll"><table><thead><tr><th>立つ場所</th>' + "".join(f"<th>乗車率{r}%</th>" for r in RES_RATE) + "</tr></thead><tbody>"
            + "".join(f"<tr><td>{SPN[i]}</td>" + "".join(cell(v[i]) for v in RES_RATE.values()) + "</tr>" for i in range(6)) + "</tbody></table></div>")


def z_table():
    rows = ""
    for z, v in RES_Z.items():
        h, m = (SRC["H"] + SRC["Hs"] * z) / 10, SRC["M"] + SRC["Ms"] * z
        rows += f"<tr><td>身長{h:.0f}cm・体重{m:.0f}kg</td>" + "".join(f"<td><b>{n} N</b><br><small>体重の{n / (m * G_) * 100:.0f}%</small></td>" for n in v) + "</tr>"
    return '<div class="tbl-scroll"><table><thead><tr><th>あなたの体格</th><th>ドアの前</th><th>ドア横のすみ（前がわ）</th><th>ドアの間のまん中</th></tr></thead><tbody>' + rows + "</tbody></table></div>"


def body_table():
    rows = [("身長", "171.4 cm", "159.1 cm", "165.5 cm", "8.5 cm"), ("体重", "63.3 kg", "52.6 kg", "58.1 kg", "9.1 kg"), ("肩はば", "45.6 cm", "40.8 cm", "43.3 cm", "3.2 cm"), ("胸の厚み", "21.2 cm", "21.2 cm", "21.2 cm（※）", "1.7 cm（※）")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>男性の平均</th><th>女性の平均</th><th>このページの平均</th><th>ばらつき（標準偏差）</th></tr></thead><tbody>'
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")


def push_svg():
    def man(x, y, c="#5c7a8c"): return f'<ellipse cx="{x}" cy="{y}" rx="11" ry="22" fill="{c}" stroke="#2d3d47" stroke-width="1.5"/><circle cx="{x}" cy="{y}" r="8.5" fill="#33272a"/>'
    s = '<figure style="margin:14px 0"><svg viewBox="0 0 360 190" role="img" aria-label="ブレーキのとき、つかまらない人が前の人によりかかり、力が足し算されて、いちばん前の人にとどく図" style="width:100%;max-width:560px;height:auto;display:block;margin:0 auto;background:#f3eee2;border-radius:12px">'
    s += '<path d="M22 24 H338" stroke="#0b4f70" stroke-width="3"/><path d="M338 24 l-10 -6 v12 z" fill="#0b4f70"/><text x="180" y="17" font-size="11.5" font-weight="700" text-anchor="middle" fill="#0b4f70">ブレーキのとき、体がおされる向き（電車の前）</text>'
    xs, cs, ws = [60, 122, 184, 246, 308], ["#5c7a8c", "#e9c76a", "#eda13c", "#dd6a30", "#b5312f"], [0, 3, 6, 9, 12]
    for i in range(1, 5): s += f'<path d="M{xs[i-1]} 88 H{xs[i]}" stroke="{cs[i]}" stroke-width="{ws[i]}"/>'
    for x, c in zip(xs, cs): s += man(x, 88, c)
    s += '<rect x="326" y="50" width="9" height="76" rx="3" fill="#8fb2be"/><text x="330" y="142" font-size="10.5" text-anchor="middle" fill="#333">仕切り</text>'
    for x, t in zip(xs[1:], ["1人分", "2人分", "3人分", "4人分"]): s += f'<text x="{x - 31}" y="122" font-size="11" font-weight="700" text-anchor="middle" fill="#7a2b12">{t}</text>'
    s += '<text x="180" y="166" font-size="12" font-weight="700" text-anchor="middle" fill="#333">1人では小さい力も、つながると足し算になる</text><text x="180" y="182" font-size="10.5" text-anchor="middle" fill="#555">つり革につかまる人がとちゅうにいると、そこで力が止まる</text></svg>'
    return s + '<figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図1：力が「列」になってつたわるしくみ（かんたんにした図）。</figcaption></figure>'


def const_table():
    A = "設定（めやす）"
    rows = [
        ("発車のときの加速度", f"{K['A_GO']} m/s²（3.3 km/h/s）", "東京メトロの車両の資料"),
        ("ブレーキの減速度", f"ふつう {K['A_BR']} m/s²（常用・4.0 km/h/s）、きつい {K['A_EB']} m/s²（非常・5.0 km/h/s）", "東京メトロの車両の資料"),
        ("カーブの横向きの加速度", f"{K['A_CV']} m/s²", f"式は国土交通省の解釈基準と同じ考え方。半径{CURVE[0]}m・時速{CURVE[1]}km・線路のかたむき（カント）{CURVE[2]}mmは{A}"),
        ("「ていねい」な運転", "上の加速度の半分", A),
        ("車両の定員", "155人（座席51人・立席104人）。その4分の1＝約39人を100%とした", "乗りものニュース（小田急5000形の中間車）"),
        ("ドアのはば", "1.3 m", "乗りものニュース"),
        ("絵の車内の広さ", f"長さ {K['L']:.0f} m・はば {K['W']} m、座席は7人がけ×2（足もとまで {K['SD']} m）", A),
        ("体の寸法", "身長・体重・肩はば・胸の厚みの平均とばらつき", "産業技術総合研究所（1991-92年に測ったデータ）"),
        ("服の厚み", "1.5 cm（体の外がわ全部）", A),
        ("体のばねの強さ", "1.0 × 10⁴ N/m（1cmちぢむと100N）", "川口（2015）の線形ばねの値。人の体を直接はかった値ではない"),
        ("体と体のまさつ係数", f"{K['MU']}", "川口（2015）"),
        ("つかまらない人がふんばれる力", f"体重60kgで最大 {K['HOLD0']} N（体重に比例。まわりの人は、その{K['NERVE']}〜1倍で人によってちがう）", "50Nは校條・川口（2023）の計算条件。人によるちがいは" + A),
        ("つり革・柱につかまる人がささえられる力", f"体重60kgで最大 {K['HOLD1']} N", "校條・川口（2023）の計算条件"),
        ("足をひらいたとき", f"ふんばれる力が {K['WIDE']} 倍", A),
        ("乗ってくる人が前へ進む力", f"1人 {K['DRIVE']} N", A),
        ("ゆれの力", f"走行中、いつも最大 {K['BUMP']} m/s² くらいの小さな横ゆれ", A),
        ("動きのやわらかさ（減衰）など", f"体どうし {K['CN']} N·s/m・足もと {K['CS']} N·s/m", A),
        ("ドアの近くにいる人の割合", "つり革・柱の人をのぞき、70%がドアまわりに立つ", A),
    ]
    return '<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>"


def lines_table():
    rows = [("日暮里・舎人ライナー", "赤土小学校前→西日暮里", 8681, 4924, 176), ("埼京線", "板橋→池袋", 46870, 28040, 167), ("日比谷線", "三ノ輪→入谷", 45550, 27945, 163), ("東西線", "木場→門前仲町", 64800, 40500, 160), ("総武線（快速）", "新小岩→錦糸町", 53790, 33624, 160)]
    for r in rows: assert round(r[2] / r[3] * 100) == r[4], r
    return '<div class="tbl-scroll"><table><thead><tr><th>路線</th><th>いちばん混む区間</th><th>計算</th><th>混雑率</th></tr></thead><tbody>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c:,}人 ÷ {d:,}人</td><td><b>{e}%</b></td></tr>" for a, b, c, d, e in rows) + "</tbody></table></div>"


E180 = dict(zip(["board", "go", "brake", "curveL", "curveR"], range(5)))
def ev(sp, e): return RES_EV[sp][E180[e]]


FAQ = [
    ("満員電車でドア付近の人は、どれくらいの力を受けていますか？",
     f"このページの計算（乗車率180%・平均の体格）では、4人が乗りこんでくるときのドアの前で、最大がおよそ {ev(0,'board')} N、だいたい {kgs(ev(0,'board'))} kg分でした（ならび方を変えた20回の平均）。発車・ブレーキ・カーブだけなら {ev(0,'curveR')}〜{ev(0,'brake')} N です。実際の電車ではかった値ではなく、モデルの計算です。"),
    ("いちばんらくな立ち位置は、どこですか？",
     f"このページの計算では、座席の前のつり革です。乗り降りの通り道からはなれていて、自分もまわりの人もつり革で体をささえているので、力がつながりにくいからです（乗車率180%のブレーキで {ev(5,'brake')} N・20回の平均）。ただし、まわりが大がらな人ばかりのときなど、1回ごとの条件によっては、ほかの場所のほうがらくなこともあります。"),
    ("ドア横のすみは、らくですか？",
     f"向きによって変わります。ブレーキのときは、みんなが前へよりかかるので、進む方向の前がわのすみは {ev(1,'brake')} N、後ろがわのすみは {ev(2,'brake')} N でした。発車のときは反対に、前がわが {ev(1,'go')} N、後ろがわが {ev(2,'go')} N です。"),
    ("「○kg分」とは、どういう意味ですか？",
     "おされる力（N・ニュートン）を9.8で割った数字です。98Nなら、10kgのふくろがのっているときの重さと同じ大きさの力です。体のどこか1点ではなく、同じ向きからおされる力をぜんぶ合わせた大きさです。"),
    ("体が小さい人は、力も小さくなりますか？",
     f"ほとんど同じか、少し小さいだけです。乗車率180%のドアの前では、身長152cmくらいの人が {RES_Z[-1.6][0]} N、179cmくらいの人が {RES_Z[1.6][0]} N でした。体重とくらべると、小さい人のほうが {RES_Z[-1.6][0] / ((SRC['M'] - 1.6 * SRC['Ms']) * G_) * 100:.0f}%、大きい人が {RES_Z[1.6][0] / ((SRC['M'] + 1.6 * SRC['Ms']) * G_) * 100:.0f}% で、小さい人の負担が大きくなります。"),
    ("乗車率（混雑率）200%とは、どれくらいですか？",
     "国土交通省の資料では「体が触れ合い、相当圧迫感がある。ドア付近の人は身動きがとれない」がめやすです。定員は「座席の数＋立つ人の数」なので、200%は定員の2倍の人が乗っているという意味です。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "電車の加速度・体の寸法・混雑率のめやすは、公的な資料や鉄道会社の資料で確かめた数字です。いっぽう、体のばねの強さやふんばれる力は、研究の計算で使われた値や、このページの設定（めやす）です。場所によるちがいや、力のつたわり方の向きを見るためのもので、力の大きさは実測とくらべて確かめたものではありません。"),
]
REL = [("manin-densha", "🚃", "満員電車 混雑率シミュレーター（1㎡に何人？）"), ("densha-komiguai", "🚉", "電車の混み具合シミュレーター（時間・車両）"),
       ("jisa-shukkin", "🕘", "時差出勤の効果シミュレーター"), ("bane-nobi", "🪀", "ばねののびと力（フックの法則）"),
       ("newtons-cradle", "⚪", "ニュートンのゆりかご（力のつたわり）"), ("masatsu-zero", "🧊", "もしも摩擦がなかったら")]
QUIZ = [
    ("問1　電車が急に止まろうとするとき、立っている人の体は、どちらへおされる？", "<b>前（進んでいた方向）</b>。体は、そのまま進みつづけようとするからです。これを「慣性」といいます。"),
    ("問2　196Nの力は、だいたい何kgのふくろの重さと同じ？", "<b>およそ20kg</b>。196 ÷ 9.8 ＝ 20 です。"),
    ("問3　電車が左にまがるとき、体はどちらへおされる？", "<b>右（外がわ）</b>。体はまっすぐ進もうとするのに、電車が左へまがるからです。"),
    ("問4　つり革につかまる人がふえると、おし合う力は大きくなる？ 小さくなる？", "<b>小さくなります</b>。自分の体を自分でささえる人がふえて、力のつながりがとちゅうで切れるからです。関西大学の研究者の計算でも、つり革やポールをおくと、乗客にはたらく力の平均が小さくなりました。"),
]

ARTICLE = f"""
<h2>答え：ドアの前の力は「乗ってくるとき」、すみの力は「ブレーキと発車」で大きくなる</h2>
<p>乗車率180%・平均の体格の人で計算した、<b>おされる力の最大値</b>です。ならび方を変えて20回計算し、平均しました。</p>
{ev_table()}
<ul>
<li><b>ドアの前</b>は、人が乗ってくるときに、いちばんおされます（約{kgs(ev(0,'board'))} kg分）。</li>
<li><b>ドア横のすみ</b>は、向きがカギです。ブレーキでは前がわ、発車では後ろがわのすみに、力が集まります。</li>
<li><b>座席の前のつり革</b>は、どの場合も力が小さめです。</li>
</ul>
<p>これは実際の電車ではかった力ではなく、<b>モデル（かんたんにした計算）の結果</b>です。力の大きさそのものより、「場所と向きで、こんなに変わる」というちがいを見てください。</p>

<h2>あそび方</h2>
<ol>
<li>「発車」「カーブ」「ブレーキ」などのボタンをおすと、電車が動いて、人の波が起きます。</li>
<li>青い服の「あなた」を、指で動かします（行きたい場所をタップしてもOK）。場所のボタンでもえらべます。</li>
<li>乗車率・あなたの体格・まわりの体格と体格差を変えて、力がどう変わるかを見ます。</li>
<li>「6つの場所をくらべる」をおすと、同じ人たちの中で場所だけを変えて、力をくらべます。</li>
<li>「らくな場所さがし」は、つぎに起きることを読んで、いちばんおされない場所をよそうするゲームです。</li>
</ol>
<p>人の色は、その人がおされている力の大きさです。体と体をつなぐ線は「力の線」で、太いほど大きな力がつたわっています。</p>

<h2>力はどうやって、つたわるの？</h2>
{push_svg()}
<p>電車が止まろうとするとき、体は進みつづけようとします（慣性）。体重58kgの人なら、ふつうのブレーキで {SRC['M']:.0f} × {K['A_BR']} ＝ およそ {SRC['M'] * K['A_BR']:.0f} N（{SRC['M'] * K['A_BR'] / G_:.1f} kg分）の力を受けるのと同じです。足でささえきれなかった分だけ、となりの人によりかかります。</p>
<p>その人もささえきれないと、つぎの人へ。こうして力が<b>足し算</b>されて、列のいちばん先にいる人（仕切りやドアの前の人）に集まります。画面の「力の線」が、先へ行くほど太くなるのは、このためです。</p>

<h2>乗車率を変えると、どうなる？</h2>
<p>「3人おりて3人乗る → 発車 → ブレーキ」を通したときの最大の力です（平均の体格・20回の平均）。</p>
{rate_table()}
<p>乗車率がふえると、よりかかる人の列が長くなり、すき間がなくなって、力がにげにくくなります。乗車率100%でもドアの前に力がかかるのは、乗ってくる人がドアの前を通るからです。</p>

<h2>体格差で、どう変わる？</h2>
{z_table()}
<p>乗車率180%で、あなたの体格だけを変えた結果です。力（N）は大きい人のほうが少し大きくなりますが、<b>自分の体重とくらべると、小さい人のほうが負担が大きい</b>ことがわかります。まわりを「大がら」にすると、同じ人数でもすき間がへり、よりかかる力もふえます。</p>
<p>体の寸法は、産業技術総合研究所のデータ（1991〜92年に測定した、若い大人の男女）を使っています。</p>
{body_table()}
<p><small>※胸の厚みは男女の合計の値が資料にないので、男女の平均（どちらも21.2cm）と、男女のばらつき（1.62cm・1.75cm）のまん中を使いました。身長・体重・肩はば・胸の厚みは、いっしょに大きくなるとしています（設定）。</small></p>

<h2>らくな立ち方の工夫</h2>
<ul>
<li><b>おくへ進んで、つり革につかまる</b>。力の列からはなれられます。まわりの人にとっても、力を止める「柱」になります。</li>
<li><b>ドアの前にいるときは、駅で一度おりて道をあける</b>。乗り降りのおし合いを、正面から受けずにすみます。</li>
<li><b>すみに立つなら、つぎの動きを考える</b>。駅に近づくとき（ブレーキ）は前がわ、駅を出るとき（発車）は後ろがわのすみに、力が集まりやすくなります。</li>
<li><b>足をひらくのは、場所による</b>。乗車率180%のブレーキの計算では、ドアの前が {RES_WIDE[0][0]} N → {RES_WIDE[1][0]} N にへりました。でも、人にかこまれたまん中では {RES_WIDE[0][2]} N → {RES_WIDE[1][2]} N にふえました。自分がしっかり立つほど、よりかかられる「柱」になるからです。そのかわり、動かされるきょりは小さくなります。</li>
<li><b>時間や車両をずらす</b>。乗車率が下がると、どの場所もらくになります。<a href="../densha-komiguai/">電車の混み具合シミュレーター</a>で、空いている時間と車両をさがせます。</li>
</ul>
<p>気分が悪いときや、苦しいときは、がまんしないで、つぎの駅でおりて休みましょう。</p>

<h2>乗車率（混雑率）のめやすと、いまの電車</h2>
<p>国土交通省の資料（令和7年度）のめやすです。</p>
<ul>
<li><b>100%</b>：座席につくか、座席前の吊革につかまるか、ドア付近の柱につかまることができる。</li>
<li><b>150%</b>：肩が触れ合わない程度。ドア付近の人が多くなる。</li>
<li><b>180%</b>：肩が触れ合い、やや圧迫感がある。ドア付近の人は窮屈となり、体の向きを変えるのが困難となる。</li>
<li><b>200%</b>：体が触れ合い、相当圧迫感がある。ドア付近の人は身動きがとれない。</li>
</ul>
<p>令和7（2025）年度の主要区間の平均は、東京圏143%・大阪圏117%・名古屋圏126%でした。区間ごとに見ると、資料の表では次のような線が高めです（いちばん混む1時間の平均）。</p>
{lines_table()}
<p>これは1時間の平均なので、1本ごと・車両ごと・ドアごとには、もっと混んでいる所も、空いている所もあります。1㎡に何人いるかは<a href="../manin-densha/">満員電車 混雑率シミュレーター</a>で見られます。</p>

<h2>計算のしかた</h2>
<ol>
<li>人の体を、上から見て長丸（両はしが丸い、だ円に近い形）にします。大きさは肩はばと胸の厚み＋服の厚みです。</li>
<li>体どうしが重なったら、<b>ちぢんだ長さ × ばねの強さ</b>の力でおし返します（フックの法則）。はねすぎないように、速さに比例するブレーキ（減衰）と、まさつも入れます。</li>
<li>電車が加速度 a で動くと、体重 m の人は<b>m × a</b>の力で反対向きにおされます。</li>
<li>足のふんばりと、つり革・柱が、体をもとの場所へ引きもどします。上限をこえると、足がずれます。</li>
<li>これを1秒に120回くり返して、全員の動きを計算します。</li>
<li>「おされる力」は、<b>同じ向きからおされる力を合わせて、いちばん大きい向きの値</b>です（約0.1秒でならした値）。両がわから100Nずつはさまれたら、100Nと数えます。9.8で割ると「kg分」になります。</li>
</ol>
<p>カーブの力は、国土交通省の解釈基準にあるカント（線路のかたむき）の式 C＝GV²／127R と同じ考え方で、V² ÷ R から、かたむきで打ち消される分を引いて出しました（{acv:.2f} m/s²）。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="mo-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>単純にしていること</h2>
<ul>
<li><b>実測とくらべて確かめた値ではありません。</b>体のばねの強さは、研究の計算で使われた値です。同じ研究は「力の大きさはばねの強さに強く左右される」としています。</li>
<li>上から見た平らな計算です。ひざや背中の曲げのばし、頭の高さのちがい、だれかがころぶことは入れていません。</li>
<li>荷物は、絵の一部の人にかいてあるだけで、計算には入れていません。</li>
<li>電車の1両の4分の1だけを計算し、左右のはしは、となりのドアまわりへつながっているとしています。</li>
<li>発車やブレーキは、本物では20秒以上つづくこともありますが、このページでは約4秒にちぢめています。</li>
<li>すわっている人は、動かないとしています。子どもの体の大きさは、使った資料にないので入れていません。</li>
</ul>

<h2>学校の勉強とのつながり</h2>
<p>中学校の理科の「力のつり合い」「慣性」「作用・反作用」、小学校5年の算数の「割合」とつながっています。力の線が太くなるようすは、力が足し算されることを、目で見たものです。</p>

<h2>まとめ：動きを読めば、らくな場所が見えてくる</h2>
<p>満員電車の力は、発車なら後ろ、ブレーキなら前、カーブなら外がわへ、列になってつたわります。いちばんらくなのは、つり革につかまれる車内のおく。むずかしいときは、つぎの動きを読んで、力の集まる場所から少しずれてみましょう。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国土交通省「三大都市圏の主要区間の平均混雑率の推移（2025）」 " + a("https://www.mlit.go.jp/report/press/content/002016573.pdf") + " （混雑率のめやす4段階と、令和7年度の平均 東京圏143%・大阪圏117%・名古屋圏126%）",
    "国土交通省「三大都市圏の主要区間の混雑率（2025）」 " + a("https://www.mlit.go.jp/report/press/content/002015141.pdf") + " （日比谷線・東西線・総武線快速などの輸送力・輸送人員・混雑率）",
    "国土交通省「都市部の路線における最混雑区間の混雑率（2025）」 " + a("https://www.mlit.go.jp/report/press/content/002015142.pdf") + " （日暮里・舎人ライナー、埼京線）",
    "東京地下鉄株式会社「車両諸元」（2020年3月31日時点） " + a("https://www.tokyometro.jp/corporate/business/procurement/pdf/overview_rolling_stock_fleet_jp.pdf") + " （丸ノ内線2000系：加速度0.92 m/s²、減速度 常用1.11・非常1.39 m/s²）",
    "国土交通省「鉄道に関する技術上の基準を定める省令等の解釈基準」（令和8年3月31日最終改正） " + a("https://www.mlit.go.jp/common/001968198.pdf") + " （第15条関係：カントの式 C＝GV²／127R）",
    "産業技術総合研究所「AIST人体寸法データベース 1991-92」 " + a("https://www.airc.aist.go.jp/dhrt/91-92/data/list.html") + " （B1 身長・N1 体重・D2 肩幅・E2／E2-2 胸部厚径。若い大人の男女、約200人ずつ）",
    "川口寿裕「群集の圧力と密度に関する数値実験」（交通流と自己駆動粒子系シンポジウム 2015） " + a("https://mathematical-society-of-traffic-flow.github.io/symposium/pdf/mstf2015-15.pdf") + " （線形ばね 1.0×10⁴ N/m・まさつ係数0.3。ばねの値は、実験の値と同じくらいになるように決めたと書かれている）",
    "校條大成・川口寿裕「鉄道車両内における吊り革およびポール配置の検討」（同シンポジウム 2023） " + a("https://mathematical-society-of-traffic-flow.github.io/symposium/pdf/mstf2023-03.pdf") + " （満員電車の急ブレーキの計算。ささえられる力の上限を、つかまらない人50N・つり革やポールを使う人500Nに設定。つり革やポールをおくと、平均の力が小さくなった）",
    "乗りものニュース " + a("https://trafficnews.jp/post/91221") + " （小田急5000形の中間車：定員155人・座席51人・立席104人・車体の長さ20m）、" + a("https://trafficnews.jp/post/80242/2") + " （一般的な通勤電車のドアのはば1300mm、片側3〜4か所）",
    "「設定（めやす）」と書いた値は、このページで決めたものです。力の計算は、ばね・まさつ・慣性の、力学の基本の式を使っています。",
]

STAGE = r"""
<style>
.panel h2.mo-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.mo-req{background:#fff8e2;border:1.5px solid #e5b93a;border-radius:12px;padding:10px 14px;margin:12px 0 0;font-size:13.5px;line-height:1.7}
.mo-req+.lead{margin-top:14px}
.mo-req b{display:block;color:#7a5600;font-size:12.5px}
.mo-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.mo-req span{display:block;overflow-wrap:anywhere}
.mo-note{font-size:13.5px;color:var(--ink);background:#eef5f6;border-radius:10px;padding:9px 12px;margin:10px 0 0;line-height:1.7;overflow-wrap:anywhere}
#moWrap{position:relative;border-radius:14px;overflow:hidden;border:2px solid #3b4247;background:#4b4f55}
#moMain{display:block;width:100%;aspect-ratio:5/3.86;touch-action:pan-y pinch-zoom;cursor:pointer;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.mo-ov{display:flex;gap:6px;justify-content:space-between;align-items:center;margin:8px 0 0}
.mo-ov button{border:1.5px solid var(--line);border-radius:999px;background:#fff;color:var(--ink);font:inherit;font-weight:800;font-size:12.5px;padding:6px 12px;cursor:pointer;min-height:38px}
.mo-ov .g{display:flex;gap:6px}
.mo-leg{font-size:11.5px;color:var(--ink-2);display:flex;align-items:center;gap:5px;line-height:1.3}
.mo-leg i{display:block;width:74px;height:10px;border-radius:5px;background:linear-gradient(90deg,#ffec96,#ffc93c,#f78720,#d63e26,#861846)}
#moDemo{position:absolute;left:50%;top:5px;transform:translateX(-50%);background:rgba(20,24,29,.82);color:#fff;font-size:11.5px;font-weight:800;border-radius:999px;padding:2px 12px;pointer-events:none;white-space:nowrap}
.mo-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:0 0 10px}
.mo-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:10px;padding:9px 6px;font:inherit;font-size:13.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px}
.mo-tabs button.on{background:#0b4f70;border-color:#0b4f70;color:#fff}
.mo-ev{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:7px;margin-top:9px}
.mo-ev button{border:0;border-radius:12px;font:inherit;font-weight:800;font-size:14px;color:#fff;background:#0b4f70;box-shadow:0 4px 0 #062f44;min-height:56px;padding:6px 3px;cursor:pointer;line-height:1.3;touch-action:manipulation}
.mo-ev button small{display:block;font-size:11px;font-weight:700;opacity:.9}
.mo-ev button:active{transform:translateY(3px);box-shadow:0 1px 0 #062f44}
.mo-ev button.br{background:#c4442b;box-shadow:0 4px 0 #7d2616}.mo-ev button.br:active{box-shadow:0 1px 0 #7d2616}
.mo-ev button.st{background:#a9760b;box-shadow:0 4px 0 #6b4900}.mo-ev button.st:active{box-shadow:0 1px 0 #6b4900}
#moMeter{display:block;width:100%;height:128px;border-radius:12px;border:1px solid #d9c9a6;margin-top:12px}
#moGraph{display:block;width:100%;height:150px;border-radius:12px;border:1px solid var(--line)}
.mo-chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}
.mo-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:7px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.mo-chips button.on{background:#e4f1f6;border-color:#0b4f70;color:#0b4f70}
.mo-lab{font-size:13px;font-weight:800;margin:12px 0 0}
.mo-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 24px}
.mo-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px;margin-top:10px}
.mo-sl label b{font-size:16px;color:#0b4f70;font-variant-numeric:tabular-nums;white-space:nowrap}
.mo-sl input[type=range]{width:100%;height:34px;accent-color:#0b4f70;display:block;margin:0}
.mo-sl small{display:block;font-size:12px;color:var(--ink-2);line-height:1.5;min-height:1.5em}
.mo-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.mo-sum div{background:#f6f1e4;border-radius:10px;padding:9px 6px;text-align:center;min-width:0}
.mo-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.mo-sum b{display:block;font-size:19px;color:#7d2616;font-variant-numeric:tabular-nums;line-height:1.4}
.mo-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.4}
.mo-hint{font-size:12.5px;color:var(--ink-2);margin:8px 0;line-height:1.6}
.mo-bar{display:grid;grid-template-columns:minmax(0,11.5em) minmax(0,1fr) 6.2em;gap:8px;align-items:center;font-size:12.5px;padding:4px 0;border-bottom:1px solid var(--line-2)}
.mo-bar span{font-weight:700;line-height:1.35}.mo-bar i{display:block;background:#f1ece0;border-radius:5px;height:16px;overflow:hidden}.mo-bar u{display:block;height:100%;border-radius:5px}
.mo-bar b{text-align:right;font-variant-numeric:tabular-nums;line-height:1.25}.mo-bar small{display:block;font-weight:600;color:var(--ink-2);font-size:11px}
.mo-bar.me{background:#e4f1f6;box-shadow:-6px 0 0 #e4f1f6,6px 0 0 #e4f1f6}.mo-bar.me span::after{content:"（あなた）";color:#0b4f70}
.mo-fore{background:#1d2a33;color:#fff;border-radius:12px;padding:11px 14px;margin-top:10px}.mo-fore p{margin:3px 0;font-size:15px;line-height:1.7}.mo-fore b{color:#ffd75e;white-space:nowrap}.mo-fore small{color:#bcd0da;font-weight:700}.mo-fore .mo-sub{font-size:12.5px;color:#dbe6ec}
.mo-go{display:block;width:100%;border:0;border-radius:12px;background:#c4442b;box-shadow:0 4px 0 #7d2616;color:#fff;font:inherit;font-weight:800;font-size:18px;min-height:56px;margin-top:10px;cursor:pointer;touch-action:manipulation}.mo-go:active{transform:translateY(3px);box-shadow:0 1px 0 #7d2616}
.mo-res{border:1.5px solid var(--line);border-radius:12px;padding:10px 14px;margin-top:10px}.mo-resh{font-weight:800;font-size:15px;margin:0 0 6px;line-height:1.5}.mo-star{color:#e0a100;font-size:22px;letter-spacing:.04em}.mo-star i{color:#dcd6c8;font-style:normal}.mo-res .mo-sub{font-size:12.5px;line-height:1.7;margin:8px 0 0}
.mo-end{text-align:center;background:#fff8e2;border:1.5px solid #e5b93a;border-radius:12px;padding:10px;margin-top:10px}.mo-end b{display:block;font-size:30px;color:#a06c00;line-height:1.3}.mo-end small{display:block;font-size:12.5px;font-weight:700}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll table{min-width:520px}
.article .tbl-scroll td{vertical-align:top}.article .tbl-scroll small{color:var(--ink-2);white-space:nowrap}
.mo-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}.mo-quiz summary{cursor:pointer;font-weight:700}.mo-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (max-width:640px) and (min-height:620px){.lab #moWrap{position:sticky;top:66px;z-index:6;box-shadow:0 6px 14px -6px rgba(20,24,29,.45)}}
@media (max-width:640px){#resultPanel{padding:14px 12px}#moWrap{margin:0 -6px}.mo-ev{grid-template-columns:repeat(6,minmax(0,1fr))}.mo-ev button{grid-column:span 2}.mo-ev button.st{grid-column:span 3}.mo-grid{grid-template-columns:1fr}.mo-sum{grid-template-columns:1fr 1fr}.mo-bar{grid-template-columns:minmax(0,8em) minmax(0,1fr) 5.4em}.mo-req q{font-size:14px}}
@media (min-width:900px){#moWrap{max-width:780px;margin:0 auto}#moMeter{height:140px}#moGraph{height:180px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="mo-tabs" role="group" aria-label="モードをえらぶ">
      <button type="button" id="mLab" class="on" aria-pressed="true">🔬 力をしらべる</button>
      <button type="button" id="mGame" aria-pressed="false">🎯 らくな場所さがし</button>
    </div>
    <div id="moStage" class="lab">
    <div id="moWrap">
      <canvas id="moMain" role="img" aria-label="上から見た満員電車。人の色と、人と人をつなぐ線で、おされている力を表します。青い服のあなたを動かせます"></canvas>
      <div id="moDemo">デモ中　ボタンをおすと、あなたの番</div>
    </div>
    <div class="mo-ov"><span class="mo-leg">力 小<i></i>大</span><span class="g"><button type="button" id="moPause" aria-pressed="false">⏸ とめる</button><button type="button" id="moSnd" aria-pressed="false">🔇 音なし</button></span></div>
    <div id="moLab">
      <div class="mo-ev" role="group" aria-label="電車を動かす">
        <button type="button" data-ev="go">発車<small>後ろへ</small></button>
        <button type="button" data-ev="curve">カーブ<small>左右こうたい</small></button>
        <button type="button" data-ev="brake" class="br">ブレーキ<small>前へ</small></button>
        <button type="button" data-ev="door" class="st">ドアがしまる<small>3人おりて3人乗る</small></button>
        <button type="button" data-ev="board" class="st">つぎの駅で乗ってくる<small>4人ふえる</small></button>
      </div>
    </div>
    <div id="moGame" hidden>
      <div class="mo-chips" role="group" aria-label="むずかしさ" style="margin-top:10px">
        <button type="button" data-lv="0" class="on">やさしい</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">むずかしい</button>
      </div>
      <div id="moGameBox" aria-live="polite"></div>
    </div>
    <p class="mo-note" id="moMsg" aria-live="polite"></p>
    <canvas id="moMeter" role="img" aria-label="あなたがおされている力を、5kgのふくろの数で表した絵"></canvas>

    <div id="moLab2">
      <h2 class="mo-h">① 立つ場所を変えてみよう</h2>
      <p class="mo-hint">絵の中の「あなた」（青い服）を指で動かすか、下からえらびます。電車は、絵の右へ進んでいます。</p>
      <div class="mo-chips" role="group" aria-label="立つ場所">
        <button type="button" data-spot="0">ドアの前</button><button type="button" data-spot="1">ドア横のすみ（前がわ）</button><button type="button" data-spot="2">ドア横のすみ（後ろがわ）</button><button type="button" data-spot="5">座席の前のつり革</button><button type="button" data-spot="4">ドアの間のまん中</button><button type="button" data-spot="3">反対のドアの前</button>
      </div>
      <p class="mo-lab">足のおき方（つかまっていないとき）</p>
      <div class="mo-chips"><button type="button" data-wide="0" class="on">ふつう</button><button type="button" data-wide="1">足をひらいて ふんばる</button></div>

      <h2 class="mo-h">② 乗車率と体格差を変えてみよう</h2>
      <div class="mo-grid">
        <div class="mo-sl"><label for="sR"><span>乗車率（混雑率）</span><b id="vR"></b></label><input type="range" id="sR" min="100" max="250" step="5"><small id="vRg"></small>
          <div class="mo-chips"><button type="button" data-rate="100">100%</button><button type="button" data-rate="150">150%</button><button type="button" data-rate="180">180%</button><button type="button" data-rate="200">200%</button></div></div>
        <div class="mo-sl"><label for="sZ"><span>あなたの体格</span><b id="vZ"></b></label><input type="range" id="sZ" min="152" max="179" step="1"><small id="vZg"></small></div>
        <div class="mo-sl"><label for="sS"><span>まわりの人の体格差</span><b id="vS"></b></label><input type="range" id="sS" min="0" max="2" step="0.25"><small>0で全員が同じ体格、2で大きい人と小さい人の差が2倍</small></div>
        <div><p class="mo-lab">まわりの人の平均の体格</p><div class="mo-chips"><button type="button" data-mean="-1">小がら</button><button type="button" data-mean="0">ふつう</button><button type="button" data-mean="1">大がら</button></div>
        <p class="mo-lab">運転のしかた</p><div class="mo-chips"><button type="button" data-drive="0.5">ていねい</button><button type="button" data-drive="1">ふつう</button><button type="button" data-drive="1.25">強いブレーキ</button></div></div>
      </div>
      <div class="mo-chips"><button type="button" id="moShuf">🔀 乗っている人を変える</button></div>
    </div>
    </div>

    <h2 class="mo-h">おされた力の記録</h2>
    <canvas id="moGraph" role="img" aria-label="あなたが受けた力の、20秒間のグラフ"></canvas>
    <div class="mo-sum">
      <div><span>最大の力</span><b id="oMax">—</b><small id="oMaxS"></small></div>
      <div><span>体重の何%？</span><b id="oW">—</b><small id="oWS"></small></div>
      <div><span>動かされたきょり</span><b id="oSh">—</b><small>いちばんずれたとき</small></div>
      <div><span>絵の中の人数</span><b id="oN">—</b><small id="oNS"></small></div>
    </div>
    <p class="mo-hint">力は、電車の加速度と体の寸法をもとにした<b>モデルの計算</b>です。実際の電車ではかった値ではありません。体のばねの強さなどは、めやすの値です。</p>

    <div id="moCmpBox">
      <h2 class="mo-h">③ 6つの場所をくらべる</h2>
      <p class="mo-hint">同じ人たちの中で、あなたの場所だけを変えて「ドアがしまる → 発車 → 左カーブ → ブレーキ」を計算します（いまの②の設定を使います）。</p>
      <button type="button" class="mo-go" id="moCmp" style="background:#0b4f70;box-shadow:0 4px 0 #062f44">くらべてみる</button>
      <p class="mo-hint" id="moCmpT"></p><div id="moCmpB" aria-live="polite"></div>
      <div class="mo-chips"><button type="button" id="moToGame">🎯 わかったら「らくな場所さがし」に挑戦</button></div>
    </div>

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
const K = __CONST__, SRC = __SRC__;
// ---------- 物理（ここは画面なしでも動く） ----------
const TAU = Math.PI * 2, clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const U8 = Array.from({ length: 8 }, (_, i) => [Math.cos(i * TAU / 8), Math.sin(i * TAU / 8)]);
const hyp = (x, y) => Math.sqrt(x * x + y * y);
const wrapd = d => d > K.L / 2 ? d - K.L : d < -K.L / 2 ? d + K.L : d;
const wrapx = x => ((x % K.L) + K.L) % K.L;
const mulberry = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const CX = K.L / 2;
// z＝平均からのずれ（標準偏差の何倍か）→ 体の寸法
function bodyOf(z) {
  return { z, h: (SRC.H + SRC.Hs * z) / 1000, m: SRC.M + SRC.Ms * z, sh: (SRC.S + SRC.Ss * z) / 1000, ch: (SRC.C + SRC.Cs * z) / 1000 };
}
function setBody(p, z) { const b = bodyOf(z); p.z = z; p.h = b.h; p.m = b.m; p.a = b.sh / 2 + K.CLOTH; p.b = b.ch / 2 + K.CLOTH; p.hl = p.a - p.b; p.I = p.m * (p.a * p.a + p.b * p.b) / 4; }
const SPOTS = [
  { id: 'door', x: CX, y: 0.19, th: 0, z: 1 },                        // ドアの前（ひらく側）
  { id: 'cornF', x: CX + K.VH - 0.14, y: 0.27, th: Math.PI / 2, z: 1 },    // ドア横のすみ・前がわ（進む方）
  { id: 'cornR', x: CX - K.VH + 0.14, y: 0.27, th: Math.PI / 2, z: 1 },    // ドア横のすみ・後ろがわ
  { id: 'opp', x: CX, y: K.W - 0.19, th: 0, z: 1 },                    // 反対のドアの前
  { id: 'mid', x: CX, y: K.W / 2, th: 0, z: 1 },                      // ドアとドアのあいだ
  { id: 'strap', x: CX + K.VH + 0.92, y: K.SD + 0.17, th: 0 },          // 座席の前のつり革
];
class Crowd {
  constructor(o) {
    this.o = o; this.R = mulberry(o.seed || 1); this.t = 0; this.P = []; this.C = []; this.ev = []; this.q = [];
    this.ax = this.ay = 0; this.gap = 0; this.door = 'closed'; this.dt0 = 0; this.pairs = []; this.np = 0; this.id = 1; this.moving = 1; this.bump = 0;
    this.max = 0; this.sum = 0; this.ns = 0; this.wide = !!o.wide; this.drive = o.drive || 1;
    const seats = K.SEATS, total = Math.max(seats + 1, Math.round(K.CAP * o.rate / 100)); this.total = total;
    this.stand = total - Math.min(seats, total - 1);
    const sp = SPOTS[o.spot || 0];
    this.you = this.add(o.x ?? sp.x, o.y ?? sp.y, sp.th, o.z || 0); this.you.you = 1; this.you.spot = o.spot || 0;
    this.fill(this.stand - 1); this.relax(3.2); this.holds(); for (const p of this.P) { p.hx = p.fx; p.hy = p.fy; }
  }
  gauss() { let u = 0, v = 0; while (!u) u = this.R(); v = this.R(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(TAU * v); }
  add(x, y, th, z) {
    const p = { id: this.id++, x: wrapx(x), y, th, th0: th, vx: 0, vy: 0, w: 0, fx: wrapx(x), fy: y, F: 0, Fs: 0, D: new Float32Array(8), ax: 0, ay: 0, tq: 0, hold: 0, look: Math.floor(this.R() * 1e6), nerve: K.NERVE + (1 - K.NERVE) * this.R(), drive: 0, sx: 0, sy: 0 };
    setBody(p, z); this.P.push(p); return p;
  }
  zs() { return clamp((this.o.mean || 0) + this.gauss() * (this.o.spread ?? 1), -2.6, 2.6); }
  fill(n) {
    const R = this.R, S = [];
    for (const s of [K.SD + 0.17, K.W - K.SD - 0.17]) for (let i = 0; i < 7; i++) S.push([CX + K.VH + 0.23 + i * 0.46, s, 0]);
    for (const sx of [-1, 1]) for (const y of [0.27, K.W - 0.27]) S.push([CX + sx * (K.VH - 0.14), y, Math.PI / 2]);
    for (let i = S.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [S[i], S[j]] = [S[j], S[i]]; }
    const y0 = this.you, far = s => hyp(wrapd(s[0] - y0.x), s[1] - y0.y) > 0.33;
    for (const s of S) { if (n <= 0) return; if (!far(s)) continue; n--; this.add(s[0] + (R() - .5) * .04, s[1], s[2] + (R() - .5) * .3, this.zs()); }
    while (n-- > 0) {
      let best = null, bd = -1; const v = R() < K.DOORBIAS;
      for (let k = 0; k < 14; k++) {
        const x = v ? CX + (R() * 2 - 1) * (K.VH - .15) : CX + K.VH + R() * (K.L - 2 * K.VH), y = v ? .16 + R() * (K.W - .32) : K.SD + .3 + R() * (K.W - 2 * K.SD - .6);
        let d = 9; for (const p of this.P) d = Math.min(d, hyp(wrapd(p.x - x), p.y - y)); if (d > bd) { bd = d; best = [x, y]; }
      }
      this.add(best[0], best[1], (R() - .5) * TAU, this.zs());
    }
  }
  relax(sec) { const you = this.you, sx = you.x, sy = you.y; this.relaxing = 1; const ob = this.bump; this.bump = 0; for (let t = 0; t < sec; t += K.DT) this.step(K.DT); this.relaxing = 0; this.bump = ob; for (const p of this.P) { p.vx = p.vy = p.w = 0; p.fx = p.x; p.fy = p.y; p.Fs = p.F; } this.max = this.sum = this.ns = 0; }
  // つり革・柱：いちばん近い人が1人ずつつかまる
  holds() {
    for (const p of this.P) { p.hold = 0; p.strap = null; }
    const give = (x, y, r, t) => { let b = null, bd = r; for (const p of this.P) { if (p.hold || p.y < 0) continue; let d = hyp(wrapd(p.x - x), p.y - y); if (p.you) d *= .55; if (d < bd) { bd = d; b = p; } } if (b) { b.hold = t; b.strap = [x, y]; } };
    for (const sx of [-1, 1]) for (const y of [.12, K.W - .12]) give(CX + sx * (K.VH - .03), y, .34, 2);
    for (const y of [K.RAIL, K.W - K.RAIL]) for (let i = 0; i < K.NSTRAP; i++) give((i + .5) * K.L / K.NSTRAP, y, .27, 1);
  }
  push(type, o) { this.q.push({ type, ...o }); }
  busy() { return this.ev.length > 0 || this.q.length > 0 || this.door !== 'closed'; }
  start(e) {
    const g = this.drive, A = { go: [K.A_GO * Math.min(1, g), 0, .9, 2.4, .7], brake: [g > 1 ? -K.A_EB : -K.A_BR * g, 0, .8, 2.4, .22], curveL: [0, K.A_CV * Math.min(1, g), .9, 2.4, .9], curveR: [0, -K.A_CV * Math.min(1, g), .9, 2.4, .9] }[e.type];
    if (A) this.ev.push({ type: e.type, t: 0, ax: A[0], ay: A[1], r: A[2], h: A[3], f: A[4] });
    else { this.door = 'opening'; this.dt0 = 0; this.board = { n: e.n, off: e.off || 0, k: 0 }; this.ev.push({ type: e.type, t: 0, door: 1 }); this.moving = 0; }
  }
  stepEvents(dt) {
    if (!this.ev.length && this.q.length) this.start(this.q.shift());
    let ax = 0, ay = 0;
    for (const e of this.ev) { if (e.door) continue; e.t += dt; const s = e.t < e.r ? smooth(e.t / e.r) : e.t < e.r + e.h ? 1 : 1 - smooth((e.t - e.r - e.h) / e.f); ax += e.ax * s; ay += e.ay * s; }
    this.ev = this.ev.filter(e => e.door ? this.door !== 'closed' : e.t < e.r + e.h + e.f + .5);
    if (this.bump) { ax += this.bump * .5 * Math.sin(this.t * 9.1); ay += this.bump * Math.sin(this.t * 7.3 + 1.3 * Math.sin(this.t * 2.1)); }
    this.ax = ax; this.ay = ay;
    if (this.door !== 'closed') {
      this.dt0 += dt; const b = this.board;
      if (this.door === 'opening') {
        this.gap = K.DH * smooth(this.dt0 / .7);
        if (this.dt0 > .8) {
          this.door = 'open'; this.dt0 = 0;
          // 降りる人：ドアの近くから（あなた以外）
          const c = this.P.filter(p => !p.you).sort((p, q) => hyp(wrapd(p.x - CX), p.y) - hyp(wrapd(q.x - CX), q.y)).slice(0, b.off * 2); for (let i = 0; i < b.off; i++) { const p = c[i * 2 + 1 < c.length ? i * 2 + 1 : i]; if (p) this.P.splice(this.P.indexOf(p), 1); }
        }
      } else if (this.door === 'open') {
        if (b.k < b.n && this.dt0 > b.k * .34 && this.dt0 > 0) { const i = b.k++; const p = this.add(CX + (i % 3 - 1) * .4 + (this.R() - .5) * .08, -.42 - (this.R()) * .06, (this.R() - .5) * .5, this.zs()); p.drive = 1; p.fx = p.x; p.fy = p.y; }
        const out = this.P.filter(p => p.y < .12);
        if (b.k >= b.n && (!out.length && this.dt0 > b.n * .34 + .5 || this.dt0 > b.n * .34 + 3.2)) { this.door = 'closing'; this.dt0 = 0; }
      } else {
        this.gap = K.DH * (1 - smooth(this.dt0 / 1.1));
        if (this.dt0 > 1.2) { this.gap = 0; this.door = 'closed'; this.moving = 1; for (const p of this.P) { p.drive = 0; if (p.y < 0) p.y = .1; p.hx = p.x; p.hy = p.y; } this.total = this.P.length + K.SEATS; this.stand = this.P.length; this.holds(); }
      }
    }
  }
  build() {
    const P = this.P, L = this.pairs; let n = 0;
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const a = P[i], b = P[j], dx = wrapd(b.x - a.x), dy = b.y - a.y, r = a.a + b.a + .1; if (dx * dx + dy * dy < r * r) { L[n++] = a; L[n++] = b; } }
    this.np = n;
  }
  hit(a, b, nx, ny, d, px, py, dt) { // a が b（null＝かべ）から n の向きにおされる
    let rvx = a.vx - a.w * (py - a.y), rvy = a.vy + a.w * (px - a.xx);
    if (b) { rvx -= b.vx - b.w * (py - b.y); rvy -= b.vy + b.w * (px - b.xx); }
    const vn = rvx * nx + rvy * ny, tx = -ny, ty = nx, vt = rvx * tx + rvy * ty;
    const fn = Math.min(K.FCAP, Math.max(0, K.KN * d - K.CN * vn)); if (fn <= 0) return;
    const ft = clamp(-K.CT * vt, -K.MU * fn, K.MU * fn), fx = fn * nx + ft * tx, fy = fn * ny + ft * ty;
    a.ax += fx; a.ay += fy; a.tq += (px - a.xx) * fy - (py - a.y) * fx; a.cx += fn * nx; a.cy += fn * ny;
    for (let k = 0; k < 8; k++) { const c = nx * U8[k][0] + ny * U8[k][1]; if (c > 0) a.D[k] += fn * c; else if (b) b.D[k] -= fn * c; }
    if (b) { b.ax -= fx; b.ay -= fy; b.tq -= (px - b.xx) * fy - (py - b.y) * fx; b.cx -= fn * nx; b.cy -= fn * ny; }
    if (this.rec && fn > 4) this.C.push(a, b, px, py, fn, nx, ny);
  }
  step(dt) {
    this.t += dt; if (!this.relaxing) this.stepEvents(dt);
    const P = this.P; if (!(this.sc = (this.sc | 0) + 1 & 7) || !this.np) this.build();
    if (this.rec) this.C.length = 0;
    for (const p of P) { p.ax = -p.m * this.ax; p.ay = -p.m * this.ay; p.tq = 0; p.cx = p.cy = p.sx = p.sy = 0; p.D.fill(0); p.ux = Math.cos(p.th) * p.hl; p.uy = Math.sin(p.th) * p.hl; p.xx = p.x; }
    // 人と人（長丸どうし）
    for (let q = 0; q < this.np; q += 2) {
      const a = this.pairs[q], b = this.pairs[q + 1], dx = wrapd(b.x - a.x), dy = b.y - a.y, rr = a.a + b.a + K.GAP; if (dx * dx + dy * dy > rr * rr) continue;
      // 2本の線分のいちばん近い点（中心±u）
      const A = a.ux * a.ux + a.uy * a.uy + 1e-9, E = b.ux * b.ux + b.uy * b.uy + 1e-9, B = a.ux * b.ux + a.uy * b.uy, c = a.ux * dx + a.uy * dy, f = b.ux * dx + b.uy * dy, den = A * E - B * B;
      let s = den > 1e-9 ? clamp((c * E - B * f) / den, -1, 1) : 0, t = (B * s - f) / E; if (t < -1) { t = -1; s = clamp((c - B) / A, -1, 1); } else if (t > 1) { t = 1; s = clamp((c + B) / A, -1, 1); }
      const p1x = a.ux * s, p1y = a.uy * s, p2x = dx + b.ux * t, p2y = dy + b.uy * t; let nx = p1x - p2x, ny = p1y - p2y, d = hyp(nx, ny); if (d < 1e-5) { nx = -dx || .01; ny = -dy; d = hyp(nx, ny); }
      nx /= d; ny /= d; const pen = a.b + b.b - d;
      if (pen > -K.GAP) { const g = Math.min(1, (pen + K.GAP) / K.GAP); a.sx += nx * g; a.sy += ny * g; b.sx -= nx * g; b.sy -= ny * g; }
      if (pen > 0) { b.xx = a.x + dx; this.hit(a, b, nx, ny, pen, a.x + p1x - nx * (a.b - pen / 2), a.y + p1y - ny * (a.b - pen / 2), dt); b.xx = b.x; }
    }
    // かべ・座席・ドア
    for (const p of P) for (let e = -1; e <= 1; e += 2) {
      const X = p.x + p.ux * e, Y = p.y + p.uy * e, r = p.b, u = wrapd(X - CX), au = Math.abs(u), su = u < 0 ? -1 : 1;
      // 下のかべ（ドアがあいている所は、ぬける）
      if (Y < r) { if (au >= this.gap) this.hit(p, null, 0, 1, Math.min(r - Y, r * 1.6), X, Y - r, dt); else { const qx = this.gap - au, d = hyp(qx, Math.max(0, Y)); if (d < r && d > 1e-4) this.hit(p, null, -su * qx / d, Math.max(0, Y) / d, r - d, X + su * qx, Math.max(0, Y), dt); } }
      if (Y > K.W - r) this.hit(p, null, 0, -1, r - (K.W - Y), X, Y + r, dt);
      // 座席（すわっている人のひざまで）
      for (let s = 0; s < 2; s++) {
        const y = s ? K.W - Y : Y, sg = s ? -1 : 1, qx = K.VH - au, qy = y - K.SD;
        if (qx < r && qy < r) {
          if (qx <= 0 && qy <= 0) { if (-qx < -qy) this.hit(p, null, -su, 0, r - qx, X + su * qx, Y, dt); else this.hit(p, null, 0, sg, r - qy, X, Y - sg * qy, dt); }
          else if (qx <= 0) this.hit(p, null, 0, sg, r - qy, X, Y - sg * qy, dt);
          else if (qy <= 0) this.hit(p, null, -su, 0, r - qx, X + su * qx, Y, dt);
          else { const d = hyp(qx, qy); if (d < r) this.hit(p, null, -su * qx / d, sg * qy / d, r - d, X + su * qx, Y - sg * qy, dt); }
        }
      }
    }
    // 足のふんばり・つり革
    for (const p of P) {
      let lim = p.m / 60 * (p.hold ? K.HOLD1 : K.HOLD0 * (p.you ? 1 : p.nerve)), ks = p.hold ? K.KS1 : K.KS0;
      if (p.you) { if (this.wide && !p.hold) lim *= K.WIDE; }
      let ex = wrapd(p.fx - p.x), ey = p.fy - p.y, el = hyp(ex, ey);
      if (this.relaxing) { p.fx = p.x; p.fy = p.y; ex = ey = el = 0; }
      if (el * ks > lim) { const s = lim / ks / el; ex *= s; ey *= s; p.fx = wrapx(p.x + ex); p.fy = p.y + ey; }
      let gx = ex * ks, gy = ey * ks;
      if (p.drive && p.y < .3) { gy += K.DRIVE; gx += -wrapd(p.x - CX) * 120; }
      const cd = this.relaxing ? 260 : K.CS;
      p.supx = gx; p.supy = gy;
      p.ax += gx - cd * p.vx; p.ay += gy - cd * p.vy; if (this.relaxing) { p.ax += p.sx * 26; p.ay += p.sy * 26; }
      // 足の置き場を、らくな方へ少しずつ動かす
      if (!this.relaxing) {
        const c = (p.you ? .35 : 1), cr = K.CREEP * c; p.fx = wrapx(p.fx + (p.cx * cr + p.sx * K.SPREAD * c + (p.hx === undefined ? 0 : wrapd(p.hx - p.fx) * K.HOME)) * dt); p.fy += (p.cy * cr + p.sy * K.SPREAD * c + (p.hy === undefined ? 0 : (p.hy - p.fy) * K.HOME)) * dt;
        if (p.drive) { p.fx = p.x; p.fy = p.y; }
      }
      p.tq += clamp(wrapA(p.th0 - p.th) * K.KT, -K.TQ, K.TQ) - K.CW * p.w;
      p.vx += p.ax / p.m * dt; p.vy += p.ay / p.m * dt; p.w += p.tq / p.I * dt;
      const v = hyp(p.vx, p.vy); if (v > 2.2) { p.vx *= 2.2 / v; p.vy *= 2.2 / v; } p.w = clamp(p.w, -5, 5);
      if (this.relaxing && p.you) { p.vx *= .2; p.vy *= .2; p.w *= .2; }
      p.x = wrapx(p.x + p.vx * dt); p.y += p.vy * dt; p.th += p.w * dt;
      let mx = 0; for (let k = 0; k < 8; k++) if (p.D[k] > mx) mx = p.D[k]; p.F = mx; p.Fs += (mx - p.Fs) * Math.min(1, dt / K.TAU);
    }
    const F = this.you.Fs; if (F > this.max) this.max = F; this.sum += F * dt; this.ns += dt;
  }
}
const wrapA = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };
const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
// ---------- 画面 ----------
const $ = id => document.getElementById(id), MQ = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : null, RM = !!(MQ && MQ.matches);
const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
const SN = { door: 'ドアの前', cornF: 'ドア横のすみ（前がわ）', cornR: 'ドア横のすみ（後ろがわ）', opp: '反対のドアの前', mid: 'ドアの間のまん中', strap: '座席の前のつり革' };
const EN = { go: '発車', brake: 'ブレーキ', curveL: '左カーブ', curveR: '右カーブ', board: '乗ってくる', door: 'ドアがしまる' };
const S = { rate: 180, z: 0, mean: 0, spread: 1, spot: 1, wide: false, drive: 1, seed: 7, x: null, y: null };
let mode = 'lab', running = true, demo = true, demoT = .9, demoI = 0, cr = null, vis = true, onScreen = true, sound = false;
let W = 0, Hh = 0, sc = 1, dpr = 1, OX = 0, OY = 0; const TOP = .44, BOT = .62;
const cv = $('moMain'), g = cv.getContext('2d'), mt = $('moMeter'), gm = mt.getContext('2d'), gr = $('moGraph'), gg = gr.getContext('2d');
const X = x => x * sc, Y = y => (TOP + K.W - y) * sc;
const kg = n => n / 9.8, f0 = n => String(Math.round(n)), kgs = n => { const k = kg(n); return k < .05 ? '0' : k < 10 ? k.toFixed(1) : f0(k); };
// 力の色（0→うすい黄→だいだい→朱→赤むらさき）
const HEAT = [[0, 255, 236, 150], [.25, 255, 201, 60], [.5, 247, 135, 32], [.75, 214, 62, 38], [1, 134, 24, 70]];
function heatRGB(t) { t = clamp(t, 0, 1); for (let i = 1; i < HEAT.length; i++) if (t <= HEAT[i][0]) { const a = HEAT[i - 1], b = HEAT[i], u = (t - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(k => Math.round(lerp(a[k], b[k], u))); } return [134, 24, 70]; }
const heatT = F => Math.pow(clamp(F / 300, 0, 1), .62), css = c => `rgb(${c[0]},${c[1]},${c[2]})`;
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
const rr = (c, x, y, w, h, r) => { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); };

// ---- 人の絵（上から見た形）をあらかじめ作る ----
const CLOTH = [[52, 64, 86], [122, 130, 138], [84, 96, 108], [74, 98, 92], [178, 182, 184], [66, 70, 82], [82, 108, 136], [98, 118, 112]], YOU = [28, 126, 168];
const BODY = {}, HEAD = []; const BW = 132, BH = 84;
function bodySprite(st, bin, face) {
  const key = st * 100 + bin * 2 + face; if (BODY[key]) return BODY[key];
  const c = mk(BW, BH), k = c.getContext('2d'), base = st === 9 ? YOU : CLOTH[st % CLOTH.length], h = heatRGB(bin / 10), w = bin ? .5 + bin * .045 : 0, col = base.map((v, i) => Math.round(lerp(v, h[i], w)));
  const sh = f => css(col.map(v => Math.round(clamp(v * f, 0, 255)))), dir = face ? -1 : 1;
  k.translate(BW / 2, BH / 2);
  // 背中のリュック・前にかかえたかばん
  if (st % 4 === 1 && st !== 9) { k.fillStyle = 'rgba(40,36,34,.92)'; rr(k, -20, dir > 0 ? 14 : -40, 40, 26, 9); k.fill(); k.strokeStyle = 'rgba(255,255,255,.25)'; k.lineWidth = 2; rr(k, -13, dir > 0 ? 22 : -34, 26, 10, 4); k.stroke(); }
  // うで
  for (const s of [-1, 1]) { const q = k.createRadialGradient(s * 47 - 6, -8, 2, s * 47, 0, 24); q.addColorStop(0, sh(1.22)); q.addColorStop(1, sh(.6)); k.fillStyle = q; k.beginPath(); k.ellipse(s * 45, dir * 3, 17, 24, s * .12 * dir, 0, TAU); k.fill(); }
  // 胴（肩からせなか）
  const q = k.createLinearGradient(-20, -34, 22, 36); q.addColorStop(0, sh(1.32)); q.addColorStop(.45, sh(1)); q.addColorStop(1, sh(.58)); k.fillStyle = q;
  k.beginPath(); k.moveTo(-52, 0); k.bezierCurveTo(-54, -24, -30, -33, 0, -33); k.bezierCurveTo(30, -33, 54, -24, 52, 0); k.bezierCurveTo(54, 24, 30, 33, 0, 33); k.bezierCurveTo(-30, 33, -54, 24, -52, 0); k.fill();
  k.strokeStyle = sh(.45); k.lineWidth = 1.6; k.stroke();
  // ぬい目・えり・前立て
  k.strokeStyle = sh(.62); k.lineWidth = 2; k.beginPath(); k.moveTo(-34, -22); k.quadraticCurveTo(-28, 0, -34, 22); k.moveTo(34, -22); k.quadraticCurveTo(28, 0, 34, 22); k.stroke();
  k.fillStyle = sh(1.45); k.beginPath(); k.ellipse(0, -dir * 4, 21, 17, 0, 0, TAU); k.fill(); k.fillStyle = sh(.5); k.beginPath(); k.ellipse(0, -dir * 6, 16, 13, 0, 0, TAU); k.fill();
  k.strokeStyle = 'rgba(255,255,255,.28)'; k.lineWidth = 3; k.beginPath(); k.ellipse(-4, -4, 44, 24, 0, Math.PI * 1.1, Math.PI * 1.6); k.stroke();
  return BODY[key] = c;
}
function headSprites() {
  const V = [['#22201f', 0], ['#4a3022', 1], ['#1d1c22', 2], ['#6b4a30', 0], ['#8d8b88', 0], ['#2b2523', 1], ['#35507a', 3], ['#28221f', 4]];
  for (const [hair, ty] of V) for (let f = 0; f < 2; f++) {
    const c = mk(72, 80), k = c.getContext('2d'); k.translate(36, 40); if (f) k.scale(1, -1);
    k.fillStyle = '#e6b590'; for (const s of [-1, 1]) { k.beginPath(); k.ellipse(s * 25, -2, 5, 8, 0, 0, TAU); k.fill(); }
    k.fillStyle = '#f0c5a0'; k.beginPath(); k.ellipse(0, -6, 23, 27, 0, 0, TAU); k.fill(); k.fillStyle = '#dfa883'; k.beginPath(); k.ellipse(0, -33, 5, 5, 0, 0, TAU); k.fill();
    if (ty === 2) { k.fillStyle = hair; k.beginPath(); k.ellipse(0, 32, 8, 7, 0, 0, TAU); k.fill(); }
    const q = k.createRadialGradient(-8, f ? 12 : -10, 3, 0, 3, 33); q.addColorStop(0, ty === 3 ? '#6b8cc0' : '#ffffff55'); q.addColorStop(.3, hair); q.addColorStop(1, hair);
    k.fillStyle = hair; k.beginPath(); k.ellipse(0, 4, ty === 1 ? 28 : 25, ty === 1 ? 29 : 26, 0, 0, TAU); k.fill(); k.fillStyle = q; k.fill();
    if (ty === 3) { k.fillStyle = '#2b4468'; k.beginPath(); k.ellipse(0, -22, 20, 11, 0, Math.PI, TAU); k.fill(); k.fillStyle = '#dbe5f5'; k.beginPath(); k.arc(0, 4, 3, 0, TAU); k.fill(); }
    else { k.strokeStyle = 'rgba(255,255,255,.17)'; k.lineWidth = 2; for (let i = -2; i <= 2; i++) { k.beginPath(); k.moveTo(i * 3, 12); k.quadraticCurveTo(i * 9, -4, i * 8, -17); k.stroke(); } if (ty === 4) { k.strokeStyle = '#d9d9d9'; k.lineWidth = 3; k.beginPath(); k.moveTo(-24, -14); k.lineTo(24, -14); k.stroke(); } }
    k.strokeStyle = 'rgba(0,0,0,.28)'; k.lineWidth = 1.4; k.beginPath(); k.ellipse(0, 4, 25, 26, 0, 0, TAU); k.stroke(); HEAD.push(c);
  }
}
headSprites();
const SHD = (() => { const c = mk(96, 64), k = c.getContext('2d'); k.translate(48, 32); k.scale(1.5, 1); const q = k.createRadialGradient(0, 0, 8, 0, 0, 31); q.addColorStop(0, 'rgba(24,18,30,.55)'); q.addColorStop(.6, 'rgba(24,18,30,.33)'); q.addColorStop(1, 'rgba(24,18,30,0)'); k.fillStyle = q; k.fillRect(-48, -32, 96, 64); return c; })();

// ---- 車内の絵 ----
let bg = null, fg = null;
function drawBody(c, st, bin, face, x, y, th, a, b, s) { c.save(); c.translate(x, y); c.rotate(-th); c.drawImage(bodySprite(st, bin, face), -a * s * 1.27, -b * s * 1.27, a * s * 2.54, b * s * 2.54); c.restore(); }
function buildBg() {
  const R = mulberry(5), w = cv.width, h = cv.height, s = sc * dpr; bg = mk(w, h); const k = bg.getContext('2d'), x = v => v * s, y = v => (TOP + K.W - v) * s;
  // 床
  const q = k.createLinearGradient(0, y(K.W), 0, y(0)); q.addColorStop(0, '#a9a091'); q.addColorStop(.5, '#c9c0ae'); q.addColorStop(1, '#b3a997'); k.fillStyle = q; k.fillRect(0, y(K.W), w, K.W * s);
  for (let i = 0; i < 1500; i++) { k.fillStyle = R() < .5 ? 'rgba(70,58,46,.13)' : 'rgba(255,252,240,.2)'; k.fillRect(R() * w, y(K.W * R()), 1.4 * dpr, 1.4 * dpr); }
  // 天井の明かりのうつりこみ
  for (const yy of [.98, 1.82]) { const q2 = k.createLinearGradient(0, y(yy + .2), 0, y(yy - .2)); q2.addColorStop(0, 'rgba(255,255,245,0)'); q2.addColorStop(.5, 'rgba(255,255,245,.34)'); q2.addColorStop(1, 'rgba(255,255,245,0)'); k.fillStyle = q2; k.fillRect(0, y(yy + .2), w, .4 * s); }
  // ドアの足もと（すべり止めの黄色）
  for (const yy of [0, K.W - .2]) { k.fillStyle = '#d8a92a'; k.fillRect(x(CX - .65), y(yy + .2), 1.3 * s, .2 * s); k.fillStyle = 'rgba(80,55,0,.28)'; for (let i = 0; i < 26; i++) for (let j = 0; j < 4; j++) { k.beginPath(); k.arc(x(CX - .625 + i * .05), y(yy + .025 + j * .05), .011 * s, 0, TAU); k.fill(); } }
  // 座席と、すわっている人
  for (const side of [0, 1]) for (let i = 0; i < 7; i++) for (const wr of [0, -K.L]) {
    const cx = CX + K.VH + .23 + i * .46 + wr; if (cx < -.4 || cx > K.L + .4) continue; const yy = v => side ? y(K.W - v) : y(v), d = side ? 1 : -1;
    if (cx - .23 > K.L || cx + .23 < 0) continue;
    k.fillStyle = 'rgba(30,22,20,.26)'; k.fillRect(x(cx - .23), Math.min(yy(.42), yy(.56)), .46 * s, .14 * s);
    const q3 = k.createLinearGradient(0, yy(0), 0, yy(.45)); q3.addColorStop(0, '#22584d'); q3.addColorStop(.3, '#3b8573'); q3.addColorStop(.9, '#4d9d89'); q3.addColorStop(1, '#2a6557'); k.fillStyle = q3; rr(k, x(cx - .222), Math.min(yy(.02), yy(.45)), .444 * s, .43 * s, .06 * s); k.fill();
    k.fillStyle = 'rgba(255,255,255,.13)'; for (let a = 0; a < 5; a++) for (let b = 0; b < 5; b++) if ((a + b) % 2) k.fillRect(x(cx - .19 + a * .08), yy(.06 + b * .08) - .02 * s, .03 * s, .03 * s);
    const st = Math.floor(R() * 8), hd = Math.floor(R() * 8), cl = ['#39404f', '#5a5048', '#2f3b52', '#6d6a64'][Math.floor(R() * 4)];
    // ひざ・足
    for (const lg of [-1, 1]) { k.fillStyle = cl; rr(k, x(cx + lg * .075 - .058), Math.min(yy(.2), yy(.6)), .116 * s, .4 * s, .05 * s); k.fill(); k.fillStyle = 'rgba(255,255,255,.12)'; rr(k, x(cx + lg * .075 - .04), Math.min(yy(.26), yy(.56)), .035 * s, .3 * s, .02 * s); k.fill(); k.fillStyle = '#1f1c1c'; k.beginPath(); k.ellipse(x(cx + lg * .08), yy(.6), .042 * s, .06 * s, 0, 0, TAU); k.fill(); }
    k.drawImage(SHD, x(cx - .25), yy(.21) - .13 * s, .56 * s, .3 * s); drawBody(k, st, 0, side ? 1 : 0, x(cx), yy(.17), 0, .215, .115, s);
    if (R() < .55) { k.fillStyle = '#1b1f27'; rr(k, x(cx - .03), yy(.4) - .05 * s, .06 * s, .1 * s, .01 * s); k.fill(); k.fillStyle = '#9fd3e8'; k.fillRect(x(cx - .022), yy(.4) - .04 * s, .044 * s, .08 * s); }
    const hh = .2 * s; k.drawImage(HEAD[hd * 2 + (side ? 1 : 0)], x(cx) - hh * .45, yy(.2) - hh / 2, hh * .9, hh);
  }
  // かべ
  for (const side of [0, 1]) { const y0 = side ? y(K.W + .13) : y(0), q4 = k.createLinearGradient(0, y0, 0, y0 + .13 * s); q4.addColorStop(0, side ? '#8d9196' : '#f7f4ec'); q4.addColorStop(.35, '#dcd8cd'); q4.addColorStop(1, side ? '#f3efe4' : '#7c8187'); k.fillStyle = q4; for (const [a, b] of [[0, CX - .65], [CX + .65, K.L]]) k.fillRect(x(a), y0, (b - a) * s, .13 * s); }
  const q5 = k.createLinearGradient(0, y(K.W), 0, y(K.W - .16)); q5.addColorStop(0, 'rgba(20,14,20,.38)'); q5.addColorStop(1, 'rgba(20,14,20,0)'); k.fillStyle = q5; k.fillRect(0, y(K.W), w, .16 * s);
  // 仕切り
  for (const u of [-1, 1]) for (const side of [0, 1]) { const px = CX + u * (K.VH + .012), ya = side ? y(K.W) : y(.52), hgt = .52 * s; k.fillStyle = 'rgba(20,14,20,.25)'; k.fillRect(x(px) + .01 * s, ya + .03 * s, .06 * s, hgt); const q6 = k.createLinearGradient(x(px - .025), 0, x(px + .025), 0); q6.addColorStop(0, '#f4fbff'); q6.addColorStop(.5, '#9fc3cf'); q6.addColorStop(1, '#6b8f9c'); k.fillStyle = q6; rr(k, x(px - .025), ya, .05 * s, hgt, .02 * s); k.fill(); }
}
const leg = {}; let px0 = 0, vv = 1, plat = 0, lx = 0, ly = 0, lvx = 0, lvy = 0;
function drawOutside() {
  const w = W, st = plat;
  for (const side of [0, 1]) {
    const y0 = side ? 0 : Y(-.13), h = side ? (TOP - .13) * sc : (BOT - .13) * sc + 1; g.save(); g.beginPath(); g.rect(0, y0, w, h); g.clip();
    g.fillStyle = side ? '#4b4f55' : '#55524e'; g.fillRect(0, y0, w, h);
    const pit = .46 * sc, off = ((px0 * sc) % pit + pit) % pit, bl = clamp(vv, 0, 1); g.fillStyle = `rgba(120,108,96,${.9 - bl * .55})`; for (let i = -1; i * pit < w + pit; i++) g.fillRect(i * pit - off - bl * .12 * sc, y0 + h * .08, (.17 + bl * .24) * sc, h * .72);
    g.fillStyle = '#b9bcc0'; g.fillRect(0, y0 + h * .3, w, .045 * sc); g.fillStyle = '#6a5a50'; g.fillRect(0, y0 + h * .3 + .045 * sc, w, .02 * sc);
    if (!side && st > .01) {
      const sl = (1 - st) * w * 1.1; g.translate(sl, 0); g.fillStyle = '#b8b4ac'; g.fillRect(0, y0, w, h); g.strokeStyle = 'rgba(80,76,70,.35)'; g.lineWidth = 1; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(i * .45 * sc, y0); g.lineTo(i * .45 * sc, y0 + h); g.stroke(); }
      g.fillStyle = '#efb71c'; g.fillRect(0, y0 + .2 * sc, w, .15 * sc); g.fillStyle = 'rgba(120,80,0,.4)'; for (let i = 0; i * .075 < 5; i++) for (let j = 0; j < 2; j++) { g.beginPath(); g.arc((i + .5) * .075 * sc, y0 + (.24 + j * .07) * sc, .018 * sc, 0, TAU); g.fill(); }
      g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(0, y0, w, .03 * sc);
    }
    g.restore();
  }
}
function drawDoors(gap) {
  for (const side of [0, 1]) for (const u of [-1, 1]) {
    const gp = side ? 0 : gap, a = CX + (u > 0 ? gp : -gp - .65), y0 = side ? Y(K.W + .1) : Y(-.02), h = .08 * sc;
    g.save(); g.beginPath(); g.rect(X(CX - .66), y0 - 3, 1.32 * sc, h + 6); g.clip(); const q = g.createLinearGradient(0, y0, 0, y0 + h); q.addColorStop(0, '#eef2f4'); q.addColorStop(.5, '#9ba6ad'); q.addColorStop(1, '#667078'); g.fillStyle = q; g.fillRect(X(a), y0, .65 * sc, h); g.fillStyle = '#7fc0d8'; g.fillRect(X(a + .13), y0 + h * .3, .39 * sc, h * .36); g.fillStyle = '#2b2f33'; g.fillRect(X(u > 0 ? a : a + .632), y0, .018 * sc, h); g.restore();
  }
}
const eachX = (x, m, f) => { f(x); if (x < m) f(x + K.L); else if (x > K.L - m) f(x - K.L); };
function drawScene() {
  if (!W) return; const c = cr, P = c.P; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.save(); g.clearRect(0, 0, W, Hh);
  drawOutside(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bg, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0); drawDoors(c.gap);
  const pulse = .5 + .5 * Math.sin(performance.now() / 300);
  // かげ
  for (const p of P) eachX(p.dx, .4, x => { g.save(); g.translate(X(x) + .055 * sc, Y(p.dy) + .075 * sc); g.rotate(-p.th); g.drawImage(SHD, -p.a * sc * 1.25, -p.b * sc * 1.5, p.a * sc * 2.5, p.b * sc * 3); g.restore(); });
  const ord = P.slice().sort((a, b) => b.dy - a.dy);
  for (const p of ord) { const bin = p.Fs < 6 ? 0 : clamp(Math.ceil(heatT(p.Fs) * 10), 1, 10); eachX(p.dx, .4, x => { if (p.you) { g.save(); g.translate(X(x), Y(p.dy)); g.rotate(-p.th); g.strokeStyle = '#fff'; g.lineWidth = 4 + pulse * 2; g.beginPath(); g.ellipse(0, 0, p.a * sc * 1.12, p.b * sc * 1.24, 0, 0, TAU); g.stroke(); g.strokeStyle = '#0b4f70'; g.lineWidth = 2; g.stroke(); g.restore(); } drawBody(g, p.you ? 9 : p.look % 8, bin, p.you ? 0 : p.look >> 4 & 1, X(x), Y(p.dy), p.th, p.a, p.b, sc); }); }
  // 力の線
  g.lineCap = 'round'; const min = 9;
  for (const pass of [0, 1]) for (const k in leg) { const L = leg[k], a = L.a, b = L.b; if (L.f < min) continue; const w = clamp(.8 + L.f / 26, 1.2, 9) * Math.max(1, sc / 90); let x1 = a.dx, y1 = a.dy, x2, y2; if (b) { x2 = a.dx + wrapd(b.dx - a.dx); y2 = b.dy; } else { x2 = a.dx + wrapd(L.x - a.x); y2 = L.y; }
    g.strokeStyle = pass ? css(heatRGB(heatT(L.f) * .72 + .28)) : 'rgba(255,252,235,.85)'; g.lineWidth = pass ? w : w + 2.6; for (const o of x1 < .5 || x2 < .2 ? [0, K.L] : x1 > K.L - .5 || x2 > K.L - .2 ? [0, -K.L] : [0]) { g.beginPath(); g.moveTo(X(x1 + o), Y(y1)); g.lineTo(X(x2 + o), Y(y2)); g.stroke(); }
    if (!b && pass && L.f > 30) { g.fillStyle = '#fffbe6'; g.strokeStyle = css(heatRGB(heatT(L.f))); g.lineWidth = 2; const r = clamp(L.f / 40, 2.5, 8) * Math.max(1, sc / 90); g.beginPath(); for (let i = 0; i < 12; i++) { const A = i * TAU / 12, q = i % 2 ? r * .5 : r * 1.25; g.lineTo(X(x2) + Math.cos(A) * q, Y(y2) + Math.sin(A) * q); } g.closePath(); g.fill(); g.stroke(); } }
  // つり革をもつ うで
  g.lineCap = 'round'; for (const p of P) if (p.hold && p.strap) eachX(p.dx, .4, x => { const ex = x + wrapd(p.strap[0] - p.dx), sg = Math.cos(p.th) * wrapd(p.strap[0] - p.dx) >= 0 ? 1 : -1, ax = x + Math.cos(p.th) * p.a * .75 * sg, ay = p.dy + Math.sin(p.th) * p.a * .75 * sg; g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = .075 * sc; g.beginPath(); g.moveTo(X(ax), Y(ay)); g.lineTo(X(ex + (p.hold === 1 ? lx * .5 : 0)), Y(p.strap[1]) - .02 * sc); g.stroke(); g.strokeStyle = p.you ? '#5cb4d6' : css(CLOTH[(p.look % 8) % 8].map(v => Math.min(255, v * 1.25 | 0))); g.lineWidth = .06 * sc; g.stroke(); });
  // 頭（体の上・ゆれでかたむく）
  for (const p of ord) { const hs = .118 * p.h / 1.65, ox = lx * p.h / 1.65 + p.vx * .05, oy = ly * p.h / 1.65 + p.vy * .05 + .045; eachX(p.dx, .4, x => { g.save(); g.translate(X(x + ox) + .03 * sc, Y(p.dy + oy) + .05 * sc); g.fillStyle = 'rgba(20,12,24,.26)'; g.beginPath(); g.ellipse(0, 0, hs * sc * .85, hs * sc * .9, 0, 0, TAU); g.fill(); g.restore(); g.save(); g.translate(X(x + ox), Y(p.dy + oy)); g.rotate(-p.th); const f = p.you ? 0 : p.look >> 4 & 1; g.drawImage(HEAD[(p.you ? 1 : (p.look >> 6) % 8) * 2 + f], -hs * sc * .92, -hs * sc, hs * sc * 1.84, hs * sc * 2); g.restore(); }); }
  // つり革・ポール
  for (const y of [K.RAIL, K.W - K.RAIL]) { g.strokeStyle = 'rgba(40,40,46,.2)'; g.lineWidth = .03 * sc; g.beginPath(); g.moveTo(0, Y(y) + .1 * sc); g.lineTo(W, Y(y) + .1 * sc); g.stroke(); g.strokeStyle = 'rgba(236,240,243,.75)'; g.lineWidth = .026 * sc; g.beginPath(); g.moveTo(0, Y(y) - .03 * sc); g.lineTo(W, Y(y) - .03 * sc); g.stroke();
    for (let i = 0; i < K.NSTRAP; i++) { const x = X((i + .5) * K.L / K.NSTRAP + lx * .55), yy = Y(y + ly * .5); g.strokeStyle = 'rgba(248,246,238,.95)'; g.lineWidth = Math.max(1.6, .024 * sc); g.beginPath(); g.ellipse(x, yy, .05 * sc, .04 * sc, 0, 0, TAU); g.stroke(); } }
  for (const u of [-1, 1]) for (const y of [.12, K.W - .12]) { g.fillStyle = '#fff'; g.beginPath(); g.arc(X(CX + u * (K.VH - .03)), Y(y), .03 * sc, 0, TAU); g.fill(); g.strokeStyle = '#7d8a92'; g.lineWidth = 1.2; g.stroke(); }
  // えらべる場所
  if (mode === 'game' && G.ph === 'pick') SPOTS.forEach((s, i) => { if (!LV[G.lv].sp.includes(i)) return; const on = cr.you.spot === i, r = (.17 + pulse * .02) * sc; g.fillStyle = on ? 'rgba(255,214,64,.34)' : 'rgba(255,255,255,.5)'; g.strokeStyle = on ? '#e08a00' : '#0b4f70'; g.lineWidth = 3; g.beginPath(); g.arc(X(s.x), Y(s.y), r, 0, TAU); g.fill(); g.stroke(); if (!on) { g.fillStyle = '#0b3a52'; g.font = `800 ${Math.max(13, .17 * sc)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ABCDE'[i], X(s.x), Y(s.y) + 1); } });
  // あなたのふだ
  const y = cr.you, F = y.Fs, tx = clamp(X(drag ? drag.x : y.dx), 44, W - 44), up = Y(y.dy) > .85 * sc + 20, ty = up ? Y(y.dy + .3) - 12 : Y(y.dy - .3) + 14;
  if (drag) { const by = Y(drag.y); g.globalAlpha = .9; g.drawImage(SHD, X(drag.x) - p2(.3), by - p2(.1), p2(.7), p2(.5)); drawBody(g, 9, 0, 0, X(drag.x), by - 10, 0, y.a * 1.12, y.b * 1.12, sc); g.drawImage(HEAD[2], X(drag.x) - .12 * sc, by - 10 - .16 * sc, .24 * sc, .26 * sc); g.globalAlpha = 1; }
  else { const s = F < 6 ? 'あなた' : kgs(F) + 'kg分'; g.font = `800 ${F < 6 ? 12 : 14}px ${FONT}`; const w = g.measureText(s).width + 16; g.fillStyle = F < 6 ? '#0b4f70' : css(heatRGB(.45 + heatT(F) * .5)); g.strokeStyle = '#fff'; g.lineWidth = 2; rr(g, tx - w / 2, ty - 11, w, 22, 11); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, tx, ty + 1); }
  // 車内にかかっている向き
  const AA = Math.hypot(c.ax, c.ay); if (AA > .18) { const ux = -c.ax / AA, uy = c.ay / AA, cx = W / 2, cy = Y(-.38), L = (.28 + AA * .3) * sc, vt = Math.abs(uy) > .7; g.save(); g.translate(vt ? X(.3) : cx, vt ? Y(K.W / 2) : cy); g.rotate(vt ? (uy > 0 ? 1 : -1) * Math.PI / 2 : ux > 0 ? 0 : Math.PI); g.fillStyle = 'rgba(11,58,82,.9)'; g.strokeStyle = '#fff'; g.lineWidth = 2; const h = .075 * sc; g.beginPath(); g.moveTo(-L, -h); g.lineTo(L - .16 * sc, -h); g.lineTo(L - .16 * sc, -h * 2); g.lineTo(L, 0); g.lineTo(L - .16 * sc, h * 2); g.lineTo(L - .16 * sc, h); g.lineTo(-L, h); g.closePath(); g.fill(); g.stroke(); g.restore(); if (!vt) { g.font = `800 ${clamp(.12 * sc, 11, 15)}px ${FONT}`; g.fillStyle = '#fff'; g.textAlign = ux > 0 ? 'right' : 'left'; g.textBaseline = 'middle'; g.fillText('体がおされる向き', cx - (ux > 0 ? 1 : -1) * (L + 8), cy); } }
  g.restore();
}
const p2 = v => v * sc;
// ---- ふくろのメーター ----
let sq = 0, sqv = 0, shownF = 0; const M = { w: 0, h: 0 };
function drawMeter(dt) {
  const k = gm, w = M.w, h = M.h, F = cr.you.Fs; if (!w) return; shownF += (F - shownF) * Math.min(1, dt * 9); const n = kg(shownF) / 5; const tgt = clamp(n / 8, 0, 1.2); sqv += (tgt - sq) * 160 * dt - sqv * 11 * dt; sq += sqv * dt;
  k.setTransform(dpr, 0, 0, dpr, 0, 0); k.clearRect(0, 0, w, h); const q = k.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fbf6ea'); q.addColorStop(1, '#eadfc8'); k.fillStyle = q; k.fillRect(0, 0, w, h); k.fillStyle = '#c7a97c'; k.fillRect(0, h - 16, w, 16); k.fillStyle = 'rgba(90,60,25,.25)'; for (let i = 0; i < 6; i++) k.fillRect(i * w / 6 + 8, h - 16, 1.5, 16); k.fillStyle = 'rgba(255,255,255,.35)'; k.fillRect(0, h - 16, w, 2);
  const cx = w * .72, cw = Math.min(w * .5, 210), ch = 30 * (1 - clamp(sq, -.1, 1.1) * .62), y0 = h - 14; k.fillStyle = 'rgba(60,35,10,.25)'; k.beginPath(); k.ellipse(cx + 5, y0 + 2, cw * .55, 6, 0, 0, TAU); k.fill();
  const bul = (1 + sq * .1), q2 = k.createLinearGradient(0, y0 - ch, 0, y0); q2.addColorStop(0, '#4fb0d3'); q2.addColorStop(1, '#17607f'); k.fillStyle = q2; k.beginPath(); k.moveTo(cx - cw / 2 * bul, y0 - 3); k.quadraticCurveTo(cx - cw / 2 * bul - 7, y0 - ch * .5, cx - cw / 2 * bul + 4, y0 - ch); k.quadraticCurveTo(cx, y0 - ch - 5 * (1 - sq) + sq * 7, cx + cw / 2 * bul - 4, y0 - ch); k.quadraticCurveTo(cx + cw / 2 * bul + 7, y0 - ch * .5, cx + cw / 2 * bul, y0 - 3); k.closePath(); k.fill(); k.strokeStyle = 'rgba(255,255,255,.55)'; k.lineWidth = 1.5; k.setLineDash([4, 4]); k.beginPath(); k.moveTo(cx - cw / 2 + 5, y0 - ch * .5); k.lineTo(cx + cw / 2 - 5, y0 - ch * .5); k.stroke(); k.setLineDash([]);
  const rows = [4, 3, 2, 1], sw = Math.min(cw / 4.2, 46), sh = sw * .56; let left = Math.min(n, 10), yy = y0 - ch + 1 + sq * 3;
  for (const r of rows) { for (let i = 0; i < r && left > .06; i++) { const f = Math.min(1, left); left -= 1; sack(k, cx + (i - (r - 1) / 2) * sw, yy, sw * (.45 + .55 * f), sh * (.4 + .6 * f), f === 1); } yy -= sh * .92; }
  k.textAlign = 'left'; k.textBaseline = 'alphabetic'; k.fillStyle = '#4c3a22'; k.font = `700 12px ${FONT}`; k.fillText('あなたが おされている力', 12, 22); const col = shownF < 6 ? '#0b4f70' : css(heatRGB(.5 + heatT(shownF) * .45)); k.fillStyle = col; k.font = `800 34px ${FONT}`; const t = f0(shownF); k.fillText(t, 12, 58); const tw = k.measureText(t).width; k.font = `800 16px ${FONT}`; k.fillText('N', 16 + tw, 58);
  k.fillStyle = '#4c3a22'; k.font = `800 14px ${FONT}`; k.fillText('だいたい ' + kgs(shownF) + ' kg', 12, 80); k.font = `600 11.5px ${FONT}`; k.fillText('のふくろがのっている感じ', 12, 96);
}
function sack(k, x, y, w, h, tag) { const q = k.createLinearGradient(x - w / 2, y - h, x + w / 2, y); q.addColorStop(0, '#fff3d6'); q.addColorStop(.5, '#e2c48f'); q.addColorStop(1, '#a97f45'); k.fillStyle = q; k.strokeStyle = '#7c5a2c'; k.lineWidth = 1.2; k.beginPath(); k.moveTo(x - w * .4, y); k.quadraticCurveTo(x - w * .56, y - h * .5, x - w * .42, y - h * .92); k.quadraticCurveTo(x, y - h * 1.1, x + w * .42, y - h * .92); k.quadraticCurveTo(x + w * .56, y - h * .5, x + w * .4, y); k.quadraticCurveTo(x, y + h * .08, x - w * .4, y); k.fill(); k.stroke(); k.strokeStyle = 'rgba(124,90,44,.5)'; k.beginPath(); k.moveTo(x - w * .36, y - h * .8); k.quadraticCurveTo(x, y - h * .92, x + w * .36, y - h * .8); k.stroke(); if (tag) { k.fillStyle = '#7a4a12'; k.font = `800 ${Math.max(9, h * .46)}px ${FONT}`; k.textAlign = 'center'; k.textBaseline = 'middle'; k.fillText('5kg', x, y - h * .4); } }
// ---- 時間のグラフ ----
const HN = 20, hist = [], marks = []; let ht = 0;
function drawGraph() {
  const k = gg, w = Gz.w, h = Gz.h; if (!w) return; k.setTransform(dpr, 0, 0, dpr, 0, 0); k.clearRect(0, 0, w, h); k.fillStyle = '#fffdf7'; k.fillRect(0, 0, w, h); const L = 38, R = 10, T = 26, B = 20, mx = Math.max(120, cr.max * 1.15, ...hist.map(a => a[1])), st = mx > 400 ? 200 : mx > 200 ? 100 : 50, xx = t => L + (w - L - R) * (1 - (ht - t) / HN), yy = f => h - B - (h - T - B) * f / mx;
  k.font = `600 11px ${FONT}`; k.textBaseline = 'middle'; for (let f = 0; f <= mx; f += st) { k.strokeStyle = '#e9e1d0'; k.lineWidth = 1; k.beginPath(); k.moveTo(L, yy(f)); k.lineTo(w - R, yy(f)); k.stroke(); k.fillStyle = '#6b6252'; k.textAlign = 'right'; k.fillText(f, L - 5, yy(f)); }
  k.save(); k.beginPath(); k.rect(L, 0, w - L - R, h); k.clip(); let lastX = -99; for (const m of marks) { const x = xx(m[0]); if (x < L - 60) continue; k.strokeStyle = 'rgba(11,79,112,.45)'; k.setLineDash([3, 3]); k.beginPath(); k.moveTo(x, T - 6); k.lineTo(x, h - B); k.stroke(); k.setLineDash([]); if (x - lastX > 48) { k.fillStyle = '#0b4f70'; k.textAlign = 'left'; k.fillText(m[1], x + 3, 12); lastX = x; } }
  if (hist.length > 1) { k.beginPath(); hist.forEach((a, i) => i ? k.lineTo(xx(a[0]), yy(a[1])) : k.moveTo(xx(a[0]), yy(a[1]))); k.strokeStyle = '#d6501f'; k.lineWidth = 2.4; k.lineJoin = 'round'; k.stroke(); k.lineTo(xx(hist[hist.length - 1][0]), yy(0)); k.lineTo(xx(hist[0][0]), yy(0)); k.closePath(); k.fillStyle = 'rgba(240,140,60,.2)'; k.fill(); }
  k.restore(); if (cr.max > 6) { k.strokeStyle = '#861846'; k.setLineDash([6, 4]); k.lineWidth = 1.4; k.beginPath(); k.moveTo(L, yy(cr.max)); k.lineTo(w - R, yy(cr.max)); k.stroke(); k.setLineDash([]); k.fillStyle = '#861846'; k.font = `800 11.5px ${FONT}`; k.textAlign = 'right'; k.fillText('最大 ' + f0(cr.max) + ' N', w - R - 2, yy(cr.max) - 8); }
  k.fillStyle = '#6b6252'; k.font = `600 11px ${FONT}`; k.textAlign = 'left'; k.fillText('20秒前', L, h - 9); k.textAlign = 'right'; k.fillText('いま', w - R, h - 9); k.textAlign = 'left'; k.fillText('N', 6, 12);
}
const Gz = { w: 0, h: 0 };
function fit(c, o) { const r = c.getBoundingClientRect(); o.w = r.width; o.h = r.height; c.width = Math.round(r.width * dpr); c.height = Math.round(r.height * dpr); }
function size() { dpr = Math.min(2, window.devicePixelRatio || 1); const r = cv.getBoundingClientRect(); W = r.width; Hh = r.height; sc = W / K.L; cv.width = Math.round(W * dpr); cv.height = Math.round(Hh * dpr); fit(mt, M); fit(gr, Gz); buildBg(); }

// ---------- 音（はじめは消音） ----------
let AC = null, hum = null, rub = null;
function audioOn() { if (AC) { AC.resume(); return; } try { AC = new (window.AudioContext || window.webkitAudioContext)(); const n = AC.createBuffer(1, AC.sampleRate * 2, AC.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const mkN = (type, f, Q) => { const s = AC.createBufferSource(); s.buffer = n; s.loop = true; const b = AC.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = Q; const a = AC.createGain(); a.gain.value = 0; s.connect(b); b.connect(a); a.connect(AC.destination); s.start(); return { b, a }; }; hum = mkN('lowpass', 170, 1); rub = mkN('bandpass', 1500, .7); } catch (e) { AC = null; } }
function tone(f, t, d, v, ty) { if (!sound || !AC) return; const o = AC.createOscillator(), a = AC.createGain(), T = AC.currentTime + t; o.type = ty || 'sine'; o.frequency.value = f; a.gain.setValueAtTime(0, T); a.gain.linearRampToValueAtTime(v || .12, T + .012); a.gain.exponentialRampToValueAtTime(.0008, T + d); o.connect(a); a.connect(AC.destination); o.start(T); o.stop(T + d + .05); }
const sfx = { tap: () => tone(520, 0, .08, .08, 'triangle'), door: () => { tone(784, 0, .5, .1); tone(622, .28, .7, .1); }, thud: () => { tone(90, 0, .2, .3, 'triangle'); }, good: () => [523, 659, 784, 1047].forEach((f, i) => tone(f, i * .09, .35, .12, 'triangle')), so: () => { tone(523, 0, .25, .1, 'triangle'); tone(494, .16, .35, .1, 'triangle'); } };

// ---------- 実験 ----------
let drag = null, resetT = 0;
function make(keep) {
  const old = cr; cr = new Crowd({ rate: S.rate, seed: S.seed, spot: S.spot, x: S.x ?? undefined, y: S.y ?? undefined, z: S.z, mean: S.mean, spread: S.spread, wide: S.wide, drive: S.drive });
  if (S.x !== null) { cr.you.th = cr.you.th0 = youTh(S.x, S.y); cr.you.spot = -1; }
  cr.bump = K.BUMP; cr.rec = 1; cr.P.forEach((p, i) => { const o = keep && old && old.P[i]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin();
}
const origin = () => { cr.x0 = cr.you.x; cr.y0 = cr.you.y; cr.shift = 0; };
const youTh = (x, y) => Math.abs(wrapd(x - CX)) > .55 && Math.abs(wrapd(x - CX)) < K.VH && (y < .6 || y > K.W - .6) ? Math.PI / 2 : 0;
function legal(x, y) { x = clamp(x, .02, K.L - .02); const u = wrapd(x - CX), v = Math.abs(u); if (v < K.VH) { x = CX + clamp(u, -K.VH + .13, K.VH - .13); y = clamp(y, .17, K.W - .17); if (v > K.VH - .13 && y > K.SD + .15 && y < K.W - K.SD - .15) x = CX + u; } else y = clamp(y, K.SD + .16, K.W - K.SD - .16); return [x, y]; }
function moveYou(x, y, spot) {
  [x, y] = legal(x, y); const Yo = cr.you; let b = null, bd = .3; for (const p of cr.P) if (p !== Yo) { const d = hyp(wrapd(p.x - x), p.y - y); if (d < bd) { bd = d; b = p; } } if (b) { b.x = b.fx = b.hx = Yo.x; b.y = b.fy = b.hy = Yo.y; }
  Yo.x = Yo.fx = Yo.hx = x; Yo.y = Yo.fy = Yo.hy = y; Yo.th = Yo.th0 = spot >= 0 ? SPOTS[spot].th : youTh(x, y); Yo.spot = spot ?? -1; cr.np = 0; S.x = spot >= 0 ? null : x; S.y = spot >= 0 ? null : y; if (spot >= 0) S.spot = spot;
  cr.relax(1); cr.holds(); for (const p of cr.P) { p.hx = p.fx; p.hy = p.fy; } resetMax(); origin(); ui();
}
function resetMax() { cr.max = cr.sum = cr.ns = 0; hist.length = 0; marks.length = 0; ht = 0; }
function fire(type, o) {
  if (type === 'curve') type = curveN++ % 2 ? 'curveR' : 'curveL'; if (cr.q.length > 1) return false;
  if (type === 'board') { if (S.rate >= 250) { msg('これ以上は、乗れません（このページの上限は250%）。'); return false; } if (!o) S.rate = Math.min(250, S.rate + 10); cr.push('board', { n: 4, off: 0 }); syncSl(); }
  else if (type === 'door') cr.push('door', { n: 3, off: 3 }); else cr.push(type); return true;
}
let curveN = 0, lastEv = null;
const WHY = { go: '電車が前へ動きだすと、体はその場にのこるので、<b>後ろ</b>へおされます。', brake: '電車が止まろうとすると、体は進みつづけるので、<b>前</b>へおされます。', curveL: '左へまがると、体はまっすぐ進もうとして、<b>右</b>（絵の下）へおされます。', curveR: '右へまがると、体はまっすぐ進もうとして、<b>左</b>（絵の上）へおされます。', board: 'ホームから4人が乗ってきます。ドアの前から、おくへ力がつたわります。', door: '3人おりて、3人乗ります。ドアがしまるまで、ドアの前がおされます。' };
const msg = s => { $('moMsg').innerHTML = s; };
function onEvents() { const e = cr.ev[0]; if (e && e !== lastEv) { marks.push([ht, EN[e.type]]); while (marks.length > 12) marks.shift(); msg(WHY[e.type]); if (e.door) sfx.door(); } if (!e && lastEv && lastEv.door) { sfx.thud(); if (!RM) lvy += .25; } lastEv = e; }

// ---------- くらべる（同じ人たちの中で、場所だけ変えて計算） ----------
let job = null;
function startJob(o) { job = { ...o, i: 0, out: [], c: null }; kick(); }
function runJob(ms) {
  if (!job) return; const t0 = performance.now();
  while (performance.now() - t0 < ms) {
    const J = job; if (!J.c) { if (J.i >= J.spots.length) { job = null; J.done(J.out); return; } J.c = new Crowd({ ...J.o, spot: J.spots[J.i] }); J.c.bump = K.BUMP; for (const e of J.seq) J.c.push(e, EVO[e]); J.n = 0; J.x0 = J.c.you.x; J.y0 = J.c.you.y; J.sh = 0; continue; }
    for (let k = 0; k < 12; k++) { J.c.step(K.DT); J.n++; } J.sh = Math.max(J.sh, hyp(wrapd(J.c.you.x - J.x0), J.c.you.y - J.y0)); if (!J.c.busy() || J.n > 5400) { J.out.push({ spot: J.spots[J.i], max: J.c.max, avg: J.c.sum / J.c.ns, sh: J.sh }); J.i++; J.c = null; if (J.prog) J.prog(J.out, J.spots.length); }
  }
}
const EVO = { board: { n: 4, off: 0 }, door: { n: 3, off: 3 } };
function bars(el, out, n, me) { const mx = Math.max(60, ...out.map(o => o.max)), mn = Math.min(...out.map(o => o.max)); el.innerHTML = out.map(o => `<div class="mo-bar${o.spot === me ? ' me' : ''}"><span>${o.max === mn && out.length === n ? '👍 ' : ''}${SN[SPOTS[o.spot].id]}</span><i><u style="width:${Math.max(1.5, o.max / mx * 100)}%;background:${css(heatRGB(.2 + heatT(o.max) * .75))}"></u></i><b>${f0(o.max)} N<small>${kgs(o.max)} kg分</small></b></div>`).join('') + (out.length < n ? `<p class="mo-hint">計算中… ${out.length} / ${n}</p>` : ''); }

// ---------- ゲーム：らくな場所をよそう ----------
const LV = [{ n: 'やさしい', need: 7, r: [130, 150], sp: [0, 1, 2, 3, 4], seq: [['brake'], ['go'], ['board'], ['brake'], ['door']] }, { n: 'ふつう', need: 7, r: [160, 180], sp: [0, 1, 2, 3], seq: [['go', 'curveL'], ['curveR', 'brake'], ['board', 'go'], ['board', 'brake'], ['go', 'curveR'], ['curveL', 'brake']] }, { n: 'むずかしい', need: 8, r: [180, 200], sp: [0, 1, 2], seq: [['go', 'brake'], ['board', 'brake'], ['go', 'curveL', 'brake'], ['board', 'go'], ['curveL', 'brake'], ['door', 'curveR', 'go'], ['go', 'curveR']] }];
const G = { ph: 'off', lv: 0, k: 0, stars: 0, seq: [], res: null, log: [], used: [] };
const bestKey = l => 'simulab:manin-oshiai:best' + l, getBest = l => { try { return +localStorage.getItem(bestKey(l)) || 0; } catch (e) { return 0; } }, setBest = (l, v) => { try { localStorage.setItem(bestKey(l), v); } catch (e) { } };
function gameStart(lv) { G.lv = lv; G.k = 0; G.stars = 0; G.log = []; G.used = []; gameNext(); }
function gameNext(fix) {
  const L = LV[G.lv]; let i; do { i = Math.floor(Math.random() * L.seq.length); } while (G.used.includes(i)); G.used.push(i); G.seq = L.seq[i]; G.o = { rate: L.r[0] + Math.floor(Math.random() * 3) * (L.r[1] - L.r[0]) / 2, seed: 1 + Math.floor(Math.random() * 9999), z: S.z, mean: S.mean, spread: S.spread, drive: S.drive, wide: false };
  G.ph = 'pick'; G.all = null; G.mine = null; const keepS = [S.rate, S.seed, S.spot, S.x, S.wide]; const old = cr; G.pick = LV[G.lv].sp[0]; cr = new Crowd({ ...G.o, spot: G.pick }); cr.rec = 1; cr.P.forEach((p, i) => { const o = old && old.P[i]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin(); resetMax(); lastEv = null; job = null; gameUi();
}
function gamePick(i) { if (G.ph !== 'pick') return; const old = cr; cr = new Crowd({ ...G.o, spot: i }); cr.rec = 1; cr.P.forEach((p, j) => { const o = old.P[j]; p.dx = o ? o.dx : p.x; p.dy = o ? o.dy : p.y; }); for (const k in leg) delete leg[k]; origin(); G.pick = i; sfx.tap(); gameUi(); }
const showScene = () => { const t = $('moWrap').getBoundingClientRect().top; if (t < 60 || t > innerHeight * .4) window.scrollBy({ top: t - 72, behavior: RM ? 'auto' : 'smooth' }); };
function gameGo() { if (G.ph !== 'pick') return; showScene(); G.ph = 'run'; cr.bump = K.BUMP; resetMax(); for (const e of G.seq) cr.push(e, EVO[e]); startJob({ o: G.o, spots: LV[G.lv].sp.filter(i => i !== G.pick), seq: G.seq, done: o => { G.all = o; gameCheck(); } }); sfx.tap(); gameUi(); }
function starOf(mine, all) { const v = all.map(a => a.max), mn = Math.min(...v), mx = Math.max(...v); return mine <= mn + 12 ? 3 : mine <= mn + (mx - mn) * .4 ? 2 : 1; }
function gameCheck() { if (G.ph === 'run' && G.mine !== null && G.all) { const all = [...G.all, { spot: G.pick, max: G.mine }].sort((a, b) => Math.round(a.max) - Math.round(b.max) || (b.spot === G.pick) - (a.spot === G.pick)); G.res = { all, star: starOf(G.mine, all) }; G.stars += G.res.star; G.log.push(G.res.star); G.k++; G.ph = G.k >= 3 ? 'end' : 'result'; if (G.ph === 'end' && G.stars > getBest(G.lv)) { G.newBest = getBest(G.lv) > 0; setBest(G.lv, G.stars); } G.res.star === 3 ? sfx.good() : sfx.so(); gameUi(); } }
const starS = n => '<span class="mo-star">' + '★'.repeat(n) + '<i>' + '★'.repeat(3 - n) + '</i></span>';
function reason() { const b = SPOTS[G.res.all[0].spot].id, w = SPOTS[G.res.all[G.res.all.length - 1].spot].id, s = G.seq; const r = []; if (s.includes('board') || s.includes('door')) r.push('乗ってくる人は、ドアの前からおくへおします。'); if (s.includes('brake')) r.push('ブレーキでは、みんなが前へよりかかるので、前がわのすみに力が集まりやすくなります。'); if (s.includes('go')) r.push('発車では、みんなが後ろへよりかかるので、後ろがわのすみに力が集まりやすくなります。'); if (s.some(e => e.startsWith('curve'))) r.push('カーブでは、まがる向きと反対がわのドアへ、力がかかります。'); return `いちばんらくだったのは「${SN[b]}」${Math.round(G.res.all[1].max) === Math.round(G.res.all[0].max) ? 'など' : ''}、いちばんおされたのは「${SN[w]}」。` + r.join(''); }
function gameUi() {
  const b = $('moGameBox'), ph = G.ph; document.querySelectorAll('[data-lv]').forEach(e => e.classList.toggle('on', +e.dataset.lv === G.lv)); let h = '';
  if (ph === 'pick') h = `<div class="mo-fore"><small>${G.k + 1} / 3 駅目　乗車率 ${G.o.rate}%${['', '　まん中は満員', '　A・B・Cだけ立てます'][G.lv]}</small><p>つぎに起きること：${G.seq.map((e, i) => `<b>${'①②③'[i]}${EN[e]}</b>`).join(' → ')}</p><p class="mo-sub">いちばんおされない場所を、絵の ${LV[G.lv].sp.map(i => 'ABCDE'[i]).join('・')} からタップ！</p></div><button type="button" class="mo-go" id="moGo">出発する！</button>`;
  else if (ph === 'run') h = `<div class="mo-fore"><small>${G.k + 1} / 3 駅目　走行中</small><p>${G.seq.map((e, i) => `<b>${'①②③'[i]}${EN[e]}</b>`).join(' → ')}</p><p class="mo-sub">${G.mine !== null ? 'ほかの場所の力を計算しています…' : 'おされる力の、いちばん大きい所をはかっています。'}</p></div>`;
  else if (ph === 'result' || ph === 'end') h = `<div class="mo-res"><p class="mo-resh">${starS(G.res.star)} ${G.res.star === 3 ? 'おみごと！ らくな場所でした' : G.res.star === 2 ? 'まずまず。もっとらくな場所がありました' : 'ぎゅうっ。ほかの場所がらくでした'}</p><div id="moGB"></div><p class="mo-sub">${reason()}</p></div>` + (ph === 'end' ? `<div class="mo-end"><small>${LV[G.lv].n}・3駅の合計</small><b>★ ${G.stars} / 9</b><small>${G.newBest ? '自己ベスト更新！' : '自己ベスト ★ ' + getBest(G.lv) + ' / 9'}　${G.stars >= LV[G.lv].need ? 'クリア！ 力の流れを読めています' : LV[G.lv].need + 'こでクリア。ブレーキは前、発車は後ろがヒント'}</small></div><button type="button" class="mo-go" id="moGo">もう1回</button>` : '<button type="button" class="mo-go" id="moGo">つぎの駅へ</button>');
  b.innerHTML = h; if (G.res && (ph === 'result' || ph === 'end')) bars($('moGB'), G.res.all, G.res.all.length, G.pick); const q = $('moGo'); if (q) q.onclick = () => { if (ph === 'pick') gameGo(); else if (ph === 'end') { G.newBest = false; G.pick = null; gameStart(G.lv); } else { G.pick = null; gameNext(); } if (mode === 'game' && G.ph === 'pick') showScene(); };
}
function setMode(m) { mode = m; demo = false; $('mLab').classList.toggle('on', m === 'lab'); $('mGame').classList.toggle('on', m === 'game'); $('mLab').setAttribute('aria-pressed', m === 'lab'); $('mGame').setAttribute('aria-pressed', m === 'game'); $('moLab').hidden = $('moLab2').hidden = m !== 'lab'; $('moStage').classList.toggle('lab', m === 'lab'); $('moGame').hidden = m !== 'game'; $('moMsg').hidden = m !== 'lab'; job = null; if (m === 'game') { G.pick = null; gameStart(G.lv); } else { G.ph = 'off'; make(true); resetMax(); ui(); msg('下のボタンで電車を動かして、力のつたわり方を見てみましょう。'); } $('moDemo').hidden = true; }

// ---------- 表示とそうさ ----------
const sizeS = z => { const b = bodyOf(z); return `身長 ${f0(b.h * 100)}cm・体重 ${f0(b.m)}kg・肩はば ${f0(b.sh * 100)}cm`; };
const guide = r => r < 125 ? '100%のめやす：座席につくか、つり革や、ドア近くの柱につかまれる' : r < 165 ? '150%のめやす：肩がふれ合わないくらい。ドアの近くの人が多くなる' : r < 190 ? '180%のめやす：肩がふれ合い、やや圧迫感。ドア近くは体の向きを変えにくい' : r <= 200 ? '200%のめやす：体がふれ合い、相当な圧迫感。ドア近くは身動きがとれない' : '国の資料のめやすは200%まで。ここから先は、ためし用です';
function syncSl() { $('sR').value = S.rate; $('sZ').value = Math.round(bodyOf(S.z).h * 100); $('sS').value = S.spread; }
function ui() {
  $('vR').textContent = S.rate + '%'; $('vRg').textContent = guide(S.rate); $('vZ').textContent = '身長 ' + $('sZ').value + 'cm'; $('vZg').textContent = sizeS(S.z); $('vS').textContent = S.spread === 0 ? '全員おなじ' : S.spread === 1 ? '実際のばらつき' : 'ばらつき ' + S.spread.toFixed(2).replace(/0$/, '') + '倍';
  document.querySelectorAll('[data-spot]').forEach(b => b.classList.toggle('on', cr.you.spot === +b.dataset.spot)); document.querySelectorAll('[data-mean]').forEach(b => b.classList.toggle('on', S.mean === +b.dataset.mean)); document.querySelectorAll('[data-drive]').forEach(b => b.classList.toggle('on', S.drive === +b.dataset.drive)); document.querySelectorAll('[data-wide]').forEach(b => b.classList.toggle('on', S.wide === !!+b.dataset.wide)); stats();
}
function stats() { const y = cr.you; $('oMax').textContent = f0(cr.max) + ' N'; $('oMaxS').textContent = 'だいたい ' + kgs(cr.max) + ' kg分'; $('oW').textContent = f0(cr.max / (y.m * 9.8) * 100) + '%'; $('oWS').textContent = `体重 ${f0(y.m)} kg とくらべて`; $('oSh').textContent = f0((cr.shift || 0) * 100) + ' cm'; $('oN').textContent = cr.P.length + K.SEATS + '人'; $('oNS').textContent = `立つ人${cr.P.length}・すわる人${K.SEATS}`; }
const touch = () => { if (demo) { demo = false; $('moDemo').hidden = true; } };
document.querySelectorAll('[data-ev]').forEach(b => b.addEventListener('click', () => { if (demo) { touch(); cr.q.length = 0; } if (!running) setRun(true); if (sound) audioOn(); sfx.tap(); fire(b.dataset.ev); ui(); }));
document.querySelectorAll('[data-spot]').forEach(b => b.addEventListener('click', () => { touch(); sfx.tap(); const s = SPOTS[+b.dataset.spot]; moveYou(s.x, s.y, +b.dataset.spot); msg(`「${SN[s.id]}」に立ちました。${cr.you.hold ? 'つり革（柱）につかまっています。' : 'つかまる物は、ありません。'}`); }));
document.querySelectorAll('[data-mean]').forEach(b => b.addEventListener('click', () => { touch(); S.mean = +b.dataset.mean; make(true); resetMax(); ui(); }));
document.querySelectorAll('[data-drive]').forEach(b => b.addEventListener('click', () => { touch(); S.drive = +b.dataset.drive; cr.drive = S.drive; ui(); }));
document.querySelectorAll('[data-wide]').forEach(b => b.addEventListener('click', () => { touch(); S.wide = !!+b.dataset.wide; cr.wide = S.wide; ui(); }));
let deb = 0; const later = () => { touch(); ui(); clearTimeout(deb); deb = setTimeout(() => { make(true); resetMax(); ui(); }, 90); };
$('sR').addEventListener('input', e => { S.rate = +e.target.value; later(); }); $('sZ').addEventListener('input', e => { S.z = clamp((+e.target.value * 10 - SRC.H) / SRC.Hs, -1.65, 1.65); later(); }); $('sS').addEventListener('input', e => { S.spread = +e.target.value; later(); });
document.querySelectorAll('[data-rate]').forEach(b => b.addEventListener('click', () => { S.rate = +b.dataset.rate; syncSl(); later(); }));
$('moShuf').addEventListener('click', () => { touch(); S.seed = 1 + Math.floor(Math.random() * 9999); make(true); resetMax(); ui(); msg('乗っている人と、ならび方を変えました。同じ乗車率でも、力は変わります。'); });
$('moCmp').addEventListener('click', () => { touch(); const o = { rate: S.rate, seed: S.seed, z: S.z, mean: S.mean, spread: S.spread, drive: S.drive, wide: S.wide }; $('moCmp').disabled = true; $('moCmpT').textContent = `乗車率 ${S.rate}%・${sizeS(S.z)}`; bars($('moCmpB'), [], 6); $('moCmpB').innerHTML = '<p class="mo-hint">計算中…</p>'; startJob({ o, spots: [0, 1, 2, 3, 4, 5], seq: ['door', 'go', 'curveL', 'brake'], prog: (out, n) => bars($('moCmpB'), out, n), done: out => { const s = out.slice().sort((a, b) => a.max - b.max); bars($('moCmpB'), s, 6); $('moCmp').disabled = false; lastCmp = s; $('moCmpT').innerHTML += `<br>いちばんらく：<b>${SN[SPOTS[s[0].spot].id]}</b>（${kgs(s[0].max)} kg分）／いちばんおされた：<b>${SN[SPOTS[s[5].spot].id]}</b>（${kgs(s[5].max)} kg分）`; } }); });
let lastCmp = null;
document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { G.pick = null; G.newBest = false; gameStart(+b.dataset.lv); }));
$('mLab').addEventListener('click', () => setMode('lab')); $('mGame').addEventListener('click', () => setMode('game')); $('moToGame').addEventListener('click', () => { setMode('game'); $('resultPanel').scrollIntoView({ block: 'start' }); });
function setRun(v) { running = v; $('moPause').textContent = v ? '⏸ とめる' : '▶ うごかす'; $('moPause').setAttribute('aria-pressed', !v); if (v) kick(); }
$('moPause').addEventListener('click', () => setRun(!running)); $('moSnd').addEventListener('click', () => { sound = !sound; $('moSnd').textContent = sound ? '🔊 音あり' : '🔇 音なし'; $('moSnd').setAttribute('aria-pressed', sound); if (sound) { audioOn(); sfx.door(); } else if (AC) { hum.a.gain.value = 0; rub.a.gain.value = 0; } });
// 指でうごかす
const at = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / sc, K.W + TOP - (e.clientY - r.top) / sc]; };
const near = (x, y) => hyp(wrapd(x - cr.you.dx), y - cr.you.dy) * sc < Math.max(30, .3 * sc);
const canMove = () => mode === 'lab' && cr.door === 'closed';
cv.addEventListener('touchstart', e => { const [x, y] = at(e.touches[0]); if (canMove() && near(x, y)) e.preventDefault(); }, { passive: false });
let tapP = null;
cv.addEventListener('pointerdown', e => { const [x, y] = at(e); tapP = [e.clientX, e.clientY, performance.now()]; if (canMove() && near(x, y)) { touch(); drag = { x, y }; cv.setPointerCapture(e.pointerId); if (!running) setRun(true); } });
cv.addEventListener('pointermove', e => { if (!drag) return; const [x, y] = at(e); [drag.x, drag.y] = legal(x, y); });
const up = e => { const [x, y] = at(e); if (drag) { const m = hyp(wrapd(drag.x - cr.you.x), drag.y - cr.you.y); const d = drag; drag = null; if (m > .12) { cr.you.dx = d.x; cr.you.dy = d.y; moveYou(d.x, d.y, -1); sfx.tap(); msg(cr.you.hold ? 'ここに立ちました。つり革（柱）につかまっています。' : 'ここに立ちました。つかまる物は、ありません。'); } } else if (tapP && hyp(e.clientX - tapP[0], e.clientY - tapP[1]) < 10 && performance.now() - tapP[2] < 500 && e.type === 'pointerup') { if (mode === 'game') { let b = -1, bd = Math.max(.26, 24 / sc); SPOTS.forEach((s, i) => { const d = hyp(wrapd(s.x - x), s.y - y); if (LV[G.lv].sp.includes(i) && d < bd) { bd = d; b = i; } }); if (b >= 0) gamePick(b); } else if (canMove() && y > 0 && y < K.W) { touch(); moveYou(x, y, -1); sfx.tap(); msg('タップした場所に、うつりました。'); } } tapP = null; };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', () => { drag = null; tapP = null; });

// ---------- 毎フレーム ----------
let acc = 0, last = 0, raf = 0, uiT = 0;
function tick(dt) {
  acc += dt; let n = 0; const c = cr;
  if (demo && !c.busy()) { demoT -= dt; if (demoT <= 0) { demoT = 1; fire(['brake', 'go', 'door', 'curve'][demoI++ % 4], 1); } }
  while (acc >= K.DT && n++ < 6) { acc -= K.DT; c.rec = acc < K.DT ? 1 : 0; c.step(K.DT); } if (n >= 6) acc = 0; onEvents();
  c.shift = Math.max(c.shift || 0, hyp(wrapd(c.you.x - c.x0), c.you.y - c.y0));
  if (mode === 'game' && G.ph === 'run' && G.mine === null && !c.busy()) { G.mine = c.max; gameUi(); gameCheck(); }
  for (const p of c.P) { if (p.dx === undefined) { p.dx = p.x; p.dy = p.y; } const k = Math.min(1, dt * 16); p.dx = wrapx(p.dx + wrapd(p.x - p.dx) * k); p.dy += (p.y - p.dy) * k; }
  // 力の線：ちらつかないように、なめらかにする
  for (const k in leg) leg[k].t = 0; const C = c.C; for (let i = 0; i < C.length; i += 7) { const a = C[i], b = C[i + 1], key = b ? (a.id < b.id ? a.id * 1000 + b.id : b.id * 1000 + a.id) : 'w' + a.id + '_' + Math.round(C[i + 5]) + Math.round(C[i + 6]); let L = leg[key]; if (!L) L = leg[key] = { f: 0, t: 0 }; L.a = a; L.b = b; L.x = C[i + 2]; L.y = C[i + 3]; L.t += C[i + 4]; } const kk = Math.min(1, dt * 14); for (const k in leg) { const L = leg[k]; L.f += (L.t - L.f) * kk; if (L.f < 2 && !L.t) delete leg[k]; }
  // 見た目：体のかたむき・外の景色
  lvx += ((-c.ax * .085 - lx) * 70 - lvx * 7) * dt; lvy += ((-c.ay * .085 - ly) * 70 - lvy * 7) * dt; lx += lvx * dt; ly += lvy * dt; const e = c.ev[0], st = e && e.door; vv += ((st ? 0 : e && e.type === 'brake' ? .3 : 1) - vv) * Math.min(1, dt * (st ? 4 : 1.2)); plat += ((st ? 1 : 0) - plat) * Math.min(1, dt * 7); px0 += vv * dt * (RM ? 1.2 : 5.5);
  ht += dt; hist.push([ht, c.you.Fs]); while (hist.length && ht - hist[0][0] > HN) hist.shift();
  if (AC && sound) { hum.a.gain.value = .05 + .07 * vv; hum.b.frequency.value = 90 + 160 * vv; rub.a.gain.value = clamp(c.you.Fs / 300, 0, 1) * .05; }
}
function loop(t) { raf = 0; const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (running && onScreen) { tick(dt); drawScene(); drawMeter(dt); if ((uiT += dt) > .1) { uiT = 0; drawGraph(); stats(); } } else if (drag) drawScene(); if (job) runJob(running ? 7 : 14); if ((running && onScreen) || job) kick(); }
const kick = () => { if (!raf) raf = requestAnimationFrame(loop); };
if (window.IntersectionObserver) { const ob = new IntersectionObserver(es => { for (const e of es) e.target._v = e.isIntersecting; onScreen = !!(cv._v || mt._v || gr._v); if (onScreen) kick(); }); [cv, mt, gr].forEach(c => ob.observe(c)); }
const shareText = () => mode === 'game' && G.ph === 'end' ? `満員電車「らくな場所さがし」${LV[G.lv].n}で ★${G.stars}/9 でした！` : `満員電車の押し合いシミュレーター：乗車率${S.rate}%・${cr.you.spot >= 0 ? SN[SPOTS[cr.you.spot].id] : '自分でえらんだ場所'}で、おされる力は最大 ${f0(cr.max)}N（だいたい${kgs(cr.max)}kgのふくろの重さ）でした。`;
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText()) + '&url=' + encodeURIComponent('https://shimulabo.com/sims/manin-oshiai/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'); try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = '結果をコピー', 1600); });
let rz = 0, lw = 0; window.addEventListener('resize', () => { if (cv.clientWidth === lw) return; clearTimeout(rz); rz = setTimeout(() => { lw = cv.clientWidth; size(); drawScene(); drawMeter(.016); drawGraph(); }, 120); });
size(); lw = cv.clientWidth; make(); syncSl(); ui(); drawScene(); drawMeter(.016); drawGraph(); msg('満員電車が走っています。色と線が、おされている力です。');
if (RM) { demo = false; $('moDemo').hidden = true; } kick();
window.__t = { K, SRC, Crowd, SPOTS, LV, G, S, starOf, EVO, bodyOf, get c() { return cr; }, run(o, seq) { const c = new Crowd(o); for (const e of seq || []) c.push(e, EVO[e]); let n = 0; while (c.busy() && n++ < 6000 || n < 60) c.step(K.DT); return { max: +c.max.toFixed(1), kg: +kg(c.max).toFixed(2), n: c.P.length }; }, bench(n) { const a = performance.now(); for (let i = 0; i < n; i++) tick(1 / 60); const b = performance.now(); for (let i = 0; i < n; i++) { drawScene(); drawMeter(.016); } return [+((b - a) / n).toFixed(2), +((performance.now() - b) / n).toFixed(2)]; }, fire, moveYou, setMode, gamePick, gameGo, get s() { return { mode, rate: S.rate, F: +cr.you.Fs.toFixed(1), max: +cr.max.toFixed(1), n: cr.P.length, door: cr.door, spot: cr.you.spot, hold: cr.you.hold, demo, job: !!job, ph: G.ph, k: G.k, stars: G.stars, log: G.log, cmp: lastCmp }; } };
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
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__SRC__", json.dumps(SRC, ensure_ascii=False))
    body = BODY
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
    <h1>{H1}</h1>
    <p class="mo-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ1)}</q><span>{esc(REQ2)}</span></p>
    <p class="lead">{esc(LEAD)}</p>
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
