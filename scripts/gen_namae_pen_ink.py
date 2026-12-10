# -*- coding: utf-8 -*-
"""名前ペンのインクがなくなるまで（2026-12-10・リクエスト「名前ペンのインクがなくなるまで」）
   sims/namae-pen-ink/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_namae_pen_ink.py
   ① ペンの断面（キャップ・ペン先・中綿・軸）＋ペン先の拡大（毛細管現象）＋名前を何度も書くアニメ
   ② 持ち物（えんぴつ・ノート・うわばき・体そう服・水とう・消しゴム）に名前を書いて、何個目でインクが切れるか
   ③ 書いた線を1本につなげた長さを、東京タワー・スカイツリー・トラック・プールと比べる
   ④ 毛細管現象（細い管ほど高くのぼる。h=2γcosθ/(ρgr)）
   ⑤ ほかの筆記具（鉛筆・シャープしん・油性ボールペン）と書ける距離を比べる
   ※ 入力した名前は、画面の中の計算と絵にだけ使う。送信・保存はしない（localStorage も使わない）。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "namae-pen-ink"
NAME = "名前ペンのインクがなくなるまで"
CAT = "ふしぎ・現象"
TITLE = "名前ペンのインクがなくなるまで｜油性ペン1本で名前は何回書ける？毛細管現象のシミュレーター｜シミュラボ"
DESC = ("名前ペン（油性マーカー）1本で、自分の名前を何回書けるかを計算するシミュレーター。"
        "ペンの断面で中綿のインクがへるようす、ペン先から紙へインクが伝わる毛細管現象、持ち物に名前を書いて何個目でインクが切れるかを、アニメーションで見られます。"
        "筆記距離はJIS S 6037（マーキングペン）の基準300mを使っています。")
OG_T = "名前ペンのインクがなくなるまで"
OG_D = "名前ペン1本で、自分の名前は何回書ける？ペンの中のインクがへるようすと、毛細管現象のしくみを動かして見てみよう。"
H1 = "名前ペンの<br>インクがなくなるまで"
LEAD = ("名前ペン（油性マーカー）1本で、自分の名前を何回書けるでしょうか。"
        "ペンが書ける線の長さを、名前1回ぶんの線の長さでわると、回数がわかります。ペンの中のインクがへっていくようすと、インクがペン先まで伝わるしくみ（毛細管現象）を見てみましょう。")
NOTE = ("💌 このシミュレーターは、「名前ペンのインクがなくなるまで」というリクエストにこたえて作りました。"
        "ペンが書ける線の長さは、JIS S 6037（マーキングペン）の基準「300m以上」を使っています。"
        "入力した名前は、この画面の中の計算と絵にだけ使います。どこにも送信・保存しません。")

# ---------- 定数（JS と同じ値。本文の数字はここで計算して入れる） ----------
D_JIS = 300          # マーキングペンの筆記距離の基準 m（JIS S 6037:2006 表1「筆記距離が300m以上」）
D_MAX = 1000         # スライダーの上限 m（このページの設定）
W_FINE, W_XFINE = 1.0, 0.4   # 線の太さ mm（シヤチハタ 油性マーカーツイン 細字タイプ K-041T「約0.4mm・約1mm」）
TIP_F_XFINE = W_XFINE / W_FINE   # 極細のインクの使い方（細字を1として、線の太さに比例すると考えためやす）
CLOTH_F = 2          # 布に書くときのインクの使い方（紙の何倍か。このページの設定・出典なし）
CAP_OK_MIN = 30      # JIS S 6037:2006 復元性：油性はキャップを外して30分、水平に放置
CAP_REST_H = 24      # 同：かすれたときは、キャップをしてさらに24時間、水平に放置
CAP_WATER_H = 5      # 同：水性は5時間
PENCIL_KM = 50       # 鉛筆1本（HB）の筆記距離 約50km（トンボ鉛筆・三菱鉛筆・日本鉛筆工業協同組合）
SHARP_M = 240        # シャープしん1本（0.5mm・HB・60mm を全部使ったとき）約240m（トンボ鉛筆）
SHARP_M2 = 225       # 同（残るしんを引いて45mm使うとき）約225m（日本筆記具工業会）
BALL_M = 300         # 油性ボールペンの筆記距離の基準 300m以上（JIS S 6039:2006 表5）
TOWER, TREE = 333, 634   # 東京タワー・東京スカイツリーの高さ m
TRACK, POOL = 200, 25    # トラック1周・プールの長さ m（このページの設定）
GAMMA, RHO, GRAV, THETA = 0.0728, 1000, 9.81, 0   # 水の表面張力 N/m（20℃）・密度 kg/m³・重力加速度 m/s²・接触角°（英語版ウィキペディア Capillary action の例）
NAME0, SIZE0, PERDAY0 = "やまだ はな", 8, 3   # はじめの例（名前・文字の大きさ mm・1日に書く回数）
ITEMS = [("えんぴつ", "plastic"), ("ノート", "paper"), ("うわばき", "cloth"), ("体そう服", "cloth"), ("水とう", "plastic"), ("消しゴム", "paper")]
SURF_F = {"paper": 1, "cloth": CLOTH_F, "plastic": 1}
SET_F = sum(SURF_F[s] for _, s in ITEMS)   # 持ち物6こセットで使うインク（紙に1回書くぶんの何倍か）


def cap_h(r_mm):
    """半径 r mm のガラス管を水がのぼる高さ mm（ジュリンの式 h=2γcosθ/(ρgr)）"""
    return 2 * GAMMA * math.cos(math.radians(THETA)) / (RHO * GRAV * (r_mm / 1000)) * 1000


def times(len_mm, tip_f=1, surf_f=1, d=D_JIS):
    """名前1回の線の長さ mm → 書ける回数（切り捨て）"""
    return math.floor(d / (len_mm / 1000 * tip_f * surf_f) + 1e-9)


def names_table():
    rows = ""
    for L in (50, 100, 150, 200, 300):
        rows += (f"<tr><td><b>{L}mm（{L / 10:g}cm）</b></td><td>{times(L):,}回</td>"
                 f"<td>{times(L, TIP_F_XFINE):,}回</td><td>{times(L, 1, CLOTH_F):,}回</td></tr>")
    return ('<div class="tbl-scroll"><table><thead><tr><th>名前1回の線の長さ</th><th>細字・紙</th>'
            f'<th>極細・紙<br>（めやす）</th><th>細字・布<br>（めやす）</th></tr></thead><tbody>{rows}</tbody></table></div>')


def cap_table():
    rows = "".join(f"<tr><td><b>{r:g}mm</b></td><td>約{cap_h(r):.1f}mm</td></tr>" for r in (2, 1, 0.5, 0.2, 0.1))
    return ('<div class="tbl-scroll"><table style="min-width:280px"><thead><tr><th>ガラス管の半径</th><th>水がのぼる高さ</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def tool_table():
    rows = [("鉛筆1本（HB）", f"約{PENCIL_KM}km", "しんをけずらずに全部使ったとして、機械ではかった数字（トンボ鉛筆・三菱鉛筆・日本鉛筆工業協同組合）"),
            ("シャープしん1本（0.5mm・HB）", f"約{SHARP_M}m", f"長さ60mmを全部使ったとき（トンボ鉛筆）。残るしんを引くと約{SHARP_M2}m（日本筆記具工業会）"),
            ("油性ボールペン", f"{BALL_M}m以上", "JIS S 6039 の基準（これ以上書けること、という決まり）"),
            ("名前ペン（油性マーキングペン）", f"{D_JIS}m以上", "JIS S 6037 の基準（これ以上書けること、という決まり）")]
    return ('<div class="tbl-scroll"><table><thead><tr><th>筆記具</th><th>書ける線の長さ</th><th>数字の意味</th></tr></thead><tbody>'
            + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</tbody></table></div>")


Q_LEN = 150   # クイズに使う名前1回の線の長さ mm
Q_DAY = 5     # クイズに使う1日に書く回数

FAQ = [
    ("名前ペン1本で、名前は何回書けますか？",
     f"「ペンが書ける線の長さ ÷ 名前1回ぶんの線の長さ」で計算できます。JIS S 6037（マーキングペン）では、筆記距離が{D_JIS}m以上あることが決まりです。"
     f"たとえば名前1回の線の長さが{Q_LEN}mm（{Q_LEN / 10:g}cm）なら、{D_JIS}m ÷ {Q_LEN / 1000:g}m ＝ {times(Q_LEN):,}回です。"
     "じっさいのペンは基準より長く書けるものもあるので、これは「少なくともこれくらい」という数字です。"),
    ("名前1回ぶんの線の長さは、どうやって決めているのですか？",
     "画面に文字をかいて、インクがのった面積を線の太さでわり、線の長さを見積もっています（面積 ÷ 太さ ＝ 長さ）。線の太さは、同じ書体の「一」の字からはかります。"
     "こうして出した「文字の高さの何倍か」に、文字の大きさ（mm）をかけます。お使いの画面の書体からはかるので、機種によって少し変わる、めやすの数字です。"),
    ("インクが残っているのに、書けなくなることがあるのはなぜですか？",
     "キャップを外したままにすると、インクの中の溶剤（ようざい・色のもとをとかしている液体）がペン先から蒸発して、ペン先が乾くからです。"
     f"JIS S 6037 では、油性のペンはキャップを外して{CAP_OK_MIN}分おいたあと、ひどくかすれないことを確かめます。"
     "何分で書けなくなるかは、ペンや気温でちがうので、このページでは計算していません。"),
    ("毛細管現象（もうさいかんげんしょう）とは何ですか？",
     "細いすきまを、液体がひとりでに進んでいく現象です。ティッシュのはしを水につけると、水が上にのぼってくるのと同じです。"
     f"すきまが細いほど高くのぼり、水とガラス管の場合、半径1mmなら約{cap_h(1):.1f}mm、半径0.1mmなら約{cap_h(0.1):.1f}mmのぼります。"
     "名前ペンは、中綿（なかわた）にふくませたインクを、この力でペン先まで運んでいます。"),
    ("油性ペンと水性ペンは、何がちがうのですか？",
     "インクの溶剤がちがいます。水性は主に水、油性は主に、蒸発しやすい有機溶剤（アルコールのなかまなど）です。"
     "油性は乾くのが速く、プラスチックや金属にもインクがのりやすいのがとくちょうです（日本筆記具工業会）。"),
    ("油性ペンは、なぜにおいがするのですか？",
     "インクの溶剤が蒸発して、空気にまざるからです。書いた線がすぐ乾くのは、溶剤がすぐ蒸発するおかげですが、そのぶん、においも出ます。"
     "長い時間使うときは、まどを開けて空気を入れかえましょう。"),
    ("このシミュレーターは、どこまで正確ですか？",
     f"ペンが書ける長さ（{D_JIS}m）は JIS の基準、鉛筆やシャープしんの長さはメーカーや業界団体の数字です。"
     f"名前1回の線の長さ、極細のインクの使い方（細字の{TIP_F_XFINE:g}倍）、布のインクの使い方（紙の{CLOTH_F}倍）は、このページで決めためやすです。"
     "名前ペンの商品ごとの筆記距離は、メーカーが公表している数字を確認できなかったので、使っていません。"),
]
REL = [("gakkou-jikan-okane", "🏫", "学校の時間とお金シミュレーター"), ("ringo-dekiru-made", "🍎", "りんごができるまでシミュレーター"),
       ("kuuki-mizu", "💉", "とじこめた空気と水のシミュレーター"), ("joutai-henka", "🧊", "状態変化のシミュレーター"),
       ("diffusion", "🌀", "拡散シミュレーター（なぜ混ざると元に戻らない？）"), ("sentaku-kawaku", "👕", "洗濯物 乾く時間メーター")]

QUIZ = [
    (f"問1　名前1回の線の長さが{Q_LEN}mm。{D_JIS}m書けるペンで、名前は何回書ける？",
     f"<b>{times(Q_LEN):,}回</b>。単位をそろえて、{D_JIS}m ÷ {Q_LEN / 1000:g}m ＝ {times(Q_LEN):,}。{Q_LEN}mm は {Q_LEN / 1000:g}m です。"),
    (f"問2　問1のペンで、1日に{Q_DAY}回ずつ名前を書くと、何日もつ？",
     f"<b>{times(Q_LEN) // Q_DAY:,}日</b>。{times(Q_LEN):,}回 ÷ {Q_DAY}回 ＝ {times(Q_LEN) // Q_DAY:,}日。1年を365日とすると、約{times(Q_LEN) / Q_DAY / 365:.1f}年です。"),
    ("問3　半径0.5mmの管と、半径0.1mmの管。水が高くのぼるのは、どっち？",
     f"<b>半径0.1mmの細い管</b>。0.5mmでは約{cap_h(0.5):.1f}mm、0.1mmでは約{cap_h(0.1):.1f}mmのぼります。半径が5分の1になると、高さは5倍になります。"),
    ("問4　キャップを外したままのペンが、インクが残っているのに書けなくなるのは、なぜ？",
     "<b>ペン先から溶剤が蒸発して、ペン先が乾くから</b>。インクそのものがなくなったわけではありません。使ったら、すぐにキャップをしましょう。"),
    ("問5　油性ペンのインクの「溶剤」は、主に何？",
     "<b>蒸発しやすい有機溶剤（アルコールのなかまなど）</b>。水性ペンの溶剤は、主に水です。"),
]

ARTICLE = f"""
<h2>このシミュレーターのしくみ</h2>
<ul>
<li><b>① 名前を書く</b>：入れた名前を、画面の紙に何度も書いていきます。上の絵はペンを切って中を見たところで、書くほど中綿（なかわた）のインクがへります。右の丸い絵は、ペン先と紙のあいだの拡大です。</li>
<li><b>② 持ち物に名前を書く</b>：えんぴつ・ノート・うわばき・体そう服・水とう・消しゴムの順に名前を書いて、何個目でインクが切れるかを早送りで見ます。</li>
<li><b>③ つなげると何m？</b>：書いた線を1本につなげた長さを、東京タワーやスカイツリーの高さと比べます。</li>
<li><b>④ 毛細管現象</b>：細い管ほど水が高くのぼるようすを、管の太さを変えて確かめます。</li>
<li><b>⑤ ほかの筆記具と比べる</b>：鉛筆・シャープしん・油性ボールペンと、書ける線の長さを比べます。</li>
</ul>

