# -*- coding: utf-8 -*-
"""信号が無くなったら（リクエスト「信号が無くなったらどうなる？」）のページを作る。 python3 scripts/gen_shingou_nashi.py → そのあと python3 scripts/_patch_fig3d.py shingou-nashi"""
import hashlib, io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = "shingou-nashi"
NAME = "信号が無くなったらどうなる？ 3D"
CAT = "ふしぎ・現象"
REQ = "信号が無くなったらどうなる？"   # 読者のリクエスト（原文のまま）
TITLE = "信号が無くなったらどうなる？ 3D｜停電の交差点・手信号・話しあう車をくらべるシミュレーター｜シミュラボ"
DESC = ("信号がぜんぶ消えた交差点はどうなるのかを、雨の街の3Dで見られる無料シミュレーター。信号あり・信号なし・警察官の手信号・通信で話しあう車の4つで、"
        "車の待ち時間と列の長さをくらべます。")
OG_T = "信号が無くなったら\nどうなる？"
OG_D = "雨の交差点で、信号を消してみよう。車の列と待ち時間を3Dでくらべる。"
LEAD = "毎日なにげなく見ている信号が、もしぜんぶ消えたら。雨の交差点で、信号を消してみよう。車はゆずりあって進めるのか、それとも動けなくなるのか。"
NOTE = ("車の動きや待ち時間は、大きな交差点を1つだけ計算した<b>めやす</b>です。本当の道では、道の広さや運転する人によって変わります。"
        "<b>信号が消えた道を通るときは、警察官の合図と、その場の道路標識に従ってください</b>。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    law="https://laws.e-gov.go.jp/law/335AC0000000105",
    shizuoka="https://www.pref.shizuoka.jp/police/anzen/kiseka/shisaku1/singoukishoutou.html",
    nagano="https://www.pref.nagano.lg.jp/police/anshin/koutsu/singoumettou.html",
    jaf="https://jafmate.jp/safety/accidentfile_20250301.html",
    hand="https://www.keishicho.metro.tokyo.lg.jp/kotsu/jikoboshi/torikumi/hand_signal.html",
    npa="https://www.npa.go.jp/bureau/traffic/seibi2/annzen-shisetu/hyoushiki-shingouki/hyousikisinngouki.html",
    phila="https://pubmed.ncbi.nlm.nih.gov/9370016/",
    plos="https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0149607",
)

FAQ = [
    ("信号が消えていたら、どちらの車が先ですか？", "警察官がいれば、その合図に従います。いないときは、優先道路や、はっきり広い道の車が先です。同じくらいの広さなら、左から来る車が先になります。どちらの場合も、いつでも止まれる速さで近づき、まわりを確かめます。"),
    ("信号が消えたとき、歩く人はどうすればいいですか？", "無理にわたらないことが大切です。急いでいても、見通しのよい場所まで行き、車が止まったのを確かめてからわたります。"),
    ("手信号は、どう見ればいいですか？", "警察官の正面と背中が見える向きは「赤」、体の横が見える向きは「青」と同じ意味です。腕を上に上げているときは、もうすぐ切りかわる合図です。"),
    ("停電すると、信号はぜんぶ消えるのですか？", "ほとんどの信号機は、停電すると消えます。自分で電気を作る装置がついたものは、動きつづけます。2018年の北海道の停電では、装置のない信号機の98%が止まりました。"),
    ("信号は、少ない方がいいのですか？", "場所によります。車が少ない道では、信号を待つ時間がむだになることがあります。反対に、車の多い大きな交差点では、信号がないと列がのびつづけます。見通しや、歩く人の数も関係します。"),
    ("自動運転になったら、信号はいらなくなりますか？", "車どうしが通信して通る時間を予約する研究はあります。ただし、すべての車が通信できることが前提です。歩く人や自転車、古い車もいる今の道で、すぐに信号をなくせるわけではありません。"),
]

