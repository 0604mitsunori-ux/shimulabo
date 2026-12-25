# -*- coding: utf-8 -*-
"""ロケットの窓から見える景色 3D のページを作る。 python -X utf8 scripts/gen_rocket_mado.py → そのあと scripts/_patch_fig3d.py rocket-mado"""
import hashlib, html as H, io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "rocket-mado"
NAME = "ロケットの窓から見える景色"
CAT = "ふしぎ・現象"
REQ = "ロケットで宇宙に出るとき見える景色"   # 読者のリクエスト（原文のまま）
TITLE = "ロケットの窓から見える景色 3D｜発射台から宇宙400kmまで、空が黒くなる瞬間を体験｜シミュラボ"
DESC = ("ロケットで宇宙に出るとき、窓の外はどう見える？発射台の朝から、雲、紺色の空、丸い地平線、宇宙の日の出までを丸い窓からながめる無料の3Dシミュレーター。"
        "高さ・出発の時刻・外からの見かたを切りかえられ、地平線までの距離や速さも出ます。")
OG_T = "ロケットの窓から\n宇宙に出てみた"
OG_D = "空が黒くなるのは何kmから？ 発射台から高さ400kmまで、窓の外の景色がどう変わるかを体験できます。"
LEAD = "ロケットの丸い窓から、発射台→雲→黒い空→宇宙までの景色をながめます。「発射！」を押すか、高さのスライダーを動かしてください。"
NOTE = ("高さ・距離・速さは、JAXAのロケットの飛行計画の数字をなめらかにつないだ<b>めやす</b>です（時間は早送り）。太陽の向き・地平線の丸み・空の色は計算で出しています。"
        "船・発射場・雲の形、海岸線と街明かりの細かい所は、このページのための設定（作り話・略図）です。")


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    h2b="https://www.jaxa.jp/countdown/h2bf3/pdf/h2bf3_presskit_j.pdf",
    kyokai="https://humans-in-space.jaxa.jp/faq/detail/000574.html",
    g="https://humans-in-space.jaxa.jp/faq/detail/000679.html",
    mujuryoku="https://humans-in-space.jaxa.jp/faq/detail/000685.html",
    iss="https://humans-in-space.jaxa.jp/faq/detail/000467.html",
    dark="https://www.nasa.gov/image-article/dark-sky-bright-sun/",
    faq="https://www.nasa.gov/wp-content/uploads/2017/05/569954main_astronaut20_faq.pdf",
    jma="https://www.jma.go.jp/jma/kishou/know/whitep/1-1-1.html",
    kids="https://www.kids.isas.jaxa.jp/faq/earth/ea01/000053.html",
    hz="https://sites.math.washington.edu/~conroy/m120-general/horizon.pdf",
    plane="https://www.aero.jaxa.jp/news/event/pdf/event140918/sympo09.pdf",
)

FAQ = [
    ("空は高さ何kmくらいで黒くなりますか？", "きっぱりした境目はありません。この計算では、10kmでこい青、20kmあたりで紺色、40〜60kmでほとんど黒に見えます。上に残っている空気が少なくなるほど、散らばる青い光もへるからです。"),
    ("昼なのに、宇宙の空が黒いのはなぜですか？", "太陽の光を散らす空気が、ほとんどないからです。地上では空気が青い光を散らして、空全体が光って見えます。宇宙では太陽そのものは明るいのに、まわりの空は黒いままです。"),
    ("地球が丸く見えるのは、どのくらいの高さからですか？", "飛行機の高さ（約10km）では、地平線は真横より約3度下で、丸みはほんのわずかです。100kmで約10度、400kmで約20度下に見え、丸みがはっきり分かります。"),
    ("本物のロケットでも、発射のときから窓の外が見えますか？", "見えない宇宙船もあります。先端のおおいが窓をかくしていて、上空でおおいが外れてから外が見える船があるからです。このページは、はじめから見える作り話の船で計算しています。"),
    ("エンジンが止まると、なぜ体がうくのですか？", "重力がなくなったからではありません。船も体も物も、同じように落ちつづけているので、床やいすに押しつけられなくなるからです。高さ400kmでも、重力は地上より約10%小さいだけです。"),
    ("宇宙に着くまで、どのくらいかかりますか？", "もとにしたJAXAのロケットの計画から計算すると、約3分で高さ100kmをこえ、約14分でエンジンが止まります。このページでは、約1分半に縮めています。"),
]

