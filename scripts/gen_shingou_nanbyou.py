# -*- coding: utf-8 -*-
"""信号機は何秒で変わる？ シミュレーター（2026-12-22・リクエスト「しんごうきはなんびょうでかわる？」）
   sims/shingou-nanbyou/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_shingou_nanbyou.py
   CORE = 交差点の計算（車の追従 IDM・信号・歩く人・感知器・ウェブスターの式・町の信号係の場面・青の波）。絵とは別で node でも動く
   VIEW = three.js の町（ぜんぶコードで形にする。計算の答えを写すだけ）
   GAME = 画面・そうさ・音・3つのあそび・計算の図・実験のグラフ・テスト用 window.__t
   役わり分け：人の流れ＝hokousha-shingo／信号とラウンドアバウト＝kousaten-roundabout／なぜ「青」と呼ぶ＝ao-midori。ここは「秒数」。
   式と数字の出どころは REFS。車や人の動きのこまかい値は設定（めやす）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "shingou-nanbyou"
NAME = "信号機は何秒で変わる？ シミュレーター"
CAT = "クルマ・乗り物"
REQ = "しんごうきはなんびょうでかわる？"   # 読者のリクエスト（原文のまま）
TITLE = "信号機は何秒で変わる？｜青・黄・赤の秒数の決め方がわかる無料シミュレーター・町の信号係ゲーム｜シミュラボ"
DESC = ("信号機は何秒で変わる？答えは「場所と時間でちがう」。大きな交差点では、ひとまわり120〜150秒がよく使われます。3Dの町で青・黄・赤の秒数を自分で決めると、車の列がのびたり消えたり。"
        "いつ青になるか当てる「あてっこ」、待ち時間をへらす「町の信号係」ゲーム、止まらずに進める「青の波」の実験つき。黄色の長さや歩行者の青の計算も、公式資料をもとに説明します。")
OG_T = "信号機は何秒で変わる？\nきみが町の信号係"
OG_D = "青・黄・赤の秒数を決めると、車の列がのびたり消えたり。いつ青になるかを当てるゲームと、待ち時間をへらす信号係ゲームつき。"
H1 = "信号機は<br>何秒で変わる？"

G = 1.0            # 歩く速さ m/秒（警視庁・日本交通管理技術協会）
A, TR = 3.0, 1.0   # 黄色の式：ブレーキ m/秒2、気づくまでの秒（米国の交通工学で使われる値）
SAT = 1700         # 青1時間に1車線を通れる台数（計算用。国総研の観測 1,386〜1,782 の中の値）


def yellow(v): return TR + v / 3.6 / (2 * A)
def webster(q0, q1, L=10):
    y = q0 / SAT + q1 / SAT
    return (1.5 * L + 5) / (1 - y), y


FAQ = [
    ("しんごうきは、なんびょうで かわりますか？",
     "ばしょと じかんで ちがいます。大きな交差点では、青→黄→赤→青と ひとまわりするのに、120〜150秒がよく使われると、国際交通安全学会の資料にあります。小さな交差点では、もっと短いこともあります。いつも見る信号の秒数を、安全な所から数えてみてください。"),
    ("黄色は何秒ですか？",
     "道によってちがいます。警察庁は取材に、信号のある道の最高速度によって、黄色の時間を変える必要があると答えています。交通工学の式（気づくまで1秒、ブレーキ3.0 m/秒²）で計算すると、時速40kmで約%.1f秒、時速60kmで約%.1f秒です。" % (yellow(40), yellow(60))),
    ("歩行者の青は、どうやって決めていますか？",
     "横断歩道の長さで変わります。警視庁は、一般的に、歩く速さを1秒に1メートルとして、わたりきれるように調整していると説明しています。お年よりや子どもが多い所では、もっと長くすることもあります。"),
    ("車が来ないのに、赤で長く待つのはなぜ？",
     "横の道の青といっしょに、歩く人の青も出ているからです。人がわたりきる時間がいるので、車がいなくても、すぐには変えられません。警視庁と大阪府警も、この理由を説明しています。"),
    ("押しボタンを押しても、すぐ青にならないのはなぜ？",
     "車の多い道では、となりの信号とタイミングを合わせているからです。押すたびにすぐ変えると、止まらずに走ってきた車のかたまりを、とちゅうで止めてしまいます。"),
    ("信号の秒数は、だれが決めていますか？",
     "都道府県の警察です。車の多さや、わたる人のことを考えて決めます。都市部などでは、交通管制センターのコンピューターが、道の感知器の情報をもとに、青の長さを変えています。"),
]
REL = [("hokousha-shingo", "🚶", "信号を好きな場所に置いて、人を歩かせる"), ("kousaten-roundabout", "🔄", "信号とラウンドアバウト、どっちが速い？"), ("ao-midori", "🟢", "青と緑の境目テスト（なぜ「青」信号？）"),
       ("kuruma-tomarenai", "🚗", "「車は急に止まれない」シミュレーター"), ("jutai", "🚙", "渋滞は勝手に生まれる"), ("race-game", "🏎️", "ぬいばこレース")]
QUIZ = [
    ("道のはばが20mの横断歩道。1秒に1m歩く人のための青は、何秒いる？", "20 ÷ 1.0 ＝ 20秒です。点めつは、半分の10m ÷ 1.0 ＝ 10秒が目安です。"),
    ("信号と信号のあいだが300m。時速40kmで止まらずに進むには、青を何秒ずらす？", "時速40kmは、1秒に約11.1m。300 ÷ 11.1 ＝ 約27秒です。「ぴったり ずらす」のボタンで、たしかめられます。"),
    ("ひとまわりを長くすればするほど、列は短くなる？", "いいえ。長くすると、赤で待つ時間ものびます。実験のグラフは、まん中がへこんだ、おわんの形になります。"),
]


def timeline_svg():
    """大通りと横道の、信号の順番（設定：青40・黄3・全赤2／青20・黄3・全赤2）"""
    g0, g1, y, ar = 40, 20, 3, 2
    C = g0 + g1 + 2 * (y + ar); X0, W = 12, 396; k = W / C
    gr, ye, re, bl = "#1fae80", "#f0b020", "#c43c2b", "#9adfc6"
    rows = [("大通りの車", [(0, g0, gr), (g0, y, ye), (g0 + y, C - g0 - y, re)]),
            ("横道をわたる人", [(0, g0 - 4, gr), (g0 - 4, 4, bl), (g0, C - g0, re)]),
            ("横道の車", [(0, g0 + y + ar, re), (g0 + y + ar, g1, gr), (g0 + y + ar + g1, y, ye), (C - ar, ar, re)]),
            ("大通りをわたる人", [(0, g0 + y + ar, re), (g0 + y + ar, 13, gr), (g0 + y + ar + 13, 7, bl), (C - y - ar, y + ar, re)])]
    s = ['<svg viewBox="0 0 420 276" role="img" aria-label="信号の順番の図。大通りの青が終わると、黄色3秒、全部赤2秒のあとに、横道の青が始まる" style="display:block;width:100%;max-width:640px;margin:12px auto;height:auto;background:#fffdf7;border:1px solid #e2ded4;border-radius:10px;font-family:inherit">']
    for i, (n, seg) in enumerate(rows):
        yy = 48 + i * 52
        s.append(f'<text x="{X0}" y="{yy-6}" font-size="13" font-weight="700" fill="#14181d">{n}</text>')
        for a, d, c in seg:
            s.append(f'<rect x="{X0+a*k:.1f}" y="{yy}" width="{max(1,d*k-1):.1f}" height="25" fill="{c}"/>')
            if d * k > 20: s.append(f'<text x="{X0+(a+d/2)*k:.1f}" y="{yy+18}" text-anchor="middle" font-size="14" font-weight="700" fill="{"#0c3a2b" if c==bl else "#fff"}">{d}</text>')
    x = X0 + g0 * k; x2 = X0 + (g0 + y + ar) * k
    s.append(f'<path d="M{x:.1f} 26V236M{x2:.1f} 26V236" stroke="#14181d" stroke-width="1.5" stroke-dasharray="4 4"/><text x="{(x+x2)/2:.1f}" y="19" text-anchor="middle" font-size="13" font-weight="700" fill="#b23222">この5秒が 手がかり</text>')
    s.append(f'<text x="{X0}" y="262" font-size="12.5" fill="#59616c">0秒</text><text x="{X0+W}" y="262" text-anchor="end" font-size="12.5" fill="#59616c">{C}秒で ひとまわり（うすい緑＝点めつ）</text></svg>')
    return "".join(s)


def ped_table():
    rows = "".join(f"<tr><td>{m}m</td><td>{m/G:.0f}秒</td><td>{math.ceil(m/2/G)}秒</td><td>{m/G+math.ceil(m/2/G):.0f}秒</td></tr>" for m in (7, 13, 20, 30))
    return f'<div class="tbl-scroll"><table><thead><tr><th>道のはば</th><th>青（はば÷1.0）</th><th>点めつ（半分÷1.0）</th><th>合わせて</th></tr></thead><tbody>{rows}</tbody></table></div>'


def yellow_table():
    rows = "".join(f"<tr><td>時速{v}km</td><td>{v/3.6*TR:.1f}m</td><td>{(v/3.6)**2/(2*A):.1f}m</td><td><b>{yellow(v):.1f}秒</b></td></tr>" for v in (30, 40, 50, 60))
    return f'<div class="tbl-scroll"><table><thead><tr><th>車の速さ</th><th>気づくまでに進む</th><th>ブレーキで進む</th><th>計算した黄色</th></tr></thead><tbody>{rows}</tbody></table></div>'


def cyc_table():
    rows = "".join(f"<tr><td>{a}台・{b}台</td><td>{webster(a,b)[1]:.2f}</td><td><b>{webster(a,b)[0]:.0f}秒</b></td></tr>" for a, b in ((300, 150), (500, 250), (700, 400), (800, 500)))
    return f'<div class="tbl-scroll"><table><thead><tr><th>大通り・横道（1車線・1時間）</th><th>需要の合計 Y</th><th>計算したひとまわり</th></tr></thead><tbody>{rows}</tbody></table></div>'


ARTICLE = f"""
<h2>答え：何秒で変わるかは、場所と時間でちがいます</h2>
<p>信号が青→黄→赤→青と、ひとまわりする時間を「サイクル」といいます。日本の大きな交差点では、<b>120〜150秒</b>がよく使われます（国際交通安全学会の資料）。青の長さは、車の多さ、道のはば、歩く人のことを考えて、交差点ごとに決めます。同じ信号でも、朝・昼・夜で変わることがあります。</p>
<p>だから「信号は何秒」と、1つの数字では答えられません。でも、<b>なぜその秒数になるか</b>は、計算でわかります。</p>

<h2>あそび方</h2>
<ol>
<li><b>秒数をきめる</b>：つまみを動かすと、町の信号がすぐに変わります。車の列、待ち時間、わたりきれなかった人の数を見てください。</li>
<li><b>いつ青？あてっこ</b>：目の前の歩行者信号が、青になるしゅんかんにボタンをおします。横の信号や、車の流れが手がかりです。</li>
<li><b>町の信号係</b>：ボタン1つで、青にする道を切りかえます。車と人は、大通りの番、横道の番と、かたまりで来ます。「これから来る車」の図を見て、青の道がとぎれた時に切りかえるのがコツです。点数は、その場面のお手本を100点としてつけます。場面は毎回変わります。</li>
</ol>

<h2>信号が変わる順番（あてっこの手がかり）</h2>
{timeline_svg()}
<p>片方が青から黄になり、全部が赤になってから、もう片方が青になります。だから、横の歩行者信号が点めつして、車の信号が黄色になったら、もうすぐです。ただし、<b>本物の道では、予想で歩き出さないでください。</b>青になって、車が止まったのを見てから、わたりましょう。</p>

<h2>なぜその秒数？①　歩く人の青</h2>
<p class="sn-f">青 ＝ 道のはば ÷ 歩く速さ（1秒に1m）</p>
<p>警視庁と日本交通管理技術協会は、歩く速さを1秒に1メートルとして計算すると説明しています。点めつは、道の半分を歩く時間が目安です。点めつが始まった時、後ろ半分にいる人はわたりきり、前半分にいる人は引き返す、という考え方です。協会によると、点めつは一般に4〜10秒です。</p>
{ped_table()}
<p>点めつが始まったら、もうわたり始めてはいけません。この町のおばあさんは、1秒に約0.7m（設定）で歩きます。13mの大通りに19秒くらいかかるので、青と点めつの20秒で、ぎりぎりです。警察庁によると、ボタンなどで歩行者の青をのばせる「高齢者等感応信号機」もあります。</p>

<h2>なぜその秒数？②　黄色</h2>
<p class="sn-f">黄色 ＝ 気づくまでの1秒 ＋ 速さ ÷（2 × ブレーキ）</p>
<p>黄色は「急いで通る」の合図ではなく、「止まる」の合図です。ただし、近すぎて安全に止まれない車は、そのまま通ります。だから、止まれない車が通りぬけられるだけの長さがいります。速い車は、止まるのに時間がかかるので、黄色も長くします。</p>
{yellow_table()}
<p>この式と、1秒・3.0 m/秒²という値は、アメリカの交通工学で使われているものです。日本のそれぞれの信号の黄色は、都道府県の警察が、道の速さなどを見て決めています。表の秒数と同じとはかぎりません。</p>

<h2>なぜその秒数？③　ひとまわりの長さ</h2>
<p class="sn-f">ひとまわり C ＝（1.5 × L ＋ 5）÷（1 − Y）</p>
<p>これは「ウェブスターの式」です。L は、切りかえのたびにだれも進めない時間の合計です。この町では、黄色3秒と全部赤2秒が2回で、10秒とします。Y は、それぞれの道の車の多さを、通れる台数（青1時間に1車線{SAT:,}台・設定）で割って、足したものです。車が多くて Y が1に近づくと、ひとまわりは、どんどん長くなります。</p>
{cyc_table()}
<p>短すぎると、切りかえのむだがふえます。長すぎると、赤の待ち時間がふえます。日本交通管理技術協会も「短すぎると渋滞の原因、長すぎるとむだな時間が増える」と説明しています。上の「しらべる」のグラフが、おわんの形になるのは、このためです。</p>
<p>じっさいは、歩く人の時間も守ります。この町で車だけを考えると、500台・250台のひとまわりは{webster(500,250)[0]:.0f}秒。でも、大通りをわたる人に20秒いるので、70秒くらいになります。大きな交差点のひとまわりが長い理由の1つは、広い道をわたる人の時間です。</p>

<h2>となりの信号とずらすと「青の波」ができる</h2>
<p class="sn-f">波の速さ ＝ 信号と信号のきょり ÷ ずらした秒数</p>
<p>つぎの信号を少しおくらせて青にすると、車は止まらずに進めます。この「ずらし」を、オフセットといいます。300mの間を27秒ずらすと、波の速さは時速40kmです。</p>
<p>時速60kmで急いでも、つぎの赤に早く着いて、待つだけです。このページの計算では、ずらし27秒の道を時速60kmで走っても、平均の速さは時速41kmくらいでした。警察庁も、制限速度を守って走ると赤信号で止まる回数が少なくなるように、青の始まりを調整していると説明しています。</p>
<p>はんたい向きの車は、同じようにはいきません。波が逆に進むからです。きょりとひとまわりの長さがうまく合った時だけ、両方むきの波ができます。</p>

<h2>時間で変わる信号、車を見つける信号</h2>
<ul>
<li><b>時間で変わる信号</b>：曜日や時間ごとに、秒数をあらかじめ決めておきます。</li>
<li><b>感知器のある信号</b>：車が来たのを見つけて、青にしたり、青をのばしたりします。</li>
<li><b>押しボタン信号</b>：歩く人がおした時に、車を止めます。車の多い道では、となりの信号と合わせるため、少し待つことがあります。</li>
<li><b>交通管制センター</b>：都市部などで、感知器の情報を集めて、たくさんの信号の青の長さを、コンピューターで決めます。</li>
</ul>
<p>「車を 見つける（感知器）」をえらぶと、横道に車や人がいない間は、大通りがずっと青のままになります。</p>

<h2>たしかめクイズ</h2>
<div class="sn-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>かんたんにしていること（めやす）</h2>
<ul>
<li>車は、前の車とのあいだと速さの差で、アクセルとブレーキを決めます（交通の研究で使われる IDM という式）。加速などの値は、町の道らしくなるように決めた設定です。</li>
<li>車は、まっすぐだけ進みます。右折・左折と、右折の矢印信号はありません。</li>
<li>人が道にのこっている間、車は青でも待ちます。ぶつかる場面はありません。</li>
<li>人と信号機は、見やすいように、本物より大きくしています。町の信号係は、2倍の速さで進みます。</li>
<li>信号係の点数では、わたりきれなかった人は1人90秒、救急車の待ち時間は10倍で数えます（設定）。お手本は、来る車と人をぜんぶ知っているコンピューターが、切りかえる時刻を少しずつ直して見つけた決め方です。それを100点とします。</li>
<li>青の波の実験は、ひとまわり60秒・青27秒の信号が5つならぶ道です（設定）。</li>
</ul>

<h2>まとめ</h2>
<p>信号の秒数は、場所と時間でちがいます。歩く人の青は道のはばで、黄色は車の速さで、ひとまわりは車の多さで、だいたい決まります。家の近くの信号が、なぜその長さなのか、道のはばや車の多さを見て、考えてみてください。数える時は、歩道の安全な所で。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "国際交通安全学会（IATSS）「二段階横断方式によるサイクル長の大幅短縮」 " + a("https://iatss.or.jp/entry_img/iatss40_practice_05.pdf") + " （大交差点のサイクル長は120〜150秒がよく用いられる）",
    "日本交通管理技術協会「信号機って？ 交通整理ABC」 " + a("https://www.tmt.or.jp/research/img/signal/s-02.html") + " （サイクル・スプリット・オフセット、歩行者の青は秒速1メートルで計算、青点滅は一般に4〜10秒）",
    "日本交通管理技術協会「点、線、面の交通整理」 " + a("https://www.tmt.or.jp/research/img/signal/s-03.html") + "、「Q&amp;A」 " + a("https://www.tmt.or.jp/research/img/signal/s-04.html") + " （時間ごとの切りかえ、感応制御、車両感知器とコンピューター、押しボタンがすぐ変わらない理由）",
    "警視庁「歩行者横断秒数の延長」 " + a("https://www.keishicho.metro.tokyo.lg.jp/kotsu/iken_yobo/shingo_faq/crosswalk_extention.html") + " （歩行者の青は横断歩道の長さによって異なり、秒速1メートルとして調整）",
    "警視庁「よくあるご意見・ご要望・その他」 " + a("https://www.keishicho.metro.tokyo.lg.jp/kotsu/iken_yobo/shingo_faq/question_etc.html") + " （押しボタン、車がいないのに待つ理由）",
    "警視庁「交通管制センター」 " + a("https://www.keishicho.metro.tokyo.lg.jp/about_mpd/welcome/kansei.html"),
    "大阪府警察「信号の秒数（歩行者横断秒数の延長等）」 " + a("https://www.police.pref.osaka.lg.jp/kotsu/kisei/shingouki/12201.html"),
    "警察庁「発展する交通安全施設」 " + a("https://www.npa.go.jp/bureau/traffic/seibi2/annzen-shisetu/institut/safety/hattenn.html") + " （制限速度を守ると赤で止まる回数が少なくなる調整、高齢者等感応信号機）",
    "鳥取県警察「信号機に関するQ&amp;A」 " + a("https://www.pref.tottori.lg.jp/dd.aspx?menuid=147316") + " （定周期式・押ボタン式・半感応式・全感応式）",
    "くるまのニュース「地域によって黄信号の点灯時間が違う理由とは」（2019年） " + a("https://kuruma-news.jp/post/150006") + " （警察庁交通規制課への取材。黄色は道の最高速度によって変える必要がある）",
    "村田ほか「歩行者青信号の残り時間表示方式の導入に伴う横断挙動分析」IATSS Review 31巻4号（2007年） " + a("https://www.iatss.or.jp/entry_img/31-4-14.pdf") + " （日本の設定：青は 長さ÷1.0m/秒、点滅は 長さの半分÷1.0 または 1.5m/秒）",
    "Li “Design of Wet Surface Traffic Signal Timing Change Intervals”（バージニア工科大学 修士論文・2011年） " + a("https://vtechworks.lib.vt.edu/server/api/core/bitstreams/625e7311-0884-49d9-ae3b-40ec6645f6bb/content") + " （黄色の式、反応1.0秒、減速度3.0 m/秒²）",
    "Genders・Razavi “An Open-Source Framework for Adaptive Traffic Signal Control”（2019年） " + a("https://arxiv.org/abs/1909.00395") + " （ウェブスターの式 C＝(1.5L＋5)／(1−Y)）",
    "国土技術政策総合研究所「信号交差点における飽和交通流率の実態調査とその推定手法」 " + a("https://www.nilim.go.jp/lab/bcg/siryou/2021report/ar2021hp056.pdf") + " （直進車線の観測値は 青1時間に1,386〜1,782台）",
    "Treiber・Hennecke・Helbing “Congested Traffic States in Empirical Observations and Microscopic Simulations”（2000年） " + a("https://arxiv.org/abs/cond-mat/0002177") + " （車の追従の式 IDM）",
    "町の形、歩く人ごとの速さ、点数のつけ方、車の加速とブレーキは、このページで決めた設定（めやす）です。",
]

ANSWER = ("しんごうきの びょうすうは、<b>ばしょと じかんで ちがいます</b>。おおきな こうさてんでは、あお → きいろ → あか → あおと ひとまわりするのに、"
          "<b>120〜150びょう（2ふん〜2ふんはん）</b>が よく つかわれています。したの まちで、じぶんで びょうすうを きめてみよう。")