REL = [("shingou-nanbyou", "🚦", "信号機は何秒で変わる？"), ("kousaten-roundabout", "🔄", "信号の交差点とラウンドアバウト"), ("hokousha-shingo", "🚶", "歩行者と信号のシミュレーター"),
       ("jutai", "🚗", "渋滞シミュレーター"), ("kuruma-tomarenai", "🛑", "車はすぐに止まれない"), ("jishin-yure-shindo", "🌏", "地震のゆれと震度")]

ARTICLE = f"""
    <h2>信号が消えると、「だれが先か」がわからなくなる</h2>
    <p>信号がしているのは、道をゆずる順番を、かわりに決めることです。赤の人は待つ、青の人は進む。だから、知らない人どうしでも、相談せずにすれちがえます。</p>
    <p>信号が消えると、その順番がなくなります。上の3Dの交差点で、直進と右折の道すじを1本ずつ引くと、道すじが交わる点は<b>16か所</b>ありました。どの点でも、相手の車が来るかもしれません。</p>
    <p>信号は、横の道を止めることで、この点を2か所まで減らしています。右折の矢印が出ているあいだは、0か所です。</p>

    <h2>車が少なければ、信号なしの方が早いこともある</h2>
    <p>このページの計算では、1時間に通る車が約700台より少ないとき、信号なしの方が待ち時間は短くなりました。だれもいないのに赤で待つ時間が、なくなるからです。</p>
    <p>ところが、車がふえると急に変わります。1台ずつ止まって、見て、進むので、通れる数に限りがあるのです。</p>
    <div class="sg-tw"><table class="sg-tb"><thead><tr><th>1時間の車</th><th>信号あり</th><th>信号なし</th><th>手信号</th><th>話しあう車</th></tr></thead><tbody>
    <tr><td><b>400台</b></td><td>24秒</td><td>16秒</td><td>12秒</td><td>3秒</td></tr><tr><td><b>1,000台</b></td><td>24秒</td><td>36秒</td><td>15秒</td><td>5秒</td></tr><tr><td><b>1,500台</b></td><td>26秒</td><td>3分40秒</td><td>16秒</td><td>6秒</td></tr><tr><td><b>3,000台</b></td><td>36秒</td><td>動けない</td><td>23秒</td><td>9秒</td></tr></tbody></table></div>
    <p>1台あたりの待ち時間です。信号なしで通れたのは、1時間に約1,100台まで。それより多いと、列はのびつづけます。どれも、このページの交差点を30分ずつ計算した値です。</p>

    <h2>左から来る車が先。ただし、広い道が優先</h2>
    <p>信号のない交差点のルールは、道路交通法で決まっています（{a(U['law'], '道路交通法 第36条・第38条・第42条')}）。</p>
    <ul>
      <li>同じくらいの広さの道なら、<b>左から来る車</b>のじゃまをしない</li>
      <li>相手の道が優先道路や、はっきり広い道なら、<b>そちらの車</b>が先</li>
      <li>左右が見えにくい交差点では、すぐに止まれる速さまで落とす</li>
      <li>横断歩道をわたろうとする人がいたら、手前で止まる</li>
    </ul>
    <p>信号が消えた交差点でも、この考え方が土台になります。警察は、警察官がいればその指示に従い、いないときは速度を落とすか、いったん止まって、安全を確かめるようによびかけています（{a(U['shizuoka'], '静岡県警察')}、{a(U['nagano'], '長野県警察')}）。</p>

    <h2>本当に信号が消えた日</h2>
    <p>2018年9月6日、北海道胆振東部地震のあと、北海道のほぼ全体が停電しました。最大で約295万戸。復旧までに、およそ45時間かかりました。</p>
    <p>電気を作る装置がついたものを除くと、<b>信号機の98%</b>が止まったそうです。停電中の4日間に起きた人身事故は72件。そのうち16件は、信号の消えた交差点で起きました（{a(U['jaf'], 'JAF Mate')}）。</p>
    <p>警察官は4日間で、のべ約1,800人が出動しました。それでも、手信号に立てたのは約500か所。信号機のある場所は、約1万3,000か所もあります。人の手だけでは、とても足りません。</p>
    <p>停電のときは、車をなるべく使わない。それがいちばんの助けになります。</p>

    <h2>おまわりさんの手信号</h2>
    <p>手信号は、体の向きで見分けます。警察官の<b>正面と背中</b>が見える人は「赤」。<b>体の横</b>が見える人は「青」。腕をまっすぐ上に上げたら、もうすぐ変わる合図です（{a(U['hand'], '警視庁「手信号」')}）。</p>
    <p>上の計算では、手信号は信号より待ち時間が短くなりました。車の列が切れたところで、すぐに向きを変えられるからです。本当の道では、となりの交差点とのつながりもあるので、いつもこうなるとはかぎりません。</p>

    <h2>信号をなくして、よくなった例もある</h2>
    <p>アメリカのフィラデルフィアでは、信号を外して、「全員がいったん止まる」交差点に変えたことがあります。調べた研究では、事故が約24%へりました（{a(U['phila'], '1997年の論文')}）。</p>
    <p>ただし、これは一方通行の道どうしが交わる場所の話です。大きな交差点で、同じことをしてもうまくいくとはいえません。</p>

    <h2>もし、車どうしが話しあえたら</h2>
    <p>すべての車が通信できれば、通る時間を先に予約して、止まらずにすれちがえるかもしれません。アメリカのMITなどの研究では、理論のうえで、信号の<b>最大2倍</b>の車を通せるとされています（{a(U['plos'], '2016年の論文')}）。</p>
    <p>まだ研究の中の話です。歩く人や自転車をどう守るかなど、決めることがたくさん残っています。</p>

    <h2>日本の信号機は、約20万基</h2>
    <p>日本には、2026年3月末で<b>20万5,749基</b>の信号機があります（{a(U['npa'], '警察庁')}）。これだけの数が、毎日ずっと順番を決めています。</p>
    <p>青や赤が何秒で変わるのかは、<a href="../shingou-nanbyou/">信号機は何秒で変わる？</a>で見られます。信号のいらない丸い交差点は、<a href="../kousaten-roundabout/">ラウンドアバウトのページ</a>でためせます。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>交差点は1つだけ。となりの信号や、遠くの渋滞は入れていません。</li>
      <li>直進が2車線、右折用が1車線の大きな交差点です。小さな道では、結果が変わります。</li>
      <li>信号は1まわり88秒。青30秒のあと、右折の矢印が7秒出ます。</li>
      <li>信号なしでは、全員がルールを守り、止まってから進みます。無理に入る車や、事故は出てきません。</li>
      <li>待ち時間は、止まらずに走れたときとの差です。歩く人は1時間に300人で計算しました。</li>
    </ul>
"""

