# -*- coding: utf-8 -*-
"""かくれんぼ シミュレーター（2026-12-22・リクエスト「かくれんぼ」）
   sims/kakurenbo-game/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_kakurenbo_game.py
   ①かくれる役：オニの視線（目の高さから3次元の箱＝家具・かべに線を引いて、さえぎられるかを毎コマ計算）と足音を読む。息をひそめる・どんぐりを投げる・そっと移る。
   ②さがす役：足あと・ゆれる布・くすくす笑い・はみ出したしっぽやくつから見つける。
   ③実験：同じ部屋で、オニの3つのさがし方ごとに LAB.N 回ずつ計算し、見つかるまでの時間を色の地図にする。
   JS は LOGIC（絵なしの計算。__t.auto で自動対戦）→ DRAW（three.js の絵）→ ACTOR（人の形）→ MAIN（画面）→ LAB（実験）→ BOOT の順。
   PC = 定数（どれも、このページの設定＝めやす）。LABNUM = 解説の表の数字（実験と同じ計算を、下の「家具」の番号3で LAB.N 回したもの）。
   かくれ場所に、閉じこめられる所（冷蔵庫・洗濯機・車・ロッカー・ふたのある箱など）は使わない。
   sims/onigokko-game（走って追う・にげる）とは別のページ。"""
import html as H, io, json, math, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "kakurenbo-game"
NAME = "かくれんぼ シミュレーター"
CAT = "あそぶ・実験"
REQ = "かくれんぼ"   # 読者のリクエスト（原文のまま）
TITLE = "かくれんぼ ゲーム｜オニの視線と足音を読んでかくれる・手がかりでさがす＋見つかりにくい場所の実験｜シミュラボ"
DESC = ("オニの目がとどく所を、本当に計算して明かりで見せる無料のかくれんぼゲーム。息をひそめる、どんぐりでさそう、そっとうつる。さがす役では、足あと・くすくす笑い・はみ出したしっぽが手がかり。"
        "古い家・公園・学校・図書室の4か所、強さ3段階。実験では、どこにかくれると見つかりにくいかを、何百回も計算して色の地図にします。")
OG_T = "かくれんぼ\nシミュレーター"
OG_D = "オニの視線と足音を読んで、かくれきろう。どこがいちばん見つかりにくいかは、オニのさがし方で変わります。"
H1 = "かくれんぼ<br>シミュレーター"
LEAD = "いちばん見つかりにくい場所は、オニの「さがし方」で変わります。オニの視線と足音を読んで、時間までかくれきれるかな？"

# ---------- 定数（JS にそのまま渡す） ----------
PC = {"K": {"COUNT": 10, "SCOUNT": 5, "EYE": 1.15, "PEEK": 1.1, "SPEEK": 0.9, "RUN": 2.9, "SNEAK": 1.0, "SEEK": 2.3, "BR": 7, "BRREC": 0.55, "NRUN": 4.6, "NSNEAK": 0.9, "NBREATH": 1.05, "NPUHA": 3.4, "NNUT": 7, "NUTR": 6.5, "WALLS": 1.5, "GIG": 7.5, "PRINT": 34, "SPIN": 1.8, "OPEN": 2.6},
      "LAB": {"range": 5.2, "half": 0.66, "speed": 1.4, "N": 400},
      "LV": [
    {"name": "やさしい", "time": 45, "speed": 1.05, "range": 4.2, "half": 0.56, "eye": 1.0, "ear": 0.75, "mem": 0, "care": 0.2, "think": 1.1, "react": 0.9, "sweep": 0.45, "near": 2.2, "nut": 1, "cear": 0, "stime": 60, "kids": 3, "tail": 0.85, "gig": 7, "gerr": 0.8, "sway": 4, "prints": 1, "move": 0, "wind": 0, "seek": {"range": 6.5, "half": 0.8}},
    {"name": "ふつう", "time": 60, "speed": 1.5, "range": 5.2, "half": 0.66, "eye": 1.3, "ear": 1, "mem": 0.7, "care": 0.6, "think": 0.8, "react": 0.6, "sweep": 0.6, "near": 2.6, "nut": 0.6, "cear": 0, "stime": 40, "kids": 4, "tail": 0.55, "gig": 10, "gerr": 1.3, "sway": 6.5, "prints": 0.6, "move": 0.35, "wind": 0, "seek": {"range": 6, "half": 0.75}},
    {"name": "むずかしい", "time": 75, "speed": 1.7, "range": 6.2, "half": 0.73, "eye": 1.6, "ear": 1.2, "mem": 1.4, "care": 0.88, "think": 0.55, "react": 0.4, "sweep": 0.7, "near": 3, "nut": 0.35, "cear": 1, "stime": 35, "kids": 5, "tail": 0.35, "gig": 14, "gerr": 2, "sway": 9, "prints": 0.35, "move": 0.7, "wind": 1, "seek": {"range": 5.5, "half": 0.7}},
      ]}
K, LV, LAB = PC["K"], PC["LV"], PC["LAB"]
LABNUM = [{"place": "古い家", "n": 11, "rows": [{"best": "カーテンの うしろ", "bs": 36.3, "worst": "大きな つぼの うしろ", "ws": 11.5, "avg": 25.7, "at": 0, "b0": 36.3, "b1": 27.6}, {"best": "びょうぶの うしろ", "bs": 61.6, "worst": "たんすの よこ", "ws": 22.9, "avg": 40.7, "at": 0, "b0": 23.8, "b1": 61.6}, {"best": "テーブルの 下", "bs": 64.1, "worst": "カーテンの うしろ", "ws": 57.5, "avg": 60.5, "at": 0, "b0": 57.5, "b1": 62.2}]}, {"place": "学校", "n": 10, "rows": [{"best": "オルガンの うしろ", "bs": 39, "worst": "カーテンの うしろ", "ws": 3.7, "avg": 19.8, "at": 0, "b0": 39, "b1": 13.2}, {"best": "けいじばんの うしろ", "bs": 46.5, "worst": "げたばこの うしろ", "ws": 18.1, "avg": 28.8, "at": 0, "b0": 23.3, "b1": 46.5}, {"best": "けいじばんの うしろ", "bs": 56, "worst": "けいじばんの うしろ", "ws": 51.2, "avg": 53.7, "at": 0, "b0": 53.3, "b1": 56}]}]
LN0, LN1 = LABNUM
STN = ["近い所から", "すみから", "でたらめ"]


def lab_table(L):
    b = "".join(f"<tr><td><b>{STN[i]}</b></td><td>{r['best']}（{r['bs']:.0f}秒）</td><td>{r['worst']}（{r['ws']:.0f}秒）</td><td>{r['avg']:.0f}秒</td></tr>" for i, r in enumerate(L["rows"]))
    return f'<div class="tbl-scroll"><table><thead><tr><th>オニのさがし方</th><th>いちばん長くかくれた所</th><th>いちばん早く見つかった所</th><th>全部の場所の平均</th></tr></thead><tbody>{b}</tbody></table></div>'


CROUCH = 0.74  # しゃがんだ子の頭の高さ（設定・JSのPT.cと同じ）


def shade(h, D): return D * (h - CROUCH) / (K["EYE"] - h)   # 高さhの物のうしろで、頭までかくれるはば


def shade_table():
    rows = [("ざぶとんの山", 0.85), ("ソファ", 0.80), ("大きなつぼ", 1.00)]
    b = "".join(f"<tr><td>{n}（高さ{h*100:.0f}cm）</td><td>{shade(h, 1)*100:.0f}cm</td><td>{shade(h, 2)*100:.0f}cm</td><td>{shade(h, 4)*100:.0f}cm</td></tr>" for n, h in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>かくれる物</th><th>オニが1m</th><th>オニが2m</th><th>オニが4m</th></tr></thead><tbody>{b}</tbody></table></div>'


def deg(r): return round(r * 2 * 180 / math.pi)


def const_table():
    S = "設定（めやす）"
    e, n, h = LV
    rows = [("オニの目の高さ", f"{K['EYE']*100:.0f} cm"), ("しゃがんだ子の頭の高さ", f"{CROUCH*100:.0f} cm"),
            ("オニの見えるはば（角度）", f"やさしい{deg(e['half'])}度・ふつう{deg(n['half'])}度・むずかしい{deg(h['half'])}度"),
            ("オニの見えるきょり", f"{e['range']}m・{n['range']}m・{h['range']}m"),
            ("オニの歩く速さ", f"秒速{e['speed']}m・{n['speed']}m・{h['speed']}m"),
            ("のぞかれた時、息をひそめていても見つかる割合", f"{e['care']*100:.0f}%・{n['care']*100:.0f}%・{h['care']*100:.0f}%（ひそめていないと、必ず見つかる）"),
            ("音のとどくきょり", f"走る足音{K['NRUN']}m・そっと歩く{K['NSNEAK']}m・いきの音{K['NBREATH']}m・「ぷはっ」{K['NPUHA']}m・どんぐり{K['NNUT']}m（ふつうのオニ。かべがあると{K['WALLS']}倍遠いのと同じ）"),
            ("息をひそめられる時間", f"{K['BR']}秒"), ("かくれる時間", f"{e['time']}秒・{n['time']}秒・{h['time']}秒"),
            ("さがす役の人数と時間", f"{e['kids']}人{e['stime']}秒・{n['kids']}人{n['stime']}秒・{h['kids']}人{h['stime']}秒"),
            ("鼓動の数字", "80から165まで。オニの近さと、見つかり度から決めている（本当の心拍ではありません）"),
            ("かくれる役の点数", "かくれた秒数×10＋どきどき点×25＋あとから場所をうつった数×40（5回まで）＋かくれきると300×むずかしさ"),
            ("実験のオニ", f"歩く速さ秒速{LAB['speed']}m・見えるきょり{LAB['range']}m・1か所をのぞく時間{K['PEEK']}秒。見えた所と、のぞいた所は、必ず見つける")]
    b = "".join(f"<tr><td>{x}</td><td>{y}</td></tr>" for x, y in rows)
    return f'<div class="tbl-scroll"><table><thead><tr><th>項目</th><th>値（どれも{S}）</th></tr></thead><tbody>{b}</tbody></table></div>'


FAQ = [
    ("かくれんぼで、いちばん見つかりにくい場所はどこですか？",
     f"オニのさがし方で変わります。このページの計算（{LN0['place']}・{LAB['N']}回ずつ）では、近い所からさがすオニには「{LN0['rows'][0]['best']}」が平均{LN0['rows'][0]['bs']:.0f}秒、すみからさがすオニには「{LN0['rows'][1]['best']}」が平均{LN0['rows'][1]['bs']:.0f}秒で、いちばん長くかくれられました。どんな時も1番の場所は、ありませんでした。"),
    ("オニに見つからないコツは？",
     "家具のうらに入って、体をオニから見えない所におくことです。オニが近づいたら「息をひそめる」、遠くへ行ったら、もう見おわった場所へそっとうつる。前と同じ場所にばかりかくれないことも大事です。このゲームのオニ（ふつう・むずかしい）は、よく使う場所をおぼえています。"),
    ("さがす役で、早く見つけるには？",
     "近い所から順に全部見るより、手がかりを先に見ます。足あとの向き、ゆれるカーテンやしげみ、くすくす笑いの輪、はみ出したしっぽやくつです。むずかしいでは、風でゆれているだけのこともあります。"),
    ("オニの視線は、どうやって計算していますか？",
     f"オニの目の高さ（{K['EYE']*100:.0f}cm）から、ゆかの細かいマス目へ1本ずつ線を引き、とちゅうで家具やかべの箱にぶつかるかを計算しています。ぶつからなければ「見える」、ぶつかれば「見えない」。明かりの形は、その答えをそのまま色にしたものです。"),
    ("冷蔵庫や洗濯機、車の中にかくれてもいいですか？",
     "ぜったいに、いけません。中から開けられなくなり、息ができなくなったり、暑さで命にかかわったりします。消費者庁は、家でのかくれんぼのとちゅうに、子どもがドラム式の洗濯機に閉じこめられて亡くなった事故を伝え、「中には絶対入らないこと」を言い聞かせるよう、よびかけています。"),
    ("おにごっこのゲームもありますか？",
     'あります。<a href="../onigokko-game/">おにごっこゲーム</a>は、走ってにげる・追いかけるあそびで、「まっすぐ追う」と「先回り」をくらべる実験がついています。'),
]
REL = [("onigokko-game", "🏃", "おにごっこゲーム"), ("maze-ai", "🧭", "迷路をAIが解く 探索対決"), ("dodgeball-game", "🤾", "ドッジボール シミュレーター"),
       ("shinkei-suijaku", "🃏", "神経衰弱ゲーム"), ("minna-de-game", "🎲", "みんなでゲーム"), ("montecarlo-pi", "🎯", "モンテカルロ法で円周率")]

ARTICLE = f"""
<h2>答え：いい場所は、オニの「さがし方」で変わる</h2>
<p>{LN0['place']}で、かくれ場所{LN0['n']}か所の「見つかるまでの時間」を、さがし方ごとに{LAB['N']}回ずつ計算しました。</p>
{lab_table(LN0)}
<ul>
<li><b>近い所から順にさがすオニ</b>には「{LN0['rows'][0]['best']}」が平均{LN0['rows'][0]['bs']:.0f}秒でいちばん。ところが、すみから回るオニだと、同じ場所が{LN0['rows'][1]['b0']:.0f}秒に変わります。</li>
<li><b>すみからさがすオニ</b>には「{LN0['rows'][1]['best']}」が平均{LN0['rows'][1]['bs']:.0f}秒。こちらは、近い所からのオニだと{LN0['rows'][0]['b1']:.0f}秒しかもちません。</li>
<li><b>でたらめにさがすオニ</b>は、見た所をわすれて、同じ所を何度も見ます。だから平均が{LN0['rows'][2]['avg']:.0f}秒と、とても長くなります。</li>
</ul>
<p>でたらめのときは、どの場所もほとんど同じ長さで、1番に大きな意味はありません。計算はくじ引きを使うので、上の「実験」で動かすたびに、数字は1〜2秒ほど変わります。</p>
<p>つまり、かくれる前に「きょうのオニは、どこから見るかな？」と考えるのが、いちばんのコツです。オニのほうは、<b>見た所をおぼえて、同じ所を見ない</b>だけで、ずっと早くなります。</p>

<h2>{LN1['place']}だと、どうなる？</h2>
{lab_table(LN1)}
<p>場所が変わると、答えも変わりました。上の「実験」で家具の場所を変えて、自分でもたしかめてみてください。</p>

<div class="kk-safe" id="anzen">
<h2>本当のかくれんぼで、ぜったいに入らない場所</h2>
<p><b>冷蔵庫・洗濯機・車やトランク・ふたのある箱には、かくれない。</b>外から見つけてもらえず、中から開けられなくなるからです。</p>
<ul>
<li><b>洗濯機</b>：消費者庁は、家でかくれんぼをしていた子どもが、ドラム式の洗濯機の中に閉じこめられて亡くなった事故を伝えています。とびらが閉まると、中で息ができなくなります。</li>
<li><b>冷蔵庫</b>：アメリカには、家の冷蔵庫のとびらを「中からも開けられる」ように作らなければならない法律があるほど、あぶない場所です。古い物や、すててある物にも近よりません。</li>
<li><b>車・トランク</b>：JAFの実験では、春から初夏のすごしやすい日でも、日なたの車の中は、わずか10分ほどで30℃をこえました。子どもの安全の団体も「トランクは、遊んだり、かくれたりする場所ではない」とよびかけています。</li>
</ul>
<p><b>もし閉じこめられたら</b>：とびらを内がわから、力いっぱい、おすか、けります。大きな音と声で知らせます。</p>
<p><b>友だちが見つからないとき</b>：すぐに大人をよんで、いっしょにさがします。始める前に「あそぶ場所のはんい」と「おわりの合図」を決めておくと安心です。</p>
<p>このゲームのかくれ場所は、どこも、ふたやかぎが無く、すぐに出られる所だけにしています。</p>
</div>

<h2>あそび方</h2>
<h3>かくれる役</h3>
<ul>
<li><b>緑のしるしをタップ</b>：そこへ行って、かくれます。オニが10数えるあいだは、走っても大丈夫（「むずかしい」のオニだけは、数えながら足音も聞いています）。</li>
<li><b>黄色い明かり</b>：オニに見えている所です。入ると、目のしるしの輪がたまり、いっぱいになると見つかります。</li>
<li><b>息をひそめる</b>：心ぞうが速くなったら、おしつづけます。{K['BR']}秒でがまんの限界。「ぷはっ」は遠くまで聞こえるので、その前にはなします。</li>
<li><b>どんぐり</b>：ボタンをおして、ゆかをタップ。落ちた音の方へ、オニをさそいます。3つまで。</li>
<li><b>うつる</b>：べつのしるしをタップすると、そっと歩いてうつります。もう見おわった場所は、しばらく安全です。</li>
</ul>
<h3>さがす役</h3>
<ul>
<li><b>虫めがねをタップ</b>：そこまで行って、のぞきます。ゆかをタップすると、歩くだけです。</li>
<li><b>手がかり</b>：足あと・ゆれる布やしげみ・くすくす笑いの輪・はみ出したしっぽやくつ。はずれの時間がもったいないので、手がかりを追いましょう。</li>
</ul>
<h3>パソコンのとき</h3>
<p>マウスでも遊べます。キーボードなら、矢印キー（またはWASD）で歩き、Eでかくれる、スペースをおしつづけて息をひそめる、Fでどんぐり（マウスでねらう）、シフトで走る・そっとの切りかえ。さがす役は、スペースで近くをのぞきます。</p>

<h2>オニは、何を考えているの？</h2>
<p>オニは、かくれ場所の1つ1つに「あやしさ」の点をつけています。そして、<b>あやしさ ÷ 行くのにかかる時間</b>が大きい所から見に行きます。</p>
<ul>
<li>音がした → その近くのあやしさが上がる。まず見に行く。</li>
<li>見たけれど、いなかった → あやしさが、ほとんど0になる。時間がたつと、少しずつもどる。</li>
<li>前によく使われた → 「ふつう」と「むずかしい」では、はじめからあやしさが高い。</li>
<li>どんぐりを2回使った → 「また どんぐり だな？」と、だまされにくくなる（「やさしい」のオニは、何度でもだまされる）。</li>
</ul>

<h2>どうして、近づかれると見つかるの？</h2>
<p>目より低い物のうしろにかくれると、オニが近づくほど、上から見えるようになります。オニの目の高さを{K['EYE']*100:.0f}cm、しゃがんだ頭の高さを{CROUCH*100:.0f}cmとして、<b>頭までかくれる はば</b>（物のうしろから何cmまで）を計算しました。</p>
{shade_table()}
<p>遠くのオニからは見えなくても、すぐそばに来ると、ほとんどかくれません。びょうぶや本だなのように、<b>オニの目より高い物</b>なら、上からは見えません。</p>
<p>計算の式：かくれる はば ＝ オニまでのきょり ×（物の高さ − 頭の高さ）÷（目の高さ − 物の高さ）</p>

<h2>人は、かくす時とさがす時で、ちがう所をえらぶ</h2>
<p>カナダなどの研究チームは、部屋のゆかのタイルの下に物をかくしたり、さがしたりする実験をしました（1つめの実験は、本物の部屋102人・画面の中の部屋141人の大学生）。</p>
<ul>
<li>かくす時は、さがす時よりも、<b>はじめの場所から遠い所</b>をえらび、場所を<b>ちらばらせた</b>。</li>
<li>かくす時は<b>部屋のまん中</b>、さがす時は<b>すみ</b>が、よりこのまれた。</li>
<li>さがす時は暗い所にひかれ、かくす時は、まどの近くをさけた。</li>
</ul>
<p>物をかくす実験なので、人のかくれんぼと同じとはかぎりません。でも「オニはすみを見たがる」と思うと、まん中の家具のうらは、ねらい目かもしれません。</p>

<h2>このゲームの設定（めやす）</h2>
<p>つぎの数字は、遊びやすいように、このページで決めた値です。調べた数字ではありません。</p>
{const_table()}

<h2>たしかめクイズ</h2>
<div class="kk-quiz">
<details><summary>問1　「どこにかくれると見つかりにくい？」の答えは？</summary><p><b>オニのさがし方で変わる</b>。近い所からのオニと、すみからのオニでは、いちばんの場所がちがいました。</p></details>
<details><summary>問2　オニが早く見つけるために、いちばん大事なことは？</summary><p><b>見た所をおぼえて、同じ所を何度も見ない</b>こと。でたらめだと、平均{LN0['rows'][2]['avg']:.0f}秒もかかりました。</p></details>
<details><summary>問3　ひくい物のうしろで、オニが近づいてきた。見えやすくなる？ 見えにくくなる？</summary><p><b>見えやすくなる</b>。目が近いほど、上からのぞきこむ角度になるからです。</p></details>
<details><summary>問4　本当のかくれんぼで、洗濯機や冷蔵庫、車の中は？</summary><p><b>ぜったいに入らない</b>。中から出られなくなることがあります。</p></details>
</div>

<h2>このページで、かんたんにしていること</h2>
<ul>
<li>家具とかべは、四角い箱として計算しています。木の葉や、まるいつぼのふくらみは、見え方の計算に入れていません。</li>
<li>体は、足・ひざ・胸・頭の4か所で「見える・見えない」を調べています。</li>
<li>音は、きょりで聞こえる・聞こえないを決め、かべがあると遠くにあるものとして計算しています。本当の音は、回りこんだり、ひびいたりします。</li>
<li>実験の子どもは、ずっと動きません。音も出しません。オニは、のぞけば必ず見つけます。</li>
<li>家の中の低いかべは、見やすいように上を切ってかいています。計算では、天井まであります。</li>
</ul>

<h2>まとめ</h2>
<p>見つかりにくい場所は、1つに決まっていません。オニの目がとどかない所で、オニの「つぎに見る所」の反対をえらぶ。さがす時は、見た所をおぼえて、手がかりを追う。そして、<b>閉じこめられる所には、ぜったいにかくれない</b>。それが、楽しいかくれんぼです。</p>
"""


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "消費者庁「Vol.596 ドラム式洗濯乾燥機内の閉じ込め事故に注意！」（2022年7月8日） " + a("https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20220708/") + " （家でのかくれんぼ中の事故の例、「中には絶対入らないこと」、閉じこめられた時は内側から力強く押すか蹴ること）",
    "消費者庁「Vol.563 洗濯機での事故に気を付けましょう！」（2021年8月27日） " + a("https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20210827/"),
    "アメリカの法律 15 U.S.C. §1211（家庭用の冷蔵庫は、とびらを内側から開けられる仕組みが必要。コーネル大学 法律情報研究所の公開ページ） " + a("https://www.law.cornell.edu/uscode/text/15/1211"),
    "JAF Mate Online「春から初夏も熱中症に注意！ 子供を車内に残したままクルマを離れるのは危険!?」（2025年4月30日） " + a("https://jafmate.jp/safety/trouble_jaf_20250430.html") + " （日なたの車内は、わずか10分程度で30℃を超えたという実験）",
    "Safe Kids Worldwide「Trunk Entrapment」（英語） " + a("https://www.safekids.org/node/1902") + " （トランクは荷物を運ぶ所で、遊んだり隠れたりする安全な場所ではない、と子どもに教える）",
    "Legge E. L. G. ほか（2012）「Not All Locations Are Created Equal: Exploring How Adults Hide and Search for Objects」PLOS ONE 7(5): e36993 " + a("https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036993") + " （かくす時とさがす時の、場所のえらび方のちがい）",
    "オニの速さ・見えるきょり・音のとどくきょり・点数・家具の大きさは、このページで決めた設定（めやす）です。",
]

STAGE = r"""
<style>
.kk-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fdf0dc;border:1.5px solid #e3a868;border-radius:12px;padding:9px 13px;margin:12px 0 0;font-size:13.5px;line-height:1.6}
.kk-req b{color:#99401f;font-size:12.5px;white-space:nowrap}
.kk-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.sim-head .lead{margin-top:14px}
[hidden]{display:none!important}
.panel h2.kk-h{margin:30px 0 8px;padding:0;border:0;font-size:18px;letter-spacing:.02em;color:var(--ink);display:block;line-height:1.5}
#kkWrap{position:relative;border-radius:14px;overflow:hidden;background:#8a5f6a;aspect-ratio:345/440;width:100%;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
#kkWrap canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
#kkMain{touch-action:pan-y;cursor:pointer}#kkOv{pointer-events:none}
.kk-load{position:absolute;inset:0;display:grid;place-items:center;font-weight:800;color:#fff;padding:20px;text-align:center}
.kk-hud{position:absolute;left:8px;top:8px;display:flex;gap:6px;pointer-events:none;align-items:stretch}
.kk-hud>div{background:rgba(42,23,56,.82);color:#fff;border-radius:10px;padding:5px 10px;display:flex;align-items:center;gap:6px;font-weight:900;font-variant-numeric:tabular-nums;min-height:40px}
.kk-hud small{font-size:11px;font-weight:700}.kk-hud b{font-size:19px;line-height:1}
#kkT{min-width:42px;text-align:center;white-space:nowrap}#kkB{min-width:34px;text-align:right}
#kkHeart{width:20px;height:20px;flex:none}
.kk-ov{position:absolute;right:7px;top:8px;display:flex;gap:4px}
.kk-ov button{border:0;width:40px;height:40px;border-radius:50%;background:rgba(42,23,56,.82);color:#fff;font-size:16px;padding:0;cursor:pointer}
.kk-kids{position:absolute;left:8px;top:54px;display:flex;gap:4px;pointer-events:none}
.kk-kids i{font-style:normal;font-size:11px;font-weight:800;min-width:26px;height:24px;line-height:24px;text-align:center;border-radius:12px;padding:0 7px;background:rgba(42,23,56,.72);color:#e6dcff}
.kk-kids i.on{background:#fffaf0;color:#3a1c30;box-shadow:inset 0 0 0 2.5px var(--c)}
.kk-ban{position:absolute;left:0;right:0;top:32%;text-align:center;pointer-events:none;opacity:0}
.kk-ban b{display:block;font-size:clamp(29px,8.6vw,50px);font-weight:900;color:#fff;-webkit-text-stroke:8px #2a1738;paint-order:stroke fill;line-height:1.2}
.kk-ban i{display:block;font-style:normal;font-weight:900;font-size:16px;color:#ffe45c;-webkit-text-stroke:5px #2a1738;paint-order:stroke fill;margin-top:4px}
.kk-ban.on{animation:kkBan 1.7s both}
@keyframes kkBan{0%{opacity:0;transform:scale(1.6)}13%{opacity:1;transform:scale(.96)}20%{transform:scale(1)}80%{opacity:1}100%{opacity:0}}
.kk-panel{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);width:min(440px,calc(100% - 18px));background:rgba(255,250,240,.96);border-radius:16px;padding:12px;box-shadow:0 6px 0 rgba(42,23,56,.28);color:#3a1c30}
.kk-two{display:grid;grid-template-columns:1fr 1fr;gap:9px}#kkStart{background:none;box-shadow:none;padding:0 4px 8px}
.kk-two button{border:0;border-radius:13px;color:#fff;font:inherit;font-weight:900;font-size:22px;line-height:1.25;min-height:74px;cursor:pointer;padding:7px 4px}
.kk-two small{display:block;font-size:11.5px;font-weight:700;margin-top:2px}
#kkGo0{background:#c9562a;box-shadow:0 5px 0 #8a3414}#kkGo1{background:#4a3a7e;box-shadow:0 5px 0 #2a1f52}
.kk-two button:active{transform:translateY(4px);box-shadow:none}
.kk-row{display:flex;gap:5px;margin-top:6px}
.kk-row button{flex:1;border:2px solid #e2cda8;background:#fff;color:#5a3626;border-radius:10px;font:inherit;font-weight:800;font-size:12.5px;min-height:40px;padding:2px;cursor:pointer;white-space:nowrap}
.kk-row button.on{background:#5a3626;border-color:#5a3626;color:#fff}
#kkEnd{bottom:10px;text-align:center;padding:10px 12px 12px}
#kkEt{display:block;font-size:25px;font-weight:900;line-height:1.3}#kkEt.w{color:#1f7a55}#kkEt.l{color:#b83a24}
#kkEp{font-size:13.5px;font-weight:800;display:flex;gap:8px;justify-content:center;align-items:baseline}#kkEp b{font-size:27px;line-height:1.1}#kkEp em{font-style:normal;background:#ffe08a;border-radius:8px;padding:2px 9px}
#kkEs{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin:6px 0}#kkEs div{background:#f3e6cd;border-radius:9px;padding:4px 2px}#kkEs span{display:block;font-size:11px;font-weight:700}#kkEs b{font-size:18px;line-height:1.2}#kkEs i{font-style:normal;font-size:11px}
#kkEm{font-size:12.5px;line-height:1.6;margin:0 0 8px;text-align:left}
#kkEnd .kk-row button{min-height:46px;font-size:14px}#kkAg{background:#c9562a!important;border-color:#c9562a!important;color:#fff!important}
#kkUp{display:block;width:100%;border:0;border-radius:10px;background:#1f7a55;color:#fff;font:inherit;font-weight:900;font-size:14px;min-height:44px;cursor:pointer}
.kk-bar{display:grid;gap:8px;margin-top:9px;min-height:78px}
#kkBarH{grid-template-columns:1.2fr 1.12fr 1fr}
.kk-bar button{border:0;border-radius:13px;font:inherit;color:#fff;cursor:pointer;min-height:78px;padding:5px 4px;position:relative;overflow:hidden;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
.kk-bar b{display:block;font-size:16px;letter-spacing:-.02em;white-space:nowrap;line-height:1.3;position:relative;font-weight:900}.kk-bar small{display:block;white-space:nowrap;font-size:11px;font-weight:700;position:relative;line-height:1.35}
#kkHold{background:#2a4a6e;box-shadow:0 5px 0 #14283f;touch-action:none}#kkHold::before{content:"";position:absolute;left:0;top:0;bottom:0;width:var(--br,100%);background:#3f86b4}
#kkHold.on{transform:translateY(4px);box-shadow:none}#kkHold.lock::before{background:#a8553f}#kkHold.cue{outline:5px solid #ffd34d;outline-offset:1px}
#kkNut{background:#8a5424;box-shadow:0 5px 0 #55300f}#kkNut.aim{outline:5px solid #ffd34d}#kkNut:disabled{opacity:.45}
#kkRun{background:#5d6b52;box-shadow:0 5px 0 #39432f}#kkRun.on{background:#b8452e;box-shadow:0 5px 0 #7a2513}
#kkBarD{display:block;margin-top:9px;font-size:13.5px;line-height:1.6;color:#3a1c30}#kkBarD p{margin:8px 0 0}#kkBarD p b{display:inline;font-size:inherit}#kkBarD .kk-row button{overflow:visible;color:#5a3626;min-height:44px;font-size:13.5px;border-radius:10px;border:2px solid #e2cda8}#kkBarD .kk-row button.on{color:#fff;border-color:#5a3626}
#kkBarS{display:flex;align-items:center;gap:10px;background:#f6ecd8;border-radius:12px;padding:8px 12px;font-size:13.5px;line-height:1.6;color:#3a1c30}
#kkBarS p{margin:0;flex:1}
.kk-bar .kk-q,.kk-q{min-height:44px;flex:none;background:#fff;color:#5a3626;border:1.5px solid #cdb48a;border-radius:10px;font:inherit;font-size:13px;font-weight:800;padding:0 14px;cursor:pointer}
.kk-anz{display:flex;gap:9px;align-items:flex-start;margin:12px 0 0;padding:10px 12px;border-radius:12px;background:#fff1ee;border:2px solid #d9503c;font-size:13.5px;line-height:1.65;color:#3a1010}
.kk-anz svg{flex:none;width:30px;height:30px}.kk-anz a{color:#a02a18}
.kk-tabs{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin:10px 0 7px}.kk-tabs button{border:2px solid #cdbfe0;background:#fff;color:#3a2a5c;border-radius:10px;font:inherit;font-size:13.5px;font-weight:800;min-height:46px;cursor:pointer;padding:2px}.kk-tabs button.on{background:#4a3a7e;border-color:#4a3a7e;color:#fff}
.kk-labbox{display:grid;gap:12px;margin-top:8px}
#kkLab{display:block;width:100%;aspect-ratio:10/13;border-radius:10px;touch-action:pan-y;cursor:pointer}
.kk-leg{font-size:12px;font-weight:700;display:flex;align-items:center;gap:7px;color:var(--ink);margin-top:7px}.kk-leg i{flex:1;height:13px;border-radius:7px;background:linear-gradient(90deg,#ffecbe,#f7b267 25%,#d6625a 50%,#743470 75%,#26184a)}
#kkLt{width:100%;border-collapse:collapse;font-size:13px;line-height:1.5}#kkLt th,#kkLt td{padding:7px 5px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}#kkLt thead th{font-size:11.5px;color:var(--ink-2)}#kkLt th{white-space:nowrap}#kkLt thead th{white-space:normal}#kkLt td b{display:block;font-size:17px;font-variant-numeric:tabular-nums}#kkLt tr.on{background:#f3eefb}#kkLt td:nth-child(n+3){white-space:nowrap;font-variant-numeric:tabular-nums}
.kk-p{font-size:14px;line-height:1.85;margin:6px 0 0}.kk-lm{font-weight:700;background:#fbf3e2;border-left:5px solid #c9562a;padding:9px 12px;border-radius:6px;font-size:13.5px;line-height:1.75;margin:0}.kk-lm:empty{display:none}
.kk-note{font-size:13px;line-height:1.75;color:var(--ink-2);margin:10px 0 0}
.kk-safe{border:2px solid #d9503c;background:#fff6f3;border-radius:14px;padding:4px 18px 14px;margin:28px 0}.article .kk-safe h2{margin-top:16px}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}
@media(max-width:600px){.article .tbl-scroll table{min-width:0!important;width:100%;font-size:12.5px}.article .tbl-scroll th,.article .tbl-scroll td{padding:9px 5px;line-height:1.55;overflow-wrap:anywhere}}
.kk-quiz details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0;background:#fff}.kk-quiz summary{cursor:pointer;font-weight:700}.kk-quiz p{margin:8px 0 2px}
@media(min-width:700px){#kkWrap{aspect-ratio:16/11;max-height:76vh}.kk-labbox{grid-template-columns:minmax(0,440px) minmax(0,1fr);gap:22px}.kk-panel{bottom:16px}.kk-bar b{font-size:20px}.kk-bar small{font-size:12.5px}#kkLt{font-size:14px}#kkEnd{right:16px;left:auto;transform:none;width:330px}}
@media(max-width:350px){.kk-row button{font-size:11.5px}.kk-two button{font-size:19px}}
@media(prefers-reduced-motion:reduce){.kk-ban.on{animation-duration:1.7s;animation-timing-function:step-end}}
</style>
"""

