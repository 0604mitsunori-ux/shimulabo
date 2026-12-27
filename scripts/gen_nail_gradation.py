# -*- coding: utf-8 -*-
"""グラデーションネイル（リクエスト「ネイリスト」）のページを作る。 python3 scripts/gen_nail_gradation.py → そのあと python3 scripts/_patch_fig3d.py nail-gradation"""
import hashlib, html as H, io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "nail-gradation"
NAME = "ネイリスト体験 3D グラデーションネイル"
CAT = "美容・ファッション"
REQ = "ネイリスト"   # 読者のリクエスト（原文のまま）
TITLE = "ネイリスト体験 3D｜グラデーションネイルを塗って、ぼかして、固めるシミュレーター｜シミュラボ"
DESC = ("ネイリストになって、グラデーションネイルを作る無料の3Dシミュレーター。色・ぼかし・重ねる回数・爪の形を変え、つや・マット・オーロラ・マグネット・ラメで仕上げます。"
        "ジェルの色のまざり方、磁石で並ぶ粒、うすい膜の色を、本物と同じ式で計算。塗る手順も見られます。")
OG_T = "ネイリスト体験 3D\nグラデーションネイル"
OG_D = "塗って、ぼかして、固めて、つやを出す。本物と同じ色のまざり方で計算する、グラデーションネイルの3D。"
LEAD = "色をえらんで、自分だけのグラデーションネイルを作ろう。指でなぞって塗ることも、ネイリストの手順を見ることもできます。"
NOTE = ("ジェルの色は、光を8つの波長の帯に分け、色の粒が「吸う力」と「散らす力」から計算しています。磁石のまわりの粒の向き、オーロラの膜の色も式で出しています。"
        "ジェルのこさ、粒の大きさ、膜の材料の値は、このページの<b>設定（めやす）</b>です。実際の商品の色とはちがいます。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    km="https://ar5iv.labs.arxiv.org/html/2104.04884",
    ok="https://bottosson.github.io/posts/oklab/",
    mach="https://michaelbach.de/ot/lum-MachBands/",
    flake="https://patents.google.com/patent/US9102195B2/en",
    gel="https://academy.thegelbottle.com/blog/understanding-magnetic-gel-polish-the-science-behind-cat-eye-nails",
    canon="https://global.canon/ja/technology/s_labo/light/001/04.html",
    canonk="https://global.canon/ja/technology/kids/experiment/e_01_09.html",
    jna="https://nail.or.jp/media/pdf/kentei/gel_ex_32.pdf",
    lic="https://www.nail.or.jp/media/pdf/eisei/eiseikanri_jna.pdf",
    kok="https://www.kokusen.go.jp/news/data/n-20180906_3.html",
    tok="https://www.shouhiseikatu.metro.tokyo.lg.jp/sodan/kinkyu/documents/200317.pdf",
)

FAQ = [
    ("グラデーションネイルをきれいに見せるコツは何ですか？", "うすく塗って、境目をぼかし、もう一度重ねることです。1回だけだと、ふでのすじや厚みのむらが目立ちます。このページの計算でも、2回、3回と重ねるほど、むらがならされてなめらかになります。"),
    ("まん中の色がにごるのは、なぜですか？", "2色の粒が、おたがいの光を吸いあうからです。ピンクと緑のように、はなれた色どうしほど、まん中は灰色に近づきます。間に、両方に近い色を1色はさむと、きれいにつながりやすくなります。"),
    ("マグネットネイルは、どうして光の線が動くのですか？", "平たい金属の粒が、磁力の線にそって並ぶからです。見る角度が変わると、光をちょうど目へはね返す粒の場所も変わります。だから、光の線がすべるように見えます。"),
    ("ネイリストになるのに、免許はいりますか？", "首から上の施術をせず、爪だけの仕事なら、美容師法の「美容」にはふくまれない、というのが厚生労働省の見解です。民間の検定はあり、日本ネイリスト協会のジェルネイル検定では、中級の実技にグラデーションが入っています。"),
    ("家でジェルネイルをするとき、気をつけることは？", "一度に厚く塗らないこと、皮ふにつけないこと、決められたライトを使うことです。厚く塗ると、固まるときに熱くなります。国民生活センターのテストでは、60〜65℃になった例がありました。熱いと感じたら、すぐに手を出してください。"),
    ("作ったネイルの写真は保存できますか？", "できます。3Dの右上にあるカメラのボタンを押すと、いま見えている場面を画像で保存できます。"),
]

