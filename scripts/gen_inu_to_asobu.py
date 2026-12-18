# -*- coding: utf-8 -*-
"""犬とあそぼうシミュレーター（2026-12-18・リクエスト「いぬ」）
   sims/inu-to-asobu/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_inu_to_asobu.py
   公園で犬とボールあそび（指でなげる＝強さ・角度 → 犬が走ってとってくる）。おすわり・まて・おいでは、できたしゅんかんにほめると早くおぼえる。
   しっぽ・耳・体の向きで気持ちが分かる Canvas アニメ。犬の見た目（大きさ・耳・しっぽ・毛の色・もよう）は組み合わせられる。
   「犬の見え方」ボタンで、公園の色を2色型に近い色に変える。鼻・耳・目・走る速さを、人とくらべる図（数字は SRC＝REFS の出どころで確かめたものだけ）。
   犬の速さ・おぼえる早さ・点数・ボールのはね方などは、すべてこのページで決めた設定（めやす）＝定数 K。
   sims/inu-nadenade（部屋で犬をなでるだけ）とは別のページ。こちらは外あそび・しつけのタイミング・体のしくみの解説。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "inu-to-asobu"
NAME = "犬とあそぼうシミュレーター"
CAT = "あそぶ・実験"
REQ = "いぬ"   # 読者のリクエスト（原文のまま）
TITLE = "犬とあそぼうシミュレーター｜ボールなげ・おすわり・まて・おいで、犬の見え方と鼻・耳のすごさ｜シミュラボ"
DESC = ("公園で、自分で組み合わせた犬とボールあそびができる無料のシミュレーター。指でボールをなげると、犬が走ってとってきて、しっぽをふります。"
        "「おすわり・まて・おいで」は、できたしゅんかんにほめると早くおぼえます。しっぽ・耳・体の向きで、犬のきもちも読めます。"
        "「犬の見え方」ボタンで公園の色が変わり、鼻・耳・目・走る速さを人とくらべた図を、出典つきでやさしく解説します。")
OG_T = "犬とあそぼう\nシミュレーター"
OG_D = "ボールをなげると、犬が走ってとってくる。おすわり・まて・おいでは、ほめるタイミングがだいじ。犬の見え方ものぞいてみよう。"
H1 = "犬とあそぼう<br>シミュレーター"
LEAD = ("ボールをなげると、犬が走ってとってきます。「おすわり・まて・おいで」は、できたしゅんかんにほめると、早くおぼえます。"
        "しっぽ・耳・体の向きで、犬のきもちも読んでみましょう。鼻・耳・目のすごさは、人とくらべた図でたしかめられます。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。犬といちばんやってみたいこととして、「公園でいっしょにあそぶ」を主役にしています。"
        "鼻・耳・目・走る速さの数字と、ほめるタイミングの研究、しぐさの意味、犬に会ったときのやくそくは、大学・研究機関・公的機関の資料で確かめた内容です。"
        "犬の走る速さ・おぼえる早さ（％）・ボールのはね方などは、絵を動かすために決めた設定（めやす）で、本物の犬を測った数字ではありません（くわしくは下の解説と参考資料）。")

# ---------- 定数（すべて、このページで決めた設定。出どころのある数字は SRC のほう） ----------
K = dict(
    SEED=20261218,   # 設定：乱数のたね（言うことを聞くかどうか・より道の場所）
    # 公園・ボール
    G=9.8,           # 重力の大きさのめやす（m/s²。理科でよく使う値）
    H0=1.0,          # 設定：ボールをはなす高さ（m）
    HX=0.45,         # 設定：手の位置（人の足もとから前へ m）
    VMIN=3.0, VMAX=15.0, V0=9.5,   # 設定：なげる速さの下限・上限・はじめの値（m/s）
    AMIN=5, AMAX=80, A0=38,        # 設定：なげる角度の下限・上限・はじめの値（度）
    E=0.46,          # 設定：ボールがはねるときの、たての速さの残り方
    FB=0.72,         # 設定：はねるたびに、横の速さが残る割合
    VSTOP=0.9,       # 設定：はねる速さがこれより小さくなったら、ころがる（m/s）
    ROLL=2.6,        # 設定：ころがるボールがおそくなる割合（m/s²）
    FENCE=33.0, XMIN=-1.3,   # 設定：公園のさく（m）・左のはし
    BR=0.11,         # 設定：絵のボールの半径（m。見やすいように大きめ）
    PREV=0.55,       # 設定：ねらうときに見せる点線の長さ（秒ぶん）
    # 犬の動き
    HOME=1.7,        # 設定：犬がもどってくる場所（m）
    BODY=0.85,       # 設定：中くらいの犬の体の長さのもと（m）
    DV=7.4,          # 設定：ボールを追う速さ（m/s）
    DVR=5.2,         # 設定：ボールをくわえてもどる速さ（m/s）
    COMEV=0.85,      # 設定：「おいで」で来る速さ（追う速さの何倍か）
    DACC=9.0,        # 設定：走りだすときの加速（m/s²）
    WV=1.35,         # 設定：ぶらぶら歩く速さ（m/s）
    REACT=0.28,      # 設定：ボールに気づいて走りだすまでの時間（秒）
    MOUTH=0.62, PICK=0.32, CATCHH=0.8,   # 設定：口の位置（体の長さの何倍か）・くわえられる距離（m）・空中でとれる高さ（m）
    IDLE=8.0, NSNIFF=2,   # 設定：何もしないと、より道に行くまでの秒数・においをかぐ回数
    # しつけ（おぼえる早さ）
    L0=0.1,          # 設定：はじめのおぼえた度（0〜1）
    P0=0.42,         # 設定：おぼえた度が0のとき、言うことを聞く確率
    GAIN=0.16,       # 設定：ぴったりのタイミングでほめたときに上がる、おぼえた度
    T1=0.6, T2=3.0,  # 設定：T1秒以内＝ぴったり／T2秒をすぎると、ほめてもおぼえた度は上がらない
    QMIN=0.25,       # 設定：T2秒ぎりぎりでほめたときの上がり方（ぴったりの何倍か）
    LDONE=0.9,       # 設定：これ以上で「おぼえた！」
    TSIT=0.45, SITHOLD=6.0,   # 設定：すわり終わるまでの秒数・すわっている秒数
    HS0=2.5, HS1=4.5,         # 設定：「まて」でがまんする秒数＝HS0＋HS1×おぼえた度
    BR0=0.3, BR1=0.4,         # 設定：がまんできないとき、動いてしまうタイミング（がまんする秒数の BR0〜BR0+BR1 倍）
    NEAR=2.0,        # 設定：「おいで」は、これより遠くにいるときに使う（m）
    # 犬の見え方
    DR=0.36, DG=0.64,   # 設定：赤と緑をまぜて1つの色にするときの割合（青はそのまま）
    # 画面
    VIEWDIV=6.4, PPMMIN=50, PPMMAX=72,   # 設定：画面の横はばに入る長さ（m）と、1mあたりの点の数の下限・上限
)
# 出どころのある数字（REFS を見て確かめたもの）
SRC = dict(
    OR_HUMAN=396, OR_DOG=800, OR_ELEPHANT=1948, OR_SPECIES=13, Y_OR=2014,   # においの受容体の遺伝子の数（Niimura ほか 2014。犬は「約800」）
    HEAR_H_LO=64, HEAR_H_HI=23000, HEAR_D_LO=67, HEAR_D_HI=45000,           # 聞こえる音の高さ Hz（ルイジアナ州立大学の表）
    CONE_DOG=2, CONE_HUMAN=3, CONE_S=429, CONE_L=555, N_DOGS_COLOR=3, Y_COLOR=1989,   # 色を感じる細胞（Neitz ほか 1989／Purves ほか 2001）
    GREY_MS=19, WR100=9.58, WR_WIND=0.9, WR_YEAR=2009,                     # グレーハウンドのレース中の最高（約19 m/s）・人の100m世界記録
    LEARN_IMM=60.00, LEARN_DELAY=25.00, DELAY_S=1, CLUB_PRAISE=0.62, CLUB_FOOD=0.98, Y_LEARN=2015,   # Browne 2015
)
GREY_KMH = round(SRC["GREY_MS"] * 3.6, 1)                 # 68.4
HUMAN_MS = round(100 / SRC["WR100"], 2)                   # 10.44
HUMAN_KMH = round(100 / SRC["WR100"] * 3.6, 1)            # 37.6
HZ_MIN, HZ_MAX = 16, 64000                                # 設定：音の高さの図とスライダーのはし


def n(v): return f"{v:,}"


def hzpos(hz): return round(math.log(hz / HZ_MIN) / math.log(HZ_MAX / HZ_MIN) * 100, 2)


def bar(label, val, pct, cls=""):
    return (f'<div class="sm-bar"><span class="l">{label}</span><span class="t"><i class="{cls}" style="width:{pct:.1f}%"></i></span>'
            f'<span class="v">{val}</span></div>')


def rng_bar(label, lo, hi, cls=""):
    a, b = hzpos(lo), hzpos(hi)
    return (f'<div class="sm-bar"><span class="l">{label}</span><span class="t"><i class="{cls}" style="margin-left:{a}%;width:{b - a:.2f}%"></i></span>'
            f'<span class="v">{n(lo)}〜{n(hi)} Hz</span></div>')


def body_cards():
    S = SRC
    return f"""
    <div class="sm-cards">
      <div class="sm-card">
        <h3>👃 鼻：においの「受け皿」の種類</h3>
        {bar("人", n(S['OR_HUMAN']) + "種類", S['OR_HUMAN'] / S['OR_ELEPHANT'] * 100)}
        {bar("犬", "約" + n(S['OR_DOG']) + "種類", S['OR_DOG'] / S['OR_ELEPHANT'] * 100, "d")}
        {bar("アフリカゾウ", n(S['OR_ELEPHANT']) + "種類", 100, "e")}
        <p>においを受けとる「受容体（じゅようたい）」の遺伝子の数です。犬は人の約2倍。その上がいて、アフリカゾウは犬の2倍より多い数でした。</p>
      </div>
      <div class="sm-card">
        <h3>👂 耳：聞こえる音の高さ</h3>
        {rng_bar("人", S['HEAR_H_LO'], S['HEAR_H_HI'])}
        {rng_bar("犬", S['HEAR_D_LO'], S['HEAR_D_HI'], "d")}
        <p>右へいくほど高い音です（めもりは、2倍ごとに同じはば）。低い音のはしは、人と犬でほとんど同じ。高い音は、犬のほうがずっと上まで聞こえます。</p>
        <div class="sm-sl"><label for="sHz"><span>🎚 音の高さを動かす</span><b id="vHz"></b></label><input type="range" id="sHz" min="0" max="1000" step="1" value="560"></div>
        <p class="sm-hear"><span id="hH"></span><span id="hD"></span></p>
      </div>
      <div class="sm-card">
        <h3>👀 目：色を感じる細胞の種類</h3>
        {bar("人", f"{S['CONE_HUMAN']}種類", 100)}
        {bar("犬", f"{S['CONE_DOG']}種類", S['CONE_DOG'] / S['CONE_HUMAN'] * 100, "d")}
        <p>犬は「2色型」です。赤と緑の見分けは、むずかしいと考えられています。下のボタンで、公園の色を犬の見え方に近い色に変えられます。</p>
        <button type="button" class="btn btn-ghost sm-dvb" id="smDog2" aria-pressed="false">🐶 犬の見え方にする</button>
      </div>
      <div class="sm-card">
        <h3>🏃 足：走る速さ</h3>
        {bar("人", f"時速 約{HUMAN_KMH}km", HUMAN_KMH / GREY_KMH * 100)}
        {bar("犬", f"時速 約{GREY_KMH}km", 100, "d")}
        <p>人は、100mの世界記録（{S['WR100']}秒）の平均の速さ。犬は、足の速い犬種グレーハウンドの、レース中の最高の速さ（約{S['GREY_MS']}m/秒）です。はかり方がちがうので、めやすとして見てください。</p>
      </div>
    </div>"""


def const_table():
    S = SRC
    rows = [
        ("におい受容体の遺伝子の数", f"人 {n(S['OR_HUMAN'])}／犬 約{n(S['OR_DOG'])}／アフリカゾウ {n(S['OR_ELEPHANT'])}", f"Niimura ほか（{S['Y_OR']}）"),
        ("聞こえる音の高さ", f"人 {n(S['HEAR_H_LO'])}〜{n(S['HEAR_H_HI'])} Hz／犬 {n(S['HEAR_D_LO'])}〜{n(S['HEAR_D_HI'])} Hz", "ルイジアナ州立大学 獣医学部の表"),
        ("色を感じる細胞（錐体）", f"犬 {S['CONE_DOG']}種類（感じやすい光は約{S['CONE_S']}nmと約{S['CONE_L']}nm）／人 {S['CONE_HUMAN']}種類", f"Neitz ほか（{S['Y_COLOR']}）／Purves ほか（2001）"),
        ("グレーハウンドの速さ", f"レース中の最高 約{S['GREY_MS']} m/秒（かけ算で時速 約{GREY_KMH}km）", "Hudson ほか（英国王立獣医大学）の学会発表"),
        ("人の100mの世界記録", f"{S['WR100']}秒（{S['WR_YEAR']}年）。わり算で平均 {HUMAN_MS} m/秒＝時速 約{HUMAN_KMH}km", "ワールドアスレティックス"),
        ("ごほうびのタイミング", f"すぐ＝{S['LEARN_IMM']:.2f}%の犬がおぼえた／{S['DELAY_S']}秒おくれ＝{S['LEARN_DELAY']:.2f}%", f"Browne（{S['Y_LEARN']}）"),
        ("重力の大きさ", f"{K['G']} m/s²", "理科でよく使う値（めやす）"),
        ("なげる速さ・角度", f"{K['VMIN']:g}〜{K['VMAX']:g} m/秒・{K['AMIN']}〜{K['AMAX']}度（手の高さ {K['H0']:g}m）", "設定（めやす）"),
        ("ボールのはね方", f"はねるたびに、たての速さ{K['E']}倍・横の速さ{K['FB']}倍。ころがると1秒に{K['ROLL']}m/秒ずつおそくなる", "設定（めやす）"),
        ("犬の速さ", f"追う {K['DV']} m/秒／もどる {K['DVR']} m/秒／歩く {K['WV']} m/秒", "設定（めやす）"),
        ("言うことを聞く確率", f"{K['P0']}＋{1 - K['P0']:.2f}×おぼえた度（はじめのおぼえた度は{int(K['L0'] * 100)}%）", "設定（めやす）"),
        ("ほめたときの上がり方", f"{K['T1']}秒以内＝＋{int(K['GAIN'] * 100)}%／そのあと{K['T2']:g}秒までに、だんだん{K['QMIN']}倍までへる／{K['T2']:g}秒をすぎると0", "設定（めやす）"),
        ("「まて」でがまんする時間", f"{K['HS0']}秒＋{K['HS1']}秒×おぼえた度", "設定（めやす）"),
        ("犬の見え方の色", f"赤×{K['DR']}＋緑×{K['DG']}を、赤と緑の両方に入れる。青はそのまま", "設定（めやす）"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>数字</th><th>出どころ</th></tr></thead><tbody>{body}</tbody></table></div>'


FAQ = [
    ("どうやってあそびますか？",
     "公園の絵の上で、右ななめ上へ指（マウス）をすべらせて、はなすと、ボールをなげられます。長くすべらせるほど、強くなげます。"
     "下のスライダーで強さと角度を決めて、「なげる」ボタンをおしてもなげられます。犬がもどってきたら、「おすわり・まて・おいで」のボタンで声をかけ、できたらすぐ「えらい！」でほめましょう。"),
    ("ほめるタイミングで、おぼえる早さは本当に変わるのですか？",
     f"犬の研究では、変わると報告されています。ニュージーランドのワイカト大学の博士論文（{SRC['Y_LEARN']}年）では、ごほうびの食べ物をすぐにもらった犬は{SRC['LEARN_IMM']:.2f}%が課題をおぼえ、"
     f"{SRC['DELAY_S']}秒おくらせた犬は{SRC['LEARN_DELAY']:.2f}%でした。このページの「{K['T1']}秒以内ならぴったり」などの数字は、その考え方をもとに、このページで決めた設定（めやす）です。"),
    ("犬は、色が見えないのですか？",
     f"色は見えています。ただし、色を感じる細胞が{SRC['CONE_DOG']}種類の「2色型」です（人の多くは{SRC['CONE_HUMAN']}種類）。{SRC['Y_COLOR']}年の実験で、{SRC['N_DOGS_COLOR']}頭の犬の見分け方を調べて、そう結論されました。"
     "赤と緑の見分けは、むずかしいと考えられています。このページの「犬の見え方」は、赤と緑を1つの色にまとめる、かんたんな計算で作っためやすです。"),
    ("犬の鼻は、人の何倍すごいのですか？",
     f"「何倍」という数字は、はかり方によって大きく変わるので、このページでは出していません。かわりに、においを受けとる受容体の遺伝子の数をくらべています。"
     f"東京大学などの研究（{SRC['Y_OR']}年）では、人は{n(SRC['OR_HUMAN'])}、犬は約{n(SRC['OR_DOG'])}、アフリカゾウは{n(SRC['OR_ELEPHANT'])}でした。遺伝子の数が多いことと、鼻のよさが同じとはかぎりません。"),
    ("しっぽをふっていたら、さわってもいいですか？",
     "しっぽだけでは決められません。こわいときや、きんちょうしているときにも、しっぽをゆっくりふることがあります。耳・体のかたさ・口もと・目もあわせて見ます。"
     "よその犬にさわりたいときは、かならず先に飼い主さんに「さわってもいいですか」と聞きましょう。"),
    ("このページの犬と、「犬なでシミュレーター」の犬はちがうのですか？",
     "ちがうページです。このページは、公園でのボールあそびと、声かけ・ほめるタイミング、犬の体のしくみが中心です。"
     "部屋でゆっくりなでたいときは、「犬なでシミュレーター」をどうぞ（下の関連するシミュレーターから行けます）。"),
    ("このシミュレーターは、どこまで正確ですか？",
     "鼻・耳・目・走る速さの数字、ほめるタイミングの研究、しぐさの意味、犬に会ったときのやくそくは、参考資料で確かめた内容です。"
     "いっぽう、犬の速さ・おぼえた度（％）・言うことを聞く確率・ボールのはね方は、絵を動かすための設定（めやす）です。本物の犬は、1頭ずつ性格も、おぼえる早さもちがいます。"),
]
REL = [("inu-nadenade", "🐶", "犬なでシミュレーター（ただ、犬をなでるだけ）"), ("pet-age", "🎂", "犬・猫の年齢を人間に換算"),
       ("pet-aisho-type", "🧩", "あなたに合うペット診断"), ("pet-jikan", "⏳", "ペットと過ごせる残り時間"),
       ("shikikaku-test", "🎨", "色覚テスト（あなたの目は何色型？）"), ("mimi-nenrei", "👂", "耳年齢テスト（どこまで高い音が聞こえる？）"),
       ("houbutsu-undou", "🏀", "放物運動のシミュレーター（なげた物の道すじ）"), ("sakana-mure", "🐟", "魚の群れシミュレーター")]

QUIZ = [
    ("問1　「おすわり」ができた犬を、いちばん早くおぼえさせるには、いつほめる？",
     "<b>できたしゅんかんに、すぐ</b>。おくれるほど、犬は「何をほめられたのか」が分かりにくくなります。"),
    ("問2　緑のしばふの上で、犬が見つけにくいのは、赤いボールと青いボール、どっち？",
     "<b>赤いボール</b>。犬は2色型で、赤と緑の見分けがむずかしいと考えられています。「犬の見え方」ボタンでためせます。"),
    (f"問3　{n(30000)}Hzの高い音。人と犬、聞こえるのはどっち？",
     f"<b>犬</b>。表の数字では、人は{n(SRC['HEAR_H_HI'])}Hzまで、犬は{n(SRC['HEAR_D_HI'])}Hzまでです。"),
    ("問4　前足をのばして胸を低くし、おしりを上げるポーズ。どんな気持ちのとき？",
     "<b>「あそぼう！」とさそうとき</b>によく見られます（プレイバウ）。相手を落ち着かせる合図として出ることもあります。"),
    ("問5　さんぽ中の犬にさわりたい。さいしょにすることは？",
     "<b>飼い主さんに「さわってもいいですか」と聞く</b>。いいと言われても、犬のほうから近づいて、においをかぐのを待ちます。"),
]

ARTICLE = f"""
<h2>答え：犬とのあそびは「すぐほめる」と「きもちを読む」がコツ</h2>
<p><b>犬は、できたしゅんかんにほめられると、早くおぼえます。</b>そして、しっぽ・耳・体の向きを見ると、いまのきもちが分かります。このページでは、公園でボールをなげながら、この2つをためせます。</p>
<p>犬の体は、人とちがう所がたくさんあります。<b>高い音は人の約2倍の高さまで聞こえ</b>（{n(SRC['HEAR_D_HI'])}Hzと{n(SRC['HEAR_H_HI'])}Hz）、<b>においの受容体の遺伝子は人の約2倍</b>（約{n(SRC['OR_DOG'])}と{n(SRC['OR_HUMAN'])}）、<b>色を感じる細胞は2種類</b>（人の多くは3種類）です。</p>

