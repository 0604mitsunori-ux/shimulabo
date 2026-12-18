# -*- coding: utf-8 -*-
"""地中のくらしシミュレーター（2026-12-18・リクエスト「地中の暮らし」）
   sims/chichuu-kurashi/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_chichuu_kurashi.py
   土を横から切った断面の Canvas アニメ。モグラ・ミミズ・アリの巣・セミの幼虫・ダンゴムシがくらす。
   指でなぞるとトンネルをほれて、モグラとアリが使う。季節・雨・温度を見る深さを変えられる。生き物をタップすると図かんカード。
   速さ・数・いる深さなどは、このページで決めた設定（めやす）＝定数 K。資料で確かめた数字は SRC（出どころは REFS）。
   sims/ari-pheromone（地上のアリの行列・フェロモン）とは別のページ。こちらは土の中の断面・季節・深さと温度・図かん。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "chichuu-kurashi"
NAME = "地中のくらしシミュレーター"
CAT = "ふしぎ・現象"
REQ = "地中の暮らし"   # 読者のリクエスト（原文のまま）
TITLE = "地中のくらしシミュレーター｜モグラ・ミミズ・アリの巣・セミの幼虫を土の断面で見る（季節と深さで変わる）｜シミュラボ"
DESC = ("土の中を横から切った断面で、モグラ・ミミズ・アリの巣・セミの幼虫・ダンゴムシのくらしを見られる無料のシミュレーター。"
        "指でなぞるとトンネルをほれて、モグラやアリが使います。季節や雨を変えると、生き物のいる深さや動きが変わります。"
        "生き物をタップすると図かんカードが出ます。モグラが食べる量、ミミズの数、深さと土の温度などを、出典つきでやさしく解説します。")
OG_T = "地中のくらし\nシミュレーター"
OG_D = "足の下の土の中を、横からのぞこう。モグラ・ミミズ・アリの巣・セミの幼虫。季節を変えると、いる深さが変わる。"
H1 = "地中のくらし<br>シミュレーター"
LEAD = ("土の中は、深さごとに「すむ場所」が分かれています。浅い所にはミミズやモグラ、もっと深い所までアリの巣がのびています。"
        "下の絵で、季節や雨を変えたり、指でトンネルをほったりして、足の下のくらしをのぞいてみましょう。生き物をタップすると、図かんカードが出ます。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。"
        "図かんカードと解説の数字は、博物館・大学・国や都市の機関の資料と、ダーウィンの本で確かめたものだけです。確かめられなかったことは、数字を書いていません。"
        "生き物の速さ・数・季節ごとのいる深さ・雨のときの動きは、絵を動かすために決めた設定（めやす）です。生き物は、見やすいように大きくかいています。")

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
SRC = dict(
    T10=17,                 # 環境省：深さ10mくらいの地温は年平均気温にほぼ等しい。東京・大阪で17℃程度
    T10_HOKKAIDO=10, T10_SOUTH=20,
    DT_LO=10, DT_HI=15,     # 環境省：夏と冬に、地上と地中の間で10〜15℃の温度差
    T100_LO=2, T100_HI=4,   # 環境省：100mくらいの深さでの温度の上がり方は2〜4℃程度
    MOLE_LEN_CM=15,         # 神奈川県立生命の星・地球博物館：アズマモグラは体長15cmほど
    MOLE_TUNNEL_D=1.0,      # 東京都の資料：モグラのトンネルは深くても1m程度
    MOLE_AREA_LO=20, MOLE_AREA_HI=50,   # 東京都の資料：トンネルの範囲は20〜50m四方
    MOLE_LIFE_LO=3, MOLE_LIFE_HI=4,     # 東京都の資料：寿命は3〜4年
    WORM_HA=133000, WORM_ACRE=53767,    # ダーウィン(1881)が引いたヘンゼンの見つもり：1ヘクタールに133,000びき（1エーカーに53,767ひき）
    CAST_LO=7.56, CAST_HI=18.12,        # ダーウィン(1881)：1エーカーに1年で出るフンの重さの例（トン）
    BURROW_FT_LO=3, BURROW_FT_HI=6,     # ダーウィン(1881)が引いたヘンゼン：ミミズの巣穴の深さ（北ドイツ）3〜6フィート
    CICADA_Y1=13, CICADA_Y2=17, CICADA_SP=7,   # コネチカット大学：周期ゼミは13年か17年・7種
    ANT_D=3,                # 近藤(1968)：クロヤマアリの巣のトンネルは深さ3mまで
    ANT_Y0=1961, ANT_Y1=1965, ANT_YP=1968,
    DANGO_MM=14, DANGO_SEG=14,          # 名古屋市衛生研究所：成体の体長約14mm／茨城県自然博物館：体節は14節
    Y_DARWIN=1881,
)
FT = 0.3048
TON_UK, ACRE = 1016.047, 4046.856           # イギリスのトン（kg）・1エーカー（平方メートル）
BURROW_LO, BURROW_HI = round(SRC["BURROW_FT_LO"] * FT, 2), round(SRC["BURROW_FT_HI"] * FT, 2)   # 0.91〜1.83m
WORM_M2 = SRC["WORM_HA"] / 10000             # 13.3びき／平方メートル
CAST_KG_LO, CAST_KG_HI = SRC["CAST_LO"] * TON_UK / ACRE, SRC["CAST_HI"] * TON_UK / ACRE

K = dict(
    # 絵の作り
    GC=60, GR=36,           # 設定：土を分けるマスの数（横・たて）
    DMAX=3.0,               # 設定：絵に入れる深さ（m）
    GF=0.2,                 # 設定：絵の上から地面までの高さの割合
    UREF=600, UMIN=0.7, UMAX=1.4,
    # 土の温度のモデル  T(深さz) = TM + TA × e^(−z/TD) × sin(季節 − z/TD)
    TM=SRC["T10"],          # 出どころあり：東京の深さ10mくらいの地温（＝年平均気温にほぼ等しい）
    TA=(SRC["DT_LO"] + SRC["DT_HI"]) / 2,   # 設定：地面の温度のゆれ幅。環境省の「10〜15℃の差」のまん中
    TD=2.2,                 # 設定：温度のゆれが約0.37倍に弱まる深さ（m）。土の種類や水分で変わる
    P0=1.0, PMAX=10,        # 設定：温度を見る深さのはじめの値・上限（m）
    # モグラ
    MOLE_D=SRC["MOLE_TUNNEL_D"],   # 出どころあり：モグラが行く深さの上限（m）
    VM=3.2, VMD=1.1,        # 設定：トンネルの中を進む速さ・ほりながら進む速さ（マス／秒）
    DIGC=6,                 # 設定：新しくほるより、今あるトンネルを通るほうを何倍えらびやすいか
    MREP=1.5,               # 設定：行き先を考え直す間かく（秒）
    EATR=1.1, EATT=1.6, FULLT=14,   # 設定：食べられる距離（マス）・食べている秒数・次におなかがすくまでの秒数
    HX=31,                  # 設定：モグラ塚の場所
    # ミミズ
    NW=9,                   # 設定：ミミズの数
    VW=0.8, VWV=1.3, WSUM=0.3, WTURN=2.4, WSEG=7,   # 設定：進む速さ・もぐる速さ・かわいた夏の速さの倍率・向きの変わりやすさ・体の節
    WRESP0=8, WRESP1=10,    # 設定：食べられたあと、別のミミズが出てくるまでの秒数（8〜18秒）
    WB_SHAL=[0.05, 0.5],    # 設定：春・秋にいる深さ（m）
    WB_DEEP=[BURROW_LO, BURROW_HI],   # 出どころあり：冬と、かわいた夏にいる深さ（m）＝ダーウィンの本にある巣穴の深さ3〜6フィート
    WB_RAIN=[0.03, 0.25],   # 設定：雨のときにいる深さ（m）
    # アリ
    NA=14, VA=4.5, WSLOW=0.35,   # 設定：アリの数・速さ（マス／秒）・冬の速さの倍率
    AX=47, AB=30, AROOMS=[5, 11, 17, 23, 29],   # 設定：巣の入口の場所・たて穴の深さ（マス）・部屋のある深さ（マス）
    ANT_WIN_D=1.5,          # 設定：冬にアリが集まる深さ（これより深い所・m）
    PFOR=0.3, FOR0=4, FOR1=13, AW0=0.4, AW1=2.2,   # 設定：外へ出る割合・外で歩く距離（マス）・休む秒数
    # ダンゴムシ・セミの幼虫
    ND=3, VD=1.1, DRAIN=1.4,   # 設定：ダンゴムシの数・速さ・雨のときの速さの倍率
    CIC=[[5.5, 0.38], [11.5, 0.62]],   # 設定：セミの幼虫の場所（横のマス・深さm）
)
CM = K["DMAX"] / K["GR"]   # 1マスの大きさ（m）
PHASE = dict(spring=0.0, summer=math.pi / 2, autumn=math.pi, winter=math.pi * 1.5)
SJ = dict(spring="春", summer="夏", autumn="秋", winter="冬")


def temp(z, s):
    return K["TM"] + K["TA"] * math.exp(-z / K["TD"]) * math.sin(PHASE[s] - z / K["TD"])


# ---------- 図かんカード（JS に渡す） ----------
CARDS = {
    "mole": dict(name="モグラ（アズマモグラ）", rows=[
        ["大きさ", f"体長{SRC['MOLE_LEN_CM']}cmほど（神奈川県立生命の星・地球博物館の解説）"],
        ["食べ物", "ミミズ、コガネムシの幼虫など。1日に、自分の体重の半分〜同じ量以上のエサがいる、といわれています（東京都の資料）"],
        ["地中でのくらし", f"シャベルのような大きな前足でトンネルをほります。1日にほるトンネルは数十mになり、深くても{SRC['MOLE_TUNNEL_D']:.0f}mくらいです。ほり出した土を地上におし上げた山が「モグラ塚」です。"],
        ["この絵では", f"おなかがすくと、深さ{SRC['MOLE_TUNNEL_D']:.0f}mまでにいるミミズをさがして進みます。あなたがほったトンネルも使います（速さ・おなかがすくまでの時間は設定）。"]]),
    "worm": dict(name="ミミズ", rows=[
        ["大きさ", "種類によってちがいます（このページでは、数字を確かめていません）"],
        ["食べ物", "土をのみこみ、落ち葉を巣穴に引きこみます（ダーウィンの本）"],
        ["地中でのくらし", f"土を体に通して、フンとして出します。これが土をたがやすはたらきになります。夏に地面がかわいたときと、冬に地面がこおるときは、深くもぐって動かなくなり、冬は巣穴の底で丸まってすごす、と書かれています（{SRC['Y_DARWIN']}年・ヨーロッパでの観察）。"],
        ["この絵では", f"春と秋は浅い所、冬とかわいた夏は深さ{BURROW_LO}〜{BURROW_HI}mにいます。通った土には、小さなつぶの印がつきます（設定）。"]]),
    "ant": dict(name="アリ（クロヤマアリ）", rows=[
        ["大きさ", "このページでは、数字を確かめていません"],
        ["食べ物", "夏は、巣の上のほうにいるはたらきアリが、地上へエサをさがしに出ます（何を食べるかは、このページでは確かめていません）"],
        ["地中でのくらし", f"土の中に、トンネルと部屋のある巣を作ります。東京などで巣をほって調べた研究では、トンネルは深さ{SRC['ANT_D']}mまでのびていました。冬は、地面に近いトンネルや部屋が土でふさがり、アリは深い所でかたまってすごします。"],
        ["この絵では", f"冬は深さ{K['ANT_WIN_D']}mより下の部屋に集まります。あなたやモグラがほったトンネルが巣につながると、そこも歩きます（設定）。"]]),
    "cicada": dict(name="セミの幼虫", rows=[
        ["大きさ", "このページでは、数字を確かめていません"],
        ["食べ物", "木の根のしる"],
        ["地中でのくらし", f"土の中で、木の根のしるをすってくらします。北アメリカの「周期ゼミ」は、{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年も土の中ですごします（コネチカット大学）。"],
        ["気をつけること", "日本のセミが土の中ですごす年数は、信頼できる資料で確かめられなかったので、数字を書いていません。"]]),
    "dango": dict(name="ダンゴムシ（オカダンゴムシ）", rows=[
        ["大きさ", f"おとなで約{SRC['DANGO_MM']}mm（名古屋市衛生研究所）"],
        ["食べ物", "いろいろな物を食べる「雑食性（ざっしょくせい）」（名古屋市衛生研究所）"],
        ["くらし", f"家のまわりに多くいます。こん虫ではなく、エビやカニと同じ「軟甲綱（なんこうこう）」のなかまで、体は{SRC['DANGO_SEG']}の節に分かれています（茨城県自然博物館）。明治時代よりあとに日本に入ってきた、と考えられています。"],
        ["この絵では", "地面の上を歩きます。冬はゆっくり、雨のときは少し速く動きます（設定）。"]]),
}


def zukan_table():
    rows = [
        ("モグラ（アズマモグラ）", f"体長{SRC['MOLE_LEN_CM']}cmほど", "ミミズ、コガネムシの幼虫など", f"トンネルは深くても{SRC['MOLE_TUNNEL_D']:.0f}mくらい。1日に数十mほる", "神奈川県立生命の星・地球博物館／東京都の資料"),
        ("ミミズ", "（確かめていません）", "土、落ち葉", f"巣穴の深さ{SRC['BURROW_FT_LO']}〜{SRC['BURROW_FT_HI']}フィート（約{BURROW_LO}〜{BURROW_HI}m・北ドイツ）", f"ダーウィンの本（{SRC['Y_DARWIN']}年）"),
        ("アリ（クロヤマアリ）", "（確かめていません）", "地上でさがす", f"巣のトンネルは深さ{SRC['ANT_D']}mまで（東京など）", f"近藤（{SRC['ANT_YP']}年）の論文の要約"),
        ("セミの幼虫", "（確かめていません）", "木の根のしる", f"周期ゼミは{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年（北アメリカ）", "コネチカット大学"),
        ("ダンゴムシ", f"約{SRC['DANGO_MM']}mm", "雑食性", "土の中ではなく、地面の上（この絵の設定）", "名古屋市衛生研究所／茨城県自然博物館"),
    ]
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return ('<div class="tbl-scroll"><table><thead><tr><th>生き物</th><th>大きさ</th><th>食べ物</th><th>深さ・年数など</th><th>出どころ</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div>")


TEMP_DEPTHS = [0, 0.5, 1, 2, 3, 10]


def temp_table():
    head = "".join(f"<th>{SJ[s]}</th>" for s in PHASE)
    body = "".join(f"<tr><td>{'地面' if z == 0 else str(z) + 'm'}</td>" + "".join(f'<td class="n">{temp(z, s):.1f}℃</td>' for s in PHASE) + "</tr>" for z in TEMP_DEPTHS)
    return f'<div class="tbl-scroll"><table style="min-width:330px"><thead><tr><th>深さ</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def const_table():
    rows = [
        ("深さ10mくらいの土の温度", f"1年じゅうほぼ同じ。東京・大阪で{SRC['T10']}℃、北海道で{SRC['T10_HOKKAIDO']}℃、四国・九州の南部で{SRC['T10_SOUTH']}℃くらい", "環境省"),
        ("夏と冬の、地上と地中の温度の差", f"{SRC['DT_LO']}〜{SRC['DT_HI']}℃", "環境省"),
        ("モグラの体長", f"{SRC['MOLE_LEN_CM']}cmほど（アズマモグラ）", "神奈川県立生命の星・地球博物館"),
        ("モグラが1日にいるエサ", "自分の体重の半分〜同じ量以上、といわれる", "東京都の資料"),
        ("モグラのトンネル", f"1日にほる長さは数十m。範囲は{SRC['MOLE_AREA_LO']}〜{SRC['MOLE_AREA_HI']}m四方。深くても{SRC['MOLE_TUNNEL_D']:.0f}mくらい", "東京都の資料"),
        ("ミミズの数の見つもり", f"1ヘクタールに{SRC['WORM_HA']:,}びき（1平方メートルあたり{WORM_M2:.1f}ひき、と計算できる）", f"ダーウィンの本（{SRC['Y_DARWIN']}年）にあるヘンゼンの見つもり"),
        ("ミミズが地上に出すフン", f"1エーカーに1年で{SRC['CAST_LO']}〜{SRC['CAST_HI']}トン（1平方メートルあたり約{CAST_KG_LO:.1f}〜{CAST_KG_HI:.1f}kg、と計算できる）", f"ダーウィンの本（{SRC['Y_DARWIN']}年・イギリスなどの例）"),
        ("ミミズの巣穴の深さ", f"{SRC['BURROW_FT_LO']}〜{SRC['BURROW_FT_HI']}フィート（約{BURROW_LO}〜{BURROW_HI}m・北ドイツ）", f"ダーウィンの本（{SRC['Y_DARWIN']}年）"),
        ("周期ゼミの幼虫が土の中にいる年数", f"{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年（北アメリカの{SRC['CICADA_SP']}種）", "コネチカット大学"),
        ("クロヤマアリの巣の深さ", f"トンネルは深さ{SRC['ANT_D']}mまで（{SRC['ANT_Y0']}〜{SRC['ANT_Y1']}年に東京・小田原・横浜で調査）", f"近藤（{SRC['ANT_YP']}年）の論文の要約"),
        ("オカダンゴムシ", f"おとなの体長 約{SRC['DANGO_MM']}mm・体の節は{SRC['DANGO_SEG']}", "名古屋市衛生研究所／茨城県自然博物館"),
        ("絵に入れた深さ", f"{K['DMAX']:.0f}mまで（1マスは約{CM * 100:.1f}cm）", "設定（めやす）"),
        ("土の温度のモデル", f"地面の温度のゆれ幅 {K['TA']}℃・ゆれが約0.37倍に弱まる深さ {K['TD']}m", "設定（めやす）"),
        ("生き物の数", f"モグラ1ぴき・ミミズ{K['NW']}ひき・アリ{K['NA']}ひき・セミの幼虫{len(K['CIC'])}ひき・ダンゴムシ{K['ND']}ひき", "設定（めやす）"),
        ("モグラの速さ", f"トンネルの中は1秒に{K['VM']}マス、ほりながらは1秒に{K['VMD']}マス。食べたあと{K['FULLT']}秒は、えものをさがさない", "設定（めやす）"),
        ("ミミズのいる深さ", f"春・秋 {K['WB_SHAL'][0]}〜{K['WB_SHAL'][1]}m／雨 {K['WB_RAIN'][0]}〜{K['WB_RAIN'][1]}m／冬・かわいた夏 {BURROW_LO}〜{BURROW_HI}m", "春・秋・雨は設定（めやす）。冬・夏はダーウィンの本の巣穴の深さ"),
        ("冬にアリが集まる深さ", f"{K['ANT_WIN_D']}mより下", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("土の中は、冬でもあたたかいのですか？",
     f"深い所は、冬でも地面よりあたたかいです。環境省の説明では、深さ10mくらいの土の温度は1年じゅうほぼ同じで、その土地の1年の平均気温とほぼ同じになります（東京・大阪で{SRC['T10']}℃くらい）。"
     f"夏は気温より低く、冬は気温より高くなります。このページのモデルでは、冬の地面は{temp(0, 'winter'):.1f}℃、深さ1mは{temp(1, 'winter'):.1f}℃、深さ3mは{temp(3, 'winter'):.1f}℃です（モデルの数字は、めやすです）。"),
    ("モグラは、1日にどのくらい食べますか？",
     "東京都の資料には、「1日に、自分の体重の半分から同じ量以上のエサが必要といわれる」と書かれています。食べ物は、ミミズ、コガネムシの幼虫、カタツムリ、ナメクジ、クモなどです。"
     "1日にほるトンネルは数十mになります。"),
    ("セミの幼虫は、土の中に何年いますか？",
     f"北アメリカの「周期ゼミ」は、{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年です（コネチカット大学の解説）。幼虫は土の中で、木の根のしるをすってくらします。"
     "日本のセミの年数は、資料によって数字がちがい、信頼できる資料で確かめられなかったので、このページでは数字を書いていません。"),
    ("ミミズは、なぜ「土をたがやす」と言われるのですか？",
     f"ミミズは、土をのみこみ、フンとして出します。ダーウィンは{SRC['Y_DARWIN']}年の本で、ミミズが地上に出すフンの重さを、1エーカーに1年で{SRC['CAST_LO']}〜{SRC['CAST_HI']}トンと見つもりました"
     f"（1平方メートルあたり、約{CAST_KG_LO:.1f}〜{CAST_KG_HI:.1f}kgです）。長い年月のあいだに、土が少しずつ動かされ、まざっていきます。"),
    ("ダンゴムシは、こん虫ですか？",
     f"こん虫ではありません。茨城県自然博物館の資料では、オカダンゴムシは「軟甲綱（なんこうこう）等脚目（とうきゃくもく）」で、エビやカニと同じ軟甲綱のなかまです。体は{SRC['DANGO_SEG']}の節に分かれています。"),
    ("「アリの行列」のシミュレーターとは、何がちがいますか？",
     "「アリの行列はなぜできる？」は、地面を上から見て、アリがフェロモン（においの道しるべ）で行列を作るようすを見るページです。"
     "このページは、土の中を横から見て、アリの巣のほかに、モグラ・ミミズ・セミの幼虫もいっしょに、季節や深さでくらしがどう変わるかを見ます。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "図かんカードと解説の数字は、参考資料で確かめたものです。いっぽう、生き物の速さ・数・季節ごとのいる深さ・雨のときの動き・土の温度のモデルは、絵を動かすための設定（めやす）です。"
     "本物の土の中は、土の種類・水分・場所でちがいます。生き物の大きさも、見やすいように大きくかいています。"),
]
REL = [("ari-pheromone", "🐜", "アリの行列はなぜできる？（フェロモン）"), ("kisetsu-seibutsu", "🌸", "季節と生き物のシミュレーション"),
       ("shokumotsu-rensa", "🦊", "食物連鎖のピラミッド"), ("konchu-sodachi", "🦋", "こん虫の育ち方と体のつくり"),
       ("chisou", "🪨", "柱状図・地層のでき方"), ("hatsuga-jouken", "🌱", "発芽の条件シミュレーション")]

QUIZ = [
    ("問1　モグラのトンネルは、深くてもどのくらい？",
     f"<b>{SRC['MOLE_TUNNEL_D']:.0f}mくらい</b>（東京都の資料）。1日にほるトンネルは、数十mになります。"),
    ("問2　冬、地面と深さ3mでは、どちらがあたたかい？",
     f"<b>深さ3m</b>。このページのモデルでは、冬の地面は{temp(0, 'winter'):.1f}℃、深さ3mは{temp(3, 'winter'):.1f}℃です。深い所は、気温の変化がとどきにくいからです。"),
    ("問3　ミミズが深くもぐって動かなくなるのは、どんなとき？",
     "<b>夏に地面がかわいたときと、冬に地面がこおるとき</b>（ダーウィンの本）。冬は、巣穴の底で丸まってすごします。"),
    ("問4　北アメリカの周期ゼミの幼虫は、土の中に何年いる？",
     f"<b>{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年</b>（コネチカット大学）。木の根のしるをすってくらします。"),
    ("問5　ダンゴムシは、こん虫？",
     "<b>こん虫ではない</b>。エビやカニと同じ「軟甲綱」のなかまです。"),
]

ARTICLE = f"""
<h2>答え：土の中は、深さごとに「すむ場所」が分かれている</h2>
<p>足の下の土の中には、たくさんの生き物がくらしています。そして、生き物ごとに、いる深さがちがいます。</p>
<ul>
<li><b>地面の上・落ち葉のあたり</b>：ダンゴムシが歩いています。</li>
<li><b>浅い所（深さ{SRC['MOLE_TUNNEL_D']:.0f}mくらいまで）</b>：モグラがトンネルをほり、ミミズなどを食べます。木の根のそばには、セミの幼虫がいます。</li>
<li><b>もっと深い所</b>：アリ（クロヤマアリ）の巣のトンネルは、深さ{SRC['ANT_D']}mまでのびていた、という研究があります。ミミズも、冬やかわいた夏には深くもぐります。</li>
</ul>
<p>深い所ほど、土の温度は1年じゅう変わりにくくなります。だから、冬の寒さや夏のかわきをさけたい生き物は、深い所へ動きます。上のシミュレーターで季節を変えて、たしかめてみましょう。</p>