STYLE = r"""
.panel h2.sn-h{margin:26px 0 9px;padding:0;border:0;font-size:17px;letter-spacing:.02em;color:var(--ink);display:block}
.sn-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef6f0;border:1.5px dashed #14805f;border-radius:8px;padding:9px 13px;margin:10px 0;font-size:13.5px;line-height:1.6}
.sn-req b{color:#0f6a4e;font-size:12.5px;white-space:nowrap}.sn-req q{quotes:"「" "」";font-weight:800;font-size:15px;overflow-wrap:anywhere}
.sim-head{margin-bottom:12px}.sim-head .cat{display:none}.sim-head h1{margin:4px 0 10px;padding-bottom:10px}
.sn-ans{margin:0;font-size:16.5px;line-height:1.95;font-weight:700}.sn-ans b{background:linear-gradient(transparent 62%,#ffd977 62%)}
.sn-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:0}.sn-tabs button{font:inherit;font-weight:800;font-size:14.5px;line-height:1.35;min-height:58px;border:0;background:#e4ded0;color:#4b4f55;padding:7px 3px;cursor:pointer;box-shadow:inset 0 -5px 8px -5px rgba(60,40,20,.25)}.sn-tabs button:first-child{border-radius:12px 0 0 0}.sn-tabs button:last-child{border-radius:0 12px 0 0}.sn-tabs .on{background:#2b3238;color:#fff;box-shadow:inset 0 4px 0 #2fd6a0}
.sn-stage{position:relative;border-radius:0 0 14px 14px;overflow:hidden;background:#2b3238;box-shadow:0 10px 26px rgba(40,30,20,.22);-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.sn-view{position:relative;height:540px;overflow:hidden;background:#e5b08c}#snCv{position:absolute;inset:0;width:100%;height:100%;display:block;touch-action:pan-y}
.sn-no{position:absolute;inset:0;display:grid;place-items:center;margin:0;padding:24px;font-weight:800;color:#5b3a2a;text-align:center}
.sn-dial{position:absolute;left:8px;top:8px;width:104px;height:104px;pointer-events:none}.sn-dl{position:absolute;left:8px;top:114px;width:104px;margin:0;text-align:center;font-size:11px;font-weight:800;line-height:1.35;color:#fff;text-shadow:0 1px 3px #2a1a12,0 0 6px #2a1a12;pointer-events:none}
.sn-tag{position:absolute;left:0;top:0;background:rgba(43,50,56,.88);color:#fff;font-weight:800;font-size:12.5px;padding:3px 9px;border-radius:5px;white-space:nowrap;pointer-events:none;opacity:0;transition:opacity .2s}.sn-tag::after{content:"";position:absolute;left:50%;bottom:-6px;margin-left:-6px;border:6px solid transparent;border-bottom:0;border-top-color:rgba(43,50,56,.88)}.sn-tag.hot{background:#cf3d2a}.sn-tag.hot::after{border-top-color:#cf3d2a}
.sn-tools{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px}.sn-tools button{border:0;border-radius:7px;background:rgba(43,50,56,.78);color:#fff;font:inherit;font-weight:800;font-size:12.5px;min-height:40px;min-width:52px;padding:6px 9px;cursor:pointer}
.sn-cta{position:absolute;left:50%;bottom:16px;transform:translateX(-50%);width:calc(100% - 32px);max-width:420px;border:0;border-radius:10px;background:#ffc423;color:#2b2210;font:inherit;font-weight:800;font-size:16px;min-height:60px;cursor:pointer;box-shadow:0 5px 0 #b27f08,0 12px 22px rgba(30,20,10,.35)}.sn-cta b{font-size:19px;margin-left:4px}.sn-cta:active{transform:translate(-50%,3px);box-shadow:0 2px 0 #b27f08}
.sn-chip{position:absolute;left:50%;top:46%;transform:translate(-50%,-50%) scale(.7);opacity:0;margin:0;background:#fffaf0;color:#2b3238;border-radius:8px;padding:10px 18px;font-weight:900;font-size:18px;white-space:nowrap;pointer-events:none;box-shadow:0 8px 24px rgba(30,20,10,.4);transition:opacity .15s,transform .22s cubic-bezier(.2,1.8,.5,1)}.sn-chip.on{opacity:1;transform:translate(-50%,-50%) scale(1)}.sn-chip.good{background:#d3f7e6;color:#0c5a41}.sn-chip.bad{background:#cf3d2a;color:#fff}.sn-chip.seg{background:#2b3238;color:#ffd977;font-size:21px}
.sn-fade{position:absolute;inset:0;background:#1d2226;opacity:0;pointer-events:none;transition:opacity .5s}.sn-fade.on{opacity:1;transition:none}
.sn-pad{padding:12px 12px 16px;background:#2b3238}.g-btn,.k-btn{display:block;width:100%;border:0;border-radius:14px;font:inherit;font-weight:900;cursor:pointer;touch-action:manipulation}
.g-btn{min-height:92px;font-size:29px;letter-spacing:.06em;color:#083a2b;background:radial-gradient(ellipse at 50% 22%,#8ff5d0,#2fd6a0 58%,#1ab585);box-shadow:0 7px 0 #0f7c5a}.g-btn:active,.g-btn.hit{transform:translateY(6px);box-shadow:0 1px 0 #0f7c5a}.g-btn.hit{filter:saturate(.35)}
.k-btn{min-height:92px;display:flex;align-items:center;gap:14px;text-align:left;padding:10px 16px;color:#2b2210;background:linear-gradient(#ffd95f,#ffbe1a);box-shadow:0 7px 0 #b27f08}.k-btn:active{transform:translateY(6px);box-shadow:0 1px 0 #b27f08}.k-btn span{min-width:0}.k-btn b{display:block;font-size:22px;line-height:1.3}.k-btn small{display:block;font-size:14px;font-weight:800;line-height:1.4}.k-btn>i{flex:0 0 56px;height:56px;border-radius:50%;border:5px solid #2d3432;background:#2ff0ae;box-shadow:inset 0 -6px 10px rgba(0,0,0,.25),0 0 14px rgba(47,240,174,.5)}.k-btn>i.y{background:#fff06a}.k-btn>i.r{background:#ff4a33}.k-btn.busy{background:#8f9499;box-shadow:0 7px 0 #62676c;color:#fff}.k-btn.care{background:repeating-linear-gradient(-45deg,#ffcf45 0 16px,#f3a93a 16px 32px)}
.g-top{position:absolute;left:10px;top:10px;display:flex;align-items:center;gap:8px;color:#fff;font-weight:900;font-size:17px;background:rgba(43,50,56,.82);border-radius:8px;padding:6px 11px}.g-dots{display:flex;gap:5px}.g-dots i{width:32px;height:24px;border-radius:5px;background:rgba(255,255,255,.16);font-style:normal;font-size:12.5px;display:grid;place-items:center;color:#14181d}.g-dots .a{background:#2fd6a0}.g-dots .b{background:#ffc423}.g-dots .c{background:#ff8b78}
.g-card{position:absolute;left:10px;top:58px;background:rgba(43,50,56,.86);color:#fff;border-radius:8px;padding:8px 12px;font-size:13.5px;font-weight:800;display:grid;gap:5px}.g-card b{font-size:12px;color:#ffd977}.g-card em{font-style:normal}.g-card span{display:flex;align-items:center;gap:7px}.lampbox{width:19px;height:19px;border-radius:50%;background:#4b5359;border:2px solid #14181d}.lampbox.g{background:#2ff0ae;box-shadow:0 0 9px #2ff0ae}.lampbox.y{background:#ffc423;box-shadow:0 0 9px #ffc423}.lampbox.r{background:#ff4a33;box-shadow:0 0 9px #ff4a33}
.g-gauge{position:absolute;left:10px;right:10px;bottom:12px;height:26px;border-radius:7px;background:rgba(43,50,56,.86);overflow:hidden}.g-gauge i{position:absolute;left:3px;top:3px;bottom:3px;max-width:calc(100% - 6px);background:repeating-linear-gradient(90deg,#ff6a55 0 13px,#d8452f 13px 15px);border-radius:4px}.g-gauge span{position:absolute;inset:0;text-align:center;font-size:12.5px;font-weight:800;color:#fff;line-height:26px;text-shadow:0 1px 2px #000}
.k-top{position:absolute;left:8px;right:68px;top:8px;background:rgba(43,50,56,.86);border-radius:9px;padding:9px 11px 8px;color:#fff;font-weight:800;font-size:12.5px}.k-tb{height:5px;border-radius:3px;background:rgba(255,255,255,.18);overflow:hidden}.k-tb i{display:block;height:100%;background:#ffc423}.k-r{display:flex;justify-content:space-between;align-items:baseline;margin:5px 0 3px;font-size:13px}.k-r b{font-size:14.5px;color:#ffd977}.k-r span b{color:#fff;font-size:18px;font-variant-numeric:tabular-nums}.k-bar{display:grid;grid-template-columns:30px 1fr 50px;gap:7px;align-items:center;line-height:1.5}.k-bar div{height:11px;border-radius:3px;background:rgba(255,255,255,.16);overflow:hidden}.k-bar i{display:block;height:100%;background:#2fd6a0;border-radius:3px}.k-bar i.over{background:#ff7a5e}.k-bar.rv i{background:#aab1b8}.k-bar b{text-align:right;font-variant-numeric:tabular-nums}
.k-amb{position:absolute;left:8px;top:118px;margin:0;background:#cf3d2a;color:#fff;font-weight:900;font-size:13.5px;border-radius:6px;padding:5px 11px}
.sn-over{position:absolute;inset:0;z-index:5;background:rgba(29,34,38,.5);display:flex;padding:12px;overflow:hidden auto}.sn-card{background:#fffaf0;color:var(--ink);border-radius:12px;padding:16px 15px 13px;width:100%;max-width:400px;margin:auto;text-align:center;box-shadow:0 14px 40px rgba(0,0,0,.4);animation:snIn .32s cubic-bezier(.2,1.4,.4,1)}@keyframes snIn{from{transform:translateY(26px) scale(.95)}}
.sn-card p{margin:0}.sn-card .t0{font-size:23px;font-weight:900}.sn-card .d{font-size:14px;line-height:1.75;margin:7px 0 11px;text-align:left}.sn-card .k{font-size:13px;font-weight:800;color:var(--ink-2)}.sn-card .big{font-size:50px;font-weight:900;line-height:1.1;color:#14805f}.sn-card .big small{font-size:19px;margin-left:3px}.sn-card .t{font-size:16px;font-weight:900;margin:3px 0 6px}.sn-card svg{width:100%;height:auto;max-height:96px;background:#f4eedf;border-radius:6px}
.sn-card ul{list-style:none;margin:6px 0;padding:0;font-size:13px;text-align:left}.sn-card li{display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid var(--line);padding:3px 2px;line-height:1.5}.sn-card .tip{font-size:13px;line-height:1.6;background:#eef6f0;border-radius:7px;padding:8px 10px;margin:6px 0 10px;text-align:left}
.sn-card .lv{display:grid;gap:7px;margin-bottom:11px}.sn-card .lv button{display:flex;align-items:center;justify-content:space-between;gap:8px;font:inherit;border:1.5px solid var(--line);background:#fff;border-radius:9px;min-height:50px;padding:7px 13px;cursor:pointer;color:var(--ink);text-align:left}.sn-card .lv b{font-size:16px;white-space:nowrap}.sn-card .lv small{font-size:12px;color:var(--ink-2);line-height:1.4;text-align:right}.sn-card .lv .on{border-color:#14805f;background:#dff5ea;box-shadow:inset 0 0 0 1.5px #14805f}
.sn-go{display:block;width:100%;border:0;border-radius:10px;font:inherit;font-weight:900;font-size:19px;min-height:54px;color:#fff;background:#14805f;box-shadow:0 4px 0 #0b553e;cursor:pointer;margin-bottom:9px}.sn-go:active{transform:translateY(3px);box-shadow:0 1px 0 #0b553e}.sn-go.sub{background:#ffc423;color:#2b2210;box-shadow:0 4px 0 #b27f08;font-size:16px;min-height:48px}.sn-lk{border:0;background:none;font:inherit;font-size:13.5px;font-weight:700;text-decoration:underline;color:var(--ink-2);min-height:36px;cursor:pointer}
.stars{display:flex;justify-content:center;gap:5px;margin:3px 0!important}.stars i{width:30px;height:30px;background:#ddd6c6;clip-path:polygon(50% 2%,62% 36%,98% 37%,69% 58%,80% 93%,50% 72%,20% 93%,31% 58%,2% 37%,38% 36%)}.stars .on{background:#f0a81c}
.shake{animation:snSh .35s}@keyframes snSh{25%{transform:translateX(-6px)}50%{transform:translateX(5px)}75%{transform:translateX(-3px)}}
.sn-cyc{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:14px 0 5px}.sn-cyc p{margin:0;font-weight:800;font-size:16px}.sn-cyc b{font-size:32px;font-variant-numeric:tabular-nums;color:#14805f}.sn-cyc small{font-size:13px;font-weight:700;color:var(--ink-2)}
.sn-bars{display:grid;grid-template-columns:48px 1fr;gap:5px 8px;align-items:center;font-size:12.5px;font-weight:800}.sn-bars div{display:flex;height:25px;border-radius:5px;overflow:hidden}.sn-bars i{display:grid;place-items:center;font-style:normal;font-size:12.5px;color:#fff;min-width:0;overflow:hidden}.sn-bars .g{background:#1fae80}.sn-bars .y{background:#f0b020}.sn-bars .r{background:#c43c2b}
.sn-seg{display:flex;gap:7px;margin:12px 0}.sn-seg button{flex:1 1 0;min-width:0;border:1.5px solid var(--line);background:#fff;border-radius:8px;padding:8px 4px;min-height:48px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.35;cursor:pointer;color:var(--ink)}.sn-seg button:active{background:#eef6f0}.sn-seg .on{background:#2b3238;border-color:#2b3238;color:#fff}
.sn-talk{margin:10px 0;border-radius:8px;padding:10px 13px;font-size:14.5px;line-height:1.75;background:#eef6f0}.sn-talk.ng{background:#fbe7e1}.sn-talk.hm{background:#fdf3d7}.sn-talk b{font-size:1.08em}
.sn-stats{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:10px 0}.sn-stats div{border:1px solid var(--line);border-radius:8px;padding:7px 11px;background:#fff}.sn-stats span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.sn-stats b{font-size:24px;line-height:1.3;font-variant-numeric:tabular-nums}.sn-stats small{font-size:12.5px;margin-left:2px}.sn-stats .hot{background:#fbe7e1;border-color:#e2a294}
.sn-sl{display:grid;grid-template-columns:1fr;gap:3px 22px;margin:10px 0}.sn-sl label{display:flex;justify-content:space-between;gap:8px;font-size:14px;font-weight:800}.sn-sl label b{color:#0f6a4e;white-space:nowrap}.sn-sl input{width:100%;height:36px;accent-color:#14805f;touch-action:pan-y}
.sn-more{border:1px solid var(--line);border-radius:8px;padding:0 13px;background:#fff}.sn-more summary{cursor:pointer;font-weight:800;font-size:14px;min-height:46px;display:list-item;line-height:46px}.sn-hint{font-size:13.5px;color:var(--ink-2);margin:8px 0;line-height:1.75}
.sn-calc{display:grid;gap:14px}.sn-calc .c{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;padding:0 13px 13px}.sn-calc h3{margin:12px 0 10px;font-size:15px;line-height:1.5}.sn-calc canvas{display:block;width:calc(100% + 26px);margin:0 -13px;height:170px}.sn-calc p{font-size:13.5px;line-height:1.75;margin:5px 0}.sn-calc .r{background:#f4eedf;border-radius:7px;padding:8px 11px;font-weight:700;font-size:14px}.sn-calc .r b{white-space:nowrap;font-size:1.25em;color:#b23222}.sn-calc .btn{width:100%;min-height:46px;padding:9px;margin-top:6px;font-size:14px}
.sn-cvs{display:block;width:100%;height:250px;border:1px solid var(--line);border-radius:10px;margin:0 0 10px}.sn-wv{display:block;width:100%;height:440px;border:1px solid var(--line);border-radius:10px;margin-bottom:10px}.sn-chk{display:flex;gap:9px;align-items:center;min-height:44px;font-weight:700;font-size:14px}.sn-chk input{width:21px;height:21px;accent-color:#14805f}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article h3{font-size:16px;margin:18px 0 6px}.sn-f{text-align:center;font-weight:800;font-size:1.08em}.sn-quiz details{border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:8px 0;background:#fff}.sn-quiz summary{cursor:pointer;font-weight:700}.sn-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}#resultPanel{animation:none;transform:none;filter:none;backdrop-filter:none;contain:none}
@media (min-width:768px){.sim-head h1 br{display:none}.sn-tabs br{display:none}.sn-view{height:560px}.sn-stats{grid-template-columns:repeat(4,1fr)}.sn-sl{grid-template-columns:1fr 1fr}.sn-sl.one,.sn-calc .sn-sl{grid-template-columns:1fr}.sn-calc{grid-template-columns:repeat(3,minmax(0,1fr))}.sn-calc .c{display:flex;flex-direction:column}.sn-calc .btn{margin-top:auto}.k-top{right:auto;width:360px}.sn-pad{display:flex;justify-content:center}.sn-pad>*{max-width:560px}.sn-dial{width:128px;height:128px}.sn-dl{top:138px;width:128px}.sn-pad[hidden]{display:none!important}#bSw{max-width:320px;display:block;margin:0 auto}}
@media (max-width:760px){.sn-view{height:min(480px,62vh)}.wrap .panel#resultPanel{padding-left:12px;padding-right:12px}}
@media (prefers-reduced-motion:reduce){.sn-card,.shake{animation:none}}
.g-card.solo>:not(.me){display:none}
.gv .sn-chip{top:68%}.sn-card .big.ng{color:#b23222}
.k-rad{display:block;width:100%;height:64px;margin:0 0 10px}#pGame{padding-top:8px}.k-btn{min-height:78px}.k-btn.hot{background:linear-gradient(#a7ffd9,#2fd6a0);box-shadow:0 7px 0 #0f7c5a}.sn-go:disabled{filter:saturate(.3)}
@media (min-width:768px){#pGame{flex-direction:column;align-items:center}}
@media (max-width:760px){.sn-view{height:min(480px,58vh)}}
.k-rt{margin:0 0 3px;padding-left:74px;color:#ffd977;font-size:12px;font-weight:800;line-height:1.4;width:100%;box-sizing:border-box}.k-rt span{color:#c9ced3;margin-right:14px}
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="sn-tabs" id="snTabs" role="group" aria-label="あそびを えらぶ">
      <button type="button" data-m="main" class="on">秒数を<br>きめる</button>
      <button type="button" data-m="guess">いつ青？<br>あてっこ</button>
      <button type="button" data-m="game">町の<br>信号係</button>
    </div>
    <div id="snStage" class="sn-stage">
      <div class="sn-view" id="snView">
        <canvas id="snCv" aria-label="ななめ上から見た町の交差点。車と人が、信号にあわせて動いています"></canvas>
        <p class="sn-no" id="snNo">町に あかりを つけています…</p>
        <div id="snTags" aria-hidden="true"></div>
        <div id="hMain"><canvas id="snDial" class="sn-dial" aria-label="大通りの信号の、のこり秒数"></canvas><p class="sn-dl">外がわ＝大通り<br>内がわ＝横道</p></div>
        <div id="hGuess" hidden>
          <div class="g-top"><span id="gRound">1／3</span><div id="gDots" class="g-dots"></div></div>
          <div class="g-card" id="gCard"><b class="me">目の前の信号</b><span class="me"><i id="gMe" class="lampbox r"></i>歩く人 <em id="gMeT">赤</em></span><b>横の信号</b><span><i id="gPed" class="lampbox"></i>歩く人 <em id="gPedT"></em></span><span><i id="gCar" class="lampbox"></i>車 <em id="gCarT"></em></span></div>
          <div class="g-gauge" id="gGauge"><i></i><span>青までの ゲージ</span></div>
        </div>
        <div id="hGame" hidden>
          <div class="k-top"><div class="k-tb"><i id="kTb"></i></div><div class="k-r"><b id="kSeg"></b><span>あと <b id="kTime"></b>秒</span></div>
            <div class="k-bar"><span>きみ</span><div><i id="kMe"></i></div><b id="kMeN"></b></div><div class="k-bar rv"><span>目標</span><div><i id="kRv"></i><u id="kTgt"></u></div><b id="kRvN"></b></div></div>
          <p class="k-amb" id="kAmb" hidden></p>
        </div>
        <p class="sn-chip" id="snChip" aria-live="polite"></p>
        <button type="button" class="sn-cta" id="snCta" hidden>いつ 青になる？ <b>あてっこする</b></button>
        <div class="sn-tools"><button type="button" id="bSnd" aria-pressed="false">音 切</button><button type="button" id="bSky" aria-label="時間と天気をかえる">夕方</button><button type="button" id="bSpd" aria-label="はやさをかえる">×1</button></div>
        <div class="sn-fade" id="snFade"></div>
      </div>
      <div class="sn-pad" id="pGuess" hidden><button type="button" class="g-btn" id="gBtn">いま 青！</button></div>
      <div class="sn-pad" id="pGame" hidden><p class="k-rt"><span>← 信号</span>これから来る車</p><canvas id="kRad" class="k-rad" aria-label="これから来る車と、待っている人の数"></canvas><button type="button" class="k-btn" id="kBtn"><i id="kLm" class="g"></i><span><b id="kB1"></b><small id="kB2"></small></span></button></div>
      <div class="sn-over" id="snOver" hidden></div>
    </div>

    <div id="ctlMain">
      <div class="sn-cyc"><p>ひとまわり <b id="cycN"></b> 秒</p><small id="cycS"></small></div>
      <div class="sn-bars" aria-hidden="true"><span>大通り</span><div id="barM"></div><span>横道</span><div id="barS"></div></div>
      <div class="sn-seg" id="snPre" role="group" aria-label="おすすめの秒数"><button type="button" data-v="fast">みじかい</button><button type="button" data-v="calc">計算で きめる</button><button type="button" data-v="long">ながい</button></div>
      <p class="sn-talk" id="snTalk" aria-live="polite"></p>
      <div class="sn-stats"><div><span>車1台の おくれ</span><b id="stW"></b></div><div><span>いちばん長い列</span><b id="stQ"></b></div><div><span>わたりきれなかった人</span><b id="stL"></b></div><div><span>赤で入った車</span><b id="stR"></b></div></div>
      <div id="fixOnly" class="sn-sl">
        <div><label for="i_g0"><span>大通りの 青</span><b id="o_g0"></b></label><input type="range" id="i_g0" min="10" max="120" step="1"></div>
        <div><label for="i_g1"><span>横道の 青</span><b id="o_g1"></b></label><input type="range" id="i_g1" min="6" max="90" step="1"></div>
        <div><label for="i_y"><span>黄色</span><b id="o_y"></b></label><input type="range" id="i_y" min="1" max="6" step="0.5"></div>
        <div><label for="i_ar"><span>全部 赤</span><b id="o_ar"></b></label><input type="range" id="i_ar" min="0" max="5" step="0.5"></div>
      </div>
      <p class="sn-hint" id="actNote" hidden>この信号は、車や人を見つけて、青の長さを 自分で変えます。秒数のつまみは 使いません。</p>
      <details class="sn-more"><summary>車の多さ・速さ・信号の種類を 変える</summary>
        <div class="sn-seg" id="snType" role="group" aria-label="信号の種類"><button type="button" data-v="fixed">時間で 切りかわる</button><button type="button" data-v="act">車を 見つける（感知器）</button></div>
        <div class="sn-sl">
          <div><label for="i_q0"><span>大通りの車（1車線）</span><b id="o_q0"></b></label><input type="range" id="i_q0" min="100" max="900" step="50"></div>
          <div><label for="i_q1"><span>横道の車（1車線）</span><b id="o_q1"></b></label><input type="range" id="i_q1" min="50" max="700" step="50"></div>
          <div><label for="i_v0"><span>車の速さ</span><b id="o_v0"></b></label><input type="range" id="i_v0" min="30" max="60" step="10"></div>
        </div></details>
    </div>

    <div id="snCalc">
      <h2 class="sn-h">なぜ その秒数？ 3つの計算</h2>
      <div class="sn-calc">
        <div class="c"><h3>① 歩く人の青 ＝ 道のはば ÷ 歩く速さ</h3><canvas id="cvA" aria-label="横断歩道を歩く人"></canvas><div class="sn-sl"><div><label for="i_m"><span>道のはば</span><b id="o_m"></b></label><input type="range" id="i_m" min="6" max="40" step="1" value="13"></div></div><p class="r" id="rA"></p><p>1秒に1m歩く人が、わたりきれる長さです。広い道ほど、青が長くなります。</p><button type="button" class="btn btn-ghost" id="tA">半分の秒数にしたら？ 町で見る</button></div>
        <div class="c"><h3>② 黄色 ＝ 気づく1秒 ＋ 止まる時間</h3><canvas id="cvB" aria-label="黄色を見て止まる車"></canvas><div class="sn-sl"><div><label for="i_cv"><span>車の速さ</span><b id="o_cv"></b></label><input type="range" id="i_cv" min="30" max="70" step="5" value="40"></div></div><p class="r" id="rB"></p><p>速い道ほど、止まるのに長くかかります。だから、黄色も長くなります。</p><button type="button" class="btn btn-ghost" id="tB">この黄色を 町でためす</button></div>
        <div class="c"><h3>③ ひとまわり ＝ 車の多さで決まる</h3><canvas id="cvC" aria-label="ひとまわりの円グラフ"></canvas><div class="sn-sl"><div><label for="i_c0"><span>大通り（1車線・1時間）</span><b id="o_c0"></b></label><input type="range" id="i_c0" min="100" max="900" step="50" value="500"></div><div><label for="i_c1"><span>横道（1車線・1時間）</span><b id="o_c1"></b></label><input type="range" id="i_c1" min="50" max="700" step="50" value="250"></div></div><p class="r" id="rC"></p><p>車が多いほど、ひとまわりを長くします。</p><button type="button" class="btn btn-ghost" id="tC">この秒数を 町でためす</button></div>
      </div>
      <h2 class="sn-h">実験：ひとまわりは、短いほど いい？</h2>
      <p class="sn-hint">上の町と同じ車を、12とおりの長さで走らせて、1台あたりのおくれを くらべます。</p>
      <canvas id="cvS" class="sn-cvs" aria-label="ひとまわりの長さと、おくれのグラフ"></canvas>
      <button type="button" class="btn btn-primary" id="bSw">しらべる</button>
      <p class="sn-hint" id="swT" aria-live="polite"></p>
    </div>

    <h2 class="sn-h" id="wave">実験：となりの信号と ずらすと「青の波」ができる</h2>
    <p class="sn-hint">信号が5つ ならんだ道です。青になる時間を、1つずつ ずらしてみましょう。グラフは、右へ行くほど時間がたち、上へ行くほど遠くです。</p>
    <canvas id="wvCv" class="sn-wv" aria-label="5つの信号と車の、時間ときょりのグラフ"></canvas>
    <div class="sn-sl one"><div><label for="i_off"><span>となりとの ずらし</span><b id="o_off"></b></label><input type="range" id="i_off" min="0" max="59" step="1"></div></div>
    <p class="sn-talk" id="wT" aria-live="polite"></p>
    <div class="sn-stats"><div><span>1回も止まらない車</span><b id="wZ"></b></div><div><span>1台が止まる回数</span><b id="wS"></b></div><div><span>じっさいに進む速さ</span><b id="wK"></b></div><div><span>はんたい向きで止まらない車</span><b id="wB"></b></div></div>
    <div class="sn-seg"><button type="button" id="w0">いっせいに青</button><button type="button" id="wFit">ぴったり<br>ずらす</button><button type="button" id="w60">時速60kmで いそぐ</button></div>
    <div class="sn-sl"><div><label for="i_wd"><span>信号と信号の きょり</span><b id="o_wd"></b></label><input type="range" id="i_wd" min="150" max="500" step="10"></div><div><label for="i_wv"><span>車の速さ</span><b id="o_wv"></b></label><input type="range" id="i_wv" min="25" max="60" step="5"></div></div>
    <label class="sn-chk"><input type="checkbox" id="cBack"> はんたい向きの車も 走らせる</label>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button><button class="btn btn-ghost" id="copyBtn">結果をコピー</button></div>
  </section>
"""

