# -*- coding: utf-8 -*-
"""運動会の大群から生きのこれ！（2026-12-22・リクエスト2件「体育会サバイバー」ほか）
   sims/taiiku-survivor/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_taiiku_survivor.py
   ・PC / WAZA = 強さの数字（すべて設定） / CORE = 計算だけ（大群の動き・升目の当たり判定・わざ・自動プレイ・実験）。Node でも動く
   ・DRAW = 絵 / MAIN = 画面・操作・音・記録・実験の画面
   ・RATE / LABT = 自動プレイの勝率と実験の表。CORE を Node で回して測った値（強さの数字を変えたら測り直す）"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "taiiku-survivor"
NAME = "運動会の大群から生きのこれ！"
CAT = "あそぶ・実験"
REQ = "<q>体育会サバイバー</q><span>（ほか1件：大勢の相手から 生き残るゲーム）</span>"
TITLE = "運動会の大群から生きのこれ！｜玉・とび箱・大玉から親指1本でにげる無料ゲーム＋逃げ方の数学｜シミュラボ"
DESC = ("玉入れの玉、とび箱、マット、大玉、綱。命を持った体育の道具が、大群で追いかけてくる！ 親指1本で5分間にげきる無料ゲーム。なわとび・応援の声・ライン引きなど6つのわざは自動で出て、2つを合体させると形が変わります。"
        "まっすぐ・円・すき間、どの逃げ方が長くもつかを計算でくらべる実験つき。")
OG_T = "運動会の大群から\n生きのこれ！"
OG_D = "玉・とび箱・大玉が大群でやってくる。親指1本で5分間、にげきれる？ わざの合体は9とおり。"
H1 = "運動会の大群から<br>生きのこれ！"
LEAD = "体育の道具が、命を持って追いかけてくる！ なぞった向きへ走って、5分間にげきろう。"
NOTE = ("道具の速さ・強さ、わざの強さ、点の決まりは、すべてこのページで決めた設定（めやす）です。本物の体育の道具は、上に乗ったり、けったりせず、先生の決まりを守って使ってください。")

# ---------- 定数（JS と記事の両方で使う。すべて このページの設定＝めやす） ----------
PC = {
 'F': 24, 'TIME': 300, 'SPEED': 4.2, 'PR': .32, 'PICK': 1.7, 'INV': .55, 'CAP': 420, 'SLOT': 4, 'REROLL': 2, 'STOPX': 1.3, 'STOMP': 2.9, 'DROP': .3,
 'SP': [2.7, 3.8, .85], 'BSP': .55,
 'TY': {
  'ball': {'n': '玉入れの玉', 'r': .3, 'm': .5, 'hp': 7, 'sp': 2.35, 'd': 4.5, 'xp': 1},
  'mat': {'n': 'マット', 'r': .62, 'm': 3, 'hp': 26, 'sp': 1.75, 'd': 9, 'xp': 2},
  'hoop': {'n': 'フープ', 'r': .42, 'm': 1, 'hp': 16, 'sp': 5.4, 'd': 8, 'xp': 1},
  'box': {'n': 'とび箱', 'r': .68, 'm': 8, 'hp': 85, 'sp': 1.55, 'd': 13, 'xp': 5},
  'big': {'n': '大玉', 'r': 1.3, 'm': 40, 'hp': 260, 'sp': 4.3, 'd': 18, 'xp': 12},
  'rope': {'n': '綱', 'r': .36, 'm': 9, 'hp': 190, 'sp': 5, 'd': 10, 'xp': 12},
  'seg': {'n': '綱', 'r': .3, 'm': 9, 'hp': 1, 'sp': 0, 'd': 8, 'xp': 0},
  'boss': {'n': 'とび箱大将', 'r': 1.75, 'm': 200, 'hp': 4200, 'sp': 2.1, 'd': 22, 'xp': 0}},
 'LV': {
  'e': {'n': 'やさしい', 'sp': .82, 'hp': .8, 'nu': .72, 'd': .55, 'grow': .7, 'cap': 260, 'bhp': .55, 'bs': .8},
  'n': {'n': 'ふつう', 'sp': 1, 'hp': 1, 'nu': 1.05, 'd': 1, 'grow': 1.5, 'cap': 360, 'bhp': 1, 'bs': 1},
  'h': {'n': 'むずかしい', 'sp': 1.12, 'hp': 1.2, 'nu': 1.3, 'd': 1.18, 'grow': 2.5, 'cap': 420, 'bhp': 1.5, 'bs': 1.15}},
 'KID': [
  {'n': '足が速い子', 'w': 'baton', 'hp': 100, 'sp': 1.12, 'b': {}, 's': '走る速さ 1.12倍'},
  {'n': '声が大きい子', 'w': 'koe', 'hp': 92, 'sp': 1, 'b': {}, 'koe': 1.1, 's': '声のとどくきょり 1.1倍'},
  {'n': '玉入れ名人', 'w': 'tama', 'hp': 100, 'sp': 1, 'b': {'tama': 1.15}, 's': '玉の強さ 1.15倍'},
  {'n': 'なわとび名人', 'w': 'nawa', 'hp': 105, 'sp': 1, 'b': {}, 'area': 1.12, 's': 'なわの長さ 1.12倍'},
  {'n': '線をひく係', 'w': 'sen', 'hp': 100, 'sp': 1.04, 'b': {'sen': 1.2}, 's': '線と「かこみ」の強さ 1.2倍'},
  {'n': '笛をふく係', 'w': 'fue', 'hp': 120, 'sp': 1, 'b': {'fue': 1.3}, 's': '体力が多い・笛の強さ 1.3倍'}],
 'PAS': {
  'kutsu': {'n': '運動ぐつ', 'v': .08, 's': '走る速さ +8%'},
  'junbi': {'n': '準備体操', 'v': .06, 's': 'わざの待ち時間 −6%'},
  'power': {'n': '気合い', 'v': .12, 's': 'わざの強さ +12%'},
  'boshi': {'n': '赤白ぼう', 'v': .08, 's': '体力 +10・いたさ −8%'},
  'suitou': {'n': '水とう', 'v': .28, 's': '体力が 3秒に約1 もどる'},
  'nakama': {'n': '仲間の手', 'v': .18, 's': 'ハチマキを遠くから集める'}},
 'FU': [
  {'id': 'NT', 'p': ['nawa', 'tama'], 'n': '玉とばしなわ', 's': 'なわが1周するたび、まわりに玉が6つ飛びちる'},
  {'id': 'NL', 'p': ['nawa', 'sen'], 'n': 'コンパスなわ', 's': 'なわの先が、地面に白い円をかく'},
  {'id': 'NV', 'p': ['nawa', 'koe'], 'n': 'かけ声なわ', 's': 'なわが1周するたび、まるい声の波が出る'},
  {'id': 'TV', 'p': ['tama', 'koe'], 'n': 'どっかん玉', 's': '玉が落ちた所が広くはじけて、おしかえす'},
  {'id': 'TB', 'p': ['tama', 'baton'], 'n': '玉こぼしリレー', 's': 'バトンがわたるたび、玉が2つこぼれる'},
  {'id': 'BL', 'p': ['baton', 'sen'], 'n': 'かけぬけライン', 's': 'バトンの通った道が、白い線になる'},
  {'id': 'BW', 'p': ['baton', 'fue'], 'n': '気をつけリレー', 's': 'さわった相手が止まる。わたる回数 +4'},
  {'id': 'LW', 'p': ['sen', 'fue'], 'n': '止まれの線', 's': '線で相手が止まる。「かこみ」がしやすく、2倍'},
  {'id': 'VW', 'p': ['koe', 'fue'], 'n': 'よーい、ドン', 's': '笛のすぐあと、まわり全部に大きな声の波'}],
 'LAB': {'v': 4.2, 'r': .3, 'R': 5, 'd0': 9, 'd1': 30, 'T': 30},
}

# ==CONST==

# ---------- 測った値（CORE を Node で回した結果） ----------
MEAS = json.loads(r"""{"M":{"e0":{"n":12,"w":0,"b":0,"t":120.971,"d":945.167,"mx":226},"e1":{"n":48,"w":0.875,"b":0.667,"t":274.268,"d":3049.729,"mx":275},"e2":{"n":48,"w":1,"b":0.979,"t":269.78,"d":3101.333,"mx":260},"n0":{"n":12,"w":0,"b":0,"t":56.128,"d":291.917,"mx":87},"n1":{"n":48,"w":0.458,"b":0.271,"t":223.066,"d":3257.729,"mx":374},"n2":{"n":48,"w":0.875,"b":0.688,"t":267.593,"d":4420,"mx":360},"h0":{"n":12,"w":0,"b":0,"t":31.596,"d":179.167,"mx":75},"h1":{"n":48,"w":0.042,"b":0.042,"t":135.274,"d":1556.042,"mx":420},"h2":{"n":48,"w":0.583,"b":0.438,"t":250.126,"d":4878.646,"mx":421},"FNT":{"n":24,"w":0.542,"b":0.542,"t":234.567,"d":4353,"mx":420},"FNL":{"n":24,"w":0.792,"b":0.792,"t":256.062,"d":5080.833,"mx":394},"FNV":{"n":24,"w":0.875,"b":0.625,"t":276.41,"d":5683,"mx":420},"FTV":{"n":24,"w":0.958,"b":0.542,"t":286.363,"d":5976.5,"mx":420},"FTB":{"n":24,"w":0.875,"b":0.708,"t":278.417,"d":5791.958,"mx":403},"FBL":{"n":24,"w":0.917,"b":0.708,"t":276.038,"d":5721.5,"mx":340},"FBW":{"n":24,"w":0.833,"b":0.333,"t":281.834,"d":5809.833,"mx":420},"FLW":{"n":24,"w":0.792,"b":0.792,"t":258.317,"d":5169.917,"mx":420},"FVW":{"n":24,"w":0.875,"b":0.625,"t":277.176,"d":5691.417,"mx":420}},"L":{"0_0.6_10":[10.94,7.16,7.61,30],"0_0.6_40":[5.06,3.51,3.1,25.42],"0_0.6_100":[2,2.02,2.02,4.13],"0_0.8_10":[7.64,4.45,5.95,30],"0_0.8_40":[1.76,2.74,2.47,9.18],"0_0.8_100":[1.56,1.61,1.67,2.91],"0_1.1_10":[2.2,2.91,2.28,3.58],"0_1.1_40":[1.49,1.99,1.7,2.61],"0_1.1_100":[1.3,1.27,1.32,1.99],"1_0.6_10":[30,5.16,30,30],"1_0.6_40":[30,4.76,30,30],"1_0.6_100":[30,4.62,30,30],"1_0.8_10":[30,19.99,30,30],"1_0.8_40":[30,4.38,30,30],"1_0.8_100":[30,4.22,30,30],"1_1.1_10":[18.48,4.04,8.51,15.04],"1_1.1_40":[16.44,3.69,7.15,13.56],"1_1.1_100":[15.39,3.51,6.55,12.56]},"chk":[300,2571]}""")
_n = {"e": "やさしい", "n": "ふつう", "h": "むずかしい"}


def _pc(x): return f"{x * 100:.0f}%"


def rate_table():
    b = "".join(f"<tr><td>{_n[k]}</td>" + "".join(f"<td>{_pc(MEAS['M'][k + str(i)]['w'])}<br><small>平均 {MEAS['M'][k + str(i)]['t']:.0f}秒</small></td>" for i in (0, 1, 2)) + "</tr>" for k in "enh")
    return f'<div class="tbl-scroll ts-cmp"><table><thead><tr><th>むずかしさ</th><th>動かない役</th><th>はじめて</th><th>慣れた人</th></tr></thead><tbody>{b}</tbody></table></div>'


def lab_table(side):
    f = lambda x: "逃げきり" if x > 29.95 else f"{x:.1f}秒"
    b = ""
    for k in ("0.6", "0.8", "1.1"):
        for n in (10, 40, 100):
            v = MEAS["L"][f"{side}_{k}_{n}"]
            b += f"<tr><td>{k}倍<br>{n}こ</td>" + "".join(f"<td>{'<b>' if x == max(v) and min(v) < 29.95 else ''}{f(x)}{'</b>' if x == max(v) and min(v) < 29.95 else ''}</td>" for x in v) + "</tr>"
    return f'<div class="tbl-scroll ts-cmp"><table><thead><tr><th>相手の<br>速さ・数</th><th>まっすぐ</th><th>小さい円<br>{PC["LAB"]["R"]} m</th><th>大きい円<br>10 m</th><th>すき間</th></tr></thead><tbody>{b}</tbody></table></div>'


def enemy_table():
    w = {"ball": "小さくて数が多い。はずみながら、まっすぐ来る", "mat": "しゃくとり虫のように進む。おそいけれど、道をふさぐ", "hoop": "横ならびで、まっすぐ転がる。曲がらない", "box": "とんでいる間だけ進む。1だんずつ減る", "big": "重くて速い。急に曲がれない。ほかの道具もはねとばす", "rope": "まわりをぐるぐる走り、輪が小さくなる", "boss": f"8だんのとび箱。赤い輪の所へとび下り、ふたを開けて玉を出す"}
    b = "".join(f"<tr><td><b>{PC['TY'][k]['n']}</b></td><td>{v}</td><td>{PC['TY'][k]['sp']:.1f} m/秒<br><small>力 {PC['TY'][k]['hp']}</small></td></tr>" for k, v in w.items())
    return f'<div class="tbl-scroll ts-cw"><table><thead><tr><th>道具</th><th>動き</th><th>速さ・力</th></tr></thead><tbody>{b}</tbody></table></div>'


def fuse_table():
    nm = {"nawa": "なわとび", "tama": "玉入れ", "baton": "バトン", "koe": "応援の声", "sen": "ライン引き", "fue": "先生の笛"}
    return '<div class="tbl-scroll ts-cw"><table><thead><tr><th>合体（もとの わざ）</th><th>どう変わる？</th></tr></thead><tbody>' + "".join(f"<tr><td><b>{f['n']}</b><br><small>{nm[f['p'][0]]} ＋ {nm[f['p'][1]]}</small></td><td>{f['s']}</td></tr>" for f in PC["FU"]) + "</tbody></table></div>"


NN, CHK = MEAS["chk"]
LR = PC["LAB"]["R"]
FAQ = [
    ("わざは どうやって出すのですか？", "自動で出ます。あなたがするのは、走る向きを決めることだけです。応援の声は向いている方へ、ライン引きは走ったあとに出るので、どこを走るかで強さが変わります。"),
    ("「かこみ」とは何ですか？", "「ライン引き」を持っている時、自分がかいた白い線に もどってきて輪をとじると、輪の中の道具を まとめて片づけられます。大群を引きつけて、大きめの円で走るのがコツです。"),
    ("わざの合体は どうすればできますか？", "決まった組の2つのわざを、どちらもレベル3にすると、次のカードに「合体」が出ます。1つのわざは1回しか合体できないので、どの組にするか迷ってください。全部で9とおりです。"),
    ("とび箱大将は 片づけないと負けですか？", f"いいえ。5分たてば、その場で生きのこりです。大将は4分にあらわれます。時間内に片づけると、★が1つふえて、その時点で終わります。"),
    ("むずかしくて すぐ つかまります。", "むずかしさを「やさしい」にして、「なわとび名人」か「玉入れ名人」から始めてください。はじめの1分は、落ちたハチマキを拾って、早くレベルを上げるのが大切です。大群のまん中へ拾いに行かず、外がわから順に拾いましょう。"),
    ("パソコンでも遊べますか？", "はい。矢印キーか W・A・S・D で走ります。マウスで画面をおしたまま動かしても走れます。カードは 1・2・3 のキー、ひとやすみは P キーです。"),
    ("大群の動きは 決まった映像ですか？", "いいえ。1つ1つが、60分の1秒ごとに自分で向きを決め、となりと押し合って動いています。出てくる場所と、プログラムの順番も毎回変わります。"),
]
REL = [("onigokko-game", "🏃", "おにごっこ シミュレーター"), ("shooting-inseki", "☄️", "いん石シューティング"), ("sakana-mure", "🐟", "魚の群れ シミュレーター"), ("boids", "🐦", "鳥の群れ（ボイド）シミュレーター"),
       ("dodgeball-game", "🔴", "ドッジボール シミュレーター"), ("manin-oshiai", "🚃", "満員電車の押し合い シミュレーター")]
QUIZ = [("問1　四方から かこまれた時、いちばん長くもちやすいのは？", "<b>すき間をぬける</b>。進む先が空いているかを、いつも見直すからです。"),
        ("問2　相手が1人で、あなたの0.8倍の速さ。あなたが半径5 mの円を走りつづけると、相手はどこを走る？", f"<b>半径 {LR * .8:.0f} m の、ひとまわり小さい円</b>。5 × 0.8 = {LR * .8:.0f} です。"),
        (f"問3　{NN}この道具の組み合わせを全部しらべると、何回？", f"{NN} × {NN - 1} ÷ 2 ＝ <b>{NN * (NN - 1) // 2:,} 回</b>。升目に分けると、ずっと少なくてすみます。")]

ARTICLE = f"""
<h2>答え：かこまれたら「すき間」、まとまったら「円」</h2>
<p>大群から長くにげるコツは、<b>四方から来るうちは空いているすき間をぬけ、相手がうしろに1つにまとまったら、大きく円をえがく</b>ことです。まっすぐ走るだけだと、前から来る相手にぶつかります。円は大きさが大事で、小さい円だと、まん中に入りこまれて つかまります。</p>
<p>このゲームの道具たちは、みんな「あなたの今いる所」へ向かってきます。だから、あなたの走り方で、大群の形が変わります。</p>

<h2>あそび方</h2>
<ol>
<li>画面をなぞると、その向きへ走ります。わざは自動で出ます。</li>
<li>片づけた道具は、体育倉庫へ帰っていき、<b>ハチマキ</b>を落とします。拾うとレベルが上がり、3まいのカードから1まい選べます。</li>
<li>30秒ごとに「プログラム」が変わります。順番は毎回ちがいます。</li>
<li>4分になると、<b>とび箱大将</b>がふってきます。5分にげきれば、生きのこりです。</li>
</ol>
{enemy_table()}
<p class="ts-note">速さは「ふつう」の時、力は 片づけるのに いる強さで、どちらも設定です。あなたの速さは {PC['SPEED']} m/秒（設定）。時間がたつと、道具は少しずつ じょうぶになります。</p>

<h2>わざの合体 9とおり</h2>
<p>持てるわざは4つまで。決まった組の2つを、どちらもレベル3にすると合体できます。1つのわざが合体できるのは1回だけ。どのわざにも、相手が3つずつあります。</p>
{fuse_table()}

<h2>実験の答え：逃げ方くらべ</h2>
<p>「逃げ方の数学」の実験を、相手の数と速さを変えて10回ずつ計算した、つかまるまでの平均の時間です。30秒もったら「逃げきり」。円の大きさは半径です。まず、<b>四方から来る</b>場合です。</p>
{lab_table(0)}
<p>次に、<b>うしろから、かたまりで来る</b>場合です。</p>
{lab_table(1)}
<ul>
<li>相手がおそくて うしろにいるなら、まっすぐ走れば、はなれていくだけです。円は、半径5 mだと まん中に入りこまれますが、<b>半径10 mなら逃げきれます</b>。</li>
<li>四方から来る時は、前にいる相手とは、近づく速さが「あなたの速さ ＋ 相手の速さ」になります。まっすぐは、ここで負けます。</li>
<li>四方から来る時は、数がふえると、どの逃げ方も急に短くなります。すき間そのものが、なくなるからです。</li>
<li>相手のほうが速いと、うしろからでも、平均で30秒もつ逃げ方は ありませんでした。ゲームで わざが必要なのは、このためです。</li>
</ul>

<h2>円で逃げると、相手は小さい円に入る</h2>
<p>逃げる人が円をえがき、追う人がいつも相手の方へまっすぐ進む問題は、昔から研究されています。1921年にハサウェイが、<b>追う人のほうがおそい時は、「速さの比」をかけた小さい円に近づいていく</b>ことを示しました。</p>
<p><b>相手の円の半径 ＝ あなたの円の半径 × 相手の速さ ÷ あなたの速さ</b></p>
<p>半径 {LR} m で走り、相手の速さが 0.8倍なら、相手は半径 {LR * .8:.0f} m の円に入ります。2人のきょりは {LR} × √(1 − 0.8²) ＝ <b>{LR * .6:.0f} m</b> のまま、ちぢまりません。実験で「相手の数」を1、「円をえがく」にすると、点線の円の上に 相手がのるのを たしかめられます。</p>
<p>相手が大群だと、押し合って円の中がいっぱいになり、はみ出した相手にさわられます。だから、相手が多い時は 大きい円がいります。ゲームの「かこみ」は、この性質を使ったわざです。円で走ると相手が円の中に集まるので、線をとじた時に まとめて片づけられます。</p>

<h2>なぜ、何百こも なめらかに動くの？</h2>
<p>道具どうしが重ならないようにするには、「ぶつかっているか」を調べます。{NN}こを全部の組み合わせで調べると、{NN} × {NN - 1} ÷ 2 ＝ {NN * (NN - 1) // 2:,}回。1秒に60回くり返すと、とても重くなります。</p>
<p>そこで、校庭を1.45 mの<b>升目</b>に分けて、自分の升目と となりの升目だけを調べます。このゲームで {NN}こが出ている場面を数えると、調べた組は <b>{CHK:,}回</b>でした（全部の {CHK / (NN * (NN - 1) / 2) * 100:.1f}%）。空間を升目に分けて近くだけ調べる方法は、ゲームや手術の練習装置の計算でも使われています。</p>
<p>重なっていたら、重さに合わせて押しもどします。軽い玉は大きく、重いとび箱は少しだけ動くので、大玉が通ると、玉がはねのけられます。</p>

<h2>強さのならし方</h2>
<p>コンピューターに3つの役をさせて、何回も遊ばせて調べました（はじめての人役と慣れた人役は、それぞれ{MEAS['M']['n1']['n']}回ずつ。6人の子を順に使用）。数字は、生きのこった割合です。平均の時間には、とび箱大将を片づけて 早く終わった回も入っています。</p>
{rate_table()}
<p>「はじめての人役」は、近くしか見えず、0.4秒近くおくれて動き、カードもでたらめに選びます。人が遊んだ成績ではないので、めやすとして見てください。「動かない役」は12回ずつためして、どのむずかしさでも 1回も生きのこれませんでした。</p>

<h2>本物の運動会の「白い線」の話</h2>
<p>校庭の白い線は、昔は消石灰（水酸化カルシウム）がよく使われました。目に入ると危ないため、日本眼科医会が 学校で使わないように求め、2007年（平成19年）11月に、文部科学省から「運動場のラインなどに使用する石灰の取り扱いについて」という通知が出ています。医会は、より安全な炭酸カルシウムなどを使うように求めました。このゲームの白い線は絵なので、いくら引いても安全です。</p>

<h2>たしかめクイズ</h2>
<div class="ts-quiz">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in QUIZ)}</div>

<h2>このシミュレーターで、かんたんにしていること</h2>
<ul>
<li>道具はどれも、上から見ると丸い形として計算しています。はずみや、のびちぢみの一部は絵だけです。</li>
<li>道具は、先まわりをしません。いつも「今いる所」をめざします。先を読む追いかけ方も研究されていますが、ここでは使っていません。</li>
<li>人は、つかれずに同じ速さで走りつづけます。</li>
<li>実験では、校庭のはしがない、どこまでも広い所で計算しています。人の速さは {PC['LAB']['v']} m/秒、体の半径は {PC['LAB']['r']} m の設定です。「すき間をぬける」は、0.1秒ごとに24の向きを調べ、1.2秒先まで いちばん空いている向きを選びます。</li>
</ul>

<h2>まとめ</h2>
<p>大群は、あなたの走り方を映すかがみです。まっすぐ走れば長い列に、円で走れば丸いかたまりになります。列の横をぬけ、かたまりは大きくかこむ。そこに、わざの合体が重なった時がいちばん気持ちいい瞬間です。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "Craig W. Reynolds (1999) Steering Behaviors For Autonomous Characters（目標へ向かう動き・まわりとはなれる動き。近くだけを調べる空間の分割にもふれている） " + a("https://www.red3d.com/cwr/steer/gdc99/"),
    "Dynamical Systems in Elliptical Pursuit and Evasion（円の上を逃げる相手を追う問題の歴史。追う人がおそい時、速さの比だけ小さい円に近づくという、ハサウェイ 1921年の結果を紹介） " + a("https://arxiv.org/pdf/2605.07217"),
    "M. Teschner ほか (2003) Optimized Spatial Hashing for Collision Detection of Deformable Objects（空間を升目に分けて、ぶつかりを速く見つける方法。ゲームや手術シミュレーターで使えるとしている） " + a("https://cg.informatik.uni-freiburg.de/publications/2003_VMV_collisionDetectionHashing.pdf"),
    "日本眼科医会 学校保健部「平成24年度学校での消石灰使用等に関するアンケート調査結果報告」日本の眼科 84巻5号（2013）（2007年の通知のいきさつ） " + a("https://www.gankaikai.or.jp/info/79fb8dbd6d62dbfe6f6ae7c877fb5d56.pdf"),
    "道具とわざの強さ、速さ、大きさ、時間、点の決まりは、このページで決めた設定（めやす）です。勝率と、実験の表は、このページと同じ計算を くり返して測った値です。",
]