BODY = r"""
  <section class="panel" id="resultPanel">
    <div id="kkWrap">
      <canvas id="kkMain" role="img" aria-label="夕方の部屋を、ななめ上から見たかくれんぼの絵。オニに見えている所が、黄色い明かりで床にうつります"></canvas><canvas id="kkOv" aria-hidden="true"></canvas>
      <div class="kk-load" id="kkLoad">じゅんび中…（3Dの絵が出ない端末でも、下の実験と解説は読めます）</div>
      <div class="kk-hud" id="kkHud" hidden><div><b id="kkT"></b></div><div><svg id="kkHeart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21S2.5 14.6 2.5 8.4A5.2 5.2 0 0 1 12 5.6a5.2 5.2 0 0 1 9.5 2.8C21.5 14.6 12 21 12 21z" fill="#ff5a6c"/><path d="M6 8.2a2.4 2.4 0 0 1 2.4-2.2" stroke="#ffd0d4" stroke-width="1.8" fill="none" stroke-linecap="round"/></svg><b id="kkB">80</b></div></div>
      <div class="kk-kids" id="kkKids"></div>
      <div class="kk-ov"><button type="button" id="kkSnd" aria-label="音をだす" aria-pressed="false">🔇</button><button type="button" id="kkPause" aria-label="とめる・うごかす" aria-pressed="false">⏸</button><button type="button" id="kkQuit" aria-label="やめて はじめの画面へ" hidden>✕</button></div>
      <div class="kk-ban" id="kkBan" aria-live="polite"></div>
      <div class="kk-panel" id="kkStart" hidden>
        <div class="kk-two"><button type="button" id="kkGo0">かくれる<small id="kkB0"></small></button><button type="button" id="kkGo1">さがす<small id="kkB1"></small></button></div>
      </div>
      <div class="kk-panel" id="kkEnd" hidden><b id="kkEt"></b><div id="kkEp"></div><div id="kkEs"></div><p id="kkEm"></p><button type="button" id="kkUp"></button><div class="kk-row"><button type="button" id="kkAg">もう1回</button><button type="button" id="kkSwap"></button></div></div>
    </div>
    <div class="kk-bar" id="kkBarD">
      <div class="kk-row" role="group" aria-label="場所"><button type="button" data-pi="0">古い家</button><button type="button" data-pi="1">公園</button><button type="button" data-pi="2">学校</button><button type="button" data-pi="3">図書室</button></div>
      <div class="kk-row" role="group" aria-label="むずかしさ"><button type="button" data-lv="0">やさしい</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">むずかしい</button></div>
      <p>黄色い明かりは、<b>オニに見えている所</b>。家具にさえぎられた所には、明かりがとどきません。</p></div>
    <div class="kk-bar" id="kkBarH" hidden><button type="button" id="kkHold"><b>息をひそめる</b><small>おしている あいだ</small></button><button type="button" id="kkNut"><b style="white-space:nowrap">どんぐり<span id="kkNutN">×3</span></b><small id="kkNutS">オニを さそう</small></button><button type="button" id="kkRun"><b id="kkRunT">そっと</b><small id="kkRunS"></small></button></div>
    <div class="kk-bar" id="kkBarS" hidden><p>虫めがねを タップして のぞこう。手がかり＝足あと・ゆれ・くすくす・しっぽ・くつ</p><button type="button" class="kk-q" id="kkQuit2">やめる</button></div>
    <div class="kk-anz"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3 30 28H2z" fill="#d9503c" stroke="#8a1f10" stroke-width="1.5" stroke-linejoin="round"/><path d="M16 11v8" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/><circle cx="16" cy="24" r="2" fill="#fff"/></svg><div><b>本当のかくれんぼでは、冷蔵庫・洗濯機・車・ふたのある箱には、ぜったいに入らない。</b>中から出られなくなります。<a href="#anzen">くわしく</a></div></div>

    <h2 class="kk-h">実験：どこにかくれると、見つかりにくい？</h2>
    <p class="kk-p">同じ部屋で、かくれんぼを何百回も計算します。数字は、見つかるまでの平均の秒数。<b>オニのさがし方</b>を変えて、いい場所がどう変わるか見てみよう。</p>
    <div class="kk-tabs" role="group" aria-label="オニのさがし方"><button type="button" data-st="0">近い所から</button><button type="button" data-st="1">すみから</button><button type="button" data-st="2">でたらめ</button></div>
    <div class="kk-labbox"><div><canvas id="kkLab" role="img" aria-label="部屋を真上から見た図。見つかるまでの時間が長い所ほど、こい色"></canvas><div class="kk-leg"><span>すぐ見つかる</span><i></i><span>なかなか見つからない</span></div></div>
    <div><p class="kk-p" style="margin:0 0 8px"><b><span id="kkLn">0</span>回</b> 計算しました。丸をタップすると、その場所をくらべられます。</p><table id="kkLt"></table><p class="kk-lm" id="kkLm" style="margin-top:10px"></p>
    <div class="kk-row" role="group" aria-label="実験の場所" style="margin-top:12px"><button type="button" data-lp="0">古い家</button><button type="button" data-lp="1">公園</button><button type="button" data-lp="2">学校</button><button type="button" data-lp="3">図書室</button></div><div class="kk-row"><button type="button" id="kkLs">家具の場所を かえる</button></div></div></div>
    <p class="kk-note">実験の子どもは、しゃがんで動かず、音も出しません。オニは、見えた所と、のぞいた所では必ず見つけます（オニの速さなどは設定＝めやす）。白い点線は、オニが歩いた道の1つです。</p>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。安全の話は、消費者庁などの資料で確かめています。オニの速さ・見えるきょり・点数などは、このページで決めた設定（めやす）です。")

JS = r"""
import { THREE } from '../../assets/three/sim3d.js';
const PC = __PC__, K = PC.K;
// ===== LOGIC（絵なし。ここだけで かくれんぼが1回分 計算できる）=====
const TAU = Math.PI * 2, hyp = Math.hypot, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const angd = (a, b) => { let d = (a - b) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
function seeded(a) { a |= 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const RW = 10, RD = 13, CS = 0.25, GX = 40, GZ = 52;
const cellOf = (x, z) => clamp(Math.floor(z / CS), 0, GZ - 1) * GX + clamp(Math.floor(x / CS), 0, GX - 1), cx = c => (c % GX + 0.5) * CS, cz = c => (Math.floor(c / GX) + 0.5) * CS;

// 家具：w=はば d=おくゆき h=高さ、b=[u0,u1,y0,y1,v0,v1]の箱（視線をさえぎる形）、s=[u,v,しせい,名前,やわらかいカバー]
const T = {
  tansu: { w: 1.4, d: 0.5, h: 1.35, wall: 1, s: [[0.98, 0, 'c', 'たんすの よこ'], [-0.98, 0, 'c', 'たんすの よこ']] },
  byobu: { w: 1.9, d: 0.14, h: 1.25, s: [[0, -0.42, 'c', 'びょうぶの うしろ']] },
  curtain: { w: 1.7, d: 0.12, h: 2.0, b: [[-0.85, 0.85, 0.13, 2, -0.06, 0.06]], wall: 1, gap: 0.52, s: [[0.1, -0.3, 's', 'カーテンの うしろ', 1]] },
  cloth: { w: 1.6, d: 1.0, h: 0.72, b: [[-0.8, 0.8, 0.17, 0.72, -0.5, 0.5]], s: [[0, 0, 'c', 'テーブルの 下', 1]] },
  zabu: { w: 1.0, d: 0.7, h: 0.85, s: [[0, -0.62, 'c', 'ざぶとんの 山の うしろ']] },
  tsubo: { w: 0.66, d: 0.66, h: 1.0, s: [[0, -0.58, 'c', '大きな つぼの うしろ']] },
  irori: { w: 1.5, d: 1.5, h: 0.12, flat: 1 },
  desk3: { w: 1.5, d: 0.75, h: 0.95, b: [[-0.75, 0.75, 0.04, 0.95, 0.31, 0.375], [-0.75, -0.7, 0.04, 0.95, -0.375, 0.375], [0.7, 0.75, 0.04, 0.95, -0.375, 0.375], [-0.75, 0.75, 0.9, 0.95, -0.375, 0.375]], s: [[0, -0.05, 'c', 'きょうたくの 中']] },
  counter: { w: 2.2, d: 0.7, h: 0.95, b: [[-1.1, 1.1, 0, 0.95, 0.28, 0.35], [-1.1, 1.1, 0.9, 0.95, -0.35, 0.35]], s: [[0.35, -0.02, 'c', 'カウンターの うら']] },
  desk: { w: 0.7, d: 0.48, h: 0.66, b: [[-0.35, 0.35, 0.48, 0.66, -0.24, 0.24]] },
  shelf: { w: 1.7, d: 0.42, h: 1.0, s: [[0, -0.5, 'c', '本だなの うしろ']] },
  bigshelf: { w: 2.5, d: 0.46, h: 1.55, s: [[1.52, 0, 's', '本だなの はし'], [-1.52, 0, 's', '本だなの はし'], [0.3, -0.52, 'c', '本だなの うしろ']] },
  organ: { w: 1.5, d: 0.6, h: 1.1, s: [[0, -0.58, 'c', 'オルガンの うしろ']] },
  panel: { w: 1.7, d: 0.1, h: 1.6, b: [[-0.85, 0.85, 0.28, 1.6, -0.05, 0.05]], s: [[0, -0.4, 's', 'けいじばんの うしろ']] },
  tobi: { w: 1.1, d: 0.6, h: 1.0, s: [[0, -0.58, 'c', 'とびばこの うしろ']] },
  geta: { w: 2.0, d: 0.42, h: 1.2, s: [[0, -0.5, 'c', 'げたばこの うしろ']] },
  sofa: { w: 1.8, d: 0.8, h: 0.8, s: [[0, -0.66, 'c', 'ソファの うしろ']] },
  bush: { w: 1.8, d: 0.8, h: 0.95, b: [[-0.9, 0.9, 0.08, 0.95, -0.4, 0.4]], s: [[0, -0.1, 'c', 'しげみの 中', 1]] },
  tree: { w: 0.62, d: 0.62, h: 1.9, s: [[0, -0.52, 's', '木の うしろ']] },
  dokan: { w: 1.3, d: 2.1, h: 1.15, b: [[-0.65, -0.52, 0, 1.15, -1.05, 1.05], [0.52, 0.65, 0, 1.15, -1.05, 1.05], [-0.65, 0.65, 1.02, 1.15, -1.05, 1.05]], s: [[0, 0, 'c', 'どかんの 中']] },
  slide: { w: 1.2, d: 2.9, h: 1.2, b: [[-0.55, 0.55, 0.25, 1.2, -1.4, -0.35], [-0.35, 0.35, 0.5, 0.95, -0.35, 0.3], [-0.35, 0.35, 0.15, 0.55, 0.3, 1.45]], s: [[0, -0.85, 'c', 'すべりだいの 下']] },
  stone: { w: 1.4, d: 0.8, h: 0.95, s: [[0, -0.66, 'c', '大きな 石の うしろ']] },
  bench: { w: 1.6, d: 0.45, h: 0.45, b: [[-0.8, 0.8, 0.36, 0.45, -0.22, 0.22]] },
  kanban: { w: 1.6, d: 0.12, h: 1.55, b: [[-0.8, 0.8, 0.55, 1.55, -0.06, 0.06]], s: [[0, -0.4, 'c', 'かんばんの うしろ']] },
};
const PLACES = [
  { id: 'ie', name: '夕方の 古い家', short: '古い家', items: ['tansu', 'byobu', 'curtain', 'cloth', 'zabu', 'tsubo', 'tansu', 'irori', 'byobu', 'curtain', 'zabu', 'tsubo'] },
  { id: 'kouen', name: '夕やけの 公園', short: '公園', items: ['dokan', 'slide', 'bush', 'bush', 'tree', 'tree', 'stone', 'bush', 'kanban', 'tree', 'bench', 'stone', 'bench'] },
  { id: 'gakkou', name: '放課後の 学校', short: '学校', items: ['desk3', 'curtain', 'curtain', 'organ', 'panel', 'geta', 'shelf', 'tobi', 'panel', 'tobi', 'desk', 'desk', 'desk', 'desk', 'desk', 'desk'] },
  { id: 'tosho', name: 'しずかな 図書室', short: '図書室', items: ['counter', 'bigshelf', 'bigshelf', 'bigshelf', 'cloth', 'sofa', 'curtain', 'panel', 'shelf', 'curtain', 'sofa', 'desk'] },
];
const LV = PC.LV;

// ---------- 場所をつくる（毎回かわる） ----------
let WD = null;
function loc(p, u, v) { const a = p.r * Math.PI / 2, c = Math.round(Math.cos(a)), s = Math.round(Math.sin(a)); return [p.x + u * c + v * s, p.z - u * s + v * c]; }
function aabb(p, b) { const [x0, z0] = loc(p, b[0], b[4]), [x1, z1] = loc(p, b[1], b[5]); return { x0: Math.min(x0, x1), x1: Math.max(x0, x1), y0: b[2], y1: b[3], z0: Math.min(z0, z1), z1: Math.max(z0, z1) }; }
function makeWorld(pi, seed) {
  const rnd = seeded(seed * 977 + pi * 131 + 5); let best = null;
  for (let tr = 0; tr < 60; tr++) { const w = tryWorld(pi, rnd); if (w && (!best || w.spots.length > best.spots.length)) best = w; if (best && best.spots.length >= 10) break; }
  best.seed = seed; best.pi = pi; return best;
}
function tryWorld(pi, rnd) {
  const walls = [], wl = (x0, x1, z0, z1, h = 2.2, k = 'in') => walls.push({ x0, x1, y0: 0, y1: h, z0, z1, wall: k }), id = PLACES[pi].id, props = [], home = { x: 5, z: 11.6 };
  wl(-0.2, RW + 0.2, -0.2, 0, 2.2, 'n'); wl(-0.2, 0, 0, RD, 2.2, 'w'); wl(RW, RW + 0.2, 0, RD, 2.2, 'e'); wl(-0.2, RW + 0.2, RD, RD + 0.2, 2.2, 's');
  let rooms = [[0, RW, 0, RD]];
  if (id === 'ie') { const zz = 6 + rnd() * 0.8, g1 = 2.2 + rnd() * 1.2, xx = 4.6 + rnd() * 0.9, g2 = 6.6 + rnd() * 1.3, dz = 1.6 + rnd() * 2.2; wl(0, g1, zz, zz + 0.1); wl(g1 + 1.3, g2, zz, zz + 0.1); wl(g2 + 1.3, RW, zz, zz + 0.1); wl(xx, xx + 0.1, 0, dz); wl(xx, xx + 0.1, dz + 1.3, zz); rooms = [[0, xx, 0, zz], [xx + 0.1, RW, 0, zz], [0, RW, zz + 0.1, RD]]; }
  if (id === 'gakkou') { const xx = 7.1 + rnd() * 0.3, a = 1.2 + rnd() * 1.2, b = 8.4 + rnd() * 1.4; wl(xx, xx + 0.12, 0, a); wl(xx, xx + 0.12, a + 1.3, b); wl(xx, xx + 0.12, b + 1.3, RD); rooms = [[0, xx, 0, RD], [xx + 0.12, RW, 0, RD]]; home.x = 3.6; }
  if (id === 'kouen') home.z = 11.8;
  const inn = (x, z, m) => x > m && x < RW - m && z > m && z < RD - m, hitWall = (a, m) => walls.some(w => a.x0 - m < w.x1 && a.x1 + m > w.x0 && a.z0 - m < w.z1 && a.z1 + m > w.z0), foot = [];
  const ok = (p, t) => { const f = aabb(p, [-t.w / 2, t.w / 2, 0, 1, -t.d / 2, t.d / 2]), q = { ...f }; if (f.x0 < 0 || f.x1 > RW || f.z0 < 0 || f.z1 > RD - 0.5) return null; if (hitWall(f, t.wall ? -0.01 : 0.25)) return null;
    for (const s of t.s || []) { const [x, z] = loc(p, s[0], s[1]); if (t.s.length > 1 && !inn(x, z, 0.2)) continue; q.x0 = Math.min(q.x0, x - 0.22); q.x1 = Math.max(q.x1, x + 0.22); q.z0 = Math.min(q.z0, z - 0.22); q.z1 = Math.max(q.z1, z + 0.22); if (!inn(x, z, 0.18)) return null; }
    if (hyp((f.x0 + f.x1) / 2 - home.x, (f.z0 + f.z1) / 2 - home.z) < 1.9) return null; const M = 0.42; if (hitWall(q, t.wall ? -0.02 : 0.05)) return null; if (foot.some(g => q.x0 - M < g.x1 && q.x1 + M > g.x0 && q.z0 - M < g.z1 && q.z1 + M > g.z0)) return null; return q; };
  let kid = 0;
  for (const k of PLACES[pi].items) { const t = T[k];
    for (let n = 0; n < 70; n++) { const p = { k, x: 0, z: 0, r: 0, id: kid }, R = rooms[k === 'geta' ? rooms.length - 1 : k === 'desk3' || k === 'desk' ? 0 : Math.floor(rnd() * rooms.length)];
      if (t.wall) { const side = k === 'curtain' ? (id === 'ie' ? [0, 1, 3][Math.floor(rnd() * 3)] : id === 'gakkou' ? 1 : [0, 1, 3][Math.floor(rnd() * 3)]) : [0, 1, 3][Math.floor(rnd() * 3)], g = (t.gap || 0.03) + t.d / 2; if (k === 'curtain' && ((side === 0 && R[2] > 0) || (side === 1 && R[0] > 0) || (side === 3 && R[1] < RW))) continue; p.r = side; if (side === 0) { p.x = lerp(R[0] + 0.9, R[1] - 0.9, rnd()); p.z = R[2] + g; } else if (side === 1) { p.x = R[0] + g; p.z = lerp(R[2] + 0.9, R[3] - 0.9, rnd()); } else { p.x = R[1] - g; p.z = lerp(R[2] + 0.9, R[3] - 0.9, rnd()); } }
      else { p.r = k === 'desk3' || k === 'desk' ? 0 : k === 'dokan' || k === 'slide' ? Math.floor(rnd() * 4) : k === 'geta' ? [1, 3][Math.floor(rnd() * 2)] : k === 'bigshelf' ? 0 : [0, 0, 1, 3][Math.floor(rnd() * 4)]; p.x = lerp(R[0] + 0.6, R[1] - 0.6, rnd()); p.z = lerp(R[2] + 0.6, R[3] - 0.8, rnd()); if (k === 'desk3') p.z = lerp(1.2, 2.2, rnd()); if (k === 'desk') { p.x = [1.2, 2.6, 4.0, 5.4][Math.floor(rnd() * 4)]; p.z = [4.4, 6.0, 7.6, 9.2][Math.floor(rnd() * 4)]; } }
      const f = ok(p, t); if (f) { foot.push(f); p.x = +p.x.toFixed(3); p.z = +p.z.toFixed(3); props.push(p); kid++; break; } } }
  const boxes = walls.slice(); props.forEach(p => { const t = T[p.k]; if (t.flat) return; for (const b of t.b || [[-t.w / 2, t.w / 2, 0, t.h, -t.d / 2, t.d / 2]]) { const a = aabb(p, b); a.p = p.id; boxes.push(a); } });
  const w = { walls, boxes, props, home, spots: [], rooms }; const bl = new Uint8Array(GX * GZ), R = 0.2;
  const solid = props.map(p => { const t = T[p.k]; return t.flat ? null : aabb(p, [-t.w / 2, t.w / 2, 0, 1, -t.d / 2, t.d / 2]); }).filter(Boolean).concat(walls);
  for (let c = 0; c < GX * GZ; c++) { const x = cx(c), z = cz(c); if (solid.some(b => x > b.x0 - R && x < b.x1 + R && z > b.z0 - R && z < b.z1 + R)) bl[c] = 1; } w.bl = bl;
  const f0 = field(w, home.x, home.z); let free = 0, reach = 0; for (let c = 0; c < GX * GZ; c++) if (!bl[c]) { free++; if (f0[c] < 1e6) reach++; } if (reach < free * 0.9) return null;
  // かくれ場所：入り口（オニがのぞく所）をさがす
  props.forEach(p => { const t = T[p.k]; let done = 0; for (const s of t.s || []) { if (done >= (p.k === 'bigshelf' ? 2 : 1)) break; const [x, z] = loc(p, s[0], s[1]); if (!inn(x, z, 0.16) || walls.some(q => x > q.x0 - 0.12 && x < q.x1 + 0.12 && z > q.z0 - 0.12 && z < q.z1 + 0.12)) continue; let bc = -1, bd = 1.5; for (let c = 0; c < GX * GZ; c++) { if (bl[c] || f0[c] > 1e6) continue; const d = hyp(cx(c) - x, cz(c) - z); if (d < bd && d > 0.3 && segClear(w, x, 0.3, z, cx(c), 0.3, cz(c), s[4] ? p.id : p.k === 'desk3' || p.k === 'counter' ? -9 : -9)) { bd = d; bc = c; } } if (bc < 0) continue; const a = Math.atan2(cx(bc) - x, cz(bc) - z); w.spots.push({ i: w.spots.length, p: p.id, k: p.k, x, z, pose: s[2], name: s[3], soft: !!s[4], ax: cx(bc), az: cz(bc), face: a, tail: [x + Math.sin(a) * 0.27, z + Math.cos(a) * 0.27] }); done++; } });
  if (w.spots.length < 7) return null; w.f = w.spots.map(s => field(w, s.ax, s.az)); w.f0 = f0; return w;
}
// 視線：3次元の箱と線分の当たり（じゃまが無ければ true）
function segClear(w, ax, ay, az, bx, by, bz, skip = -9) {
  const dx = bx - ax, dy = by - ay, dz = bz - az, B = w.boxes;
  for (let i = 0; i < B.length; i++) { const b = B[i]; if (b.p === skip) continue; let t0 = 0, t1 = 1, a, c;
    if (Math.abs(dx) < 1e-9) { if (ax < b.x0 || ax > b.x1) continue; } else { a = (b.x0 - ax) / dx; c = (b.x1 - ax) / dx; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) continue; }
    if (Math.abs(dz) < 1e-9) { if (az < b.z0 || az > b.z1) continue; } else { a = (b.z0 - az) / dz; c = (b.z1 - az) / dz; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) continue; }
    if (Math.abs(dy) < 1e-9) { if (ay < b.y0 || ay > b.y1) continue; } else { a = (b.y0 - ay) / dy; c = (b.y1 - ay) / dy; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) continue; }
    return false; }
  return true;
}
// 道の長さの地図（ダイクストラ）
const N8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.414], [1, -1, 1.414], [-1, 1, 1.414], [-1, -1, 1.414]];
function field(w, x, z) {
  const D = new Float32Array(GX * GZ).fill(1e9), bl = w.bl, s = freeCell(w, x, z), Q = Array.from({ length: 400 }, () => []); D[s] = 0; Q[0].push(s);
  for (let q = 0; q < Q.length; q++) for (let k = 0; k < Q[q].length; k++) { const c = Q[q][k], d = D[c]; if (Math.floor(d / 0.2) !== q) continue; const i = c % GX, j = (c - i) / GX; for (const n of N8) { const a = i + n[0], b = j + n[1]; if (a < 0 || b < 0 || a >= GX || b >= GZ) continue; const e = b * GX + a; if (bl[e]) continue; if (n[0] && n[1] && (bl[j * GX + a] || bl[b * GX + i])) continue; const v = Math.fround(d + n[2] * CS); if (v < D[e] - 1e-5) { D[e] = v; const h = Math.floor(v / 0.2); if (h < 400) { if (h === q) Q[q].push(e); else Q[h].push(e); } } } }
  return D;
}
function freeCell(w, x, z) { let c = cellOf(x, z); if (!w.bl[c]) return c; let b = c, m = 1e9; for (let i = 0; i < GX * GZ; i++) if (!w.bl[i]) { const d = hyp(cx(i) - x, cz(i) - z); if (d < m) { m = d; b = i; } } return b; }
function walkClear(w, x0, z0, x1, z1) { const d = hyp(x1 - x0, z1 - z0), n = Math.ceil(d / 0.12); for (let i = 0; i <= n; i++) if (w.bl[cellOf(lerp(x0, x1, i / n), lerp(z0, z1, i / n))]) return false; return true; }
function route(w, x0, z0, x1, z1, F) { // (x0,z0)から(x1,z1)へ。Fは行き先の地図
  F = F || field(w, x1, z1); let c = freeCell(w, x0, z0); if (F[c] > 1e6) return []; const pts = [[cx(c), cz(c)]]; let g = 0; while (F[c] > 0.01 && g++ < 400) { const i = c % GX, j = (c - i) / GX; let b = c, m = F[c]; for (const n of N8) { const a = i + n[0], q = j + n[1]; if (a < 0 || q < 0 || a >= GX || q >= GZ) continue; const e = q * GX + a; if (n[0] && n[1] && (w.bl[j * GX + a] || w.bl[q * GX + i])) continue; if (F[e] < m) { m = F[e]; b = e; } } if (b === c) break; c = b; pts.push([cx(c), cz(c)]); }
  const out = []; let k = 0; while (k < pts.length - 1) { let j = pts.length - 1; while (j > k + 1 && !walkClear(w, pts[k][0], pts[k][1], pts[j][0], pts[j][1])) j--; out.push(pts[j]); k = j; } if (!out.length) out.push(pts[0]); return out;
}