<h2>あそび方</h2>
<ol>
<li><b>ながめる</b>：モグラがミミズをさがし、アリが巣の部屋を行き来し、セミの幼虫が根のしるをすっています。</li>
<li><b>トンネルをほる</b>：土の中を指（マウス）で<b>なぞる</b>と、トンネルができます。アリの巣につなげると、アリが歩きに来ます。モグラも、近道として使います。</li>
<li><b>図かんカードを見る</b>：生き物を<b>タップ</b>するか、絵の下の名前のボタンをおすと、大きさ・食べ物・くらしのカードが出ます。</li>
<li><b>季節と雨を変える</b>：春・夏・秋・冬と、雨のボタンで、生き物のいる深さや動きが変わります。</li>
<li><b>温度を見る</b>：「温度を見る深さ」のスライダーを動かすと、その深さの土の温度（モデル）が出ます。グラフで、4つの季節をくらべられます。</li>
</ol>

<h2>生き物図かん（資料で確かめたこと）</h2>
{zukan_table()}
<p>「（確かめていません）」は、博物館・大学・公的機関の資料で数字を確かめられなかった所です。まちがった数字を書かないように、空けています。</p>

<h2>深さで、土の温度はどう変わる？</h2>
<p>環境省の説明によると、<b>深さ10mくらいの土の温度は、1年じゅうほぼ同じ</b>です。その温度は、その土地の1年の平均気温とほぼ同じで、東京・大阪で{SRC['T10']}℃、北海道で{SRC['T10_HOKKAIDO']}℃、四国・九州の南部で{SRC['T10_SOUTH']}℃くらいです。夏は気温より低く、冬は気温より高くなり、夏と冬には、地上と地中のあいだに{SRC['DT_LO']}〜{SRC['DT_HI']}℃もの差ができます。</p>
<p>このページでは、東京の{SRC['T10']}℃をもとに、かんたんなモデルで、深さごとの温度を計算しています。</p>
{temp_table()}
<p>表の数字は、このページのモデルの計算です（地面の温度のゆれ幅{K['TA']}℃と、ゆれが弱まる深さ{K['TD']}mは、設定です）。本物の温度は、土の種類・水分・日当たりでちがいます。表から、2つのことがわかります。</p>
<ul>
<li><b>深いほど、夏と冬の差が小さい</b>：地面は{temp(0, 'winter'):.1f}〜{temp(0, 'summer'):.1f}℃と大きく変わりますが、深さ3mでは{min(temp(3, s) for s in PHASE):.1f}〜{max(temp(3, s) for s in PHASE):.1f}℃、深さ10mではほとんど変わりません。</li>
<li><b>深い所には、季節がおくれてとどく</b>：春の地面は{temp(0, 'spring'):.1f}℃ですが、深さ2mは{temp(2, 'spring'):.1f}℃で、まだ冬の冷たさがのこっています。熱が土の中をつたわるのに、時間がかかるからです。</li>
</ul>

