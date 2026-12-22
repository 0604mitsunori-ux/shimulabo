# -*- coding: utf-8 -*-
"""スライム牧場 シミュレーター（2026-12-22・リクエスト「スライム牧場」）
   sims/slime-bokujou/index.html を書き出す（冪等）。 使い方: python -X utf8 scripts/gen_slime_bokujou.py
   ・SOFT  = やわらかい体（20この点・形をもどすばね・となりのばね・中の圧力・ねばり）。牧場も、落とす実験も、同じ計算
   ・GENE  = 5組の遺伝子（赤い色・青い色・もよう・はずみ・芽）。1組につき、親から1つずつ。組どうしは独立
   ・DRAW  = 光の透け・ふちの輝き・色のついた影 / FARM = 牧場と頼まれごと / LAB = 100ぴきの実験と、落とす実験
   生きもの「つゆのこ」と遺伝子・かたさの数字は、このページで決めた設定（めやす）。遺伝の用語と決まりは REFS で確かめたもの。
   やわらかい物体そのものの実験は sims/purupuru-jelly、エンドウの交配の授業用は sims/mendel-iden の役目。"""
import html as H, io, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "slime-bokujou"
NAME = "スライム牧場 シミュレーター"
CAT = "あそぶ・実験"
REQ = "スライム牧場"   # 読者のリクエスト（原文のまま）
TITLE = "スライム牧場 シミュレーター｜ぷるぷるの生きものを育てて、かけ合わせて、図かん32種をうめる無料ゲーム｜遺伝の3:1・9:3:3:1の実験つき｜シミュラボ"
DESC = ("草の露から生まれた、ぷるぷるの生きもの「つゆのこ」を育てる無料の牧場シミュレーター。つつく・なでる・持ち上げると、のびて、つぶれて、ふるえます。"
        "2ひきを会わせると、色・もよう・はずみ方が遺伝のきまりで子に伝わり、頼まれた子に会うには、かけ合わせの工夫が必要。"
        "100ぴき生まれさせて3:1や9:3:3:1に近づくようすを見る実験と、体のかたさ・ねばりを変えて落とす実験もできます。")
OG_T = "スライム牧場\nぷるぷるの子に会いにいこう"
OG_D = "つつくと、ふるえる。2ひきを会わせると、色やはずみ方が遺伝のきまりで子に伝わる。はずむ空色の子に会うには、だれとだれ？"
H1 = "スライム牧場<br>シミュレーター"
LEAD = ("草の露から生まれた、ぷるぷるの生きもの「つゆのこ」の牧場です。つついて、持ち上げて、2ひきを会わせてみましょう。"
        "色やはずみ方は、遺伝のきまりで子に伝わります。")
NOTE = (f"このシミュレーターは、「{REQ}」というリクエストにこたえて作りました。<b>放っておいても、弱ったり、いなくなったりしません。</b>"
        "生きものも遺伝子も、このページで考えた架空のものです。伝わり方のきまりだけは、本物のメンデルの法則を使っています。牧場は、この端末の中に保存されます。")

FAQ = [
    ("どうやって遊びますか？",
     "つゆのこを指でおすと、ふるえます。つまんで持ち上げて、ほかの子のとなりにおろすと、草に露がついて、子が3びき生まれます。上の「頼まれごと」に書かれた子が生まれたら、せいこうです。"),
    ("放っておくと、死んでしまいますか？",
     "死にません。おなかがすいて弱ることも、いなくなることもありません。好きなときに来て、好きなときにやめられます。"),
    ("両親にない色の子が生まれるのは、なぜですか？",
     "すみれ色の親が、「赤い色をつくらない」「青い色をつくらない」遺伝子を、かくして持っていることがあるからです。両方の親から、その遺伝子ばかりを受けつぐと、とうめいの子が生まれます。"),
    ("はずむ子が、なかなか生まれません。",
     "「はずむ」は潜性の形質です。両方の親から、はずむ遺伝子を1つずつもらったときだけ、現れます。はずむ子どうしを会わせると、子はみんな、はずむ子になります。"),
    ("えさや気温で変わった色は、子に伝わりますか？",
     "伝わりません。えさの色や、気温によるかたさは、育つ環境で変わったものです。遺伝子は変わっていないので、子には伝わらない設定です。"),
    ("優性・劣性と、顕性・潜性は、ちがうものですか？",
     "同じことを表す言葉です。日本遺伝学会は2017年に、「優性」を「顕性」、「劣性」を「潜性」に改める提案を出しました。すぐれている・おとっている、という意味に受けとられやすかったためです。"),
    ("3：1のはずなのに、ちがう数になります。",
     "こわれていません。3：1は「たくさん生まれたときに近づく比」です。4ひきだけなら、4：0になることも、2：2になることもあります。実験で100ぴきずつふやして、たしかめてみましょう。"),
    ("牧場のデータは、どこに保存されますか？",
     "お使いの端末のブラウザの中だけです。外には送りません。ブラウザのデータを消すと、牧場も消えます。"),
]
REL = [("purupuru-jelly", "🍮", "ぷるぷるゼリー（やわらかい物体）"), ("mendel-iden", "🌱", "メンデルの交配実験（授業用）"),
       ("iden-fudou", "🧬", "遺伝的浮動のシミュレーター"), ("dna", "🔬", "DNA"),
       ("kakuritsu-keisan", "🎲", "確率の計算"), ("bane-nobi", "🪝", "ばねののび"), ("trampoline-jump", "🤸", "トランポリン")]
QUIZ = [
    ("問1　はずむ子（潜性）どうしを会わせました。子は、どうなる？", "<b>みんな、はずむ子</b>。はずむ子は、はずむ遺伝子しか持っていないからです。"),
    ("問2　もも色と空色の純系どうしの子は、何色？", "<b>みんな、すみれ色</b>。赤い色と青い色の遺伝子を、1つずつもらうからです。"),
    ("問3　すみれ色どうしから、とうめいの子が生まれた。親について分かることは？", "<b>どちらの親も、「赤なし」「青なし」の遺伝子をかくして持っている</b>。子は、両方の親から1つずつ受けつぐからです。"),
    ("問4　てんてん：しまが 3：1 になるはずの組で、4ひき生まれたら、4ひきとも てんてん。まちがい？", f"<b>まちがいではありません</b>。0.75を4回かけると約{0.75**4*100:.0f}％。3回に1回ほど起きます。"),
]


def a(url): return f'<a href="{url}" target="_blank" rel="noopener">{url}</a>'


REFS = [
    "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」（令和3年8月一部改訂）　遺伝の規則性と遺伝子：分離の法則を扱うこと、交配のモデル実験で「試行回数と得られる結果との関係に気付かせ」ること。" + a("https://www.mext.go.jp/content/20260730-mxt_kyoiku01-100002608_05.pdf"),
    "日本遺伝学会「遺伝学用語改訂について」（2017年9月11日）　dominant＝顕性、recessive＝潜性。" + a("https://gsj3.org/wordpress/wp-content/themes/gsj3/assets/docs/pdf/revisionterm_20170911.pdf"),
    "京都大学オープンコースウェア「遺伝学」講義資料（2013年）　2組の形質の交配で9：3：3：1になること、独立の法則。" + a("https://ocw.kyoto-u.ac.jp/wp-content/uploads/2021/04/2013_idengaku_03.pdf"),
    "Gregor Mendel (1865) Experiments in Plant Hybridization（英訳・MendelWeb）　エンドウの種子の数。" + a("http://www.mendelweb.org/Mendel.plain.html"),
    "M. Müller, B. Heidelberger, M. Hennix, J. Ratcliff「Position Based Dynamics」（やわらかい物体と、中の圧力の計算の考え方の参考）" + a("https://diglib.eg.org/items/deb0a7a1-2ddf-496f-889a-fe0df1feeb73"),
]

VIO, PIN, SKY, CLR = "#9b7be0", "#f58aa8", "#58b6ea", "#dff0e6"


def cell(bg, t, dark=False): return f'<td style="background:{bg};color:{"#fff" if dark else "#1d2b26"};text-align:center;font-weight:700">{t}</td>'


def punnett1():
    return ('<div class="tbl-scroll"><table class="sb-tbl"><tr><th>親1＼親2</th><th>●（てんてん）</th><th>○（しま）</th></tr>'
            f'<tr><th>●（てんてん）</th>{cell("#ffe6a3","●●<br>てんてん")}{cell("#ffe6a3","●○<br>てんてん")}</tr>'
            f'<tr><th>○（しま）</th>{cell("#ffe6a3","○●<br>てんてん")}{cell("#cfe3da","○○<br>しま")}</tr></table></div>')


def punnett2():
    gam = [(1, 1), (1, 0), (0, 1), (0, 0)]
    nm = lambda r, b: ("赤●" if r else "赤○") + "青" + ("●" if b else "○")
    rows = ""
    for r1, b1 in gam:
        tds = ""
        for r2, b2 in gam:
            r, b = r1 or r2, b1 or b2
            tds += cell(*{(1, 1): ("#8f6fd6", "すみれ", True), (1, 0): (PIN, "もも"), (0, 1): (SKY, "空"), (0, 0): (CLR, "とうめい")}[(int(bool(r)), int(bool(b)))])
        rows += f"<tr><th>{nm(r1, b1)}</th>{tds}</tr>"
    return '<div class="tbl-scroll"><table class="sb-tbl"><tr><th>親1＼親2</th>' + "".join(f"<th>{nm(*g)}</th>" for g in gam) + f"</tr>{rows}</table></div>"


# 落とす実験の結果（落とした高さを100としたときの、はずんだ高さ）。window.__t.dropRun で測った数
DROP = {(3, 1): 38, (3, 6): 15, (7, 1): 37, (7, 3): 33, (7, 6): 26, (7, 10): 17, (10, 1): 36, (10, 6): 30}

ARTICLE_TOP = f"""
<h2>答え：見えない遺伝子を考えると、会いたい子に会える</h2>
<p>つゆのこの色やもようは、親から半分ずつもらった遺伝子で決まります。ねらいどおりの子に会うコツは、3つです。</p>
<ol>
<li><b>潜性の形質（しま・はずむ・ほそ葉・色なし）は、両方の親が持っている</b>ときだけ現れる。</li>
<li>見た目が顕性でも、潜性の遺伝子を<b>かくして持っている</b>ことがある。</li>
<li>すぐに生まれなければ、<b>かくし持つ子をいちど作って</b>から、もう一度かけ合わせる（孫で現れる）。</li>
</ol>

<h2>あそび方</h2>
<h3>さわる</h3>
<ul>
<li><b>つつく</b>：トンとおすと、へこんで、ふるえます。</li>
<li><b>持ち上げる</b>：つまんだまま上へ動かすと、重さでのびます。はなすと落ちて、はずみます。</li>
<li><b>なでる</b>：「なでる」を選んで、体の上で指を動かします。気持ちよさそうに目を細めます。</li>
</ul>
<h3>会わせる</h3>
<p>持ち上げて、ほかの子のとなりにおろします。または、2ひきを順番にタップして「この2ひきを会わせる」をおします。草の露に、2ひきの「光のたね」が1つずつ入り、子が3びき生まれます。</p>
<h3>頼まれごと</h3>
<p>「はずむ 空色の子に会いたい」のような頼まれごとが届きます。頼まれたあとに生まれた子で、条件に合えばせいこうです。少ない回数で会えるほど、★がふえます。★がたまると、牧場にかざりがふえます。時間切れも、しっぱいもありません。</p>
<ul>
<li><b>やさしい</b>：遺伝子がぜんぶ見えます。生まれる見こみも出ます。</li>
<li><b>ふつう</b>：分かっていない遺伝子は「？」です。子を見て、親の「？」を考えます。</li>
<li><b>むずかしい</b>：条件が3つ以上。見こみは出ません。自分で考えます。</li>
</ul>
<h3>空と、えさ</h3>
<p>寒いと体はかたく、暑いとやわらかくなります。雨の日は水をすって、少し大きくなります。えさを食べると、しばらく体の色とかたさが変わり、芽に花がさきます。どれも、子には伝わりません。夜にすると、体の中のたねが光ります。</p>
"""

STAGE = r"""
<style>
.sb-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff4e6;border:1.5px solid #ffc078;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.sb-req b{color:#c2410c;font-size:12.5px;white-space:nowrap}
.sb-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px;overflow-wrap:anywhere}
.panel h2.sb-h{margin:24px 0 10px;padding:0;border:0;font-size:18px;color:var(--ink);display:block}
.panel h2.sb-h:first-child{margin-top:0}
.sb-tabs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:0 0 10px}
.sb-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;padding:8px 2px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:46px;line-height:1.3}
.sb-tabs button.on{background:#2f7a4d;border-color:#2f7a4d;color:#fff}
.sb-ask{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:10px;align-items:center;background:#fffaf0;border:1.5px solid #e0c48e;border-bottom:0;border-radius:16px 16px 0 0;padding:8px 10px}
.sb-ask canvas{width:64px;height:52px;display:block}
.sb-ask p{margin:0;font-size:15px;font-weight:800;line-height:1.45}.sb-ask small{display:block;font-size:11.5px;color:#6d5a35;font-weight:700}
.sb-ask .n{text-align:center;font-size:11px;font-weight:800;color:#6d5a35;line-height:1.3;min-width:52px}.sb-ask .n b{display:block;font-size:20px;color:#2f7a4d;font-variant-numeric:tabular-nums}
#sbWrap{position:relative;overflow:hidden;background:#7fb26a}
#sbMain{display:block;width:100%;aspect-ratio:16/9;touch-action:pan-y;cursor:grab;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;outline-offset:-3px}
.sb-ov{position:absolute;right:8px;top:8px;display:flex;gap:6px}
.sb-ov button{border:0;border-radius:999px;background:rgba(20,40,30,.66);color:#fff;font:inherit;font-weight:800;font-size:12px;padding:6px 12px;min-height:38px;cursor:pointer}
.sb-tip{position:absolute;left:50%;bottom:8px;transform:translateX(-50%);background:rgba(255,253,244,.94);color:#1f4a31;font-weight:800;font-size:12.5px;line-height:1.5;border-radius:14px;padding:5px 14px;width:max-content;max-width:94%;text-align:center;pointer-events:none;box-shadow:0 3px 12px rgba(0,30,10,.25)}
.sb-win{position:absolute;left:0;right:0;top:9%;text-align:center;pointer-events:none;color:#fff;font-weight:900;text-shadow:0 2px 0 #1d5234,0 4px 16px rgba(0,30,10,.6);animation:sbPop .5s cubic-bezier(.2,1.6,.4,1)}
.sb-win b{display:block;font-size:34px;line-height:1.2}.sb-win span{display:block;font-size:30px;color:#ffe27a;letter-spacing:.1em;line-height:1.15}.sb-win small{display:inline-block;background:rgba(20,40,30,.75);border-radius:999px;padding:4px 14px;font-size:12.5px;text-shadow:none}
@keyframes sbPop{from{transform:scale(.4);opacity:0}}
.sb-tools{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;background:linear-gradient(180deg,#a87443,#7d5029);padding:8px;border-radius:0 0 16px 16px;box-shadow:inset 0 3px 0 rgba(255,235,200,.35),0 6px 14px rgba(70,40,10,.22)}
.sb-tools button{border:0;border-radius:11px;background:#fff6e2;color:#4b2d10;font:inherit;font-size:11.5px;font-weight:800;line-height:1.25;padding:5px 2px;min-height:52px;cursor:pointer;box-shadow:0 3px 0 #59361a}
.sb-tools button svg{display:block;width:24px;height:24px;margin:0 auto 1px}
.sb-tools button.on{background:#ffd766;transform:translateY(2px);box-shadow:0 1px 0 #59361a}
.sb-pair{display:grid;grid-template-columns:minmax(0,1fr) 18px minmax(0,1fr);gap:4px;align-items:stretch;margin-top:12px}
.sb-pair>i{align-self:center;text-align:center;font-style:normal;font-weight:900;color:#2f7a4d;font-size:18px}
.sb-slot{border:2px dashed #bcd3c3;border-radius:14px;padding:6px 6px 8px;background:#f5faf6;text-align:center;min-width:0;min-height:128px;font-size:12px;color:#53675b;font-weight:700}
.sb-slot.f{border-style:solid;border-color:#6bae85;background:#fff}
.sb-slot canvas{width:84px;height:60px;display:block;margin:0 auto}
.sb-slot .tr{font-size:12px;font-weight:800;color:var(--ink);line-height:1.45}
.sb-slot .em{padding:34px 4px}
.sb-g{display:flex;flex-wrap:wrap;justify-content:center;gap:3px 6px;margin-top:4px;font-size:11px;color:#3f5047;line-height:1.3}
.sb-g span{white-space:nowrap}.sb-g i{display:inline-block;width:13px;height:13px;border-radius:50%;border:1.5px solid #2f7a4d;margin-left:1px;vertical-align:middle;box-sizing:border-box;overflow:hidden;font-style:normal;font-size:9.5px;line-height:9px;text-align:center;font-weight:900;color:#a8320f}
.sb-g i.d{background:#2f7a4d}.sb-g i.u{border-color:#d08b4c;border-style:dashed}
.sb-go{display:block;width:100%;margin-top:10px;border:0;border-radius:16px;min-height:56px;font:inherit;font-size:17px;font-weight:900;color:#fff;background:linear-gradient(180deg,#4bab72,#2f7a4d);box-shadow:0 5px 0 #1d5234;cursor:pointer}
.sb-go:active:not(:disabled){transform:translateY(4px);box-shadow:0 1px 0 #1d5234}.sb-go:disabled{background:#c9d5cd;box-shadow:0 5px 0 #a9b8ae;color:#53675b;cursor:default}
.sb-pr{margin:10px 0 0;font-size:13.5px;font-weight:700;line-height:1.65;background:#eef7f0;border-left:5px solid #6bae85;border-radius:10px;padding:8px 12px}
.sb-pr:empty{display:none}
.sb-row{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0 0;align-items:center}
.sb-row button,.sb-b{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:8px 13px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:var(--ink);min-height:44px}
.sb-row button.on{background:#e4f3e8;border-color:#2f7a4d;color:#1d5234}.sb-row button:disabled{opacity:.45;cursor:default}
.sb-row button.go{background:#2f7a4d;border-color:#2f7a4d;color:#fff;font-size:15px;padding:9px 20px}
.sb-row .lb{font-size:12.5px;font-weight:800;color:var(--ink-2);width:100%}
.sb-sl label{display:flex;justify-content:space-between;gap:8px;font-weight:800;font-size:13px}.sb-sl label b{color:#1d5234;font-variant-numeric:tabular-nums;white-space:nowrap}
.sb-sl input{width:100%;height:36px;accent-color:#2f7a4d;touch-action:pan-y}
.sb-sum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin-top:12px}
.sb-sum div{background:#f1f7f2;border-radius:12px;padding:9px 4px;text-align:center;min-width:0}
.sb-sum span{display:block;font-size:11.5px;color:#465a4d;font-weight:700}.sb-sum b{display:block;font-size:19px;color:#1d5234;font-variant-numeric:tabular-nums}.sb-sum small{font-size:11px;color:#465a4d}
.sb-zu{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px;background:#f6efe0;border:1.5px solid #dcc79b;border-radius:14px;padding:9px}
.sb-zu div{background:#fffdf6;border-radius:9px;text-align:center;font-size:10.5px;font-weight:700;color:#5d4d2c;line-height:1.25;padding:3px 1px 4px;min-width:0}
.sb-zu canvas,.sb-hill canvas{width:100%;max-width:74px;display:block;margin:0 auto}
.sb-zu div.no{background:#ece2cb;color:#7d6d4b}.sb-zu div.tg{outline:2px solid #f0a63a}
.sb-hill{display:flex;gap:6px;overflow-x:auto;padding:4px 0 8px}.sb-hill button{flex:0 0 74px;border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-size:11px;font-weight:700;padding:3px;cursor:pointer;color:var(--ink)}
.sb-deco{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.sb-deco button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-size:12px;font-weight:800;padding:6px 2px;cursor:pointer;color:var(--ink);line-height:1.35;min-height:50px}
.sb-deco button.on{background:#e4f3e8;border-color:#2f7a4d}.sb-deco button:disabled{background:#f2f0ea;color:#6f6b60;cursor:default}.sb-deco small{display:block;font-size:11px;font-weight:700}
#sbLab1,#sbLab2{display:block;width:100%;aspect-ratio:16/10;border-radius:14px;touch-action:pan-y}
#sbVar,#sbCur{display:block;width:100%;aspect-ratio:16/7;border-radius:12px;border:1px solid var(--line);background:#fff}
.sb-hint{font-size:13px;color:var(--ink-2);margin:8px 0;line-height:1.7}
.sb-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px 18px;margin-top:10px}
.sb-card{border-radius:12px;padding:9px 12px;background:#eef6fb}.sb-card.b{background:#fdf0ea}.sb-card h3{margin:0 0 4px;font-size:14px}
.sb-eq{background:#eef7f0;border-radius:10px;padding:10px 14px;font-weight:800;text-align:center}
.sb-tbl{border-collapse:separate;border-spacing:3px;width:100%;min-width:300px;font-size:13px}.sb-tbl th,.sb-tbl td{border:0;border-radius:7px;padding:7px 5px;text-align:center}.sb-tbl th{background:#edf1ea;color:#33443a;font-size:12px}
.article .seo-refs li{overflow-wrap:anywhere}.article .tbl-scroll{overflow-x:auto}.article h3{font-size:16px;margin:18px 0 6px}
.sb-quiz details{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0;background:#fff}.sb-quiz summary{cursor:pointer;font-weight:700}.sb-quiz p{margin:8px 0 2px}
[hidden]{display:none!important}
@media (max-width:640px){#sbMain{aspect-ratio:1/1.08}#sbLab1{aspect-ratio:1/1.1}#sbLab2{aspect-ratio:1/1}#sbVar,#sbCur{aspect-ratio:16/11}.sb-zu{grid-template-columns:repeat(4,minmax(0,1fr))}.sb-grid{grid-template-columns:1fr}.sb-deco{grid-template-columns:repeat(2,minmax(0,1fr))}.sb-win b{font-size:28px}}
@media (prefers-reduced-motion:reduce){.sb-win{animation:none}}
</style>
"""