// ---------- 1回分の かくれんぼ ----------
const PT = { c: [[0.1, 0.1], [0.32, -0.12], [0.55, 0.08], [0.74, 0]], s: [[0.1, 0.1], [0.45, -0.1], [0.85, 0.1], [1.2, 0]] };
let G = null; let ev = [], quiet = false; const emit = (k, o) => { if (!quiet) ev.push(Object.assign({ k }, o)); };
const body = (x, z, o) => Object.assign({ x, z, face: Math.PI, sp: 0, mv: false, path: [], goal: null, spot: -1, enter: 0, run: false, t: 0, step: 0 }, o);
function newGame(role, lv, pi, seed, mem) {
  const w = WD && WD.seed === seed && WD.pi === pi ? WD : makeWorld(pi, seed), L = LV[lv], rnd = seeded(seed * 31 + 7); WD = w;
  G = { w, role, lv, pi, L, rnd, phase: 'count', t: 0, count: role ? K.SCOUNT : K.COUNT, left: role ? L.stime : L.time, exp: 0, br: K.BR, hold: false, lock: 0, brT: 0, nuts: 3, nutT: 0, nutKnown: 0, doki: 0, near: 99, moved: 0, danger: 0, pts: 0, say: null, stats: { held: 0, chk: 0, wrong: 0, fooled: 0, heard: 0 }, trace: [], mem: mem || {}, checked: w.spots.map(() => -99), H: [], prints: [], rings: [], over: null, end: 0, aim: false, look: 0 };
  const O = G.O = body(w.home.x, w.home.z, { st: 'count', tt: 0, tgt: -1, look: 0, W: w.spots.map(() => 0.7 + rnd() * 0.8), seen: null, lastHear: -9, ph: rnd() * 6 }); O.face = role ? Math.PI : 0;
  if (role === 0) { G.P = body(w.home.x + (rnd() < 0.5 ? -0.8 : 0.8), w.home.z - 0.9, {}); if (L.mem) w.spots.forEach(s => { O.W[s.i] *= 1 + L.mem * Math.min(3, G.mem[s.k] || 0); }); }
  else { G.P = O; const order = w.spots.map(s => s.i).sort(() => rnd() - 0.5).slice(0, L.kids); order.forEach((si, i) => { const s = w.spots[si], h = body(w.home.x + (i - 2) * 0.5, w.home.z - 0.8 - (i % 2) * 0.4, { id: i, to: si, found: false, tail: rnd() < L.tail, gig: 3 + rnd() * L.gig, sway: 1 + rnd() * L.sway, wait: 9 + rnd() * 10, del: i * 0.35, pr: 0 }); h.path = route(w, h.x, h.z, s.ax, s.az, w.f[si]); h.goal = si; h.run = true; G.H.push(h); }); G.wind = 4 + rnd() * 6; }
  return G;
}
const say = (s, d = 1.8, why) => { G.say = { s, t: 0, d }; emit('say', { s, why }); };
function ring(x, z, r, k) { G.rings.push({ x, z, r, k, t: 0 }); if (G.rings.length > 26) G.rings.shift(); }
function goSpot(p, i) { const s = G.w.spots[i]; if (p.spot === i) return; leave(p); p.path = route(G.w, p.x, p.z, s.ax, s.az, G.w.f[i]); p.goal = i; }
function goXZ(p, x, z) { leave(p); const c = freeCell(G.w, clamp(x, 0.2, RW - 0.2), clamp(z, 0.2, RD - 0.2)); p.goal = null; p.path = route(G.w, p.x, p.z, cx(c), cz(c)); }
function leave(p) { if (p.spot >= 0) { const s = G.w.spots[p.spot]; p.spot = -1; p.exit = [s.ax, s.az]; } }
function walk(p, sp, dt) { // 道にそって進む。もどり値=着いたか
  if (p.exit) { const d = hyp(p.exit[0] - p.x, p.exit[1] - p.z); if (d < 0.05) p.exit = null; else { const m = Math.min(d, sp * dt); p.x += (p.exit[0] - p.x) / d * m; p.z += (p.exit[1] - p.z) / d * m; turn(p, Math.atan2(p.exit[0] - p.x, p.exit[1] - p.z), dt, 9); p.mv = true; p.sp = sp; return false; } }
  let m = sp * dt; p.mv = false; p.sp = 0; while (p.path.length && m > 0) { const q = p.path[0], d = hyp(q[0] - p.x, q[1] - p.z); if (d < 0.03) { p.path.shift(); continue; } const k = Math.min(d, m); p.dir = Math.atan2(q[0] - p.x, q[1] - p.z); p.x += (q[0] - p.x) / d * k; p.z += (q[1] - p.z) / d * k; m -= k; p.mv = true; p.sp = sp; } return !p.path.length;
}
function turn(p, a, dt, v = 5) { const d = angd(a, p.face); p.face += clamp(d, -v * dt, v * dt); }
function hideWalk(p, sp, dt) { // かくれる子の動き（入り口→中へ）
  const done = walk(p, sp, dt); if (p.mv && p.dir !== undefined && !p.exit) turn(p, p.dir, dt, 11);
  if (done && !p.exit && p.goal !== null && p.goal >= 0) { const s = G.w.spots[p.goal], d = hyp(s.x - p.x, s.z - p.z), m = Math.min(d, Math.min(sp, 1.7) * dt); if (d > 0.02) { p.x += (s.x - p.x) / d * m; p.z += (s.z - p.z) / d * m; p.mv = true; p.sp = sp; turn(p, Math.atan2(s.x - p.x, s.z - p.z), dt, 9); } else { p.spot = p.goal; p.goal = null; p.mv = false; p.sp = 0; p.face = s.face; emit('hid', { p, s }); } }
  if (p.spot >= 0) p.face += angd(G.w.spots[p.spot].face, p.face) * Math.min(1, dt * 6);
}
const inCone = (e, x, z, L) => { const d = hyp(x - e.x, z - e.z); return d <= L.range && Math.abs(angd(Math.atan2(x - e.x, z - e.z), e.face)) <= L.half; };
function seenFrac(e, p, L) { // 体の4か所のうち、いくつ見えるか
  const d = hyp(p.x - e.x, p.z - e.z); if (d > L.range) return 0; const a = Math.atan2(p.x - e.x, p.z - e.z); if (d > 0.9 && Math.abs(angd(a, e.face)) > L.half) return 0; const po = p.spot >= 0 ? G.w.spots[p.spot].pose : p.run && p.mv ? 's' : 'c', c = Math.cos(a), s = Math.sin(a); let n = 0; for (const q of PT[po]) if (segClear(G.w, e.x, K.EYE, e.z, p.x + c * q[1], q[0], p.z - s * q[1])) n++; return n / 4;
}
function noise(x, z, r, k, src) { // 音：とどく きょりは、かべで へる
  ring(x, z, r, k); const O = G.O; if (G.role || (G.phase !== 'play' && !(G.phase === 'count' && G.L.cear))) return false; const wl = G.w.walls.some(b => { let t0 = 0, t1 = 1; const dx = x - O.x, dz = z - O.z; for (const [p, q, a, c] of [[O.x, dx, b.x0, b.x1], [O.z, dz, b.z0, b.z1]]) { if (Math.abs(q) < 1e-9) { if (p < a || p > c) return false; continue; } let u = (a - p) / q, v = (c - p) / q; if (u > v) [u, v] = [v, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) return false; } return true; }); const d = hyp(x - O.x, z - O.z) * (wl ? K.WALLS : 1);
  if (d > r * G.L.ear) return false; const er = 0.12 * d; const nx = x + (G.rnd() - 0.5) * 2 * er, nz = z + (G.rnd() - 0.5) * 2 * er;
  if (G.phase === 'count') { G.w.spots.forEach(s => { const q = hyp(s.x - nx, s.z - nz); G.O.W[s.i] += 0.25 * Math.exp(-q * q / 5); }); return true; }
  if (O.st === 'got') return true; let trust = 1; if (k === 'nut') { trust = G.nutKnown >= 2 ? G.L.nut : 1; G.nutKnown++; if (G.rnd() > trust) { say('また どんぐり だな？', 1.8); return false; } G.stats.fooled++; }
  G.stats.heard++; G.w.spots.forEach(s => { const q = hyp(s.x - nx, s.z - nz); O.W[s.i] += (k === 'nut' ? 0.8 : 1.6) * Math.exp(-q * q / 2.2); });
  if (O.st === 'peek' && k === 'breath') return true; if (G.t - O.lastHear > 1.2) { O.st = 'alert'; O.tt = 0; O.path = []; O.inv = [nx, nz]; O.why = k; say(k === 'nut' ? 'コロン？ あっちだ！' : k === 'puha' ? '「ぷはっ」て きこえた！' : k === 'breath' ? 'いきの 音…？' : '足音が した！', 1.9); emit('alert', { x: nx, z: nz }); } else if (O.st === 'alert' || O.st === 'inv') { O.inv = [nx, nz]; if (O.st === 'inv') O.path = route(G.w, O.x, O.z, nx, nz); } O.lastHear = G.t; return true;
}
function choose() { // つぎに さがす所：あやしさ ÷ 行く時間
  const O = G.O; let b = -1, m = -1; const c = freeCell(G.w, O.x, O.z); for (const s of G.w.spots) { const t = G.w.f[s.i][c] / G.L.speed; const u = O.W[s.i] / (t + G.L.near) * (0.85 + G.rnd() * 0.3); if (u > m) { m = u; b = s.i; } } return b;
}
function found(why) { if (G.phase !== 'play') return; G.phase = 'end'; G.over = 'found'; G.why = why; G.end = 0; G.O.st = 'got'; G.O.path = []; G.P.path = []; score(); say('みーつけた！', 3); emit('found', { p: G.P, why }); }
function score() { const w = G.over === 'win'; if (G.role === 0) { const sv = G.L.time - G.left; G.pts = Math.round(sv * 10 + G.doki * 25 + Math.min(5, G.moved) * 40 + (w ? 300 * (G.lv + 1) : 0)); } else { const n = G.H.filter(h => h.found).length; G.pts = Math.round(n * 100 + (w ? G.left * 10 + 200 * (G.lv + 1) : 0) - Math.min(n * 20, G.stats.wrong * 10)); } }
function oni(dt) {
  const O = G.O, P = G.P, L = G.L, w = G.w; O.tt += dt; O.look += dt; for (let i = 0; i < O.W.length; i++) O.W[i] += (1 - O.W[i]) * (O.W[i] < 1 ? 0.012 : 0.05) * dt;
  if (O.st === 'think') { O.mv = false; O.sp = 0; if (O.tgt < 0) O.face += dt * TAU / K.SPIN; else turn(O, O.f0 + Math.sin(O.tt * 4.5) * 1.1, dt, 5); if (O.tt > (O.tgt < 0 ? K.SPIN : L.think)) { const i = choose(); O.tgt = i; O.path = route(w, O.x, O.z, w.spots[i].ax, w.spots[i].az, w.f[i]); O.st = 'walk'; O.tt = 0; const s = w.spots[i]; if (L.mem && (G.mem[s.k] || 0) >= 1 && G.checked[i] < 0) say('いつも ' + s.name.split('の')[0] + ' だよね？', 2, 'mem'); else if (G.checked[i] > 0) say('もう1回 見てみよう'); else if (O.near2) { say('このへん あやしい…'); O.near2 = false; } } }
  else if (O.st === 'walk') { const dn = walk(O, L.speed, dt); if (O.dir !== undefined) turn(O, O.dir + Math.sin(O.look * 1.9 + O.ph) * L.sweep, dt, 5); if (dn) { O.st = 'peek'; O.tt = 0; emit('peek', { i: O.tgt }); } }
  else if (O.st === 'peek') { const s = w.spots[O.tgt]; O.mv = false; O.sp = 0; turn(O, Math.atan2(s.x - O.x, s.z - O.z), dt, 7); if (O.tt > K.PEEK) { G.checked[O.tgt] = G.t; G.stats.chk++; const here = P.spot === O.tgt; if (here) { if (!G.hold) { found('breath'); return; } if (G.rnd() < L.care) { found('peek'); return; } say('…いないか'); emit('miss', {}); G.doki += 2; } else if (G.rnd() < 0.4) say(['いないなあ', 'ここじゃ ないか', 'どこかな〜'][Math.floor(G.rnd() * 3)], 1.3); O.W[O.tgt] = 0.05; O.st = 'think'; O.tt = 0; O.f0 = O.face; } }
  else if (O.st === 'alert') { O.mv = false; O.sp = 0; turn(O, Math.atan2(O.inv[0] - O.x, O.inv[1] - O.z), dt, 7); if (O.tt > L.react) { O.tt = 0; let b = null, m = 0.95; for (const q of w.spots) { const d = hyp(q.x - O.inv[0], q.z - O.inv[1]); if (d < m) { m = d; b = q; } } if (b) { O.st = 'walk'; O.tgt = b.i; O.path = route(w, O.x, O.z, b.ax, b.az, w.f[b.i]); } else { O.st = 'inv'; O.path = route(w, O.x, O.z, O.inv[0], O.inv[1]); } } }
  else if (O.st === 'inv') { const dn = walk(O, L.speed * 1.25, dt); if (O.dir !== undefined) turn(O, O.dir + Math.sin(O.look * 2.5) * 0.2, dt, 6); if (dn || O.tt > 9 || (P.spot >= 0 && hyp(P.x - O.x, P.z - O.z) < 0.75)) { O.st = 'scan'; O.path = []; O.tt = 0; O.f0 = O.face; } }
  else if (O.st === 'scan') { O.mv = false; O.sp = 0; turn(O, O.f0 + Math.sin(O.tt * 3.1) * 1.5, dt, 6); if (O.tt > 1.9) { O.st = 'think'; O.tt = 0; O.near2 = true; O.f0 = O.face; } }
  if (O.mv) { O.step += O.sp * dt; if (O.step > 0.62) { O.step = 0; ring(O.x, O.z, 1.5, 'oni'); emit('ostep', { d: hyp(P.x - O.x, P.z - O.z) }); } }
  // 見る
  const v = seenFrac(O, P, L), d = hyp(P.x - O.x, P.z - O.z), still = !P.mv; let q = 0; if (v > 0) { q = v * clamp(1.3 - d / L.range, 0.3, 1.1) * L.eye; q *= P.spot >= 0 ? (G.hold ? 0.06 : 0.16) : P.run && P.mv ? 1.35 : still ? 0.75 : 1; if (P.spot < 0 && d < 3) q *= K.OPEN; } G.vis = v; G.exp = clamp(G.exp + (q > 0 ? q : -0.4) * dt, 0, 1);
  if (G.exp >= 1) { found('see'); return; } if (G.exp > 0.42 && q > 0 && O.st !== 'alert' && O.st !== 'inv' && G.t - O.lastHear > 1.5 && P.spot < 0) { O.st = 'alert'; O.tt = 0; O.inv = [P.x, P.z]; O.path = []; O.lastHear = G.t; say('ん？ いま なにか…', 1.6); emit('alert', { x: P.x, z: P.z }); }
  G.near = Math.min(G.near, d); const dn = clamp(1 - (d - 0.6) / 3.2, 0, 1); G.danger = Math.max(dn, G.exp * 1.1 > 1 ? 1 : G.exp * 1.1); if (d < 2.4) G.doki += dt;
}
function nut(x, z) { if (G.role || G.phase !== 'play' || G.nuts <= 0 || G.nutF) return false; const P = G.P, d = hyp(x - P.x, z - P.z), k = Math.min(1, K.NUTR / (d || 1)); x = clamp(P.x + (x - P.x) * k, 0.2, RW - 0.2); z = clamp(P.z + (z - P.z) * k, 0.2, RD - 0.2); G.nuts--; G.nutF = { x0: P.x, z0: P.z, x, z, t: 0 }; G.aim = false; emit('throw', {}); return true; }
function player(dt, stick) {
  const P = G.P; if (stick && (stick.x || stick.z)) { if (P.spot >= 0) leave(P); if (!P.exit) { P.path = []; P.goal = null; const sp = G.phase === 'count' || P.run ? K.RUN : K.SNEAK, nx = P.x + stick.x * sp * dt, nz = P.z + stick.z * sp * dt, bl = G.w.bl; P.mv = true; P.sp = sp; turn(P, Math.atan2(stick.x, stick.z), dt, 11); if (!bl[cellOf(nx, nz)] || bl[cellOf(P.x, P.z)]) { P.x = clamp(nx, 0.2, RW - 0.2); P.z = clamp(nz, 0.2, RD - 0.2); } else if (!bl[cellOf(nx, P.z)]) P.x = nx; else if (!bl[cellOf(P.x, nz)]) P.z = nz; } else hideWalk(P, K.SNEAK, dt); }
  else hideWalk(P, G.phase === 'count' || P.run ? K.RUN : K.SNEAK, dt);
  const run = P.mv && P.sp > 2; if (P.mv) { P.step += P.sp * dt; if (P.step > (run ? 0.75 : 0.5)) { P.step = 0; noise(P.x, P.z, run ? K.NRUN : K.NSNEAK, 'step'); emit('step', { run }); if (run) G.stats.ran = 1; } }
  // いき
  if (G.phase !== 'play') { G.hold = false; return; } if (G.lock > 0) { G.lock -= dt; G.hold = false; } if (G.hold) { G.br -= dt * (P.mv ? 1.6 : 1); G.stats.held += dt; if (G.br <= 0) { G.br = 0; G.hold = false; G.lock = 1.6; noise(P.x, P.z, K.NPUHA, 'puha'); emit('puha', {}); } } else { G.br = Math.min(K.BR, G.br + dt * K.BRREC); G.brT -= dt; if (G.brT <= 0) { G.brT = 1.7; noise(P.x, P.z, K.NBREATH, 'breath'); } }
}
// さがす役のとき：かくれている子たち
function hiders(dt) {
  const O = G.O, w = G.w, L = G.L;
  for (const h of G.H) { if (h.found) { continue; } if (h.del > 0) { h.del -= dt; continue; } const sp = h.run ? K.RUN : 1.25; if (h.path.length || h.goal !== null || h.exit) hideWalk(h, sp, dt); else h.mv = false;
    if (h.mv) { h.step += h.sp * dt; if (h.step > 0.55) { h.step = 0; const s = h.goal !== null ? w.f[h.goal][freeCell(w, h.x, h.z)] : 0, tot = h.tot || (h.tot = Math.max(s, 1)), u = 1 - s / tot; h.pr++; if (u <= L.prints) G.prints.push({ x: h.x + (h.pr % 2 ? 0.07 : -0.07) * Math.cos(h.face), z: h.z - (h.pr % 2 ? 0.07 : -0.07) * Math.sin(h.face), a: h.face, t: 0, id: h.id }); if (G.prints.length > 90) G.prints.shift(); ring(h.x, h.z, G.phase === 'count' ? 1.2 : 1.6, 'kid'); emit('kstep', { d: hyp(h.x - O.x, h.z - O.z), h }); } }
    if (G.phase !== 'play') continue; const d = hyp(h.x - O.x, h.z - O.z);
    if (h.spot >= 0) { const s = w.spots[h.spot]; h.gig -= dt; if (h.gig <= 0) { h.gig = L.gig * (0.7 + G.rnd() * 0.6); if (d < K.GIG) { const er = L.gerr, gx = s.x + (G.rnd() - 0.5) * er, gz = s.z + (G.rnd() - 0.5) * er; ring(gx, gz, 1.3, 'gig'); emit('giggle', { x: gx, z: gz, h }); } } h.sway -= dt; if (h.sway <= 0) { h.sway = L.sway * (0.7 + G.rnd() * 0.6); if (s.soft) { G.sway = G.sway || {}; G.sway[s.p] = 1.1; emit('sway', { s }); } }
      h.wait -= dt; if (L.move && h.wait < 0 && d > 3.4 && !segClear(w, O.x, K.EYE, O.z, h.x, 0.5, h.z)) { h.wait = 12 + G.rnd() * 14; if (G.rnd() < L.move) { const c = w.spots.filter(q => !G.H.some(k => !k.found && (k.spot === q.i || k.goal === q.i)) && hyp(q.x - O.x, q.z - O.z) > 3 && w.f[q.i][freeCell(w, h.x, h.z)] < 7).sort((a, b) => (G.checked[b.i] - G.checked[a.i]) || G.rnd() - 0.5)[0]; if (c) { h.tot = 0; h.run = false; h.tail = G.rnd() < L.tail; goSpot(h, c.i); emit('kmove', { h }); } } } }
    const v = seenFrac(O, h, L.seek); h.v = v; const q = v * clamp(1.4 - d / L.seek.range, 0.35, 1.2) * 2.6 * (h.spot >= 0 ? 0.3 : 1); h.exp = clamp((h.exp || 0) + (q > 0 ? q : -0.5) * dt, 0, 1); if (h.exp >= 1) getKid(h, 'see'); }
  if (L.wind && G.phase === 'play') { G.wind -= dt; if (G.wind <= 0) { G.wind = 7 + G.rnd() * 7; const s = w.spots.filter(q => q.soft); if (s.length) { const q = s[Math.floor(G.rnd() * s.length)]; G.sway = G.sway || {}; G.sway[q.p] = 0.9; emit('sway', { s: q }); } } }
  for (const p of G.prints) p.t += dt; while (G.prints.length && G.prints[0].t > K.PRINT) G.prints.shift();
}
function getKid(h, why) { if (h.found) return; h.found = true; h.ft = G.t; h.path = []; h.exit = null; h.mv = false; const s = h.spot >= 0 ? G.w.spots[h.spot] : null; if (s) { h.sx = s.ax; h.sz = s.az; } emit('kid', { h, why, n: G.H.filter(q => q.found).length }); if (G.H.every(q => q.found)) { G.phase = 'end'; G.over = 'win'; G.end = 0; score(); emit('end', {}); } }
function seeker(dt, stick) {
  const O = G.O, w = G.w; O.tt += dt; if (O.st === 'peek') { const s = w.spots[O.tgt]; O.mv = false; O.sp = 0; turn(O, Math.atan2(s.x - O.x, s.z - O.z), dt, 9); if (O.tt > K.SPEEK) { G.checked[O.tgt] = G.t; G.stats.chk++; const h = G.H.find(q => !q.found && q.spot === O.tgt); if (h) getKid(h, 'peek'); else { G.stats.wrong++; emit('empty', { s }); } O.st = 'free'; O.tt = 0; O.f0 = O.face; if (O.next >= 0 && G.phase === 'play') peekAt(O.next); } return; }
  if (stick && (stick.x || stick.z)) { O.path = []; O.tgt = -1; const sp = K.SEEK, nx = O.x + stick.x * sp * dt, nz = O.z + stick.z * sp * dt, bl = w.bl; O.mv = true; O.sp = sp; O.dir = Math.atan2(stick.x, stick.z); if (!bl[cellOf(nx, nz)] || bl[cellOf(O.x, O.z)]) { O.x = clamp(nx, 0.2, RW - 0.2); O.z = clamp(nz, 0.2, RD - 0.2); } else if (!bl[cellOf(nx, O.z)]) O.x = nx; else if (!bl[cellOf(O.x, nz)]) O.z = nz; O.tt = 0; O.f0 = O.dir; }
  else { const had = O.path.length > 0, dn = walk(O, K.SEEK, dt); if (dn && O.tgt >= 0) { O.st = 'peek'; O.tt = 0; emit('peek', { i: O.tgt }); return; } if (had) { O.tt = 0; O.f0 = O.dir; } }
  if (O.mv && O.dir !== undefined) turn(O, O.dir + Math.sin(G.t * 3) * 0.25, dt, 8); else turn(O, (O.f0 || O.face) + Math.sin(O.tt * 1.5) * 1.25, dt, 4);
  if (O.mv) { O.step += O.sp * dt; if (O.step > 0.7) { O.step = 0; emit('ostep', { d: 0 }); } }
}
function peekAt(i) { const O = G.O, s = G.w.spots[i]; if (O.st === 'peek') { if (i !== O.tgt) O.next = i; return; } O.next = -1; O.st = 'free'; O.tgt = i; O.path = route(G.w, O.x, O.z, s.ax, s.az, G.w.f[i]); }
function tick(dt, stick) {
  G.t += dt; for (let i = G.rings.length - 1; i >= 0; i--) { G.rings[i].t += dt; if (G.rings[i].t > 0.9) G.rings.splice(i, 1); } if (G.say) { G.say.t += dt; if (G.say.t > G.say.d) G.say = null; } if (G.sway) for (const k in G.sway) { G.sway[k] -= dt; if (G.sway[k] <= 0) delete G.sway[k]; }
  if (G.phase === 'end') { G.end += dt; return; }
  if (G.phase === 'count') { const n0 = Math.ceil(G.count); G.count -= dt; const n = Math.ceil(G.count); if (n !== n0 && n > 0) emit('num', { n: (G.role ? 10 - Math.floor(n * 10 / K.SCOUNT) : 11 - n) }); if (G.role === 0) player(dt, stick); else hiders(dt); if (G.count <= 0) { G.phase = 'play'; G.O.st = G.role ? 'free' : 'think'; G.O.tt = 0; G.O.f0 = Math.PI; G.t0 = G.t; if (G.role) { G.O.face = Math.PI; for (const h of G.H) if (h.spot < 0) { h.path = route(G.w, h.x, h.z, G.w.spots[h.goal].ax, G.w.spots[h.goal].az, G.w.f[h.goal]); } } say(G.role ? 'もういいよー！' : 'もういいかい！ いくよ〜', 1.8); emit('go', {}); } return; }
  G.left -= dt; if (G.role === 0) { player(dt, stick); if (G.nutF) { G.nutF.t += dt; if (G.nutF.t > 0.65) { const n = G.nutF; G.nutF = null; G.nutL = { x: n.x, z: n.z, t: 0 }; emit('nut', n); noise(n.x, n.z, K.NNUT, 'nut'); } } if (G.phase === 'play') oni(dt); if ((G.tq = (G.tq || 0) + dt) > 0.35) { G.tq = 0; G.trace.push([G.O.x, G.O.z]); } } else { seeker(dt, stick); hiders(dt); G.danger = 0; for (const h of G.H) if (!h.found) G.danger = Math.max(G.danger, clamp(1 - (hyp(h.x - G.O.x, h.z - G.O.z) - 0.8) / 2.6, 0, 1)); }
  if (G.phase === 'play' && G.left <= 0) { G.left = 0; G.phase = 'end'; G.over = G.role === 0 ? 'win' : 'time'; G.end = 0; score(); say(G.role === 0 ? 'こうさ〜ん！ どこ〜？' : 'じかんぎれ〜', 3); emit('end', {}); }
}
// ---------- 自動で遊ぶ役（むずかしさの確かめ・おてほん用） ----------
function mkBot(kind) {
  const r = Math.random; let first = false, tH = 0, hold = false, tM = 0, clue = {}, idleT = 0, react = 0;
  return dt => { const P = G.P, O = G.O, w = G.w; if (G.phase === 'end' || kind === 'idle') return;
    if (G.role === 0) { const d = hyp(P.x - O.x, P.z - O.z);
      if (!first) { first = true; const c = w.spots.slice().sort((a, b) => w.f[a.i][freeCell(w, P.x, P.z)] - w.f[b.i][freeCell(w, P.x, P.z)]); goSpot(P, kind === 'good' ? c.filter(s => w.f[s.i][freeCell(w, P.x, P.z)] < 21).sort((a, b) => (G.mem[a.k] || 0) - (G.mem[b.k] || 0) || hyp(b.x - O.x, b.z - O.z) - hyp(a.x - O.x, a.z - O.z))[Math.floor(r() * 3)].i : c[Math.floor(r() * c.length * 0.8)].i); return; }
      if (G.phase !== 'play') return; P.run = false; const lim = kind === 'good' ? 1.9 : 1.6; if (d < lim) { react += dt; if (react > (kind === 'good' ? 0.15 : 0.45) && (kind === 'good' || tH || r() < dt * 2.2)) { hold = true; tH = 1; } } else { hold = false; react = 0; tH = 0; } if (kind === 'good' && G.br < 0.35) hold = false; if (kind === 'first' && G.br < 0.3 && r() < 0.5) hold = false; G.hold = hold && G.lock <= 0;
      if (kind === 'good' && P.spot >= 0) { tM -= dt; const coming = O.tgt === P.spot && O.st === 'walk' && d < 4.6; if (coming && G.nuts > 0 && !G.nutF && d > 1.7) { const far = w.spots.slice().sort((a, b) => hyp(b.x - P.x, b.z - P.z) - hyp(a.x - P.x, a.z - P.z))[0]; nut(far.x, far.z); } if (tM < 0 && d > 3.6 && G.vis === 0) { tM = 2; const here = G.checked[P.spot]; if (here < 0) { const c = w.spots.filter(s => G.checked[s.i] > 0 && G.t - G.checked[s.i] < 25 && w.f[s.i][freeCell(w, P.x, P.z)] < 4.5 && hyp(s.x - O.x, s.z - O.z) > 3.2)[0]; if (c) goSpot(P, c.i); } } } }
    else if (G.phase === 'play' && O.st !== 'peek') { idleT += dt; const wt = kind === 'good' ? 0.35 : 1.1; if (O.tgt >= 0 && O.path.length) return; if (idleT < wt) return; idleT = 0; let b = -1, m = -1; const c = freeCell(w, O.x, O.z); for (const s of w.spots) { let e = G.t - G.checked[s.i] < 60 ? 0.04 : 1; const n = kind === 'good' ? 1 : 0.35; for (const q of G.clues || []) { const dd = hyp(q.x - s.x, q.z - s.z); if (G.t - q.t < 14 && q.t > G.checked[s.i]) e += n * q.w * Math.exp(-dd * dd / 0.9); } const u = e / (w.f[s.i][c] + 1.5) * (kind === 'good' ? 1 : 0.5 + r()); if (u > m) { m = u; b = s.i; } } if (b >= 0) peekAt(b); }
  };
}
function auto(role, lv, kind, n = 40, pi = -1, mem = {}) { // 絵なしで n 回あそぶ
  const g0 = G, w0 = WD, e0 = ev; let win = 0, tt = 0, pts = 0, why = {}, fd = 0; for (let i = 0; i < n; i++) { ev = []; newGame(role, lv, pi < 0 ? i % PLACES.length : pi, 1000 + i * 7 + lv, mem); G.rnd = seeded(i * 13 + 5); G.clues = []; const b = mkBot(kind); let c = 0; while (G.phase !== 'end' && c++ < 6000) { b(1 / 30); tick(1 / 30, null); if (role) for (const e of ev) { if (e.k === 'giggle') G.clues.push({ x: e.x, z: e.z, w: 3, t: G.t }); if (e.k === 'sway') G.clues.push({ x: e.s.x, z: e.s.z, w: 2.4, t: G.t }); } if (role && c % 10 === 0) for (const h of G.H) if (!h.found && h.spot >= 0 && h.tail && tailSeen(h)) G.clues.push({ x: h.x, z: h.z, w: 1.6, t: G.t }); if (role && G.phase === 'play' && !G.pc) { G.pc = 1; for (const h of G.H) { const q = G.prints.filter(p => p.id === h.id).pop(); if (q) G.clues.push({ x: q.x + Math.sin(q.a) * 0.6, z: q.z + Math.cos(q.a) * 0.6, w: 2, t: G.t + 12 }); } } ev.length = 0; } if (G.over === 'win') win++; if (!role) { tt += G.L.time - G.left; why[G.why || 'win'] = (why[G.why || 'win'] || 0) + 1; } else { tt += G.L.stime - G.left; fd += G.H.filter(h => h.found).length / G.H.length; } pts += G.pts; } G = g0; WD = w0; ev = e0; return { win: win / n, t: +(tt / n).toFixed(1), pts: Math.round(pts / n), why, fd: +(fd / n).toFixed(2) };
}
const tailSeen = h => { const s = G.w.spots[h.spot], O = G.O; return inCone(O, s.tail[0], s.tail[1], G.L.seek) && segClear(G.w, O.x, K.EYE, O.z, s.tail[0], 0.16, s.tail[1], s.soft ? s.p : -9); };