<h2>あそび方</h2>
<ol>
<li><b>ボールをなげる</b>：公園の絵の上で、右ななめ上へ指をすべらせて、はなします。長くすべらせるほど強く、上へ向けるほど高く上がります。スライダーと「なげる」ボタンでもなげられます。</li>
<li><b>犬がとってくる</b>：犬が走って追いかけ、くわえてもどってきます。地面に落ちる前に口でとると「ナイスキャッチ」です。</li>
<li><b>声をかける</b>：「おすわり・まて・おいで」のボタンをおします。はじめは、できたり、できなかったりします。</li>
<li><b>すぐほめる</b>：できたら、すぐ「えらい！」をおします。犬の上に出る「ほめどき」の線が長いうちにおすほど、おぼえた度が大きく上がります。</li>
<li><b>犬をつくる</b>：大きさ・耳・しっぽ・毛の色・もようを組み合わせて、自分だけの犬にできます。</li>
</ol>
<p>しばらく何もしないと、犬はより道をして、地面のにおいをかぎに行きます。そんなときは「おいで」でよんでみましょう。</p>

<h2>ほめるタイミングは、なぜだいじ？</h2>
<p>犬は、「いまやったこと」と「いいこと（ごほうび・ほめ言葉）」が、すぐ近くで起きたときに、その2つをむすびつけます。時間があくと、何をほめられたのかが分かりにくくなります。</p>
<p>ニュージーランドのワイカト大学の博士論文（{SRC['Y_LEARN']}年）では、ごほうびの食べ物を<b>すぐ</b>もらった犬は<b>{SRC['LEARN_IMM']:.2f}%</b>が課題をおぼえました。<b>{SRC['DELAY_S']}秒おくらせた</b>犬では、<b>{SRC['LEARN_DELAY']:.2f}%</b>でした。たった1秒で、これだけの差が出ました。</p>
<p>同じ論文では、しつけ教室の飼い主さんも調べています。ほめ言葉は平均{SRC['CLUB_PRAISE']}秒、食べ物は平均{SRC['CLUB_FOOD']}秒おくれていました。人は、自分で思うより、おそくなりがちです。</p>
<p>このページでは、「{K['T1']}秒以内にほめるとぴったり」「{K['T2']:g}秒をすぎると、おぼえた度は上がらない」としています。この数字は、このページで決めた<b>設定（めやす）</b>です。研究は食べ物のごほうびを調べたもので、このページの「えらい！」は、ほめ言葉を表しています。</p>

<h2>犬のすごい体：人とくらべる</h2>
<h3>鼻：においの受容体の遺伝子は、人の約2倍</h3>
<p>鼻のおくには、においのもとをつかまえる「受容体（じゅようたい）」があります。受容体の種類は、遺伝子の数で決まります。東京大学などのグループが{SRC['OR_SPECIES']}種類の動物を調べた研究（{SRC['Y_OR']}年）では、人は{n(SRC['OR_HUMAN'])}、犬は約{n(SRC['OR_DOG'])}、アフリカゾウは{n(SRC['OR_ELEPHANT'])}でした。</p>
<p>「犬の鼻は人の○倍」という言い方をよく見かけますが、はかり方や、においの種類で大きく変わります。このページでは、確かめられた遺伝子の数だけをのせています。</p>
<h3>耳：高い音は、{n(SRC['HEAR_D_HI'])}Hzまで</h3>
<p>音の高さは「Hz（ヘルツ）」で表します。数字が大きいほど、高い音です。ルイジアナ州立大学 獣医学部の表では、人は{n(SRC['HEAR_H_LO'])}〜{n(SRC['HEAR_H_HI'])}Hz、犬は{n(SRC['HEAR_D_LO'])}〜{n(SRC['HEAR_D_HI'])}Hzです。人には聞こえない高い音も、犬には聞こえています。</p>
<p>この表は、動物ごとに別の実験の結果をまとめたものです。「実験のやり方がちがうので、動物どうしをくらべすぎないように」と書かれています。聞こえ方は、年れいや1頭ずつでもちがいます。</p>
<h3>目：色を感じる細胞は2種類</h3>
<p>目のおくには、色を感じる細胞（錐体：すいたい）があります。{SRC['Y_COLOR']}年の実験では、{SRC['N_DOGS_COLOR']}頭の犬に色を見分けてもらい、犬の目には2種類の細胞があること（2色型）が分かりました。いちばん感じやすい光は、約{SRC['CONE_S']}nm（青むらさきのあたり）と、約{SRC['CONE_L']}nm（黄緑のあたり）です。人の多くは3種類（3色型）です。</p>
<p>人でも、3種類のうち1つがない場合は、赤と緑の見分けがむずかしくなります。犬も同じように、赤と緑は見分けにくく、青と黄色は見分けやすいと考えられています。</p>
<h3>足：グレーハウンドは、レース中に約{SRC['GREY_MS']}m/秒</h3>
<p>イギリスの王立獣医大学の研究者は、学会の発表で、レース用の犬グレーハウンドは「レース中に最高で約{SRC['GREY_MS']}m/秒」と書いています。時速になおすと約{GREY_KMH}kmです（{SRC['GREY_MS']}×3.6）。</p>
<p>人の100mの世界記録は{SRC['WR100']}秒（{SRC['WR_YEAR']}年）。100÷{SRC['WR100']}で、平均は1秒に{HUMAN_MS}m、時速にすると約{HUMAN_KMH}kmです。人は「100mの平均」、犬は「レース中の最高」なので、同じはかり方ではありません。また、犬の速さは犬種や大きさで大きくちがいます。</p>

<h2>「犬の見え方」ボタンで、何が変わる？</h2>
<p>ボタンをおすと、公園の色が、犬の見え方に近い色に変わります。<b>緑のしばふと赤いボール・赤い花が、にた色</b>になります。青いボールは、そのままよく目立ちます。ボールの色を「赤・青・黄」と変えて、くらべてみましょう。</p>
<p>この色は、「赤と緑を1つの色にまとめ、青はそのままにする」という、このページのかんたんな計算で作っためやすです。本物の犬にどう見えているかを、正しく写したものではありません。犬は、色だけでなく、動きやにおいも使って、ボールをさがします。</p>

<h2>しぐさで読む、犬のきもち</h2>
<p>アメリカのパデュー大学 獣医学部の資料をもとに、3つのようすをまとめました。上の「しぐさを見る」ボタンで、絵の犬がそのポーズをします。</p>
<ul>
<li><b>リラックス</b>：体の力がぬけて、やわらかい。しっぽは自然な高さで、ゆれることもある。耳は自然な位置。口もとはゆるみ、少しあいていることもある。</li>
<li><b>あそぼう（プレイバウ）</b>：前足をのばして胸を低くし、おしりを上げる。あそびにさそうときによく見られる。相手を落ち着かせる合図として出ることもある。</li>
<li><b>こわい・きんちょう</b>：体がかたい。しっぽを足の間に入れる、または高く上げる。耳を後ろにたおす。口をとじる。白目が見える。目を合わせない。</li>
</ul>
<p>しっぽをふっているから安心、とはかぎりません。こわいときにも、ゆっくりふることがあります。1つのしぐさで決めずに、体全体を見ましょう。なでたときの反応は、<a href="../inu-nadenade/">犬なでシミュレーター</a>でためせます。</p>

<h2>犬に会ったときのやくそく</h2>
<p>アメリカの疾病対策センター（CDC）が、かまれないためにすすめていることです。</p>
<ul>
<li><b>まず、飼い主さんに聞く</b>：なかよしそうに見えても、「さわってもいいですか」と聞いてからにします。</li>
<li><b>急にさわらない</b>：犬のほうから近づいて、こちらを見て、においをかぐのを待ちます。</li>
<li><b>食べているとき・ねているとき・子犬の世話をしているときは、そっとしておく</b>。</li>
<li><b>こわがっている・おこっている・ぐあいが悪そうな犬は、さわらない</b>。かくれている犬も、さわりません。</li>
<li><b>知らない犬が近づいてきたら</b>：動かず、落ち着いて、目をじっと見ないようにします。</li>
</ul>
<p>このページでも、においをかいでいる犬を急にタップすると、びっくりして耳をたおします。ためしてみてください。</p>

<h2>使った数字</h2>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="sm-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること（めやす）</h2>
<ul>
<li>公園を横から見た「平らな面」にしています。ボールも犬も、右と左にしか動きません。</li>
<li>ボールには、空気のていこうを入れていません。はね方・ころがり方は、設定です。絵のボールは、見やすいように大きめにかいています。</li>
<li>犬の速さは、どの大きさの犬でも同じ設定です。本物は、犬種・大きさ・年れいでちがいます。</li>
<li>「おぼえた度（％）」と「言うことを聞く確率」は、このページで作った点数です。本物の犬に、こういう数字があるわけではありません。</li>
<li>ほめ方は「えらい！」のボタン1つだけです。本物のしつけでは、食べ物・おもちゃ・声・なでるなどを、犬に合わせて使い分けます。</li>
<li>犬は、つかれません。のどもかわきません。本物の犬とあそぶときは、休けいと水を忘れずに。</li>
<li>「犬の見え方」は、色だけを変えています。見えるこまかさ・明るさの感じ方・動く物の見え方のちがいは、入れていません。</li>
<li>絵の犬は、特定の犬種を正しく写したものではありません。「柴犬ふう」などの名前は、組み合わせのめやすです。</li>
</ul>