ICON = dict(
    hand='<svg viewBox="0 0 24 24" fill="none" stroke="#4b2d10" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 12V4.6a1.6 1.6 0 0 1 3.2 0V11l5.2 1.2c1.2.3 1.9 1.3 1.7 2.5l-.8 4.2c-.2 1.2-1.2 2-2.4 2h-4.3c-.9 0-1.7-.4-2.2-1.1L5.300 14.600c-.9-1.300.9-2.700 2-1.700z" fill="#ffe3bd"/></svg>',
    pet='<svg viewBox="0 0 24 24" fill="none" stroke="#4b2d10" stroke-width="1.8" stroke-linecap="round"><path d="M3 17c1-6 5-9 9-9s8 3 9 9z" fill="#bfe4f7"/><path d="M6 5c2-2 4-2 6 0s4 2 6 0"/></svg>',
    honey='<svg viewBox="0 0 24 24"><path d="M12 3c3 5 6 7.500 6 11.500A6 6 0 0 1 6 14.500C6 10.500 9 8 12 3z" fill="#f2a81d" stroke="#8a5200" stroke-width="1.5"/><path d="M9 15a3 3 0 0 0 3 3" stroke="#fff3c4" stroke-width="1.700" fill="none" stroke-linecap="round"/></svg>',
    berry='<svg viewBox="0 0 24 24"><path d="M12 9c1-4 4-5 6-5" stroke="#3c7a35" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="8.500" cy="14.500" r="5" fill="#e8503f" stroke="#8d1f14" stroke-width="1.400"/><circle cx="16" cy="14" r="4.500" fill="#f0705d" stroke="#8d1f14" stroke-width="1.400"/><circle cx="7" cy="13" r="1.200" fill="#fff"/></svg>',
    mint='<svg viewBox="0 0 24 24"><path d="M4 19C4 9 11 4 20 4c0 9-5 16-16 15z" fill="#6fcf97" stroke="#1d6b41" stroke-width="1.500"/><path d="M5 19C9 14 12 11 16 8" stroke="#1d6b41" stroke-width="1.400" fill="none"/></svg>')

BODY = r"""
  <section class="panel" id="sbPanel">
    <div class="sb-tabs" role="group" aria-label="あそぶ所">
      <button type="button" data-tab="farm" class="on">牧場</button><button type="button" data-tab="lab1">100ぴきの<br>いでん実験</button><button type="button" data-tab="lab2">落として<br>はずむ実験</button>
    </div>

    <div id="tFarm">
      <div class="sb-ask" id="sbAsk"><canvas id="askCv" aria-hidden="true"></canvas><p><small id="askWho"></small><span id="askT"></span></p><div class="n">会わせた<b id="askN">0回</b><span id="askPar"></span></div></div>
      <div id="sbWrap">
        <canvas id="sbMain" tabindex="0" role="img" aria-label="草原の牧場。ぷるぷるの生きものが、はねています"></canvas>
        <div class="sb-ov"><button type="button" id="bSnd" aria-pressed="false">音 切</button></div>
        <div class="sb-win" id="sbWin" hidden></div>
        <div class="sb-tip" id="sbTip" aria-live="polite"></div>
      </div>
      <div class="sb-tools" role="group" aria-label="道具">
        <button type="button" data-tool="hand" class="on">__hand__つつく・もつ</button><button type="button" data-tool="pet">__pet__なでる</button><button type="button" data-tool="honey">__honey__花のみつ</button><button type="button" data-tool="berry">__berry__赤い実</button><button type="button" data-tool="mint">__mint__すずし草</button>
      </div>
      <div class="sb-pair"><div class="sb-slot" id="slA"></div><i>＋</i><div class="sb-slot" id="slB"></div></div>
      <button type="button" class="sb-go" id="bMeet" disabled>2ひきを えらんでね</button>
      <button type="button" class="sb-go" id="bNext" hidden>つぎの 頼まれごとへ</button>
      <p class="sb-pr" id="sbPr" aria-live="polite"></p>
      <div class="sb-row"><span class="lb">頼まれごとの むずかしさ</span><button type="button" data-lv="0">やさしい</button><button type="button" data-lv="1">ふつう</button><button type="button" data-lv="2">むずかしい</button><button type="button" id="bOther">べつの頼まれごとに する</button></div>
      <div class="sb-row"><span class="lb">空を かえる</span><button type="button" data-sky="0">昼</button><button type="button" data-sky="1">夕方</button><button type="button" data-sky="2">夜</button><button type="button" id="bRain" aria-pressed="false">雨をふらせる</button></div>
      <div class="sb-sl" style="margin-top:10px"><label for="rTemp"><span>気温（寒いと かたい・暑いと やわらかい）</span><b id="vTemp"></b></label><input type="range" id="rTemp" min="0" max="36" step="1"></div>
      <div class="sb-sum"><div><span>あつめた★</span><b id="sStar">0</b></div><div><span>こたえた数</span><b id="sDone">0</b></div><div><span>最少の回数</span><b id="sBest">—</b></div><div><span>図かん</span><b id="sZu">0/32</b></div></div>
      <h2 class="sb-h">つゆのこ図かん</h2>
      <p class="sb-hint">色4つ × もよう2つ × はずみ2つ × 芽2つ ＝ 32とおり。会えた子が のります。</p>
      <div class="sb-zu" id="sbZu"></div>
      <h2 class="sb-h">牧場の かざり</h2>
      <div class="sb-deco" id="sbDeco"></div>
      <div id="hillBox" hidden><h2 class="sb-h">丘に あそびに行った子</h2><p class="sb-hint">牧場には 24ひきまで。いっぱいになると、丘へ あそびに行きます。おすと、よびもどせます。</p><div class="sb-hill" id="sbHill"></div></div>
      <div class="sb-row"><button type="button" id="bReset">はじめから 牧場をつくる</button></div>
    </div>

    <div id="tLab1" hidden>
      <h2 class="sb-h">実験：100ぴき 生まれたら？</h2>
      <div class="sb-row" role="group" aria-label="親の組み合わせ" style="margin:0 0 10px"><button type="button" data-cx="di" class="on">すみれ × すみれ</button><button type="button" data-cx="mono">てんてん × てんてん</button><button type="button" data-cx="pure">もも × 空</button><button type="button" data-cx="test">すみれ × とうめい</button><button type="button" data-cx="mine">牧場の2ひき</button></div>
      <p class="sb-hint" id="cxT"></p>
      <canvas id="sbLab1" role="img" aria-label="生まれた子が、色ごとに積み上がるようす"></canvas>
      <div class="sb-row"><button type="button" class="go" data-n="100">100ぴき</button><button type="button" data-n="20">20ぴき</button><button type="button" data-n="4">4ひき</button><button type="button" id="cxClr">けす</button></div>
      <p class="sb-pr" id="cxR" aria-live="polite"></p>
      <h2 class="sb-h">少ないと、ばらつく</h2>
      <p class="sb-hint" id="vaT"></p>
      <canvas id="sbVar" role="img" aria-label="数を変えたときの、わりあいのばらつき"></canvas>
      <div class="sb-row"><button type="button" class="go" id="vaGo">30回ずつ くり返す</button></div>
    </div>

    <div id="tLab2" hidden>
      <h2 class="sb-h">実験：どちらが 高く はずむ？</h2>
      <p class="sb-hint">同じ高さから 落とします。かたさと ねばりを 変えて、くらべましょう。</p>
      <canvas id="sbLab2" role="img" aria-label="2ひきを落として、はずむ高さをくらべる"></canvas>
      <div class="sb-row"><button type="button" class="go" id="drGo">同時に 落とす</button><button type="button" id="drSlow" aria-pressed="false">ゆっくり</button></div>
      <p class="sb-pr" id="drR" aria-live="polite"></p>
      <div class="sb-grid">
        <div class="sb-card"><h3>空色の子（左）</h3><div class="sb-sl"><label for="kA"><span>かたさ</span><b id="kAv"></b></label><input type="range" id="kA" min="1" max="10" value="7"></div><div class="sb-sl"><label for="cA"><span>ねばり</span><b id="cAv"></b></label><input type="range" id="cA" min="0" max="10" value="1"></div></div>
        <div class="sb-card b"><h3>もも色の子（右）</h3><div class="sb-sl"><label for="kB"><span>かたさ</span><b id="kBv"></b></label><input type="range" id="kB" min="1" max="10" value="7"></div><div class="sb-sl"><label for="cB"><span>ねばり</span><b id="cBv"></b></label><input type="range" id="cB" min="0" max="10" value="6"></div></div>
      </div>
      <h2 class="sb-h">ねばりと、はずむ高さ</h2>
      <canvas id="sbCur" role="img" aria-label="ねばりを変えたときの、はずむ高さのグラフ"></canvas>
      <p class="sb-hint">線は、いまの かたさのまま、ねばりだけを 0〜10に変えて 計算した結果です。●が いまの2ひき。</p>
    </div>

    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 で結果をシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""
for k_, v_ in ICON.items():
    BODY = BODY.replace(f"__{k_}__", v_)

SOFT = r"""
const $ = id => document.getElementById(id), clamp = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
// ===== やわらかい体（SOFT）：20この点。形をもどすばね・となりのばね・中の圧力・ねばり =====
const N = 20, G = 18;
// もとの形：前（頭）と後ろの2つのふくらみがある、豆のような形。0番は下のまん中
const Q0 = (() => {
  const c = [[0, 0], [.55, .0], [.98, .10], [1.13, .48], [1.0, .92], [.62, 1.10], [.25, .93], [-.08, .76], [-.45, .84], [-.86, .76], [-1.10, .42], [-.95, .08], [-.52, 0]], M = c.length, P = [];
  for (let i = 0; i < M; i++) for (let k = 0; k < 24; k++) { const t = k / 24, a = c[(i + M - 1) % M], b = c[i], d = c[(i + 1) % M], e = c[(i + 2) % M];
    P.push([0, 1].map(j => (j ? .56 : .5) * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t * t * t))); }
  let L = [0]; for (let i = 1; i <= P.length; i++) { const a = P[i - 1], b = P[i % P.length]; L.push(L[i - 1] + Math.hypot(a[0] - b[0], a[1] - b[1])); }
  const o = []; let j = 0; for (let i = 0; i < N; i++) { const s = L[P.length] * i / N; while (L[j + 1] < s) j++; const t = (s - L[j]) / (L[j + 1] - L[j]), a = P[j], b = P[(j + 1) % P.length]; o.push([mix(a[0], b[0], t), Math.max(0, mix(a[1], b[1], t))]); }
  const my = o.reduce((s, p) => s + p[1], 0) / N, mx = o.reduce((s, p) => s + p[0], 0) / N; return o.map(p => [p[0] - mx, p[1] - my]);
})();
const QM = Q0.map((_, i) => { const p = Q0[(N - i) % N]; return [-p[0], p[1]]; }), REST = -Q0[0][1];
const areaOf = q => { let A = 0; for (let i = 0; i < N; i++) { const a = q[i], b = q[(i + 1) % N]; A += a[0] * b[1] - b[0] * a[1]; } return A / 2; }, AREA = areaOf(Q0);
function mkSoft(cx, y0, size, f) {
  const b = { x: new Float64Array(N), y: new Float64Array(N), vx: new Float64Array(N), vy: new Float64Array(N), qx: new Float64Array(N), qy: new Float64Array(N), gx: new Float64Array(N), gy: new Float64Array(N), size, f: f || 1, sx: 1, sy: 1, k: 400, c: 4, cx, cy: 0, vcx: 0, vcy: 0, th: 0, gnd: 0, hit: 0, grab: null };
  setQ(b); for (let i = 0; i < N; i++) { b.x[i] = cx + b.qx[i]; b.y[i] = y0 + b.qy[i] + REST * size; } b.cy = y0 + REST * size; return b;
}
function setQ(b) { const w = (1 - b.f) / 2, s = b.size, sx = b.sx * s, sy = b.sy * s; for (let i = 0; i < N; i++) { b.qx[i] = mix(Q0[i][0], QM[i][0], w) * sx; b.qy[i] = mix(Q0[i][1], QM[i][1], w) * sy; } b.A0 = AREA * sx * sy * (1 - .06 * (1 - Math.abs(b.f))); }
function step(b, h) {
  const { x, y, vx, vy, qx, qy, gx, gy } = b; let cx = 0, cy = 0, ux = 0, uy = 0;
  for (let i = 0; i < N; i++) { cx += x[i]; cy += y[i]; ux += vx[i]; uy += vy[i]; } cx /= N; cy /= N; ux /= N; uy /= N;
  let sc = 0, ss = 0, I = 1e-9, Lz = 0;
  for (let i = 0; i < N; i++) { const rx = x[i] - cx, ry = y[i] - cy; sc += qx[i] * rx + qy[i] * ry; ss += qx[i] * ry - qy[i] * rx; I += rx * rx + ry * ry; Lz += rx * (vy[i] - uy) - ry * (vx[i] - ux); }
  const th = Math.atan2(ss, sc), co = Math.cos(th), si = Math.sin(th), w = Lz / I, k = b.k, c = b.c, kn = k * .55;
  let A = 0; for (let i = 0; i < N; i++) { const j = i + 1 === N ? 0 : i + 1; A += x[i] * y[j] - x[j] * y[i]; gx[i] = co * qx[i] - si * qy[i]; gy[i] = si * qx[i] + co * qy[i]; } A /= 2;
  const pr = clamp(k * 1.1 * (b.A0 - A) / b.A0, -3 * k, 3 * k) * .9 / b.size, g = b.grab;
  // からだを起こす力（地面にいるときだけ・ゆっくり）
  const up = b.gnd ? -th * 14 - w * 2.5 : -w * .6; let gn = 0, hit = 0;
  for (let i = 0; i < N; i++) {
    const p = i ? i - 1 : N - 1, n = i + 1 === N ? 0 : i + 1, rx = x[i] - cx, ry = y[i] - cy, dx = gx[i] - rx, dy = gy[i] - ry;
    // となりとのばね：もとの曲がり方との差をもどす
    const lx = (x[p] + x[n]) * .5 - x[i] - ((gx[p] + gx[n]) * .5 - gx[i]), ly = (y[p] + y[n]) * .5 - y[i] - ((gy[p] + gy[n]) * .5 - gy[i]);
    const nx = (y[n] - y[p]) * .5, ny = (x[p] - x[n]) * .5;
    let ax = k * dx + kn * lx + pr * nx - c * (vx[i] - ux + w * ry) - ry * up, ay = k * dy + kn * ly + pr * ny - c * (vy[i] - uy - w * rx) + rx * up - G;
    if (g) { const q = g.w[i]; ax += q * (700 * (g.x - g.px) - 30 * vx[i]); ay += q * (700 * (g.y - g.py) - 30 * vy[i]); }
    vx[i] += ax * h; vy[i] += ay * h;
  }
  let mx = 0, my = 0; const fr = b.vcy < -2 || b.vcy > 2 ? 3 : 11, air = 1 - .05 * h;
  if (g) { let X = 0, Y = 0, W = 0; for (let i = 0; i < N; i++) { X += x[i] * g.w[i]; Y += y[i] * g.w[i]; W += g.w[i]; } g.px = X / W; g.py = Y / W; }
  for (let i = 0; i < N; i++) { vx[i] *= air; vy[i] *= air; x[i] += vx[i] * h; y[i] += vy[i] * h; if (y[i] < 0) { if (vy[i] < hit) hit = vy[i]; vy[i] -= y[i] * 16900 * h; if (y[i] < -.09) { y[i] = -.09; if (vy[i] < 0) vy[i] = 0; } vx[i] *= 1 - fr * h; gn++; } mx += x[i]; my += y[i]; }
  b.cx = mx / N; b.cy = my / N; b.vcx = ux; b.vcy = uy; b.th = th; b.gnd = gn; if (hit < b.hit) b.hit = hit; b.sq = A / b.A0;
}
function grabAt(b, X, Y) { const w = new Float64Array(N), r = .34 * b.size; let s = 0; for (let i = 0; i < N; i++) { const d = Math.hypot(b.x[i] - X, b.y[i] - Y); w[i] = Math.exp(-d * d / (2 * r * r)); s += w[i]; } if (s < .8) for (let i = 0; i < N; i++) w[i] *= .8 / (s + 1e-9); let px = 0, py = 0, W = 0; for (let i = 0; i < N; i++) { px += b.x[i] * w[i]; py += b.y[i] * w[i]; W += w[i]; } b.grab = { w, px: px / W, py: py / W, x: X, y: Y }; b.grab.ox = px / W - X; b.grab.oy = py / W - Y; }
function poke(b, X, Y, v) { for (let i = 0; i < N; i++) { const d = Math.hypot(b.x[i] - X, b.y[i] - Y) / b.size, w = Math.exp(-d * d * 5), rx = b.cx - b.x[i], ry = b.cy - b.y[i], l = Math.hypot(rx, ry) + .01; b.vx[i] += rx / l * v * w; b.vy[i] += ry / l * v * w; } }
// 体どうし：相手の体（だ円とみなす）にめりこんだ点を、おし返す
function press(a, b, h) { const rx = 1.02 * b.size, ry = .6 * b.size; for (let i = 0; i < N; i++) { const dx = (a.x[i] - b.cx) / rx, dy = (a.y[i] - b.cy) / ry, d = dx * dx + dy * dy; if (d < 1) { const l = Math.sqrt(d) + .05, nx = dx / l, ny = dy / l; if ((a.vx[i] - b.vcx) * nx + (a.vy[i] - b.vcy) * ny > 1.4) continue; const e = (1 - d) * 80 * h, ux = nx * e, uy = ny * e * (ny > 0 ? .5 : 1); a.vx[i] += ux; a.vy[i] += uy; for (let j = 0; j < N; j++) { b.vx[j] -= ux / N; b.vy[j] -= uy / N; } } } }
const KOF = v => (9 + v * 2.5) ** 2, COF = v => .25 + v * 1.05;   // 実験の目もり → ばねの強さ（1/秒²）・ねばり（1/秒）
function dropRun(k, c, H0) { const b = mkSoft(0, H0, 1, 1); b.k = KOF(k); b.c = COF(c); let t = 0, ph = 0, pk = 0, mn = 9, tr = []; const h = 1 / 480; const base = b.cy - H0;
  for (let n = 0; n < 480 * 4; n++) { step(b, h); t += h; if (!(n % 8)) tr.push(b.cy - base); if (!ph && b.gnd) ph = 1; else if (ph === 1) { mn = Math.min(mn, b.cy); if (b.vcy > 0 && !b.gnd) ph = 2; if (t > 2.5) break; } else if (ph === 2) { if (b.cy - base > pk) pk = b.cy - base; if (b.vcy < 0) break; } }
  return { peak: pk, pct: pk / H0 * 100, min: mn, tr }; }
