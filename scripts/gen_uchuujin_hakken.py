# -*- coding: utf-8 -*-
"""「もし宇宙人を発見すると？」（リクエスト 44fd97d39d）のページを書き出す。
   python -X utf8 scripts/gen_uchuujin_hakken.py  →  python -X utf8 scripts/_patch_fig3d.py uchuujin-hakken
   主役の3D = sims/uchuujin-hakken/view3d.js、解説の図 = sims/uchuujin-hakken/figs.js。数字の計算はこのページの window.UC だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "uchuujin-hakken"
NAME = "もし宇宙人を発見すると？"
CAT = "ふしぎ・現象"
REQ = "もし宇宙人を発見すると？"   # 読者のリクエスト（原文のまま）
TITLE = "もし宇宙人を発見すると？ 3D｜信号を見つけてから返事が届くまで何年？決められた手順とドレイクの式を体験｜シミュラボ"
DESC = ("もし宇宙人の信号を見つけたら、どうなる？電波望遠鏡で信号をさがし、国際的な取り決めの手順で確かめ、星を選ぶと返事が届くまでの年数とそのときの自分の年れいが分かる無料の3Dシミュレーター。"
        "ドレイクの式で、銀河に文明がいくつありそうかも試せます。宇宙人はまだ見つかっていません。")
OG_T = "もし宇宙人を発見すると？\n返事が届くのは何才？"
OG_D = "電波望遠鏡で信号をさがす→確かめる→返事を待つ。いちばん近い星でも、答えが返るまで約8年半。"
LEAD = "<b>宇宙人は、まだ見つかっていません</b>（2026年12月現在）。ここは「もし見つかったら」を、本当に決められている手順と、本当の星の距離でたどるページです。"
NOTE = "星の距離と向き、年数、手順は、公式の表や文書のとおりです。観測所の景色、信号の強さ、銀河や星の大きさは、見やすくするための設定（模式図）です。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    iaa="https://iaaspace.org/wp-content/uploads/iaa/Scientific%20Activity/iaasetideclaration.pdf",
    pr="https://iaaspace.org/wp-content/uploads/iaa/Communication/26PR-01.pdf",
    faq="https://www.seti.org/about/faq/",
    ata="https://www.seti.org/projects/ata",
    drake="https://www.seti.org/drake-equation-index",
    exo="https://exoplanetarchive.ipac.caltech.edu/cgi-bin/TblView/nph-tblView?app=ExoTbls&config=PSCompPars",
    m13="https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/hubble-messier-catalog/messier-13/",
    m31="https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/hubble-messier-catalog/messier-31/",
    are="https://science.nasa.gov/image-article/apod-2005-march-13-a-message-from-earth/",
    mw="https://starchild.gsfc.nasa.gov/docs/StarChild/universe_level2/milky_way.html",
    blc="https://arxiv.org/abs/2111.06350",
    cad="https://arxiv.org/abs/2312.03943",
    lgm="https://www.cam.ac.uk/stories/journeysofdiscovery-pulsars",
    fermi="https://arxiv.org/abs/1806.02404",
    cop="https://arxiv.org/abs/2004.03968",
    rad="https://arxiv.org/abs/1609.09376",
    tra="https://science.nasa.gov/exoplanets/whats-a-transit",
    homo="https://www.psu.edu/news/research/story/earliest-known-fossil-genus-homo-dates-28-275-million-years-ago",
    radio="https://www.nippon.com/ja/japan-topics/today0322/",
)

FAQ = [
    ("宇宙人はもう見つかっていますか？", "いいえ。宇宙人も、宇宙人からと確かめられた信号も、まだ見つかっていません（2026年12月現在）。長年さがしているSETI協会も「確かめられた信号は1つもない」と説明しています。"),
    ("もし宇宙人を発見すると、最初に何をしますか？", "すぐに発表はしません。まず本当に宇宙から来た信号なのかを、別の場所・別の機械を使う人たちにも頼んで確かめます。確かめられたら、世界の人びと、研究者、国連の事務総長へすぐに、かくさず知らせることになっています。"),
    ("発見したことは秘密にされますか？", "国際宇宙航行アカデミー（IAA）の取り決めでは、確かめられた発見は「すぐに、完全に、開かれた形で」世界へ知らせることになっています。SETI協会も、秘密にする決まりはないと説明しています。ただし、確かめている途中のことまで発表する義務はありません。"),
    ("返事はすぐに送りますか？", "送りません。返事をするか、何を送るかは、国連などを通した国際的な話し合いで決め、決まるまで返事は送らない、という取り決めです。"),
    ("宇宙人と話すのに、どれくらいかかりますか？", "電波も光の速さより速くは進めません。いちばん近い恒星プロキシマ・ケンタウリの惑星でも、返事が向こうに着くまで約4.2年、その答えが地球に返るまで約8.5年です。約41光年のトラピスト1なら、答えが返るまで約81年かかります。"),
    ("宇宙人はどれくらいいそうですか？", "だれにも分かっていません。ドレイクの式で数を見積もる研究はたくさんありますが、答えは「わたしたちだけかもしれない」から「何百万」まで、大きくちがいます。式に入れる数のほとんどが、まだ分かっていないからです。"),
    ("宇宙人はどんな姿ですか？", "分かっていません。このページでも姿は決めずに、光の点で表しています。"),
]

REL = [("galaxy-collision", "🌌", "銀河の衝突"), ("solar-system", "🪐", "太陽系シミュレーター"), ("juuoku-nengo", "🌍", "10億年後の地球ですごす"),
       ("ginga-tsukuru", "🌀", "銀河を作ろう"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"), ("three-body", "✨", "三体問題シミュレーター"), ("hoshi-isshou", "⭐", "星の一生")]

PC = 3.26156   # 1パーセク = 3.26156光年
# 距離（パーセク）・銀経・銀緯は NASA Exoplanet Archive の表（2026-12-24 に取得）。M13 と アンドロメダ銀河の距離は NASA
STARS = [
    dict(k="prox", n="プロキシマb", s="いちばん近い", ly=1.30119 * PC, l=313.926, b=-1.918, c="#ff7a4a", t="r",
         i="太陽のおとなりの恒星、プロキシマ・ケンタウリを回る惑星。地球と同じくらいの重さ（少なくとも1.06倍）と見られています。"),
    dict(k="teeg", n="ティーガーデンb", s="小さな星", ly=3.83078 * PC, l=160.290, b=-37.031, c="#ff7d4c", t="r",
         i="太陽の約12%の大きさしかない、暗い星を回る惑星。1周は約4.9日です。"),
    dict(k="trap", n="トラピスト1e", s="惑星7つ", ly=12.42989 * PC, l=69.715, b=-56.649, c="#ff6d3c", t="r",
         i="地球の0.92倍の大きさの惑星。星の前を横切るので、くわしく調べられています。"),
    dict(k="toi", n="TOI-700 d", s="約100光年", ly=31.1265 * PC, l=275.468, b=-26.881, c="#ff9a5c", t="r",
         i="地球の約1.1倍の大きさの惑星。信号が出たのは、日本でラジオ放送が始まったころ（1925年）です。"),
    dict(k="k186", n="ケプラー186f", s="約580光年", ly=177.594 * PC, l=78.520, b=8.171, c="#ffa264", t="r",
         i="地球の約1.2倍の大きさの惑星。信号が出たころの日本は、室町時代です。"),
    dict(k="k452", n="ケプラー452b", s="太陽に似た星", ly=551.727 * PC, l=77.865, b=9.988, c="#ffe6a8", t="r",
         i="太陽に似た星を約385日で回る惑星。信号が出たころの日本は、弥生時代の終わりごろです。"),
    dict(k="m13", n="M13（星の集まり）", s="銀河のはずれ", ly=25000, l=59.008, b=40.912, c="#ffdf9a", t="c",
         i="10万個以上の星の集まり。1974年に、人間がここへ向けて本当に電波の手紙を送りました。まだ着いていません。"),
    dict(k="m31", n="アンドロメダ銀河", s="となりの大きな銀河", ly=2500000, l=121.174, b=-21.573, c="#d9d2ff", t="g",
         i="天の川銀河の外にある、となりの大きな銀河。信号が出たのは、人のなかま（ヒト属）のいちばん古い化石が約280万年前なので、その少しあとの時代です。"),
]
for s_ in STARS: s_["ly"] = round(s_["ly"], 3)

STEPS = [
    dict(b="確かめる", t="まちがいでないか確かめる", p="取り決め 1", h="皿を星からそらしてみます。信号が<b>消えれば</b>「星の方から来ている」。<b>消えなければ</b>、人工衛星や電話など「地球の電波」です。"),
    dict(b="頼む", t="ほかの観測所にも頼む", p="取り決め 1", h="はなれた場所の、ちがう機械でも同じ信号が取れるか調べます。地球は回っているので、星が見える観測所が交代で見はります。"),
    dict(b="そろえる", t="研究者で答えをそろえる", p="取り決め 1・3・4", h="データと調べ方を見せ合い、「まちがいない」と意見がそろうまで確かめます。記録は、はなれた2か所以上にのこします。"),
    dict(b="発表", t="世界へ発表する", p="取り決め 3", h="確かめられたら、<b>すぐに、かくさず</b>、世界の人びと・研究者・国連の事務総長へ。最初に発表できるのは、見つけた人たちです。"),
    dict(b="話し合う", t="返事は、話し合いのあと", p="取り決め 7", h="返事をするか、何を送るかは、国連などを通した国際的な話し合いで決めます。<b>決まるまで、返事は送りません。</b>"),
]

ARTICLE = f"""
    <h2>もし宇宙人を発見すると、どうなる？（結論）</h2>
    <p>宇宙人は<b>まだ見つかっていません</b>（{a(U['faq'],'SETI協会')}）。でも、見つかったときの手順は、もう決めてあります。<b>すぐには発表せず、まず確かめる。確かめられたら、かくさず世界へ知らせる。返事は、国際的な話し合いで決まるまで送らない</b>。この3つが柱です。</p>
    <p>そして、会話にはとても時間がかかります。電波は光と同じ速さで進みますが、太陽の次に近い星でも、返事を送って答えが返るまで約8年半。下の表は、いま信号が届いたとしたときの計算です。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>どこから</th><th>距離</th><th>信号が出たころ</th><th>返事が向こうに着く</th><th>答えが返ってくる</th></tr></thead><tbody id="ucTb"></tbody></table></div>
    <p class="note">惑星までの距離は {a(U['exo'],'NASA Exoplanet Archive')}、M13 と アンドロメダ銀河は NASA（{a(U['m13'],'M13')}、{a(U['m31'],'M31')}）。話し合いや、向こうが考える時間は0として計算しています。その星に宇宙人がいる、という意味ではありません。</p>

    <h2>見つけた人が守る、国際的な取り決め</h2>
    <p>世界の研究者が集まる国際宇宙航行アカデミー（IAA）は、1989年に「見つけたときの約束」を作りました。2010年に直し、<b>2026年6月に15年以上ぶりの大きな見直し</b>をしています（{a(U['pr'],'IAAの発表')}）。法律ではなく、研究者どうしの約束です。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>順番</th><th>すること</th><th>{a(U['iaa'],'2026年版の取り決め')}</th></tr></thead><tbody>
      <tr><td>①</td><td>自分たちで確かめ、ほかの観測所・ほかの団体にも、ちがう機械と方法で確かめてもらう</td><td>1</td></tr>
      <tr><td>②</td><td>いっしょに調べた研究者の意見がそろったら、世界の人びと・研究者・国連の事務総長へ、すぐに、かくさず知らせる</td><td>3</td></tr>
      <tr><td>③</td><td>データと調べ方を公開し、はなれた2か所以上に保管する</td><td>4</td></tr>
      <tr><td>④</td><td>その信号の周波数をほかの電波でじゃましないよう、国際的に守る</td><td>5</td></tr>
      <tr><td>⑤</td><td>返事をするかどうかは、国連などを通した国際的な話し合いで決める。決まるまで返事は送らない</td><td>7</td></tr>
    </tbody></table></div>
    <p>2026年版では、電波だけでなく、レーザーの光や不自然な熱なども対象だとはっきり書かれました。うわさやにせ物の画像がすぐ広まる時代なので、研究者を守ることや、正しい情報の伝え方も加わっています。上の3Dの「②確かめる」は、この順番を5つの場面にしたものです。</p>

    <h2>すぐ発表しないのは、「そっくりさん」が多いから</h2>
    <p>宇宙からの信号に見えても、正体がちがうことがよくあります。</p>
    <ul>
      <li><b>地球の電波だった</b>：2019年、プロキシマ・ケンタウリの方向で、それらしい電波がつかまりました。くわしく調べた結果は、地球の機械が出す電波がまざってできたものでした（{a(U['blc'],'2021年の論文')}）。</li>
      <li><b>自然の星だった</b>：1967年、約1.33秒ごとにきっちりくり返す電波が見つかり、じょうだんで「緑の小人（LGM）」と記録されました。正体は、灯台のように電波を出しながら回る星「パルサー」。大発見でした（{a(U['lgm'],'ケンブリッジ大学')}）。</li>
    </ul>
    <p>見分ける方法の1つが、<b>皿を星からそらす</b>ことです。星へ5分、よそへ5分、と交互に向けて、星を向いたときだけ信号があるかを調べます（{a(U['cad'],'観測の例')}）。3Dの「②確かめる」で試せます。</p>

    <h2>電波は、遠くへ行くほど弱くなる</h2>
    <p id="ucA1">電波は、進むほど広がってうすくなります。距離が2倍になると、同じ広さで受け取れる強さは4分の1、3倍だと9分の1です。</p>
    <p>だから、とても弱い信号をつかまえるために、皿をたくさん並べたり、長い時間聞いたりします。同じ皿なら、雑音と信号の見分けやすさは、2台ずつの「組み合わせ」の数の平方根で良くなります。組み合わせは皿の数の2乗くらいの勢いでふえるので、結局<b>皿の数にほぼ比例</b>します。聞く時間では、<b>時間の平方根</b>でしか良くなりません（{a(U['rad'],'電波干渉計の解説')}をもとに計算）。</p>
    <p class="uc-eq">1皿で42皿と同じくらい はっきり聞くには<br>42 × 42 ＝ <b>約1764倍の時間</b></p>
    <p>アメリカの北カリフォルニアには、直径約6mの皿が42台並び、宇宙人の信号さがしにも使われている観測所があります（{a(U['ata'],'SETI協会')}）。3Dの皿の数は、これに合わせました。</p>

    <h2>信号をさがす先は、どうやって見つける？</h2>
    <p>太陽以外の星を回る惑星（系外惑星）は、2026年12月24日の時点で<b>6,488個</b>が確認されています。そのうち約74%（4,803個）は「トランジット」という方法で見つかりました（{a(U['exo'],'NASA Exoplanet Archive')}）。</p>
    <p id="ucA2">惑星が星の前を横切ると、星の光がほんの少しだけ暗くなります。その小さな変化をさがす方法です（{a(U['tra'],'NASA')}）。</p>
    <p>暗くなる割合は「惑星の半径 ÷ 星の半径」を2回かけた値です。地球が太陽の前を横切っても約0.008%。でも、トラピスト1のような小さな星なら、地球くらいの惑星でも約0.5%暗くなり、見つけやすくなります。</p>

    <h2>「返事」は何才のときに届く？</h2>
    <p>信号が今日届いたとしても、それはむかしに出た信号です。約41光年先のトラピスト1なら、約41年前の「声」を聞いていることになります。</p>
    <p id="ucA3">こちらの返事が着くまでに、また同じ年数。向こうの答えが返るまでに、もう1回。だから答えが返るのは、距離（光年）の2倍の年数がたったころです。</p>
    <p>1974年には、プエルトリコの電波望遠鏡から、約2万5000光年先の星の集まりM13へ、絵の形の電波の手紙が送られました。もし返事があっても、届くのは約5万年後です（{a(U['are'],'NASA')}）。</p>

    <h2>宇宙人はいくつの星にいる？　ドレイクの式</h2>
    <p>1961年、天文学者のドレイクは「わたしたちと電波で話せそうな文明が、天の川銀河にいくつあるか」を考えるために、7つの数のかけ算を作りました（{a(U['drake'],'SETI協会')}）。</p>
    <p class="uc-eq">N ＝ R<sub>*</sub> × f<sub>p</sub> × n<sub>e</sub> × f<sub>l</sub> × f<sub>i</sub> × f<sub>c</sub> × L</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>記号</th><th>意味</th><th>スライダーの幅</th></tr></thead><tbody>
      <tr><td>R<sub>*</sub></td><td>銀河で1年に生まれる星の数</td><td>1〜100個</td></tr>
      <tr><td>f<sub>p</sub></td><td>惑星をもつ星の割合</td><td>10〜100%</td></tr>
      <tr><td>n<sub>e</sub></td><td>1つの星に、生き物がすめそうな惑星がいくつあるか</td><td>0.1〜1個</td></tr>
      <tr><td>f<sub>l</sub></td><td>そこで本当に生き物が生まれる割合</td><td>100万分の1〜100%（設定）</td></tr>
      <tr><td>f<sub>i</sub></td><td>生き物が、かしこい生き物に進化する割合</td><td>1000分の1〜100%</td></tr>
      <tr><td>f<sub>c</sub></td><td>電波などを宇宙へ出すようになる割合</td><td>100分の1〜100%</td></tr>
      <tr><td>L</td><td>電波を出しつづける年数</td><td>100年〜100億年</td></tr>
    </tbody></table></div>
    <p>幅は、2018年の研究が「今の知識で考えられるはんい」としてまとめたものです（{a(U['fermi'],'Sandberg ほか 2018')}）。ただし f<sub>l</sub> は、その研究でもほとんど見当がつかない数とされ、このページで幅を決めました。</p>
    <p>答えは、研究者によって大きくちがいます。</p>
    <ul>
      <li>ドレイク自身の例：<b>約1万</b>（1年に1つ生まれ、平均1万年つづくとした場合）（{a(U['drake'],'SETI協会')}）</li>
      <li>2020年の研究：条件をきびしくすると<b>36</b>（はばは4〜211）。いちばん近い相手まで最大で約1万7000光年（{a(U['cop'],'Westby &amp; Conselice 2020')}。ドレイクの式とは少しちがう考え方です）</li>
      <li>2018年の研究：分からなさをそのまま計算に入れると、銀河に<b>わたしたちだけ</b>の見こみが53〜99.6%（{a(U['fermi'],'Sandberg ほか 2018')}）</li>
    </ul>
    <p>どれが正しいかは、まだ決められません。だからこそ、さがす意味があります。</p>

    <h2>このページで決めたこと（設定）</h2>
    <ul>
      <li>信号の強さは「42皿で約1分聞くと、雑音の10倍になる」と決めた設定です。5分までの観測を約15秒に縮めています。雑音は乱数で作り、時間と皿の数による変わり方は上の式どおりです。</li>
      <li>星図の向きと距離の割合は本物の値ですが、恒星・惑星・銀河の大きさは大きく描いています。まわりの小さな星と、銀河の細かい形は、かざり（模式図）です。</li>
      <li>「おとなりまでの距離」は、直径10万光年・厚さ1000光年の円ばんに、文明が同じように散らばっているとしたときのめやすです（銀河の大きさ：{a(U['mw'],'NASA')}。厚さは設定）。</li>
      <li>観測所の場所は、大きな電波望遠鏡が実際にある場所の例です。</li>
      <li>IAAの取り決めは、空で見た「正体の分からないもの」は対象にしていません。遠い宇宙をさがす研究のための約束です。</li>
    </ul>