REL = [("nail-matsu", "💅", "ネイル・まつエク 年間いくら？"), ("dress-iro", "👗", "ドレスの色のシミュレーター"), ("sekken-shabondama", "🫧", "セッケン・シャボン玉・細胞膜"),
       ("yuyake-yohou", "🌇", "今日の夕焼け予報"), ("aurora-yohou", "🌌", "オーロラ予報"), ("color-test", "🎨", "色の見分けテスト")]

ARTICLE = f"""
    <h2>グラデーションは、4つの「少しずつ」で作れる</h2>
    <p>グラデーションは、色を変えるだけではありません。<b>何かが、場所ごとに少しずつ変わる</b>と、グラデーションになります。このページでは、4つを切りかえて試せます。</p>
    <div class="ng-tw"><table class="ng-tb"><thead><tr><th>少しずつ変わるもの</th><th>仕上げ</th><th>見え方</th></tr></thead><tbody>
    <tr><td>色の粒の<b>まざり方</b></td><td>つや・マット</td><td>色がとけ合う</td></tr><tr><td>ラメの<b>数</b></td><td>ラメ</td><td>先へ行くほど、きらきらが増える</td></tr><tr><td>粒の<b>向き</b></td><td>マグネット</td><td>光の帯が、すべるように動く</td></tr><tr><td>膜の<b>厚さ</b></td><td>オーロラ</td><td>角度で色が変わる</td></tr></tbody></table></div>

    <h2>まん中の色は、粒のまざり方で決まる</h2>
    <p>ジェルの中には、色の粒が入っています。粒は、光の一部を<b>吸い</b>、残りを<b>散らし</b>ます。2色をまぜると、両方の粒が光を吸うので、まん中は思ったより暗い色になりがちです。</p>
    <p>青と黄色をまぜると、緑がかった色になります。青い粒は赤い光を、黄色い粒は青い光をよく吸います。どちらにもあまり吸われずに残るのが、緑の光だからです。</p>
    <p>この計算には、絵の具の研究で使われる「クベルカ・ムンクの式」を使いました。古い地図の絵の具を調べる研究でも使われている式です（{a(U['km'], '顔料の分析の論文・英語')}）。</p>

    <h2>重ねるほど、なめらかになる</h2>
    <p>1回塗っただけでは、ふでのすじや、厚い所・うすい所が見えます。もう一度塗ると、前とはちがう場所にむらができます。重ねると、<b>むらどうしがならされて</b>、目立たなくなります。上の「塗る回数」を1回と4回でくらべてみてください。</p>
    <p>日本ネイリスト協会のジェルネイル検定（中級）にも、グラデーションの実技があります。使える色は、ピンク系の1色だけ。根もと側を<b>3分の1ほどあけて</b>ぼかし、最後にトップジェルで仕上げます。ぼかす方法や重ねる回数は自由です（{a(U['jna'], '第32回の試験要項')}）。このページの「さくら」は、この形に近い塗り方です。</p>

    <h2>はしまでなめらかにすると、線が消える</h2>
    <p>色がまっすぐ同じペースで変わり、急に止まると、そこに<b>本当はない線</b>が見えることがあります。マッハの帯とよばれる、目のしくみによる見え方です（{a(U['mach'], '錯視の解説・英語')}）。</p>
    <div class="ng-mach"><canvas id="ngMach" width="900" height="250" role="img" aria-label="上は、まっすぐ変わって急に止まる灰色のグラデーション。変わり終わる所に明るい線が見えやすい。下は、はじめと終わりをゆっくりにしたグラデーション。線が見えにくい"></canvas><p>上：同じペースで変わり、急に止まる（はしに、うすい線が見えませんか）<br>下：はじめと終わりを、ゆっくりにした</p></div>
    <p>ネイルでも同じです。境目だけをぼかすより、<b>はしへ向かって力をぬくように</b>ぼかすと、色がどこで終わったのか分からなくなります。このページのぼかしも、下の形で計算しています。</p>

    <h2>マグネットネイルは、粒の「向き」のグラデーション</h2>
    <p>マグネットネイルのジェルには、磁石に引かれる細かい粒が入っています。固まる前に磁石を近づけると、粒が磁力の線にそって並びます。ライトで固めると、その向きのまま止まります（{a(U['gel'], 'ジェルの会社の解説・英語')}）。</p>
    <p>平たい粒が、爪と平行にねている所は、光をまとめてはね返すので明るく見えます。立っている所は、光がよそへ行くので暗く見えます。向きが少しずつ変わるので、光の帯のはしは、やわらかく消えていきます。</p>
    <p>磁石で平たい粒の向きをそろえる方法は、お札などの<b>にせもの防止の印刷</b>でも考えられています。かたむけると、明るい帯が動いて見えます（{a(U['flake'], '特許の説明・英語')}）。</p>

    <h2>オーロラは、膜の「厚さ」のグラデーション</h2>
    <p>シャボン玉が虹色に見えるのは、膜の表と裏ではね返った光が重なるからです。光は波なので、強め合う色と、弱め合う色があります。色は、<b>見る方向や膜の厚さ</b>で変わります（{a(U['canon'], 'キヤノンサイエンスラボ')}）。</p>
    <p>オーロラの仕上げも、うすい膜の粉を使った同じしくみとして計算しました。「膜の厚さ」を動かすと、同じ爪でも色が流れるように変わります。</p>

    <h2>ネイリストの仕事</h2>
    <p>「塗るところを見る」では、次の順番を見せています。実際の店や商品によって、順番や回数は変わります。</p>
    <ol><li><b>ベースジェル：</b>とうめいなジェルをうすく塗る</li><li><b>色をのせる：</b>根もと・まん中・先に色を置く</li><li><b>ぼかす：</b>ふでで境目をなぞり、色をまぜる</li><li><b>固める：</b>ライトを当てる</li><li><b>重ねる：</b>うすく、もう一度塗る</li><li><b>トップジェル：</b>最後にとうめいなジェルで、つやを出す</li></ol>
    <p>美容師の仕事とちがい、首から上の施術をせず、爪だけの仕事なら、美容師法の「美容」にはふくまれません。厚生労働省が、寄せられた意見への回答の中でそう説明しています（{a(U['lic'], '日本ネイリスト協会がまとめた資料')}）。腕前をはかるものとしては、民間の検定があります。</p>

    <h2>家でする前に、知っておいてほしいこと</h2>
    <ul>
      <li><b>厚く塗らない：</b>ジェルは、固まるときに熱を出します。国民生活センターのテストでは、厚く塗った側の裏が<b>60〜65℃</b>になりました（{a(U['kok'], '国民生活センター')}）。</li>
      <li><b>皮ふにつけない：</b>ついたまま固めると、熱さを強く感じます。ついたら、ふき取ってから固めます。</li>
      <li><b>熱いと思ったら、すぐ手を出す：</b>がまんはしません。決められたライトとジェル以外は使いません（{a(U['tok'], '東京都の注意')}）。</li>
      <li>爪や指に、いつもとちがう感じがあったら、そのままにせず皮ふ科へ。</li>
    </ul>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>1回に塗る厚さ、ふでのすじの強さ、ジェルの透け感は、見え方をくらべるための設定です。</li>
      <li>なめらかさは、根もとから先までを100に分けて、となりとの色の差がいちばん大きい所で決めています。色の差は、目で見た感じに近い座標（OKLab）で測りました（{a(U['ok'], '作者の解説・英語')}）。</li>
      <li>マグネットは、棒と丸の2種類の磁石を、かんたんな形に置きかえて計算しています。</li>
      <li>指の形の台は、色を見やすくするための置き物です。</li>
    </ul>
"""