// ---------- 実験：同じ部屋で、場所ごとに何百回 ----------
const LX = 20, LZ = 26, LN = LX * LZ, LC = 0.5, LMAX = 120;
function labNew(w) { const L = { w, vis: null, row: 0, bl: new Uint8Array(LN), res: [0, 1, 2].map(() => ({ n: 0, sum: new Float64Array(LN), sp: w.spots.map(() => []), last: null })) }; for (let c = 0; c < LN; c++) { const x = (c % LX + 0.5) * LC, z = (Math.floor(c / LX) + 0.5) * LC; if (w.boxes.some(b => b.y0 < 0.9 && x > b.x0 - 0.05 && x < b.x1 + 0.05 && z > b.z0 - 0.05 && z < b.z1 + 0.05)) L.bl[c] = 1; } L.vis = new Uint8Array(LN * LN); return L; }
function labPrep(L, ms) { const t = performance.now(), R2 = PC.LAB.range ** 2; while (L.row < LN && performance.now() - t < ms) { const a = L.row++, ax = (a % LX + 0.5) * LC, az = (Math.floor(a / LX) + 0.5) * LC; for (let b = 0; b < LN; b++) { if (L.bl[b]) continue; const bx = (b % LX + 0.5) * LC, bz = (Math.floor(b / LX) + 0.5) * LC, d = (ax - bx) ** 2 + (az - bz) ** 2; if (d <= R2 && segClear(L.w, ax, K.EYE, az, bx, 0.45, bz)) L.vis[a * LN + b] = 1; } } return L.row >= LN; }
function labOrder(L, st, r) { // オニの 探し方：0=近い所から 1=すみから 2=でたらめ
  const w = L.w, n = w.spots.length, left = w.spots.map(s => s.i), out = []; if (st === 0) { let c = freeCell(w, w.home.x, w.home.z); while (left.length) { let b = 0, m = 1e9; left.forEach((i, k) => { const d = (w.f[i][c] + 0.4) * (0.75 + r() * 0.5); if (d < m) { m = d; b = k; } }); const i = left.splice(b, 1)[0]; out.push(i); c = freeCell(w, w.spots[i].ax, w.spots[i].az); } return out; }
  if (st === 1) { const cs = [[0, 0], [RW, 0], [0, RD], [RW, RD]], k = cs[Math.floor(r() * 4)], a0 = Math.atan2(k[0] - RW / 2, k[1] - RD / 2), sg = r() < 0.5 ? 1 : -1, rim = s => Math.min(s.x, RW - s.x, s.z, RD - s.z); return left.sort((a, b) => { const A = w.spots[a], B = w.spots[b], f = s => { let q = angd(Math.atan2(s.x - RW / 2, s.z - RD / 2), a0) * sg; if (q < -0.25) q += TAU; return q + (rim(s) > 2.1 ? 10 : 0); }; return f(A) - f(B); }); }
  let last = -1; for (let i = 0; i < 90; i++) { let k; do k = Math.floor(r() * n); while (k === last); out.push(k); last = k; } return out;
}
function labRun(L, st, r) { const w = L.w, R = L.res[st], C = PC.LAB, seen = new Float32Array(LN).fill(LMAX), ord = labOrder(L, st, r), got = w.spots.map(() => LMAX), tr = [[w.home.x, w.home.z]]; let x = w.home.x, z = w.home.z, t = 0, face = Math.PI, ph = r() * 6;
  const look = f => { const a = clamp(Math.floor(z / LC), 0, LZ - 1) * LX + clamp(Math.floor(x / LC), 0, LX - 1), i0 = Math.max(0, Math.floor((x - C.range) / LC)), i1 = Math.min(LX - 1, Math.floor((x + C.range) / LC)), j0 = Math.max(0, Math.floor((z - C.range) / LC)), j1 = Math.min(LZ - 1, Math.floor((z + C.range) / LC)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const c = j * LX + i; if (seen[c] <= t || !L.vis[a * LN + c]) continue; const dx = (i + 0.5) * LC - x, dz = (j + 0.5) * LC - z; if (dx * dx + dz * dz < 0.7 || Math.abs(angd(Math.atan2(dx, dz), f)) <= C.half) seen[c] = t; } };
  for (const i of ord) { if (t >= LMAX) break; const pth = route(w, x, z, w.spots[i].ax, w.spots[i].az, w.f[i]); for (const q of pth) { let d = hyp(q[0] - x, q[1] - z); if (d < 0.02) continue; face = Math.atan2(q[0] - x, q[1] - z); const ux = (q[0] - x) / d, uz = (q[1] - z) / d; while (d > 0.01) { const m = Math.min(d, C.speed * 0.25); x += ux * m; z += uz * m; d -= m; t += m / C.speed; look(face + Math.sin(t * 1.9 + ph) * 0.6); } tr.push([x, z]); } t += K.PEEK; if (got[i] === LMAX) got[i] = Math.min(t, LMAX); if (st !== 2 && got.every(g => g < LMAX)) break; if (st === 2 && got.every(g => g < LMAX)) break; }
  for (let c = 0; c < LN; c++) R.sum[c] += seen[c]; got.forEach((g, i) => R.sp[i].push(g)); R.n++; R.last = tr; R.lastT = t;
}
const labMean = (R, i) => R.sp[i].reduce((a, b) => a + b, 0) / Math.max(1, R.n);
// ===== LOGIC END =====
// ================= 絵（3D） =================
const $ = id => document.getElementById(id), RM = matchMedia('(prefers-reduced-motion: reduce)').matches, sgn = v => v < 0 ? -1 : 1, FONT = '"Hiragino Maru Gothic ProN","Yu Gothic","Noto Sans JP",sans-serif';
const store = { get(k, d) { try { const v = localStorage.getItem('kakurenbo:' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem('kakurenbo:' + k, JSON.stringify(v)); } catch (e) {} } };
const cv = $('kkMain'), ov = $('kkOv'), wrap = $('kkWrap'), octx = ov.getContext('2d');
const R3 = new THREE.WebGLRenderer({ canvas: cv, antialias: true, stencil: true, powerPreference: 'high-performance' });
R3.shadowMap.enabled = true; R3.shadowMap.type = THREE.PCFShadowMap; R3.shadowMap.autoUpdate = false; R3.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, 0.8, 0.5, 80);
const hemi = new THREE.HemisphereLight(0xe2d6f2, 0xa87858, 2.15); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffb06a, 3.3); sun.castShadow = true; sun.shadow.mapSize.set(1280, 1280); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.03; sun.position.set(-9, 8.6, 1.5); sun.target.position.set(5, 0, 6.8);
Object.assign(sun.shadow.camera, { left: -9.5, right: 9.5, top: 9, bottom: -9, near: 1, far: 34 }); scene.add(sun, sun.target);
function canvasTex(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
// 部品をまとめて1つの形にする（軽くするため）
class Bld {
  constructor() { this.p = []; this.n = []; this.c = []; this.i = []; }
  add(g, col, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) { const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz)); if (this.base) m.premultiply(this.base); const q = g.index ? g : g, P = q.attributes.position, N = q.attributes.normal, nm = new THREE.Matrix3().getNormalMatrix(m), v = new THREE.Vector3(), c = new THREE.Color(col), b = this.p.length / 3; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m); this.p.push(v.x, v.y, v.z); v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); this.n.push(v.x, v.y, v.z); this.c.push(c.r, c.g, c.b); } if (q.index) for (let i = 0; i < q.index.count; i++) this.i.push(b + q.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(b + i); g.dispose(); return this; }
  box(w, h, d, col, x = 0, y = 0, z = 0, r = 0.02, ry = 0, rx = 0, rz = 0) { return this.add(rbox(w, h, d, Math.min(r, w / 2.1, h / 2.1, d / 2.1)), col, x, y, z, rx, ry, rz); }
  cyl(a, b2, h, col, x = 0, y = 0, z = 0, s = 16, rx = 0, rz = 0) { return this.add(new THREE.CylinderGeometry(a, b2, h, s), col, x, y, z, rx, 0, rz); }
  mesh(mat, rec = true) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = rec; return m; }
}
function rbox(w, h, d, r) { const s = 3, g = new THREE.BoxGeometry(w, h, d, s, s, s), p = g.attributes.position, n = g.attributes.normal, v = new THREE.Vector3(), q = new THREE.Vector3(), H = [w / 2, h / 2, d / 2]; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const a = [v.x, v.y, v.z].map((t, k) => { const u = t / H[k]; return Math.abs(u) > 0.99 ? sgn(u) * H[k] : sgn(u) * (H[k] - r); }); q.set(clamp(a[0], -H[0] + r, H[0] - r), clamp(a[1], -H[1] + r, H[1] - r), clamp(a[2], -H[2] + r, H[2] - r)); v.set(a[0] - q.x, a[1] - q.y, a[2] - q.z).normalize(); p.setXYZ(i, q.x + v.x * r, q.y + v.y * r, q.z + v.z * r); n.setXYZ(i, v.x, v.y, v.z); } return g; }
// 木目・布のざらつき、ゆかの近くの暗さを足した材質
const propMat = new THREE.MeshLambertMaterial({ vertexColors: true }), softMat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
for (const m of [propMat, softMat]) m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;\nfloat hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}\nfloat ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=(.88+.22*ns(vW*vec3(6.,34.,6.)))*mix(.62,1.,smoothstep(0.,.42,vW.y));'); };
const WOOD = 0x8a5630, WOOD2 = 0x6b3f24, WOODL = 0xc08a54, IRON = 0x3a3440;
// 家具の絵（原点＝ゆかの中心、前＝+z）
const ART = {
  tansu(b, t) { b.box(1.4, 1.27, 0.48, WOOD2, 0, 0.7, 0); b.box(1.46, 0.05, 0.52, WOOD, 0, 1.34, 0); b.box(1.36, 0.08, 0.44, 0x3c2316, 0, 0.04, 0); const H = [0.17, 0.44, 0.71]; for (const y of H) for (const s of [-1, 1]) { b.box(0.64, 0.24, 0.03, WOOD, s * 0.34, y + 0.06, 0.245, 0.012); b.box(0.13, 0.025, 0.03, IRON, s * 0.34, y + 0.06, 0.27, 0.01); for (const q of [-1, 1]) b.box(0.04, 0.09, 0.012, IRON, s * 0.34 + q * 0.28, y + 0.06, 0.262, 0.004); } b.box(1.3, 0.34, 0.03, WOOD, 0, 1.12, 0.245, 0.012); b.box(0.02, 0.34, 0.035, WOOD2, 0, 1.12, 0.25, 0.004); for (const s of [-1, 1]) b.cyl(0.035, 0.035, 0.02, IRON, s * 0.09, 1.12, 0.27, 12, Math.PI / 2); b.cyl(0.07, 0.05, 0.15, 0x4b7a86, -0.4, 1.44, 0); b.box(0.36, 0.1, 0.24, 0xb5533c, 0.36, 1.41, 0, 0.02, 0.2); },
  byobu(b) { const n = 4, w = 0.48; for (let i = 0; i < n; i++) { const x = (i - 1.5) * w * 0.97, a = (i % 2 ? 1 : -1) * 0.3; b.box(w, 1.2, 0.035, 0x4a2a1c, x, 0.64, 0, 0.01, a); for (const s of [1, -1]) b.box(w - 0.06, 1.12, 0.01, 0xe9c777, x + s * Math.sin(a) * 0.02, 0.64, s * 0.018, 0.003, a); b.add(new THREE.SphereGeometry(0.12, 12, 8), i % 2 ? 0x55794a : 0x6d8f55, x, 0.42 + (i % 2) * 0.12, 0.03, 0, a, 0, 1.3, 0.55, 0.12); b.add(new THREE.SphereGeometry(0.05, 10, 8), 0xd85a4a, x + 0.06, 0.8 - (i % 2) * 0.1, 0.035, 0, a, 0, 1, 1, 0.15); } },
  zabu(b) { const C = [0xa8443c, 0x4d5d8c, 0xc79436, 0x5c7f5a, 0x8a4a72, 0xa8443c, 0x4d5d8c]; C.forEach((c, i) => { b.box(0.92, 0.13, 0.64, c, (i % 3 - 1) * 0.03, 0.065 + i * 0.12, (i % 2) * 0.03, 0.06, (i % 3 - 1) * 0.09); b.box(0.05, 0.03, 0.05, 0xf3e0b0, (i % 3 - 1) * 0.03, 0.135 + i * 0.12, 0, 0.01); }); },
  tsubo(b) { const pr = [[0.2, 0], [0.3, 0.12], [0.335, 0.4], [0.3, 0.68], [0.2, 0.86], [0.18, 0.92], [0.23, 1.0], [0.19, 1.0], [0.15, 0.9]].map(q => new THREE.Vector2(q[0], q[1])); b.add(new THREE.LatheGeometry(pr, 28), 0x7a4a34); b.add(new THREE.TorusGeometry(0.325, 0.02, 6, 28), 0xc9b38a, 0, 0.5, 0, Math.PI / 2); b.add(new THREE.TorusGeometry(0.318, 0.012, 6, 28), 0xc9b38a, 0, 0.57, 0, Math.PI / 2); for (let i = 0; i < 9; i++) b.cyl(0.006, 0.01, 0.6, 0x8f7a48, Math.cos(i * 2.4) * 0.07, 1.22, Math.sin(i * 2.4) * 0.07, 5, Math.sin(i * 2.4) * 0.3, -Math.cos(i * 2.4) * 0.3); for (let i = 0; i < 9; i++) b.add(new THREE.SphereGeometry(0.045, 8, 6), 0xe9d29a, Math.cos(i * 2.4) * 0.17, 1.52, Math.sin(i * 2.4) * 0.17, 0, 0, 0, 0.7, 1.6, 0.7); },
  irori(b) { for (const s of [-1, 1]) { b.box(1.5, 0.1, 0.16, WOOD, 0, 0.05, s * 0.67); b.box(0.16, 0.1, 1.2, WOOD, s * 0.67, 0.05, 0); } b.box(1.2, 0.04, 1.2, 0xa89c94, 0, 0.02, 0, 0.01); for (let i = 0; i < 4; i++) b.cyl(0.035, 0.035, 0.34, 0x4a3026, 0, 0.09, 0, 8, Math.PI / 2, i * 0.8); b.add(new THREE.SphereGeometry(0.09, 10, 8), 0xff7a3a, 0, 0.09, 0, 0, 0, 0, 1, 0.5, 1); b.add(new THREE.SphereGeometry(0.17, 18, 12), IRON, 0, 0.36, 0, 0, 0, 0, 1, 0.75, 1); b.cyl(0.1, 0.1, 0.03, 0x54495a, 0, 0.49, 0); b.cyl(0.03, 0.05, 0.14, IRON, 0.18, 0.4, 0, 8, 0, -0.9); },
  desk3(b) { b.box(1.5, 0.88, 0.05, WOODL, 0, 0.48, 0.345); for (const s of [-1, 1]) b.box(0.05, 0.88, 0.7, WOODL, s * 0.72, 0.48, 0); b.box(1.58, 0.06, 0.82, WOOD, 0, 0.95, 0); b.box(1.2, 0.5, 0.02, 0xd9a86c, 0, 0.5, 0.378, 0.008); b.box(0.34, 0.03, 0.24, 0x3f7a6a, -0.4, 1.0, 0.02, 0.008, 0.2); b.box(0.3, 0.05, 0.22, 0xf6efe0, 0.36, 1.0, 0, 0.008, -0.15); b.cyl(0.05, 0.04, 0.1, 0xd9576a, 0.62, 1.03, -0.2); },
  counter(b) { b.box(2.2, 0.88, 0.06, WOODL, 0, 0.46, 0.32); b.box(2.3, 0.07, 0.78, WOOD, 0, 0.95, 0); for (const s of [-1, 1]) b.box(0.05, 0.88, 0.2, WOODL, s * 1.07, 0.46, 0.24); for (let i = 0; i < 4; i++) b.box(0.46, 0.62, 0.02, 0xd9a86c, -0.81 + i * 0.54, 0.5, 0.355, 0.008); [0xa8443c, 0x4d5d8c, 0xc79436].forEach((c, i) => b.box(0.3, 0.05, 0.22, c, -0.7, 1.01 + i * 0.05, 0, 0.008, i * 0.15)); b.cyl(0.12, 0.14, 0.03, IRON, 0.7, 1.0, 0); b.cyl(0.012, 0.012, 0.3, IRON, 0.7, 1.15, 0, 6); b.cyl(0.05, 0.13, 0.13, 0x4b8a72, 0.7, 1.32, 0); },
  desk(b) { b.box(0.68, 0.04, 0.46, WOODL, 0, 0.65, 0, 0.012); b.box(0.6, 0.12, 0.38, 0x9aa3ad, 0, 0.56, 0); for (const x of [-1, 1]) for (const z of [-1, 1]) b.cyl(0.014, 0.014, 0.6, 0x7d8791, x * 0.29, 0.3, z * 0.18, 6); b.box(0.2, 0.012, 0.27, 0xe7d36b, 0.12, 0.678, 0.02, 0.004, 0.2); b.box(0.36, 0.035, 0.34, WOODL, 0, 0.38, -0.12, 0.012); },
  shelf(b) { bookcase(b, 1.7, 1.0, 0.42, 2, 5); }, bigshelf(b) { bookcase(b, 2.5, 1.55, 0.46, 3, 9); },
  organ(b) { b.box(1.5, 0.62, 0.5, WOOD2, 0, 0.35, -0.03); b.box(1.5, 0.46, 0.3, WOOD2, 0, 0.87, -0.13); b.box(1.56, 0.04, 0.36, WOOD, 0, 1.11, -0.12); b.box(1.36, 0.05, 0.18, 0xfbf6ea, 0, 0.68, 0.17, 0.008); for (let i = 0; i < 19; i++) if (i % 7 !== 2 && i % 7 !== 6) b.box(0.03, 0.035, 0.1, 0x2a2430, -0.62 + i * 0.07, 0.715, 0.13, 0.004); b.box(0.5, 0.3, 0.02, 0xfbf6ea, 0, 0.92, 0.05, 0.004, 0, -0.2); for (const s of [-1, 1]) b.box(0.09, 0.02, 0.12, 0xb58a3a, s * 0.12, 0.06, 0.27, 0.004); },
  panel(b) { for (const s of [-1, 1]) { b.cyl(0.03, 0.03, 1.6, 0x8c949c, s * 0.82, 0.8, 0, 8); b.box(0.06, 0.04, 0.5, 0x8c949c, s * 0.82, 0.02, 0); } b.box(1.64, 1.3, 0.05, 0x6b8f78, 0, 0.94, 0); const C = [0xf6efe0, 0xf3c9a0, 0xbfd8e8, 0xf6e6a0, 0xe8b8c0, 0xf6efe0]; C.forEach((c, i) => { const x = -0.53 + (i % 3) * 0.53, y = 1.24 - Math.floor(i / 3) * 0.6; b.box(0.4, 0.46, 0.012, c, x, y, 0.032, 0.003, 0, 0, (i % 2 ? 1 : -1) * 0.04); b.add(new THREE.SphereGeometry(0.09, 10, 8), [0xe8703a, 0x4d8c5a, 0x4d5d8c, 0xd9576a][i % 4], x, y - 0.03, 0.036, 0, 0, 0, 1, 1, 0.08); }); },
  tobi(b) { for (let i = 0; i < 5; i++) { const w = 1.1 - i * 0.05, d = 0.6 - i * 0.05; b.box(w, 0.155, d, i % 2 ? 0xc99a62 : WOODL, 0, 0.08 + i * 0.163, 0, 0.015); b.box(0.2, 0.05, d + 0.006, 0x5a3a24, 0, 0.09 + i * 0.163, 0, 0.004); } b.box(0.9, 0.18, 0.4, 0xf4ecd8, 0, 0.9, 0, 0.07); },
  geta(b) { b.box(2.0, 1.14, 0.36, 0xb98a5c, 0, 0.6, -0.02); b.box(2.06, 0.05, 0.42, WOOD, 0, 1.18, 0); for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { const x = -0.82 + c * 0.328, y = 0.17 + r * 0.27; b.box(0.29, 0.22, 0.03, 0x4a3226, x, y, 0.165, 0.004); if ((r * 5 + c * 3) % 4) for (const s of [-1, 1]) b.box(0.07, 0.07, 0.05, [0xf6f2e8, 0xe8703a, 0x4d8cc0, 0xd9576a][(r + c * 3) % 4], x + s * 0.05, y - 0.06, 0.175, 0.02); } },
  sofa(b) { const c = 0x5f7f78, d = 0x7a9a90; b.box(1.8, 0.3, 0.74, c, 0, 0.22, 0.03, 0.07); b.box(1.8, 0.6, 0.22, c, 0, 0.5, -0.29, 0.09); for (const s of [-1, 1]) { b.box(0.2, 0.52, 0.76, c, s * 0.82, 0.3, 0.02, 0.08); b.box(0.68, 0.14, 0.52, d, s * 0.355, 0.42, 0.1, 0.06); } b.box(0.34, 0.34, 0.1, 0xe8a04a, 0.5, 0.6, -0.1, 0.05, 0.3, -0.3); },
  dokan(b) { const g = new THREE.CylinderGeometry(0.66, 0.66, 2.1, 36, 1, true), g2 = new THREE.CylinderGeometry(0.52, 0.52, 2.1, 32, 1, true); { const n = g2.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); const ix = g2.index; for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, a); } } b.add(g, 0xb9b3ac, 0, 0.62, 0, Math.PI / 2); b.add(g2, 0x5a5560, 0, 0.62, 0, Math.PI / 2); for (const s of [1, -1]) b.add(new THREE.RingGeometry(0.52, 0.66, 36), 0xd2ccc4, 0, 0.62, s * 1.051, 0, s > 0 ? 0 : Math.PI, 0); for (const s of [1, -1]) b.add(new THREE.TorusGeometry(0.665, 0.025, 6, 36), 0xa29c96, 0, 0.62, s * 0.8); for (const s of [1, -1]) b.box(0.14, 0.16, 1.9, 0x8f8a86, s * 0.5, 0.08, 0); },
  slide(b) { b.box(1.1, 0.06, 0.95, 0xe2574a, 0, 1.17, -0.87); for (const x of [-1, 1]) for (const z of [-1.3, -0.42]) b.cyl(0.035, 0.035, z < -1 ? 1.75 : 1.75, 0xf0c34a, x * 0.52, 0.87, z, 10); for (const x of [-1, 1]) { b.box(0.03, 0.04, 0.88, 0xf0c34a, x * 0.52, 1.7, -0.86); b.box(0.05, 0.85, 0.9, 0x4d8c9a, x * 0.54, 0.66, -0.87); } b.box(1.06, 0.85, 0.04, 0x4d8c9a, 0, 0.66, -0.42); b.box(0.66, 0.04, 2.05, 0xf4a93c, 0, 0.66, 0.5, 0.015, 0, 0.545); for (const x of [-1, 1]) b.box(0.05, 0.13, 2.05, 0xe2574a, x * 0.33, 0.71, 0.5, 0.02, 0, 0.545); },
  stone(b) { const st = (x, y, z, r, sy, c, sd) => { const g = new THREE.IcosahedronGeometry(r, 3), p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + 0.09 * Math.sin(v.x * 7 + sd) + 0.08 * Math.sin(v.y * 9 + v.z * 6 + sd); p.setXYZ(i, v.x * k, v.y * k, v.z * k); } g.computeVertexNormals(); b.add(g, c, x, y, z, 0, sd, 0, 1, sy, 0.8); }; st(-0.12, 0.4, 0, 0.56, 1.0, 0x8c8890, 1); st(0.42, 0.24, 0.08, 0.36, 0.95, 0x7c7a84, 2.4); for (let i = 0; i < 9; i++) b.add(new THREE.SphereGeometry(0.09, 8, 6), 0x6f8a4c, -0.45 + i * 0.12, 0.8 - Math.abs(i - 3) * 0.075, 0.02 * (i % 3), 0, 0, 0, 1.2, 0.4, 1.2); },
  bench(b) { for (let i = 0; i < 3; i++) b.box(1.6, 0.045, 0.13, WOODL, 0, 0.43, -0.15 + i * 0.15, 0.012); for (const s of [-1, 1]) { b.box(0.08, 0.4, 0.4, 0x5d6670, s * 0.62, 0.2, 0); } },
  kanban(b) { for (const s of [-1, 1]) b.box(0.09, 1.6, 0.09, WOOD2, s * 0.72, 0.8, 0); b.box(1.5, 0.95, 0.06, 0x57804f, 0, 1.05, 0); b.box(1.36, 0.8, 0.02, 0xf3ead2, 0, 1.05, 0.035, 0.004); b.box(1.76, 0.07, 0.34, 0x8c4a34, 0, 1.63, 0, 0.02); b.box(0.5, 0.4, 0.012, 0x9cc7a0, -0.36, 1.1, 0.05, 0.003); b.box(0.12, 0.12, 0.014, 0xe2574a, -0.3, 1.15, 0.056, 0.003); for (let i = 0; i < 5; i++) b.box(0.52, 0.035, 0.012, 0x7d7468, 0.3, 1.32 - i * 0.12, 0.05, 0.003); },
  tree(b) { const g = new THREE.CylinderGeometry(0.22, 0.34, 2.5, 14, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), y = p.getY(i), k = 1 + 0.1 * Math.sin(a * 5 + y * 2) + (y < -1 ? 0.12 * Math.sin(a * 3) : 0); p.setX(i, p.getX(i) * k + 0.05 * Math.sin(y * 2)); p.setZ(i, p.getZ(i) * k); } g.computeVertexNormals(); b.add(g, 0x6d4a38, 0, 1.25, 0); for (let i = 0; i < 4; i++) b.cyl(0.04, 0.1, 0.9, 0x6d4a38, Math.cos(i * 1.7) * 0.32, 2.5, Math.sin(i * 1.7) * 0.32, 7, Math.sin(i * 1.7) * 0.8, -Math.cos(i * 1.7) * 0.8); },
};
function bookcase(b, w, h, d, n, sd) { b.box(w, h - 0.04, 0.04, WOOD2, 0, h / 2, -d / 2 + 0.03); for (const s of [-1, 1]) b.box(0.05, h, d, WOOD, s * (w / 2 - 0.025), h / 2, 0); b.box(w, 0.05, d + 0.02, WOOD, 0, h - 0.02, 0); const r = seeded(sd), C = [0xb5533c, 0x4d5d8c, 0xc79436, 0x5c7f5a, 0x8a4a72, 0xe3d3b0, 0x3f7a86, 0x7a4a34]; for (let k = 0; k < n; k++) { const y0 = 0.06 + k * (h - 0.08) / n; b.box(w - 0.08, 0.035, d - 0.04, WOOD, 0, y0, 0, 0.006); let x = -w / 2 + 0.07; while (x < w / 2 - 0.12) { const t = 0.035 + r() * 0.05, hh = (h / n - 0.1) * (0.68 + r() * 0.3); if (r() > 0.1) b.box(t - 0.004, hh, d * 0.55, C[Math.floor(r() * 8)], x + t / 2, y0 + 0.02 + hh / 2, 0.05, 0.004, 0, 0, r() > 0.9 ? 0.12 : 0); x += t; } } }
function curtainMesh(w, c1, c2) { const g = new THREE.PlaneGeometry(w, 1.82, 60, 8), p = g.attributes.position, cl = [], a = new THREE.Color(c1), b = new THREE.Color(c2), q = new THREE.Color(); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), s = Math.sin(x * 24); p.setZ(i, s * (0.035 + 0.022 * (0.9 - y))); q.copy(a).lerp(b, 0.5 + 0.5 * s); const st = y < -0.72 && y > -0.8 ? 0.72 : 1; cl.push(q.r * st, q.g * st, q.b * st); } g.translate(0, -0.91, 0); g.computeVertexNormals(); g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); const m = new THREE.Mesh(g, softMat); m.castShadow = true; m.receiveShadow = true; m.position.y = 1.95; return m; }
function bushMesh(sd) { const b = new Bld(), r = seeded(sd * 91 + 3), C = [0x4d6b3c, 0x5c7d43, 0x3f5c38, 0x6b8a48]; const lump = (x, y, z, q, c) => { const g = new THREE.IcosahedronGeometry(q, 3), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), e = p.getY(i), f = p.getZ(i), k = 1 + 0.16 * Math.sin(a * 23 + sd) * Math.sin(e * 21) * Math.cos(f * 22) + 0.06 * Math.sin(a * 60 + e * 50); p.setXYZ(i, a * k, e * k, f * k); } g.computeVertexNormals(); b.add(g, c, x, y, z); }; for (let i = 0; i < 9; i++) lump(-0.62 + (i % 5) * 0.31 + r() * 0.06, i < 5 ? 0.34 : 0.62 + r() * 0.05, (r() - 0.5) * 0.28, 0.3 + r() * 0.05, C[Math.floor(r() * 4)]); for (let i = 0; i < 12; i++) b.add(new THREE.SphereGeometry(0.035, 8, 6), i % 3 ? 0xe88aa0 : 0xfbeef0, -0.75 + r() * 1.5, 0.35 + r() * 0.5, 0.3 + r() * 0.1); return b.mesh(propMat); }
function clothMesh() { const g = new THREE.PlaneGeometry(1.86, 1.26, 46, 32), p = g.attributes.position, cl = [], A = new THREE.Color(0xf1e3c8), B2 = new THREE.Color(0xc9523f), q = new THREE.Color(); for (let i = 0; i < p.count; i++) { let x = p.getX(i), z = p.getY(i), y = 0.735; const ox = Math.max(0, Math.abs(x) - 0.8), oz = Math.max(0, Math.abs(z) - 0.5), o = Math.max(ox / 0.13, oz / 0.13), ck = (Math.floor((x + 5) * 6) + Math.floor((z + 5) * 6)) % 2; q.copy(A); if (ck) q.lerp(B2, 0.75); if (o > 0) { y -= Math.min(1, o) * 0.55; const f = 0.03 * Math.sin((x + z * 1.3) * 26) * Math.min(1, o); x = sgn(x) * Math.min(Math.abs(x), 0.82) + (ox ? f : 0); z = sgn(z) * Math.min(Math.abs(z), 0.52) + (oz ? f : 0); q.multiplyScalar(1 - 0.15 * o); } p.setXYZ(i, x, y, z); cl.push(q.r, q.g, q.b); } const ix = g.index; g.computeVertexNormals(); const n = g.attributes.normal; if (n.getY(17 * 47 + 23) < 0) { for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, a); } g.computeVertexNormals(); } g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); const m = new THREE.Mesh(g, softMat); m.castShadow = m.receiveShadow = true; return m; }