REFS = [
    f"e-Gov法令検索「道路交通法」{a(U['law'])}",
    f"静岡県警察「信号機が消えているときの通行方法」{a(U['shizuoka'])}",
    f"長野県警察「信号機が滅灯したときの通行方法」{a(U['nagano'])}",
    f"警視庁「手信号」{a(U['hand'])}",
    f"JAF Mate「停電で信号が消えた交差点」{a(U['jaf'])}",
    f"警察庁「道路標識・信号機に関する統計」{a(U['npa'])}",
    f"Persaud ほか（1997）信号の撤去と事故の研究 {a(U['phila'])}",
    f"Tachet ほか（2016）予約式の交差点の研究 PLOS ONE {a(U['plos'])}",
]

STYLE = r"""
<style>
.sg-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:linear-gradient(100deg,#e9eefb,#eef0fa 55%,#fdf1ea);border:1.5px solid #c3cdea;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.sg-req b{color:#3a4f96;font-size:12.5px;white-space:nowrap}.sg-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.sg-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:8px 0 12px}.panel.sg{padding-top:14px}[hidden]{display:none!important}
#view3d.sg-st{height:min(78vh,680px);background:linear-gradient(170deg,#0c1430,#1a1f3f 60%,#3a2331);box-shadow:0 20px 44px rgba(12,18,48,.36)}#view3d.sg-st .load{color:#dfe6ff}
#sgCover{position:absolute;inset:0;z-index:6;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:linear-gradient(170deg,#0c1430,#1a1f3f 60%,#3a2331);color:#dfe6ff;font-weight:800;font-size:15px;transition:opacity .5s}#sgCover i{font-style:normal;font-size:44px;animation:sgB 1.1s ease-in-out infinite alternate}#sgCover.off{opacity:0;pointer-events:none}@keyframes sgB{to{transform:translateY(-8px)}}@media (prefers-reduced-motion:reduce){#sgCover i{animation:none}}
#sgHud{position:absolute;left:14px;top:12px;z-index:3;display:flex;align-items:stretch;color:#fff;background:rgba(9,14,34,.6);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:7px 6px 8px;pointer-events:none}#sgHud div{padding:0 12px;border-left:1px solid rgba(255,255,255,.16)}#sgHud div:first-child{border:0}#sgHud small{display:block;font-size:11.5px;font-weight:700;color:#b9c5ea;white-space:nowrap}#sgHud b{font-size:23px;line-height:1.2;font-weight:900;font-variant-numeric:tabular-nums}#sgHud em{font-style:normal;font-size:12px;font-weight:700;margin-left:2px}#view3d[data-m=none] #sgW{color:#ffb14a}
.sg-ic{position:absolute;right:58px;top:12px;z-index:3;display:flex;gap:6px}.sg-ic button{width:40px;height:40px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(9,14,34,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);cursor:pointer}
#sgPop{position:absolute;left:50%;bottom:92px;transform:translate(-50%,8px);z-index:3;width:max-content;max-width:92%;text-align:center;color:#fff;background:rgba(9,14,34,.68);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:16px;padding:8px 20px 10px;opacity:0;pointer-events:none;transition:opacity .4s,transform .4s}#sgPop.on{opacity:1;transform:translate(-50%,0)}#sgPop b{display:block;font-size:18px;font-weight:900;line-height:1.45}#sgPop span{font-size:13.5px;font-weight:600;line-height:1.6;display:block;color:#cdd8f8}#sgPop span:empty{display:none}
#sgAct{position:absolute;left:0;right:0;bottom:16px;z-index:3;display:flex;justify-content:center;gap:10px;pointer-events:none}#sgAct>*{pointer-events:auto}#sgMode{display:flex;gap:4px;padding:5px;background:rgba(9,14,34,.66);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-radius:20px}#sgMode button{border:0;border-radius:15px;font:inherit;font-weight:800;font-size:14px;color:#e6ecff;background:none;min-height:50px;padding:4px 14px;display:flex;align-items:center;gap:7px;cursor:pointer;white-space:nowrap}#sgMode i{font-style:normal;font-size:20px;line-height:1}#sgMode button.on{background:#fff;color:#1a2350;box-shadow:0 4px 14px rgba(0,0,0,.35)}
#sgGo{border:0;border-radius:20px;font:inherit;font-weight:900;font-size:15px;min-height:60px;padding:8px 20px;cursor:pointer;white-space:nowrap;color:#fff;background:linear-gradient(100deg,#ff7a4d,#ef4a5e 60%,#c93b86);box-shadow:0 8px 22px rgba(200,50,90,.45)}#sgGo:active,#sgMode button:active{transform:translateY(2px)}
#sgBar{position:absolute;left:0;bottom:0;height:5px;width:0;z-index:4;background:linear-gradient(90deg,#ffd06a,#ff7a4d,#e0487c);transition:width .8s}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.sg-row{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin-top:12px}.sg-gp{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.sg-gp>small{font-size:12px;font-weight:800;color:var(--ink-2);margin-right:2px}.sg-gp button{border:1.5px solid var(--line);background:#fff;border-radius:99px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink);min-height:44px;padding:5px 15px;cursor:pointer;white-space:nowrap}.sg-gp button.on{background:#26346e;border-color:#26346e;color:#fff}
.sg-sl{margin-top:14px}.sg-sl p{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin:0;font-weight:800;font-size:14px}.sg-sl p span:last-child{font-size:16px;color:#26346e;font-variant-numeric:tabular-nums}.sg-sl p em{font-style:normal;font-size:12px;font-weight:700;color:var(--ink-2);margin-left:8px}.sg-sl input{width:100%;height:36px;margin:2px 0 0;accent-color:#3450b8;touch-action:pan-y}
#sgLast{background:linear-gradient(110deg,#eef1fb,#fdf2ee);border-radius:14px;padding:11px 16px 12px;margin:14px 0 0;line-height:1.7;font-size:14.5px}#sgLast b{display:block;font-size:17px;color:#26346e}#sgLast p{margin:0}
.sg-ch{margin-top:16px;border:1.5px solid var(--line);border-radius:16px;padding:13px 14px 12px}.sg-ch h3{margin:0 0 2px;font-size:15.5px}.sg-ch>p{margin:0 0 6px;font-size:12.5px;color:var(--ink-2);line-height:1.6}#sgCh{min-height:232px}#sgCh svg{display:block;width:100%;height:auto}#sgCh text{font-size:12px;fill:#5a6272;font-weight:600}#sgCh .u{font-size:11.5px;font-weight:700}#sgCh .g{stroke:#e6e9f0}#sgCh .now{stroke:#26346e;stroke-width:1.5;stroke-dasharray:4 4}#sgCh polyline{fill:none;stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round;opacity:.55}#sgCh polyline.on{stroke-width:4.5;opacity:1}#sgCh circle{stroke:#fff;stroke-width:2}
#sgLg{list-style:none;margin:6px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:6px}#sgLg li{font-size:12.5px;font-weight:700;background:#f6f7fb;border-radius:10px;padding:7px 10px;line-height:1.4}#sgLg i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:-1px}#sgLg b{display:block;font-size:16px;font-variant-numeric:tabular-nums}#sgV{margin:9px 0 0!important;font-size:14px!important;font-weight:800;color:#26346e!important}
.sg-tw{overflow-x:auto}.sg-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.sg-tb th,.sg-tb td{border:1px solid var(--line);padding:8px 10px;text-align:left;white-space:nowrap}.sg-tb th{background:#e8ecf8}.article .seo-refs li{overflow-wrap:anywhere}
@media (max-width:820px){#sgAct{flex-direction:column-reverse;align-items:center;gap:7px;bottom:12px}#sgGo{min-height:46px;padding:6px 22px;border-radius:99px;font-size:14px}#sgPop{bottom:138px}}
@media (max-width:640px){#view3d.sg-st{height:min(74vh,590px);margin:0 -10px;width:calc(100% + 20px)}#sgHud{left:10px;top:10px;padding:5px 2px 6px}#sgHud div{padding:0 8px}#sgHud b{font-size:18px}#sgHud small{font-size:10.5px}#sgHud em{font-size:11px}.sg-ic{right:10px;top:104px;flex-direction:column}#sgMode{gap:1px;padding:4px;width:calc(100% - 16px)}#sgMode button{flex:1;flex-direction:column;gap:2px;font-size:12px;padding:6px 1px;min-height:54px;justify-content:center;letter-spacing:-.02em}#sgPop{bottom:134px;padding:7px 14px 8px}#sgPop b{font-size:16px}#sgPop span{font-size:12.5px}#sgLg{grid-template-columns:1fr 1fr}.sg-gp button{padding:5px 12px;font-size:13px}.sg-row{gap:10px}.sg-tb{font-size:12.5px}.sg-tb th,.sg-tb td{padding:8px 5px}}
</style>
"""