"""

GENE = r"""
// ===== 遺伝（GENE）：5組。1＝顕性、0＝潜性。組どうしは独立（設定） =====
const GN = ['赤', '青', 'もよう', 'はずみ', '芽'];
const COL = ['すみれ色', 'もも色', '空色', 'とうめい'], PAT = ['てんてん', 'しま'], BNC = ['ゆったり', 'はずむ'], LEAF = ['まる葉', 'ほそ葉'];
const dom = p => p[0] || p[1], pheno = g => ({ c: dom(g[0]) ? (dom(g[1]) ? 0 : 1) : (dom(g[1]) ? 2 : 3), p: dom(g[2]) ? 0 : 1, b: dom(g[3]) ? 0 : 1, l: dom(g[4]) ? 0 : 1 });
const phId = f => f.c * 8 + f.p * 4 + f.b * 2 + f.l, idPh = i => ({ c: i >> 3, p: i >> 2 & 1, b: i >> 1 & 1, l: i & 1 });
const cross = (a, b, R) => a.map((p, i) => [p[R() < .5 ? 0 : 1], b[i][R() < .5 ? 0 : 1]]);
const gFrom = s => s.split(' ').map(t => [+t[0], +t[1]]);
const pDom = (p, q) => 1 - (2 - p[0] - p[1]) / 2 * ((2 - q[0] - q[1]) / 2);            // 子が顕性になる見こみ
function chance(a, b, want) { let r = 1; if (want.c !== undefined) { const R = pDom(a[0], b[0]), B = pDom(a[1], b[1]); r *= [R * B, R * (1 - B), (1 - R) * B, (1 - R) * (1 - B)][want.c]; }
  for (const [k, i] of [['p', 2], ['b', 3], ['l', 4]]) if (want[k] !== undefined) { const d = pDom(a[i], b[i]); r *= want[k] ? 1 - d : d; } return r; }
const fits = (f, w) => Object.keys(w).every(k => w[k] === f[k]);
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const wantText = w => [w.b !== undefined && (w.b ? 'はずむ' : 'ゆったりした'), w.p !== undefined && PAT[w.p] + 'の', w.l !== undefined && LEAF[w.l] + 'の', w.c !== undefined && (w.c === 3 ? 'とうめいの' : COL[w.c] + 'の')].filter(Boolean).join(' ') + '子';
const frac = p => { if (p <= 0) return '0'; if (p >= 1) return 'かならず'; for (const d of [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]) { const n = p * d; if (Math.abs(n - Math.round(n)) < 1e-9) return Math.round(n) + '/' + d; } return (p * 100).toFixed(1) + '%'; };
"""

DRAW = r"""
// ===== 絵（DRAW）：光は左上から。体を通った光が、右下と影に色を落とす =====
const HSL = [[266, 66, 64], [344, 88, 70], [200, 88, 58], [158, 34, 88]];
const TINT = { honey: [42, 96, 58], berry: [8, 92, 62], mint: [150, 70, 58] };
const hs = (c, dl, a, ds) => `hsla(${c[0]},${clamp(c[1] + (ds || 0), 0, 100)}%,${clamp(c[2] + dl, 0, 100)}%,${a})`;
const hsl2rgb = ([h, s, l]) => { s /= 100; l /= 100; const f = n => { const k = (n + h / 30) % 12; return l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1)); }; return [f(0), f(8), f(4)]; };
const rgb2hsl = ([r, g, b]) => { const M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m; if (!d) return [0, 0, l * 100]; const s = d / (1 - Math.abs(2 * l - 1)); let h = M === r ? (g - b) / d % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4; return [(h * 60 + 360) % 360, s * 100, l * 100]; };
function bodyCol(c, food, amt) { if (!food || amt < .02) return HSL[c]; const a = hsl2rgb(HSL[c]), b = hsl2rgb(TINT[food]), t = amt * .6; return rgb2hsl(a.map((v, i) => v * (1 - t) + b[i] * t)); }
const glow = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,252,225,1)'); g.addColorStop(.18, 'rgba(255,236,160,.95)'); g.addColorStop(.45, 'rgba(255,214,110,.32)'); g.addColorStop(1, 'rgba(255,205,90,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return c; })();
// ぼかした丸は、色ごとに1回だけ作って使い回す
const dots = new Map(); function dot(kind, col, al) { const q = col.map(v => Math.round(v / 4) * 4), k = kind + q; let c = dots.get(k); if (c) return c; if (dots.size > 160) dots.clear(); c = document.createElement('canvas'); c.width = c.height = 96; const x = c.getContext('2d'), g = x.createRadialGradient(48, 48, kind === 'd' ? 8 : 0, 48, 48, 48);
  if (kind === 'd') { g.addColorStop(0, hs(q, 0, al)); g.addColorStop(.62, hs(q, 0, al * .8)); g.addColorStop(1, hs(q, 0, 0)); } else if (kind === 'n') { g.addColorStop(0, hs(q, -6, al)); g.addColorStop(1, hs(q, -14, 0)); } else { g.addColorStop(0, hs(q, 14, al, 14)); g.addColorStop(.5, hs(q, 4, al / 2, 14)); g.addColorStop(1, hs(q, 0, 0)); }
  x.fillStyle = g; x.fillRect(0, 0, 96, 96); dots.set(k, c); return c; }