// ---- ゆかの絵 ----
const PX = 100;
function floorTex(w) { const id = PLACES[w.pi].id, r = seeded(w.seed + 9); return canvasTex(RW * PX, RD * PX, (g, W, H) => {
  const boards = (x0, x1, z0, z1, base, dv, bw, hor) => { g.save(); g.beginPath(); g.rect(x0 * PX, z0 * PX, (x1 - x0) * PX, (z1 - z0) * PX); g.clip(); const L = hor ? z1 - z0 : x1 - x0; for (let i = 0; i < L / bw; i++) { let u = hor ? x0 : z0, e = hor ? x1 : z1; while (u < e) { const l = 1.4 + r() * 1.8, k = (r() - 0.5) * dv; g.fillStyle = `rgb(${base.map(c => clamp(c + k, 0, 255) | 0)})`; const X = hor ? u : x0 + i * bw, Y = hor ? z0 + i * bw : u, A = hor ? l : bw, B = hor ? bw : l; g.fillRect(X * PX, Y * PX, A * PX, B * PX); g.strokeStyle = 'rgba(40,18,10,.10)'; g.lineWidth = 1; for (let q = 0; q < 5; q++) { const o = r() * bw; g.beginPath(); if (hor) { g.moveTo(X * PX, (Y + o) * PX); g.quadraticCurveTo((X + l / 2) * PX, (Y + o + (r() - 0.5) * 0.05) * PX, (X + l) * PX, (Y + o) * PX); } else { g.moveTo((X + o) * PX, Y * PX); g.quadraticCurveTo((X + o + (r() - 0.5) * 0.05) * PX, (Y + l / 2) * PX, (X + o) * PX, (Y + l) * PX); } g.stroke(); } g.strokeStyle = 'rgba(40,18,10,.42)'; g.lineWidth = 1.6; g.strokeRect(X * PX, Y * PX, A * PX, B * PX); u += l; } } g.restore(); };
  if (id === 'ie') { boards(0, RW, 0, RD, [140, 88, 52], 26, 0.32, true); const z1 = w.rooms[0][3]; for (const R of w.rooms.slice(0, 2)) { const cw = (R[1] - R[0]) / 2, ch = z1 / 4; for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const X = (R[0] + i * cw) * PX, Y = j * ch * PX, A = cw * PX, B = ch * PX; g.fillStyle = `rgb(${190 + (i + j) % 2 * 9},${178 + (i + j) % 2 * 8},116)`; g.fillRect(X, Y, A, B); g.strokeStyle = 'rgba(110,100,40,.16)'; g.lineWidth = 1; for (let q = 0; q < B; q += 4) { g.beginPath(); g.moveTo(X, Y + q); g.lineTo(X + A, Y + q); g.stroke(); } g.fillStyle = '#3e4a3a'; g.fillRect(X, Y, A, 7); g.fillRect(X, Y + B - 7, A, 7); g.strokeStyle = 'rgba(60,50,20,.5)'; g.strokeRect(X, Y, A, B); } } }
  else if (id === 'gakkou') { const xx = w.rooms[0][1]; boards(0, xx, 0, RD, [186, 132, 82], 22, 0.24, false); g.fillStyle = '#7f9a8c'; g.fillRect(xx * PX, 0, W, H); g.strokeStyle = 'rgba(40,60,50,.22)'; for (let z = 0; z < RD; z++) for (let x = Math.floor(xx); x < RW; x++) g.strokeRect(x * PX, z * PX, PX, PX); g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect((RW + xx) / 2 * PX, 0, 7, H); }
  else if (id === 'tosho') { boards(0, RW, 0, RD, [150, 100, 62], 22, 0.28, true); g.fillStyle = '#42605a'; g.fillRect(50, 60, W - 100, H - 330); g.strokeStyle = '#d9b36a'; g.lineWidth = 7; g.strokeRect(72, 82, W - 144, H - 374); g.fillStyle = 'rgba(217,179,106,.24)'; for (let z = 0; z < 14; z++) for (let x = 0; x < 13; x++) { const X = 120 + x * 63 + (z % 2) * 30, Y = 130 + z * 63; if (X < W - 110) { g.beginPath(); g.moveTo(X, Y - 11); g.lineTo(X + 9, Y); g.lineTo(X, Y + 11); g.lineTo(X - 9, Y); g.fill(); } } }
  else { g.fillStyle = '#b98f66'; g.fillRect(0, 0, W, H); const blob = (x, y, q, c) => { const a = g.createRadialGradient(x, y, 0, x, y, q); a.addColorStop(0, c); a.addColorStop(1, c.replace(/[\d.]+\)$/, '0)')); g.fillStyle = a; g.fillRect(x - q, y - q, q * 2, q * 2); }; for (let i = 0; i < 60; i++) blob(r() * W, r() * H, 60 + r() * 150, i % 2 ? 'rgba(214,170,124,.35)' : 'rgba(120,84,58,.22)'); for (let i = 0; i < 26; i++) { const e = r() < 0.5, x = e ? (r() < 0.5 ? r() * 130 : W - r() * 130) : r() * W, y = e ? r() * H : r() * 150; blob(x, y, 90 + r() * 90, 'rgba(104,128,66,.75)'); } g.lineWidth = 2; for (let i = 0; i < 1500; i++) { const e = r(), x = e < 0.4 ? r() * 150 : e < 0.8 ? W - r() * 150 : r() * W, y = e < 0.8 ? r() * H : r() * 170; g.strokeStyle = i % 2 ? 'rgba(132,152,74,.8)' : 'rgba(78,104,56,.8)'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 7, y - 7 - r() * 7); g.stroke(); } g.strokeStyle = 'rgba(255,248,230,.62)'; g.lineWidth = 6; const X = 480, Y = 560; for (let i = 0; i < 5; i++) { if (i % 2) { g.beginPath(); g.arc(X - 34, Y + i * 62, 29, 0, TAU); g.stroke(); g.beginPath(); g.arc(X + 34, Y + i * 62, 29, 0, TAU); g.stroke(); } else { g.beginPath(); g.arc(X, Y + i * 62, 29, 0, TAU); g.stroke(); } } for (let i = 0; i < 110; i++) { g.save(); g.translate(r() * W, r() * H); g.rotate(r() * 6); g.fillStyle = ['#d9793a', '#c9523f', '#e3b04a', '#8c5a34'][i % 4]; g.globalAlpha = 0.85; g.beginPath(); g.ellipse(0, 0, 8, 4.5, 0, 0, TAU); g.fill(); g.restore(); } }
  g.shadowColor = 'rgba(30,12,30,.75)'; g.fillStyle = 'rgba(30,12,30,.34)'; for (const p of w.props) { const t = T[p.k], a = aabb(p, [-t.w / 2, t.w / 2, 0, 1, -t.d / 2, t.d / 2]); g.shadowBlur = 26; g.fillRect(a.x0 * PX, a.z0 * PX, (a.x1 - a.x0) * PX, (a.z1 - a.z0) * PX); } if (id !== 'kouen') for (const b of w.walls) { g.shadowBlur = 40; g.fillRect(b.x0 * PX, b.z0 * PX, (b.x1 - b.x0) * PX, (b.z1 - b.z0) * PX); } g.shadowBlur = 0;
}); }
// ---- 場所を組み立てる ----
let stage = null, soft = {}, canopy = [];
const outMat = { ie: 0x6d6a48, kouen: 0x6f7a48, gakkou: 0x8f7258, tosho: 0x5f6a50 };
function buildStage(w) {
  if (stage) { scene.remove(stage); stage.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material && o.material.map) { o.material.map.dispose(); o.material.dispose(); } }); } soft = {}; canopy = []; stage = new THREE.Group(); scene.add(stage); const id = PLACES[w.pi].id, b = new Bld();
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(RW, RD), new THREE.MeshLambertMaterial({ map: floorTex(w) })); fl.rotation.x = -Math.PI / 2; fl.position.set(RW / 2, 0, RD / 2); fl.receiveShadow = true; stage.add(fl);
  const gt = canvasTex(512, 512, (g, W, H) => { const c = new THREE.Color(outMat[id]), r = seeded(3); g.fillStyle = '#' + c.getHexString(); g.fillRect(0, 0, W, H); for (let i = 0; i < 2600; i++) { g.strokeStyle = i % 2 ? 'rgba(160,160,90,.35)' : 'rgba(50,50,30,.3)'; const x = r() * W, y = r() * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 6, y - 8); g.stroke(); } }); gt.wrapS = gt.wrapT = THREE.RepeatWrapping; gt.repeat.set(9, 9);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshLambertMaterial({ map: gt })); gr.rotation.x = -Math.PI / 2; gr.position.set(5, id === 'kouen' ? -0.02 : -0.35, 4); gr.receiveShadow = true; stage.add(gr);
  scene.background = new THREE.Color(0x8a5f6a); scene.fog = new THREE.Fog(0xb0746a, 24, 52);
  const indoor = id !== 'kouen';
  if (indoor) { const WC = id === 'ie' ? 0xd9c7a0 : id === 'gakkou' ? 0xe6dcc4 : 0xd6cdb4, tr = id === 'ie' ? 0x5a3824 : id === 'gakkou' ? 0x9a7048 : 0x6b4a30; b.box(RW + 0.5, 0.34, RD + 0.5, tr, RW / 2, -0.175, RD / 2, 0.03);
    // 北のかべ
    b.box(RW + 0.4, 2.1, 0.14, WC, RW / 2, 1.05, -0.09, 0.01); b.box(RW + 0.4, 0.1, 0.2, tr, RW / 2, 2.13, -0.08); b.box(RW, 0.12, 0.05, tr, RW / 2, 0.06, 0.02, 0.01);
    const pane = (x0, x1, y0, y1, c) => { b.box(x1 - x0, y1 - y0, 0.03, c, (x0 + x1) / 2, (y0 + y1) / 2, 0.0, 0.004); const n = Math.max(1, Math.round((x1 - x0) / 0.45)), k = Math.max(1, Math.round((y1 - y0) / 0.42)); for (let i = 0; i <= n; i++) b.box(0.03, y1 - y0, 0.05, tr, lerp(x0, x1, i / n), (y0 + y1) / 2, 0.015, 0.005); for (let i = 0; i <= k; i++) b.box(x1 - x0, 0.03, 0.05, tr, (x0 + x1) / 2, lerp(y0, y1, i / k), 0.015, 0.005); };
    if (id === 'ie') { pane(0.5, 3.9, 0.35, 1.95, 0xffd9a0); pane(6.1, 9.4, 0.35, 1.95, 0xffd9a0); } if (id === 'gakkou') { b.box(4.8, 1.1, 0.06, 0x2f5a48, 3.4, 1.4, 0.0, 0.01); b.box(5.0, 0.07, 0.12, tr, 3.4, 0.83, 0.05); b.box(1.5, 0.05, 0.02, 0xe9f2ea, 2.6, 1.55, 0.035, 0.01, 0, 0, 0.04); b.box(1.0, 0.05, 0.02, 0xf4d58a, 2.5, 1.3, 0.035, 0.01, 0, 0, -0.03); b.add(new THREE.TorusGeometry(0.2, 0.025, 6, 24), 0xf3b7c0, 4.9, 1.45, 0.035); pane(7.8, 9.6, 0.8, 1.9, 0xffcf96); } if (id === 'tosho') { pane(1.0, 4.2, 0.8, 1.95, 0xffcf96); pane(5.8, 9.0, 0.8, 1.95, 0xffcf96); }
    // 西のかべ：まど（夕日が入る）
    b.box(0.14, 0.5, RD + 0.3, WC, -0.09, 0.25, RD / 2, 0.01); b.box(0.2, 0.06, RD + 0.3, tr, -0.09, 0.52, RD / 2); for (let i = 0; i <= 8; i++) b.box(0.1, 1.55, i % 2 ? 0.05 : 0.14, tr, -0.09, 1.3, i * RD / 8, 0.01); b.box(0.12, 0.05, RD, tr, -0.09, 1.2, RD / 2, 0.01); b.box(0.2, 0.12, RD + 0.4, tr, -0.09, 2.1, RD / 2);
    // 東
    b.box(0.14, 2.1, RD + 0.3, WC, RW + 0.09, 1.05, RD / 2, 0.01); b.box(0.2, 0.1, RD + 0.4, tr, RW + 0.09, 2.13, RD / 2); b.box(0.05, 0.12, RD, tr, RW - 0.02, 0.06, RD / 2, 0.01); for (const z of [2.2, 5.4, 9]) { b.box(0.03, 0.6, 0.8, tr, RW + 0.01, 1.4, z, 0.01); b.box(0.035, 0.5, 0.7, [0xe8c06a, 0x9fc0b0, 0xe3a07a][Math.floor(z) % 3], RW, 1.4, z, 0.004); }
    // 中のかべ：上を切った絵（計算では 天井まである）
    for (const q of w.walls) if (q.wall === 'in') { const W = q.x1 - q.x0, D = q.z1 - q.z0; if (W < 0.02 || D < 0.02) continue; b.box(W, 0.86, D, id === 'ie' ? 0xefe2c4 : WC, (q.x0 + q.x1) / 2, 0.43, (q.z0 + q.z1) / 2, 0.004); b.box(W + 0.03, 0.05, D + 0.03, 0x4a2c22, (q.x0 + q.x1) / 2, 0.88, (q.z0 + q.z1) / 2, 0.01); const lg = Math.max(W, D), n = Math.max(1, Math.round(lg / 0.9)); for (let i = 0; i <= n; i++) { const u = i / n; if (W > D) b.box(0.05, 0.86, D + 0.03, tr, lerp(q.x0, q.x1, u), 0.43, (q.z0 + q.z1) / 2, 0.005); else b.box(W + 0.03, 0.86, 0.05, tr, (q.x0 + q.x1) / 2, 0.43, lerp(q.z0, q.z1, u), 0.005); } }
  } else { for (let i = 0; i < 27; i++) { b.cyl(0.05, 0.06, 0.8, 0x7a5236, i * RW / 26, 0.4, -0.12, 8); } for (const y of [0.3, 0.62]) b.box(RW, 0.05, 0.04, 0x9a6a44, RW / 2, y, -0.12); const r = seeded(5); for (const s of [0, 1]) for (let i = 0; i < 15; i++) b.add(new THREE.IcosahedronGeometry(0.42 + r() * 0.12, 1), [0x55703f, 0x476038, 0x64804a][i % 3], s ? RW + 0.3 : -0.3, 0.24, 0.4 + i * 0.88, r(), r() * 3, 0, 0.8, 0.85, 1.15); }
  const gy = indoor ? -0.35 : 0; { const r = seeded(11); for (let i = 0; i < 16; i++) { const sd = i % 2 ? 1 : -1, x = i < 10 ? RW / 2 + sd * (7.6 + r() * 7) : r() * 14 - 2, z = i < 10 ? r() * 13 - 1 : -2.6 - r() * 3, k = 0.9 + r() * 0.5; b.cyl(0.13, 0.2, 1.8 * k, 0x5a3e34, x, gy + 0.8 * k, z, 8); for (let q = 0; q < 5; q++) b.add(new THREE.IcosahedronGeometry(0.75 * k, 1), [0x5f6d3f, 0xb8653a, 0xd08a40, 0x76803f][(i + (q > 2 ? 1 : 0)) % 4], x + Math.cos(q * 1.4) * 0.5 * k, gy + (1.9 + (q % 3) * 0.32) * k, z + Math.sin(q * 1.4) * 0.5 * k, r() * 3, r() * 3, 0, 1, 0.8, 1); } }
  for (const p of w.props) { const t = T[p.k], M = new THREE.Matrix4().makeRotationY(p.r * Math.PI / 2).setPosition(p.x, 0, p.z); if (ART[p.k]) { b.base = M; ART[p.k](b, t); b.base = null; } if (p.k === 'curtain') { const C = id === 'ie' ? [0xd9a25a, 0x9c5a34] : id === 'gakkou' ? [0xf0e2c0, 0xb79f74] : [0x9a5a64, 0x5a2f42], g = new THREE.Group(); g.applyMatrix4(M); const m = curtainMesh(1.7, C[0], C[1]); g.add(m); stage.add(g); soft[p.id] = { m, k: 'curtain' }; b.base = M; b.cyl(0.025, 0.025, 1.95, 0xb58a3a, 0, 1.97, 0, 8, 0, Math.PI / 2); for (const s of [-1, 1]) b.add(new THREE.SphereGeometry(0.045, 10, 8), 0xb58a3a, s * 0.98, 1.97, 0); b.base = null; } else if (p.k === 'bush') { const g = new THREE.Group(); g.applyMatrix4(M); const m = bushMesh(p.id + 2); g.add(m); stage.add(g); soft[p.id] = { m, k: 'bush' }; } else if (p.k === 'cloth') { const g = new THREE.Group(); g.applyMatrix4(M); const m = clothMesh(); g.add(m); stage.add(g); soft[p.id] = { m, k: 'cloth' }; b.base = M; for (const x of [-1, 1]) for (const z of [-1, 1]) b.cyl(0.04, 0.03, 0.7, WOOD2, x * 0.7, 0.35, z * 0.4, 8); b.cyl(0.11, 0.07, 0.07, 0xf6efe0, 0.3, 0.775, 0.05); b.add(new THREE.SphereGeometry(0.06, 10, 8), 0xe8703a, 0.28, 0.82, 0.05); b.add(new THREE.SphereGeometry(0.06, 10, 8), 0xe8703a, 0.35, 0.82, 0.03); b.base = null; } else if (p.k === 'tree') { const c = new Bld(), r = seeded(p.id + 4); for (let i = 0; i < 9; i++) c.add(new THREE.IcosahedronGeometry(0.5 + r() * 0.16, 2), [0xd0813a, 0xb9573a, 0xe0a544, 0x8d8a45][(i + p.id) % 4], Math.cos(i * 2.4) * (0.25 + i * 0.07), 2.75 + r() * 0.6, Math.sin(i * 2.4) * (0.25 + i * 0.07), r() * 3, r() * 3, 0, 1, 0.75, 1); const m = c.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.9 })); m.position.set(p.x, 0, p.z); m.renderOrder = 8; stage.add(m); canopy.push(m); } }
  stage.add(b.mesh(propMat)); R3.shadowMap.needsUpdate = true;
}
// ---- 視線の明かり（計算した「見える所」を、ゆかに うつす） ----
const VX = 80, VZ = 104, VS = 0.125, vA = new Float32Array(VX * VZ), vT = new Float32Array(VX * VZ), vD = new Uint8Array(VX * VZ * 4), vTex = new THREE.DataTexture(vD, VX, VZ, THREE.RGBAFormat); vTex.magFilter = vTex.minFilter = THREE.LinearFilter; vTex.colorSpace = THREE.SRGBColorSpace;
const vMesh = new THREE.Mesh(new THREE.PlaneGeometry(RW, RD), new THREE.MeshBasicMaterial({ map: vTex, transparent: true, depthWrite: false })); vMesh.rotation.x = Math.PI / 2; vMesh.position.set(RW / 2, 0.022, RD / 2); vMesh.material.side = THREE.DoubleSide; vMesh.renderOrder = 1; scene.add(vMesh);
let vSkip = 0;
function sight(dt) {
  const O = G.O, L = G.role ? G.L.seek : G.L, on = G.phase === 'play' || (G.phase === 'end' && G.over === 'found'), w = G.w; vT.fill(0);
  if (on) { const R = L.range, x0 = Math.max(0, Math.floor((O.x - R) / VS)), x1 = Math.min(VX - 1, Math.floor((O.x + R) / VS)), z0 = Math.max(0, Math.floor((O.z - R) / VS)), z1 = Math.min(VZ - 1, Math.floor((O.z + R) / VS)), fx = Math.sin(O.face), fz = Math.cos(O.face), ch = Math.cos(L.half); for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) { const x = (i + 0.5) * VS, z = (j + 0.5) * VS, dx = x - O.x, dz = z - O.z, d = hyp(dx, dz); if (d > R) continue; const c = d < 0.05 ? 1 : (dx * fx + dz * fz) / d; if (c < ch && d > 0.9) continue; if (!segClear(w, O.x, K.EYE, O.z, x, 0.5, z)) continue; vT[j * VX + i] = Math.min(1, (R - d) * 1.6) * (d < 0.9 && c < ch ? 0.5 : 1) * (1 - 0.35 * d / R); } }
  const f = 1 - Math.exp(-dt * 16), hot = G.role ? 0 : clamp(G.exp * 1.4, 0, 1), dark = G.role && G.phase !== 'end'; for (let c = 0; c < vA.length; c++) { const v = vA[c] += (vT[c] - vA[c]) * f, q = c * 4; if (dark) { vD[q] = 24; vD[q + 1] = 14; vD[q + 2] = 58; vD[q + 3] = 112 * (1 - v); } else { vD[q] = 255; vD[q + 1] = 226 - 130 * hot; vD[q + 2] = 120 - 80 * hot; vD[q + 3] = 190 * v; } } vTex.needsUpdate = true; if (G.role && G.phase === 'end') vMesh.visible = false; else vMesh.visible = true;
}
const BN = ['hip', 'sp', 'ch', 'hd', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'thR', 'shR', 'ftR'], BI = {}; BN.forEach((n, i) => BI[n] = i);
const JP = { hip: [0, 0.70, 0], sp: [0, 0.80, 0], ch: [0, 0.93, 0], hd: [0, 1.10, 0], uaL: [0.155, 1.045, 0], faL: [0.175, 0.835, 0], haL: [0.185, 0.645, 0], thL: [0.078, 0.68, 0], shL: [0.082, 0.375, 0.005], ftL: [0.084, 0.075, 0] };
for (const k of ['ua', 'fa', 'ha', 'th', 'sh', 'ft']) JP[k + 'R'] = [-JP[k + 'L'][0], JP[k + 'L'][1], JP[k + 'L'][2]];
const PAR = { sp: 'hip', ch: 'sp', hd: 'ch', uaL: 'ch', faL: 'uaL', haL: 'faL', uaR: 'ch', faR: 'uaR', haR: 'faR', thL: 'hip', shL: 'thL', ftL: 'shL', thR: 'hip', shR: 'thR', ftR: 'shR' };
const col = h => new THREE.Color(h);
function bodyGeo(o) {
  const pos = [], cl = [], si = [], sw = [], idx = [];
  // rings: [中心x,y,z, 半径a, 半径b, 色, [骨,重み,骨,重み]]、ax='y'（たて）か'z'（くつ）
  const tube = (rings, seg = 12, ax = 'y', sq = 0) => { const b0 = pos.length / 3; rings.forEach(r => { for (let i = 0; i < seg; i++) { const a = i / seg * TAU; let c = Math.cos(a), s = Math.sin(a); if (sq) { c = sgn(c) * Math.pow(Math.abs(c), 1 - sq); s = sgn(s) * Math.pow(Math.abs(s), 1 - sq); }
      if (ax === 'y') pos.push(r[0] + c * r[3], r[1], r[2] + s * r[4]); else pos.push(r[0] + c * r[3], r[1] + s * r[4], r[2]); cl.push(r[5].r, r[5].g, r[5].b); const w = r[6]; si.push(BI[w[0]], w[2] ? BI[w[2]] : 0, 0, 0); sw.push(w[1], w[3] || 0, 0, 0); } });
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < seg; i++) { const a = b0 + j * seg + i, b = b0 + j * seg + (i + 1) % seg, c = a + seg, d = b + seg; idx.push(a, b, c, b, d, c); } };
  const skin = col(o.skin), shirt = col(o.shirt), white = col(0xfdfbf4), nav = col(o.pants), sole = col(0xfafafa), shoe = col(o.shoe), hairC = col(o.hair), band = col(o.band || o.shirt), e = 0.001;
  const W1 = b => [b, 1], W2 = (a, x, b) => [a, x, b, 1 - x];
  // 胴（上から下へ）
  tube([[0, 1.105, -0.005, 0.045, 0.042, skin, W1('ch')], [0, 1.092, -0.005, 0.052, 0.05, skin, W1('ch')], [0, 1.09, -0.005, 0.062, 0.058, white, W1('ch')], [0, 1.078, -0.005, 0.082, 0.066, white, W1('ch')], [0, 1.076, -0.005, 0.088, 0.068, shirt, W1('ch')], [0, 1.055, -0.004, 0.142, 0.083, shirt, W1('ch')], [0, 1.02, 0, 0.163, 0.096, shirt, W1('ch')], [0, 0.965, 0.004, 0.158, 0.102, shirt, W1('ch')], [0, 0.96, 0.004, 0.158, 0.1025, white, W1('ch')], [0, 0.925, 0.004, 0.154, 0.103, white, W2('ch', 0.75, 'sp')], [0, 0.92, 0.004, 0.153, 0.103, shirt, W2('ch', 0.7, 'sp')], [0, 0.86, 0.004, 0.148, 0.102, shirt, W2('ch', 0.25, 'sp')], [0, 0.80, 0.002, 0.148, 0.104, shirt, W2('sp', 0.75, 'hip')], [0, 0.74, 0, 0.158, 0.113, shirt, W2('sp', 0.3, 'hip')], [0, 0.695, 0, 0.166, 0.12, shirt, W1('hip')], [0, 0.69, 0, 0.15, 0.106, shirt, W1('hip')], [0, 0.688, 0, 0.144, 0.103, nav, W1('hip')], [0, 0.65, 0, 0.142, 0.103, nav, W1('hip')], [0, 0.61, 0, 0.09, 0.08, nav, W1('hip')], [0, 0.6, 0, e, e, nav, W1('hip')]], 18);
  for (const s of [1, -1]) { const S = s > 0 ? 'L' : 'R', ua = 'ua' + S, fa = 'fa' + S, ha = 'ha' + S, th = 'th' + S, sh = 'sh' + S, ft = 'ft' + S;
    // うで
    tube([[s * 0.125, 1.075, 0, e, e, shirt, W2('ch', 0.6, ua)], [s * 0.145, 1.066, 0, 0.04, 0.045, shirt, W2('ch', 0.45, ua)], [s * 0.16, 1.035, 0, 0.057, 0.06, shirt, W2('ch', 0.2, ua)], [s * 0.168, 0.985, 0, 0.061, 0.061, shirt, W1(ua)], [s * 0.173, 0.925, 0, 0.063, 0.063, shirt, W1(ua)], [s * 0.173, 0.922, 0, 0.063, 0.063, white, W1(ua)], [s * 0.174, 0.905, 0, 0.063, 0.063, white, W1(ua)], [s * 0.174, 0.904, 0, 0.044, 0.044, skin, W1(ua)], [s * 0.175, 0.87, 0, 0.04, 0.04, skin, W2(ua, 0.85, fa)], [s * 0.176, 0.835, 0, 0.038, 0.039, skin, W2(ua, 0.5, fa)], [s * 0.177, 0.8, 0, 0.04, 0.04, skin, W2(ua, 0.12, fa)], [s * 0.18, 0.75, 0, 0.038, 0.037, skin, W1(fa)], [s * 0.184, 0.68, 0, 0.029, 0.028, skin, W1(fa)], [s * 0.185, 0.65, 0, 0.028, 0.026, skin, W2(fa, 0.5, ha)], [s * 0.186, 0.62, 0.002, 0.027, 0.04, skin, W1(ha)], [s * 0.186, 0.585, 0.004, 0.026, 0.045, skin, W1(ha)], [s * 0.183, 0.55, 0.004, 0.023, 0.041, skin, W1(ha)], [s * 0.179, 0.525, 0.004, 0.015, 0.028, skin, W1(ha)], [s * 0.177, 0.518, 0.004, e, e, skin, W1(ha)]], 10);
    tube([[s * 0.18, 0.625, 0.03, e, e, skin, W1(ha)], [s * 0.178, 0.612, 0.045, 0.014, 0.013, skin, W1(ha)], [s * 0.172, 0.585, 0.058, 0.013, 0.012, skin, W1(ha)], [s * 0.168, 0.57, 0.062, e, e, skin, W1(ha)]], 7);
    // 足
    tube([[s * 0.075, 0.7, 0, 0.07, 0.085, nav, W2('hip', 0.75, th)], [s * 0.08, 0.64, 0, 0.082, 0.092, nav, W2('hip', 0.35, th)], [s * 0.083, 0.56, 0.002, 0.086, 0.09, nav, W1(th)], [s * 0.084, 0.495, 0.004, 0.088, 0.09, nav, W1(th)], [s * 0.084, 0.492, 0.004, 0.088, 0.09, white, W1(th)], [s * 0.084, 0.478, 0.004, 0.088, 0.09, white, W1(th)], [s * 0.084, 0.476, 0.004, 0.058, 0.06, skin, W1(th)], [s * 0.083, 0.42, 0.006, 0.05, 0.053, skin, W2(th, 0.85, sh)], [s * 0.082, 0.375, 0.008, 0.047, 0.051, skin, W2(th, 0.5, sh)], [s * 0.082, 0.33, 0, 0.047, 0.051, skin, W2(th, 0.12, sh)], [s * 0.083, 0.27, -0.008, 0.049, 0.053, skin, W1(sh)], [s * 0.083, 0.2, -0.006, 0.042, 0.045, skin, W1(sh)], [s * 0.083, 0.198, -0.006, 0.046, 0.049, white, W1(sh)], [s * 0.084, 0.12, -0.002, 0.036, 0.04, white, W1(sh)], [s * 0.084, 0.075, 0, 0.038, 0.042, white, W2(sh, 0.4, ft)], [s * 0.084, 0.05, 0, e, e, white, W1(ft)]], 11);
    tube([[s * 0.085, 0.045, -0.075, e, e, shoe, W1(ft)], [s * 0.085, 0.05, -0.07, 0.034, 0.034, shoe, W1(ft)], [s * 0.085, 0.056, -0.03, 0.045, 0.05, shoe, W1(ft)], [s * 0.086, 0.055, 0.03, 0.047, 0.05, shoe, W1(ft)], [s * 0.088, 0.042, 0.085, 0.05, 0.036, shoe, W1(ft)], [s * 0.088, 0.036, 0.125, 0.042, 0.028, white, W1(ft)], [s * 0.087, 0.032, 0.152, 0.022, 0.018, white, W1(ft)], [s * 0.087, 0.03, 0.158, e, e, white, W1(ft)]], 12, 'z');
    tube([[s * 0.086, 0.012, -0.08, e, e, sole, W1(ft)], [s * 0.086, 0.012, -0.078, 0.04, 0.012, sole, W1(ft)], [s * 0.087, 0.012, 0.04, 0.052, 0.012, sole, W1(ft)], [s * 0.088, 0.012, 0.13, 0.044, 0.012, sole, W1(ft)], [s * 0.087, 0.012, 0.16, e, e, sole, W1(ft)]], 10, 'z');
    // 耳
    tube([[s * 0.128, 1.265, 0, e, e, skin, W1('hd')], [s * 0.138, 1.252, 0, 0.017, 0.022, skin, W1('hd')], [s * 0.138, 1.222, 0, 0.016, 0.022, skin, W1('hd')], [s * 0.13, 1.2, 0.004, e, e, skin, W1('hd')]], 8); }
  // 頭：あごを細く
  const hy = HC[1], hr = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI, y = Math.cos(a), r = Math.max(0.008, Math.sin(a)), j = y < 0 ? 1 - 0.2 * Math.pow(-y, 1.3) : 1; hr.push([0, hy + y * 0.15, y < 0 ? 0.012 * -y : 0, 0.134 * r * j, 0.14 * r * j, skin, W1('hd')]); } tube(hr, 20);
  // かみ：顔の所だけ、内がわへしまう
  { const seg = 30, rows = 18, rings = [], b0 = pos.length / 3, st = o.style; for (let i = 0; i <= rows; i++) { const th = i / rows * Math.PI * 0.86, y = Math.cos(th), sr = Math.sin(th); for (let k = 0; k < seg; k++) { const a = k / seg * TAU, fx = Math.sin(a), fz = Math.cos(a); // fz=前
        const zig = 0.07 * Math.abs(((k * (st === 'spike' ? 5 : 3) / seg) % 1) - 0.5) * 2, hl = fz > 0.12 ? (st === 'side' ? 0.40 + fx * 0.22 : 0.42) + zig : Math.abs(fz) <= 0.12 ? 0.05 : -0.55; const side2 = Math.abs(fx) > 0.62 && fz > -0.1 && fz < 0.75; const low = st === 'bob' || st === 'long' ? (side2 ? -0.62 : fz < 0 ? -0.85 : hl) : side2 && fz < 0.35 ? -0.02 : hl;
        const inn = y < low; let R = inn ? 0.84 : 1.12; if (!inn && st === 'spike') R += 0.10 * Math.max(0, Math.sin(k * 1.9 + i * 2.3)) * (y > 0.2 ? 1 : 0.3); if (!inn && (st === 'bob' || st === 'long') && y < 0) R += 0.05; if (!inn) R += 0.012 * Math.sin(a * 9);
        const wy = (st === 'long' && fz < 0.2 && y < -0.2 && !inn) ? 0.05 * (-y) : 0;
        pos.push(fx * sr * 0.136 * R, hy + y * 0.152 * R - wy + (inn ? 0 : 0.004), fz * sr * 0.142 * R - 0.004); const sh = 1 + 0.12 * Math.sin(a * 9); cl.push(hairC.r * sh, hairC.g * sh, hairC.b * sh); si.push(BI.hd, 0, 0, 0); sw.push(1, 0, 0, 0); } }
    for (let j = 0; j < rows; j++) for (let i = 0; i < seg; i++) { const a = b0 + j * seg + i, b = b0 + j * seg + (i + 1) % seg, c = a + seg, d = b + seg; idx.push(a, c, b, b, c, d); } }
  if (o.style === 'tail' || o.style === 'twin') for (const s of o.style === 'twin' ? [1, -1] : [0]) { const x = s * 0.15, z = s ? -0.05 : -0.15, y = 1.31; tube([[x, y + 0.03, z, e, e, hairC, W1('hd')], [x, y + 0.02, z, 0.022, 0.022, band, W1('hd')], [x + s * 0.01, y, z - 0.012, 0.026, 0.026, band, W1('hd')], [x + s * 0.02, y - 0.004, z - 0.02, 0.04, 0.036, hairC, W1('hd')], [x + s * 0.035, y - 0.07, z - 0.045, 0.046, 0.042, hairC, W1('hd')], [x + s * 0.035, y - 0.15, z - 0.045, 0.034, 0.032, hairC, W1('hd')], [x + s * 0.025, y - 0.22, z - 0.03, 0.012, 0.012, hairC, W1('hd')], [x + s * 0.02, y - 0.235, z - 0.028, e, e, hairC, W1('hd')]], 10); }
  // はちまき
  if (o.band) tube([[0, 1.318, -0.006, 0.146, 0.153, band, W1('hd')], [0, 1.317, -0.006, 0.157, 0.164, band, W1('hd')], [0, 1.29, -0.008, 0.161, 0.168, band, W1('hd')], [0, 1.289, -0.008, 0.148, 0.155, band, W1('hd')]], 24);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const HC = [0, 1.235, 0];