CORE = r"""
// ===== 計算（絵とは別。node でも動く）。長さは m、時間は 秒 =====
const Core = (() => {
  const G = { MW: 6.5, SW: 3.5, PX: 6.5, PZ: 9.5, stop: [10.5, 13.5], box: [12, 15], start: 150, end: 60 };
  const DT = 1 / 30, SAT = 1700, WALK = 1.0;   // SAT：青1時間に1車線を通れる台数（このページの計算用）
  const BLINK = [4, 7];                        // 歩行者の点滅：横断歩道の長さの半分 ÷ 1.0m/秒（切り上げ）
  const LEN = [2 * G.SW, 2 * G.MW];            // わたる長さ：横道 7m、大通り 13m
  const TYPES = { kei: 3.4, sedan: 4.4, taxi: 4.4, van: 4.8, truck: 6.6, bus: 9.5, amb: 5.4 };
  // 車線：ph 0 = 大通り、1 = 横道。左側通行
  const LANES = [{ ax: 'x', dir: 1, off: -1.7, ph: 0 }, { ax: 'x', dir: 1, off: -4.9, ph: 0 }, { ax: 'x', dir: -1, off: 1.7, ph: 0 }, { ax: 'x', dir: -1, off: 4.9, ph: 0 }, { ax: 'z', dir: -1, off: -1.75, ph: 1 }, { ax: 'z', dir: 1, off: 1.75, ph: 1 }];
  // 横断歩道：0,1 = 大通りをわたる（横道の青といっしょ）、2,3 = 横道をわたる（大通りの青といっしょ）
  const CW = [{ ax: 'z', at: -G.PX, ph: 1, len: 13 }, { ax: 'z', at: G.PX, ph: 1, len: 13 }, { ax: 'x', at: G.PZ, ph: 0, len: 7 }, { ax: 'x', at: -G.PZ, ph: 0, len: 7 }];
  const KIND = { otona: 1.25, kodomo: 0.95, obaa: 0.7 };
  function rng(s) { let a = (s >>> 0) || 1; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
  // ---- なぜその秒数？の式 ----
  const yellow = (kmh, a = 3, t = 1) => t + kmh / 3.6 / (2 * a);               // 反応の時間 ＋ 速さ÷(2×ブレーキ)
  const stopDist = (kmh, a = 3, t = 1) => kmh / 3.6 * t + (kmh / 3.6) ** 2 / (2 * a);
  const pedGreen = (m, v = WALK) => m / v, pedBlink = (m, v = WALK) => m / 2 / v;
  function webster(q0, q1, L, S = SAT) { const y0 = q0 / S, y1 = q1 / S, Y = y0 + y1; if (Y >= .95) return { Y, y0, y1, C: Infinity, g0: 0, g1: 0 }; const C = (1.5 * L + 5) / (1 - Y), g = C - L; return { Y, y0, y1, C, g0: g * y0 / Y, g1: g * y1 / Y }; }
  // 計算の秒数に、歩行者がわたれる時間を足りるだけ入れた「この町の計画」
  function plan(q0, q1, y = 3, ar = 2) { const L = 2 * (y + ar), w = webster(q0, q1, L), min0 = LEN[0] / WALK + BLINK[0], min1 = LEN[1] / WALK + BLINK[1]; const k = isFinite(w.C) ? w : { ...w, C: 150, g0: 140 * w.y0 / w.Y, g1: 140 * w.y1 / w.Y };
    const g1 = Math.max(min1, Math.round(k.g1)), g0 = Math.max(min0, Math.round(g1 > k.g1 ? g1 * k.y0 / k.y1 : k.g0)); return { w, g0: Math.min(g0, 110), g1: Math.min(g1, 90), min0, min1 }; }

  // ---- 交差点 ----
  class Sim {
    constructor(o = {}) {
      this.o = { v0: 40, y: 3, ar: 2, g: [30, 20], type: 'fixed', wet: 0, flow: [500, 250], pedRate: 9, seed: 1, list: null, ...o };
      this.r = rng(this.o.seed); this.t = 0; this.lanes = LANES.map(() => []); this.hold = LANES.map(() => []); this.peds = []; this.id = 1; this.ev = [];
      this.sig = { ph: 0, st: 'G', t: 0, n: 0 }; this.req = false; this.next = LANES.map((l, i) => this.r() * 3600 / Math.max(1, this.flowOf(i))); this.pnext = 1; this.li = 0; this.lp = 0;
      this.st = { wait: 0, cars: 0, delay: 0, peds: 0, pwait: 0, late: 0, red: 0, out: 0, near: 0, ambWait: 0 };
    }
    flowOf(i) { return this.o.flow[LANES[i].ph]; }
    get v0() { return this.o.v0 / 3.6 * (this.o.wet ? .85 : 1); }
    gLen(ph) { return this.o.g[ph]; }
    blink(ph) { return this.o.type === 'fixed' ? Math.min(BLINK[ph], this.o.g[ph] * .5) : BLINK[ph]; }
    // 車の信号（0青 1黄 2赤）と、歩行者の信号（0青 1点滅 2赤）
    car(ph) { const s = this.sig; return s.ph !== ph ? 2 : s.st === 'Y' ? 1 : s.st === 'R' ? 2 : 0; }
    ped(ph) { const s = this.sig; return s.ph !== ph ? 2 : s.st === 'G' ? 0 : s.st === 'B' ? 1 : 2; }
    // つぎに ph が青になるまでの秒（時間で動く信号のとき）
    toGreen(ph) { const s = this.sig, o = this.o, d = { G: this.gLen(s.ph) - this.blink(s.ph), B: this.blink(s.ph), Y: o.y, R: o.ar }; if (s.ph === ph && (s.st === 'G' || s.st === 'B')) return 0; let t = d[s.st] - s.t; const seq = ['G', 'B', 'Y', 'R']; for (let i = seq.indexOf(s.st) + 1; i < 4; i++) t += d[seq[i]]; if (s.ph === ph) t += this.gLen(1 - ph) + o.y + o.ar; return t; }
    left() { const s = this.sig, o = this.o; if (o.type !== 'fixed' && s.st === 'G') return null; return s.st === 'G' ? this.gLen(s.ph) - s.t : s.st === 'B' ? this.blink(s.ph) - s.t : s.st === 'Y' ? o.y - s.t : o.ar - s.t; }
    queue(i) { let n = this.hold[i].length; for (const c of this.lanes[i]) if (c.s < -G.stop[LANES[i].ph] + .5 && c.v < 1.4) n++; return n; }
    set(st) { const s = this.sig; s.st = st; s.t = 0;
      if (st === 'Y') { const st0 = -G.stop[s.ph]; this.lanes.forEach((L, i) => { if (LANES[i].ph !== s.ph) return; for (const c of L) if (c.s < st0) { const d = st0 - c.s, b = this.o.wet ? 2.2 : 3; c.go = d < c.v * 1 + c.v * c.v / (2 * b); } });
        for (const p of this.peds) if (p.st === 'cross' && CW[p.cw].ph === s.ph && p.len - p.x > .4) { if (!p.late) { p.late = true; this.st.late++; this.ev.push({ k: 'late', p }); } } }
      if (st === 'R') for (const L of this.lanes) for (const c of L) if (c.go && c.s < -G.stop[LANES[c.lane].ph]) c.redGo = true;
      if (st === 'G') { s.ph = 1 - s.ph; s.n++; this.req = false; for (const L of this.lanes) for (const c of L) c.go = false; this.ev.push({ k: 'green', ph: s.ph }); }
      if (st === 'B') this.ev.push({ k: 'blink', ph: s.ph }); if (st === 'Y') this.ev.push({ k: 'yellow', ph: s.ph });
    }
    signal(dt) { const s = this.sig, o = this.o; s.t += dt;
      if (s.st === 'G') { let sw = false; if (o.type === 'fixed') sw = s.t >= this.gLen(s.ph) - this.blink(s.ph); else if (o.type === 'hand') sw = this.req && s.t > 1; else sw = this.sensor(s.ph, s.t); if (sw) this.set('B'); }
      else if (s.st === 'B') { if (s.t >= (o.type === 'fixed' || this.peds.some(p => p.st === 'cross' && CW[p.cw].ph === s.ph) ? this.blink(s.ph) : 1)) this.set('Y'); } else if (s.st === 'Y') { if (s.t >= o.y) this.set('R'); } else if (s.t >= o.ar) this.set('G'); }
    // 感知器：青のほうに車が来なくなり、赤のほうにだれか待っていたら切りかえる
    sensor(ph, t) { const o = this.o, min = LEN[ph] / WALK, max = o.maxG || [45, 30][ph]; let near = 0, want = 0, slow = false; this.lanes.forEach((L, i) => { const l = LANES[i]; for (const c of L) if (c.s < -G.stop[l.ph]) { if (l.ph === ph) { if (-G.stop[l.ph] - c.s < 30) near++; } else if (c.v < 1.4 || -G.stop[l.ph] - c.s < 25) want++; } });
      for (const p of this.peds) { const c = CW[p.cw]; if (c.ph !== ph && p.st === 'wait') want++; if (c.ph === ph && p.st === 'cross' && (p.len - p.x) / p.v > BLINK[ph]) slow = true; }
      if (o.eye && slow) return false; const cross = this.peds.some(p => CW[p.cw].ph === ph && p.st === 'cross'); if (t < (cross ? min : 5)) return false; return want > 0 && (near === 0 || t > max); }
    spawnCar(lane, type, t0) { const L = this.lanes[lane], last = L[L.length - 1], len = TYPES[type]; if (last && last.s - last.len < -G.start + 6) return false; const c = { id: this.id++, lane, type, len, s: -G.start, ps: -G.start, v: this.v0, a: 0, t0, w: 0, col: this.r() }; if (last) { const gap = last.s - last.len - c.s; c.v = Math.min(c.v, last.v + Math.sqrt(Math.max(0, gap - 4))); } L.push(c); return true; }
    addPed(q) { const cw = CW[q.cw], n = this.peds.filter(p => p.cw === q.cw && p.d === q.d && p.st !== 'cross' && p.st !== 'out').length; this.peds.push({ id: this.id++, cw: q.cw, d: q.d, kind: q.kind, v: KIND[q.kind] * (1 + (this.r() - .5) * .12), len: cw.len, st: 'in', x: -14, px: -14, lat: [0, 1.15, -1.15, .55, -.6][n % 5], back: Math.floor(n / 3) * .8, w: 0, look: Math.floor(this.r() * 1000), ph: this.r() * 6, late: false }); }
    arrivals() { const o = this.o; if (o.list) { while (this.li < o.list.cars.length && o.list.cars[this.li].t <= this.t) { const c = o.list.cars[this.li++]; this.hold[c.lane].push(c); } while (this.lp < o.list.peds.length && o.list.peds[this.lp].t <= this.t) this.addPed(o.list.peds[this.lp++]); }
      else { LANES.forEach((l, i) => { while (this.t >= this.next[i]) { const f = this.flowOf(i), q = this.r(); if (f > 0 && this.hold[i].length < 60) this.hold[i].push({ t: this.next[i], type: q < .3 ? 'kei' : q < .62 ? 'sedan' : q < .72 ? 'taxi' : q < .88 ? 'van' : q < .97 ? 'truck' : 'bus' }); const m = 3600 / Math.max(1, f), h = Math.min(1.9, m * .8); this.next[i] += h - Math.log(1 - this.r() * .999) * (m - h); } });
        while (this.t >= this.pnext) { if (o.pedRate > 0 && this.peds.length < 26) { const q = this.r(); this.addPed({ cw: this.r() < .6 ? (this.r() < .5 ? 0 : 1) : (this.r() < .5 ? 2 : 3), d: this.r() < .5 ? 1 : -1, kind: q < .55 ? 'otona' : q < .8 ? 'kodomo' : 'obaa' }); } this.pnext += -Math.log(1 - this.r() * .999) * 60 / Math.max(.5, o.pedRate); } }
      this.hold.forEach((H, i) => { if (H.length && this.spawnCar(i, H[0].type, H[0].t)) H.shift(); }); }
    step(dt = DT) {
      const o = this.o, S = this.st; this.t += dt; this.signal(dt); this.arrivals();
      const a = o.wet ? 1.3 : 1.8, b = o.wet ? 1.9 : 2.4, T = o.wet ? 1.5 : 1.15, s0 = 2, v0 = this.v0, rab = 2 * Math.sqrt(a * b);
      // 横断歩道に人がのこっている？ 交差点の中に、反対の車がのこっている？
      const pb = [false, false], bx = [false, false]; for (const p of this.peds) if (p.st === 'cross' && p.x > -.2 && p.x < p.len + .1) pb[1 - CW[p.cw].ph] = true;
      this.lanes.forEach((L, i) => { const ph = LANES[i].ph; for (const c of L) if (c.s > -G.stop[ph] + 1 && c.s - c.len < 5) bx[1 - ph] = true; });
      this.lanes.forEach((L, i) => { const ph = LANES[i].ph, line = -G.stop[ph], cs = this.car(ph), blocked = pb[ph] || bx[ph];
        for (let k = 0; k < L.length; k++) { const c = L[k], vf = c.type === 'amb' ? v0 * 1.15 : c.type === 'bus' || c.type === 'truck' ? v0 * .95 : v0; c.ps = c.s; let acc = a * (1 - (c.v / vf) ** 4), gap = 1e9, dv = 0;
          if (k) { const f = L[k - 1]; gap = f.s - f.len - c.s; dv = c.v - f.v; const q = s0 + Math.max(0, c.v * T + c.v * dv / rab); acc -= a * (q / Math.max(.3, gap)) ** 2; }
          const mustStop = c.s < line && (cs === 0 ? blocked && !c.free : !c.go); if (cs === 0 && !blocked && line - c.s < 12) c.free = true; if (cs !== 0) c.free = false;
          if (mustStop) { const g = line - c.s + .3; const q = 1 + Math.max(0, c.v * T * .6 + c.v * c.v / rab); acc = Math.min(acc, a * (1 - (c.v / vf) ** 4 - (q / Math.max(.3, g)) ** 2)); }
          acc = clamp(acc, -7.5, a); c.a += (acc - c.a) * Math.min(1, dt * 8); let v = Math.max(0, c.v + acc * dt); c.s += (c.v + v) / 2 * dt; if (k && c.s > L[k - 1].s - L[k - 1].len - .4) { c.s = Math.max(c.ps, L[k - 1].s - L[k - 1].len - .4); v = Math.min(v, L[k - 1].v); } c.v = v;
          if (c.v < 1.4 && c.s < line + .5) { const w = c.type === 'amb' ? 10 : 1; c.w += dt; S.wait += dt * w; if (w > 1) S.ambWait += dt; }
          if (c.ps < line && c.s >= line) { S.out++; if (c.redGo || cs === 2) { S.red++; this.ev.push({ k: 'red', c }); } }
          if (c.ps < G.end && c.s >= G.end) { S.cars++; S.delay += Math.max(0, this.t - c.t0 - (G.start + G.end) / vf); } }
        while (L.length && L[0].s > 130) L.shift(); S.wait += this.hold[i].length * dt; });
      for (const p of this.peds) { const cw = CW[p.cw], L = this.ped(cw.ph); p.px = p.x;
        if (p.st === 'in') { const g = -.7 - p.back; p.x += Math.min(p.v * 1.25 * dt, Math.max(0, g - p.x)); if (p.x >= g - .02) p.st = 'wait'; }
        if (p.st === 'wait') { const slow = p.kind !== 'otona'; if (L === 0 && (!slow || this.sig.t < 2)) { p.st = 'cross'; } else { p.w += dt; S.wait += dt; S.pwait += dt; } }
        else if (p.st === 'cross') { let v = p.v; if (p.kind === 'otona' && L !== 0) v = 2.3; else if (p.kind === 'kodomo' && L !== 0) v = 1.3; p.x += v * dt; if (p.x >= p.len + .3) { p.st = 'out'; S.peds++; if (p.kind !== 'otona') this.ev.push({ k: p.late ? 'lateok' : 'ok', p }); } }
        else if (p.st === 'out') p.x += p.v * 1.2 * dt; }
      if (this.peds.length && this.peds.some(p => p.x > p.len + 15)) this.peds = this.peds.filter(p => p.x <= p.len + 15);
    }
    run(sec, dt = DT) { const n = Math.round(sec / dt); for (let i = 0; i < n; i++) { this.step(dt); this.ev.length = 0; } return this; }
  }
  // 周期を変えて、1台あたりのおくれを くらべる（大通りと横道の青の割合はそのまま）
  function sweep1(C, base, sec = 500, dt = .1) { const L = 2 * (base.y + base.ar), w = webster(base.flow[0], base.flow[1], L), g = C - L; let d = 0, n = 0; for (const seed of [11, 29]) { const s = new Sim({ ...base, type: 'fixed', g: [g * w.y0 / w.Y, g * w.y1 / w.Y], pedRate: 0, seed }); s.run(180, dt); const a = { ...s.st }; s.run(sec, dt); let bd = 0, bn = 0; s.hold.forEach(H => H.forEach(h => { bd += s.t - h.t; bn++; })); d += s.st.delay - a.delay + bd; n += s.st.cars - a.cars + bn; } return d / Math.max(1, n); }

  // ---- 町の信号係：毎回ちがう町のようす ----
  const SEG = {
    asa: { name: '朝のラッシュ', sky: 'asa', f: [560, 200], p: [9, 2, 1] }, hiru: { name: '昼の買いもの', sky: 'hiru', f: [300, 260], p: [5, 1, 6] }, geko: { name: '学校がおわった', sky: 'hiru', f: [340, 220], p: [3, 11, 1] },
    yugata: { name: '夕方のラッシュ', sky: 'yugata', f: [430, 480], p: [9, 2, 2] }, ame: { name: '雨がふってきた', sky: 'ame', f: [420, 330], p: [7, 3, 2] }, yoru: { name: '夜の町', sky: 'yoru', f: [220, 130], p: [4, 0, 1] }
  };
  const LEVEL = [
    { name: 'やさしい', dur: 160, segs: 2, mul: 1.25, ped: .65, off: .02, obaa: 6, amb: 0, rival: '時間で 切りかわる信号', pool: ['hiru', 'geko', 'yugata'], blk: [[23, 34], [18, 26]], gap: 6, stray: 0, k: 1.32 },
    { name: 'ふつう', dur: 150, segs: 3, mul: 1.1, amb: 1, rival: 'よく計算した 時間の信号', pool: ['asa', 'hiru', 'geko', 'yugata', 'ame', 'yoru'], blk: [[23, 36], [18, 27]], gap: 5, stray: .03, k: 1.25 },
    { name: 'むずかしい', dur: 160, segs: 3, mul: 1.1, amb: 2, rival: '感知器で 車を見る信号', pool: ['asa', 'geko', 'yugata', 'ame', 'yugata', 'hiru'], blk: [[20, 36], [15, 28]], gap: 4, stray: .04, k: 1.13 }];
  // となりの信号から、車と人は「大通りの番」「横道の番」に分かれて、かたまりで来る。番の長さは毎回ちがう
  function scenario(lv, seed) { const D = LEVEL[lv], r = rng(seed * 7919 + lv * 131 + 5), cars = [], peds = [], segs = [], blocks = [], pool = D.pool.slice(), each = D.dur / D.segs, U = ([a, b]) => a + r() * (b - a);
    for (let i = 0; i < D.segs; i++) { const k = pool.splice(Math.floor(r() * pool.length), 1)[0]; segs.push({ key: k, t0: i * each, ...SEG[k] }); }
    for (let t = -4 - r() * 14, ph = 0; t < D.dur;) { const n = U(D.blk[ph]); blocks.push({ ph, a: t, b: t + n }); t += n; ph = 1 - ph; }
    const on = (ph, t) => blocks.some(b => b.ph === ph && t >= b.a && t < b.b - D.gap), sg = t => segs.reduce((q, z) => t >= z.t0 ? z : q, segs[0]), pick = (ph, a, b) => { for (let i = 0; i < 40; i++) { const t = a + r() * (b - a); if (on(ph, t - 6) || r() < (D.off ?? .06)) return t; } return a + r() * (b - a); };
    LANES.forEach((l, li) => { let t = r() * 2; while (t < D.dur) { const f = sg(t).f[l.ph] * D.mul, m = Math.max(2.5, 3600 / f * .52), z = r(); if (on(l.ph, t) || r() < D.stray) cars.push({ t, lane: li, type: z < .3 ? 'kei' : z < .65 ? 'sedan' : z < .75 ? 'taxi' : z < .9 ? 'van' : z < .975 ? 'truck' : 'bus' }); t += 1.9 - Math.log(1 - r() * .999) * (m - 1.9); } });
    segs.forEach(q => ['otona', 'kodomo', 'obaa'].forEach((kd, j) => { let n = Math.round((j === 2 ? Math.max(q.p[2], D.obaa || 0) : q.p[j]) * (D.ped || 1) * each / 30 * (.7 + r() * .6)); while (n > 0) { const g = kd === 'kodomo' && q.p[j] > 4 ? Math.min(n, 4) : 1, main = r() < .7, cw = main ? (r() < .5 ? 0 : 1) : (r() < .5 ? 2 : 3), d = r() < .5 ? 1 : -1, t = pick(main ? 1 : 0, q.t0, q.t0 + each - 3); for (let u = 0; u < g; u++) peds.push({ t: t + u * .5, cw, d, kind: kd }); n -= g; } }));
    for (let i = 0; i < D.amb; i++) cars.push({ t: D.dur * (.2 + i * .35 + r() * .2), lane: r() < .5 ? (r() < .5 ? 1 : 3) : 4 + Math.floor(r() * 2), type: 'amb' });
    cars.sort((a, b) => a.t - b.t); peds.sort((a, b) => a.t - b.t); return { lv, seed, segs, cars, peds, blocks, dur: D.dur }; }
  const segAt = (sc, t) => { let q = sc.segs[0]; for (const s of sc.segs) if (t >= s.t0) q = s; return q; };
  function newGame(sc, type, g) { const s = new Sim({ type, g: g || [30, 20], list: sc, seed: sc.seed, eye: type === 'act' }); s.run0 = true; s.sc = sc; warm(s, sc); return s; }
  // はじめから車が走っているように、開始前の12秒ぶんを先に流しておく
  function warm(s, sc) { const r = rng(sc.seed + 99); LANES.forEach((l, i) => { let x = 20 - r() * 20; for (let k = 0; k < 3; k++) { x -= 26 + r() * 30; if (l.ph === 1 && x > -40) continue; const L = s.lanes[i]; L.push({ id: s.id++, lane: i, type: r() < .5 ? 'sedan' : 'kei', len: 4.4, s: x, ps: x, v: s.v0, a: 0, t0: 0, w: 0, col: r() }); } }); }
  function gstep(s, dt) { s.o.wet = segAt(s.sc, s.t).key === 'ame' ? 1 : 0; s.step(dt); }
  // くらべる相手（同じ車・同じ人で、先に計算しておく）
  function rival(sc) { const k = sc.lv; let s; if (k === 0) s = newGame(sc, 'fixed', [30, 30]); else if (k === 1) { const f = [0, 0]; for (const q of sc.segs) { f[0] += q.f[0] / sc.segs.length; f[1] += q.f[1] / sc.segs.length; } const p = plan(f[0], f[1]); s = newGame(sc, 'fixed', [p.g0, p.g1]); } else s = newGame(sc, 'act'); const log = [0]; for (let i = 1; i <= sc.dur * 30; i++) { gstep(s); s.ev.length = 0; if (i % 30 === 0) log.push(s.st.wait); } return { log, total: s.st.wait, late: s.st.late, g: s.o.g }; }
  const LATE = 90;   // わたりきれなかった1人につき、待ち時間に足す秒（設定）
  // いまの見通し：青の道に来ている車、赤の道で待つ車と人、これから来る車、わたっている おそい人、救急車
  function look(s, nr = 45, ar = 60) { const ph = s.sig.ph; let near = 0, stop = 0, come = 0, slow = false, amb = null, pw = 0; s.lanes.forEach((L, i) => { const l = LANES[i]; for (const c of L) { const d = -G.stop[l.ph] - c.s; if (d <= 0) continue; if (c.type === 'amb' && d < 65) amb = l.ph; if (l.ph === ph) { if (d < nr) near++; } else if (c.v < 1.4) stop++; else if (d < ar) come++; } }); s.hold.forEach((H, i) => { if (LANES[i].ph === ph) near += H.length; else stop += H.length; });
    for (const p of s.peds) { const c = CW[p.cw]; if (c.ph !== ph && p.st === 'wait') pw++; if (c.ph === ph && p.st === 'cross' && (p.len - p.x) / p.v > BLINK[ph]) slow = true; } return { ph, near, stop, come, pw, slow, amb }; }
  // やさしいの「きりかえどき」の合図：青の道に来る車が 遠く（140m）まで とぎれ、赤の道のほうが多い時
  function cue(s) { if (s.sig.st !== 'G' || s.req || s.sig.t < 4) return false; const q = look(s, 95, 95), far = look(s, 140, 0).near, w = q.stop + q.pw + q.come; return !q.slow && w > 0 && (far <= 3 && w > q.near * 2 + 2 || far === 0); }
  // お手本：来る車と人を ぜんぶ知っている人が、切りかえる時刻を少しずつ直して見つけた「その場面の いちばん良い決め方」
  const AUTO = [[90, 2, 2], [90, 1, 3], [60, 2, 1], [90, 1.5, 1]], SD = .1;
  function solve(sc, times, par) { const s = newGame(sc, 'hand'), log = [0], at = [], n = Math.round(sc.dur / SD); for (let i = 1; i <= n; i++) { if (s.sig.st === 'G' && !s.req && s.sig.t > 1) { if (times) { if (s.t >= (times[at.length] ?? 1e9) && !look(s).slow) { s.req = true; at.push(s.t); } } else if (i % 3 === 0 && s.sig.t > 3) { const [ar, m, k] = par, q = look(s, ar, ar), w = q.stop + q.come + q.pw; if (!q.slow && (q.amb !== null ? q.amb !== q.ph : w > q.near * m + k)) { s.req = true; at.push(s.t); } } } gstep(s, SD); s.ev.length = 0; if (i % 10 === 0) log.push(s.st.wait + s.st.late * LATE); } return { total: s.st.wait + s.st.late * LATE, log, at }; }
  // 少しずつ計算できるように分けてある（画面を止めないため）。終わると {total, log} を返す
  function* bestGen(sc) { let b = null; const put = q => { if (!b || q.total < b.total) { b = q; return true; } return false; };
    for (const p of AUTO) { put(solve(sc, null, p)); yield; }
    const e = sc.blocks.slice(0, -1); for (const d of [6, 9, 12]) { const t = e.map(z => z.b + d); put(solve(sc, t)); yield; }
    for (const h of [4, 2]) for (let i = 0; i < b.at.length; i++) { for (const g of [h, -h]) { const t = b.at.slice(); t[i] += g; if (t[i] > 1 && put(solve(sc, t))) { yield; break; } yield; } if (h === 4 && i < b.at.length - 1) { const t = b.at.slice(); t.splice(i, 2); put(solve(sc, t)); yield; } }
    return b; }
  function best(sc) { const g = bestGen(sc); let r; while (!(r = g.next()).done); return r.value; }
  // 合格の線＝お手本の k 倍。場面ごとの運のぶれが消える
  const judge = (sc, mine, late, bst) => { const m = mine + late * LATE, ratio = m / Math.max(1, bst * LEVEL[sc.lv].k), z = (LEVEL[sc.lv].k - 1) / LEVEL[sc.lv].k; return { m, ratio, win: ratio <= 1, star: ratio <= 1 - z * .8 ? 3 : ratio <= 1 - z * .4 ? 2 : ratio <= 1 ? 1 : 0 }; };

  // ---- 青の波：信号が5つならんだ道 ----
  const WN = 5;
  function wave(o) { const { d, off, v, C, back } = { d: 300, off: 27, v: 40, C: 60, back: false, ...o }, g = C / 2 - 3, y = 3, X = i => i * d, end = X(WN - 1) + 60, T = 300, dt = .2, a = 1.8, b = 2.4, Th = 1.1, v0 = v / 3.6 * 1.06;
    const st = (i, t) => { const u = ((t - i * off) % C + C) % C; return u < g ? 0 : u < g + y ? 1 : 2; };
    const go = dir => { const cars = [], out = []; let nx = 0; const pos = i => dir > 0 ? X(i) : X(WN - 1 - i), S0 = -90, sig = dir > 0 ? i => i : i => WN - 1 - i;
      for (let t = 0; t < T; t += dt) { if (t >= nx && nx < 230) { const l = cars[cars.length - 1]; if (!l || l.s > S0 + 9) { const c = { s: S0, v: l ? Math.min(v0, l.v + 2) : v0, t0: t, p: [[t, S0]], stop: 0, was: false, slow: [] }; cars.push(c); out.push(c); nx += 7; } }
        for (let k = 0; k < cars.length; k++) { const c = cars[k]; let acc = a * (1 - (c.v / v0) ** 4); if (k) { const f = cars[k - 1], gap = Math.max(.4, f.s - 4.4 - c.s), q = 2 + Math.max(0, c.v * Th + c.v * (c.v - f.v) / (2 * Math.sqrt(a * b))); acc -= a * (q / gap) ** 2; }
          for (let i = 0; i < WN; i++) { const L = i * d; if (c.s < L) { const s = st(sig(i), t), dist = L - c.s; if (s === 2 || (s === 1 && dist > c.v + c.v * c.v / 6)) { const q = 1 + Math.max(0, c.v * .6 + c.v * c.v / (2 * Math.sqrt(a * b))); acc = Math.min(acc, a * (1 - (c.v / v0) ** 4 - (q / Math.max(.2, dist + .3)) ** 2)); } break; } }
          acc = clamp(acc, -7, a); const nv = Math.max(0, c.v + acc * dt); c.s += (c.v + nv) / 2 * dt; c.v = nv; if (c.tx === undefined && c.s >= 0) c.tx = t; if (c.v < .6 && !c.was) { c.was = true; if (c.s > 5) c.stop++; } if (c.v > 4) c.was = false; if (Math.round(t / dt) % 5 === 0 || c.v < 1) c.p.push([t, c.s, c.v]); }
        while (cars.length && cars[0].s > end) { cars[0].t1 = t; cars.shift(); } }
      return out; };
    const f = go(1), r = back ? go(-1) : null, sum = q => { const z = q.filter(c => c.t1); return z.length ? { n: z.length, stop: z.reduce((s, c) => s + c.stop, 0) / z.length, zero: z.filter(c => !c.stop).length / z.length, kmh: z.reduce((s, c) => s + (end - 0) / (c.t1 - c.tx), 0) / z.length * 3.6 } : { n: 0, stop: 9, zero: 0, kmh: 0 }; };
    return { d, off, v, C, g, y, T, end, st, f, r, F: sum(f), B: r ? sum(r) : null, best: Math.round(d / (v / 3.6)) % C, speed: off > 0 ? d / off * 3.6 : Infinity }; }
  return { G, DT, SAT, WALK, BLINK, LEN, TYPES, LANES, CW, KIND, rng, clamp, yellow, stopDist, pedGreen, pedBlink, webster, plan, Sim, sweep1, SEG, LEVEL, scenario, segAt, newGame, gstep, rival, best, bestGen, look, cue, judge, LATE, WN, wave };
})();
"""

