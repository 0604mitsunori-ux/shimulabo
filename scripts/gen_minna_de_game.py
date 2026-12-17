# -*- coding: utf-8 -*-
"""みんなでゲーム（2026-12-17・リクエスト「入っている人みんなでできるゲーム考えて」）
   sims/minna-de-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_minna_de_game.py
   1つの画面（スマホ・タブレット・電子黒板・PC）をかこんで、2〜8人（または2〜8班）で遊ぶミニゲーム3種。
   通信はしない（サーバーなし・保存なし）。名前は画面の中だけ。マルチタッチ（pointer events）で同時タップを受ける。
   点数の付け方・待ち時間などは、このページで決めた設定（めやす）＝定数 K。出どころのある数字は SRC と REFS。
   数字は K / SRC から計算して、本文と JS の両方に入れる。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "minna-de-game"
NAME = "みんなでゲーム"
CAT = "あそぶ・実験"
TITLE = "みんなでゲーム｜1つの画面をかこんで2〜8人で遊べる早押し・10秒あて・色ぬり陣取り｜シミュラボ"
DESC = ("1つの画面（スマホ・タブレット・電子黒板・パソコン）をみんなでかこんで、2〜8人で遊べる無料のミニゲーム集。"
        "合図でタップする「早押し」、心の中で数える「ぴったり10秒」、順番にぬる「色ぬり陣取り」の3種類。"
        "点数表と順位のアニメつき。班対抗で使えるクラス全員モードもあります。通信でほかの人とつながるゲームではありません。"
        "人の反応時間のめやすや、時間の感覚がずれる話を、出典つきでやさしく解説します。")
OG_T = "みんなでゲーム\n1つの画面で2〜8人"
OG_D = "1つの画面をかこんで、2〜8人で遊べる。早押し・ぴったり10秒・色ぬり陣取りの3種類。班対抗のクラス全員モードつき。"
H1 = "みんなでゲーム<br>1つの画面で2〜8人"
LEAD = ("1つの画面をみんなでかこんで、2〜8人でいっしょに遊べるミニゲーム集です。早押し・ぴったり10秒・色ぬり陣取りの3種類があります。"
        "同じ画面を、何人もの指で同時にタップできます。通信でほかの人とつながるゲームではありません。")
REQ = "入っている人みんなでできるゲーム考えて"
NOTE = (f"💌 リクエストから生まれました：「{REQ}」。"
        "新しいサーバーは作っていないので、はなれた場所の人とつながる通信対戦はできません。そのかわり、同じ場所にいる人みんなで、1つの画面を使って遊べる形にしました。"
        "名前（ニックネーム）は、いま開いている画面の中だけで使います。保存も、送信もしません。"
        "点数の付け方などは、このページで決めた設定（めやす）です（くわしくは下の解説と参考資料）。")

# ---------- 定数（すべて、このページで決めた設定＝めやす。出どころのある数字は SRC のほう） ----------
K = dict(
    COL=["#e5484d", "#2f6fed", "#16a34a", "#d97706", "#9333ea", "#0891b2", "#db2777", "#4d7c0f"],
    NMIN=2, NMAX=8, NAMELEN=8,
    H_R=5,            # 早押し：ラウンド数
    H_MIN=1500, H_MAX=4500,  # 早押し：合図までの待ち時間（ミリ秒・毎回ランダム）
    H_FLY=100,        # 早押し：合図からこれより早いタップは、フライングあつかい（ミリ秒）
    H_TO=3000,        # 早押し：合図からこの時間でしめきり（ミリ秒）
    H_P=[3, 2, 1],    # 早押し：1位・2位・3位の点
    H_FOUL=-1,        # 早押し：フライングの点
    A_R=3,            # ぴったり10秒：ラウンド数
    A_T=10,           # ぴったり10秒：ねらう秒数
    A_CD=3,           # ぴったり10秒：カウントダウン（秒）
    A_SHOW=3,         # ぴったり10秒：はじめの何秒だけ時計を見せるか
    A_TO=20,          # ぴったり10秒：しめきり（秒）
    A_STEP=[[0.1, 5], [0.25, 4], [0.5, 3], [1.0, 2], [2.0, 1]],  # ぴったり10秒：ずれ（秒）以内 → 点
    J_S=6, J_L=8,     # 色ぬり陣取り：マス目（4人までは6×6、5人からは8×8）
    J_SPLIT=4,
    J_P=[3, 2, 1],    # 色ぬり陣取り：1位・2位・3位の点
)
# ---------- 出どころのある数字（REFS を参照） ----------
SRC = dict(W_N="1,469", W_AGE="18〜65", W_SRT=231, W_SRT_C=213, W_DELAY=17.8, W_DISP=11.0, W_MOUSE=6.8, W_PERY=0.55,
           W_N2=189, W_AGE2="18〜82", W_SRT2=237.8, GALTON=190, WA="0.1", WA_MS=100, KIDS_N=153, KIDS_AGE="6〜12", V_YEAR=1868, GS_YEAR=2021)


def jin_cells(n):
    s = K["J_S"] if n <= K["J_SPLIT"] else K["J_L"]
    return s, (s * s // n)


def pts_table():
    step = "".join(f"<tr><td>{lim}秒まで</td><td>{p}点</td></tr>" for lim, p in K["A_STEP"])
    return ('<div class="tbl-scroll"><table><thead><tr><th>ゲーム</th><th>点の付け方（設定・めやす）</th></tr></thead><tbody>'
            f'<tr><td>⚡ 早押し（{K["H_R"]}ラウンド）</td><td>はやい順に、1位{K["H_P"][0]}点・2位{K["H_P"][1]}点・3位{K["H_P"][2]}点。フライングは{K["H_FOUL"]}点。'
            f'合図から{K["H_TO"] // 1000}秒たってもタップしないと0点。</td></tr>'
            f'<tr><td>⏱ ぴったり{K["A_T"]}秒（{K["A_R"]}ラウンド）</td><td>{K["A_T"]}秒とのずれが小さいほど高い点（下の表）。{K["A_TO"]}秒たってもタップしないと0点。</td></tr>'
            f'<tr><td>🎨 色ぬり陣取り（1回）</td><td>いちばん大きい「かたまり」のマスの数でくらべて、1位{K["J_P"][0]}点・2位{K["J_P"][1]}点・3位{K["J_P"][2]}点。</td></tr>'
            '</tbody></table></div>'
            f'<div class="tbl-scroll"><table><thead><tr><th>{K["A_T"]}秒とのずれ</th><th>点</th></tr></thead><tbody>{step}'
            f'<tr><td>それより大きい</td><td>0点</td></tr></tbody></table></div>')


def jin_table():
    rows = ""
    for n in range(K["NMIN"], K["NMAX"] + 1):
        s, each = jin_cells(n)
        rows += f"<tr><td>{n}</td><td>{s}×{s}（{s * s}マス）</td><td>{each}マス</td><td>{s * s - each * n}マス</td></tr>"
    return ('<div class="tbl-scroll"><table><thead><tr><th>人数（班の数）</th><th>マス目</th><th>1人がぬる数</th><th>白いまま残る数</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def rt_svg():
    # 0〜300ms の数直線に、出どころのある3つの数字を置く
    def x(ms): return 30 + ms / 300 * 300
    marks = [(SRC["WA_MS"], "#e5484d", "100：陸上のフライングの線"), (SRC["W_SRT_C"], "#2f6fed", f'{SRC["W_SRT_C"]}：おとなの平均（機器の遅れを引いた値）'),
             (SRC["W_SRT"], "#16a34a", f'{SRC["W_SRT"]}：おとなの平均（測ったままの値）')]
    ticks = "".join(f'<line x1="{x(v)}" y1="40" x2="{x(v)}" y2="48" stroke="#5b6470" stroke-width="1.5"/>'
                    f'<text x="{x(v)}" y="62" font-size="11" text-anchor="middle" fill="#5b6470">{v}</text>' for v in (0, 100, 200, 300))
    dots = "".join(f'<circle cx="{x(v)}" cy="40" r="6" fill="{c}"/>' for v, c, _ in marks)
    leg = "".join(f'<circle cx="36" cy="{86 + i * 20}" r="5" fill="{c}"/><text x="48" y="{90 + i * 20}" font-size="12" fill="#14181d">{t}</text>' for i, (v, c, t) in enumerate(marks))
    return ('<figure style="margin:14px 0"><svg viewBox="0 0 360 150" role="img" aria-label="反応時間の数直線。100ミリ秒が陸上のフライングの線、213ミリ秒と231ミリ秒が、おとな1,469人の平均" '
            'style="width:100%;max-width:520px;height:auto;display:block;margin:0 auto;background:#f6f8fb;border-radius:12px">'
            '<text x="30" y="20" font-size="11.5" fill="#5b6470" font-weight="700">反応時間（ミリ秒）</text>'
            f'<line x1="30" y1="40" x2="330" y2="40" stroke="#5b6470" stroke-width="2"/>{ticks}{dots}{leg}'
            '</svg><figcaption style="font-size:12.5px;color:var(--ink-2);text-align:center;margin-top:6px">図：反応時間のめやす（数字の出どころは、下の参考資料）。1000ミリ秒＝1秒です。</figcaption></figure>')


FAQ = [
    ("はなれた場所にいる友だちと、通信で対戦できますか？",
     "できません。このページは、通信でほかの人とつながるゲームではありません。同じ場所にいる人が、1つの画面（スマホ・タブレット・電子黒板・パソコン）をかこんで遊びます。"
     "新しいサーバーを作っていないので、ほかの端末と点数を合わせることもできません。"),
    ("何人で遊べますか？",
     f"{K['NMIN']}〜{K['NMAX']}人です。クラス全員モードでは、{K['NMIN']}〜{K['NMAX']}班の班対抗になります。"
     "スマホの小さな画面だと、指がぶつかりやすいので、4人くらいまでがおすすめです。人数が多いときは、タブレットや電子黒板を使いましょう。"),
    ("入れた名前（ニックネーム）は、どこかに送られますか？",
     "送られません。名前は、いま開いている画面の中だけで使います。端末にも保存していないので、ページを閉じたり読みこみ直したりすると消えます。"
     "「結果をシェア」の文にも、名前は入りません。本名ではなく、ニックネームを使いましょう。"),
    ("人の反応時間は、どのくらいですか？",
     f"18〜65歳の{SRC['W_N']}人に、画面にしるしが出たらマウスのボタンをおしてもらった研究（2015年）では、平均は{SRC['W_SRT']}ミリ秒（約0.23秒）でした。"
     f"画面とマウスの遅れ（約{SRC['W_DELAY']}ミリ秒）を引くと、{SRC['W_SRT_C']}ミリ秒です。測り方がちがうと数字も変わるので、めやすとして見てください。"),
    ("早押しで出る「◯ミリ秒」は、正確ですか？",
     "めやすです。画面に合図を出してから、タップを受け取るまでの時間を、ブラウザの時計で測っています。"
     "画面にうつるまでの遅れや、タッチを読み取る遅れが入るので、本当の反応時間より長めに出ます。遅れの大きさは、端末によってちがいます。同じ画面でのくらべっこに使ってください。"),
    (f"合図から{K['H_FLY']}ミリ秒より早いタップは、なぜフライングなのですか？",
     f"陸上競技では、スタートの合図から{SRC['WA']}秒より早く動くと、不正スタート（フライング）とされています。"
     "「合図を聞いてから動いたにしては、早すぎる」と考えるためです。このページでも、それにならって同じ線を引きました（設定）。"),
    ("10秒を数えると、どうしてずれるのですか？",
     "人の頭の中には、時計のように正確なものさしがないからです。短い時間は長めに、長い時間は短めに感じやすい、という報告が古くからあります（フィーアオルトの法則）。"
     "ただ、この法則は実験のやり方で生まれるのではないか、という新しい研究もあり、まだ調べられているところです。"),
    ("教室では、どう使えばよいですか？",
     f"「クラス全員モード」をえらぶと、名前が「1班」「2班」…になります（{K['NMAX']}班まで）。電子黒板や大きなタブレットに出して、班の代表が前に出てタップします。"
     "ラウンドごとに代表を交代すると、全員が参加できます。色ぬり陣取りは、班で相談してから1マスずつぬると、話し合いの練習にもなります。"),
]
REL = [("reaction-test", "⚡", "反応速度テスト"), ("jikan-kankaku", "⏳", "時間感覚テスト"),
       ("click-cps", "🖱️", "クリック連打速度テスト（CPS）"), ("minna-jishushitsu", "📚", "みんなの自習室"),
       ("curling-game", "🥌", "カーリングゲーム シミュレーター"), ("natto-mazeru", "🥢", "納豆まぜまぜシミュレーター")]

QUIZ = [
    (f"問1　おとな{SRC['W_N']}人の研究で、しるしを見てからボタンをおすまでの平均は、およそ何秒？",
     f"<b>およそ0.2秒</b>。測ったままの値で{SRC['W_SRT']}ミリ秒、機器の遅れを引くと{SRC['W_SRT_C']}ミリ秒でした。"),
    ("問2　陸上競技で、合図から何秒より早く動くと、フライングになる？",
     f"<b>{SRC['WA']}秒</b>。合図を聞いてから動いたにしては早すぎる、と考えます。"),
    ("問3　このページの「◯ミリ秒」が、本当の反応時間より長めに出るのは、なぜ？",
     "<b>画面にうつるまでの遅れや、タッチを読み取る遅れが入るから</b>。遅れの大きさは、端末によってちがいます。"),
    ("問4　1ミリ秒は、1秒の何分の1？",
     "<b>1000分の1</b>。だから、250ミリ秒は0.25秒です。"),
    ("問5　このゲームは、はなれた場所の人と通信でつながる？",
     "<b>つながらない</b>。同じ場所にいる人が、1つの画面をかこんで遊ぶゲームです。名前も点数も、どこにも送りません。"),
]

ARTICLE = f"""
<h2>このページのしくみ・あそび方</h2>
<p><b>1つの画面を、みんなでいっしょに使うゲームです。通信でほかの人とつながるゲームではありません。</b>同じ場所にいる人が、スマホ・タブレット・電子黒板・パソコンの画面をかこんで遊びます。</p>
<ol>
<li><b>人数と名前を決める</b>：{K['NMIN']}〜{K['NMAX']}人（または班）をえらび、ニックネームを入れます。入れなくても遊べます。</li>
<li><b>ゲームをえらぶ</b>：早押し・ぴったり{K['A_T']}秒・色ぬり陣取りの3種類です。</li>
<li><b>自分の場所をおぼえる</b>：画面が人数ぶんに分かれます。自分の色と名前が出ている場所が、自分の場所です。</li>
<li><b>「スタート」をおす</b>：ゲームが終わると、点数表が動いて、順位が入れかわります。点数は、ゲームをまたいで足していきます。</li>
</ol>
<p>つくえの上にタブレットを置いて、まわりからかこむときは、「上の段をさかさまにする」をおすと、向かいがわの人にも字が読みやすくなります。「大きくする」をおすと、画面いっぱいに広がります。</p>