// 顔の絵（4つの表情）
const faceTex = canvasTex(1024, 256, (g) => {
  const eye = (x, y, m) => { g.lineCap = 'round'; if (m === 'joy') { g.strokeStyle = '#2b1a14'; g.lineWidth = 9; g.beginPath(); g.arc(x, y + 8, 20, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); return; } if (m === 'gt') { const s = x % 256 < 128 ? 1 : -1; g.strokeStyle = '#2b1a14'; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 15 * s, y - 14); g.lineTo(x + 13 * s, y); g.lineTo(x - 15 * s, y + 14); g.stroke(); return; }
    const h = m === 'eff' ? 22 : 29; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y, 21, h, 0, 0, TAU); g.fill(); g.fillStyle = '#3a2116'; g.beginPath(); g.ellipse(x, y + 3, 15, h - 5, 0, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x - 5, y - 8, 6, 8, 0, 0, TAU); g.fill(); g.strokeStyle = '#2b1a14'; g.lineWidth = 7; g.beginPath(); g.arc(x, y - 1, 24, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); };
  ['nor', 'eff', 'joy', 'gt'].forEach((m, i) => { const X = i * 256; eye(X + 80, 118, m); eye(X + 176, 118, m); g.strokeStyle = '#4a2a1a'; g.lineWidth = 8; const by = m === 'eff' ? 80 : 72, k = m === 'eff' ? 10 : m === 'gt' ? -8 : -2; g.beginPath(); g.moveTo(X + 58, by - k); g.lineTo(X + 98, by + k); g.moveTo(X + 198, by - k); g.lineTo(X + 158, by + k); g.stroke();
    g.fillStyle = 'rgba(255,110,90,.34)'; g.beginPath(); g.ellipse(X + 50, 158, 20, 12, 0, 0, TAU); g.ellipse(X + 206, 158, 20, 12, 0, 0, TAU); g.fill();
    g.fillStyle = 'rgba(170,90,60,.55)'; g.beginPath(); g.ellipse(X + 128, 150, 6, 4, 0, 0, TAU); g.fill();
    if (m === 'nor') { g.strokeStyle = '#8c3a2a'; g.lineWidth = 7; g.beginPath(); g.arc(X + 128, 170, 18, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } else if (m === 'eff') { g.fillStyle = '#8c2f25'; g.beginPath(); g.ellipse(X + 128, 186, 13, 10, 0, 0, TAU); g.fill(); } else { g.fillStyle = '#8c2f25'; g.beginPath(); g.moveTo(X + 98, 172); g.quadraticCurveTo(X + 128, 180, X + 158, 172); g.quadraticCurveTo(X + 152, 214, X + 128, 214); g.quadraticCurveTo(X + 104, 214, X + 98, 172); g.fill(); g.fillStyle = '#ff9a8a'; g.beginPath(); g.ellipse(X + 128, 205, 16, 8, 0, 0, TAU); g.fill(); } });
});
faceTex.generateMipmaps = true;
const gradT = new THREE.DataTexture(new Uint8Array([150, 205, 255]), 3, 1, THREE.RedFormat); gradT.minFilter = gradT.magFilter = THREE.NearestFilter; gradT.needsUpdate = true;
const bodyMat = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradT });
const lineMat = new THREE.MeshBasicMaterial({ color: 0x3a2014, side: THREE.BackSide }); lineMat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position + normal * 0.0085;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal;'); };
function faceGeo(k) { const g = new THREE.BufferGeometry(), pos = [], uv = [], idx = [], n = 10; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / n, a = (u - 0.5) * 1.75, y = 0.52 - v * 1.38, r = Math.sqrt(Math.max(0.02, 1 - y * y)), q = y < 0 ? 1 - 0.2 * Math.pow(-y, 1.3) : 1; pos.push(Math.sin(a) * r * q * 0.1375, y * 0.153, Math.cos(a) * r * q * 0.1435 + (y < 0 ? 0.012 * -y : 0)); uv.push((k + u) / 4, 1 - v); } for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i; idx.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return g; }
const FG = [0, 1, 2, 3].map(faceGeo), faceMat = new THREE.MeshBasicMaterial({ map: faceTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
const SKINS = [0xffd9b8, 0xf6c69c, 0xffe0c4, 0xe3a878];
const CHAR = {
  me: { skin: SKINS[0], shirt: 0xf08a3c, pants: 0x4a5a86, shoe: 0x3fa7a0, hair: 0x5a3520, style: 'spike', ear: 'fox', c: 0xf08a3c, name: 'きつね' },
  oni: { skin: SKINS[1], shirt: 0xc93a4b, pants: 0x3c3a5c, shoe: 0xe9b83c, hair: 0x241814, style: 'short', band: 0xe23b3b, ear: 'oni', c: 0xffd04a, name: 'オニ' },
  k0: { skin: SKINS[2], shirt: 0x8f7bd0, pants: 0x3e4a70, shoe: 0xef7f9b, hair: 0x3a2418, style: 'bob', ear: 'cat', c: 0x5c5570, name: 'ねこ' },
  k1: { skin: SKINS[0], shirt: 0x6fb27a, pants: 0x6a4a34, shoe: 0xe9b83c, hair: 0x6d4223, style: 'side', ear: 'tanuki', c: 0x8a5a36, name: 'たぬき' },
  k2: { skin: SKINS[1], shirt: 0xf3a4b6, pants: 0x4a5a86, shoe: 0x7a6bd0, hair: 0x2d2430, style: 'twin', ear: 'rabbit', c: 0xfff4f0, name: 'うさぎ' },
  k3: { skin: SKINS[3], shirt: 0x5aa6d6, pants: 0x5a4632, shoe: 0x3fa7a0, hair: 0x241814, style: 'spike', ear: 'fox', c: 0xf08a3c, name: 'きつね' },
  k4: { skin: SKINS[2], shirt: 0xe9c04a, pants: 0x4c6a58, shoe: 0xef7f9b, hair: 0x5a3520, style: 'tail', ear: 'bear', c: 0xa8713f, name: 'くま' },
};
const partMat = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradT });
function animal(o) { // 耳としっぽ（頭の骨・こしの骨につける）
  const h = new Bld(), t = new Bld(), c = o.c, k = o.ear, dk = new THREE.Color(c).multiplyScalar(0.62).getHex();
  for (const s of [1, -1]) {
    if (k === 'fox' || k === 'cat') { h.add(new THREE.ConeGeometry(0.062, k === 'fox' ? 0.17 : 0.13, 10), c, s * 0.088, 0.17, 0, 0, 0, -s * 0.28, 1, 1, 0.62); h.add(new THREE.ConeGeometry(0.036, 0.1, 8), k === 'fox' ? 0xffe6cc : 0xf5b3bd, s * 0.086, 0.158, 0.026, 0, 0, -s * 0.28, 1, 1, 0.5); if (k === 'fox') h.add(new THREE.ConeGeometry(0.026, 0.07, 8), 0x4a2c1a, s * 0.105, 0.232, -0.002, 0, 0, -s * 0.28, 1, 1, 0.7); }
    else if (k === 'rabbit') { h.add(new THREE.SphereGeometry(0.05, 12, 10), c, s * 0.062, 0.26, -0.01, -0.1, 0, -s * 0.16, 1, 2.9, 0.55); h.add(new THREE.SphereGeometry(0.028, 10, 8), 0xf7b6c2, s * 0.064, 0.26, 0.018, -0.1, 0, -s * 0.16, 1, 3.5, 0.4); }
    else if (k === 'bear' || k === 'tanuki') { h.add(new THREE.SphereGeometry(0.055, 12, 10), c, s * 0.105, 0.135, 0, 0, 0, 0, 1, 1, 0.6); h.add(new THREE.SphereGeometry(0.032, 10, 8), k === 'bear' ? 0xe9c9a0 : 0x3a2418, s * 0.106, 0.136, 0.022, 0, 0, 0, 1, 1, 0.5); }
    else if (k === 'oni') h.add(new THREE.ConeGeometry(0.034, 0.13, 10), c, s * 0.068, 0.165, 0.085, 0.25, 0, -s * 0.12);
  }
  if (k === 'fox') { t.add(new THREE.SphereGeometry(0.09, 14, 12), c, 0, 0.0, -0.2, -0.5, 0, 0, 0.8, 0.8, 1.7); t.add(new THREE.SphereGeometry(0.066, 12, 10), 0xfff3e0, 0, 0.085, -0.34, -0.5, 0, 0, 0.85, 0.85, 1.25); }
  else if (k === 'cat') for (let i = 0; i < 9; i++) t.add(new THREE.SphereGeometry(0.031, 10, 8), i % 3 === 2 ? dk : c, 0.05 * Math.sin(i * 0.5), -0.02 + i * i * 0.0048, -0.1 - 0.038 * i + i * i * 0.0012);
  else if (k === 'tanuki') { t.add(new THREE.SphereGeometry(0.085, 14, 12), c, 0, 0, -0.19, -0.3, 0, 0, 0.9, 0.9, 1.5); t.add(new THREE.SphereGeometry(0.07, 12, 10), 0x3a2418, 0, 0.035, -0.29, -0.3, 0, 0, 0.98, 0.98, 0.7); t.add(new THREE.SphereGeometry(0.055, 12, 10), c, 0, 0.045, -0.33, -0.3, 0, 0, 0.95, 0.95, 0.9); }
  else if (k === 'rabbit' || k === 'bear') t.add(new THREE.SphereGeometry(0.062, 14, 12), c, 0, 0, -0.14);
  return [h.mesh(partMat, false), k === 'oni' ? null : t.mesh(partMat, false)];
}
const stIn = m => { m.stencilWrite = true; m.stencilRef = 1; m.stencilZPass = THREE.ReplaceStencilOp; return m; };
stIn(bodyMat); stIn(partMat); stIn(lineMat); stIn(faceMat);
const xMat = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.5, depthWrite: false, depthFunc: THREE.GreaterDepth, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.ReplaceStencilOp });
class Actor {
  constructor(key, xray) {
    const o = CHAR[key]; this.key = key; this.geo = bodyGeo(o);
    this.bones = BN.map(() => new THREE.Bone()); BN.forEach((n, k) => { const p = PAR[n]; const a = JP[n], b = p ? JP[p] : [0, 0, 0]; this.bones[k].position.set(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (p) this.bones[BI[p]].add(this.bones[k]); });
    this.g = new THREE.Group(); this.g.add(this.bones[0]); this.g.updateMatrixWorld(true); const sk = new THREE.Skeleton(this.bones), ms = [this.m = new THREE.SkinnedMesh(this.geo, bodyMat), new THREE.SkinnedMesh(this.geo, lineMat)]; if (xray) { const x = new THREE.SkinnedMesh(this.geo, xMat(0xffd9a0)); x.renderOrder = 6; ms.push(x); }
    for (const m of ms) { this.g.add(m); m.bind(sk, new THREE.Matrix4()); m.frustumCulled = false; } this.m.castShadow = true;
    this.f = new THREE.Mesh(FG[0], faceMat); this.f.position.set(0, HC[1] - JP.hd[1], 0); this.bones[BI.hd].add(this.f); this.f.renderOrder = 3;
    const [ear, tail] = animal(o); ear.position.set(0, HC[1] - JP.hd[1], 0); this.bones[BI.hd].add(ear); this.ear = ear; if (tail) { tail.position.set(0, 0.03, -0.06); this.bones[BI.hip].add(tail); this.tail = tail; }
    this.q = BN.map(() => new THREE.Quaternion()); this.hy = 0.7; this.t = Math.random() * 5; this.ph = 0; this.g.scale.setScalar(0.98); scene.add(this.g);
  }
  dispose() { scene.remove(this.g); this.geo.dispose(); }
}
const _e = new THREE.Euler(), _q = new THREE.Quaternion(), V0 = [0, 0, 0];
const mix = (A, B2, k) => { const o = {}; for (const n of BN) { const a = A[n] || V0, b = B2[n] || V0; o[n] = [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; } o.dy = lerp(A.dy || 0, B2.dy || 0, k); o.up = lerp(A.up || 0, B2.up || 0, k); return o; };
function squat(P2, d, sp = 0.1) { const a = Math.acos(clamp(1 - d / 0.6, 0.3, 1)); P2.dy = -d; P2.thL = [-a, 0, sp]; P2.thR = [-a, 0, -sp]; P2.shL = [a * 2, 0, 0]; P2.shR = [a * 2, 0, 0]; P2.ftL = [-a, 0, -sp]; P2.ftR = [-a, 0, sp]; return P2; }
function applyPose(a, o, k, dt) {
  const f = 1 - Math.exp(-k * dt); for (let i = 0; i < BN.length; i++) { const e = o[BN[i]] || V0; _e.set(e[0], e[1], e[2]); _q.setFromEuler(_e); a.q[i].slerp(_q, f); a.bones[i].quaternion.copy(a.q[i]); }
  a.hy = lerp(a.hy, 0.7 + (o.dy || 0), f); a.upy = lerp(a.upy || 0, o.up || 0, Math.min(1, f * 1.6)); a.bones[0].position.y = a.hy + a.upy;
}
function runPose(ph, m, lx, lz, base, arms) { // ph=足の回り、(lx,lz)=体から見た進む向き
  const o = Object.assign({}, base), A = 0.95 * m, s = Math.sin(ph), c = Math.cos(ph), leg = (S, f, r) => { const kn = 0.25 * m + 1.25 * m * Math.max(0, r); o['th' + S] = [-A * f * lz - 0.18 * m - 0.35 * m * Math.max(0, r), 0, A * f * lx * 0.62]; o['sh' + S] = [kn, 0, 0]; o['ft' + S] = [0.35 * m * -f, 0, 0]; };
  leg('L', s, c * sgn(lz + 0.01)); leg('R', -s, -c * sgn(lz + 0.01)); o.dy = -0.035 * m + 0.045 * m * Math.abs(c); const l0 = base.hip || V0; o.hip = [l0[0] + 0.14 * m * lz, 0.18 * m * s * lz, -0.12 * lx * m]; o.sp = [(base.sp || V0)[0] + 0.12 * m * lz, -0.2 * m * s * lz, -0.06 * lx * m]; o.ch = [0.04, -0.16 * m * s * lz, 0];
  if (arms) { o.uaL = [0.95 * m * s, 0, 0.16]; o.uaR = [-0.95 * m * s, 0, -0.16]; o.faL = [-1.5 * m, 0, -0.1]; o.faR = [-1.5 * m, 0, 0.1]; o.hd = [-0.12, 0, 0]; } return o;
}
// ---- しせい ----
const POSE = {
  stand: t => squat({ sp: [0.05, 0, 0], hd: [0, Math.sin(t * 0.8) * 0.2, 0], uaL: [0.05, 0, 0.14], uaR: [0.05, 0, -0.14], faL: [-0.25, 0, 0], faR: [-0.25, 0, 0] }, 0.012 + 0.006 * Math.sin(t * 2.4), 0.06),
  crouch: t => squat({ hip: [0.1, 0, 0], sp: [0.34, 0, 0], ch: [0.18, 0, 0], hd: [-0.42, Math.sin(t * 0.9) * 0.28, 0], uaL: [-0.95, 0, -0.12], uaR: [-0.95, 0, 0.12], faL: [-0.75, 0, -0.55], faR: [-0.75, 0, 0.55] }, 0.4 + 0.008 * Math.sin(t * 3), 0.12),
  hush: (t, cr) => squat({ hip: [0.1, 0, 0], sp: [0.38, 0, 0.012 * Math.sin(t * 38)], ch: [0.2, 0, 0], hd: [-0.36, 0, 0.02 * Math.sin(t * 40)], uaL: [-1.35, 0, -0.28], uaR: [-1.35, 0, 0.28], faL: [-1.75, 0, -0.5], faR: [-1.75, 0, 0.5] }, cr ? 0.41 : 0.05, 0.12),
  flat: t => squat({ sp: [-0.02, 0, 0], ch: [0, 0, 0], hd: [0, Math.sin(t * 0.9) * 0.35, 0], uaL: [0.1, 0, 0.12], uaR: [0.1, 0, -0.12] }, 0.01, 0.03),
  cover: t => squat({ sp: [0.16, 0, 0], ch: [0.1, 0, 0], hd: [0.2, 0, 0.05 * Math.sin(t * 2)], uaL: [-1.75, 0, -0.32], uaR: [-1.75, 0, 0.32], faL: [-1.35, 0, -0.72], faR: [-1.35, 0, 0.72] }, 0.03 + 0.012 * Math.abs(Math.sin(t * 3.1)), 0.08),
  peek: t => squat({ hip: [0.3, 0, 0], sp: [0.42, 0, 0.1 * Math.sin(t * 3)], ch: [0.12, 0, 0], hd: [-0.42, 0.3 * Math.sin(t * 4), 0], uaL: [0.5, 0, 0.3], faL: [-1.1, 0, 0], uaR: [-1.95, 0, 0.1], faR: [-1.5, 0, 0.75] }, 0.1, 0.14),
  think: t => squat({ sp: [0.04, 0, 0], hd: [0.12, 0, 0.16], uaL: [-0.6, 0, -0.45], faL: [-1.3, 0, -0.75], uaR: [-0.85, 0, 0.1], faR: [-2.1, 0, 0.12] }, 0.02 + 0.008 * Math.sin(t * 4), 0.08),
  start: t => { const o = squat({ sp: [-0.16, 0, 0], hd: [-0.2, 0, 0], uaL: [-0.3, 0, 0.9], uaR: [-0.3, 0, -0.9], faL: [-0.9, 0, 0], faR: [-0.9, 0, 0] }, 0.02, 0.12); return o; },
  point: t => ({ dy: -0.05, sp: [0.08, 0.2, 0], ch: [0, 0.15, 0], hd: [-0.05, -0.25, 0], uaR: [-1.5 + 0.06 * Math.sin(t * 16), 0, 0.02], faR: [-0.05, 0, 0], uaL: [0.3, 0, 0.5], faL: [-1.4, 0, -0.3], thL: [-0.35, 0, 0.05], shL: [0.4, 0, 0], thR: [0.2, 0, -0.08], shR: [0.1, 0, 0] }),
  oops: t => ({ dy: 0, up: 0, sp: [-0.2, 0.12 * Math.sin(t * 13), 0], hd: [-0.18, 0, 0.18 * Math.sin(t * 13)], uaL: [0.1, 0, 2.45 + 0.3 * Math.sin(t * 22)], uaR: [0.1, 0, -2.45 + 0.3 * Math.sin(t * 22)], faL: [0, 0, 0.45], faR: [0, 0, -0.45], thL: [-0.3, 0, 0.2], shL: [0.6, 0, 0], thR: [-0.15, 0, -0.25], shR: [0.5, 0, 0] }),
  yay: t => { const j = Math.max(0, Math.sin(t * 7)), o = squat({ sp: [-0.1, 0, 0], hd: [-0.2, 0, 0], uaL: [0, 0, 2.6], uaR: [0, 0, -2.6], faL: [0, 0, 0.35 * (1 - j)], faR: [0, 0, -0.35 * (1 - j)] }, 0.09 * (1 - j), 0.12); o.up = j * 0.24; return o; },
};
const act = {}; let clueM = [];
const _v3 = new THREE.Vector3(), printGeo = (() => { const s = new THREE.Shape(); s.absellipse(0, 0.02, 0.05, 0.075, 0, TAU); const h = new THREE.Shape(); h.absellipse(0, -0.1, 0.038, 0.035, 0, TAU); return new THREE.ShapeGeometry([s, h], 10); })(), prints = new THREE.InstancedMesh(printGeo, new THREE.MeshBasicMaterial({ color: 0x3c2a5c, transparent: true, opacity: 0.72, depthWrite: false }), 90); prints.renderOrder = 2; prints.frustumCulled = false; scene.add(prints);
const nutM = new Bld().add(new THREE.SphereGeometry(0.075, 14, 12), 0xa8682e, 0, 0, 0, 0, 0, 0, 1, 1.25, 1).add(new THREE.SphereGeometry(0.082, 14, 8, 0, TAU, 0, 1.4), 0x5f3f22, 0, 0.022, 0).cyl(0.01, 0.014, 0.05, 0x5f3f22, 0, 0.12, 0, 6).mesh(propMat); nutM.visible = false; scene.add(nutM);
function clueMesh(h) { const o = CHAR['k' + h.id], g = new THREE.Group(); if (h.id % 2 === 0) { const t = animal(o)[1]; t.position.set(0, 0.24, 0.12); t.rotation.y = Math.PI; t.rotation.x = 0; g.add(t); g.tail = t; } else { const b = new Bld(); for (const s of [-1, 1]) { b.add(new THREE.SphereGeometry(0.06, 12, 10), o.shoe, s * 0.075, 0.055, 0.07, 0, s * 0.25, 0, 0.85, 0.8, 1.6); b.box(0.095, 0.022, 0.19, 0xfafafa, s * 0.075, 0.014, 0.07, 0.01, s * 0.25); b.cyl(0.036, 0.04, 0.1, 0xfdfbf4, s * 0.07, 0.11, 0.02, 10); } const m = b.mesh(partMat, false); g.add(m); g.tail = m; } g.visible = false; scene.add(g); return g; }
function sync() { for (const k in act) { act[k].dispose(); delete act[k]; } clueM.forEach(g => { scene.remove(g); g.traverse(o => o.geometry && o.geometry.dispose()); }); clueM = []; buildStage(G.w); act.oni = new Actor('oni', !!G.role); if (G.role === 0) act.me = new Actor('me', true); else G.H.forEach(h => { act['k' + h.id] = new Actor('k' + h.id, false); clueM.push(clueMesh(h)); }); cs.init = false; }
function moveActor(a, p, dt, base, sneak) { a.ph += (p.sp || 0) * dt * (sneak ? 5.2 : 3.9); const m = clamp(p.sp / 2.3, 0.35, 1); const o = runPose(a.ph, m, 0, 1, base, !sneak); if (sneak) { o.dy -= 0.13; o.sp = [0.42, o.sp[1], 0]; o.hd = [-0.4, 0, 0]; o.uaL = [-0.75, 0, 0.15]; o.uaR = [-0.75, 0, -0.15]; o.faL = [-1.35, 0, 0]; o.faR = [-1.35, 0, 0]; o.haL = [0.6, 0, 0]; o.haR = [0.6, 0, 0]; } return o; }
function drawActors(dt) {
  const O = G.O, a = act.oni; { a.t += dt; let o, k = 14, f = 0; const E = G.phase === 'end'; if (G.phase === 'count') { o = POSE.cover(a.t); f = 2; } else if (E && G.role === 0) { if (G.over === 'found') { o = POSE.point(a.t); f = 2; } else { o = G.end < 1.6 ? POSE.think(a.t) : POSE.oops(a.t); f = G.end < 1.6 ? 1 : 2; } } else if (E) { o = G.over === 'win' ? POSE.yay(a.t) : POSE.think(a.t); f = G.over === 'win' ? 2 : 1; } else if (O.mv) { o = moveActor(a, O, dt, POSE.stand(a.t), false); k = 18; f = O.st === 'inv' ? 1 : 0; } else if (O.st === 'peek') { o = POSE.peek(a.t); f = 1; } else if (O.st === 'alert') { o = POSE.start(a.t); k = 24; f = 1; } else if (O.st === 'think' || O.st === 'scan') { o = POSE.think(a.t); f = 0; } else o = POSE.stand(a.t);
    applyPose(a, o, k, dt); a.f.geometry = FG[f]; a.g.position.set(O.x, 0, O.z); if (E && G.over === 'found') O.face += angd(Math.atan2(G.P.x - O.x, G.P.z - O.z), O.face) * Math.min(1, dt * 8); a.g.rotation.y = O.face; }
  if (G.role === 0) { const P = G.P, b = act.me; b.t += dt; let o, k = 14, f = 0; const po = P.spot >= 0 ? G.w.spots[P.spot].pose : 'c'; if (G.phase === 'end') { if (G.over === 'found') { o = POSE.oops(b.t); f = G.end < 0.7 ? 3 : 2; o.up = G.end < 0.5 ? 0.3 * Math.sin(G.end / 0.5 * Math.PI) : 0; } else { o = POSE.yay(b.t); f = 2; } } else if (P.mv) { o = moveActor(b, P, dt, POSE.stand(b.t), P.sp < 2); k = 18; f = P.sp < 2 ? 1 : 0; } else if (G.hold) { o = POSE.hush(b.t, po === 'c'); f = 3; } else { o = po === 'c' ? POSE.crouch(b.t) : POSE.flat(b.t); f = G.danger > 0.5 ? 1 : 0; } applyPose(b, o, k, dt); b.f.geometry = FG[f]; b.g.position.set(P.x, 0, P.z); b.g.rotation.y = P.face; if (b.tail) b.tail.rotation.y = Math.sin(b.t * (P.mv ? 9 : 2)) * 0.35; }
  else G.H.forEach((h, i) => { const b = act['k' + h.id], vis = h.found || (h.spot < 0 && G.phase === 'play' && h.v > 0) || G.phase === 'end'; h.sh = clamp((h.sh || 0) + (vis ? dt * 9 : -dt * 4), 0, 1); b.g.visible = h.sh > 0.02; const s = h.spot >= 0 ? G.w.spots[h.spot] : null; let o, f = 0, k = 14; b.t += dt; if (h.found) { const u = G.t - h.ft; if (h.sx !== undefined) { h.x += (h.sx - h.x) * Math.min(1, dt * 5); h.z += (h.sz - h.z) * Math.min(1, dt * 5); } h.face += angd(Math.atan2(cam.position.x - h.x, cam.position.z - h.z), h.face) * Math.min(1, dt * 7); o = u < 0.9 ? POSE.oops(b.t) : u < 2.6 || G.phase === 'end' ? POSE.yay(b.t) : POSE.stand(b.t); f = u < 0.6 ? 3 : 2; } else if (h.mv) { o = moveActor(b, h, dt, POSE.stand(b.t), h.sp < 2); f = 1; } else { o = s && s.pose === 's' ? POSE.flat(b.t) : POSE.crouch(b.t); f = G.phase === 'end' ? 2 : 0; }
    applyPose(b, o, k, dt); b.f.geometry = FG[f]; b.g.position.set(h.x, 0, h.z); b.g.rotation.y = h.face; b.g.scale.setScalar(0.92 * sm(h.sh)); const c = clueM[i]; let see = 0; if (!h.found && s && h.tail && G.phase === 'play' && !h.mv && tailSeen(h)) see = 1; h.cl = clamp((h.cl || 0) + (see ? dt * 8 : -dt * 1.2), 0, 1); c.visible = h.cl > 0.03; if (c.visible) { c.position.set(s ? s.tail[0] : h.x, 0, s ? s.tail[1] : h.z); c.rotation.y = s ? s.face : 0; c.scale.setScalar(sm(h.cl) * 1.05); c.tail.rotation.z = h.id % 2 ? 0 : Math.sin(G.t * 7) * 0.3; } });
  // そよぐ布・しげみ
  for (const k in soft) { const s = soft[k], q = (G.sway && G.sway[k]) || 0, O2 = G.O, ts = G.w.spots.find(v => v.p == k), pk = O2.st === 'peek' && ts && O2.tgt === ts.i ? 1 : 0; s.q = (s.q || 0) + ((q ? 1 : 0) - (s.q || 0)) * Math.min(1, dt * 9); s.o = (s.o || 0) + (pk - (s.o || 0)) * Math.min(1, dt * 10); const w = Math.sin(G.t * 1.3 + +k) * 0.012 + s.q * Math.sin(G.t * 17) * 0.11; if (s.k === 'curtain') { s.m.rotation.x = w * 0.9; s.m.rotation.z = w * 0.4; s.m.scale.x = 1 - 0.55 * s.o; s.m.position.x = -0.42 * s.o; } else if (s.k === 'bush') { s.m.rotation.z = w * 0.6; s.m.scale.set(1 + s.q * Math.sin(G.t * 21) * 0.03, 1 - 0.12 * s.o, 1); } else { s.m.rotation.z = s.q * Math.sin(G.t * 19) * 0.03; s.m.scale.y = 1 + 0.12 * s.o; } }
  for (const m of canopy) { let n = 9; const chk = p => { n = Math.min(n, hyp(p.x - m.position.x, p.z - (m.position.z - 1.6))); }; chk(G.O); if (G.role === 0) chk(G.P); const t = n < 1.9 ? 0.22 : 0.9; m.material.opacity += (t - m.material.opacity) * Math.min(1, dt * 6); m.rotation.y = Math.sin(G.t * 0.7) * 0.03; }
  // 足あと
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), S = new THREE.Vector3(), e = new THREE.Euler(); let n = 0; if (G.role && G.phase === 'play') for (const p of G.prints) { const f = clamp((K.PRINT - p.t) / 8, 0, 1); e.set(-Math.PI / 2, 0, p.a + Math.PI, 'YXZ'); e.set(-Math.PI / 2, p.a + Math.PI, 0, 'YXZ'); q.setFromEuler(e); S.setScalar(0.4 + 0.9 * f); M.compose(_v3.set(p.x, 0.03, p.z), q, S); prints.setMatrixAt(n++, M); } prints.count = n; prints.instanceMatrix.needsUpdate = true;
  const nf = G.nutF, nl = G.nutL; nutM.visible = !!(nf || (nl && nl.t < 5)); if (nf) { const u = nf.t / 0.65; nutM.position.set(lerp(nf.x0, nf.x, u), 0.7 + 2.1 * u * (1 - u) * 2 - 0.62 * u, lerp(nf.z0, nf.z, u)); nutM.rotation.set(u * 9, 0, u * 7); } else if (nl) { nl.t += dt; const u = Math.min(1, nl.t / 0.8); nutM.position.set(nl.x + 0.3 * u, 0.08 + 0.3 * Math.abs(Math.sin(u * 9)) * (1 - u), nl.z); nutM.rotation.z = -u * 7; }
}
// ---- カメラ ----
let W = 0, Hh = 0, asp = 0.8; const cs = { x: 5, z: 6.5, zoom: 1, sh: 0, init: false };
function camera(dt) {
  const wide = asp > 1.05, pitch = wide ? 0.9 : 1.0, fov = 34, hf = Math.tan(fov * Math.PI / 360), full = 10.9, P = G.role ? G.O : G.P, O = G.O, E = G.phase === 'end'; let D = wide ? 9.4 / (2 * hf) : full / (2 * hf * asp), zoom = 1, fx = 5, fz = wide ? 6.9 : 6.55;
  if (demoRun) { zoom = wide ? 0.9 : 0.95; fz = 6.9; } else if (G.phase === 'play' || (G.phase === 'count' && !G.role)) { const d = G.role ? 9 : hyp(P.x - O.x, P.z - O.z), cl = G.role || G.phase === 'count' ? 0 : clamp(1 - (d - 1.2) / 2.4, 0, 1); zoom = lerp(G.phase === 'count' || (wide && !G.role) ? 1 : G.role ? 0.86 : 0.92, 0.68, RM ? 0 : sm(cl)); fx = lerp(P.x, O.x, G.role ? 0 : 0.45); fz = lerp(P.z, O.z, G.role ? 0 : 0.45); } else if (G.phase === 'count') { zoom = 0.95; } if (E && !demoRun) { const q = G.role ? O : P; if (G.over === 'found' || G.role === 0) { zoom = G.end < 2.2 && G.over === 'found' ? 0.4 : 0.62; fx = (P.x + O.x) / 2; fz = (P.z + O.z) / 2 - 0.1; } else { fx = q.x; fz = q.z; zoom = 0.62; } }
  const hw = D * zoom * hf * asp, hh = D * zoom * hf / Math.sin(pitch); const mx = Math.max(0, 5.35 - hw), mz = Math.max(0, 7.0 - hh); fx = clamp(fx, 5 - mx, 5 + mx); fz = clamp(fz, 5.0 - mz, 6.6 + mz); if (E && !demoRun && !wide && !$('kkEnd').hidden) { const p = G.role ? O : P; fx = p.x + hw * 0.42; fz = p.z + hh * 0.72; } const q = cs.init ? 1 - Math.exp(-dt * (E ? 5 : 2.6)) : 1; cs.init = true; cs.x += (fx - cs.x) * q; cs.z += (fz - cs.z) * q; cs.zoom += (zoom - cs.zoom) * q; cs.sh *= Math.exp(-dt * 7);
  const d = D * cs.zoom, sx = RM ? 0 : Math.sin(now * 90) * cs.sh * 0.05; cam.fov = fov; cam.aspect = asp; cam.position.set(cs.x + sx, 0.3 + Math.sin(pitch) * d, cs.z + Math.cos(pitch) * d); cam.lookAt(cs.x + sx, 0.3, cs.z); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
const proj = (x, y, z) => { _v3.set(x, y, z).project(cam); return { x: (_v3.x * 0.5 + 0.5) * W, y: (0.5 - _v3.y * 0.5) * Hh }; };
// ---- 上にかさねる絵 ----
const pops = [], bits = []; let flash = 0, beat = 0, beatK = 0, bpm = 80;
const pop = (s, x, y, z, c = '#fff', size = 22, life = 1.1) => { pops.push({ s, x, y, z, c, size, t: 0, life }); if (pops.length > 8) pops.shift(); };
function burst(x, y, z, n, c, v = 3) { for (let i = 0; i < (RM ? n / 3 : n); i++) { const a = Math.random() * TAU, u = Math.random() * 0.8 + 0.2; bits.push({ x, y, z, vx: Math.cos(a) * v * u, vy: Math.random() * v * 1.3, vz: Math.sin(a) * v * u, t: 0, life: 0.6 + Math.random() * 0.7, c: c[i % c.length], r: 2 + Math.random() * 3.6, a: Math.random() * 6 }); } }
function txt(g, s, x, y, c, lw = 5, st = '#2a1738') { g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = st; g.lineWidth = lw; g.strokeText(s, x, y); g.fillStyle = c; g.fillText(s, x, y); }
function circ(g, x, z, r) { g.beginPath(); for (let i = 0; i <= 30; i++) { const a = i / 30 * TAU, p = proj(x + Math.cos(a) * r, 0.03, z + Math.sin(a) * r); i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y); } }
function heartPath(g, x, y, s) { g.beginPath(); g.moveTo(x, y + s * 0.9); g.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.8, y - s * 1.3, x, y - s * 0.45); g.bezierCurveTo(x + s * 0.8, y - s * 1.3, x + s * 1.6, y - s * 0.2, x, y + s * 0.9); }
function bubble(g, s, x, y, S, al) { g.font = `800 ${14 * S}px ${FONT}`; const w = g.measureText(s).width + 20 * S, h = 29 * S; x = clamp(x, w / 2 + 6, W - w / 2 - 6); y = Math.max(y, 62 + h); if (demoRun) y = Math.min(y, Hh - 112); g.globalAlpha = al; g.fillStyle = '#fffaf0'; g.strokeStyle = '#7a2434'; g.lineWidth = 2.5; g.beginPath(); g.roundRect(x - w / 2, y - h, w, h, 12 * S); g.moveTo(x - 6 * S, y - 1); g.lineTo(x, y + 9 * S); g.lineTo(x + 6 * S, y - 1); g.stroke(); g.fill(); g.fillStyle = '#5c1a2a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y - h / 2 + 1); g.globalAlpha = 1; }
const RC = { step: '#bfe6ff', oni: '#ffd27a', breath: '#d8f4ff', puha: '#ff9d8a', nut: '#ffe45c', kid: '#e6c8ff', gig: '#ffb8d4' };
function overlay(dt) {
  const g = octx, S = clamp(W / 420, 0.92, 1.3); g.clearRect(0, 0, W, Hh); const P = G.role ? G.O : G.P, O = G.O, play = G.phase === 'play', cnt = G.phase === 'count';
  // さがす役で数えているあいだ：目をつぶっている
  if (G.role && cnt && !demoRun) { g.fillStyle = 'rgba(20,10,42,.93)'; g.fillRect(0, 0, W, Hh); }
  // 音の輪
  for (const r of G.rings) { const u = r.t / 0.9; g.strokeStyle = RC[r.k] || '#fff'; g.globalAlpha = (1 - u) * (r.k === 'breath' ? 0.55 : 0.9); g.lineWidth = r.k === 'nut' || r.k === 'puha' ? 4 : 2.4; circ(g, r.x, r.z, r.r * (0.15 + 0.85 * Math.sqrt(u))); g.stroke(); if (G.role && cnt && !demoRun) { const c = proj(r.x, 0.2, r.z); g.font = `800 ${13 * S}px ${FONT}`; txt(g, 'とたとた', c.x, c.y - 6, '#e6c8ff', 4); } } g.globalAlpha = 1;
  if (G.role && cnt && !demoRun) { const n = clamp(10 - Math.floor(G.count * 10 / K.SCOUNT), 1, 10); g.font = `900 ${64 * S}px ${FONT}`; txt(g, String(n), W / 2, Hh * 0.2, '#ffd27a', 9); g.font = `800 ${15 * S}px ${FONT}`; txt(g, '目をつぶって かぞえ中', W / 2, Hh * 0.2 + 50 * S, '#fff', 4); txt(g, '足音の 行き先を おぼえよう', W / 2, Hh * 0.2 + 74 * S, '#fff', 4); }
  // かくれ場所のしるし
  if ((!G.role || play) && !demoRun && G.phase !== 'end') for (const s of G.w.spots) { const c = proj(s.x, s.soft ? 0.95 : 0.35, s.z), me = !G.role && (P.spot === s.i || P.goal === s.i), ck = G.role && G.checked[s.i] > 0, go = G.role && O.tgt === s.i, pu = 1 + 0.1 * Math.sin(now * 4 + s.i); if (G.role && ck && !go) { g.globalAlpha = 0.65; g.strokeStyle = '#cdbfe8'; g.lineWidth = 3; g.beginPath(); g.moveTo(c.x - 5, c.y - 5); g.lineTo(c.x + 5, c.y + 5); g.moveTo(c.x + 5, c.y - 5); g.lineTo(c.x - 5, c.y + 5); g.stroke(); g.globalAlpha = 1; continue; } if (me && P.spot === s.i) continue; const a = play && !G.role ? 0.72 : 1, r = (me || go ? 13 : 10.5) * S * pu; g.globalAlpha = a; g.fillStyle = me || go ? '#ffe45c' : G.role ? '#fff' : '#a9e29a'; g.strokeStyle = '#2a1738'; g.lineWidth = 2.5; g.beginPath(); g.arc(c.x, c.y, r, 0, TAU); g.fill(); g.stroke(); g.strokeStyle = g.fillStyle = '#2a1738'; g.lineWidth = 2.4 * S; if (G.role) { g.beginPath(); g.arc(c.x - 1.5 * S, c.y - 1.5 * S, 3.9 * S, 0, TAU); g.moveTo(c.x + 1.8 * S, c.y + 1.8 * S); g.lineTo(c.x + 5.4 * S, c.y + 5.4 * S); g.stroke(); } else { g.beginPath(); g.moveTo(c.x, c.y + 5.5 * S); g.lineTo(c.x - 5.5 * S, c.y - 1.5 * S); g.lineTo(c.x - 1.9 * S, c.y - 1.5 * S); g.lineTo(c.x - 1.9 * S, c.y - 6 * S); g.lineTo(c.x + 1.9 * S, c.y - 6 * S); g.lineTo(c.x + 1.9 * S, c.y - 1.5 * S); g.lineTo(c.x + 5.5 * S, c.y - 1.5 * S); g.closePath(); g.fill(); } g.globalAlpha = 1; }
  // 行き先の道
  if (P.path.length && !demoRun && (!cnt || !G.role)) { g.setLineDash([3, 8]); g.lineCap = 'round'; g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,.75)'; g.beginPath(); let c = proj(P.x, 0.03, P.z); g.moveTo(c.x, c.y); for (const q of P.path) { c = proj(q[0], 0.03, q[1]); g.lineTo(c.x, c.y); } g.stroke(); g.setLineDash([]); }
  if (G.aim) { circ(g, P.x, P.z, K.NUTR); g.strokeStyle = '#ffe45c'; g.lineWidth = 3; g.setLineDash([8, 7]); g.stroke(); g.setLineDash([]); }
  // 自分：見つかり度と いき
  if (!G.role && G.phase !== 'end') { const c = proj(P.x, P.spot >= 0 && G.w.spots[P.spot].pose === 'c' || (!P.mv && P.spot < 0) ? 1.15 : 1.62, P.z); if (!demoRun) { const y = c.y - 9 * S + 3 * Math.sin(now * 5); g.fillStyle = '#ffa24a'; g.strokeStyle = '#2a1738'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(c.x - 8 * S, y - 9 * S); g.lineTo(c.x + 8 * S, y - 9 * S); g.lineTo(c.x, y); g.closePath(); g.stroke(); g.fill(); } if (G.exp > 0.03) { const y = c.y - 30 * S; g.lineWidth = 6 * S; g.strokeStyle = 'rgba(42,23,56,.7)'; g.beginPath(); g.arc(c.x, y, 13 * S, 0, TAU); g.stroke(); g.strokeStyle = G.exp > 0.5 ? '#ff5a3c' : '#ffd04a'; g.beginPath(); g.arc(c.x, y, 13 * S, -Math.PI / 2, -Math.PI / 2 + TAU * G.exp); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(c.x, y, 7 * S, 4.6 * S, 0, 0, TAU); g.fill(); g.fillStyle = '#2a1738'; g.beginPath(); g.arc(c.x, y, 3 * S, 0, TAU); g.fill(); } }
  // オニの ふきだし
  { const c = proj(O.x, 1.75, O.z); if (G.say && !(G.role && cnt)) bubble(g, G.say.s, c.x, c.y - 6 * S, S, clamp((G.say.d - G.say.t) / 0.3, 0, 1)); else if (cnt && !G.role) bubble(g, '「' + clamp(11 - Math.ceil(G.count), 1, 10) + '」', c.x, c.y - 6 * S, S * 1.1, 1); else if (play && !G.role && O.st === 'think' && O.tgt >= 0) bubble(g, '…'.repeat(1 + Math.floor(O.tt * 4) % 3), c.x, c.y - 6 * S, S, 0.9); if (O.st === 'alert' && play && !G.role) { g.font = `900 ${32 * S}px ${FONT}`; txt(g, '！', clamp(c.x + 26 * S, 20, W - 20), c.y + 6 * S, '#ff5a3c', 6); } }
  // オニの歩いた道（おわったあと）
  if (G.phase === 'end' && !G.role && G.end > 2.4 && G.trace.length > 1) { const n = Math.min(G.trace.length, Math.floor((G.end - 2.4) * 45)); g.lineWidth = 4 * S; g.lineJoin = 'round'; g.strokeStyle = 'rgba(255,90,60,.8)'; g.beginPath(); for (let i = 0; i < n; i++) { const c = proj(G.trace[i][0], 0.03, G.trace[i][1]); i ? g.lineTo(c.x, c.y) : g.moveTo(c.x, c.y); } g.stroke(); }
  for (let i = bits.length - 1; i >= 0; i--) { const b = bits[i]; b.t += dt; if (b.t > b.life) { bits.splice(i, 1); continue; } b.vy -= 6 * dt; b.x += b.vx * dt; b.y = Math.max(0.02, b.y + b.vy * dt); b.z += b.vz * dt; const c = proj(b.x, b.y, b.z); g.save(); g.translate(c.x, c.y); g.rotate(b.a + b.t * 7); g.globalAlpha = 1 - b.t / b.life; g.fillStyle = b.c; g.fillRect(-b.r, -b.r * 0.6, b.r * 2, b.r * 1.2); g.restore(); }
  // どきどき：鼓動に合わせて まわりが 光る
  bpm = 80 + 85 * G.danger; if ((play || (G.phase === 'end' && G.end < 1)) && !demoRun) { beat += dt * bpm / 60; if (beat >= 1) { beat -= 1; beatK = 1; if (G.danger > 0.12) SE.heart(G.danger); } } beatK = Math.max(0, beatK - dt * 3.2); if (G.danger > 0.08 && play && !demoRun) { const a = G.danger * (0.2 + 0.4 * (RM ? 0.5 : beatK)), q = g.createRadialGradient(W / 2, Hh / 2, Math.min(W, Hh) * 0.36, W / 2, Hh / 2, Math.max(W, Hh) * 0.66), c = G.role ? '255,214,90' : '236,72,92'; q.addColorStop(0, `rgba(${c},0)`); q.addColorStop(1, `rgba(${c},${a})`); g.fillStyle = q; g.fillRect(0, 0, W, Hh); }
  for (let i = pops.length - 1; i >= 0; i--) { const q = pops[i]; q.t += dt; if (q.t > q.life) { pops.splice(i, 1); continue; } const c = proj(q.x, q.y, q.z), k = q.t < 0.12 ? 0.5 + q.t / 0.12 * 0.7 : q.t < 0.2 ? 1.2 - (q.t - 0.12) / 0.08 * 0.2 : 1; g.font = `900 ${q.size * S * k}px ${FONT}`; const w = g.measureText(q.s).width / 2 + 8; g.globalAlpha = clamp((q.life - q.t) / 0.25, 0, 1); txt(g, q.s, clamp(c.x, w, W - w), clamp(c.y - q.t * 22, G.role ? 94 : 66, Hh - 24), q.c, 5.5); g.globalAlpha = 1; }
  if (flash > 0) { g.fillStyle = `rgba(255,240,200,${flash * 0.5})`; g.fillRect(0, 0, W, Hh); flash = Math.max(0, flash - dt * 4); }
}
// ================= 音（はじめは消音） =================
let AC = null, snd = false, nbuf = null;
function audio() { if (!AC) { AC = new (window.AudioContext || window.webkitAudioContext)(); nbuf = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); const d = nbuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; } if (AC.state === 'suspended') AC.resume(); }
function tone(f0, f1, d, v = 0.2, ty = 'sine', at = 0) { if (!snd || !AC) return; const t = AC.currentTime + at, o = AC.createOscillator(), g = AC.createGain(); o.type = ty; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.008); g.gain.exponentialRampToValueAtTime(0.001, t + d); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + 0.02); }
function hiss(f, q, d, v = 0.3, at = 0, ty = 'bandpass') { if (!snd || !AC) return; const t = AC.currentTime + at, s = AC.createBufferSource(), b = AC.createBiquadFilter(), g = AC.createGain(); s.buffer = nbuf; s.loop = true; b.type = ty; b.frequency.value = f; b.Q.value = q; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); s.connect(b).connect(g).connect(AC.destination); s.start(t); s.stop(t + d); }
const SE = { heart: k => { tone(62, 42, 0.13, 0.35 + 0.35 * k); tone(54, 38, 0.12, 0.25 + 0.25 * k, 'sine', 0.17); }, ostep: d => { const v = clamp(0.5 - d * 0.055, 0.03, 0.5); tone(120, 60, 0.09, v); hiss(420, 1, 0.07, v * 0.6); }, step: r => hiss(r ? 700 : 900, 1, 0.06, r ? 0.22 : 0.06), tap: () => tone(660, 880, 0.07, 0.12, 'triangle'), alert: () => { tone(520, 780, 0.09, 0.2, 'square'); tone(780, 1040, 0.12, 0.16, 'square', 0.09); }, nut: () => [900, 700, 820, 640].forEach((f, i) => tone(f, f * 0.8, 0.06, 0.22 / (1 + i * 0.5), 'triangle', i * 0.12)), throw: () => hiss(1400, 1, 0.16, 0.18), puha: () => hiss(1100, 0.6, 0.4, 0.4), giggle: () => [980, 1180, 980, 1240].forEach((f, i) => tone(f, f * 1.12, 0.08, 0.1, 'triangle', i * 0.1)), sway: () => hiss(2600, 0.6, 0.35, 0.1), found: () => { [523, 659, 784, 1047].forEach((f, i) => tone(f, f, 0.22, 0.18, 'triangle', i * 0.09)); }, caught: () => [784, 659, 587, 523].forEach((f, i) => tone(f, f * 0.97, 0.2, 0.17, 'triangle', i * 0.12)), empty: () => tone(300, 220, 0.18, 0.14, 'triangle'), num: () => tone(440, 440, 0.12, 0.13, 'triangle'), go: () => { tone(587, 587, 0.16, 0.18, 'triangle'); tone(784, 784, 0.3, 0.18, 'triangle', 0.17); }, win: () => { [523, 659, 784, 1047, 784, 1047, 1319].forEach((f, i) => tone(f, f, 0.2, 0.17, 'triangle', i * 0.1)); hiss(1500, 0.5, 1, 0.1, 0.2); } };
const buzz = n => { if (!demoRun && navigator.vibrate && (!navigator.userActivation || navigator.userActivation.hasBeenActive)) try { navigator.vibrate(n); } catch (e) {} };
function events() {
  for (const e of ev.splice(0)) { const q = demoRun; if (e.k === 'ostep') { if (!q) SE.ostep(e.d); } else if (e.k === 'step') { if (!q) SE.step(e.run); } else if (e.k === 'num') { if (!q) SE.num(); } else if (e.k === 'go') { if (!q) { SE.go(); banner(G.role ? 'もういいよー！' : 'もういいかい！', G.role ? '気になる 所を タップ' : 'オニが さがしはじめた'); } }
    else if (e.k === 'alert') SE.alert(); else if (e.k === 'nut') { SE.nut(); pop('コロン', e.x, 0.6, e.z, '#ffe45c', 20); } else if (e.k === 'throw') SE.throw(); else if (e.k === 'puha') { SE.puha(); pop('ぷはっ！', G.P.x, 1.4, G.P.z, '#ff9d8a', 24); }
    else if (e.k === 'miss') { pop('セーフ！', G.P.x, 1.5, G.P.z, '#a8ffcf', 30, 1.4); burst(G.P.x, 1, G.P.z, 14, ['#a8ffcf', '#fff']); SE.giggle(); }
    else if (e.k === 'hid') { if (!G.role) pop(e.s.name, e.s.x, 1.3, e.s.z, '#fff', 17, 1.2); if (!G.role && G.phase === 'play' && G.checked[e.s.i] !== undefined) G.moved++; }
    else if (e.k === 'giggle') { if (!q) SE.giggle(); pop('くすくす', e.x, 0.7, e.z, '#ffb8d4', 18, 1.5); } else if (e.k === 'sway') { SE.sway(); pop('ゆら…', e.s.x, 1.2, e.s.z, '#e6f4c8', 14, 0.9); } else if (e.k === 'kstep') { if (!q) SE.step(false); }
    else if (e.k === 'kid') { SE.found(); buzz(30); flash = RM ? 0 : 0.7; cs.sh = 0.6; pop(CHAR['k' + e.h.id].name + ' みっけ！', e.h.x, 1.6, e.h.z, '#ffe45c', 28, 1.6); burst(e.h.x, 1, e.h.z, 30, ['#ffe45c', '#ff9d5c', '#fff', '#b8f0c0'], 3.6); hudKids(); }
    else if (e.k === 'empty') { SE.empty(); if (!pops.some(p => p.s.includes('みっけ'))) pop(['いないなあ', 'ここじゃない', 'からっぽ'][Math.floor(Math.random() * 3)], e.s.x, 1.1, e.s.z, '#e6dcff', 19); }
    else if (e.k === 'found') { if (q) { demoEnd = 2.8; continue; } SE.found(); buzz([40, 60, 40]); flash = RM ? 0 : 1; cs.sh = 1.2; burst(G.P.x, 1.1, G.P.z, 30, ['#ffe45c', '#ff9d5c', '#fff'], 3.4); pop('！', G.P.x, 1.75, G.P.z, '#ff5a3c', 44, 1); setTimeout(() => SE.caught(), 500); ended(); }
    else if (e.k === 'end') { if (q) { demoEnd = 2.8; continue; } if (G.over === 'win') { SE.win(); const p = G.role ? G.O : G.P; burst(p.x, 1.4, p.z, 60, ['#ffe45c', '#ff9d5c', '#fff', '#a8ffcf', '#ffb8d4'], 5); banner(G.role ? 'ぜんいん みっけ！' : 'かくれきった！', G.role ? 'のこり ' + Math.ceil(G.left) + '秒' : 'オニが こうさん'); } else { SE.caught(); banner('じかんぎれ', 'のこりは ここに いたよ'); } ended(); } }
}
let bT = 0; function banner(a, b) { const el = $('kkBan'); el.innerHTML = '<b></b><i></i>'; el.firstChild.textContent = a; el.lastChild.textContent = b; el.classList.remove('on'); void el.offsetWidth; el.classList.add('on'); }
// ================= 画面のまわり =================
let demoRun = true, demoEnd = 0, paused = false, vis = true, now = 0, bot = null, endT = 0; const OPT = Object.assign({ role: 0, lv: 0, pi: 0 }, store.get('opt', {})); OPT.lv = clamp(OPT.lv | 0, 0, 2); OPT.pi = clamp(OPT.pi | 0, 0, PLACES.length - 1);
const memOf = pi => store.get('mem', {})[PLACES[pi].id] || {}, bkey = (r, l, p) => 'best:' + r + l + p;
let seedN = (Date.now() / 1000 | 0) % 100000;
function start(role, seed) { if (snd) audio(); OPT.role = role; store.set('opt', OPT); pops.length = bits.length = ev.length = 0; demoRun = false; bot = null; paused = false; clearTimeout(endT); newGame(role, OPT.lv, OPT.pi, seed || ++seedN, memOf(OPT.pi)); sync(); $('kkStart').hidden = $('kkEnd').hidden = true; $('kkHud').hidden = $('kkQuit').hidden = false; wrap.classList.add('playing'); $('kkBarH').hidden = !!role; $('kkBarS').hidden = !role; $('kkBarD').hidden = true; chips(); $('kkPause').textContent = '⏸'; $('kkPause').setAttribute('aria-pressed', false); hudKids(); uiRun(); if (!role) banner('かくれよう！', '緑の しるしを タップ'); const r = wrap.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight - 80) window.scrollTo({ top: scrollY + r.top - 74, behavior: RM ? 'auto' : 'smooth' }); }
function demo() { demoRun = true; pops.length = bits.length = ev.length = 0; newGame(0, 0, OPT.pi, ++seedN, {}); G.count = 2.6; const c = G.w.spots.slice().sort((a, b) => G.w.f0[freeCell(G.w, b.ax, b.az)] - G.w.f0[freeCell(G.w, a.ax, a.az)])[2]; G.P.x = c.ax; G.P.z = c.az; bot = mkBot('good'); sync(); $('kkStart').hidden = false; $('kkEnd').hidden = true; $('kkHud').hidden = $('kkQuit').hidden = true; $('kkKids').innerHTML = ''; wrap.classList.remove('playing'); $('kkBarH').hidden = $('kkBarS').hidden = true; $('kkBarD').hidden = false; chips(); }
function hudKids() { if (!G.role) { $('kkKids').innerHTML = ''; return; } $('kkKids').innerHTML = G.H.map(h => `<i class="${h.found ? 'on' : ''}" style="--c:#${CHAR['k' + h.id].c.toString(16).padStart(6, '0')}">${h.found ? CHAR['k' + h.id].name : '？'}</i>`).join(''); }
let hk = '';
function hud() { const t = G.phase === 'count' ? Math.max(1, Math.ceil(G.count)) + '秒' : Math.ceil(G.left) + '秒', k = t + G.nuts + G.aim + (G.P.run ? 1 : 0) + Math.round(bpm / 4) + G.phase; if (k !== hk) { hk = k; $('kkT').textContent = t; $('kkB').textContent = Math.round(bpm); $('kkNutN').textContent = '×' + G.nuts; $('kkNut').classList.toggle('aim', G.aim); $('kkNut').disabled = G.nuts <= 0; $('kkNutS').textContent = G.aim ? '床を タップ' : 'オニを さそう'; } const b = $('kkHold'); b.style.setProperty('--br', (G.br / K.BR * 100).toFixed(1) + '%'); b.classList.toggle('on', G.hold); b.classList.toggle('lock', G.lock > 0); b.classList.toggle('cue', !G.role && G.phase === 'play' && !G.hold && G.lock <= 0 && G.danger > 0.42 && G.P.spot >= 0); $('kkHeart').style.transform = `scale(${1 + 0.28 * beatK * clamp(G.danger + 0.3, 0, 1)})`; }
function uiRun() { const r = G.P.run; $('kkRun').classList.toggle('on', r); $('kkRunT').textContent = r ? 'はしる' : 'そっと'; $('kkRunS').textContent = r ? '音が 大きい' : 'おそい・静か'; }
function ended() {
  const w = G.over === 'win', key = bkey(G.role, G.lv, G.pi), old = store.get(key, 0), rec = G.pts > old; if (rec) store.set(key, G.pts); if (!G.role) { const all = store.get('mem', {}), id = PLACES[G.pi].id, m = all[id] || {}; for (const k in m) { m[k] = +(m[k] * 0.6).toFixed(2); if (m[k] < 0.2) delete m[k]; } const s = G.P.spot >= 0 ? G.w.spots[G.P.spot].k : null; if (s) m[s] = Math.min(3, (m[s] || 0) + 1); all[id] = m; store.set('mem', all); } const wk = 'win:' + G.role + G.lv; if (w) store.set(wk, store.get(wk, 0) + 1);
  const g0 = G; endT = setTimeout(() => { if (demoRun || G !== g0) return; $('kkEnd').hidden = false; $('kkHud').hidden = true; $('kkKids').innerHTML = ''; wrap.classList.remove('playing'); $('kkBarH').hidden = $('kkBarS').hidden = true; $('kkBarD').hidden = false; $('kkEt').textContent = G.role ? (w ? 'ぜんいん みっけ！' : G.H.filter(h => h.found).length + '人 みっけ') : w ? 'かくれきった！' : 'みーつかった！'; $('kkEt').className = w ? 'w' : 'l'; $('kkEp').innerHTML = `<b>${G.pts}</b>点 ${rec && old ? '<em>自己ベスト！</em>' : rec ? '<em>はじめての きろく</em>' : `<small>ベスト ${old}点</small>`}`;
    const c = (a, b, u) => `<div><span>${a}</span><b>${b}<i>${u}</i></b></div>`, sv = G.L.time - G.left; $('kkEs').innerHTML = G.role ? c('見つけた', G.H.filter(h => h.found).length, '/' + G.H.length + '人') + c('はずれ', G.stats.wrong, '回') + c(w ? 'のこり' : '時間', w ? Math.ceil(G.left) : G.L.stime, '秒') : c('かくれた', sv.toFixed(0), '秒') + c('いちばん近い', G.near.toFixed(1), 'm') + c('どきどき', G.doki.toFixed(0), '点'); // どきどき＝オニが2.4mより近くにいた秒数＋のぞかれてセーフ2点
    const sn = G.P.spot >= 0 ? G.w.spots[G.P.spot].k : ''; $('kkEm').textContent = G.role ? (w ? 'しるし（くすくす笑い・ゆれ・足あと）を 先に見ると、もっと 早くなるよ。' : 'あてずっぽうより、足あと・ゆれ・くすくす笑いを 追うと 早いよ。') : w ? (sn && G.lv ? 'オニは「' + G.w.spots[G.P.spot].name + '」を おぼえたよ。つぎは べつの場所が いいかも。' : asp > 1.05 ? '赤い線が、オニの 歩いた道。どこを 見落としたかな？' : 'オニが 見落とした 場所を、うまく えらべたね。べつの場所でも ためしてみよう。') : G.why === 'see' ? 'オニの 視線（明かり）に 入ったよ。家具の うらへ まわると、明かりは とどかない。' : G.why === 'breath' ? 'のぞかれた時に いきの音が きこえた。心ぞうが 速くなったら「息をひそめる」を おしつづけよう。' : 'じっくり のぞかれた…！ 近づく前に、どんぐりで よそへ さそう手が あるよ。';
    $('kkUp').hidden = !w || G.lv === 2; $('kkUp').textContent = '「' + LV[Math.min(2, G.lv + 1)].name + '」に ちょうせん'; $('kkSwap').textContent = G.role ? 'こんどは かくれる' : 'こんどは オニ（さがす）'; }, G.role ? 2300 : 3600); }