REL = [("rocket-uchiage", "🚀", "次のロケット打ち上げカウントダウン"), ("iss-doko", "🛰️", "ISSはいまどこ？"), ("chikyu-hiruyoru-3d", "🌗", "昼と夜の地球 3D"),
       ("yuyake-yohou", "🌇", "今日の夕焼け予報"), ("tsuki-kyori-3d", "🌕", "地球と月の本当の距離 3D"), ("solar-system", "🪐", "太陽系シミュレーター")]

STOPS = [(0, "🏝️", "発射台", "0km"), (2.5, "☁️", "雲", "2.5km"), (10, "✈️", "飛行機", "10km"), (50, "🌌", "空が黒い", "50km"), (100, "🚀", "ここが宇宙", "100km"), (400, "🛰️", "宇宙ｽﾃｰｼｮﾝ", "400km")]
TIMES = [("asa", "🌅", "朝", "日の出後"), ("hiru", "☀️", "昼", "正午ごろ"), ("yuu", "🌇", "夕方", "日の入り後"), ("yoru", "🌃", "夜", "夜明け前")]

ARTICLE = f"""
    <h2>空が黒くなるのは、上の空気がへるから</h2>
    <p>昼の空が青いのは、空気が太陽の光を散らすからです。青い光は、赤い光よりよく散らばります。空が光っているのは、<b>空気が光を散らして、こちらへ届けている</b>からです。</p>
    <p>高く上がると、自分より上に残る空気がへります。気象庁によると、気圧は<b>高さ15kmごとに約10分の1</b>になり、大気の約90%は15kmより下にあります（{a(U['jma'], '気象庁')}）。だから30kmまで上がると、上に残る空気は地上の約100分の1です。</p>
    <p>散らす空気がなければ、空は光りません。NASAも、宇宙ステーションの高さでは光を散らす空気が足りないので、太陽が出ていても空は暗い、と説明しています（{a(U['dark'], 'NASA')}）。</p>

    <h2>地平線までの距離は、式で出せる</h2>
    <p>高さが分かれば、地平線までの距離は計算できます。地球の中心・自分・地平線の3つの点で、直角三角形ができるからです。</p>
    <p class="rm-eq">地平線までの距離 ＝ √（高さ ×（地球の直径 ＋ 高さ））</p>
    <p>地球の半径を6,371kmとすると、次のようになります。式の作り方は{a(U['hz'], 'ワシントン大学の数学の資料')}と同じです。</p>
    <div class="rm-tw"><table class="rm-tb"><thead><tr><th>高さ</th><th>地平線まで</th><th>真横より下の角度</th></tr></thead><tbody>
    <tr><td>44m（発射台の窓）</td><td>約24km</td><td>0.2度</td></tr><tr><td>10km（飛行機）</td><td>約357km</td><td>3.2度</td></tr><tr><td>100km（宇宙の入り口）</td><td>約1,133km</td><td>10.1度</td></tr><tr><td>400km（宇宙ステーション）</td><td>約2,293km</td><td>19.8度</td></tr></tbody></table></div>
    <p>400kmでも、一度に見えるのは地球の表面の<b>約3%</b>だけです。丸い地球の全体が見えるのは、もっとずっと遠くからです。</p>

    <h2>窓の外は、こう変わる</h2>
    <p>このページの上がり方は、JAXAが公開した荷物運び用ロケット（H-IIBロケット3号機）の飛行計画の表をもとにしました（{a(U['h2b'], 'JAXA 解説資料')}）。</p>
    <div class="rm-tw"><table class="rm-tb"><thead><tr><th>発射から</th><th>高さ</th><th>速さ</th><th>できごと</th></tr></thead><tbody>
    <tr><td>0秒</td><td>0km</td><td>0.4km/秒</td><td>発射。0.4は地球の自転の速さ</td></tr><tr><td>1分54秒</td><td>53km</td><td>1.9km/秒</td><td>補助ロケットが燃え終わる</td></tr><tr><td>3分40秒</td><td>120km</td><td>2.9km/秒</td><td>先端のおおいを外す</td></tr><tr><td>5分47秒</td><td>184km</td><td>5.6km/秒</td><td>1段目のエンジンが止まる</td></tr><tr><td>14分20秒</td><td>289km</td><td>7.7km/秒</td><td>2段目のエンジンが止まる</td></tr></tbody></table></div>
    <ul>
      <li><b>約10km・飛行機の高さ：</b>JAXAの資料では、旅客機が飛ぶ高さの例は約12kmです（{a(U['plane'], 'JAXA')}）。雲の多くは、もう下に見えます。</li>
      <li><b>100km・宇宙の入り口：</b>国際航空連盟は100kmより上を宇宙と決めています。ただし空気は少しずつうすくなるので、自然の境目があるわけではありません（{a(U['kyokai'], 'JAXA')}）。</li>
      <li><b>約400km・国際宇宙ステーション：</b>約90分で地球を1周します（{a(U['iss'], 'JAXA')}）。だから日の出も、1日に約16回見られます。</li>
    </ul>

    <h2>本物の窓は、とちゅうまでふさがれていることもある</h2>
    <p>発射のときは、空気が強くぶつかり、先端が熱くなります。そこで先端をおおいで守る宇宙船があります。NASAは宇宙飛行士の体験として、<b>先端のおおいが外れると窓が現れ、光が入ってくる</b>と書いています（{a(U['faq'], 'NASA 宇宙飛行士FAQ')}）。</p>
    <p>このページの船は、はじめから外が見える作り話の船です。もとにしたロケットの計画では、おおいを外すのは高さ120km、発射から3分40秒の予定でした。</p>

    <h2>押しつけられる力と、うくわけ</h2>
    <p>エンジンが動いている間は、いすが体を押します。それを、いつもより重くなったように感じます。スペースシャトルでは、最大でふだんの約3倍でした。宇宙飛行士は、上を向いてねた姿勢ですわります（{a(U['g'], 'JAXA')}）。</p>
    <p>エンジンが止まると、いすは押してこなくなります。船も体も、同じように落ちつづけるので、物がうきます。高さ400kmでも、<b>重力は地上より約10%小さいだけ</b>です（{a(U['mujuryoku'], 'JAXA')}）。横にとても速く飛んでいるので、落ちても地面に当たらず、地球のまわりを回ります。</p>
    <p>マスコットのひもを見てください。ひもがピンとのびている間は、エンジンが押しています。たるんだら、無重力です。</p>

    <h2>時刻を変えると、見えるもの</h2>
    <ul>
      <li><b>朝：</b>低い太陽が、海と雲を横から照らします。</li>
      <li><b>昼：</b>空の色の変わり方が、いちばん分かりやすい時刻です。</li>
      <li><b>夕方：</b>日の入りの直後に出発します。高く上がると地平線が下がって見えるので、しずんだ太陽がもう一度出てきます。</li>
      <li><b>夜：</b>街明かりと星が見えます。宇宙に着くころ、地平線から日の出が始まります。</li>
    </ul>
    <p>太陽は、昼と夜の長さがほぼ同じ「春分の日」の位置で計算しています。</p>

    <h2>このページで決めたこと（めやす）</h2>
    <ul>
      <li>体に感じる重さ（最大3倍）とゆれの大きさは、公的な説明に近い強さになるように決めた設定です。</li>
      <li>船の傾きは、景色が見やすいように、本物より小さくしています。</li>
      <li>エンジンが止まる289kmから先の400kmは、「数時間後」として場面を切りかえています。</li>
      <li>空の色の名前は、大気の計算で出した明るさを、言葉に分けたものです。</li>
    </ul>
"""