<h2>3つのゲームのルール</h2>
<h3>⚡ 早押し</h3>
<p>画面が人数ぶんに分かれます。「まだ…」の間は、がまん。画面がパッと明るくなって「タップ！」が出たら、自分の場所をタップします。合図までの時間は、毎回{K['H_MIN'] / 1000:g}〜{K['H_MAX'] / 1000:g}秒の間でランダムに変わります。合図の前にタップするとフライングで、そのラウンドは{K['H_FOUL']}点です。タップするまでの時間（反応時間）が、ミリ秒で出ます。</p>
<h3>⏱ ぴったり{K['A_T']}秒</h3>
<p>カウントダウンのあと、全員が心の中で{K['A_T']}秒を数えます。時計は、はじめの{K['A_SHOW']}秒だけ見えて、あとはかくれます。「{K['A_T']}秒たった」と思ったら、自分の場所をタップ。{K['A_T']}秒とのずれが小さい人ほど、高い点です。全員のずれを足した「みんなのずれ合計」も出るので、力を合わせて小さくするあそび方もできます。</p>
<h3>🎨 色ぬり陣取り</h3>
<p>順番に、白いマスを1つずつ、自分の色でぬります。最後に、上下左右につながった「かたまり」がいちばん大きい人の勝ちです（ななめは、つながりません）。自分のかたまりを広げるか、相手のかたまりをじゃまするか。考えどころです。全員が同じ数だけぬれるように、マスの数を決めています。</p>
{jin_table()}

<h2>点数の付け方（このページの設定・めやす）</h2>
<p>点の付け方は、このページでゲーム用に決めたものです。研究や決まりにもとづく数字ではありません。</p>
{pts_table()}