VIEW = r"""
// ===== 町の絵（three.js）。計算の答えを写すだけ =====
function makeTown(THREE, canvas, RM) {
  const { G, CW, LANES, rng, clamp } = Core, V3 = THREE.Vector3, small = Math.min(innerWidth, innerHeight) < 700, PI = Math.PI;
  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 1, 1, 400), hemi = new THREE.HemisphereLight(0xffffff, 0x887766, 1), sun = new THREE.DirectionalLight(0xffffff, 2);
  sun.castShadow = true; sun.shadow.mapSize.set(small ? 1280 : 2048, small ? 1280 : 2048); const sc = sun.shadow.camera; sc.left = -44; sc.right = 44; sc.top = 34; sc.bottom = -34; sc.near = 10; sc.far = 190; sun.shadow.bias = -.0008; sun.shadow.normalBias = .08; sun.shadow.radius = 3; scene.add(hemi, sun, sun.target);
  const hex = c => new THREE.Color(c), mx = (p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => new THREE.Matrix4().compose(new V3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new V3(...(typeof s === 'number' ? [s, s, s] : s)));
  const box = (a, b, c) => new THREE.BoxGeometry(a, b, c), cyl = (a, b, h, n = 10) => new THREE.CylinderGeometry(a, b, h, n), sph = (r, a = 12, b = 9) => new THREE.SphereGeometry(r, a, b), ico = (r, d = 1) => new THREE.IcosahedronGeometry(r, d), lathe = (p, n = 14) => new THREE.LatheGeometry(p.map(q => new THREE.Vector2(q[0], q[1])), n), cone = (r, h, n) => new THREE.ConeGeometry(r, h, n), cap = (r, l) => new THREE.CapsuleGeometry(r, l, 3, 8);
  const ext = (pts, w, b = .06) => { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))), g = new THREE.ExtrudeGeometry(s, { depth: Math.max(.01, w - 2 * b), bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 2, steps: 1 }); g.translate(0, 0, -w / 2 + b); return g; };
  function mg(parts) { const P = [], N = [], C = [], U = []; for (const q of parts) { let g = q.g.index ? q.g.toNonIndexed() : q.g.clone(); if (q.m) g.applyMatrix4(q.m); if (q.m && q.m.determinant() < 0) throw 1; const n = g.attributes.position.count, c = hex(q.c ?? 0xffffff), pa = g.attributes.position.array, na = g.attributes.normal.array, ua = g.attributes.uv && g.attributes.uv.array; for (let i = 0; i < n; i++) { const k = q.ao ? 1 - q.ao * clamp(1 - pa[i * 3 + 1] / 3, 0, 1) : 1; P.push(pa[i * 3], pa[i * 3 + 1], pa[i * 3 + 2]); N.push(na[i * 3], na[i * 3 + 1], na[i * 3 + 2]); C.push(c.r * k, c.g * k, c.b * k); U.push(ua ? ua[i * 2] : 0, ua ? ua[i * 2 + 1] : 0); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g; }
  function tex(w, h, f, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
  const r0 = rng(77);
  // 地面のざらざら（世界の座標で貼る）
  const speck = tex(256, 256, (g, w, h) => { g.fillStyle = '#d8d8d8'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = r0() > .5 ? 255 : 120; g.fillStyle = `rgba(${v},${v},${v},${.1 + r0() * .3})`; g.fillRect(r0() * w, r0() * h, 1 + r0() * 1.6, 1 + r0() * 1.6); } for (let i = 0; i < 26; i++) { const q = g.createRadialGradient(0, 0, 0, 0, 0, 40); q.addColorStop(0, 'rgba(90,90,90,.13)'); q.addColorStop(1, 'rgba(90,90,90,0)'); g.save(); g.translate(r0() * w, r0() * h); g.fillStyle = q; g.fillRect(-40, -40, 80, 80); g.restore(); } }, 1);
  const pave = tex(256, 256, (g, w, h) => { g.fillStyle = '#b9b3aa'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = 0; x < 4; x++) { const k = 205 + r0() * 45 | 0; g.fillStyle = `rgb(${k},${k - 4},${k - 10})`; g.fillRect(((x * 64 + (y % 2) * 32) % 256) + 1.5, y * 32 + 1.5, 61, 29); if (x === 3 && y % 2) g.fillRect(-32 + 1.5, y * 32 + 1.5, 61, 29); } }, 1);
  const wmat = (o, map, rep) => { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, ...o }); m.onBeforeCompile = s => { s.uniforms.dMap = { value: map }; s.uniforms.dRep = { value: rep }; s.vertexShader = 'varying vec2 vWp;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWp=(modelMatrix*vec4(position,1.)).xz;'); s.fragmentShader = 'uniform sampler2D dMap;uniform float dRep;varying vec2 vWp;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb*=texture2D(dMap,vWp*dRep).rgb*1.12;'); }; m.customProgramCacheKey = () => 'w' + rep; return m; };
  const M = { road: wmat({ roughness: .92 }, speck, .16), walk: wmat({}, pave, .25), paint: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), town: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .88 }), glass: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .16, metalness: .1, emissive: 0xffb457, emissiveIntensity: .5 }), car: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .34, metalness: .12 }), folk: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }) };
  // 窓のあかりは、窓ごとの色で強さを変える
  M.glass.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance*=smoothstep(.12,.75,vColor.r);'); };
  const put = (parts, mat, o = {}) => { const m = new THREE.Mesh(mg(parts), mat); m.castShadow = o.cast !== false; m.receiveShadow = true; scene.add(m); return m; };

  // ---- 道 ----
  const road = [], paint = [], walk = [], t = [], gl = []; const flat = (x, z, w, d, y, c, arr) => arr.push({ g: new THREE.PlaneGeometry(w, d), m: mx([x, y, z], [-PI / 2, 0, 0]), c });
  flat(0, 0, 320, 2 * G.MW, 0, 0x5d5c60, road); flat(0, -84, 2 * G.SW, 155, 0, 0x5d5c60, road); flat(0, 84, 2 * G.SW, 155, 0, 0x5d5c60, road);
  for (const sx of [1, -1]) for (const sz of [1, -1]) { // 歩道と敷地（4つのかど。かどは丸く）
    const s = new THREE.Shape(), a = G.SW, b = G.MW, r = 1.6; s.moveTo(a + r, b); s.lineTo(160, b); s.lineTo(160, 160); s.lineTo(a, 160); s.lineTo(a, b + r); s.quadraticCurveTo(a, b, a + r, b); const g = new THREE.ExtrudeGeometry(s, { depth: .16, bevelEnabled: false, curveSegments: 5 }); g.rotateX(PI / 2); g.translate(0, .16, 0); const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { p.setX(i, p.getX(i) * sx); p.setZ(i, p.getZ(i) * sz); n.setX(i, n.getX(i) * sx); n.setZ(i, n.getZ(i) * sz); } if (sx * sz < 0) for (let i = 0; i < p.count; i += 3) for (const at of [p, n]) for (const k of ['X', 'Y', 'Z']) { const u = at['get' + k](i + 1), v = at['get' + k](i + 2); at['set' + k](i + 1, v); at['set' + k](i + 2, u); } walk.push({ g, c: 0xd9cdbb });
    t.push({ g: box(150, .2, .22), m: mx([sx * (a + r + 75), .1, sz * (b + .06)]), c: 0xe8e2d6 }, { g: box(.22, .2, 150), m: mx([sx * (a + .06), .1, sz * (b + r + 75)]), c: 0xe8e2d6 }); }
  const wh = 0xf4f1ea; for (const z of [-3.3, 3.3]) for (const s of [1, -1]) for (let x = 16; x < 150; x += 8) flat(s * x, z, 4, .16, .012, wh, paint);
  for (const s of [1, -1]) { flat(s * 80, .14, 138, .12, .012, 0xf0b93a, paint); flat(s * 80, -.14, 138, .12, .012, 0xf0b93a, paint); for (const z of [1, -1]) flat(s * 82, z * 6.1, 140, .12, .012, wh, paint); flat(0, s * 84, .13, 138, .012, wh, paint); for (const x of [1, -1]) flat(x * 3.2, s * 84, .1, 140, .012, wh, paint); }
  flat(-10.75, -3.3, .45, 6.2, .013, wh, paint); flat(10.75, 3.3, .45, 6.2, .013, wh, paint); flat(-1.7, 13.75, 3.1, .45, .013, wh, paint); flat(1.7, -13.75, 3.1, .45, .013, wh, paint);
  for (const c of CW) { const n = Math.round((c.len - .6) / .95); for (let i = 0; i < n; i++) { const q = -c.len / 2 + .55 + i * (c.len - 1.1) / (n - 1); if (c.ax === 'z') flat(c.at, q, 3.8, .5, .014, 0xffffff, paint); else flat(q, c.at, .5, 3.8, .014, 0xffffff, paint); }
    for (const s of [1, -1]) { const q = s * (c.len / 2 + .75); t.push(c.ax === 'z' ? { g: box(3.4, .04, .6), m: mx([c.at, .18, q]), c: 0xf2bd2e } : { g: box(.6, .04, 3.4), m: mx([q, .18, c.at]), c: 0xf2bd2e }); } }
  // ---- 町なみ ----
  const L = (x, z, ry) => { const m = mx([x, .16, z], [0, ry, 0]); return (p, r, s) => m.clone().multiply(mx(p, r, s)); };
  const signs = [], SG = ['パンのみせ', 'はなや', 'ほんや', 'くすり', 'やおや', 'きっさ', 'めがね', 'とけい'], SC = [['#f3e2b8', '#7a3b1c'], ['#fbeef0', '#b03a5b'], ['#23446b', '#fff3d6'], ['#ffffff', '#1f7a4d'], ['#1f6b45', '#fff6cf'], ['#5b3527', '#f6dcae'], ['#e9f1f4', '#22495e'], ['#e7b93f', '#3a2a14']];
  const atlas = tex(1024, 512, (g) => { SG.forEach((s, i) => { const x = (i % 2) * 512, y = (i >> 1) * 128; g.fillStyle = SC[i][0]; g.fillRect(x, y, 512, 128); g.strokeStyle = SC[i][1]; g.lineWidth = 6; g.strokeRect(x + 9, y + 9, 494, 110); g.fillStyle = SC[i][1]; g.font = '900 74px "Hiragino Maru Gothic ProN","Yu Gothic",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x + 256, y + 68); }); });
  const LIT = [0xffe2a6, 0xffd58c, 0xfff0cf], DIM = [0x2a3b46, 0x33454f, 0x253540];
  const win = (q, x, y, z, w, h, lit, f = 0xf2ece0) => { t.push({ g: box(w + .22, h + .22, .1), m: q([x, y, z]), c: f }); gl.push({ g: box(w, h, .06), m: q([x, y, z + .05]), c: lit ? LIT[r0() * 3 | 0] : DIM[r0() * 3 | 0] }); t.push({ g: box(.07, h, .04), m: q([x, y, z + .1]), c: f }, { g: box(w + .4, .1, .26), m: q([x, y - h / 2 - .14, z + .06]), c: f }); };
  function shop(x, z, ry, w, d, fl, wall, roof, sg, aw) { const q = L(x, z, ry), h = 3.3 + (fl - 1) * 2.8, f = d / 2;
    t.push({ g: box(w, h, d), m: q([0, h / 2, 0]), c: wall, ao: .28 }, { g: box(w + .12, .5, d + .12), m: q([0, .25, 0]), c: 0x8b7f72 });
    gl.push({ g: box(w * .56, 1.75, .08), m: q([-w * .16, 1.5, f + .04]), c: LIT[0] }, { g: box(1.15, 2.15, .08), m: q([w * .3, 1.25, f + .04]), c: LIT[2] }); for (let i = 0; i < 4; i++) t.push({ g: box(.09, 1.85, .12), m: q([-w * .16 - w * .28 + i * w * .56 / 3, 1.5, f + .07]), c: 0x5f4634 }); t.push({ g: box(w * .58, .13, .16), m: q([-w * .16, .62, f + .07]), c: 0x5f4634 }, { g: box(.1, 2.2, .14), m: q([w * .3 - .6, 1.25, f + .07]), c: 0x5f4634 }, { g: box(.1, 2.2, .14), m: q([w * .3 + .6, 1.25, f + .07]), c: 0x5f4634 });
    if (aw) { const n = Math.round(w / .55); for (let i = 0; i < n; i++) { t.push({ g: box(w / n, .07, 1.5), m: q([-w / 2 + (i + .5) * w / n, 2.72, f + .66], [.42, 0, 0]), c: i % 2 ? 0xfaf3e6 : aw }); t.push({ g: cyl(w / n / 2, w / n / 2, .06, 8), m: q([-w / 2 + (i + .5) * w / n, 2.4, f + 1.34], [PI / 2, 0, 0]), c: i % 2 ? 0xfaf3e6 : aw }); } }
    if (sg !== undefined) { signs.push({ i: sg, m: q([0, 3.42, f + .16]), w: Math.min(w * .8, 4.4) }); t.push({ g: box(Math.min(w * .8, 4.4) + .16, 1.06, .2), m: q([0, 3.42, f + .04]), c: 0x4d3a2c }); }
    for (let k = 1; k < fl; k++) { const y = 3.3 + (k - 1) * 2.8 + 1.65, n = Math.max(2, Math.round(w / 2.6)); for (let i = 0; i < n; i++) win(q, -w / 2 + (i + .5) * w / n, y + (k === 1 && sg !== undefined ? .35 : 0), f + .02, 1.15, 1.25, r0() < .55); for (const s of [1, -1]) for (let i = 0; i < 2; i++) { const g = q([s * (w / 2 + .02), y, -d / 4 + i * d / 2], [0, s * PI / 2, 0]); const lit = r0() < .5; t.push({ g: box(1.2, 1.3, .1), m: g, c: 0xf2ece0 }); gl.push({ g: box(1, 1.1, .16), m: g, c: lit ? LIT[0] : DIM[0] }); } }
    if (roof) { const rh = 1.5 + w * .08, o = .5, hw = d / 2 + o, len = Math.hypot(hw, rh), an = Math.atan2(rh, hw); const s = new THREE.Shape([[-hw, 0], [0, rh], [hw, 0]].map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2); g.rotateY(PI / 2); t.push({ g, m: q([0, h, 0]), c: wall });
      for (const s2 of [1, -1]) { t.push({ g: box(w + .9, .16, len + .1), m: q([0, h + rh / 2 + .06, s2 * hw / 2], [s2 * an, 0, 0]), c: roof }); const n = Math.round((w + .9) / .5); for (let i = 0; i <= n; i++) t.push({ g: box(.13, .12, len + .1), m: q([-(w + .9) / 2 + i * (w + .9) / n, h + rh / 2 + .17, s2 * hw / 2], [s2 * an, 0, 0]), c: hex(roof).multiplyScalar(.82).getHex() }); } t.push({ g: cyl(.2, .2, w + 1.1, 8), m: q([0, h + rh + .16, 0], [0, 0, PI / 2]), c: hex(roof).multiplyScalar(.7).getHex() }); }
    else { t.push({ g: box(w + .3, .5, d + .3), m: q([0, h + .2, 0]), c: hex(wall).multiplyScalar(.86).getHex() }, { g: box(w - .3, .1, d - .3), m: q([0, h + .46, 0]), c: 0x9a958c }, { g: box(1.3, .9, .8), m: q([w * .2, h + .95, -d * .1]), c: 0xd6d2c8 }, { g: cyl(.7, .7, 1.4, 12), m: q([-w * .22, h + 1.2, -d * .15]), c: 0xc9d3d6 }); }
    if (sg === 1) for (let i = 0; i < 9; i++) { const px = -w * .42 + (i % 5) * .62, pz = f + .75 + (i / 5 | 0) * .5; t.push({ g: cyl(.2, .15, .34, 8), m: q([px, .2, pz]), c: 0xa8623c }, { g: ico(.27, 0), m: q([px, .52, pz]), c: [0xe8506a, 0xf7c23c, 0xf5f0ff, 0x9d63c4, 0xff8d5c][i % 5] }); }
    if (sg === 4) for (let i = 0; i < 4; i++) { t.push({ g: box(.9, .45, .6), m: q([-w * .4 + i * 1.02, .5, f + .8], [.3, 0, 0]), c: 0xb98652 }); for (let k = 0; k < 5; k++) t.push({ g: sph(.15, 7, 5), m: q([-w * .4 + i * 1.02 - .3 + k * .15, .8 + (k % 2) * .05, f + .75 + (k % 2) * .2]), c: [0xe0452f, 0xf0a62d, 0x66a33f, 0x7b3f7a][i] }); } }
  function flats(x, z, ry, w, d, fl, wall) { const q = L(x, z, ry), h = fl * 2.9; t.push({ g: box(w, h, d), m: q([0, h / 2, 0]), c: wall, ao: .2 }, { g: box(w + .4, .5, d + .4), m: q([0, h + .2, 0]), c: hex(wall).multiplyScalar(.8).getHex() }, { g: box(2.4, 2, 2.4), m: q([w * .25, h + 1.2, 0]), c: hex(wall).multiplyScalar(.92).getHex() }); const n = Math.round(w / 3); for (let k = 0; k < fl; k++) for (let i = 0; i < n; i++) { const px = -w / 2 + (i + .5) * w / n, y = k * 2.9 + 1.7; gl.push({ g: box(w / n - .9, 1.7, .08), m: q([px, y, d / 2 + .02]), c: r0() < .55 ? LIT[r0() * 3 | 0] : DIM[1] }); if (k) { t.push({ g: box(w / n - .16, .95, .1), m: q([px, y - .85, d / 2 + 1.05]), c: 0xf0e8da }, { g: box(w / n - .1, .14, 1.15), m: q([px, y - 1.32, d / 2 + .55]), c: 0xcfc6b6 }); if (r0() < .35) for (let u = 0; u < 3; u++) t.push({ g: box(.4, .62, .05), m: q([px - .5 + u * .5, y - .5, d / 2 + 1.2]), c: [0xffffff, 0x7fb0c9, 0xe99a86, 0xf3d78a][r0() * 4 | 0] }); } for (const s of [1, -1]) if (i < 2) gl.push({ g: box(.08, 1.3, 1.2), m: q([s * (w / 2 + .02), y, -d / 4 + i * d / 2]), c: r0() < .4 ? LIT[1] : DIM[0] }); } }
  const tree = (x, z, s, c, k = 5) => { t.push({ g: cyl(.13 * s, .22 * s, 2.1 * s, 7), m: mx([x, 1.05 * s, z]), c: 0x6b4c36 }); for (let i = 0; i < k; i++) { const a = i / k * 6.28 + r0(), r = i ? .75 * s : 0; t.push({ g: ico((i ? .82 : 1.12) * s, 1), m: mx([x + Math.cos(a) * r, (2.55 + (i ? r0() * .7 - .1 : .75)) * s, z + Math.sin(a) * r], [r0(), r0(), 0]), c: c[i % c.length] }); } t.push({ g: box(1.3, .06, 1.3), m: mx([x, .18, z]), c: 0x7d6650 }); };
  const GI = [0xf0b63a, 0xe39b2a, 0xf7cc58], GR = [0x5f8f4a, 0x4b7a42, 0x7ba553], MO = [0xd65f36, 0xb8472d, 0xe58a45];
  // 北がわ（カメラの正面）
  shop(-13.6, -16.2, 0, 8, 7.4, 2, 0xf1dfc0, 0x8a4a38, 0, 0xd2553c); shop(-23.4, -16.2, 0, 8.6, 7.4, 3, 0xd9b48f, 0, 5, 0x3f6f63); shop(-34, -16.2, 0, 9, 7.4, 2, 0xe9e4d8, 0x4d5f6e, 2, 0x2d5d7c); shop(-45, -16.2, 0, 9, 7.4, 3, 0xe7c9b5, 0, 7, 0xc98a2c); shop(-56, -16.2, 0, 10, 7.4, 2, 0xe9d8b8, 0x6d5140, 6);
  shop(14, -16.2, 0, 8.6, 7.4, 2, 0xf7efe2, 0x3f5f78, 1, 0xc65377); shop(24.4, -16.2, 0, 9, 7.4, 2, 0xdfd0a8, 0x6b6f4a, 4, 0x2f7d4f); shop(35.4, -16.2, 0, 9.6, 7.4, 3, 0xcfd8d6, 0, 3, 0x2f8a6a); shop(47, -16.2, 0, 10, 7.4, 2, 0xf0d6bd, 0x8a4a38, 0, 0xb8652c); shop(59, -16.2, 0, 10, 7.4, 3, 0xd8c3a5, 0, 2);
  flats(-16, -31, 0, 15, 8, 5, 0xe2cdb4); flats(18, -32, 0, 17, 8, 6, 0xd5dcd8); flats(-40, -33, 0, 20, 9, 4, 0xe9dcc6); flats(42, -34, 0, 20, 9, 5, 0xe0c2ab); shop(-13, -47, PI / 2, 9, 8, 2, 0xefe0c8, 0x55606a); shop(13, -48, -PI / 2, 9, 8, 2, 0xe5cdb0, 0x7a4a3a); flats(-22, -62, 0, 18, 9, 7, 0xd9cfc0); flats(24, -64, 0, 20, 9, 8, 0xcfc4bb); flats(-60, -52, 0, 22, 9, 6, 0xd8c8b4); flats(66, -54, 0, 24, 9, 7, 0xdccab8);
  // 東南：家なみ、西南：公園（カメラの手前なので低く）
  shop(14.6, 17, PI, 9, 8, 2, 0xf3e6cf, 0x5a6a4c); shop(26, 17, PI, 9, 8, 2, 0xe3c5aa, 0x7d4437); shop(37.5, 17, PI, 10, 8, 2, 0xe8e0d2, 0x4d5f6e); shop(50, 17, PI, 11, 8, 3, 0xd7bfa0, 0); shop(13.4, 32, -PI / 2, 10, 8, 2, 0xeadbc2, 0x8a4a38); shop(13.4, 45, -PI / 2, 10, 8, 2, 0xdccdb8, 0x55606a);
  t.push({ g: box(44, .08, 30), m: mx([-32, .2, 27.4]), c: 0x8fae62 }, { g: box(10, .1, 7), m: mx([-19, .22, 22]), c: 0xe3cfa2 }); // しばふ・砂場
  { const q = L(-19, 21, .3); for (const s of [1, -1]) for (const u of [1, -1]) t.push({ g: cyl(.09, .09, 3, 7), m: q([s * 1.9, 1.4, u * .75], [u * -.26, 0, 0]), c: 0x3d7ea6 }); t.push({ g: cyl(.09, .09, 4, 7), m: q([0, 2.85, 0], [0, 0, PI / 2]), c: 0x3d7ea6 }); for (const s of [1, -1]) { for (const u of [.32, -.32]) t.push({ g: cyl(.02, .02, 1.9, 4), m: q([s * .9 + u, 1.9, 0]), c: 0x444444 }); t.push({ g: box(.8, .07, .34), m: q([s * .9, .95, 0]), c: 0xd8512f }); }
    const p = L(-28, 20, -.4); t.push({ g: box(1.1, .12, 3.6), m: p([0, 1.25, .9], [.6, 0, 0]), c: 0xf0b62e }, { g: box(1.2, .12, 1.1), m: p([0, 2.25, -1.1]), c: 0xd8512f }); for (const s of [1, -1]) { t.push({ g: cyl(.06, .06, 3.1, 6), m: p([s * .55, 1.5, -1.55]), c: 0xd8512f }, { g: box(.07, .3, 3.6), m: p([s * .55, 1.4, .9], [.6, 0, 0]), c: 0xd8512f }); } for (let i = 0; i < 5; i++) t.push({ g: box(1.1, .07, .14), m: p([0, .4 + i * .42, -1.6]), c: 0xf4ead2 }); }
  for (const x of [-13.5, -24, -36]) { t.push({ g: box(2.1, .1, .6), m: mx([x, .66, 12.7]), c: 0xa86a3c }, { g: box(2.1, .5, .08), m: mx([x, 1.05, 13], [-.16, 0, 0]), c: 0xa86a3c }); for (const s of [1, -1]) t.push({ g: box(.1, .5, .5), m: mx([x + s * .8, .4, 12.7]), c: 0x555048 }); }
  for (let i = 0; i < 15; i++) t.push({ g: ico(.62, 1), m: mx([-11 - i * 1.25 - (i % 2) * .2, .55, 14.2]), c: GR[i % 3] }); for (let i = 0; i < 9; i++) t.push({ g: ico(.62, 1), m: mx([-9.6, .55, 15.5 + i * 1.25]), c: GR[(i + 1) % 3] });
  tree(-13.5, 28, 1.25, MO, 6); tree(-25, 29, 1.35, GI, 6); tree(-36, 24, 1.2, GR, 6); tree(-46, 30, 1.4, MO, 6); tree(-20, 39, 1.3, GR, 6); for (const x of [-19, -29, -39, -50, 19, 30, 41, 53]) tree(x, -8, .95, GI); for (const x of [30, 44]) tree(x, 8, .8, GI, 4); for (const z of [-24, -36, -50]) { tree(-6.5, z, .8, GR, 4); tree(6.5, z - 3, .8, GR, 4); }
  // ポスト・自動はんばいき・ガードレール・電柱
  t.push({ g: cyl(.34, .34, 1.25, 14), m: mx([9.6, .8, -11.4]), c: 0xc92f22 }, { g: sph(.36, 14, 7), m: mx([9.6, 1.42, -11.4], [0, 0, 0], [1, .5, 1]), c: 0xc92f22 }, { g: box(.4, .07, .06), m: mx([9.6, 1.2, -11.05]), c: 0x2a1512 }, { g: box(1.05, 1.95, .8), m: mx([-9.4, 1.12, -12]), c: 0xe9eef0 }, { g: box(1.07, .5, .82), m: mx([-9.4, .5, -12]), c: 0x2b6cb0 }); gl.push({ g: box(.9, .95, .05), m: mx([-9.4, 1.5, -11.58]), c: LIT[2] }); for (let i = 0; i < 8; i++) t.push({ g: cyl(.07, .07, .24, 7), m: mx([-9.73 + (i % 4) * .22, 1.3 + (i >> 2) * .4, -11.52]), c: [0xd8412f, 0x2f7d4f, 0xf0b62e, 0x2c6b86][i % 4] });
  for (const s of [1, -1]) for (const u of [1, -1]) for (let x = 11; x < 60; x += 3) { t.push({ g: cyl(.06, .06, .8, 6), m: mx([s * x, .5, u * 6.95]), c: 0xf4f1ea }); if (x < 57) t.push({ g: box(2.9, .24, .06), m: mx([s * (x + 1.5), .74, u * 6.95]), c: 0xf4f1ea }); }
  const wires = []; let pp = null; for (let x = -68; x <= 70; x += 23) { const px = x + 5; t.push({ g: cyl(.13, .2, 9.4, 8), m: mx([px, 4.8, -11.2]), c: 0x9c948a }, { g: box(.12, .12, 2), m: mx([px, 8.7, -11.2]), c: 0x77706a }, { g: cyl(.3, .3, .8, 10), m: mx([px + .35, 7.6, -11.2]), c: 0xb7b2a9 }); if (pp !== null) for (const z of [-.8, 0, .8]) for (let i = 0; i < 10; i++) { const f = u => [pp + (px - pp) * u, 8.8 - Math.sin(u * PI) * .8, -11.2 + z]; wires.push(...f(i / 10), ...f((i + 1) / 10)); } pp = px; }
  { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(wires, 3)); scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x3a3230, transparent: true, opacity: .7 }))); }
  // 遠くの山
  for (let i = 0; i < 9; i++) t.push({ g: ico(1, 1), m: mx([-150 + i * 38, -4, -150 - (i % 3) * 14], [0, i, 0], [34, 22 + (i * 7) % 15, 18]), c: [0x7f8f7a, 0x8d9a86, 0x75866f][i % 3] });

  // ---- 信号機（見やすいように、本物より大きくしている） ----
  const lampM = [], lampS = [], addLamp = (m, r, kind, ph, i) => { lampS.push({ m: m.clone().multiply(mx([0, 0, 0], [0, 0, 0], [r, r, r])), kind, ph, i, r }); };
  const carSig = (x, z, ry, ph, arm) => { const q = L(x, z, ry); t.push({ g: cyl(.14, .19, 6.6, 10), m: q([0, 3.3, 0]), c: 0xbdb7ac }, { g: cyl(.09, .11, arm, 8), m: q([arm / 2, 6.1, 0], [0, 0, PI / 2]), c: 0xbdb7ac }); const b = arm - .4, y = 5.75; t.push({ g: ext([[-1.5, -.5], [-1.28, -.62], [1.28, -.62], [1.5, -.5], [1.5, .5], [1.28, .62], [-1.28, .62], [-1.5, .5]], .4, .05), m: q([b, y, 0]), c: 0x3b4340 }); [-.93, 0, .93].forEach((dx, i) => { t.push({ g: new THREE.CylinderGeometry(.48, .48, .5, 14, 1, true, -PI / 2 - .3, PI + .6), m: q([b + dx, y, .42], [PI / 2, PI, 0]), c: 0x2d3432 }); t.push({ g: new THREE.TorusGeometry(.44, .05, 5, 16), m: q([b + dx, y, .23]), c: 0x262c2a }); addLamp(q([b + dx, y, .235]), .42, 'car', ph, i); }); };
  carSig(10.4, -8.2, -PI / 2, 0, 5); carSig(-10.4, 8.2, PI / 2, 0, 5); carSig(-5.2, -12.6, 0, 1, 3.6); carSig(5.2, 12.6, PI, 1, 3.6);
  // 信号の顔の向き：東行きの車には西を向いた顔、北行きの車には南を向いた顔
  const pedSig = (x, z, ry, ph) => { const q = L(x, z, ry); t.push({ g: cyl(.09, .12, 3.6, 8), m: q([0, 1.8, -.12]), c: 0xbdb7ac }, { g: box(.96, 1.72, .36), m: q([0, 3.1, 0]), c: 0x3b4340 }); [[.4, 2], [-.4, 0]].forEach(([dy, i]) => { t.push({ g: box(.9, .07, .4), m: q([0, 3.1 + dy + .38, .3]), c: 0x2d3432 }); addLamp(q([0, 3.1 + dy, .19]), .33, 'ped', ph, i); }); };
  for (const c of CW) for (const s of [1, -1]) { const e = c.len / 2 + .9; if (c.ax === 'z') pedSig(c.at + (c.at < 0 ? -2.7 : 2.7), s * e, s > 0 ? PI : 0, c.ph); else pedSig(s * e, c.at + (c.at < 0 ? -2.7 : 2.7), s > 0 ? -PI / 2 : PI / 2, c.ph); }

  put(road, M.road, { cast: false }); put(paint, M.paint, { cast: false }); put(walk, M.walk, { cast: false }); put(t, M.town); put(gl, M.glass, { cast: false });
  { const P = [], U = [], N = []; for (const s of signs) { const x0 = (s.i % 2) / 2, y0 = 1 - ((s.i >> 1) + 1) / 4, w = s.w / 2, h = .46; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { const v = new V3(a * w, b * h, .02).applyMatrix4(s.m), n = new V3(0, 0, 1).transformDirection(s.m); P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); U.push(x0 + (a + 1) / 4, y0 + (b + 1) / 8); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); M.sign = new THREE.MeshStandardMaterial({ map: atlas, roughness: .7, emissive: 0xffffff, emissiveMap: atlas, emissiveIntensity: .25 }); scene.add(new THREE.Mesh(g, M.sign)); }
  // 光る面
  const glowT = tex(64, 64, g => { const q = g.createRadialGradient(32, 32, 2, 32, 32, 31); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.25, 'rgba(255,255,255,.45)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); });
  const add = new THREE.MeshBasicMaterial({ map: glowT, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false, fog: false, side: THREE.DoubleSide });
  // 歩行者信号の人の形
  const lampG = new THREE.CircleGeometry(1, 20), lamps = new THREE.InstancedMesh(lampG, new THREE.MeshBasicMaterial({ toneMapped: false, fog: false }), lampS.length), glows = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), add, lampS.length); lamps.frustumCulled = glows.frustumCulled = false;
  lampS.forEach((l, i) => { lamps.setMatrixAt(i, l.m); glows.setMatrixAt(i, l.m.clone().multiply(mx([0, 0, .5], [0, 0, 0], 3.6))); lamps.setColorAt(i, hex(0x222222)); glows.setColorAt(i, hex(0)); }); scene.add(lamps, glows);
  const figT = i => tex(64, 64, g => { g.fillStyle = '#fff'; g.beginPath(); g.arc(32, 14, 7, 0, 7); g.fill(); g.lineCap = 'round'; g.strokeStyle = '#fff'; g.lineWidth = 9; if (i === 2) { g.fillRect(25, 23, 14, 20); g.lineWidth = 6; for (const x of [21, 43]) { g.beginPath(); g.moveTo(x, 25); g.lineTo(x, 41); g.stroke(); } g.lineWidth = 7; for (const x of [28, 36]) { g.beginPath(); g.moveTo(x, 42); g.lineTo(x, 59); g.stroke(); } } else { g.beginPath(); g.moveTo(32, 25); g.lineTo(32, 40); g.lineTo(23, 57); g.moveTo(32, 40); g.lineTo(42, 48); g.lineTo(43, 58); g.lineWidth = 7; g.moveTo(32, 26); g.lineTo(20, 36); g.moveTo(32, 26); g.lineTo(44, 34); g.stroke(); } });
  const figs = [0, 2].map(i => { const l = lampS.filter(q => q.kind === 'ped' && q.i === i), m = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.75, 1.75), new THREE.MeshBasicMaterial({ map: figT(i), transparent: true, toneMapped: false, depthWrite: false, fog: false }), l.length); l.forEach((q, k) => { m.setMatrixAt(k, q.m.clone().multiply(mx([0, 0, .05]))); m.setColorAt(k, hex(0x444444)); }); m.frustumCulled = false; scene.add(m); return { m, l }; });
  // ---- 車 ----
  const ncar = 14, WID = { kei: 1.5, sedan: 1.75, taxi: 1.75, van: 1.8, truck: 2.1, bus: 2.45, amb: 1.95 };
  function carGeo(ty, col) { const l = Core.TYPES[ty], h = l / 2, w = WID[ty], p = [], C = (g, c, m) => p.push({ g, c, m }), gls = 0x22323c, dk = 0x24262a; let wx = h * .62, wr = .34;
    if (ty === 'sedan' || ty === 'taxi') { C(ext([[-h, .32], [-h, .82], [-h + .12, .98], [-h * .5, 1.02], [h * .36, .98], [h - .25, .82], [h, .62], [h, .32]], w, .09), col); C(ext([[-h * .74, 1], [-h * .5, 1.46], [h * .1, 1.5], [h * .46, .98]], w - .2, .07), gls); C(ext([[-h * .5, 1.47], [-h * .44, 1.55], [h * .06, 1.57], [h * .13, 1.49]], w - .24, .04), col); C(box(.1, .5, w - .14), col, mx([-h * .2, 1.24, 0])); if (ty === 'taxi') C(box(.5, .2, .26), 0xffe9a8, mx([-h * .15, 1.7, 0])); }
    if (ty === 'kei') { C(ext([[-h, .32], [-h, .95], [h * .58, .98], [h, .78], [h, .32]], w, .08), col); C(ext([[-h + .06, .96], [-h + .14, 1.66], [h * .3, 1.68], [h * .72, .96]], w - .14, .06), gls); C(ext([[-h + .1, 1.62], [-h + .2, 1.8], [h * .22, 1.82], [h * .36, 1.64]], w - .14, .06), col); for (const x of [-h * .35, h * .16]) C(box(.09, .75, w - .1), col, mx([x, 1.3, 0])); wr = .31; }
    if (ty === 'van' || ty === 'amb') { const H = ty === 'amb' ? 2.35 : 1.92; C(ext([[-h, .34], [-h, 1.06], [h * .66, 1.04], [h, .84], [h, .34]], w, .08), col); C(ext([[-h + .04, 1.02], [-h + .1, H - .3], [h * .42, H - .28], [h * .82, 1.02]], w - .1, .06), ty === 'amb' ? col : gls); C(ext([[-h + .06, H - .34], [-h + .14, H], [h * .32, H], [h * .47, H - .32]], w - .08, .06), col); if (ty === 'amb') { C(ext([[h * .22, 1.08], [h * .2, H - .42], [h * .44, H - .42], [h * .78, 1.08]], w - .04, .02), gls); C(box(l * .98, .2, w + .04), 0xd52b1e, mx([-.02, .92, 0])); C(box(.5, .24, w * .72), 0xff2a1c, mx([h * .22, H + .14, 0])); C(box(.26, .2, w * .5), 0xff2a1c, mx([-h * .84, H + .12, 0])); for (const s of [1, -1]) { C(box(.62, .2, .04), 0xd52b1e, mx([-h * .36, 1.62, s * (w / 2)])); C(box(.2, .62, .04), 0xd52b1e, mx([-h * .36, 1.62, s * (w / 2)])); } } else for (const x of [-h * .45, h * .1]) C(box(.1, .8, w - .06), col, mx([x, 1.35, 0])); }
    if (ty === 'truck') { C(box(l, .22, w - .5), dk, mx([0, .55, 0])); C(ext([[h - 1.7, .4], [h - 1.7, 2.15], [h - .5, 2.15], [h - .08, 1.3], [h, .4]], w - .1, .07), col); C(ext([[h - 1.1, 1.3], [h - 1.1, 1.95], [h - .52, 1.95], [h - .22, 1.3]], w - .06, .02), gls); C(box(l - 1.95, 2, w + .06), 0xf1ece0, mx([-.95, 1.72, 0])); C(box(l - 1.95, .3, w + .1), col, mx([-.95, 1.3, 0])); wx = h * .66; wr = .42; }
    if (ty === 'bus') { C(ext([[-h, .4], [-h, 2.75], [-h + .14, 2.9], [h - .2, 2.9], [h, 2.6], [h, .4]], w, .09), 0xf4ead2); C(box(l + .02, .62, w + .03), col, mx([0, .95, 0])); C(box(l - .5, .85, w + .03), gls, mx([.05, 2.05, 0])); C(box(.06, 1.2, w - .3), gls, mx([h, 1.95, 0])); for (let x = -h + 1; x < h - .5; x += 1.35) C(box(.12, .9, w + .05), 0xf4ead2, mx([x, 2.05, 0])); C(box(1.6, .3, 1.4), 0xd9d2c4, mx([-h * .3, 3.02, 0])); wx = h * .6; wr = .48; }
    for (const s of [1, -1]) for (const e of [1, -1]) { C(cyl(wr, wr, .24, 14), dk, mx([e * wx, wr, s * (w / 2 - .1)], [PI / 2, 0, 0])); C(cyl(wr * .55, wr * .55, .26, 10), 0xb9bdc0, mx([e * wx, wr, s * (w / 2 - .1)], [PI / 2, 0, 0])); }
    for (const s of [1, -1]) { C(box(.08, .16, .34), 0xfff4d8, mx([h - .02, .72, s * (w / 2 - .3)])); C(box(.08, .18, .3), 0xa3201a, mx([-h + .01, .8, s * (w / 2 - .26)])); if (ty !== 'bus') C(box(.14, .12, .16), dk, mx([h * .4, 1.08, s * (w / 2 + .08)])); } C(box(.04, .14, .36), 0xffffff, mx([h + .07, .46, 0])); C(box(.04, .14, .36), 0xffffff, mx([-h - .07, .5, 0])); return mg(p); }
  const PAL = { kei: [0xf4ead2, 0xe9836b, 0x7fb7b0], sedan: [0xf6f4ef, 0x2f3a46, 0xb23a2e, 0x4f7ea3], taxi: [0xf2b92c], van: [0xe9e7e1, 0x5a6b5a, 0x8e9aa6], truck: [0x2f6f9f, 0x3f8060], bus: [0xd4553a], amb: [0xffffff] }, cars = {};
  for (const k in PAL) cars[k] = PAL[k].map(c => { const m = new THREE.InstancedMesh(carGeo(k, c), M.car, ncar); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.count = 0; scene.add(m); return m; });
  const NL = 260, lights = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), add, NL), pools = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), add, 90); lights.frustumCulled = pools.frustumCulled = false; for (let i = 0; i < NL; i++) lights.setColorAt(i, hex(0)); for (let i = 0; i < 90; i++) pools.setColorAt(i, hex(0)); scene.add(lights, pools);
  // ---- 人 ----
  const LOOK = { otona: [{ c: 0x355c7d, l: 0x2b2f3a, h: 0x2a1c17, b: 0xb56a3a }, { c: 0xc4553f, l: 0x3b3345, h: 0x5a3420, b: 0xf0dcb4, sk: 1 }, { c: 0x6d7f4f, l: 0x4a3b30, h: 0x1d1a1c, b: 0x2c6b86 }, { c: 0xe4c26a, l: 0x33506a, h: 0x73452a, b: 0x7c3f5c, sk: 1 }], kodomo: [{ c: 0x4a8fc0, l: 0xe9d9b0, h: 0x2a1c17, b: 0x1f2328 }, { c: 0xf08a7a, l: 0x5a4a7a, h: 0x4a2a1a, b: 0xc72f2a, sk: 1 }, { c: 0x7cc08a, l: 0x35506b, h: 0x1d1a1c, b: 0x2c6b86 }], obaa: [{ c: 0x8d5f8c, l: 0x5b5560, h: 0xe9e6e2, b: 0x9d2f3a }, { c: 0x5f8a80, l: 0x4d4a52, h: 0xd6d3d0, b: 0xc98a3a }] };
  const SK = 0xf2cba4, UMB = [0xe0523e, 0x3a7ca8, 0xf0b62e, 0x6aa06a, 0xf4ead2, 0x9a5fa0], pool = {};
  function person(kind, v) { const o = LOOK[kind][v % LOOK[kind].length], kid = kind === 'kodomo', ob = kind === 'obaa', H = kid ? 1.42 : ob ? 1.62 : 2.05, hr = kid ? .33 : .3, lg = H * (kid ? .3 : .38), g = new THREE.Group(), body = new THREE.Group(), p = [];
    const hy = H - hr, bw = kid ? .25 : .29;
    p.push({ g: lathe(o.sk ? [[0, lg - .22], [bw + .16, lg - .22], [bw + .02, lg + .12], [bw * .8, hy - hr - .22], [bw * .5, hy - hr + .04], [0, hy - hr + .06]] : [[0, lg - .06], [bw, lg - .04], [bw * 1.04, lg + .2], [bw * .92, hy - hr - .18], [bw * .5, hy - hr + .04], [0, hy - hr + .06]]), c: o.c }, { g: sph(hr, 16, 12), m: mx([0, hy, 0], [0, 0, 0], [1, 1.02, .98]), c: SK });
    p.push({ g: new THREE.SphereGeometry(hr * 1.09, 16, 10, 0, PI * 2, 0, PI * .56), m: mx([-hr * .16, hy + .03, 0], [0, 0, .5]), c: o.h }); for (const s of [1, -1]) p.push({ g: sph(.035, 6, 5), m: mx([hr * .9, hy, s * hr * .36], [0, 0, 0], [1, 1.5, 1]), c: 0x2a1c17 }, { g: sph(.05, 6, 5), m: mx([hr * .82, hy - hr * .32, s * hr * .55], [0, 0, 0], [.4, .6, 1]), c: 0xea9a86 });
    if (kid) { p.push({ g: new THREE.SphereGeometry(hr * 1.16, 16, 8, 0, PI * 2, 0, PI * .5), m: mx([0, hy + .08, 0]), c: 0xf7c62c }, { g: cyl(hr * 1.55, hr * 1.6, .045, 18), m: mx([0, hy + .1, 0]), c: 0xf2bb1e }, { g: box(.26, .44, .42), m: mx([-bw - .1, lg + .36, 0]), c: o.b }, { g: box(.08, .26, .44), m: mx([-bw - .26, lg + .42, 0]), c: hex(o.b).multiplyScalar(1.35).getHex() }); for (const s of [1, -1]) p.push({ g: box(.3, .05, .06), m: mx([.02, hy - hr - .06, s * .16]), c: o.b }); }
    else if (ob) p.push({ g: sph(.15, 10, 8), m: mx([-hr * .95, hy + .16, 0]), c: o.h }, { g: lathe([[bw + .1, hy - hr - .32], [bw * .6, hy - hr + .06], [0, hy - hr + .08]]), c: o.b });
    else if (v % 4 === 1 || v % 4 === 3) p.push({ g: sph(hr * .8, 10, 8), m: mx([-hr * .7, hy - .22, 0], [0, 0, 0], [.6, 1.1, 1]), c: o.h });
    if (!kid && !ob) p.push({ g: box(.34, .3, .12), m: mx([.02, lg + .06, bw + .16]), c: o.b });
    const bm = new THREE.Mesh(mg(p), M.folk); bm.castShadow = true; if (ob) bm.rotation.z = -.2; body.add(bm); const mk = (parts, x, y, z) => { const h = new THREE.Group(), m = new THREE.Mesh(mg(parts), M.folk); m.castShadow = true; h.add(m); h.position.set(x, y, z); body.add(h); return h; };
    const leg = s => mk([{ g: cap(.085, lg - .24), m: mx([0, -lg / 2 + .02, 0]), c: o.sk ? SK : o.l }, { g: box(.26, .1, .15), m: mx([.05, -lg + .05, 0]), c: kid ? 0xffffff : 0x3a2a22 }], ob ? -.04 : 0, lg, s * .12), arm = s => mk([{ g: cap(.065, H * .2), m: mx([0, -H * .13, 0]), c: o.c }, { g: sph(.075, 7, 6), m: mx([0, -H * .27, 0]), c: SK }], ob ? .12 : 0, hy - hr - .1, s * (bw + .04));
    const l1 = leg(1), l2 = leg(-1), a1 = arm(1), a2 = arm(-1); let cane; if (ob) { cane = mk(v % 2 ? [{ g: cyl(.025, .025, .95, 6), m: mx([0, .45, 0]), c: 0x6b4327 }, { g: new THREE.TorusGeometry(.09, .025, 5, 10, PI), m: mx([-.08, .92, 0]), c: 0x6b4327 }] : [{ g: box(.42, .5, .46), m: mx([.1, .5, 0]), c: 0x7d3140 }, { g: box(.04, .8, .4), m: mx([-.16, .72, 0], [0, 0, .25]), c: 0x55504c }, { g: cyl(.09, .09, .46, 10), m: mx([.2, .1, 0], [PI / 2, 0, 0]), c: 0x2a2826 }, { g: cyl(.09, .09, .46, 10), m: mx([-.08, .1, 0], [PI / 2, 0, 0]), c: 0x2a2826 }], .62, 0, v % 2 ? .2 : 0); }
    const um = mk([{ g: lathe([[0, .42], [.3, .36], [.6, .2], [.78, 0], [.76, -.02], [.55, .16], [0, .36]], 8), c: UMB[v % 6] }, { g: cyl(.02, .02, 1.05, 5), m: mx([0, -.1, 0]), c: 0x444444 }], .12, H + .22, .14); um.visible = false;
    g.add(body); g.scale.setScalar(1.28); scene.add(g); return { g, body, l1, l2, a1, a2, um, cane, kind, H: H * 1.28, yaw: null }; }
  // 待っている時間の輪
  const ringM = [...Array(9)].map((_, i) => new THREE.SpriteMaterial({ map: tex(96, 96, g => { const f = i / 8, c = f < .5 ? '#3f9a7a' : f < .8 ? '#eaa325' : '#d8412f'; g.fillStyle = 'rgba(255,252,244,.96)'; g.beginPath(); g.arc(48, 48, 40, 0, 7); g.fill(); g.lineWidth = 13; g.strokeStyle = '#e6ddca'; g.beginPath(); g.arc(48, 48, 32, 0, 7); g.stroke(); g.strokeStyle = c; g.beginPath(); g.arc(48, 48, 32, -PI / 2, -PI / 2 + Math.max(.02, f) * PI * 2); g.stroke(); g.strokeStyle = g.fillStyle = '#4a3a2c'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(48, 34); g.lineTo(48, 49); g.lineTo(58, 54); g.stroke(); }), depthTest: false, toneMapped: false, fog: false })), warnM = new THREE.SpriteMaterial({ map: tex(96, 96, g => { g.fillStyle = '#d8412f'; g.beginPath(); g.arc(48, 48, 40, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5; g.stroke(); g.fillStyle = '#fff'; g.fillRect(43, 22, 10, 32); g.beginPath(); g.arc(48, 66, 6, 0, 7); g.fill(); }), depthTest: false, toneMapped: false, fog: false });
  const rings = [...Array(26)].map(() => { const s = new THREE.Sprite(ringM[0]); s.visible = false; s.renderOrder = 9; scene.add(s); return s; });
  // ---- 雨 ----
  const NR = small ? 420 : 700, rp = new Float32Array(NR * 6), rv = [...Array(NR)].map(() => [r0() * 70 - 38, r0() * 26, r0() * 66 - 34]), rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3)); const rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xdfeaf2, transparent: true, opacity: .42 })); rain.frustumCulled = false; rain.visible = false; scene.add(rain);
  // ---- 時間ごとの光 ----
  const SKY = {
    asa: { bg: ['#9cc6dc', '#fbe6c6'], sun: 0xffe3b0, si: 2.5, dir: [40, 40, -34], h: [0xdcecf6, 0x9a8a72, 1.35], win: .25, lamp: .55, exp: 1.0, fog: 0xdfe3dc }, hiru: { bg: ['#6fb2d8', '#dff0f4'], sun: 0xfff4dc, si: 2.9, dir: [-26, 62, -22], h: [0xe4f2fa, 0xa2917a, 1.5], win: .06, lamp: .5, exp: .98, fog: 0xd7e6ea },
    yugata: { bg: ['#5f7396', '#f7b27a'], sun: 0xffb268, si: 3.3, dir: [-52, 31, -26], h: [0xc3c8e8, 0xa07c66, 1.75], win: .9, lamp: .9, exp: 1.12, fog: 0xe5b08c }, ame: { bg: ['#6d7d8a', '#aab6ba'], sun: 0xdfe8ee, si: .8, dir: [-20, 60, -10], h: [0xc6d6e0, 0x6d6a66, 1.5], win: .95, lamp: 1, exp: 1.0, fog: 0x9fb0b8, wet: 1 },
    yoru: { bg: ['#0e1a35', '#2f3b63'], sun: 0x9db6ff, si: .75, dir: [-34, 50, -20], h: [0x6f86c8, 0x3a2f3c, .95], win: 1.7, lamp: 1.25, exp: 1.12, fog: 0x1f2a4a, night: 1 } };
  const bgs = {}; for (const k in SKY) bgs[k] = tex(8, 256, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, SKY[k].bg[0]); q.addColorStop(.55, SKY[k].bg[1]); q.addColorStop(1, SKY[k].bg[1]); g.fillStyle = q; g.fillRect(0, 0, w, h); });
  { const p = new THREE.PMREMGenerator(R), s = new THREE.Scene(), dome = new THREE.Mesh(new THREE.SphereGeometry(20, 24, 12), new THREE.MeshBasicMaterial({ side: THREE.BackSide, map: tex(16, 128, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#b9cde6'); q.addColorStop(.48, '#ffe2b8'); q.addColorStop(.52, '#7a6a60'); q.addColorStop(1, '#4a4240'); g.fillStyle = q; g.fillRect(0, 0, w, h); }) })); s.add(dome); const e = p.fromScene(s, .02).texture; for (const m of [M.car, M.glass, M.road]) { m.envMap = e; m.envMapIntensity = m === M.road ? .12 : .75; } p.dispose(); }
  scene.fog = new THREE.Fog(0xffffff, 90, 210); const cur = {}; let sky = null, wet = 0, night = 0, lampK = 1;
  function setSky(k, now) { if (sky === k) return; sky = k; scene.background = bgs[k]; if (now) lerpSky(1); }
  const cA = new THREE.Color(), lerpC = (c, h, f) => c.lerp(cA.set(h), f);
  function lerpSky(f) { const s = SKY[sky]; lerpC(sun.color, s.sun, f); sun.intensity += (s.si - sun.intensity) * f; if (!cur.d) cur.d = new V3(...s.dir); cur.d.lerp(new V3(...s.dir), f); sun.position.copy(cur.d).normalize().multiplyScalar(95); lerpC(hemi.color, s.h[0], f); lerpC(hemi.groundColor, s.h[1], f); hemi.intensity += (s.h[2] - hemi.intensity) * f; M.glass.emissiveIntensity += (s.win - M.glass.emissiveIntensity) * f; M.sign.emissiveIntensity += (.12 + s.win * .3 - M.sign.emissiveIntensity) * f; R.toneMappingExposure += (s.exp - R.toneMappingExposure) * f; lerpC(scene.fog.color, s.fog, f); wet += ((s.wet || 0) - wet) * f; night += ((s.night || 0) - night) * f; lampK += (s.lamp - lampK) * f; M.road.roughness = .92 - wet * .62; M.road.envMapIntensity = .12 + wet * .7; M.road.color.setScalar(1 - wet * .34); M.walk.color.setScalar(1 - wet * .2); rain.visible = wet > .3; rain.material.opacity = .42 * wet; }
  // ---- カメラ ----
  const VIEW = { main: { p: [-34, 42, 45], t: [.5, 0, .5] }, game: { p: [-29, 43, 38], t: [3, 0, -3.4] }, guess: { p: [6.6, 6.2, 19.5], t: [8.6, 1.9, -6] } }; let vw = 'main', yaw = 0, zoom = 1, cp = new V3(...VIEW.main.p), ct = new V3(...VIEW.main.t), W = 1, H = 1;
  let qual = 1; function resize() { const r = canvas.getBoundingClientRect(); if (!r.width) return; W = r.width; H = r.height; R.setPixelRatio(Math.min(small ? 1.6 : 1.75, devicePixelRatio || 1) * qual); R.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); }
  const tmpM = new THREE.Matrix4(), Q = new THREE.Quaternion(), E3 = new THREE.Euler(), P3 = new V3(), S3 = new V3(1, 1, 1), YAW = LANES.map(l => l.ax === 'x' ? (l.dir > 0 ? 0 : PI) : (l.dir < 0 ? PI / 2 : -PI / 2));
  const carPos = (lane, s) => { const l = LANES[lane]; return l.ax === 'x' ? [s * l.dir, l.off] : [l.off, s * l.dir]; };
  function pedPos(p, x) { const c = CW[p.cw], o = c.at < 0 ? -1 : 1, B = 2.3 + p.back * .5; let u = x, side = 0; if (x < -B) { u = -B; side = -B - x; } else if (x > p.len + B) { u = p.len + B; side = x - p.len - B; } const a = (u - p.len / 2) * p.d, b = c.at + p.lat + o * side; return c.ax === 'z' ? [b, a] : [a, b]; }
  const COL = { car: [0x2ff5b4, 0xffc61e, 0xff3222], ped: [0x2ff5b4, 0, 0xff3222] }, OFF = { car: [0x17332b, 0x3a3018, 0x3a1a17], ped: [0x17332b, 0, 0x3a1a17] };
  let tm = 0; const c3 = new THREE.Color();
  function draw(sim, dt, k = 1) {
    tm += dt; lerpSky(RM ? 1 : Math.min(1, dt * 1.6));
    // 信号
    const blinkOn = tm % 1 < .5; lampS.forEach((l, i) => { let on; if (l.kind === 'car') on = sim.car(l.ph) === l.i; else { const p = sim.ped(l.ph); on = l.i === 2 ? p === 2 : p === 0 || (p === 1 && blinkOn); } c3.set(on ? COL[l.kind][l.i] : OFF[l.kind][l.i]); lamps.setColorAt(i, c3); c3.set(on ? COL[l.kind][l.i] : 0).multiplyScalar(on ? .55 * lampK + night * .2 : 0); glows.setColorAt(i, c3); l.on = on; }); lamps.instanceColor.needsUpdate = glows.instanceColor.needsUpdate = true;
    for (const f of figs) { f.l.forEach((l, i) => f.m.setColorAt(i, c3.set(l.on ? 0xffffff : 0x3a4744))); f.m.instanceColor.needsUpdate = true; }
    // 車
    for (const q in cars) for (const m of cars[q]) m.count = 0; let nl = 0, np = 0; const lamp = (lx, ly, lz, sx, sy, face, col, inten) => { if (nl >= NL) return; tmpM.compose(P3.set(lx, ly, lz), Q.setFromEuler(E3.set(0, face, 0)), S3.set(sx, sy, 1)); lights.setMatrixAt(nl, tmpM); lights.setColorAt(nl++, c3.set(col).multiplyScalar(inten)); };
    const dusk = clamp(night + wet * .5 + (sky === 'yugata' ? .5 : 0), 0, 1);
    sim.lanes.forEach((Ln, i) => { for (const c of Ln) { const s = c.ps + (c.s - c.ps) * k; if (s < -112 || s > 100) continue; const [x, z] = carPos(i, s - c.len / 2), ar = cars[c.type], m = ar[Math.floor(c.col * ar.length) % ar.length]; if (m.count >= ncar) continue; const y = YAW[i]; E3.set(0, y, RM ? 0 : clamp(c.a * .013, -.05, .035), 'YZX'); tmpM.compose(P3.set(x, RM ? 0 : Math.sin(tm * 21 + c.id) * .006 * (c.v < .3 ? 1 : 2), z), Q.setFromEuler(E3), S3.set(1, 1.04, 1.04)); E3.order = 'XYZ'; m.setMatrixAt(m.count++, tmpM);
      const fx = Math.cos(y), fz = -Math.sin(y), w = WID[c.type] / 2 - .27, br = c.a < -.5 || c.v < .3 ? 1.1 : dusk * .3, h = c.len / 2; for (const sd of [1, -1]) { if (br) lamp(x - fx * (h + .08) - fz * sd * w, .82, z - fz * (h + .08) + fx * sd * w, 1.1, .85, y - PI / 2, 0xff2010, br); if (dusk > .1) lamp(x + fx * (h + .1) - fz * sd * w, .74, z + fz * (h + .1) + fx * sd * w, 1.2, 1.1, y + PI / 2, 0xfff0cc, dusk); }
      if (dusk > .1 && np < 60) { E3.set(-PI / 2, 0, y, 'YXZ'); tmpM.compose(P3.set(x + fx * (h + 3.6), .05, z + fz * (h + 3.6)), Q.setFromEuler(E3.set(-PI / 2, 0, y)), S3.set(8.5, 3.6, 1)); pools.setMatrixAt(np, tmpM); pools.setColorAt(np++, c3.set(0xffd890).multiplyScalar(.34 * dusk)); }
      if (c.type === 'amb') { const f = tm * 3 % 1 < .5; lamp(x + fx * .6, 2.55, z + fz * .6, 4.2, 4.2, cam.rotation.y, 0xff2a18, f ? 1 : .25); } } });
    // ぬれた道・夜の道にうつる信号の色
    if (wet > .1 || night > .1) for (const l of lampS) if (l.on && l.kind === 'car' && np < 89) { P3.setFromMatrixPosition(l.m); const a = Math.atan2(cam.position.x - P3.x, cam.position.z - P3.z), d = 5.5; tmpM.compose(new V3(P3.x + Math.sin(a) * d, .06, P3.z + Math.cos(a) * d), Q.setFromEuler(E3.set(-PI / 2, 0, a, 'XYZ')), S3.set(1.5, 9, 1)); pools.setMatrixAt(np, tmpM); pools.setColorAt(np++, c3.set(COL.car[l.i]).multiplyScalar(.75 * Math.max(wet, night * .5))); }
    for (const q in cars) for (const m of cars[q]) m.instanceMatrix.needsUpdate = true; lights.count = nl; pools.count = np; lights.instanceMatrix.needsUpdate = pools.instanceMatrix.needsUpdate = lights.instanceColor.needsUpdate = pools.instanceColor.needsUpdate = true;
    // 人
    for (const q in pool) pool[q].n = 0; let ri = 0; for (const p of sim.peds) { const key = p.kind + p.look % 6, P = pool[key] || (pool[key] = { n: 0, a: [] }); if (!P.a[P.n]) P.a[P.n] = person(p.kind, p.look % 6); const o = P.a[P.n++], x = p.px + (p.x - p.px) * k, [wx, wz] = pedPos(p, x), [ax, az] = pedPos(p, x + .25), wait = p.st === 'wait'; o.g.visible = true; const on = Math.abs(CW[p.cw].ax === 'z' ? wz : wx) > p.len / 2; o.g.position.set(wx, on ? .16 : .02, wz); let y = Math.atan2(-(az - wz), ax - wx); if (o.id !== p.id || o.yaw === null) { o.id = p.id; o.yaw = y; } let dy = y - o.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); o.yaw += dy * Math.min(1, dt * 7); o.g.rotation.y = o.yaw; const sc = clamp(Math.min(x + 14, p.len + 14 - x) / 1.5, .01, 1) * 1.28; o.g.scale.setScalar(sc);
      const f = wait ? 0 : Math.sin(x * (p.kind === 'obaa' ? 5.2 : p.kind === 'kodomo' ? 4.6 : 3.4) + p.ph), am = p.kind === 'obaa' ? .34 : .62; o.l1.rotation.z = f * am; o.l2.rotation.z = -f * am; o.a1.rotation.z = -f * am * .8; o.a2.rotation.z = f * am * .8; o.body.position.y = wait ? (p.kind === 'kodomo' && !RM ? Math.max(0, Math.sin(tm * 5 + p.ph)) * .09 : 0) : Math.abs(f) * .05; o.body.rotation.z = !wait && p.kind === 'otona' && p.st === 'cross' && sim.ped(CW[p.cw].ph) !== 0 ? -.16 : 0; o.um.visible = wet > .4; if (o.um.visible) { o.a2.rotation.z = 2.4; }
      if (vw !== 'guess' && ri < rings.length && (p.late && p.st === 'cross' || wait && p.w > 1)) { const s = rings[ri++]; s.visible = true; s.material = p.late && p.st === 'cross' ? warnM : ringM[Math.min(8, Math.floor(p.w / 6))]; const z = p.late ? 1.9 : 1.15; s.scale.set(z, z, 1); s.position.set(wx, o.H + .85 + (p.late && !RM ? Math.abs(Math.sin(tm * 8)) * .35 : 0), wz); } }
    for (const q in pool) for (let i = pool[q].n; i < pool[q].a.length; i++) pool[q].a[i].g.visible = false; for (; ri < rings.length; ri++) rings[ri].visible = false;
    if (rain.visible) { for (let i = 0; i < NR; i++) { const v = rv[i]; v[1] -= dt * 30; if (v[1] < 0) v[1] += 26; rp.set([v[0], v[1], v[2], v[0] + .12, v[1] + .95, v[2]], i * 6); } rg.attributes.position.needsUpdate = true; }
    // カメラ
    const V = VIEW[vw], f = RM ? 1 : 1 - Math.exp(-dt * 3.2), wide = clamp((W / H - .8) / .9, 0, 1), z = zoom * (vw === 'guess' ? 1 - wide * .12 : 1.0 - wide * .2), a = yaw + (vw === 'main' && !RM ? Math.sin(tm * .12) * .05 : 0), dx = (V.p[0] - V.t[0]) * z, dz = (V.p[2] - V.t[2]) * z; cp.lerp(P3.set(V.t[0] + dx * Math.cos(a) - dz * Math.sin(a), V.t[1] + (V.p[1] - V.t[1]) * z, V.t[2] + dx * Math.sin(a) + dz * Math.cos(a)), f); ct.lerp(P3.set(...V.t), f); cam.position.copy(cp); cam.lookAt(ct); R.render(scene, cam);
  }
  function project(x, y, z) { P3.set(x, y, z).project(cam); return [(P3.x + 1) / 2 * W, (1 - P3.y) / 2 * H, P3.z < 1]; }
  let sf = 0, av = 16, hold = 0; R.shadowMap.autoUpdate = false; // 影は2コマに1回。重い端末では、画素の数を自動で下げる
  const drawQ = (sim, dt, k) => { sf++; if (sf % (qual < 1 ? 3 : 2) === 0 || sf < 3) R.shadowMap.needsUpdate = true; av += (dt * 1000 - av) * .04; if (++hold > 90 && av > 23 && qual > .75) { qual = Math.max(.75, qual - .13); hold = 0; av = 18; resize(); } draw(sim, dt, k); };
  return { draw: drawQ, get qual() { return qual; }, resize, setSky, project, carPos, view(v, now) { vw = v; if (v !== 'main') yaw = 0; if (now) { cp.set(...VIEW[v].p); ct.set(...VIEW[v].t); } }, turn(d) { yaw = clamp(yaw + d, -.7, .7); }, get yaw() { return yaw; }, info: () => R.info.render, VIEW, R };
}
"""