<h2>計算のしかた</h2>
<p><b>書ける回数 ＝ ペンが書ける線の長さ ÷ 名前1回ぶんの線の長さ</b></p>
<p>これは、算数の「わり算」と「単位をそろえる」練習です。ペンの長さは m、名前の線は mm ではかるので、どちらかにそろえてからわります（1m ＝ 1000mm）。</p>
<ul>
<li><b>ペンが書ける線の長さ</b>：日本の規格 JIS S 6037（マーキングペン）では、試験の機械で紙に書きつづけて、<b>{D_JIS}m以上</b>、ひどいかすれやにじみがなく書けることが決まりです。このページでは、この{D_JIS}mをはじめの数字にしています（{D_JIS}〜{D_MAX:,}mで変えられます）。</li>
<li><b>名前1回ぶんの線の長さ</b>：文字ごとに「文字の高さの何倍の線でできているか」を見積もり、文字の大きさ（mm）をかけて、たし合わせます（設定・めやす）。画数の多い漢字ほど、線は長くなります。</li>
<li><b>細字と極細</b>：線が細いほど、同じ長さを書くのに使うインクは少なくなります。このページでは、インクの量は線の太さに比例すると考えて、極細（線の太さ 約{W_XFINE}mm）は細字（約{W_FINE:g}mm）の{TIP_F_XFINE:g}倍のインクを使うとしました（めやす）。</li>
<li><b>紙・布・プラスチック</b>：布はインクがしみこむので、同じ長さを書いてもインクを多く使います。このページでは紙の{CLOTH_F}倍としました（設定・出典はありません）。プラスチックは紙と同じとしています。</li>
</ul>
<p>名前1回の線の長さごとの回数は、次のとおりです（ペンが{D_JIS}m書けるとき）。</p>
{names_table()}
<p>1日に書く回数でわると、何日もつかがわかります（回数 ÷ 1日に書く回数 ＝ 日数。1年は365日で計算）。</p>

<h2>名前ペンの中は、どうなっている？</h2>
<p>名前ペンのような「中綿式（なかわたしき）」のペンは、インクをふくませた綿（中綿）が軸の中に入っていて、ペン先がその中綿にふれています。インクは、<b>毛細管現象</b>で中綿からペン先へ伝わります（日本筆記具工業会）。ポンプもばねもないのに、ペン先を紙につけるだけで書けるのは、このためです。</p>
<p>ペン先を強くおしつけても、インクはたくさん出ません。うすくなってきたら、強くおさずに、ゆっくり書くのがよいとされています（日本筆記具工業会）。</p>

<h2>毛細管現象：細いすきまほど、高くのぼる</h2>
<p>細いガラス管を水に立てると、水が管の中をのぼります。のぼる高さは、次の式で表せます。</p>
<p><b>h ＝ 2γcosθ ÷（ρ × g × r）</b></p>
<p>h はのぼる高さ、γ（ガンマ）は液体の表面張力、θ（シータ）は液体と管のかべの角度、ρ（ロー）は液体の密度、g は重力加速度、r は管の半径です。このページでは、水ときれいなガラス管の例として、γ＝{GAMMA}N/m（20℃）、ρ＝{RHO:,}kg/m³、g＝{GRAV}m/s²、θ＝{THETA}°を使っています。</p>
{cap_table()}
<p>半径が半分になると、高さは2倍になります（反比例）。中綿やペン先は、とても細いせんいのあつまりで、せんいとせんいのあいだに細いすきまがたくさんあります。インクはそのすきまを伝わって進みます。</p>

<h2>油性と水性、染料と顔料</h2>
<ul>
<li><b>水性</b>：溶剤（ようざい）は主に水。にじみや紙のうらうつりが少なく、においも少なめです。</li>
<li><b>油性</b>：溶剤は主に、蒸発しやすい有機溶剤。乾くのが速く、プラスチックや金属にもインクがのりやすく、しっかりつきます。</li>
<li><b>染料（せんりょう）</b>：水や溶剤にとける色のもと。色があざやかですが、光や水に弱いものがあります。</li>
<li><b>顔料（がんりょう）</b>：水や溶剤にとけない色のつぶ。光や水に強いのがとくちょうです。</li>
</ul>
<p>（日本筆記具工業会「マーキングペンを知る 種類・分類」より）　中学1年の理科で習う「溶質（とけているもの）」と「溶媒（とかしている液体）」でいうと、染料が溶質、溶剤が溶媒にあたります。</p>

<h2>なぜ油性ペンは、においがする？</h2>
<p>油性ペンの溶剤は、蒸発しやすい液体です。書いたあと、溶剤がすぐに蒸発して空気中に出ていくので、線が速く乾きます。そのとき空気にまざった溶剤が、鼻にとどいて、においとして感じられます。長い時間使うときは、空気を入れかえましょう（日本筆記具工業会）。</p>

<h2>なぜ布に書くと、にじむ？</h2>
<p>布は、細い糸をたくさんあんで作られています。糸と糸のあいだ、糸の中のせんいのあいだには、細いすきまがあります。インクは毛細管現象でそのすきまを伝わるので、書いた線の外へ広がって、にじみます。ペンの中でインクを運ぶのと同じ力が、布の上ではにじみのもとになるのです。</p>
<p>名前書き用のペンには、インクのねばり（粘度）を高くして、にじみにくくしているものがあります（サクラクレパス「マイネーム」の商品説明）。</p>

<h2>キャップをしめ忘れると、どうなる？</h2>
<p>キャップを外したままにすると、ペン先から溶剤が蒸発して、ペン先が乾きます。インクは中綿に残っているのに、かすれたり、書けなくなったりします。</p>
<p>JIS S 6037 には「復元性」という試験があります。キャップを外して、油性は{CAP_OK_MIN}分（水性は{CAP_WATER_H}時間）、水平においたあと、書いた線にひどいかすれがないかを調べます。かすれがあったときは、キャップをしてさらに{CAP_REST_H}時間、水平においてから、もう一度調べます。</p>
<p>このシミュレーターでは、キャップを外した時間が{CAP_OK_MIN}分をこえると「かすれ注意」と表示します。何分で書けなくなるかは、ペンの種類・気温・湿度でちがい、たしかな数字を確認できなかったので、計算していません。</p>

<h2>長もちさせるコツ</h2>
<ul>
<li>使ったら、すぐにキャップをする。しまうときは、キャップがしっかりしまっているかを確かめる。</li>
<li>ほとんどのマーキングペンは、横向きにしてしまうのがおすすめ。</li>
<li>長いあいだおいておくと、溶剤が蒸発して書けなくなることがある。買ってから1〜2年をめやすに使い切る。</li>
<li>うすくなってきても、強くおしつけない。ゆっくり書く。</li>
</ul>
<p>（日本筆記具工業会「マーキングペンを知る 取り扱いの注意」「よくある質問」より）</p>

<h2>ほかの筆記具と比べると</h2>
{tool_table()}
<p>鉛筆の約{PENCIL_KM}kmは、名前ペンの基準{D_JIS}mの約{PENCIL_KM * 1000 / D_JIS:.0f}倍です。ただし、鉛筆の数字は「しんを全部使ったら」という計算で、じっさいには、けずったり、短くなって持てなくなったりするので、ここまでは書けません。JIS の数字は「少なくともこれだけ書けること」という決まりなので、じっさいのペンはもっと長く書けることがあります。数字の意味がちがうことに、気をつけて比べましょう。</p>

<h2>学校の勉強とのつながり</h2>
<ul>
<li><b>算数（長さ・わり算）</b>：m と mm の単位をそろえて、わり算で回数を出します。</li>
<li><b>算数（単位量あたりの大きさ）</b>：「名前1回あたりの線の長さ」「1日あたりの回数」のように、1つぶんの大きさをもとに考えます。</li>
<li><b>理科（水のすがた）</b>：キャップを外すとペン先が乾くのは、液体が蒸発して気体になるからです。</li>
<li><b>中学1年の理科（物質）</b>：インクは、色のもと（溶質）が溶剤（溶媒）にとけたものです。</li>
</ul>

<h2>たしかめクイズ</h2>
<div class="np-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>ペンが書ける長さは、JIS の基準（{D_JIS}m以上）をそのまま「{D_JIS}mでインク切れ」としています。じっさいのペンは、これより長く書けることがあります。名前ペンの商品ごとの筆記距離は、メーカーが公表している数字を確認できなかったので、使っていません。</li>
<li>名前1回ぶんの線の長さは、画面の書体からはかった見積もりです。手書きの文字は、人によって形も大きさもちがいます。</li>
<li>極細のインクの使い方（細字の{TIP_F_XFINE:g}倍）は、「インクの量は線の太さに比例する」と考えためやすです。線の太さは、細字・極細がセットになった油性マーカーの例（約{W_FINE:g}mm・約{W_XFINE}mm）を使いました。</li>
<li>布のインクの使い方（紙の{CLOTH_F}倍）は、このページで決めた設定です。布の種類によって、大きく変わります。</li>
<li>中綿のインクは、ペン先に近いほうから色がうすくなるようにかいていますが、これは「へっていく」ことを見やすくするための表現です。</li>
<li>キャップを外したときの乾き方は、計算していません（「かすれ注意」の表示と、絵だけです）。</li>
<li>③のトラック1周{TRACK}m、プール{POOL}mは、このページの設定です。</li>
</ul>