<h2>人の反応時間は、どのくらい？</h2>
<p><b>おとなの平均は、およそ0.2秒です。</b>アメリカの研究チームが、{SRC['W_AGE']}歳の{SRC['W_N']}人に、画面にしるしが出たらすぐマウスのボタンをおしてもらったところ、平均は{SRC['W_SRT']}ミリ秒でした（2015年の論文）。画面とマウスの遅れ（画面{SRC['W_DISP']:.1f}＋マウス{SRC['W_MOUSE']}＝約{SRC['W_DELAY']}ミリ秒）を引くと、{SRC['W_SRT_C']}ミリ秒になります。</p>
{rt_svg()}
<ul>
<li><b>年れいで変わる</b>：同じ研究では、年が1つ上がるごとに、平均で{SRC['W_PERY']}ミリ秒ずつおそくなっていました。</li>
<li><b>測り方で変わる</b>：同じ論文の、べつの研究室での実験（{SRC['W_AGE2']}歳の{SRC['W_N2']}人）では、平均{SRC['W_SRT2']}ミリ秒でした。19世紀のゴルトンという学者は、わかい人で{SRC['GALTON']}ミリ秒より短い値を記録しています。機械や数え方がちがうと、数字も変わります。</li>
<li><b>子どもは、大きくなるほど速くなる</b>：{SRC['KIDS_AGE']}歳の子ども{SRC['KIDS_N']}人を調べた研究では、月れいが上がるほど、反応時間が短くなっていました。</li>
</ul>
<p>だから、早押しで出る数字は「この画面・この測り方でのめやす」です。おとなと子ども、利き手と反対の手などでくらべてみると、ちがいが見えてきます。</p>

<h2>陸上の「{SRC['WA']}秒」ルール</h2>
<p>陸上競技の短きょり走では、スタートの合図から{SRC['WA']}秒（{SRC['WA_MS']}ミリ秒）より早く動くと、不正スタート（フライング）になります。「合図を聞いてから体を動かすには、どうしても時間がかかる。それより早いのは、合図を待たずに動いたはず」と考えるためです。2022年の世界選手権では、反応時間0.099秒で失格になった選手がいて、この線が正しいのかどうかが話題になりました。</p>
<p>このページの早押しでも、合図から{K['H_FLY']}ミリ秒より早いタップは、フライングにしています（設定）。</p>

<h2>この画面で測る時間には、遅れが入る</h2>
<p>早押しの時間は、「合図の絵をかいた時」から「タップを受け取った時」までを、ブラウザの時計で測っています。じっさいには、絵が画面にうつるまでの時間や、指がふれたのを読み取る時間がかかります。上の研究でも、画面とマウスだけで約{SRC['W_DELAY']}ミリ秒の遅れがありました。遅れの大きさは端末によってちがうので、ちがう端末どうしでくらべるのには向きません。同じ画面で遊んでいる人どうしなら、条件は同じです。</p>

<h2>時間の感覚は、どうしてずれる？</h2>
<p><b>頭の中には、時計のように正確なものさしがないからです。</b>ドイツの学者フィーアオルトは{SRC['V_YEAR']}年に、「短い時間は長めに、長い時間は短めに答えやすい」というずれを報告しました。これは「フィーアオルトの法則」とよばれています。</p>
<p>ただし、{SRC['GS_YEAR']}年の研究では、「このずれは、いろいろな長さをバラバラの順に出す、という実験のやり方から生まれているのではないか」とも言われています。時間の感じ方は、いまも調べられているテーマです。</p>
<p>「ぴったり{K['A_T']}秒」では、ぜひ記録をくらべてみてください。早くタップしがちな人、おそくなりがちな人がいるはずです。「いち、に、さん」と数える速さを、時計を見ながら練習すると、ずれが小さくなるかもしれません。</p>

<h2>教室で使うとき（クラス全員モード）</h2>
<ul>
<li>「クラス全員モード」をえらぶと、名前が「1班」「2班」…に変わります。{K['NMIN']}〜{K['NMAX']}班で遊べます。</li>
<li>電子黒板や大きなタブレットにうつして、「大きくする」をおします。</li>
<li>早押し・ぴったり{K['A_T']}秒は、班の代表が前に出てタップします。ラウンドごとに代表を交代しましょう。</li>
<li>色ぬり陣取りは、班で相談してから、代表が1マスぬります。</li>
<li>電子黒板によっては、同時に読み取れる指の数に上限があります。はじめに、全員で同時にさわって、ためしてみてください。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="mg-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このページで単純にしていること（めやす）</h2>
<ul>
<li>点数の付け方、ラウンドの数、合図までの待ち時間、しめきりの時間は、ゲーム用に決めた設定です。</li>
<li>早押しの時間には、画面とタッチの遅れが入ります。遅れを引く計算はしていません。</li>
<li>同じ場所を2本の指でタップしても、先の1回だけを数えます。ほかの人の場所をタップすると、その人のタップとして数えてしまいます。自分の場所だけをさわる約束で遊んでください。</li>
<li>色ぬり陣取りは、先にぬる人と後にぬる人で、少し有利・不利があるかもしれません。はじめの人は、遊ぶたびに1人ずつずれます。</li>
<li>クラス全員モードは、班の名前で点数を数えるだけです。1人ずつの記録は取りません。</li>
<li>点数や名前は保存しません。ページを閉じると消えます。</li>
</ul>

<h2>まとめ：1つの画面でも、みんなで遊べる</h2>
<p>このページは、通信でつながるゲームではなく、同じ場所にいる人が1つの画面をかこんで遊ぶゲームです。早押しでは、人の反応時間がおよそ0.2秒であること、ぴったり{K['A_T']}秒では、時間の感覚が人によってずれることを、体でたしかめられます。数字はめやすですが、「だれが速いか」「だれが正確か」をくらべるには十分です。休み時間や、家族がそろった時に、ためしてみてください。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Woods DL, Wyma JM, Yund EW, Herron TJ, Reed B (2015) &quot;Factors influencing the latency of simple reaction time&quot; Frontiers in Human Neuroscience 9:131 "
    + a("https://pmc.ncbi.nlm.nih.gov/articles/PMC4374455/") +
    f" （{SRC['W_AGE']}歳の{SRC['W_N']}人の平均は{SRC['W_SRT']}ミリ秒、機器の遅れを引くと{SRC['W_SRT_C']}ミリ秒。画面{SRC['W_DISP']:.1f}ミリ秒＋マウス{SRC['W_MOUSE']}ミリ秒＝約{SRC['W_DELAY']}ミリ秒の遅れ。"
    f"年れいが1つ上がるごとに{SRC['W_PERY']}ミリ秒おそくなる。べつの実験では{SRC['W_AGE2']}歳の{SRC['W_N2']}人で平均{SRC['W_SRT2']}ミリ秒。ゴルトンはわかい人で{SRC['GALTON']}ミリ秒より短い値を報告）",
    "Iida Y, Miyazaki M, Uchida S (2010) &quot;Developmental changes in cognitive reaction time of children aged 6–12 years&quot; European Journal of Sport Science 10(3) "
    + a("https://doi.org/10.1080/17461390903515162") +
    f" （{SRC['KIDS_AGE']}歳の子ども{SRC['KIDS_N']}人。月れいが上がるほど、反応時間が短くなった。この論文は要旨だけを確かめたので、ミリ秒の数字はこのページに書いていません）",
    "Wikipedia（英語版）「False start」 " + a("https://en.wikipedia.org/wiki/False_start") +
    f" （陸上競技では、合図から{SRC['WA']}秒より早く動くと不正スタートとされる。電子計時では、反応時間が0.100秒より短いと知らせが出る）",
    "Fiore O, Schifano ED, Yan J (2025) &quot;On Devon Allen's Disqualification at the 2022 World Track and Field Championships&quot; arXiv:2506.11460 "
    + a("https://arxiv.org/abs/2506.11460") +
    f" （2022年の世界選手権で、反応時間0.099秒の選手が失格になった。{SRC['WA']}秒の線については議論がある）",
    "Wikipedia（英語版）「Vierordt's law」 " + a("https://en.wikipedia.org/wiki/Vierordt%27s_law") +
    f" （フィーアオルトが{SRC['V_YEAR']}年に報告。短い時間は長めに、長い時間は短めに見つもられやすい）",
    "Glasauer S, Shi Z (2021) &quot;The origin of Vierordt's law: The experimental protocol matters&quot; PsyCh Journal 10(5):732–741 "
    + a("https://doi.org/10.1002/pchj.464") +
    " （フィーアオルトの法則は、長さをバラバラの順に出す実験のやり方から生まれている、という考え）",
    f"早押しのラウンド数（{K['H_R']}）・合図までの待ち時間（{K['H_MIN'] / 1000:g}〜{K['H_MAX'] / 1000:g}秒）・しめきり（{K['H_TO'] // 1000}秒）・点（{K['H_P'][0]}／{K['H_P'][1]}／{K['H_P'][2]}点、フライング{K['H_FOUL']}点）、"
    f"ぴったり{K['A_T']}秒のラウンド数（{K['A_R']}）・時計が見える時間（{K['A_SHOW']}秒）・しめきり（{K['A_TO']}秒）・ずれと点の表、"
    f"色ぬり陣取りのマス目（{K['J_S']}×{K['J_S']}・{K['J_L']}×{K['J_L']}）と点は、このページでゲーム用に決めた設定（めやす）です。"
    f"フライングの線（{K['H_FLY']}ミリ秒）は、陸上競技のルールにならって決めた設定です。",
]