const shareText = () => { const g = G && !demoRun && G.phase === 'end' ? G : null; return g ? (g.role ? `かくれんぼで ${g.H.filter(h => h.found).length}/${g.H.length}人 見つけた！ ${g.pts}点` : g.over === 'win' ? `かくれんぼで ${g.L.time}秒 かくれきった！ オニは ${g.near.toFixed(1)}m まで来ていた… ${g.pts}点` : `かくれんぼで ${(g.L.time - g.left).toFixed(0)}秒で みつかった！ ${g.pts}点`) + `（${PLACES[g.pi].short}・${g.L.name}）` : 'オニの視線と足音を読む かくれんぼ。どこに かくれると 見つかりにくい？'; };
function chips() { document.querySelectorAll('[data-lv]').forEach(b => { const on = +b.dataset.lv === OPT.lv; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-pi]').forEach(b => { const on = +b.dataset.pi === OPT.pi; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); const a = store.get(bkey(0, OPT.lv, OPT.pi), 0), b = store.get(bkey(1, OPT.lv, OPT.pi), 0); $('kkB0').textContent = a ? 'ベスト ' + a + '点' : 'オニから にげきろう'; $('kkB1').textContent = b ? 'ベスト ' + b + '点' : LV[OPT.lv].kids + '人を みつけよう'; }
document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { OPT.lv = +b.dataset.lv; store.set('opt', OPT); SE.tap(); chips(); })); document.querySelectorAll('[data-pi]').forEach(b => b.addEventListener('click', () => { const o = OPT.pi; OPT.pi = +b.dataset.pi; store.set('opt', OPT); SE.tap(); if (demoRun && o !== OPT.pi) demo(); chips(); }));
$('kkGo0').addEventListener('click', () => start(0)); $('kkGo1').addEventListener('click', () => start(1)); $('kkAg').addEventListener('click', () => start(G.role)); $('kkSwap').addEventListener('click', () => start(1 - G.role)); $('kkUp').addEventListener('click', () => { OPT.lv = Math.min(2, G.lv + 1); start(G.role); }); $('kkQuit').addEventListener('click', demo); $('kkQuit2').addEventListener('click', demo);
$('kkSnd').addEventListener('click', () => { snd = !snd; if (snd) { audio(); SE.tap(); } $('kkSnd').textContent = snd ? '🔊' : '🔇'; $('kkSnd').setAttribute('aria-pressed', snd); $('kkSnd').setAttribute('aria-label', snd ? '音をけす' : '音をだす'); }); $('kkPause').addEventListener('click', () => { paused = !paused; $('kkPause').textContent = paused ? '▶' : '⏸'; $('kkPause').setAttribute('aria-pressed', paused); });
// 指・マウス
const ray = new THREE.Raycaster(), v2 = new THREE.Vector2(), flr = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), hitP = new THREE.Vector3();
cv.addEventListener('click', e => { if (demoRun || paused || G.phase === 'end') return; const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; v2.set(x / r.width * 2 - 1, 1 - y / r.height * 2); ray.setFromCamera(v2, cam); if (!ray.ray.intersectPlane(flr, hitP)) return; if (G.aim) { nut(hitP.x, hitP.z); return; } let b = -1, m = 34; for (const s of G.w.spots) { const c = proj(s.x, s.soft ? 0.95 : 0.35, s.z), c2 = proj(s.x, 0.1, s.z), d = Math.min(hyp(c.x - x, c.y - y), hyp(c2.x - x, c2.y - y) + 6); if (d < m) { m = d; b = s.i; } } SE.tap(); if (G.role) { if (G.phase !== 'play') return; if (b >= 0) peekAt(b); else if (G.O.st !== 'peek') { G.O.tgt = -1; goXZ(G.O, hitP.x, hitP.z); G.O.goal = null; } } else if (b >= 0) goSpot(G.P, b); else goXZ(G.P, hitP.x, hitP.z); ring(b >= 0 ? G.w.spots[b].x : hitP.x, b >= 0 ? G.w.spots[b].z : hitP.z, 0.5, 'step'); });
const hb = $('kkHold'), holdOn = e => { if (e.cancelable) e.preventDefault(); if (G.phase === 'play' && !demoRun && G.lock <= 0 && !paused) G.hold = true; if (e.pointerId !== undefined) try { hb.setPointerCapture(e.pointerId); } catch (x) {} }, holdOff = () => { if (!demoRun) G.hold = false; }; hb.addEventListener('pointerdown', holdOn); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) hb.addEventListener(k, holdOff); hb.addEventListener('contextmenu', e => e.preventDefault());
const aimT = () => { if (G.phase === 'play' && !G.role && G.nuts > 0 && !G.nutF) G.aim = !G.aim; }, runT = () => { G.P.run = !G.P.run; uiRun(); SE.tap(); }; $('kkNut').addEventListener('click', aimT); $('kkRun').addEventListener('click', runT);
const keys = {}, KM = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1], KeyA: [-1, 0], KeyD: [1, 0], KeyW: [0, -1], KeyS: [0, 1] }; const stickNow = () => { let x = 0, z = 0; for (const k in KM) if (keys[k]) { x += KM[k][0]; z += KM[k][1]; } const m = hyp(x, z); return m ? { x: x / m, z: z / m } : null; };
document.addEventListener('keydown', e => { if (demoRun || !vis || G.phase === 'end' || e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA|SUMMARY/.test(e.target.tagName)) return; const c = e.code; if (KM[c]) { e.preventDefault(); keys[c] = true; } else if (c === 'Space') { e.preventDefault(); if (G.role) { if (!e.repeat && G.phase === 'play') { let b = -1, m = 1.7; for (const s of G.w.spots) { const d = hyp(s.x - G.O.x, s.z - G.O.z); if (d < m) { m = d; b = s.i; } } if (b >= 0) peekAt(b); } } else if (G.phase === 'play' && G.lock <= 0) G.hold = true; } else if (e.repeat) return; else if (c === 'KeyE' && !G.role) { let b = -1, m = 1.4; for (const s of G.w.spots) { const d = hyp(s.x - G.P.x, s.z - G.P.z); if (d < m) { m = d; b = s.i; } } if (b >= 0) goSpot(G.P, b); } else if (c === 'KeyF') aimT(); else if ((c === 'ShiftLeft' || c === 'ShiftRight') && !G.role) runT(); });
document.addEventListener('keyup', e => { if (KM[e.code]) keys[e.code] = false; if (e.code === 'Space') holdOff(); }); addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
$('shareBtn').addEventListener('click', () => { const u = location.origin + location.pathname; window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '｜かくれんぼ シミュレーター\n') + '&url=' + encodeURIComponent(u) + '&hashtags=' + encodeURIComponent('シミュラボ'), '_blank', 'noopener'); });
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + '｜かくれんぼ シミュレーター\n' + location.origin + location.pathname); flashMsg('コピーしました'); } catch (e) { flashMsg('コピーできませんでした'); } });
// ================= くりかえし =================
function size() { const r = wrap.getBoundingClientRect(); if (!r.width) return; W = r.width; Hh = r.height; asp = W / Hh; const d = Math.min(devicePixelRatio || 1, 2); R3.setPixelRatio(d); R3.setSize(W, Hh, false); ov.width = W * d; ov.height = Hh * d; octx.setTransform(d, 0, 0, d, 0, 0); }
new ResizeObserver(size).observe(wrap); new IntersectionObserver(e => { vis = e[0].isIntersecting; }, { threshold: 0.02 }).observe(wrap);
let last = 0, fr = 0, cost = 0, acc = 0;
function frame(t) { requestAnimationFrame(frame); const dt = Math.min(0.05, (t - last) / 1000 || 0.016); last = t; if (!vis || document.hidden) return; const c0 = performance.now(); if (!paused) { now += dt; if (demoRun && demoEnd > 0) { demoEnd -= dt; if (demoEnd <= 0) demo(); } if (bot) bot(dt); const st = demoRun ? null : stickNow(); tick(dt, st); events(); }
  drawActors(paused ? 0.0001 : dt); sight(dt); camera(dt); if (fr++ % 2 === 0) R3.shadowMap.needsUpdate = true; R3.render(scene, cam); overlay(paused ? 0 : dt); if (!demoRun) hud(); cost = lerp(cost, performance.now() - c0, 0.05); }