GAME = r"""
// ===== 画面・そうさ・あそび =====
(() => {
  const $ = id => document.getElementById(id), { clamp } = Core, RM = matchMedia('(prefers-reduced-motion: reduce)').matches, F = (x, n = 0) => Number(x).toFixed(n), LS = 'shingou-nanbyou:v1';
  const save = (() => { let d = {}; try { d = JSON.parse(localStorage.getItem(LS) || '{}'); } catch (e) {} return { get: (k, v) => d[k] === undefined ? v : d[k], set(k, v) { d[k] = v; try { localStorage.setItem(LS, JSON.stringify(d)); } catch (e) {} } }; })();
  let town = null; try { town = makeTown(THREE, $('snCv'), RM); } catch (e) { $('snNo').hidden = false; $('snNo').textContent = 'この端末では3Dの町を出せませんでした。下の計算や、青の波の実験は、そのまま使えます。'; }
  if (town) $('snNo').hidden = true;
  // ---- 音（はじめは消音） ----
  let AC = null, snd = false; const tone = (f, d = .12, ty = 'sine', v = .12, at = 0, f2) => { if (!snd || !AC) return; const t = AC.currentTime + at, o = AC.createOscillator(), g = AC.createGain(); o.type = ty; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + .012); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + .03); };
  const sfx = { tap: () => { tone(320, .07, 'triangle', .2); tone(180, .1, 'square', .05, .02); }, piyo: () => { tone(2100, .09, 'sine', .05, 0, 2700); tone(2000, .09, 'sine', .05, .13, 2600); }, ok: () => { tone(784, .1, 'triangle', .13); tone(1047, .16, 'triangle', .13, .09); }, ng: () => { tone(260, .2, 'sawtooth', .07, 0, 170); tone(200, .26, 'sawtooth', .06, .16, 120); }, near: () => tone(523, .16, 'triangle', .11), win: () => [523, 659, 784, 988, 1175].forEach((f, i) => tone(f, .22, 'triangle', .12, i * .1)), lose: () => [440, 392, 349].forEach((f, i) => tone(f, .25, 'triangle', .09, i * .16)), siren: () => { tone(960, .42, 'sine', .035); tone(770, .42, 'sine', .035, .44); }, tick: () => tone(1500, .03, 'square', .025) };
  $('bSnd').onclick = () => { snd = !snd; if (snd && !AC) try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {} if (AC && snd) AC.resume(); $('bSnd').textContent = snd ? '音 入' : '音 切'; $('bSnd').setAttribute('aria-pressed', snd); sfx.ok(); };

  // ---- ①の町 ----
  const P = { g0: 40, g1: 20, y: 3, ar: 2, v0: 40, q0: 500, q1: 250, type: 'fixed' }, SKN = { yugata: '夕方', yoru: '夜', ame: '雨', asa: '朝', hiru: '昼' }; let sky = 'yugata', speed = 1, mode = 'main', sim, acc = 0;
  const opt = () => ({ g: [P.g0, P.g1], y: P.y, ar: P.ar, v0: P.v0, flow: [P.q0, P.q1], type: P.type, wet: sky === 'ame' ? 1 : 0 });
  function freshMain() { sim = new Core.Sim({ ...opt(), seed: 5 + Math.floor(Math.random() * 999), pedRate: 10 }); sim.run(46 + P.g0 * .5); sim.st = { ...sim.st, late: 0, red: 0, peds: 0, cars: 0, delay: 0, out: 0 }; }
  const cyc = () => P.g0 + P.g1 + 2 * (P.y + P.ar);
  const SL = [['g0', 's', 10, 120, 1], ['g1', 's', 6, 90, 1], ['y', 's', 1, 6, .5], ['ar', 's', 0, 5, .5], ['v0', 'v', 30, 60, 10], ['q0', 'q', 100, 900, 50], ['q1', 'q', 50, 700, 50]];
  const unit = { s: v => F(v, v % 1 ? 1 : 0) + '秒', v: v => '時速' + v + 'km', q: v => '1時間に' + v + '台' };
  function syncSl() { for (const [k, u] of SL) { $('i_' + k).value = P[k]; $('o_' + k).textContent = unit[u](P[k]); } $('cycN').textContent = F(cyc(), cyc() % 1 ? 1 : 0); $('cycS').textContent = '大通りの青は ' + F(P.g0 / cyc() * 100) + '%'; document.querySelectorAll('#snType button').forEach(b => b.classList.toggle('on', b.dataset.v === P.type)); $('fixOnly').hidden = P.type !== 'fixed'; $('actNote').hidden = P.type === 'fixed'; bars(); talk(); }
  function bars() { const C = cyc(), w = x => (x / C * 100).toFixed(2) + '%', seg = (a) => a.map(([c, n]) => `<i class="${c}" style="width:${w(n)}">${n / C > .11 ? F(n, n % 1 ? 1 : 0) : ''}</i>`).join(''); $('barM').innerHTML = seg([['g', P.g0], ['y', P.y], ['r', C - P.g0 - P.y]]); $('barS').innerHTML = seg([['r', P.g0 + P.y + P.ar], ['g', P.g1], ['y', P.y], ['r', P.ar]].filter(q => q[1] > 0)); }
  function talk() { const C = cyc(), need = 20, L = $('snTalk'), cap = [Core.SAT * P.g0 / C, Core.SAT * P.g1 / C], yn = Core.yellow(P.v0); let k = 'ok', s;
    if (P.type !== 'fixed') { s = '車を見つける信号です。横道に だれも来なければ、大通りは ずっと青。だれか来たら、大通りの車が とぎれた時に 切りかわります。'; }
    else if (P.g1 < need) { k = 'ng'; s = `横道の青が ${P.g1}秒。この青で、人は 13mの大通りを わたります。1秒に1m 歩くと 13秒、点めつの7秒を足して <b>20秒</b>ほしい。これだと、おばあさんが 道にのこってしまいます。`; }
    else if (P.y < yn - .25) { k = 'ng'; s = `黄色が ${F(P.y, 1)}秒。時速${P.v0}kmの車が 安全に止まるには、およそ <b>${F(yn, 1)}秒</b>いります。止まれない車が、赤で 入ってきます。`; }
    else if (P.q0 > cap[0] * .97 || P.q1 > cap[1] * .97) { const i = P.q0 > cap[0] * .97 ? 0 : 1; k = 'ng'; s = `${i ? '横道' : '大通り'}は、いまの青だと 1車線に 1時間 ${F(cap[i])}台までしか 通れません。車のほうが多いので、列が <b>どんどん のびます</b>。`; }
    else if (C > 125) { k = 'hm'; s = `ひとまわり ${F(C)}秒。列は消えますが、赤の人は さいだい <b>${F(Math.max(C - P.g0 + 4, C - P.g1 + 7))}秒</b>も 待ちます。`; }
    else if (P.y > yn + 1.6 || P.ar > 3.5) { k = 'hm'; s = '黄色や 全部赤が 長めです。安全そうに見えますが、だれも進めない時間が ふえて、待ち時間が のびます。'; }
    else s = `ひとまわり <b>${F(C)}秒</b>。車の列も消えて、歩く人も わたりきれる、いい感じの秒数です。`;
    L.className = 'sn-talk ' + k; L.innerHTML = s; }
  for (const [k] of SL) { const e = $('i_' + k); e.addEventListener('input', () => { P[k] = +e.value; Object.assign(sim.o, mode === 'main' ? opt() : {}); if (k === 'q0' || k === 'q1') SL && sim.next && sim.next.forEach((n, i) => { sim.next[i] = Math.min(n, sim.t + 3600 / Math.max(50, sim.flowOf(i))); }); document.querySelectorAll('#snPre button').forEach(b => b.classList.remove('on')); syncSl(); }); }
  const PRE = { fast: [14, 8], calc: null, long: [110, 60] };
  document.querySelectorAll('#snPre button').forEach(b => b.onclick = () => { sfx.tap(); const v = b.dataset.v; if (PRE[v]) { [P.g0, P.g1] = PRE[v]; } else { const p = Core.plan(P.q0, P.q1, P.y, P.ar); P.g0 = p.g0; P.g1 = p.g1; } P.type = 'fixed'; document.querySelectorAll('#snPre button').forEach(q => q.classList.toggle('on', q === b)); if (mode === 'main') Object.assign(sim.o, opt()); syncSl(); });
  document.querySelectorAll('#snType button').forEach(b => b.onclick = () => { P.type = b.dataset.v; if (mode === 'main') Object.assign(sim.o, opt()); sfx.tap(); syncSl(); });
  $('bSky').onclick = () => { const k = Object.keys(SKN); sky = k[(k.indexOf(sky) + 1) % k.length]; $('bSky').textContent = SKN[sky]; town && town.setSky(sky); if (mode === 'main') sim.o.wet = sky === 'ame' ? 1 : 0; };
  $('bSpd').onclick = () => { speed = speed === 1 ? 3 : 1; $('bSpd').textContent = '×' + speed; };
  if (town) { let dn = null; const cv = $('snCv'); cv.addEventListener('pointerdown', e => { if (mode === 'main') dn = e.clientX; }); addEventListener('pointermove', e => { if (dn !== null) { town.turn((dn - e.clientX) * .005); dn = e.clientX; } }); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { dn = null; }); }

  // ---- 時計（ひとまわりの円） ----
  const dc = $('snDial'), dx = dc.getContext('2d'); dc.width = dc.height = 264;
  function dial() { const g = dx, s = sim, o = s.o, C = o.g[0] + o.g[1] + 2 * (o.y + o.ar), A = t => -Math.PI / 2 + t / C * Math.PI * 2; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 264, 264); g.fillStyle = 'rgba(24,28,32,.8)'; g.beginPath(); g.arc(132, 132, 130, 0, 7); g.fill(); const arc = (a, b, r, w, c) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.arc(132, 132, r, A(a) + .015, A(b) - .015); g.stroke(); }, half = o.g[0] + o.y + o.ar;
    const N = '#2fd6a0', Y = '#ffc423', X = '#8c3329'; arc(0, o.g[0], 112, 22, N); arc(o.g[0], o.g[0] + o.y, 112, 22, Y); arc(o.g[0] + o.y, C, 112, 22, X); arc(0, half, 84, 16, X); arc(half, half + o.g[1], 84, 16, N); arc(half + o.g[1], half + o.g[1] + o.y, 84, 16, Y); arc(half + o.g[1] + o.y, C, 84, 16, X);
    const q = s.sig, base = q.ph ? half : 0, bl = s.blink(q.ph), G = o.g[q.ph], u = base + (q.st === 'G' ? Math.min(q.t, G - bl) : q.st === 'B' ? G - bl + q.t : q.st === 'Y' ? G + q.t : G + o.y + q.t), a = A(u); g.strokeStyle = '#fff'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(132 + Math.cos(a) * 70, 132 + Math.sin(a) * 70); g.lineTo(132 + Math.cos(a) * 124, 132 + Math.sin(a) * 124); g.stroke(); g.lineCap = 'butt';
    const col = s.car(0); const rest = o.type !== 'fixed' ? null : col === 0 ? o.g[0] - u : col === 1 ? o.g[0] + o.y - u : C - u; g.fillStyle = [N, Y, '#ff6a55'][col]; g.textAlign = 'center'; g.font = '900 78px system-ui,sans-serif'; g.fillText(rest === null ? '？' : Math.max(0, Math.ceil(rest)), 132, 152); g.fillStyle = '#fff'; g.font = '700 25px system-ui,sans-serif'; g.fillText(['青 あと', '黄 あと', '赤 あと'][col], 132, 86); }

  // ---- 列の台数の札 ----
  const tags = [0, 1, 2, 3].map(() => { const e = document.createElement('span'); e.className = 'sn-tag'; $('snTags').appendChild(e); return e; }), TG = [[[0, 1], [-12, 3.2, -3.3]], [[2, 3], [12, 3.2, 3.3]], [[4], [-1.7, 3.2, 15]], [[5], [1.7, 3.2, -15]]];
  function tagDraw() { const on = mode !== 'guess'; TG.forEach(([ls, p], i) => { const n = Math.max(...ls.map(l => sim.queue(l))), e = tags[i]; if (!on || n < 2 || !town) { e.style.opacity = 0; return; } const [x, y] = town.project(...p), r = $('snView').getBoundingClientRect(); e.style.opacity = 1; const t = n + '台 待ち'; if (e.textContent !== t) e.textContent = t; e.classList.toggle('hot', n >= 8); e.style.transform = `translate(${clamp(x, 40, r.width - 40)}px,${clamp(y, 118, r.height - 80)}px) translate(-50%,-100%)`; }); }

  // ---- チップ ----
  let chipT = 0; const chip = (s, c = '', ms = 1500) => { const e = $('snChip'); e.textContent = s; e.className = 'sn-chip on ' + c; chipT = performance.now() + ms; };

  // ---- ② あてっこ ----
  const GL = [{ n: 'やさしい', T: [5, 9], pass: 200, y: [3, 3], ar: [2, 2] }, { n: 'ふつう', T: [7, 12], pass: 205, y: [3, 3], ar: [2, 2] }, { n: 'むずかしい', T: [8, 13], pass: 215, y: [3, 4.5], ar: [1, 2.5] }]; let gs = null, glv = save.get('glv', 0);
  const fit = () => { const st = $('snStage'), q = st.getBoundingClientRect(), hd = document.querySelector('header'), hh = hd && /sticky|fixed/.test(getComputedStyle(hd).position) ? hd.offsetHeight : 0; if (q.top < hh || q.bottom > innerHeight) scrollTo({ top: scrollY + q.top - hh - Math.max(4, Math.min(60, (innerHeight - hh - q.height) / 2)), behavior: RM ? 'auto' : 'smooth' }); };
  const pts = e => Math.max(0, Math.round(100 - Math.max(0, Math.abs(e) - .1) * 45));
  function gRound() { const L = GL[glv], R = Math.random, T = L.T[0] + R() * (L.T[1] - L.T[0]), y = L.y[0] + R() * (L.y[1] - L.y[0]), ar = L.ar[0] + R() * (L.ar[1] - L.ar[0]); sim = new Core.Sim({ g: [24 + R() * 14, 20], y, ar, flow: [650, 220], pedRate: 12, seed: 1 + Math.floor(R() * 1e6) }); sim.run(55); let n = 0; while (!(sim.sig.ph === 0 && Math.abs(sim.toGreen(1) - T) < .04) && n++ < 6000) { sim.step(); sim.ev.length = 0; } gs.T = sim.toGreen(1); gs.t = 0; gs.hit = null; gs.done = 0; gs.green = false; $('gBtn').disabled = false; $('gBtn').classList.remove('hit'); $('gRound').textContent = `${gs.r + 1}／3`; town && town.view('guess', true); $('snFade').classList.add('on'); setTimeout(() => $('snFade').classList.remove('on'), 60); }
  function gStart() { gs = { r: 0, res: [] }; $('snOver').hidden = true; hud('guess'); gRound(); fit(); }
  function gHit() { if (!gs || gs.hit !== null || gs.done) return; gs.hit = gs.t; $('gBtn').disabled = true; $('gBtn').classList.add('hit'); sfx.tap(); if (gs.t < gs.T) chip('おした！ 青になるかな…', '', 9000); else gScore(); }
  function gScore() { if (gs.done) return; const e = gs.hit === null ? 9 : gs.hit - gs.T, p = pts(e); gs.res.push({ e, p }); gs.done = gs.t; const a = Math.abs(e); if (a <= .5) { chip(`ぴったり！ ${F(a, 1)}秒ちがい`, 'good', 2100); sfx.win(); } else if (a < 1.3) { chip(`おしい！ ${F(a, 1)}秒 ${e < 0 ? 'はやい' : 'おそい'}`, '', 2100); sfx.near(); } else { chip(gs.hit === null ? '青になったよ！ おしてね' : `${F(a, 1)}秒 ${e < 0 ? 'はやかった' : 'おそかった'}`, 'bad', 2100); sfx.ng(); } gDots(); }
  const gDots = () => { $('gDots').innerHTML = [0, 1, 2].map(i => { const r = gs.res[i]; return `<i class="${r ? (r.p >= 80 ? 'a' : r.p >= 40 ? 'b' : 'c') : ''}">${r ? r.p : ''}</i>`; }).join(''); };
  function gTick(dt) { if (!gs) return; gs.t += dt; if (!gs.green && gs.t >= gs.T) { gs.green = true; sfx.piyo(); if (gs.hit !== null) gScore(); } if (!gs.done && gs.t > gs.T + 2.2) gScore(); if (gs.done && gs.t - gs.done > 2.3) { gs.r++; if (gs.r < 3) gRound(); else { gEnd(); return; } }
    const L = glv, left = gs.T - gs.t, sp = sim.ped(0), sc = sim.car(0); $('gGauge').hidden = L !== 0; if (L === 0) $('gGauge').firstElementChild.style.width = clamp(left / 9 * 100, 0, 100) + '%'; $('gCard').classList.toggle('solo', L === 2); $('gMe').className = 'lampbox ' + (gs.green ? 'g' : 'r'); $('gMeT').textContent = gs.green ? '青！' : '赤'; const bl = sp === 1 && gs.t * 2 % 1 > .5; $('gPed').className = 'lampbox ' + (sp === 2 ? 'r' : bl ? '' : 'g'); $('gPedT').textContent = ['青', '点めつ', '赤'][sp]; $('gCar').className = 'lampbox ' + ['g', 'y', 'r'][sc]; $('gCarT').textContent = ['青', '黄色', '赤'][sc]; }
  function gEnd() { const sum = gs.res.reduce((s, r) => s + r.p, 0), L = GL[glv], ok = sum >= L.pass, k = 'gb' + glv, best = save.get(k, 0), nw = sum > best; if (nw) save.set(k, sum); const avg = gs.res.reduce((s, r) => s + Math.min(3, Math.abs(r.e)), 0) / 3; last = `信号あてっこ（${L.n}）で ${sum}点！ 青になる時を 平均${F(avg, 1)}秒ちがいで 当てたよ`; ok ? sfx.win() : sfx.near(); card(`<p class="k">いつ青？あてっこ　${L.n}</p><p class="big">${sum}<small>点</small></p><p class="t">${ok ? '合格！ 信号の先読みが できてる' : 'あと ' + (L.pass - sum) + '点で 合格'}</p><ul>${gs.res.map((r, i) => `<li><span>${i + 1}回目</span><b>${Math.abs(r.e) > 5 ? 'おせなかった' : F(Math.abs(r.e), 1) + '秒 ' + (r.e < 0 ? 'はやい' : 'おそい')}</b></li>`).join('')}<li><span>自己ベスト</span><b>${Math.max(best, sum)}点${nw ? ' 新記録' : ''}</b></li></ul><p class="tip">${['横の歩行者の信号が 点めつ → 車が黄色 → 全部赤。この順番の<b>あと</b>に、青が来ます。', '車の黄色が つくと、青まで あと5秒くらい。「1、2…」と数えてみよう。', '見えるのは 車の流れだけ。車が 止まりはじめたら 黄色の合図。黄色と 全部赤の長さは、毎回ちがいます。'][glv]}</p>`, 'もう一度', gStart, ok && glv < 2 ? [GL[glv + 1].n + 'へ', () => { glv++; save.set('glv', glv); gStart(); }] : null); gs = null; }
  $('gBtn').addEventListener('pointerdown', e => { e.preventDefault(); gHit(); }); $('gBtn').addEventListener('click', gHit);

  // ---- ③ 町の信号係 ----
  let gm = null, klv = save.get('klv', 0), last = ''; const RATE = 2;
  const seed0 = () => 1 + Math.floor(Math.random() * 1e6);
  // つぎの場面と「お手本」を、カードを読んでいる間に 少しずつ計算しておく
  let pre = null;
  function prep(sd) { if (pre && pre.sc.lv === klv && !sd) return; const me = pre = { sc: Core.scenario(klv, sd || seed0()), bst: null, riv: null, cb: null }, g = Core.bestGen(me.sc); const go = () => { if (pre !== me) return; const t0 = performance.now(); while (performance.now() - t0 < 9) { const q = g.next(); if (q.done) { me.bst = q.value; me.riv = Core.rival(me.sc); if (me.cb) me.cb(); return; } } setTimeout(go, 4); }; setTimeout(go, 60); }
  function kStart(sd) { prep(sd); if (!pre.bst) { pre.cb = () => kStart(); const b = $('cA'); if (b) { b.textContent = '町を じゅんび中…'; b.disabled = true; } return; } const { sc, riv, bst } = pre; pre = null; sim = Core.newGame(sc, 'hand'); gm = { sc, riv, bst, log: [0], seg: null, ok: 0, sw: 0, ambOn: null }; $('snOver').hidden = true; hud('game'); $('kTgt').style.left = '100%'; town && town.view('game'); acc = 0; fit(); }
  const kGoal = () => gm.bst.total * Core.LEVEL[gm.sc.lv].k;
  function kPress() { if (!gm || sim.req || sim.sig.st !== 'G' || sim.t < .5) return; sim.req = true; gm.sw++; sfx.tap(); }
  $('kBtn').addEventListener('pointerdown', e => { e.preventDefault(); kPress(); }); $('kBtn').addEventListener('click', e => { if (!e.detail) kPress(); });
  addEventListener('keydown', e => { if (e.code !== 'Space' || $('snOver').hidden === false) return; if (mode === 'game' && gm) { e.preventDefault(); kPress(); } else if (mode === 'guess' && gs) { e.preventDefault(); gHit(); } });
  const slowOn = () => sim.peds.find(p => p.st === 'cross' && p.kind !== 'otona' && Core.CW[p.cw].ph === sim.sig.ph && (p.len - p.x) / p.v > Core.BLINK[sim.sig.ph]);
  function kTick() { const s = sim, sg = Core.segAt(gm.sc, s.t); if (gm.seg !== sg) { gm.seg = sg; town && town.setSky(sg.sky); $('kSeg').textContent = sg.name; chip(sg.name, 'seg', 1700); } while (gm.log.length <= s.t) gm.log.push(s.st.wait + s.st.late * Core.LATE);
    for (const e of s.ev) { if (e.k === 'late') { chip('赤になっちゃった！ ＋90秒', 'bad', 1900); sfx.ng(); $('snStage').classList.remove('shake'); if (!RM) { void $('snStage').offsetWidth; $('snStage').classList.add('shake'); } } if (e.k === 'ok' && e.p.kind === 'obaa') { gm.ok++; chip('おばあさん、わたれた！', 'good', 1100); sfx.ok(); } if (e.k === 'ok' && e.p.kind === 'kodomo') { gm.ok++; tone(1046, .08, 'triangle', .08); } if (e.k === 'green') sfx.piyo(); }
    const amb = s.lanes.flat().find(c => c.type === 'amb' && c.s < 5); if (amb && gm.ambOn !== amb.id) { gm.ambOn = amb.id; chip('救急車が 来た！ とおしてあげて', 'bad', 2200); } if (amb && (gm.sir || 0) < performance.now()) { gm.sir = performance.now() + 900; sfx.siren(); }
    $('kAmb').hidden = !amb; if (amb) $('kAmb').textContent = '救急車 ' + (Core.LANES[amb.lane].ph ? '横道' : '大通り') + (amb.v < 1.4 ? '：止まってる！' : 'に いる');
    const goal = kGoal(), mine = s.st.wait + s.st.late * Core.LATE, rv = gm.bst.log[Math.min(gm.bst.log.length - 1, Math.floor(s.t))] * Core.LEVEL[gm.sc.lv].k; $('kMe').style.width = clamp(mine / goal * 100, 0, 100) + '%'; $('kRv').style.width = clamp(rv / goal * 100, 0, 100) + '%'; $('kMeN').textContent = F(mine) + '秒'; $('kRvN').textContent = F(rv) + '秒'; $('kMe').classList.toggle('over', mine > rv); $('kTime').textContent = Math.max(0, Math.ceil((gm.sc.dur - s.t) / RATE)); $('kTb').style.width = clamp(100 - s.t / gm.sc.dur * 100, 0, 100) + '%';
    const q = s.sig, b = $('kBtn'), busy = q.st !== 'G' || s.req, sl = gm.sc.lv < 1 && slowOn(), q2 = Core.look(s, 95, 95), hot = gm.sc.lv < 1 && !busy && Core.cue(s); radar(q2); b.classList.toggle('hot', hot); b.classList.toggle('busy', busy); b.classList.toggle('care', !busy && !!sl); const nx = q.ph ? '大通り' : '横道'; const l1 = busy ? { G: '切りかえ中', B: '点めつ中…', Y: '黄色…', R: '全部赤…' }[q.st] : `${nx}を 青にする`, l2 = busy ? `つぎは ${nx}が 青` : sl ? (sl.kind === 'obaa' ? 'おばあさん' : '子ども') + `が あと${Math.max(1, Math.ceil(sl.len - sl.x))}m！` : hot ? 'いま きりかえどき！' : `いま ${q.ph ? '横道' : '大通り'}が 青（${Math.floor(q.t / RATE)}秒）`; if ($('kB1').textContent !== l1) $('kB1').textContent = l1; if ($('kB2').textContent !== l2) $('kB2').textContent = l2; $('kLm').className = q.st === 'Y' ? 'y' : q.st === 'R' ? 'r' : 'g';
    if (s.t >= gm.sc.dur) kEnd(); }
  // これから来る車と人：信号までの きょりを 横に見せる（左はし＝停止線）
  function radar(q) { road2d('kRad', (g, w, h) => { g.clearRect(0, 0, w, h); const X0 = 74, R = w - 10, X = d => X0 + 5 + clamp(d, 0, 95) / 95 * (R - X0 - 10); [0, 1].forEach(ph => { const y = ph ? h * .73 : h * .27, on = sim.sig.ph === ph && sim.sig.st !== 'R'; g.fillStyle = '#4b4f56'; g.fillRect(X0, y - 11, R - X0, 22); g.strokeStyle = 'rgba(255,255,255,.35)'; g.setLineDash([6, 7]); g.lineWidth = 1; g.beginPath(); g.moveTo(X0 + 6, y); g.lineTo(R, y); g.stroke(); g.setLineDash([]); g.fillStyle = on ? (sim.sig.st === 'Y' ? '#ffc423' : '#2ff0ae') : '#ff4a33'; g.fillRect(X0 - 5, y - 11, 5, 22); let n = 0;
      sim.lanes.forEach((L, i) => { const l = Core.LANES[i]; if (l.ph !== ph) return; const yy = y + (ph ? (i === 4 ? -5 : 5) : [-8, -2.7, 2.7, 8][i]); for (const c of L) { const d = -Core.G.stop[ph] - c.s; if (d <= 0 || d > 95) continue; n++; const len = Math.max(5, c.len / 95 * (R - X0) * .8), am = c.type === 'amb'; g.fillStyle = am ? (performance.now() % 500 < 250 ? '#fff' : '#ff4a33') : c.v < 1.4 ? '#ff9d86' : '#ffe08a'; g.fillRect(X(d), yy - (am ? 5 : 2), am ? 13 : len, am ? 10 : 4.4); } }); const pw = sim.peds.filter(p => p.st === 'wait' && Core.CW[p.cw].ph === ph).length; g.fillStyle = '#fff'; g.font = '800 12.5px system-ui,sans-serif'; g.textAlign = 'left'; g.fillText(ph ? '横道' : '大通り', 6, y - 1); g.font = '700 11px system-ui,sans-serif'; g.fillStyle = pw ? '#ffd977' : '#aab1b8'; g.fillText('人 ' + pw, 6, y + 12); if (gm.sc.lv < 1) { const t = String(n + pw); g.font = '900 15px system-ui,sans-serif'; g.textAlign = 'right'; g.lineWidth = 4; g.strokeStyle = '#2b3238'; g.strokeText(t, R - 4, y + 5); g.fillStyle = '#fff'; g.fillText(t, R - 4, y + 5); } }); }); }
  function graph(a, b, k) { const W = 300, H = 96, m = Math.max(a[a.length - 1], b[b.length - 1] * k, 1), pt = (q, f) => q.map((v, i) => `${(i / (q.length - 1) * W).toFixed(1)},${(H - 4 - v * f / m * (H - 12)).toFixed(1)}`).join(' '); return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="待ち時間の合計のグラフ"><polyline points="${pt(b, k)}" fill="none" stroke="#8b8f96" stroke-width="3" stroke-dasharray="6 5"/><polyline points="${pt(a, 1)}" fill="none" stroke="#14805f" stroke-width="4" stroke-linejoin="round"/><text x="6" y="16" font-size="12" font-weight="700" fill="#14805f">━ きみ</text><text x="62" y="16" font-size="12" font-weight="700" fill="#6b7078">┅ 目標</text></svg>`; }
  function kEnd() { const g = gm, L = Core.LEVEL[g.sc.lv], j = Core.judge(g.sc, sim.st.wait, sim.st.late, g.bst.total), pt = Math.round(g.bst.total / Math.max(1, j.m) * 100), line = Math.ceil(100 / L.k), key = 'ks' + g.sc.lv, best = save.get(key, 0), nw = pt > best; if (nw) save.set(key, pt); const late = sim.st.late, n = sim.sig.n / (g.sc.dur / 60), rt = g.riv.total + g.riv.late * Core.LATE; last = `町の信号係（${L.name}）で ${pt}点！ いちばん上手な お手本が100点`;
    const tip = late > 0 ? `わたりきれない人が ${late}人（1人 ＋90秒）。おばあさんは 1秒に およそ0.7m。大通りを わたるのに 19秒くらい かかります。わたり終わるのを 見てから 切りかえよう。` : sim.st.ambWait > 12 ? '救急車の待ち時間は、10倍で 数えています。下の図に 白と赤の印が見えたら、早めに 道をあけよう。' : n > 3.1 ? '切りかえるたびに、黄色と 全部赤の 5秒くらいは だれも進めません。車の かたまりを、まとめて 通してみよう。' : n < 1.7 ? '片方の青が 長すぎたかも。車が とぎれたら、すぐ 切りかえるのが コツです。' : '下の「これから来る車」を見て、青の道の かたまりが とぎれる時に 切りかえると、点が のびます。';
    j.win ? sfx.win() : sfx.lose(); card(`<p class="k">町の信号係　${L.name}</p><p class="stars" aria-label="星${j.star}つ">${[1, 2, 3].map(i => `<i class="${i <= j.star ? 'on' : ''}"></i>`).join('')}</p><p class="big${j.win ? '' : ' ng'}">${pt}<small>点</small></p><p class="t">${j.win ? 'せいこう！ 町が スイスイ' : (j.ratio < 1.15 ? 'おしい！ ' : 'つぎは いける！ ') + '合格は ' + line + '点'}</p>${graph(g.log, g.bst.log, L.k)}<ul><li><span>みんなの待ち時間</span><b>${F(j.m)}秒</b></li><li><span>お手本（100点）</span><b>${F(g.bst.total)}秒</b></li><li><span>${['時間で変わる信号', '計算した時間の信号', '感知器の信号'][g.sc.lv]}</span><b>${F(rt)}秒（${Math.round(g.bst.total / rt * 100)}点）</b></li><li><span>自己ベスト</span><b>${Math.max(best, pt)}点${nw ? ' 新記録' : ''}</b></li></ul><p class="tip">${tip}</p>`, 'もう一度', () => kStart(), j.win && klv < 2 ? [Core.LEVEL[klv + 1].name + 'へ', () => { klv++; save.set('klv', klv); kStart(); }] : null); gm = null; prep(); }

  // ---- カードと、はじめの画面 ----
  function card(html, b1, f1, b2) { const o = $('snOver'); o.hidden = false; o.innerHTML = `<div class="sn-card">${html}<button type="button" class="sn-go" id="cA">${b1}</button>${b2 ? `<button type="button" class="sn-go sub" id="cB">${b2[0]}</button>` : ''}<button type="button" class="sn-lk" id="cC">むずかしさを えらぶ</button></div>`; o.scrollTop = 0; hud('none'); fit(); $('cA').onclick = () => { sfx.tap(); f1(); }; if (b2) $('cB').onclick = () => { sfx.tap(); b2[1](); }; $('cC').onclick = () => intro(mode); }
  function intro(m) { const o = $('snOver'), g = m === 'guess', LV = g ? GL.map(x => x.n) : Core.LEVEL.map(x => x.name), cur = g ? glv : klv; hud('none'); gm = null; gs = null; o.hidden = false; fit(); const sub = g ? ['ゲージと 横の信号が 見える', '横の信号だけ 見える', '見えるのは 車の流れだけ'] : ['きりかえどきの 合図つき', '合図なし・救急車も 来る', 'お手本に せまろう'];
    o.innerHTML = `<div class="sn-card in"><p class="t0">${g ? 'いつ 青になる？ あてっこ' : '町の 信号係'}</p><p class="d">${g ? '目の前の 歩行者信号は 赤。<b>青になる しゅんかん</b>に ボタンを おそう。3回で 30秒くらい。' : 'ボタンは 1つ。どっちの道を 青にするか、きみが決める。<b>みんなの待ち時間</b>を へらそう。下の図で <b>これから来る車</b>を見て、青の道が とぎれた時が ねらいめ。切りかえには 5秒くらい かかるよ。'}</p><div class="lv">${LV.map((n, i) => `<button type="button" data-i="${i}" class="${i === cur ? 'on' : ''}"><b>${n}</b><small>${sub[i]}</small></button>`).join('')}</div><button type="button" class="sn-go" id="cA">はじめる</button></div>`; o.querySelectorAll('.lv button').forEach(b => b.onclick = () => { const i = +b.dataset.i; if (g) { glv = i; save.set('glv', i); } else { klv = i; save.set('klv', i); prep(); } o.querySelectorAll('.lv button').forEach(q => q.classList.toggle('on', q === b)); }); $('cA').onclick = () => { sfx.ok(); g ? gStart() : kStart(); }; if (!g) prep(); }
  function hud(h) { $('hMain').hidden = h !== 'main'; $('hGuess').hidden = h !== 'guess'; $('hGame').hidden = h !== 'game'; $('pGuess').hidden = mode !== 'guess'; $('pGame').hidden = mode !== 'game'; if (h === 'guess') { $('gDots').innerHTML = '<i></i><i></i><i></i>'; } $('snChip').className = 'sn-chip'; $('snView').classList.toggle('gv', mode === 'guess'); }
  function setMode(m) { mode = m; document.querySelectorAll('#snTabs button').forEach(b => { const on = b.dataset.m === m; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); $('ctlMain').hidden = m !== 'main'; $('snCta').hidden = true; $('bSpd').hidden = $('bSky').hidden = m !== 'main'; acc = 0; if (m === 'main') { $('snOver').hidden = true; gm = gs = null; hud('main'); freshMain(); town && (town.setSky(sky), town.view('main')); syncSl(); } else { freshMain(); town && (town.setSky(m === 'guess' ? 'yugata' : 'hiru'), town.view(m === 'guess' ? 'guess' : 'game')); intro(m); } }
  document.querySelectorAll('#snTabs button').forEach(b => b.onclick = () => { sfx.tap(); setMode(b.dataset.m); }); $('snCta').onclick = () => { setMode('guess'); gStart(); };

  // ---- 動かす ----
  let vis = true, prev = 0, ms = 0, nf = 0, cum = 0; new IntersectionObserver(e => { vis = e[0].isIntersecting; }).observe($('snView')); addEventListener('resize', () => town && town.resize());
  const statT = () => { const S = sim.st; $('stW').innerHTML = S.cars ? F(S.delay / S.cars) + '<small>秒</small>' : '—'; $('stQ').innerHTML = Math.max(...[0, 1, 2, 3, 4, 5].map(i => sim.queue(i))) + '<small>台</small>'; $('stL').innerHTML = S.late + '<small>人</small>'; $('stR').innerHTML = S.red + '<small>台</small>'; $('stL').parentElement.classList.toggle('hot', S.late > 0); $('stR').parentElement.classList.toggle('hot', S.red > 0); };
  function frame(now) { requestAnimationFrame(frame); const dt = Math.min(.05, (now - prev) / 1000); prev = now; if (!vis || document.hidden) return; const t0 = performance.now(); const rate = mode === 'main' ? speed : mode === 'game' && gm ? RATE : 1; acc += dt * rate; let n = 0; while (acc >= Core.DT && n++ < 8) { acc -= Core.DT; if (mode === 'game' && gm) { Core.gstep(sim); kTick(); if (!gm) break; } else sim.step(); sim.ev.length = 0; } if (n >= 8) acc = 0; if (mode === 'guess') gTick(dt);
    const t1 = performance.now(); if (town) town.draw(sim, dt, clamp(acc / Core.DT, 0, 1)); cum++; if (mode === 'main') { dial(); if (cum % 10 === 0) statT(); } if (cum % 3 === 0) tagDraw(); if (chipT && now > chipT) { $('snChip').classList.remove('on'); chipT = 0; } ms = ms * .95 + (performance.now() - t0) * .05; nf++; }

  // ---- なぜその秒数？ ----
  const calc = { m: 13, v: 40, q0: 500, q1: 250 };
  function road2d(id, f) { const c = $(id), r = c.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); if (!r.width) return; if (c.width !== Math.round(r.width * d)) { c.width = Math.round(r.width * d); c.height = Math.round(r.height * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); f(g, r.width, r.height); }
  const sky2 = (g, w, h, y) => { const q = g.createLinearGradient(0, 0, 0, y); q.addColorStop(0, '#8fa3bf'); q.addColorStop(1, '#f8d3a2'); g.fillStyle = q; g.fillRect(0, 0, w, y); g.fillStyle = '#a98d7b'; for (let x = 0, i = 0; x < w; x += 26 + (i * 17) % 21, i++) { const bh = 12 + (i * 31) % 26; g.fillRect(x, y - bh, 22 + (i * 13) % 14, bh); } };
  function man(g, x, y, s, f, c) { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = 'rgba(30,20,20,.25)'; g.beginPath(); g.ellipse(6, 1, 11, 3, 0, 0, 7); g.fill(); g.lineCap = 'round'; g.strokeStyle = '#33414f'; g.lineWidth = 4.6; g.beginPath(); g.moveTo(0, -14); g.lineTo(f * 6, -1); g.moveTo(0, -14); g.lineTo(-f * 6, -1); g.stroke(); g.fillStyle = c; g.beginPath(); g.moveTo(-6, -13); g.quadraticCurveTo(-7, -29, 0, -30); g.quadraticCurveTo(7, -29, 6, -13); g.fill(); g.strokeStyle = c; g.lineWidth = 3.6; g.beginPath(); g.moveTo(1, -26); g.lineTo(-f * 6 + 2, -17); g.stroke(); g.fillStyle = '#f2cba4'; g.beginPath(); g.arc(1, -36, 6.4, 0, 7); g.fill(); g.fillStyle = '#3a2418'; g.beginPath(); g.arc(-.4, -37.6, 6.8, 2.6, 6.1); g.fill(); g.restore(); }
  function autoCar(g, x, y, s, c, br) { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = 'rgba(20,18,24,.35)'; g.beginPath(); g.ellipse(2, 0, 36, 5, 0, 0, 7); g.fill(); g.fillStyle = c; g.beginPath(); g.moveTo(-33, -5); g.lineTo(-33, -14); g.quadraticCurveTo(-31, -18, -24, -18); g.lineTo(20, -18); g.quadraticCurveTo(33, -16, 34, -9); g.lineTo(34, -5); g.closePath(); g.fill(); g.fillStyle = '#25343f'; g.beginPath(); g.moveTo(-26, -18); g.lineTo(-20, -29); g.lineTo(6, -29); g.lineTo(18, -18); g.closePath(); g.fill(); g.fillStyle = c; g.fillRect(-21, -31, 28, 3); g.fillRect(-7, -30, 3, 13); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(-30, -16.5, 52, 1.6); g.fillStyle = br ? '#ff3a22' : '#8c2a20'; g.fillRect(-34, -14, 3.4, 5); g.fillStyle = '#ffeebf'; g.fillRect(31, -12, 3.4, 4); for (const q of [-20, 20]) { g.fillStyle = '#1f2125'; g.beginPath(); g.arc(q, -5, 6.4, 0, 7); g.fill(); g.fillStyle = '#b9bdc0'; g.beginPath(); g.arc(q, -5, 3, 0, 7); g.fill(); } g.restore(); }
  function drawA(t) { road2d('cvA', (g, w, h) => { const y = h * .62, m = calc.m, x0 = 34, x1 = w - 34, G = m / Core.WALK, B = Math.ceil(m / 2 / Core.WALK), cyc = G + B + 3, u = t * 3 % cyc; sky2(g, w, h, y - 16); g.fillStyle = '#c9b8a0'; g.fillRect(0, y - 16, w, h); g.fillStyle = '#5d5c60'; g.beginPath(); g.moveTo(x0 + 6, y - 14); g.lineTo(x1 - 6, y - 14); g.lineTo(x1 + 10, y + 24); g.lineTo(x0 - 10, y + 24); g.fill(); const n = Math.max(4, Math.round(m)); g.fillStyle = '#f7f4ec'; for (let i = 0; i < n; i++) { const a = (i + .25) / n, b = (i + .75) / n, X = (q, z) => { const l = x0 + 6 - z * 16, r = x1 - 6 + z * 16; return l + (r - l) * q; }; g.beginPath(); g.moveTo(X(a, 0), y - 13); g.lineTo(X(b, 0), y - 13); g.lineTo(X(b, 1), y + 23); g.lineTo(X(a, 1), y + 23); g.fill(); }
      const p = Math.min(1, u / G), x = x0 + (x1 - x0) * p; man(g, x, y + 10, .95, p < 1 ? Math.sin(u * 7) : .2, '#c4553f'); g.fillStyle = '#2b3238'; g.font = '800 13px system-ui,sans-serif'; g.textAlign = 'center'; g.strokeStyle = '#2b3238'; g.lineWidth = 1.5; const ya = h - 12; g.beginPath(); g.moveTo(x0, ya); g.lineTo(x1, ya); g.moveTo(x0, ya - 5); g.lineTo(x0, ya + 5); g.moveTo(x1, ya - 5); g.lineTo(x1, ya + 5); g.stroke(); g.fillStyle = '#c9b8a0'; g.fillRect(w / 2 - 34, ya - 9, 68, 18); g.fillStyle = '#2b3238'; g.fillText('はば ' + m + 'm', w / 2, ya + 5); const bl = u >= G; g.fillStyle = '#2d3432'; g.fillRect(w - 40, 8, 30, 50); g.fillStyle = u > G + B ? '#ff4a33' : '#4a2420'; g.beginPath(); g.arc(w - 25, 22, 9, 0, 7); g.fill(); g.fillStyle = u <= G || (bl && u <= G + B && u * 1.4 % 1 < .5) ? '#2fe0a8' : '#17332b'; g.beginPath(); g.arc(w - 25, 44, 9, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.9)'; g.textAlign = 'left'; g.font = '900 20px system-ui,sans-serif'; g.fillText(F(Math.min(u, G + B), 0) + '秒', 10, 26); }); }
  function drawB(t) { road2d('cvB', (g, w, h) => { const y = h * .68, v = calc.v / 3.6, D = Core.stopDist(calc.v), tr = 1, full = 48, k = (w - 60) / full, xs = w - 34, dur = tr + v / 3, u = Math.min(dur, Math.max(0, (t * .8 % (dur + 2.4)) - .6)), s = u < tr ? v * u : v * tr + v * (u - tr) - 1.5 * (u - tr) ** 2; sky2(g, w, h, y - 22); g.fillStyle = '#c9b8a0'; g.fillRect(0, y - 22, w, h); g.fillStyle = '#5d5c60'; g.fillRect(0, y - 14, w, 32); g.fillStyle = '#f7f4ec'; g.fillRect(xs, y - 14, 5, 32); const X = q => xs - (D - q) * k - 2, x0 = X(0), xm = X(v * tr); g.fillStyle = 'rgba(255,196,35,.75)'; g.fillRect(x0, y + 8, xm - x0, 7); g.fillStyle = 'rgba(224,74,50,.85)'; g.fillRect(xm, y + 8, xs - xm, 7); const br = u > tr; g.save(); g.translate(X(s) - 32, y + 8); if (!RM && br && u < dur) g.rotate(.02); autoCar(g, 0, 0, .92, '#4f7ea3', br); g.restore(); g.fillStyle = '#2b3238'; g.font = '800 12.5px system-ui,sans-serif'; g.textAlign = 'center'; g.fillText('気づくまで', Math.max(38, (x0 + xm) / 2), h - 26); g.fillText(F(v * tr, 1) + 'm', Math.max(38, (x0 + xm) / 2), h - 10); g.fillText('ブレーキ', (xm + xs) / 2, h - 26); g.fillText(F(D - v * tr, 1) + 'm', (xm + xs) / 2, h - 10); g.fillStyle = '#2d3432'; g.fillRect(w - 74, 8, 64, 24); ['#17332b', '#ffc423', '#3a1a17'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(w - 62 + i * 20, 20, 7.5, 0, 7); g.fill(); }); }); }
  function drawC() { road2d('cvC', (g, w, h) => { const W = Core.webster(calc.q0, calc.q1, 10), pl = Core.plan(calc.q0, calc.q1); g.fillStyle = '#2b3238'; g.fillRect(0, 0, w, h); const cx = w / 2, cy = h / 2, r = Math.min(w, h) / 2 - 10; const C = isFinite(W.C) ? pl.g0 + pl.g1 + 10 : 0; if (!C) { g.fillStyle = '#ff9d86'; g.font = '800 15px system-ui,sans-serif'; g.textAlign = 'center'; g.fillText('車が多すぎて、', cx, cy - 6); g.fillText('どんな秒数でも あふれます', cx, cy + 16); return; } let a = -Math.PI / 2; const seg = (n, c, tx) => { const b = a + n / C * Math.PI * 2; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, r, a, b); g.fillStyle = c; g.fill(); if (tx) { const m = (a + b) / 2; g.fillStyle = '#0f2c24'; g.font = '800 13px system-ui,sans-serif'; g.textAlign = 'center'; g.fillText(tx, cx + Math.cos(m) * r * .74, cy + Math.sin(m) * r * .74); g.fillText(n + '秒', cx + Math.cos(m) * r * .74, cy + Math.sin(m) * r * .74 + 15); } a = b; }; seg(pl.g0, '#2fd6a0', '大通り'); seg(3, '#ffc423'); seg(2, '#cf3d2a'); seg(pl.g1, '#7fdcc0', '横道'); seg(3, '#ffc423'); seg(2, '#cf3d2a'); g.fillStyle = '#2b3238'; g.beginPath(); g.arc(cx, cy, r * .42, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 24px system-ui,sans-serif'; g.textAlign = 'center'; g.fillText(C + '秒', cx, cy + 9); }); }
  function calcT() { const m = calc.m, G = m / Core.WALK, B = Math.ceil(m / 2 / Core.WALK); $('o_m').textContent = m + 'm'; $('rA').innerHTML = `${m} ÷ 1.0 ＝ <b>${F(G)}秒</b>（青）　${m} ÷ 2 ÷ 1.0 ≒ <b>${B}秒</b>（点めつ）`; const v = calc.v, ms_ = v / 3.6; $('o_cv').textContent = '時速' + v + 'km'; $('rB').innerHTML = `1 ＋ ${F(ms_, 1)} ÷（2×3）＝ <b>${F(Core.yellow(v), 1)}秒</b>`; $('o_c0').textContent = calc.q0 + '台'; $('o_c1').textContent = calc.q1 + '台'; const W = Core.webster(calc.q0, calc.q1, 10), p = Core.plan(calc.q0, calc.q1); $('rC').innerHTML = isFinite(W.C) ? `（1.5×10＋5）÷（1−${F(W.Y, 2)}）＝ <b>${F(W.C)}秒</b><br>歩く人のための 青20秒を 守ると <b>${p.g0 + p.g1 + 10}秒</b>` : `需要の合計が ${F(W.Y, 2)}。1に近いか こえているので、秒数だけでは さばけません。`; drawC(); }
  for (const [i, k] of [['i_m', 'm'], ['i_cv', 'v'], ['i_c0', 'q0'], ['i_c1', 'q1']]) $(i).addEventListener('input', () => { calc[k] = +$(i).value; calcT(); });
  const toTown = f => { f(); setMode('main'); document.querySelectorAll('#snPre button').forEach(b => b.classList.remove('on')); $('snTabs').scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'start' }); };
  $('tB').onclick = () => toTown(() => { P.v0 = Math.round(calc.v / 10) * 10; P.y = Math.round(Core.yellow(calc.v) * 2) / 2; P.type = 'fixed'; }); $('tC').onclick = () => toTown(() => { P.q0 = calc.q0; P.q1 = calc.q1; const p = Core.plan(P.q0, P.q1, 3, 2); P.y = 3; P.ar = 2; P.g0 = p.g0; P.g1 = p.g1; P.type = 'fixed'; }); $('tA').onclick = () => toTown(() => { P.g1 = clamp(Math.round(calc.m / 2), 6, 90); P.type = 'fixed'; });

  // ---- ひとまわりの長さを変える実験 ----
  const CS = [25, 30, 35, 40, 50, 60, 75, 90, 110, 130, 150, 180]; let sw = null;
  function swDraw() { road2d('cvS', (g, w, h) => { g.fillStyle = '#fffdf7'; g.fillRect(0, 0, w, h); const L = 40, T = 26, B = h - 34, Rr = w - 14, X = c => L + (c - 20) / 165 * (Rr - L), d = sw ? sw.p : [], mx = Math.max(24, ...d.map(q => Math.min(q[1], 60))), Y = v => B - Math.min(v, mx) / mx * (B - T); g.font = '700 11.5px system-ui,sans-serif'; g.fillStyle = '#59616c'; g.strokeStyle = '#e2ded4'; g.lineWidth = 1; g.textAlign = 'right'; for (let v = 0; v <= mx; v += mx > 40 ? 20 : 10) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(Rr, Y(v)); g.stroke(); g.fillText(v, L - 6, Y(v) + 4); } g.textAlign = 'center'; for (const c of [30, 60, 90, 120, 150, 180]) g.fillText(c, X(c), B + 16); g.fillText('ひとまわりの長さ（秒）', (L + Rr) / 2, h - 4); g.textAlign = 'left'; g.fillText('1台あたりの おくれ（秒）', 6, 14); if (!sw) { g.textAlign = 'center'; g.font = '800 14px system-ui,sans-serif'; g.fillText('「しらべる」を おすと、線が出ます', (L + Rr) / 2, (T + B) / 2); return; } if (isFinite(sw.w) && sw.w < 185) { const x = X(sw.w); g.fillStyle = 'rgba(47,214,160,.22)'; g.fillRect(X(Math.max(20, sw.w * .85)), T, X(Math.min(185, sw.w * 1.15)) - X(Math.max(20, sw.w * .85)), B - T); g.strokeStyle = '#14805f'; g.lineWidth = 2; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(x, T); g.lineTo(x, B); g.stroke(); g.setLineDash([]); g.fillStyle = '#0f6a4e'; g.font = '800 12.5px system-ui,sans-serif'; g.textAlign = x > w * .6 ? 'right' : 'left'; g.fillText('式の答え ' + F(sw.w) + '秒', x + (x > w * .6 ? -6 : 6), T + 12); } g.strokeStyle = '#cf3d2a'; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath(); d.forEach(([c, v], i) => i ? g.lineTo(X(c), Y(v)) : g.moveTo(X(c), Y(v))); g.stroke(); for (const [c, v] of d) { g.fillStyle = v > mx ? '#fff' : '#cf3d2a'; g.beginPath(); g.arc(X(c), Y(v), 4.5, 0, 7); g.fill(); g.stroke(); } }); }
  $('bSw').onclick = () => { sfx.tap(); const base = { y: P.y, ar: P.ar, v0: P.v0, wet: 0, flow: [P.q0, P.q1] }, W = Core.webster(P.q0, P.q1, 2 * (P.y + P.ar)); if (!isFinite(W.C)) { $('swT').textContent = 'いまの車の多さだと、どんな秒数でも あふれます。上のつまみで 車をへらしてから、しらべてください。'; return; } sw = { p: [], w: W.C, i: 0 }; $('bSw').disabled = true; const go = () => { const c = CS[sw.i++]; if (c > 2 * (P.y + P.ar) + 8) sw.p.push([c, Core.sweep1(c, base)]); swDraw(); $('swT').textContent = `ひとまわり ${c}秒を しらべています…`; if (sw.i < CS.length) setTimeout(go, 20); else { $('bSw').disabled = false; const b = sw.p.reduce((a, q) => q[1] < a[1] ? q : a), l = sw.p[sw.p.length - 1]; $('swT').innerHTML = `いちばん おくれが少なかったのは <b>${b[0]}秒</b>（1台 ${F(b[1], 1)}秒）。180秒だと 1台 ${F(l[1], 1)}秒。短すぎても、長すぎても ふえます。式の答えは <b>${F(sw.w)}秒</b>でした。`; } }; setTimeout(go, 20); };

  // ---- 青の波 ----
  const wo = { off: 0, d: 300, v: 40, C: 60, back: false }; let wv = null, wl = null, wt = 0, wvis = false; const wc = $('wvCv');
  new IntersectionObserver(e => { wvis = e[0].isIntersecting; }).observe(wc);
  function wCalc() { wv = Core.wave(wo); wl = null; $('o_off').textContent = wo.off + '秒'; $('o_wd').textContent = wo.d + 'm'; $('o_wv').textContent = '時速' + wo.v + 'km'; $('cBack').checked = wo.back; $('i_off').value = wo.off; $('i_wd').value = wo.d; $('i_wv').value = wo.v; const z = Math.round(wv.F.zero * 100), sp = wo.off ? wv.speed : 0; $('wZ').innerHTML = z + '<small>%</small>'; $('wK').innerHTML = F(wv.F.kmh) + '<small>km/時</small>'; $('wS').innerHTML = F(wv.F.stop, 1) + '<small>回</small>'; $('wB').innerHTML = wv.B ? Math.round(wv.B.zero * 100) + '<small>%</small>' : '—';
    const ok = z >= 90, both = wv.B && ok && wv.B.zero >= .9; $('wT').className = 'sn-talk ' + (ok ? 'ok' : 'hm'); $('wT').innerHTML = both ? `両方むきとも、ほとんど 止まりません！ ずらしが、ひとまわり（60秒）の 半分だからです。いつも こう うまくいくとは かぎりません。` : ok ? `青の波が できた！ ずらし ${wo.off}秒 → ${wo.d}m ÷ ${wo.off}秒 ＝ 時速 <b>${F(sp)}km</b>。この速さで走る車は、青を つぎつぎに 通れます。${wv.B ? ` でも、はんたい向きは ${Math.round(wv.B.zero * 100)}%だけ。` : ''}` : wo.off === 0 ? '5つの信号が いっせいに 青になります。つぎの信号に着くころには、赤。なかなか 進めません。「ずらし」を 動かしてみよう。' : sp > wo.v ? `波の速さは 時速 ${F(sp)}km。車（時速${wo.v}km）より速くて、おいていかれます。ずらしを 大きくしてみよう。` : `波の速さは 時速 ${F(sp)}km。車のほうが速くて、つぎの赤に 早く着いてしまいます。${wo.v > 45 ? '急いでも、赤で待つだけ。' : 'ずらしを 小さくしてみよう。'}`; }
  function wStatic(w, h, d) { const c = document.createElement('canvas'); c.width = w * d; c.height = h * d; const g = c.getContext('2d'); g.scale(d, d); const m = wM(w, h); g.fillStyle = '#fffdf7'; g.fillRect(0, 0, w, h); g.fillStyle = '#f3ede0'; g.fillRect(m.L, m.T, m.R - m.L, m.B - m.T); const K = wv; g.save(); g.beginPath(); g.rect(m.L, m.T, m.R - m.L, m.B - m.T); g.clip();
    if (wo.off > 0) { g.fillStyle = 'rgba(47,214,160,.2)'; for (let k = -6; k < 6; k++) { g.beginPath(); g.moveTo(m.X(k * K.C), m.Y(0)); g.lineTo(m.X(k * K.C + 4 * wo.off), m.Y(4 * wo.d)); g.lineTo(m.X(k * K.C + 4 * wo.off + K.g), m.Y(4 * wo.d)); g.lineTo(m.X(k * K.C + K.g), m.Y(0)); g.fill(); } }
    for (let i = 0; i < Core.WN; i++) for (let k = -6; k < 6; k++) { const s = k * K.C + i * wo.off, y = m.Y(i * wo.d) - 3; for (const [a, b, c2] of [[0, K.g, '#1fae80'], [K.g, K.g + K.y, '#f0b020'], [K.g + K.y, K.C, '#c43c2b']]) { g.fillStyle = c2; g.fillRect(m.X(s + a), y, m.X(s + b) - m.X(s + a), 6); } }
    const line = (cs, back, col) => { for (const c2 of cs) { g.lineWidth = 1.7; let st = null; g.beginPath(); g.strokeStyle = col; c2.p.forEach(([t, s], i) => { const y = m.Y(back ? 4 * wo.d - s : s); i ? g.lineTo(m.X(t), y) : g.moveTo(m.X(t), y); }); g.stroke(); g.strokeStyle = '#e0452f'; g.lineWidth = 3; g.beginPath(); c2.p.forEach(([t, s, v], i) => { const y = m.Y(back ? 4 * wo.d - s : s); if (v !== undefined && v < .6) { st === null ? g.moveTo(m.X(t), y) : g.lineTo(m.X(t), y); st = 1; } else st = null; }); g.stroke(); } }; if (K.r) line(K.r, true, 'rgba(150,110,60,.55)'); line(K.f, false, '#24506e'); g.restore();
    g.fillStyle = '#59616c'; g.font = '700 11px system-ui,sans-serif'; g.textAlign = 'right'; for (let i = 0; i < 5; i++) g.fillText(i * wo.d + 'm', m.L - 5, m.Y(i * wo.d) + 4); g.textAlign = 'center'; for (let t = 0; t <= m.W; t += 60) g.fillText(t + '秒', clamp(m.X(t + m.t0), m.L + 8, m.R - 12), m.B + 14); g.fillText('時間 →', (m.L + m.R) / 2, h - 2); g.save(); g.translate(10, (m.T + m.B) / 2); g.rotate(-Math.PI / 2); g.fillText('きょり →', 0, 0); g.restore(); return c; }
  const wM = (w, h) => { const L = 48, R = w - 10, T = 100, B = h - 30, t0 = 45, W = w < 500 ? 150 : 210, pad = .07; return { L, R, T, B, t0, W, X: t => L + (t - t0) / W * (R - L), Y: s => B - (s + wv.end * pad) / (wv.end * (1 + pad)) * (B - T) }; };
  function wDraw(dt) { const r = wc.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1), w = r.width, h = r.height; if (!w) return; if (wc.width !== Math.round(w * d)) { wc.width = Math.round(w * d); wc.height = Math.round(h * d); wl = null; } if (!wl) wl = wStatic(w, h, d); const g = wc.getContext('2d'), m = wM(w, h); wt += dt * 9; if (wt > m.W) wt = 0; const t = m.t0 + wt; g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(wl, 0, 0); g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = 'rgba(255,253,247,.62)'; g.fillRect(m.X(t), m.T, m.R - m.X(t), m.B - m.T); g.strokeStyle = '#2b3238'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(m.X(t), m.T); g.lineTo(m.X(t), m.B); g.stroke();
    // 上の道（ななめ上から見た一本道）
    const q = g.createLinearGradient(0, 0, 0, 92); q.addColorStop(0, '#7f92b0'); q.addColorStop(.55, '#f6cf9f'); g.fillStyle = q; g.fillRect(0, 0, w, 92); g.fillStyle = '#a8816b'; for (let x = 0, i = 0; x < w; x += 20 + (i * 17) % 19, i++) { const bh = 14 + (i * 37) % 24; g.fillRect(x, 48 - bh, 18 + (i * 7) % 12, bh); g.fillStyle = (i % 3) ? '#a8816b' : '#ffe0a0'; if (!(i % 3)) g.fillRect(x + 5, 48 - bh + 5, 4, 4); g.fillStyle = i % 2 ? '#97725f' : '#b48d75'; } g.fillStyle = '#cfbda3'; g.fillRect(0, 48, w, 44); g.fillStyle = '#5d5c60'; g.fillRect(0, 55, w, 28); g.strokeStyle = 'rgba(255,255,255,.75)'; g.setLineDash([9, 8]); g.beginPath(); g.moveTo(0, 69); g.lineTo(w, 69); g.stroke(); g.setLineDash([]);
    const SX = s => 26 + (s + 60) / (wv.end + 60) * (w - 40), at = (c2) => { const p = c2.p; if (t < p[0][0] || (c2.t1 && t > c2.t1)) return null; let i = 0; while (i < p.length - 1 && p[i + 1][0] < t) i++; const a = p[i], b = p[Math.min(p.length - 1, i + 1)], f = b[0] > a[0] ? (t - a[0]) / (b[0] - a[0]) : 0; return [a[1] + (b[1] - a[1]) * f, (b[2] ?? 9)]; };
    const cr = (x, y, c2, dir, br) => { g.save(); g.translate(x, y); g.scale(dir * .3, .3); autoCar(g, 0, 0, 1, c2, br); g.restore(); }; if (wv.r) wv.r.forEach((c2, i) => { const p = at(c2); if (p) cr(SX(4 * wo.d - p[0]) + 9, 66, ['#c9a06a', '#d9b98b'][i % 2], -1, p[1] < .8); }); wv.f.forEach((c2, i) => { const p = at(c2); if (p) cr(SX(p[0]) - 10, 81, ['#4f7ea3', '#e9836b', '#f4ead2', '#7fb7b0'][i % 4], 1, p[1] < .8); });
    for (let i = 0; i < 5; i++) { const s = wv.st(i, t), x = SX(i * wo.d) + 3; g.fillStyle = '#8d8579'; g.fillRect(x - 1.2, 26, 2.4, 30); g.fillStyle = '#2d3432'; g.beginPath(); g.roundRect(x - 17, 13, 34, 13, 4); g.fill(); ['#2ff0ae', '#ffc423', '#ff4a33'].forEach((c2, k) => { g.fillStyle = k === s ? c2 : 'rgba(255,255,255,.12)'; g.beginPath(); g.arc(x - 10 + k * 10, 19.5, 4, 0, 7); g.fill(); if (k === s) { g.globalAlpha = .3; g.beginPath(); g.arc(x - 10 + k * 10, 19.5, 8, 0, 7); g.fill(); g.globalAlpha = 1; } }); }
    for (const [cs, bk] of [[wv.f, 0], [wv.r || [], 1]]) for (const c2 of cs) { const p = at(c2); if (!p) continue; const y = m.Y(bk ? 4 * wo.d - p[0] : p[0]); if (y < m.T || y > m.B) continue; g.fillStyle = p[1] < .8 ? '#e0452f' : bk ? '#a87b3c' : '#24506e'; g.beginPath(); g.arc(m.X(t), y, 4, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.2; g.stroke(); } }
  let wtm = 0; const wSoon = () => { clearTimeout(wtm); wtm = setTimeout(wCalc, 15); };
  $('i_off').oninput = e => { wo.off = +e.target.value; wSoon(); }; $('i_wd').oninput = e => { wo.d = +e.target.value; wSoon(); }; $('i_wv').oninput = e => { wo.v = +e.target.value; wSoon(); }; $('cBack').onchange = e => { wo.back = e.target.checked; wCalc(); };
  $('w0').onclick = () => { sfx.tap(); wo.off = 0; wCalc(); }; $('wFit').onclick = () => { sfx.ok(); wo.off = Math.round(wo.d / (wo.v / 3.6)) % 60; wCalc(); }; $('w60').onclick = () => { sfx.tap(); wo.v = 60; wo.off = Math.round(wo.d / (40 / 3.6)) % 60; wCalc(); };
  let abv = false; new IntersectionObserver(e => { abv = e[0].isIntersecting; }).observe($('snCalc')); let p2 = 0; (function f2(now) { requestAnimationFrame(f2); const dt = Math.min(.05, ((now || 0) - p2) / 1000); p2 = now || 0; if (document.hidden) return; if (wvis && wv) wDraw(RM ? dt * .4 : dt); if (abv) { drawA(p2 / 1000); drawB(p2 / 1000); } })();
  addEventListener('resize', () => { drawC(); swDraw(); });

  // ---- シェア ----
  const share = () => (last || `信号が ひとまわりする時間は、場所と時間で ちがう。秒数を自分で決めて、町の車の列が どうなるか ためしてみた（ひとまわり${F(cyc())}秒）`);
  $('shareBtn').onclick = () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(share()) + '&url=' + encodeURIComponent(location.origin + location.pathname) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener');
  $('copyBtn').onclick = async () => { const b = $('copyBtn'), t = b.textContent; try { await navigator.clipboard.writeText(share() + '\n' + location.origin + location.pathname); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => { b.textContent = t; }, 1700); };

  if (town) { town.resize(); town.setSky(sky, true); town.view('main', true); } setMode('main'); $('snCta').hidden = false; calcT(); swDraw(); wCalc(); requestAnimationFrame(frame);
  window.__t = { Core, get sim() { return sim; }, P, town, setMode, kStart, gStart, wo, wCalc, get wv() { return wv; }, get gm() { return gm; }, get gs() { return gs; }, get pre() { return pre; }, pts, GL, set lv(v) { klv = glv = v; }, setSky: k => { sky = k; town.setSky(k, true); }, perf: () => ({ ms: +ms.toFixed(2), frames: nf, calls: town && town.info().calls, tri: town && town.info().triangles }), check: { yellow40: Core.yellow(40), webster: Core.webster(500, 250, 10).C, ped13: Core.pedGreen(13) + Math.ceil(Core.pedBlink(13)) } };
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
    js = CORE + VIEW + GAME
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
    <link rel="modulepreload" href="../../assets/three/three.module.js">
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
<style>{STYLE}</style>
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
    <p class="sn-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="sn-ans">{ANSWER}</p>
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

<script type="module">
import * as THREE from '../../assets/three/three.module.js';
{js}</script>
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