BODY = r"""
  <section class="panel sg">
    <div id="view3d" class="sg-st" role="img" aria-label="雨の夕方の大きな交差点の3D。ぬれた道に、信号と車のライトとビルの窓の明かりが映っている。ボタンを押すと、遠くから街の明かりが順に消えて、信号も消える">
      <div class="load">交差点のじゅんび中…</div>
      <div id="sgHud"><div><small>平均の待ち時間</small><b id="sgW">0</b><em id="sgWu">秒</em></div><div><small>1分に通った</small><b id="sgN">0</b><em>台</em></div><div><small>止まっている</small><b id="sgQ">0</b><em>台</em></div></div>
      <div class="sg-ic"><button type="button" id="sgShot" aria-label="写真を保存">📷</button><button type="button" id="sgSnd" aria-label="音を出す・消す">🔇</button></div>
      <div id="sgPop" aria-live="polite"></div>
      <div id="sgAct"><div id="sgMode" role="group" aria-label="交差点のやり方"></div><button type="button" id="sgGo">▶ 通しで見る</button></div>
      <div id="sgBar"></div>
    </div>

    <div class="sg-row">
      <div class="sg-gp" id="sgCam" role="group" aria-label="見る場所"><small>見る場所</small><button type="button" data-v="hero">街かど</button><button type="button" data-v="top">真上</button><button type="button" data-v="queue">車の列</button><button type="button" data-v="walk">横断歩道</button><button type="button" data-v="drive">運転席</button></div>
      <div class="sg-gp" id="sgWx" role="group" aria-label="天気と時間"><small>天気</small><button type="button" data-v="rain">雨の夕方</button><button type="button" data-v="night">夜</button><button type="button" data-v="day">昼</button></div>
      <div class="sg-gp"><small>時間</small><button type="button" id="sgX3" aria-pressed="false">4倍の速さ</button><button type="button" id="sgSkip">2分すすめる</button></div>
    </div>
    <div class="sg-sl"><p><span>通る車<em id="sgCarB"></em></span><span id="sgCarV"></span></p><input type="range" id="sgCar" min="200" max="4000" step="100" value="1600" aria-label="1時間に通る車の台数"></div>
    <div class="sg-sl"><p><span>歩く人</span><span id="sgPedV"></span></p><input type="range" id="sgPed" min="0" max="900" step="50" value="300" aria-label="1時間に横断歩道をわたる人の数"></div>
    <div id="sgLast"><b id="sgT"></b><p id="sgD"></p></div>

    <div class="sg-ch"><h3>車がふえると、待ち時間はどう変わる？</h3><p>同じ交差点を30分ずつ計算した、1台あたりの待ち時間。つまみを動かすと、点線が動きます。</p><div id="sgCh"></div><ul id="sgLg"></ul><p id="sgV"></p></div>
    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
"""


