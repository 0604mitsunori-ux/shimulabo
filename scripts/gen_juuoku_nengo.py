# -*- coding: utf-8 -*-
"""「10億年後の地球ですごす」（リクエスト 775c08cce2）のページを書き出す。
   python -X utf8 scripts/gen_juuoku_nengo.py  →  python -X utf8 scripts/_patch_fig3d.py juuoku-nengo
   主役の3D = sims/juuoku-nengo/view3d.js、解説の図 = sims/juuoku-nengo/figs.js。数字の計算はこのページの window.JU だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "juuoku-nengo"
NAME = "10億年後の地球ですごす"
CAT = "ふしぎ・現象"
REQ = "じゅうおくねんごのちきゅうですごす"   # 読者のリクエスト（原文のまま）
TITLE = "10億年後の地球ですごす 3D｜地球はいつまで住める？海・太陽・1日の長さの未来を見て、地面におりて1日すごす｜シミュラボ"
DESC = ("10億年後の地球はどうなる？時間のスライダーを動かすと、宇宙から見た地球の海・雲・大陸と太陽の明るさが変わり、「地面におりる」とその時代で1日をすごせる無料の3Dシミュレーター。"
        "太陽は約10%明るく、1日は約30時間。海がいつなくなるかは計算によって幅があります。地球の未来を、論文と公的機関の数字で。")
OG_T = "10億年後の地球で\n1日すごしてみた"
OG_D = "海は？空気は？1日は何時間？ 時間のスライダーを動かして、未来の地球の地面におりてみよう。"
LEAD = "時間のスライダーを動かすと、地球が10億年後、50億年後へ変わっていきます。気になる時代で「地面におりる」を押すと、その場所で1日をすごせます。"
NOTE = "太陽の明るさ・1日の長さ・月の距離は、論文と公的機関の数字からの計算です。大陸の形・景色・空の色・その場の気温は、見やすくするための設定（模式図）です。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    sun="https://arxiv.org/abs/0801.4031",
    lec="https://arxiv.org/abs/1312.3337",
    leck="https://phys.org/news/2013-12-goldilocks-clue-habitable-planets.html",
    wolf="https://doi.org/10.1002/2015JD023302",
    nasaw="https://astrobiology.nasa.gov/news/under-the-bright-lights-of-an-aging-sun/",
    toho="https://www.toho-u.ac.jp/press/2020_index/20210302-1122.html",
    plant="https://arxiv.org/abs/2409.10714",
    jam="https://www.jamstec.go.jp/j/about/press_release/archive/2016/20160804.pdf",
    bri="https://bristol.ac.uk/news/2023/september/nature-geoscience-extreme-heat.html",
    nao="https://eco.mtk.nao.ac.jp/koyomi/wiki/C4ACBCAE2FC4ACBCAECBE0BBA4.html",
    ecl="https://science.gsfc.nasa.gov/attic/eclipse2017.gsfc.nasa.gov/what's-very-last-solar-eclipse.html",
    ven="https://nssdc.gsfc.nasa.gov/planetary/factsheet/venusfact.html",
    nw="https://faculty.wcas.northwestern.edu/infocom/The%20Website/evolution.html",
    jma="https://www.jma.go.jp/jma/kishou/books/co2/co2_2.pdf",
    ipcc="https://www.data.jma.go.jp/cpdinfo/ipcc/ar6/IPCC_AR6_WGI_HS_JP.pdf",
    homo="https://humanorigins.si.edu/evidence/human-fossils/species/homo-sapiens",
    dino="https://www.natureasia.com/ja-jp/research/highlight/13731",
)

FAQ = [
    ("10億年後の地球はどうなりますか？", "太陽が今より約10%明るくなり、地球はずっと暑くなると計算されています。空気の酸素も、約10億年後を境に急に少なくなるという研究があります。海については「約10億年でなくなる」という計算と「15億年以上残る」という計算があり、決着はついていません。"),
    ("地球はいつまで住めますか？", "「何が住むか」で答えが変わります。空気の酸素が今の10%以上ある期間は、残り10.5±1.6億年という研究があります。海の水は15億年以上残るという計算もあり、小さな生き物なら、もっと長く生きられるかもしれません。反対に、2.5億年後の超大陸の形によっては、ほ乳類がくらせる陸地が8〜16%にへるという計算もあります。"),
    ("どうして太陽は明るくなるのですか？", "太陽の中心では、4つの水素が1つのヘリウムに変わっています。粒の数がへるので中心が少しずつちぢみ、温度が上がって、燃え方が強くなるからです。明るさは約1億1000万年で1%ずつ増えています。"),
    ("10億年後の1日は何時間ですか？", "1日が100年で約2ミリ秒ずつ長くなるペースがそのまま続くと、約29.6時間です。ただし、このペースは海や大陸の形で変わるので、実際にはずれると考えられます。"),
    ("月はなくなってしまいますか？", "なくなりません。1年に約3.8cmずつ遠ざかっているので、このペースのままなら10億年後は約3万8000km遠くなり、大きさは今の約91%に見えます。"),
    ("いま起きている地球温暖化も、太陽が明るくなるせいですか？", "ちがいます。太陽が1%明るくなるには約1億1000万年かかります。今の温暖化は、人間の活動で二酸化炭素などが増えたことが原因で、桁ちがいに速い変化です。"),
    ("こわくなりました。だいじょうぶですか？", "だいじょうぶです。10億年を1年に縮めると、100年の人生は約3秒です。ヒトという種が生まれてから今までも、まだ約2時間38分。人の時間で考えると、ずっとずっと先の話です。"),
]

REL = [("hoshi-isshou", "⭐", "星の一生"), ("solar-system", "🪐", "太陽系シミュレーター"), ("galaxy-collision", "🌌", "銀河の衝突"),
       ("chikyu-10bai", "🌍", "地球が10倍の大きさになったら"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"), ("ondanka-taikan", "🌡️", "あなたの街、40年でどれだけ暑くなった？"), ("chikyu-hiruyoru-3d", "🌗", "昼と夜の地球 3D")]

STOPS = [0, 1, 2.5, 5, 10, 15, 50]
STOP_L = ["今", "1億", "2.5億", "5億", "10億", "15億", "50億"]

# 宇宙から見たときの見どころ（l=海が残る計算 / e=海が早くなくなる計算、a=アメイジア / u=パンゲア・ウルティマ）
SEE = {
    "0": "青い海、白い雲、夜の側には街の光。ここが出発点です。",
    "1": "大陸がゆっくり動きます。太陽は約1%明るいだけ。街の光を描いていないのは、そのころ人がいるかどうか、だれにも分からないからです。",
    "2a": "大陸が北に集まって「アメイジア」という超大陸になる、という計算があります（海洋研究開発機構・2016年）。日本も、大陸にはさまれて、その一部に。",
    "2u": "大西洋が閉じて「パンゲア・ウルティマ」ができる、という予想もあります。この形だと、陸の広い範囲が40〜50℃になる計算です（ブリストル大学・2023年）。",
    "3": "太陽は約5%明るくなります。ここから先の大陸の場所は、このページの想像です。",
    "4l": "太陽は約10%明るくなります。海はまだある、という計算です。空気の酸素は、このころを境に急にへっていく、という研究があります。",
    "4e": "「約10億年で海の水がなくなる」という計算の場合です。海の蒸発が止まらなくなり、厚い雲と水蒸気に包まれはじめます。",
    "5l": "海は残っているけれど、とても熱い。空は厚い雲と湯気でかすみます。",
    "5e": "海が消えて、白い塩と岩の星になりました。",
    "6": "太陽は今の約1.7倍の明るさ。今の金星が受けている光（地球の約1.9倍）に近づきます。海は、もう残っていないと考えられます。",
}
# 地上の1日（朝・昼・夕・夜）
DAY = {
    "0": ["海ぞいの町に朝日がさします。水もあるし、息もできる。", "太陽がいちばん高いころ。24℃くらいで、ちょうどいい暖かさ。", "空がオレンジ色に。1日はもうすぐおわり。", "灯台の光と、まんまるの月。24時間で1日がひとめぐり。"],
    "1": ["町も灯台もない、しずかな海べ。空気は今とほとんど同じです。", "太陽は1%だけ明るい。見た目では気づきません。", "夕やけの色も、今とそっくり。", "月は3,800km遠くなっただけ。でも1日は約33分長くなりました。"],
    "2a": ["海が遠くへ行ってしまいました。日本は大陸の内側、目の前は高い山。", "38℃（設定）。海が遠い内陸は、昼は暑く、夜は冷えます。", "かわいた風。山のかげが長くのびます。", "夜は18℃（設定）まで下がります。1日は約25.4時間です。"],
    "2u": ["海べだけれど、朝からむし暑い。", "48℃（設定）。ほ乳類には暑すぎる場所が多くなる、という計算があります。", "やっと日がかたむきました。植物は水をためる形に（想像）。", "夜も28℃（設定）。1日は約25.4時間です。"],
    "3": ["見たことのない形の植物（想像）。息はできそうです。", "38℃（設定）。今の日本の、とても暑い日くらい。", "かさの形の葉が、夕日をうけています。", "月は今の95%の大きさ。太陽を全部かくす日食は、約6.5億年後が最後といわれます。"],
    "4l": ["空がかすんでいます。酸素がへりはじめるころなので、ドームの中から。", "46℃（設定）。海はまだあって、湯気が立っています。", "緑はほんの少し。水べの色は、小さな生き物（想像）。", "1日は約29.6時間。月は今の91%の大きさに見えます。"],
    "4e": ["厚い雲。海の水がどんどん蒸発しています。", "74℃（設定）。水蒸気が熱をとじこめます。", "海がひいて、底が見えてきました。", "雲で星が見えません。1日は約29.6時間です。"],
    "5l": ["湯気でまっ白。海はまだあるけれど、おふろよりずっと熱い。", "80℃（設定）。空気に酸素はほとんどありません。", "太陽がぼんやりとしずんでいきます。", "雲がふとんのようになって、夜も64℃（設定）。1日は約32.3時間。"],
    "5e": ["海だった場所に、白い塩の大地が広がります。", "100℃より熱い（設定）。雨はもうふりません。", "かわいた空に、夕日がしずみます。", "雲が少なくて、星がきれい。1日は約32.3時間です。"],
    "6": ["太陽は今の約1.7倍明るく、はばは約1.3倍。", "100℃より熱い（設定）。外でくらすのは、とてもむずかしい。", "日の出から日の入りまで、今の2倍くらいの時間がかかります。", "1日は約51.8時間。でも、50億年も先の話です。"],
}

ARTICLE = f"""
    <h2>10億年後の地球はどうなる？（結論）</h2>
    <p>10億年後の地球は、<b>太陽が約10%明るくなり、今よりずっと暑い星</b>になると計算されています。空気の中の酸素は、約10億年後を境に急に少なくなるという研究があります。海がいつまで残るかは、計算によって<b>「約10億年でなくなる」から「15億年以上残る」まで幅</b>があります。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>いつ</th><th>太陽の明るさ</th><th>1日の長さ</th><th>月までの距離</th><th>おもなできごと（計算・予想）</th></tr></thead><tbody id="juTb"></tbody></table></div>
    <p class="note">太陽の明るさは恒星の進化の計算（{a(U['sun'],'Schröder &amp; Smith 2008')}）、1日の長さと月の距離は、国立天文台がしめす今のペース（100年で約2ミリ秒、1年で約3.8cm）がずっと同じだったら、としてのばした値です。実際のペースは海や大陸の形で変わります。</p>

    <h2>太陽はなぜ、だんだん明るくなるの？</h2>
    <p>太陽の中心では、4つの水素が合体して1つのヘリウムになっています。このとき光と熱が生まれます。</p>
    <p id="juA1">4つが1つになるので、中心の粒の数はへっていきます。すると外側の重さを支える力が少し足りなくなり、中心がちぢんで、温度が上がります。熱くなると合体がさかんになるので、太陽は明るくなるのです。</p>
    <p>太陽の明るさは、約1億1000万年で1%、10億年で約10%増えます。生まれたころの太陽は、今の約70%の明るさでした（{a(U['sun'],'Schröder &amp; Smith 2008')}、{a(U['nw'],'ノースウェスタン大学の解説')}）。毎年少しずつの変化なので、人の一生では気づけません。</p>

    <h2>海はいつなくなる？　2つの計算</h2>
    <p>暑くなると海の水が蒸発して、空気の中の水蒸気がふえます。水蒸気は熱をとじこめる気体なので、もっと暑くなり、もっと蒸発します。</p>
    <p id="juA2">この「暑くなる→水蒸気がふえる→もっと暑くなる」が止まらなくなった状態を<b>暴走温室効果</b>といいます。</p>
    <p>いつ、そうなるのか。雲や風まで入れた計算でも、答えは分かれています。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>研究</th><th>計算の答え</th></tr></thead><tbody>
      <tr><td>{a(U['lec'],'Leconte ほか 2013')}（{a(U['leck'],'解説')}）</td><td>地球が受ける光（全体でならした値）が1平方メートルあたり約375ワットに増えると暴走する。今より約10%多い光で、早くても約10億年後。暴走すると、地表の水はなくなる</td></tr>
      <tr><td>{a(U['wolf'],'Wolf &amp; Toon 2015')}（{a(U['nasaw'],'NASAの紹介')}）</td><td>太陽が10%明るいときの平均気温は37℃より下。12.5%で57℃より上に急に上がる。水が宇宙へたくさん逃げはじめるのは19%から。同じ研究者の2014年の計算では、15億年後も地表に水が残りうる</td></tr>
    </tbody></table></div>
    <p>ちがいが出るのは、雲のでき方や、空気のかわき具合の計算がむずかしいからです。上の3Dでは「計算のちがいをくらべる」で、2つを切りかえて見られます。</p>

    <h2>息はできる？　酸素と植物の未来</h2>
    <p>東邦大学などの研究では、酸素が今の10%以上ある期間は<b>残り10.5±1.6億年</b>と見積もられました（{a(U['toho'],'東邦大学 2021')}）。太陽が明るくなると、岩が雨にとける変化が進んで空気の二酸化炭素がへり、植物が光合成しにくくなる。植物がへると、酸素を作る働きも弱まる、というしくみです。</p>
    <p>陸の植物がいつまで生きられるかも、説が分かれます。「約10億年まで」という考えに対して、2024年の研究は「条件によっては<b>16億〜18.6億年</b>」と計算しました（{a(U['plant'],'Graham ほか 2024')}）。</p>

    <h2>大陸は動いて、また1つに集まる</h2>
    <p>大陸は、少なくとも過去に3回、5〜8億年ごとに集まって「超大陸」になりました（海洋研究開発機構）。次の超大陸には、いくつかの予想があります。</p>
    <ul>
      <li><b>アメイジア</b>：約2億5000万年後までに、北半球を中心にユーラシア・アフリカ・オーストラリア・北アメリカが集まる。日本列島もその一部に（{a(U['jam'],'海洋研究開発機構 2016')}）。</li>
      <li><b>パンゲア・ウルティマ</b>：大西洋が閉じて集まる。この形では陸の広い範囲が40〜50℃になり、ほ乳類がくらせる陸地は8〜16%だけ、という計算がある（{a(U['bri'],'ブリストル大学 2023')}）。</li>
    </ul>
    <p>3Dの5億年後からあとの大陸の場所は、資料がないので、このページの想像です。</p>

    <h2>1日が長くなり、月が小さく見える</h2>
    <p>月の引力は、海の水を引っぱってふくらませます。地球は月より速く回っているので、そのふくらみは月の少し先へ進みます。</p>
    <p id="juA3">ふくらみは月を前へ引っぱり、月は少しずつ外側へ。反対に地球の回転にはブレーキがかかり、1日が長くなります。</p>
    <p>今は、月が1年に約3.8cmずつ遠ざかり、1日が100年で約2ミリ秒ずつ長くなっています（{a(U['nao'],'国立天文台')}）。計算してみましょう。</p>
    <p class="ju-eq">0.002秒 × 1000万（10億年は100年の1000万倍）＝ 2万秒 ＝ 約5.6時間<br>24時間 ＋ 5.6時間 ＝ <b>約29.6時間</b></p>
    <p>月がはなれると見かけの大きさも小さくなり、太陽をすっぽりかくす皆既日食は、約6億5000万年後が最後になるという見積もりもあります（{a(U['ecl'],'NASA')}）。</p>

    <h2>10億年は、どれくらい長い？</h2>
    <p>10億年を<b>カレンダー1年分</b>に縮めてみると、こうなります。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>できごと</th><th>本当の長さ</th><th>1年に縮めると</th></tr></thead><tbody>
      <tr><td>100年の人生</td><td>100年</td><td>約3.2秒</td></tr>
      <tr><td>ヒト（ホモ・サピエンス）が生まれてから今まで</td><td>約30万年</td><td>約2時間38分</td></tr>
      <tr><td>恐竜が絶滅してから今まで</td><td>約6600万年</td><td>約24日</td></tr>
      <tr><td>10億年後まで</td><td>10億年</td><td>まる1年</td></tr>
    </tbody></table></div>
    <p>この1年のうち、わたしたちの一生は、たった3秒ほど。地球が住みにくくなるのは、人の時間で考えると、ずっと先のことです（ヒトの出現：{a(U['homo'],'スミソニアン国立自然史博物館')}、恐竜の絶滅：{a(U['dino'],'Nature ハイライト')}）。</p>

    <h2>いまの地球温暖化とは、別の話</h2>
    <p>「太陽が明るくなるなら、今の温暖化も太陽のせい？」と思うかもしれませんが、ちがいます。太陽が1%明るくなるには約1億1000万年かかります。今の温暖化について、世界の科学者がまとめた報告書は、人間の影響であることに「疑う余地がない」としています（{a(U['ipcc'],'IPCC第6次評価報告書・気象庁の訳')}）。10億年後は変えられなくても、これからの100年は、わたしたちの行動で変えられます。</p>

    <h2>このページで決めたこと（設定）</h2>
    <ul>
      <li>平均気温は、今を約14℃（{a(U['jma'],'気象庁の資料')}）とし、Wolf &amp; Toon 2015 の温度のはんいに合わせてなめらかにつないだめやすです。二酸化炭素の増えへりは入れていません。100℃より上は、くわしい値を出していません。</li>
      <li>地上の昼と夜の気温、海べの地形、植物の形、空・海・雲の色、湯気、大陸がうつる途中の場所は、想像で決めた設定です。</li>
      <li>宇宙の画面では、太陽の位置と大きさ、月までの距離を、見やすいように変えています。太陽がふくらむ割合と、地上の空の太陽・月の大きさの比は、計算どおりです（空の太陽と月は、どちらも約4.5倍に拡大）。</li>
      <li>50億年より先、太陽は約76億年後に今の約256倍の大きさまでふくらむと計算されています（Schröder &amp; Smith 2008）。その先は<a href="../hoshi-isshou/">星の一生</a>で見られます。</li>
    </ul>