REFS = [
    f"日本ネイリスト協会「第32回 JNAジェルネイル技能検定試験 試験要項」{a(U['jna'])}",
    f"日本ネイリスト協会「衛生管理自主基準と厚生労働省の指針の比較」（厚生労働省の見解の抜粋をふくむ）{a(U['lic'])}",
    f"国民生活センター「硬化時に発熱してやけどを負ったジェルネイル」{a(U['kok'])}",
    f"東京都「ジェルネイルのトラブルに注意！」{a(U['tok'])}",
    f"キヤノンサイエンスラボ「シャボン玉はなぜきれい？」{a(U['canon'])}",
    f"キヤノンサイエンスラボ・キッズ「シャボン玉の実験」{a(U['canonk'])}",
    f"Hyperspectral Pigment Analysis … Using the Opaque Form of Kubelka-Munk Theory（英語）{a(U['km'])}",
    f"US 9102195 B2: Article with curved patterns formed of aligned pigment flakes（英語）{a(U['flake'])}",
    f"The GelBottle Academy「Understanding Magnetic Gel Polish」（英語）{a(U['gel'])}",
    f"Michael Bach「Mach Bands」（英語）{a(U['mach'])}",
    f"Björn Ottosson「A perceptual color space for image processing」（英語）{a(U['ok'])}",
]