const seedsOf = id => { const R = rng(id * 7919 + 13), o = []; let n = 0; while (o.length < 9 && n++ < 400) { const x = (R() * 2 - 1) * .92, y = (R() * 2 - 1) * .42 + (x > .3 ? .06 : -.02); if (o.every(q => Math.hypot(q[0] - x, q[1] - y) > .29) && !(x > .28 && y > -.12)) o.push([x, y, .05 + R() * .05, R() * 6]); } return o; };
const px = new Float64Array(N), py = new Float64Array(N);
function pathOf(c) { c.beginPath(); c.moveTo((px[N - 1] + px[0]) / 2, (py[N - 1] + py[0]) / 2); for (let i = 0; i < N; i++) { const n = i + 1 === N ? 0 : i + 1; c.quadraticCurveTo(px[i], py[i], (px[i] + px[n]) / 2, (py[i] + py[n]) / 2); } c.closePath(); }
function affine(b) { let a = 0, d = 0, e = 0, f = 0, qa = 0, qb = 0, qd = 0; const w = (1 - b.f) / 2; for (let i = 0; i < N; i++) { const ux = mix(Q0[i][0], QM[i][0], w), uy = mix(Q0[i][1], QM[i][1], w), X = b.x[i] - b.cx, Y = b.y[i] - b.cy; a += X * ux; d += X * uy; e += Y * ux; f += Y * uy; qa += ux * ux; qb += ux * uy; qd += uy * uy; } const D = qa * qd - qb * qb; return [(a * qd - d * qb) / D, (d * qa - a * qb) / D, (e * qd - f * qb) / D, (f * qa - e * qb) / D]; }
// 影：体の形を地面にたおし、まん中に、体を通った色を落とす
function drawShadow(c, b, X, Y, s, col, night, flat) {
  const kx = flat ? .2 : night ? .1 : .95, ky = flat ? .06 : night ? .05 : .3; for (let i = 0; i < N; i++) { px[i] = X + (b.x[i] - b.cx + b.y[i] * kx) * s; py[i] = Y + b.y[i] * ky * s + (b.x[i] - b.cx) * .02 * s; }
  let mnx = 1e9, mxx = -1e9, mxy = -1e9, mny = 1e9; for (let i = 0; i < N; i++) { mnx = Math.min(mnx, px[i]); mxx = Math.max(mxx, px[i]); mxy = Math.max(mxy, py[i]); mny = Math.min(mny, py[i]); }
  const lift = clamp(b.cy / 3, 0, .7), cx = (mnx + mxx) / 2, cy = (mny + mxy) / 2 + .03 * s, rx = (mxx - mnx) / 2, ry = Math.max(.13 * s, (mxy - mny) / 2 + .06 * s);
  c.globalAlpha = (night ? .7 : 1) * (1 - lift); c.drawImage(dot('d', [150, 60, 10], .42), cx - rx * 1.16, cy - ry * 1.16, rx * 2.32, ry * 2.32);
  c.globalAlpha = (night ? .6 : 1) * (1 - lift); c.drawImage(dot('c', col, .85), cx + rx * (.16 - .74), cy - ry * .74, rx * 1.48, ry * 1.48); c.globalAlpha = 1;
}
function leafShape(c, l, w) { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(w, -l * .25, w * .9, -l * .8, 0, -l); c.bezierCurveTo(-w * .9, -l * .8, -w, -l * .25, 0, 0); }
function drawBody(c, b, X, Y, s, o) {
  const { col, ph, night, seeds, t, face, fed, leafA } = o, A = affine(b), U = s, cyS = Y - b.cy * s, clear = ph.c === 3;
  const P = (qx, qy) => [X + (A[0] * qx + A[1] * qy) * U, cyS - (A[2] * qx + A[3] * qy) * U], w = b.size, f = b.f;
  // 芽（体のうしろから生える）
  const lp = P(-.08 * f, .74 - REST), upx = A[1], upy = A[3], an = Math.atan2(upx, upy) + (leafA || 0);
  c.save(); c.translate(lp[0], lp[1]); c.rotate(an); const ls = U * w; c.strokeStyle = '#4d8a3a'; c.lineWidth = .055 * ls; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, .12 * ls); c.quadraticCurveTo(.02 * ls, -.08 * ls, 0, -.2 * ls); c.stroke(); c.translate(0, -.18 * ls);
  for (const d of [-1, 1]) { c.save(); if (ph.l) { c.rotate(d * .62 + (leafA || 0) * .5); c.beginPath(); c.moveTo(-.03 * ls, 0); c.quadraticCurveTo(d * .16 * ls - .05 * ls, -.42 * ls, d * .30 * ls, -.62 * ls); c.quadraticCurveTo(d * .02 * ls, -.42 * ls, .035 * ls, 0); c.closePath(); c.fillStyle = d < 0 ? '#a9d86a' : '#6fb04a'; c.fill(); c.strokeStyle = 'rgba(40,90,30,.55)'; c.lineWidth = .016 * ls; c.stroke(); }
    else { c.rotate(d * .95 + (leafA || 0) * .4); leafShape(c, .36 * ls, .19 * ls); c.fillStyle = d < 0 ? '#a5dc78' : '#63ad4c'; c.fill(); c.strokeStyle = 'rgba(40,90,30,.5)'; c.lineWidth = .016 * ls; c.stroke(); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -.29 * ls); c.stroke(); c.fillStyle = 'rgba(255,255,255,.45)'; c.beginPath(); c.ellipse(-.06 * ls, -.2 * ls, .03 * ls, .08 * ls, .2, 0, TAU); c.fill(); } c.restore(); }
  if (fed > 0) { const r = .15 * ls * Math.min(1, fed); c.translate(0, -.1 * ls); for (let i = 0; i < 5; i++) { c.save(); c.rotate(i * TAU / 5 + .3); c.fillStyle = '#fff7fb'; c.beginPath(); c.ellipse(0, -r * .72, r * .42, r * .62, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(200,120,150,.4)'; c.lineWidth = .8; c.stroke(); c.restore(); } c.fillStyle = '#ffc93c'; c.beginPath(); c.arc(0, 0, r * .36, 0, TAU); c.fill(); }
  c.restore();
  for (let i = 0; i < N; i++) { px[i] = X + (b.x[i] - b.cx) * s; py[i] = Y - b.y[i] * s; }
  let L = 1e9, R = -1e9, T = 1e9, B = -1e9; for (let i = 0; i < N; i++) { if (px[i] < L) L = px[i]; if (px[i] > R) R = px[i]; if (py[i] < T) T = py[i]; if (py[i] > B) B = py[i]; } const bw = R - L, bh = B - T;
  if (night) { c.globalCompositeOperation = 'lighter'; c.drawImage(dot('n', col, .26), X - bw, cyS - bw, bw * 2, bw * 2); c.globalCompositeOperation = 'source-over'; }
  c.save(); pathOf(c); c.clip();
  // 1 体の色：光が入る左上は明るくうすく、中はこく、右下へぬける光で明るい
  let g = c.createLinearGradient(L + bw * .15, T, R - bw * .1, B); const al = night ? (clear ? .4 : .72) : clear ? .3 : .64; g.addColorStop(0, hs(col, 12, al)); g.addColorStop(.42, hs(col, clear ? -4 : -9, al + .06, 4)); g.addColorStop(1, hs(col, 8, al + .04, 12)); if (!night) { c.fillStyle = `rgba(255,255,255,${clear ? .22 : .5})`; c.fillRect(L - 2, T - 2, bw + 4, bh + 4); } c.fillStyle = g; c.fillRect(L - 2, T - 2, bw + 4, bh + 4);
  // 2 ぬけた光が集まる所
  g = c.createRadialGradient(R - bw * .3, B - bh * .22, 0, R - bw * .3, B - bh * .22, bw * .46); g.addColorStop(0, night ? hs(col, 16, .7, 20) : `hsla(${col[0]},100%,${clear ? 97 : 84}%,.85)`); g.addColorStop(1, hs(col, 18, 0, 20)); c.fillStyle = g; c.fillRect(L, T, bw, bh);
  // 3 中のもの：体といっしょに、のびちぢみする
  c.save(); c.transform(A[0] * U, -A[2] * U, -A[1] * U * -1, -A[3] * U, X, cyS);
  if (ph.p) { for (let k = 0; k < 4; k++) { const x0 = (-.78 + k * .4) * f + Math.sin(t * .9 + k) * .012; c.beginPath(); c.moveTo(x0 - .07, .75); c.quadraticCurveTo(x0 + .16 * f - .07, 0, x0 - .07, -.75); c.lineTo(x0 + .09, -.75); c.quadraticCurveTo(x0 + .16 * f + .11, 0, x0 + .09, .75); c.closePath(); c.fillStyle = k % 2 ? hs(col, clear ? -30 : -20, .5, 10) : hs(col, clear ? -24 : 26, .62); c.fill(); } }
  if (seeds) { c.globalCompositeOperation = night ? 'lighter' : 'source-over'; const n = ph.p ? 4 : seeds.length; for (let i = 0; i < n; i++) { const q = seeds[i], r = q[2] * (ph.p ? 1.4 : 2.9), y = q[1] + Math.sin(t * 1.1 + q[3]) * .025, x = q[0] * f; if (!ph.p) { c.fillStyle = clear ? 'rgba(226,160,30,.55)' : 'rgba(255,250,225,.5)'; c.beginPath(); c.arc(x, y, q[2] * 1.05, 0, TAU); c.fill(); } c.globalAlpha = night ? .72 : .92; c.drawImage(glow, x - r, y - r, r * 2, r * 2); c.globalAlpha = 1; } }
  c.restore();
  // 4 ふち：うすい所ほど明るい。下は草の照り返し
  c.lineJoin = 'round'; pathOf(c); if (!o.lite) { c.strokeStyle = hs(col, 24, .34, 10); c.lineWidth = .3 * s * w; c.stroke(); } c.strokeStyle = hs(col, 32, .55, 10); c.lineWidth = .13 * s * w; c.stroke();
  g = c.createLinearGradient(0, B - bh * .3, 0, B); g.addColorStop(0, 'rgba(120,190,90,0)'); g.addColorStop(1, night ? 'rgba(60,110,120,.3)' : 'rgba(150,215,100,.36)'); c.fillStyle = g; c.fillRect(L, B - bh * .3, bw, bh * .3);
  c.restore();
  pathOf(c); c.strokeStyle = clear ? 'rgba(90,140,125,.75)' : hs(col, -24, .72); c.lineWidth = Math.max(.9, .028 * s * w); c.stroke();
  // 5 つや：左上の光。体の形にそって曲がる
  c.lineCap = 'round'; const inx = (i, k) => px[i] + (X - px[i]) * k, iny = (i, k) => py[i] + (cyS - py[i]) * k; const back = f > 0 ? [13, 12, 11] : [13, 12, 11];
  let top = 0; for (let i = 1; i < N; i++) if (px[i] * .55 + py[i] < px[top] * .55 + py[top]) top = i; const i1 = (top + 1) % N, i0 = (top + N - 1) % N; c.strokeStyle = `rgba(255,255,255,${night ? .5 : .92})`; c.lineWidth = .1 * s * w; c.beginPath(); c.moveTo(inx(i0, .2), iny(i0, .2)); c.quadraticCurveTo(inx(top, .16), iny(top, .16), inx(i1, .22), iny(i1, .22)); c.stroke();
  const i2 = (top + 2) % N; c.fillStyle = `rgba(255,255,255,${night ? .45 : .85})`; c.beginPath(); c.arc(mix(inx(i1, .22), inx(i2, .26), .9), mix(iny(i1, .22), iny(i2, .26), .9), .05 * s * w, 0, TAU); c.fill();
  // 6 顔：種のような小さな目
  const e1 = P(.44 * f, .62 - REST), e2 = P(.86 * f, .60 - REST), m = P(.66 * f, .45 - REST), ez = s * w, dk = clear ? '#29493f' : `hsl(${col[0]},55%,17%)`; c.fillStyle = dk; c.strokeStyle = dk; c.lineCap = 'round';
  for (const e of [e1, e2]) if (face === 'joy' || o.blink) { c.lineWidth = .05 * ez; c.beginPath(); if (face === 'joy') c.arc(e[0], e[1] + .04 * ez, .085 * ez, Math.PI * 1.1, Math.PI * 1.9); else { c.moveTo(e[0] - .07 * ez, e[1]); c.lineTo(e[0] + .07 * ez, e[1]); } c.stroke(); }
  else { const q = face === 'wow' ? 1.25 : 1; c.beginPath(); c.ellipse(e[0], e[1], .062 * ez * q, .092 * ez * q, 0, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(e[0] - .02 * ez, e[1] - .04 * ez, .024 * ez, 0, TAU); c.fill(); c.fillStyle = dk; }
  c.lineWidth = .035 * ez; c.beginPath(); if (face === 'wow') c.ellipse(m[0], m[1], .035 * ez, .05 * ez, 0, 0, TAU); else c.arc(m[0], m[1] - .03 * ez, .05 * ez, .15 * Math.PI, .85 * Math.PI); c.stroke();
}
// 図かんなどの小さな絵
function mini(cv, ph, o) { o = o || {}; const w = o.w || 84, h = o.h || 60, D = 2; cv.width = w * D; cv.height = h * D; const c = cv.getContext('2d'); c.scale(D, D); const b = mkSoft(0, 0, 1, o.f || 1), s = w / 2.75; if (o.sq) { b.sx = 1 + o.sq * .1; b.sy = 1 - o.sq * .1; }
  if (o.hide) { for (let i = 0; i < N; i++) { px[i] = w / 2 + b.x[i] * s; py[i] = h - 6 - b.y[i] * s; } pathOf(c); c.fillStyle = '#d6c8a6'; c.fill(); c.fillStyle = '#a08d62'; c.font = `900 ${h * .34}px sans-serif`; c.textAlign = 'center'; c.fillText('？', w / 2, h - h * .24); return; }
  const col = o.col || HSL[ph.c]; if (!o.nosh) drawShadow(c, b, w / 2 - .1 * s, h - 7, s * .94, col, 0, 1); drawBody(c, b, w / 2, h - 6, s, { col, ph, night: 0, seeds: o.plain ? null : seedsOf(o.seed || 5), t: 0, face: o.face || (ph.b ? 'joy' : ''), fed: 0 }); }
"""

FARM = r"""
// ===== 牧場（FARM） =====
const KEY = 'slime-bokujou-v1', FMAX = 24, KIDS = 3, PAR = [4, 5, 10];
const DECO = [['花だん', 2], ['きのこ', 5], ['小さな池', 9], ['木のベンチ', 14], ['ランタン', 20], ['葉っぱのかさ', 27], ['風車', 35], ['星の望遠鏡', 45]];
const WHO = ['絵かきさん', '船の番人', 'パン屋さん', '星の学者さん', '森の郵便屋さん', '花屋さん', '時計台の番人', 'となり村の子'];
const S = { mem: [], hill: [], zu: {}, star: 0, done: 0, best: [0, 0, 0], lv: 0, nid: 1, req: null, n: 0, deco: {}, sky: 0, rain: 0, temp: 20, seen: 0, won: 0, last: '' };
const cvs = $('sbMain'), ctx = cvs.getContext('2d', { alpha: false }); let lite = 0, W = 335, HH = 362, dpr = 2, U = 27, now = 0, tool = 'hand', slot = [null, null], bg = null, fg = null, bgKey = '', drops = [], parts = [], foods = [], meet = null, cam = { z: 1, x: 0, y: 0, tz: 1 }, drag = null, ticks = 0, simMs = 0, drawMs = 0, kbd = 0;
const gy = z => HH * (.44 + .47 * z), sz = z => .62 + .45 * z, wx = () => W / U;
const START = ['11 00 10 11 10', '00 11 11 10 11', '10 10 10 10 10', '10 00 00 11 10', '10 11 11 00 00', '00 10 10 11 11'];
function newMem(g, x, z, size, par) { return { id: S.nid++, g, ph: pheno(g), x, z, size, par: par || null, kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0), food: '', fa: 0, fed: 0, born: S.n }; }
function wake(m) { m.b = mkSoft(m.x, 0, m.size, Math.random() < .5 ? 1 : -1); m.tf = m.b.f; m.next = now + .4 + Math.random() * 2.5; m.st = 'idle'; m.bl = Math.random() * 4; m.la = 0; m.lv = 0; m.seeds = seedsOf(m.id); m.joy = 0; m.wow = 0; m.tz = m.z; return m; }
// 分かったこと：潜性の親や子がいれば、かくし持つ遺伝子が分かる（kr 0=? 1=かくし持つ 2=潜性どうし 3=顕性どうし）
function learn(kid, a, b) { for (let i = 0; i < 5; i++) { if (kid.kr[i] === 2) { for (const p of [a, b]) if (p.kr[i] === 0) p.kr[i] = 1; } else if (a.kr[i] === 2 || b.kr[i] === 2) kid.kr[i] = 1; else if (a.kr[i] === 3 && b.kr[i] === 3) kid.kr[i] = 3; } }
const poss = m => m.g.map((p, i) => m.kr[i] === 0 ? [[1, 1], [1, 0]] : [p]);
function range(a, b, w) { let lo = 1, hi = 1; const pa = poss(a), pb = poss(b), one = (i, d) => { let l = 1, h = 0; for (const p of pa[i]) for (const q of pb[i]) { const v = d ? pDom(p, q) : 1 - pDom(p, q); l = Math.min(l, v); h = Math.max(h, v); } lo *= l; hi *= h; };
  if (w.c !== undefined) { one(0, w.c < 2); one(1, w.c % 2 === 0); } if (w.p !== undefined) one(2, !w.p); if (w.b !== undefined) one(3, !w.b); if (w.l !== undefined) one(4, !w.l); return [lo, hi]; }
// 頼まれごとを作る：いまの牧場から、ちょうどよい見こみのものを選ぶ
function pickReq(mem, lv, R, last) { const box = [[.24, .57], [.09, .2], [.03, .08]][lv], nk = [[1, 2], [2, 2], [3, 4]][lv], all = [], K = ['c', 'p', 'b', 'l'], dims = { c: 4, p: 2, b: 2, l: 2 };
  for (let s = 1; s < 16; s++) { const ks = K.filter((_, i) => s >> i & 1); if (ks.length < nk[0] || ks.length > nk[1]) continue; let L = [{}]; for (const k of ks) L = L.flatMap(o => [...Array(dims[k])].map((_, v) => ({ ...o, [k]: v }))); all.push(...L); }
  const sc = all.map(w => { let m = 0; for (let i = 0; i < mem.length; i++) for (let j = i + 1; j < mem.length; j++) { const v = chance(mem[i].g, mem[j].g, w); if (v > m) m = v; } return { w, m }; }).filter(o => JSON.stringify(o.w) !== last && o.m > 0);
  let ok = sc.filter(o => o.m >= box[0] && o.m <= box[1]); if (!ok.length) { const c = (box[0] + box[1]) / 2; sc.sort((a, b) => Math.abs(Math.log(a.m / c)) - Math.abs(Math.log(b.m / c))); ok = sc.slice(0, 4); }
  const nov = ok.filter(o => !mem.some(m => fits(m.ph, o.w))); if (nov.length) ok = nov; return ok[Math.floor(R() * ok.length)]; }
function newReq(first) { const r = first ? { w: { c: 0 }, m: 1 } : pickReq(S.mem, S.lv, Math.random, S.last); S.req = { w: r.w, who: WHO[Math.floor(Math.random() * WHO.length)] }; S.last = JSON.stringify(r.w); S.n = 0; S.won = 0; showReq(); save(); }
function save() { try { const pk = m => ({ id: m.id, g: m.g, x: +m.x.toFixed(2), z: +m.z.toFixed(2), size: +m.size.toFixed(2), kr: m.kr, fed: m.fed }); localStorage.setItem(KEY, JSON.stringify({ ...S, mem: S.mem.map(pk), hill: S.hill.map(pk) })); } catch (e) { } }
function load() { try { const d = JSON.parse(localStorage.getItem(KEY)); if (!d || !d.mem || d.mem.length < 2) return false; Object.assign(S, d); const un = m => ({ ...m, ph: pheno(m.g), par: null, food: '', fa: 0, born: -1 }); S.mem = d.mem.map(m => wake(un(m))); S.hill = d.hill.map(un); return !!S.req; } catch (e) { return false; } }
function fresh() { const k = { lv: S.lv }; Object.assign(S, { mem: [], hill: [], zu: {}, star: 0, done: 0, best: [0, 0, 0], nid: 1, n: 0, deco: {}, sky: 0, rain: 0, temp: 20, seen: 0, won: 0, last: '' }, k); const w = wx(); START.forEach((g, i) => S.mem.push(wake(newMem(gFrom(g), w * [.3, .68, .17, .84, .5, .33][i], [.62, .66, .2, .28, .05, .97][i], 1)))); for (const m of S.mem) S.zu[phId(m.ph)] = 1; }
// ----- 音 -----
let AC = null, snd = false; function tone(f, d, v, type, f2, at) { if (!snd || !AC) return; const t = AC.currentTime + (at || 0), o = AC.createOscillator(), g = AC.createGain(); o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .012); g.gain.exponentialRampToValueAtTime(.0005, t + d); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + .02); }
const sPoke = m => { const f = 330 / m.b.size; tone(f, .22, .16, 'sine', f * 1.7); tone(f * 1.02, .3, .07, 'triangle', f * .7, .07); }, sLand = (m, v) => tone(150 / m.b.size, .12, clamp(v / 60, .01, .09), 'sine', 85), sBorn = i => [784, 988, 1175].forEach((f, k) => tone(f * (1 + i * .06), .4, .06, 'sine', 0, k * .07)), sWin = () => [523, 659, 784, 1047, 1319].forEach((f, k) => tone(f, .55, .1, 'triangle', 0, k * .1));
// ----- 背景 -----
function mkBg() { const key = [W, HH, S.sky, S.rain, JSON.stringify(S.deco)].join(); if (key === bgKey) return; bgKey = key; const R = rng(77), sk = S.sky, rn = S.rain; const mk = () => { const c = document.createElement('canvas'); c.width = W * dpr; c.height = HH * dpr; const x = c.getContext('2d'); x.scale(dpr, dpr); return [c, x]; };
  const [c, x] = mk(); bg = c; const hz = HH * .36, wide = W > 560;
  const sky = rn ? [['#8fa6b0', '#c9d6d4'], ['#8d7f8c', '#d9b9a4'], ['#0e1a2e', '#24384c']][sk] : [['#5fb4e6', '#dff3ee'], ['#5b6aa8', '#ffc48a'], ['#0a1434', '#2c4a72']][sk]; let g = x.createLinearGradient(0, 0, 0, hz * 1.1); g.addColorStop(0, sky[0]); g.addColorStop(1, sky[1]); x.fillStyle = g; x.fillRect(0, 0, W, HH);
  const sx = W * .16, sy = HH * (sk === 1 ? .23 : .1); if (!rn) { g = x.createRadialGradient(sx, sy, 0, sx, sy, HH * .6); if (sk === 2) { g.addColorStop(0, 'rgba(230,240,255,.55)'); g.addColorStop(.1, 'rgba(200,220,255,.2)'); g.addColorStop(1, 'rgba(200,220,255,0)'); } else { g.addColorStop(0, sk ? 'rgba(255,236,180,1)' : 'rgba(255,253,230,1)'); g.addColorStop(.07, sk ? 'rgba(255,214,130,.95)' : 'rgba(255,250,210,.8)'); g.addColorStop(.25, sk ? 'rgba(255,180,110,.4)' : 'rgba(255,250,220,.3)'); g.addColorStop(1, 'rgba(255,230,180,0)'); } x.fillStyle = g; x.fillRect(0, 0, W, HH); }
  if (sk === 2 && !rn) { x.fillStyle = '#f5f2dc'; x.beginPath(); x.arc(sx, sy, HH * .032, 0, TAU); x.fill(); for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(255,255,255,${.25 + R() * .7})`; const r = .4 + R() * .9; x.fillRect(R() * W, R() * hz, r, r); } }
  for (let i = 0; i < (rn ? 9 : 5); i++) { const cx = R() * W * 1.1, cy = HH * (.05 + R() * .16), w = 40 + R() * 60; for (let k = 0; k < 7; k++) { const r = w * (.16 + R() * .15), X = cx + (k - 3) * w * .2, Y = cy + Math.abs(k - 3) * 2 + R() * 4; g = x.createRadialGradient(X - r * .3, Y - r * .4, 0, X, Y, r); const cc = sk === 2 ? '80,100,130' : rn ? '165,180,186' : sk ? '255,222,205' : '255,255,255'; g.addColorStop(0, `rgba(${cc},${sk === 2 ? .3 : .75})`); g.addColorStop(1, `rgba(${cc},0)`); x.fillStyle = g; x.beginPath(); x.arc(X, Y, r, 0, TAU); x.fill(); } }
  // 遠い山 → 林 → 丘（手前ほど、こく）
  const lay = [['#9cc4cf', '#c3a4b0', '#1d3350'], ['#7fb3a4', '#a48a8d', '#1a3a4a'], ['#69a878', '#8b8a60', '#173d3c']];
  lay.forEach((q, k) => { x.fillStyle = q[sk]; x.beginPath(); x.moveTo(0, HH * .5); for (let X = 0; X <= W + 6; X += 6) { const u = X / W * (wide ? 9 : 6); x.lineTo(X, hz - HH * (.12 - k * .035) - (Math.sin(u * 1.1 + k * 2.1) + Math.sin(u * 2.3 + k) * .45) * HH * .022); } x.lineTo(W, HH * .5); x.fill(); });
  for (let i = 0; i < (wide ? 46 : 26); i++) { const X = R() * W, u = X / W * (wide ? 9 : 6), Y = hz - HH * .05 - Math.sin(u * 1.1 + 4.2) * HH * .022 + R() * HH * .03, r = HH * (.014 + R() * .02); x.fillStyle = ['#3c7a55', '#6b6a45', '#0f2b30'][sk]; x.beginPath(); x.ellipse(X, Y, r, r * 1.25, 0, 0, TAU); x.fill(); x.fillStyle = ['rgba(170,215,130,.55)', 'rgba(255,190,110,.5)', 'rgba(110,150,170,.25)'][sk]; x.beginPath(); x.ellipse(X - r * .3, Y - r * .4, r * .55, r * .7, 0, 0, TAU); x.fill(); }
  // 草地
  const gr = [['#a9d46c', '#6bb04e', '#2f7d3c'], ['#d8b45e', '#93933f', '#44632c'], ['#2f6257', '#1c4b45', '#0b2a2b']][sk]; g = x.createLinearGradient(0, hz, 0, HH); g.addColorStop(0, gr[0]); g.addColorStop(.35, gr[1]); g.addColorStop(1, gr[2]); x.fillStyle = g; x.beginPath(); x.moveTo(0, hz); for (let X = 0; X <= W + 8; X += 8) x.lineTo(X, hz + Math.sin(X / W * 5 + 1) * HH * .012); x.lineTo(W, HH); x.lineTo(0, HH); x.fill();
  // 日なたのまだら
  for (let i = 0; i < 26; i++) { const Y = hz + 10 + R() * (HH - hz), q = (Y - hz) / (HH - hz), rx = 30 + q * 90; x.save(); x.translate(R() * W, Y); x.scale(1, .22); g = x.createRadialGradient(0, 0, 0, 0, 0, rx); const li = i % 2; g.addColorStop(0, li ? ['rgba(235,250,150,.3)', 'rgba(255,214,120,.3)', 'rgba(120,180,190,.13)'][sk] : 'rgba(10,60,40,.16)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, rx, 0, TAU); x.fill(); x.restore(); }
  // さく
  const fy = HH * .415, wood = ['#c89f6d', '#b98350', '#4a5560'][sk], wd = ['#8d6438', '#7a4a2a', '#2b3640'][sk]; const pst = wide ? 74 : 46; for (const o of [.35, .72]) { x.fillStyle = wd; x.fillRect(0, fy - HH * .05 * (1 - o) - 1, W, 4.5); x.fillStyle = wood; x.fillRect(0, fy - HH * .05 * (1 - o) - 2, W, 3); } for (let X = pst * .4; X < W; X += pst) { x.fillStyle = 'rgba(10,50,30,.25)'; x.beginPath(); x.ellipse(X + 9, fy + 2, 11, 2.4, 0, 0, TAU); x.fill(); const h = HH * .062; g = x.createLinearGradient(X - 3, 0, X + 4, 0); g.addColorStop(0, wood); g.addColorStop(1, wd); x.fillStyle = g; x.beginPath(); x.roundRect(X - 3, fy - h, 7, h + 2, 2); x.fill(); }
  // 草の葉
  const blade = (X, Y, l, cc, lw, cx) => { cx.strokeStyle = cc; cx.lineWidth = lw; cx.beginPath(); cx.moveTo(X, Y); cx.quadraticCurveTo(X + (R() - .4) * l * .3, Y - l * .6, X + (R() - .35) * l * .9, Y - l); cx.stroke(); }; x.lineCap = 'round';
  const bc = [['rgba(200,235,120,.55)', 'rgba(40,120,50,.4)', 'rgba(120,190,80,.55)'], ['rgba(255,215,120,.5)', 'rgba(70,80,30,.4)', 'rgba(190,170,70,.5)'], ['rgba(110,170,160,.35)', 'rgba(5,30,30,.5)', 'rgba(50,110,100,.45)']][sk]; const nb = Math.round(W * HH / 95); for (let i = 0; i < nb; i++) { const q = Math.pow(R(), .8), Y = hz + HH * .05 + q * (HH - hz); blade(R() * W, Y, 3 + q * 9, bc[i % 3], .7 + q * .9, x); }
  for (let i = 0; i < (wide ? 70 : 36); i++) { const q = R(), Y = hz + HH * .09 + q * HH * .5, X = R() * W, r = 1 + q * 1.8, cc = sk === 2 ? ['#8fb3c9', '#9fa8d0'] : ['#ffffff', '#ffe47a', '#ffc2d2']; for (let k = 0; k < 5; k++) { x.fillStyle = cc[i % cc.length]; x.beginPath(); x.arc(X + Math.cos(k * TAU / 5) * r, Y + Math.sin(k * TAU / 5) * r * .7, r * .7, 0, TAU); x.fill(); } x.fillStyle = '#f2a81d'; x.beginPath(); x.arc(X, Y, r * .5, 0, TAU); x.fill(); }
  decoDraw(x, sk);
  // 手前の草（つゆのこの前に重ねる）
  const [c2, x2] = mk(); fg = c2; x2.lineCap = 'round'; for (let i = 0; i < W / 2.6; i++) { const X = R() * W, e = Math.abs(X / W - .5) * 2, l = HH * (.03 + e * e * .075) * (0.6 + R() * .7); blade(X, HH + 3, l, [['#2c7a3a', '#4f9c41', '#8cc653'], ['#4d6329', '#7f8033', '#d0a44c'], ['#0a2526', '#123b39', '#2e6660']][sk][i % 3], 1.6 + R() * 1.6, x2); if (i % 6 === 0 && sk < 2) { x2.fillStyle = 'rgba(240,255,255,.9)'; x2.beginPath(); x2.arc(X, HH - l * .7, 1.6, 0, TAU); x2.fill(); } }
}
function decoDraw(x, sk) { const D = S.deco, Yb = HH * .43, u = HH / 362, dim = sk === 2 ? .55 : 1; x.save();
  const sh = (X, Y, r) => { x.fillStyle = 'rgba(10,45,25,.28)'; x.beginPath(); x.ellipse(X + r * .4, Y, r, r * .22, 0, 0, TAU); x.fill(); };
  if (D[2]) { const X = W * .8, Y = HH * .6, r = 44 * u; x.save(); x.translate(X, Y); x.scale(1, .36); let g = x.createRadialGradient(-r * .3, -r * .3, 0, 0, 0, r); g.addColorStop(0, sk === 2 ? '#5f86a8' : '#d6f2f7'); g.addColorStop(1, sk === 2 ? '#1c3d58' : '#4fa3bd'); x.fillStyle = '#6c7f52'; x.beginPath(); x.arc(0, 3, r * 1.12, 0, TAU); x.fill(); x.fillStyle = g; x.beginPath(); x.arc(0, 0, r, 0, TAU); x.fill(); x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineWidth = 2; x.beginPath(); x.arc(-r * .1, 0, r * .55, 3.4, 5); x.stroke(); x.restore(); for (let i = 0; i < 11; i++) { const a = i / 11 * TAU, px = X + Math.cos(a) * r * 1.08, py = Y + Math.sin(a) * r * .4; const g = x.createLinearGradient(px, py - 6, px, py + 5); g.addColorStop(0, sk === 2 ? '#7d8a94' : '#d9d4c6'); g.addColorStop(1, sk === 2 ? '#3b464e' : '#8c8674'); x.fillStyle = g; x.beginPath(); x.ellipse(px, py, 7 * u, 4.5 * u, 0, 0, TAU); x.fill(); } }
  if (D[0]) { const X = W * .16, Y = Yb + 6 * u; sh(X, Y + 5 * u, 30 * u); x.fillStyle = '#7a4a28'; x.beginPath(); x.roundRect(X - 28 * u, Y - 6 * u, 56 * u, 12 * u, 4); x.fill(); x.fillStyle = '#a56a3c'; x.fillRect(X - 28 * u, Y - 6 * u, 56 * u, 3 * u); for (let i = 0; i < 9; i++) { const px = X + (i - 4) * 6.2 * u, py = Y - (12 + i % 3 * 5) * u; x.strokeStyle = '#3f7f3a'; x.lineWidth = 1.6; x.beginPath(); x.moveTo(px, Y - 5 * u); x.lineTo(px, py); x.stroke(); x.fillStyle = ['#ff7f6e', '#ffd24a', '#fff'][i % 3]; for (let k = 0; k < 5; k++) { x.beginPath(); x.arc(px + Math.cos(k * 1.26) * 3 * u, py + Math.sin(k * 1.26) * 3 * u, 2.2 * u, 0, TAU); x.fill(); } x.fillStyle = '#b9772a'; x.beginPath(); x.arc(px, py, 1.6 * u, 0, TAU); x.fill(); } }
  if (D[1]) for (const [ox, k] of [[0, 1], [15, .66], [-13, .55]]) { const X = W * .93 + ox * u - 16 * u, Y = HH * .5 + (k < 1 ? 5 : 0) * u, r = 15 * k * u; sh(X, Y, r); let g = x.createLinearGradient(X - 5, 0, X + 6, 0); g.addColorStop(0, '#fff8e6'); g.addColorStop(1, '#cdb891'); x.fillStyle = g; x.beginPath(); x.roundRect(X - r * .3, Y - r * 1.2, r * .6, r * 1.25, 3); x.fill(); g = x.createRadialGradient(X - r * .4, Y - r * 1.7, 1, X, Y - r * 1.2, r * 1.3); g.addColorStop(0, '#ffb27a'); g.addColorStop(1, '#c4502f'); x.fillStyle = g; x.beginPath(); x.ellipse(X, Y - r * 1.15, r, r * .8, 0, Math.PI, TAU); x.fill(); x.fillStyle = '#fff3dd'; for (const q of [[-.5, -1.4, .12], [.1, -1.65, .15], [.52, -1.36, .1]]) { x.beginPath(); x.arc(X + q[0] * r, Y + q[1] * r, q[2] * r, 0, TAU); x.fill(); } }
  if (D[3]) { const X = W * .42, Y = Yb + 4 * u; sh(X + 6 * u, Y + 3, 30 * u); for (const [y, h] of [[-26, 5], [-19, 5], [-10, 5]]) { x.fillStyle = '#7b5230'; x.fillRect(X - 27 * u, Y + y * u + 2, 54 * u, h * u); x.fillStyle = '#c08d57'; x.fillRect(X - 27 * u, Y + y * u, 54 * u, (h - 1.5) * u); } x.fillStyle = '#5a5f66'; for (const o of [-22, 19]) x.fillRect(X + o * u, Y - 27 * u, 3.5 * u, 29 * u); }
  if (D[5]) { const X = W * .06 + 8 * u, Y = HH * .66; sh(X + 4, Y, 24 * u); x.strokeStyle = '#4b7f38'; x.lineWidth = 4 * u; x.beginPath(); x.moveTo(X, Y); x.quadraticCurveTo(X - 5 * u, Y - 40 * u, X + 3 * u, Y - 66 * u); x.stroke(); const g = x.createLinearGradient(X - 30 * u, Y - 90 * u, X + 34 * u, Y - 56 * u); g.addColorStop(0, '#b6e27d'); g.addColorStop(1, '#3f8a3f'); x.fillStyle = g; x.beginPath(); x.moveTo(X - 36 * u, Y - 58 * u); x.bezierCurveTo(X - 26 * u, Y - 96 * u, X + 30 * u, Y - 98 * u, X + 40 * u, Y - 55 * u); x.quadraticCurveTo(X + 3 * u, Y - 72 * u, X - 36 * u, Y - 58 * u); x.fill(); x.strokeStyle = 'rgba(30,90,40,.5)'; x.lineWidth = 1.4; for (const o of [-22, 0, 24]) { x.beginPath(); x.moveTo(X + 2 * u, Y - 88 * u); x.quadraticCurveTo(X + o * .7 * u, Y - 78 * u, X + o * u, Y - 65 * u); x.stroke(); } }
  if (D[7]) { const X = W * .6, Y = Yb + 5 * u; sh(X, Y, 18 * u); x.strokeStyle = '#6b4a2c'; x.lineWidth = 3 * u; for (const o of [-11, 0, 11]) { x.beginPath(); x.moveTo(X, Y - 26 * u); x.lineTo(X + o * u, Y); x.stroke(); } x.save(); x.translate(X, Y - 28 * u); x.rotate(-.6); const g = x.createLinearGradient(0, -6 * u, 0, 6 * u); g.addColorStop(0, '#e8c778'); g.addColorStop(1, '#8a5a1e'); x.fillStyle = g; x.beginPath(); x.roundRect(-14 * u, -5 * u, 34 * u, 10 * u, 2); x.fill(); x.fillStyle = '#4a5a6a'; x.fillRect(17 * u, -6.5 * u, 5 * u, 13 * u); x.restore(); }
  if (D[6]) { const X = W * .74, Y = HH * .4, h = 74 * u; sh(X, Y + 3, 22 * u); const g = x.createLinearGradient(X - 14 * u, 0, X + 16 * u, 0); g.addColorStop(0, sk === 2 ? '#8fa0b0' : '#fff3dd'); g.addColorStop(1, sk === 2 ? '#48586a' : '#c3a47c'); x.fillStyle = g; x.beginPath(); x.moveTo(X - 15 * u, Y + 3); x.lineTo(X - 8 * u, Y - h); x.lineTo(X + 8 * u, Y - h); x.lineTo(X + 15 * u, Y + 3); x.fill(); x.fillStyle = '#a3492f'; x.beginPath(); x.moveTo(X - 12 * u, Y - h + 2); x.quadraticCurveTo(X, Y - h - 26 * u, X + 12 * u, Y - h + 2); x.fill(); x.fillStyle = '#6b4427'; x.beginPath(); x.roundRect(X - 4 * u, Y - 14 * u, 8 * u, 17 * u, [4, 4, 0, 0]); x.fill(); x.fillStyle = sk === 2 ? '#ffd76a' : '#5d7f93'; x.beginPath(); x.arc(X, Y - h * .6, 3.5 * u, 0, TAU); x.fill(); }
  if (D[4]) for (const fx of [.3, .9]) { const X = W * fx, Y = HH * .455; x.fillStyle = '#5b4028'; x.fillRect(X - 1.8 * u, Y - 46 * u, 3.6 * u, 46 * u); x.fillRect(X, Y - 46 * u, 11 * u, 2.6 * u); x.fillStyle = '#3c4148'; x.beginPath(); x.roundRect(X + 5 * u, Y - 43 * u, 10 * u, 14 * u, 2); x.fill(); x.fillStyle = sk ? '#ffd76a' : '#ffeec0'; x.fillRect(X + 7 * u, Y - 40 * u, 6 * u, 9 * u); if (sk) { x.save(); x.globalCompositeOperation = 'lighter'; const g = x.createRadialGradient(X + 10 * u, Y - 35 * u, 0, X + 10 * u, Y - 35 * u, 60 * u); g.addColorStop(0, 'rgba(255,205,100,.65)'); g.addColorStop(1, 'rgba(255,190,90,0)'); x.fillStyle = g; x.fillRect(X - 60 * u, Y - 100 * u, 140 * u, 130 * u); x.restore(); } }
  x.restore(); }
// ----- 動き -----
function props(m) { const T = S.temp, r = m.ph.b, wet = S.rain ? 1 : 0; let w = r ? 25 : 15.5, c = r ? 1.1 : 5; w *= Math.pow(2, (20 - T) / 26); if (wet) w *= .88; if (m.fa > 0) { if (m.food === 'mint') w *= 1 + .35 * m.fa; if (m.food === 'honey') c *= 1 + 1.6 * m.fa; if (m.food === 'berry') w *= 1 - .16 * m.fa; } m.b.k = w * w; m.b.c = c; return m.size * (wet ? 1.1 : 1) * (.94 + .06 * clamp(T / 20, .6, 1.5)); }
function hop(m, dir, zdir, pw) { m.st = 'crouch'; m.ct = .2; m.jx = dir; m.jz = zdir; m.jp = pw || 1; if (dir) m.tf = dir > 0 ? 1 : -1; }
function update(dt) {
  now += dt; const sub = 8, h = dt / sub, M = S.mem, w = wx();
  for (const m of M) { const b = m.b, want = props(m); if (m.size < 1) { m.size = Math.min(1, m.size + dt * (m.size < .8 ? .07 : .02)); } b.size += (want - b.size) * Math.min(1, dt * 4); if (m.fa > 0) m.fa = Math.max(0, m.fa - dt / 70);
    b.f += clamp(m.tf - b.f, -dt * 5, dt * 5); m.joy = Math.max(0, m.joy - dt); m.wow = Math.max(0, m.wow - dt);
    let sy = 1 + Math.sin(now * 2 + m.id) * .015; if (m.st === 'crouch') { m.ct -= dt; sy = .84; if (m.ct <= 0) { m.st = 'air'; m.at = 0; sy = 1.1; const v = (m.ph.b ? 5.6 : 4) * m.jp; for (let i = 0; i < N; i++) { b.vy[i] += v; b.vx[i] += m.jx * 1.7; } } } else if (m.st === 'air') { m.at += dt; sy = m.at < .16 ? 1.12 : 1; if (!m.b.grab) m.z = clamp(m.z + m.jz * dt * .32, 0, 1); if (m.at > .3 && b.gnd) { m.st = 'idle'; m.jz = 0; m.next = Math.max(m.next, now + .8 + Math.random() * 3.4); } if (m.at > 3) m.st = 'idle'; }
    b.sy += (sy - b.sy) * Math.min(1, dt * 22); b.sx = 1 / b.sy; setQ(b);
    // 行き先を決める
    if (!b.grab && m.st === 'idle' && b.gnd && now > m.next && !(meet && (meet.a === m || meet.b === m))) { const fo = foods.length && foods.reduce((a, q) => { const d = Math.hypot(q.x - b.cx, (q.z - m.z) * 6); return d < a.d ? { d, q } : a; }, { d: 5.5 }).q; if (fo) { const dx = fo.x - b.cx, dz = fo.z - m.z; if (Math.abs(dx) < 1.15 && Math.abs(dz) < .13) eat(m, fo); else { hop(m, clamp(dx, -1, 1), clamp(dz * 9, -1, 1), .85); m.next = now + .15; } } else { let bs = -1, dx = 0, dz = 0; for (let k = 0; k < 5; k++) { const ex = Math.random() * 2 - 1, ez = Math.random() * 2 - 1, X = b.cx + ex * 1.5, Z = m.z + ez * .16; if (X < 1.1 || X > w - 1.1 || Z < 0 || Z > .96) continue; let d = 3; for (const o of M) if (o !== m) d = Math.min(d, Math.hypot(o.b.cx - X, (o.z - Z) * 9)); if (d > bs) { bs = d; dx = ex; dz = ez; } } hop(m, dx, dz, .7 + Math.random() * .4); m.next = now + 1.5 + Math.random() * 4; } }
    m.la += m.lv * dt; m.lv += (-m.la * 90 - m.lv * 5 - (b.vcx - (m.pvx || 0)) * 5) * dt * 1; m.la = clamp(m.la, -.9, .9); m.pvx = b.vcx; b.hit = 0; }
  const near = []; for (let i = 0; i < M.length; i++) for (let j = i + 1; j < M.length; j++) { const a = M[i], b = M[j], dz = Math.abs(a.z - b.z), dx = Math.abs(a.b.cx - b.b.cx); if (dx < 2.4 && dz < .1) near.push(a.b, b.b); if (dx < 1.9 && dz < .1 && !a.b.grab && !b.b.grab && !(meet && (meet.a === a || meet.b === a))) { const s = (a.z < b.z || (a.z === b.z && a.id < b.id) ? -1 : 1) * dt * .05; a.z = clamp(a.z + s, 0, 1); b.z = clamp(b.z - s, 0, 1); } }
  for (let s = 0; s < sub; s++) { for (let i = 0; i < near.length; i += 2) { press(near[i], near[i + 1], h); press(near[i + 1], near[i], h); } for (const m of M) step(m.b, h); }
  for (const m of M) { const b = m.b; if (b.cx < .9) for (let i = 0; i < N; i++) b.vx[i] += (0.9 - b.cx) * 30 * dt; if (b.cx > w - .9) for (let i = 0; i < N; i++) b.vx[i] -= (b.cx - w + .9) * 30 * dt; if (!(Math.abs(b.cx) < 200) || !(Math.abs(b.cy) < 60)) { m.x = w / 2; const f = b.f; m.b = mkSoft(w / 2, .5, m.size, f); } m.x = b.cx; if (b.hit < -4.5) { sLand(m, -b.hit); if (b.hit < -7) puff(m); } }
  // 食べもの・粒・生まれる露
  for (const q of foods) { q.y = Math.max(0, q.y - q.v * dt); q.v += 16 * dt; q.t += dt; } foods = foods.filter(q => q.n > 0 && q.t < 25);
  for (const p of parts) { p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += (p.g || 0) * dt; } parts = parts.filter(p => p.t < p.l); if (parts.length > 170) parts.splice(0, parts.length - 170);
  if (meet) meetStep(dt); if (S.rain && !CALM && ticks % 2 === 0) parts.push({ k: 'rip', x: Math.random() * W, y: gy(Math.random()), vx: 0, vy: 0, t: 0, l: .5 });
  if (S.sky === 2 && ticks % 14 === 0) parts.push({ k: 'fly', x: Math.random() * W, y: HH * (.35 + Math.random() * .6), vx: (Math.random() - .5) * 14, vy: -5 - Math.random() * 6, t: 0, l: 3.2 });
  cam.z += (cam.tz - cam.z) * Math.min(1, dt * 4); ticks++; if (ticks % 240 === 0) save();
}
const scr = (m, y) => [m.b.cx * U, gy(m.z) - (y || 0) * U * sz(m.z)];
function puff(m) { const p = scr(m, 0); for (let i = 0; i < 5; i++) parts.push({ k: 'dew', x: p[0] + (Math.random() - .5) * 46, y: p[1], vx: (Math.random() - .5) * 60, vy: -40 - Math.random() * 40, g: 260, t: 0, l: .45 }); }
function star(x, y, n, col) { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = 30 + Math.random() * 110; parts.push({ k: 'pet', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 50, g: 90, t: 0, l: 1 + Math.random() * .9, c: col || ['#ffd766', '#ff9db4', '#8fd6ff', '#fff'][i % 4], r: Math.random() * 6 }); } }
function eat(m, q) { q.n--; m.food = q.k; m.fa = 1; m.fed = (m.fed || 0) + 1; m.size = Math.min(1, m.size + .3); m.joy = 1.4; for (let i = 0; i < N; i++) m.b.vy[i] += 1.6; m.next = now + 1.6; const p = scr(m, 1); star(p[0], p[1], 5, hs(TINT[q.k], 10, 1)); tone(520, .1, .1, 'triangle', 700); tone(700, .12, .08, 'triangle', 900, .1); }
// ----- 会わせる -----
const adult = m => m.size >= .74;
function doMeet(a, b) { if (meet || !a || !b || a === b || S.won) return false; if (!adult(a) || !adult(b)) { tip('まだ小さい子です。えさをあげると、すぐ大きくなるよ。'); return false; } const w = wx(), mx = clamp((a.b.cx + b.b.cx) / 2, 2.2, w - 2.2), z = clamp((a.z + b.z) / 2, .15, .85); if (a.b.cx > b.b.cx) [a, b] = [b, a]; meet = { a, b, t: 0, x: mx, z, ph: 0, kids: [] }; slot = [a, b]; a.tf = 1; b.tf = -1; hideWin(); refreshPair(); tip('草の露に、光のたねが 1つずつ…'); return true; }
function meetStep(dt) { const M = meet; M.t += dt; const pull = (m, x) => { m.z += (M.z - m.z) * Math.min(1, dt * 6); const d = x - m.b.cx; for (let i = 0; i < N; i++) m.b.vx[i] += clamp(d * 26 - m.b.vcx * 7, -40, 40) * dt; m.joy = .3; m.next = now + 1; };
  if (M.ph < 2) { pull(M.a, M.x - 1.02); pull(M.b, M.x + 1.02); } if (M.ph === 0 && (M.t > .75 && M.a.b.gnd && M.b.b.gnd || M.t > 2.2)) { M.ph = 1; M.t = 0; for (const m of [M.a, M.b]) { const p = scr(m, .5); for (let i = 0; i < 9; i++) parts.push({ k: 'seed', x0: p[0], y0: p[1], i: i % KIDS, t: -i * .05, l: .75, x: p[0], y: p[1], vx: 0, vy: 0, c: HSL[m.ph.c] }); } tone(440, .5, .06, 'sine', 880); }
  if (M.ph === 1 && M.t > 1.15) { M.ph = 2; M.t = 0; S.n++; for (let i = 0; i < KIDS; i++) M.kids.push(cross(M.a.g, M.b.g, Math.random)); }
  if (M.ph === 2) { const i = M.kids.length - 1; if (M.t > .24 && i >= 0) { M.t = 0; const g = M.kids.pop(), k = i, m = newMem(g, clamp(M.x + (k - 1) * 1.25, 1, wx() - 1), clamp(M.z + .17, 0, 1), .5, [M.a.id, M.b.id]); room(); S.mem.push(wake(m)); m.b.f = m.tf = k ? -1 : 1; for (let q = 0; q < N; q++) { m.b.vy[q] = 4.5; m.b.vx[q] = (k - 1) * .6; } learn(m, M.a, M.b); m.nw = 1; const id = phId(m.ph), isN = !S.zu[id]; S.zu[id] = (S.zu[id] || 0) + 1; const p = scr(m, .4); star(p[0], p[1], 7, hs(HSL[m.ph.c], 14, 1)); sBorn(k); (M.out = M.out || []).push({ m, isN }); } if (i < 0 && M.t > .5) finishMeet(); } }
function finishMeet() { const M = meet, o = M.out; meet = null; hop(M.a, -.8, -.9, .8); hop(M.b, .8, -.9, .8); const hit = o.find(q => fits(q.m.ph, S.req.w)); $('askN').textContent = S.n + '回'; if (hit) win(hit.m); else { const nw = o.filter(q => q.isN).length, best = o.reduce((a, q) => Math.max(a, Object.keys(S.req.w).filter(k => S.req.w[k] === q.m.ph[k]).length), 0), need = Object.keys(S.req.w).length; tip(o.map(q => COL[q.m.ph.c]).join('・') + ' が生まれた！' + (nw ? ` 図かんに ${nw}しゅるい ふえたよ。` : best === need - 1 && need > 1 ? ' おしい、あと1つ！' : '')); } refreshPair(); refreshAll(); save(); }
function room() { while (S.mem.length >= FMAX) { const cnt = {}; for (const m of S.mem) cnt[phId(m.ph)] = (cnt[phId(m.ph)] || 0) + 1; const c = S.mem.filter(m => !slot.includes(m) && !(drag && drag.m === m) && !(meet && (meet.a === m || meet.b === m || (meet.out || []).some(q => q.m === m)))).sort((a, b) => cnt[phId(b.ph)] - cnt[phId(a.ph)] || a.id - b.id)[0]; S.mem.splice(S.mem.indexOf(c), 1); S.hill.push(c); if (S.hill.length > 40) S.hill.shift(); } }
const starsOf = (n, lv) => n <= PAR[lv] ? 3 : n <= PAR[lv] * 2 ? 2 : 1;
function win(m) { const st = starsOf(S.n, S.lv); S.won = 1; S.star += st; S.done++; if (!S.best[S.lv] || S.n < S.best[S.lv]) S.best[S.lv] = S.n; m.star = 1; m.joy = 6; hop(m, 0, 0, 1.6); const p = scr(m, .5); star(p[0], p[1], CALM ? 12 : 46); sWin(); if (!CALM) { cam.tz = 1.22; cam.x = p[0]; cam.y = p[1]; setTimeout(() => cam.tz = 1, 1900); }
  const got = DECO.filter((d, i) => S.star >= d[1] && S.deco[i] === undefined); DECO.forEach((d, i) => { if (S.star >= d[1] && S.deco[i] === undefined) S.deco[i] = 1; }); const el = $('sbWin'); el.innerHTML = `<b>会えた！</b><span>${'★'.repeat(st)}${'☆'.repeat(3 - st)}</span><small>${S.n}回で ${wantText(S.req.w)}</small>${got.length ? '<br><small>かざり「' + got[0][0] + '」が ふえた</small>' : ''}`; el.hidden = false; tip(st === 3 ? 'みごと！ よろこんでくれたよ。' : 'ありがとう！ よろこんでくれたよ。'); $('bNext').hidden = false; $('bMeet').hidden = true; if (window.ShareCounter) { } }
function hideWin() { $('sbWin').hidden = true; }
// ----- 描く -----
function draw() {
  mkBg(); const c = ctx; c.setTransform(dpr, 0, 0, dpr, 0, 0); if (cam.z > 1.002) { c.translate(cam.x, cam.y); c.scale(cam.z, cam.z); c.translate(-cam.x, -cam.y); } c.drawImage(bg, 0, 0, W, HH); const nt = S.sky === 2 ? 1 : 0;
  if (S.deco[6]) { const u = HH / 362, X = W * .74, Y = HH * .4 - 70 * u; c.save(); c.translate(X, Y); c.rotate(now * (S.rain ? 1.6 : .7)); for (let i = 0; i < 4; i++) { c.rotate(TAU / 4); c.fillStyle = nt ? '#93a6b8' : '#fff8e8'; c.strokeStyle = '#7a5733'; c.lineWidth = 1.2; c.beginPath(); c.rect(1.5 * u, -34 * u, 9 * u, 29 * u); c.fill(); c.stroke(); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -35 * u); c.stroke(); } c.fillStyle = '#5b3a20'; c.beginPath(); c.arc(0, 0, 3 * u, 0, TAU); c.fill(); c.restore(); }
  const L = S.mem.slice().sort((a, b) => a.z - b.z), tilt = m => ({ col: bodyCol(m.ph.c, m.food, m.fa), ph: m.ph, night: nt, seeds: m.seeds, t: now, fed: clamp((m.fed || 0) / 2, 0, 1), leafA: m.la, face: m.joy > 0 ? 'joy' : m.wow > 0 || m.b.grab ? 'wow' : '', blink: (now + m.bl) % 3.8 < .13, lite });
  const os = L.map(tilt); L.forEach((m, i) => drawShadow(c, m.b, m.b.cx * U, gy(m.z), U * sz(m.z), os[i].col, nt));
  for (const [k, m] of slot.entries()) if (m && S.mem.includes(m)) { const s = U * sz(m.z), X = m.b.cx * U, Y = gy(m.z); c.strokeStyle = ['#fff', '#ffe27a'][k]; c.lineWidth = 2.6; c.setLineDash([7, 5]); c.lineDashOffset = -now * 14; c.beginPath(); c.ellipse(X, Y + 2, 1.35 * s * m.b.size, .4 * s * m.b.size, 0, 0, TAU); c.stroke(); c.setLineDash([]); }
  const fd = foods.slice().sort((a, b) => a.z - b.z); let fi = 0; const food = q => { const s = U * sz(q.z), X = q.x * U, Y = gy(q.z) - q.y * s; c.fillStyle = 'rgba(10,45,25,.3)'; c.beginPath(); c.ellipse(X + 4, gy(q.z) + 2, .3 * s, .08 * s, 0, 0, TAU); c.fill(); const t = TINT[q.k], r = .26 * s * (.6 + .4 * q.n / 3); const g = c.createRadialGradient(X - r * .4, Y - r * 1.4, 0, X, Y - r, r * 1.1); g.addColorStop(0, hs(t, 30, 1)); g.addColorStop(1, hs(t, -14, 1)); c.fillStyle = g; if (q.k === 'mint') { c.save(); c.translate(X, Y); c.rotate(.5); leafShape(c, r * 2.6, r * 1.1); c.fill(); c.restore(); } else if (q.k === 'berry') for (const o of [[-.7, 0], [.7, .05], [0, -.9]]) { c.beginPath(); c.arc(X + o[0] * r, Y - r + o[1] * r, r * .75, 0, TAU); c.fill(); } else { c.beginPath(); c.ellipse(X, Y - r * .7, r * 1.3, r * .8, 0, 0, TAU); c.fill(); } c.fillStyle = 'rgba(255,255,255,.85)'; c.beginPath(); c.arc(X - r * .4, Y - r * 1.2, r * .18, 0, TAU); c.fill(); };
  L.forEach((m, i) => { while (fi < fd.length && fd[fi].z < m.z) food(fd[fi++]); drawBody(c, m.b, m.b.cx * U, gy(m.z), U * sz(m.z), os[i]); if (m.nw && m.size < .8) { } if (m.star && S.won) { const p = scr(m, m.b.cy + 1.15 * m.b.size); c.fillStyle = '#ffe27a'; c.strokeStyle = '#8a5200'; c.lineWidth = 1.5; c.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 4 : 9, a = k * Math.PI / 5 - Math.PI / 2; c.lineTo(p[0] + Math.cos(a) * r, p[1] - 4 + Math.sin(now * 4) * 3 + Math.sin(a) * r); } c.closePath(); c.fill(); c.stroke(); } }); while (fi < fd.length) food(fd[fi++]);
  for (const [k, m] of slot.entries()) if (m && S.mem.includes(m)) { const p = scr(m, 0); const y = Math.min(...m.b.y.map(v => -v)) * U * sz(m.z) + p[1] - .16 * U * sz(m.z) * m.size - 9; c.fillStyle = 'rgba(20,50,32,.85)'; c.beginPath(); c.arc(p[0], y, 9, 0, TAU); c.fill(); c.fillStyle = ['#fff', '#ffe27a'][k]; c.font = '900 12px sans-serif'; c.textAlign = 'center'; c.fillText(k + 1, p[0], y + 4.3); }
  if (meet && meet.ph > 0) { const s = U * sz(meet.z + .17), Y = gy(clamp(meet.z + .17, 0, 1)); c.strokeStyle = nt ? '#3e7a68' : '#4c9a3f'; c.lineWidth = 3; c.lineCap = 'round'; const n = meet.ph === 1 ? KIDS : meet.kids.length; c.beginPath(); c.moveTo(meet.x * U - 2 * s, Y + 4); c.quadraticCurveTo(meet.x * U, Y - .75 * s, meet.x * U + 2 * s, Y + 4); c.stroke(); for (let i = 0; i < n; i++) { const X = (meet.x + (i - 1) * 1.05) * U, r = Math.max(.5, s * .34 * (meet.ph === 1 ? clamp(meet.t, 0, 1) : 1) + Math.sin(now * 20 + i) * .6), YY = Y - .36 * s - r * .2; let g = c.createRadialGradient(X + r * .3, YY + r * .35, 0, X, YY, r); g.addColorStop(0, 'rgba(255,250,200,.98)'); g.addColorStop(.55, 'rgba(215,245,245,.75)'); g.addColorStop(1, 'rgba(150,215,225,.75)'); c.fillStyle = g; c.beginPath(); c.arc(X, YY, r, 0, TAU); c.fill(); c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 1.3; c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.arc(X - r * .35, YY - r * .4, r * .2, 0, TAU); c.fill(); } }
  for (const p of parts) { const a = clamp(1 - p.t / p.l, 0, 1); if (p.k === 'pet') { c.save(); c.translate(p.x, p.y); c.rotate(p.r + p.t * 5); c.globalAlpha = Math.min(1, a * 1.8); c.fillStyle = p.c; c.beginPath(); c.ellipse(0, 0, 5, 2.8, 0, 0, TAU); c.fill(); c.restore(); } else if (p.k === 'dew') { c.fillStyle = `rgba(235,252,255,${a})`; c.beginPath(); c.arc(p.x, p.y, 1.8, 0, TAU); c.fill(); } else if (p.k === 'ring') { c.strokeStyle = `rgba(255,255,255,${a * .9})`; c.lineWidth = 3 * a; c.beginPath(); c.arc(p.x, p.y, 8 + (1 - a) * 26, 0, TAU); c.stroke(); } else if (p.k === 'rip') { c.strokeStyle = `rgba(225,242,250,${a * .6})`; c.lineWidth = 1; c.beginPath(); c.ellipse(p.x, p.y, 2 + (1 - a) * 8, 1 + (1 - a) * 2.4, 0, 0, TAU); c.stroke(); } else if (p.k === 'fly') { const r = 9; c.globalAlpha = Math.sin(clamp(p.t / p.l, 0, 1) * Math.PI) * .9; c.drawImage(glow, p.x + Math.sin(p.t * 3) * 6 - r, p.y - r, r * 2, r * 2); c.globalAlpha = 1; } else if (p.k === 'seed' && meet && p.t > 0) { const u = clamp(p.t / p.l, 0, 1), e = u * u * (3 - 2 * u), tx = (meet.x + (p.i - 1) * 1.05) * U, ty = gy(clamp(meet.z + .17, 0, 1)) - .4 * U, X = mix(p.x0, tx, e), Y = mix(p.y0, ty, e) - Math.sin(e * Math.PI) * 42, r = 11; c.drawImage(glow, X - r, Y - r, r * 2, r * 2); c.fillStyle = hs(p.c, 6, .95); c.beginPath(); c.arc(X, Y, 3.4, 0, TAU); c.fill(); } }
  if (drag && drag.over) { const m = drag.over, s = U * sz(m.z); c.strokeStyle = '#ffe27a'; c.lineWidth = 4; c.beginPath(); c.ellipse(m.b.cx * U, gy(m.z), 1.5 * s, .48 * s, 0, 0, TAU); c.stroke(); }
  c.drawImage(fg, 0, fg.height * .82, fg.width, fg.height * .18, 0, HH * .82, W, HH * .18);
  if (S.rain) { c.strokeStyle = nt ? 'rgba(170,200,225,.34)' : 'rgba(240,250,255,.5)'; c.lineWidth = 1.1; c.beginPath(); const n = CALM ? 30 : Math.round(W / 5); for (let i = 0; i < n; i++) { const X = (i * 97.3 + now * 60) % (W + 40) - 20, Y = (i * 53.7 + now * (520 + i % 7 * 40)) % (HH + 40) - 20; c.moveTo(X, Y); c.lineTo(X - 3, Y + 13); } c.stroke(); }
  if (kbd && document.activeElement === cvs) { const m = S.mem[(kbd - 1) % S.mem.length]; if (m) { const p = scr(m, .6); c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.arc(p[0], p[1], 34, 0, TAU); c.stroke(); } }
}
// ----- 画面の表示 -----
let tipT = 0; function tip(t) { $('sbTip').textContent = t; $('sbTip').hidden = !t; clearTimeout(tipT); tipT = setTimeout(() => $('sbTip').hidden = true, 5200); }
function showReq() { const r = S.req; mini($('askCv'), { c: r.w.c === undefined ? 3 : r.w.c, p: r.w.p === undefined ? 0 : r.w.p, b: r.w.b || 0, l: r.w.l || 0 }, { w: 64, h: 52, seed: 9, col: r.w.c === undefined ? [42, 22, 80] : 0, plain: r.w.p === undefined }); $('askWho').textContent = r.who + (r.w.c === undefined ? '・色は自由' : ''); $('askT').textContent = '「' + wantText(r.w) + 'に 会いたい」'; $('askN').textContent = S.n + '回'; $('askPar').textContent = `★3は${PAR[S.lv]}回まで`; $('bNext').hidden = !S.won; $('bMeet').hidden = !!S.won; }
function gHtml(m) { const open = S.lv === 0; return '<div class="sb-g">' + m.g.map((p, i) => { const d = p[0] + p[1], k = open ? (d === 2 ? 3 : d === 1 ? 1 : 2) : m.kr[i]; return `<span>${GN[i]}<i class="${k === 2 ? '' : 'd'}"></i>${k === 0 ? '<i class="u">?</i>' : `<i class="${k === 3 ? 'd' : ''}"></i>`}</span>`; }).join('') + '</div>'; }
function refreshPair() { slot = slot.map(m => m && S.mem.includes(m) ? m : null); ['slA', 'slB'].forEach((id, k) => { const m = slot[k], el = $(id); el.className = 'sb-slot' + (m ? ' f' : ''); if (!m) { el.innerHTML = `<div class="em">${k + 1}ひきめを<br>牧場で タップ</div>`; return; } el.innerHTML = `<canvas></canvas><div class="tr">${m.ph.c === 3 ? 'とうめい' : COL[m.ph.c]}・${PAT[m.ph.p]}<br>${BNC[m.ph.b]}・${LEAF[m.ph.l]}</div>` + gHtml(m); mini(el.firstChild, m.ph, { seed: m.id, f: k ? -1 : 1 }); });
  const [a, b] = slot, ok = a && b && !meet && !S.won; $('bMeet').disabled = !ok; $('bMeet').textContent = meet ? '生まれるよ…' : a && b ? 'この2ひきを 会わせる' : a || b ? 'もう1ぴき えらんでね' : '2ひきを えらんでね'; let t = '';
  if (a && b && !S.won) { if (S.lv === 2) t = '●＝顕性　○＝潜性　？＝まだ分からない。見こみは、自分で考えてみよう。'; else { const w = S.req.w, [lo, hi] = S.lv === 0 ? [chance(a.g, b.g, w), chance(a.g, b.g, w)] : range(a, b, w); t = lo === 1 ? `「${wantText(w)}」が <b>かならず 生まれます</b>。` : `「${wantText(w)}」が生まれる見こみは、1ぴきにつき <b>${lo === hi ? frac(lo) : frac(lo) + ' 〜 ' + frac(hi)}</b>` + (hi === 0 ? '。この組では生まれません。' : lo !== hi ? '（？の中身しだい）' : '') ; } } $('sbPr').innerHTML = t; }
function refreshAll() { $('sStar').textContent = S.star; $('sDone').textContent = S.done; $('sBest').textContent = S.best[S.lv] ? S.best[S.lv] + '回' : '—'; $('sZu').textContent = Object.keys(S.zu).length + '/32'; const z = $('sbZu'); if (!z.children.length) for (let i = 0; i < 32; i++) { const d = document.createElement('div'); d.append(document.createElement('canvas'), document.createElement('span')); z.append(d); }
  [...z.children].forEach((d, i) => { const f = idPh(i), h = !!S.zu[i], st = h ? '1' : '0'; if (d.dataset.s !== st) { d.dataset.s = st; mini(d.firstChild, f, { w: 74, h: 56, hide: !h, seed: i + 3 }); d.className = h ? '' : 'no'; d.lastChild.innerHTML = h ? `${COL[f.c]}<br>${PAT[f.p]}<br>${BNC[f.b]}<br>${LEAF[f.l]}` : 'まだ<br>会ってない'; } d.classList.toggle('tg', !S.won && fits(f, S.req.w)); });
  $('sbDeco').innerHTML = DECO.map((d, i) => S.deco[i] === undefined ? `<button type="button" disabled>${d[0]}<small>★${d[1]}で もらえる</small></button>` : `<button type="button" data-deco="${i}" class="${S.deco[i] ? 'on' : ''}" aria-pressed="${!!S.deco[i]}">${d[0]}<small>${S.deco[i] ? '出している' : 'しまっている'}</small></button>`).join('');
  $('hillBox').hidden = !S.hill.length; const hb = $('sbHill'); hb.innerHTML = ''; S.hill.slice().reverse().forEach(m => { const b = document.createElement('button'); b.type = 'button'; b.dataset.hill = m.id; const c = document.createElement('canvas'); b.append(c, document.createTextNode(BNC[m.ph.b])); mini(c, m.ph, { w: 74, h: 54, seed: m.id }); hb.append(b); });
  document.querySelectorAll('[data-lv]').forEach(b => b.classList.toggle('on', +b.dataset.lv === S.lv)); document.querySelectorAll('[data-sky]').forEach(b => b.classList.toggle('on', +b.dataset.sky === S.sky)); $('bRain').classList.toggle('on', !!S.rain); $('bRain').setAttribute('aria-pressed', !!S.rain); $('bRain').textContent = S.rain ? '雨を やめる' : '雨を ふらせる'; $('rTemp').value = S.temp; $('vTemp').textContent = S.temp + '℃'; }
// ----- さわる -----
function pickAt(X, Y) { let best = null, bd = 1e9; for (const m of S.mem) { const s = U * sz(m.z), dx = (X - m.b.cx * U) / (1.3 * s * m.b.size + 6), dy = (Y - (gy(m.z) - m.b.cy * s)) / (.85 * s * m.b.size + 8), d = dx * dx + dy * dy; if (d < 1 && d - m.z * .3 < bd) { bd = d - m.z * .3; best = m; } } return best; }
const toW = (m, X, Y) => { const s = U * sz(m.z); return [m.b.cx + (X - m.b.cx * U) / s, (gy(m.z) - Y) / s]; };
const pos = e => { const r = cvs.getBoundingClientRect(); return [(e.clientX - r.left) * W / r.width, (e.clientY - r.top) * HH / r.height]; };
cvs.addEventListener('touchstart', e => { const t = e.touches[0]; const [X, Y] = pos(t); if (pickAt(X, Y) && e.cancelable) e.preventDefault(); }, { passive: false });
function select(m) { if (S.won) return; if (slot[0] === m || slot[1] === m) return; if (!slot[0]) slot[0] = m; else if (!slot[1]) slot[1] = m; else slot = [slot[1], m]; refreshPair(); }
cvs.addEventListener('pointerdown', e => { const [X, Y] = pos(e), m = pickAt(X, Y); if (!m) { if (tool in TINT) giveFood(X, Y); drag = null; return; } if (drag) return; try { cvs.setPointerCapture(e.pointerId); } catch (_) { } const [wX, wY] = toW(m, X, Y); drag = { m, X, Y, x0: X, y0: Y, t: performance.now(), id: e.pointerId, mv: 0 };
  if (tool === 'hand') { poke(m.b, wX, wY, 7); m.wow = .5; sPoke(m); parts.push({ k: 'ring', x: X, y: Y, vx: 0, vy: 0, t: 0, l: .35 }); } else if (tool in TINT) { eat(m, { k: tool, n: 1 }); drag = null; } });
cvs.addEventListener('pointermove', e => { if (!drag || e.pointerId !== drag.id) return; const [X, Y] = pos(e), m = drag.m; drag.mv += Math.hypot(X - drag.X, Y - drag.Y); const dX = X - drag.X; drag.X = X; drag.Y = Y;
  if (tool === 'pet') { const [wX, wY] = toW(m, X, Y); for (let i = 0; i < N; i++) { const d = Math.hypot(m.b.x[i] - wX, m.b.y[i] - wY), w = Math.exp(-d * d * 3); m.b.vx[i] += clamp(dX * .22, -2, 2) * w; m.b.vy[i] -= .5 * w; } m.joy = 1.2; m.next = now + 2; if (Math.random() < .25) { parts.push({ k: 'pet', x: X, y: Y, vx: (Math.random() - .5) * 40, vy: -40, g: 30, t: 0, l: .8, c: '#fff', r: 1 }); tone(600 + Math.random() * 200, .12, .03, 'sine'); } return; }
  if (tool !== 'hand') return; if (!m.b.grab && Math.hypot(X - drag.x0, Y - drag.y0) > 7) { const [wX, wY] = toW(m, drag.x0, drag.y0); grabAt(m.b, wX, clamp(wY, .1, 1.1)); m.st = 'idle'; m.next = 1e9; cvs.style.cursor = 'grabbing'; } if (m.b.grab) moveGrab(); });
function setZ(m, z) { const y0 = gy(m.z) - m.b.cy * U * sz(m.z), n = (gy(z) - y0) / (U * sz(z)) - m.b.cy; m.z = z; const lo = Math.min(...m.b.y), d = Math.max(n, -lo); for (let i = 0; i < N; i++) m.b.y[i] += d; m.b.cy += d; }
function moveGrab() { const m = drag.m, { X, Y } = drag; const yg = gy(m.z); if (Y > yg - 6) m.z = clamp(((Y + 6) / HH - .44) / .47, 0, 1); const [wX, wY] = toW(m, clamp(X, 8, W - 8), clamp(Y, 24, HH)); m.b.grab.x = wX; m.b.grab.y = Math.max(.15, wY); drag.over = null; let bd = 46; for (const o of S.mem) if (o !== m) { const s = U * sz(o.z), d = Math.hypot(X - o.b.cx * U, (Y - (gy(o.z) - .6 * s)) * .8); if (d < bd) { bd = d; drag.over = o; } } }
function release(e) { if (!drag || (e && e.pointerId !== drag.id)) return; const d = drag, m = d.m; drag = null; cvs.style.cursor = ''; if (m.b.grab) { m.b.grab = null; m.next = now + 1.6; if (d.over && S.mem.includes(d.over)) { setZ(m, clamp(d.over.z + .02, 0, 1)); slot = m.b.cx < d.over.b.cx ? [m, d.over] : [d.over, m]; refreshPair(); if (!doMeet(m, d.over)) refreshPair(); } else m.wow = .6; } else if (tool === 'hand' && d.mv < 14) select(m); }
cvs.addEventListener('pointerup', release); cvs.addEventListener('pointercancel', release);
function giveFood(X, Y) { if (Y < gy(0) - 14) return; foods.push({ k: tool, x: X / U, z: clamp((Y / HH - .44) / .47, 0, 1), y: 2.4, v: 0, n: 3, t: 0 }); if (foods.length > 6) foods.shift(); tone(300, .1, .06, 'sine', 200); }
cvs.addEventListener('keydown', e => { const n = S.mem.length; if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { kbd = kbd ? (kbd - 1 + (e.key === 'ArrowRight' ? 1 : n - 1)) % n + 1 : 1; e.preventDefault(); } else if ((e.key === 'Enter' || e.key === ' ') && kbd) { const m = S.mem[(kbd - 1) % n]; poke(m.b, m.b.cx, m.b.cy + .5, 7); sPoke(m); select(m); e.preventDefault(); } });
$('bMeet').addEventListener('click', () => { if (doMeet(slot[0], slot[1])) cvs.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); });
$('bNext').addEventListener('click', () => { hideWin(); S.mem.forEach(m => m.star = 0); newReq(); refreshPair(); refreshAll(); tip(wantText(S.req.w) + 'は、だれと だれから？'); });
$('bOther').addEventListener('click', () => { hideWin(); newReq(); refreshPair(); refreshAll(); });
$('bSnd').addEventListener('click', () => { snd = !snd; if (snd) { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); AC.resume(); setTimeout(() => tone(520, .2, .12, 'sine', 780), 40); } $('bSnd').textContent = snd ? '音 入' : '音 切'; $('bSnd').setAttribute('aria-pressed', snd); });
$('bRain').addEventListener('click', () => { S.rain = S.rain ? 0 : 1; refreshAll(); tip(S.rain ? '水をすって、少し大きく、やわらかくなるよ。' : '晴れたよ。'); });
$('rTemp').addEventListener('input', e => { S.temp = +e.target.value; $('vTemp').textContent = S.temp + '℃'; });
$('bReset').addEventListener('click', () => { if (!confirm('いまの牧場を消して、はじめから作りますか？')) return; hideWin(); slot = [null, null]; meet = null; fresh(); newReq(true); refreshPair(); refreshAll(); });
document.addEventListener('click', e => { const q = k => e.target.closest('[data-' + k + ']'); let b; if (b = q('tool')) { tool = b.dataset.tool; document.querySelectorAll('[data-tool]').forEach(x => x.classList.toggle('on', x === b)); tip({ hand: 'おすと ふるえる。つまんで 持ち上げられるよ。', pet: '体の上で、指を ゆっくり動かしてね。', honey: '花のみつ：金色になって、ねばりが ふえる。', berry: '赤い実：赤っぽくなって、やわらかくなる。', mint: 'すずし草：緑っぽくなって、かたくなる。' }[tool]); }
  else if (b = q('lv')) { if (S.lv !== +b.dataset.lv) { S.lv = +b.dataset.lv; hideWin(); newReq(); refreshPair(); refreshAll(); } } else if (b = q('sky')) { S.sky = +b.dataset.sky; refreshAll(); } else if (b = q('deco')) { S.deco[b.dataset.deco] ^= 1; refreshAll(); save(); } else if (b = q('hill')) { const i = S.hill.findIndex(m => m.id === +b.dataset.hill); if (i >= 0) { const m = S.hill.splice(i, 1)[0]; room(); m.x = wx() / 2; m.z = .5; S.mem.push(wake(m)); refreshAll(); refreshPair(); tip('おかえり！'); save(); } } else if (b = q('tab')) setTab(b.dataset.tab); });
function size() { const r = cvs.getBoundingClientRect(); if (r.width < 10) return; const ow = wx(); W = r.width; HH = r.height; dpr = Math.min(2, window.devicePixelRatio || 1); if (lite) dpr = Math.min(dpr, 1.25); U = clamp(W / 10.2, 30, 62); cvs.width = Math.round(W * dpr); cvs.height = Math.round(HH * dpr); bgKey = ''; const k = wx() / ow; if (Math.abs(k - 1) > .01) for (const m of S.mem) { const d = m.b.cx * (k - 1); for (let i = 0; i < N; i++) m.b.x[i] += d; m.b.cx += d; } }
"""

LAB = r"""
// ===== 実験（LAB） =====
let tab = 'farm'; const C1 = $('sbLab1'), C2 = $('sbLab2'), fit = cv => { const r = cv.getBoundingClientRect(), D = Math.min(2, devicePixelRatio || 1); if (r.width < 10) return null; if (cv.width !== Math.round(r.width * D) || cv.height !== Math.round(r.height * D)) { cv.width = Math.round(r.width * D); cv.height = Math.round(r.height * D); } const c = cv.getContext('2d'); c.setTransform(D, 0, 0, D, 0, 0); return [c, r.width, r.height]; };
const CX = { di: { a: '11 11 11 11 11', b: '', t: 'どちらも、「赤なし」「青なし」の遺伝子を 1つずつ かくしています。すみれ：もも：空：とうめい ＝ 9：3：3：1 に近づくはずです。' }, mono: { t: 'どちらも、「しま」の遺伝子を 1つずつ かくしています。てんてん：しま ＝ 3：1 に近づくはずです。' }, pure: { t: 'どちらも純系（同じ遺伝子が2つ）です。子は、ぜんぶ すみれ色になります。' }, test: { t: 'かくし持つ遺伝子を調べる方法です。とうめいの親は 潜性の遺伝子しか わたさないので、すみれの親の中身が、そのまま子の見た目に出ます。' }, mine: { t: '' } };
const CG = { di: ['10 10 11 11 11', '10 10 11 11 11'], mono: ['11 11 10 11 11', '11 11 10 11 11'], pure: ['11 00 11 11 11', '00 11 11 11 11'], test: ['10 10 11 11 11', '00 00 11 11 11'] };
const X1 = { k: 'di', cnt: [0, 0, 0, 0], tot: 0, bod: [], run: 0, spr: {}, tr: { 4: [], 20: [], 100: [] }, q: [] };
const parents = () => X1.k === 'mine' ? (slot[0] && slot[1] ? [slot[0].g, slot[1].g] : [S.mem[0].g, S.mem[1].g]) : CG[X1.k].map(gFrom);
function cats() { const [a, b] = parents(); if (X1.k === 'mono') return [['てんてん', { c: 0, p: 0, b: 0, l: 0 }, chance(a, b, { p: 0 }), f => f.p === 0], ['しま', { c: 0, p: 1, b: 0, l: 0 }, chance(a, b, { p: 1 }), f => f.p === 1]]; return [0, 1, 2, 3].map(i => [['すみれ', 'もも', '空', 'とうめい'][i], { c: i, p: 0, b: 0, l: 0 }, chance(a, b, { c: i }), f => f.c === i]).filter(q => q[2] > 0 || X1.k !== 'mine'); }
function sprite(ph) { const k = phId(ph); if (!X1.spr[k]) { const c = document.createElement('canvas'); mini(c, ph, { w: 60, h: 46, nosh: 1, seed: 4 }); X1.spr[k] = c; } return X1.spr[k]; }
function setCx(k) { X1.k = k; X1.cs = cats(); X1.cnt = X1.cs.map(() => 0); X1.tot = 0; X1.full = null; X1.bod = []; X1.q = []; X1.tr = { 4: [], 20: [], 100: [] }; document.querySelectorAll('[data-cx]').forEach(b => b.classList.toggle('on', b.dataset.cx === k)); $('cxT').innerHTML = k === 'mine' ? '牧場で えらんだ2ひき（えらんでいなければ、はじめの2ひき）で ためします。見こみは ' + X1.cs.filter(q => q[2] > 0).map(q => q[0] + ' ' + frac(q[2])).join('、') + ' です。' : CX[k].t; $('cxR').textContent = ''; $('vaT').innerHTML = `点1つが、1回の実験です。横は「${tgt()[0]}」が 生まれた わりあい。数が少ないほど、点が広く ちらばります。`; draw1(); drawVar(); }
const tgt = () => { const c = X1.cs.filter(q => q[2] > 0 && q[2] < 1); return c.length ? c[c.length - 1] : X1.cs[0]; };
const birth = R => { const [a, b] = parents(), f = pheno(cross(a, b, R || Math.random)); return X1.cs.findIndex(q => q[3](f)); };
function run1(n) { X1.bod = []; X1.cnt = X1.cs.map(() => 0); X1.n = n; X1.tot = 0; const o = [...Array(n)].map(() => birth()); X1.q = o; X1.t = 0; X1.full = X1.cs.map((_, i) => o.filter(v => v === i).length); const t = tgt(), ti = X1.cs.indexOf(t); if (X1.tr[n]) X1.tr[n].push(X1.full[ti] / n); $('cxR').textContent = ''; drawVar(); }
const ratio = (c, p) => { const m = Math.min(...p.filter(v => v > 0)), e = p.map(v => v / m), s = e.reduce((a, b) => a + b, 0), t = c.reduce((a, b) => a + b, 0); return [c.map(v => (v / t * s).toFixed(1).replace('.0', '')).join('：'), e.map(v => Math.round(v * 10) / 10).join('：')]; };
function step1(dt) { if (X1.q.length || X1.bod.some(b => b.v)) { X1.t += dt; const want = Math.min(X1.n, Math.ceil(X1.t * X1.n / (X1.n > 50 ? 3 : 1.6))); while (X1.tot < want && X1.q.length) { const i = X1.q.shift(); X1.bod.push({ i, k: X1.cnt[i]++, y: 1, v: .001, s: 0, sv: 0 }); X1.tot++; if (X1.tot % 3 === 0) tone(500 + i * 90, .07, .03, 'sine', 700); } if (!X1.q.length && !X1.said) { X1.said = 1; const p = X1.cs.map(q => q[2]), [r, e] = ratio(X1.full, p); $('cxR').innerHTML = `${X1.n}${X1.n === 4 ? 'ひき' : 'ぴき'}の結果：` + X1.cs.map((q, i) => `${q[0]} <b>${X1.full[i]}</b>`).join('、') + `<br>比にすると <b>${r}</b>（りくつでは ${e}）`; } }
  for (const b of X1.bod) { if (b.v) { b.v += 3.4 * dt; b.y -= b.v * dt; if (b.y <= 0) { b.y = 0; b.sv = -b.v * 5; b.v = 0; } } b.sv += (-b.s * 420 - b.sv * 9) * dt; b.s = clamp(b.s + b.sv * dt, -.4, .4); } }
function draw1() { const q = fit(C1); if (!q) return; const [c, w, h] = q, cs = X1.cs, m = cs.length, n = X1.n || 100, bot = h - 58, top = 18; let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#d9efe9'); g.addColorStop(.72, '#f5f3dc'); g.addColorStop(.73, '#8fc168'); g.addColorStop(1, '#4b9149'); c.fillStyle = g; c.fillRect(0, 0, w, h);
  const cw = w / m, mx = Math.max(...cs.map(q => q[2] * n), ...X1.cs.map((_, i) => (X1.full || [])[i] || 0)) * 1.04 + 1, [per, rh] = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14].map(p => [p, Math.min((bot - top) / Math.ceil(mx / p), cw * .92 / p / 1.4, 34)]).reduce((a, b) => b[1] > a[1] + .01 ? b : a), bw = rh * 1.4, sw = bw * 1.22, sh = sw * 46 / 60;
  cs.forEach((q, i) => { const X = cw * (i + .5), e = q[2] * n, eh = e / per * rh; c.fillStyle = 'rgba(255,255,255,.45)'; c.fillRect(X - bw * per / 2 - 3, bot - eh, bw * per + 6, eh); g = c.createLinearGradient(0, bot, 0, bot + 10); g.addColorStop(0, '#d2a873'); g.addColorStop(1, '#8a5f33'); c.fillStyle = 'rgba(20,60,30,.25)'; c.beginPath(); c.ellipse(X + 4, bot + 11, cw * .46, 4, 0, 0, TAU); c.fill(); c.fillStyle = g; c.beginPath(); c.roundRect(X - cw * .46, bot, cw * .92, 9, 4); c.fill(); });
  for (const b of X1.bod) { const X = cw * (b.i + .5) + ((b.k % per) - (per - 1) / 2) * bw, Y = bot - Math.floor(b.k / per) * rh + 2 - b.y * (h * .9), S1 = sprite(cs[b.i][1]), sx = 1 - b.s * .8, sy = 1 + b.s; c.save(); c.translate(X, Y); c.scale(sx, sy); c.drawImage(S1, -sw / 2, -sh + sh * .12, sw, sh); c.restore(); }
  cs.forEach((q, i) => { const X = cw * (i + .5), eh = q[2] * n / per * rh; c.strokeStyle = '#c4442b'; c.lineWidth = 2; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(X - cw * .45, bot - eh); c.lineTo(X + cw * .45, bot - eh); c.stroke(); c.setLineDash([]); c.textAlign = 'center'; c.fillStyle = '#0f3320'; c.font = '800 12.5px sans-serif'; const tx = (t, y, f) => { c.font = f; c.lineWidth = 3.5; c.strokeStyle = 'rgba(255,255,255,.9)'; c.strokeText(t, X, y); c.fillText(t, X, y); }; tx(q[0] + ' ' + (X1.cnt[i] || 0), bot + 27, '800 14px sans-serif'); c.fillStyle = '#a03018'; tx('見こみ ' + (Math.round(q[2] * n * 10) / 10), bot + 45, '700 11.5px sans-serif'); }); }
function drawVar() { const q = fit($('sbVar')); if (!q) return; const [c, w, h] = q, t = tgt(), L = 62, R = w - 16; c.clearRect(0, 0, w, h); const X = v => L + (R - L) * v, P = t[2]; c.font = '700 11.5px sans-serif'; c.textAlign = 'center'; for (let i = 0; i <= 4; i++) { c.strokeStyle = '#e8e5da'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(i / 4), 14); c.lineTo(X(i / 4), h - 24); c.stroke(); c.fillStyle = '#59616c'; c.fillText(i * 25 + '%', X(i / 4), h - 8); } c.strokeStyle = '#c4442b'; c.lineWidth = 2; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(X(P), 12); c.lineTo(X(P), h - 24); c.stroke(); c.setLineDash([]);
  [4, 20, 100].forEach((n, r) => { const y = 14 + (h - 40) * (r + .5) / 3; c.textAlign = 'right'; c.fillStyle = '#14181d'; c.font = '800 12.5px sans-serif'; c.fillText(n + (n === 4 ? 'ひき' : 'ぴき'), L - 10, y + 4); const cnt = {}; for (const v of X1.tr[n]) { const k = Math.round(X(v) / 5); cnt[k] = (cnt[k] || 0) + 1; const e = cnt[k], o = (e % 2 ? -1 : 1) * Math.floor(e / 2) * 4.2; c.fillStyle = ['rgba(226,110,60,.75)', 'rgba(80,150,90,.75)', 'rgba(50,110,180,.75)'][r]; c.beginPath(); c.arc(X(v), clamp(y + o, y - h * .13, y + h * .13), 4, 0, TAU); c.fill(); } }); }
function var30() { const ti = X1.cs.indexOf(tgt()); for (const n of [4, 20, 100]) for (let k = 0; k < 30; k++) { let c = 0; for (let i = 0; i < n; i++) if (birth() === ti) c++; X1.tr[n].push(c / n); if (X1.tr[n].length > 120) X1.tr[n].shift(); } drawVar(); }
// 落とす実験
const X2 = { on: 0, H0: 4, sl: 0, r: [null, null], b: [], acc: 0, t: 0, tr: [[], []], cache: {} };
const v2 = () => [['kA', 'cA'], ['kB', 'cB']].map(q => q.map(i => +$(i).value));
function reset2() { X2.b = v2().map((q, i) => { const b = mkSoft(0, X2.H0, 1, i ? -1 : 1); b.k = KOF(q[0]); b.c = COF(q[1]); b.ph = 0; b.pk = 0; return b; }); X2.t = 0; X2.tr = [[], []]; X2.on = 0; ['kA', 'cA', 'kB', 'cB'].forEach(i => $(i + 'v').textContent = $(i).value); drawCur(); }
function step2(dt) { if (!X2.on) return; X2.acc += dt * (X2.sl ? .25 : 1); const h = 1 / 480; let n = 0; while (X2.acc >= h && n++ < 20) { X2.acc -= h; X2.t += h; X2.b.forEach((b, i) => { step(b, h); if (!b.ph && b.gnd) { b.ph = 1; tone(150 + i * 40, .12, .09, 'sine', 80); } else if (b.ph === 1) { if (b.vcy > 0 && !b.gnd) b.ph = 2; else if (X2.t > 2.4) { b.ph = 3; } } else if (b.ph === 2) { b.pk = Math.max(b.pk, b.cy - REST); if (b.vcy < 0) b.ph = 3; } if (X2.tr[i].length < 700 && Math.round(X2.t / h) % 6 === 0) X2.tr[i].push([X2.t, b.cy - REST]); }); } if (X2.acc > .1) X2.acc = 0;
  if (X2.b.every(b => b.ph === 3) && X2.on === 1) { X2.on = 2; const p = X2.b.map(b => b.pk / X2.H0 * 100), d = p[0] - p[1]; $('drR').innerHTML = `落とした高さを100とすると、空色 <b>${p[0].toFixed(0)}</b>、もも色 <b>${p[1].toFixed(0)}</b> まで はずみました。` + (Math.abs(d) < 1.5 ? 'ほとんど同じです。' : (d > 0 ? '空色' : 'もも色') + 'のほうが高い！'); } if (X2.t > 7) X2.on = 0; }
function draw2() { const q = fit(C2); if (!q) return; const [c, w, h] = q, gd = h * .86, s = (gd - 40) / (X2.H0 + 1.5); let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#cfe8f2'); g.addColorStop(.86, '#f6f1dd'); c.fillStyle = g; c.fillRect(0, 0, w, h); g = c.createLinearGradient(0, gd - 6, 0, h); g.addColorStop(0, '#d9b482'); g.addColorStop(.14, '#b98a55'); g.addColorStop(1, '#8a5f36'); c.fillStyle = g; c.fillRect(0, gd - 6, w, h); c.strokeStyle = 'rgba(90,55,25,.3)'; c.lineWidth = 1; for (let i = 1; i < 5; i++) { c.beginPath(); c.moveTo(0, gd + i * i * 3); c.lineTo(w, gd + i * i * 3); c.stroke(); }
  for (let v = 0; v <= 100; v += 25) { const y = gd - (REST + X2.H0 * v / 100) * s; c.strokeStyle = 'rgba(40,80,90,.22)'; c.beginPath(); c.moveTo(34, y); c.lineTo(w, y); c.stroke(); c.fillStyle = '#33525c'; c.font = '700 11.5px sans-serif'; c.textAlign = 'right'; c.fillText(v, 28, y + 4); }
  X2.b.forEach((b, i) => { const X = 34 + (w - 34) * (i ? .75 : .25), col = HSL[i ? 1 : 2], ph = { c: i ? 1 : 2, p: 0, b: 0, l: 0 }; c.strokeStyle = hs(col, -18, .8); c.lineWidth = 2; c.beginPath(); X2.tr[i].forEach((p, k) => { const lw = (w - 34) / 2, x = 38 + i * lw + p[0] * lw * .36, y = gd - (REST + p[1]) * s; if (x < 34 + (i + 1) * lw - 5) k ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke(); drawShadow(c, b, X, gd, s, col, 0); drawBody(c, b, X, gd, s, { col, ph, night: 0, seeds: seedsOf(i + 3), t: now, face: b.ph === 0 && X2.on ? 'wow' : b.ph === 3 ? 'joy' : '', fed: 0, leafA: clamp(-b.vcy * .02, -.3, .3) }); if (b.ph === 3) { const y = gd - (REST + b.pk) * s; c.strokeStyle = '#c4442b'; c.lineWidth = 2.5; c.setLineDash([6, 4]); c.beginPath(); c.moveTo(X - s * 1.25, y); c.lineTo(X + s * 1.25, y); c.stroke(); c.setLineDash([]); c.fillStyle = '#9d3320'; c.font = '900 17px sans-serif'; c.textAlign = 'center'; c.lineWidth = 4; c.strokeStyle = '#fff'; const t = (b.pk / X2.H0 * 100).toFixed(0); c.strokeText(t, X, y - 8); c.fillText(t, X, y - 8); } }); }
const pctOf = (k, c) => { const q = k + '_' + c; return X2.cache[q] === undefined ? X2.cache[q] = dropRun(k, c, X2.H0).pct : X2.cache[q]; };
function drawCur() { const q = fit($('sbCur')); if (!q) return; const [c, w, h] = q, L = 40, B = h - 34, T = 14, V = v2(); c.clearRect(0, 0, w, h); const X = v => L + (w - L - 18) * v / 10, Y = v => B - (B - T) * v / 100; c.font = '700 11.5px sans-serif'; c.fillStyle = '#59616c'; for (let v = 0; v <= 100; v += 25) { c.strokeStyle = '#e8e5da'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(w - 12, Y(v)); c.stroke(); c.textAlign = 'right'; c.fillText(v, L - 6, Y(v) + 4); } c.textAlign = 'center'; for (let v = 0; v <= 10; v += 2) c.fillText(v, X(v), B + 15); c.fillText('ねばり', (L + w) / 2, h - 4);
  V.forEach((v, i) => { const col = i ? '#d9527a' : '#1f86c4'; c.strokeStyle = col; c.lineWidth = i ? 2.5 : 5; c.globalAlpha = i ? 1 : .55; c.beginPath(); for (let k = 0; k <= 10; k++) { const y = Y(pctOf(v[0], k)); k ? c.lineTo(X(k), y) : c.moveTo(X(k), y); } c.stroke(); c.globalAlpha = 1; c.fillStyle = col; c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(X(v[1]), Y(pctOf(...v)), 7, 0, TAU); c.fill(); c.stroke(); }); }
function setTab(t) { tab = t; for (const [k, id] of [['farm', 'tFarm'], ['lab1', 'tLab1'], ['lab2', 'tLab2']]) $(id).hidden = k !== t; document.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('on', b.dataset.tab === t)); if (t === 'lab1') setCx(X1.k); if (t === 'lab2') { reset2(); X2.on = 1; $('drR').textContent = ''; } if (t === 'farm') size(); }
document.querySelectorAll('[data-cx]').forEach(b => b.addEventListener('click', () => { setCx(b.dataset.cx); }));
document.querySelectorAll('[data-n]').forEach(b => b.addEventListener('click', () => { X1.said = 0; run1(+b.dataset.n); C1.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); })); $('cxClr').addEventListener('click', () => setCx(X1.k)); $('vaGo').addEventListener('click', var30);
['kA', 'cA', 'kB', 'cB'].forEach(i => $(i).addEventListener('input', () => { reset2(); $('drR').textContent = ''; })); $('drGo').addEventListener('click', () => { reset2(); X2.on = 1; $('drR').textContent = ''; C2.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); }); $('drSlow').addEventListener('click', () => { X2.sl ^= 1; $('drSlow').classList.toggle('on', !!X2.sl); $('drSlow').setAttribute('aria-pressed', !!X2.sl); });
const shareText = () => `スライム牧場で、つゆのこ図かん ${Object.keys(S.zu).length}/32。頼まれごとに ${S.done}回こたえて ★${S.star}！`;
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/slime-bokujou/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { const b = $('copyBtn'), o = b.textContent; try { await navigator.clipboard.writeText(shareText() + '\nhttps://shimulabo.com/sims/slime-bokujou/'); b.textContent = 'コピーしました'; } catch (e) { b.textContent = 'コピーできませんでした'; } setTimeout(() => b.textContent = o, 1800); });
// ----- はじめる -----
size(); const had = load(); if (!had) { fresh(); newReq(true); } showReq(); refreshPair(); refreshAll(); if (!had) { setTimeout(() => { slot = [S.mem[0], S.mem[1]]; refreshPair(); tip('もも色の子を つまんで、空色の子の となりへ！'); }, 500); } else tip('おかえり！ みんな、元気だったよ。');
let vis = true, lastT = 0, heavy = 0; new IntersectionObserver(e => { vis = e[e.length - 1].isIntersecting; }, { rootMargin: '60px' }).observe($('sbPanel')); addEventListener('resize', () => { if (tab === 'farm') size(); else if (tab === 'lab1') { draw1(); drawVar(); } else drawCur(); }); addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
const seen = cv => { const r = cv.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; };
function loop(t) { requestAnimationFrame(loop); const dt = Math.min(.034, (t - lastT) / 1000 || .016); lastT = t; if (!vis || document.hidden) return; if (tab === 'farm') { if (!seen(cvs) && !meet) return; const a = performance.now(); if (drag && drag.m.b.grab) moveGrab(); update(dt); const b = performance.now(); draw(); const c = performance.now(); simMs += (b - a - simMs) * .05; drawMs += (c - b - drawMs) * .05; if (!lite && drawMs > 10 && ++heavy > 150) { lite = 1; bgKey = ''; size(); } else if (drawMs < 9) heavy = 0; } else if (tab === 'lab1') { step1(dt); if (seen(C1)) draw1(); } else { now += dt; step2(dt); if (seen(C2)) draw2(); } } requestAnimationFrame(loop);
// ----- 確かめ用 -----
// 3人の役で、頼まれごとを何回もやってみる（new=見た目が近い子をえらぶ／pro=分かった遺伝子から見こみで考える／none=何もしない）
function sim(who, lv, runs, seed) { const R = rng(seed || 5); let s3 = 0, sum = 0, fin = 0; const hist = []; for (let r = 0; r < runs; r++) { let id = 1; let mem = START.map(g => { const q = gFrom(g); return { id: id++, g: q, ph: pheno(q), kr: q.map(p => p[0] + p[1] === 0 ? 2 : 0) }; }); let last = ''; for (let warm = 0; warm < 8; warm++) { const a = mem[Math.floor(R() * mem.length)], b = mem[Math.floor(R() * mem.length)]; if (a !== b) for (let i = 0; i < 2; i++) { const g = cross(a.g, b.g, R), k = { id: id++, g, ph: pheno(g), kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0) }; learn(k, a, b); mem.push(k); } } mem = mem.slice(0, 20); const w = pickReq(mem, lv, R, last).w; const tried = {}; let n = 0, ok = 0; if (who !== 'none') while (n < 30 && !ok) { let A, B, best = -1; const like = m => Object.keys(w).filter(k => k === 'c' ? m.ph.c === w.c || (w.c < 3 && m.ph.c === 0) : m.ph[k] === w[k]).length; for (let i = 0; i < mem.length; i++) for (let j = i + 1; j < mem.length; j++) { let v; if (who === 'new') { v = like(mem[i]) + like(mem[j]) + R() * 2.2; if (lv < 2 && (lv ? range(mem[i], mem[j], w)[1] : chance(mem[i].g, mem[j].g, w)) === 0) v -= 9; } else { if (lv === 0) v = chance(mem[i].g, mem[j].g, w); else { const q = range(mem[i], mem[j], w); v = (q[0] * .5 + q[1] * .5) / (q[0] === q[1] ? 1 : 1 + .5 * (tried[mem[i].id + '_' + mem[j].id] || 0)); } v += R() * .004; } if (v > best) { best = v; A = mem[i]; B = mem[j]; } } n++; tried[A.id + '_' + B.id] = (tried[A.id + '_' + B.id] || 0) + 1; for (let i = 0; i < KIDS; i++) { const g = cross(A.g, B.g, R), k = { id: id++, g, ph: pheno(g), kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0) }; learn(k, A, B); mem.push(k); if (fits(k.ph, w)) ok = 1; } if (mem.length > 24) mem.splice(0, mem.length - 24); } if (ok) { fin++; sum += n; if (n <= PAR[lv]) s3++; } } return { who, lv, star3: +(s3 / runs).toFixed(2), fin: +(fin / runs).toFixed(2), avg: +(sum / Math.max(1, fin)).toFixed(1) }; }
function many(k, n, seed) { const o = X1.k; X1.k = k; X1.cs = cats(); const R = rng(seed || 1), c = X1.cs.map(() => 0); for (let i = 0; i < n; i++) c[birth(R)]++; X1.k = o; X1.cs = cats(); return c; }
X1.cs = cats();
window.__t = { tick(n) { for (let i = 0; i < n; i++) { if (drag && drag.m.b.grab) moveGrab(); update(1 / 60); } draw(); }, S, sim, many, dropRun, chance, gFrom, doMeet, X1, X2, setTab, newReq, tip, refreshAll, refreshPair, range, get slot() { return slot; }, set slot(v) { slot = v; refreshPair(); }, get meet() { return meet; }, get ms() { return [simMs.toFixed(2), drawMs.toFixed(2)]; }, at: i => { const m = S.mem[i], r = cvs.getBoundingClientRect(), p = scr(m, .5 * m.b.size); return [r.left + p[0], r.top + p[1]]; }, fill(n) { while (S.mem.length < n) { const a = S.mem[S.mem.length % 6], b = S.mem[(S.mem.length * 3 + 1) % 6]; S.mem.push(wake(newMem(cross(a.g, b.g, Math.random), Math.random() * wx(), Math.random(), 1))); } }, max: () => Math.max(...S.mem.map(m => Math.max(...m.b.x.map((v, i) => Math.hypot(v - m.b.cx, m.b.y[i] - m.b.cy) / m.b.size)))) };
"""


def esc(s): return H.escape(s, quote=True)


def article():
    dtab = "".join(f"<tr><th>かたさ {k}</th><th>ねばり {c}</th>{cell('#eef7f0', str(v))}</tr>" for (k, c), v in DROP.items())
    return ARTICLE_TOP + f"""
<h2>遺伝のきまり：1つの性質に、遺伝子は2つ</h2>
<p>つゆのこは、1つの性質について、遺伝子を<b>2つ</b>持っています。1つは片方の親から、もう1つは、もう片方の親からもらったものです。</p>
<ul>
<li><b>顕性の形質（●）</b>：●が1つでもあれば、見た目に現れる性質。</li>
<li><b>潜性の形質（○）</b>：○が2つそろったときだけ、見た目に現れる性質。</li>
</ul>
<p>「顕」は、あらわれる。「潜」は、ひそむ、という意味です。<b>すぐれている・おとっている、という意味ではありません。</b>前は「優性・劣性」とよばれていましたが、日本遺伝学会が2017年に「顕性・潜性」へ改める提案を出しました。</p>
<div class="tbl-scroll"><table class="sb-tbl"><tr><th>遺伝子の組</th><th>● 顕性</th><th>○ 潜性（○○のとき）</th></tr>
<tr><th>赤</th><td>赤い色をつくる</td><td>赤い色をつくらない</td></tr>
<tr><th>青</th><td>青い色をつくる</td><td>青い色をつくらない</td></tr>
<tr><th>もよう</th><td>てんてん</td><td>しま</td></tr>
<tr><th>はずみ</th><td>ゆったり</td><td>はずむ</td></tr>
<tr><th>芽</th><td>まる葉</td><td>ほそ葉</td></tr></table></div>
<p>体の色は、赤と青の2組で決まります。両方つくれば すみれ色、赤だけなら もも色、青だけなら 空色、どちらもつくらなければ とうめいです。この組み合わせは、このページの設定です。</p>

<h2>3：1 は、なぜ生まれる？</h2>
<p>子にわたす遺伝子は、2つのうちの<b>どちらか1つ</b>です。対になっている遺伝子が分かれて、別々の生殖細胞に入る。これを<b>分離の法則</b>といいます。</p>
<p>●○ の親どうしなら、組み合わせは4つです。</p>
{punnett1()}
<p>4つのうち3つが てんてん、1つが しま。だから <b>3：1</b> です。両親とも てんてんなのに、しまの子が生まれるのは、右下のマスのためです。</p>

<h2>9：3：3：1 は、3：1 のかけ算</h2>
<p>色は、赤と青の2組で決まります。2組の遺伝子は、おたがいに関係なく伝わります（<b>独立の法則</b>）。だから、赤の3：1と、青の3：1を、かけ合わせた形になります。</p>
{punnett2()}
<p>16マスを数えると、すみれ9、もも3、空3、とうめい1。中学校で学ぶのは、おもに分離の法則です。独立の法則は、その先の発展と考えてください。</p>
<h3>1つの組なら、メンデルも3：1</h3>
<p>メンデルは、エンドウで同じことを調べました。種子の形では、7,324個のうち、丸が5,474個、しわが1,850個。比は{5474/1850:.2f}：1でした。形と色の2つを同時に調べた556個では、315個・101個・108個・32個。いちばん少ない32個を1とすると、{315/32:.1f}：{101/32:.1f}：{108/32:.1f}：1 です。</p>

<h2>少ない数だと、ばらつく</h2>
<p>3：1は、「4ひき生まれたら、かならず3ひきと1ぴき」という意味ではありません。4ひきのとき、ぴったり3ひきと1ぴきになるのは、約{4*.75**3*.25*100:.0f}％。半分より少ないのです。</p>
<p>実験の「30回ずつ くり返す」をおすと、点のちらばりが見えます。4ひきの点は広くちらばり、100ぴきの点は、赤い線の近くに集まります。<b>数を4倍にすると、ちらばりの幅は、およそ半分</b>になります。</p>

<h2>はずむ高さは、何で決まる？</h2>
<p>落ちた体は、つぶれて、もどるときにはね上がります。このとき、ねばりが強いほど、動きの勢いが体の中でうばわれて、はずむ高さが低くなります。</p>
<div class="tbl-scroll"><table class="sb-tbl"><tr><th>かたさ</th><th>ねばり</th><th>はずんだ高さ（落とした高さ＝100）</th></tr>{dtab}</table></div>
<p>この表は、このページの計算で測った結果です。同じかたさなら、ねばりが強いほど低くなります。おもしろいのは、かたさです。<b>ねばりが弱いと（1）、かたさを変えても、ほとんど同じ</b>。ねばりが強いと（6）、かたいほうが、ずっとよくはずみます。かたい体はすばやくもどるので、ねばりに勢いをうばわれる時間が短いからです。</p>
<p>牧場で気温を下げると、体がかたくなります。はずみ方がどう変わるか、見くらべてみましょう。</p>

<h2>子に伝わるもの・伝わらないもの</h2>
<ul>
<li><b>伝わる</b>：遺伝子で決まる、色・もよう・はずみ方・芽の形。</li>
<li><b>伝わらない</b>：えさで変わった色、気温や雨で変わったかたさや大きさ、さいた花。</li>
</ul>
<p>育つ環境で変わった見た目は、遺伝子が変わったわけではありません。だから、子には伝わらない設定です。</p>

<h2>体は、どうやって計算している？</h2>
<ol>
<li>体のまわりに、{20}この点をならべます。</li>
<li>点と点の間、点ともとの形の間を、ばねでつなぎます。形がくずれるほど、強くもどします。</li>
<li>体がつぶれて面積が小さくなると、中の圧力が外へおします。横にふくらむのは、このためです。</li>
<li>点どうしの動きのちがいに、ねばりのブレーキをかけます。体ぜんたいが飛ぶ動きには、かけません。</li>
<li>これを、1秒に480回くり返します。</li>
</ol>
<p>えさ・気温・はずむ遺伝子は、ばねの強さと、ねばりの数字を変えています。だから、見た目だけでなく、動きも変わります。やわらかい体だけを、じっくり試したい人は、<a href="../purupuru-jelly/">ぷるぷるゼリー</a>へどうぞ。</p>

<h2>たしかめクイズ</h2>
<div class="sb-quiz">{"".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in QUIZ)}</div>

<h2>このシミュレーターで単純にしていること</h2>
<ul>
<li>つゆのこは、架空の生きものです。遺伝子の組・色の出方・かたさ・気温のききめは、すべて設定（めやす）です。</li>
<li>5組の遺伝子は、すべて独立に伝わることにしています。本物の生きものでは、いっしょに伝わりやすい遺伝子もあります。</li>
<li>本物の生きものの性質は、たくさんの遺伝子と環境で決まることが多く、いつも3：1になるわけではありません。人の体や性格に、あてはめないでください。</li>
<li>つゆのこは、オスとメスの区別がなく、花の種に近いふえ方をします。どの2ひきでも、会わせられます。</li>
<li>体は平面（たてと横）で計算しています。奥ゆきの厚みは、計算していません。</li>
</ul>

<h2>まとめ：かくれた遺伝子を、子が教えてくれる</h2>
<p>見た目だけでは、中の遺伝子は分かりません。でも、生まれた子を見れば、親がかくしていたものが分かります。会いたい子がいたら、まず「どの遺伝子が2つそろえばいい？」と考えてみましょう。</p>
"""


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
    js = "\n".join([SOFT, GENE, DRAW, FARM, LAB])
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
    <p class="sb-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
    <p style="font-size:13.5px;line-height:1.75;color:var(--ink-2);margin:0 0 14px">{NOTE}</p>
  </div>
{body}
  <article class="article">
{article()}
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

<script>
(() => {{
'use strict';
{js}
}})();
</script>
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