"""

REFS = [
    f"International Academy of Astronautics (2026) Declaration of Principles Concerning the Conduct of the Search for Extraterrestrial Intelligence – 2026 Update（1〜8の取り決め・2026年6月1日付）{a(U['iaa'])}",
    f"IAA Press Release 26/01（2026年6月5日・1989年と2010年からの見直し）{a(U['pr'])}",
    f"SETI Institute：FAQ（確かめられた信号はまだない・秘密にする決まりはない）{a(U['faq'])}",
    f"SETI Institute：Allen Telescope Array（直径約6mの皿42台）{a(U['ata'])}",
    f"SETI Institute：Drake Equation（7つの数・N＝1〜数百万・ドレイクの例1万）{a(U['drake'])}",
    f"NASA Exoplanet Archive：Planetary Systems Composite Data（惑星の距離・大きさ・公転、見つけた方法ごとの数。2026年12月24日に取得）{a(U['exo'])}",
    f"NASA：Messier 13（2万5000光年・10万個以上の星）{a(U['m13'])} ／ Messier 31（250万光年）{a(U['m31'])}",
    f"NASA APOD：A Message From Earth（1974年の電波の手紙）{a(U['are'])}",
    f"NASA StarChild：The Milky Way（直径約10万光年・太陽は中心から約2万6000光年）{a(U['mw'])}",
    f"NASA：What's a transit?（惑星が星の前を横切る見つけ方）{a(U['tra'])}",
    f"Sheikh ほか (2021) Analysis of the Breakthrough Listen signal of interest blc1（地球の電波だった例）{a(U['blc'])}",
    f"The Breakthrough Listen Search for Intelligent Life: Technosignature Search of 97 Nearby Galaxies（星とよそを5分ずつ交互に見る方法）{a(U['cad'])}",
    f"University of Cambridge：Pulsars（1967年のパルサーの発見と「LGM」）{a(U['lgm'])}",
    f"Hunter &amp; Napier, Antennas and Receivers in Radio Interferometry（雑音と、時間・皿の数の関係）{a(U['rad'])}",
    f"Sandberg, Drexler &amp; Ord (2018) Dissolving the Fermi Paradox（7つの数の幅・銀河にひとりの見こみ）{a(U['fermi'])}",
    f"Westby &amp; Conselice (2020) The Astrobiological Copernican Weak and Strong Limits for Intelligent Life（36の文明）{a(U['cop'])}",
    f"Penn State（2015）Earliest known fossil of the genus Homo（約280万〜275万年前）{a(U['homo'])}",
    f"nippon.com：3月22日（1925年、日本のラジオ放送の始まり）{a(U['radio'])}",
]

STYLE = r"""
<style>
.uc-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6f3;border:1.5px solid #9fd0c4;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.uc-req b{color:#0b5a4c;font-size:12.5px;white-space:nowrap}.uc-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.uc-lead b{color:#8a4b00;background:linear-gradient(transparent 62%,#ffe7a6 62%)}
.uc-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.uc{padding-top:14px}
.uc-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}.uc-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:54px;padding:5px 3px;cursor:pointer;color:var(--ink)}.uc-tabs button i{display:block;font-style:normal;font-size:17px}.uc-tabs button.on{background:#0c2440;border-color:#0c2440;color:#fff;box-shadow:inset 0 -4px 0 #37d6a8}
#view3d.uc-st{aspect-ratio:16/9.4;border:0;border-radius:18px;background:radial-gradient(circle at 60% 20%,#16305c 0,#0a1730 40%,#050a18 80%);box-shadow:0 14px 34px rgba(8,16,40,.32)}
#view3d.uc-st .load{color:#cfe0f5;font-weight:700;flex-direction:column;gap:14px;z-index:2}#view3d.uc-st .load::before{content:"";width:92px;height:46px;border-radius:0 0 92px 92px;background:linear-gradient(#f3f6fa,#8ea3bd);transform:rotate(-28deg);box-shadow:0 0 40px rgba(90,200,220,.4)}
#view3d .lbl{z-index:2;background:rgba(6,14,30,.76);color:#fff;border-color:rgba(255,255,255,.22);border-radius:8px}#view3d .lbl.acc{background:#0f8f70;border-color:#6ff0cc}
#ucFlash{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:#050a18}
#ucHud{position:absolute;left:12px;top:10px;z-index:4;color:#fff;pointer-events:none;text-shadow:0 1px 8px rgba(0,0,0,.8);max-width:72%}
#ucBig{font-size:28px;font-weight:900;line-height:1.15;font-variant-numeric:tabular-nums}#ucBig small{font-size:15px;margin-left:3px}
#ucSub{font-size:13px;font-weight:700;margin-top:3px;opacity:.95;line-height:1.5}
.uc-if{display:inline-block;background:rgba(226,162,27,.94);color:#2b1a00;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:900;margin-bottom:4px;text-shadow:none}
.uc-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#37d6a8,#0f8f70);color:#03251c;font:inherit;font-weight:900;font-size:16px;padding:11px 22px;min-height:50px;box-shadow:0 5px 0 #07513f,0 12px 22px rgba(0,0,0,.35);cursor:pointer;white-space:nowrap}.uc-go:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #07513f}.uc-go.hey{animation:ucP 1s infinite alternate ease-in-out}@keyframes ucP{to{transform:translateX(-50%) scale(1.06)}}#view3d button{-webkit-tap-highlight-color:transparent}
.uc-msg{margin:10px 0 0;background:#eef6f8;border-left:5px solid #1fa88a;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;min-height:70px;font-weight:600}.uc-msg b{color:#0b5a4c}
.uc-r{margin-top:12px}.uc-r .h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-weight:800;font-size:14.5px}.uc-r .h b{font-size:19px;color:#0b5a4c;font-variant-numeric:tabular-nums}.uc-r input[type=range],.uc-f input{width:100%;height:36px;margin:0;accent-color:#0f8f70;touch-action:pan-y}
.uc-m{position:relative;height:30px;border-radius:9px;background:#0c1a33;overflow:hidden;margin-top:10px}.uc-m i{position:absolute;left:0;top:0;bottom:0;width:0;background:linear-gradient(90deg,#24508f,#37d6a8)}.uc-m u{position:absolute;top:0;bottom:0;left:40%;width:2px;background:#ffcf5a}.uc-m span{position:absolute;inset:0;display:flex;align-items:center;justify-content:space-between;padding:0 11px;color:#fff;font-size:12.5px;font-weight:800;text-shadow:0 1px 4px #000}
.uc-steps{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;margin-top:12px}.uc-steps button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:12.5px;line-height:1.3;min-height:52px;padding:3px 0;cursor:pointer;color:var(--ink);white-space:nowrap}.uc-steps button i{display:block;font-style:normal;font-size:15px}.uc-steps button.dn{background:#e6f5f0;border-color:#8fcfbd}.uc-steps button.on{background:#0f8f70;border-color:#0f8f70;color:#fff}
.uc-tag{display:inline-block;background:#0c2440;color:#fff;border-radius:6px;font-size:11.5px;font-weight:800;padding:1px 7px;margin-left:6px;vertical-align:2px;white-space:nowrap}
.uc-two{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}.uc-two fieldset{border:1.5px solid var(--line);border-radius:14px;padding:4px 10px 10px;margin:0;min-width:0}.uc-two legend{font-size:13px;font-weight:800;padding:0 6px}.uc-two .r{display:grid;grid-template-columns:1fr 1fr;gap:6px}.uc-two button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-size:13.5px;font-weight:800;min-height:46px;padding:3px;cursor:pointer;color:var(--ink)}.uc-two button.on{background:#0c2440;border-color:#0c2440;color:#fff}
.uc-stars{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:12px}.uc-stars button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:13px;line-height:1.35;min-height:58px;padding:5px 4px;cursor:pointer;color:var(--ink)}.uc-stars small{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}.uc-stars button.on{background:#0c2440;border-color:#0c2440;color:#fff}.uc-stars button.on small{color:#a9ecd8}
.uc-tl{margin-top:10px}.uc-tl .t{display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--ink-2);margin-top:-4px;text-align:center;line-height:1.35}
.uc-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}.uc-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.uc-cards div.on{border-color:#1fa88a;box-shadow:0 0 0 2px #bfe9dd}.uc-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.uc-cards b{display:block;font-size:20px;line-height:1.3;color:#0c2440;font-variant-numeric:tabular-nums}.uc-cards small{display:block;font-size:12.5px;color:var(--ink);line-height:1.5;font-weight:700}
.uc-pre{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:12px}.uc-pre button{border:1.5px solid #0c2440;background:#fff;color:#0c2440;border-radius:12px;font:inherit;font-weight:800;font-size:13px;line-height:1.35;min-height:50px;padding:4px 2px;cursor:pointer}.uc-pre button.dice{background:#ffcf5a;border-color:#c48a00;color:#3a2500}
.uc-n{background:#0c1a33;color:#fff;border-radius:16px;padding:12px 15px;margin-top:10px}.uc-n span{font-size:13px;font-weight:700;color:#b9cbe8}.uc-if.off{display:none}.uc-n b{display:block;font-size:30px;line-height:1.25;color:#7df0cb;font-variant-numeric:tabular-nums}.uc-n p{margin:3px 0 0;font-size:14px;line-height:1.65}
.uc-ax{position:relative;height:44px;margin:12px 6px 0}.uc-ax::before{content:"";position:absolute;left:0;right:0;top:12px;height:4px;border-radius:4px;background:linear-gradient(90deg,#32466e 0 44.4%,#1fa88a 44.4%)}.uc-ax em{position:absolute;top:22px;transform:translateX(-50%);font-style:normal;font-size:11px;color:#b9cbe8;white-space:nowrap}.uc-ax i{position:absolute;top:7px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:#ffcf5a;opacity:.4;transition:left .4s}.uc-ax i.now{opacity:1;box-shadow:0 0 10px #ffcf5a}
.uc-f{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px;margin-top:12px}.uc-f label{display:flex;justify-content:space-between;gap:8px;font-size:13.5px;font-weight:800;line-height:1.4}.uc-f label b{color:#0b5a4c;white-space:nowrap}.uc-f small{font-weight:700;color:var(--ink-2)}
.uc-eq{background:#eaf4f3;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.uc-st{aspect-ratio:1/1.28}#ucHud{max-width:94%}#ucBig{font-size:21px}#ucSub{font-size:12px}.uc-if{font-size:10.5px}.uc-go{left:calc(50% - 21px)}.uc-tabs button{font-size:12.5px}.uc-two{grid-template-columns:1fr}.uc-stars{grid-template-columns:1fr 1fr}.uc-stars button{min-height:52px}.uc-cards{gap:6px}.uc-cards div{padding:8px 8px}.uc-cards b{font-size:16px}.uc-cards small{font-size:11.5px}.uc-f{grid-template-columns:1fr}.uc-pre button{font-size:12px}.uc-go{font-size:15px;padding:10px 18px}.uc-steps button{font-size:11.5px}.uc-n b{font-size:26px}}
@media (prefers-reduced-motion:reduce){.uc-go.hey{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel uc">
    <div class="uc-tabs" id="ucTabs" role="group" aria-label="見る場面">
      <button type="button" data-i="0"><i>📡</i>①さがす</button><button type="button" data-i="1"><i>🔍</i>②確かめる</button><button type="button" data-i="2"><i>⏳</i>③返事</button><button type="button" data-i="3"><i>🌌</i>④いくつ？</button>
    </div>
    <div id="view3d" class="view3d dark uc-st" role="img" aria-label="夜の観測所にならぶ電波望遠鏡の3D。雑音の中から信号の山が立ち上がる。場面を切りかえると、信号を確かめる手順、星までの立体の地図、銀河の中の文明の数を見られる">
      <div class="load">望遠鏡を空へ向けています…</div>
      <div id="ucFlash"></div>
      <div id="ucHud"><div class="uc-if">「もしも」の世界</div><div id="ucBig">信号をさがしています</div><div id="ucSub"></div></div>
      <button type="button" class="uc-go" id="ucGo">📡 さがしています…</button>
    </div>

    <p class="uc-msg" id="ucMsg" aria-live="polite"></p>

    <div id="ucP0">
      <div class="uc-m" aria-hidden="true"><i id="ucMi"></i><u></u><span><em style="font-style:normal" id="ucMt">信号の強さ</em><em style="font-style:normal">黄色の線＝雑音の10倍</em></span></div>
      <div class="uc-r"><div class="h"><label for="ucDish">星へ向ける皿の数</label><b><span id="ucDv">42</span>台</b></div><input type="range" id="ucDish" min="1" max="42" step="1" value="42"></div>
    </div>

    <div id="ucP1" hidden>
      <div class="uc-steps" id="ucSteps">__STEPS__</div>
      <div class="uc-two" id="ucTwo">
        <fieldset><legend>皿の向き</legend><div class="r" id="ucOff"><button type="button" data-x="0">星へ</button><button type="button" data-x="1">よそへ</button></div></fieldset>
        <fieldset><legend>もし、信号の正体が…</legend><div class="r" id="ucSrc"><button type="button" data-x="0">星から</button><button type="button" data-x="1">地球の電波</button></div></fieldset>
      </div>
    </div>

    <div id="ucP2" hidden>
      <div class="uc-stars" id="ucStars">__STARS__</div>
      <div class="uc-tl"><input type="range" id="ucT" min="0" max="3" step="0.005" value="0" aria-label="信号の旅を進める" style="width:100%;height:36px;accent-color:#0f8f70;touch-action:pan-y"><div class="t"><span>信号が<br>出た</span><span>地球に届く<br>（いま）</span><span>返事が<br>向こうへ</span><span>答えが<br>返る</span></div></div>
      <div class="uc-cards"><div id="cS"><span>この信号が出たのは</span><b></b><small></small></div><div id="cR"><span>返事が向こうに着くのは</span><b></b><small></small></div><div id="cB"><span>答えが返ってくるのは</span><b></b><small></small></div></div>
      <div class="uc-r"><div class="h"><label for="ucAge">あなたの年れい（いま）</label><b><span id="ucAv">10</span>才</b></div><input type="range" id="ucAge" min="1" max="90" step="1" value="10"></div>
    </div>

    <div id="ucP3" hidden>
      <div class="uc-n"><span>天の川銀河にある、電波で話せそうな文明の数（計算の答え）</span><b id="ucN"></b><p id="ucNt"></p><div class="uc-ax" id="ucAx" aria-hidden="true"><em style="left:0;transform:none">1億分の1</em><em style="left:44.4%">1つ</em><em style="left:66.7%">1万</em><em style="left:100%;transform:translateX(-100%)">100億</em></div></div>
      <div class="uc-pre" id="ucPre"><button type="button" data-k="lo">少なめ</button><button type="button" data-k="dr">ドレイク<br>の例</button><button type="button" data-k="hi">多め</button><button type="button" class="dice" data-k="dice">🎲<br>サイコロ</button></div>
      <div class="uc-f" id="ucF"></div>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
const $ = id => document.getElementById(id), STARS = __STARS_J__, STEP = __STEPS_J__;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const UC = window.UC = { tab: 0, n: 42, sec: 0, off: false, earth: false, demo: true, step: 0, star: 0, age: 10, T: 0, play: true, ready: false, busy: false, STARS, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches };
const subs = []; UC.on = f => subs.push(f); UC.emit = e => subs.forEach(f => f(e));
// ---- ① 信号の見分けやすさ：皿の数に比例、聞いた時間の平方根に比例（42皿・約1分で雑音の10倍＝設定） ----
const S0 = 10 / (42 * Math.sqrt(60)); UC.MAXS = 300;
UC.snr = (n, sec) => S0 * n * Math.sqrt(sec);
// ---- ③ 年数 ----
const d0 = new Date(), NOW = UC.NOW = d0.getFullYear() + (d0.getMonth() + d0.getDate() / 31) / 12;
UC.trip = (ly, age) => ({ ly, sent: NOW - ly, reach: NOW + ly, back: NOW + 2 * ly, ageSent: age - ly, ageReach: age + ly, ageBack: age + 2 * ly });
const comma = x => Math.round(x).toLocaleString('en-US');
const big = x => x < 99.5 ? (Math.round(x * 10) / 10).toString() : x < 1e4 ? comma(x) : x < 1e8 ? (x < 1e5 ? Math.floor(x / 1e4) + '万' + (Math.round(x % 1e4 / 1000) ? Math.round(x % 1e4 / 1000) * 1000 : '') : comma(x / 1e4) + '万') : (Math.round(x / 1e7) / 10).toLocaleString('en-US') + '億'; UC.big = big;
const ERA = [[2019.33, '令和'], [1989, '平成'], [1926.98, '昭和'], [1912.55, '大正'], [1868, '明治'], [1603, '江戸時代'], [1573, '安土桃山時代'], [1336, '室町時代'], [1185, '鎌倉時代'], [794, '平安時代'], [710, '奈良時代'], [592, '飛鳥時代'], [250, '古墳時代'], [-300, '弥生時代の終わりごろ']];
const eraOf = (y, ly) => ly > 1e6 ? '人のなかまが、アフリカにいたころ' : ly > 1e4 ? '旧石器時代' : (ERA.find(e => y >= e[0]) || ['', ''])[1];
const yOf = (y, ly, dir) => ly < 5000 ? Math.floor(y) + '年' : '約' + big(ly) + '年' + dir;
const ageOf = a => a < 0 ? 'あなたは、まだ生まれていません' : a < 111 ? 'あなたは ' + Math.floor(a) + '才' : '人の一生 約' + big(Math.round((a - UC.age) / 80 * 10) / 10) + '回ぶん あと';
UC.txt = { eraOf, yOf, ageOf };
// ---- ④ ドレイクの式 ----
const F = [['R', '銀河で1年に生まれる星', 1, 100, v => big(Math.round(v * 10) / 10) + '個'], ['fp', '惑星をもつ星の割合', .1, 1], ['ne', 'すめそうな惑星の数', .1, 1, v => v.toFixed(2).replace(/0$/, '') + '個'], ['fl', '生き物が生まれる割合', 1e-6, 1], ['fi', 'かしこい生き物に進化する割合', .001, 1], ['fc', '宇宙へ電波を出す割合', .01, 1], ['L', '電波を出しつづける年数', 100, 1e10, v => big(v) + '年']];
const pct = v => v >= .0995 ? Math.round(v * 100) + '%' : v > .0011 ? (v * 100).toPrecision(2).replace(/\.0$/, '') + '%' : big(1 / v) + '分の1';
const PRE = { lo: { R: 3, fp: .5, ne: .2, fl: 1e-4, fi: .01, fc: .1, L: 1e4 }, dr: { R: 10, fp: 1, ne: 1, fl: 1, fi: 1, fc: .1, L: 1e4 }, hi: { R: 10, fp: 1, ne: .5, fl: 1, fi: .5, fc: .5, L: 1e7 } };
UC.D = { ...PRE.dr }; UC.N = D => D.R * D.fp * D.ne * D.fl * D.fi * D.fc * D.L;
UC.near = N => { const A = Math.PI * 5e4 * 5e4; return Math.max(.5 * Math.sqrt(A / N), .554 * Math.cbrt(A * 1000 / N)); };   // 円ばんに散らばるとしたときの、いちばん近い相手（めやす）
const nTxt = N => N >= 1 ? '約' + (N < 10 ? (Math.round(N * 10) / 10) : N < 1000 ? Math.round(N) : big(+N.toPrecision(2))) + (N < 9999.5 ? 'こ' : '') : '1より少ない'; UC.nTxt = nTxt;
const xOf = N => clamp((Math.log10(N) + 8) / 18) * 100, hist = [];
$('ucF').innerHTML = F.map(([k, t]) => `<div><label for="f_${k}"><span>${t}</span><b id="v_${k}"></b></label><input type="range" id="f_${k}" min="0" max="1" step="0.005"></div>`).join('');
const dVal = () => F.forEach(([k, , a, b, f]) => { $('v_' + k).textContent = (f || pct)(UC.D[k]); if (document.activeElement !== $('f_' + k)) $('f_' + k).value = Math.log(UC.D[k] / a) / Math.log(b / a); });
F.forEach(([k, , a, b]) => $('f_' + k).addEventListener('input', e => { UC.D[k] = a * Math.pow(b / a, +e.target.value); UC.emit('drake'); }));
const mark = N => { hist.push(N); if (hist.length > 14) hist.shift(); };
let ax = []; const drawAx = N => { while (ax.length < hist.length + 1) { const i = document.createElement('i'); $('ucAx').appendChild(i); ax.push(i); } ax.forEach((i, j) => { const now = j === ax.length - 1; i.className = now ? 'now' : ''; i.style.left = xOf(now ? N : hist[j] ?? N) + '%'; }); };
$('ucPre').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; mark(UC.N(UC.D)); if (b.dataset.k === 'dice') F.forEach(([k, , a, c]) => UC.D[k] = a * Math.pow(c / a, Math.random())); else UC.D = { ...PRE[b.dataset.k] }; if (document.activeElement) document.activeElement.blur(); UC.emit('drake'); });
// ---- 表示 ----
const last = {}, put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).innerHTML = t; } };
const card = (id, b, s) => { const e = $(id); if (last[id] === b + s) return; last[id] = b + s; e.children[1].textContent = b; e.children[2].textContent = s; };
UC.found = () => UC.snr(UC.n, UC.sec) >= 10;
function go(t, hey) { put('ucGo', t); $('ucGo').classList.toggle('hey', !!hey); }
function draw() {
  const t = UC.tab; document.querySelectorAll('#ucTabs button').forEach((b, i) => { b.classList.toggle('on', i === t); b.setAttribute('aria-pressed', i === t); }); for (let i = 0; i < 4; i++) $('ucP' + i).hidden = i !== t; document.querySelector('.uc-if').classList.toggle('off', t > 1);
  if (t === 0) {
    const s = UC.snr(UC.n, UC.sec), end = UC.sec >= UC.MAXS, m = Math.floor(UC.sec / 60), ss = Math.floor(UC.sec % 60);
    put('ucBig', s >= 10 ? '信号だ！ 雑音の' + Math.round(s) + '倍' : s >= 5 ? 'あやしい山がある？' : '信号をさがしています'); put('ucSub', '皿' + UC.n + '台で ' + m + '分' + String(ss).padStart(2, '0') + '秒 聞きました'); $('ucMi').style.width = clamp(s / 25) * 100 + '%'; put('ucMt', '信号の強さ 雑音の' + s.toFixed(1) + '倍'); put('ucDv', String(UC.n));
    put('ucMsg', s >= 10 ? '雑音の中から、<b>1つの高さ（周波数）だけの電波</b>が立ち上がりました。自然の星では、めずらしい形です。でも、まだ「宇宙人だ！」とは言えません。次は、本物かどうかを確かめます。' : end ? '5分聞いても、雑音とはっきり区別できません。<b>皿をふやす</b>と、弱い信号も見えてきます。' + (UC.n < 42 ? 'いまの皿の数だと、42台の約' + big(Math.round((42 / UC.n) ** 2)) + '倍の時間がかかります。' : '') : s >= 5 ? '山のようなものが見えます。でも、雑音がたまたま高くなっただけかもしれません。もう少し聞いてみましょう。' : 'ギザギザは、宇宙や機械から来る<b>雑音</b>です。長く聞くほど、かくれていた信号が見えてきます。皿の数を変えて、くらべてみましょう。');
    go(s >= 10 ? '🔍 本物か、確かめる ▶' : end ? '↻ もう一度さがす' : '📡 さがしています…', s >= 10);
  } else if (t === 1) {
    const q = STEP[UC.step]; document.querySelectorAll('#ucSteps button').forEach((b, i) => { b.classList.toggle('on', i === UC.step); b.classList.toggle('dn', i < UC.step); }); $('ucTwo').hidden = UC.step !== 0;
    put('ucBig', q.t); put('ucSub', UC.step === 0 ? (UC.off ? (UC.earth ? '星からそらしたのに、信号が消えない' : '星からそらしたら、信号が消えた') : '星へ向けると、信号がある') : UC.step === 4 ? 'まだ送らない' : UC.step === 1 ? '見える場所が、交代で見はる' : UC.step === 2 ? '調べた人たちの意見をそろえる' : '人びと・研究者・国連へ');
    const r = UC.step === 0 ? (UC.earth ? (UC.off ? ' → <b>地球の電波でした。</b>宇宙人ではありません。' : ' → 「よそへ」を押してみましょう。') : (UC.off ? ' → 消えました。<b>星の方から来ているようです。</b>' : ' → 「よそへ」を押すと…？')) : '';
    put('ucMsg', q.h + r + '<span class="uc-tag">' + q.p + '</span>'); go(UC.step < 4 ? '次の段階へ ▶' : '⏳ 返事を待つと何年？ ▶', false);
    seg('ucOff', UC.off); seg('ucSrc', UC.earth);
  } else if (t === 2) {
    const S = STARS[UC.star], r = UC.trip(S.ly, UC.age), k = UC.T, p = Math.min(2, Math.floor(k)), f = k - p, ly = S.ly;
    document.querySelectorAll('#ucStars button').forEach((b, i) => b.classList.toggle('on', i === UC.star));
    const y = p === 0 ? -ly * (1 - f) : ly * (p - 1 + f), a = UC.age + y; put('ucBig', Math.abs(y) < .05 ? 'いま' : '<small style="margin:0">いまから</small>' + big(Math.abs(y)) + '<small>年' + (y < 0 ? '前' : 'あと') + '</small>');
    put('ucSub', (p === 0 ? '信号が、地球へ向かっています' : p === 1 ? '返事が、向こうへ進んでいます' : f > .995 ? '向こうの答えが、地球に届きました' : '向こうの答えが、もどってきます') + '<br>' + ageOf(a));
    card('cS', yOf(r.sent, ly, '前'), (ly < 1e4 ? eraOf(r.sent, ly) + '。' : eraOf(r.sent, ly)) + (ly < 90 ? ageOf(r.ageSent) : '')); card('cR', yOf(r.reach, ly, 'あと'), ageOf(r.ageReach)); card('cB', yOf(r.back, 2 * ly, 'あと'), ageOf(r.ageBack));
    ['cS', 'cR', 'cB'].forEach((c, i) => $(c).classList.toggle('on', i === p)); if (!dragT) $('ucT').value = k; put('ucAv', String(UC.age));
    put('ucMsg', '<b>' + S.n + '</b>（約' + big(ly) + '光年）。' + S.i + 'もしここから信号が来たら、答えが返るのは<b>約' + big(2 * ly) + '年あと</b>です。'); go(UC.play ? '❚❚ とめる' : '▶ 信号の旅を見る', false);
  } else {
    const N = UC.N(UC.D), d = UC.near(Math.max(1, N)); dVal(); drawAx(N); put('ucN', nTxt(N)); put('ucBig', '文明の数 ' + nTxt(N)); put('ucSub', N >= 1 ? '緑に光る点が、ほかの文明' + (N > 5000 ? '（5000こまで表示）' : '（計算上）') : 'わたしたちだけ、かもしれない');
    put('ucNt', N >= 1 ? 'いちばん近い おとなりまで、めやすで<b style="display:inline;font-size:inherit">約' + big(+d.toPrecision(2)) + '光年</b>。答えが返るまで約' + big(+(2 * d).toPrecision(2)) + '年です。' : '同じ銀河を約' + big(+(1 / N).toPrecision(2)) + 'こ さがして、やっと1つ見つかる計算です。');
    put('ucMsg', '7つの数をかけ算する「<b>ドレイクの式</b>」です。どの数も本当の値がよく分かっていないので、答えは大きく変わります。サイコロを何回かふって、答えの散らばりを見てみましょう。'); go('🎲 サイコロで決める', false);
  }
}
const seg = (id, x) => [...$(id).children].forEach(b => { const on = !!+b.dataset.x === x; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
let dragT = false, demoT = 0, hold = 0;
UC.setTab = i => { if (i === UC.tab) return; UC.tab = i; if (i === 0) UC.sec = 0; if (i === 1) { UC.step = 0; UC.off = false; UC.earth = false; UC.demo = true; demoT = 0; } if (i === 2) { UC.T = 0; UC.play = true; hold = 1.2; } UC.emit('tab'); };
UC.setStep = i => { UC.step = i; if (i === 0) { UC.off = false; demoT = 0; } UC.emit('step'); };
UC.setStar = i => { UC.star = i; UC.T = 0; UC.play = true; hold = UC.reduce ? .4 : 2.6; UC.emit('star'); };
UC.tick = dt => {   // 3Dが毎コマ呼ぶ
  if (UC.busy) return;
  if (UC.tab === 0 && UC.sec < UC.MAXS) { UC.sec = Math.min(UC.MAXS, UC.sec + dt * 20); draw(); }
  if (UC.tab === 1 && UC.step === 0 && UC.demo) { demoT += dt; const o = demoT % 8 > 4; if (o !== UC.off) { UC.off = o; UC.emit('off'); } }
  if (UC.tab === 2 && UC.play) { if (hold > 0) hold -= dt; else { const a = UC.T; UC.T = Math.min(3, a + dt / 3.4); if (Math.floor(a) !== Math.floor(UC.T) && UC.T < 3) { UC.T = Math.floor(UC.T); hold = .9; UC.emit('arrive'); } if (UC.T >= 3) { UC.play = false; UC.emit('arrive'); } draw(); } }
};
UC.on(() => draw());
$('ucTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) UC.setTab(+b.dataset.i); });
$('ucSteps').addEventListener('click', e => { const b = e.target.closest('button'); if (b) UC.setStep(+b.dataset.i); });
$('ucStars').addEventListener('click', e => { const b = e.target.closest('button'); if (b) UC.setStar(+b.dataset.i); });
$('ucOff').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { UC.demo = false; UC.off = !!+b.dataset.x; UC.emit('off'); } });
$('ucSrc').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { UC.earth = !!+b.dataset.x; demoT = 0; if (UC.demo) UC.off = false; UC.emit('off'); } });
$('ucDish').addEventListener('input', e => { UC.n = +e.target.value; if (UC.sec >= UC.MAXS && !UC.found()) UC.sec = UC.MAXS; UC.emit('n'); });
$('ucAge').addEventListener('input', e => { UC.age = +e.target.value; UC.emit('age'); });
$('ucT').addEventListener('input', e => { dragT = true; UC.play = false; UC.T = +e.target.value; UC.emit('T'); }); $('ucT').addEventListener('change', () => { dragT = false; });
$('ucGo').addEventListener('click', () => {
  if (UC.tab === 0) { if (UC.found()) UC.setTab(1); else { UC.sec = 0; UC.emit('again'); } }
  else if (UC.tab === 1) { if (UC.step < 4) UC.setStep(UC.step + 1); else UC.setTab(2); }
  else if (UC.tab === 2) { if (UC.play) UC.play = false; else { if (UC.T >= 2.999) UC.T = 0; UC.play = true; hold = .2; } UC.emit('play'); }
  else $('ucPre').querySelector('.dice').click();
});
// ---- 記事の表 ----
$('ucTb').innerHTML = STARS.map(S => { const r = UC.trip(S.ly, 0), l = S.ly; return `<tr><td>${S.n}</td><td>約${big(l)}光年</td><td>${yOf(r.sent, l, '前')}（${eraOf(r.sent, l)}）</td><td>約${big(l)}年あと</td><td>約${big(2 * l)}年あと</td></tr>`; }).join('');
const shareText = () => { const S = STARS[UC.star], a = UC.age + 2 * S.ly; return UC.tab === 3 ? `【もし宇宙人を発見すると？】ドレイクの式で計算したら、銀河にある文明の数は「${nTxt(UC.N(UC.D))}」になった。` : `【もし宇宙人を発見すると？】${S.n}（約${big(S.ly)}光年）から信号が来たら、返事の答えが返るのは約${big(2 * S.ly)}年あと。${a < 111 ? UC.age + '才のわたしは' + Math.floor(a) + '才。' : 'ずっと先の時代の人が受け取る。'}`; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/uchuujin-hakken/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/uchuujin-hakken/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { UC, trip: UC.trip, snr: UC.snr, N: UC.N, near: UC.near, PRE });
draw();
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
    steps = "".join(f'<button type="button" data-i="{i}"><i>{"①②③④⑤"[i]}</i>{s["b"]}</button>' for i, s in enumerate(STEPS))
    def ly(x): return f"{x:.1f}" if x < 99.5 else f"{x:,.0f}" if x < 1e4 else "2万5000" if x < 1e6 else "250万"
    stars = "".join(f'<button type="button" data-i="{i}">{esc(s["n"])}<small>約{ly(s["ly"])}光年・{esc(s["s"])}</small></button>' if s["k"] in ("prox", "teeg", "trap") else f'<button type="button" data-i="{i}">{esc(s["n"])}<small>約{ly(s["ly"])}光年</small></button>' for i, s in enumerate(STARS))
    body = BODY.replace("__STEPS__", steps).replace("__STARS__", stars)
    js = JS.replace("__STARS_J__", json.dumps(STARS, ensure_ascii=False)).replace("__STEPS_J__", json.dumps(STEPS, ensure_ascii=False))
    ver = hashlib.md5(io.open(os.path.join(ROOT, "sims", SLUG, "view3d.js"), "rb").read()).hexdigest()[:8]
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
<link rel="stylesheet" href="../../assets/three/sim3d.css?v=1">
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
{STYLE}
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
    <h1>{esc(NAME)}</h1>
    <p class="uc-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead uc-lead">{LEAD}</p>
  </div>
{body}
  <p class="uc-note">{NOTE}</p>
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

<script>
(() => {{
"use strict";
{js}
}})();
</script>
<script type="module" src="view3d.js?v={ver}"></script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>ShareCounter.initSim({{ simId:'{SLUG}', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
"""


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    io.open(out, "w", encoding="utf-8", newline="\n").write(build())
    print("wrote", out)