<h2>まとめ：よく見て、すぐほめる</h2>
<p>犬とあそぶときのコツは、「よく見ること」と「すぐほめること」です。できたしゅんかんにほめると、犬は何がよかったのかが分かります。しっぽ・耳・体全体を見ると、うれしいのか、こわいのかが読みとれます。そして犬は、人には聞こえない高い音を聞き、人とはちがう色の世界を見ています。公園で犬を見かけたら、どんなきもちかな、と体全体をながめてみてください。さわりたいときは、まず飼い主さんに聞くのを忘れずに。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Browne, C. M. (2015). The Effects of Delayed Positive Reinforcement on Learning in Dogs（博士論文）. University of Waikato, Hamilton, New Zealand. " + a("https://hdl.handle.net/10289/9808") +
    f" （食べ物のごほうびをすぐもらった犬は{SRC['LEARN_IMM']:.2f}%が課題をおぼえ、{SRC['DELAY_S']}秒おくらせた犬では{SRC['LEARN_DELAY']:.2f}%だった。しつけ教室では、ほめ言葉などは平均{SRC['CLUB_PRAISE']}秒、食べ物は平均{SRC['CLUB_FOOD']}秒おくれて出されていた）",
    "Niimura, Y., Matsui, A., &amp; Touhara, K. (2014). Extreme expansion of the olfactory receptor gene repertoire in African elephants and evolutionary dynamics of orthologous gene groups in 13 placental mammals. Genome Research, 24(9), 1485–1496. " + a("https://doi.org/10.1101/gr.169532.113") +
    f" （はたらくにおい受容体の遺伝子は、人{n(SRC['OR_HUMAN'])}、犬 約{n(SRC['OR_DOG'])}、アフリカゾウ{n(SRC['OR_ELEPHANT'])}。{SRC['OR_SPECIES']}種類のほにゅう類をくらべた）",
    "東京大学「アフリカゾウの嗅覚受容体遺伝子はイヌの2倍、ヒトの5倍もあった」（上の論文の発表資料） " + a("https://www.u-tokyo.ac.jp/focus/ja/articles/a_00291.html"),
    "ルイジアナ州立大学 獣医学部「How Well Do Dogs and Other Animals Hear?」 " + a("https://www.lsu.edu/vetmed/deafness/hearingrange.php") +
    f" （聞こえる音の高さのめやす：人{n(SRC['HEAR_H_LO'])}〜{n(SRC['HEAR_H_HI'])}Hz、犬{n(SRC['HEAR_D_LO'])}〜{n(SRC['HEAR_D_HI'])}Hz。Fay (1988)・Warfield (1973) のデータをまとめた表。実験のやり方が動物ごとにちがうので、くらべすぎないように、という注意がある）",
    "Neitz, J., Geist, T., &amp; Jacobs, G. H. (1989). Color vision in the dog. Visual Neuroscience, 3(2), 119–125. " + a("https://doi.org/10.1017/S0952523800004430") +
    f" （{SRC['N_DOGS_COLOR']}頭の犬で色の見分け方を調べた。犬の目には2種類の錐体があり、感じやすい光は約{SRC['CONE_S']}nmと約{SRC['CONE_L']}nm。犬は2色型の色覚、という結論）",
    "Purves, D. ほか編 (2001). Neuroscience, 2nd edition「Cones and Color Vision」. Sinauer Associates（アメリカ国立医学図書館の本だな） " + a("https://www.ncbi.nlm.nih.gov/books/NBK11059/") +
    " （人の錐体は3種類。ふつうの色覚の人は3色型とよばれる。3種類のうち1つがない2色型の人もいる）",
    "Hudson, P. E., Corr, S. A., &amp; Wilson, A. M.（Royal Veterinary College）「Galloping at high speed: insights from cheetahs and racing greyhounds」Society for Integrative and Comparative Biology 年次大会の発表要旨 " + a("https://sicb.org/?p=27128") +
    f" （グレーハウンドはレース中に最高で約{SRC['GREY_MS']}m/秒、と書かれている。この研究で実さいに記録できた速さは、グレーハウンド13m/秒で、最高の速さではなかった）",
    "Hudson, P. E., Corr, S. A., &amp; Wilson, A. M. (2012). High speed galloping in the cheetah (Acinonyx jubatus) and the racing greyhound (Canis familiaris): spatio-temporal and kinetic characteristics. Journal of Experimental Biology, 215(14), 2425–2434. " + a("https://doi.org/10.1242/jeb.066720") +
    " （上の発表のもとになった研究の論文。チーターとグレーハウンドの走り方をくらべた）",
    "World Athletics「World records set at Berlin World Championships have been ratified」 " + a("https://worldathletics.org/news/news/world-records-set-at-berlin-world-championshi") +
    f" （男子100mの世界記録 {SRC['WR100']}秒・追い風{SRC['WR_WIND']}m/秒・{SRC['WR_YEAR']}年8月16日・ベルリン。平均の速さ {HUMAN_MS}m/秒と時速 約{HUMAN_KMH}kmは、このページで計算したもの）",
    "Purdue University College of Veterinary Medicine, Canine Welfare Science「Canine Body Language」 " + a("https://caninewelfare.centers.purdue.edu/resource/canine-body-language") +
    " （こわがっていない犬：体がゆるく、体重が均等、しっぽと耳は自然な位置、口もとはやわらかい。こわがっている犬：体がかたい、しっぽを巻きこむか高く上げる・ゆっくりふる、耳を後ろにたおす、口をとじる、白目が見える。プレイバウは、近づく・あまえるなどと同じなかまの行動で、相手を落ち着かせる合図にも入っている）",
    "アメリカ疾病対策センター（CDC）「Healthy Pets, Healthy People: Dogs」 " + a("https://www.cdc.gov/healthy-pets/about/dogs.html") +
    " （よその犬をなでる前に、かならず聞く。犬のほうから近づくのを待ち、こちらを見てにおいをかいでからにする。食べている・ねている・子犬の世話をしている犬はそっとしておく。知らない犬が近づいたら、動かず落ち着いて、目を合わせない）",
    f"犬の速さ（追う{K['DV']}m/秒・もどる{K['DVR']}m/秒）、おぼえた度の上がり方（{K['T1']}秒以内＝＋{int(K['GAIN'] * 100)}%・{K['T2']:g}秒まで）、言うことを聞く確率、「まて」の秒数、"
    f"ボールのはね方、犬の見え方の色の計算（赤×{K['DR']}＋緑×{K['DG']}）、音の高さの図のはし（{n(HZ_MIN)}Hz・{n(HZ_MAX)}Hz）は、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.panel h2.sm-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.sm-h:first-child{margin-top:0}