<h2>モグラ：トンネルをほって、たくさん食べる</h2>
<p>関東の平地で見られるのは、アズマモグラです。体長は{SRC['MOLE_LEN_CM']}cmほどで、ずんどうの体、短いしっぽ、外に向いたシャベルのような大きな前足を持っています（神奈川県立生命の星・地球博物館）。</p>
<p>東京都の資料によると、モグラは肉食で、ミミズ、コガネムシの幼虫、カタツムリ、ナメクジ、クモなどを食べます。<b>1日にほるトンネルは数十m</b>になり、<b>1日に、自分の体重の半分から同じ量以上のエサが必要</b>といわれています。トンネルは、よく使う「本道」と「側道」からできていて、範囲は{SRC['MOLE_AREA_LO']}〜{SRC['MOLE_AREA_HI']}m四方、深さは深くても{SRC['MOLE_TUNNEL_D']:.0f}mくらいです。寿命は{SRC['MOLE_LIFE_LO']}〜{SRC['MOLE_LIFE_HI']}年です。</p>
<p>公園のしばふなどで見かける、土のもり上がった山は「モグラ塚」です。トンネルをほって出た土を、地上までおし上げたものです。</p>

<h2>ミミズ：土を体に通して、たがやす</h2>
<p>ミミズのはたらきを、長い時間をかけて調べたのが、進化論で有名なダーウィンです。{SRC['Y_DARWIN']}年の本に、次のことが書かれています。</p>
<ul>
<li><b>数</b>：ヘンゼンという研究者の見つもりでは、1ヘクタール（100m×100m）の土地に、{SRC['WORM_HA']:,}びきのミミズがいます。1平方メートルあたりに直すと、{WORM_M2:.1f}ひきです。</li>
<li><b>フンの量</b>：ミミズが地上に出すフンは、1エーカーに1年で{SRC['CAST_LO']}〜{SRC['CAST_HI']}トン、という例があげられています。1平方メートルあたりに直すと、約{CAST_KG_LO:.1f}〜{CAST_KG_HI:.1f}kgです（1トンを約1,016kg、1エーカーを約4,047平方メートルとして計算）。</li>
<li><b>深さ</b>：巣穴は、北ドイツで{SRC['BURROW_FT_LO']}〜{SRC['BURROW_FT_HI']}フィート（約{BURROW_LO}〜{BURROW_HI}m）の深さまでとどきます。</li>
<li><b>季節</b>：夏に地面がかわいたときと、冬に地面がこおるときは、深くもぐって、はたらかなくなります。冬は、巣穴の底で、1ぴきで、または何びきかで丸まってすごします。</li>
</ul>
<p>これらは、140年以上前のイギリスやドイツでの観察と見つもりです。日本の土や、日本のミミズの種類では、数字がちがうかもしれません。</p>

<h2>アリの巣：深さ{SRC['ANT_D']}mまでのびるトンネル</h2>
<p>クロヤマアリの巣を、{SRC['ANT_Y0']}〜{SRC['ANT_Y1']}年に東京・小田原・横浜でほって調べた研究があります（{SRC['ANT_YP']}年の論文）。その要約によると、巣のトンネルは<b>深さ{SRC['ANT_D']}mまで</b>のびていました。冬は、地面に近いトンネルや部屋が土でふさがり、アリは深い所でかたまってすごします。夏は、巣の上のほうにいるはたらきアリが、地上へエサをさがしに出ます。</p>
<p>このページの絵では、巣を深さ約{K['AB'] * CM:.1f}mまでかいています。地上に出たアリが、どうやって行列を作るかは、<a href="../ari-pheromone/">アリの行列はなぜできる？（フェロモンの道しるべ）</a>で見られます。</p>

