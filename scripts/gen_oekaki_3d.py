# -*- coding: utf-8 -*-
"""お絵かき 3D（リクエスト「お絵かき」）。 python3 scripts/gen_oekaki_3d.py → python3 scripts/_patch_fig3d.py oekaki-3d"""
from _kit_page import a, group, tg, btn, slider, chart, save
W = "https://en.wikipedia.org/wiki/"
U = dict(i=W + "Impasto", r=W + "Raking_light", o=W + "Oil_paint", c=W + "Color_mixing")
CO = ["white", "yellow", "ochre", "orange", "red", "pink", "purple", "blue", "sky", "green", "brown", "black"]
pal = '<div class="ok-pal" data-g="col" role="group" aria-label="絵の具の色">' + "".join(f'<button type="button" data-v="{k}"></button>' for k in CO) + "</div>"
P = dict(slug="oekaki-3d", name="お絵かき 3D", cat="ふしぎ・現象", req="お絵かき", wait="絵の具のじゅんび中",
  title="お絵かき 3D｜絵の具がもりあがる油絵シミュレーター｜シミュラボ",
  desc="絵の具が本当にもりあがる3Dのお絵かき。筆のすじ、ナイフのふち、チューブの山がそのまま残り、ななめから光をあてると影が出ます。夕やけの海・ひまわり・花火を1筆ずつかくお手本つき。登録なし・無料。",
  og_t="お絵かき 3D｜絵の具が、もりあがる", og_d="筆のすじも、ナイフのふちも、そのまま残る。ななめから光をあててみよう。",
  lead="指でなぞると、絵の具がもりあがります。筆の毛のすじ、ナイフのふち、色のまざり方まで、本物の油絵のように残るお絵かきです。かいたあとは、光の向きを変えて、でこぼこを見てみましょう。",
  note="かいた絵は、この画面の中だけで動いています。どこにも送られません。📷 のボタンで、写真として保存できます。",
  theme=dict(ac="#8a3d16", a1="#e2803a", a2="#b8501c", bg="linear-gradient(180deg,#cfc8b8,#b9ad97 60%,#a98a63)", pn="rgba(44,30,22,.66)", tn="#fff3e6", sb="#ffdcb8"),
  aria="アトリエに置いたイーゼルの3D。キャンバスには夕やけの海の絵がかかれていて、筆のすじが山のようにもりあがり、横からの光で影が出ている。右にはパレットと筆立てがある",
  hud=[("いちばん厚い所", "—", "mm"), ("使った絵の具", "—", "mL"), ("筆の絵の具", "100", "%")],
  act=pal + tg("tool", "道具", [("brush", "🖌️ 筆"), ("knife", "🔪 ナイフ"), ("tube", "🧴 チューブ"), ("rag", "🧽 ぼかす"), ("erase", "🧹 けずる")]).replace("🔪 ", "").replace("🧴 ", "").replace("🖌️ ", "").replace("🧽 ", "").replace("🧹 ", "") + '<div class="ok-bt">' + btn("kUndo", "↩ もどす", "sub") + btn("kClr", "まっさら", "sub") + btn("kRake", "💡 ななめの光", "sub") + btn("kAuto", "▶ 通しで見る") + "</div>",
  rows='<div class="kx-row">' + group("pic", "お手本をかく", [("sea", "夕やけの海"), ("flower", "ひまわり"), ("fire", "花火の夜")]) + group("cam", "見る所", [("front", "正面"), ("side", "横から"), ("macro", "近くで"), ("room", "アトリエ")]) + '</div><div class="kx-row">' + group("skin", "見え方", [("color", "色"), ("clay", "形だけ"), ("heat", "厚さの色")]) + group("wash", "色を変える時", [("1", "筆を洗う"), ("0", "洗わない")]) + '</div><div class="kx-sls">' + slider("w", "太さ", 8, 120, 1, 40) + slider("am", "絵の具の量", 5, 100, 1, 60) + slider("az", "光の向き", 0, 359, 1, 125) + slider("el", "光の高さ", 5, 80, 1, 38) + slider("rel", "もりあがりの見え方", 1, 6, 1, 4) + slider("cut", "切る場所", 1, 99, 1, 52) + "</div>",
  after='<div class="kx-ch"><h3>絵を横に切ってみると</h3><p>「切る場所」の高さで切った、絵の具の山です。かくと、その場所にかわります。高さは大きくかいています。</p><canvas id="okCut" class="ok-cv" role="img" aria-label="キャンバスを横に切った、絵の具の厚さのグラフ"></canvas></div><div class="kx-ch"><h3>同じ2色でも、まぜ方で色がちがう</h3><p>最後にえらんだ2つの色を、9つの割合でまぜた色です。</p><canvas id="okMix" class="ok-cv ok-mx" role="img" aria-label="2つの色を、絵の具と光でまぜた色の見本"></canvas></div>',
  css=".ok-pal{display:flex;gap:5px;padding:6px 9px;border-radius:20px;background:var(--pn);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}.ok-pal button{width:36px;height:36px;border:0;border-radius:50%;cursor:pointer;background:radial-gradient(circle at 34% 28%,rgba(255,255,255,.75),rgba(255,255,255,0) 34%),radial-gradient(circle at 60% 70%,rgba(0,0,0,.22),rgba(0,0,0,0) 60%),var(--c);box-shadow:0 2px 5px rgba(0,0,0,.4);transition:transform .15s}.ok-pal button.on{transform:scale(1.14);box-shadow:0 0 0 3px #fff,0 3px 8px rgba(0,0,0,.5)}.ok-bt{display:flex;gap:8px;justify-content:center}.ok-bt .kx-bt{min-height:48px;font-size:14px;padding:5px 16px}.ok-cv{display:block;width:100%;height:220px}.ok-mx{height:150px}#view3d #kPop{bottom:140px}#view3d .kx-tg button{min-height:40px}@media (min-width:821px){#view3d #kHud{flex-direction:column;gap:7px;padding:10px 4px 11px}#view3d #kHud div{border-left:0;min-width:96px}}@media (max-width:640px){.ok-pal{display:grid;grid-template-columns:repeat(6,1fr);gap:4px 4px;width:100%;padding:5px 8px}.ok-pal button{width:34px;height:34px;justify-self:center}.ok-bt{width:100%;gap:5px}.ok-bt .kx-bt{padding:4px 4px;font-size:12.5px;min-height:44px}#view3d #kPop{bottom:206px}#view3d .kx-tg button{min-height:38px}.ok-cv{height:200px}.ok-mx{height:140px}}",
  faq=[
    ("絵の具をもりあげるかき方に、名前はありますか？", "「インパスト」と言います。日本語では「厚ぬり」です。筆やナイフのあとが見えるくらい、厚くぬるかき方です。"),
    ("なぜ油絵の具は、もりあがったまま固まるのですか？", "油絵の具はねばりが強く、ゆっくりかわくからです。水のように流れて平らにならないので、筆の形が残ります。"),
    ("青と黄色をまぜると緑になるのに、画面の光ではならないのはなぜ？", "絵の具は、まざるたびに光を吸う色がふえて暗くなります。光は、まざるほど明るくなります。下の「同じ2色でも、まぜ方で色がちがう」で見くらべられます。"),
    ("筆がだんだんかすれるのは、なぜですか？", "ぬった分だけ、筆の絵の具がへるからです。いったん指をはなすと、新しい絵の具がつきます。"),
    ("かいた絵は保存できますか？", "右上のカメラのボタンで、写真として保存できます。ページをとじると、かいた絵は消えます。"),
  ],
  rel=[("fourier-ekaki", "🌀", "回る円で絵をかく"), ("spirograph", "🌸", "スピログラフ"), ("nail-gradation", "💅", "ネイルのグラデーション"), ("dress-iro", "👗", "ドレスの色"), ("auction-3d", "🔨", "オークション 3D")],
  article=f"""
    <h2>絵の具をもりあげる「厚ぬり」</h2>
    <p>油絵を近くで見ると、絵の具が山のようにもりあがっていることがあります。これは、筆やナイフのあとが見えるくらい厚くぬる「<b>インパスト（厚ぬり）</b>」というかき方です（{a(U['i'], 'ウィキペディア：インパスト')}）。</p>
    <p>厚くぬると、2つのことが起きます。1つは、光のあたり方が場所ごとに変わること。もう1つは、筆の動きの速さや力が、形で残ることです。レンブラントやゴッホの絵が、このかき方で知られています。</p>
    <p>油絵の具が向いているのは、ねばりが強く、ゆっくりかわくからです。うすくぬった所は、わりと早くかわきます（{a(U['o'], 'ウィキペディア：油絵の具')}）。</p>

    <h2>道具がちがうと、残る形もちがう</h2>
    <div class="kx-tw"><table class="kx-tb"><tr><th>道具</th><th>残る形</th><th>向いている所</th></tr>
    <tr><td>筆</td><td>毛の細いすじ</td><td>空、花びら、水の流れ</td></tr>
    <tr><td>ナイフ</td><td>平らな面と、高いふち</td><td>光っている波、船の帆</td></tr>
    <tr><td>チューブ</td><td>まるい山</td><td>花のしん、遠くの明かり</td></tr></table></div>
    <p>同じ色でも、道具を変えるだけで、光り方が変わります。「形だけ」を押すと色が消えて、ちがいがよく分かります。</p>

    <h2>絵の具は、筆の上でもまざる</h2>
    <p>ぬれた色の上に別の色をぬると、筆の毛が下の色をひろって運びます。そのため、線の終わりのほうは、2つの色がまざります。</p>
    <p>このページでは、筆の毛が256本分の色をべつべつにおぼえています。「洗わない」にして色を変えると、前の色のすじが残るようすも見られます。</p>
    <p>絵の具は、まぜるほど暗くなります。色の粒が、それぞれちがう光を吸うからです。反対に、画面やライトの光は、重ねるほど明るくなります（{a(U['c'], 'ウィキペディア：色のまざり方')}）。</p>

    <h2>ななめの光で、かくれた形が見える</h2>
    <p>「ななめの光」を押すと、小さなでこぼこにも長い影が出ます。美術館や修理の仕事でも、絵のすぐ横から光をあてる調べ方が使われています（{a(U['r'], 'ウィキペディア：斜光')}）。</p>
    <p>厚くぬった所だけでなく、絵の具のひびや、布のゆがみも見つけやすくなります。下にかくれた、かき直しのあとが分かることもあります。</p>

    <h2>うまく見せる、3つのコツ</h2>
    <ul>
      <li><b>暗い色から始めて、明るい色を最後に。</b> 明るい色をいちばん厚くすると、そこが光って見えます。</li>
      <li><b>形にそって筆を動かす。</b> 海は横に、花びらは中心から外へ。すじの向きだけで、形が伝わります。</li>
      <li><b>まぜすぎない。</b> 何度もなでると、色もでこぼこもなくなります。1回で置いて、そのままにします。</li>
    </ul>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>キャンバスは、横72cm・たて66cmです。</li>
      <li>「使った絵の具」は、いま画面にある絵の具の厚さを、ぜんぶ足した量です。</li>
      <li>もりあがりは、はじめは本当の4倍の高さで見せています。つまみを左にすると、本当の高さになります。</li>
      <li>絵の具のまざり方は、かんたんな計算です。本物の絵の具は、粒の種類によって、もっと細かく変わります。</li>
      <li>絵の具がかわく動きと、たれる動きは入れていません。</li>
      <li>お手本の3枚は、このページのために計算でかいた絵です。</li>
    </ul>
""",
  refs=[f"Impasto（厚ぬり） {a(U['i'])}", f"Oil paint（油絵の具） {a(U['o'])}", f"Color mixing（絵の具と光のまざり方） {a(U['c'])}", f"Raking light（ななめの光で絵を調べる方法） {a(U['r'])}"])
if __name__ == "__main__": save(P)