STYLE = r"""
<style>
.ng-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(100deg,#fff2ec,#fbeaf4 55%,#efeafd);border:1.5px solid #e7c3d6;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.ng-req b{color:#8a2f63;font-size:12.5px;white-space:nowrap}.ng-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.ng-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:8px 0 12px}.panel.ng{padding-top:14px}[hidden]{display:none!important}
#view3d.ng-st{height:min(76vh,660px);background:linear-gradient(135deg,#fdf3e6,#f9d9d6 48%,#e6c8f2);box-shadow:0 18px 40px rgba(120,60,110,.20)}#view3d.ng-st .load{color:#7a3b66}
#ngName{position:absolute;left:14px;top:12px;z-index:3;font-size:15px;font-weight:900;letter-spacing:.06em;color:#4a2540;background:rgba(255,255,255,.62);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-radius:99px;padding:6px 15px;pointer-events:none}
.ng-ic{position:absolute;right:58px;top:12px;z-index:3;display:flex;gap:6px}.ng-ic button{width:40px;height:40px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(10,16,28,.5);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer}
#ngPop{position:absolute;left:50%;top:62px;transform:translate(-50%,-8px);z-index:3;width:max-content;max-width:88%;text-align:center;color:#3e1f36;background:rgba(255,255,255,.80);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 20px 10px;opacity:0;pointer-events:none;transition:opacity .45s,transform .45s;box-shadow:0 8px 24px rgba(90,30,80,.16)}#ngPop.on{opacity:1;transform:translate(-50%,0)}#ngPop b{display:block;font-size:17.5px;font-weight:900;line-height:1.45}#ngPop span{font-size:13px;font-weight:600;line-height:1.6;display:block}#ngPop span:empty{display:none}
#ngAct{position:absolute;left:0;right:0;bottom:16px;z-index:3;display:flex;justify-content:center;gap:10px;pointer-events:none}#ngAct button{pointer-events:auto;border:0;border-radius:999px;font:inherit;font-weight:900;font-size:15.5px;min-height:50px;padding:10px 24px;cursor:pointer;white-space:nowrap}#ngGo{color:#fff;background:linear-gradient(100deg,#ff8a5c,#ec5a86 50%,#9a55c4);box-shadow:0 8px 22px rgba(190,60,130,.38)}#ngHand{color:#5a2450;background:rgba(255,255,255,.86);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 6px 18px rgba(90,30,80,.18)}#ngAct button:active{transform:translateY(2px)}
#ngBar{position:absolute;left:0;bottom:0;height:5px;width:0;z-index:4;background:linear-gradient(90deg,#ffd68a,#ff7d62,#b05ac8)}
#ngTools{position:absolute;left:50%;bottom:76px;transform:translateX(-50%);z-index:3;display:flex;align-items:center;gap:6px;background:rgba(255,255,255,.84);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:20px;padding:7px 9px;box-shadow:0 8px 24px rgba(90,30,80,.2)}#ngTools button{border:2px solid transparent;background:none;border-radius:14px;font:inherit;font-size:11.5px;font-weight:800;color:#4a2540;min-width:50px;min-height:54px;padding:4px 5px;cursor:pointer;white-space:nowrap}#ngTools button.on{border-color:#c0508f;background:#fff}#ngTools i{display:block;width:26px;height:26px;border-radius:50%;margin:0 auto 2px;border:1.5px solid rgba(80,30,70,.18);font-style:normal;font-size:17px;line-height:23px}#ngTools .nv{min-width:38px;font-size:18px}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.ng-h{font-weight:800;font-size:14px;margin:18px 0 7px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}.ng-h small{font-weight:600;font-size:12px;color:var(--ink-2)}
#ngPal{display:grid;grid-template-columns:repeat(6,1fr);gap:8px}#ngPal button{border:2px solid transparent;background:none;border-radius:16px;padding:3px 3px 5px;font:inherit;font-size:12.5px;font-weight:800;color:var(--ink);cursor:pointer;min-width:0}#ngPal canvas{display:block;width:100%;height:40px;border-radius:12px;box-shadow:inset 0 0 0 1px rgba(80,30,70,.10)}#ngPal span{display:block;margin-top:4px;white-space:nowrap}#ngPal button.on{border-color:#c0508f;background:#fff}
.ng-own{display:grid;grid-template-columns:auto auto auto 1fr;gap:10px 14px;align-items:center;margin-top:12px}.ng-own label.c{display:grid;justify-items:center;gap:3px;font-size:12px;font-weight:800;position:relative}.ng-own input[type=color]{width:54px;height:40px;padding:0;border:0;border-radius:12px;background:none;cursor:pointer}.ng-own input[type=color]::-webkit-color-swatch-wrapper{padding:0}.ng-own input[type=color]::-webkit-color-swatch{border:1.5px solid rgba(80,30,70,.16);border-radius:12px}.ng-own .clear::after{content:"色なし";position:absolute;top:11px;font-size:11px;color:#8a5a78;pointer-events:none}
.ng-sl{min-width:0}.ng-sl .r{display:flex;justify-content:space-between;font-size:13.5px;font-weight:800}.ng-sl .r b{color:#a83a7a}.ng-sl input{width:100%;height:34px;margin:0;accent-color:#c0508f;touch-action:pan-y}.ng-2{display:grid;grid-template-columns:1fr 1fr;gap:6px 22px;margin-top:12px}
.ng-seg{display:flex;flex-wrap:wrap;gap:6px}.ng-seg button,#ngRev,#ngPairs button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink);min-height:42px;padding:6px 16px;cursor:pointer;white-space:nowrap}.ng-seg button.on,#ngRev.on,#ngPairs button.on{background:linear-gradient(100deg,#e8638c,#a758c4);border-color:transparent;color:#fff}
.ng-ex{background:linear-gradient(120deg,#fff7f1,#fdf0f6 50%,#f4f0fd);border-radius:14px;padding:10px 14px 12px;margin-top:10px}
#ngGraph{display:block;width:100%;height:170px;border-radius:12px}.ng-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}.ng-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.ng-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2)}.ng-cards b{font-size:18.5px;line-height:1.5;color:#6d2a5b;white-space:nowrap}.ng-cards em{font-style:normal;font-size:13px;font-weight:800;color:#6d2a5b;margin-left:2px}.ng-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5}.ng-cards i{display:block;height:14px;border-radius:9px;margin:2px 0 4px;border:1px solid rgba(80,30,70,.1)}
#ngPairs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}#ngMix{display:grid;gap:8px}#ngMix button{display:grid;grid-template-columns:150px 1fr 178px;gap:12px;align-items:center;text-align:left;border:2px solid transparent;background:#fff;border-radius:14px;padding:8px 12px;font:inherit;cursor:pointer;color:var(--ink);box-shadow:0 1px 6px rgba(90,30,80,.07)}#ngMix button.on{border-color:#c0508f}#ngMix canvas{width:100%;height:38px;border-radius:10px}#ngMix .t b{display:block;font-size:14px}#ngMix .t small{font-size:11.5px;color:var(--ink-2)}#ngMix .m{font-size:12.5px;font-weight:700}#ngMix .m i{display:inline-block;width:16px;height:16px;border-radius:50%;vertical-align:-3px;margin-right:5px;border:1px solid rgba(0,0,0,.08)}
.ng-tw{overflow-x:auto}.ng-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.ng-tb th,.ng-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left}.ng-tb th{background:#fbeef4}.ng-mach{margin:10px 0 14px}.ng-mach canvas{display:block;width:100%;height:auto;border-radius:12px}.ng-mach p{font-size:13px;margin:6px 0 0}.article ol li{margin:4px 0}.article .seo-refs li{overflow-wrap:anywhere}
#ngDir{display:contents}#ngMix .t,#ngMix .m{line-height:1.5}#ngMix .t small{display:block}
@media (max-width:640px){#view3d.ng-st{height:min(66vh,530px);margin:0 -10px;width:calc(100% + 20px)}#ngName{font-size:13.5px;padding:6px 13px;left:10px;top:12px}#ngPop{top:auto;bottom:70px;max-width:95%;padding:6px 14px 7px}#view3d.hand #ngPop{bottom:auto;top:58px;left:10px;max-width:calc(100% - 72px);transform:translateY(-8px)}#view3d.hand #ngPop.on{transform:none}#ngPop b{font-size:15.5px}#ngPop span{font-size:12px}#ngAct{bottom:12px;gap:7px}#ngAct button{font-size:14px;padding:9px 15px;min-height:48px}#ngTools{bottom:68px;gap:2px;padding:5px 6px}#ngTools button{min-width:45px;font-size:11px;padding:3px 2px}#ngTools .nv{min-width:30px}#ngPal{grid-template-columns:repeat(3,1fr);gap:6px}.ng-own{grid-template-columns:1fr 1fr 1fr}.ng-own .ng-sl{grid-column:1/-1}.ng-own input[type=color]{width:100%;min-width:76px}.ng-2{grid-template-columns:1fr}.ng-seg button,#ngRev,#ngPairs button{padding:6px 13px;font-size:13px}.ng-cards{grid-template-columns:1fr 1fr;gap:6px}.ng-cards b{font-size:16.5px}#ngMix button{grid-template-columns:1fr auto;gap:6px 8px;padding:9px 11px}#ngMix canvas{grid-column:1/-1;grid-row:2;height:34px}.ng-tb{font-size:13px}.ng-tb th,.ng-tb td{padding:6px}}
</style>
"""