<h2>セミの幼虫：木の根のそばで、長い年月をすごす</h2>
<p>セミの幼虫は、土の中で、木の根のしるをすってくらします。コネチカット大学（アメリカ）の解説によると、北アメリカの東部だけにいる「周期ゼミ」の幼虫は、<b>{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年</b>も土の中ですごします。周期ゼミは{SRC['CICADA_SP']}種いて、4種が{SRC['CICADA_Y1']}年、3種が{SRC['CICADA_Y2']}年です。</p>
<p>日本のセミ（アブラゼミなど）が土の中ですごす年数は、資料によって数字がちがい、信頼できる資料で確かめられなかったので、このページでは数字を書いていません。</p>

<h2>ダンゴムシ：こん虫ではなく、エビやカニのなかま</h2>
<p>オカダンゴムシは、おとなで体長約{SRC['DANGO_MM']}mm。いろいろな物を食べる雑食性で、家のまわりに多くいます。外国から来た生き物で、明治時代よりあとに日本に入ってきたと考えられています（名古屋市衛生研究所）。体は、頭1・むね7・はら5・尾1の、あわせて{SRC['DANGO_SEG']}の節に分かれていて、エビやカニと同じ「軟甲綱」のなかまです（茨城県自然博物館）。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="sm-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>生き物は、見やすいように大きくかいています。本物のアリやダンゴムシは、絵の深さの目もりにくらべて、ずっと小さいです。</li>
<li>場所も時代もちがう資料を、1まいの絵にまとめています。モグラとアリは日本、ミミズはヨーロッパ、周期ゼミは北アメリカの資料です。</li>
<li>季節ごとのいる深さは、「冬やかわいた夏は深くもぐる」という資料の内容をもとにした設定です。深さの数字は、春・秋・雨のときは、このページで決めました。</li>
<li>雨のときの動き（ミミズが浅い所に上がる・アリが外に出ない・ダンゴムシが速くなる）は、絵を動かすための設定です。雨と生き物の動きの関係は、資料で確かめていません。</li>
<li>モグラが食べたミミズは、少しすると別のミミズが出てきます。本物の数の増え方・減り方は、計算していません。</li>
<li>土の温度は、1年の波だけを考えたかんたんなモデルです。1日の中での変化、雨や雪、土の種類は入れていません。</li>
<li>絵の生き物は、特定の種類を正しく写したものではありません。虫が苦手な人も見やすいように、丸く、かわいくかいています。</li>
</ul>

<h2>まとめ：足の下には、深さで分かれた世界がある</h2>
<p>土の中では、モグラがトンネルをほってミミズを食べ、ミミズが土を体に通してたがやし、アリが深くまで巣をのばし、セミの幼虫が木の根のそばで長い年月をすごしています。深い所は、温度が1年じゅう変わりにくいので、冬の寒さやかわきをさける場所にもなります。公園でモグラ塚やアリの巣の入口を見つけたら、その下にどんなトンネルが広がっているか、想像してみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "環境省「地中熱とは？」 " + a("https://www.env.go.jp/water/jiban/post_117.html") +
    f" （深さ10m程度の地中温度は年間を通じて一定で、夏は気温より低く、冬は気温より高い。深さ10mくらいの地温はその土地の年平均気温にほぼ等しく、北海道で{SRC['T10_HOKKAIDO']}℃、東京・大阪で{SRC['T10']}℃、四国・九州の南部で{SRC['T10_SOUTH']}℃程度。夏と冬に地上と地中の間で{SRC['DT_LO']}〜{SRC['DT_HI']}℃の温度差が生じる）",
    "東京都産業労働局のサイトにある資料「野ネズミ・モグラの防除法」 " + a("https://www.sangyo-rodo.metro.tokyo.lg.jp/documents/d/sangyo-rodo/310_010_050_000_mouse_mole-pdf") +
    f" （関東の平地に見られるのはアズマモグラ。肉食。1日に掘るトンネルは数十mに達し、ミミズ、コガネムシの幼虫、カタツムリ、ナメクジ、クモなどを食べる。1日に自分の体重の半分から同量以上の餌が必要といわれる。トンネルの範囲は{SRC['MOLE_AREA_LO']}〜{SRC['MOLE_AREA_HI']}m四方。トンネルは深くても1m程度。寿命は{SRC['MOLE_LIFE_LO']}〜{SRC['MOLE_LIFE_HI']}年）",
    "山口佳秀（学芸員）「小さなモグラ・ヒメヒミズは何処へ」神奈川県立生命の星・地球博物館『自然科学のとびら』第4巻第4号（1998年12月15日発行） " + a("https://nh.kanagawa-museum.jp/assets/icp/contents/1599810616093/simple/tobira15_5yamaguchi.pdf") +
    f" （モグラ塚は、モグラがトンネル工事で掘り出した土を地上まで押し上げたもの。アズマモグラは体長{SRC['MOLE_LEN_CM']}cmほど。寸胴型で短い尾、シャベル状の外に向いた大きな前肢を持つ）",
    f"Darwin, C. ({SRC['Y_DARWIN']}). The Formation of Vegetable Mould through the Action of Worms, with Observations on their Habits. （Project Gutenberg 版） " + a("https://www.gutenberg.org/ebooks/2355") +
    f" （ヘンゼンの見つもりで、1ヘクタールに{SRC['WORM_HA']:,}びき（1エーカーに{SRC['WORM_ACRE']:,}びき）。地上に出るフンは、例によって1エーカーに1年で{SRC['CAST_LO']}〜{SRC['CAST_HI']}トン。巣穴の深さは北ドイツで{SRC['BURROW_FT_LO']}〜{SRC['BURROW_FT_HI']}フィート。夏に地面がかわいたときと冬に地面がこおるときは深くもぐってはたらかなくなり、冬は巣穴の底で丸まってすごす。1平方メートルあたりの数字と、メートルへの直しは、このページの計算）",
    "University of Connecticut, Biodiversity Research Collections「Periodical Cicada Information Pages」 " + a("https://cicadas.uconn.edu/") +
    f" （セミの幼虫は土の中で、根のしるをすってくらす。周期ゼミの幼虫は{SRC['CICADA_Y1']}年か{SRC['CICADA_Y2']}年を土の中ですごす。{SRC['CICADA_SP']}種いて、北アメリカの東部だけにいる）",
    f"近藤正樹（{SRC['ANT_YP']}）「クロヤマアリのコロニーに関する生物経済学的研究-1-」日本生態学会誌 18巻3号 124–133ページ（論文情報と要約） " + a("https://cir.nii.ac.jp/crid/1390282679268524800") +
    f" （{SRC['ANT_Y0']}〜{SRC['ANT_Y1']}年に東京・小田原・横浜で巣をほって調べた。巣のトンネルは深さ{SRC['ANT_D']}mまでのびる。冬は地面に近いトンネルや部屋が土でふさがり、アリは深い所へ下がる。夏は上のほうのはたらきアリが地上へエサをさがしに出る。このページでは、要約の内容だけを使っています）",
    "名古屋市 健康福祉局 衛生研究所 生活環境部「ワラジムシ・ダンゴムシ類」 " + a("https://www.city.nagoya.jp/kenkofukushi/eisei/1015269/1034848/1015298/1034491/1015373.html") +
    f" （オカダンゴムシ：成体の体長約{SRC['DANGO_MM']}mm。雑食性。人家の周辺に多く発生するが、人畜に無害。外来種で、日本には明治以降に入ってきたものと考えられている）",
    "ミュージアムパーク茨城県自然博物館 サンデーサイエンス「小さな虫を大きくつくろう」（動物研究室） " + a("https://www.nat.museum.ibk.ed.jp/wp-content/uploads/2024/08/01.pdf") +
    f" （オカダンゴムシは軟甲綱 等脚目。体節は頭部1・胸部7・腹部5・尾1の全部で{SRC['DANGO_SEG']}節。エビやカニも軟甲綱）",
    f"絵に入れた深さ（{K['DMAX']:.0f}m）、土の温度のモデルのゆれ幅（{K['TA']}℃）と弱まる深さ（{K['TD']}m）、生き物の数と速さ、春・秋・雨のときのミミズの深さ、冬にアリが集まる深さ（{K['ANT_WIN_D']}m）、"
    "雨のときの生き物の動き、モグラがおなかをすかせるまでの時間は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.sm-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sm-h:first-child{margin-top:0}
.sm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#f6efe2;border:1.5px solid #d9c3a0;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.sm-req b{color:#7a5327;font-size:12.5px;white-space:nowrap}
.sm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
#smWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #b99a72;background:#8a6744}
#smMain{display:block;width:100%;aspect-ratio:16/10;touch-action:none;cursor:crosshair;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.sm-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(58,38,20,.8);border-radius:12px;padding:5px 11px 6px;line-height:1.25;pointer-events:none;white-space:nowrap}
.sm-hud small{display:block;font-size:11px;font-weight:700;opacity:.92}
.sm-hud b{font-size:21px;font-variant-numeric:tabular-nums}
.sm-hud i{display:inline;font-style:normal;font-size:12px;color:#ffe9bd;margin-left:6px}
.sm-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.sm-ov button{border:0;border-radius:999px;background:rgba(58,38,20,.8);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:38px}
.sm-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.sm-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.sm-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.sm-chips button.on{background:#f6efe2;border-color:#a9793f;color:#6b4518}
.sm-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.sm-sum{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:4px}
.sm-sum div{background:#f6efe2;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.sm-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.sm-sum b{display:block;font-size:18px;color:#6b4518;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.sm-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.sm-note{font-size:13.5px;color:var(--ink);background:#f6efe2;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.sm-card{border:2px solid #d9c3a0;border-radius:14px;background:#fffdf8;padding:12px 14px;margin:10px 0 0}
.sm-card h3{margin:0 0 6px;font-size:16px;color:#6b4518}
.sm-card dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 10px;font-size:13.5px;line-height:1.7}
.sm-card dt{font-weight:800;color:#7a5327;white-space:nowrap}
.sm-card dd{margin:0;overflow-wrap:anywhere}
.sm-card p{margin:0;font-size:13.5px;color:var(--ink-2)}
#smGraph{display:block;width:100%;aspect-ratio:16/8;border-radius:14px;background:#fffdf8;border:1px solid var(--line);margin-top:10px}
.sm-sl{margin-top:10px}
.sm-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.sm-sl label b{font-size:13.5px;color:#7a5327;font-variant-numeric:tabular-nums;text-align:right}
.sm-sl input[type=range]{width:100%;height:32px;accent-color:#a9793f}
.sm-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.sm-ctrl .btn{width:auto;padding:11px 16px;min-height:46px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article .tbl-scroll td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.article h3{font-size:16px;margin:18px 0 6px}
.sm-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sm-quiz summary{cursor:pointer;font-weight:700}
.sm-quiz p{margin:8px 0 2px}
@media (max-width:640px){#smMain{aspect-ratio:1/1}#smGraph{aspect-ratio:16/11}.sm-sum{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-sum b{font-size:16px}.sm-hud b{font-size:18px}.sm-ov button{font-size:12px;padding:8px 10px}.sm-card dl{grid-template-columns:1fr;gap:0}.sm-card dt{margin-top:6px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sm-h">① 土の中をのぞく（なぞってトンネルをほる・タップで図かん）</h2>
    <div id="smWrap">
      <canvas id="smMain" tabindex="0" aria-label="土の中を横から切った絵。モグラ、ミミズ、アリの巣、セミの幼虫、ダンゴムシがいます。なぞるとトンネルをほれて、生き物をタップすると図かんカードが出ます"></canvas>
      <div class="sm-hud"><small>地面の温度（東京のめやす・モデル）</small><b id="smT">—</b><i id="smS"></i></div>
      <div class="sm-ov"><button type="button" id="smPause" aria-pressed="false">⏸ とめる</button></div>
    </div>
    <div class="sm-chips" role="group" aria-label="季節と天気">
      <span class="sm-lab">季節</span>
      <button type="button" data-sea="spring" class="on">🌸 春</button>
      <button type="button" data-sea="summer">☀️ 夏</button>
      <button type="button" data-sea="autumn">🍂 秋</button>
      <button type="button" data-sea="winter">⛄ 冬</button>
      <button type="button" id="smRain" aria-pressed="false">☔ 雨：なし</button>
    </div>
    <p class="sm-hint">👆 土の中を<b>なぞる</b>とトンネルができます。生き物を<b>タップ</b>すると図かんカードが出ます（絵の上では、ページは動きません）。右はしの色の帯は土の温度（青いほど冷たい）、数字は深さです。</p>
    <p class="sm-note" id="smMsg" aria-live="polite">モグラがミミズをさがしています。土の中をなぞって、トンネルをほってみましょう。</p>
    <div class="sm-chips" role="group" aria-label="図かんカードを見る">
      <span class="sm-lab">図かん</span>
      <button type="button" data-card="mole">モグラ</button>
      <button type="button" data-card="worm">ミミズ</button>
      <button type="button" data-card="ant">アリ</button>
      <button type="button" data-card="cicada">セミの幼虫</button>
      <button type="button" data-card="dango">ダンゴムシ</button>
    </div>
    <div class="sm-card" id="smCard" aria-live="polite"><p>生き物をタップするか、上の名前のボタンをおすと、ここに図かんカードが出ます。</p></div>

    <h2 class="sm-h">② いまのようす</h2>
    <div class="sm-sum">
      <div><span>地面の温度</span><b id="rT0">—</b><small>東京のめやす（モデル）</small></div>
      <div><span id="rTpL">深さ1.0mの温度</span><b id="rTp">—</b><small>モデルの計算</small></div>
      <div><span>モグラが食べたミミズ</span><b id="rEat">0ひき</b><small>食べると、少しして別のミミズが出ます</small></div>
      <div><span>ミミズが通った土</span><b id="rPass">0%</b><small>絵の中の土のうち</small></div>
      <div><span>ほったトンネル</span><b id="rDig">0m</b><small id="rDigS">あなた 0m・モグラ 0m（めやす）</small></div>
      <div><span>アリが巣に運んだエサ</span><b id="rFood">0こ</b><small>冬と雨の日は、外に出ません（設定）</small></div>
    </div>
    <div class="sm-sl"><label for="sP"><span>🌡 温度を見る深さ</span><b id="vP"></b></label><input type="range" id="sP" min="0" step="0.1"></div>
    <canvas id="smGraph" aria-label="深さと土の温度のグラフ。春夏秋冬の4本の線があり、深くなるほど同じ温度に近づきます"></canvas>
    <p class="sm-hint">グラフは、深さ（たて）と土の温度（よこ）です。太い線がいまの季節。深くなるほど、4本の線が1つに近づきます（深さ10mくらいで、1年じゅうほぼ同じ＝環境省）。線の形は、このページのモデルの計算（めやす）です。</p>
    <div class="sm-ctrl">
      <button class="btn btn-ghost" id="smReset" type="button">↺ トンネルを消して、はじめから</button>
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
  const K = __CONST__, CARDS = __CARDS__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const RM = !!(MQ && MQ.matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const GC = K.GC, GR = K.GR, NC = GC * GR, CM = K.DMAX / GR, MR = Math.round(K.MOLE_D / CM), WR = Math.round(K.ANT_WIN_D / CM), EI = K.AX;
  const PH = { spring: 0, summer: Math.PI / 2, autumn: Math.PI, winter: Math.PI * 1.5 }, SJ = { spring: '春', summer: '夏', autumn: '秋', winter: '冬' };
  const temp = (z, s) => K.TM + K.TA * Math.exp(-z / K.TD) * Math.sin(PH[s] - z / K.TD);
  const KJ = { mole: 'モグラ', worm: 'ミミズ', ant: 'アリ', cicada: 'セミの幼虫', dango: 'ダンゴムシ' };

  // ---------- 土の中の計算（絵とは切りはなしてある。場所は「マス」の単位） ----------
  const S = { season: 'spring', rain: false, probe: K.P0, eaten: 0, passedN: 0, userDug: 0, moleDug: 0, food: 0, t: 0, sel: null };
  let R = rng(1), dug = new Uint8Array(NC), passed = new Uint8Array(NC), worms = [], ants = [], dangos = [], cics = [], mole = null, roomCells = [], newCells = [];
  const inb = (x, y) => x >= 0 && y >= 0 && x < GC && y < GR;
  function carve(x, y, ty) { if (!inb(x, y)) return false; const c = x + y * GC; if (dug[c]) return false; dug[c] = ty; newCells.push(c); return true; }
  const band = () => S.season === 'winter' ? K.WB_DEEP : S.rain ? K.WB_RAIN : S.season === 'summer' ? K.WB_DEEP : K.WB_SHAL;
  function spawnWorm(w) { const b = band(); w.gx = 2 + R() * (GC - 5); w.gy = (b[0] + R() * (b[1] - b[0])) / CM; w.a = R() < 0.5 ? 0 : Math.PI; w.alive = true; w.curl = 0; w.ph = R() * TAU; w.trail = []; for (let i = K.WSEG; i > 0; i--) w.trail.push([w.gx - Math.cos(w.a) * i * 0.5, w.gy]); }
  function init(seed) {
    R = rng(seed || 1); dug.fill(0); passed.fill(0); newCells = []; roomCells = [];
    S.eaten = S.passedN = S.userDug = S.moleDug = S.food = 0; S.t = 0; S.sel = null;
    const sx = gy => K.AX + Math.round(Math.sin(gy * 0.55));
    let p0 = K.AX; for (let gy = 0; gy <= K.AB; gy++) { const gx = sx(gy); carve(gx, gy, 2); if (gx !== p0) carve(p0, gy, 2); p0 = gx; }
    K.AROOMS.forEach((gy, i) => { const sd = i % 2 ? 1 : -1, x0 = sx(gy); for (let k = 1; k <= 5; k++) { carve(x0 + sd * k, gy, 2); roomCells.push(x0 + sd * k + gy * GC); if (k >= 2) { carve(x0 + sd * k, gy + 1, 2); roomCells.push(x0 + sd * k + (gy + 1) * GC); } } });
    for (let gx = 14; gx <= 38; gx++) carve(gx, 4, 1);
    carve(20, 5, 1); carve(21, 6, 1); for (let gx = 22; gx <= 25; gx++) { carve(gx, 7, 1); carve(gx, 8, 1); }
    for (let gy = 0; gy < 4; gy++) carve(K.HX, gy, 1);
    worms = []; for (let i = 0; i < K.NW; i++) { const w = { respawn: 0 }; spawnWorm(w); worms.push(w); }
    ants = []; for (let i = 0; i < K.NA; i++) { const c = roomCells[(R() * roomCells.length) | 0]; ants.push({ gx: c % GC, gy: (c / GC) | 0, path: null, pi: 0, wait: R() * 2.5, st: 'in', sx: 0, carry: false, goOut: false, dir: 1, ph: R() * TAU }); }
    mole = { gx: 23, gy: 7, path: null, pi: 0, rep: 0, eatT: 0, nap: 0, full: 2, hunt: false, dir: 1, ph: 0, dig: false };
    cics = K.CIC.map(c => ({ gx: c[0], gy: c[1] / CM, ph: R() * TAU }));
    dangos = []; for (let i = 0; i < K.ND; i++) dangos.push({ gx: 14 + R() * 26, gy: -0.6, dir: R() < 0.5 ? -1 : 1, wait: 0, ph: R() * TAU });
  }
  // アリ：ほってあるマスだけを通る道さがし
  const bq = new Int32Array(NC), bprev = new Int32Array(NC);
  function bfs(from) {
    bprev.fill(-2); let h = 0, t = 0; bq[t++] = from; bprev[from] = -1;
    while (h < t) { const c = bq[h++], cx = c % GC, cy = (c - cx) / GC; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const nx = cx + dx, ny = cy + dy; if (!inb(nx, ny)) continue; const n = nx + ny * GC; if (!dug[n] || bprev[n] !== -2) continue; bprev[n] = c; bq[t++] = n; } }
    return t;
  }
  function pathTo(to) { const p = []; for (let c = to; c >= 0; c = bprev[c]) p.push(c); p.reverse(); return p; }
  function cellOf(o) { let c = clamp(Math.round(o.gx), 0, GC - 1) + clamp(Math.round(o.gy), 0, GR - 1) * GC; if (!dug[c]) { o.gx = EI; o.gy = 0; c = EI; } return c; }
  function retarget(a) {
    const from = cellOf(a), n = bfs(from), winter = S.season === 'winter';
    if (!winter && !S.rain && R() < K.PFOR && bprev[EI] !== -2) { a.path = pathTo(EI); a.pi = 0; a.goOut = true; return; }
    let tgt = -1;
    if (R() < 0.55 || winter) for (let k = 0; k < 14 && tgt < 0; k++) { const c = roomCells[(R() * roomCells.length) | 0]; if (bprev[c] !== -2 && (!winter || ((c / GC) | 0) >= WR)) tgt = c; }
    for (let k = 0; k < 14 && tgt < 0; k++) { const c = bq[(R() * n) | 0]; if (!winter || ((c / GC) | 0) >= WR) tgt = c; }
    if (tgt < 0) tgt = from; a.path = pathTo(tgt); a.pi = 0;
  }
  function stepAnt(a, dt) {
    const winter = S.season === 'winter', sp = K.VA * (winter ? K.WSLOW : 1), m = sp * dt; a.ph += dt * 18;
    if (a.st !== 'in') {
      if (a.st === 'out' && (winter || S.rain)) a.st = 'ret';
      const m = K.VA * dt, tx = a.st === 'out' ? a.sx : EI, dx = tx - a.gx; a.gy = -0.6; if (dx) a.dir = Math.sign(dx);
      if (Math.abs(dx) <= m) { a.gx = tx; if (a.st === 'out') { a.carry = true; a.st = 'ret'; } else { a.st = 'in'; a.gy = 0; a.wait = 0; retarget(a); a.goOut = false; if (a.path.length < 2) { bfs(EI); const c = roomCells[(R() * roomCells.length) | 0]; a.path = pathTo(c); a.pi = 0; } } }
      else a.gx += Math.sign(dx) * m * 0.7;
      return;
    }
    if (a.path && a.pi < a.path.length) { const c = a.path[a.pi], tx = c % GC, ty = (c - tx) / GC, dx = tx - a.gx, dy = ty - a.gy, d = Math.hypot(dx, dy); if (d <= m) { a.gx = tx; a.gy = ty; a.pi++; } else { a.gx += dx / d * m; a.gy += dy / d * m; if (Math.abs(dx) > 0.01) a.dir = Math.sign(dx); } return; }
    if (a.goOut) { a.goOut = false; a.st = 'out'; a.sx = clamp(EI + (R() < 0.5 ? -1 : 1) * (K.FOR0 + R() * (K.FOR1 - K.FOR0)), 1, GC - 3); return; }
    if (a.carry) { a.carry = false; S.food++; }
    a.wait -= dt; if (a.wait > 0) return; a.wait = (K.AW0 + R() * K.AW1) * (winter ? 4 : 1); retarget(a);
  }
  // モグラ：今あるトンネルを通りやすい道さがし（深さは MOLE_D まで）
  const MN = GC * MR, md = new Float32Array(MN), mp = new Int32Array(MN), mv = new Uint8Array(MN);
  function molePath(from, to) {
    md.fill(1e9); mv.fill(0); mp.fill(-1); md[from] = 0;
    for (;;) {
      let c = -1, b = 1e9; for (let i = 0; i < MN; i++) if (!mv[i] && md[i] < b) { b = md[i]; c = i; }
      if (c < 0 || c === to) break; mv[c] = 1; const cx = c % GC, cy = (c - cx) / GC;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const nx = cx + dx, ny = cy + dy; if (nx < 1 || nx >= GC - 1 || ny < 1 || ny >= MR) continue; const n = nx + ny * GC; if (mv[n]) continue; const w = (dug[n] ? 1 : K.DIGC) * (dx && dy ? 1.41 : 1); if (b + w < md[n]) { md[n] = b + w; mp[n] = c; } }
    }
    if (md[to] >= 1e9) return []; const p = []; for (let c = to; c >= 0 && c !== from; c = mp[c]) p.push(c); p.reverse(); return p;
  }
  let onEat = null;
  function stepMole(dt) {
    const m = mole; m.ph += dt; m.dig = false; m.full -= dt;
    if (m.eatT > 0) { m.eatT -= dt; return; }
    if (m.nap > 0) { m.nap -= dt; if (m.full > 0) return; m.nap = 0; }
    m.rep -= dt; const done = !m.path || m.pi >= m.path.length;
    if (m.rep <= 0) {
      m.rep = done ? K.MREP * 0.4 : K.MREP; let best = null, bd = 1e9;
      if (m.full <= 0) for (const w of worms) { if (!w.alive || w.gy > MR - 0.6) continue; const d = Math.hypot(w.gx - m.gx, w.gy - m.gy); if (d < bd) { bd = d; best = w; } }
      const from = clamp(Math.round(m.gx), 1, GC - 2) + clamp(Math.round(m.gy), 1, MR - 1) * GC;
      if (best) { m.hunt = true; m.path = molePath(from, clamp(Math.round(best.gx), 1, GC - 2) + clamp(Math.round(best.gy), 1, MR - 1) * GC); m.pi = 0; }
      else if (done || m.hunt) { m.hunt = false; let to = 23 + 7 * GC; for (let k = 0; k < 40; k++) { const c = GC + ((R() * (MN - GC)) | 0); if (dug[c] === 1) { to = c; break; } } m.path = molePath(from, to); m.pi = 0; }
    }
    if (m.path && m.pi < m.path.length) {
      const c = m.path[m.pi], tx = c % GC, ty = (c - tx) / GC, dx = tx - m.gx, dy = ty - m.gy, d = Math.hypot(dx, dy), mm = (dug[c] ? K.VM : K.VMD) * dt; m.dig = !dug[c];
      if (d <= mm) { m.gx = tx; m.gy = ty; m.pi++; if (!dug[c]) { carve(tx, ty, 1); S.moleDug++; } if (m.pi >= m.path.length && !m.hunt) m.nap = 1.5 + R() * 3; }
      else { m.gx += dx / d * mm; m.gy += dy / d * mm; if (Math.abs(dx) > 0.01) m.dir = Math.sign(dx); }
    }
    if (m.full <= 0) for (const w of worms) if (w.alive && Math.hypot(w.gx - m.gx, w.gy - m.gy) < K.EATR) { w.alive = false; w.respawn = K.WRESP0 + R() * K.WRESP1; S.eaten++; m.eatT = K.EATT; m.full = K.FULLT; m.hunt = false; m.path = null; if (S.sel && S.sel.ref === w) S.sel = null; if (onEat) onEat(); break; }
  }
  function stepWorm(w, dt) {
    if (!w.alive) { w.respawn -= dt; if (w.respawn <= 0) spawnWorm(w); return; }
    const b = band(), g0 = b[0] / CM, g1 = b[1] / CM, winter = S.season === 'winter'; w.ph += dt * 4; let vx = 0, vy = 0;
    if (w.gy < g0 - 0.1) { vy = K.VWV; vx = Math.cos(w.a) * K.VW * 0.3; w.curl = 0; }
    else if (w.gy > g1 + 0.1) { vy = -K.VWV; vx = Math.cos(w.a) * K.VW * 0.3; w.curl = 0; }
    else if (winter) { w.curl = Math.min(1, w.curl + dt); return; }
    else { w.curl = 0; w.a += (R() - 0.5) * K.WTURN * dt * 2; const sp = K.VW * (S.season === 'summer' && !S.rain ? K.WSUM : 1); vx = Math.cos(w.a) * sp; vy = Math.sin(w.a) * sp * 0.5; if (w.gy + vy * dt < g0 || w.gy + vy * dt > g1) { w.a = -w.a; vy = -vy; } }
    w.gx += vx * dt; w.gy += vy * dt;
    if (w.gx < 1.5) { w.gx = 1.5; w.a = Math.PI - w.a; } else if (w.gx > GC - 3.5) { w.gx = GC - 3.5; w.a = Math.PI - w.a; }
    const l = w.trail[w.trail.length - 1]; if (!l || Math.hypot(w.gx - l[0], w.gy - l[1]) > 0.5) { w.trail.push([w.gx, w.gy]); if (w.trail.length > K.WSEG) w.trail.shift(); }
    const c = clamp(Math.round(w.gx), 0, GC - 1) + clamp(Math.round(w.gy), 0, GR - 1) * GC; if (!passed[c]) { passed[c] = 1; S.passedN++; newCells.push(-c - 1); }
  }
  function stepDango(d, dt) {
    d.ph += dt * 10; if (d.wait > 0) { d.wait -= dt; return; }
    const sp = K.VD * (S.season === 'winter' ? K.WSLOW : 1) * (S.rain ? K.DRAIN : 1); d.gx += d.dir * sp * dt;
    if (d.gx < 12) { d.gx = 12; d.dir = 1; } else if (d.gx > 43) { d.gx = 43; d.dir = -1; }
    if (R() < 0.25 * dt) { d.wait = 0.8 + R() * 2.5; if (R() < 0.4) d.dir = -d.dir; }
  }
  function step(dt) { S.t += dt; for (const w of worms) stepWorm(w, dt); stepMole(dt); for (const a of ants) stepAnt(a, dt); for (const d of dangos) stepDango(d, dt); for (const c of cics) c.ph += dt * 3; }
  function digLine(ax, ay, bx, by) { const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) * 2)); let k = 0; for (let i = 0; i <= n; i++) { const x = Math.round(ax + (bx - ax) * i / n), y = Math.round(ay + (by - ay) * i / n); if (x >= 1 && x < GC - 2 && y >= 0 && carve(x, y, 1)) k++; } S.userDug += k; return k; }

  // ---------- 画面 ----------
  const cv = $('smMain'), g = cv.getContext('2d'), gc = $('smGraph');
  let dpr = 1, w = 300, h = 300, u = 1, G = 60, cw = 5, ch = 7, bg = null, lay = null, lg = null, running = !RM, visible = true, raf = 0, last = 0, uiAcc = 0;
  const px = gx => (gx + 0.5) * cw, py = gy => G + (gy + 0.5) * ch;
  const DR = rng(7), parts = []; for (let i = 0; i < 28; i++) parts.push({ x: DR(), y: DR(), v: 0.5 + DR() * 0.7, p: DR() * TAU });
  const peb = []; for (let i = 0; i < 46; i++) peb.push([DR(), DR(), 1.5 + DR() * 3.5, DR()]);
  function tcol(T) { const t = clamp(T / 32, 0, 1), a = t < 0.5 ? [58, 124, 201] : [240, 196, 80], b = t < 0.5 ? [240, 196, 80] : [226, 84, 60], k = t < 0.5 ? t * 2 : (t - 0.5) * 2; return 'rgb(' + a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(',') + ')'; }
  function size() {
    const r = cv.getBoundingClientRect(); w = Math.max(200, Math.round(r.width)); h = Math.max(160, Math.round(r.height)); dpr = Math.min(2, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    u = clamp(Math.sqrt(w * h) / K.UREF, K.UMIN, K.UMAX); G = Math.round(h * K.GF); cw = w / GC; ch = (h - G) / GR; bg = null; lay = null;
  }
  function layCell(c) { const x = px(c % GC), y = py((c / GC) | 0); lg.fillStyle = dug[c] === 2 ? '#3d2a1c' : '#4b3423'; lg.beginPath(); lg.arc(x, y, Math.max(cw, ch) * 0.8, 0, TAU); lg.fill(); }
  function layPass(c) { const x = px(c % GC), y = py((c / GC) | 0), q = (c * 2654435761 >>> 0) / 4294967296; lg.fillStyle = 'rgba(255,236,200,.10)'; lg.beginPath(); lg.arc(x, y, cw * 0.8, 0, TAU); lg.fill(); lg.fillStyle = 'rgba(58,38,20,.6)'; for (let i = 0; i < 2; i++) { lg.beginPath(); lg.arc(x + (q - 0.5 + i * 0.37) * cw * 0.9, y + ((q * 7 % 1) - 0.5 + i * 0.2) * ch * 0.7, 1.1 * u, 0, TAU); lg.fill(); } }
  function mkLay() { lay = document.createElement('canvas'); lay.width = cv.width; lay.height = cv.height; lg = lay.getContext('2d'); lg.setTransform(dpr, 0, 0, dpr, 0, 0); for (let c = 0; c < NC; c++) if (passed[c]) layPass(c); for (let c = 0; c < NC; c++) if (dug[c]) layCell(c); newCells.length = 0; }
  function flushLay() { if (!lay) { mkLay(); return; } for (const c of newCells) c < 0 ? layPass(-c - 1) : layCell(c); newCells.length = 0; }
  function mkBg() {
    bg = document.createElement('canvas'); bg.width = cv.width; bg.height = cv.height; const b = bg.getContext('2d'); b.setTransform(dpr, 0, 0, dpr, 0, 0);
    const s = S.season, sky = { spring: ['#bfe6fb', '#eef9ff'], summer: ['#6fc1f2', '#cdeeff'], autumn: ['#f3cf98', '#fdf0dc'], winter: ['#c6d2df', '#eef2f6'] }[s];
    let gr = b.createLinearGradient(0, 0, 0, G); gr.addColorStop(0, sky[0]); gr.addColorStop(1, sky[1]); b.fillStyle = gr; b.fillRect(0, 0, w, G);
    if (S.rain) { b.fillStyle = 'rgba(86,98,116,.42)'; b.fillRect(0, 0, w, G); }
    else if (s !== 'winter') { b.fillStyle = s === 'summer' ? '#fff3a6' : '#fff8cf'; b.beginPath(); b.arc(w * 0.72, G * 0.36, (s === 'summer' ? 15 : 11) * u, 0, TAU); b.fill(); }
    // 木
    const tx = px(8), tw = 20 * u; b.fillStyle = '#7b5433'; b.fillRect(tx - tw / 2, 0, tw, G + 3);
    if (s === 'winter') { b.strokeStyle = '#7b5433'; b.lineWidth = 5 * u; b.lineCap = 'round'; for (const k of [-1, 1]) { b.beginPath(); b.moveTo(tx, G * 0.5); b.lineTo(tx + k * 44 * u, G * 0.08); b.stroke(); } }
    else { b.fillStyle = { spring: '#f7b6cf', summer: '#4fae5c', autumn: '#e8893a' }[s]; for (const [dx, dy, r] of [[-34, 0.05, 30], [0, -0.1, 38], [36, 0.08, 28]]) { b.beginPath(); b.arc(tx + dx * u, G * dy, r * u, 0, TAU); b.fill(); } }
    // 土
    gr = b.createLinearGradient(0, G, 0, h); gr.addColorStop(0, '#5f422b'); gr.addColorStop(0.14, '#7e5b3d'); gr.addColorStop(0.5, '#9b7550'); gr.addColorStop(1, '#ae8b64'); b.fillStyle = gr; b.fillRect(0, G, w, h - G);
    if (S.rain) { gr = b.createLinearGradient(0, G, 0, G + (h - G) * 0.45); gr.addColorStop(0, 'rgba(28,18,8,.34)'); gr.addColorStop(1, 'rgba(28,18,8,0)'); b.fillStyle = gr; b.fillRect(0, G, w, (h - G) * 0.45); }
    for (const p of peb) { b.fillStyle = p[3] < 0.5 ? 'rgba(255,240,215,.16)' : 'rgba(50,32,16,.18)'; b.beginPath(); b.ellipse(p[0] * w, G + 6 + p[1] * (h - G - 10), p[2] * u * 1.4, p[2] * u, 0, 0, TAU); b.fill(); }
    // 根
    b.lineCap = 'round'; b.strokeStyle = '#6a4628';
    const root = (ex, ey, lw) => { b.lineWidth = lw * u; b.beginPath(); b.moveTo(tx, G); b.quadraticCurveTo(tx + (ex - tx) * 0.15, (G + ey) / 2, ex, ey); b.stroke(); b.lineWidth = lw * 0.5 * u; b.beginPath(); b.moveTo(ex, ey); b.quadraticCurveTo(ex + Math.sign(ex - tx || 1) * 6 * u, ey + 14 * u, ex + Math.sign(ex - tx || 1) * 14 * u, ey + 30 * u); b.stroke(); };
    for (const c of K.CIC) root(px(c[0]) + 15 * u, py(c[1] / CM) - 3 * u, 4.5);
    root(px(1.5), py(0.5 / CM), 4); root(px(15), py(0.35 / CM), 3.5); root(px(8.5), py(1.0 / CM), 5);
    // 地面
    b.fillStyle = '#84552a'; b.fillRect(0, G - 2 * u, w, 4 * u);
    if (s === 'winter') { b.fillStyle = '#fff'; b.beginPath(); b.moveTo(0, G); for (let i = 0; i <= 24; i++) b.lineTo(w * i / 24, G - (4 + 2 * Math.sin(i * 1.9)) * u); b.lineTo(w, G); b.closePath(); b.fill(); }
    else { b.strokeStyle = { spring: '#7cc46a', summer: '#3f9d4d', autumn: '#b79a4b' }[s]; b.lineWidth = 1.6 * u; for (let i = 0; i < 70; i++) { const x = (i + 0.5) / 70 * w, hh = (4 + ((i * 37) % 5)) * u; b.beginPath(); b.moveTo(x, G); b.lineTo(x + ((i % 3) - 1) * 2 * u, G - hh); b.stroke(); }
      if (s === 'autumn') for (let i = 0; i < 16; i++) { b.fillStyle = i % 2 ? '#e0792e' : '#d9a233'; b.beginPath(); b.ellipse(w * ((i * 0.0613 + 0.03) % 1), G - 1.5 * u, 4 * u, 2 * u, i, 0, TAU); b.fill(); } }
    // モグラ塚・アリの巣の入口
    b.fillStyle = '#7e5b3d'; b.beginPath(); b.ellipse(px(K.HX), G, 13 * u, 7 * u, 0, Math.PI, TAU); b.fill();
    b.fillStyle = '#8f6a47'; b.beginPath(); b.ellipse(px(K.AX), G, 7 * u, 3 * u, 0, Math.PI, TAU); b.fill();
    // 温度の帯と深さの目もり
    const bw = 7 * u; for (let i = 0; i < GR; i++) { b.fillStyle = tcol(temp((i + 0.5) * CM, s)); b.fillRect(w - bw, G + i * ch, bw, ch + 0.6); }
    b.font = '800 ' + Math.round(11 * u) + 'px ' + FONT; b.textAlign = 'right'; b.textBaseline = 'middle';
    for (let d = 1; d <= K.DMAX; d++) { const y = Math.min(h - 8 * u, G + d / K.DMAX * (h - G)); b.fillStyle = 'rgba(255,255,255,.5)'; b.fillRect(w - bw - 10 * u, y - 0.5, 10 * u, 1); b.fillStyle = 'rgba(40,24,10,.55)'; b.fillText(d + 'm', w - bw - 12 * u + 1, y + 1); b.fillStyle = '#fff'; b.fillText(d + 'm', w - bw - 12 * u, y); }
  }
  const circ = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
  function drawMole(m) {
    g.save(); g.translate(px(m.gx), py(m.gy)); g.scale(m.dir * u, u);
    const wv = Math.sin(m.ph * (m.dig ? 16 : 7)) * (m.eatT > 0 ? 0.5 : 2.5);
    g.strokeStyle = '#eaa79d'; g.lineWidth = 2; g.lineCap = 'round'; g.beginPath(); g.moveTo(-14, 2); g.lineTo(-19, 4); g.stroke();
    g.fillStyle = '#f3b8ae'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(8 + s * wv * 0.5, s * 8.5, 5, 3.2, s * 0.5, 0, TAU); g.fill(); }
    g.fillStyle = '#755a4b'; g.beginPath(); g.ellipse(0, 0, 15, 10, 0, 0, TAU); g.fill();
    g.fillStyle = '#8c6f5e'; g.beginPath(); g.ellipse(-2, 3.5, 9, 4.6, 0, 0, TAU); g.fill();
    g.fillStyle = '#f3b8ae'; g.beginPath(); g.ellipse(14, 1, 4.6, 3.6, 0, 0, TAU); g.fill(); g.fillStyle = '#e58f86'; circ(18, 1, 1.7);
    g.fillStyle = 'rgba(255,150,150,.55)'; circ(8.5, 3, 2.2);
    g.strokeStyle = '#2b1d16'; g.lineWidth = 1.4; g.beginPath(); g.arc(8, -2.5, 2, Math.PI * 1.1, Math.PI * 1.9); g.stroke();
    g.restore();
    if (m.eatT > 0 || m.nap > 0) { g.fillStyle = '#fff'; g.font = '800 ' + Math.round(11 * u) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'bottom'; g.fillText(m.eatT > 0 ? 'もぐもぐ' : 'ひとやすみ', px(m.gx), py(m.gy) - 12 * u); }
  }
  function drawWorm(wm) {
    if (!wm.alive) return; const x = px(wm.gx), y = py(wm.gy); g.lineCap = 'round'; g.lineJoin = 'round';
    if (wm.curl > 0.5) { g.strokeStyle = '#e59a96'; g.lineWidth = 5 * u; g.beginPath(); g.arc(x, y, 5 * u, 0.5, TAU * 0.93); g.stroke(); g.strokeStyle = '#f8d2cd'; g.lineWidth = 1.5 * u; g.beginPath(); g.arc(x, y, 5 * u, 1, TAU * 0.8); g.stroke(); g.fillStyle = 'rgba(255,255,255,.85)'; g.font = '800 ' + Math.round(9 * u) + 'px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'bottom'; g.fillText('z z', x + 7 * u, y - 4 * u); return; }
    const pts = wm.trail.map(p => [px(p[0]), py(p[1])]); pts.push([x, y]);
    for (const [col, lw] of [['#e59a96', 5.5], ['#f8d2cd', 1.6]]) { g.strokeStyle = col; g.lineWidth = lw * u; g.beginPath(); pts.forEach((p, i) => { const o = Math.sin(wm.ph + i * 1.1) * 1.3 * u * (i < pts.length - 1 ? 1 : 0); i ? g.lineTo(p[0], p[1] + o) : g.moveTo(p[0], p[1] + o); }); g.stroke(); }
    const d = Math.cos(wm.a) < 0 ? -1 : 1; g.fillStyle = '#3a2416'; circ(x + d * 0.5 * u, y - 1.2 * u, 0.9 * u);
  }
  function drawAnt(a) {
    g.save(); g.translate(px(a.gx), py(a.gy) - (a.st !== 'in' ? 3 * u : 0)); g.scale(a.dir * u * 1.25, u * 1.25); const l = Math.sin(a.ph) * 1.2;
    g.fillStyle = 'rgba(255,236,208,.9)'; circ(-3.7, 0, 3.3); circ(0, 0, 2.6); circ(3.5, -0.3, 3.1);
    g.strokeStyle = '#f1d9b8'; g.lineWidth = 0.9; g.beginPath(); for (const k of [-2, 0, 2]) { g.moveTo(k, 0); g.lineTo(k - 1 + l, 3.8); g.moveTo(k, 0); g.lineTo(k + 1 - l, -3.8); } g.moveTo(4.5, -1.5); g.lineTo(7, -4); g.stroke();
    g.fillStyle = '#5d4135'; circ(-3.7, 0, 2.5); circ(0, 0, 1.8); circ(3.5, -0.3, 2.3); g.fillStyle = '#fff'; circ(4.3, -0.9, 0.8);
    if (a.carry) { g.fillStyle = '#f4c95d'; circ(6.8, 0.6, 1.9); }
    g.restore();
  }
  function drawCic(c) {
    g.save(); g.translate(px(c.gx), py(c.gy)); g.scale(u, u); const s = Math.sin(c.ph);
    g.strokeStyle = '#a87c45'; g.lineWidth = 1.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(8, 3.5); g.lineTo(13, 5 + s); g.moveTo(11, -1); g.lineTo(15, -3); g.stroke();
    g.fillStyle = '#c99c60'; g.beginPath(); g.ellipse(0, 0, 9, 6.5, 0, 0, TAU); g.fill();
    g.strokeStyle = '#ad8148'; g.lineWidth = 1; for (const k of [-5, -2, 1]) { g.beginPath(); g.moveTo(k, -5.6); g.quadraticCurveTo(k + 1.4, 0, k, 5.6); g.stroke(); }
    g.fillStyle = '#dbb277'; circ(7.5, -1, 5.2); g.fillStyle = 'rgba(255,150,150,.5)'; circ(8.5, 1.8, 1.6);
    g.fillStyle = '#fff'; circ(9, -3, 2.3); g.fillStyle = '#2b1d16'; circ(9.6, -3, 1.1);
    g.fillStyle = 'rgba(170,225,140,.9)'; circ(15, -3, 1.3 + s * 0.5);
    g.restore();
  }
  function drawDango(d) {
    g.save(); g.translate(px(d.gx), G - 1.5 * u); g.scale(d.dir * u, u); const l = Math.sin(d.ph);
    g.strokeStyle = '#59606b'; g.lineWidth = 0.9; g.beginPath(); for (let k = -5; k <= 5; k += 2.5) { g.moveTo(k, 0); g.lineTo(k + l * (k % 5 ? 1 : -1), 2.4); } g.moveTo(7, -1.5); g.lineTo(10, -3.5); g.stroke();
    g.fillStyle = '#838c99'; g.beginPath(); g.ellipse(0, 0, 8, 5.8, 0, Math.PI, TAU); g.fill();
    g.strokeStyle = '#69717d'; for (const k of [-4.5, -2, 0.5, 3]) { g.beginPath(); g.moveTo(k, -0.2); g.lineTo(k, -5.6 * Math.sqrt(1 - k * k / 64)); g.stroke(); }
    g.fillStyle = '#fff'; circ(5.6, -2, 1.2); g.fillStyle = '#2b1d16'; circ(5.9, -2, 0.6);
    g.restore();
  }
  function things() {
    const a = [{ kind: 'mole', x: px(mole.gx), y: py(mole.gy), r: 20 * u, ref: mole }];
    for (const c of cics) a.push({ kind: 'cicada', x: px(c.gx) + 3 * u, y: py(c.gy), r: 15 * u, ref: c });
    for (const d of dangos) a.push({ kind: 'dango', x: px(d.gx), y: G - 3 * u, r: 13 * u, ref: d });
    for (const wm of worms) if (wm.alive) a.push({ kind: 'worm', x: px(wm.gx), y: py(wm.gy), r: 13 * u, ref: wm });
    for (const an of ants) a.push({ kind: 'ant', x: px(an.gx), y: py(an.gy), r: 9 * u, ref: an });
    return a;
  }
  function draw() {
    if (!bg) mkBg(); flushLay();
    g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(bg, 0, 0); g.drawImage(lay, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const t = S.t, s = S.season;
    if (s === 'winter') { g.fillStyle = '#8f6a47'; circ(px(K.AX), py(0) - ch * 0.2, Math.max(cw, ch) * 0.85); g.fillStyle = '#fff'; g.fillRect(px(K.AX) - 8 * u, G - 4 * u, 16 * u, 4 * u); }
    if (S.probe <= K.DMAX) { const y = G + S.probe / K.DMAX * (h - G); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 1.2; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); g.setLineDash([]); const tx = '深さ' + S.probe.toFixed(1) + 'm ' + temp(S.probe, s).toFixed(1) + '℃'; g.font = '800 ' + Math.round(11 * u) + 'px ' + FONT; const tw = g.measureText(tx).width + 10, ty = clamp(y - 9 * u, G + 9 * u, h - 9 * u); g.fillStyle = 'rgba(58,38,20,.8)'; g.fillRect(4, ty - 8 * u, tw, 16 * u); g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(tx, 9, ty); }
    for (const c of cics) drawCic(c); for (const wm of worms) drawWorm(wm); drawMole(mole); for (const a of ants) drawAnt(a); for (const d of dangos) drawDango(d);
    // 空のかざり
    if (S.rain) { g.strokeStyle = 'rgba(220,238,255,.85)'; g.lineWidth = 1.3; g.beginPath(); for (const p of parts) { const y = ((p.y + t * p.v * 1.6) % 1) * G, x = p.x * w; g.moveTo(x, y); g.lineTo(x - 2 * u, y + 7 * u); } g.stroke(); g.fillStyle = 'rgba(150,200,255,.55)'; for (let i = 0; i < 10; i++) { const p = parts[i], k = (p.y + t * 0.12 * p.v) % 1; g.globalAlpha = 1 - k; circ(p.x * w, G + k * (h - G) * 0.18, 1.6 * u); } g.globalAlpha = 1; }
    else if (s !== 'summer') { for (let i = 0; i < 18; i++) { const p = parts[i], y = ((p.y + t * p.v * (s === 'winter' ? 0.16 : 0.1)) % 1) * G, x = (p.x + Math.sin(t * 0.8 + p.p) * 0.02) * w; if (s === 'winter') { g.fillStyle = '#fff'; circ(x, y, 1.7 * u); } else { g.fillStyle = s === 'spring' ? '#f9b4cf' : (i % 2 ? '#e0792e' : '#d9a233'); g.beginPath(); g.ellipse(x, y, 3 * u, 1.6 * u, t + p.p, 0, TAU); g.fill(); } } }
    if (S.sel) { const o = S.sel.ref, k = S.sel.kind, x = px(o.gx) + (k === 'cicada' ? 3 * u : 0), y = k === 'dango' ? G - 3 * u : py(o.gy), r = (k === 'mole' ? 22 : k === 'ant' ? 10 : 15) * u; g.strokeStyle = '#fff'; g.lineWidth = 2; g.setLineDash([4, 3]); g.beginPath(); g.arc(x, y, r, 0, TAU); g.stroke(); g.setLineDash([]); }
    if (!running) { g.fillStyle = 'rgba(40,24,10,.35)'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '800 16px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('とまっています（▶ うごかす）', w / 2, h / 2); }
  }
  function drawGraph() {
    const r = gc.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), W = Math.max(120, Math.round(r.width)), Hh = Math.max(80, Math.round(r.height));
    if (gc.width !== Math.round(W * d) || gc.height !== Math.round(Hh * d)) { gc.width = Math.round(W * d); gc.height = Math.round(Hh * d); }
    const x = gc.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, W, Hh);
    const L = 40, Rm = 12, T = 24, B = 14, pw = W - L - Rm, ph = Hh - T - B, X = v => L + v / 32 * pw, Y = z => T + z / K.PMAX * ph;
    x.font = '700 11px ' + FONT; x.textBaseline = 'middle';
    for (const v of [0, 8, 16, 24, 32]) { x.strokeStyle = '#eadfcd'; x.lineWidth = 1; x.beginPath(); x.moveTo(X(v), T); x.lineTo(X(v), T + ph); x.stroke(); x.fillStyle = '#6f5a41'; x.textAlign = 'center'; x.fillText(v + '℃', X(v), T - 10); }
    for (const z of [0, 2, 4, 6, 8, 10]) { x.strokeStyle = '#eadfcd'; x.beginPath(); x.moveTo(L, Y(z)); x.lineTo(W - Rm, Y(z)); x.stroke(); x.fillStyle = '#6f5a41'; x.textAlign = 'right'; x.fillText(z ? z + 'm' : '地面', L - 5, Y(z)); }
    x.strokeStyle = '#b99a72'; x.setLineDash([3, 3]); x.beginPath(); x.moveTo(X(K.TM), T); x.lineTo(X(K.TM), T + ph); x.stroke(); x.setLineDash([]);
    const COL = { spring: '#e56b9a', summer: '#e2543c', autumn: '#c98a1c', winter: '#3a7cc9' };
    for (const s of ['spring', 'summer', 'autumn', 'winter']) { const on = s === S.season; x.strokeStyle = COL[s]; x.globalAlpha = on ? 1 : 0.4; x.lineWidth = on ? 3.2 : 1.6; x.beginPath(); for (let i = 0; i <= 100; i++) { const z = i / 100 * K.PMAX; i ? x.lineTo(X(temp(z, s)), Y(z)) : x.moveTo(X(temp(z, s)), Y(z)); } x.stroke(); x.globalAlpha = 1; x.fillStyle = COL[s]; x.textAlign = 'center'; x.font = (on ? '800 12px ' : '700 11px ') + FONT; x.fillText(SJ[s], clamp(X(temp(0, s)) + (s === 'spring' ? -9 : s === 'autumn' ? 9 : 0), L + 8, W - Rm - 8), T + 9); }
    const tp = temp(S.probe, S.season); x.fillStyle = COL[S.season]; x.beginPath(); x.arc(X(tp), Y(S.probe), 5, 0, TAU); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 1.5; x.stroke();
    x.font = '800 11.5px ' + FONT; x.fillStyle = '#4a3320'; const tx = S.probe.toFixed(1) + 'm：' + tp.toFixed(1) + '℃', right = X(tp) < L + pw * 0.6; x.textAlign = right ? 'left' : 'right'; x.fillText(tx, X(tp) + (right ? 9 : -9), clamp(Y(S.probe) + (S.probe < 1 ? 16 : 0), T + 10, T + ph - 6));
  }
  const wx = () => SJ[S.season] + '・' + (S.rain ? '雨' : S.season === 'winter' ? 'くもり' : 'はれ');
  function ui() {
    const t0 = temp(0, S.season), tp = temp(S.probe, S.season);
    $('smT').textContent = t0.toFixed(1) + '℃'; $('smS').textContent = wx(); $('rT0').textContent = t0.toFixed(1) + '℃';
    $('rTpL').textContent = '深さ' + S.probe.toFixed(1) + 'mの温度'; $('rTp').textContent = tp.toFixed(1) + '℃'; $('vP').textContent = '深さ' + S.probe.toFixed(1) + 'm：' + tp.toFixed(1) + '℃';
    $('rEat').textContent = S.eaten + 'ひき'; $('rPass').textContent = (S.passedN / NC * 100).toFixed(1) + '%';
    $('rDig').textContent = ((S.userDug + S.moleDug) * CM).toFixed(1) + 'm'; $('rDigS').textContent = 'あなた ' + (S.userDug * CM).toFixed(1) + 'm・モグラ ' + (S.moleDug * CM).toFixed(1) + 'm（1マス約' + (CM * 100).toFixed(1) + 'cmのめやす）';
    $('rFood').textContent = S.food + 'こ';
  }
  const msg = s => { $('smMsg').textContent = s; };
  onEat = () => msg('モグラがミミズを食べました（' + S.eaten + 'ひきめ）。しばらくは、おなかいっぱいです（設定）。');
  const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  function showCard(kind, ref) {
    const c = CARDS[kind]; if (!c) return null;
    if (!ref) ref = kind === 'mole' ? mole : kind === 'worm' ? (worms.find(o => o.alive) || worms[0]) : kind === 'ant' ? ants[0] : kind === 'cicada' ? cics[0] : dangos[0];
    S.sel = { kind, ref };
    $('smCard').innerHTML = '<h3>' + esc(c.name) + '</h3><dl>' + c.rows.map(r => '<dt>' + esc(r[0]) + '</dt><dd>' + esc(r[1]) + '</dd>').join('') + '</dl>';
    document.querySelectorAll('[data-card]').forEach(b => b.classList.toggle('on', b.dataset.card === kind));
    if (!running) draw(); return c.name;
  }
  function setSeason(s) {
    if (!PH.hasOwnProperty(s)) return; S.season = s; bg = null;
    document.querySelectorAll('[data-sea]').forEach(b => { b.classList.toggle('on', b.dataset.sea === s); b.setAttribute('aria-pressed', String(b.dataset.sea === s)); });
    msg({ spring: '春：地面があたたまってきました。ミミズは浅い所で動き、アリは外へエサをさがしに出ます。',
      summer: S.rain ? '夏の雨：土がしめりました。この絵では、ミミズが浅い所に上がってきます（設定）。' : '夏：地面は熱く、かわいています。ミミズは深くもぐって、あまり動きません。雨をふらせると、どうなるでしょう。',
      autumn: '秋：地面はすずしくなりましたが、深い所には、まだ夏のあたたかさがのこっています（右の色の帯とグラフを見てみましょう）。',
      winter: '冬：地面は冷たいのに、深い所はあたたかいままです。ミミズは深い所で丸まり、アリは巣の深い部屋に集まります。入口は土でふさがります。' }[s]);
    ui(); draw(); drawGraph();
  }
  function setRain(v) { S.rain = !!v; bg = null; const b = $('smRain'); b.textContent = S.rain ? '☔ 雨：ふっている' : '☔ 雨：なし'; b.classList.toggle('on', S.rain); b.setAttribute('aria-pressed', String(S.rain));
    msg(S.rain ? (S.season === 'winter' ? '冬の雨：土はしめりますが、ミミズもアリも深い所にいるままです（設定）。' : '雨：土がしめりました。この絵では、ミミズが浅い所に上がり、アリは外に出ません。ダンゴムシは少し速く歩きます（どれも設定です）。') : '雨がやみました。'); ui(); draw(); }
  function setProbe(v) { S.probe = clamp(Math.round(+v * 10) / 10, 0, K.PMAX); $('sP').value = S.probe; ui(); if (!running) draw(); drawGraph(); }
  function reset(seed) { init(seed || ((Date.now() & 0xffffff) || 1)); lay = null; $('smCard').innerHTML = '<p>生き物をタップするか、上の名前のボタンをおすと、ここに図かんカードが出ます。</p>'; document.querySelectorAll('[data-card]').forEach(b => b.classList.remove('on')); ui(); draw(); }
  function frame(ts) {
    raf = 0; if (!running || !visible) return;
    const dt = Math.min(1 / 30, Math.max(0.001, (ts - last) / 1000)); last = ts;
    step(dt); draw(); uiAcc += dt; if (uiAcc > 0.25) { uiAcc = 0; ui(); }
    raf = requestAnimationFrame(frame);
  }
  function start() { if (!raf && running && visible) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  function setRun(v) { running = v; const b = $('smPause'); b.textContent = v ? '⏸ とめる' : '▶ うごかす'; b.setAttribute('aria-pressed', String(!v)); if (v) start(); else draw(); }
  $('smPause').addEventListener('click', () => setRun(!running));
  document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) start(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(es => { visible = es[0].isIntersecting && !document.hidden; if (visible) start(); }).observe(cv);

  // ---------- そうさ ----------
  document.querySelectorAll('[data-sea]').forEach(b => b.addEventListener('click', () => setSeason(b.dataset.sea)));
  $('smRain').addEventListener('click', () => setRain(!S.rain));
  document.querySelectorAll('[data-card]').forEach(b => b.addEventListener('click', () => showCard(b.dataset.card)));
  $('sP').max = K.PMAX; $('sP').addEventListener('input', e => setProbe(e.target.value));
  $('smReset').addEventListener('click', () => { reset(); msg('トンネルを消して、はじめからにしました。'); });
  const pos = e => { const r = cv.getBoundingClientRect(); return [clamp(e.clientX - r.left, 0, r.width) * w / r.width, clamp(e.clientY - r.top, 0, r.height) * h / r.height]; };
  const toG = (x, y) => [x / cw - 0.5, (y - G) / ch - 0.5];
  function tapAt(x, y) {
    let best = null, bd = 1e9; for (const o of things()) { const d = Math.hypot(o.x - x, o.y - y) - o.r; if (d < bd) { bd = d; best = o; } }
    if (best && bd < 8 * u) { showCard(best.kind, best.ref); msg(KJ[best.kind] + 'の図かんカードを、絵の下に出しました。'); return best.kind; }
    if (y > G) { const [gx, gy] = toG(x, y); if (digLine(gx, gy, gx, gy)) msg('土に小さなあなをあけました。なぞると、長いトンネルになります。'); if (!running) draw(); }
    return null;
  }
  let down = false, moved = false, sx0 = 0, sy0 = 0, lx = 0, ly = 0, dugMsg = false;
  cv.addEventListener('pointerdown', e => { down = true; moved = false; [sx0, sy0] = pos(e); lx = sx0; ly = sy0; try { cv.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  cv.addEventListener('pointermove', e => {
    if (!down) return; const [x, y] = pos(e); if (!moved && Math.hypot(x - sx0, y - sy0) < 8) return; moved = true;
    if (y > G && ly > G) { const a = toG(lx, ly), b = toG(x, y); if (digLine(a[0], a[1], b[0], b[1]) && !dugMsg) { dugMsg = true; msg('トンネルをほりました。アリの巣につなげると、アリが歩きに来ます。モグラも近道に使います。'); } if (!running) draw(); }
    lx = x; ly = y;
  });
  const up = e => { if (!down) return; down = false; if (!moved && e && e.type === 'pointerup') tapAt(sx0, sy0); ui(); };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', () => { down = false; });
  cv.addEventListener('contextmenu', e => e.preventDefault());
  const ORDER = ['mole', 'worm', 'ant', 'cicada', 'dango'];
  cv.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showCard(ORDER[(ORDER.indexOf(S.sel ? S.sel.kind : 'dango') + 1) % ORDER.length]); } });

  // ---------- シェア ----------
  const shareText = () => '土の中をのぞいたよ：' + wx() + '、地面' + temp(0, S.season).toFixed(1) + '℃・深さ' + S.probe.toFixed(1) + 'mは' + temp(S.probe, S.season).toFixed(1) + '℃（モデル）。モグラが食べたミミズ' + S.eaten + 'ひき、ほったトンネル' + ((S.userDug + S.moleDug) * CM).toFixed(1) + 'm｜地中のくらしシミュレーター';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const l = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(l) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); draw(); drawGraph(); }, 120); });
  init((Date.now() & 0xffffff) || 1); size(); $('sP').value = S.probe; ui(); draw(); drawGraph();
  if (RM) { setRun(false); msg('動きをへらす設定になっているので、とめた状態ではじめています。「▶ うごかす」で動きます。'); } else start();

  // ---------- テスト用 ----------
  window.__t = {
    K, CARDS,
    season(s) { setSeason(s); return this.s; },
    rain(v) { setRain(v); return this.s; },
    probe(m) { setProbe(m); return +temp(S.probe, S.season).toFixed(2); },
    temp(z, s) { return +temp(+z, s || S.season).toFixed(2); },
    dig(x0, d0, x1, d1) { const k = digLine(x0 * GC - 0.5, d0 / CM - 0.5, x1 * GC - 0.5, d1 / CM - 0.5); ui(); draw(); return k; },
    run(steps, dt) { for (let i = 0; i < (steps || 1); i++) step(dt || 1 / 60); ui(); draw(); return this.s; },
    tap(x, d) { return tapAt(x * w, d < 0 ? G - 3 * u : G + d / K.DMAX * (h - G)); },
    card(kind) { return showCard(kind); },
    reset(seed) { reset(seed); return this.s; },
    pause(v) { setRun(!v); return running; },
    get s() {
      const dep = a => a.length ? +(a.reduce((p, o) => p + (o.gy + 0.5) * CM, 0) / a.length).toFixed(3) : null; let nd = 0, ok = true; for (let c = 0; c < NC; c++) if (dug[c]) nd++;
      for (const o of [mole, ...worms.filter(o => o.alive), ...ants]) if (!isFinite(o.gx) || !isFinite(o.gy) || o.gx < -1 || o.gx > GC || o.gy < -1 || o.gy > GR) ok = false;
      return { season: S.season, rain: S.rain, probe: S.probe, t0: +temp(0, S.season).toFixed(2), tProbe: +temp(S.probe, S.season).toFixed(2), eaten: S.eaten, passed: S.passedN, userDug: S.userDug, moleDug: S.moleDug, food: S.food, dugCells: nd,
        wormDepth: dep(worms.filter(o => o.alive)), antDepth: dep(ants.filter(o => o.st === 'in')), antsOut: ants.filter(o => o.st !== 'in').length, moleDepth: +((mole.gy + 0.5) * CM).toFixed(3), moleX: +((mole.gx + 0.5) / GC).toFixed(3), wormsAlive: worms.filter(o => o.alive).length, curled: worms.filter(o => o.alive && o.curl > 0.5).length,
        sel: S.sel ? S.sel.kind : null, card: ($('smCard').querySelector('h3') || {}).textContent || null, inBounds: ok, w, h, u: +u.toFixed(3), running, reducedMotion: RM, time: +S.t.toFixed(2), hud: $('smT').textContent + ' ' + $('smS').textContent, msg: $('smMsg').textContent, share: shareText() };
    },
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
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), s
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__CARDS__", json.dumps(CARDS, ensure_ascii=False))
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
    <p class="sm-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p class="sm-note" style="font-weight:400">{esc(NOTE)}</p>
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
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