REFS = [
    f"JAXA「H-IIBロケット3号機 解説資料」（飛行計画の表）{a(U['h2b'])}",
    f"JAXA「空と宇宙の境目はどこですか」{a(U['kyokai'])}",
    f"JAXA「打ち上げのとき、どのくらいのGがかかりますか」{a(U['g'])}",
    f"JAXA「宇宙ではなぜ無重力になるのですか」{a(U['mujuryoku'])}",
    f"JAXA「国際宇宙ステーションの高さと速さ」{a(U['iss'])}",
    f"JAXA 航空シンポジウム2014 発表資料（旅客機の巡航高度の例）{a(U['plane'])}",
    f"宇宙科学研究所キッズサイト「空気はどのくらいの高さまであるの」{a(U['kids'])}",
    f"気象庁「大気の構造と流れ」{a(U['jma'])}",
    f"NASA「Dark Sky, Bright Sun」（英語）{a(U['dark'])}",
    f"NASA「Astronaut FAQ」（英語・PDF）{a(U['faq'])}",
    f"University of Washington「How far away is the horizon?」（英語・PDF）{a(U['hz'])}",
]

STYLE = r"""
<style>
.rm-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eef3fb;border:1.5px solid #a9bfe0;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.rm-req b{color:#1b3f78;font-size:12.5px;white-space:nowrap}.rm-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.rm-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}.panel.rm{padding-top:14px}
#view3d.rm-st{height:min(74vh,640px);background:#0c0f15;box-shadow:0 14px 34px rgba(8,16,40,.32)}
#rmHud{position:absolute;left:12px;top:10px;z-index:3;color:#fff;pointer-events:none;background:rgba(8,12,20,.58);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-radius:14px;padding:7px 14px 8px;min-width:118px}
#rmHud .h{font-size:34px;font-weight:900;line-height:1.05;font-variant-numeric:tabular-nums;white-space:nowrap}#rmHud .h small{font-size:16px;margin-left:3px}#rmT{font-size:13px;font-weight:700;white-space:nowrap}#rmX{display:inline-block;margin-top:3px;font-size:11.5px;font-weight:800;background:#ffcf5a;color:#3a2600;border-radius:99px;padding:1px 9px}
#rmSnd{position:absolute;right:58px;top:10px;z-index:3;width:38px;height:38px;border:0;border-radius:50%;font-size:17px;color:#fff;background:rgba(10,16,28,.5);cursor:pointer}
#rmPop{position:absolute;left:50%;bottom:70px;transform:translate(-50%,8px);z-index:3;text-align:center;color:#fff;opacity:0;pointer-events:none;transition:opacity .45s,transform .45s;background:rgba(8,12,20,.66);border-radius:16px;padding:9px 20px 11px;max-width:86%}#rmPop.on{opacity:1;transform:translate(-50%,0)}#rmPop b{display:block;font-size:22px;font-weight:900;line-height:1.35;white-space:nowrap}#rmPop span{font-size:13.5px;font-weight:700}
#rmGo{position:absolute;left:50%;bottom:14px;transform:translateX(-50%);z-index:3;border:0;border-radius:999px;background:linear-gradient(#ff7a4d,#d8421f);color:#fff;font:inherit;font-weight:900;font-size:18px;padding:12px 30px;min-height:52px;box-shadow:0 5px 0 #8f2509,0 12px 22px rgba(0,0,0,.4);cursor:pointer;white-space:nowrap}#rmGo:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #8f2509}#rmGo[disabled]{opacity:.5}
#rmGo[data-m=f],#rmGo[data-m=p]{left:12px;transform:none;font-size:14px;padding:8px 16px;min-height:44px;background:rgba(10,16,28,.62);box-shadow:none}#rmGo[data-m=a]{font-size:15px;padding:9px 20px;min-height:46px}#rmGo.hey{animation:rmP 1.1s infinite alternate ease-in-out}@keyframes rmP{to{transform:translateX(-50%) scale(1.06)}}
#rmCam{position:absolute;right:12px;bottom:14px;z-index:3;display:flex;background:rgba(10,16,28,.6);border-radius:99px;padding:3px}#rmCam button{border:0;background:none;color:#fff;font:inherit;font-size:13px;font-weight:800;min-height:40px;padding:4px 13px;border-radius:99px;cursor:pointer;white-space:nowrap}#rmCam button.on{background:#fff;color:#16243c}
#view3d.og{position:fixed;inset:0;height:100vh!important;z-index:2147483000;border-radius:0;margin:0}#view3d.og>*:not(canvas){display:none!important}
.rm-sl{margin-top:14px}.rm-sl label{font-weight:800;font-size:14px}.rm-sl input{width:100%;height:36px;margin:0;accent-color:#d8421f;touch-action:pan-y}
#rmStops{display:grid;grid-template-columns:repeat(6,1fr);gap:5px}#rmStops button,#rmTime button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;color:var(--ink);cursor:pointer;padding:6px 2px;line-height:1.35;min-height:62px;font-size:13px;min-width:0}#rmStops small,#rmTime small{display:block;font-size:11.5px;font-weight:700;color:var(--ink-2)}#rmStops i,#rmTime i{font-style:normal;font-size:17px;display:block}#rmStops button.on,#rmTime button.on{background:#16315c;border-color:#16315c;color:#fff}#rmStops button.on small,#rmTime button.on small{color:#cfdcf2}
.rm-h{font-weight:800;font-size:14px;margin:14px 0 6px}#rmTime{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
#rmSay{margin:12px 0 0;background:#f1f5fb;border-left:5px solid #4f8fe0;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;min-height:70px;font-weight:600}#rmSay b{color:#1b3f78;margin-right:8px}
.rm-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:12px}.rm-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.rm-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2)}.rm-cards b{font-size:21px;line-height:1.35;font-variant-numeric:tabular-nums;color:#16315c;white-space:nowrap}.rm-cards em{font-style:normal;font-size:13px;font-weight:800;color:#16315c;margin-left:2px}.rm-cards small{display:block;font-size:11.5px;color:var(--ink-2);line-height:1.5;min-height:34px}.rm-cards i{display:block;height:7px;border-radius:9px;background:#e9e6de;margin-top:5px;overflow:hidden}#cGi::after{content:"";display:block;height:100%;width:var(--w,0%);background:linear-gradient(90deg,#f5c24b,#e2512f);transition:width .2s}#cS{font-size:17px!important}
.rm-eq{background:#eef3fb;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.rm-tw{overflow-x:auto}.rm-tb{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 14px}.rm-tb th,.rm-tb td{border:1px solid var(--line);padding:7px 9px;text-align:left}.rm-tb th{background:#eef3fb}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.rm-st{height:min(66vh,540px)}#rmHud{padding:6px 11px 7px;min-width:100px}#rmHud .h{font-size:27px}#rmT{font-size:12px}#rmPop{bottom:64px;width:max-content;max-width:94%;padding:7px 14px 9px}#rmPop b{font-size:17.5px}#rmPop span{font-size:12.5px}#rmGo{font-size:16.5px;padding:11px 24px;bottom:66px}#rmGo[data-m=f],#rmGo[data-m=p]{bottom:12px;left:10px;padding:8px 12px;font-size:13px}#rmGo[data-m=a]{bottom:66px}#rmCam{right:10px;bottom:12px}#rmCam button{padding:4px 11px;font-size:12.5px}#rmStops{grid-template-columns:repeat(3,1fr)}#rmStops button,#rmTime button{min-height:56px;font-size:12.5px}.rm-cards{grid-template-columns:1fr 1fr;gap:6px}.rm-tb{font-size:13px}.rm-tb th,.rm-tb td{padding:6px}}
@media (prefers-reduced-motion:reduce){#rmGo.hey{animation:none}}
</style>
"""