STAGE = r"""
<style>
.panel h2.ts-h{margin:26px 0 8px;padding:0;border:0;font-size:17px;letter-spacing:.03em;color:var(--ink);display:block}
.ts-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf1e0;border:1.5px solid #e9b886;border-radius:12px;padding:9px 13px;margin:10px 0 12px;font-size:13px;line-height:1.55}
.ts-req b{color:#a5432a;font-size:12.5px;white-space:nowrap}.ts-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.ts-note{font-size:13px;line-height:1.75;color:var(--ink-2);margin:10px 0 0}
.ts-stage{position:relative;overflow:hidden;border-radius:12px;background:#93a05e;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;height:min(64vh,520px);min-height:430px}
.ts-stage.full{position:fixed;inset:0;height:100%;height:100dvh;border-radius:0;z-index:2147483000}
#tsC{display:block;width:100%;height:100%;-webkit-tap-highlight-color:transparent}
.ts-stage,.ts-stage *{box-sizing:border-box}.ts-stage{line-height:1.6}.ts-stage button{font:inherit;cursor:pointer;touch-action:manipulation}
.ts-hud{position:absolute;inset:0;pointer-events:none;color:#fff;font-weight:800}
.ts-xp{position:absolute;left:0;right:0;top:0;height:15px;background:rgba(60,34,30,.55)}.ts-xp i{display:block;height:100%;transform-origin:0 0;background:linear-gradient(#f2644c,#c5301f);transform:scaleX(0)}.ts-xp b{position:absolute;right:6px;top:0;font-size:11px;line-height:15px}
#tsN{position:absolute;left:52px;top:31px;font-size:21px;line-height:26px;text-shadow:0 0 3px #4a2a20,0 1px 3px #4a2a20,0 0 6px #4a2a20;font-variant-numeric:tabular-nums}
#tsTime{position:absolute;left:0;right:0;top:20px;text-align:center;font-size:26px;line-height:32px;text-shadow:0 0 3px #4a2a20,0 1px 3px #4a2a20,0 0 7px #4a2a20;font-variant-numeric:tabular-nums}
.ts-boss{position:absolute;left:50%;top:56px;width:min(58%,300px);transform:translateX(-50%);font-size:11.5px;text-align:center;text-shadow:0 0 3px #4a2a20,0 0 5px #4a2a20}.ts-boss u{display:block;height:9px;border-radius:5px;background:rgba(60,34,30,.65);overflow:hidden;margin-top:2px}.ts-boss u i{display:block;height:100%;background:#f0a63a;transform-origin:0 0}
.ts-w{position:absolute;left:8px;bottom:9px;display:flex;gap:5px}.ts-w span{position:relative;width:35px;height:35px;border-radius:8px;background:rgba(60,34,30,.62);display:grid;place-items:center}.ts-w span.fu{outline:2.5px solid #ffc23d}.ts-w i{position:absolute;right:2px;bottom:-1px;font-style:normal;font-size:11.5px;text-shadow:0 0 3px #000,0 0 3px #000}
.ts-btns{position:absolute;right:7px;top:21px;display:flex;gap:6px}.ts-btns button{width:42px;height:42px;border:0;border-radius:50%;background:rgba(60,34,30,.6);color:#fff;display:grid;place-items:center;padding:0}
.ts-btns svg{width:22px;height:22px;display:block}
#tsSnd .x{display:block}#tsSnd .o{display:none}#tsSnd.on .x{display:none}#tsSnd.on .o{display:block}
.ts-ban{position:absolute;left:0;right:0;top:21%;text-align:center;padding:7px 10px;background:linear-gradient(90deg,rgba(190,45,30,0),rgba(190,45,30,.9) 22%,rgba(190,45,30,.9) 78%,rgba(190,45,30,0));color:#fff;font-weight:900;font-size:16.5px;opacity:0;transform:translateX(-26px);transition:.28s;pointer-events:none}.ts-ban.on{opacity:1;transform:none}
.ts-hint{position:absolute;left:0;right:0;bottom:74px;text-align:center;color:#fff;font-weight:900;font-size:15.5px;text-shadow:0 0 4px #4a2a20,0 1px 3px #4a2a20,0 0 8px #4a2a20;opacity:0;transition:.25s;pointer-events:none}.ts-hint.on{opacity:1}
.ts-hint svg{display:block;width:58px;height:58px;margin:0 auto 4px;animation:tsmv 2.4s ease-in-out infinite}@keyframes tsmv{0%,100%{transform:translate(-24px,6px)}25%{transform:translate(0,-10px)}50%{transform:translate(24px,6px)}75%{transform:translate(0,14px)}}
.ts-start{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding:98px 14px 0;background:linear-gradient(rgba(60,34,30,.38),rgba(60,34,30,0) 60%);pointer-events:none}
.ts-start h2{position:absolute;left:0;right:0;top:16px;margin:0;padding:0 8px;border:0;display:block;text-align:center;color:#fff;font-size:25px;line-height:1.35;font-weight:900;text-shadow:0 0 5px #7d2a1a,0 2px 4px #7d2a1a,0 0 14px #7d2a1a}
.ts-go{pointer-events:auto;border:0;border-radius:16px;background:linear-gradient(#ec5a43,#c5301f);color:#fff;font-weight:900!important;font-size:23px!important;padding:12px 40px 11px;box-shadow:0 5px 0 #7d1c12,0 9px 18px rgba(50,20,10,.4);line-height:1.25}.ts-go:active{transform:translateY(4px);box-shadow:0 1px 0 #7d1c12}.ts-go small{display:block;font-size:12px;font-weight:700}
.ts-start p{margin:11px 0 0;color:#fff;font-size:12.5px;font-weight:800;text-shadow:0 0 4px #4a2a20,0 0 4px #4a2a20}
.ts-ov{position:absolute;inset:0;background:rgba(56,32,28,.6);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:44px 12px 14px;gap:9px;overflow:auto;overscroll-behavior:contain}
.ts-ov>h3{margin:0;padding:0;border:0;color:#fff;font-size:20px;font-weight:900}
#tsCards{display:grid;gap:9px;width:min(100%,440px)}
.tbl-scroll.ts-cmp table,.tbl-scroll.ts-cw table{width:100%;min-width:0!important}.tbl-scroll.ts-cw th,.tbl-scroll.ts-cw td{padding:10px 6px;font-size:13.5px;line-height:1.6}.tbl-scroll.ts-cw td:first-child b{white-space:nowrap}.tbl-scroll.ts-cw td:last-child:nth-child(3){white-space:nowrap}.ts-cw small,.ts-cmp small{font-size:11.5px;color:var(--ink-2)}.tbl-scroll.ts-cmp th,.tbl-scroll.ts-cmp td{padding:9px 4px;font-size:13px;line-height:1.5;text-align:center;white-space:nowrap}
.ts-card{display:grid;grid-template-columns:54px 1fr;gap:12px;align-items:center;text-align:left;background:#fffaf0;border:0;border-left:7px solid #2f7fc0;border-radius:12px;padding:11px 13px;color:#3a2622;box-shadow:0 4px 0 rgba(40,18,12,.55);min-height:88px;width:100%}
.ts-card.p{border-color:#3e8f5a}.ts-card.f{border-color:#e09a12;background:linear-gradient(100deg,#fff3cf,#ffe19a)}.ts-card:active{transform:translateY(3px);box-shadow:0 1px 0 rgba(40,18,12,.55)}
.ts-card b{font-size:17px;font-weight:900}.ts-card i{font-style:normal;font-size:12px;font-weight:800;margin-left:8px;color:#1f5f95}.ts-card.p i{color:#28703f}.ts-card.f i{color:#9a4a00}.ts-card p{margin:2px 0 0;font-size:13.5px;line-height:1.5;font-weight:600}.ts-card small{display:block;margin-top:4px;font-size:11.5px;line-height:1.45;font-weight:700;color:#8a4a12}
.ts-sub{border:1.5px solid rgba(255,255,255,.75);background:rgba(50,26,22,.45);color:#fff;border-radius:10px;padding:9px 16px;font-weight:800!important;font-size:13.5px!important;min-height:44px}.ts-sub:disabled{opacity:.45}
.ts-ov.win{background:linear-gradient(rgba(176,96,20,.72),rgba(80,40,30,.72))}
.ts-endb{background:#fffaf0;border-radius:14px;padding:15px 18px 16px;width:min(100%,400px);text-align:center;color:#3a2622;box-shadow:0 8px 24px rgba(40,18,12,.45)}
.ts-endb h3{margin:0;padding:0;border:0;font-size:22px;font-weight:900;color:#b83222}.win .ts-endb h3{color:#a85d00}#tsStar{font-size:30px;line-height:1.2;color:#e8a21f;letter-spacing:4px}
.ts-endb .r{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0 6px}.ts-endb .r div{background:#f5e8cf;border-radius:9px;padding:6px 2px}.ts-endb .r small{display:block;font-size:11px;font-weight:700}.ts-endb .r b{font-size:22px;line-height:1.25;font-variant-numeric:tabular-nums}
#tsNew{font-size:13px;font-weight:900;color:#b83222}#tsTip{font-size:13.5px;font-weight:600;line-height:1.65;margin:5px 0 12px;text-align:left}.ts-endb .ts-sub{background:none;border-color:#c9b08a;color:#6a4632;margin-top:12px}
.ts-row{display:flex;gap:6px;align-items:center;margin:12px 0 0}.ts-row>span{font-size:12px;font-weight:800;color:var(--ink-2);white-space:nowrap}
.ts-row button,.ts-lb button.z{flex:1;border:1.5px solid var(--line);background:#fff;border-radius:9px;padding:8px 4px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px;line-height:1.3;touch-action:manipulation}
.ts-row button.on,.ts-lb button.z.on{background:#fdf1e0;border-color:#c5301f;color:#9a2f1b}
#tsKids{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}#tsKids button{border:1.5px solid var(--line);background:linear-gradient(#e9d3a8,#dcbd8c 62px,#fff 62px);border-radius:10px;padding:0 3px 8px;font:inherit;cursor:pointer;color:var(--ink);min-width:0;touch-action:manipulation}#tsKids button.on{border-color:#c5301f;box-shadow:0 0 0 2px #c5301f}#tsKids canvas{display:block;margin:-3px auto 0}#tsKids b{display:block;font-size:12.5px;line-height:1.35}#tsKids small{display:block;font-size:11px;color:var(--ink-2);line-height:1.35}
#tsKs{font-size:13px;line-height:1.7;margin:9px 0 0}
#tsBest{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}#tsBest div{background:#f8efdf;border-radius:9px;padding:8px 9px;min-width:0}#tsBest b,#tsBest span,#tsBest small{display:block}#tsBest b{font-size:12px}#tsBest span{font-size:14px;font-weight:900;color:#a8391f;line-height:1.4}#tsBest small{font-size:11px;color:var(--ink-2)}
#tsMap{display:block;width:100%;height:250px;border-radius:12px}
#tsBars{display:grid;gap:6px;margin-top:10px}#tsBars div{display:grid;grid-template-columns:24px 106px 1fr 40px;gap:8px;align-items:center;font-size:12.5px;font-weight:700}#tsBars u,#lbB u{display:block;height:13px;background:#efe4cf;border-radius:4px;overflow:hidden;text-decoration:none}#tsBars u i{display:block;height:100%;background:#cf6a3a}#tsBars em,#lbB em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums}
#tsZ{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}#tsZ div{background:#f1ede6;border-radius:9px;padding:9px 6px;text-align:center;min-width:0}#tsZ div:not(.got) canvas{filter:grayscale(1);opacity:.5}#tsZ div.got{background:#fff3cf;box-shadow:inset 0 0 0 1.5px #e0a83c}#tsZ canvas{display:block;margin:0 auto 4px}#tsZ b{display:block;font-size:12.5px;line-height:1.4}#tsZ small{display:block;font-size:10.8px;line-height:1.45;color:var(--ink-2)}#tsZ small.d{color:#7a4a12;margin-top:3px}
#lbC{display:block;width:100%;height:300px;border-radius:12px;touch-action:pan-y}
#lbB{display:grid;gap:6px;margin-top:9px}#lbB button{display:grid;grid-template-columns:100px 1fr auto;gap:8px;align-items:center;border:1.5px solid var(--line);background:#fff;border-radius:9px;padding:7px 9px;font:inherit;font-size:12.5px;cursor:pointer;color:var(--ink);min-height:44px;text-align:left;touch-action:manipulation}#lbB button.on{border-color:#3a2622;box-shadow:0 0 0 1px #3a2622}#lbB u i{display:block;height:100%;transition:width .2s}#lbB em{font-weight:800;font-size:12px;min-width:44px}
.ts-sl{display:grid;grid-template-columns:104px 1fr 44px;gap:8px;align-items:center;font-size:12.5px;font-weight:800;margin-top:8px}.ts-sl input{width:100%;height:40px;accent-color:#c5301f;touch-action:pan-y}.ts-sl output{text-align:right;font-variant-numeric:tabular-nums;font-size:14px}
#lbO{font-size:14px;line-height:1.75;font-weight:700;margin:11px 0 0;min-height:3.5em}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article .tbl-scroll table{min-width:470px}
.ts-stage [hidden],.panel [hidden]{display:none!important}
.ts-quiz details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0;background:#fff}.ts-quiz summary{cursor:pointer;font-weight:700}.ts-quiz p{margin:8px 0 2px}
@media (min-width:760px){.ts-stage{height:min(76vh,600px)}.ts-start h2{font-size:34px}.ts-start{padding-top:122px}#tsKids{grid-template-columns:repeat(6,minmax(0,1fr))}#tsKs{font-size:14px}.ts-ban{font-size:20px}#lbC,#tsMap{height:380px}#tsZ{grid-template-columns:repeat(5,minmax(0,1fr))}.ts-w span{width:42px;height:42px}#tsCards{width:min(100%,480px)}}
@media (max-width:350px){#tsZ{grid-template-columns:repeat(2,minmax(0,1fr))}.ts-start h2{font-size:22px}}
@media (prefers-reduced-motion:reduce){.ts-ban,.ts-hint{transition:none}.ts-hint svg{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div class="ts-stage" id="tsStage">
      <canvas id="tsC" role="img" aria-label="運動会の校庭。体育の道具の大群から にげる子。画面をなぞった向きへ走ります"></canvas>
      <div class="ts-hud" id="tsHud" hidden>
        <div class="ts-xp"><i id="tsXp"></i><b id="tsLv">Lv1</b></div>
        <div id="tsN" aria-label="片づけた数">0</div><div id="tsTime" aria-label="のこり時間">5:00</div>
        <div class="ts-boss" id="tsBoss" hidden>とび箱大将<u><i id="tsBossB"></i></u></div>
        <div class="ts-w" id="tsW" aria-label="もっているわざ"></div>
      </div>
      <div class="ts-ban" id="tsBan" role="status"></div>
      <div class="ts-hint" id="tsHint" aria-hidden="true"><svg viewBox="0 0 48 48"><path d="M17 26V9a4 4 0 0 1 8 0v13l11 3c3 1 4 3 4 6l-2 9c-1 4-3 6-7 6h-7c-3 0-5-1-7-4L8 30c-2-3 2-6 5-4z" fill="#fff" stroke="#4a2a20" stroke-width="2.5" stroke-linejoin="round"/></svg>指でなぞった向きへ 走る<br>わざは 自動で出ます</div>
      <div class="ts-start" id="tsStart"><h2>運動会の大群から<br>生きのこれ！</h2><button type="button" class="ts-go" id="tsGo">はじめる<small id="tsGoS"></small></button><p>親指1本でOK・1回 約5分</p></div>
      <div class="ts-ov" id="tsPick" hidden><h3>どれを おぼえる？</h3><div id="tsCards"></div><button type="button" class="ts-sub" id="tsRe"></button></div>
      <div class="ts-ov" id="tsPause" hidden><h3>ひとやすみ</h3><button type="button" class="ts-go" id="tsRes">つづける</button><button type="button" class="ts-sub" id="tsQuit">やめて もどる</button></div>
      <div class="ts-ov" id="tsEnd" hidden><div class="ts-endb" aria-live="polite"><h3 id="tsEndT"></h3><div id="tsStar"></div><div class="r"><div><small>にげた時間</small><b id="tsE1"></b></div><div><small>片づけた</small><b id="tsE2"></b></div><div><small>レベル</small><b id="tsE3"></b></div></div><div id="tsNew"></div><p id="tsTip"></p><button type="button" class="ts-go" id="tsAgain">もう1回</button><br><button type="button" class="ts-sub" id="tsBack">道すじを見る・子をかえる</button></div></div>
      <div class="ts-btns" id="tsBtns" hidden>
        <button type="button" id="tsPau" aria-label="ひとやすみ"><svg viewBox="0 0 24 24" fill="#fff"><rect x="6" y="5" width="4.5" height="14" rx="1"/><rect x="13.5" y="5" width="4.5" height="14" rx="1"/></svg></button>
      </div>
    </div>
    <div class="ts-row" role="group" aria-label="むずかしさ"><button type="button" data-lv="e">やさしい</button><button type="button" data-lv="n">ふつう</button><button type="button" data-lv="h">むずかしい</button><button type="button" id="tsSnd" style="flex:0 0 52px" aria-label="音を出す" aria-pressed="false"><svg class="x" style="margin:auto" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor"/><path d="M17 9l5 6M22 9l-5 6"/></svg><svg class="o" style="margin:auto" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor"/><path d="M16.5 9a4 4 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/></svg></button></div>
    <h2 class="ts-h">だれで にげる？</h2>
    <div id="tsKids"></div><p id="tsKs"></p>

    <div id="tsDetail" hidden>
      <h2 class="ts-h">さっきの道すじ（青 → 赤）</h2>
      <canvas id="tsMap" role="img" aria-label="校庭の中を どう走ったかの線"></canvas>
      <p class="ts-note" id="tsHowRun"></p>
      <h2 class="ts-h">どのわざが 片づけた？</h2>
      <div id="tsBars"></div>
    </div>

    <h2 class="ts-h">自己ベスト</h2>
    <div id="tsBest"></div>
    <h2 class="ts-h">合体ずかん <span id="tsZn"></span></h2>
    <div id="tsZ"></div>

    <h2 class="ts-h">実験：逃げ方の数学</h2>
    <p class="ts-note" style="margin:0 0 8px">相手は みんな、あなたの今いる所へ まっすぐ走ってきます。技なし、逃げるだけ。どの逃げ方が いちばん長くもつ？</p>
    <canvas id="lbC" role="img" aria-label="3つの逃げ方の道すじと、追いかけてくる大群を 上から見た絵"></canvas>
    <div id="lbB"></div>
    <div class="ts-sl"><label for="lbN">相手の数</label><input type="range" id="lbN" min="0" max="10" value="4"><output id="lbNv">20</output></div>
    <div class="ts-sl"><label for="lbK">相手の速さ</label><input type="range" id="lbK" min="40" max="120" step="5" value="80"><output id="lbKv">0.80</output></div>
    <div class="ts-sl"><label for="lbW">円の大きさ</label><input type="range" id="lbW" min="3" max="15" value="5"><output id="lbWv">5 m</output></div>
    <p class="ts-note" style="margin:0">速さ 1.00 で あなたと同じ。円は 半径。</p>
    <div class="ts-lb ts-row"><button type="button" class="z on" data-sd="0">四方から</button><button type="button" class="z" data-sd="1">うしろから</button><button type="button" class="z" id="lbR" style="flex:0 0 84px">もう一度</button></div>
    <p id="lbO"></p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で記録をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

WAZA = r"""
// わざの強さ（Lv 1〜5）。数字はすべて このページの設定
CORE_C.XP = l => Math.round(2 + l * 4 + l * l * .46);
CORE_C.W = {
  nawa: { n: 'なわとび', s: '体のまわりを なわが回る', v: l => ({ r: 1.85 + l * .2, dmg: 9 + l * 3.9, w: 5.2 + l * .5, n: l >= 4 ? 2 : 1, kb: 4.5 }), up: ['', '長く・強く', '長く・速く', 'なわが2本に', '長く・強く'] },
  tama: { n: '玉入れ', s: '近い相手へ 玉を投げる', v: l => ({ cd: 1.02 - l * .03, n: 1 + (l + 1 >> 1), dmg: 9.8 + l * 3.1, rad: .74 + l * .05, far: 7.5 }), up: ['', '強く・広く', '投げる玉が1つふえる', '強く・広く', '投げる玉が1つふえる'] },
  baton: { n: 'リレーのバトン', s: '相手から相手へ わたっていく', v: l => ({ cd: 1.62 - l * .07, hop: 3 + l, dmg: 14 + l * 5.8, n: l >= 5 ? 2 : 1 }), up: ['', 'わたる回数 +1', 'わたる回数 +1・強く', 'わたる回数 +1・強く', 'バトンが2本に'] },
  koe: { n: '応援の声', s: '向いている方へ 声の波。おしかえす', v: l => ({ cd: 1.45 - l * .08, r: 4.2 + l * .4, half: .9 + l * .08, dmg: 7.6 + l * 2.7, kb: 8 + l }), up: ['', '遠くまで・強く', '広く・強く', '遠くまで・強く', '広く・強く'] },
  sen: { n: 'ライン引き', s: '走ったあとが白い線に。輪で「かこみ」', v: l => ({ life: 3.4 + l * .45, dmg: 4 + l * 2.2, loop: 34 + l * 26 }), up: ['', '線が長くのこる', 'かこみが強く', '線が長くのこる', 'かこみが強く'] },
  fue: { n: '先生の笛', s: 'まわりを「気をつけ」で止める', v: l => ({ cd: 3.9 - l * .28, r: 3.1 + l * .3, s: 1.3 + l * .17, dmg: 8.5 + l * 5.8 }), up: ['', '広く・長く', '早くふける', '広く・長く', '早くふける'] }
};
"""

CORE = r"""
//CORE ＝ 絵や音を使わない計算だけの部分（同じ種なら同じ結果。自動プレイの勝率も、これだけを回して測る）
const CORE = (() => {
  const TAU = Math.PI * 2, C = __PC__, F = C.F, DT = 1 / 60;
  const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v, dA = (a, b) => { let d = (a - b) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
  const TY = C.TY, WK = ['nawa', 'tama', 'baton', 'koe', 'sen', 'fue'], PK = Object.keys(C.PAS), FU = C.FU;
  const CELL = 1.45, GN = Math.ceil((F * 2 + 8) / CELL), G0 = -F - 4;
  const cel = v => clamp((v - G0) / CELL | 0, 0, GN - 1);

  function make(opt) {
    const R = rng(opt.seed || 1), L = C.LV[opt.lv || 'n'], K = C.KID[opt.kid || 0];
    const g = { t: 0, over: false, win: false, opt, L, K, R, en: [], hc: [], ball: [], wave: [], chalk: [], bat: [], fx: [], ev: [], trail: [], tidy: 0, by: {}, dmgBy: {}, xp: 0, lv: 1, need: C.XP(1), pick: null, w: {}, pas: {}, fu: [], loops: 0, best: 0, tlen: 0, boss: null, bossOut: false, hurtBy: '', path: [], prog: null, pi: -1, reroll: C.REROLL, tick: 0, turn: { ci: 0, st: 0, zi: 0 } };
    g.p = { x: 0, y: 0, vx: 0, vy: 0, fx: 1, fy: 0, hp: 0, mh: 0, inv: 0, ph: 0, touch: 0 };
    const p = g.p; p.mh = p.hp = K.hp; g.w[K.w] = { lv: 1, t: .4, a: 0 }; if (opt.free) g.pas[opt.free] = 3;
    { // プログラム（30秒ごとの出しもの）を毎回ならべかえる
      const mid = ['mat', 'hoop', 'rope', 'box', 'big'], o = [];
      while (mid.length) { const i = R() * mid.length | 0; if (!o.length && (mid[i] === 'big' || mid[i] === 'rope' || mid[i] === 'box')) continue; o.push(mid.splice(i, 1)[0]); }
      g.order = ['ball', ...o, 'mix', 'all', 'boss', 'boss'];
    }
    // ---- 当たり判定の升目（空間の分割） ----
    const head = new Int32Array(GN * GN); let nxt = new Int32Array(1024), bigs = [];
    function build() { head.fill(-1); bigs = []; const E = g.en; if (nxt.length < E.length) nxt = new Int32Array(E.length * 2); for (let i = 0; i < E.length; i++) { const e = E[i]; if (e.r > .8) { bigs.push(e); continue; } const c = cel(e.y) * GN + cel(e.x); nxt[i] = head[c]; head[c] = i; } }
    function near(x, y, r, fn) { const E = g.en, x0 = cel(x - r - .8), x1 = cel(x + r + .8), y0 = cel(y - r - .8), y1 = cel(y + r + .8);
      for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) for (let k = head[j * GN + i]; k >= 0; k = nxt[k]) { const e = E[k]; if (!e || e.dead) continue; const dx = e.x - x, dy = e.y - y, s = r + e.r, d = dx * dx + dy * dy; if (d < s * s) fn(e, dx, dy, Math.sqrt(d)); }
      for (const e of bigs) { if (e.dead) continue; const dx = e.x - x, dy = e.y - y, s = r + e.r, d = dx * dx + dy * dy; if (d < s * s) fn(e, dx, dy, Math.sqrt(d)); } }
    g.near = near;
    const mul = k => (1 + (g.pas.power || 0) * C.PAS.power.v) * (K.b[k] || 1), cd = () => 1 - (g.pas.junbi || 0) * C.PAS.junbi.v, fus = id => g.fu.includes(id), W = k => g.w[k] ? g.w[k].lv : 0;
    const TV = (k, lv) => C.W[k].v(lv || W(k)); g.fus = fus; g.TV = TV;

    let id = 1;
    function add(k, x, y, o) { const T = TY[k], late = 1 + Math.max(0, g.t - 60) / 240 * L.grow; const e = Object.assign({ k, id: id++, x, y, vx: 0, vy: 0, r: T.r, m: T.m, hp: T.hp * L.hp * late, sp: T.sp * L.sp * (.92 + R() * .16), d: T.d, stop: 0, slow: 0, hit: 0, ph: R() * TAU, z: 0, v: R() * 2 | 0, a: 0, wv: 0, ck: 0, cs: 0, dead: false, born: g.t }, o || {}); e.mh = e.hp; g.en.push(e); return e; }
    function ring(d) { for (let i = 0; i < 14; i++) { const a = R() * TAU, x = p.x + Math.cos(a) * d, y = p.y + Math.sin(a) * d; if (Math.abs(x) < F && Math.abs(y) < F) return [x, y, a]; } const a = R() * TAU; return [clamp(p.x + Math.cos(a) * d, -F, F), clamp(p.y + Math.sin(a) * d, -F, F), a]; }
    function hurt(e, dmg, src, kx, ky) { if (e.own) e = e.own; if (e.dead) return; if (e.k === 'boss' && e.z > .8) return; if (e.stop > 0) dmg *= C.STOPX; g.dmgBy[src] = (g.dmgBy[src] || 0) + Math.min(dmg, e.hp); e.hp -= dmg; e.hit = .16; if (kx || ky) { const q = 1 / Math.sqrt(e.m); e.vx += kx * q; e.vy += ky * q; } if (e.hp <= 0) out(e, src); else if (e.k === 'boss') { const n = Math.ceil(e.hp / e.mh * 8); if (n < e.tier) { e.tier = n; g.ev.push(['tier', e.x, e.y, n]); drop(e.x + R() * 2 - 1, e.y + 2, 4); } } }
    function out(e, src) { e.dead = true; if (e.k !== 'seg') { g.tidy++; g.by[e.k] = (g.by[e.k] || 0) + 1; g.ev.push(['tidy', e.x, e.y, e.k, e.v, src]); }
      if (e.k === 'rope') for (const s of e.segs) { s.dead = true; g.ev.push(['tidy', s.x, s.y, 'seg', 0, src]); }
      if (e.k === 'boss') { g.bossOut = true; g.boss = null; g.ev.push(['bossout', e.x, e.y]); end(true); return; }
      const T = TY[e.k]; if (T.xp) { let n = T.xp; while (n > 0) { const q = n >= 5 ? 5 : 1; drop(e.x + (R() - .5) * e.r * 1.6, e.y + (R() - .5) * e.r * 1.6, q); n -= q; } }
      if ((e.k === 'box' || e.k === 'big' || e.k === 'rope') && R() < C.DROP) g.hc.push({ x: e.x, y: e.y, v: 0, k: R() < .7 ? 'mizu' : 'atsu', t: g.t, got: 0 }); }
    function drop(x, y, v) { x = clamp(x, -F, F); y = clamp(y, -F, F); if (g.hc.length > 150) { let b = null, m = 9e9; for (const h of g.hc) if (h.k === 'h' && !h.got) { const d = (h.x - x) ** 2 + (h.y - y) ** 2; if (d < m) { m = d; b = h; } } if (b) { b.v += v; return; } } g.hc.push({ x, y, v, k: 'h', t: g.t, got: 0, c: R() * 2 | 0 }); }
    function end(win) { if (g.over) return; g.over = true; g.win = win; g.ev.push([win ? 'win' : 'lose', p.x, p.y]); }

    // ---- 出てくる道具 ----
    let sp = { n: 0, h: 2, r: 4, b: 3, x: 3, bg: 0 };
    function spawn() {
      const pi = Math.min(9, g.t / 30 | 0), k = g.order[pi]; if (pi !== g.pi) { g.pi = pi; if (pi < 9) g.ev.push(['prog', pi, 0, k]); sp.h = 1.5; sp.r = 1; sp.x = 1; sp.b = 1; }
      const lim = Math.min(C.CAP, L.cap), m = g.t / 60;
      sp.n -= DT; if (sp.n <= 0) { sp.n = .5; let n = (C.SP[0] + C.SP[1] * m + C.SP[2] * m * m) * .5 * L.nu; if (k === 'ball' || k === 'all') n *= 1.35; if (k === 'boss') n *= C.BSP; n = Math.floor(n + R()); while (n-- > 0 && g.en.length < lim) { const q = ring(12.5 + R() * 3), mat = g.t > 25 && R() < (k === 'mat' ? .55 : .16 + m * .03); add(mat ? 'mat' : 'ball', q[0], q[1]); } }
      const on = t => k === t || k === 'all';
      if (on('hoop') || (k === 'mix' && m > 1.5)) { sp.h -= DT; if (sp.h <= 0) { sp.h = (k === 'hoop' ? 2.6 : 4.5) / L.nuu; const q = ring(13), a = Math.atan2(p.y - q[1], p.x - q[0]), n = 3 + (m > 2 ? 2 : 0), ox = -Math.sin(a), oy = Math.cos(a); for (let i = 0; i < n; i++) { const w = (i - (n - 1) / 2) * 1.5; add('hoop', q[0] + ox * w, q[1] + oy * w, { a, v: i % 3 }); } } }
      if (on('box') || k === 'mix') { sp.x -= DT; if (sp.x <= 0 && g.en.length < lim + 20) { sp.x = (k === 'box' ? 2.4 : 4.6) / L.nuu; const q = ring(12.5); add('box', q[0], q[1]); } }
      if (on('big') || k === 'mix') { sp.b -= DT; if (sp.b <= 0) { sp.b = (k === 'big' ? 5 : 9) / L.nuu; const q = ring(14), a = Math.atan2(p.y - q[1], p.x - q[0]); const e = add('big', q[0], q[1], { a, vx: Math.cos(a) * 3, vy: Math.sin(a) * 3 }); g.ev.push(['goro', e.x, e.y]); } }
      if (on('rope')) { sp.r -= DT; if (sp.r <= 0 && g.en.filter(e => e.k === 'rope').length < 3) { sp.r = (k === 'rope' ? 9 : 16) / L.nuu; const q = ring(11), e = add('rope', q[0], q[1], { a: q[2], rad: 9, dir: R() < .5 ? -1 : 1, segs: [], tr: [] }); for (let i = 1; i <= 11; i++) e.segs.push(add('seg', q[0], q[1], { own: e, ix: i })); } }
      if (k === 'boss' && !g.boss && !g.bossOut) { const q = ring(10); g.boss = add('boss', q[0], q[1], { st: 'walk', tm: 2, tier: 8, z: 14, vz: 0, hp: TY.boss.hp * L.bhp }); g.boss.mh = g.boss.hp; g.boss.st = 'fall'; g.boss.tx = q[0]; g.boss.ty = q[1]; g.ev.push(['boss', q[0], q[1]]); }
    }
    function bossStep(e) { // とびばこ大将：歩く → かげが出てジャンプ → 玉をふき出す
      const f = (1 + (8 - e.tier) * .05) * L.bs; e.tm -= DT * f; const dx = p.x - e.x, dy = p.y - e.y, d = Math.hypot(dx, dy) || 1;
      if (e.st === 'fall') { e.vz -= 30 * DT; e.z += e.vz * DT; if (e.z <= 0) { land(e); } return; }
      if (e.stop > 0) { e.stop -= DT * 3; e.vx *= .9; e.vy *= .9; return; }
      if (e.st === 'walk') { const s = e.sp * (.6 + .8 * Math.abs(Math.sin(e.ph += DT * 5 * f))); e.vx += (dx / d * s - e.vx) * 4 * DT; e.vy += (dy / d * s - e.vy) * 4 * DT; e.z = Math.abs(Math.sin(e.ph)) * .25; if (e.tm <= 0) { e.nx = e.nx === 'jump' ? 'spit' : 'jump'; e.st = e.nx === 'jump' ? 'aim' : 'open'; e.tm = e.nx === 'jump' ? 1.15 : .7; e.z = 0; if (e.st === 'aim') { const q = Math.min(1, 9 / d); e.tx = clamp(e.x + dx * q, -F + 2, F - 2); e.ty = clamp(e.y + dy * q, -F + 2, F - 2); g.ev.push(['aim', e.tx, e.ty]); } } }
      else if (e.st === 'aim') { e.vx = e.vy = 0; if (e.tm <= 0) { e.st = 'air'; e.at = 0; e.x0 = e.x; e.y0 = e.y; g.ev.push(['jump', e.x, e.y]); } }
      else if (e.st === 'air') { e.at += DT / .8; const u = Math.min(1, e.at); e.x = e.x0 + (e.tx - e.x0) * u; e.y = e.y0 + (e.ty - e.y0) * u; e.z = 4 * 4.2 * u * (1 - u); if (u >= 1) land(e); }
      else if (e.st === 'open') { e.vx = e.vy = 0; if (e.tm <= 0) { e.st = 'walk'; e.tm = 2.4; const n = 8 + (8 - e.tier); for (let i = 0; i < n && g.en.length < C.CAP + 30; i++) { const a = i / n * TAU + R() * .3; add('ball', e.x + Math.cos(a) * 2.2, e.y + Math.sin(a) * 2.2, { vx: Math.cos(a) * 9, vy: Math.sin(a) * 9, stop: 0, sh: .9 }); } g.ev.push(['spit', e.x, e.y]); } }
    }
    function land(e) { e.z = 0; e.vz = 0; e.st = 'walk'; e.tm = 2.6; g.ev.push(['stomp', e.x, e.y]); const d = Math.hypot(p.x - e.x, p.y - e.y); if (d < C.STOMP) harm(e, 1.25, p.x - e.x, p.y - e.y); near(e.x, e.y, C.STOMP + 1, (q, dx, dy, dd) => { if (q !== e && q.k !== 'seg' && q.k !== 'big' && dd > .01) { q.vx += dx / dd * 9; q.vy += dy / dd * 9; } }); }
    function harm(e, k, dx, dy) { if (p.inv > 0 || g.over) return; const b = g.pas.boshi || 0, dmg = Math.max(1, e.d * L.d * k * (1 - b * C.PAS.boshi.v)); p.hp -= dmg; p.inv = C.INV; g.hurtBy = e.k === 'seg' ? 'rope' : e.k; const d = Math.hypot(dx, dy) || 1; p.vx += dx / d * 5; p.vy += dy / d * 5; g.ev.push(['hurt', p.x, p.y, dmg]); if (p.hp <= 0) { p.hp = 0; end(false); } }

    // ---- 自動で出る わざ ----
    function wave(x, y, a, half, R1, dmg, kb, src) { g.wave.push({ x, y, a, half, R: R1, r: .3, dmg, kb, src, id: id++ }); g.ev.push(['koe', x, y, half]); }
    function stopAt(e, s) { if (e.own) e = e.own; if (e.k === 'boss') { if (e.st === 'walk' && !(e.ns > g.t)) { e.stop = s; e.ns = g.t + 6; } return; } if (e.k === 'big') s *= .5; if (s > e.stop) e.stop = s; }
    function throwTo(x0, y0, x, y, src, small) { const v = TV('tama', W('tama') || 1); g.ball.push({ x0, y0, x1: x, y1: y, t: 0, T: small ? .3 : .42, dmg: v.dmg * mul('tama') * (small || 1), rad: v.rad * (fus('TV') ? 1.2 : 1) * (small ? .8 : 1), src, c: R() * 2 | 0 }); }
    function chalk(x, y, life, src, ring) { g.chalk.push({ x, y, t: life, T: life, src, ring }); }
    function weapons() {
      const w = g.w, q = cd();
      if (w.nawa) { const o = w.nawa, v = TV('nawa'), a0 = o.a, rot = v.w / q; o.a += rot * DT; const r = v.r * (K.area || 1); o.r = r; const n = v.n, dA_ = rot * DT;
        near(p.x, p.y, r, (e, dx, dy, d) => { if (d - e.r > r) return; const a = Math.atan2(dy, dx); for (let i = 0; i < n; i++) { const u = (((a - a0 - i * TAU / n) % TAU) + TAU) % TAU; if (u < dA_) { hurt(e, v.dmg * mul('nawa'), 'nawa', dx / (d || 1) * v.kb, dy / (d || 1) * v.kb); break; } } });
        const h0 = Math.floor(a0 / TAU * 1), h1 = Math.floor(o.a / TAU * 1);
        if (h1 > h0) { g.ev.push(['nawa', p.x, p.y]); if (fus('NV')) wave(p.x, p.y, 0, Math.PI, r + 2.2, TV('koe').dmg * mul('koe') * .42, 4.5, 'koe'); if (fus('NT')) for (let i = 0; i < 6; i++) { const a = i / 6 * TAU + R(); const q = r + .6 + R() * 1.8; throwTo(p.x, p.y, p.x + Math.cos(a) * q, p.y + Math.sin(a) * q, 'tama', 1.6); } }
        if (fus('NL')) { o.l = (o.l || 0) - DT; if (o.l <= 0) { o.l = 1.9; const m = 20; for (let i = 0; i < m; i++) chalk(p.x + Math.cos(i / m * TAU) * r, p.y + Math.sin(i / m * TAU) * r, 2.8, 'sen', 1); } } }
      if (w.tama) { const o = w.tama, v = TV('tama'); o.t -= DT / q; if (o.t <= 0) { const T = []; near(p.x, p.y, v.far, (e, dx, dy, d) => { if (e.k !== 'seg' || e.ix % 4 === 0) T.push([d + R() * 1.5, e]); }); if (T.length) { o.t = v.cd; T.sort((a, b) => a[0] - b[0]); for (let i = 0; i < v.n; i++) { const e = T[Math.min(T.length - 1, i * 2)][1], ex = i < T.length ? 0 : (R() - .5) * 2; throwTo(p.x, p.y, e.x + e.vx * .35 + ex, e.y + e.vy * .35 + ex, 'tama'); } g.ev.push(['nage', p.x, p.y]); } else o.t = .15; } }
      if (w.baton) { const o = w.baton, v = TV('baton'); o.t -= DT / q; if (o.t <= 0) { let m = 0; for (; m < v.n; m++) { const e = pickT(p.x, p.y, 8, null, m); if (!e) break; g.bat.push({ x: p.x, y: p.y, e, hops: v.hop + (fus('BW') ? 4 : 0), hit: new Set(), dmg: v.dmg * mul('baton'), back: false, a: 0, l: 0 }); } o.t = m ? v.cd : .2; if (m) g.ev.push(['bat', p.x, p.y]); } }
      if (w.koe) { const o = w.koe, v = TV('koe'); o.t -= DT / q; if (o.t <= 0) { o.t = v.cd; wave(p.x, p.y, Math.atan2(p.fy, p.fx), v.half, v.r * (K.koe || 1), v.dmg * mul('koe'), v.kb, 'koe'); } }
      if (w.fue) { const o = w.fue, v = TV('fue'); o.t -= DT / q; if (o.t <= 0) { o.t = v.cd; near(p.x, p.y, v.r, e => { stopAt(e, v.s); hurt(e, v.dmg * mul('fue'), 'fue'); }); g.ev.push(['fue', p.x, p.y, v.r]); if (fus('VW')) wave(p.x, p.y, 0, Math.PI, v.r + 1.2, TV('koe').dmg * mul('koe') * .5, 5, 'koe'); } }
      // 線：歩いたあとが白い線になる。自分の線とまじわると「かこみ」
      const s = p.x, u = p.y, T = g.trail, last = T[T.length - 1];
      if (w.sen) { const v = TV('sen'); if (!last || Math.hypot(last.x - s, last.y - u) > .28) { const n = { x: s, y: u, t: g.t }; let cut = -1;
          if (last) { const gap = fus('LW') ? 1.15 : .42; for (let i = 0; i < T.length - 14; i++) { const a = T[i]; if ((a.x - s) ** 2 + (a.y - u) ** 2 < gap * gap) { cut = i; break; } } }
          T.push(n); chalk(s, u, v.life, 'sen', 0);
          if (cut >= 0) { const P = T.slice(cut); let A = 0, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; P.forEach((a, i) => { const b = P[(i + 1) % P.length]; A += a.x * b.y - b.x * a.y; x0 = Math.min(x0, a.x); x1 = Math.max(x1, a.x); y0 = Math.min(y0, a.y); y1 = Math.max(y1, a.y); }); A = Math.abs(A / 2);
            if (A > 2.2) { let c = 0; const hitL = []; near((x0 + x1) / 2, (y0 + y1) / 2, Math.hypot(x1 - x0, y1 - y0) / 2, e => { if (inside(P, e.x, e.y)) hitL.push(e); }); const seen = new Set(); for (const e of hitL) { const o = e.own || e; if (seen.has(o)) continue; seen.add(o); const b4 = g.tidy; hurt(e, v.loop * mul('sen') * (fus('LW') ? 2 : 1), 'sen'); c += g.tidy - b4; } g.loops++; g.best = Math.max(g.best, c); g.ev.push(['loop', s, u, c, P.map(a => [a.x, a.y]), A]); g.trail = [n]; } } }
        while (g.trail.length && g.t - g.trail[0].t > v.life) g.trail.shift(); }
      // チョークの線にふれた相手
      if (g.tick % 12 === 0 && g.chalk.length) { const v = TV('sen', W('sen') || 1), dm = v.dmg * mul('sen'); for (const c of g.chalk) near(c.x, c.y, .22, e => { if (e.ck === g.tick) return; e.ck = g.tick; e.slow = .35; hurt(e, dm * (fus('LW') ? 2.4 : 1), 'sen'); if (fus('LW') && g.t > e.cs) { e.cs = g.t + 1.6; stopAt(e, 1.3); } }); }
    }
    function inside(P, x, y) { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) c = !c; } return c; }
    function pickT(x, y, r, hit, skip) { let b = null, m = 1e9; const L_ = []; near(x, y, r, (e, dx, dy, d) => { const o = e.own || e; if (hit && hit.has(o)) return; if (skip) L_.push([d, e]); else if (d < m) { m = d; b = e; } }); if (skip) { L_.sort((a, b) => a[0] - b[0]); return L_[Math.min(L_.length - 1, skip * 3)]?.[1]; } return b; }
    function shots() {
      for (const b of g.ball) { b.t += DT / b.T; if (b.t >= 1) { b.dead = true; let any = false; near(b.x1, b.y1, b.rad, (e, dx, dy, d) => { any = true; const k = fus('TV') ? 5 : 1.5; hurt(e, b.dmg, b.src, dx / (d || 1) * k, dy / (d || 1) * k); }); g.ev.push(['pon', b.x1, b.y1, b.rad, any, fus('TV')]); } }
      g.ball = g.ball.filter(b => !b.dead);
      for (const w of g.wave) { const r0 = w.r; w.r += 13 * DT; near(w.x, w.y, w.r, (e, dx, dy, d) => { if (e.wv === w.id || d + e.r < r0 - .3) return; if (w.half < 3 && Math.abs(dA(Math.atan2(dy, dx), w.a)) > w.half + .1) return; e.wv = w.id; hurt(e, w.dmg, w.src, dx / (d || 1) * w.kb, dy / (d || 1) * w.kb); }); if (w.r >= w.R) w.dead = true; }
      g.wave = g.wave.filter(w => !w.dead);
      for (const c of g.chalk) c.t -= DT; if (g.tick % 10 === 0) g.chalk = g.chalk.filter(c => c.t > 0);
      for (const b of g.bat) { b.a += 22 * DT; let tx, ty; if (b.back) { tx = p.x; ty = p.y; } else { if (!b.e || b.e.dead) { b.e = pickT(b.x, b.y, 5, b.hit); if (!b.e) { b.back = true; continue; } } tx = b.e.x; ty = b.e.y; }
        const dx = tx - b.x, dy = ty - b.y, d = Math.hypot(dx, dy), s = 13.5 * DT; b.fx = dx; b.fy = dy; if (fus('BL')) { b.l += s; if (b.l > .38) { b.l = 0; chalk(b.x, b.y, 2.7, 'sen', 1); } }
        if (d <= s + .15) { if (b.back) { b.dead = true; continue; } const e = b.e, o = e.own || e; b.x = tx; b.y = ty; b.hit.add(o); hurt(e, b.dmg, 'baton', dx / (d || 1) * 2, dy / (d || 1) * 2); if (fus('BW')) stopAt(e, 1.8); g.ev.push(['hand', b.x, b.y]); if (fus('TB')) for (let i = 0; i < 2; i++) { const a = R() * TAU, r = .8 + R() * 1.2; throwTo(b.x, b.y, b.x + Math.cos(a) * r, b.y + Math.sin(a) * r, 'tama', .95); } b.hops--; b.e = b.hops > 0 ? pickT(b.x, b.y, 5, b.hit) : null; if (!b.e) b.back = true; }
        else { b.x += dx / d * s; b.y += dy / d * s; } }
      g.bat = g.bat.filter(b => !b.dead);
    }

    // ---- 大群のうごき ----
    function crowd() {
      const E = g.en;
      for (const e of E) { if (e.dead) continue; if (e.hit > 0) e.hit -= DT; if (e.k === 'boss') { bossStep(e); e.x += e.vx * DT; e.y += e.vy * DT; continue; } if (e.k === 'seg') continue;
        const dx = p.x - e.x, dy = p.y - e.y, d = Math.hypot(dx, dy) || 1; let sp = e.sp; if (e.slow > 0) { e.slow -= DT; sp *= .5; }
        if (e.stop > 0) { e.stop -= DT; e.vx *= .86; e.vy *= .86; e.x += e.vx * DT; e.y += e.vy * DT; continue; }
        if (e.k === 'hoop') { e.vx += (Math.cos(e.a) * sp - e.vx) * 5 * DT; e.vy += (Math.sin(e.a) * sp - e.vy) * 5 * DT; e.ph += sp * DT / .5; if (d > 17 || Math.abs(e.x) > F + 1 || Math.abs(e.y) > F + 1) e.dead = true; }
        else if (e.k === 'big') { const v = Math.hypot(e.vx, e.vy) || 1, a = Math.atan2(e.vy, e.vx), w = Math.atan2(dy, dx), tr = clamp(dA(w, a), -.85 * DT, .85 * DT), nv = v + (sp - v) * 1.5 * DT; e.vx = Math.cos(a + tr) * nv; e.vy = Math.sin(a + tr) * nv; e.ph += nv * DT / e.r; if (Math.abs(e.x) > F - 1 && e.x * e.vx > 0) { e.vx *= -.8; g.ev.push(['bang', e.x, e.y]); } if (Math.abs(e.y) > F - 1 && e.y * e.vy > 0) { e.vy *= -.8; g.ev.push(['bang', e.x, e.y]); } }
        else if (e.k === 'rope') { e.a += e.dir * sp / Math.max(e.rad, 2) * DT; e.rad = Math.max(2.6, e.rad - .55 * DT); if (e.rad <= 2.7 && !e.go) e.go = g.t; if (e.go && g.t - e.go > 2.5) { e.rad = 9; e.go = 0; } const tx = p.x + Math.cos(e.a) * e.rad, ty = p.y + Math.sin(e.a) * e.rad, hx = tx - e.x, hy = ty - e.y, h = Math.hypot(hx, hy) || 1, s = Math.min(sp * 1.15, h * 6); e.vx += (hx / h * s - e.vx) * 7 * DT; e.vy += (hy / h * s - e.vy) * 7 * DT; }
        else if (e.k === 'box') { e.ph += DT * 5.2; const u = Math.sin(e.ph), up = Math.max(0, u); e.z = up * .7; const s = up > 0 ? sp * 2.2 : 0; e.vx += (dx / d * s - e.vx) * 9 * DT; e.vy += (dy / d * s - e.vy) * 9 * DT; if (u < 0 && e.pu >= 0) g.ev.push(['don', e.x, e.y]); e.pu = u; }
        else if (e.sh > 0) { e.sh -= DT; e.vx *= .97; e.vy *= .97; }
        else { const ac = e.k === 'ball' ? 4.5 : 3; e.ph += DT * (e.k === 'ball' ? 7 : 6) * (.7 + sp * .2); const s = e.k === 'mat' ? sp * (.55 + .9 * Math.max(0, Math.sin(e.ph))) : sp; e.vx += (dx / d * s - e.vx) * ac * DT; e.vy += (dy / d * s - e.vy) * ac * DT; }
        e.x += e.vx * DT; e.y += e.vy * DT;
        if (d > 20 && (e.k === 'ball' || e.k === 'mat' || e.k === 'box')) { const q = ring(13); e.x = q[0]; e.y = q[1]; }
        if (e.k === 'rope') { const T = e.tr; T.unshift([e.x, e.y]); if (T.length > 120) T.pop(); let acc = 0, j = 0; for (const s of e.segs) { const want = s.ix * .62; while (j < T.length - 1 && acc < want) { acc += Math.hypot(T[j + 1][0] - T[j][0], T[j + 1][1] - T[j][1]); j++; } s.x = T[j][0]; s.y = T[j][1]; } } }
      build();
      g.chk = 0; // 押し合い：となりの升目だけを見て、重なりを重さの割合で分ける
      for (let i = 0; i < E.length; i++) { const a = E[i]; if (a.dead || a.r > .8 || a.k === 'seg' || a.k === 'rope' || a.k === 'hoop') continue; const ci = cel(a.x), cj = cel(a.y);
        for (let q = 0; q < 5; q++) { const x = ci + (q === 0 ? 0 : q === 1 ? 1 : q - 3), y = cj + (q < 2 ? 0 : 1); if (x < 0 || x >= GN || y >= GN) continue; for (let k = head[y * GN + x]; k >= 0; k = nxt[k]) { if (q === 0 && k <= i) continue; g.chk++; const b = E[k]; if (b.dead || b.k === 'seg' || b.k === 'rope' || b.k === 'hoop') continue; const dx = b.x - a.x, dy = b.y - a.y, s = a.r + b.r, d2 = dx * dx + dy * dy; if (d2 >= s * s) continue; const d = Math.sqrt(d2) || .01, o = (s - d) * .42 / d, w = b.m / (a.m + b.m); a.x -= dx * o * w; a.y -= dy * o * w; b.x += dx * o * (1 - w); b.y += dy * o * (1 - w); } } }
      for (const a of bigs) if (!(a.z > .8)) near(a.x, a.y, a.r, (b, dx, dy, d) => { if (b === a || b.k === 'seg' || b.k === 'rope' || b.k === 'hoop') return; const o = (a.r + b.r - d) * .6 / (d || .01), w = a.m / (a.m + b.m); b.x += dx * o * w; b.y += dy * o * w; if (b.r > .8) { a.x -= dx * o * (1 - w); a.y -= dy * o * (1 - w); } else if (a.k === 'big' && o > .05) { b.vx += dx / (d || .01) * 1.6; b.vy += dy / (d || .01) * 1.6; b.hit = Math.max(b.hit, .08); } });
    }
    g.step = (ix, iy) => {
      if (g.over || g.pick) return; g.t += DT; g.tick++;
      const m = Math.hypot(ix, iy), sp = C.SPEED * K.sp * (1 + (g.pas.kutsu || 0) * C.PAS.kutsu.v) * (p.touch > 0 ? .8 : 1); if (m > 1) { ix /= m; iy /= m; } p.touch -= DT;
      p.vx += (ix * sp - p.vx) * 14 * DT; p.vy += (iy * sp - p.vy) * 14 * DT; if (m > .15) { const k = Math.min(1, 14 * DT), a = Math.atan2(p.fy, p.fx) + dA(Math.atan2(iy, ix), Math.atan2(p.fy, p.fx)) * k; p.fx = Math.cos(a); p.fy = Math.sin(a); }
      p.x = clamp(p.x + p.vx * DT, -F, F); p.y = clamp(p.y + p.vy * DT, -F, F); p.ph += Math.hypot(p.vx, p.vy) * DT; if (p.inv > 0) p.inv -= DT;
      if (g.pas.suitou) p.hp = Math.min(p.mh, p.hp + g.pas.suitou * C.PAS.suitou.v * DT);
      if (g.tick % 12 === 0) { const P = g.path, l = P[P.length - 1]; P.push([p.x, p.y]); if (P.length > 6) { const a = P[P.length - 6], b = P[P.length - 4], q = P[P.length - 1], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(q[0] - b[0], q[1] - b[1]); if (l1 > .5 && l2 > .5) { const t = dA(Math.atan2(q[1] - b[1], q[0] - b[0]), Math.atan2(b[1] - a[1], b[0] - a[0])), A = Math.abs(t); if (A < .16) g.turn.st++; else if (t * (g.lt || 0) > 0 && A < 1.5) g.turn.ci++; else g.turn.zi++; g.lt = t; } } }
      spawn(); crowd(); weapons(); shots();
      near(p.x, p.y, C.PR, (e, dx, dy, d) => { if (e.z > .9 || (e.k === 'boss' && e.st === 'fall')) return; const o = (C.PR + e.r - d) / (d || .01); if (e.k !== 'seg' && e.k !== 'rope' && e.k !== 'hoop') { if (e.m < 60) { e.x += dx * o * .8; e.y += dy * o * .8; } if (e.m > 5) { p.x -= dx * o * .4; p.y -= dy * o * .4; } } if (e.stop > 0) return; p.touch = .12; harm(e, 1, -dx, -dy); });
      const pr = C.PICK * (1 + (g.pas.nakama || 0) * C.PAS.nakama.v); let all = false;
      for (const h of g.hc) { const dx = p.x - h.x, dy = p.y - h.y, d = Math.hypot(dx, dy); if (h.got) { const s = Math.min(d, (9 + (g.t - h.got) * 26) * DT); h.x += dx / (d || 1) * s; h.y += dy / (d || 1) * s; if (d < .45) { h.dead = true; if (h.k === 'h') { g.xp += h.v * (1 + (g.pas.nakama || 0) * .01); g.ev.push(['got', p.x, p.y, h.v]); } else if (h.k === 'mizu') { p.hp = Math.min(p.mh, p.hp + 22); g.ev.push(['mizu', p.x, p.y]); } else { all = true; g.ev.push(['atsu', p.x, p.y]); } } } else if (d < (h.k === 'h' ? pr : 1.1)) h.got = g.t; }
      if (all) for (const h of g.hc) if (h.k === 'h' && !h.got) h.got = g.t; g.hc = g.hc.filter(h => !h.dead);
      if (g.tick % 2 === 0) g.en = g.en.filter(e => !e.dead);
      if (g.xp >= g.need && !g.over) { g.xp -= g.need; g.lv++; g.need = C.XP(g.lv); offer(); }
      if (g.t >= C.TIME) end(true);
    };
    // ---- 3まいのカード ----
    function pool() { const o = [], own = WK.filter(W); for (const k of own) if (W(k) < 5) o.push(['w', k, 1.25]); if (own.length < C.SLOT) for (const k of WK) if (!W(k)) { const pr = own.some(a => FU.some(f => f.p.includes(a) && f.p.includes(k))); o.push(['w', k, pr ? 1 : .7]); } for (const k of PK) if ((g.pas[k] || 0) < 3) o.push(['p', k, .62]); return o; }
    g.fuReady = () => FU.filter(f => W(f.p[0]) >= 3 && W(f.p[1]) >= 3 && !g.fu.some(a => { const z = FU.find(q => q.id === a); return z.p.includes(f.p[0]) || z.p.includes(f.p[1]); }));
    function offer(prev) { const o = pool(), c = []; const f = g.fuReady(); for (const q of f.slice(0, 2)) c.push(['f', q.id]); while (c.length < 3 && o.length) { let s = 0; const ok = o.filter(q => !(prev && o.length > 5 && prev.some(z => z[1] === q[1]))); const S = ok.length ? ok : o; for (const q of S) s += q[2]; let r = R() * s, i = 0; while ((r -= S[i][2]) > 0 && i < S.length - 1) i++; c.push(S[i].slice(0, 2)); o.splice(o.indexOf(S[i]), 1); } if (!c.length) { p.hp = Math.min(p.mh, p.hp + 15); return; } g.pick = c; g.ev.push(['lv', p.x, p.y]); }
    g.again = () => { if (g.pick && g.reroll > 0) { g.reroll--; offer(g.pick); } };
    g.choose = i => { const c = g.pick && g.pick[i]; if (!c) return null; g.pick = null; if (c[0] === 'w') { if (g.w[c[1]]) g.w[c[1]].lv++; else g.w[c[1]] = { lv: 1, t: .3, a: 0 }; } else if (c[0] === 'p') { g.pas[c[1]] = (g.pas[c[1]] || 0) + 1; if (c[1] === 'boshi') { p.mh += 10; p.hp += 10; } } else { g.fu.push(c[1]); g.ev.push(['fuse', p.x, p.y, c[1]]); } p.inv = Math.max(p.inv, .8); return c; };
    for (let i = 0; i < 9; i++) { const q = ring(7.5 + R() * 2.5); add('ball', q[0], q[1]); }
    g._add = add; build(); return g;
  }

  // ---- 自動プレイ：0=動かない 1=はじめての人 2=慣れた人 ----
  function bot(kind, seed, plan) {
    const R = rng(seed * 7 + 3), BP = Object.assign({ g: 2.6, s: .15, k: .4, see: 4.5, c: .8 }, plan && plan.bp); if (plan && !plan.w) plan = null; let nt = 0, a = 0, go = 1, ox = 0, oy = 0;
    return { move(g) { if (kind === 0) return [0, 0]; if (g.t >= nt) { nt = g.t + (kind === 1 ? .38 : .1); const p = g.p, see = kind === 1 ? 3.6 : BP.see, S = [], sp = C.SPEED; g.near(p.x, p.y, see, (e, dx, dy, d) => { if (e.stop < .4) S.push([e.x, e.y, e.vx, e.vy, e.r, e.k === 'big' || e.k === 'boss' ? 2.5 : e.k === 'box' ? 1.5 : 1]); });
          let hx = 0, hy = 0, hm = 1e9; for (const h of g.hc) { const d = (kind === 1 ? 0 : BP.c * S.filter(q => (q[0] - h.x) ** 2 + (q[1] - h.y) ** 2 < 1.7).length) + Math.hypot(h.x - p.x, h.y - p.y) / (h.k === 'h' ? 1 + h.v * .15 : 2.5) + (ox * (h.x - p.x) + oy * (h.y - p.y) < 0 ? 1 : 0); if (d < hm && d < 11) { hm = d; hx = h.x; hy = h.y; } }
          const B = g.boss, n = kind === 1 ? 8 : 16; let best = 1e9, ba = 0; for (let i = 0; i <= n; i++) { const st = i === n, th = i / n * TAU, ux = st ? 0 : Math.cos(th), uy = st ? 0 : Math.sin(th); let c = st ? .35 : 0;
            for (const T of kind === 1 ? [.45] : [.15, .35, .65, 1]) { const x = p.x + ux * sp * T, y = p.y + uy * sp * T; if (kind === 2) { for (const s of S) { const ex = x - s[0], ey = y - s[1], el = Math.hypot(ex, ey) || 1, v = Math.min(Math.hypot(s[2], s[3]), el / T), lin = s[5] > 2, d = lin ? Math.hypot(s[0] + s[2] * T - x, s[1] + s[3] * T - y) - s[4] - .35 : el - v * T - s[4] - .35; if (d < .06) c += (T < .2 ? 7 : T < .5 ? 4 : 1.6) * s[5] * BP.k; else if (d < 1) c += (1 - d) * BP.s * s[5]; } } else for (const s of S) { const f = kind === 1 ? .5 : 1, d = Math.hypot(s[0] + s[2] * T * f - x, s[1] + s[3] * T * f - y) - s[4] - .35; if (d < 1.6) c += (d < .1 ? 6 : (1.6 - d) * 1.3) * s[5] * (T < .3 ? 1.6 : 1); } if (Math.abs(x) > F - 2.5) c += (Math.abs(x) - F + 2.5) * 1.5; if (Math.abs(y) > F - 2.5) c += (Math.abs(y) - F + 2.5) * 1.5; if (B && (B.st === 'aim' || B.st === 'air')) { const d = Math.hypot(x - B.tx, y - B.ty); if (d < C.STOMP + .6) c += (C.STOMP + .6 - d) * 5; } }
            if (hm < 1e9) c -= (kind === 1 ? .95 : BP.g) * (ux * (hx - p.x) + uy * (hy - p.y)) / (Math.hypot(hx - p.x, hy - p.y) || 1); c -= .3 * (ux * ox + uy * oy); c += R() * (kind === 1 ? 1.1 : .1); if (c < best) { best = c; ba = st ? null : th; } } ox = ba === null ? 0 : Math.cos(ba); oy = ba === null ? 0 : Math.sin(ba); } return [ox, oy]; },
      pick(g) { const c = g.pick; if (plan) { const f = c.findIndex(q => q[0] === 'f' && plan.fu.includes(q[1])); if (f >= 0) return f; const w = c.map((q, i) => [q[0] === 'w' && plan.w.includes(q[1]) ? 10 - (g.w[q[1]] ? g.w[q[1]].lv : -3) : q[0] === 'p' ? 2 + R() : q[0] === 'f' ? 1.5 : -5, i]); w.sort((a, b) => b[0] - a[0]); if (w[0][0] < 3 && g.reroll > 0 && kind === 2) { g.again(); return this.pick(g); } return w[0][1]; } if (kind === 2) { const f = c.findIndex(q => q[0] === 'f'); if (f >= 0) return f; const w = c.map((q, i) => [q[0] === 'w' && g.w[q[1]] ? 3 + R() : 1 + R() * 2.4, i]); w.sort((a, b) => b[0] - a[0]); return w[0][1]; } return R() * c.length | 0; } };
  }
  function play(opt, kind, plan) { const g = make(opt), b = bot(kind, opt.seed, plan); let n = 0, mx = 0; while (!g.over) { if (g.pick) { g.choose(b.pick(g)); continue; } const m = b.move(g); g.step(m[0], m[1]); g.ev.length = 0; n += g.en.length; if (g.en.length > mx) mx = g.en.length; } return { win: g.win, boss: g.bossOut, t: g.t, tidy: g.tidy, lv: g.lv, fu: g.fu, w: Object.fromEntries(Object.entries(g.w).map(a => [a[0], a[1].lv])), pas: g.pas, loops: g.loops, by: g.hurtBy, dmg: g.dmgBy, mx, hp: g.p.hp, avg: n / g.tick, turn: g.turn }; }

  // ---- 実験：逃げ方の数学 ----
  // 広い校庭のまん中に立つ人を、まわりから n 人がまっすぐ追いかける。重ならないように押し合う。さわられたら終わり。
  function lab(o) { const R = rng(o.seed), n = o.n, V = C.LAB.v, u = V * o.k, dt = 1 / 30, P = { x: 0, y: 0 }, A = [], rr = C.LAB.r, tr = [[0, 0]], CR = o.R || C.LAB.R; let t = 0, th = R() * TAU, nt = 0, cx = 0, cy = 0; const a0 = th, D = [];
    for (let i = 0; i < n; i++) { if (o.side) { const a = R() * TAU, d = Math.sqrt(R() * n) * rr * 1.5, q = C.LAB.d0 + Math.sqrt(n) * rr * 1.5; A.push({ x: -Math.cos(a0) * q + Math.cos(a) * d, y: -Math.sin(a0) * q + Math.sin(a) * d }); } else { const a = R() * TAU, d = Math.sqrt(R() * (C.LAB.d1 ** 2 - C.LAB.d0 ** 2) + C.LAB.d0 ** 2); A.push({ x: Math.cos(a) * d, y: Math.sin(a) * d }); } }
    if (o.mode === 1) { cx = Math.cos(a0 + Math.PI / 2) * CR; cy = Math.sin(a0 + Math.PI / 2) * CR; }
    const H = new Map(), cs = rr * 2.2, key = (x, y) => Math.round(x / cs) * 5003 + Math.round(y / cs); let hit = false, T = o.T || C.LAB.T; const snap = o.snap ? [] : null;
    while (t < T) { t += dt;
      if (o.mode === 1) th = a0 + V * t / CR;
      else if (o.mode === 2 && t >= nt) { nt = t + .1; let b = -1e9, ba = th; for (let i = 0; i < 24; i++) { const a = i / 24 * TAU, ux = Math.cos(a), uy = Math.sin(a); let c = .12 * Math.cos(a - th), m = 9; for (const q of A) { const dx = q.x - P.x, dy = q.y - P.y; if (dx * dx + dy * dy > 64) continue; for (const s of [.3, .7, 1.2]) { const L = Math.hypot(dx - (dx / (Math.hypot(dx, dy) || 1)) * u * s - ux * V * s, dy - (dy / (Math.hypot(dx, dy) || 1)) * u * s - uy * V * s); if (L < m) m = L; } } c += Math.min(m, 3); if (c > b) { b = c; ba = a; } } th = ba; }
      P.x += Math.cos(th) * V * dt; P.y += Math.sin(th) * V * dt;
      H.clear(); for (const q of A) { const dx = P.x - q.x, dy = P.y - q.y, d = Math.hypot(dx, dy) || 1, s = Math.min(u * dt, d); q.x += dx / d * s; q.y += dy / d * s; const k = key(q.x, q.y); const l = H.get(k); if (l) l.push(q); else H.set(k, [q]); }
      for (const q of A) { const i = Math.round(q.x / cs), j = Math.round(q.y / cs); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const l = H.get((i + a) * 5003 + j + b); if (l) for (const z of l) { if (z === q) continue; const dx = z.x - q.x, dy = z.y - q.y, d = Math.hypot(dx, dy) || .01, s = rr * 2 - d; if (s > 0) { const f = s * .25 / d; q.x -= dx * f; q.y -= dy * f; z.x += dx * f; z.y += dy * f; } } } }
      if (tr.length < t / .1) tr.push([P.x, P.y]); if (snap && snap.length < t / .1) snap.push(A.map(q => [q.x, q.y]));
      for (const q of A) if (Math.hypot(q.x - P.x, q.y - P.y) < rr * 2) { hit = true; break; } if (hit) break; }
    let sd = 0; for (const q of A) sd += Math.hypot(q.x - P.x, q.y - P.y); return { t, hit, tr, A, P, snap, c: [cx, cy], mean: sd / n, rc: A.map(q => Math.hypot(q.x - cx, q.y - cy)).sort((a, b) => a - b)[n >> 1] }; }
  return { make, bot, play, lab, C, TY, WK, PK, FU, F, DT, rng, clamp, dA, TAU };
})();
"""

DRAW = r"""
//DRAW ＝ 絵。計算の答え（CORE の x, y, z）を、ななめ上から見た校庭にうつす。光は左上から
const DRAW = (() => {
  const TAU = Math.PI * 2, KY = .84, KZ = .92, RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), rng = CORE.rng;
  let S = 30, D = 1, SP = null, spKey = '';
  const mk = (w, h, f) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w * S * D)); c.height = Math.max(1, Math.ceil(h * S * D)); const q = c.getContext('2d'); q.scale(S * D, S * D); f(q, w, h); return { c, w, h }; };
  const el = (q, x, y, a, b, r) => { q.beginPath(); q.ellipse(x, y, a, b, r || 0, 0, TAU); }, poly = (q, ...p) => { q.beginPath(); p.forEach((v, i) => i ? q.lineTo(v[0], v[1]) : q.moveTo(v[0], v[1])); q.closePath(); };
  const eyes = (q, x, y, s, dx, ang) => { for (const k of [-1, 1]) { el(q, x + k * s * .62, y, s * .42, s * .52); q.fillStyle = '#fffdf4'; q.fill(); el(q, x + k * s * .62 + dx * s * .16, y + s * .08, s * .21, s * .3); q.fillStyle = '#2a1c16'; q.fill(); if (ang) { q.strokeStyle = '#2a1c16'; q.lineWidth = s * .2; q.lineCap = 'round'; q.beginPath(); q.moveTo(x + k * s * 1.08, y - s * .86); q.lineTo(x + k * s * .28, y - s * .55); q.stroke(); } } };

  // ---- 道具の絵（1回だけかいて使い回す） ----
  function ballSp(v) { return mk(.86, .86, q => { q.translate(.43, .43); const A = v ? ['#fffdf2', '#ebe1c8', '#b9a783'] : ['#f26a4f', '#cf3526', '#8c1c16'], r = .355; q.beginPath(); for (let i = 0; i <= 28; i++) { const a = i / 28 * TAU, k = r * (1 + .035 * Math.sin(a * 5 + 1) + .02 * Math.sin(a * 9)); i ? q.lineTo(Math.cos(a) * k, Math.sin(a) * k) : q.moveTo(Math.cos(a) * k, Math.sin(a) * k); } const g = q.createRadialGradient(-.13, -.16, .03, 0, 0, .4); g.addColorStop(0, A[0]); g.addColorStop(.55, A[1]); g.addColorStop(1, A[2]); q.fillStyle = g; q.fill(); q.save(); q.clip(); q.strokeStyle = v ? 'rgba(130,100,60,.5)' : 'rgba(90,10,10,.5)'; q.lineWidth = .022; q.setLineDash([.045, .03]); el(q, .05, 0, .13, .37, .25); q.stroke(); el(q, 0, -.02, .38, .13, .15); q.stroke(); q.restore(); q.setLineDash([]); eyes(q, .06, .0, .15, 1, 1); q.fillStyle = 'rgba(255,255,255,.35)'; el(q, -.14, -.2, .07, .04, -.6); q.fill(); }); }
  function matSp(f) { return mk(2.1, 1.35, q => { q.translate(1.02, .86); const N = 16, L = 1.5, ph = f / 8 * TAU, P = []; const con = 1 - .2 * Math.max(0, Math.sin(ph)); for (let i = 0; i <= N; i++) { const u = i / N, h = Math.max(0, Math.sin(ph)) * .4 * Math.exp(-(((u - .52) / .2) ** 2)) + Math.max(0, Math.sin(ph + 2.4)) * .16 * Math.exp(-(((u - 1) / .16) ** 2)); P.push([(u - .5) * L * con, -h]); }
      const w = .36; q.fillStyle = '#1f4a74'; q.beginPath(); P.forEach((p, i) => i ? q.lineTo(p[0], p[1] + w) : q.moveTo(p[0], p[1] + w)); for (let i = N; i >= 0; i--) q.lineTo(P[i][0], P[i][1] + w + .13); q.closePath(); q.fill();
      for (let i = 0; i < N; i++) { const a = P[i], b = P[i + 1], sl = (b[1] - a[1]) / (b[0] - a[0]), k = Math.max(-1, Math.min(1, -sl)); const l = 47 + k * 13; q.fillStyle = `hsl(207,50%,${l}%)`; poly(q, [a[0] - .06, a[1] - w], [b[0] - .06 + .01, b[1] - w], [b[0] + .01, b[1] + w], [a[0], a[1] + w]); q.fill(); if (i % 4 === 2) { q.strokeStyle = 'rgba(15,45,80,.45)'; q.lineWidth = .025; q.beginPath(); q.moveTo(a[0] - .05, a[1] - w); q.lineTo(a[0], a[1] + w); q.stroke(); } }
      q.strokeStyle = '#e8e0c8'; q.lineWidth = .06; q.lineJoin = 'round'; for (const y of [-w + .04, w - .03]) { q.beginPath(); P.forEach((p, i) => i ? q.lineTo(p[0] - (y < 0 ? .055 : 0), p[1] + y) : q.moveTo(p[0] - (y < 0 ? .055 : 0), p[1] + y)); q.stroke(); }
      for (const i of [4, 11]) { q.strokeStyle = '#c9b98e'; q.lineWidth = .06; q.beginPath(); q.arc(P[i][0], P[i][1] + w + .08, .08, 0, Math.PI); q.stroke(); }
      eyes(q, P[N - 2][0] - .05, P[N - 2][1] - .02, .19, 1, 1); }); }
  function tier(q, x, y, w0, w1, h, o) { // 1だん：y が下の面、上へ h。w0=下のはば w1=上のはば
    const g = q.createLinearGradient(x - w0 / 2, 0, x + w0 / 2, 0); g.addColorStop(0, '#edbd78'); g.addColorStop(.35, '#d99f58'); g.addColorStop(1, '#a86d35'); q.fillStyle = g; poly(q, [x - w0 / 2, y], [x + w0 / 2, y], [x + w1 / 2, y - h], [x - w1 / 2, y - h]); q.fill(); q.save(); q.clip(); q.strokeStyle = 'rgba(110,60,20,.28)'; q.lineWidth = .02; for (let i = 1; i < 4; i++) { q.beginPath(); for (let u = 0; u <= 8; u++) { const xx = x - w0 / 2 + w0 * u / 8, yy = y - h * i / 4 + Math.sin(u * 1.7 + i * 2 + y * 3) * h * .07; u ? q.lineTo(xx, yy) : q.moveTo(xx, yy); } q.stroke(); } q.restore(); q.strokeStyle = '#7c4a20'; q.lineWidth = .035; q.lineJoin = 'round'; q.stroke(); q.fillStyle = 'rgba(255,240,200,.5)'; q.fillRect(x - w1 / 2 + .04, y - h + .03, w1 - .08, .03); q.fillStyle = 'rgba(60,25,10,.35)'; q.fillRect(x - w0 / 2 + .02, y - .05, w0 - .04, .05);
    for (const k of [-1, 1]) { q.fillStyle = '#8d5c2c'; q.fillRect(x + k * (w0 + w1) / 4 - (k > 0 ? .1 : 0), y - h, .1, h); }
    if (o) { const sw = w1 * o.sw, sh = h * .5; q.fillStyle = '#3a2012'; q.beginPath(); q.roundRect(x - sw / 2, y - h * .76, sw, sh, sh / 2); q.fill(); q.strokeStyle = 'rgba(255,225,170,.5)'; q.lineWidth = .02; q.stroke(); if (o.eye) eyes(q, x + .04, y - h * .52, o.eye, 1, 1); } }
  function pad(q, x, y, w, h, dep) { const g = q.createLinearGradient(0, y - h - dep, 0, y); g.addColorStop(0, '#fffaf0'); g.addColorStop(.6, '#ece0c6'); g.addColorStop(1, '#b59f78'); q.fillStyle = g; q.beginPath(); q.roundRect(x - w / 2, y - h - dep, w, h + dep, [dep * .9, dep * .9, h * .4, h * .4]); q.fill(); q.strokeStyle = '#8d7650'; q.lineWidth = .03; q.stroke(); q.strokeStyle = 'rgba(140,115,75,.6)'; q.lineWidth = .02; q.setLineDash([.06, .05]); q.beginPath(); q.moveTo(x - w / 2 + .05, y - h * .9); q.quadraticCurveTo(x, y - h * .55, x + w / 2 - .05, y - h * .9); q.stroke(); q.setLineDash([]); }
  const boxSp = n => mk(1.7, 1.9, q => { q.translate(.85, 1.8); let y = 0, w = 1.36; for (let i = 0; i < n; i++) { tier(q, 0, y, w, w - .1, .36, i === n - 1 ? { sw: .62, eye: .15 } : { sw: .34 }); y -= .36; w -= .1; } pad(q, 0, y + .02, w + .06, .16, .22); });
  const BT = .4; // 大将の1だんの高さ
  const bossW = i => 3.5 - i * .17;
  const bossSp = n => mk(4, 4.2, q => { q.translate(2, 4); let y = 0; const o = 8 - n; for (let i = 0; i < n; i++) { const w = bossW(i + o * .55); tier(q, 0, y, w, w - .17, BT, i === n - 1 ? { sw: .74, eye: .33 } : { sw: i % 2 ? .3 : .18 }); y -= BT; } });
  const lidSp = () => mk(3.4, 1.7, q => { q.translate(1.7, 1.45); pad(q, 0, 0, 2.5, .3, .42); q.fillStyle = '#d23a2a'; q.beginPath(); q.moveTo(-1.27, -.3); q.quadraticCurveTo(0, .02, 1.27, -.3); q.lineTo(1.27, -.1); q.quadraticCurveTo(0, .24, -1.27, -.1); q.closePath(); q.fill(); q.fillStyle = 'rgba(255,255,255,.25)'; q.beginPath(); q.moveTo(-1.2, -.27); q.quadraticCurveTo(0, .03, 1.2, -.27); q.lineTo(1.2, -.22); q.quadraticCurveTo(0, .09, -1.2, -.22); q.fill(); el(q, 1.22, -.2, .15, .12); q.fillStyle = '#b02a1e'; q.fill(); q.fillStyle = '#d23a2a'; poly(q, [1.25, -.2], [1.62, .12], [1.5, .2], [1.36, .02], [1.36, .28], [1.22, .26]); q.fill(); });
  function bigSp(f, v) { // 大玉：球の面を1点ずつ計算。顔もいっしょに転がる
    const w = 2.9, px = Math.ceil(w * S * D), c = document.createElement('canvas'); c.width = c.height = px; const q = c.getContext('2d'), I = q.createImageData(px, px), d = I.data, th = f / 20 * TAU, co = Math.cos(th), si = Math.sin(th), r = px / 2 - 1; const base = v ? [244, 238, 222] : [214, 58, 42], ln = v ? [196, 178, 146] : [138, 26, 22], EY = [[-.34, .28], [.34, .28]].map(e => { const z = Math.sqrt(1 - e[0] ** 2 - e[1] ** 2); return [e[0], e[1], z]; });
    for (let y = 0; y < px; y++) for (let x = 0; x < px; x++) { const X = (x - px / 2) / r, Y = -(y - px / 2) / r, m = X * X + Y * Y; if (m > 1) continue; const Z = Math.sqrt(1 - m), yy = Y * co + Z * si, zz = -Y * si + Z * co, lon = Math.atan2(zz, yy) + TAU, seg = lon / (TAU / 8), fr = Math.abs(seg - Math.round(seg)) * (TAU / 8) * Math.sqrt(yy * yy + zz * zz); let q3 = base; if (fr < .018 || Math.abs(X) > .9) q3 = ln; if (Math.abs(X) > .92) q3 = v ? [214, 58, 42] : [250, 244, 228]; let a = 1;
      for (const e of EY) { const dx = X - e[0], dy = yy - e[1], dz = zz - e[2], q2 = Math.sqrt(dx * dx * 1.5 + dy * dy * .8 + dz * dz); if (q2 < .19) q3 = [255, 253, 244]; if (Math.sqrt((dx * 1.2) ** 2 + (dy + .04) ** 2 + dz * dz) < .1) q3 = [42, 28, 22]; const bx = X - e[0], by = yy - (e[1] + .24 + (Math.abs(X) - .34) * .5); if (zz > 0 && Math.abs(bx) < .19 && Math.abs(by) < .035) q3 = [42, 28, 22]; }
      if (zz > 0 && Math.abs(yy + .22 + X * X * 1.2) < .03 && Math.abs(X) < .24) q3 = [42, 28, 22];
      const e = Math.min(1, (1 - Math.sqrt(m)) * r / 1.5); const i = (y * px + x) * 4; d[i] = q3[0]; d[i + 1] = q3[1]; d[i + 2] = q3[2]; d[i + 3] = 255 * a * e; } q.putImageData(I, 0, 0); return { c, w, h: w }; }
  const shadeSp = () => mk(2.9, 2.9, q => { q.translate(1.45, 1.45); let g = q.createRadialGradient(-.5, -.62, .1, .05, .05, 1.5); g.addColorStop(0, 'rgba(255,255,240,.5)'); g.addColorStop(.28, 'rgba(255,255,240,.08)'); g.addColorStop(.55, 'rgba(70,20,30,.05)'); g.addColorStop(1, 'rgba(60,15,30,.62)'); q.fillStyle = g; el(q, 0, 0, 1.44, 1.44); q.fill(); g = q.createLinearGradient(0, .6, 0, 1.45); g.addColorStop(0, 'rgba(225,180,120,0)'); g.addColorStop(1, 'rgba(235,190,130,.3)'); q.fillStyle = g; el(q, 0, 0, 1.44, 1.44); q.fill(); });
  const blob = (w, col) => mk(w, w, q => { const g = q.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); g.addColorStop(0, col[0]); g.addColorStop(.55, col[1]); g.addColorStop(1, col[2]); q.fillStyle = g; q.fillRect(0, 0, w, w); });
  const hachi = (v, f) => mk(.72, .6, q => { q.translate(.36, .32); const A = v ? ['#fffdf6', '#d6cbb4'] : ['#ea4a38', '#a92619'], s = Math.sin(f / 4 * TAU) * .05; q.lineCap = 'round'; q.lineJoin = 'round'; q.strokeStyle = 'rgba(70,40,20,.8)'; q.lineWidth = .17; const pth = () => { q.beginPath(); q.moveTo(-.04, .02); q.bezierCurveTo(-.3, -.24, -.3, .16, -.02, .02); q.moveTo(-.02, .02); q.quadraticCurveTo(.12, .14 + s, .27, .06 + s); q.moveTo(-.02, 0); q.quadraticCurveTo(.1, -.06 - s, .24, -.13 - s); }; pth(); q.stroke(); q.strokeStyle = A[0]; q.lineWidth = .11; pth(); q.stroke(); q.fillStyle = A[1]; el(q, -.02, .02, .065, .06); q.fill(); });
  function chalkSp(k) { return mk(.6, .5, q => { const R = rng(k * 9 + 1); q.translate(.3, .25); for (let i = 0; i < 46; i++) { const a = R() * TAU, r = Math.sqrt(R()) * .23; q.fillStyle = `rgba(255,255,252,${.35 + R() * .5})`; el(q, Math.cos(a) * r, Math.sin(a) * r * .8, .015 + R() * .045, .015 + R() * .03); q.fill(); } }); }
  function icon(q, k, s) { // カードと画面下の小さな絵。s=大きさ(px)
    q.save(); q.scale(s / 100, s / 100); q.lineCap = 'round'; q.lineJoin = 'round'; const st = (c, w) => { q.strokeStyle = c; q.lineWidth = w; }, F = c => { q.fillStyle = c; q.fill(); };
    const rope = (w, c) => { st(c, w); q.beginPath(); q.moveTo(24, 30); q.bezierCurveTo(-6, 104, 106, 104, 76, 30); q.stroke(); };
    if (k === 'nawa') { rope(11, '#7d3d1c'); rope(6, '#ffb845'); for (const x of [24, 76]) { st('#8c2a20', 14); q.beginPath(); q.moveTo(x, 30); q.lineTo(x + (x < 50 ? 4 : -4), 12); q.stroke(); st('#e4513e', 9); q.stroke(); } }
    else if (k === 'tama') { for (const [x, y, a, b] of [[34, 62, '#f26a4f', '#a3241b'], [68, 56, '#fffdf2', '#b9a783'], [48, 30, '#f26a4f', '#a3241b']]) { const g = q.createRadialGradient(x - 7, y - 8, 2, x, y, 21); g.addColorStop(0, a); g.addColorStop(1, b); q.beginPath(); q.arc(x, y, 19, 0, TAU); F(g); st('rgba(60,20,10,.45)', 2); q.setLineDash([5, 4]); q.beginPath(); q.ellipse(x + 3, y, 7, 19, .3, 0, TAU); q.stroke(); q.setLineDash([]); } }
    else if (k === 'baton') { q.translate(50, 50); q.rotate(-.7); const g = q.createLinearGradient(0, -13, 0, 13); g.addColorStop(0, '#ffd769'); g.addColorStop(.4, '#f4a51f'); g.addColorStop(1, '#a85c0a'); q.beginPath(); q.roundRect(-40, -13, 80, 26, 6); F(g); q.beginPath(); q.ellipse(39, 0, 6, 13, 0, 0, TAU); F('#5e3408'); q.fillStyle = 'rgba(255,255,255,.75)'; q.fillRect(-18, -13, 7, 26); q.fillRect(-4, -13, 7, 26); }
    else if (k === 'koe') { poly(q, [14, 42], [14, 60], [52, 78], [52, 24]); F('#e4513e'); q.beginPath(); q.ellipse(52, 51, 9, 27, 0, 0, TAU); F('#8c2a20'); q.fillStyle = '#fff3d8'; q.fillRect(20, 44, 6, 14); st('#ef8a1d', 7); for (const r of [18, 32]) { q.beginPath(); q.arc(58, 51, r, -.7, .7); q.stroke(); } }
    else if (k === 'sen') { st('#fff', 13); q.beginPath(); q.moveTo(8, 86); q.quadraticCurveTo(30, 92, 46, 80); q.stroke(); st('#7a8790', 6); q.beginPath(); q.moveTo(62, 52); q.lineTo(90, 14); q.stroke(); poly(q, [34, 48], [76, 42], [80, 68], [38, 76]); F('#3e8f5a'); poly(q, [34, 48], [76, 42], [77, 50], [35, 56]); F('#69bb80'); for (const x of [46, 74]) { q.beginPath(); q.arc(x, 76 - (x - 46) * .16, 10, 0, TAU); F('#33383d'); q.beginPath(); q.arc(x, 76 - (x - 46) * .16, 4, 0, TAU); F('#c9d1d6'); } }
    else if (k === 'fue') { st('#2c4c8c', 5); q.beginPath(); q.moveTo(72, 30); q.quadraticCurveTo(94, 6, 60, 8); q.stroke(); const g = q.createLinearGradient(0, 30, 0, 84); g.addColorStop(0, '#fafdff'); g.addColorStop(.5, '#b8c4cc'); g.addColorStop(1, '#5e6c76'); q.beginPath(); q.moveTo(10, 34); q.lineTo(76, 34); q.arc(60, 60, 25, -.9, 2.8); q.lineTo(34, 54); q.lineTo(10, 52); q.closePath(); F(g); q.beginPath(); q.arc(60, 60, 9, 0, TAU); F('#3c4850'); q.fillStyle = '#3c4850'; q.fillRect(38, 34, 13, 9); }
    else if (k === 'kutsu') { q.beginPath(); q.moveTo(14, 34); q.lineTo(40, 28); q.quadraticCurveTo(52, 52, 84, 56); q.quadraticCurveTo(94, 60, 92, 72); q.lineTo(14, 72); q.closePath(); F('#2f7fc0'); q.beginPath(); q.roundRect(10, 70, 84, 11, 5); F('#fff'); st('#fff', 5); for (const i of [0, 1, 2]) { q.beginPath(); q.moveTo(42 + i * 9, 42 + i * 5); q.lineTo(34 + i * 9, 52 + i * 4); q.stroke(); } }
    else if (k === 'junbi') { st('#e8b48a', 11); q.beginPath(); q.moveTo(50, 44); q.quadraticCurveTo(70, 30, 82, 10); q.moveTo(48, 46); q.quadraticCurveTo(28, 40, 20, 56); q.stroke(); st('#28467e', 13); q.beginPath(); q.moveTo(48, 66); q.lineTo(32, 90); q.moveTo(50, 66); q.lineTo(68, 90); q.stroke(); st('#fff', 20); q.beginPath(); q.moveTo(49, 46); q.lineTo(49, 62); q.stroke(); q.beginPath(); q.arc(44, 24, 14, 0, TAU); F('#e8b48a'); q.beginPath(); q.arc(44, 21, 14, Math.PI, TAU); F('#3a2418'); }
    else if (k === 'power') { q.beginPath(); q.moveTo(50, 6); q.bezierCurveTo(58, 30, 86, 38, 82, 66); q.bezierCurveTo(78, 94, 22, 96, 18, 66); q.bezierCurveTo(16, 52, 30, 48, 32, 32); q.bezierCurveTo(44, 36, 48, 24, 50, 6); F('#e4513e'); q.beginPath(); q.moveTo(50, 42); q.bezierCurveTo(54, 56, 68, 58, 65, 72); q.bezierCurveTo(60, 88, 38, 88, 35, 72); q.bezierCurveTo(34, 62, 48, 58, 50, 42); F('#ffc23d'); }
    else if (k === 'boshi') { q.beginPath(); q.arc(48, 56, 34, Math.PI, TAU); q.closePath(); F('#e4513e'); q.beginPath(); q.arc(48, 56, 34, Math.PI, Math.PI * 1.36); q.quadraticCurveTo(44, 40, 42, 56); q.closePath(); F('#f7806a'); q.beginPath(); q.ellipse(74, 58, 24, 9, .12, 0, TAU); F('#b02a1e'); st('#fff', 4); q.beginPath(); q.moveTo(16, 60); q.quadraticCurveTo(40, 92, 62, 62); q.stroke(); }
    else if (k === 'suitou') { q.beginPath(); q.roundRect(30, 28, 40, 62, 9); const g = q.createLinearGradient(30, 0, 70, 0); g.addColorStop(0, '#7fd0ee'); g.addColorStop(1, '#23719c'); F(g); q.beginPath(); q.roundRect(35, 12, 30, 18, 5); F('#fff'); st('#23719c', 3); q.stroke(); q.fillStyle = 'rgba(255,255,255,.75)'; q.fillRect(37, 38, 7, 40); }
    else if (k === 'nakama') { for (const [x, c, t] of [[24, '#fff', '#c47a4a'], [76, '#fff', '#e8b48a']]) { st(c, 20); q.beginPath(); q.moveTo(x < 50 ? 6 : 94, 78); q.lineTo(x, 62); q.stroke(); st(t, 15); q.beginPath(); q.moveTo(x, 62); q.lineTo(x < 50 ? 46 : 54, 46); q.stroke(); } st('#ffb845', 6); for (const a of [-2.3, -1.57, -.84]) { q.beginPath(); q.moveTo(50 + Math.cos(a) * 18, 38 + Math.sin(a) * 18); q.lineTo(50 + Math.cos(a) * 30, 38 + Math.sin(a) * 30); q.stroke(); } }
    q.restore(); }

  // ---- 校庭のまわり ----
  function tentSp(c1) { return mk(5.2, 4, q => { q.translate(.3, .2); for (const x of [.25, 4.35]) { q.fillStyle = '#c9ced2'; q.fillRect(x, 1.4, .09, 2.2); q.fillStyle = '#7e878e'; q.fillRect(x + .06, 1.4, .03, 2.2); } q.fillStyle = 'rgba(50,35,40,.34)'; q.fillRect(.36, 1.6, 4, 1.5); q.fillStyle = '#8a6a48'; q.fillRect(.7, 2.55, 3.3, .1); q.fillStyle = '#6b4d32'; q.fillRect(.8, 2.65, .08, .7); q.fillRect(3.8, 2.65, .08, .7); poly(q, [.1, 1.45], [.8, .1], [3.9, .1], [4.6, 1.45]); q.fillStyle = '#fbf7ec'; q.fill(); for (let i = 0; i < 4; i++) { const u = i / 4, v = (i + .5) / 4; poly(q, [.1 + 4.5 * u, 1.45], [.8 + 3.1 * u, .1], [.8 + 3.1 * v, .1], [.1 + 4.5 * v, 1.45]); q.fillStyle = c1; q.fill(); } const g = q.createLinearGradient(0, .1, 0, 1.5); g.addColorStop(0, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(70,40,60,.22)'); poly(q, [.1, 1.45], [.8, .1], [3.9, .1], [4.6, 1.45]); q.fillStyle = g; q.fill(); for (let i = 0; i < 9; i++) { el(q, .35 + i * .5, 1.47, .25, .13); q.fillStyle = i % 2 ? '#fbf7ec' : c1; q.fill(); } }); }
  function treeSp(s) { return mk(3.4, 4.2, q => { const R = rng(s); q.translate(1.7, 4); q.fillStyle = '#6d4a30'; poly(q, [-.2, 0], [-.12, -1.6], [.14, -1.6], [.24, 0]); q.fill(); for (let i = 0; i < 90; i++) { const u = i / 90, a = R() * TAU, r = Math.sqrt(R()) * 1.25, x = Math.cos(a) * r, y = -2.5 + Math.sin(a) * r * .95, li = (-x * .5 - (y + 2.5)) * .4; const h = s % 3 === 0 ? 34 + R() * 14 : 78 + R() * 22; q.fillStyle = `hsl(${h},${s % 3 === 0 ? 66 : 38}%,${31 + li * 15 + u * 12 + R() * 5}%)`; el(q, x, y, .3 - u * .1, .24 - u * .08, a); q.fill(); } }); }
  const SK = ['#f2c39b', '#e3a87c', '#c98d62'], HR = ['#2f2018', '#4a2f1d', '#201a1c'];
  function crowdSp(s, up) { return mk(4.4, 1.7, q => { const R = rng(s); q.fillStyle = '#3d7dbb'; poly(q, [.15, 1.6], [.3, .9], [4.1, .9], [4.25, 1.6]); q.fill(); q.strokeStyle = 'rgba(255,255,255,.25)'; q.lineWidth = .02; for (let i = 1; i < 6; i++) { q.beginPath(); q.moveTo(.3 + i * .63, .9); q.lineTo(.15 + i * .68, 1.6); q.stroke(); } for (let i = 0; i < 7; i++) { const x = .48 + i * .56 + R() * .08, u = (i + up) % 2 ? .1 : 0, y = 1.02 - u, sk = SK[R() * 3 | 0], red = s % 2; q.strokeStyle = sk; q.lineWidth = .09; q.lineCap = 'round'; if (u) { q.beginPath(); q.moveTo(x - .15, y + .05); q.lineTo(x - .26, y - .3); q.moveTo(x + .15, y + .05); q.lineTo(x + .25, y - .32); q.stroke(); } q.fillStyle = '#fbfaf5'; q.beginPath(); q.roundRect(x - .19, y - .04, .38, .46, .1); q.fill(); q.fillStyle = 'rgba(60,40,70,.16)'; q.fillRect(x + .06, y, .13, .4); q.fillStyle = '#2b4a80'; q.fillRect(x - .2, y + .34, .4, .14); el(q, x, y - .2, .185, .19); q.fillStyle = sk; q.fill(); q.fillStyle = HR[R() * 3 | 0]; q.beginPath(); q.arc(x, y - .23, .2, Math.PI * .95, TAU + .15); q.fill(); q.fillStyle = red ? '#d8402f' : '#fff'; q.fillRect(x - .195, y - .29, .39, .07); q.fillStyle = '#33231c'; for (const k of [-.07, .07]) { el(q, x + k, y - .16, .02, .03); q.fill(); } if (u) { el(q, x, y - .08, .04, .035); q.fillStyle = '#a03a30'; q.fill(); } } }); }
  const soukoSp = () => mk(7, 5.2, q => { q.translate(.3, .2); q.fillStyle = '#d8d2c4'; q.fillRect(.2, 1.4, 6, 3.4); q.fillStyle = 'rgba(60,40,60,.14)'; q.fillRect(4.6, 1.4, 1.6, 3.4); q.strokeStyle = 'rgba(110,95,80,.25)'; q.lineWidth = .03; for (let i = 1; i < 6; i++) { q.beginPath(); q.moveTo(.2, 1.4 + i * .57); q.lineTo(6.2, 1.4 + i * .57); q.stroke(); } poly(q, [-.1, 1.5], [.4, .5], [6, .5], [6.5, 1.5]); q.fillStyle = '#8b4a3a'; q.fill(); for (let i = 0; i < 12; i++) { q.strokeStyle = 'rgba(50,15,15,.3)'; q.beginPath(); q.moveTo(.1 + i * .54, 1.5); q.lineTo(.55 + i * .47, .5); q.stroke(); } q.fillStyle = '#2c211f'; q.fillRect(1.5, 2.1, 3.3, 2.7); const b = boxSp(3); q.drawImage(b.c, 1.6, 2.9, 1.5, 1.7); q.fillStyle = '#3f7fb5'; for (let i = 0; i < 4; i++) { q.beginPath(); q.roundRect(3.2, 4.4 - i * .2, 1.45, .17, .06); q.fillStyle = i % 2 ? '#5a97c8' : '#3a74a6'; q.fill(); } for (const [x, w] of [[.75, .85], [4.85, .85]]) { q.fillStyle = '#5b87a0'; q.fillRect(x, 2, w, 2.8); q.strokeStyle = '#3d6379'; q.lineWidth = .04; q.strokeRect(x + .08, 2.12, w - .16, 1.15); q.strokeRect(x + .08, 3.45, w - .16, 1.2); } q.fillStyle = '#fbf7ec'; q.fillRect(2.1, 1.62, 2.1, .4); q.fillStyle = '#40302a'; q.font = '700 .3px sans-serif'; q.textAlign = 'center'; q.fillText('体育倉庫', 3.15, 1.93); });
  const schoolSp = () => mk(17, 7, q => { q.fillStyle = '#efe6d3'; q.fillRect(.2, .9, 16.6, 6); q.fillStyle = 'rgba(70,50,80,.12)'; q.fillRect(11, .9, 5.8, 6); q.fillStyle = '#c4b69c'; q.fillRect(0, .6, 17, .38); for (let r = 0; r < 3; r++) for (let i = 0; i < 11; i++) { if (i === 5) continue; const x = .75 + i * 1.44, y = 1.4 + r * 1.75; const g = q.createLinearGradient(x, y, x + 1, y + 1.1); g.addColorStop(0, '#cfe5ee'); g.addColorStop(.5, '#86afc4'); g.addColorStop(1, '#5e8aa4'); q.fillStyle = g; q.fillRect(x, y, 1.08, 1.05); q.strokeStyle = '#fff'; q.lineWidth = .06; q.strokeRect(x, y, 1.08, 1.05); q.beginPath(); q.moveTo(x + .54, y); q.lineTo(x + .54, y + 1.05); q.stroke(); q.fillStyle = 'rgba(80,55,60,.2)'; q.fillRect(x - .05, y + 1.08, 1.2, .1); } q.fillStyle = '#d9cbb0'; q.fillRect(7.75, .1, 1.5, 6.8); el(q, 8.5, 1.5, .52, .52); q.fillStyle = '#fff'; q.fill(); q.strokeStyle = '#6a5a48'; q.lineWidth = .07; q.stroke(); q.beginPath(); q.moveTo(8.5, 1.5); q.lineTo(8.5, 1.15); q.moveTo(8.5, 1.5); q.lineTo(8.76, 1.62); q.stroke(); q.fillStyle = '#5b4a40'; q.fillRect(8, 5.4, 1, 1.5); });
  let sand = null, grass = null;
  function grassTile() { const n = 320, c = document.createElement('canvas'); c.width = c.height = n; const q = c.getContext('2d'), R = rng(8); q.fillStyle = '#8d9b57'; q.fillRect(0, 0, n, n); for (let i = 0; i < 1500; i++) { const x = R() * n, y = R() * n, l = 3 + R() * 5, k = R(); q.strokeStyle = k < .45 ? 'rgba(74,92,40,.42)' : k < .85 ? 'rgba(178,190,110,.4)' : 'rgba(204,176,104,.45)'; q.lineWidth = 1.2; q.beginPath(); q.moveTo(x, y); q.lineTo(x + (R() - .5) * 4, y - l); q.stroke(); } return c; }
  function sandTile() { const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const q = c.getContext('2d'), R = rng(5); q.fillStyle = '#dcbd8c'; q.fillRect(0, 0, n, n); const at = (x, y, f) => { for (const a of [-n, 0, n]) for (const b of [-n, 0, n]) if (x + a > -140 && x + a < n + 140 && y + b > -140 && y + b < n + 140) f(x + a, y + b); }; for (let i = 0; i < 26; i++) { const x = R() * n, y = R() * n, r = 40 + R() * 90, k = R() < .5; at(x, y, (X, Y) => { const g = q.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, k ? 'rgba(246,220,172,.2)' : 'rgba(176,132,84,.13)'); g.addColorStop(1, 'rgba(220,189,140,0)'); q.fillStyle = g; q.fillRect(X - r, Y - r, r * 2, r * 2); }); } for (let i = 0; i < 2600; i++) { const x = R() * n, y = R() * n, k = R(); q.fillStyle = k < .5 ? `rgba(130,88,48,${.1 + R() * .16})` : `rgba(255,240,208,${.14 + R() * .22})`; q.fillRect(x, y, 1 + R() * 1.6, 1 + R()); } q.lineCap = 'round'; for (let i = 0; i < 60; i++) { const x = R() * n, y = R() * n, l = 14 + R() * 40; q.strokeStyle = `rgba(150,105,60,${.05 + R() * .07})`; q.lineWidth = 1 + R() * 1.4; at(x, y, (X, Y) => { q.beginPath(); q.moveTo(X, Y); q.quadraticCurveTo(X + l / 2, Y + R() * 4 - 2, X + l, Y + 2); q.stroke(); }); } return c; }

  function build(s, d) { const k = s.toFixed(2) + '_' + d; if (k === spKey) return; spKey = k; S = s; D = d; SP = { ball: [ballSp(0), ballSp(1)], mat: Array.from({ length: 8 }, (_, i) => matSp(i)), box: [boxSp(1), boxSp(2), boxSp(3)], big: [0, 1].map(v => Array.from({ length: 20 }, (_, i) => bigSp(i, v))), shade: shadeSp(), boss: [], lid: lidSp(), sh: blob(1, ['rgba(74,44,52,.42)', 'rgba(74,44,52,.26)', 'rgba(74,44,52,0)']), dust: blob(1, ['rgba(244,222,182,.75)', 'rgba(226,196,146,.4)', 'rgba(220,186,134,0)']), white: blob(1, ['rgba(255,255,252,.85)', 'rgba(255,255,250,.42)', 'rgba(255,255,250,0)']), hachi: [0, 1].map(v => [0, 1, 2, 3].map(f => hachi(v, f))), chalk: [0, 1, 2, 3].map(chalkSp), tent: ['#d9553f', '#3f7fb5', '#e2a32f'].map(tentSp), tree: [3, 4, 5, 6].map(treeSp), crowd: [1, 2, 3, 4].map(a => [crowdSp(a, 0), crowdSp(a, 1)]), souko: soukoSp(), school: schoolSp(), tier: mk(3.8, .6, q => tier(q, 1.9, .55, 3, 2.85, .42, { sw: .3 })) };
    for (let i = 1; i <= 8; i++) SP.boss[i] = bossSp(i); if (!sand) { sand = sandTile(); grass = grassTile(); } }
  const PROPS = (() => { const P = [], F = CORE.F; P.push(['school', 2, -F - 8.2], ['souko', -14, -F - 2.4]); const R = rng(11); for (let i = 0; i < 9; i++) P.push(['tree', -26 + i * 6.6, -F - 6.2, i % 4]); for (const [x, k] of [[-6, 0], [0, 1], [6, 2], [13, 0], [19, 1]]) P.push(['tent', x, -F - 2, k]); for (let i = 0; i < 9; i++) { P.push(['crowd', -20 + i * 5, F + 2.4, i % 4]); } for (let i = 0; i < 8; i++) { P.push(['crowd', -F - 3.2, -19 + i * 5.4, (i + 1) % 4], ['crowd', F + 3.2, -19 + i * 5.4, i % 4]); } for (let i = 0; i < 8; i++) { P.push(['tree', -F - 8, -22 + i * 6.4, i % 4], ['tree', F + 8, -20 + i * 6.4, (i + 2) % 4]); } for (let i = 0; i < 7; i++) P.push(['tent', -21 + i * 7, F + 6.4, i % 3]); return P; })();

  // ---- 走る子 ----
  const KD = [{ sk: 0, h: '#33211a', st: 0, c: '#2f6fb0' }, { sk: 1, h: '#4a2b1c', st: 1, c: '#d2603a' }, { sk: 0, h: '#241a1a', st: 2, c: '#2f8a5a' }, { sk: 2, h: '#1e1718', st: 3, c: '#c23f6a' }, { sk: 1, h: '#5a3a22', st: 4, c: '#5a55a8' }, { sk: 0, h: '#2c1d18', st: 5, c: '#c58a1a' }];
  function kid(q, s, o) { // 足もとが原点。1 = 約1m。s=1mのピクセル数
    const K = KD[o.k], sk = SK[K.sk], fx = o.fx, fy = o.fy, w = Math.min(1, o.sp / 3), a = o.ph * 3.4, sw = Math.sin(a) * w, bob = Math.abs(Math.cos(a)) * .06 * w, T = o.t || 0; q.save(); q.scale(s, s); q.lineCap = 'round'; q.lineJoin = 'round';
    const sx = -fy, sy = fx * KY * .5, dark = 'rgba(70,30,50,.2)', lean = w * .12;
    const leg = k => { const p = sw * k, lift = Math.max(0, Math.cos(a) * k) * .24 * w, hx = sx * .1 * k, hy = -.52 - bob + sy * .1 * k, X = hx + fx * p * .36, Y = -lift + fy * KY * p * .3 + sy * .1 * k, kx = (hx + X) / 2 + fx * .1 * w, ky = (hy + Y) / 2 - .03 * w; q.strokeStyle = sk; q.lineWidth = .155; q.beginPath(); q.moveTo(hx, hy); q.lineTo(kx, ky); q.lineTo(X, Y - .1); q.stroke(); q.strokeStyle = '#fff'; q.lineWidth = .16; q.beginPath(); q.moveTo(X + (kx - X) * .3, Y - .1 + (ky - Y + .1) * .3); q.lineTo(X, Y - .1); q.stroke(); q.strokeStyle = '#27457c'; q.lineWidth = .23; q.beginPath(); q.moveTo(hx, hy); q.lineTo(hx + (kx - hx) * .8, hy + (ky - hy) * .8); q.stroke(); q.fillStyle = K.c; el(q, X + fx * .07, Y - .05, .1 + Math.abs(fx) * .06, .075); q.fill(); q.fillStyle = '#fff'; el(q, X + fx * .07, Y - .005, .09 + Math.abs(fx) * .06, .025); q.fill(); };
    const arm = k => { const p = -sw * k, X0 = sx * .22 * k + fx * lean, Y0 = -.92 - bob + sy * .2 * k, ex = X0 + sx * .1 * k + fx * (p * .2 - .05), ey = Y0 + .2 + fy * KY * p * .1, up = o.act > 0 && k > 0; const hx = up ? X0 + fx * .22 : ex + fx * (.16 + p * .12), hy = up ? Y0 - .38 : ey - .06 - Math.abs(p) * .1; q.strokeStyle = sk; q.lineWidth = .115; q.beginPath(); q.moveTo(X0, Y0); q.lineTo(up ? X0 + fx * .2 + sx * .1 : ex, up ? Y0 - .1 : ey); q.lineTo(hx, hy); q.stroke(); q.strokeStyle = '#fdfcf7'; q.lineWidth = .16; q.beginPath(); q.moveTo(X0, Y0); q.lineTo(X0 + ((up ? X0 + fx * .2 : ex) - X0) * .5, Y0 + ((up ? Y0 - .1 : ey) - Y0) * .5); q.stroke(); return [hx, hy]; };
    const far = sy > 0 ? -1 : 1; leg(far); arm(far); leg(-far);
    // 胴：はばは向きで変わる
    const bw = .2 + .06 * Math.abs(fy), cx = fx * lean; q.fillStyle = '#fdfcf7'; q.beginPath(); q.moveTo(-bw * .92, -.5 - bob); q.quadraticCurveTo(-bw * 1.1 + cx, -.8 - bob, -bw * .85 + cx, -.99 - bob); q.quadraticCurveTo(cx, -1.05 - bob, bw * .85 + cx, -.99 - bob); q.quadraticCurveTo(bw * 1.1 + cx, -.8 - bob, bw * .92, -.5 - bob); q.closePath(); q.fill(); q.save(); q.clip(); q.fillStyle = dark; q.fillRect(bw * .25, -1.1, .4, .7); q.strokeStyle = K.c; q.lineWidth = .05; q.beginPath(); q.moveTo(-.4 + cx, -.98 - bob); q.lineTo(cx, -.93 - bob); q.lineTo(.4 + cx, -.98 - bob); q.stroke(); if (Math.abs(fy) > .35) { q.fillStyle = 'rgba(255,255,255,.95)'; q.strokeStyle = 'rgba(90,70,70,.5)'; q.lineWidth = .015; q.beginPath(); q.rect(cx - .13, -.85 - bob, .26, .2); q.fill(); q.stroke(); q.fillStyle = K.c; q.fillRect(cx - .08, -.79 - bob, .16, .08); } q.restore();
    const H = arm(-far);
    // 頭
    const hx = fx * (lean + .05), hy = -1.27 - bob, r = .285, back = fy < -.35, tail = (ox, oy, len, wd, col, ph) => { q.strokeStyle = col; q.lineWidth = wd; q.beginPath(); q.moveTo(ox, oy); const fl = Math.sin(T * 13 + ph) * .07 * (.4 + w); q.quadraticCurveTo(ox - fx * len * .5 * w, oy + .05 + (1 - w) * .12, ox - fx * len * w - (1 - w) * .05 * Math.sign(fx || 1), oy + (1 - w) * len * .8 + fl - fy * KY * len * .4 * w); q.stroke(); };
    const tie = () => { tail(hx - fx * .26, hy - .1 - fy * .05, .46, .085, '#c22f20', 0); tail(hx - fx * .26, hy - .08 - fy * .05, .36, .085, '#e84a36', 1.6); };
    const hairB = () => { q.fillStyle = K.h; if (K.st === 1) for (const k of [-1, 1]) { el(q, hx + sx * .3 * k - fx * .12, hy + .08 + Math.sin(a * 2) * .02 * w, .1, .19, k * .3); q.fill(); } if (K.st === 3) { el(q, hx - fx * .36, hy + .02 + Math.sin(a * 2) * .04, .13, .24, fx * .5); q.fill(); } if (K.st === 4) { q.beginPath(); q.roundRect(hx - .31, hy - .1, .62, .37, .14); q.fill(); } };
    if (!back) { tie(); hairB(); } q.fillStyle = sk; el(q, hx, hy, r, r * 1.02); q.fill(); q.fillStyle = 'rgba(150,60,50,.16)'; q.beginPath(); q.arc(hx, hy, r, -.5, 1.9); q.quadraticCurveTo(hx + .1, hy + .1, hx + r * .88, hy - r * .48); q.fill();
    if (!back) { const ex = hx + fx * .13, ey = hy + .06, gap = .105 * (1 - Math.abs(fx) * .35), bl = Math.sin(T * 1.7) > .985; for (const k of [-1, 1]) { q.fillStyle = '#2a1a18'; el(q, ex + gap * k, ey, .034, bl ? .008 : .052); q.fill(); q.fillStyle = '#fff'; el(q, ex + gap * k - .01, ey - .018, .012, .015); q.fill(); q.fillStyle = 'rgba(235,110,90,.35)'; el(q, ex + gap * k * 1.6, ey + .085, .045, .028); q.fill(); } q.strokeStyle = '#8c3a30'; q.lineWidth = .022; q.beginPath(); if (o.hurt) { q.arc(ex, ey + .15, .035, Math.PI, TAU); } else q.arc(ex + fx * .01, ey + .085, .05, .3, Math.PI - .3); q.stroke(); }
    q.fillStyle = K.h; if (back) { el(q, hx, hy - .02, r + .02, r + .01); q.fill(); } else { q.beginPath(); q.arc(hx, hy - .02, r + .025, Math.PI * .98, TAU + .06); if (K.st === 2) { for (let i = 0; i < 5; i++) { const u = i / 4; q.lineTo(hx + r - u * r * 2, hy - .02 - (i % 2 ? .12 : .02)); } } else q.quadraticCurveTo(hx + fx * .12 + .05, hy - .2, hx - r, hy - .02); q.fill(); el(q, hx - fx * .14, hy - .03, r * .8, r * .86); if (Math.abs(fx) > .5) { q.save(); q.beginPath(); q.rect(fx > 0 ? hx - .4 : hx + .02, hy - .5, .38, .62); q.clip(); el(q, hx, hy, r + .015, r + .01); q.fill(); q.restore(); } if (K.st === 0 || K.st === 5) for (let i = 0; i < 4; i++) { poly(q, [hx - .2 + i * .1, hy - .25], [hx - .17 + i * .13 - fx * .08, hy - .4], [hx - .08 + i * .1, hy - .24]); q.fill(); } }
    q.fillStyle = 'rgba(255,255,255,.16)'; el(q, hx - .1, hy - .19, .1, .045, -.5); q.fill();
    q.strokeStyle = '#dd3b2a'; q.lineWidth = .085; q.beginPath(); q.moveTo(hx - r - .01, hy - .07 - (back ? .02 : 0)); q.quadraticCurveTo(hx, hy + (back ? -.12 : -.13) + .035 * (fy > 0 ? 1 : -.4), hx + r + .01, hy - .07 - (back ? .02 : 0)); q.stroke(); if (back) { hairB(); tie(); }
    q.restore(); return [H[0] * s, H[1] * s]; }

  // ---- つぶ・波・文字 ----
  const FX = []; let shake = 0, fly = [], texts = [], flash = 0, bump = 0, polyF = [], cam = { x: 0, y: 0, z: 1 }, lidZ = 0, sq = 0, aims = [];
  const puff = (x, y, o) => { if (FX.length < 260) FX.push(Object.assign({ x, y, z: 0, vx: 0, vy: 0, vz: 0, t: 0, T: .6, r: .5, k: 'dust', g: 0 }, o)); };
  const burst = (x, y, n, sp, o) => { for (let i = 0; i < n; i++) { const a = i / n * TAU + Math.random() * .5, s = sp * (.6 + Math.random() * .6); puff(x, y, Object.assign({ vx: Math.cos(a) * s, vy: Math.sin(a) * s, vz: Math.random() * 1.6 }, o)); } };
  const say = (x, y, s, o) => { if (texts.length < 14) texts.push(Object.assign({ x, y, s, t: 0, T: .8, c: '#fff', b: '#5a2a1c', z: 18 }, o)); };
  function reset(p) { FX.length = 0; fly = []; texts = []; polyF = []; aims = []; flash = bump = shake = 0; lidZ = 0; cam.x = p.x; cam.y = p.y; cam.z = 1; }
  function event(e) { const [k, x, y, a, b, c] = e, sc = RM ? 0 : 1;
    if (k === 'tidy') { const heavy = a === 'box' || a === 'big' || a === 'rope'; burst(x, y, heavy ? 9 : 3, heavy ? 3.4 : 2, { r: heavy ? .9 : .5, T: heavy ? .7 : .42 }); if (a !== 'seg' && fly.length < 34) fly.push({ x, y, k: a, v: b, t: 0, T: .75 + Math.random() * .25, s: Math.random() * 2 - 1 }); if (heavy) shake = Math.max(shake, .1 * sc); }
    else if (k === 'loop') { polyF.push({ P: b, t: 0, n: a }); for (let i = 0; i < b.length; i += 2) puff(b[i][0], b[i][1], { k: 'white', r: .7, T: .6, vz: 1 }); if (a > 0) say(x, y - 1.6, 'かこみ！ ' + a + 'こ', { z: a > 9 ? 30 : 23, T: 1.2, c: '#fffbe8', b: '#a83a1e' }); if (a > 5) shake = Math.max(shake, .14 * sc); }
    else if (k === 'pon') { if (b) burst(x, y, c ? 7 : 4, c ? 4 : 2.4, { r: c ? .75 : .45, T: .35 }); else puff(x, y, { r: .5, T: .4 }); FX.push({ k: 'ring', x, y, z: .1, vx: 0, vy: 0, vz: 0, t: 0, T: .25, r: a, g: 0, w: c ? 5 : 2.5, c: c ? '#ef8a1d' : '#fff' }); }
    else if (k === 'fue') { FX.push({ k: 'ring', x, y, z: .1, vx: 0, vy: 0, vz: 0, t: 0, T: .42, r: a, g: 0, w: 4, c: '#2f5fae', dash: 1 }); say(x, y - 2.1, 'ピッ！', { z: 17, T: .55, c: '#fff', b: '#2c4c8c' }); }
    else if (k === 'don') puff(x, y + .1, { r: .7, T: .35 });
    else if (k === 'stomp') { burst(x, y, 22, 7, { r: 1.3, T: .8 }); FX.push({ k: 'ring', x, y, z: 0, vx: 0, vy: 0, vz: 0, t: 0, T: .45, r: 3.2, g: 0, w: 9, c: '#fff3d6' }); shake = .32 * sc; sq = 1; aims = []; }
    else if (k === 'tier') { shake = Math.max(shake, .2 * sc); burst(x, y, 12, 5, { r: .9 }); fly.push({ x, y, k: 'tier', t: 0, T: 1.1, s: 1 }); texts = texts.filter(t => !t.tr); say(x, y - 3.4, 'のこり ' + a + 'だん', { z: 22, T: 1.1, b: '#8c4a18', tr: 1 }); }
    else if (k === 'aim') aims = [{ x, y, t: 0 }]; else if (k === 'spit') lidZ = 1; else if (k === 'bang') { burst(x, y, 6, 3, { r: .8 }); shake = Math.max(shake, .08 * sc); }
    else if (k === 'hurt') { flash = 1; shake = Math.max(shake, .16 * sc); say(x, y - 1.7, 'いたっ', { z: 15, T: .5, b: '#8c2a20' }); }
    else if (k === 'lv') { FX.push({ k: 'ring', x, y, z: .1, vx: 0, vy: 0, vz: 0, t: 0, T: .5, r: 2, g: 0, w: 5, c: '#ffc23d' }); }
    else if (k === 'fuse') { FX.push({ k: 'ring', x, y, z: .1, vx: 0, vy: 0, vz: 0, t: 0, T: .7, r: 4.5, g: 0, w: 8, c: '#ffc23d' }); say(x, y - 2, '合体！', { z: 30, T: 1.3, b: '#a83a1e' }); }
    else if (k === 'mizu') say(x, y - 1.7, '体力 +22', { z: 16, b: '#1d6a94' }); else if (k === 'atsu') say(x, y - 1.7, 'ハチマキ集合！', { z: 17, b: '#a83a1e' });
    else if (k === 'bossout') { burst(x, y, 40, 9, { r: 1.5, T: 1.1 }); for (let i = 0; i < 6; i++) fly.push({ x: x + Math.random() * 2 - 1, y: y - i * .3, k: 'tier', t: -i * .09, T: 1.2, s: i % 2 ? 1 : -1 }); shake = .4 * sc; }
    else if (k === 'jump') burst(x, y, 12, 4, { r: 1 }); }

  let W = 0, Hh = 0;
  function size(cv) { const r = cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1); W = r.width; Hh = r.height; if (cv.width !== Math.round(W * d) || cv.height !== Math.round(Hh * d)) { cv.width = Math.round(W * d); cv.height = Math.round(Hh * d); } build(Math.max(25, Math.min(40, Math.sqrt(W * Hh) / 15.2)), d); return d; }
  function im(q, s, X, Y, ax, ay, fl, sx, sy) { const w = s.w * S * (sx || 1), h = s.h * S * (sy || 1); if (fl) { q.save(); q.translate(X, Y); q.scale(-1, 1); q.drawImage(s.c, -w * ax, -h * ay, w, h); q.restore(); } else q.drawImage(s.c, X - w * ax, Y - h * ay, w, h); }

  function frame(cv, g, dt, o) { const q = cv.getContext('2d'), d = D, p = g.p, F = CORE.F, T = o.time; const lead = o.demo ? 0 : 1.1; const bz = g.boss ? .86 : 1 - Math.min(.1, g.t / 2400); cam.z += (bz - cam.z) * Math.min(1, dt * 1.5); const k = Math.min(1, dt * 5); cam.x += (p.x + p.vx * .16 * lead - cam.x) * k; cam.y += (p.y + p.vy * .16 * lead - cam.y) * k; shake = Math.max(0, shake - dt * .9);
    const z = cam.z, vw = W / S / z, vh = Hh / S / z / KY; const lx = Math.max(0, F + 4.5 - vw / 2), ly0 = -Math.max(0, F + 7 - vh / 2), ly1 = Math.max(0, F + 4.5 - vh / 2); const cx = Math.max(-lx, Math.min(lx, cam.x)) + (shake ? Math.sin(T * 71) * shake : 0), cy = Math.max(ly0, Math.min(ly1, cam.y)) + (shake ? Math.cos(T * 63) * shake : 0);
    q.setTransform(d * z, 0, 0, d * z, W * d / 2, Hh * d * .54); const X = x => (x - cx) * S, Y = y => (y - cy) * S * KY; const x0 = -W / 2 / z, y0 = -Hh * .54 / z, w = W / z, h = Hh / z; api.X = x => X(x) * z + W / 2; api.Y = y => Y(y) * z + Hh * .54;
    const inn = (x, y, m) => { const a = X(x), b = Y(y); return a > x0 - m * S && a < x0 + w + m * S && b > y0 - m * S && b < y0 + h + m * S; };
    // 地面
    { const n = 160, ox = X(0), oy = Y(0), F9 = F + .9, inX = x0 > X(-F9) && x0 + w < X(F9) && y0 > Y(-F9) && y0 + h < Y(F9); if (!inX) for (let i = Math.floor((x0 - ox) / n); i * n + ox < x0 + w; i++) for (let j = Math.floor((y0 - oy) / n); j * n + oy < y0 + h; j++) q.drawImage(grass, i * n + ox, j * n + oy, n + .6, n + .6); }
    { const a = X(-F - .9), b = Y(-F - .9), e = X(F + .9), f = Y(F + .9), xa = Math.max(a, x0), ya = Math.max(b, y0), xb = Math.min(e, x0 + w), yb = Math.min(f, y0 + h), n = 512, tw = n * .5; const ox = X(0), oy = Y(0); q.save(); q.beginPath(); q.rect(xa, ya, xb - xa, yb - ya); q.clip(); for (let i = Math.floor((xa - ox) / tw); i * tw + ox < xb; i++) for (let j = Math.floor((ya - oy) / tw); j * tw + oy < yb; j++) q.drawImage(sand, i * tw + ox, j * tw + oy, tw + .6, tw + .6);
      q.strokeStyle = 'rgba(255,255,255,.62)'; q.lineWidth = .1 * S; for (let i = 0; i < 4; i++) { el(q, ox, oy, (13 + i * 1.6) * S, (10 + i * 1.6) * S * KY); q.stroke(); } el(q, ox, oy, 4 * S, 4 * S * KY); q.stroke(); q.fillStyle = 'rgba(255,255,255,.62)'; for (let i = 0; i < 4; i++) q.fillRect(X(-.05 + 0), Y(10 + i * 1.6), .1 * S, 1.6 * S * KY); q.lineWidth = .08 * S; q.strokeRect(X(-F), Y(-F), F * 2 * S, F * 2 * S * KY); q.restore(); q.strokeStyle = 'rgba(84,72,36,.4)'; q.lineWidth = 3; q.strokeRect(a, b, e - a, f - b); }
    // 線
    for (const c of g.chalk) { if (!inn(c.x, c.y, .5)) continue; q.globalAlpha = Math.min(1, c.t / c.T * 2); im(q, SP.chalk[(c.x * 7 + c.y * 13 | 0) & 3], X(c.x), Y(c.y), .5, .5, 0, 1.15); } q.globalAlpha = 1;
    for (const f of polyF) { f.t += dt * 1.7; q.globalAlpha = Math.max(0, .55 * (1 - f.t)); q.fillStyle = '#fffdf0'; q.beginPath(); f.P.forEach((a, i) => i ? q.lineTo(X(a[0]), Y(a[1])) : q.moveTo(X(a[0]), Y(a[1]))); q.fill(); } q.globalAlpha = 1; polyF = polyF.filter(f => f.t < 1);
    // 大将が落ちてくる所
    const B = g.boss; for (const a of aims) { a.t += dt; const u = Math.min(1, a.t / 1.2); q.fillStyle = `rgba(120,40,30,${.1 + u * .22})`; el(q, X(a.x), Y(a.y), CORE.C.STOMP * S, CORE.C.STOMP * S * KY); q.fill(); q.strokeStyle = 'rgba(150,40,25,.85)'; q.lineWidth = 3; q.setLineDash([9, 7]); q.stroke(); q.setLineDash([]); el(q, X(a.x), Y(a.y), CORE.C.STOMP * S * u, CORE.C.STOMP * S * KY * u); q.stroke(); }
    // かげ
    const sh = (x, y, r, z_, a) => { const k = 1 + z_ * .15; q.globalAlpha = (a || 1) / (1 + z_ * .5); q.drawImage(SP.sh.c, X(x) + (r * .28 + z_ * .28) * S - r * 1.35 * k * S, Y(y) + (r * .1 + z_ * .14) * S - r * .78 * k * S, r * 2.7 * k * S, r * 1.56 * k * S); }; const V = [];
    for (const e of g.en) { if (e.dead || !inn(e.x, e.y, e.r * 2 + (e.k === 'boss' ? 6 : 1))) continue; V.push(e); if (e.k === 'ball') sh(e.x, e.y, .34, Math.abs(Math.sin(e.ph)) * .4); else if (e.k === 'mat') sh(e.x, e.y + .1, .75, 0); else if (e.k === 'hoop') sh(e.x, e.y, .4, 0, .7); else if (e.k === 'rope' || e.k === 'seg') sh(e.x, e.y, .34, 0, .8); else sh(e.x, e.y, e.k === 'boss' ? 2 : e.r, e.z || 0, 1); }
    sh(p.x, p.y, .42, 0); q.globalAlpha = 1;
    for (const c of g.hc) if (inn(c.x, c.y, .5)) { if (c.k === 'h') { const s = SP.hachi[c.c][(T * 7 + c.x * 3 | 0) & 3], big = c.v >= 5 ? 1.2 : .84; im(q, s, X(c.x), Y(c.y) - (c.got ? .3 * S : 0), .5, .6, 0, big); } else { sh(c.x, c.y, .4, 0); q.globalAlpha = 1; q.save(); q.translate(X(c.x), Y(c.y) - S * (.9 + .08 * Math.sin(T * 4))); q.translate(-.45 * S, -.1 * S); icon(q, c.k === 'mizu' ? 'suitou' : 'nakama', S * .95); q.restore(); } }
    // 奥から手前へ
    const L = V; L.push(p); for (const a of PROPS) if (inn(a[1], a[2], a[0] === 'school' ? 12 : 5)) L.push({ pr: a, x: a[1], y: a[2] }); L.sort((a, b) => a.y - b.y); const ropes = [];
    for (const e of L) { const x = X(e.x), y = Y(e.y);
      if (e === p) { kidNow(q, g, x, y, T, o); continue; }
      if (e.pr) { const a = e.pr; if (a[0] === 'crowd') im(q, SP.crowd[a[3]][(T * 3 + a[1] | 0) & 1], x, y, .5, .9); else if (a[0] === 'tent') im(q, SP.tent[a[3]], x, y, .5, .9); else if (a[0] === 'tree') im(q, SP.tree[a[3]], x, y, .5, .95); else im(q, SP[a[0]], x, y, .5, .96); continue; }
      const hit = e.hit > 0 ? e.hit / .16 : 0, st = e.stop > 0;
      if (e.k === 'ball') { const s = Math.sin(e.ph), up = st ? 0 : Math.abs(s) * .42, k = st ? 1 : 1 + (.16 - up) * .5; im(q, SP.ball[e.v], x, y - up * S * KZ + .06 * S, .5, .9, e.vx < 0, (1 + hit * .25) * (2 - k) * .5 + .5 * k + .02, k * (1 - hit * .2)); }
      else if (e.k === 'mat') im(q, SP.mat[st ? 0 : (e.ph / TAU * 8 | 0) & 7], x, y + (hit ? Math.sin(T * 60) * 1.5 : 0), .48, .72, e.vx < 0);
      else if (e.k === 'hoop') { const r = .52, hx = Math.cos(e.a), hy = Math.sin(e.a) * KY; q.save(); q.translate(x, y - r * S * KZ); q.transform(Math.abs(hx) < .2 ? .2 * (hx < 0 ? -1 : 1) : hx, hy, 0, KZ, 0, 0); q.rotate(e.ph); q.lineWidth = .15 * S; q.strokeStyle = 'rgba(60,25,40,.75)'; el(q, 0, 0, r * S, r * S); q.stroke(); q.lineWidth = .1 * S; q.strokeStyle = ['#e0559a', '#2f9ec4', '#e8a21f'][e.v % 3]; q.stroke(); q.strokeStyle = 'rgba(255,255,255,.85)'; q.setLineDash([.18 * S, .42 * S]); q.lineWidth = .06 * S; q.stroke(); q.setLineDash([]); q.restore(); }
      else if (e.k === 'box') { const n = Math.max(1, Math.ceil(e.hp / e.mh * 3)), a = st ? 0 : e.z, sqz = e.z > .02 ? 1 + e.z * .1 : 1 - Math.max(0, -Math.sin(e.ph)) * .1; im(q, SP.box[n - 1], x + (hit ? Math.sin(T * 60) * 2 : 0), y - a * S * KZ + .15 * S, .5, .95, e.vx < 0, 2 - sqz, sqz); }
      else if (e.k === 'big') { const a = Math.atan2(e.vy * KY, e.vx), f = ((e.ph / TAU * 20 | 0) % 20 + 20) % 20; q.save(); q.translate(x, y - e.r * S * .86); q.rotate(a - Math.PI / 2); const s = SP.big[e.v][f]; q.drawImage(s.c, -1.4 * S, -1.4 * S, 2.8 * S, 2.8 * S); q.rotate(-(a - Math.PI / 2)); q.drawImage(SP.shade.c, -1.4 * S, -1.4 * S, 2.8 * S, 2.8 * S); q.restore(); if (!st && Math.random() < dt * 22) puff(e.x - e.vx * .2 + Math.random() - .5, e.y - e.vy * .2, { r: .8, T: .6, vz: .8 }); }
      else if (e.k === 'rope') { const P = [e, ...e.segs].map(s => [X(s.x), Y(s.y) - .28 * S]); q.lineCap = q.lineJoin = 'round'; const pt = () => { q.beginPath(); q.moveTo(P[P.length - 1][0], P[P.length - 1][1]); for (let i = P.length - 2; i > 0; i--) q.quadraticCurveTo(P[i][0], P[i][1], (P[i][0] + P[i - 1][0]) / 2, (P[i][1] + P[i - 1][1]) / 2); q.lineTo(P[0][0], P[0][1]); }; pt(); q.lineWidth = .58 * S; q.strokeStyle = '#7c5426'; q.stroke(); q.lineWidth = .48 * S; q.strokeStyle = hit ? '#f2d9a4' : '#dcb676'; q.stroke(); q.strokeStyle = 'rgba(124,84,38,.75)'; q.lineWidth = .4 * S; q.setLineDash([.05 * S, .17 * S]); q.lineCap = 'butt'; q.stroke(); q.setLineDash([]); q.lineCap = 'round'; const t = P[P.length - 1]; q.fillStyle = '#c8352a'; el(q, t[0], t[1], .33 * S, .3 * S); q.fill(); el(q, P[0][0], P[0][1], .4 * S, .37 * S); q.fillStyle = '#e6c184'; q.fill(); q.lineWidth = .05 * S; q.strokeStyle = '#7c5426'; q.stroke(); q.save(); q.translate(P[0][0], P[0][1]); q.scale(S, S); eyes(q, 0, -.02, .19, e.vx > 0 ? 1 : -1, 1); q.restore(); }
      else if (e.k === 'boss') bossDraw(q, e, x, y, T, dt, hit);
      if (st && e.k !== 'seg' && e.k !== 'rope') { q.fillStyle = '#2c4c8c'; const hh = e.k === 'box' ? 1.6 : e.k === 'big' ? 2.7 : e.k === 'boss' ? 4.6 : .95; q.fillRect(x - 1.5, y - hh * S, 3, 7); q.fillRect(x - 1.5, y - hh * S + 9, 3, 3); } }
    // 投げた玉・バトン・声
    for (const b of g.ball) { const u = b.t, x = b.x0 + (b.x1 - b.x0) * u, y = b.y0 + (b.y1 - b.y0) * u, zz = .8 * (1 - u) + 4 * 1.3 * u * (1 - u); q.globalAlpha = .3; el(q, X(x), Y(y), .2 * S, .12 * S); q.fillStyle = '#4a2c34'; q.fill(); q.globalAlpha = 1; q.save(); q.translate(X(x), Y(y) - zz * S * KZ); q.rotate(u * 7); const r = .2 * S, gg = q.createRadialGradient(-r * .3, -r * .4, 0, 0, 0, r); gg.addColorStop(0, b.c ? '#fff' : '#ff9a80'); gg.addColorStop(1, b.c ? '#cdbf9e' : '#c03020'); q.fillStyle = gg; el(q, 0, 0, r, r); q.fill(); q.restore(); }
    for (const b of g.bat) { const x = X(b.x), y = Y(b.y) - .5 * S, L_ = Math.hypot(b.fx || 0, b.fy || 0) || 1, ux = (b.fx || 0) / L_, uy = (b.fy || 0) / L_ * KY; const gr = q.createLinearGradient(x, y, x - ux * 1.7 * S, y - uy * 1.7 * S); gr.addColorStop(0, 'rgba(255,196,70,.75)'); gr.addColorStop(1, 'rgba(255,196,70,0)'); q.strokeStyle = gr; q.lineWidth = .24 * S; q.lineCap = 'round'; q.beginPath(); q.moveTo(x, y); q.lineTo(x - ux * 1.7 * S, y - uy * 1.7 * S); q.stroke(); q.save(); q.translate(x, y); q.rotate(b.a); q.fillStyle = '#8a4a08'; q.beginPath(); q.roundRect(-.36 * S, -.1 * S, .72 * S, .2 * S, 3); q.fill(); q.fillStyle = '#f7ac28'; q.beginPath(); q.roundRect(-.34 * S, -.085 * S, .68 * S, .13 * S, 3); q.fill(); q.fillStyle = '#fff'; q.fillRect(-.06 * S, -.09 * S, .1 * S, .17 * S); q.restore(); }
    for (const v of g.wave) { const u = v.r / v.R; q.lineCap = 'round'; for (let i = 0; i < 3; i++) { const r = v.r - i * .42; if (r < .3) continue; q.globalAlpha = (1 - u * .75) * (1 - i * .27); q.strokeStyle = i ? '#ffd58a' : '#ef7f1a'; q.lineWidth = (5 - i) * (S / 30); q.beginPath(); const a0 = v.a - v.half, n = 26; for (let j = 0; j <= n; j++) { const a = a0 + v.half * 2 * j / n, rr = r + Math.sin(a * 16 + T * 20) * .07, xx = X(v.x + Math.cos(a) * rr), yy = Y(v.y + Math.sin(a) * rr) - .5 * S; j ? q.lineTo(xx, yy) : q.moveTo(xx, yy); } q.stroke(); } q.globalAlpha = 1; }
    // つぶ
    for (const f of FX) { f.t += dt; const u = f.t / f.T; if (u >= 1) continue; if (f.k === 'ring') { const r = f.r * (1 - (1 - u) ** 2); q.globalAlpha = 1 - u; q.strokeStyle = f.c; q.lineWidth = f.w * (1 - u * .6); if (f.dash) q.setLineDash([10, 8]); el(q, X(f.x), Y(f.y), r * S, r * S * KY); q.stroke(); q.setLineDash([]); continue; } f.x += f.vx * dt; f.y += f.vy * dt; f.z = Math.max(0, f.z + f.vz * dt); f.vx *= 1 - 3 * dt; f.vy *= 1 - 3 * dt; const r = f.r * (.6 + u * .9) * S; q.globalAlpha = (1 - u) * .9; q.drawImage(SP[f.k].c, X(f.x) - r, Y(f.y) - f.z * S - r * .8, r * 2, r * 1.6); } q.globalAlpha = 1; for (let i = FX.length - 1; i >= 0; i--) if (FX[i].t >= FX[i].T) FX.splice(i, 1);
    if (Math.hypot(p.vx, p.vy) > 2.5 && !g.over && Math.random() < dt * 14) puff(p.x - p.fx * .2, p.y - p.fy * .2, { r: .3, T: .4, vz: .5 });
    q.textAlign = 'center'; q.lineJoin = 'round'; for (const t of texts) { t.t += dt; const u = t.t / t.T; if (u >= 1) continue; const s = u < .12 ? .6 + u / .12 * .5 : 1.1 - Math.min(.1, (u - .12) * .6); q.save(); q.translate(X(t.x), Y(t.y) - u * 16); q.scale(s / z, s / z); q.globalAlpha = u > .7 ? (1 - u) / .3 : 1; q.font = `900 ${t.z}px "Hiragino Maru Gothic ProN","M PLUS Rounded 1c","Yu Gothic",sans-serif`; q.lineWidth = 5; q.strokeStyle = t.b; q.strokeText(t.s, 0, 0); q.fillStyle = t.c; q.fillText(t.s, 0, 0); q.restore(); } texts = texts.filter(t => t.t < t.T); q.globalAlpha = 1;
    // 見えない所から来る 大玉のしらせ
    q.setTransform(d, 0, 0, d, 0, 0); if (!o.demo) for (const e of g.en) if (e.k === 'big' && !e.dead) { const ex = api.X(e.x), ey = api.Y(e.y); if (ex > -20 && ex < W + 20 && ey > -10 && ey < Hh + 40) continue; const a = Math.atan2(ey - Hh / 2, ex - W / 2), m = Math.min((W / 2 - 26) / Math.abs(Math.cos(a) || .001), (Hh / 2 - 60) / Math.abs(Math.sin(a) || .001)), ax = W / 2 + Math.cos(a) * m, ay = Hh / 2 + Math.sin(a) * m; q.save(); q.translate(ax, ay); el(q, 0, 0, 14, 14); q.fillStyle = e.v ? '#f4eede' : '#d63a2a'; q.fill(); q.strokeStyle = '#fff'; q.lineWidth = 2.5; q.stroke(); q.rotate(a); poly(q, [18, -7], [27, 0], [18, 7]); q.fillStyle = '#8c2a20'; q.fill(); q.restore(); }
    if (flash > 0) { flash = Math.max(0, flash - dt * 2.2); const gg = q.createRadialGradient(W / 2, Hh / 2, Math.min(W, Hh) * .35, W / 2, Hh / 2, Math.max(W, Hh) * .7); gg.addColorStop(0, 'rgba(190,40,25,0)'); gg.addColorStop(1, `rgba(190,40,25,${.4 * flash})`); q.fillStyle = gg; q.fillRect(0, 0, W, Hh); }
    // 大群にうもれても 自分が見えるように、手前に相手がいる時だけ 自分をうすく重ねる
    if (!o.demo && !g.over) { let c = 0; for (const e of g.en) if (e.y > p.y && e.y - p.y < 1.9 && Math.abs(e.x - p.x) < 1.1) c++; if (c) { const x = api.X(p.x), y = api.Y(p.y); q.save(); q.translate(x, y); q.globalAlpha = .9; q.strokeStyle = '#fff'; q.lineWidth = 3; el(q, 0, 0, .72 * S, .6 * S); q.stroke(); q.globalAlpha = .82; kid(q, S * 1.22, { k: g.opt.kid || 0, fx: p.fx, fy: p.fy, ph: p.ph, sp: Math.hypot(p.vx, p.vy), t: T, hurt: p.inv > .2, act: 0 }); q.restore(); } }
    // かたづいた道具は 倉庫へ
    const hx = 25, hy = 46; bump = Math.max(0, bump - dt * 5); for (const f of fly) { f.t += dt / f.T; if (f.t < 0) continue; if (f.sx === undefined) { f.sx = api.X(f.x); f.sy = api.Y(f.y) - 10; } const u = Math.min(1, f.t), e = u < .35 ? 0 : ((u - .35) / .65) ** 2, up = Math.sin(Math.min(1, u / .5) * Math.PI / 2) * 46, x = f.sx + (hx - f.sx) * e + f.s * 14 * Math.min(1, u * 3) * (1 - e), y = f.sy + (hy - f.sy) * e - up * (1 - e); const s = f.k === 'ball' ? SP.ball[f.v] : f.k === 'mat' ? SP.mat[0] : f.k === 'box' ? SP.box[2] : f.k === 'big' ? SP.big[f.v][0] : f.k === 'tier' ? SP.tier : null, sc = 1 - e * (f.k === 'ball' ? .3 : .72); q.save(); q.translate(x, y); q.rotate(f.s * u * 5); if (s) q.drawImage(s.c, -s.w * S * sc / 2, -s.h * S * sc / 2, s.w * S * sc, s.h * S * sc); else { q.lineWidth = 6 * sc; q.strokeStyle = f.k === 'hoop' ? ['#e0559a', '#2f9ec4', '#e8a21f'][f.v % 3] : '#dcb676'; el(q, 0, 0, 14 * sc, 14 * sc); q.stroke(); } q.restore(); if (f.t >= 1) bump = 1; } fly = fly.filter(f => f.t < 1);
    if (!o.demo) { q.save(); q.translate(hx, hy); q.scale(1 + bump * .13, 1 - bump * .07); q.fillStyle = 'rgba(50,30,35,.3)'; el(q, 3, 15, 20, 5); q.fill(); q.fillStyle = '#eee6d4'; q.fillRect(-17, -6, 34, 21); q.fillStyle = '#2c211f'; q.fillRect(-10, 0, 20, 15); q.fillStyle = '#5b87a0'; q.fillRect(-16, 0, 6, 15); q.fillRect(10, 0, 6, 15); poly(q, [-21, -5], [-14, -15], [14, -15], [21, -5]); q.fillStyle = '#8b4a3a'; q.fill(); q.restore(); }
    return FX.length; }
  function kidNow(q, g, x, y, T, o) { const p = g.p; if (g.w.nawa && !g.over) { const r = g.w.nawa.r || 2, v = CORE.C.W.nawa.v(g.w.nawa.lv); for (let i = 0; i < v.n; i++) { const a = g.w.nawa.a + i * TAU / v.n; for (let j = 7; j >= 0; j--) { const b = a - j * .13; q.globalAlpha = j ? .15 * (1 - j / 8) : 1; q.beginPath(); const n = 12; for (let m = 1; m <= n; m++) { const u = m / n, aa = b - (1 - u) * -.0 - Math.sin(u * Math.PI * .5) * .5 + .5, xx = x + Math.cos(aa) * r * u * S, yy = y + Math.sin(aa) * r * u * S * KY - (.72 - u * .3) * S; m > 1 ? q.lineTo(xx, yy) : q.moveTo(xx, yy); } q.lineCap = q.lineJoin = 'round'; if (!j) { q.strokeStyle = '#7d3d1c'; q.lineWidth = .17 * S; q.stroke(); } q.strokeStyle = j ? '#fff0c0' : '#ffb845'; q.lineWidth = (j ? .3 : .1) * S; q.stroke(); } } q.globalAlpha = 1; }
    q.save(); q.translate(x, y); if (p.inv > 0 && !o.demo) q.globalAlpha = .62; if (g.over && !g.win) { q.translate(0, -.1 * S); q.rotate(-1.35); } kid(q, S * 1.22, { k: g.opt.kid || 0, fx: p.fx, fy: p.fy, ph: p.ph, sp: g.over ? 0 : Math.hypot(p.vx, p.vy), t: T, hurt: p.inv > .2, act: g.over && g.win ? 1 : 0 }); q.restore();
    if (!o.demo && !g.over) { const w = 1.5 * S, u = Math.max(0, p.hp / p.mh); q.fillStyle = 'rgba(50,28,30,.75)'; q.beginPath(); q.roundRect(x - w / 2 - 1.5, y + .24 * S, w + 3, 8, 4); q.fill(); q.fillStyle = u > .5 ? '#5cc06a' : u > .25 ? '#f0b428' : '#e8503a'; q.beginPath(); q.roundRect(x - w / 2, y + .24 * S + 1.5, Math.max(3, w * u), 5, 2.5); q.fill(); } }
  function bossDraw(q, e, x, y, T, dt, hit) { sq = Math.max(0, sq - dt * 4); lidZ = Math.max(0, lidZ - dt * 1.4); const n = e.tier, aim = e.st === 'aim' ? Math.min(1, (1.15 - e.tm) / .6) : 0, op = e.st === 'open' ? Math.min(1, (.7 - e.tm) / .4) : lidZ, ky = 1 - aim * .22 - sq * .25 + Math.min(.12, (e.z || 0) * .03), kx = 1 + aim * .1 + sq * .14, yy = y - (e.z || 0) * S * KZ + .4 * S, lean = Math.sin(T * 6) * .02 + (hit ? Math.sin(T * 50) * .015 : 0); q.save(); q.translate(x, yy); q.transform(1, 0, lean, 1, 0, 0); q.scale((e.vx < 0 ? -1 : 1) * kx, ky); const s = SP.boss[n]; q.drawImage(s.c, -2 * S, -4 * S, s.w * S, s.h * S); q.translate(0, -(n * BT + op * .8) * S); q.rotate(op * -.16); const l = SP.lid, ls = (bossW(n - 1 + (8 - n) * .55) - .1) / 2.5; q.scale(ls, 1); q.drawImage(l.c, -1.7 * S, -1.42 * S, l.w * S, l.h * S); q.restore(); }
  const api = { frame, event, reset, size, icon, kid, KY, KD, RM, el, poly, get S() { return S; }, get SP() { return SP; }, build, X: null, Y: null, cam };
  return api;
})();
"""

MAIN = r"""
//MAIN ＝ 画面・操作・音・記録
(() => {
  const $ = i => document.getElementById(i), C = CORE.C, W = C.W, cv = $('tsC'), stage = $('tsStage'), RM = DRAW.RM, MOB = () => innerWidth < 760;
  const KEY = 'simulab:taiiku-survivor'; let sv = { best: {}, fu: [], plays: 0, kid: 2, lv: 'e' }; try { sv = Object.assign(sv, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { } const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  if (!C.KID[sv.kid]) sv.kid = 2; if (!C.LV[sv.lv]) sv.lv = 'e';
  let g, st = 'demo', demo, acc = 0, last = 0, T = 0, slow = 0, vis = true, seedN = (Date.now() % 1e6) | 0, streak = 0, streakT = 0, cost = [], openAt = 0, hitstop = 0, lastStep = 0, cnt = 0;
  const mmss = t => (t / 60 | 0) + ':' + String(Math.floor(t % 60)).padStart(2, '0');

  // ---- 音（はじめは消音） ----
  let AC = null, snd = false, mg = null, nb = null, beatT = 0, beatI = 0; const lastS = {};
  function audio() { if (!AC) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; AC = new A(); mg = AC.createGain(); mg.gain.value = .5; const co = AC.createDynamicsCompressor(); mg.connect(co); co.connect(AC.destination); nb = AC.createBuffer(1, AC.sampleRate * .6, AC.sampleRate); const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (AC.state === 'suspended') AC.resume(); return true; }
  function tone(f, t, v, ty, f2, at) { if (!snd || !AC) return; const o = AC.createOscillator(), a = AC.createGain(), n = AC.currentTime + (at || 0); o.type = ty || 'triangle'; o.frequency.setValueAtTime(f, n); if (f2) o.frequency.exponentialRampToValueAtTime(f2, n + t); a.gain.setValueAtTime(.0001, n); a.gain.exponentialRampToValueAtTime(v, n + .008); a.gain.exponentialRampToValueAtTime(.0001, n + t); o.connect(a); a.connect(mg); o.start(n); o.stop(n + t + .03); }
  function noise(t, v, f, q, at) { if (!snd || !AC) return; const s = AC.createBufferSource(), b = AC.createBiquadFilter(), a = AC.createGain(), n = AC.currentTime + (at || 0); s.buffer = nb; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q || 1; a.gain.setValueAtTime(v, n); a.gain.exponentialRampToValueAtTime(.0001, n + t); s.connect(b); b.connect(a); a.connect(mg); s.start(n); s.stop(n + t); }
  const lim = (k, ms) => { const n = performance.now(); if (n - (lastS[k] || 0) < ms) return false; lastS[k] = n; return true; }, PEN = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24];
  function sfx(e) { const k = e[0]; if (!snd) return; if (k === 'tidy') { if (!lim('t', 55)) return; const n = PEN[Math.min(10, streak / 3 | 0)]; tone(392 * 2 ** (n / 12), .11, .16, 'triangle', 392 * 2 ** (n / 12) * 1.35); noise(.05, .12, 1300, 1); if (e[3] !== 'ball') tone(110, .2, .3, 'sine', 60); }
    else if (k === 'got') { if (lim('g', 60)) tone(1320, .07, .06, 'sine', 1760); } else if (k === 'loop') { [0, 4, 7, 12].forEach((n, i) => tone(523 * 2 ** (n / 12), .22, .18, 'triangle', 0, i * .05)); noise(.3, .22, 700, .7); } else if (k === 'fue') { for (let i = 0; i < 7; i++) tone(i % 2 ? 2550 : 2380, .04, .07, 'square', 0, i * .03); } else if (k === 'koe') { if (lim('k', 300)) { tone(230, .2, .13, 'sawtooth', 330); noise(.2, .12, 900, 1.4); } } else if (k === 'nage') noise(.09, .07, 1900, 1.5); else if (k === 'pon') { if (lim('p', 70)) tone(170, .08, .16, 'sine', 90); } else if (k === 'bat') tone(700, .08, .09, 'square', 1000); else if (k === 'hand') { if (lim('h', 50)) tone(1500, .04, .09, 'square'); } else if (k === 'nawa') { if (lim('n', 200)) noise(.13, .07, 750, 2); }
    else if (k === 'hurt') { tone(190, .22, .34, 'sawtooth', 80); noise(.12, .22, 400, .8); } else if (k === 'stomp') { tone(75, .5, .75, 'sine', 32); noise(.35, .5, 180, .6); } else if (k === 'don') { if (lim('d', 120)) tone(95, .1, .1, 'sine', 55); } else if (k === 'tier') { tone(240, .3, .3, 'square', 120); noise(.2, .25, 600, 1); } else if (k === 'lv') [0, 4, 7].forEach((n, i) => tone(659 * 2 ** (n / 12), .16, .16, 'triangle', 0, i * .07)); else if (k === 'fuse') [0, 4, 7, 12, 16].forEach((n, i) => tone(523 * 2 ** (n / 12), .35, .2, 'triangle', 0, i * .07)); else if (k === 'mizu') { tone(500, .1, .15, 'sine', 900); tone(700, .1, .15, 'sine', 1200, .1); } else if (k === 'boss' || k === 'jump') tone(120, .5, .35, 'sawtooth', k === 'jump' ? 300 : 60); else if (k === 'win') [[659, 0], [523, .42], [587, .84], [392, 1.26], [392, 1.9], [587, 2.32], [659, 2.74], [523, 3.16]].forEach(a => { tone(a[0], .8, .22, 'sine', 0, a[1]); tone(a[0] * 2.76, .3, .04, 'sine', 0, a[1]); }); else if (k === 'lose') [392, 349, 311, 262].forEach((f, i) => tone(f, .26, .2, 'triangle', 0, i * .18)); }
  function beat(dt) { if (!snd || !AC || st !== 'play') return; beatT -= dt; if (beatT > 0) return; const bpm = 104 + Math.min(44, g.t / 300 * 44) + (g.boss ? 8 : 0); beatT += 30 / bpm; const i = beatI++ % 16; if ([0, 6, 8, 14].includes(i)) tone(110, .16, .2, 'sine', 55); if (i % 4 === 2) noise(.05, .045, 3600, 2); if (g.t > 60 && (i === 4 || i === 12)) noise(.09, .1, 1200, 1); if (g.t > 120 && i % 2 === 0) { const m = [0, 0, 7, 5, 0, 3, 7, 10][i / 2]; tone(147 * 2 ** (m / 12), .13, .055, 'triangle'); } }

  // ---- 操作：画面のどこでも、なぞった向きへ走る ----
  let joy = null; const keys = {}; const KM = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1], a: [-1, 0], d: [1, 0], w: [0, -1], s: [0, 1] };
  const touchMode = () => { cv.style.touchAction = st === 'play' || st === 'pick' ? 'none' : 'pan-y'; };
  cv.addEventListener('pointerdown', e => { if (st !== 'play') return; e.preventDefault(); const r = cv.getBoundingClientRect(); joy = { id: e.pointerId, x: e.clientX - r.left, y: e.clientY - r.top, dx: 0, dy: 0 }; try { cv.setPointerCapture(e.pointerId); } catch (_) { } $('tsHint').classList.remove('on'); });
  cv.addEventListener('pointermove', e => { if (!joy || e.pointerId !== joy.id) return; const r = cv.getBoundingClientRect(); let dx = e.clientX - r.left - joy.x, dy = e.clientY - r.top - joy.y; const m = Math.hypot(dx, dy), R = 44; if (m > R) { joy.x += dx * (1 - R / m); joy.y += dy * (1 - R / m); dx *= R / m; dy *= R / m; } joy.dx = dx / R; joy.dy = dy / R; });
  const up = e => { if (joy && e.pointerId === joy.id) joy = null; }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('lostpointercapture', up);
  addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (st === 'play' && KM[k]) { keys[k] = 1; e.preventDefault(); $('tsHint').classList.remove('on'); } else if (st === 'pick' && '123'.includes(k)) choose(+k - 1); else if ((k === 'Escape' || k === 'p') && (st === 'play' || st === 'pause')) pause(st === 'play'); });
  addEventListener('keyup', e => { delete keys[e.key.length === 1 ? e.key.toLowerCase() : e.key]; }); addEventListener('blur', () => { for (const k in keys) delete keys[k]; joy = null; });
  function input() { let x = 0, y = 0; for (const k in keys) { x += KM[k][0]; y += KM[k][1]; } if (joy) { const m = Math.hypot(joy.dx, joy.dy); if (m > .16) { const q = Math.min(1, m * 1.25) / m; x = joy.dx * q; y = joy.dy * q; } } return [x, y]; }

  // ---- はじまり・おわり ----
  const hole = document.createElement('div'); function full(on) { if (on && stage.parentNode !== document.body) { hole.style.height = stage.offsetHeight + 'px'; stage.replaceWith(hole); document.body.append(stage); } else if (!on && stage.parentNode === document.body) hole.replaceWith(stage); stage.classList.toggle('full', on); document.documentElement.style.overflow = on ? 'hidden' : ''; DRAW.size(cv); }
  const show = (id, on) => { $(id).hidden = !on; };
  function newDemo() { g = CORE.make({ lv: 'n', seed: 40 + (seedN % 7), kid: sv.kid }); demo = CORE.bot(2, 3); for (const k of ['nawa', 'tama', 'koe']) g.w[k] = { lv: 2, t: .3, a: 0 }; g.order[5] = g.order[6] = 'mix'; g.t = 150; g.p.hp = g.p.mh = 99999; for (let i = 0; i < 520; i++) { const m = demo.move(g); if (g.pick) g.choose(0); g.step(m[0], m[1]); } g.ev.length = 0; DRAW.reset(g.p); }
  function start() { if (snd) audio(); st = 'play'; seedN = (seedN * 16807 + 11) % 2147483647; g = CORE.make({ lv: sv.lv, kid: sv.kid, seed: seedN }); DRAW.reset(g.p); sv.plays++; save(); streak = 0; joy = null; acc = 0; show('tsStart', false); show('tsEnd', false); show('tsPick', false); show('tsHud', true); show('tsBtns', true); if (MOB()) full(true); else stage.scrollIntoView({ block: 'center', behavior: 'auto' }); $('tsHint').classList.add('on'); hudKey = ''; touchMode(); banner('四方から来るぞ！ 5分間 にげきろう'); }
  function pause(on) { if (on && st === 'play') { st = 'pause'; joy = null; show('tsPause', true); } else if (!on && st === 'pause') { st = 'play'; show('tsPause', false); } touchMode(); }
  function quit() { full(false); show('tsPause', false); show('tsHud', false); show('tsBtns', false); show('tsEnd', false); show('tsPick', false); show('tsStart', true); st = 'demo'; newDemo(); touchMode(); }
  let banT; function banner(s) { const b = $('tsBan'); b.textContent = s; b.classList.add('on'); clearTimeout(banT); banT = setTimeout(() => b.classList.remove('on'), 2300); }
  const PN = { ball: '玉入れの玉の にげだし', mat: 'マットの行進', hoop: 'フープ競走', rope: '走る綱', box: 'とび箱のジャンプ', big: '大玉ころがし', mix: '入りみだれ', all: '全員集合', boss: 'とび箱大将' };

  // ---- 3まいのカード ----
  const owner = k => W[k] ? W[k] : C.PAS[k];
  function icv(k, s, k2) { const c = document.createElement('canvas'), d = Math.min(2, devicePixelRatio || 1); c.width = c.height = s * d; c.style.width = c.style.height = s + 'px'; const q = c.getContext('2d'); q.scale(d, d); if (k2) { q.save(); q.translate(0, 0); DRAW.icon(q, k, s * .62); q.restore(); q.translate(s * .38, s * .38); DRAW.icon(q, k2, s * .62); } else DRAW.icon(q, k, s); return c; }
  function hint(k) { // この わざを取ると どの合体に近づくか
    const L = C.FU.filter(f => f.p.includes(k) && g.w[f.p[0] === k ? f.p[1] : f.p[0]] && !g.fu.some(a => { const z = C.FU.find(q => q.id === a); return z.p.includes(f.p[0]) || z.p.includes(f.p[1]); })); if (!L.length) return ''; L.sort((a, b) => Math.max(...b.p.map(q => g.w[q] ? g.w[q].lv : 0)) - Math.max(...a.p.map(q => g.w[q] ? g.w[q].lv : 0))); const f = L[0], o = f.p[0] === k ? f.p[1] : f.p[0], me = (g.w[k] ? g.w[k].lv : 0) + 1, ot = g.w[o].lv; return [`合体「${f.n}」：`, `これ Lv${Math.min(me, 3)}/3・`, `${W[o].n} Lv${Math.min(ot, 3)}/3`]; }
  function cards() { st = 'pick'; $('tsHint').classList.remove('on'); openAt = performance.now(); joy = null; const L = $('tsCards'); L.textContent = ''; g.pick.forEach((c, i) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'ts-card ' + c[0]; let n, t, s, h = '', ic; if (c[0] === 'w') { const w = W[c[1]], lv = g.w[c[1]] ? g.w[c[1]].lv : 0; n = w.n; t = lv ? `Lv${lv} → ${lv + 1}` : '新しいわざ'; s = lv ? w.up[lv] : w.s; h = hint(c[1]); ic = icv(c[1], 54); } else if (c[0] === 'p') { const w = C.PAS[c[1]], lv = g.pas[c[1]] || 0; n = w.n; t = `からだ ${lv + 1}/3`; s = w.s; ic = icv(c[1], 54); } else { const f = C.FU.find(q => q.id === c[1]); n = f.n; t = '合体'; s = f.s; h = f.p.map(k => W[k].n).join(' ＋ '); ic = icv(f.p[0], 54, f.p[1]); } b.append(ic); const d = document.createElement('div'); const e1 = document.createElement('b'), e2 = document.createElement('i'), e3 = document.createElement('p'); e1.textContent = n; e2.textContent = t; e3.textContent = s; d.append(e1, e2, e3); if (h) { const e4 = document.createElement('small'); (Array.isArray(h) ? h : [h]).forEach(x => { const z = document.createElement('span'); z.textContent = x; z.style.display = 'inline-block'; e4.append(z); }); d.append(e4); } b.append(d); b.addEventListener('click', () => choose(i)); L.append(b); }); $('tsRe').textContent = `えらびなおす（あと${g.reroll}回）`; $('tsRe').disabled = !g.reroll; show('tsPick', true); }
  function choose(i) { if (st !== 'pick' || performance.now() - openAt < 320) return; const c = g.choose(i); if (!c) return; show('tsPick', false); st = 'play'; last = 0; if (c[0] === 'f') { const f = C.FU.find(q => q.id === c[1]); banner('合体！「' + f.n + '」'); if (!sv.fu.includes(c[1])) { sv.fu.push(c[1]); save(); zukan(); } } hudKey = ''; touchMode(); }
  $('tsRe').addEventListener('click', () => { if (performance.now() - openAt < 320) return; g.again(); cards(); });

  // ---- 画面の数字 ----
  let hudKey = '';
  function hud() { const a = mmss(Math.max(0, C.TIME - g.t)); if ($('tsTime').textContent !== a) $('tsTime').textContent = a; const n = String(g.tidy); if ($('tsN').textContent !== n) $('tsN').textContent = n; $('tsXp').style.transform = `scaleX(${Math.min(1, g.xp / g.need)})`; const l = 'Lv' + g.lv; if ($('tsLv').textContent !== l) $('tsLv').textContent = l; const B = g.boss; $('tsBoss').hidden = !B; if (B) $('tsBossB').style.transform = `scaleX(${Math.max(0, B.hp / B.mh)})`; const k = JSON.stringify([g.w && Object.keys(g.w).map(q => [q, g.w[q].lv]), g.fu]); if (k !== hudKey) { hudKey = k; const L = $('tsW'); L.textContent = ''; for (const w in g.w) { const d = document.createElement('span'); if (g.fu.some(id => C.FU.find(f => f.id === id).p.includes(w))) d.className = 'fu'; d.append(icv(w, 25)); const s = document.createElement('i'); s.textContent = g.w[w].lv; d.append(s); L.append(d); } } }

  // ---- おわり ----
  const BY = Object.assign({}, Object.fromEntries(Object.entries(C.TY).map(a => [a[0], a[1].n])));
  const TIP = { ball: '玉は、かたまると すき間がなくなります。まとまる前に、横へぬけよう。', mat: 'マットは おそいので、大きく円をかくと、うしろに集まります。', hoop: 'フープは まっすぐしか進めません。横へ2歩で よけられます。', box: 'とび箱が進むのは、とんでいる間だけ。着地した時に 横をぬけよう。', big: '大玉は 急に曲がれません。来る向きと 直角に走ろう。', rope: '綱は、頭のうしろが いちばん広くあいています。輪が小さくなる前に ぬけよう。', boss: '赤い輪が見えたら、輪の外へ。着地のあとは 少し止まります。' };
  let R = null;
  function finish() { st = 'end'; joy = null; const b = sv.best[sv.lv] || { t: 0, n: 0, b: 0 }, t = Math.min(C.TIME, g.t), nw = [];
    if (g.win && !b.w) nw.push('はじめて 生きのこった'); if (!g.win && t > b.t + .5 && b.t > 0) nw.push('時間の自己ベスト'); if (g.tidy > b.n && b.n > 0) nw.push('片づけた数の自己ベスト'); const nb = { t: Math.max(b.t, g.win ? C.TIME : t), n: Math.max(b.n, g.tidy), w: b.w || g.win ? 1 : 0, b: b.b || g.bossOut ? 1 : 0 }; sv.best[sv.lv] = nb; save();
    const tu = g.turn, s = tu.ci + tu.st + tu.zi || 1; R = { win: g.win, boss: g.bossOut, t, n: g.tidy, by: g.hurtBy, path: g.path.slice(), ci: Math.round(tu.ci / s * 100), st: Math.round(tu.st / s * 100), loops: g.loops, best: g.best, dmg: g.dmgBy, w: g.w, fu: g.fu.slice(), kid: sv.kid, lv: sv.lv, lvl: g.lv, kinds: g.by }; R.zi = 100 - R.ci - R.st;
    $('tsEndT').textContent = g.bossOut ? 'とび箱大将も 片づけた！' : g.win ? '5分間、生きのこった！' : 'つかまった…'; $('tsEnd').className = 'ts-ov ' + (g.win ? 'win' : 'lose'); const stars = (g.win ? 1 : 0) + (g.bossOut ? 1 : 0) + (g.win && g.p.hp >= g.p.mh * .5 ? 1 : 0); $('tsStar').textContent = g.win ? '★'.repeat(stars) + '☆'.repeat(3 - stars) : ''; $('tsE1').textContent = mmss(t); $('tsE2').textContent = g.tidy; $('tsE3').textContent = 'Lv' + g.lv; $('tsNew').textContent = nw.join('・'); $('tsTip').textContent = g.win ? (g.bossOut ? '体力を半分より多くのこすと、★がもう1つ。' : 'つぎは、とび箱大将を 時間内に片づけてみよう。') : `さいごは ${BY[g.hurtBy] || '道具'}。${TIP[g.hurtBy] || ''}`; setTimeout(() => { if (st === 'end') { show('tsEnd', true); show('tsHud', false); show('tsBtns', false); touchMode(); } }, g.win ? 1500 : 1000); detail(); bests(); }
  function detail() { show('tsDetail', !!R); if (!R) return; const c = $('tsMap'), d = Math.min(2, devicePixelRatio || 1), r = c.getBoundingClientRect(), w = r.width || 300, h = 250; c.width = w * d; c.height = h * d; const q = c.getContext('2d'); q.scale(d, d); q.fillStyle = '#dcbd8c'; q.fillRect(0, 0, w, h); const s = (h - 16) / (CORE.F * 2), X = x => w / 2 + x * s * 1.15, Y = y => h / 2 + y * s; q.strokeStyle = 'rgba(255,255,255,.75)'; q.lineWidth = 1.5; DRAW.el(q, X(0), Y(0), 13 * s * 1.15, 10 * s); q.stroke(); q.strokeRect(X(-24), Y(-24), 48 * s * 1.15, 48 * s); const P = R.path, n = P.length; q.lineCap = 'round'; for (let i = 1; i < n; i++) { const u = i / n; q.strokeStyle = `hsl(${215 - u * 205},62%,${42 - u * 4}%)`; q.lineWidth = 2; q.beginPath(); q.moveTo(X(P[i - 1][0]), Y(P[i - 1][1])); q.lineTo(X(P[i][0]), Y(P[i][1])); q.stroke(); } if (n) { q.fillStyle = '#b83222'; DRAW.el(q, X(P[n - 1][0]), Y(P[n - 1][1]), 5, 5); q.fill(); q.strokeStyle = '#fff'; q.stroke(); }
    $('tsHowRun').textContent = `まっすぐ ${R.st}%・円をえがく ${R.ci}%・切りかえす ${R.zi}%。` + (R.loops ? `「かこみ」${R.loops}回${R.best ? `（いちどに 最高${R.best}こ）` : ''}。` : ''); const L = $('tsBars'); L.textContent = ''; const E = Object.entries(R.dmg).sort((a, b) => b[1] - a[1]), S = E.reduce((a, b) => a + b[1], 0) || 1; for (const [k, v] of E) { const o = document.createElement('div'); o.append(icv(k, 24)); const b = document.createElement('span'), i = document.createElement('i'), t = document.createElement('em'); b.textContent = W[k].n; i.style.width = Math.max(2, v / E[0][1] * 100) + '%'; t.textContent = Math.round(v / S * 100) + '%'; const bx = document.createElement('u'); bx.append(i); o.append(b, bx, t); L.append(o); } }
  function bests() { const L = $('tsBest'); L.textContent = ''; for (const k in C.LV) { const b = sv.best[k], d = document.createElement('div'); d.innerHTML = `<b>${C.LV[k].n}</b><span>${b ? (b.w ? '生きのこり達成' + (b.b ? '・大将も' : '') : mmss(b.t)) : 'まだ'}</span><small>${b ? b.n + 'こ 片づけ' : ''}</small>`; L.append(d); } }
  function zukan() { const L = $('tsZ'); L.textContent = ''; C.FU.forEach(f => { const got = sv.fu.includes(f.id), d = document.createElement('div'); d.className = got ? 'got' : ''; d.append(icv(f.p[0], 48, f.p[1])); const b = document.createElement('b'), s = document.createElement('small'); b.textContent = got ? f.n : '？？？'; s.textContent = f.p.map(k => W[k].n).join(' ＋ '); d.append(b, s); if (got) { const p = document.createElement('small'); p.textContent = f.s; p.className = 'd'; d.append(p); } L.append(d); }); $('tsZn').textContent = `${sv.fu.length}/${C.FU.length}`; }

  // ---- えらぶ ----
  function kids() { const L = $('tsKids'); L.textContent = ''; C.KID.forEach((k, i) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-pressed', i === sv.kid); b.className = i === sv.kid ? 'on' : ''; const c = document.createElement('canvas'), d = Math.min(2, devicePixelRatio || 1); c.width = 66 * d; c.height = 70 * d; c.style.cssText = 'width:66px;height:70px'; const q = c.getContext('2d'); q.scale(d, d); q.fillStyle = 'rgba(74,44,52,.2)'; DRAW.el(q, 37, 63, 19, 5); q.fill(); q.translate(32, 63); DRAW.kid(q, 34, { k: i, fx: .45, fy: .89, ph: .35, sp: 2.2, t: .3 }); b.append(c); const n = document.createElement('b'), s = document.createElement('small'); n.textContent = k.n; s.textContent = W[k.w].n; b.append(n, s); b.addEventListener('click', () => { sv.kid = i; save(); kids(); if (st === 'demo') g.opt.kid = i; }); L.append(b); }); const k = C.KID[sv.kid]; $('tsKs').textContent = `${k.n}：さいしょのわざ「${W[k.w].n}」（${W[k.w].s}）。${k.s}。`; $('tsGoS').textContent = `${k.n}・${C.LV[sv.lv].n}`; }
  function lvs() { document.querySelectorAll('[data-lv]').forEach(b => { b.classList.toggle('on', b.dataset.lv === sv.lv); b.setAttribute('aria-pressed', b.dataset.lv === sv.lv); }); }
  document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { sv.lv = b.dataset.lv; save(); lvs(); kids(); }));
  $('tsGo').addEventListener('click', start); $('tsAgain').addEventListener('click', start); $('tsPau').addEventListener('click', () => pause(st === 'play')); $('tsRes').addEventListener('click', () => pause(false)); $('tsQuit').addEventListener('click', quit);
  $('tsBack').addEventListener('click', () => { quit(); if (R) $('tsDetail').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); });
  $('tsSnd').addEventListener('click', () => { snd = !snd; if (snd) snd = audio() !== false; $('tsSnd').setAttribute('aria-pressed', snd); $('tsSnd').classList.toggle('on', snd); $('tsSnd').setAttribute('aria-label', snd ? '音を消す' : '音を出す'); if (snd) tone(660, .12, .15); });

  // ---- くりかえし ----
  function events() { for (const e of g.ev) { DRAW.event(e); if (st === 'demo') continue; if (e[0] === 'tidy') { streak = T - streakT < .8 ? streak + 1 : 0; streakT = T; } sfx(e); if (e[0] === 'prog') banner(`プログラム${e[1] + 1}番　${PN[e[3]]}`); else if (e[0] === 'boss') banner('とび箱大将が 来た！'); else if (e[0] === 'loop' && e[3] >= 8) hitstop = .09; else if (e[0] === 'tier' || e[0] === 'bossout') hitstop = .12; else if (e[0] === 'hurt' && navigator.vibrate && navigator.userActivation && navigator.userActivation.hasBeenActive) { try { navigator.vibrate(30); } catch (_) { } } } g.ev.length = 0; }
  function loop(now) { requestAnimationFrame(loop); if (!vis || document.hidden) { last = 0; return; } const dt = last ? Math.min(.05, (now - last) / 1000) : .016; last = now; const t0 = performance.now(); if (st === 'pause') return; T += dt;
    let sp = 1; if (hitstop > 0) { hitstop -= dt; sp = .25; } if (st !== 'pick') acc += dt * sp; let n = 0; const m = st === 'demo' ? null : input();
    if (st === 'play' || st === 'demo') { while (acc >= CORE.DT && n < 4) { acc -= CORE.DT; n++; if (st === 'demo') { const q = demo.move(g); g.step(q[0], q[1]); if (g.pick) g.choose(0); g.p.hp = g.p.mh; if (g.t > 205 || g.en.length > 340) newDemo(); } else { g.step(m[0], m[1]); if (g.pick || g.over) break; } } if (n === 4) acc = 0; } else acc = 0;
    events(); if (st === 'play') { beat(dt); } const t1 = performance.now(); DRAW.frame(cv, g, st === 'pick' ? 0 : dt * sp, { time: T, demo: st === 'demo' }); if (joy) { const q = cv.getContext('2d'); q.globalAlpha = .34; q.fillStyle = '#3a2428'; DRAW.el(q, joy.x, joy.y, 44, 44); q.fill(); q.globalAlpha = .8; q.fillStyle = '#fff7e6'; DRAW.el(q, joy.x + joy.dx * 44, joy.y + joy.dy * 44, 19, 19); q.fill(); q.globalAlpha = 1; }
    if (st !== 'demo' && st !== 'end') hud(); const t2 = performance.now(); cost.push([t1 - t0, t2 - t1]); if (cost.length > 120) cost.shift(); if (st === 'play') { if (g.over) finish(); else if (g.pick) cards(); } }
  addEventListener('resize', () => { DRAW.size(cv); detail(); LAB.draw(); }); new IntersectionObserver(e => { vis = e[0].isIntersecting; if (!vis && st === 'play') pause(true); }, { threshold: .02 }).observe(stage); document.addEventListener('visibilitychange', () => { if (document.hidden && st === 'play') pause(true); });

  // ---- 実験：逃げ方の数学 ----
  const LAB = (() => { const c = $('lbC'), MC = ['#d2452f', '#2566b0', '#1f8a52'], MN = ['まっすぐ', '円をえがく', 'すき間をぬける'], o = { n: 20, k: .8, side: 0, sel: 0, R: C.LAB.R }; let run = [], tick = 0, job = 0, on = false, t = 0, lt = 0, sum = null, tm;
    const RUNS = 6; function calc() { const id = ++job; t = 0; run = [0, 1, 2].map(m => CORE.lab({ n: o.n, k: o.k, side: o.side, R: o.R, mode: m, seed: 11, snap: true })); sum = [[], [], []]; $('lbO').textContent = '計算中…'; let i = 0; const nx = () => { if (id !== job) return; const t0 = performance.now(); while (i < RUNS * 3 && performance.now() - t0 < 14) { sum[i % 3].push(CORE.lab({ n: o.n, k: o.k, side: o.side, R: o.R, mode: i % 3, seed: 100 + (i / 3 | 0) * 17 }).t); i++; } bars(); if (i < RUNS * 3) setTimeout(nx, 0); else say(); }; nx(); draw(); }
    const av = m => sum[m].length ? sum[m].reduce((a, b) => a + b, 0) / sum[m].length : 0, T_ = C.LAB.T;
    function bars() { const L = $('lbB'); if (!L.children.length) MN.forEach((n, i) => { const d = document.createElement('button'); d.type = 'button'; d.innerHTML = `<b></b><u><i style="background:${MC[i]}"></i></u><em></em>`; d.firstChild.textContent = n; d.firstChild.style.color = MC[i]; d.addEventListener('click', () => { o.sel = i; t = 0; bars(); }); L.append(d); }); [...L.children].forEach((d, i) => { const a = av(i); d.classList.toggle('on', o.sel === i); d.children[1].firstChild.style.width = a / T_ * 100 + '%'; d.children[2].textContent = sum[i].length ? (a > T_ - .05 ? T_ + '秒 にげきった' : a.toFixed(1) + '秒') : '…'; }); }
    function say() { const a = [0, 1, 2].map(av), b = a.indexOf(Math.max(...a)), all = a.every(x => x > T_ - .05), one = o.n === 1 && o.k < 1; $('lbO').textContent = (all ? `この条件では、どの逃げ方でも ${T_}秒 逃げきりました。` : `いちばん長くもったのは「${MN[b]}」（平均 ${a[b].toFixed(1)}秒）。`) + (o.k >= 1 ? '相手のほうが速いか同じなので、いつかは追いつかれやすくなります。' : '') + (o.side && o.k < 1 && o.n > 1 && a[1] < T_ - .05 && o.R < 8 ? '円は 負けました。「円の大きさ」を大きくすると、どうなる？' : '') + (o.side && o.k < 1 && o.n > 1 && a[1] > T_ - .05 && o.R >= 7 ? '円も、大きければ 逃げきれます。' : '') + (one && !run[1].hit ? `円で逃げると、相手は 半径 ${(o.R * o.k).toFixed(1)} m の小さい円に入ります（計算の答え ${run[1].rc.toFixed(1)} m）。` : ''); }
    function draw() { const d = Math.min(2, devicePixelRatio || 1), r = c.getBoundingClientRect(), w = r.width, h = r.height; if (!w || !run.length) return; if (c.width !== Math.round(w * d)) { c.width = w * d; c.height = h * d; } const q = c.getContext('2d'); q.setTransform(d, 0, 0, d, 0, 0); q.fillStyle = '#ead3a6'; q.fillRect(0, 0, w, h); const R0 = run[o.sel], i = Math.min(R0.snap.length - 1, Math.floor(t * 10)), P = R0.tr[Math.min(R0.tr.length - 1, i + 1)], S = Math.min(w, h * 1.25) / (27 + (o.sel === 1 ? Math.max(0, o.R - 6) * 1.8 : 0)), X = x => w / 2 + (x - P[0] * .75) * S, Y = y => h / 2 + (y - P[1] * .75) * S; q.strokeStyle = 'rgba(255,255,255,.65)'; q.lineWidth = 1; for (let k = -200; k <= 200; k += 5) { const a = X(k), b = Y(k); if (a > 0 && a < w) { q.beginPath(); q.moveTo(a, 0); q.lineTo(a, h); q.stroke(); } if (b > 0 && b < h) { q.beginPath(); q.moveTo(0, b); q.lineTo(w, b); q.stroke(); } }
      if (o.sel === 1) { q.setLineDash([5, 5]); q.strokeStyle = 'rgba(80,40,30,.6)'; DRAW.el(q, X(R0.c[0]), Y(R0.c[1]), o.R * o.k * S, o.R * o.k * S); if (o.k < 1) q.stroke(); q.setLineDash([]); }
      const Q = R0.snap[i] || []; for (const a of Q) { const x = X(a[0]), y = Y(a[1]); if (x < -9 || x > w + 9 || y < -9 || y > h + 9) continue; q.fillStyle = 'rgba(74,44,52,.3)'; DRAW.el(q, x + 2.5, y + 2.5, .3 * S, .26 * S); q.fill(); const s = DRAW.SP.ball[Q.indexOf(a) & 1], z = .95 * S; if (a[0] > P[0]) { q.save(); q.translate(x, y); q.scale(-1, 1); q.drawImage(s.c, -z / 2, -z / 2, z, z); q.restore(); } else q.drawImage(s.c, x - z / 2, y - z / 2, z, z); }
      [0, 1, 2].sort((a, b) => (a === o.sel) - (b === o.sel)).forEach(m => { const L = run[m].tr, n = Math.min(L.length, Math.floor(t * 10) + 2); q.strokeStyle = MC[m]; q.globalAlpha = m === o.sel ? 1 : .6; q.lineWidth = m === o.sel ? 4 : 2.5; q.lineJoin = 'round'; q.beginPath(); for (let j = 0; j < n; j++) j ? q.lineTo(X(L[j][0]), Y(L[j][1])) : q.moveTo(X(L[j][0]), Y(L[j][1])); q.stroke(); const e = L[n - 1], end = run[m].hit && n >= L.length; q.globalAlpha = 1; if (m !== o.sel) { q.fillStyle = MC[m]; DRAW.el(q, X(e[0]), Y(e[1]), 5, 5); q.fill(); } if (end) { q.strokeStyle = MC[m]; q.lineWidth = 3; const x = X(e[0]), y = Y(e[1]); q.beginPath(); q.moveTo(x - 8, y - 8); q.lineTo(x + 8, y + 8); q.moveTo(x + 8, y - 8); q.lineTo(x - 8, y + 8); q.stroke(); } });
      const j = Math.min(R0.tr.length - 1, i + 1), b = R0.tr[Math.max(0, j - 1)], fx = P[0] - b[0], fy = P[1] - b[1], f = Math.hypot(fx, fy) || 1, dn = i >= R0.snap.length - 1; q.save(); q.translate(X(P[0]), Y(P[1]) + 6); DRAW.kid(q, 21, { k: sv.kid, fx: fx / f, fy: fy / f, ph: t * 4.2, sp: dn ? 0 : 4, t: t }); q.restore();
      q.fillStyle = 'rgba(58,34,30,.82)'; q.beginPath(); q.roundRect(8, 8, 158, 26, 6); q.fill(); q.fillStyle = '#fff'; q.font = '700 13px sans-serif'; q.textAlign = 'left'; q.fillText(`${MN[o.sel]}　${Math.min(t, R0.t).toFixed(1)}秒${dn ? (R0.hit ? ' ×' : ' ○') : ''}`, 16, 26); q.textAlign = 'center'; q.fillStyle = 'rgba(58,34,30,.8)'; q.font = '700 11px sans-serif'; q.fillText('1ます 5 m', w - 38, h - 10); if (dn) hold += .02; }
    let hold = 0; function lp(now) { if (!on) return; requestAnimationFrame(lp); const dt = lt ? Math.min(.05, (now - lt) / 1000) : 0; lt = now; if (document.hidden) return; const E = run[o.sel]; if (!E) return; const was = t; t += dt * 1.5; if (t > E.t + 1.6) { t = 0; } if (was !== t) draw(); }
    const ch = () => { $('lbNv').textContent = o.n; $('lbKv').textContent = (o.k).toFixed(2); $('lbWv').textContent = o.R + ' m'; clearTimeout(tm); tm = setTimeout(calc, 120); }; $('lbN').addEventListener('input', e => { o.n = [1, 3, 5, 10, 20, 30, 40, 60, 80, 100, 130][+e.target.value]; ch(); }); $('lbK').addEventListener('input', e => { o.k = +e.target.value / 100; ch(); }); $('lbW').addEventListener('input', e => { o.R = +e.target.value; o.sel = 1; ch(); }); document.querySelectorAll('[data-sd]').forEach(b => b.addEventListener('click', () => { o.side = +b.dataset.sd; document.querySelectorAll('[data-sd]').forEach(z => z.classList.toggle('on', z === b)); calc(); })); $('lbR').addEventListener('click', () => { t = 0; });
    new IntersectionObserver(e => { const v = e[0].isIntersecting; if (v && !on) { on = true; lt = 0; if (!run.length) calc(); requestAnimationFrame(lp); } else if (!v) on = false; }, { rootMargin: '80px' }).observe(c); return { draw, o, calc, get run() { return run; }, get sum() { return sum; } }; })();

  // ---- シェア ----
  const text = () => { const b = sv.best[sv.lv], r = R; return r ? (r.win ? `運動会の道具の大群から 5分間 生きのこった！（${C.LV[r.lv].n}・${r.n}こ 片づけ${r.boss ? '・大将も' : ''}）` : `運動会の道具の大群から ${mmss(r.t)} 生きのこった（${C.LV[r.lv].n}・${r.n}こ 片づけ）`) + '｜運動会の大群から生きのこれ！' : '玉・とび箱・大玉が大群でやってくる！ 運動会の大群から生きのこれ！'; };
  const URL_ = location.origin + location.pathname; $('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(text() + '\n') + '&url=' + encodeURIComponent(URL_) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener')); $('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), o = '結果をコピー'; try { await navigator.clipboard.writeText(text() + '\n' + URL_); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1600); });

  DRAW.size(cv); lvs(); kids(); bests(); zukan(); newDemo(); touchMode(); requestAnimationFrame(loop);
  window.__t = { CORE, DRAW, LAB, get g() { return g; }, get st() { return st; }, sv, start, choose, pause, cost: () => { const a = cost.map(c => c[0]), b = cost.map(c => c[1]), m = x => +(x.reduce((p, q) => p + q, 0) / x.length).toFixed(2); return { step: m(a), draw: m(b), max: +Math.max(...cost.map(c => c[0] + c[1])).toFixed(1), en: g.en.length }; }, auto(kind) { const b = CORE.bot(kind || 2, 5); const s = g.step; g.step = () => { const m = b.move(g); s(m[0], m[1]); }; }, jump(t) { g.t = t; } };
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
    js = "const CORE_C = " + json.dumps(PC, ensure_ascii=False) + ";\n" + "\n".join([WAZA, CORE.replace("__PC__", "CORE_C"), DRAW, MAIN])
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
    <p class="ts-req"><b>💌 リクエストから生まれました</b>{REQ}</p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="ts-note" style="margin:14px 2px 18px">{esc(NOTE)}</p>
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