.sm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff3e2;border:1.5px solid #f1c68b;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.sm-req b{color:#9a5a12;font-size:12.5px;white-space:nowrap}
.sm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
#smWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #9cc7a0;background:#bfe6f7}
#smMain{display:block;width:100%;aspect-ratio:16/9;touch-action:none;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px}
.sm-hud{position:absolute;left:8px;top:8px;font-weight:800;color:#fff;background:rgba(40,60,40,.74);border-radius:12px;padding:6px 12px 7px;line-height:1.25;pointer-events:none;white-space:nowrap}
.sm-hud small{display:block;font-size:11.5px;font-weight:700;opacity:.92}
.sm-hud b{font-size:26px;font-variant-numeric:tabular-nums}
.sm-hud i{display:block;font-style:normal;font-size:11.5px;color:#e6ffd9;min-height:1.2em}
.sm-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.sm-ov button{border:0;border-radius:999px;background:rgba(40,60,40,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;padding:8px 12px;cursor:pointer;min-height:40px}
.sm-ov button.on{background:#f2c200;color:#33290a}
.sm-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.sm-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;align-items:center}
.sm-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px;display:inline-flex;align-items:center;gap:6px}
.sm-chips button.on{background:#fff3e2;border-color:#e09a3b;color:#7a4508}
.sm-chips button:disabled{opacity:.45;cursor:default}
.sm-chips button.sw{padding:6px 10px 6px 6px}
.sm-chips button.sw i{width:22px;height:22px;border-radius:50%;border:1px solid rgba(0,0,0,.25);display:inline-block}
.sm-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;min-width:4.2em}
.sm-cmd{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.sm-cmd button{border:2px solid #e09a3b;background:#fff;border-radius:14px;padding:10px 4px;font:inherit;font-size:14px;font-weight:800;cursor:pointer;color:#7a4508;min-height:52px;line-height:1.3}
.sm-cmd button small{display:block;font-size:10.5px;font-weight:700;color:var(--ink-2)}
.sm-cmd button.pr{background:#e8590c;border-color:#e8590c;color:#fff}
.sm-cmd button.pr small{color:#ffe9d6}
.sm-cmd button:active{transform:translateY(1px)}
.sm-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:4px}
.sm-sum div{background:#eef7ea;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.sm-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.sm-sum b{display:block;font-size:19px;color:#2c6b2f;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.sm-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.sm-mood{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}
.sm-mood div{background:#fff8ee;border:1px solid #f3dcbc;border-radius:12px;padding:8px;min-width:0}
.sm-mood span{display:block;font-size:11px;color:var(--ink-2);font-weight:800}
.sm-mood b{display:block;font-size:13px;line-height:1.45;overflow-wrap:anywhere}
.sm-mood div.k{background:#e8590c;border-color:#e8590c}.sm-mood div.k span{color:#ffe9d6}.sm-mood div.k b{color:#fff;font-size:14px}
.sm-note{font-size:13.5px;color:var(--ink);background:#eef7ea;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.sm-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) auto;gap:4px 14px;margin-top:10px;align-items:end}
.sm-sl label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:13px}
.sm-sl label b{font-size:13.5px;color:#2c6b2f;font-variant-numeric:tabular-nums;text-align:right}
.sm-sl input[type=range]{width:100%;height:32px;accent-color:#3f9a45}
.sm-grid .btn{width:auto;padding:11px 18px;min-height:46px}
.sm-lv{display:grid;gap:8px;margin-top:10px}
.sm-lv div{display:grid;grid-template-columns:5.2em minmax(0,1fr) 7.6em;gap:8px;align-items:center;font-size:13px;font-weight:800}
.sm-lv .t{height:14px;background:#edf0f2;border-radius:99px;overflow:hidden}
.sm-lv .t i{display:block;height:100%;background:linear-gradient(90deg,#f2b84b,#e8590c);border-radius:99px;width:0;transition:width .3s}
.sm-lv em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums;color:#7a4508;font-size:12.5px}
.sm-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:6px}
.sm-card{border:1px solid var(--line);border-radius:14px;padding:12px;background:#fff;min-width:0}
.sm-card h3{font-size:14.5px;margin:0 0 8px}
.sm-card p{font-size:12.5px;line-height:1.7;margin:8px 0 0;color:var(--ink-2)}
.sm-bar{display:grid;grid-template-columns:6.6em minmax(0,1fr);gap:2px 8px;align-items:center;font-size:12.5px;font-weight:800;margin:6px 0}
.sm-bar .t{height:16px;background:#edf0f2;border-radius:6px;overflow:hidden;display:block}
.sm-bar .t i{display:block;height:100%;background:#7aa7d6;border-radius:6px}
.sm-bar .t i.d{background:#e8590c}.sm-bar .t i.e{background:#9aa0a6}
.sm-bar .v{grid-column:2;font-size:12px;font-variant-numeric:tabular-nums;color:var(--ink)}
.sm-hear{display:flex;flex-wrap:wrap;gap:6px}
.sm-hear span{border-radius:999px;padding:4px 10px;font-size:12px;font-weight:800;background:#edf0f2;color:#59636e}
.sm-hear span.y{background:#dff3df;color:#1f6b2a}
.sm-dvb{width:auto;margin-top:8px;padding:10px 14px;min-height:44px;font-size:13px}
.sm-dvb.on{background:#f2c200;border-color:#f2c200;color:#33290a}
.sm-prom{margin:10px 0 0;padding-left:1.3em;font-size:13.5px;line-height:1.8}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.article h3{font-size:16px;margin:18px 0 6px}
.sm-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.sm-quiz summary{cursor:pointer;font-weight:700}
.sm-quiz p{margin:8px 0 2px}
@media (max-width:760px){.sm-sum,.sm-mood{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-cards{grid-template-columns:1fr}}
@media (max-width:640px){#smMain{aspect-ratio:1/1}.sm-grid{grid-template-columns:1fr}.sm-grid .btn{width:100%}.sm-sum b{font-size:17px}.sm-hud b{font-size:22px}.sm-ov button{font-size:12px;padding:8px 10px}.sm-cmd button{font-size:13px}.sm-lab{min-width:100%}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="sm-h">① 公園でボールあそび</h2>
    <div id="smWrap">
      <canvas id="smMain" tabindex="0" aria-label="横から見た公園の絵。左に人、そのそばに犬がいます。右ななめ上へ指をすべらせてはなすと、ボールをなげられます。犬が走ってとってきます"></canvas>
      <div class="sm-hud"><small id="smDL">とんだきょり</small><b id="smD">—</b><i id="smDS">ボールをなげてみよう</i></div>
      <div class="sm-ov"><button type="button" id="smDog" aria-pressed="false">🐶 犬の見え方</button></div>
    </div>
    <div class="sm-cmd" role="group" aria-label="犬への声かけ">
      <button type="button" id="cSit">おすわり<small>すわる</small></button>
      <button type="button" id="cStay">まて<small>じっとする</small></button>
      <button type="button" id="cCome">おいで<small>もどってくる</small></button>
      <button type="button" id="cPraise" class="pr">えらい！<small>すぐほめる</small></button>
    </div>
    <p class="sm-note" id="smMsg" aria-live="polite">右ななめ上へ指をすべらせて、はなすと、ボールをなげられます。</p>
    <div class="sm-grid">
      <div class="sm-sl"><label for="sV"><span>💪 なげる強さ</span><b id="vV"></b></label><input type="range" id="sV" step="0.1"></div>
      <div class="sm-sl"><label for="sA"><span>📐 なげる角度</span><b id="vA"></b></label><input type="range" id="sA" step="1"></div>
      <button class="btn btn-primary" id="smThrow" type="button">🎾 なげる</button>
    </div>
    <div class="sm-chips" role="group" aria-label="ボールの色">
      <span class="sm-lab">ボールの色</span>
      <button type="button" class="sw on" data-ball="red"><i style="background:#e5484d"></i>赤</button>
      <button type="button" class="sw" data-ball="blue"><i style="background:#2f6fe0"></i>青</button>
      <button type="button" class="sw" data-ball="yellow"><i style="background:#f2c200"></i>黄</button>
    </div>
    <p class="sm-hint">👆 絵の上で<b>右ななめ上へすべらせて、はなす</b>とボールをなげます（絵の上では、ページは動きません）。犬がそばにいるときにタップすると、なでられます。</p>

    <h2 class="sm-h">② しぐさで読む、いまのきもち</h2>
    <div class="sm-mood" aria-live="off">
      <div><span>しっぽ</span><b id="mT">—</b></div>
      <div><span>耳</span><b id="mE">—</b></div>
      <div><span>体</span><b id="mB">—</b></div>
      <div class="k"><span>きもち</span><b id="mK">—</b></div>
    </div>
    <div class="sm-chips" role="group" aria-label="しぐさを見る">
      <span class="sm-lab">しぐさを見る</span>
      <button type="button" data-pose="relax">😌 リラックス</button>
      <button type="button" data-pose="bow">🎾 あそぼう</button>
      <button type="button" data-pose="fear">😨 こわい</button>
    </div>
    <ul class="sm-prom">
      <li><b>やくそく①</b>　よその犬には、<b>急にさわらない</b>。</li>
      <li><b>やくそく②</b>　さわる前に、<b>飼い主さんに「さわってもいいですか」と聞く</b>。</li>
      <li><b>やくそく③</b>　食べているとき・ねているときは、そっとしておく。</li>
    </ul>

    <h2 class="sm-h">③ きろくと、おぼえた度</h2>
    <div class="sm-sum">
      <div><span>とってきた回数</span><b id="rF">0回</b><small id="rFS">ナイスキャッチ 0回</small></div>
      <div><span>いちばん遠く</span><b id="rB">—</b><small>ボールが地面に落ちた所まで</small></div>
      <div><span>ほめた回数</span><b id="rP">0回</b><small id="rPS">ぴったり 0回</small></div>
      <div><span>おぼえた声かけ</span><b id="rL">0／3</b><small>おぼえた度90%以上</small></div>
    </div>
    <div class="sm-lv">
      <div><span>おすわり</span><span class="t"><i id="lSit"></i></span><em id="eSit"></em></div>
      <div><span>まて</span><span class="t"><i id="lStay"></i></span><em id="eStay"></em></div>
      <div><span>おいで</span><span class="t"><i id="lCome"></i></span><em id="eCome"></em></div>
    </div>
    <p class="sm-hint">「おぼえた度」は、このページの<b>設定（めやす）</b>の点数です。できてから<b>__T1__秒以内</b>にほめると＋__GAIN__%。おそくなるほど上がり方がへり、<b>__T2__秒</b>をすぎると上がりません。</p>

    <h2 class="sm-h">④ 犬をつくる</h2>
    <div class="sm-chips" role="group" aria-label="おまかせ">
      <span class="sm-lab">おまかせ</span>
      <button type="button" data-pre="shiba">柴犬ふう</button>
      <button type="button" data-pre="retr">レトリーバーふう</button>
      <button type="button" data-pre="dal">ダルメシアンふう</button>
      <button type="button" data-pre="rand">🎲 ランダム</button>
    </div>
    <div class="sm-chips" role="group" aria-label="大きさ"><span class="sm-lab">大きさ</span>
      <button type="button" data-k="size" data-v="s">小さい</button><button type="button" data-k="size" data-v="m">中くらい</button><button type="button" data-k="size" data-v="l">大きい</button></div>
    <div class="sm-chips" role="group" aria-label="耳"><span class="sm-lab">耳</span>
      <button type="button" data-k="ears" data-v="tachi">立ち耳</button><button type="button" data-k="ears" data-v="tare">たれ耳</button><button type="button" data-k="ears" data-v="han">半立ち耳</button></div>
    <div class="sm-chips" role="group" aria-label="しっぽ"><span class="sm-lab">しっぽ</span>
      <button type="button" data-k="tail" data-v="maki">まき尾</button><button type="button" data-k="tail" data-v="sugu">まっすぐ</button><button type="button" data-k="tail" data-v="fusa">ふさふさ</button></div>
    <div class="sm-chips" role="group" aria-label="毛の色" id="smCoats"><span class="sm-lab">毛の色</span></div>
    <div class="sm-chips" role="group" aria-label="もよう"><span class="sm-lab">もよう</span>
      <button type="button" data-k="pat" data-v="none">なし</button><button type="button" data-k="pat" data-v="socks">白いむねと足</button><button type="button" data-k="pat" data-v="buchi">ぶち</button></div>

    <h2 class="sm-h">⑤ 犬のすごい体（人とくらべる）</h2>
__CARDS__
    <p class="sm-hint">数字の出どころは、下の「使った数字」と「参考にした資料」にあります。音は出ません（聞こえる・聞こえないは、表の数字で分けためやすです）。</p>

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
  const K = __CONST__, S = __SRC__, HZ = __HZ__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  let R = rng(K.SEED);

  // ---------- 計算（絵とは切りはなしてある） ----------
  // なげたボールが、さいしょに地面に落ちる所までのきょり（m）。空気のていこうなし
  function rangeOf(v, deg) { const a = deg * RAD, vx = v * Math.cos(a), vy = v * Math.sin(a); return vx * (vy + Math.sqrt(vy * vy + 2 * K.G * K.H0)) / K.G; }
  // ほめるのが d 秒おくれたときの、上がり方の割合（0〜1）
  function praiseQ(d) { if (!(d >= 0)) return 0; if (d <= K.T1) return 1; if (d <= K.T2) return 1 - (1 - K.QMIN) * (d - K.T1) / (K.T2 - K.T1); return 0; }
  const gainOf = d => K.GAIN * praiseQ(d);
  const obeyP = L => K.P0 + (1 - K.P0) * clamp(L, 0, 1);
  const holdOf = L => K.HS0 + K.HS1 * clamp(L, 0, 1);
  const hear = hz => ({ human: hz >= S.HEAR_H_LO && hz <= S.HEAR_H_HI, dog: hz >= S.HEAR_D_LO && hz <= S.HEAR_D_HI });
  const dogRGB = (r, g, b) => { const y = Math.round(K.DR * r + K.DG * g); return [y, y, b]; };

  // ---------- 色（犬の見え方のときは、ここで色を変える） ----------
  let dogView = false; const cc = new Map(), sc = new Map();
  const rgbOf = hex => { const n = parseInt(hex.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255]; };
  function C(hex, a) { const key = hex + (dogView ? 'd' : 'n') + (a === undefined ? '' : a); let v = cc.get(key); if (v) return v; let c = rgbOf(hex); if (dogView) c = dogRGB(c[0], c[1], c[2]); v = a === undefined ? 'rgb(' + c.join(',') + ')' : 'rgba(' + c.join(',') + ',' + a + ')'; cc.set(key, v); return v; }
  function shade(hex, f) { const key = hex + f; let v = sc.get(key); if (v) return v; v = '#' + rgbOf(hex).map(c => Math.round(f >= 0 ? c + (255 - c) * f : c * (1 + f)).toString(16).padStart(2, '0')).join(''); sc.set(key, v); return v; }
  const lum = hex => { const c = rgbOf(hex); return (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11) / 255; };

  // ---------- 犬の見た目 ----------
  const SIZES = { s: 0.72, m: 1, l: 1.3 };
  const COATS = [['ちゃ', '#c98a4b'], ['くろ', '#3d3733'], ['しろ', '#f4efe6'], ['クリーム', '#ecd3a0'], ['グレー', '#9aa0a6'], ['こげちゃ', '#6f4a33']];
  const BALLS = { red: ['#e5484d', '赤'], blue: ['#2f6fe0', '青'], yellow: ['#f2c200', '黄'] };
  const PRESET = { shiba: { size: 'm', ears: 'tachi', tail: 'maki', coat: '#c98a4b', pat: 'socks' }, retr: { size: 'l', ears: 'tare', tail: 'fusa', coat: '#ecd3a0', pat: 'none' }, dal: { size: 'l', ears: 'tare', tail: 'sugu', coat: '#f4efe6', pat: 'buchi' } };
  const LOOK = Object.assign({}, PRESET.shiba);
  const LABEL = { size: { s: '小さい', m: '中くらい', l: '大きい' }, ears: { tachi: '立ち耳', tare: 'たれ耳', han: '半立ち耳' }, tail: { maki: 'まき尾', sugu: 'まっすぐ', fusa: 'ふさふさ' }, pat: { none: 'なし', socks: '白いむねと足', buchi: 'ぶち' } };

  // ---------- 世界 ----------
  const G = { t: 0, ball: null, dog: null, act: null, lv: null, st: null, pops: [], parts: [], aim: null, demo: null, demoT: 0, ballCol: 'red', throwT: -9, lastFetchT: -9 };
  function newDog() { return { x: K.HOME, v: 0, dir: -1, state: 'ready', st: 0, idle: 0, bowT: 0, ph: 0, wagPh: 0, tx: 0, sniffT: 0, sniffN: 0, done: false, stayOk: false, stayH: 0, breakAt: 0, staySit: false, pending: false, happyT: 0, blink: 0, pose: { sit: 0, bow: 0, crouch: 0, sniff: 0, run: 0, walk: 0, earS: 0.5, tailH: 0.5, wagA: 0.4, wagF: 2.5, mouth: 0.5, happy: 0, scared: 0, tilt: 0, headA: 0.2 }, head: [0, 0] }; }
  function reset(seed) {
    R = rng(seed || K.SEED); G.t = 0; G.act = null; G.pops.length = 0; G.parts.length = 0; G.aim = null; G.demoT = 0; G.throwT = -9; G.lastFetchT = -9;
    G.ball = { state: 'hand', x: K.HX, y: K.H0, vx: 0, vy: 0, x0: 0, y0: 0, vy0: 0, t0: 0, t: 0, landed: false, land: null, spin: 0, caught: false };
    G.dog = newDog(); G.lv = { sit: K.L0, stay: K.L0, come: K.L0 };
    G.st = { fetch: 0, best: 0, nice: 0, praise: 0, good: 0, last: null, lastV: K.V0, lastA: K.A0, tries: { sit: 0, stay: 0, come: 0 }, lastGain: null, lastDelay: null, lastCmd: null, lastOk: null, flinch: 0, pet: 0 };
  }
  const U = () => K.BODY * SIZES[LOOK.size];
  const CMD = { sit: 'おすわり', stay: 'まて', come: 'おいで' };
  let msgText = '';
  function msg(s) { msgText = s; const e = $('smMsg'); if (e) e.textContent = s; }
  function pop(x, y, txt, col) { G.pops.push({ x, y, txt, col: col || '#ffffff', t: 0 }); if (G.pops.length > 8) G.pops.shift(); }
  function burst(x, y, kind, n) { for (let i = 0; i < n; i++) G.parts.push({ x: x + (Math.random() - 0.5) * 0.5, y: y + Math.random() * 0.3, vx: (Math.random() - 0.5) * 1.6, vy: 1 + Math.random() * 1.4, t: 0, life: 0.9 + Math.random() * 0.5, kind }); if (G.parts.length > 60) G.parts.splice(0, G.parts.length - 60); }
  const setState = (d, s) => { d.state = s; d.st = 0; d.done = false; };
  const BUSY = { watch: 1, chase: 1, pick: 1, ret: 1, drop: 1 };

  function throwBall(v, deg) {
    const b = G.ball, d = G.dog; if (b.state !== 'hand') return false;
    v = clamp(+v, K.VMIN, K.VMAX); deg = clamp(+deg, K.AMIN, K.AMAX); const a = deg * RAD;
    b.state = 'fly'; b.x0 = b.x = K.HX; b.y0 = b.y = K.H0; b.vx = v * Math.cos(a); b.vy0 = b.vy = v * Math.sin(a); b.t0 = G.t; b.t = 0; b.landed = false; b.land = null; b.caught = false;
    G.st.lastV = v; G.st.lastA = deg; G.st.last = null; G.throwT = G.t; G.aim = null; G.demoT = 0;
    if (d.state === 'stay') { d.pending = true; msg(d.stayOk ? '「まて」のとちゅう。ボールを見ても、じっとがまんしています…' : 'ボールが気になって、そわそわしています…'); }
    else if (d.state === 'stayDone') { d.pending = true; }
    else { setState(d, 'watch'); msg('それっ！ 犬がボールを追いかけます。'); }
    return true;
  }
  function wanderSpot() { const d = G.dog; let x = 3.2 + R() * 7.5; if (Math.abs(x - d.x) < 1.6) x += 2.4; return x; }
  function leave(d) {
    const b = G.ball; d.staySit = false;
    if (d.pending || b.state === 'fly' || b.state === 'roll' || b.state === 'rest') { d.pending = false; setState(d, 'chase'); return; }
    if (Math.abs(d.x - K.HOME) < 0.5) { d.dir = -1; d.idle = 0; setState(d, 'ready'); } else { d.sniffT = 3 + R() * 2.5; setState(d, 'sniff'); }
  }
  function moveTo(d, tx, vmax, dt) {
    const dx = tx - d.x, ad = Math.abs(dx); if (ad < 0.05) { d.v = 0; return true; }
    d.dir = dx > 0 ? 1 : -1; const want = Math.min(vmax, Math.sqrt(2 * K.DACC * ad) + 0.5);
    d.v += clamp(want - d.v, -K.DACC * 2 * dt, K.DACC * dt); d.x += d.dir * Math.min(d.v * dt, ad); return false;
  }
  function command(c) {
    const d = G.dog, st = G.st; if (!CMD[c]) return 'none';
    pop(0.2, 1.75, CMD[c] + '！', '#fff7d6'); G.demoT = 0;
    if (BUSY[d.state]) { msg('ボールにむちゅうで、聞こえていないみたい。もどってきてから、言ってみよう。'); return 'busy'; }
    if (d.state === 'stay' || d.state === 'stayDone') { msg('いまは「まて」のとちゅうです。'); return 'busy'; }
    if (d.state === 'flinch') { msg('びっくりしています。落ち着くまで、少し待とう。'); return 'busy'; }
    if (c === 'come' && Math.abs(d.x - K.HOME) < K.NEAR) { msg('もう、そばにいるよ。犬がはなれた所にいるときに、「おいで」とよんでみよう。'); return 'near'; }
    if (c === 'sit' && d.state === 'sit') { msg('もう、すわっているよ。できたら、すぐ「えらい！」でほめよう。'); return 'already'; }
    st.tries[c]++; const ok = R() < obeyP(G.lv[c]); st.lastCmd = c; st.lastOk = ok; G.act = null;
    if (c === 'sit') {
      if (ok) { setState(d, 'sit'); msg('すわろうとしています。すわったら、すぐ「えらい！」'); }
      else { setState(d, 'confused'); msg('「おすわり」の意味が、まだ分からないみたい。くり返して、できたときにすぐほめよう。'); }
    } else if (c === 'stay') {
      d.staySit = d.state === 'sit'; d.stayH = holdOf(G.lv.stay); d.stayOk = ok; d.breakAt = d.stayH * (K.BR0 + K.BR1 * R()); d.pending = false; setState(d, 'stay');
      msg('「まて」。' + d.stayH.toFixed(1) + '秒、じっとできるかな？ 犬の上の輪が1しゅうしたら、すぐほめよう。');
    } else {
      if (ok) { setState(d, 'come'); msg('こっちへ走ってきます。そばに来たら、すぐ「えらい！」'); }
      else { setState(d, 'confused'); msg('聞こえたけれど、においのほうが気になるみたい。来てくれたときに、すぐほめよう。'); }
    }
    return ok ? 'ok' : 'ng';
  }
  function praise() {
    const d = G.dog, st = G.st; st.praise++; pop(0.2, 2.05, 'えらい！', '#ffe1cf'); G.demoT = 0;
    if (G.act && G.t - G.act.t <= K.T2) {
      const dl = G.t - G.act.t, c = G.act.cmd, g = gainOf(dl), was = G.lv[c]; G.lv[c] = Math.min(1, was + g); G.act = null; st.lastGain = g; st.lastDelay = dl;
      if (dl <= K.T1) st.good++;
      d.happyT = 1.3; burst(d.x, 0.9 * U() + 0.4, 'heart', dl <= K.T1 ? 7 : 3); pop(d.x, 1.5, '＋' + Math.round(g * 100) + '%', '#fff');
      const done = G.lv[c] >= K.LDONE && was < K.LDONE;
      msg((dl <= K.T1 ? 'ぴったり！ ' : 'すこしおそかったけど、つたわった。') + '「' + CMD[c] + '」のおぼえた度 ＋' + Math.round(g * 100) + '%（' + dl.toFixed(1) + '秒でほめた）' + (done ? '。「' + CMD[c] + '」を、おぼえた！' : ''));
      if (done) burst(d.x, 1.2, 'star', 10);
      if (d.state === 'stayDone') d.st = Math.max(d.st, K.T2 - 0.5);
      return g;
    }
    if (G.t - G.lastFetchT < 2.5) { d.happyT = 1.2; burst(d.x, 0.9 * U() + 0.4, 'heart', 4); msg('ボールをとってきたことを、ほめられて、うれしそう。'); return 0; }
    st.lastGain = 0; st.lastDelay = null; d.happyT = 0.5;
    msg(BUSY[d.state] ? 'うれしそう。でも、いまは走るのにむちゅうです。' : 'ほめられてうれしそう。でも、何をほめられたのかは、分からなかったみたい。「できたすぐあと」にほめよう。');
    return 0;
  }
  function touchDog() {
    const d = G.dog, st = G.st;
    if (BUSY[d.state] || d.state === 'come') { msg('走っているときは、さわれないよ。'); return 'busy'; }
    if (d.state === 'sniff' || d.state === 'wander' || d.state === 'back' || d.state === 'confused') {
      st.flinch++; setState(d, 'flinch');
      msg('急にさわったので、びっくり。耳をたおして、しっぽを下げました。本物の犬にも、急にさわらないでね。'); return 'flinch';
    }
    if (d.state === 'flinch') { msg('まだ、びっくりしています。落ち着くまで待とう。'); return 'flinch'; }
    if (d.state === 'stay') { msg('「まて」のとちゅう。いまは、そっと見守ろう。'); return 'busy'; }
    st.pet++; d.happyT = 1.3; burst(d.x, 0.9 * U() + 0.4, 'heart', 3);
    msg('こちらを見ているときに、ゆっくりなでたら、うれしそう。じっくりなでたいときは「犬なでシミュレーター」へ。'); return 'pet';
  }

  function step(dt) {
    G.t += dt; const b = G.ball, d = G.dog; d.st += dt;
    // ボール（1回ごとのはね上がりを、式でそのまま計算する）
    if (b.state === 'fly') {
      b.t += dt; let tau = G.t - b.t0, guard = 0;
      while (guard++ < 6) {
        const tl = (b.vy0 + Math.sqrt(b.vy0 * b.vy0 + 2 * K.G * b.y0)) / K.G;
        if (tau < tl) break;
        const lx = b.x0 + b.vx * tl, vyl = K.G * tl - b.vy0;
        if (!b.landed) { b.landed = true; b.land = lx - K.HX; G.st.last = b.land; }
        b.x0 = lx; b.y0 = 0; b.t0 += tl; tau -= tl; b.vx *= K.FB; b.vy0 = vyl * K.E;
        if (b.vy0 < K.VSTOP) { b.state = 'roll'; b.x = lx + b.vx * tau; b.y = 0; b.vy = 0; break; }
      }
      if (b.state === 'fly') { b.x = b.x0 + b.vx * tau; b.y = Math.max(0, b.y0 + b.vy0 * tau - 0.5 * K.G * tau * tau); b.vy = b.vy0 - K.G * tau; }
      if (b.x > K.FENCE) { b.x = K.FENCE; b.vx = -Math.abs(b.vx) * 0.4; if (b.state === 'fly') { b.x0 = b.x; b.y0 = b.y; b.vy0 = b.vy; b.t0 = G.t; } }
      b.spin += b.vx * dt / K.BR;
    } else if (b.state === 'roll') {
      b.t += dt; const s = Math.sign(b.vx), nv = Math.abs(b.vx) - K.ROLL * dt; if (nv <= 0) { b.vx = 0; b.state = 'rest'; } else { b.vx = s * nv; b.x += b.vx * dt; b.spin += b.vx * dt / K.BR; }
      if (b.x > K.FENCE) { b.x = K.FENCE; b.vx = -Math.abs(b.vx) * 0.4; }
    } else if (b.state === 'rest') b.t += dt;
    // 犬
    const home = K.HOME, mo = K.MOUTH * U();
    switch (d.state) {
      case 'ready':
        d.v = 0; d.dir = -1; if (G.aim) d.idle = 0; else d.idle += dt;
        d.bowT -= dt; if (d.bowT < -2.6) d.bowT = 1.1;
        if (b.state === 'hand' && d.idle > K.IDLE && G.demoT <= 0) { d.idle = 0; d.sniffN = 0; d.tx = wanderSpot(); setState(d, 'wander'); msg('犬が、より道をはじめました。地面のにおいが気になるみたい。「おいで」でよんでみよう。'); }
        break;
      case 'watch': d.dir = 1; d.v = 0; if (d.st >= K.REACT) setState(d, 'chase'); break;
      case 'chase': {
        if (b.state === 'hand' || b.state === 'mouth') { leave(d); break; }
        const dx = b.x - d.x; if (Math.abs(dx) > 0.2) d.dir = dx > 0 ? 1 : -1;
        const gap = Math.abs(dx) - mo, low = b.y < K.CATCHH;
        if (gap < K.PICK && low && b.t > 0.2) {
          const nice = b.state === 'fly' && !b.landed; if (nice) { G.st.nice++; b.land = b.x - K.HX; G.st.last = b.land; b.caught = true; pop(d.x, 1.7, 'ナイスキャッチ！', '#fff7d6'); burst(d.x, 1.2, 'star', 8); } else b.caught = false;
          b.state = 'held'; d.v *= 0.4; setState(d, 'pick');
        } else { d.v = Math.min(K.DV, d.v + K.DACC * dt); if (gap > 0.02) d.x += d.dir * Math.min(d.v * dt, gap + (low ? 0 : 0.3)); else d.v *= 0.85; }
        break; }
      case 'pick': d.v *= 0.8; if (d.st > 0.3) { b.state = 'mouth'; setState(d, 'ret'); } break;
      case 'ret': if (moveTo(d, home, K.DVR, dt)) { d.dir = -1; setState(d, 'drop'); } break;
      case 'drop':
        d.dir = -1; d.v = 0;
        if (d.st > 0.55) {
          b.state = 'hand'; b.x = K.HX; b.y = K.H0; const st = G.st; st.fetch++; if (b.land !== null && b.land > st.best) st.best = b.land; G.lastFetchT = G.t; d.idle = 0; d.bowT = 0.9; setState(d, 'ready');
          msg('とってきた！ ' + (b.caught ? '空中でキャッチした所まで ' : '落ちた所まで ') + (b.land === null ? '—' : b.land.toFixed(1) + 'm') + '。しっぽをふって、「もう1回！」とさそっています。');
        }
        break;
      case 'sit': d.v = 0; if (!d.done && d.st >= K.TSIT) { d.done = true; G.act = { cmd: 'sit', t: G.t }; msg('すわった！ いま、すぐ「えらい！」'); } if (d.st > K.SITHOLD) leave(d); break;
      case 'confused': d.v = 0; if (d.st > 1.4) leave(d); break;
      case 'stay':
        d.v = 0;
        if (d.stayOk) { if (d.st >= d.stayH) { G.act = { cmd: 'stay', t: G.t }; setState(d, 'stayDone'); msg(d.stayH.toFixed(1) + '秒、がまんできた！ いま、すぐ「えらい！」'); } }
        else if (d.st >= d.breakAt) { msg('がまんできずに、動いてしまいました。おぼえた度が上がると、長くがまんできるようになります。'); leave(d); }
        break;
      case 'stayDone': d.v = 0; if (d.st > K.T2 + 0.1) { if (d.pending) msg('よし！ ボールをとりに行きます。'); leave(d); } break;
      case 'come': if (moveTo(d, home, K.DV * K.COMEV, dt)) { d.dir = -1; G.act = { cmd: 'come', t: G.t }; d.idle = -2; setState(d, 'ready'); msg('来た！ いま、すぐ「えらい！」'); } break;
      case 'wander': if (moveTo(d, d.tx, K.WV, dt)) { d.sniffT = 3.5 + R() * 3; setState(d, 'sniff'); } break;
      case 'sniff': d.v = 0; if (d.st > d.sniffT) { d.sniffN++; if (d.sniffN >= K.NSNIFF) setState(d, 'back'); else { d.tx = wanderSpot(); setState(d, 'wander'); } } break;
      case 'back': if (moveTo(d, home, K.WV * 1.7, dt)) { d.dir = -1; d.idle = 0; setState(d, 'ready'); msg('じぶんで、もどってきました。'); } break;
      case 'flinch': d.v = 0; if (d.st > 1.5) leave(d); break;
    }
    if (b.state === 'mouth' || b.state === 'held') { b.x = d.x + d.dir * mo; b.y = 0.5 * U(); }
    if (G.act && G.t - G.act.t > K.T2) { G.act = null; if (d.state !== 'chase') msg('ほめるのが、間に合いませんでした。できたら、すぐほめよう（' + K.T2 + '秒まで）。'); }
    d.happyT = Math.max(0, d.happyT - dt); G.demoT = Math.max(0, G.demoT - dt);
    // ポーズを、なめらかに目標へ近づける
    const sp = Math.abs(d.v); d.ph += dt * (sp > 2.6 ? 2.1 + sp * 0.14 : sp * 0.95); const T = poseTarget(d), p = d.pose, k = Math.min(1, dt * 9);
    T.run = sp > 2.6 ? clamp((sp - 2) / (K.DV - 2), 0.35, 1) : 0; T.walk = sp > 0.1 && sp <= 2.6 ? 1 : 0;
    for (const key in p) p[key] += ((T[key] === undefined ? 0 : T[key]) - p[key]) * k;
    d.wagPh += dt * p.wagF; d.blink -= dt; if (d.blink < -0.13) d.blink = 2.5 + Math.random() * 3;
    for (let i = G.pops.length - 1; i >= 0; i--) { G.pops[i].t += dt; if (G.pops[i].t > 1.5) G.pops.splice(i, 1); }
    for (let i = G.parts.length - 1; i >= 0; i--) { const q = G.parts[i]; q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vy -= 0.8 * dt; if (q.t > q.life) G.parts.splice(i, 1); }
  }

  const POSE = {
    relax: { earS: 0, tailH: 0.12, wagA: 0.28, wagF: 1.5, mouth: 0.6, headA: 0.15 },
    bow: { bow: 1, earS: 0.9, tailH: 0.9, wagA: 0.8, wagF: 3.6, mouth: 0.85, headA: 0.3 },
    fear: { crouch: 1, earS: -1, tailH: -1, wagA: 0, wagF: 1, mouth: 0, scared: 1, headA: -0.15 },
  };
  function poseTarget(d) {
    if (G.demoT > 0 && POSE[G.demo]) return Object.assign({}, POSE[G.demo]);
    let T;
    switch (d.state) {
      case 'ready': T = { bow: d.bowT > 0 && !G.aim ? 1 : (G.aim ? 0.55 : 0), earS: 1, tailH: 0.8, wagA: G.aim ? 0.35 : 0.65, wagF: 3.3, mouth: G.aim ? 0.2 : 0.75, headA: 0.3 }; break;
      case 'watch': T = { earS: 1, tailH: 0.6, wagA: 0.1, wagF: 3, mouth: 0, headA: 0.6 }; break;
      case 'chase': T = { earS: -0.45, tailH: 0.15, wagA: 0.06, wagF: 3, mouth: 0.55, headA: 0.05 }; break;
      case 'pick': T = { sniff: 0.9, earS: 0.6, tailH: 0.6, wagA: 0.4, wagF: 3, mouth: 0.6 }; break;
      case 'ret': T = { earS: 0.3, tailH: 0.75, wagA: 0.5, wagF: 3.2, mouth: 0.25, headA: 0.2 }; break;
      case 'drop': T = { sniff: 0.55, earS: 0.7, tailH: 0.85, wagA: 0.75, wagF: 3.6, mouth: 0.6 }; break;
      case 'sit': T = { sit: 1, earS: 0.6, tailH: 0.05, wagA: 0.3, wagF: 2.2, mouth: 0.35, headA: 0.4 }; break;
      case 'confused': T = { tilt: 1, earS: 0.85, tailH: 0.1, wagA: 0.08, wagF: 1.5, mouth: 0, headA: 0.25 }; break;
      case 'stay': T = { sit: d.staySit ? 1 : 0, earS: 1, tailH: 0.1, wagA: d.pending ? 0.16 : 0.07, wagF: 6, mouth: 0, headA: 0.35 }; break;
      case 'stayDone': T = { sit: d.staySit ? 1 : 0, earS: 0.9, tailH: 0.4, wagA: 0.45, wagF: 3, mouth: 0.5, headA: 0.4 }; break;
      case 'come': T = { earS: 0.3, tailH: 0.55, wagA: 0.3, wagF: 3, mouth: 0.65, headA: 0.15 }; break;
      case 'wander': case 'back': T = { earS: 0.2, tailH: 0.3, wagA: 0.22, wagF: 1.5, mouth: 0.25, headA: 0 }; break;
      case 'sniff': T = { sniff: 1, earS: 0, tailH: 0.25, wagA: 0.25, wagF: 1.8, mouth: 0 }; break;
      case 'flinch': T = Object.assign({}, POSE.fear); break;
      default: T = {};
    }
    if (d.happyT > 0 && d.state !== 'flinch') { T.happy = 1; T.wagA = 0.95; T.wagF = 4.2; T.tailH = Math.max(T.tailH || 0, 0.8); T.mouth = 1; T.tilt = 0; }
    return T;
  }
  const MOOD = {
    ready: ['高く上げて、はやくふる', '前へ向けて、ぴんと立てる', '前を低くして、おしりを上げる（さそうポーズ）', 'わくわく。「あそぼう！」'],
    watch: ['ぴたっと止まる', 'ボールのほうへ向ける', 'ボールのほうへ向きを変える', 'ボールに集中'],
    chase: ['後ろへのばす', '風で後ろへなびく', '体をのばして走る', 'ボールにむちゅう'],
    pick: ['上げてふる', '前へ向ける', '頭を下げて、くわえる', 'やった、つかまえた'],
    ret: ['高く上げてふる', '自然な位置', 'きみのほうへまっすぐ走る', 'とくいげ。見て見て！'],
    drop: ['大きくふる', '前へ向ける', 'きみの前で、頭を下げる', 'うれしい。もう1回！'],
    sit: ['地面の上で、ゆっくりふる', 'きみのほうへ向ける', 'おしりを下ろして、きみを見上げる', '落ち着いて、きみに注目'],
    confused: ['ほとんど動かない', 'ぴんと立てる', '首をかしげる', '「？」 まだ、意味が分からない'],
    stay: ['こきざみに、ふるえる', '前へ向けたまま', '動かず、じっとする', 'がまん、がまん…'],
    stayDone: ['ふりはじめる', '前へ向ける', 'じっとしたまま、きみを見る', 'できた！ ほめてほしい'],
    come: ['上げてふる', '自然な位置', 'きみのほうへ走る', 'よばれて、うれしい'],
    wander: ['自然な高さで、ゆっくりゆれる', '自然な位置', '力をぬいて歩く', 'リラックス。おさんぽ気分'],
    back: ['自然な高さで、ゆっくりゆれる', '自然な位置', 'きみのほうへ歩く', 'そろそろ、もどろうかな'],
    sniff: ['自然な高さで、ゆっくりゆれる', '自然な位置', '鼻を地面に近づける', 'においを調べるのにむちゅう'],
    flinch: ['下げて、足の間に入れる', '後ろへたおす', '体を低くして、かたくなる', 'びっくり。こわい'],
    d_relax: ['自然な高さで、ゆっくりゆれる', '自然な位置', '力がぬけて、やわらかい', 'リラックス'],
    d_bow: ['高く上げて、はやくふる', '前へ向けて立てる', '前足をのばし、おしりを上げる', '「あそぼう！」のさそい'],
    d_fear: ['下げて、足の間に入れる', '後ろへたおす', '体を低くして、かたくなる', 'こわい・きんちょう'],
    happy: ['大きく、はやくふる', '力がぬけている', '体全体をくねらせる', 'ほめられて、うれしい！'],
  };
  function mood() { const d = G.dog; if (G.demoT > 0) return MOOD['d_' + G.demo]; if (d.happyT > 0 && d.state !== 'flinch') return MOOD.happy; return MOOD[d.state] || MOOD.ready; }

  // ---------- 画面 ----------
  const cv = $('smMain'), x = cv.getContext('2d');
  let W = 640, Hh = 360, dpr = 1, ppm = 60, gy = 280, viewW = 10, running = true, visible = true, raf = 0, last = 0, uiAcc = 0;
  const cam = { x: K.XMIN, y: 0 };
  const DR = rng(11), deco = { trees: [], clouds: [], flowers: [], tufts: [], hills: [] };
  for (let i = 0; i < 11; i++) deco.trees.push({ x: -3 + i * 4.3 + DR() * 2, s: 0.8 + DR() * 0.55, k: DR() < 0.4 ? 1 : 0 });
  for (let i = 0; i < 6; i++) deco.clouds.push({ x: DR() * 14, y: 0.08 + DR() * 0.3, s: 0.7 + DR() * 0.7, v: 0.05 + DR() * 0.06 });
  const FL = ['#e5484d', '#f2c200', '#2f6fe0', '#ffffff', '#e5484d', '#f08ab0'];
  for (let i = 0; i < 46; i++) deco.flowers.push({ x: K.XMIN + DR() * (K.FENCE - K.XMIN + 2), d: DR(), c: FL[i % FL.length], s: 0.8 + DR() * 0.5 });
  for (let i = 0; i < 70; i++) deco.tufts.push({ x: K.XMIN + DR() * (K.FENCE - K.XMIN + 3), d: DR(), s: 0.7 + DR() * 0.7 });
  const sx = wx => (wx - cam.x) * ppm, sy = wy => gy - wy * ppm + cam.y;

  function size() {
    const r = cv.getBoundingClientRect(), w = Math.max(200, Math.round(r.width)), h = Math.max(160, Math.round(r.height));
    dpr = Math.min(2, window.devicePixelRatio || 1);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    W = w; Hh = h; ppm = clamp(w / K.VIEWDIV, K.PPMMIN, K.PPMMAX); viewW = w / ppm; gy = Math.round(h * 0.8);
  }
  function camera(dt) {
    const b = G.ball, d = G.dog; let fx = K.XMIN, fy = 0;
    if (b.state === 'fly' || b.state === 'roll' || b.state === 'rest') { fx = lerp(b.x, d.x, 0.25) - viewW * 0.5; if (b.state === 'fly') fy = Math.max(0, b.y * ppm - (gy - 70)); }
    else if (b.state === 'mouth' || b.state === 'held') fx = d.x - viewW * 0.55;
    else if (!G.aim && Math.abs(d.x - K.HOME) > viewW * 0.45) fx = d.x - viewW * 0.6;
    fx = clamp(fx, K.XMIN, Math.max(K.XMIN, K.FENCE + 1.6 - viewW));
    const k = dt === undefined ? 1 : Math.min(1, dt * 4.5); cam.x += (fx - cam.x) * k; cam.y += (fy - cam.y) * (dt === undefined ? 1 : Math.min(1, dt * 6));
  }
  const circ = (cx, cy, r) => { x.beginPath(); x.arc(cx, cy, r, 0, TAU); x.fill(); };
  const seg = (x1, y1, x2, y2) => { x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke(); };

  function drawScene() {
    const t = G.t, cy = cam.y;
    let g = x.createLinearGradient(0, 0, 0, gy); g.addColorStop(0, C('#7cc4f2')); g.addColorStop(1, C('#e3f5fc')); x.fillStyle = g; x.fillRect(0, 0, W, Hh);
    // 太陽・雲
    x.fillStyle = C('#ffe58a', 0.35); circ(W * 0.84, Hh * 0.15 + cy * 0.12, Hh * 0.13); x.fillStyle = C('#ffdc5e'); circ(W * 0.84, Hh * 0.15 + cy * 0.12, Hh * 0.075);
    x.fillStyle = C('#ffffff', 0.92);
    for (const c of deco.clouds) { const span = viewW + 6, px = ((c.x + t * c.v - cam.x * 0.15) % span + span) % span - 3, cx0 = px * ppm, cy0 = Hh * c.y + cy * 0.25, r = 13 * c.s * ppm / 60; circ(cx0, cy0, r); circ(cx0 + r * 1.1, cy0 + r * 0.2, r * 0.8); circ(cx0 - r * 1.1, cy0 + r * 0.25, r * 0.7); circ(cx0 + r * 0.3, cy0 - r * 0.55, r * 0.75); }
    // 遠くのおか
    const hy = gy + cy * 0.6;
    x.fillStyle = C('#b5e0ae'); x.beginPath(); x.moveTo(0, Hh); for (let i = 0; i <= W + 8; i += 8) { const wx = i / ppm + cam.x * 0.3; x.lineTo(i, hy - ppm * (0.75 + 0.42 * Math.sin(wx * 0.42) + 0.2 * Math.sin(wx * 1.1 + 1))); } x.lineTo(W, Hh); x.fill();
    // 木
    for (const tr of deco.trees) {
      const px = (tr.x - cam.x * 0.7) * ppm, by = gy + cy * 0.9 - ppm * 0.08, h = ppm * 1.55 * tr.s; if (px < -90 || px > W + 90) continue;
      x.fillStyle = C('#8a5a3c'); x.fillRect(px - h * 0.07, by - h * 0.7, h * 0.14, h * 0.72);
      x.fillStyle = C(tr.k ? '#3d9a5c' : '#4caf6a'); circ(px, by - h * 0.95, h * 0.42); circ(px - h * 0.3, by - h * 0.72, h * 0.32); circ(px + h * 0.3, by - h * 0.74, h * 0.33);
      x.fillStyle = C(tr.k ? '#4fae6c' : '#67c27f'); circ(px - h * 0.1, by - h * 1.05, h * 0.2);
      if (tr.k) { x.fillStyle = C('#e5484d'); circ(px - h * 0.2, by - h * 0.82, h * 0.045); circ(px + h * 0.18, by - h * 0.95, h * 0.045); circ(px + h * 0.05, by - h * 0.66, h * 0.045); }
    }
    // しばふ
    const g0 = gy + cy - ppm * 0.16;
    g = x.createLinearGradient(0, g0, 0, Hh + cy); g.addColorStop(0, C('#86cf68')); g.addColorStop(1, C('#5fae4b')); x.fillStyle = g; x.fillRect(0, g0, W, Hh - g0 + 2);
    x.fillStyle = C('#99d97c', 0.6); x.fillRect(0, g0, W, 3);
    x.strokeStyle = C('#4f9e42'); x.lineWidth = 1.4; x.lineCap = 'round';
    for (const f of deco.tufts) { const px = sx(f.x); if (px < -10 || px > W + 10) continue; const py = g0 + 6 + f.d * (Hh - gy) * 0.95, h = 5 * f.s * ppm / 60; seg(px, py, px - h * 0.5, py - h); seg(px, py, px + h * 0.1, py - h * 1.2); seg(px, py, px + h * 0.6, py - h * 0.9); }
    for (const f of deco.flowers) { const px = sx(f.x); if (px < -10 || px > W + 10) continue; const py = g0 + 8 + f.d * (Hh - gy) * 0.9, r = 2.6 * f.s * ppm / 60; x.strokeStyle = C('#3f8f3a'); x.lineWidth = 1.3; seg(px, py, px, py - r * 3); x.fillStyle = C(f.c); for (let i = 0; i < 5; i++) circ(px + Math.cos(i * TAU / 5) * r, py - r * 3 + Math.sin(i * TAU / 5) * r, r * 0.8); x.fillStyle = C('#f7d44a'); circ(px, py - r * 3, r * 0.55); }
    // きょりのふだ
    x.textAlign = 'center'; x.textBaseline = 'middle';
    for (let m = 5; m < K.FENCE; m += 5) { const px = sx(K.HX + m); if (px < -30 || px > W + 30) continue; const py = gy + cy - ppm * 0.1, w = ppm * 0.56, h = ppm * 0.3; x.fillStyle = C('#9a6f45'); x.fillRect(px - 2, py - ppm * 0.6, 4, ppm * 0.6); x.fillStyle = C('#f5e6c8'); x.fillRect(px - w / 2, py - ppm * 0.6 - h, w, h); x.strokeStyle = C('#9a6f45'); x.lineWidth = 1.5; x.strokeRect(px - w / 2, py - ppm * 0.6 - h, w, h); x.fillStyle = C('#5b4326'); x.font = '800 ' + Math.round(ppm * 0.19) + 'px ' + FONT; x.fillText(m + 'm', px, py - ppm * 0.6 - h / 2 + 1); }
    // さく
    const fx = sx(K.FENCE + 0.25); if (fx < W + 60) { x.strokeStyle = C('#c9b58f'); x.lineWidth = ppm * 0.07; for (let i = 0; i < 5; i++) seg(fx + i * ppm * 0.3, gy + cy, fx + i * ppm * 0.3, gy + cy - ppm * 1.1); x.lineWidth = ppm * 0.06; seg(fx - 4, gy + cy - ppm * 0.4, fx + ppm * 1.3, gy + cy - ppm * 0.4); seg(fx - 4, gy + cy - ppm * 0.85, fx + ppm * 1.3, gy + cy - ppm * 0.85); }
  }
  function handPos() {
    const a = G.aim, dt = G.t - G.throwT;
    if (a) return [K.HX - 0.22 * a.pow * Math.cos(a.ang * RAD), K.H0 - 0.18 * a.pow * Math.sin(a.ang * RAD) + 0.05];
    if (dt < 0.3) { const k = dt / 0.3, an = G.st.lastA * RAD; return [K.HX + 0.2 * Math.sin(k * Math.PI) * Math.cos(an), K.H0 + 0.25 * Math.sin(k * Math.PI) * Math.sin(an)]; }
    return [K.HX, K.H0];
  }
  function drawPerson() {
    const px = sx(0), py = gy + cam.y - ppm * 0.02, m = ppm, hp = handPos(), hx = sx(hp[0]), hyy = sy(hp[1]);
    x.lineCap = 'round'; x.fillStyle = 'rgba(0,0,0,.15)'; x.beginPath(); x.ellipse(px, py + 2, m * 0.3, m * 0.06, 0, 0, TAU); x.fill();
    x.strokeStyle = C('#3b5b8c'); x.lineWidth = m * 0.14; seg(px - m * 0.07, py - m * 0.58, px - m * 0.1, py - m * 0.07); seg(px + m * 0.07, py - m * 0.58, px + m * 0.1, py - m * 0.07);
    x.strokeStyle = C('#f4f1ea'); x.lineWidth = m * 0.12; seg(px - m * 0.09, py - m * 0.03, px + m * 0.0, py - m * 0.03); seg(px + m * 0.1, py - m * 0.03, px + m * 0.2, py - m * 0.03);
    x.strokeStyle = C('#2fa39a'); x.lineWidth = m * 0.32; seg(px, py - m * 0.66, px, py - m * 0.95);
    x.strokeStyle = C('#f2c9a0'); x.lineWidth = m * 0.09; seg(px + m * 0.04, py - m * 1.0, hx, hyy);
    x.fillStyle = C('#f2c9a0'); circ(px + m * 0.03, py - m * 1.27, m * 0.17);
    x.fillStyle = C('#4a3a2e'); x.beginPath(); x.arc(px + m * 0.02, py - m * 1.3, m * 0.175, Math.PI * 0.95, Math.PI * 2.05); x.fill();
    x.fillStyle = C('#2b2523'); circ(px + m * 0.12, py - m * 1.26, m * 0.02);
  }
  function drawBallAt(px, py, r, spin) {
    const col = BALLS[G.ballCol][0];
    x.fillStyle = C(col); circ(px, py, r); x.strokeStyle = C(shade(col, 0.55)); x.lineWidth = Math.max(1, r * 0.2); x.beginPath(); x.arc(px, py, r * 0.62, spin, spin + 1.9); x.stroke(); x.beginPath(); x.arc(px, py, r * 0.62, spin + Math.PI, spin + Math.PI + 1.9); x.stroke();
    x.strokeStyle = C(shade(col, -0.3)); x.lineWidth = 1; x.beginPath(); x.arc(px, py, r, 0, TAU); x.stroke();
  }
  function drawBall() {
    const b = G.ball, r = K.BR * ppm; if (b.state === 'mouth' || b.state === 'held') return;
    if (b.state === 'hand') { const hp = handPos(); drawBallAt(sx(hp[0]), sy(hp[1]) - r * 0.5, r, 0); return; }
    const px = sx(b.x), gyy = gy + cam.y + ppm * 0.05; x.fillStyle = 'rgba(0,0,0,' + (0.2 / (1 + b.y * 0.5)).toFixed(3) + ')'; x.beginPath(); x.ellipse(px, gyy, r * (1 + b.y * 0.12), r * 0.32, 0, 0, TAU); x.fill();
    drawBallAt(px, sy(b.y) - r + ppm * 0.05, r, b.spin);
  }
  function ik(ax, ay, bx, by, l1, l2, s) {
    let dx = bx - ax, dy = by - ay, dd = Math.hypot(dx, dy); const mx = l1 + l2 - 1e-3; if (dd > mx) { dx *= mx / dd; dy *= mx / dd; dd = mx; } if (dd < 1e-3) dd = 1e-3;
    const a = Math.atan2(dy, dx), q = Math.acos(clamp((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1)) * s; return [ax + Math.cos(a + q) * l1, ay + Math.sin(a + q) * l1, ax + dx, ay + dy];
  }
  function drawDog() {
    const d = G.dog, p = d.pose, L = LOOK, u = ppm * K.BODY * SIZES[L.size], px = sx(d.x), py = gy + cam.y + ppm * 0.07, t = G.t;
    const coat = L.coat, dark = shade(coat, -0.2), far = shade(coat, -0.33), lite = shade(coat, 0.3), white = '#fbf8f1', socks = L.pat === 'socks';
    const patch = lum(coat) > 0.55 ? '#4e3b30' : '#f6f1e7';
    const run = p.run, ph = d.ph, bob = 0.045 * run * Math.sin(ph * TAU * 2) + 0.01 * Math.sin(t * 2.3);
    const LEG = 0.6, B1 = 0.275, B2 = 0.275;
    const hipX = -0.4 + 0.07 * p.sit, hipY = LEG * (1 - 0.6 * p.sit - 0.3 * p.crouch) + bob;
    const shX = 0.38 - 0.04 * p.sit, shY = LEG * (1 - 0.52 * p.bow - 0.34 * p.crouch + 0.04 * p.sit) + bob * 0.7 + 0.03 * run * Math.sin(ph * TAU + 1);
    x.fillStyle = 'rgba(0,0,0,.17)'; x.beginPath(); x.ellipse(px, py + 2, u * 0.66, u * 0.085, 0, 0, TAU); x.fill();
    x.save(); x.translate(px, py); x.scale(d.dir * u, -u); x.lineCap = 'round'; x.lineJoin = 'round';
    const As = 0.3 * run + 0.11 * p.walk, lift = 0.17 * run + 0.06 * p.walk;
    const hindFoot = phs => { const th = (ph + phs) * TAU; return [lerp(hipX - 0.02 + As * Math.cos(th), hipX + 0.27, p.sit), lerp(Math.max(0, -Math.sin(th)) * lift, 0, p.sit)]; };
    const frontFoot = phs => { const th = (ph + phs) * TAU; return [lerp(shX + 0.03 + As * Math.cos(th), shX + 0.33, p.bow), lerp(Math.max(0, -Math.sin(th)) * lift, 0, p.bow)]; };
    const leg = (rx, ry, f, s, col, w) => { const j = ik(rx, ry, f[0], f[1] + 0.045, B1, B2, s); x.strokeStyle = C(col); x.lineWidth = w; x.beginPath(); x.moveTo(rx, ry); x.lineTo(j[0], j[1]); x.lineTo(j[2], j[3]); x.stroke(); const pc = socks ? white : col; if (socks) { x.strokeStyle = C(white); x.beginPath(); x.moveTo(lerp(j[0], j[2], 0.45), lerp(j[1], j[3], 0.45)); x.lineTo(j[2], j[3]); x.stroke(); } x.fillStyle = C(pc); x.beginPath(); x.ellipse(j[2] + 0.035, j[3] - 0.005, 0.075, 0.05, 0, 0, TAU); x.fill(); };
    const gal = run > 0.2;
    // むこうがわの足
    leg(hipX + 0.03, hipY - 0.05, hindFoot(gal ? 0.56 : 0.5), 1, far, 0.105); leg(shX - 0.02, shY - 0.08, frontFoot(gal ? 0.1 : 0.0), -1, far, 0.1);
    // しっぽ
    { const sitT = p.sit; let ang = (p.tailH >= 0 ? 200 - 85 * p.tailH : 200 - 70 * p.tailH); ang = lerp(ang, 188, sitT * 0.8);
      const nS = 6, type = L.tail, len = (type === 'fusa' ? 0.56 : type === 'maki' ? 0.46 : 0.52) / nS, w0 = type === 'fusa' ? 0.17 : type === 'maki' ? 0.105 : 0.085, w1 = type === 'fusa' ? 0.1 : type === 'maki' ? 0.075 : 0.04;
      const curl = type === 'maki' ? -31 * clamp(p.tailH + 0.55, 0, 1) * (1 - sitT * 0.5) : (p.tailH < 0 ? 17 * -p.tailH : -5 * Math.max(0, p.tailH));
      let tx = hipX - 0.17, ty = hipY + 0.09 - 0.1 * sitT, a = ang;
      for (let i = 0; i < nS; i++) { a += curl + p.wagA * 34 * Math.sin(d.wagPh * TAU - i * 0.55) * (i + 1) / nS; const nx = tx + Math.cos(a * RAD) * len, ny = Math.max(0.03, ty + Math.sin(a * RAD) * len); x.strokeStyle = C(socks && i >= nS - 2 ? white : (type === 'fusa' && i > 0 ? lite : coat)); x.lineWidth = lerp(w0, w1, i / (nS - 1)); seg(tx, ty, nx, ny); tx = nx; ty = ny; } }
    // 体
    x.strokeStyle = C(coat); x.lineWidth = 0.4; seg(hipX, hipY, shX, shY); x.fillStyle = C(coat); circ(hipX - 0.01, hipY - 0.01 - 0.03 * p.sit, 0.215 + 0.03 * p.sit); circ(shX, shY, 0.228);
    x.strokeStyle = C(lite); x.lineWidth = 0.13; seg(hipX + 0.1, hipY - 0.13, shX - 0.06, shY - 0.14);
    if (L.pat === 'buchi') { x.fillStyle = C(patch); const sp = [[0.22, 0.07, 0.1], [0.52, -0.02, 0.075], [0.75, 0.08, 0.09], [0.4, 0.12, 0.05], [0.92, -0.06, 0.055], [0.06, -0.04, 0.06]]; for (const s of sp) { x.beginPath(); x.ellipse(lerp(hipX, shX, s[0]), lerp(hipY, shY, s[0]) + s[1], s[2] * 1.2, s[2], 0.3, 0, TAU); x.fill(); } }
    if (socks) { x.fillStyle = C(white); x.beginPath(); x.ellipse(shX + 0.1, shY - 0.07, 0.11, 0.15, -0.4, 0, TAU); x.fill(); }
    // てまえの足
    leg(hipX + 0.03, hipY - 0.05, hindFoot(gal ? 0.46 : 0.0), 1, dark, 0.118); leg(shX - 0.02, shY - 0.08, frontFoot(gal ? 0.0 : 0.5), -1, dark, 0.11);
    // 首・頭
    const na = (52 - 26 * run - 86 * p.sniff + 10 * p.sit - 16 * p.bow - 44 * p.crouch + 9 * p.headA) * RAD, nx0 = shX + 0.07, ny0 = shY + 0.08, hx = nx0 + Math.cos(na) * 0.33, hy = Math.max(0.2, ny0 + Math.sin(na) * 0.33);
    x.strokeStyle = C(coat); x.lineWidth = 0.215; seg(nx0, ny0, hx, hy);
    x.strokeStyle = C('#1f9fa6'); x.lineWidth = 0.055; { const cx0 = lerp(nx0, hx, 0.42), cy0 = lerp(ny0, hy, 0.42), ox = -Math.sin(na) * 0.11, oy = Math.cos(na) * 0.11; seg(cx0 - ox, cy0 - oy, cx0 + ox, cy0 + oy); x.fillStyle = C('#f2c200'); circ(cx0 - ox * 1.05, cy0 - oy * 1.05, 0.03); }
    d.head = [px + d.dir * u * hx, py - u * hy];
    const ha = p.headA * 0.45 - p.sniff * 0.8 - p.crouch * 0.2 + p.bow * 0.15;
    x.save(); x.translate(hx, hy); x.rotate(ha + p.tilt * 0.42 * (1 + 0.12 * Math.sin(t * 3)));
    const ear = (col, off) => {
      x.fillStyle = C(col); const es = p.earS;
      if (L.ears === 'tare') { x.save(); x.translate(-0.05 + off, 0.115 + 0.02 * Math.max(0, es)); x.rotate((es >= 0 ? -0.3 * es : -0.5 * es) + 0.22 * run * Math.sin(ph * TAU * 2) - 0.5 * p.sniff); x.beginPath(); x.moveTo(-0.06, 0.02); x.quadraticCurveTo(0.09, 0.05, 0.06, -0.06); x.quadraticCurveTo(0.03, -0.27, -0.06, -0.26); x.quadraticCurveTo(-0.13, -0.2, -0.06, 0.02); x.fill(); x.restore(); }
      else { x.save(); x.translate(-0.04 + off, 0.12); x.rotate(es >= 0 ? -0.2 * es : -1.25 * es); const h = L.ears === 'han' ? 0.17 : 0.25; x.beginPath(); x.moveTo(-0.085, 0); x.lineTo(0.075, 0.02); x.lineTo(0.01, h); x.closePath(); x.fill(); if (L.ears === 'han') { x.fillStyle = C(shade(col, -0.15)); x.beginPath(); x.moveTo(-0.03, h * 0.72); x.lineTo(0.045, h * 0.62); x.lineTo(0.11, h * 0.36); x.closePath(); x.fill(); } else { x.fillStyle = C(shade(col, 0.35)); x.beginPath(); x.moveTo(-0.035, 0.03); x.lineTo(0.035, 0.04); x.lineTo(0.008, h * 0.7); x.closePath(); x.fill(); } x.restore(); }
    };
    ear(far, 0.06);
    x.fillStyle = C(coat); circ(0, 0, 0.172);
    const muz = socks ? white : lite; x.strokeStyle = C(muz); x.lineWidth = 0.15; seg(0.11, -0.035, 0.29, -0.045);
    const carry = G.ball.state === 'mouth' || G.ball.state === 'held';
    if (p.mouth > 0.06 || carry) { const op = carry ? 0.55 : p.mouth; x.save(); x.translate(0.1, -0.095); x.rotate(-op * 0.5); if (op > 0.45 && !carry) { x.strokeStyle = C('#f08aa0'); x.lineWidth = 0.055; seg(0.07, 0.012, 0.165, -0.012 - 0.022 * Math.sin(t * 9)); } x.strokeStyle = C(shade(muz, -0.12)); x.lineWidth = 0.062; seg(0, 0, 0.165, 0); x.restore(); }
    if (carry) { const r = K.BR * ppm / u; x.restore(); x.restore(); const bx = px + d.dir * u * (hx + Math.cos(ha) * 0.33 + Math.sin(ha) * 0.08), by = py - u * (hy + Math.sin(ha) * 0.33 - Math.cos(ha) * 0.1); drawBallAt(bx, by, r * u, 0); x.save(); x.translate(px, py); x.scale(d.dir * u, -u); x.lineCap = 'round'; x.save(); x.translate(hx, hy); x.rotate(ha + p.tilt * 0.42); }
    x.fillStyle = C('#2b2523'); circ(0.372, -0.02, 0.044);
    // 目
    if (p.scared > 0.5) { x.fillStyle = C('#ffffff'); circ(0.075, 0.045, 0.05); x.fillStyle = C('#2b2523'); circ(0.088, 0.04, 0.027); }
    else if (p.happy > 0.5 || d.blink < 0) { x.strokeStyle = C('#2b2523'); x.lineWidth = 0.024; x.beginPath(); x.arc(0.075, 0.03, 0.036, 0.12 * Math.PI, 0.88 * Math.PI); x.stroke(); }
    else { x.fillStyle = C('#2b2523'); circ(0.075, 0.045, 0.032); x.fillStyle = C('#ffffff'); circ(0.086, 0.057, 0.011); }
    ear(dark, 0);
    x.restore(); x.restore();
    // ふきだし・しるし
    const hs = d.head, fs = Math.round(clamp(ppm * 0.26, 12, 18));
    x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '800 ' + fs + 'px ' + FONT;
    const bubble = (txt, col) => { const w = x.measureText(txt).width + 14, bx = clamp(hs[0], w / 2 + 4, W - w / 2 - 4), by = Math.max(fs, hs[1] - u * 0.5 - fs); x.fillStyle = 'rgba(255,255,255,.94)'; x.beginPath(); if (x.roundRect) x.roundRect(bx - w / 2, by - fs * 0.8, w, fs * 1.6, fs * 0.8); else x.rect(bx - w / 2, by - fs * 0.8, w, fs * 1.6); x.fill(); x.fillStyle = col || '#3a2a12'; x.fillText(txt, bx, by + 1); };
    if (G.demoT > 0) bubble({ relax: 'リラックス', bow: 'あそぼう！', fear: 'こわい…' }[G.demo]);
    else if (d.state === 'confused') bubble('？');
    else if (d.state === 'sniff') bubble('クンクン');
    else if (d.state === 'flinch') bubble('！', '#c0392b');
    if (d.state === 'stay') { const r = fs * 0.95, cx0 = clamp(hs[0], r + 4, W - r - 4), cy0 = Math.max(r + 4, hs[1] - u * 0.5 - r); x.lineWidth = 5; x.strokeStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.arc(cx0, cy0, r, 0, TAU); x.stroke(); x.strokeStyle = '#e8590c'; x.beginPath(); x.arc(cx0, cy0, r, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(d.st / d.stayH, 0, 1)); x.stroke(); x.fillStyle = '#3a2a12'; x.font = '800 ' + Math.round(fs * 0.7) + 'px ' + FONT; x.fillText('まて', cx0, cy0 + 1); }
    if (G.act) { const el = G.t - G.act.t, k = clamp(1 - el / K.T2, 0, 1), w = Math.max(70, u * 1.5), bx = clamp(hs[0] - w / 2, 4, W - w - 4), by = Math.max(18, hs[1] - u * 0.5 - fs * 1.2); x.fillStyle = 'rgba(255,255,255,.9)'; x.fillRect(bx - 2, by - 2, w + 4, 12); x.fillStyle = el <= K.T1 ? '#2e9e44' : '#e0a400'; x.fillRect(bx, by, w * k, 8); x.fillStyle = '#fff'; x.strokeStyle = 'rgba(0,0,0,.55)'; x.lineWidth = 3; x.font = '800 ' + Math.round(fs * 0.8) + 'px ' + FONT; const s = el <= K.T1 ? 'いま、ほめどき！' : 'ほめどき（のこり）'; x.strokeText(s, bx + w / 2, by - fs * 0.6); x.fillText(s, bx + w / 2, by - fs * 0.6); }
  }
  function heart(px, py, s) { x.beginPath(); x.moveTo(px, py + s * 0.35); x.bezierCurveTo(px - s, py - s * 0.3, px - s * 0.45, py - s, px, py - s * 0.4); x.bezierCurveTo(px + s * 0.45, py - s, px + s, py - s * 0.3, px, py + s * 0.35); x.fill(); }
  function star(px, py, s) { x.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? s * 0.45 : s, a = -Math.PI / 2 + i * Math.PI / 5; x.lineTo(px + Math.cos(a) * r, py + Math.sin(a) * r); } x.closePath(); x.fill(); }
  function drawFx() {
    for (const q of G.parts) { const k = 1 - q.t / q.life, px = sx(q.x), py = sy(q.y), s = ppm * 0.11 * (0.6 + k * 0.6); x.globalAlpha = clamp(k * 1.6, 0, 1); if (q.kind === 'heart') { x.fillStyle = C('#ff6b8b'); heart(px, py, s); } else { x.fillStyle = C('#ffd43b'); star(px, py, s * 1.1); } }
    x.globalAlpha = 1; x.textAlign = 'center'; x.textBaseline = 'middle';
    for (const o of G.pops) { const k = o.t / 1.5, fs = Math.round(clamp(ppm * 0.27, 13, 19)); x.font = '800 ' + fs + 'px ' + FONT; const w = x.measureText(o.txt).width, px = clamp(sx(o.x), w / 2 + 6, W - w / 2 - 6), py = Math.max(fs, sy(o.y) - k * 26); x.globalAlpha = clamp((1 - k) * 2.2, 0, 1); x.lineWidth = 4; x.strokeStyle = 'rgba(40,30,10,.75)'; x.strokeText(o.txt, px, py); x.fillStyle = o.col; x.fillText(o.txt, px, py); }
    x.globalAlpha = 1;
    // ねらい
    const a = G.aim; if (a && G.ball.state === 'hand') {
      const an = a.ang * RAD, v = a.v, vx = v * Math.cos(an), vy = v * Math.sin(an); x.fillStyle = 'rgba(255,255,255,.95)';
      for (let i = 1; i <= 9; i++) { const tt = K.PREV * i / 9, wx = K.HX + vx * tt, wy = K.H0 + vy * tt - 0.5 * K.G * tt * tt; if (wy < 0) break; circ(sx(wx), sy(wy), 3.2 - i * 0.18); }
      const hx0 = sx(K.HX), hy0 = sy(K.H0), ln = 26 + a.pow * 60, ex = hx0 + Math.cos(an) * ln, ey = hy0 - Math.sin(an) * ln; x.strokeStyle = '#e8590c'; x.lineWidth = 4; x.lineCap = 'round'; seg(hx0, hy0, ex, ey); x.fillStyle = '#e8590c'; x.beginPath(); x.moveTo(ex + Math.cos(an) * 9, ey - Math.sin(an) * 9); x.lineTo(ex + Math.cos(an + 2.4) * 8, ey - Math.sin(an + 2.4) * 8); x.lineTo(ex + Math.cos(an - 2.4) * 8, ey - Math.sin(an - 2.4) * 8); x.fill();
      const s = v.toFixed(1) + ' m/秒・' + Math.round(a.ang) + '°'; x.font = '800 13px ' + FONT; x.lineWidth = 4; x.strokeStyle = 'rgba(255,255,255,.9)'; const tx = clamp(hx0 + 62, 70, W - 60), ty = Math.max(14, hy0 - ln - 6); x.strokeText(s, tx, ty); x.fillStyle = '#7a3d06'; x.fillText(s, tx, ty);
    }
    // 小さな地図
    const mx0 = 14, mx1 = W - 14, my = Hh - 12, mp = wx => lerp(mx0, mx1, clamp((wx - K.XMIN) / (K.FENCE - K.XMIN), 0, 1));
    x.fillStyle = 'rgba(255,255,255,.55)'; x.fillRect(mx0 - 6, my - 8, mx1 - mx0 + 12, 16); x.strokeStyle = 'rgba(40,60,40,.7)'; x.lineWidth = 2; seg(mx0, my, mx1, my);
    x.font = '700 9px ' + FONT; x.fillStyle = 'rgba(40,60,40,.85)'; for (let m = 0; m <= 30; m += 10) { const px = mp(K.HX + m); x.fillRect(px - 0.5, my - 4, 1, 8); }
    x.fillStyle = C('#2fa39a'); x.fillRect(mp(0) - 3, my - 6, 6, 12); x.fillStyle = C(LOOK.coat); x.strokeStyle = '#3a2a12'; x.lineWidth = 1.2; x.beginPath(); x.arc(mp(G.dog.x), my, 5, 0, TAU); x.fill(); x.stroke();
    const b = G.ball; if (b.state !== 'hand') { x.fillStyle = C(BALLS[G.ballCol][0]); x.beginPath(); x.arc(mp(b.x), my - (b.state === 'fly' ? 3 : 0), 3.4, 0, TAU); x.fill(); x.stroke(); }
    if (dogView) { x.font = '800 12px ' + FONT; x.textAlign = 'right'; x.lineWidth = 3; x.strokeStyle = 'rgba(0,0,0,.5)'; x.fillStyle = '#fff'; x.strokeText('犬の見え方（めやす）', W - 10, Hh - 30); x.fillText('犬の見え方（めやす）', W - 10, Hh - 30); }
  }
  function draw() {
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.globalAlpha = 1; drawScene(); drawPerson();
    drawDog(); drawBall(); drawFx();
  }

  // ---------- 表示 ----------
  const pct = v => Math.round(v * 100) + '%';
  function ui() {
    const st = G.st, b = G.ball, lv = G.lv;
    const flying = b.state === 'fly' && !b.landed;
    $('smDL').textContent = flying ? 'いまのきょり' : (b.caught && st.last !== null && b.state !== 'fly' ? 'キャッチした所' : 'とんだきょり');
    $('smD').textContent = flying ? (b.x - K.HX).toFixed(1) + 'm' : (st.last === null ? '—' : st.last.toFixed(1) + 'm');
    $('smDS').textContent = st.fetch || b.state !== 'hand' ? st.lastV.toFixed(1) + ' m/秒・' + Math.round(st.lastA) + '°でなげた' : 'ボールをなげてみよう';
    $('rF').textContent = st.fetch + '回'; $('rFS').textContent = 'ナイスキャッチ ' + st.nice + '回'; $('rB').textContent = st.best > 0 ? st.best.toFixed(1) + 'm' : '—';
    $('rP').textContent = st.praise + '回'; $('rPS').textContent = 'ぴったり ' + st.good + '回（' + K.T1 + '秒以内）';
    let n = 0; for (const [c, id] of [['sit', 'Sit'], ['stay', 'Stay'], ['come', 'Come']]) { const v = lv[c]; if (v >= K.LDONE) n++; $('l' + id).style.width = pct(v); $('e' + id).textContent = pct(v) + (v >= K.LDONE ? ' おぼえた！' : ''); }
    $('rL').textContent = n + '／3';
    const m = mood(); $('mT').textContent = m[0]; $('mE').textContent = m[1]; $('mB').textContent = m[2]; $('mK').textContent = m[3];
    $('smThrow').disabled = b.state !== 'hand';
  }
  function frame(ts) {
    raf = 0; if (!running || !visible) return;
    const real = Math.min(0.25, Math.max(0.001, (ts - last) / 1000)); last = ts; let left = Math.min(real, 1 / 20);
    while (left > 1e-4) { const h = Math.min(left, 1 / 60); step(h); left -= h; }
    camera(real); draw(); uiAcc += real; if (uiAcc > 0.15) { uiAcc = 0; ui(); }
    raf = requestAnimationFrame(frame);
  }
  function start() { if (!raf && running && visible) { last = performance.now(); raf = requestAnimationFrame(frame); } }
  document.addEventListener('visibilitychange', () => { visible = !document.hidden; if (visible) start(); });
  if ('IntersectionObserver' in window) { let inView = true; new IntersectionObserver(es => { inView = es[0].isIntersecting; visible = inView && !document.hidden; if (visible) start(); }).observe(cv); }

  // ---------- そうさ ----------
  const pos = e => { const r = cv.getBoundingClientRect(); return [clamp(e.clientX - r.left, 0, r.width), clamp(e.clientY - r.top, 0, r.height)]; };
  function aimFrom(dx, dy) { const len = Math.hypot(dx, dy), pow = clamp(len / (Math.min(W, Hh) * 0.6), 0, 1); return { pow, v: K.VMIN + (K.VMAX - K.VMIN) * pow, ang: clamp(Math.atan2(dy, Math.max(dx, 1e-3)) / RAD, K.AMIN, K.AMAX) }; }
  let down = null;
  cv.addEventListener('pointerdown', e => { const p = pos(e); down = { x: p[0], y: p[1], moved: false }; try { cv.setPointerCapture(e.pointerId); } catch (_) {} e.preventDefault(); });
  cv.addEventListener('pointermove', e => {
    if (!down) return; const p = pos(e), dx = p[0] - down.x, dy = down.y - p[1];
    if (!down.moved && Math.hypot(dx, dy) > 9) down.moved = true;
    if (down.moved && G.ball.state === 'hand') { G.aim = aimFrom(dx, dy); G.demoT = 0; }
  });
  function up(e, cancel) {
    if (!down) return; const d0 = down; down = null; const a = G.aim; G.aim = null;
    if (cancel) return;
    if (d0.moved) {
      if (G.ball.state !== 'hand') { msg('ボールがもどってきてから、なげよう。'); return; }
      if (!a || a.pow < 0.06) { msg('もう少し長く、右ななめ上へすべらせてみよう。'); return; }
      throwBall(a.v, a.ang); setSliders(a.v, a.ang); ui(); return;
    }
    const h = G.dog.head, u = ppm * K.BODY * SIZES[LOOK.size]; if (Math.hypot(d0.x - sx(G.dog.x), d0.y - (gy + cam.y - u * 0.45)) < u * 0.85 || Math.hypot(d0.x - h[0], d0.y - h[1]) < u * 0.5) { touchDog(); ui(); }
    else if (G.ball.state === 'hand') msg('右ななめ上へ指をすべらせて、はなすと、ボールをなげられます。');
  }
  cv.addEventListener('pointerup', e => up(e, false)); cv.addEventListener('pointercancel', e => up(e, true));
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('smThrow').click(); } });

  const sV = $('sV'), sA = $('sA'); sV.min = K.VMIN; sV.max = K.VMAX; sA.min = K.AMIN; sA.max = K.AMAX;
  function setSliders(v, a) { sV.value = v; sA.value = a; $('vV').textContent = (+v).toFixed(1) + ' m/秒'; $('vA').textContent = Math.round(a) + '°'; }
  sV.addEventListener('input', () => setSliders(+sV.value, +sA.value)); sA.addEventListener('input', () => setSliders(+sV.value, +sA.value));
  $('smThrow').addEventListener('click', () => { if (!throwBall(+sV.value, +sA.value)) msg('ボールがもどってきてから、なげよう。'); ui(); });
  $('cSit').addEventListener('click', () => { command('sit'); ui(); }); $('cStay').addEventListener('click', () => { command('stay'); ui(); }); $('cCome').addEventListener('click', () => { command('come'); ui(); });
  $('cPraise').addEventListener('click', () => { praise(); ui(); });
  function setDogView(v) { dogView = !!v; for (const id of ['smDog', 'smDog2']) { const b = $(id); b.classList.toggle('on', dogView); b.setAttribute('aria-pressed', String(dogView)); } $('smDog').textContent = dogView ? '👀 人の見え方にもどす' : '🐶 犬の見え方'; $('smDog2').textContent = dogView ? '👀 人の見え方にもどす' : '🐶 犬の見え方にする';
    msg(dogView ? '犬の見え方に近い色にしました。' + BALLS[G.ballCol][1] + 'いボールは、しばふの上で' + (G.ballCol === 'red' ? '見つけにくくなります。' : '見つけやすいままです。') + '（色の計算は、このページのめやす）' : '人の見え方にもどしました。'); if (!running) draw(); }
  $('smDog').addEventListener('click', () => setDogView(!dogView));
  $('smDog2').addEventListener('click', () => { setDogView(!dogView); if (dogView) $('smWrap').scrollIntoView({ block: 'center', behavior: 'smooth' }); });
  function setBall(c) { if (!BALLS[c]) return; G.ballCol = c; document.querySelectorAll('[data-ball]').forEach(b => b.classList.toggle('on', b.dataset.ball === c)); }
  document.querySelectorAll('[data-ball]').forEach(b => b.addEventListener('click', () => { setBall(b.dataset.ball); msg('ボールを' + BALLS[G.ballCol][1] + '色にしました。「犬の見え方」で、しばふの上での目立ち方をくらべてみよう。'); }));
  document.querySelectorAll('[data-pose]').forEach(b => b.addEventListener('click', () => { const d = G.dog; if (BUSY[d.state] || d.state === 'come') { msg('走っているとちゅうです。もどってきてから、おしてみよう。'); return; } G.demo = b.dataset.pose; G.demoT = 3.2; d.idle = 0;
    msg({ relax: 'リラックス：体の力がぬけて、やわらかい。しっぽは自然な高さでゆれ、口もとはゆるんでいます。', bow: 'あそぼう（プレイバウ）：前足をのばして胸を低くし、おしりを上げます。あそびにさそうときに、よく見られます。', fear: 'こわい・きんちょう：体を低くかたくして、耳を後ろへたおし、しっぽを足の間に入れます。こんなときは、さわりません。' }[G.demo]); ui(); }));
  // 犬をつくる
  const coatBox = $('smCoats'); for (const [nm, hex] of COATS) { const b = document.createElement('button'); b.type = 'button'; b.className = 'sw'; b.dataset.k = 'coat'; b.dataset.v = hex; b.innerHTML = '<i style="background:' + hex + '"></i>' + nm; coatBox.appendChild(b); }
  function setLook(o) { for (const k in o) if (k in LOOK && (k === 'coat' ? COATS.some(c => c[1] === o[k]) : LABEL[k] && LABEL[k][o[k]])) LOOK[k] = o[k]; document.querySelectorAll('[data-k]').forEach(b => { const on = LOOK[b.dataset.k] === b.dataset.v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }); if (!running) draw(); }
  document.querySelectorAll('[data-k]').forEach(b => b.addEventListener('click', () => setLook({ [b.dataset.k]: b.dataset.v })));
  const pick = a => a[Math.floor(Math.random() * a.length)];
  document.querySelectorAll('[data-pre]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.pre; setLook(k === 'rand' ? { size: pick(['s', 'm', 'l']), ears: pick(['tachi', 'tare', 'han']), tail: pick(['maki', 'sugu', 'fusa']), coat: pick(COATS)[1], pat: pick(['none', 'socks', 'buchi']) } : PRESET[k]); msg('犬の見た目を変えました：' + lookText() + '。'); }));
  const lookText = () => LABEL.size[LOOK.size] + '・' + LABEL.ears[LOOK.ears] + '・' + LABEL.tail[LOOK.tail] + '・' + COATS.find(c => c[1] === LOOK.coat)[0] + '色';
  // 音の高さ
  const hzOf = v => HZ[0] * Math.pow(HZ[1] / HZ[0], v / 1000), hzRound = hz => hz < 1000 ? Math.round(hz) : Math.round(hz / 100) * 100;
  function hzUi() { const hz = hzRound(hzOf(+$('sHz').value)), h = hear(hz); $('vHz').textContent = hz.toLocaleString('ja-JP') + ' Hz'; const a = $('hH'), b = $('hD'); a.textContent = '人：' + (h.human ? '聞こえる' : '聞こえない'); a.className = h.human ? 'y' : ''; b.textContent = '犬：' + (h.dog ? '聞こえる' : '聞こえない'); b.className = h.dog ? 'y' : ''; return hz; }
  $('sHz').addEventListener('input', hzUi);

  // ---------- シェア ----------
  const shareText = () => { const st = G.st, lv = G.lv; return '犬と' + st.fetch + '回ボールあそび' + (st.best > 0 ? '・いちばん遠くは' + st.best.toFixed(1) + 'm' : '') + '。おぼえた度：おすわり' + pct(lv.sit) + '・まて' + pct(lv.stay) + '・おいで' + pct(lv.come) + '（' + lookText() + 'の犬）｜犬とあそぼうシミュレーター'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); camera(); draw(); }, 120); });
  reset(); size(); camera(); setSliders(K.V0, K.A0); setLook({}); setBall('red'); hzUi(); ui(); draw(); start();

  // ---------- テスト用 ----------
  const r4 = v => v === null || v === undefined ? null : +(+v).toFixed(4);
  function runFor(sec) { const n = Math.round((sec || 0) * 60); for (let i = 0; i < n; i++) step(1 / 60); camera(); ui(); draw(); }
  window.__t = {
    K, S,
    range: (v, deg) => r4(rangeOf(v, deg)), praiseQ: d => r4(praiseQ(d)), gain: d => r4(gainOf(d)), obeyP: L => r4(obeyP(L)), hold: L => r4(holdOf(L)),
    hear: hz => hear(hz), dogRGB: (r, g, b) => dogRGB(r, g, b), color: hex => C(hex),
    seed(s) { reset(s); setSliders(K.V0, K.A0); camera(); ui(); draw(); return this.s; },
    pause(v) { running = !v; if (running) start(); return running; },
    run(sec) { runFor(sec); return this.s; },
    throw(v, deg) { const ok = throwBall(v === undefined ? K.V0 : v, deg === undefined ? K.A0 : deg); if (ok) setSliders(G.st.lastV, G.st.lastA); ui(); return ok ? r4(rangeOf(G.st.lastV, G.st.lastA)) : false; },
    fetch(v, deg) { const r = this.throw(v, deg); let i = 0; while ((G.ball.state !== 'hand' || G.dog.state !== 'ready') && i++ < 3600) step(1 / 60); camera(); ui(); draw(); return { range: r, land: r4(G.ball.land), caught: !!G.ball.caught, sec: r4(i / 60), fetch: G.st.fetch }; },
    cmd(c) { const r = command(c); ui(); return r; },
    praise() { const g = praise(); ui(); return r4(g); },
    train(c, delay, n) { const out = []; for (let k = 0; k < (n || 1); k++) { let i = 0; while (G.dog.state !== 'ready' && G.dog.state !== 'sniff' && i++ < 3600) step(1 / 60); if (c === 'come') { i = 0; G.dog.idle = K.IDLE + 1; while (G.dog.state !== 'sniff' && i++ < 3600) step(1 / 60); } const r = command(c); i = 0; while (!G.act && r === 'ok' && i++ < 1800) step(1 / 60); let g = 0; if (G.act) { runFor(delay || 0); g = praise(); } else runFor(2); out.push([r, r4(g), r4(G.lv[c])]); } ui(); draw(); return out; },
    touch() { const r = touchDog(); ui(); return r; },
    pose(nm) { G.demo = nm; G.demoT = 3.2; runFor(0.8); return mood(); },
    set(o) { o = o || {}; setLook(o); if (o.ball) setBall(o.ball); if (o.dogView !== undefined) setDogView(o.dogView); if (o.lv) Object.assign(G.lv, o.lv); ui(); draw(); return this.s; },
    hz(v) { $('sHz').value = v; return hzUi(); },
    get s() { const d = G.dog, b = G.ball, st = G.st; return { t: r4(G.t), dog: { state: d.state, x: r4(d.x), v: r4(d.v), dir: d.dir, sit: r4(d.pose.sit), earS: r4(d.pose.earS), tailH: r4(d.pose.tailH), bow: r4(d.pose.bow) }, ball: { state: b.state, x: r4(b.x), y: r4(b.y), land: r4(b.land), caught: !!b.caught }, lv: { sit: r4(G.lv.sit), stay: r4(G.lv.stay), come: r4(G.lv.come) }, act: G.act ? { cmd: G.act.cmd, age: r4(G.t - G.act.t) } : null,
      stats: { fetch: st.fetch, best: r4(st.best), nice: st.nice, praise: st.praise, good: st.good, last: r4(st.last), tries: Object.assign({}, st.tries), lastGain: r4(st.lastGain), lastDelay: r4(st.lastDelay), flinch: st.flinch, pet: st.pet },
      look: Object.assign({}, LOOK), ballCol: G.ballCol, dogView, mood: mood(), cam: { x: r4(cam.x), y: r4(cam.y) }, w: W, h: Hh, ppm: r4(ppm), viewW: r4(viewW), running, hud: $('smD').textContent, msg: msgText, share: shareText() }; },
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
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンク先がありません: {s}"
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = (JS.replace("__CONST__", json.dumps(K, ensure_ascii=False)).replace("__SRC__", json.dumps(SRC, ensure_ascii=False))
          .replace("__HZ__", json.dumps([HZ_MIN, HZ_MAX])))
    body = (BODY.replace("__CARDS__", body_cards()).replace("__T1__", f"{K['T1']:g}").replace("__T2__", f"{K['T2']:g}")
            .replace("__GAIN__", str(int(K["GAIN"] * 100))))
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