BODY = r"""
  <section class="panel rm">
    <div id="view3d" class="rm-st" role="img" aria-label="宇宙船の中から、丸い窓ごしに外を見る3D。高さを上げると、発射台、雲、紺色の空、黒い空と丸い地平線、地球へと景色が変わる。ひもでつるしたどんぐりのマスコットが、押しつけられる力と無重力を見せる">
      <div class="load">窓をふいています…</div>
      <div id="rmHud"><div class="h"><span id="rmH">0</span><small>km</small></div><div id="rmT">発射台の上</div><div id="rmX" hidden></div></div>
      <button type="button" id="rmSnd" aria-label="音を出す・消す">🔇</button>
      <div id="rmPop" aria-live="polite"></div>
      <button type="button" id="rmGo" class="hey" data-m="g" disabled>🚀 発射！</button>
      <div id="rmCam" role="group" aria-label="見る場所"><button type="button" data-c="auto" class="on" aria-pressed="true">おまかせ</button><button type="button" data-c="in" aria-pressed="false">窓</button><button type="button" data-c="out" aria-pressed="false">外</button></div>
    </div>

    <div class="rm-sl"><label for="rmR">📏 高さを変える</label><input type="range" id="rmR" min="0" max="1" step="0.001" value="0" aria-label="高さ（0〜400km）"></div>
    <div id="rmStops">__STOPS__</div>
    <p class="rm-h">🕐 出発の時刻</p>
    <div id="rmTime">__TIMES__</div>
    <p id="rmSay" aria-live="polite"></p>

    <div class="rm-cards">
      <div><span>窓の外の空の色</span><b id="cS">水色</b><i id="cSw" style="background:#7fb2e0;height:14px"></i><small id="cSs"></small></div>
      <div><span>地平線までの距離</span><b id="cZ">24</b><em>km</em><small id="cZs"></small></div>
      <div><span>速さ（自転の分もふくむ）</span><b id="cV">0.4</b><em>km/秒</em><small id="cVs"></small></div>
      <div><span>体に感じる重さ</span><b id="cG">1.0</b><em id="cGu">倍</em><i id="cGi"></i><small id="cGs"></small></div>
    </div>
    <p class="rm-note">👆 画面を指で動かすと、のぞく向きが変わります。マスコットや、うかんだこんぺいとうは、つつけます。</p>
    <div style="text-align:center;margin-top:16px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="actions"><button class="btn btn-x" id="shareBtn" type="button">𝕏 でシェア</button></div>
  </section>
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
    stops = "".join(f'<button type="button" data-h="{h}"><i>{e}</i>{t}<small>{k}</small></button>' for h, e, t, k in STOPS)
    times = "".join(f'<button type="button" data-k="{k}"{" class=on" if i == 0 else ""} aria-pressed="{"true" if i == 0 else "false"}"><i>{e}</i>{t}<small>{s}</small></button>' for i, (k, e, t, s) in enumerate(TIMES))
    body = BODY.replace("__STOPS__", stops).replace("__TIMES__", times)
    md = hashlib.md5()
    for f in ("view3d.js", "earth.js", "cabin.js", "ship.js", "flight.js"):
        md.update(io.open(os.path.join(ROOT, "sims", SLUG, f), "rb").read())
    ver = md.hexdigest()[:8]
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
<link rel="stylesheet" href="../../assets/cine/cine.css?v=1">
<link rel="modulepreload" href="../../assets/three/three.module.js">
<link rel="modulepreload" href="../../assets/cine/core.js">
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
    <p class="rm-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead">{esc(LEAD)}</p>
  </div>
{body}
  <p class="rm-note">{NOTE}</p>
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