// ================= 実験：色の地図 =================
const LBc = $('kkLab'), LG = LBc.getContext('2d'), ST = ['近い所から', 'すみから', 'でたらめ']; let LAB = null, labPi = 0, labSt = 0, labSeed = 3, labSel = -1, labOn = false, labW = 0, labH = 0, labCost = 0, labR = seeded(77), walkT = 0;
const RAMP = [[0, 255, 236, 190], [0.25, 247, 178, 103], [0.5, 214, 98, 90], [0.75, 116, 52, 112], [1, 38, 24, 74]];
const heat = v => { v = clamp(v, 0, 1); let i = 0; while (i < 3 && v > RAMP[i + 1][0]) i++; const a = RAMP[i], b = RAMP[i + 1], t = (v - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(k => Math.round(lerp(a[k], b[k], t))); };
const LTOP = 80;
function labStart() { LAB = labNew(makeWorld(labPi, labSeed)); labR = seeded(labSeed * 7 + 1); labSel = -1; labTable(); }
function labStep(ms) { if (!LAB) return; const t = performance.now(); if (LAB.row < LN) { labPrep(LAB, ms); return; } let any = false; while (performance.now() - t < ms) { const o = [labSt, (labSt + 1) % 3, (labSt + 2) % 3]; const k = LAB.res[labSt].n < 60 ? labSt : o.reduce((a, b) => LAB.res[b].n < LAB.res[a].n ? b : a); if (LAB.res[k].n >= PC.LAB.N) break; labRun(LAB, k, labR); any = true; } if (any) { labDirty = true; if ((labTb = (labTb || 0) + 1) % 12 === 0 || LAB.res.every(r => r.n >= PC.LAB.N)) labTable(); } }
let labDirty = true, labTb = 0;
function labDraw() {
  const g = LG, R = LAB.res[labSt], w = LAB.w, s = labW / RW, y0 = 0; g.setTransform(1, 0, 0, 1, 0, 0); const d = LBc.width / labW; g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = '#efe6d6'; g.fillRect(0, 0, labW, labH);
  if (LAB.row < LN) { g.fillStyle = '#5a4a6a'; g.font = `800 15px ${FONT}`; g.textAlign = 'center'; g.fillText('どこから どこが 見えるか 計算中… ' + Math.round(LAB.row / LN * 100) + '%', labW / 2, labH / 2); return; }
  if (R.n) { const im = document.createElement('canvas'); im.width = LX; im.height = LZ; const q = im.getContext('2d'), D = q.createImageData(LX, LZ); for (let c = 0; c < LN; c++) { const h = heat(R.sum[c] / R.n / LTOP); D.data[c * 4] = h[0]; D.data[c * 4 + 1] = h[1]; D.data[c * 4 + 2] = h[2]; D.data[c * 4 + 3] = 255; } q.putImageData(D, 0, 0); g.imageSmoothingEnabled = true; g.drawImage(im, 0, 0, LX, LZ, 0, 0, RW * s, RD * s); }
  if (R.last && walkT > 0) { const n = R.last.length, m = Math.max(2, Math.ceil(n * Math.min(1, walkT))); g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 2.5; g.setLineDash([2, 6]); g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); for (let i = 0; i < m; i++) { const p = R.last[i]; i ? g.lineTo(p[0] * s, p[1] * s) : g.moveTo(p[0] * s, p[1] * s); } g.stroke(); g.setLineDash([]); }
  for (const p of w.props) { const t = T[p.k]; if (t.flat) continue; const a = aabb(p, [-t.w / 2, t.w / 2, 0, 1, -t.d / 2, t.d / 2]), x = a.x0 * s, y = a.z0 * s, A = Math.max(4, (a.x1 - a.x0) * s), B = Math.max(4, (a.z1 - a.z0) * s); g.fillStyle = 'rgba(40,20,40,.3)'; g.beginPath(); g.roundRect(x + 2, y + 3, A, B, 4); g.fill(); g.fillStyle = t.s && t.s[0][4] ? '#cfe0c0' : '#e2c9a4'; g.strokeStyle = '#4a2c22'; g.lineWidth = 1.6; g.beginPath(); g.roundRect(x, y, A, B, 4); g.fill(); g.stroke(); }
  g.fillStyle = '#4a2c22'; for (const q of w.walls) { const a = Math.max(3.5, (q.x1 - q.x0) * s), b = Math.max(3.5, (q.z1 - q.z0) * s); g.fillRect(clamp(q.x0 * s, 0, labW - 3.5), clamp(q.z0 * s, 0, labH - 3.5), a, b); }
  { const x = w.home.x * s, y = w.home.z * s; g.fillStyle = '#c93a4b'; g.strokeStyle = '#fff'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 11, 0, TAU); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.font = `900 10px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('オニ', x, y + 0.5); }
  if (R.n) { const m = w.spots.map(q => labMean(R, q.i)), b = m.indexOf(Math.max(...m)); w.spots.forEach(q => { const x = clamp(q.x * s, 17, labW - 17), y = clamp(q.z * s, 17, labH - 17), h = heat(m[q.i] / LTOP), r = q.i === b ? 17 : 14.5; g.fillStyle = `rgb(${h})`; g.strokeStyle = q.i === labSel ? '#1f9d8a' : q.i === b ? '#ffe45c' : '#fff'; g.lineWidth = q.i === b || q.i === labSel ? 4 : 2; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); g.stroke(); g.fillStyle = m[q.i] / LTOP > 0.34 ? '#fff' : '#3a1c30'; g.font = `900 ${q.i === b ? 14 : 12.5}px ${FONT}`; g.fillText(Math.round(m[q.i]), x, y + 0.5); if (q.i === b) { g.font = `900 11px ${FONT}`; const ty = y > 44 ? y - 26 : y + 27; g.strokeStyle = '#3a1c30'; g.lineWidth = 4; g.lineJoin = 'round'; const tx = clamp(x, 42, labW - 42); g.strokeText('いちばん長い', tx, ty); g.fillStyle = '#ffe45c'; g.fillText('いちばん長い', tx, ty); } }); }
}
function labTable() { const w = LAB.w; const rows = LAB.res.map((R, i) => { if (!R.n) return `<tr><th>${ST[i]}</th><td colspan="3">計算中…</td></tr>`; const m = w.spots.map(q => labMean(R, q.i)), b = m.indexOf(Math.max(...m)), a = m.reduce((x, y) => x + y, 0) / m.length, v = labSel >= 0 ? labSel : b; return `<tr class="${i === labSt ? 'on' : ''}"><th>${ST[i]}</th><td>${labSel >= 0 ? '' : w.spots[b].name}<b>${m[v].toFixed(0)}秒</b></td><td>${a.toFixed(0)}秒</td><td>${R.n}回</td></tr>`; }).join(''); $('kkLt').innerHTML = `<thead><tr><th>さがし方</th><th>${labSel >= 0 ? w.spots[labSel].name : 'いちばん長い所'}</th><th>平均</th><th>計算</th></tr></thead><tbody>${rows}</tbody>`; const R = LAB.res[labSt]; $('kkLn').textContent = R.n; if (R.n >= 60) { const bs = LAB.res.map(r => { const m = w.spots.map(q => labMean(r, q.i)); return m.indexOf(Math.max(...m)); }), av = LAB.res.map(r => w.spots.reduce((a, q) => a + labMean(r, q.i), 0) / w.spots.length); $('kkLm').textContent = LAB.res.every(r => r.n >= 60) ? (bs[0] !== bs[1] ? `「近い所から」のオニには ${w.spots[bs[0]].name}、「すみから」のオニには ${w.spots[bs[1]].name}。さがし方が かわると、いい場所も かわった！` : `この部屋では、「近い所から」でも「すみから」でも ${w.spots[bs[0]].name} が いちばん。家具を かえると どうなる？`) + ` 「でたらめ」は 同じ所を 何度も見るので、平均${av[2].toFixed(0)}秒も かかった。` : ''; } else $('kkLm').textContent = ''; }
document.querySelectorAll('[data-st]').forEach(b => b.addEventListener('click', () => { labSt = +b.dataset.st; walkT = 0; labUi(); labTable(); labDirty = true; })); document.querySelectorAll('[data-lp]').forEach(b => b.addEventListener('click', () => { labPi = +b.dataset.lp; labUi(); labStart(); })); $('kkLs').addEventListener('click', () => { labSeed++; labStart(); });
function labUi() { document.querySelectorAll('[data-st]').forEach(b => { const o = +b.dataset.st === labSt; b.classList.toggle('on', o); b.setAttribute('aria-pressed', o); }); document.querySelectorAll('[data-lp]').forEach(b => { const o = +b.dataset.lp === labPi; b.classList.toggle('on', o); b.setAttribute('aria-pressed', o); }); }
LBc.addEventListener('click', e => { if (!LAB || LAB.row < LN) return; const r = LBc.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * RW, z = (e.clientY - r.top) / r.height * RD; let b = -1, m = 0.9; for (const s of LAB.w.spots) { const d = hyp(s.x - x, s.z - z); if (d < m) { m = d; b = s.i; } } labSel = b === labSel ? -1 : b; labTable(); labDirty = true; });
function labSize() { const w = LBc.clientWidth; if (!w) return; labW = w; labH = w * RD / RW; const d = Math.min(devicePixelRatio || 1, 2); LBc.width = Math.round(w * d); LBc.height = Math.round(labH * d); labDirty = true; if (LAB) labDraw(); }
new ResizeObserver(labSize).observe(LBc); new IntersectionObserver(e => { labOn = e[0].isIntersecting; if (labOn && !LAB) { labSize(); labStart(); } }, { threshold: 0.05 }).observe(LBc);
function labFrame(t) { requestAnimationFrame(labFrame); if (!labOn || !LAB || document.hidden) return; const c = performance.now(); labStep(7); const w0 = walkT; walkT = Math.min(1.6, walkT + 0.006); if (walkT >= 1.6 && LAB.res[labSt].n < PC.LAB.N) walkT = 0; if (labDirty || LAB.row < LN || w0 !== walkT) { labDraw(); labDirty = false; } labCost = lerp(labCost, performance.now() - c, 0.1); }
labUi(); requestAnimationFrame(labFrame);
$('kkLoad').remove(); size(); demo(); requestAnimationFrame(frame);
window.__t = { get G() { return G; }, get LAB() { return LAB; }, K, LV, PLACES, auto, makeWorld, segClear, labMean, cost: () => ({ frame: +cost.toFixed(2), lab: +labCost.toFixed(2), calls: R3.info.render.calls, tris: R3.info.render.triangles }), info: () => ({ role: G.role, phase: G.phase, left: +G.left.toFixed(1), over: G.over, why: G.why, pts: G.pts, spot: G.P.spot, exp: +G.exp.toFixed(2), near: +G.near.toFixed(2), st: G.O.st, found: G.H.filter(h => h.found).length, demo: demoRun }), spotXY: i => { const s = G.w.spots[i], c = proj(s.x, s.soft ? 0.95 : 0.35, s.z), r = cv.getBoundingClientRect(); return [r.left + c.x, r.top + c.y]; }, bot: k => { bot = mkBot(k); }, start: (r, l, p, s) => { OPT.lv = l; OPT.pi = p; start(r, s); } };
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
    js = JS.replace("__PC__", json.dumps(PC, ensure_ascii=False))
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
    <p class="kk-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="kk-note" style="margin:0 2px 18px">{esc(NOTE)}</p>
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

<script type="module">{js}</script>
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