STAGE = r"""
<style>
.panel h2.mg-h{margin:24px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.mg-h:first-child{margin-top:0}
.mg-chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}
.mg-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:42px;min-width:42px}
.mg-chips button.on{background:#e8f0ff;border-color:#2f6fed;color:#1d4fc4}
.mg-chips button:disabled{opacity:.45;cursor:default}
.mg-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px}
.mg-names{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:8px 0}
.mg-names label{display:flex;align-items:center;gap:6px;min-width:0;border:1.5px solid var(--line);border-radius:12px;padding:4px 8px;background:#fff}
.mg-names i{flex:0 0 22px;height:22px;border-radius:50%;color:#fff;font-style:normal;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center}
.mg-names input{flex:1;min-width:0;width:100%;border:0;outline:0;font:inherit;font-size:16px;font-weight:700;padding:6px 0;background:transparent;color:var(--ink)}
.mg-games{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.mg-games button{border:1.5px solid var(--line);background:#fff;border-radius:14px;padding:12px;font:inherit;text-align:left;cursor:pointer;color:var(--ink);min-width:0}
.mg-games button b{display:block;font-size:15px;margin-bottom:4px}
.mg-games button span{display:block;font-size:12.5px;color:var(--ink-2);line-height:1.6}
.mg-games button.on{background:#e8f0ff;border-color:#2f6fed}
.mg-games button:disabled{opacity:.5;cursor:default}
#mgWrap{position:relative;border-radius:14px;overflow:hidden;border:1px solid #1f2937;background:#14181d;max-width:820px;margin:0 auto;display:flex;flex-direction:column}
#mgMain{display:block;width:100%;aspect-ratio:4/3;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline-offset:-3px;cursor:pointer}
.mg-bar{display:flex;flex-wrap:wrap;gap:6px;padding:8px;background:#14181d;align-items:center}
.mg-bar button{border:0;border-radius:999px;background:#2b3340;color:#fff;font:inherit;font-weight:800;font-size:13px;padding:9px 13px;cursor:pointer;min-height:42px}
.mg-bar button.go{background:#2f6fed;font-size:15px;padding:9px 18px;flex:1 1 auto}
.mg-bar button:disabled{opacity:.5;cursor:default}
#mgWrap.mg-full{position:fixed;inset:0;z-index:9999;max-width:none;border-radius:0;border:0;margin:0}
#mgWrap.mg-full #mgMain{flex:1 1 0;min-height:0;aspect-ratio:auto;height:0}
.mg-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.mg-note{font-size:13.5px;color:var(--ink);background:#eef3fb;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;line-height:1.7;overflow-wrap:anywhere}
.mg-tbl{width:100%;border-collapse:collapse;font-size:14px;margin-top:6px}
.mg-tbl th,.mg-tbl td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:left;overflow-wrap:anywhere}
.mg-tbl td.n,.mg-tbl th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.mg-tbl td i{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:-1px}
.mg-ctrl{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.mg-ctrl .btn{width:auto;padding:10px 16px;min-height:44px}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:420px}
.article h3{font-size:16px;margin:18px 0 6px}
.mg-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.mg-quiz summary{cursor:pointer;font-weight:700}
.mg-quiz p{margin:8px 0 2px}
@media (max-width:760px){.mg-names{grid-template-columns:repeat(2,minmax(0,1fr))}.mg-games{grid-template-columns:1fr}}
@media (max-width:640px){#mgMain{aspect-ratio:3/4}.mg-bar button{font-size:12.5px;padding:9px 11px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="mg-h">① 人数と名前を決める</h2>
    <div class="mg-chips" role="group" aria-label="あそび方">
      <span class="mg-lab">あそび方</span>
      <button type="button" id="mMode0" class="on" aria-pressed="true">👥 みんなで（2〜8人）</button>
      <button type="button" id="mMode1" aria-pressed="false">🏫 クラス全員モード（班対抗）</button>
    </div>
    <div class="mg-chips" id="mgCnt" role="group" aria-label="人数"><span class="mg-lab" id="mgCntLab">人数</span></div>
    <div class="mg-names" id="mgNames"></div>
    <p class="mg-hint">🔒 名前（ニックネーム）は、この画面の中だけで使います。<b>保存も送信もしません</b>。本名は入れないでください。入れなくても遊べます。</p>

    <h2 class="mg-h">② ゲームをえらぶ</h2>
    <div class="mg-games" id="mgGames">
      <button type="button" data-g="haya"><b>⚡ 早押し</b><span>合図が出たら、自分の場所をタップ。フライングは減点。反応時間が出ます。</span></button>
      <button type="button" data-g="awa"><b>⏱ ぴったり10秒</b><span>心の中で10秒数えてタップ。ずれが小さいほど高い点。</span></button>
      <button type="button" data-g="jin"><b>🎨 色ぬり陣取り</b><span>順番に1マスずつぬる。いちばん大きいかたまりを作った人の勝ち。</span></button>
    </div>

    <h2 class="mg-h">③ あそぶ（この画面を、みんなでかこむ）</h2>
    <div id="mgWrap">
      <canvas id="mgMain" tabindex="0" aria-label="ゲームの画面。人数ぶんに色分けされた場所があり、自分の場所をタップして遊びます"></canvas>
      <div class="mg-bar">
        <button type="button" class="go" id="mgGo">▶ スタート</button>
        <button type="button" id="mgStop" disabled>■ やめる</button>
        <button type="button" id="mgFull" aria-pressed="false">⛶ 大きくする</button>
        <button type="button" id="mgFlip" aria-pressed="false">🔄 上の段をさかさまにする</button>
        <button type="button" id="mgSnd" aria-pressed="false">🔇 音：オフ</button>
      </div>
    </div>
    <p class="mg-hint">👆 何人もの指で<b>同時にタップ</b>できます。自分の色の場所だけをさわってください（絵の上では、ページは動きません）。これは<b>通信でつながるゲームではありません</b>。同じ場所にいる人と、1つの画面で遊びます。</p>
    <p class="mg-note" id="mgStat" aria-live="polite">人数とゲームをえらんで、「スタート」をおしてください。</p>

    <h2 class="mg-h">④ 点数表（ゲームをまたいで足し算）</h2>
    <table class="mg-tbl" id="mgTable" aria-label="点数表"></table>
    <div class="mg-ctrl"><button class="btn btn-ghost" id="mgReset" type="button">↺ 点数を0にもどす</button></div>
    <p class="mg-hint">※ 点の付け方は、このページで決めた<b>設定（めやす）</b>です。早押しの時間には、画面やタッチの遅れが入ります（下の解説へ）。</p>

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
  const K = __CONST__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const TAU = Math.PI * 2, COL = K.COL;
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches); if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const GN = { haya: '⚡ 早押し', awa: '⏱ ぴったり' + K.A_T + '秒', jin: '🎨 色ぬり陣取り' };
  const cv = $('mgMain'), g = cv.getContext('2d'), wrap = $('mgWrap');
  let W = 300, H = 300, fake = null;
  const now = () => fake !== null ? fake : performance.now();
  const zeros = n => Array.from({ length: n }, () => 0);

  const st = { mode: 'free', n: 4, game: 'haya', phase: 'idle', round: 0, total: zeros(4), gp: zeros(4), before: zeros(4),
    flip: false, snd: false, full: false, played: 0, h: null, a: null, j: null, rank: null, last: null, awaBest: null, taps: 0 };

  // ---------- 点数の計算（設定・めやす） ----------
  // times: 数字＝反応時間ミリ秒／-1＝フライング／null＝タップなし
  function hayaPoints(times) {
    const v = times.filter(x => typeof x === 'number' && x >= 0);
    return times.map(x => x === -1 ? K.H_FOUL : (typeof x !== 'number') ? 0 : (K.H_P[v.filter(y => y < x).length] || 0));
  }
  function awasePoints(err) { if (!(err >= 0)) return 0; for (const [lim, p] of K.A_STEP) if (err <= lim + 1e-9) return p; return 0; }
  function rankPoints(vals) { return vals.map(x => x > 0 ? (K.J_P[vals.filter(y => y > x).length] || 0) : 0); }
  function jinSize(n) { return n <= K.J_SPLIT ? K.J_S : K.J_L; }
  function blobCells(grid, s, p) {
    const seen = new Uint8Array(s * s); let best = [];
    for (let i = 0; i < s * s; i++) {
      if (grid[i] !== p || seen[i]) continue;
      const q = [i], cur = []; seen[i] = 1;
      while (q.length) { const c = q.pop(); cur.push(c); const x = c % s, y = (c - x) / s;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= s || ny >= s) continue; const k = ny * s + nx; if (grid[k] === p && !seen[k]) { seen[k] = 1; q.push(k); } } }
      if (cur.length > best.length) best = cur;
    }
    return best;
  }
  const blob = (grid, s, p) => blobCells(grid, s, p).length;
  const order = arr => arr.map((v, i) => i).sort((x, y) => arr[y] - arr[x] || x - y);
  const rankOf = (arr, i) => 1 + arr.filter(v => v > arr[i]).length;

  // ---------- 名前・設定 ----------
  const unit = () => st.mode === 'class' ? '班' : '人';
  const defName = i => st.mode === 'class' ? (i + 1) + '班' : 'プレイヤー' + (i + 1);
  const custom = [];
  function nm(i) { const el = $('mgN' + i); const v = el ? el.value.trim().slice(0, K.NAMELEN) : ''; return v || defName(i); }
  function buildNames() {
    const box = $('mgNames'); box.textContent = '';
    for (let i = 0; i < st.n; i++) {
      const lab = document.createElement('label'), b = document.createElement('i'), inp = document.createElement('input');
      b.textContent = i + 1; b.style.background = COL[i];
      inp.id = 'mgN' + i; inp.type = 'text'; inp.maxLength = K.NAMELEN; inp.placeholder = defName(i); inp.value = custom[i] || ''; inp.autocomplete = 'off';
      inp.setAttribute('aria-label', (i + 1) + '番の名前（ニックネーム）');
      inp.addEventListener('input', () => { custom[i] = inp.value; table(); });
      lab.appendChild(b); lab.appendChild(inp); box.appendChild(lab);
    }
  }
  function buildCnt() {
    const box = $('mgCnt');
    for (let n = K.NMIN; n <= K.NMAX; n++) { const b = document.createElement('button'); b.type = 'button'; b.dataset.n = n; b.textContent = n; b.addEventListener('click', () => setN(n)); box.appendChild(b); }
  }
  const busy = () => !(st.phase === 'idle' || st.phase === 'rank');
  function setN(n) { if (busy()) return; n = clamp(n | 0, K.NMIN, K.NMAX); if (n !== st.n) { st.n = n; resetScores(); } buildNames(); ui(); }
  function setMode(m) { if (busy()) return; st.mode = m === 'class' ? 'class' : 'free'; buildNames(); ui(); }
  function setGame(k) { if (busy() || !GN[k]) return; st.game = k; if (st.phase === 'rank') st.phase = 'idle'; ui(); }
  function resetScores() { st.total = zeros(st.n); st.gp = zeros(st.n); st.before = zeros(st.n); st.phase = 'idle'; st.round = 0; st.last = null; st.rank = null; st.awaBest = null; st.played = 0; FX.length = 0; }

  // ---------- 音 ----------
  let AC = null;
  function beep(f, d) { if (!st.snd || !AC) return; try { const o = AC.createOscillator(), v = AC.createGain(); o.frequency.value = f; o.type = 'triangle'; v.gain.setValueAtTime(0.16, AC.currentTime); v.gain.exponentialRampToValueAtTime(0.001, AC.currentTime + d); o.connect(v); v.connect(AC.destination); o.start(); o.stop(AC.currentTime + d); } catch (e) { } }

  // ---------- 紙ふぶき ----------
  const FX = [];
  function confetti(x, y, n, spread) {
    if (RM) n = Math.min(n, 12);
    for (let i = 0; i < n && FX.length < 420; i++) { const a = -Math.PI / 2 + (Math.random() - 0.5) * (spread || 2.4), v = 160 + Math.random() * 360;
      FX.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r: Math.random() * TAU, vr: (Math.random() - 0.5) * 12, c: COL[(Math.random() * COL.length) | 0], w: 5 + Math.random() * 6, h: 8 + Math.random() * 8, l: 1.6 + Math.random() * 1.2 }); }
  }
  function fxStep(dt) { for (let i = FX.length - 1; i >= 0; i--) { const p = FX[i]; p.vy += 520 * dt; p.vx *= 0.992; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.vr * dt; p.l -= dt; if (p.l <= 0 || p.y > H + 30) FX.splice(i, 1); } }
  function fxDraw() { for (const p of FX) { g.save(); g.translate(p.x, p.y); g.rotate(p.r); g.globalAlpha = clamp(p.l, 0, 1); g.fillStyle = p.c; g.fillRect(-p.w / 2, -p.h / 2 * Math.abs(Math.cos(p.r * 1.7)), p.w, p.h * Math.abs(Math.cos(p.r * 1.7))); g.restore(); } }

  // ---------- 場所わけ ----------
  const HB = () => clamp(H * 0.09, 34, 56);
  function zones() {
    const n = st.n, top = HB(), hh = H - top; let best = null;
    for (let r = 1; r <= n; r++) { const c = Math.ceil(n / r), s = Math.abs(Math.log((W / c) / (hh / r))) + (c * r - n) * 0.12; if (!best || s < best.s - 1e-9) best = { s, r }; }
    const R = best.r, out = []; let i = 0;
    for (let r = 0; r < R; r++) { const per = Math.floor(n / R) + (r < n % R ? 1 : 0); for (let c = 0; c < per; c++) out.push({ i: i++, x: c * W / per, y: top + r * hh / R, w: W / per, h: hh / R, flip: st.flip && R > 1 && r < R / 2 }); }
    return out;
  }
  function zoneAt(x, y) { for (const z of zones()) if (x >= z.x && x < z.x + z.w && y >= z.y && y < z.y + z.h) return z.i; return -1; }
  function jinBox() { const s = st.j ? st.j.s : jinSize(st.n), top = HB() + 6, leg = st.n > 4 ? 58 : 34, side = Math.max(60, Math.min(W - 12, H - top - leg - 8)); return { s, x: (W - side) / 2, y: top + (H - top - leg - side) / 2, side, c: side / s, leg }; }

  // ---------- ゲームの流れ ----------
  function startGame() {
    if (busy()) return; st.gp = zeros(st.n); st.before = st.total.slice(); st.round = 0; st.last = null; st.rank = null; FX.length = 0;
    if (st.game === 'haya') hayaRound(); else if (st.game === 'awa') awaRound(); else jinStart();
    ui();
  }
  function hayaRound() { st.phase = 'haya_wait'; st.h = { t0: now(), delay: K.H_MIN + Math.random() * (K.H_MAX - K.H_MIN), goAt: null, res: Array(st.n).fill(null) }; say(GN.haya + '：' + (st.round + 1) + '／' + K.H_R + 'ラウンド。合図が出るまで、がまん！'); }
  function hayaTap(i, t) {
    const h = st.h; if (!h || i < 0 || h.res[i]) return;
    if (st.phase === 'haya_wait' || h.goAt === null) { h.res[i] = { foul: true }; beep(180, 0.2); }
    else { const rt = t - h.goAt; if (rt < K.H_FLY) { h.res[i] = { foul: true, early: Math.round(rt) }; beep(180, 0.2); } else { h.res[i] = { rt: Math.round(rt) }; beep(660, 0.08); } }
  }
  function endHaya() {
    const h = st.h, times = h.res.map(r => !r ? null : r.foul ? -1 : r.rt), pts = hayaPoints(times);
    for (let i = 0; i < st.n; i++) { st.gp[i] += pts[i]; st.total[i] += pts[i]; }
    st.round++; st.phase = 'haya_result'; st.last = { game: 'haya', times, pts };
    const v = times.filter(x => x !== null && x >= 0), fastest = v.length ? Math.min(...v) : null, w = fastest === null ? -1 : times.indexOf(fastest);
    if (w >= 0) { const z = zones()[w]; confetti(z.x + z.w / 2, z.y + z.h / 2, 46); }
    say(fastest === null ? 'このラウンドは、だれも点が入りませんでした。' : 'いちばん速かったのは ' + nm(w) + '（' + fastest + 'ミリ秒）。' + (times.includes(-1) ? 'フライング：' + times.map((x, i) => x === -1 ? nm(i) : '').filter(Boolean).join('、') + '。' : ''));
    table(); ui();
  }
  function awaRound() { st.phase = 'awa_count'; st.a = { c0: now(), t0: null, res: Array(st.n).fill(null) }; say(GN.awa + '：' + (st.round + 1) + '／' + K.A_R + 'ラウンド。心の中で' + K.A_T + '秒数えて、自分の場所をタップ。'); }
  function awaTap(i, t) { const a = st.a; if (st.phase !== 'awa_run' || !a || i < 0 || a.res[i] !== null) return; a.res[i] = Math.max(0, (t - a.t0) / 1000); beep(520, 0.08); }
  function endAwa() {
    const a = st.a, secs = a.res.slice(), errs = secs.map(s => s === null ? null : Math.abs(s - K.A_T)), pts = errs.map(e => e === null ? 0 : awasePoints(e));
    for (let i = 0; i < st.n; i++) { st.gp[i] += pts[i]; st.total[i] += pts[i]; }
    const all = errs.every(e => e !== null), sum = errs.reduce((s, e) => s + (e || 0), 0);
    if (all && (st.awaBest === null || sum < st.awaBest)) st.awaBest = sum;
    st.round++; st.phase = 'awa_result'; st.last = { game: 'awa', secs, errs, pts, sum: all ? sum : null };
    const v = errs.filter(e => e !== null), bestE = v.length ? Math.min(...v) : null, w = bestE === null ? -1 : errs.indexOf(bestE);
    if (w >= 0) { const z = zones()[w]; confetti(z.x + z.w / 2, z.y + z.h / 2, 46); }
    say(bestE === null ? 'だれもタップしませんでした。' : 'いちばん近かったのは ' + nm(w) + '（' + secs[w].toFixed(2) + '秒・ずれ' + bestE.toFixed(2) + '秒）。' + (all ? 'みんなのずれ合計は ' + sum.toFixed(2) + '秒。' : ''));
    table(); ui();
  }
  function jinStart() { const s = jinSize(st.n); st.phase = 'jin_play'; st.j = { s, grid: new Int8Array(s * s).fill(-1), at: new Float64Array(s * s), turn: 0, turns: Math.floor(s * s / st.n) * st.n, off: st.played % st.n, win: [] }; say(GN.jin + '：' + nm(jinCur()) + ' からスタート。白いマスを1つタップしてぬります。'); }
  const jinCur = () => (st.j.turn + st.j.off) % st.n;
  function jinTap(c, r) {
    const j = st.j; if (st.phase !== 'jin_play' || !j || c < 0 || r < 0 || c >= j.s || r >= j.s) return false;
    const k = r * j.s + c; if (j.grid[k] !== -1) return false;
    j.grid[k] = jinCur(); j.at[k] = now(); j.turn++; beep(440 + jinCur() * 40, 0.06);
    if (j.turn >= j.turns) endJin(); else say(nm(jinCur()) + ' の番です（のこり' + (j.turns - j.turn) + 'マス）。');
    return true;
  }
  function endJin() {
    const j = st.j, sizes = [], cells = []; for (let i = 0; i < st.n; i++) { const b = blobCells(j.grid, j.s, i); cells.push(b); sizes.push(b.length); }
    const pts = rankPoints(sizes); for (let i = 0; i < st.n; i++) { st.gp[i] += pts[i]; st.total[i] += pts[i]; }
    const mx = Math.max(...sizes); j.win = []; sizes.forEach((v, i) => { if (v === mx) j.win.push(...cells[i]); });
    st.round = 1; st.phase = 'jin_result'; st.last = { game: 'jin', sizes, pts };
    confetti(W / 2, H / 2, 70, 5);
    say('いちばん大きいかたまりは ' + sizes.map((v, i) => v === mx ? nm(i) : '').filter(Boolean).join('、') + '（' + mx + 'マス）。');
    table(); ui();
  }
  function showRank() { st.played++; st.phase = 'rank'; st.rank = { t0: now(), from: order(st.before), to: order(st.total), before: st.before.slice(), done: false }; const top = order(st.total)[0]; say('合計の1位は ' + st.total.map((v, i) => rankOf(st.total, i) === 1 ? nm(i) : '').filter(Boolean).join('、') + '（' + st.total[top] + '点）。べつのゲームをえらんで、つづけて遊べます。'); table(); ui(); }
  function next() {
    const p = st.phase;
    if (p === 'idle' || p === 'rank') startGame();
    else if (p === 'haya_result') { if (st.round < K.H_R) { hayaRound(); ui(); } else showRank(); }
    else if (p === 'awa_result') { if (st.round < K.A_R) { awaRound(); ui(); } else showRank(); }
    else if (p === 'jin_result') showRank();
  }
  function stop() { if (st.phase === 'idle') return; st.phase = 'idle'; st.h = st.a = st.j = null; FX.length = 0; say('ゲームをやめました。それまでの点は、点数表にのこっています。'); table(); ui(); }
  function update() {
    const t = now(), p = st.phase;
    if (p === 'haya_wait') { if (st.h.res.every(r => r)) endHaya(); else if (t - st.h.t0 >= st.h.delay) { st.phase = 'haya_go'; st.h.goAt = null; beep(880, 0.14); } }
    else if (p === 'haya_go') { if (st.h.goAt !== null && (st.h.res.every(r => r) || t - st.h.goAt > K.H_TO)) endHaya(); }
    else if (p === 'awa_count') { if (t - st.a.c0 >= K.A_CD * 1000) { st.phase = 'awa_run'; st.a.t0 = st.a.c0 + K.A_CD * 1000; beep(880, 0.14); } }
    else if (p === 'awa_run') { if (st.a.res.every(r => r !== null) || t - st.a.t0 > K.A_TO * 1000) endAwa(); }
  }

  // ---------- タップ（マルチタッチ：指1本ごとに pointerdown が来る） ----------
  function onTap(x, y, t) {
    st.taps++;
    const p = st.phase;
    if (p === 'haya_wait' || p === 'haya_go') hayaTap(zoneAt(x, y), t);
    else if (p === 'awa_run') awaTap(zoneAt(x, y), t);
    else if (p === 'jin_play') { const b = jinBox(); jinTap(Math.floor((x - b.x) / b.c), Math.floor((y - b.y) / b.c)); }
  }
  cv.addEventListener('pointerdown', e => {
    if (busy()) e.preventDefault();
    const r = cv.getBoundingClientRect(), pn = performance.now(); let t = e.timeStamp; if (!(Math.abs(t - pn) < 500)) t = pn;
    onTap(e.clientX - r.left, e.clientY - r.top, fake !== null ? fake : t);
  });
  cv.addEventListener('contextmenu', e => e.preventDefault());
  cv.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && !busy()) { e.preventDefault(); next(); } });

  // ---------- 絵 ----------
  function resize() { const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.max(1, Math.round(r.width * d)), h = Math.max(1, Math.round(r.height * d)); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } W = Math.max(1, r.width); H = Math.max(1, r.height); g.setTransform(d, 0, 0, d, 0, 0); }
  function tx(s, x, y, px, maxW, wt) { g.font = (wt || 800) + ' ' + px + 'px ' + FONT; const w = g.measureText(s).width; if (w > maxW && w > 0) g.font = (wt || 800) + ' ' + Math.max(8, px * maxW / w) + 'px ' + FONT; g.fillText(s, x, y); }
  function rr(x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function banner(s, bg) { const hb = HB(); g.fillStyle = bg || '#14181d'; g.fillRect(0, 0, W, hb); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; tx(s, W / 2, hb / 2 + 1, clamp(hb * 0.42, 13, 22), W - 16); }
  function zone(z, o) {
    g.save(); g.fillStyle = COL[z.i]; g.fillRect(z.x, z.y, z.w, z.h);
    if (o.dim) { g.fillStyle = 'rgba(20,24,29,' + o.dim + ')'; g.fillRect(z.x, z.y, z.w, z.h); }
    g.strokeStyle = '#14181d'; g.lineWidth = 3; g.strokeRect(z.x, z.y, z.w, z.h);
    g.translate(z.x + z.w / 2, z.y + z.h / 2); if (z.flip) g.rotate(Math.PI);
    const m = Math.min(z.w, z.h), mw = z.w * 0.9; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
    g.globalAlpha = 0.95; tx((z.i + 1) + '　' + nm(z.i), 0, -z.h * 0.33, clamp(m * 0.12, 11, 24), mw);
    g.globalAlpha = 1; if (o.big) tx(o.big, 0, 0, clamp(m * (o.bs || 0.24), 15, 84), mw, 900);
    if (o.sub) tx(o.sub, 0, z.h * 0.31, clamp(m * 0.105, 10.5, 22), mw);
    g.restore();
  }
  function draw() {
    resize(); g.clearRect(0, 0, W, H); g.fillStyle = '#14181d'; g.fillRect(0, 0, W, H);
    const p = st.phase, t = now(), zs = zones();
    if (p === 'idle') { banner(GN[st.game] + '｜「スタート」をおしてね'); for (const z of zs) zone(z, { dim: 0.12, big: 'ここ！', bs: 0.2, sub: '合計 ' + st.total[z.i] + '点' }); }
    else if (p === 'haya_wait' || p === 'haya_go' || p === 'haya_result') {
      const h = st.h, go = p === 'haya_go', res = p === 'haya_result';
      banner(res ? '結果（' + st.round + '／' + K.H_R + 'ラウンド）' : go ? 'いま！ タップ！' : 'まだ… 合図を待って（' + (st.round + 1) + '／' + K.H_R + '）', go ? '#b45309' : null);
      for (const z of zs) { const r = h.res[z.i]; let o;
        if (res) { const tm = st.last.times[z.i], pt = st.last.pts[z.i], v = st.last.times.filter(x => x !== null && x >= 0);
          o = tm === -1 ? { dim: 0.6, big: '✖ フライング', bs: 0.15, sub: pt + '点' } : tm === null ? { dim: 0.6, big: 'タップなし', bs: 0.15, sub: '0点' } : { dim: pt > 0 ? 0 : 0.35, big: tm + 'ミリ秒', bs: 0.19, sub: (1 + v.filter(y => y < tm).length) + '位　+' + pt + '点' }; }
        else if (r) o = r.foul ? { dim: 0.6, big: '✖ フライング', bs: 0.15 } : { dim: 0.25, big: r.rt + 'ミリ秒', bs: 0.19 };
        else o = go ? { big: 'タップ！', bs: 0.26 } : { dim: 0.55, big: 'まだ…', bs: 0.2 };
        zone(z, o); }
      if (go && h.goAt !== null) { const f = 1 - (t - h.goAt) / 260; if (f > 0 && !RM) { g.fillStyle = 'rgba(255,255,255,' + (f * 0.6) + ')'; g.fillRect(0, HB(), W, H); } }
    }
    else if (p === 'awa_count' || p === 'awa_run' || p === 'awa_result') {
      const a = st.a;
      if (p === 'awa_count') { const left = Math.max(1, Math.ceil(K.A_CD - (t - a.c0) / 1000)); banner('まもなくスタート… ' + left); for (const z of zs) zone(z, { dim: 0.5, big: String(left), bs: 0.36, sub: K.A_T + '秒を数えるよ' }); }
      else if (p === 'awa_run') { const el = (t - a.t0) / 1000; banner(el < K.A_SHOW ? 'スタート！　' + el.toFixed(1) + '秒' : '？？？秒　' + K.A_T + '秒だと思ったらタップ'); for (const z of zs) zone(z, a.res[z.i] !== null ? { dim: 0.6, big: '✔', bs: 0.3, sub: 'タップしたよ' } : { dim: 0.08, big: K.A_T + '秒でタップ', bs: 0.16 }); }
      else { const L = st.last; banner(L.sum !== null ? 'みんなのずれ合計 ' + L.sum.toFixed(2) + '秒（' + st.round + '／' + K.A_R + '）' : '結果（' + st.round + '／' + K.A_R + 'ラウンド）');
        for (const z of zs) { const s = L.secs[z.i]; zone(z, s === null ? { dim: 0.6, big: 'タップなし', bs: 0.15, sub: '0点' } : { dim: L.pts[z.i] >= 4 ? 0 : 0.3, big: s.toFixed(2) + '秒', bs: 0.2, sub: 'ずれ ' + (s >= K.A_T ? '+' : '−') + L.errs[z.i].toFixed(2) + '秒　+' + L.pts[z.i] + '点' }); } }
    }
    else if (p === 'jin_play' || p === 'jin_result') {
      const j = st.j, b = jinBox(), res = p === 'jin_result', cur = jinCur();
      banner(res ? '結果：いちばん大きい「かたまり」でくらべる' : (cur + 1) + '　' + nm(cur) + ' の番（のこり' + (j.turns - j.turn) + 'マス）', res ? null : COL[cur]);
      g.fillStyle = '#e9edf3'; rr(b.x - 4, b.y - 4, b.side + 8, b.side + 8, 10); g.fill();
      for (let k = 0; k < j.s * j.s; k++) { const cx = b.x + (k % j.s) * b.c, cy = b.y + Math.floor(k / j.s) * b.c, v = j.grid[k], pad = Math.max(1, b.c * 0.05);
        g.fillStyle = '#fff'; rr(cx + pad, cy + pad, b.c - pad * 2, b.c - pad * 2, b.c * 0.16); g.fill();
        if (v >= 0) { const e = RM ? 1 : clamp((t - j.at[k]) / 220, 0, 1), sc = 1 - Math.pow(1 - e, 3), q = (b.c - pad * 2) * sc; g.fillStyle = COL[v]; rr(cx + b.c / 2 - q / 2, cy + b.c / 2 - q / 2, q, q, b.c * 0.16 * sc); g.fill();
          g.fillStyle = 'rgba(255,255,255,.92)'; g.textAlign = 'center'; g.textBaseline = 'middle'; tx(String(v + 1), cx + b.c / 2, cy + b.c / 2 + 1, b.c * 0.36 * sc + 0.01, b.c); } }
      if (res) { const pulse = RM ? 1 : 0.6 + 0.4 * Math.sin(t / 180); g.strokeStyle = 'rgba(20,24,29,' + pulse + ')'; g.lineWidth = Math.max(2, b.c * 0.08); for (const k of j.win) { const cx = b.x + (k % j.s) * b.c, cy = b.y + Math.floor(k / j.s) * b.c, pad = Math.max(1, b.c * 0.05); rr(cx + pad, cy + pad, b.c - pad * 2, b.c - pad * 2, b.c * 0.16); g.stroke(); } }
      // はんれい（いちばん大きいかたまりの数）
      const rows = st.n > 4 ? 2 : 1, per = Math.ceil(st.n / rows), cw = W / per, y0 = H - b.leg + 4, chh = (b.leg - 8) / rows;
      for (let i = 0; i < st.n; i++) { const cxx = (i % per) * cw, cyy = y0 + Math.floor(i / per) * chh; g.fillStyle = COL[i]; rr(cxx + 3, cyy + 2, cw - 6, chh - 4, 8); g.fill(); if (!res && i === cur) { g.strokeStyle = '#fff'; g.lineWidth = 2.5; g.stroke(); }
        g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; tx(nm(i) + ' ' + (res ? st.last.sizes[i] : blob(j.grid, j.s, i)) + (res ? '・+' + st.last.pts[i] + '点' : ''), cxx + cw / 2, cyy + chh / 2 + 1, clamp(chh * 0.5, 10, 15), cw - 12); }
    }
    else if (p === 'rank') {
      const R = st.rank, n = st.n, e0 = RM ? 1 : clamp((t - R.t0 - 500) / 1600, 0, 1), e = e0 < 0.5 ? 2 * e0 * e0 : 1 - Math.pow(-2 * e0 + 2, 2) / 2;
      banner('🏆 順位（合計の点数）');
      const top = HB() + 8, rh = (H - top - 8) / n, mx = Math.max(1, ...st.total, ...R.before), nw = clamp(W * 0.3, 84, 200), bx = 44 + nw, bw = W - bx - 12;
      const ids = order(st.total).slice().reverse();
      for (const i of ids) { const y = top + (R.from.indexOf(i) + (R.to.indexOf(i) - R.from.indexOf(i)) * e) * rh, v = R.before[i] + (st.total[i] - R.before[i]) * e, hh = Math.min(rh - 6, 64), yy = y + (rh - hh) / 2;
        g.fillStyle = '#222a35'; rr(6, yy, W - 12, hh, 10); g.fill();
        g.fillStyle = COL[i]; rr(bx, yy + 5, Math.max(8, bw * Math.max(0, v) / mx), hh - 10, 8); g.fill();
        g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.textAlign = 'center'; tx(e0 >= 1 ? rankOf(st.total, i) + '位' : '…', 24, yy + hh / 2 + 1, clamp(hh * 0.34, 11, 18), 34);
        g.textAlign = 'left'; tx(nm(i), 46, yy + hh / 2 + 1, clamp(hh * 0.34, 11, 18), nw - 8);
        g.textAlign = 'right'; tx(Math.round(v) + '点' + (st.gp[i] ? '（' + (st.gp[i] > 0 ? '+' : '') + st.gp[i] + '）' : ''), W - 18, yy + hh / 2 + 1, clamp(hh * 0.36, 11, 20), bw - 8); }
      if (e0 >= 1 && !R.done) { R.done = true; const w = R.to[0]; confetti(W * 0.25, H * 0.35, 60, 3); confetti(W * 0.75, H * 0.35, 60, 3); confetti(W / 2, top + rh / 2, 40, 5); beep(990, 0.25); void w; }
    }
    fxDraw();
  }

  // ---------- 画面のまわり ----------
  function say(s) { $('mgStat').textContent = s; }
  function table() {
    const tb = $('mgTable'); tb.textContent = '';
    const hd = tb.insertRow(); for (const [s, c] of [['順位', ''], ['名前', ''], ['このゲーム', 'n'], ['合計', 'n']]) { const th = document.createElement('th'); th.textContent = s; if (c) th.className = c; hd.appendChild(th); }
    for (const i of order(st.total)) { const r = tb.insertRow(); r.insertCell().textContent = rankOf(st.total, i) + '位'; const c = r.insertCell(), d = document.createElement('i'); d.style.background = COL[i]; c.appendChild(d); c.appendChild(document.createTextNode(nm(i)));
      const a = r.insertCell(); a.className = 'n'; a.textContent = (st.gp[i] > 0 ? '+' : '') + st.gp[i] + '点'; const b = r.insertCell(); b.className = 'n'; b.textContent = st.total[i] + '点'; }
  }
  function ui() {
    const p = st.phase, b = busy(), go = $('mgGo');
    $('mMode0').classList.toggle('on', st.mode === 'free'); $('mMode1').classList.toggle('on', st.mode === 'class');
    $('mMode0').setAttribute('aria-pressed', st.mode === 'free'); $('mMode1').setAttribute('aria-pressed', st.mode === 'class');
    $('mMode0').disabled = $('mMode1').disabled = b; $('mgCntLab').textContent = st.mode === 'class' ? '班の数' : '人数';
    for (const el of $('mgCnt').querySelectorAll('button')) { el.classList.toggle('on', +el.dataset.n === st.n); el.disabled = b; }
    for (const el of $('mgGames').querySelectorAll('button')) { el.classList.toggle('on', el.dataset.g === st.game); el.disabled = b; el.setAttribute('aria-pressed', el.dataset.g === st.game); }
    const playing = p === 'haya_wait' || p === 'haya_go' || p === 'awa_count' || p === 'awa_run' || p === 'jin_play';
    go.disabled = playing;
    go.textContent = playing ? 'プレイ中…' : p === 'haya_result' ? (st.round < K.H_R ? '▶ つぎのラウンド（' + (st.round + 1) + '／' + K.H_R + '）' : '🏆 順位を見る')
      : p === 'awa_result' ? (st.round < K.A_R ? '▶ つぎのラウンド（' + (st.round + 1) + '／' + K.A_R + '）' : '🏆 順位を見る') : p === 'jin_result' ? '🏆 順位を見る' : '▶ ' + GN[st.game].replace(/^\S+\s/, '') + ' をスタート';
    $('mgStop').disabled = p === 'idle';
    cv.style.touchAction = b ? 'none' : 'pan-y';
    $('mgFull').textContent = st.full ? '✕ もとにもどす' : '⛶ 大きくする'; $('mgFull').setAttribute('aria-pressed', st.full);
    $('mgFlip').setAttribute('aria-pressed', st.flip); $('mgFlip').textContent = st.flip ? '🔄 さかさま：オン' : '🔄 上の段をさかさまにする';
    $('mgSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('mgSnd').setAttribute('aria-pressed', st.snd);
  }
  const holder = document.createComment('mgWrap');
  function setFull(v) { st.full = !!v; if (st.full && !holder.parentNode) { wrap.parentNode.insertBefore(holder, wrap); document.body.appendChild(wrap); } else if (!st.full && holder.parentNode) { holder.parentNode.insertBefore(wrap, holder); holder.remove(); } wrap.classList.toggle('mg-full', st.full); document.documentElement.style.overflow = st.full ? 'hidden' : ''; ui(); }
  $('mMode0').addEventListener('click', () => setMode('free')); $('mMode1').addEventListener('click', () => setMode('class'));
  for (const el of $('mgGames').querySelectorAll('button')) el.addEventListener('click', () => setGame(el.dataset.g));
  $('mgGo').addEventListener('click', next); $('mgStop').addEventListener('click', stop);
  $('mgFull').addEventListener('click', () => setFull(!st.full));
  $('mgFlip').addEventListener('click', () => { st.flip = !st.flip; ui(); });
  $('mgSnd').addEventListener('click', () => { st.snd = !st.snd; if (st.snd && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { st.snd = false; } } if (AC && AC.state === 'suspended') AC.resume(); ui(); beep(660, 0.1); });
  $('mgReset').addEventListener('click', () => { if (busy()) return; resetScores(); say('点数を0にもどしました。'); table(); ui(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && st.full) setFull(false); });

  // ---------- シェア（名前は入れない） ----------
  const shareText = () => (st.mode === 'class' ? st.n + '班の班対抗で' : st.n + '人で') + '、1つの画面をかこんで遊びました！' + (st.played ? '（' + st.played + 'ゲーム・トップは' + Math.max(...st.total) + '点）' : '') + '早押し・ぴったり10秒・色ぬり陣取り｜みんなでゲーム';
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- ループ ----------
  let last = 0, raf = 0;
  function frame(ts) { const dt = Math.min(0.05, (ts - last) / 1000 || 0); last = ts; update(); fxStep(dt); draw(); if (st.phase === 'haya_go' && st.h.goAt === null) st.h.goAt = now(); raf = requestAnimationFrame(frame); }
  buildCnt(); buildNames(); table(); ui(); draw(); raf = requestAnimationFrame(frame);

  // ---------- テスト用 ----------
  window.__t = {
    K, hayaPoints, awasePoints, rankPoints, blob: (grid, s, p) => blob(Int8Array.from(grid), s, p),
    setup(o) { o = o || {}; if (busy()) stop(); if (o.mode) setMode(o.mode); if (o.n) setN(o.n); if (o.game) setGame(o.game); if (o.names) { o.names.forEach((v, i) => { custom[i] = v; }); buildNames(); } table(); ui(); draw(); return this.s; },
    start() { next(); return this.s; }, next() { next(); return this.s; }, stop() { stop(); return this.s; }, reset() { if (busy()) stop(); resetScores(); table(); ui(); return this.s; },
    // 早押し1ラウンド：ms[i] ＝ 反応時間ミリ秒／-1＝フライング／null＝タップなし
    playHaya(ms) { if (st.phase !== 'haya_wait') return null; fake = 10000; const h = st.h; h.t0 = fake; ms.forEach((v, i) => { if (v === -1) hayaTap(i, fake); }); st.phase = 'haya_go'; h.goAt = fake; ms.forEach((v, i) => { if (typeof v === 'number' && v >= 0) hayaTap(i, h.goAt + v); }); fake = h.goAt + K.H_TO + 1; update(); fake = null; draw(); return st.last; },
    // ぴったり10秒1ラウンド：secs[i] ＝ タップした秒／null＝タップなし
    playAwa(secs) { if (st.phase !== 'awa_count') return null; fake = 10000; const a = st.a; a.c0 = fake; fake += K.A_CD * 1000; update(); secs.forEach((v, i) => { if (typeof v === 'number') awaTap(i, a.t0 + v * 1000); }); fake = a.t0 + K.A_TO * 1000 + 1; update(); fake = null; draw(); return st.last; },
    jinTap(c, r) { return jinTap(c, r); },
    playJin() { if (st.phase !== 'jin_play') return null; const j = st.j; for (let k = 0; k < j.s * j.s && st.phase === 'jin_play'; k++) jinTap(k % j.s, Math.floor(k / j.s)); draw(); return st.last; },
    rankEnd() { if (st.rank) st.rank.t0 = now() - 5000; draw(); return this.s; },
    zones() { resize(); return zones().map(z => ({ i: z.i, x: +z.x.toFixed(1), y: +z.y.toFixed(1), w: +z.w.toFixed(1), h: +z.h.toFixed(1), flip: z.flip })); },
    get s() { return { mode: st.mode, n: st.n, game: st.game, phase: st.phase, round: st.round, total: st.total.slice(), gp: st.gp.slice(), names: st.total.map((v, i) => nm(i)), last: st.last, awaBest: st.awaBest, played: st.played, taps: st.taps, full: st.full, flip: st.flip, snd: st.snd, fx: FX.length, haya: st.h ? { goAt: st.h.goAt, res: st.h.res.slice() } : null, awa: st.a ? { res: st.a.res.slice() } : null, jin: st.j ? { s: st.j.s, turn: st.j.turn, turns: st.j.turns, cur: jinCur() } : null, go: $('mgGo').textContent, stat: $('mgStat').textContent, share: shareText(), W: Math.round(W), H: Math.round(H), running: !!raf, reducedMotion: RM }; },
  };
})();
"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    og_t = OG_T.replace("\n", "｜")
    ld_app = {"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "url": url, "description": DESC,
              "applicationCategory": "GameApplication", "operatingSystem": "Any", "inLanguage": "ja", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"}}
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ホーム", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": NAME, "item": url}]}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in FAQ]}
    rel = "".join(f'<a class="related-card" href="../{s}/"><span class="e">{e}</span><span>{esc(t)}</span></a>' for s, e, t in REL)
    faq = "".join(f"<dt>{esc(q)}</dt><dd>{a_}</dd>" for q, a_ in FAQ)
    refs = "".join(f"<li>{r}</li>" for r in REFS)
    js = JS.replace("__CONST__", json.dumps(K, ensure_ascii=False))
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
    <p class="lead">{esc(LEAD)}</p>
    <p class="mg-note" style="font-weight:400">{esc(NOTE)}</p>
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
    for n in range(K["NMIN"], K["NMAX"] + 1):
        s, each = jin_cells(n)
        print(f"  {n}人: 陣取り {s}×{s}・1人{each}マス・白のこり{s * s - each * n}")