def build():
    # 共通の枠（頭・上の帯・下の帯）は、公開ずみのロケットのページと同じ作り
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import gen_rocket_mado as R
    for s, _, _ in REL: assert os.path.isfile(os.path.join(ROOT, "sims", s, "index.html")), f"関連リンクのページがありません: {s}"
    md = hashlib.md5()
    for f in ("view3d.js", "ui.js", "sim.js", "city.js", "cars.js", "light.js"): md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
    R.SLUG, R.NAME, R.CAT, R.REQ, R.TITLE, R.DESC, R.OG_T, R.OG_D, R.LEAD, R.NOTE = SLUG, NAME, CAT, REQ, TITLE, DESC, OG_T, OG_D, LEAD, NOTE
    R.FAQ, R.REL, R.ARTICLE, R.REFS, R.STYLE, R.BODY, R.STOPS, R.TIMES = FAQ, REL, ARTICLE, REFS, STYLE, BODY, [], []
    real = io.open
    class IO:   # もとの版番号の計算（ロケットの部品名）をよける
        def __getattr__(s, k): return getattr(io, k)
        def open(s, p, *a, **k): return real(p if os.path.isfile(p) else os.path.join(ROOT, "sims", SLUG, "view3d.js"), *a, **k)
    R.io = IO(); h = R.build()
    h = re.sub(r'<script type="module" src="view3d\.js\?v=\w+"></script>', f'<script type="module" src="ui.js?v={ver}"></script>', h)
    h = h.replace("rm-req", "sg-req").replace('class="rm-note"', 'class="sg-note"')
    assert "rm-" not in h.replace("form-", ""), "ロケットの部品の名前が残っています"
    return h


if __name__ == "__main__":
    out = os.path.join(ROOT, "sims", SLUG, "index.html")
    h = build(); io.open(out, "w", encoding="utf-8", newline="\n").write(h)
    print("wrote", out, len(h))