BODY = r"""
  <section class="panel ng">
    <div id="view3d" class="ng-st" role="img" aria-label="5本の指先の台にのった、グラデーションネイルの3D。色のついた光の中で、つやのある爪がゆっくりゆれている。色・形・仕上げを変えられる">
      <div class="load">ジェルをまぜています…</div>
      <div id="ngName"></div>
      <div class="ng-ic"><button type="button" id="ngShot" aria-label="写真を保存">📷</button><button type="button" id="ngSnd" aria-label="音を出す・消す">🔇</button></div>
      <div id="ngPop" aria-live="polite"></div>
      <div id="ngTools" role="group" aria-label="塗る道具" hidden><button type="button" class="nv" id="ngPrev" aria-label="前の爪">‹</button><button type="button" data-t="0"><i></i>根もと</button><button type="button" data-t="1"><i></i>まん中</button><button type="button" data-t="2"><i></i>先</button><button type="button" data-t="3"><i>🌀</i>ぼかす</button><button type="button" id="ngWipe"><i>🧽</i>落とす</button><button type="button" class="nv" id="ngNext" aria-label="次の爪">›</button></div>
      <div id="ngAct"><button type="button" id="ngGo">💅 塗るところを見る</button><button type="button" id="ngHand">🖌 自分で塗る</button></div>
      <div id="ngBar"></div>
    </div>

    <p class="ng-h">色のセット</p>
    <div id="ngPal" role="group" aria-label="色のセット"></div>
    <div class="ng-own"><label class="c">根もと<input type="color" id="ngC0" aria-label="根もとの色"></label><label class="c">まん中<input type="color" id="ngC1" aria-label="まん中の色"></label><label class="c">先<input type="color" id="ngC2" aria-label="先の色"></label>
      <div class="ng-sl"><div class="r"><label for="ngSh">透け感</label><b id="ngShV"></b></div><input type="range" id="ngSh" min="0" max="1" step="0.01"></div></div>

    <p class="ng-h">仕上げ</p>
    <div class="ng-seg" id="ngFin" role="group" aria-label="仕上げ"></div>
    <div class="ng-ex" id="ngMagBox" hidden><p class="ng-h" style="margin-top:2px">🧲 磁石</p><div class="ng-seg" id="ngMk" role="group" aria-label="磁石の形"></div><div class="ng-2"><div class="ng-sl"><div class="r"><label for="ngMp">近づける場所</label><b id="ngMpV"></b></div><input type="range" id="ngMp" min="0" max="1" step="0.01" value="0.55"></div><div class="ng-sl"><div class="r"><label for="ngMa">かたむき</label><b id="ngMaV"></b></div><input type="range" id="ngMa" min="-90" max="90" step="1" value="0"></div></div></div>
    <div class="ng-ex" id="ngFilmBox" hidden><div class="ng-sl"><div class="r"><label for="ngFi">膜の厚さ</label><b id="ngFiV"></b></div><input type="range" id="ngFi" min="160" max="620" step="2" value="330"></div></div>

    <p class="ng-h">グラデーションの向き</p>
    <div class="ng-seg"><div class="ng-seg" id="ngDir" role="group" aria-label="グラデーションの向き"></div><button type="button" id="ngRev" aria-pressed="false">⇅ ぎゃく</button></div>
    <div class="ng-2"><div class="ng-sl"><div class="r"><label for="ngBl">ぼかす幅</label><b id="ngBlV"></b></div><input type="range" id="ngBl" min="0.02" max="0.9" step="0.01" value="0.42"></div><div class="ng-sl"><div class="r"><label for="ngCo">塗る回数</label><b id="ngCoV"></b></div><input type="range" id="ngCo" min="1" max="4" step="1" value="3"></div></div>

    <p class="ng-h">爪の形</p>
    <div class="ng-seg" id="ngShape" role="group" aria-label="爪の形"></div>

    <p class="ng-h">このグラデーションを、まっすぐ切ってみると</p>
    <canvas id="ngGraph" role="img" aria-label="根もとから先までの色と、明るさの変わり方のグラフ"></canvas>
    <div class="ng-cards">
      <div><span>まん中の色</span><b id="cM"></b><i id="cMs"></i><small id="cMt"></small></div>
      <div><span>なめらかさ</span><b id="cN"></b><small id="cNs"></small></div>
      <div><span>下の爪が透ける度合い</span><b id="cT"></b><em>%</em><small id="cTs"></small></div>
      <div><span>明るさの差（0〜100）</span><b id="cL"></b><small id="cLs"></small></div>
    </div>

    <p class="ng-h">🧪 同じ2色でも、まぜ方でまん中が変わる<small>押すと、上の爪も変わります</small></p>
    <div id="ngPairs" role="group" aria-label="まぜる2色"><button type="button" data-a="#2456d6" data-b="#ffd91a">青 × 黄色</button><button type="button" data-a="#e5364f" data-b="#2a63d8">赤 × 青</button><button type="button" data-a="#ff86ab" data-b="#35ab6c">ピンク × 緑</button><button type="button" data-a="#ff8a3c" data-b="#22a7c4">オレンジ × 水色</button></div>
    <div id="ngMix" role="group" aria-label="まぜ方"></div>
    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""

MACH = """<script>(()=>{const v=document.getElementById('ngMach'),g=v.getContext('2d'),W=v.width,d=g.createImageData(W,250),e=x=>x<=.0031308?x*12.92:1.055*Math.pow(x,1/2.4)-.055;for(let y=0;y<250;y++)for(let x=0;x<W;x++){const t=(x/W-.5)/.36+.5,k=y<122?Math.max(0,Math.min(1,t)):y<128?-1:.5+.5*Math.tanh((t-.5)*3.1),c=k<0?255:255*e(.10+.42*k)+(Math.random()-.5),i=(y*W+x)*4;d.data[i]=c+2;d.data[i+1]=c-3;d.data[i+2]=c+3;d.data[i+3]=k<0?0:255;}g.putImageData(d,0,0);})();</script>"""


def esc(s): return H.escape(s, quote=True)


def build():
    url = f"{BASE}/sims/{SLUG}/"
    # 共通の枠（頭・上の帯・下の帯）は、公開ずみのロケットのページと同じ作り
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import gen_rocket_mado as R
    for s, _, _ in REL: assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    md = hashlib.md5()
    for f in ("view3d.js", "ui.js", "nail.js", "stage.js", "pigment.js", "palette.js"): md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
    old = dict(SLUG=R.SLUG)
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = SLUG, NAME, CAT, REQ, TITLE, DESC, OG_T, OG_D, LEAD, NOTE
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.STYLE, R.BODY, R.STOPS, R.TIMES = FAQ, REL, ARTICLE, REFS, STYLE, BODY, [], []
    import builtins
    real = io.open
    class IO:   # もとの版番号の計算（ロケットの部品名）をよける
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *a, **k): return real(p if os.path.isfile(p) else os.path.join(ROOT, "sims", SLUG, "view3d.js"), *a, **k)
    R.io = IO(); h = R.build()
    import re
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "ng-req").replace('class="rm-note"', 'class="ng-note"').replace("</article>", "</article>\n" + MACH, 1)
    ib = '<span style="display:inline-block">%s</span>'   # 題が、言葉の途中で折れないようにする
    h2 = h.replace("<h1>" + NAME, "<h1>" + ib % "ネイリスト体験 3D" + " " + ib % "グラデーションネイル", 1); assert h2 != h; h = h2
    h = h.replace("3Dグラデーションネイル", "3D グラデーションネイル")   # 共有の題の、改行だった所
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    h = build(); io.open(out, "w", encoding="utf-8", newline="\n").write(h)
    print("wrote", out, len(h))