<h2>まとめ</h2>
<p>名前ペン1本で書ける回数は、「ペンが書ける線の長さ ÷ 名前1回ぶんの線の長さ」で計算できます。ペンの中では、中綿にふくまれたインクが、毛細管現象でペン先まで運ばれています。インクが残っていても、キャップをしめ忘れると、溶剤が蒸発して書けなくなります。使ったらキャップをして、横向きにしまっておきましょう。</p>
"""

REFS = [
    "JIS S 6037:2006「マーキングペン」 https://kikakurui.com/s/S6037-2006-01.html （表1 筆記性能：油性・水性とも「筆記距離が300m以上あり，著しいかすれ，にじみがあってはならない」。6.10 復元性：キャップを外し、水性は5時間・油性は30分、水平に放置。かすれがあればキャップをして更に24時間水平に放置。※現在の版は JIS S 6037:2021 で、このページでは内容を確認できた2006年版の数字を使いました）",
    "JIS S 6039:2006「油性ボールペン及びレフィル」 https://kikakurui.com/s/S6039-2006-01.html （表5 筆記性能：筆記距離が300m以上）",
    "日本筆記具工業会「マーキングペンを知る しくみ」 https://www.jwima.org/knowledge/types/marking-pen/structure/ （中綿式：インクをふくませた中綿からペン先へ、毛細管現象でインクが伝わる）",
    "日本筆記具工業会「マーキングペンを知る 種類・分類」 https://www.jwima.org/knowledge/types/marking-pen/types-ink/ （水性と油性の溶剤、染料と顔料のちがい）",
    "日本筆記具工業会「マーキングペンを知る 取り扱いの注意」 https://www.jwima.org/knowledge/types/marking-pen/care/ （キャップをしっかりしめる、横向きの保管、買ってから1〜2年をめやすに使い切る、長い時間使うときは換気）",
    "日本筆記具工業会「マーキングペンを知る よくある質問」 https://www.jwima.org/knowledge/types/marking-pen/faq/ （毛細管現象でインクを送るので、書くときにほとんど力はいらない。うすくなっても強くおさず、ゆっくり書く）",
    "シヤチハタ「油性マーカーツイン 細字タイプ 黒 K-041T」商品カタログ https://item.shachihata.co.jp/catalog/h010004/00069104/ （線の太さ 約0.4mm・約1mm、アルコール系溶剤のインキ。細字と極細の線の太さの例として使用）",
    "サクラクレパス「マイネーム細字」商品ページ https://www.craypas.co.jp/products/signpen-marker/009/0015/155255.html （インキの粘度を高くして、にじみにくくしているという説明）",
    "トンボ鉛筆「鉛筆の筆記距離はどのくらい？」 https://www.tombow.com/mamechishiki/p25/ （鉛筆1本（HB）で約50km。0.5mm・HBのシャープしん（長さ60mm）を全部使うと約240m）",
    "三菱鉛筆 よくあるご質問「鉛筆の筆記距離」 https://www.mpuni.co.jp/customer/pencil/qa_08.html （機械で実験し、けずらないでしんを全部使うと約50km）",
    "日本筆記具工業会「シャープペンシルを知る よくある質問」 https://www.jwima.org/knowledge/types/mechanical-pencil/faq/ （残るしんを引いた約45mmで、シャープしん1本 約225m）",
    "英語版ウィキペディア “Capillary action” https://en.wikipedia.org/wiki/Capillary_action （ジュリンの式 h=2γcosθ/(ρgr)。水ときれいなガラス管の例：γ=0.0728N/m（20℃）、ρ=1000kg/m³、g=9.81m/s²、θ=0）",
    "東京タワー（高さ333m） https://www.tokyotower.co.jp/ ／ 東京スカイツリー（高さ634m） https://www.tokyo-skytree.jp/",
    f"名前1回ぶんの線の長さの見積もり方、極細のインクの使い方（細字の{TIP_F_XFINE:g}倍）、布のインクの使い方（紙の{CLOTH_F}倍）、ペンが書ける長さの上限（{D_MAX:,}m）、トラック1周{TRACK}m・プール{POOL}m、はじめの名前・文字の大きさ・1日の回数は、このページで決めためやす・設定です。",
]

STAGE = r"""
<style>
.panel h2.np-h{margin:26px 0 10px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.panel h2.np-h:first-child{margin-top:0}
.np-cv{display:block;width:100%;border-radius:14px;border:1px solid #cbd5e1;background:#f1f5f9;touch-action:pan-y}
#npMain{aspect-ratio:16/11}
#npItems{aspect-ratio:16/9}
#npDist{aspect-ratio:16/9}
#npCap{aspect-ratio:16/9}
#npBar{aspect-ratio:16/7}
.np-hint{font-size:13px;color:var(--ink-2);margin:8px 0}
.np-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 4px}
.np-ctrl .btn{width:auto;padding:11px 18px;min-height:44px}
.np-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.np-chips button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;color:var(--ink);min-height:40px}
.np-chips button.on{background:#e0e7ff;border-color:#4f46e5;color:#3730a3}
.np-lab{font-size:12.5px;font-weight:800;color:var(--ink-2);margin-right:2px;align-self:center}
.np-name{margin-top:12px}
.np-name label{display:block;font-weight:800;font-size:14px;margin-bottom:4px}
.np-name input{width:100%;box-sizing:border-box;font:inherit;font-size:18px;font-weight:700;padding:11px 12px;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);min-height:48px}
.np-name small{display:block;font-size:12px;color:var(--ink-2);margin-top:4px}
.np-slider{margin-top:10px}
.np-slider label{display:flex;justify-content:space-between;align-items:baseline;gap:8px;font-weight:800;font-size:14px;margin-bottom:4px}
.np-slider label b{font-size:19px;color:#4338ca;font-variant-numeric:tabular-nums;text-align:right}
.np-slider input[type=range]{width:100%;height:34px;accent-color:#4f46e5}
.np-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.np-sum div{background:#eef2ff;border-radius:12px;padding:10px 8px;text-align:center;min-width:0}
.np-sum span{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}
.np-sum b{display:block;font-size:17px;color:#3730a3;font-variant-numeric:tabular-nums;line-height:1.35;margin:2px 0;overflow-wrap:anywhere}
.np-sum small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45;overflow-wrap:anywhere}
.np-note{font-size:13.5px;color:var(--ink);background:#eef2ff;border-radius:10px;padding:9px 12px;margin:10px 0 0;font-weight:700;overflow-wrap:anywhere}
.np-note.warn{background:#fef3c7}
.np-calc{font-size:13.5px;line-height:1.8;background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin-top:10px;overflow-wrap:anywhere}
.np-calc b{color:#3730a3}
.np-chars{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.np-chars span{display:inline-flex;flex-direction:column;align-items:center;min-width:46px;background:#fff;border:1px solid var(--line);border-radius:10px;padding:5px 6px;font-size:11px;color:var(--ink-2);line-height:1.35}
.np-chars span b{font-size:18px;color:var(--ink)}
.np-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
.np-cards div{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.65;min-width:0}
.np-cards b{display:block;color:#3730a3;font-size:14px}
.np-end{background:linear-gradient(135deg,#eef2ff,#ecfeff);border:1px solid #c7d2fe;border-radius:14px;padding:14px 16px;margin-top:14px;font-size:14px;line-height:1.8}
.np-end b{color:#4338ca}
.article .seo-refs li{overflow-wrap:anywhere}
.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:520px}
.np-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}
.np-quiz summary{cursor:pointer;font-weight:700}
.np-quiz p{margin:8px 0 2px}
@media (max-width:760px){.np-sum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){#npMain{aspect-ratio:4/6.4}#npItems{aspect-ratio:4/4.4}#npDist{aspect-ratio:1/1}#npCap{aspect-ratio:1/1}#npBar{aspect-ratio:4/3.4}.np-cards{grid-template-columns:1fr}.np-sum b{font-size:15.5px}.np-ctrl .btn{padding:11px 13px}.np-slider label b{font-size:16px}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <h2 class="np-h">① 名前を書いて、インクがへるようすを見る</h2>
    <canvas class="np-cv" id="npMain" aria-label="名前ペンを切って中を見た絵（キャップ・ペン先・中綿・軸）と、ペン先から紙へインクが伝わる拡大図、名前を何度も書いていく紙"></canvas>
    <div class="np-ctrl">
      <button class="btn btn-primary" id="npPlay" type="button">▶ 名前を書く</button>
      <button class="btn btn-ghost" id="npFast" type="button">⏩ 早送りでインク切れまで</button>
      <button class="btn btn-ghost" id="npReset" type="button">↩ 新しいペンにする</button>
    </div>
    <div class="np-name">
      <label for="npName">✏️ 書く名前</label>
      <input type="text" id="npName" maxlength="20" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="npNameNote">
      <small id="npNameNote">入れた名前は、この画面の中の計算と絵にだけ使います。どこにも送信・保存しません。</small>
    </div>
    <div class="np-chips" id="npTip"><span class="np-lab">ペン先</span><button type="button" data-v="fine">細字</button><button type="button" data-v="xfine">極細</button></div>
    <div class="np-chips" id="npSurf"><span class="np-lab">書くもの</span><button type="button" data-v="paper">紙</button><button type="button" data-v="cloth">布</button><button type="button" data-v="plastic">プラスチック</button></div>
    <div class="np-slider">
      <label for="npSize"><span>🔠 文字の大きさ（高さ）</span><b id="npSizeV"></b></label>
      <input type="range" id="npSize" min="3" max="30" step="1" aria-label="文字の大きさ（ミリメートル）">
    </div>
    <div class="np-slider">
      <label for="npDay"><span>📅 1日に名前を書く回数</span><b id="npDayV"></b></label>
      <input type="range" id="npDay" min="1" max="30" step="1" aria-label="1日に名前を書く回数">
    </div>
    <div class="np-slider">
      <label for="npCapOff"><span>⏱ キャップをしめ忘れた時間</span><b id="npCapV"></b></label>
      <input type="range" id="npCapOff" min="0" max="120" step="5" aria-label="キャップをしめ忘れた時間（分）">
    </div>
    <div class="np-slider">
      <label for="npD"><span>🖊 ペンが書ける線の長さ（細字・紙）</span><b id="npDV"></b></label>
      <input type="range" id="npD" step="10" aria-label="ペンが書ける線の長さ（メートル）">
    </div>
    <div class="np-sum">
      <div><span>名前1回の線の長さ</span><b id="sLen"></b><small id="sLenS"></small></div>
      <div><span>新しいペンで書ける回数</span><b id="sN"></b><small id="sNS"></small></div>
      <div><span>何日もつ？</span><b id="sDay"></b><small id="sDayS"></small></div>
      <div><span>インクののこり</span><b id="sInk"></b><small id="sInkS"></small></div>
    </div>
    <div class="np-calc" id="npCalc"></div>
    <p class="np-hint">文字ごとの線の長さの見積もり（設定・めやす）。上の数字は「文字の高さの何倍か」、下はその大きさで書いたときの長さです。</p>
    <div class="np-chars" id="npChars"></div>
    <p class="np-note" id="npCapNote"></p>

    <h2 class="np-h">② 持ち物に名前を書くと、何個目でインクが切れる？</h2>
    <canvas class="np-cv" id="npItems" aria-label="えんぴつ・ノート・うわばき・体そう服・水とう・消しゴムに名前を書いていき、何個目でインクが切れるかを見る絵"></canvas>
    <div class="np-ctrl">
      <button class="btn btn-primary" id="npItPlay" type="button">▶ 持ち物に書いていく</button>
      <button class="btn btn-ghost" id="npItRe" type="button">↩ はじめから</button>
    </div>
    <p class="np-note" id="npItNote"></p>

    <h2 class="np-h">③ 書いた線を1本につなげると、何m？</h2>
    <canvas class="np-cv" id="npDist" aria-label="名前を書いた線を1本につなげた長さを、東京タワーと東京スカイツリーの高さと比べる絵"></canvas>
    <div class="np-sum" id="npDistSum">
      <div><span>25mプール</span><b id="dPool"></b><small>かた道で数えて</small></div>
      <div><span>トラック（1周200m）</span><b id="dTrack"></b><small>何周ぶん</small></div>
      <div><span>東京タワー（333m）</span><b id="dTower"></b><small>何本ぶん</small></div>
      <div><span>スカイツリー（634m）</span><b id="dTree"></b><small>何本ぶん</small></div>
    </div>

    <h2 class="np-h">④ 毛細管現象：細い管ほど、水は高くのぼる</h2>
    <canvas class="np-cv" id="npCap" aria-label="太さのちがうガラス管を水に立てたとき、細い管ほど水が高くのぼるようす"></canvas>
    <div class="np-slider">
      <label for="npR"><span>🧪 右はしの管の半径</span><b id="npRV"></b></label>
      <input type="range" id="npR" min="10" max="200" step="5" value="30" aria-label="管の半径">
    </div>
    <div class="np-cards">
      <div><b>💧 水がかべを引っぱり上げる</b>水は、ガラスのかべにくっつこうとします。そのとき、水面のはしがかべにそって持ち上がり、水全体を引っぱり上げます。</div>
      <div><b>📏 細いほど高い</b>管が細いと、持ち上げる水が軽くなるので、高くのぼります。半径が半分になると、高さは2倍です。</div>
      <div><b>🖊 ペンの中でも同じ</b>中綿やペン先は、細いせんいのあつまり。せんいのあいだの細いすきまを、インクが伝わっていきます。</div>
    </div>

    <h2 class="np-h">⑤ ほかの筆記具と、書ける線の長さを比べる</h2>
    <canvas class="np-cv" id="npBar" aria-label="鉛筆・シャープしん・油性ボールペン・名前ペンの、書ける線の長さを比べる棒の絵"></canvas>
    <div class="np-chips" id="npBarMode"><span class="np-lab">目もり</span><button type="button" data-v="all">全体（50kmまで）</button><button type="button" data-v="zoom">1,000mまでを大きく</button></div>
    <p class="np-hint">鉛筆は「しんを全部使ったら」という計算の数字、ボールペンと名前ペンは JIS の基準（これ以上書けること）です。数字の意味がちがうので、めやすとして見てください。</p>

    <div class="np-end" id="npEnd"></div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
(() => {
  const C = __C__;
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  const INK = '#111827';
  const num = n => Math.round(n).toLocaleString('ja-JP');
  const f1 = n => (Math.round(n * 10) / 10).toLocaleString('ja-JP', { maximumFractionDigits: 1 });
  const TIP = { fine: { n: '細字', f: 1, w: C.W_FINE }, xfine: { n: '極細', f: C.TIP_F_XFINE, w: C.W_XFINE } };
  const SURF = { paper: { n: '紙', f: C.SURF_F.paper }, cloth: { n: '布', f: C.SURF_F.cloth }, plastic: { n: 'プラスチック', f: C.SURF_F.plastic } };

  // ---------- 状態（名前は変数に持つだけ。送信・保存はしない） ----------
  const st = { name: C.NAME0, size: C.SIZE0, tip: 'fine', surface: 'paper', perDay: C.PERDAY0, capOff: 0, dist: C.D_JIS,
    inkUsed: 0, written: 0, lineLen: 0, mode: 'idle', p: 0, rate: 0, acc: 0, page: 0, pageCount: 0, capA: 0, flow: 0 };
  const itm = { n: 0, play: false, rate: 0, done: false };
  const cap = { r: 0.3, h: [0, 0, 0, 0, 0] };
  const bar = { mode: 'all', a: 0, z: 0 };
  let TT = 0;

  // ---------- 文字ごとの線の長さ（面積 ÷ 線の太さ。太さは「一」の字からはかる） ----------
  const MS = 96, MW = 160, mc = document.createElement('canvas'); mc.width = mc.height = MW;
  const mx = mc.getContext('2d', { willReadFrequently: true });
  function inkOf(ch) {
    mx.clearRect(0, 0, MW, MW); mx.fillStyle = '#000'; mx.font = `400 ${MS}px ${FONT}`; mx.textAlign = 'center'; mx.textBaseline = 'middle'; mx.fillText(ch, MW / 2, MW / 2);
    const d = mx.getImageData(0, 0, MW, MW).data; let a = 0, x0 = MW, x1 = -1;
    for (let i = 3, k = 0; i < d.length; i += 4, k++) { if (d[i]) { a += d[i] / 255; if (d[i] > 127) { const x = k % MW; if (x < x0) x0 = x; if (x > x1) x1 = x; } } }
    return { a, w: x1 >= x0 ? x1 - x0 + 1 : 0 };
  }
  let THICK = 0;
  function thick() { if (!THICK) { const o = inkOf('一'); THICK = (o.a > 0 && o.w > 8) ? o.a / o.w : MS * 0.08; } return THICK; }
  const lenCache = new Map();
  // 1文字の線の長さ（文字の高さを1としたときの倍数。小数第2位まで）
  function charLen(ch) { if (/\s/.test(ch)) return 0; if (!lenCache.has(ch)) lenCache.set(ch, Math.round(inkOf(ch).a / thick() / MS * 100) / 100); return lenCache.get(ch); }

  function calc() {
    const chars = Array.from(st.name).filter(ch => !/\s/.test(ch)).map(ch => ({ ch, em: charLen(ch), mm: Math.round(charLen(ch) * st.size * 10) / 10 }));
    const emSum = Math.round(chars.reduce((a, c) => a + c.em, 0) * 100) / 100;
    const lenMm = emSum * st.size, lenM = lenMm / 1000, tipF = TIP[st.tip].f, surfF = SURF[st.surface].f;
    const inkPer = lenM * tipF * surfF;
    const names = inkPer > 0 ? Math.floor(st.dist / inkPer + 1e-9) : 0;
    const left = Math.max(0, st.dist - st.inkUsed);
    const namesLeft = inkPer > 0 ? Math.floor(left / inkPer + 1e-9) : 0;
    const days = st.perDay > 0 ? names / st.perDay : 0;
    return { chars, emSum, lenMm, lenM, tipF, surfF, inkPer, names, namesLeft, days, years: days / 365, lineTotal: names * lenM,
      inkLeft: st.dist > 0 ? left / st.dist : 0, empty: inkPer > 0 && namesLeft <= 0, capWarn: st.capOff > C.CAP_OK_MIN };
  }
  function commit(n) { const K = calc(); n = Math.min(Math.floor(n), K.namesLeft); if (n <= 0) return 0; st.inkUsed += n * K.inkPer; st.written += n; st.lineLen += n * K.lenM; return n; }
  function itemsCalc() {
    const K = calc(), per = C.ITEMS.map(it => K.lenM * K.tipF * SURF[it[1]].f), setInk = per.reduce((a, b) => a + b, 0);
    if (!(setInk > 0)) return { total: 0, sets: 0, k: 0, per, setInk: 0 };
    const sets = Math.floor(st.dist / setInk + 1e-9); let rem = st.dist - sets * setInk, k = 0;
    while (k < per.length && rem + 1e-9 >= per[k]) { rem -= per[k]; k++; }
    return { total: sets * per.length + k, sets, k, per, setInk };
  }
  const capH = r => 2 * C.GAMMA * Math.cos(C.THETA * Math.PI / 180) / (C.RHO * C.GRAV * (r / 1000)) * 1000;   // 半径 r mm → のぼる高さ mm

  // ---------- キャンバスの共通 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); else c.rect(x, y, w, h); }
  function txt(c, s, x, y, size, col, align, weight) { c.font = `${weight || 700} ${size}px ${FONT}`; c.fillStyle = col || '#0f172a'; c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.82)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  function fitText(c, s, maxW, size, weight) { c.font = `${weight || 700} ${size}px ${FONT}`; const w = c.measureText(s).width; return w > maxW ? size * maxW / w : size; }
  const vis = {};
  const CVS = ['npMain', 'npItems', 'npDist', 'npCap', 'npBar'];
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; }), { rootMargin: '120px' }); CVS.forEach(id => io.observe($(id))); }
  const seen = id => vis[id] !== false;

  // ---------- ① ペンの断面 ----------
  function drawPen(c, P, K, mob) {
    const fs = mob ? 10 : 11.5, m = RM ? 0 : TT;
    const x0 = P.x + P.w * .09, x1 = P.x + P.w * .97, T = Math.min((P.h - 24) * .3, (x1 - x0) * .155), h2 = T / 2, cy = P.y + 24 + (P.h - 24) * .56;
    const nl = T * 1.0, xb = x0 + nl + T * .8;
    rr(c, P.x, P.y, P.w, P.h, 12); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.stroke();
    txt(c, 'ペンを切って、中を見たところ', P.x + 10, P.y + 13, fs, '#475569');
    // 軸（切り口）
    rr(c, xb, cy - h2, x1 - xb, T, 5); c.fillStyle = '#e2e8f0'; c.fill(); c.strokeStyle = '#334155'; c.lineWidth = 1.5; c.stroke();
    // 中綿
    const wx = xb + 4, wy = cy - h2 + 4, ww = x1 - xb - 8 - T * .25, wh = T - 8;
    c.save(); rr(c, wx, wy, ww, wh, 3); c.clip();
    c.fillStyle = '#f1f5f9'; c.fillRect(wx, wy, ww, wh);
    // インク（書くほど、ペン先から遠いほうからうすくなる）
    const edge = wx + ww * K.inkLeft, g = c.createLinearGradient(edge - 14, 0, edge + 14, 0);
    g.addColorStop(0, 'rgba(17,24,39,.94)'); g.addColorStop(1, 'rgba(17,24,39,0)');
    c.fillStyle = g; c.fillRect(wx, wy, ww, wh);
    if (K.inkLeft > .002) { c.fillStyle = 'rgba(17,24,39,.94)'; c.fillRect(wx, wy, Math.max(0, edge - 14 - wx), wh); }
    c.strokeStyle = 'rgba(148,163,184,.55)'; c.lineWidth = .8; c.beginPath();
    for (let i = 1; i < 6; i++) { const y = wy + wh * i / 6; c.moveTo(wx, y); for (let x = wx; x <= wx + ww; x += 8) c.lineTo(x, y + Math.sin(x * .21 + i) * 1.1); } c.stroke();
    c.restore();
    c.fillStyle = '#64748b'; c.fillRect(x1 - T * .22, cy - h2 + 2, T * .16, T - 4);   // しりせん
    // 首・ペン先
    c.beginPath(); c.moveTo(xb + 1, cy - h2); c.lineTo(x0 + nl * .7, cy - h2 * .42); c.lineTo(x0 + nl * .7, cy + h2 * .42); c.lineTo(xb + 1, cy + h2); c.closePath(); c.fillStyle = '#cbd5e1'; c.fill(); c.strokeStyle = '#334155'; c.lineWidth = 1.5; c.stroke();
    const tipCol = K.inkLeft > .002 ? (K.capWarn ? '#6b7280' : INK) : '#9ca3af';
    c.beginPath(); c.moveTo(x0, cy - 1.6); c.lineTo(x0 + nl, cy - h2 * .26); c.lineTo(xb + 14, cy - h2 * .26); c.lineTo(xb + 14, cy + h2 * .26); c.lineTo(x0 + nl, cy + h2 * .26); c.lineTo(x0, cy + 1.6); c.closePath(); c.fillStyle = tipCol; c.fill();
    // インクが流れるつぶ
    if (st.flow > .02 && K.inkLeft > 0) { c.fillStyle = `rgba(165,180,252,${.9 * st.flow})`; for (let i = 0; i < 7; i++) { const u = ((m * .7 + i / 7) % 1), x = lerp(Math.min(edge, xb + ww * .5), x0 + 3, u); c.beginPath(); c.arc(x, cy + Math.sin(u * 9 + i) * h2 * .12, 1.8, 0, TAU); c.fill(); } }
    // キャップ
    const cl = nl + T * 1.25, a = st.capA, cxp = x0 - 5 - a * cl * .12, cyp = cy - h2 - 1.5 - a * (T * 1.08);
    c.save(); c.globalAlpha = lerp(.5, .92, a); rr(c, cxp, cyp, cl, T + 3, 6); c.fillStyle = '#1e293b'; c.fill(); c.globalAlpha = 1; c.strokeStyle = '#0f172a'; c.lineWidth = 1.2; c.stroke(); c.restore();
    // 溶剤が蒸発するようす
    if (st.capOff > 0 && a > .5) { c.strokeStyle = 'rgba(99,102,241,.55)'; c.lineWidth = 1.4; c.lineCap = 'round'; const n = st.capOff > C.CAP_OK_MIN ? 4 : 2;
      for (let i = 0; i < n; i++) { const u = (m * .35 + i / n) % 1, bx = x0 + 3 + i * 5, by = cy + h2 * .5 + u * P.h * .2; c.globalAlpha = (1 - u) * .9; c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(bx + 5, by + 4, bx, by + 8); c.quadraticCurveTo(bx - 5, by + 12, bx, by + 16); c.stroke(); } c.globalAlpha = 1;
      txt(c, '溶剤がにげていく', x0 + 26, Math.min(P.y + P.h - 9, cy + h2 + P.h * .16), fs, '#4338ca'); }
    // ラベル
    const lab = (s, lx, ly, tx, ty, al) => { c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.moveTo(lx, ly); c.lineTo(tx, ty); c.stroke(); txt(c, s, tx + (al === 'r' ? -3 : al === 'c' ? 0 : 3), ty + (ty > ly ? 7 : -7), fs, '#0f172a', al === 'c' ? 'center' : al === 'r' ? 'right' : 'left'); };
    const yb = Math.min(P.y + P.h - 16, cy + h2 + 12);
    txt(c, 'キャップ', cxp + cl * .5, cyp + (T + 3) / 2 + .5, Math.min(fs, cl / 5), '#fff', 'center');
    if (!(st.capOff > 0 && a > .5)) lab('ペン先', x0 + nl * .4, cy + 3, x0 + nl * .4, yb, 'c');
    lab(mob ? '中綿（インクのわた）' : '中綿（インクをふくんだわた）', wx + ww * .5, cy + h2 - 4, wx + ww * .5, yb, 'c');
    lab('軸', x1 - T * .45, cy + h2, x1 - T * .45, yb, 'c');
    pill(c, P.x + P.w, P.y + P.h, `インク のこり ${K.empty ? 0 : Math.max(K.inkLeft > 0 ? 1 : 0, Math.round(K.inkLeft * 100))}%`, P.x + P.w - 8, P.y + 14, 'r', '#fff', fs, K.empty ? '#b91c1c' : '#4338ca');
  }

  // ---------- ① ペン先と書くもののあいだ（拡大） ----------
  const ZR = rng(77); const FIB = []; for (let i = 0; i < 60; i++) FIB.push([ZR(), ZR(), ZR() * TAU, .05 + ZR() * .1]);
  function drawZoom(c, Z, K, mob) {
    const fs = mob ? 10 : 11.5, m = RM ? .6 : TT, wr = st.mode !== 'idle' && !K.empty;
    rr(c, Z.x, Z.y, Z.w, Z.h, 12); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.stroke();
    txt(c, '🔍 ペン先と' + SURF[st.surface].n + 'のあいだ', Z.x + 10, Z.y + 13, fs, '#475569');
    const A = { x: Z.x + 8, y: Z.y + 24, w: Z.w - 16, h: Z.h - 32 }, cx = A.x + A.w * (mob ? .3 : .5), ys = A.y + A.h * .52;
    c.save(); rr(c, A.x, A.y, A.w, A.h, 8); c.clip();
    // 書くもの
    const b = wr ? (m * .45) % 1 : .65;
    if (st.surface === 'paper') {
      c.fillStyle = '#fffdf5'; c.fillRect(A.x, ys, A.w, A.h); c.strokeStyle = '#d6cfc0'; c.lineWidth = 1.2;
      FIB.forEach(f => { const x = A.x + f[0] * A.w, y = ys + 3 + f[1] * (A.y + A.h - ys - 3), l = f[3] * A.w; c.beginPath(); c.moveTo(x - Math.cos(f[2]) * l, y - Math.sin(f[2]) * l * .35); c.lineTo(x + Math.cos(f[2]) * l, y + Math.sin(f[2]) * l * .35); c.stroke(); });
      c.fillStyle = 'rgba(17,24,39,.86)'; c.beginPath(); c.ellipse(cx, ys, Math.max(1, A.w * .13 * (.5 + b * .6)), Math.max(1, (A.y + A.h - ys) * .5 * (.35 + b * .5)), 0, 0, Math.PI); c.fill();
      c.strokeStyle = 'rgba(17,24,39,.6)'; c.lineWidth = 1.6; for (let i = 0; i < 5; i++) { const an = Math.PI * (.12 + i * .19), l = A.w * .16 * b; c.beginPath(); c.moveTo(cx + Math.cos(an) * A.w * .06, ys + Math.sin(an) * 6); c.lineTo(cx + Math.cos(an) * (A.w * .06 + l), ys + Math.sin(an) * (6 + l * .5)); c.stroke(); }
    } else if (st.surface === 'cloth') {
      c.fillStyle = '#f8fafc'; c.fillRect(A.x, ys, A.w, A.h); const gp = Math.max(7, A.w / 18);
      c.strokeStyle = '#cbd5e1'; c.lineWidth = gp * .55; c.lineCap = 'butt';
      for (let y = ys + gp * .5; y < A.y + A.h; y += gp) { c.beginPath(); c.moveTo(A.x, y); c.lineTo(A.x + A.w, y); c.stroke(); }
      c.strokeStyle = 'rgba(203,213,225,.7)'; c.setLineDash([gp * .55, gp * .45]); for (let x = A.x + gp * .5; x < A.x + A.w; x += gp) { c.beginPath(); c.moveTo(x, ys); c.lineTo(x, A.y + A.h); c.stroke(); } c.setLineDash([]);
      c.strokeStyle = 'rgba(17,24,39,.8)'; c.lineWidth = gp * .55;   // 糸にそって、横に広がる
      for (let k = 0; k < 4; k++) { const y = ys + gp * (.5 + k), l = A.w * .44 * b * (1 - k * .2); c.beginPath(); c.moveTo(cx - l, y); c.lineTo(cx + l, y); c.stroke(); }
      c.fillStyle = 'rgba(17,24,39,.8)'; c.beginPath(); c.ellipse(cx, ys, Math.max(1, A.w * .12), gp * 2.2, 0, 0, Math.PI); c.fill();
    } else {
      const g = c.createLinearGradient(0, ys, 0, A.y + A.h); g.addColorStop(0, '#bae6fd'); g.addColorStop(1, '#e0f2fe'); c.fillStyle = g; c.fillRect(A.x, ys, A.w, A.h);
      c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 2; c.beginPath(); c.moveTo(A.x + 6, ys + 6); c.lineTo(A.x + A.w * .5, ys + 6); c.stroke();
      c.fillStyle = INK; const l = A.w * .2 * (.5 + b * .6); rr(c, cx - l, ys - 3.5, l * 2, 4.5, 2); c.fill();
    }
    // ペン先（細いせんいの束）
    const tw = A.w * (mob ? .2 : .26), bw = tw * .5, ty = A.y - 4;
    c.beginPath(); c.moveTo(cx - tw / 2, ty); c.lineTo(cx + tw / 2, ty); c.lineTo(cx + bw / 2, ys - 1); c.lineTo(cx - bw / 2, ys - 1); c.closePath(); c.fillStyle = K.capWarn ? '#d1d5db' : '#e5e7eb'; c.fill(); c.strokeStyle = '#334155'; c.lineWidth = 1.3; c.stroke();
    const NF = 6; for (let i = 0; i < NF; i++) { const u = (i + .5) / NF, xa = cx - tw / 2 + tw * u, xb2 = cx - bw / 2 + bw * u;
      c.strokeStyle = K.inkLeft > 0 && !K.empty ? 'rgba(17,24,39,.75)' : 'rgba(156,163,175,.8)'; c.lineWidth = Math.max(1.5, bw / NF * .5); c.beginPath(); c.moveTo(xa, ty); c.lineTo(xb2, ys - 2); c.stroke();
      if (!K.empty) { c.fillStyle = `rgba(165,180,252,${wr ? .95 : .45})`; for (let k = 0; k < 3; k++) { const v = wr ? ((m * .8 + k / 3 + i * .17) % 1) : (k + .5) / 3; c.beginPath(); c.arc(lerp(xa, xb2, v), lerp(ty, ys - 2, v), 1.7, 0, TAU); c.fill(); } } }
    c.restore();
    const msg = K.empty ? 'インクがもうありません' : K.capWarn ? 'ペン先が乾いて、かすれやすい' : st.surface === 'paper' ? '紙のせんいのすきまに、しみこむ' : st.surface === 'cloth' ? '糸にそって広がる＝にじむ' : 'しみこまず、表面にのる';
    if (mob) { const tx0 = A.x + A.w * .56, w = A.w * .42; txt(c, 'せんいのすきまを', tx0, A.y + A.h * .16, fs, '#4338ca'); txt(c, 'インクが下りる', tx0, A.y + A.h * .16 + fs + 3, fs, '#4338ca'); txt(c, '（毛細管現象）', tx0, A.y + A.h * .16 + (fs + 3) * 2, fs, '#4338ca');
      const s2 = fitText(c, msg, w, fs); txt(c, msg, tx0, ys + (A.y + A.h - ys) * .5, s2, K.capWarn || K.empty ? '#b45309' : '#0f172a'); }
    else { pill(c, Z.x + Z.w, Z.y + Z.h, '毛細管現象でインクが下りる', Z.x + Z.w - 8, A.y + 12, 'r', '#fff', 10.5, 'rgba(67,56,202,.9)'); pill(c, Z.x + Z.w, Z.y + Z.h, msg, cx, A.y + A.h - 13, 'c', '#fff', 10.5, K.capWarn || K.empty ? 'rgba(180,83,9,.92)' : 'rgba(15,23,42,.82)'); }
  }

  // ---------- ① 名前を書く紙 ----------
  const layer = document.createElement('canvas'), lx = layer.getContext('2d'); let layerKey = '', G = null, layerD = 1;
  function paperGeom(R) {
    const name = st.name.trim() || '　';
    let fs = clamp(9 + st.size * 1.15, 12, 44); mx.font = `700 ${fs}px ${FONT}`; let nw = mx.measureText(name).width;
    const k = Math.min(1, (R.w - 26) / nw, (R.h - 34) / 1.5 / fs); fs *= k; nw *= k;
    const cw = nw + 18, ch = fs * 1.5, cols = Math.max(1, Math.floor((R.w - 8) / cw)), rows = Math.max(1, Math.floor((R.h - 30) / ch));
    return { name, fs, nw, cw, ch, cols, rows, slots: cols * rows, ox: (R.w - cols * cw) / 2, oy: 24 + (R.h - 30 - rows * ch) / 2 };
  }
  const slotPos = (g, i) => ({ x: g.ox + (i % g.cols) * g.cw + 9, y: g.oy + Math.floor(i / g.cols) * g.ch + g.ch / 2 });
  function stampName(g, i, faint, patchy) {
    const p = slotPos(g, i); lx.save(); lx.setTransform(layerD, 0, 0, layerD, 0, 0);
    lx.globalAlpha = faint; lx.fillStyle = INK; lx.font = `700 ${g.fs}px ${FONT}`; lx.textBaseline = 'middle'; lx.textAlign = 'left'; lx.fillText(g.name, p.x, p.y);
    if (patchy) { lx.globalAlpha = 1; lx.globalCompositeOperation = 'destination-out'; const r = rng(st.written * 31 + i); lx.lineWidth = Math.max(1.2, g.fs * .09); lx.strokeStyle = '#000';
      for (let k = 0; k < 9; k++) { const yy = p.y + (r() - .5) * g.fs * .9, xx = p.x + r() * g.nw * .85; lx.beginPath(); lx.moveTo(xx, yy); lx.lineTo(xx + g.nw * (.08 + r() * .2), yy + (r() - .5) * 2); lx.stroke(); } }
    lx.restore();
  }
  function stampMany(n) {
    if (!G || n <= 0) return; const K = calc(), faint = K.inkLeft < .03 ? .45 : 1, patchy = K.capWarn || K.inkLeft < .03;
    if (n > G.slots) { st.page += Math.floor((n - 1) / G.slots); n = ((n - 1) % G.slots) + 1; lx.clearRect(0, 0, layer.width, layer.height); st.pageCount = 0; }
    for (let i = 0; i < n; i++) { if (st.pageCount >= G.slots) { lx.clearRect(0, 0, layer.width, layer.height); st.pageCount = 0; st.page++; } stampName(G, st.pageCount, faint, patchy); st.pageCount++; }
  }
  function drawPenIcon(c, x, y, s) { c.save(); c.translate(x, y); c.rotate(-.5); c.fillStyle = INK; c.beginPath(); c.moveTo(0, 0); c.lineTo(s * .22, -s * .5); c.lineTo(-s * .22, -s * .5); c.closePath(); c.fill(); rr(c, -s * .3, -s * 2.3, s * .6, s * 1.8, 3); c.fillStyle = '#1e293b'; c.fill(); c.fillStyle = '#6366f1'; c.fillRect(-s * .3, -s * 1.2, s * .6, s * .18); c.restore(); }
  function drawPaper(c, R, K, d) {
    G = paperGeom(R);
    const key = [Math.round(R.w), Math.round(R.h), d, st.name, st.size, st.surface].join('|');
    if (key !== layerKey) { layerKey = key; layerD = d; layer.width = Math.max(1, Math.round(R.w * d)); layer.height = Math.max(1, Math.round(R.h * d)); st.pageCount = 0; st.p = 0; }
    if (st.mode !== 'idle' && st.pageCount >= G.slots) { lx.clearRect(0, 0, layer.width, layer.height); st.pageCount = 0; st.page++; }
    c.save(); rr(c, R.x, R.y, R.w, R.h, 12); c.clip();
    if (st.surface === 'paper') { c.fillStyle = '#fffef9'; c.fillRect(R.x, R.y, R.w, R.h); c.strokeStyle = '#dbeafe'; c.lineWidth = 1; for (let i = 0; i <= G.rows; i++) { const y = R.y + G.oy + i * G.ch; c.beginPath(); c.moveTo(R.x + 6, y); c.lineTo(R.x + R.w - 6, y); c.stroke(); } }
    else if (st.surface === 'cloth') { c.fillStyle = '#f8fafc'; c.fillRect(R.x, R.y, R.w, R.h); c.strokeStyle = 'rgba(203,213,225,.55)'; c.lineWidth = 1; c.beginPath(); for (let x = R.x; x < R.x + R.w; x += 5) { c.moveTo(x, R.y); c.lineTo(x, R.y + R.h); } for (let y = R.y; y < R.y + R.h; y += 5) { c.moveTo(R.x, y); c.lineTo(R.x + R.w, y); } c.stroke(); }
    else { const g = c.createLinearGradient(R.x, R.y, R.x + R.w, R.y + R.h); g.addColorStop(0, '#e0f2fe'); g.addColorStop(.5, '#f0f9ff'); g.addColorStop(1, '#bae6fd'); c.fillStyle = g; c.fillRect(R.x, R.y, R.w, R.h); c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 6; c.beginPath(); c.moveTo(R.x + R.w * .08, R.y + R.h * .9); c.lineTo(R.x + R.w * .3, R.y + 28); c.stroke(); }
    if (st.surface === 'cloth') { c.save(); c.filter = 'blur(1.2px)'; c.globalAlpha = .55; c.drawImage(layer, R.x, R.y, R.w, R.h); c.restore(); }   // 布はにじむ
    c.drawImage(layer, R.x, R.y, R.w, R.h);
    if (st.mode !== 'idle' && st.p > 0 && K.namesLeft > 0) {
      const chs = Array.from(G.name), n = chs.length, pos = slotPos(G, st.pageCount % G.slots), bx = R.x + pos.x, by = R.y + pos.y;
      c.font = `700 ${G.fs}px ${FONT}`; c.textBaseline = 'middle'; c.textAlign = 'left';
      const q = Math.min(st.p, .9999) * n, ci = Math.floor(q), u = q - ci;
      const xa = bx + c.measureText(chs.slice(0, ci).join('')).width, xb = bx + c.measureText(chs.slice(0, ci + 1).join('')).width;
      const top = by - G.fs * .65, hh = G.fs * 1.3, NR = 4, row = Math.min(NR - 1, Math.floor(u * NR)), f = u * NR - row;
      const px = row % 2 ? lerp(xb, xa, f) : lerp(xa, xb, f), py = top + hh * (row + .5) / NR;
      c.save(); c.beginPath(); c.rect(bx - 3, top, xa - bx + 3, hh); c.rect(xa, top, xb - xa, hh * row / NR);
      if (row % 2) c.rect(px, top + hh * row / NR, xb - px, hh / NR); else c.rect(xa, top + hh * row / NR, px - xa, hh / NR);
      c.clip(); c.globalAlpha = K.inkLeft < .03 ? .45 : 1; c.fillStyle = INK; c.fillText(G.name, bx, by); c.restore();
      drawPenIcon(c, px, py, clamp(G.fs * .8, 14, 26));
    }
    c.restore();
    rr(c, R.x, R.y, R.w, R.h, 12); c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; c.stroke();
    pill(c, R.x + R.w, R.y + R.h, `${num(st.written)}回 書いた`, R.x + 8, R.y + 14, 'l', '#fff', 11.5);
    pill(c, R.x + R.w, R.y + R.h, K.empty ? 'インク切れ！' : `あと ${num(K.namesLeft)}回`, R.x + R.w - 8, R.y + 14, 'r', '#fff', 11.5, K.empty ? '#b91c1c' : 'rgba(67,56,202,.92)');
    if (K.empty && st.written > 0) pill(c, R.x + R.w, R.y + R.h, `${num(st.written)}回 書いて、インクがなくなりました`, R.x + R.w / 2, R.y + R.h / 2, 'c', '#fff', Math.min(15, R.w / 22), 'rgba(185,28,28,.94)');
    else if (!st.written && st.mode === 'idle') pill(c, R.x + R.w, R.y + R.h, K.lenMm > 0 ? '「▶ 名前を書く」をおしてね' : '名前を入れてね', R.x + R.w / 2, R.y + R.h / 2, 'c', '#fff', 13, 'rgba(15,23,42,.7)');
  }
  function drawMain() {
    const cv = $('npMain'), [W, Hh, c] = fit(cv), d = Math.min(2, window.devicePixelRatio || 1), K = calc(), mob = W < 560;
    c.clearRect(0, 0, W, Hh); c.fillStyle = '#f1f5f9'; c.fillRect(0, 0, W, Hh);
    if (W < 160 || Hh < 200) return;   // レイアウトが決まる前は、かかない
    let P, Z, R;
    if (mob) { P = { x: 8, y: 8, w: W - 16, h: Hh * .22 }; Z = { x: 8, y: P.y + P.h + 6, w: W - 16, h: Hh * .25 }; const y = Z.y + Z.h + 6; R = { x: 8, y, w: W - 16, h: Hh - y - 8 }; }
    else { P = { x: 10, y: 10, w: W * .62 - 14, h: Hh * .43 }; Z = { x: W * .62 + 4, y: 10, w: W * .38 - 14, h: Hh * .43 }; const y = P.y + P.h + 8; R = { x: 10, y, w: W - 20, h: Hh - y - 10 }; }
    drawPen(c, P, K, mob); drawZoom(c, Z, K, mob); drawPaper(c, R, K, d);
  }

  // ---------- ② 持ち物 ----------
  const ICON = {
    'えんぴつ': (c, x, y, w, h) => { const b = { x: x + w * .08, y: y + h * .36, w: w * .68, h: h * .2 }; c.fillStyle = '#fde047'; c.fillRect(b.x, b.y, b.w, b.h); c.strokeStyle = '#a16207'; c.lineWidth = 1; c.strokeRect(b.x, b.y, b.w, b.h); c.beginPath(); c.moveTo(b.x + b.w, b.y); c.lineTo(b.x + b.w + w * .16, b.y + b.h / 2); c.lineTo(b.x + b.w, b.y + b.h); c.closePath(); c.fillStyle = '#f5deb3'; c.fill(); c.stroke(); c.beginPath(); c.moveTo(b.x + b.w + w * .11, b.y + b.h * .34); c.lineTo(b.x + b.w + w * .16, b.y + b.h / 2); c.lineTo(b.x + b.w + w * .11, b.y + b.h * .66); c.closePath(); c.fillStyle = '#334155'; c.fill(); return { x: b.x + 3, y: b.y + 2, w: b.w - 6, h: b.h - 4 }; },
    'ノート': (c, x, y, w, h) => { rr(c, x + w * .2, y + h * .06, w * .6, h * .66, 5); c.fillStyle = '#60a5fa'; c.fill(); c.strokeStyle = '#1d4ed8'; c.lineWidth = 1; c.stroke(); c.fillStyle = '#1d4ed8'; c.fillRect(x + w * .2, y + h * .06, w * .05, h * .66); const l = { x: x + w * .29, y: y + h * .42, w: w * .46, h: h * .2 }; rr(c, l.x, l.y, l.w, l.h, 3); c.fillStyle = '#fff'; c.fill(); return l; },
    'うわばき': (c, x, y, w, h) => { c.beginPath(); c.moveTo(x + w * .1, y + h * .3); c.quadraticCurveTo(x + w * .12, y + h * .7, x + w * .2, y + h * .7); c.lineTo(x + w * .82, y + h * .7); c.quadraticCurveTo(x + w * .95, y + h * .68, x + w * .9, y + h * .52); c.quadraticCurveTo(x + w * .7, y + h * .34, x + w * .45, y + h * .32); c.quadraticCurveTo(x + w * .3, y + h * .2, x + w * .1, y + h * .3); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#64748b'; c.lineWidth = 1.2; c.stroke(); c.beginPath(); c.moveTo(x + w * .72, y + h * .7); c.quadraticCurveTo(x + w * .74, y + h * .5, x + w * .9, y + h * .52); c.quadraticCurveTo(x + w * .95, y + h * .68, x + w * .82, y + h * .7); c.closePath(); c.fillStyle = '#f87171'; c.fill(); c.stroke(); c.strokeStyle = '#94a3b8'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(x + w * .16, y + h * .7); c.lineTo(x + w * .86, y + h * .7); c.stroke(); return { x: x + w * .17, y: y + h * .44, w: w * .5, h: h * .2 }; },
    '体そう服': (c, x, y, w, h) => { c.beginPath(); c.moveTo(x + w * .34, y + h * .06); c.lineTo(x + w * .12, y + h * .2); c.lineTo(x + w * .2, y + h * .36); c.lineTo(x + w * .28, y + h * .32); c.lineTo(x + w * .28, y + h * .74); c.lineTo(x + w * .72, y + h * .74); c.lineTo(x + w * .72, y + h * .32); c.lineTo(x + w * .8, y + h * .36); c.lineTo(x + w * .88, y + h * .2); c.lineTo(x + w * .66, y + h * .06); c.quadraticCurveTo(x + w * .5, y + h * .18, x + w * .34, y + h * .06); c.closePath(); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#64748b'; c.lineWidth = 1.2; c.stroke(); const l = { x: x + w * .31, y: y + h * .34, w: w * .38, h: h * .2 }; c.strokeStyle = '#1d4ed8'; c.lineWidth = 1; c.strokeRect(l.x, l.y, l.w, l.h); return l; },
    '水とう': (c, x, y, w, h) => { rr(c, x + w * .28, y + h * .16, w * .44, h * .58, 8); c.fillStyle = '#34d399'; c.fill(); c.strokeStyle = '#047857'; c.lineWidth = 1; c.stroke(); rr(c, x + w * .36, y + h * .04, w * .28, h * .14, 4); c.fillStyle = '#047857'; c.fill(); const l = { x: x + w * .3, y: y + h * .4, w: w * .4, h: h * .18 }; rr(c, l.x, l.y, l.w, l.h, 3); c.fillStyle = '#ecfdf5'; c.fill(); return l; },
    '消しゴム': (c, x, y, w, h) => { rr(c, x + w * .14, y + h * .3, w * .72, h * .32, 5); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#64748b'; c.lineWidth = 1; c.stroke(); c.fillStyle = '#3b82f6'; c.fillRect(x + w * .3, y + h * .3, w * .56, h * .32); const l = { x: x + w * .34, y: y + h * .36, w: w * .48, h: h * .2 }; rr(c, l.x, l.y, l.w, l.h, 2); c.fillStyle = '#fff'; c.fill(); return l; },
  };
  function drawItems() {
    const cv = $('npItems'), [W, Hh, c] = fit(cv), I = itemsCalc(), name = st.name.trim() || '　', N = C.ITEMS.length;
    c.clearRect(0, 0, W, Hh); c.fillStyle = '#f8fafc'; c.fillRect(0, 0, W, Hh);
    const cur = Math.min(I.total, Math.floor(itm.n + 1e-9)), fr = itm.n - cur, fin = itm.done || (I.total > 0 && itm.n >= I.total);
    const setI = fin ? Math.floor(I.total / N) : Math.floor(cur / N), within = fin ? I.total % N : cur % N;
    const top = 34, gw = W - 16, gh = Hh - top - 8, cw = gw / 3, ch = gh / 2;
    for (let i = 0; i < N; i++) {
      const x = 8 + (i % 3) * cw, y = top + Math.floor(i / 3) * ch, pad = 4, ih = ch - 24;
      rr(c, x + pad, y + pad, cw - pad * 2, ch - pad * 2, 10); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = (i === within && (itm.play || fin)) ? (fin ? '#dc2626' : '#6366f1') : '#e2e8f0'; c.lineWidth = (i === within && (itm.play || fin)) ? 2 : 1; c.stroke();
      const iw = Math.min(cw - 16, ih * 1.5), ix = x + (cw - iw) / 2, L = ICON[C.ITEMS[i][0]](c, ix, y + 8, iw, ih);
      const rev = fin ? (i < within ? 1 : 0) : (i < within ? 1 : i === within ? (itm.play || itm.n > 0 ? fr : 0) : 0);
      const fs = Math.min(L.h * .82, fitText(c, name, L.w - 4, L.h * .82));
      if (rev > 0) { c.save(); c.beginPath(); c.rect(L.x, L.y - 2, (L.w) * rev, L.h + 4); c.clip(); txt(c, name, L.x + L.w / 2, L.y + L.h / 2 + .5, fs, INK, 'center'); c.restore(); }
      if (fin && i === within) { c.save(); c.globalAlpha = .28; c.beginPath(); c.rect(L.x, L.y - 2, L.w * .3, L.h + 4); c.clip(); txt(c, name, L.x + L.w / 2, L.y + L.h / 2 + .5, fs, INK, 'center'); c.restore(); pill(c, x + cw, y + ch, 'ここでインク切れ', x + cw / 2, y + ch * .2, 'c', '#fff', Math.min(11.5, cw / 11), '#dc2626'); }
      txt(c, `${C.ITEMS[i][0]}（${SURF[C.ITEMS[i][1]].n === 'プラスチック' ? 'プラ' : SURF[C.ITEMS[i][1]].n}）`, x + cw / 2, y + ch - 13, Math.min(11.5, cw / 10.5), '#475569', 'center');
    }
    pill(c, W, Hh, fin ? `${num(I.total)}こ 書いて、インク切れ` : `${num(cur)}こ 書いた（${num(setI + 1)}セット目）`, 8, 17, 'l', '#fff', Math.min(12, W / 30), fin ? '#b91c1c' : undefined);
    pill(c, W, Hh, I.total > 0 ? `新しいペンで ${num(I.total)}こ` : '名前を入れてね', W - 8, 17, 'r', '#fff', Math.min(12, W / 30), 'rgba(67,56,202,.92)');
  }

  // ---------- ③ つなげた長さ ----------
  function drawDist() {
    const cv = $('npDist'), [W, Hh, c] = fit(cv), K = calc(), mob = W < 560;
    c.clearRect(0, 0, W, Hh); const g = c.createLinearGradient(0, 0, 0, Hh); g.addColorStop(0, '#dbeafe'); g.addColorStop(1, '#f0f9ff'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    const gy = Hh - 30, topM = 30, maxM = Math.max(700, K.lineTotal * 1.08), sc = (gy - topM) / maxM, Y = m => gy - m * sc;
    c.fillStyle = '#86efac'; c.fillRect(0, gy, W, Hh - gy);
    c.strokeStyle = 'rgba(100,116,139,.35)'; c.lineWidth = 1; c.setLineDash([4, 4]); const stp = maxM > 2400 ? 1000 : maxM > 1200 ? 500 : 100;
    for (let m = stp; m < maxM; m += stp) { c.beginPath(); c.moveTo(0, Y(m)); c.lineTo(W, Y(m)); c.stroke(); txt(c, num(m) + 'm', 4, Y(m) - 7, 10, '#64748b'); } c.setLineDash([]);
    const xs = mob ? [W * .26, W * .5, W * .78] : [W * .3, W * .52, W * .76];
    // 東京タワー
    { const x = xs[0], h = C.TOWER * sc, w = Math.max(10, h * .34); c.strokeStyle = '#ea580c'; c.fillStyle = 'rgba(234,88,12,.18)'; c.lineWidth = 2; c.beginPath(); c.moveTo(x - w / 2, gy); c.quadraticCurveTo(x - w * .12, gy - h * .45, x - 1.5, gy - h); c.lineTo(x + 1.5, gy - h); c.quadraticCurveTo(x + w * .12, gy - h * .45, x + w / 2, gy); c.closePath(); c.fill(); c.stroke();
      c.lineWidth = 1.2; [.25, .45].forEach(f => { const ww = w * (1 - f) * .62; c.beginPath(); c.moveTo(x - ww / 2, gy - h * f); c.lineTo(x + ww / 2, gy - h * f); c.stroke(); });
      txt(c, '東京タワー', x, gy + 10, mob ? 10 : 11.5, '#9a3412', 'center'); txt(c, C.TOWER + 'm', x, gy + 22, mob ? 10 : 11, '#9a3412', 'center', 400); }
    // スカイツリー
    { const x = xs[1], h = C.TREE * sc, w = Math.max(8, h * .11); c.fillStyle = 'rgba(14,116,144,.22)'; c.strokeStyle = '#0e7490'; c.lineWidth = 2; c.beginPath(); c.moveTo(x - w / 2, gy); c.lineTo(x - w * .22, gy - h * .7); c.lineTo(x - w * .34, gy - h * .72); c.lineTo(x - w * .34, gy - h * .78); c.lineTo(x - 1.2, gy - h * .8); c.lineTo(x - 1.2, gy - h); c.lineTo(x + 1.2, gy - h); c.lineTo(x + 1.2, gy - h * .8); c.lineTo(x + w * .34, gy - h * .78); c.lineTo(x + w * .34, gy - h * .72); c.lineTo(x + w * .22, gy - h * .7); c.lineTo(x + w / 2, gy); c.closePath(); c.fill(); c.stroke();
      txt(c, 'スカイツリー', x, gy + 10, mob ? 10 : 11.5, '#155e75', 'center'); txt(c, C.TREE + 'm', x, gy + 22, mob ? 10 : 11, '#155e75', 'center', 400); }
    // 名前の線
    { const x = xs[2], hT = K.lineTotal * sc, hN = Math.min(K.lineTotal, st.lineLen) * sc;
      c.strokeStyle = 'rgba(17,24,39,.35)'; c.lineWidth = 3; c.setLineDash([3, 5]); c.beginPath(); c.moveTo(x, gy); c.lineTo(x, gy - hT); c.stroke(); c.setLineDash([]);
      c.strokeStyle = INK; c.lineWidth = 4; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, gy); c.lineTo(x, gy - hN); c.stroke(); c.lineCap = 'butt';
      drawPenIcon(c, x, gy - hN, 11);
      pill(c, W, Hh, `ぜんぶ書くと ${f1(K.lineTotal)}m`, x, Math.max(14, gy - hT - 30), 'c', '#fff', mob ? 10.5 : 12, 'rgba(67,56,202,.92)');
      txt(c, '名前の線', x, gy + 10, mob ? 10 : 11.5, '#111827', 'center'); txt(c, `いま ${f1(st.lineLen)}m`, x, gy + 22, mob ? 10 : 11, '#111827', 'center', 400); }
  }

  // ---------- ④ 毛細管現象 ----------
  function drawCap(dt) {
    const cv = $('npCap'), [W, Hh, c] = fit(cv), mob = W < 560, rs = [2, 1, .5, .2, cap.r];
    c.clearRect(0, 0, W, Hh); c.fillStyle = '#f8fafc'; c.fillRect(0, 0, W, Hh);
    const by = Hh - 46, wl = by - 22, top = 34, maxMm = 160, sc = (wl - top) / maxMm, x0 = mob ? 46 : 56, x1 = W - 12;
    // 目もり
    c.strokeStyle = '#cbd5e1'; c.lineWidth = 1; for (let m = 0; m <= maxMm; m += 10) { const y = wl - m * sc, big = m % 50 === 0; c.beginPath(); c.moveTo(x0 - (big ? 10 : 5), y); c.lineTo(x0, y); c.stroke(); if (big) { txt(c, m + 'mm', x0 - 12, y, mob ? 9 : 10, '#64748b', 'right', 400); c.strokeStyle = 'rgba(203,213,225,.5)'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke(); c.strokeStyle = '#cbd5e1'; } }
    // 水そう
    c.fillStyle = 'rgba(56,189,248,.35)'; c.fillRect(x0, wl, x1 - x0, by - wl + 16); c.strokeStyle = '#0284c7'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x0, wl); c.lineTo(x1, wl); c.stroke();
    c.strokeStyle = '#64748b'; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, top + 30); c.lineTo(x0, by + 16); c.lineTo(x1, by + 16); c.lineTo(x1, top + 30); c.stroke();
    rs.forEach((r, i) => {
      const cx = x0 + (x1 - x0) * (i + .5) / rs.length, tw = clamp(5 + r * (mob ? 9 : 14), 6, 40), tgt = Math.min(capH(r), maxMm + 6);
      if (RM) cap.h[i] = tgt;
      const hy = wl - cap.h[i] * sc, me = i === rs.length - 1;
      c.fillStyle = 'rgba(56,189,248,.6)'; c.fillRect(cx - tw / 2, hy, tw, by - hy);
      c.fillStyle = '#f8fafc'; c.beginPath(); c.ellipse(cx, hy - .5, tw / 2, Math.max(.5, Math.min(4, tw * .28)), 0, 0, Math.PI); c.fill();   // へこんだ水面
      c.strokeStyle = me ? '#4f46e5' : '#475569'; c.lineWidth = me ? 2.5 : 1.6; c.beginPath(); c.moveTo(cx - tw / 2, top - 4); c.lineTo(cx - tw / 2, by); c.moveTo(cx + tw / 2, top - 4); c.lineTo(cx + tw / 2, by); c.stroke();
      const fs = mob ? 10 : 11.5; txt(c, `${mob ? '' : '半径'}${r.toFixed(r < 1 ? 2 : 1).replace(/0$/, '').replace(/\.$/, '')}mm`, cx, Hh - 20, fs, me ? '#4338ca' : '#334155', 'center');
      txt(c, `約${f1(capH(r))}mm`, cx, Hh - 7, fs, me ? '#4338ca' : '#0369a1', 'center');
      if (capH(r) > maxMm) txt(c, '↑もっと上', cx, top + 6, 10, '#4338ca', 'center');
    });
    txt(c, mob ? '水とガラス管（20℃）。下の数字＝管の半径 → のぼる高さ' : '水ときれいなガラス管（20℃）のとき。下の数字は、管の半径と、水がのぼる高さ', mob ? 8 : x0 + 4, 14, mob ? Math.min(10.5, W / 31) : 12, '#475569');
  }

  // ---------- ⑤ ほかの筆記具 ----------
  function drawBar(dt) {
    const cv = $('npBar'), [W, Hh, c] = fit(cv), K = calc(), mob = W < 560;
    if (RM) { bar.a = 1; bar.z = bar.mode === 'zoom' ? 1 : 0; }
    c.clearRect(0, 0, W, Hh); c.fillStyle = '#fff'; c.fillRect(0, 0, W, Hh);
    const rows = [['鉛筆1本（HB）', C.PENCIL_KM * 1000, `約${C.PENCIL_KM}km`, '#f59e0b'], ['シャープしん1本', C.SHARP_M, `約${C.SHARP_M}m`, '#64748b'], ['油性ボールペン', C.BALL_M, `${C.BALL_M}m以上（JIS）`, '#0ea5e9'], ['名前ペン', C.D_JIS, `${C.D_JIS}m以上（JIS）`, '#111827'], ['いまの設定で書く名前の線', K.lineTotal, `${f1(K.lineTotal)}m`, '#6366f1']];
    const max = Math.exp(lerp(Math.log(C.PENCIL_KM * 1000), Math.log(1000), bar.z)), lw = mob ? 0 : 170, x0 = 10 + lw, bw = W - x0 - 12, rh = (Hh - 26) / rows.length;
    const e = 1 - Math.pow(1 - bar.a, 3);
    rows.forEach((r, i) => {
      const y = 6 + i * rh, bh = mob ? rh * .34 : rh * .5, byy = mob ? y + rh * .5 : y + (rh - bh) / 2, w = Math.min(1, r[1] / max) * bw * e, over = r[1] > max;
      if (mob) txt(c, r[0], x0, y + rh * .28, 11.5, '#0f172a'); else txt(c, r[0], x0 - 8, y + rh / 2, 12, '#0f172a', 'right');
      c.fillStyle = '#f1f5f9'; rr(c, x0, byy, bw, bh, 4); c.fill();
      c.fillStyle = r[3]; rr(c, x0, byy, Math.max(2, w), bh, 4); c.fill();
      if (over) { c.fillStyle = '#fff'; for (let k = 0; k < 2; k++) { c.beginPath(); c.moveTo(x0 + bw - 14 - k * 8, byy - 1); c.lineTo(x0 + bw - 9 - k * 8, byy - 1); c.lineTo(x0 + bw - 15 - k * 8, byy + bh + 1); c.lineTo(x0 + bw - 20 - k * 8, byy + bh + 1); c.closePath(); c.fill(); } }
      const tx = x0 + Math.max(2, w) + 6, lblW = (c.font = `700 11.5px ${FONT}`, c.measureText(r[2]).width);
      if (tx + lblW < x0 + bw - 2) txt(c, r[2], tx, byy + bh / 2, 11.5, '#334155'); else if (mob) txt(c, r[2], x0 + bw, y + rh * .28, 11.5, '#334155', 'right'); else txt(c, r[2], x0 + bw - (over ? 30 : 6), byy + bh / 2, 11.5, '#fff', 'right');
    });
    const ay = Hh - 10; c.strokeStyle = '#94a3b8'; c.lineWidth = 1; c.beginPath(); c.moveTo(x0, ay - 8); c.lineTo(x0 + bw, ay - 8); c.stroke();
    txt(c, '0', x0, ay, 10, '#64748b', 'left', 400); txt(c, max >= 10000 ? f1(max / 1000) + 'km' : num(max) + 'm', x0 + bw, ay, 10, '#64748b', 'right', 400);
  }

  // ---------- 文字の表示 ----------
  let domKey = '';
  function dom() {
    const K = calc(), I = itemsCalc();
    const key = [st.name, st.size, st.tip, st.surface, st.perDay, st.capOff, st.dist, st.written, st.mode, itm.done, Math.floor(itm.n), itm.play, cap.r].join('|');
    if (key === domKey) return; domKey = key;
    $('npSizeV').textContent = st.size + 'mm'; $('npDayV').textContent = st.perDay + '回'; $('npCapV').textContent = st.capOff ? st.capOff + '分' : '0分（すぐしめた）';
    $('npDV').textContent = num(st.dist) + 'm' + (st.dist === C.D_JIS ? '（JISの基準）' : '');
    $('npRV').textContent = `${cap.r.toFixed(2)}mm → 約${f1(capH(cap.r))}mm のぼる`;
    document.querySelectorAll('#npTip button').forEach(b => b.classList.toggle('on', b.dataset.v === st.tip));
    document.querySelectorAll('#npSurf button').forEach(b => b.classList.toggle('on', b.dataset.v === st.surface));
    document.querySelectorAll('#npBarMode button').forEach(b => b.classList.toggle('on', b.dataset.v === bar.mode));
    const has = K.lenMm > 0;
    $('sLen').textContent = has ? `${f1(K.lenMm)}mm` : '―'; $('sLenS').textContent = has ? `約${f1(K.lenMm / 10)}cm（めやす）` : '名前を入れてね';
    $('sN').textContent = has ? `${num(K.names)}回` : '―'; $('sNS').textContent = has ? `つなげると ${f1(K.lineTotal)}m` : '';
    const dd = Math.floor(K.days);
    $('sDay').textContent = has ? `${num(dd)}日` : '―'; $('sDayS').textContent = has ? `1日${st.perDay}回なら 約${f1(K.years)}年` : '';
    $('sInk').textContent = K.empty && st.written ? '0%（インク切れ）' : `${Math.round(K.inkLeft * 100)}%`; $('sInkS').textContent = `${num(st.written)}回 書いた・あと${num(K.namesLeft)}回`;
    const use = K.tipF * K.surfF, useTxt = use === 1 ? '' : ` × ${+use.toFixed(2)}（${st.tip === 'xfine' ? '極細は細字の' + C.TIP_F_XFINE + '倍' : ''}${st.tip === 'xfine' && st.surface === 'cloth' ? '・' : ''}${st.surface === 'cloth' ? '布は紙の' + C.SURF_F.cloth + '倍' : ''}のインク）`;
    $('npCalc').innerHTML = has
      ? `<b>計算のしかた</b><br>① 名前1回の線の長さ ＝ 文字の倍数の合計 ${K.emSum} × 文字の大きさ ${st.size}mm ＝ <b>${f1(K.lenMm)}mm</b>（${+K.lenM.toFixed(5)}m）<br>`
        + `② 名前1回で使うインク ＝ ${+K.lenM.toFixed(5)}m${useTxt} ＝ ${+K.inkPer.toFixed(5)}m ぶん<br>`
        + `③ 書ける回数 ＝ ${num(st.dist)}m ÷ ${+K.inkPer.toFixed(5)}m ＝ <b>${num(K.names)}回</b>（小数点より下は切り捨て）<br>`
        + `④ もつ日数 ＝ ${num(K.names)}回 ÷ 1日${st.perDay}回 ＝ <b>${num(dd)}日</b>（約${f1(K.years)}年）`
      : '<b>計算のしかた</b><br>名前を入れると、ここに式が出ます。';
    $('npChars').innerHTML = K.chars.map(o => `<span><b>${o.ch.replace(/[&<>"']/g, s => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[s]))}</b>${o.em.toFixed(2)}倍<br>${o.mm.toFixed(1)}mm</span>`).join('');
    const cn = $('npCapNote'); cn.classList.toggle('warn', K.capWarn);
    cn.textContent = st.capOff === 0 ? '🧢 キャップ：すぐにしめました。ペン先は乾いていません。'
      : !K.capWarn ? `🧢 キャップを${st.capOff}分しめ忘れ：JISの試験（油性は${C.CAP_OK_MIN}分おいて、ひどくかすれないこと）で確かめる時間の中です。インクののこりは変わりません。`
      : `⚠ キャップを${st.capOff}分しめ忘れ：かすれ注意。溶剤が蒸発してペン先が乾くと、インクが残っていても書けなくなります。JISの試験では、かすれたらキャップをして${C.CAP_REST_H}時間、水平においてから、もう一度調べます。（何分で書けなくなるかは、ペンや気温でちがうので計算していません）`;
    $('npPlay').textContent = st.mode === 'play' ? '⏸ とめる' : '▶ 名前を書く'; $('npFast').textContent = st.mode === 'fast' ? '⏸ とめる' : '⏩ 早送りでインク切れまで';
    $('npItPlay').textContent = itm.play ? '⏸ とめる' : '▶ 持ち物に書いていく';
    const N = C.ITEMS.length;
    $('npItNote').textContent = I.total > 0
      ? `🎒 6こ（${C.ITEMS.map(i => i[0]).join('・')}）を1セットとして、新しいペンで書いていくと、${num(I.sets)}セット書けて、${num(I.total + 1)}こ目（${num(I.sets + 1)}セット目の${C.ITEMS[I.k % N][0]}）でインクが切れます。布（うわばき・体そう服）は、紙の${C.SURF_F.cloth}倍のインクを使うとしています（めやす）。①の「書くもの」は関係なく、持ち物ごとの材料で計算します。`
      : '🎒 名前を入れると、何個目でインクが切れるかを計算します。';
    $('dPool').textContent = has ? `${f1(K.lineTotal / C.POOL)}回ぶん` : '―'; $('dTrack').textContent = has ? `${f1(K.lineTotal / C.TRACK)}周` : '―';
    $('dTower').textContent = has ? `${(K.lineTotal / C.TOWER).toFixed(2)}本` : '―'; $('dTree').textContent = has ? `${(K.lineTotal / C.TREE).toFixed(2)}本` : '―';
    $('npEnd').innerHTML = has
      ? `🖊 <b>${num(st.dist)}m</b>書ける名前ペン（${TIP[st.tip].n}）で、高さ${st.size}mmの文字の名前を${SURF[st.surface].n}に書くと、<b>約${num(K.names)}回</b>書ける計算です。1日${st.perDay}回なら<b>約${num(dd)}日（約${f1(K.years)}年）</b>。書いた線をつなげると<b>${f1(K.lineTotal)}m</b>で、東京タワー${(K.lineTotal / C.TOWER).toFixed(2)}本ぶんです。<br><small>※ ${C.D_JIS}mは JIS の基準（これ以上書けること）。じっさいのペンは、もっと長く書けることがあります。線の長さは、めやすです。</small>`
      : '🖊 名前を入れると、ここに結果が出ます。';
  }

  // ---------- 時間を進める ----------
  const T_NAME = 1.5;   // 名前1回を書くアニメの秒数
  function tick(dt) {
    TT += dt; const K = calc(), wr = st.mode !== 'idle';
    st.capA = RM ? ((wr || st.capOff > 0) ? 1 : 0) : clamp(st.capA + ((wr || st.capOff > 0) ? 1 : -1) * dt * 3, 0, 1);
    st.flow = clamp(st.flow + (wr ? 1 : -1) * dt * 4, 0, 1);
    if (wr) {
      if (K.namesLeft <= 0) { st.mode = 'idle'; st.p = 0; }
      else if (st.mode === 'play') { st.p += dt / T_NAME; if (st.p >= 1) { st.p = 0; stampMany(commit(1)); } }
      else { st.rate = Math.min(st.rate * Math.pow(2.4, dt) + dt * 5, Math.max(8, K.names / 6));
        if (st.rate < 7) { st.p += dt * st.rate; if (st.p >= 1) { st.p = 0; stampMany(commit(1)); } }
        else { st.p = 0; st.acc += dt * st.rate; const n = Math.floor(st.acc); if (n > 0) { st.acc -= n; stampMany(commit(n)); } } }
      if (calc().namesLeft <= 0) { st.mode = 'idle'; st.p = 0; }
    }
    [2, 1, .5, .2, cap.r].forEach((r, i) => { cap.h[i] = lerp(cap.h[i], Math.min(capH(r), 166), 1 - Math.exp(-dt * 3.2)); });
    if (seen('npBar')) bar.a = Math.min(1, bar.a + dt * .8); bar.z = lerp(bar.z, bar.mode === 'zoom' ? 1 : 0, 1 - Math.exp(-dt * 5));
    if (itm.play) { const I = itemsCalc(); itm.rate = Math.min(itm.rate * Math.pow(2.3, dt) + dt * 3, Math.max(8, I.total / 6)); itm.n += dt * itm.rate; if (itm.n >= I.total) { itm.n = I.total; itm.play = false; itm.done = true; } }
  }
  function drawAll(dt, force) {
    if (force || seen('npMain')) drawMain();
    if (force || seen('npItems')) drawItems();
    if (force || seen('npDist')) drawDist();
    if (force || seen('npCap')) drawCap(dt);
    if (force || seen('npBar')) drawBar(dt);
    dom();
  }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts; try { tick(dt); drawAll(dt); } catch (e) { if (!loop.err) { loop.err = 1; console.error(e); } } requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function newPen() { st.inkUsed = 0; st.written = 0; st.lineLen = 0; st.mode = 'idle'; st.p = 0; st.rate = 0; st.acc = 0; st.page = 0; st.pageCount = 0; lx.clearRect(0, 0, layer.width, layer.height); }
  function itReset() { itm.n = 0; itm.play = false; itm.rate = 0; itm.done = false; }
  function setParam(o) {
    if (o.name != null) st.name = Array.from(String(o.name)).slice(0, 20).join('');
    if (o.size != null) st.size = clamp(Math.round(+o.size) || C.SIZE0, 3, 30);
    if (o.tip === 'fine' || o.tip === 'xfine') st.tip = o.tip;
    if (SURF[o.surface]) st.surface = o.surface;
    if (o.perDay != null) st.perDay = clamp(Math.round(+o.perDay) || 1, 1, 30);
    if (o.capOff != null) st.capOff = clamp(Math.round(+o.capOff / 5) * 5 || 0, 0, 120);
    if (o.dist != null) { st.dist = clamp(Math.round(+o.dist / 10) * 10 || C.D_JIS, C.D_JIS, C.D_MAX); st.inkUsed = Math.min(st.inkUsed, st.dist); }
    itReset(); syncInputs();
  }
  function syncInputs() { if ($('npName').value !== st.name) $('npName').value = st.name; $('npSize').value = st.size; $('npDay').value = st.perDay; $('npCapOff').value = st.capOff; $('npD').value = st.dist; }
  $('npD').min = C.D_JIS; $('npD').max = C.D_MAX;
  $('npName').addEventListener('input', e => { st.name = Array.from(e.target.value).slice(0, 20).join(''); itReset(); });
  $('npTip').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setParam({ tip: b.dataset.v }); });
  $('npSurf').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setParam({ surface: b.dataset.v }); });
  $('npSize').addEventListener('input', e => setParam({ size: e.target.value }));
  $('npDay').addEventListener('input', e => setParam({ perDay: e.target.value }));
  $('npCapOff').addEventListener('input', e => setParam({ capOff: e.target.value }));
  $('npD').addEventListener('input', e => setParam({ dist: e.target.value }));
  function start(mode) {
    const K = calc(); if (K.lenMm <= 0) return;
    if (st.mode === mode) { st.mode = 'idle'; st.p = 0; return; }
    if (K.namesLeft <= 0) newPen();
    if (RM) { stampMany(commit(mode === 'fast' ? calc().namesLeft : 1)); return; }   // 動きを減らす設定：アニメなしで進める
    st.mode = mode; st.rate = mode === 'fast' ? 2 : 0; st.acc = 0;
  }
  $('npPlay').addEventListener('click', () => start('play'));
  $('npFast').addEventListener('click', () => start('fast'));
  $('npReset').addEventListener('click', newPen);
  $('npItPlay').addEventListener('click', () => { const I = itemsCalc(); if (I.total <= 0) return; if (itm.play) { itm.play = false; return; } if (itm.done || itm.n >= I.total) itReset(); if (RM) { itm.n = I.total; itm.done = true; return; } itm.play = true; itm.rate = 1.2; });
  $('npItRe').addEventListener('click', itReset);
  $('npR').addEventListener('input', e => { cap.r = +e.target.value / 100; });
  $('npBarMode').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { bar.mode = b.dataset.v; domKey = ''; } });

  // ---------- シェア（名前は入れない） ----------
  function shareText() {
    const K = calc();
    return `🖊 名前ペン1本（${num(st.dist)}m書けるとして）で、自分の名前は約${num(K.names)}回書ける計算でした（${TIP[st.tip].n}・文字の高さ${st.size}mm・${SURF[st.surface].n}）。1日${st.perDay}回なら約${f1(K.years)}年。ペンの中のインクがへるようすと毛細管現象を、シミュレーターで見てみよう。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  $('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
  $('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });

  // ---------- はじめる ----------
  syncInputs(); drawAll(.016, true);
  requestAnimationFrame(loop);
  window.__t = {
    capH, charLen,
    // set({name, size(mm), tip:'fine'|'xfine', perDay, surface:'paper'|'cloth'|'plastic', capOff(分), dist(m)})
    set(o) { setParam(o || {}); domKey = ''; drawAll(.016, true); return this.s; },
    // run(回数)：その回数だけ名前を書く（インクが足りなければ、書けるぶんだけ）。もどり値＝インクののこり（0〜1）
    run(n) { st.mode = 'idle'; st.p = 0; stampMany(commit(Math.max(0, +n || 0))); domKey = ''; drawAll(.016, true); return calc().inkLeft; },
    reset() { newPen(); itReset(); domKey = ''; drawAll(.016, true); return this.s; },
    items() { return itemsCalc(); },
    step(sec) { sec = Math.max(0, +sec || 0); const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) tick(sec / n); drawAll(sec / n, true); return this.s; },
    get s() {
      const K = calc(), I = itemsCalc();
      return { name: st.name, size: st.size, tip: st.tip, surface: st.surface, perDay: st.perDay, capOff: st.capOff, dist: st.dist,
        chars: K.chars, emSum: K.emSum, strokeLenPerName: +K.lenMm.toFixed(3), inkPerName: +K.inkPer.toFixed(6), names: K.names, days: Math.floor(K.days), years: +K.years.toFixed(3), lineTotal: +K.lineTotal.toFixed(3),
        written: st.written, namesLeft: K.namesLeft, inkLeft: +K.inkLeft.toFixed(6), lineLen: +st.lineLen.toFixed(3), empty: K.empty, capWarn: K.capWarn, mode: st.mode, page: st.page,
        items: { total: I.total, sets: I.sets, k: I.k, n: +itm.n.toFixed(2), done: itm.done, play: itm.play }, capR: cap.r, capHmm: +capH(cap.r).toFixed(2), reducedMotion: RM, share: shareText() };
    },
  };
})();
"""

CONST = {"D_JIS": D_JIS, "D_MAX": D_MAX, "W_FINE": W_FINE, "W_XFINE": W_XFINE, "TIP_F_XFINE": TIP_F_XFINE, "SURF_F": SURF_F,
         "CAP_OK_MIN": CAP_OK_MIN, "CAP_REST_H": CAP_REST_H, "PENCIL_KM": PENCIL_KM, "SHARP_M": SHARP_M, "BALL_M": BALL_M,
         "TOWER": TOWER, "TREE": TREE, "TRACK": TRACK, "POOL": POOL, "GAMMA": GAMMA, "RHO": RHO, "GRAV": GRAV, "THETA": THETA,
         "NAME0": NAME0, "SIZE0": SIZE0, "PERDAY0": PERDAY0, "ITEMS": [list(i) for i in ITEMS]}
JS = JS.replace("__C__", json.dumps(CONST, ensure_ascii=False))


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
    <p class="np-note" style="font-weight:400">{esc(NOTE)}</p>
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

<script>{JS}</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    for s, _, _ in REL:
        assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連シミュが見つかりません: {s}"
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
    print(f"  名前1回 {Q_LEN}mm → 細字・紙 {times(Q_LEN):,}回 ／ 極細 {times(Q_LEN, TIP_F_XFINE):,}回 ／ 布 {times(Q_LEN, 1, CLOTH_F):,}回 ／ 1日{Q_DAY}回で {times(Q_LEN) // Q_DAY}日")
    print(f"  毛細管: r=1mm {cap_h(1):.2f}mm  r=0.5mm {cap_h(0.5):.2f}mm  r=0.1mm {cap_h(0.1):.2f}mm ／ 持ち物6こセット＝紙{SET_F}回ぶん")