"""

REFS = [
    f"Schröder &amp; Smith (2008) Distant future of the Sun and Earth revisited（太陽の明るさ・半径・巨星になる時期）{a(U['sun'])}",
    f"Leconte ほか (2013) Increased insolation threshold for runaway greenhouse processes（Nature・暴走温室効果）{a(U['lec'])}",
    f"Wolf &amp; Toon (2015) The evolution of habitable climates under the brightening Sun（平均気温と水の逃げ方）{a(U['wolf'])}",
    f"NASA Astrobiology：Under the Bright Lights of an Aging Sun（15億年後・15.5%の明るさ）{a(U['nasaw'])}",
    f"東邦大学 プレスリリース（2021）酸素に富む地球環境の持続期間は約10億年 {a(U['toho'])}",
    f"Graham, Halevy &amp; Abbot (2024) Substantial extension of the lifetime of the terrestrial biosphere {a(U['plant'])}",
    f"海洋研究開発機構 プレスリリース（2016）超大陸アメイジア {a(U['jam'])}",
    f"University of Bristol（2023）Extreme heat likely to wipe out humans and mammals in the distant future {a(U['bri'])}",
    f"国立天文台 暦Wiki：潮汐摩擦（1日の長さ・月の遠ざかり）{a(U['nao'])}",
    f"NASA：What's the very last solar eclipse?（最後の皆既日食）{a(U['ecl'])}",
    f"NASA Venus Fact Sheet（金星が受ける光 2601.3 W/m²・平均気温464℃、地球 1361.0 W/m²）{a(U['ven'])}",
    f"気象庁の温室効果ガスの資料（地球の平均気温 14℃）{a(U['jma'])}",
]

STYLE = r"""
<style>
.ju-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef3fb;border:1.5px solid #a9bfe0;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.ju-req b{color:#1b3f78;font-size:12.5px;white-space:nowrap}.ju-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.ju-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.ju{padding-top:14px}
#view3d.ju-st{aspect-ratio:16/9.4;border:0;border-radius:18px;background:radial-gradient(circle at 50% 54%,#0d2a4f 0,#0a1b36 22%,#04060d 48%);box-shadow:0 14px 34px rgba(8,16,40,.32)}
#view3d.ju-st .load{color:#cfe0f5;font-weight:700;flex-direction:column;gap:14px;z-index:2}#view3d.ju-st .load::before{content:"";width:34%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 30% 34%,#e9f6ff 0,#7ec0f2 12%,#2d79bf 38%,#0b2f63 66%,#03101f 88%);box-shadow:0 0 34px rgba(100,176,255,.45)}
#view3d .lbl{z-index:2;background:rgba(9,16,32,.72);color:#fff;border-color:rgba(255,255,255,.22);border-radius:8px}#view3d .lbl.acc{background:#e2512f;border-color:#ff9a7c}
#juFlash{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:#dcebf5}
#juFlash::after{content:"";position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,rgba(255,255,255,.9),rgba(255,255,255,0) 70%)}
#juHud{position:absolute;left:12px;top:10px;z-index:4;color:#fff;pointer-events:none;text-shadow:0 1px 8px rgba(0,0,0,.65)}
#juEra{font-size:34px;font-weight:900;line-height:1.1;letter-spacing:.01em;font-variant-numeric:tabular-nums}#juEra small{font-size:17px;margin-left:3px}
#juSub{font-size:13px;font-weight:700;margin-top:2px;opacity:.95}
#juClk{position:absolute;right:10px;top:10px;z-index:4;background:rgba(9,16,32,.72);color:#fff;border-radius:12px;padding:6px 11px 7px;font-size:12px;font-weight:700;line-height:1.35;text-align:right;pointer-events:none}#juClk b{display:block;font-size:19px;font-variant-numeric:tabular-nums}
.ju-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#ff7a4d,#d8421f);color:#fff;font:inherit;font-weight:900;font-size:16.5px;padding:12px 24px;min-height:50px;box-shadow:0 5px 0 #8f2509,0 12px 22px rgba(0,0,0,.35);cursor:pointer;white-space:nowrap}.ju-go:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #8f2509}
.ju-go.up{background:linear-gradient(#4f8fe0,#255fae);box-shadow:0 5px 0 #143d78,0 12px 22px rgba(0,0,0,.3)}#view3d button{-webkit-tap-highlight-color:transparent}.ju-go.up{left:12px;transform:none;font-size:14px;padding:8px 16px;min-height:44px}.ju-go.up:active{transform:translateY(4px)}.ju-go.hey{animation:juP 1.1s infinite alternate ease-in-out}@keyframes juP{to{transform:translateX(-50%) scale(1.07)}}.ju-go[disabled]{opacity:.55;animation:none}
.ju-time{margin-top:12px}.ju-time .h{display:flex;align-items:center;justify-content:space-between;gap:10px;font-weight:800;font-size:14px}
.ju-time input,.ju-day input,.ju-age input{width:100%;height:38px;margin:0;accent-color:#d8421f;touch-action:pan-y}
.ju-stops{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}.ju-stops button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13.5px;min-height:44px;padding:2px 0;cursor:pointer;color:var(--ink);white-space:nowrap}.ju-stops button.on{background:#16315c;border-color:#16315c;color:#fff}
.ju-b{border:1.5px solid #16315c;background:#fff;color:#16315c;border-radius:999px;font:inherit;font-weight:800;font-size:13.5px;min-height:42px;padding:6px 15px;cursor:pointer;white-space:nowrap}
.ju-msg{margin:10px 0 0;background:#f1f5fb;border-left:5px solid #4f8fe0;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;min-height:70px;font-weight:600}.ju-msg.g{background:#fff5ec;border-color:#e2512f}.ju-msg b{color:#a13614;margin-right:6px}
.ju-day{margin-top:10px;background:#fffaf3;border:1.5px solid #f1d5b6;border-radius:14px;padding:10px 13px 6px}.ju-day .h{display:flex;align-items:center;justify-content:space-between;gap:8px;font-weight:800;font-size:14px}.ju-day .t{display:flex;justify-content:space-between;font-size:12px;font-weight:700;color:var(--ink-2);margin-top:-4px}
.ju-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}.ju-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 10px 10px;min-width:0}.ju-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.ju-cards b{display:block;font-size:20px;line-height:1.3;font-variant-numeric:tabular-nums;color:#16315c;white-space:nowrap}.ju-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.45}.ju-cards i{display:block;height:6px;border-radius:9px;background:#e9e6de;margin-top:6px;overflow:hidden}.ju-cards i::after{content:"";display:block;height:100%;width:var(--w,0%);background:linear-gradient(90deg,#f5c24b,#e2512f);transition:width .25s}
.ju-st3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px}.ju-st3 div{border-radius:12px;padding:9px 6px;text-align:center;background:#e8f5ee;color:#0e5a37}.ju-st3 .mid{background:#fff3d6;color:#7a4b00}.ju-st3 .bad{background:#fbe5df;color:#9a2a10}.ju-st3 span{display:block;font-size:11.5px;font-weight:700;opacity:.85}.ju-st3 b{font-size:14.5px;line-height:1.4;display:block}
.panel h2.ju-h{margin:28px 0 6px;padding:0;border:0;font-size:18px;color:var(--ink);display:block}
.ju-hint{font-size:13px;color:var(--ink-2);line-height:1.75;margin:4px 0 10px}
.ju-cmp{display:grid;grid-template-columns:1fr 1fr;gap:12px}.ju-cmp fieldset{border:1.5px solid var(--line);border-radius:14px;padding:6px 12px 12px;margin:0;min-width:0}.ju-cmp legend{font-size:13.5px;font-weight:800;padding:0 6px}.ju-cmp .r{display:grid;grid-template-columns:1fr 1fr;gap:6px}.ju-cmp button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-size:13px;font-weight:800;line-height:1.4;min-height:52px;padding:5px 4px;cursor:pointer;color:var(--ink)}.ju-cmp button.on{background:#16315c;border-color:#16315c;color:#fff}.ju-cmp small{display:block;font-size:11px;font-weight:700;opacity:.8}
.ju-age{background:#0c1a33;color:#fff;border-radius:16px;padding:14px 16px 16px}.ju-age .h{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:14.5px}.ju-age .h b{font-size:22px;color:#ffd27a}.ju-age input{accent-color:#ffb13d}.ju-year{position:relative;display:grid;grid-template-columns:repeat(12,1fr);gap:2px;margin:10px 0 4px}.ju-year i{height:26px;border-radius:4px;background:#26406e;font-style:normal;font-size:10.5px;display:flex;align-items:center;justify-content:center;color:#b9cbe8}.ju-year u{position:absolute;left:0;top:-5px;bottom:-5px;width:3px;background:#ffcf5a;border-radius:3px;box-shadow:0 0 10px #ffcf5a}.ju-age p{margin:10px 0 0;font-size:14.5px;line-height:1.7}.ju-age p b{color:#ffd27a;font-size:19px}
.ju-eq{background:#eef3fb;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.ju-st{aspect-ratio:1/1.1}#juEra{font-size:29px}#juSub{font-size:12px}.ju-cards{grid-template-columns:1fr 1fr;gap:6px}.ju-cards b{font-size:18px}.ju-st3{gap:5px}.ju-st3 b{font-size:12.5px}.ju-cmp{grid-template-columns:1fr}.ju-go:not(.up){font-size:15.5px;padding:11px 20px}}
@media (prefers-reduced-motion:reduce){.ju-go.hey{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel ju">
    <div id="view3d" class="view3d dark ju-st" role="img" aria-label="宇宙から見た地球と太陽の3D。時間を進めると、海・雲・大陸と太陽の明るさが変わる。地面におりると、その時代の海べの1日を見られる">
      <div class="load">地球を準備しています…</div>
      <div id="juFlash"></div>
      <div id="juHud"><div id="juEra">今</div><div id="juSub">宇宙から見た地球</div></div>
      <div id="juClk" hidden><b id="juClkT">朝</b><span id="juClkD"></span></div>
      <button type="button" class="ju-go" id="juGo" disabled>🪂 地面におりる</button>
    </div>

    <div class="ju-time">
      <div class="h"><label for="juP">⏳ 時間を進める</label><button type="button" class="ju-b" id="juRun">▶ 自動で進める</button></div>
      <input type="range" id="juP" min="0" max="6" step="0.01" value="0" aria-label="何年後の地球を見るか">
      <div class="ju-stops" id="juStops">__STOPS__</div>
    </div>

    <div class="ju-day" id="juDay" hidden>
      <div class="h"><label for="juU">☀️ この日の時刻</label><button type="button" class="ju-b" id="juPlay">❚❚ とめる</button></div>
      <input type="range" id="juU" min="0" max="1" step="0.002" value="0.24" aria-label="1日のうちの時刻">
      <div class="t"><span>夜中</span><span>朝</span><span>昼</span><span>夕方</span><span>夜中</span></div>
    </div>

    <p class="ju-msg" id="juMsg" aria-live="polite"></p>

    <div class="ju-cards" aria-live="off">
      <div><span>太陽の明るさ</span><b id="cL"></b><small id="cLs"></small><i id="cLi"></i></div>
      <div><span>地球の平均気温（めやす）</span><b id="cT"></b><small id="cTs"></small><i id="cTi"></i></div>
      <div><span>1日の長さ</span><b id="cD"></b><small id="cDs"></small><i id="cDi"></i></div>
      <div><span>月までの距離</span><b id="cM"></b><small id="cMs"></small><i id="cMi"></i></div>
    </div>
    <div class="ju-st3"><div id="sSea"><span>海</span><b></b></div><div id="sO2"><span>空気の酸素</span><b></b></div><div id="sOut"><span>人が外に立てる？</span><b></b></div></div>

    <h2 class="ju-h">🔍 計算のちがいをくらべる</h2>
    <p class="ju-hint">未来の計算は1つではありません。切りかえると、上の地球が変わります。</p>
    <div class="ju-cmp">
      <fieldset><legend>海がなくなる時期（10億年後〜で差が出ます）</legend><div class="r" id="juSea"><button type="button" data-e="0">15億年以上<br>残る<small>Wolf &amp; Toon</small></button><button type="button" data-e="1">約10億年で<br>消えはじめる<small>Leconte ほか</small></button></div></fieldset>
      <fieldset><legend>2.5億年後の超大陸</legend><div class="r" id="juCon"><button type="button" data-u="0">アメイジア<small>北に集まる</small></button><button type="button" data-u="1">パンゲア・ウルティマ<small>大西洋が閉じる</small></button></div></fieldset>
    </div>

    <h2 class="ju-h">🗓️ 10億年を「1年」に縮めたら？</h2>
    <div class="ju-age">
      <div class="h"><label for="juA">あなたの年れい</label><b><span id="juAv">10</span>才</b></div>
      <input type="range" id="juA" min="1" max="100" step="1" value="10">
      <div class="ju-year" aria-hidden="true">__MON__<u></u></div>
      <p>10億年を1年のカレンダーに縮めると、あなたが生きてきた時間は<br><b id="juAs"></b>。1月1日の、黄色い線よりもずっと細い幅です。</p>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
const $ = id => document.getElementById(id), STOPS = __ST__, SEE = __SEE__, DAY = __DAY__;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const tab = (R, x) => { let i = 0; while (i < R.length - 2 && x > R[i + 1][0]) i++; const [x0, y0] = R[i], [x1, y1] = R[i + 1]; return lerp(y0, y1, clamp((x - x0) / (x1 - x0))); };
// ---- 計算（T の単位は億年） ----
const JU = window.JU = { p: 0, u: .24, early: false, ult: false, mode: 'space', busy: false, play: true, auto: false, ready: false, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches };
const subs = []; JU.on = f => subs.push(f); JU.emit = e => subs.forEach(f => f(e));
JU.T = p => { const i = Math.min(5, Math.floor(p)); return lerp(STOPS[i], STOPS[i + 1], p - i); };
JU.P = T => { let i = 0; while (i < 5 && T > STOPS[i + 1]) i++; return i + (T - STOPS[i]) / (STOPS[i + 1] - STOPS[i]); };
// 太陽の明るさ：Schröder & Smith 2008（10億年で10%、25.5億年後 1.26倍、54.2億年後 1.84倍）。あいだは、なめらかにつなぐ
JU.lum = T => T <= 10 ? 1 + .01 * T : T <= 25.5 ? 1.10 + .16 * (T - 10) / 15.5 : 1.26 * Math.pow(1.84 / 1.26, (T - 25.5) / 28.7);
JU.rad = T => T <= 25.5 ? 1 + .11 * T / 25.5 : 1.11 + .26 * (T - 25.5) / 28.7;
JU.day = T => 24 + T * 1e6 * .002 / 3600;             // 100年で2ミリ秒（1億年＝100年×100万）
JU.moon = T => 384400 + T * 1e8 * 3.8e-5;              // 1年で3.8cm（km）
const TL = [[0, 14], [1, 16.2], [2.5, 19.5], [5, 25], [10, 36], [12.3, 57], [15, 67], [20.5, 88], [25, 112], [50, 160]], TE = [[0, 14], [5, 25], [9, 34], [10, 58], [12, 120], [50, 160]];
const HI = [[24, 27, 48, 38, 46, 80, 130], [24, 27, 48, 38, 74, 150, 160]], LO = [[14, 17, 28, 25, 33, 64, 106], [14, 17, 28, 25, 56, 104, 110]];
// 2.5億年後だけは、大陸の形でも変える：北に集まる形＝昼38℃・夜18℃／大西洋が閉じる形＝昼48℃・夜28℃（どちらも設定）
const con = (r, v) => JU.ult ? r : r.map((x, i) => i === 2 ? v : x), hiAt = (e, p) => at(con(HI[e], 38), p), loAt = (e, p) => at(con(LO[e], 18), p);
const at = (r, p) => { const i = Math.min(5, Math.floor(p)); return lerp(r[i], r[i + 1], p - i); };
JU.calc = p => { const T = JU.T(p), e = JU.early ? 1 : 0, moon = JU.moon(T); return { T, lum: JU.lum(T), rad: JU.rad(T), day: JU.day(T), moon, sunApp: JU.rad(T), moonApp: 384400 / moon, temp: tab(e ? TE : TL, T), hi: hiAt(e, p), lo: loAt(e, p), safe: hiAt(e, p) < 40 && T < 8.5 }; };
JU.tempAt = (p, u) => { const c = JU.calc(p), k = .5 + .5 * Math.cos((u - .58) * Math.PI * 2), v = lerp(c.lo, c.hi, k); return { v, txt: v >= 99.5 ? '気温 100℃より上' : '気温 ' + Math.round(v) + '℃' }; };
JU.contName = p => p > 1.72 && p < 2.35 ? (JU.ult ? '超大陸 パンゲア・ウルティマ（予想）' : '超大陸 アメイジア（予想）') : '';
JU.name = T => T < .005 ? '今' : T < .995 ? Math.max(1, Math.round(T * 10)) * 1000 + '万年後' : (T < 9.95 ? String(+T.toFixed(1)) : Math.round(T)) + '億年後';
// ---- 時間を進める ----
let target = 0, hold = 0;
JU.tick = dt => {
  if (JU.auto) { if (hold > 0) hold -= dt; else { const sp = JU.p < 1 ? .5 : JU.p < 4 ? .46 : .42; JU.p = Math.min(target, JU.p + dt * sp); if (JU.p >= target) { JU.auto = false; $('juGo').classList.toggle('hey', JU.mode === 'space'); } JU.emit('p'); } }
  if (JU.mode === 'ground' && JU.play && !JU.busy) { JU.u += dt / (17 * JU.day(JU.T(JU.p)) / 24); if (JU.u >= 1) JU.u -= 1; JU.emit('u'); }
};
const key = p => { const i = Math.round(p); return i === 2 ? (JU.ult ? '2u' : '2a') : i === 4 ? (JU.early ? '4e' : '4l') : i === 5 ? (JU.early ? '5e' : '5l') : String(i); };
const PT = ['夜', '朝', '昼', '夕方'], part = u => u < .2 || u >= .82 ? 0 : u < .4 ? 1 : u < .64 ? 2 : 3;
let last = {}; const put = (id, t) => { if (last[id] !== t) { last[id] = t; const e = $(id); if (id === 'juEra') e.innerHTML = t.replace(/(億年後|万年後)$/, '<small>$1</small>'); else e.textContent = t; } };
const st = (id, t, c) => { const e = $(id); if (last[id] === t) return; last[id] = t; e.lastElementChild.textContent = t; e.className = c; };
function draw() {
  const p = JU.p, c = JU.calc(p), T = c.T, g = JU.mode === 'ground';
  put('juEra', JU.name(T)); put('juSub', g ? '日本のあたり（模式図）' : JU.contName(p) || '宇宙から見た地球（模式図）');
  if (document.activeElement !== $('juP') || !dragP) $('juP').value = p;
  document.querySelectorAll('#juStops button').forEach((b, i) => b.classList.toggle('on', Math.abs(p - i) < .06));
  put('cL', '今の' + (c.lum * 100).toFixed(c.lum < 1.3 ? 1 : 0).replace(/\.0$/, '') + '%'); put('cLs', '見かけのはば ×' + c.rad.toFixed(2)); $('cLi').style.setProperty('--w', clamp((c.lum - .9) / .95 * 100, 4, 100) + '%');
  put('cT', c.temp >= 99.5 ? '100℃より上' : '約' + Math.round(c.temp) + '℃'); put('cTs', T < .005 ? '今の世界の平均' : c.temp >= 99.5 ? 'くわしい値は出せません' : '今より約' + Math.round(c.temp - 14) + '℃高い'); $('cTi').style.setProperty('--w', clamp(c.temp, 4, 100) + '%');
  const ex = c.day - 24; put('cD', c.day.toFixed(1).replace(/\.0$/, '') + '時間'); put('cDs', T < .005 ? '自転1回ぶん' : '今より' + (ex < 1 ? Math.max(1, Math.round(ex * 60)) + '分' : ex.toFixed(1) + '時間') + '長い'); $('cDi').style.setProperty('--w', c.day / 52 * 100 + '%');
  put('cM', (c.moon / 1e4).toFixed(1) + '万km'); put('cMs', '見かけの大きさ ' + Math.round(c.moonApp * 100) + '%'); $('cMi').style.setProperty('--w', c.moon / 58e4 * 100 + '%');
  const e = JU.early; T < 9.2 ? st('sSea', 'ある', '') : e ? (T < 12 ? st('sSea', 'へっていく', 'mid') : st('sSea', 'ない', 'bad')) : T < 11.5 ? st('sSea', 'まだある', 'mid') : T < 20 ? st('sSea', '熱いけれどある', 'mid') : T < 30 ? st('sSea', 'へっていく', 'mid') : st('sSea', 'ない', 'bad');
  T < 8.5 ? st('sO2', '今と近い', '') : T < 11.5 ? st('sO2', 'へりはじめるころ', 'mid') : st('sO2', 'ほとんどない', 'bad');
  T < .005 ? st('sOut', '立てる', '') : c.hi >= 40 && T < 8.5 ? st('sOut', '暑すぎる', 'bad') : T < 4 ? st('sOut', '立てそう', '') : T < 8.5 ? st('sOut', '暑いが立てそう', 'mid') : T < 11.5 && !e ? st('sOut', 'むずかしい', 'bad') : st('sOut', '立てない', 'bad');
  msg(); day();
}
function msg() { const g = JU.mode === 'ground', k = key(JU.p), m = $('juMsg'); let h; if (g) { const q = part(JU.u); h = '<b>' + PT[q] + '</b>' + DAY[k][q === 0 ? 3 : q - 1]; } else h = SEE[k]; if (last.msg !== h) { last.msg = h; m.innerHTML = h; m.classList.toggle('g', g); } }
let dragU = false, dragP = false;
function day() { const g = JU.mode === 'ground'; $('juClk').hidden = !g; $('juDay').hidden = !g; if (!g) return; const D = JU.day(JU.T(JU.p)), m = Math.floor(JU.u * D * 60 / 5) * 5; put('juClkT', PT[part(JU.u)] + ' ' + Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0')); put('juClkD', '1日は ' + D.toFixed(1).replace(/\.0$/, '') + '時間'); if (!dragU) $('juU').value = JU.u; }
function goBtn() { const b = $('juGo'), g = JU.mode === 'ground'; b.disabled = !JU.ready || JU.busy; b.classList.toggle('up', g); b.textContent = g ? '🚀 宇宙へもどる' : '🪂 地面におりる'; if (g) b.classList.remove('hey'); $('juRun').textContent = JU.auto ? '❚❚ とめる' : '▶ 自動で進める'; $('juPlay').textContent = JU.play ? '❚❚ とめる' : '▶ 1日すごす'; }
JU.on(e => { if (e === 'u') { day(); msg(); return; } draw(); goBtn(); if (e === 'ready' && !JU.reduce) { target = 4; hold = 3; JU.auto = true; goBtn(); } });
const setP = p => { JU.auto = false; JU.p = clamp(p, 0, 6); JU.emit('p'); };
$('juP').addEventListener('input', e => { dragP = true; setP(+e.target.value); }); $('juP').addEventListener('change', e => { dragP = false; const n = Math.round(JU.p); if (Math.abs(JU.p - n) < .07) setP(n); });
$('juStops').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { JU.auto = false; glide(+b.dataset.i); } });
let gl = 0; function glide(to) { const a = JU.p, t0 = performance.now(), d = JU.reduce ? 1 : 500 + Math.abs(to - a) * 260, id = ++gl; (function s(n) { if (id !== gl) return; const k = clamp((n - t0) / d), q = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; JU.p = lerp(a, to, q); JU.emit('p'); if (k < 1) requestAnimationFrame(s); })(t0); }
$('juRun').addEventListener('click', () => { gl++; if (JU.auto) JU.auto = false; else { if (JU.p > 5.95) JU.p = 0; target = 6; hold = 0; JU.auto = true; } JU.emit('p'); });
$('juP').addEventListener('pointerdown', () => { gl++; JU.auto = false; goBtn(); });
$('juGo').addEventListener('click', () => { if (!JU.ready || JU.busy) return; JU.auto = false; gl++; if (JU.mode === 'space') JU.land(); else JU.lift(); });
$('juU').addEventListener('input', e => { dragU = true; JU.play = false; JU.u = Math.min(.999, +e.target.value); day(); msg(); goBtn(); }); $('juU').addEventListener('change', () => { dragU = false; });
$('juPlay').addEventListener('click', () => { JU.play = !JU.play; goBtn(); });
const seg = (id, at, f) => { const r = $(id), b = [...r.children], u = () => b.forEach(x => { const on = !!+x.dataset[at] === f(); x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); r.addEventListener('click', e => { const x = e.target.closest('button'); if (!x) return; f(!!+x.dataset[at]); u(); if (at === 'e' && JU.p < 3.6) { JU.auto = false; glide(4); } if (at === 'u' && Math.abs(JU.p - 2) > .3) { JU.auto = false; glide(2); } JU.emit('p'); }); u(); };
seg('juSea', 'e', x => x === undefined ? JU.early : JU.early = x); seg('juCon', 'u', x => x === undefined ? JU.ult : JU.ult = x);
// ---- 10億年を1年に ----
const age = () => { const y = +$('juA').value, s = y / 1e9 * 365 * 86400; $('juAv').textContent = y; $('juAs').textContent = '約' + (s < 1 ? s.toFixed(2) : s.toFixed(1)) + '秒'; }; $('juA').addEventListener('input', age); age();
// ---- 表 ----
const EV = ['いまの地球', '大陸が動く。空気は今とほとんど同じ', '超大陸ができる予想。陸は暑くなる', '太陽をぜんぶかくす日食が、もうすぐ終わる（約6.5億年後）', '酸素がへりはじめる。海は「消えていく」「まだある」の2説', '海が残るという計算でも、とても熱い', '太陽は今の約1.7倍の明るさ。海はない'];
$('juTb').innerHTML = STOPS.map((T, i) => `<tr><td>${JU.name(T)}</td><td>${Math.round(JU.lum(T) * 1000) / 10}%</td><td>${JU.day(T).toFixed(1).replace(/\.0$/, '')}時間</td><td>${(JU.moon(T) / 1e4).toFixed(1)}万km</td><td>${EV[i]}</td></tr>`).join('');
const shareText = () => { const c = JU.calc(JU.p); return `【${NAME_}】${JU.name(c.T)}の地球は、太陽の明るさが今の${Math.round(c.lum * 100)}%、1日は${c.day.toFixed(1)}時間。地面におりて1日すごしてみた。`; };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/juuoku-nengo/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/juuoku-nengo/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { JU, calc: JU.calc });
draw(); goBtn();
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
    stops = "".join(f'<button type="button" data-i="{i}">{t}</button>' for i, t in enumerate(STOP_L))
    body = BODY.replace("__STOPS__", stops).replace("__MON__", "".join(f"<i>{m}月</i>" for m in range(1, 13)))
    js = (JS.replace("__ST__", json.dumps(STOPS)).replace("__SEE__", json.dumps(SEE, ensure_ascii=False))
          .replace("__DAY__", json.dumps(DAY, ensure_ascii=False)).replace("NAME_", json.dumps(NAME, ensure_ascii=False)))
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
    <h1>10億年後の地球ですごす</h1>
    <p class="ju-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="ju-note">{NOTE}</p>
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
