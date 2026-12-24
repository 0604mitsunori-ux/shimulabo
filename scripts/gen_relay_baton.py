# -*- coding: utf-8 -*-
"""「リレーのバトンパス 3D」（リクエスト dcbb568e98「リレー」）のページを書き出す。
   python -X utf8 scripts/gen_relay_baton.py  →  python -X utf8 scripts/_patch_fig3d.py relay-baton
   主役の3D = sims/relay-baton/view3d.js、解説の図 = sims/relay-baton/figs.js。走りと受け渡しの計算はこのページの window.RB だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "relay-baton"
NAME = "リレーのバトンパス 3D"
CAT = "スポーツ・体育"
REQ = "リレー"   # 読者のリクエスト（原文のまま）
TITLE = "リレーのバトンパス 3D｜目印（マーク）の足長で何秒変わる？止まって渡すと走りながら渡すを比べる｜シミュラボ"
DESC = ("リレーのバトンパスで、タイムはどれだけ変わる？3Dの走者を動かして、走り出す目印までの足長、走る速さ、渡し方を変えると、早すぎて届かない・ぴったり・おそくてつまるが見える無料シミュレーター。"
        "4人のタイムから、チームの予想タイムも計算できます。運動会・体育・4×100mリレーに。")
OG_T = "リレーのバトンパスで\n何秒変わる？"
OG_D = "同じ速さの4人でも、走りながら渡すと、止まって渡すより約4.7秒速い（小学6年生・50m×4の計算）。"
LEAD = "<b>同じ速さの4人でも、バトンの渡し方で約4〜5秒変わります</b>（このページの計算）。かぎは、次の人が走り出すタイミング。目印を動かして、ぴったりの場所をさがしてみましょう。"
NOTE = "走る速さと受け渡しは、下の「計算のしかた」の式で動いています。走る人の形・会場・足長は設定（めやす）で、バトンは少し大きく描いています。「真上」では、人も大きくしています。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    tr="https://www.jaaf.or.jp/pdf/about/rule/2026/15.pdf",
    j10="https://www.jstage.jst.go.jp/article/jissjhps/10/0/10_107/_article/-char/ja",
    j12="https://www.jstage.jst.go.jp/article/jissjhps/12/0/12_102/_article/-char/ja",
    jun="https://www.juntendo.ac.jp/assets/2008-M-531.pdf",
    es="https://www.jstage.jst.go.jp/article/jjpehss/advpub/0/advpub_15096/_article/-char/ja",
    mext="https://www.mext.go.jp/component/a_menu/education/micro_detail/__icsFiles/afieldfile/2019/03/18/1387017_010.pdf",
)

FAQ = [
    ("バトンパスでタイムはどれくらい変わりますか？", "このページの計算では、同じ速さの小学6年生くらいの4人（1人50m）が走ると、止まって渡すチームは約36.8秒、走りながら渡すチームは約32.1秒で、差は約4.7秒です。1回のバトンパスで約1.6秒ずつ変わります。"),
    ("リレーのタイムが、4人のタイムの合計より速くなるのはなぜですか？", "2人目からは、もう走っている状態でバトンを受け取れるからです。1人で走るときは止まった所から加速しますが、リレーの2〜4走は、加速する時間の多くがバトンの時間に入りません。うでをのばして渡すぶん、2人の体のあいだのきょりも走らなくてすみます。"),
    ("走り出す目印（マーク）は何足長にすればいいですか？", "2人の速さで変わるので、決まった答えはありません。日本代表の練習では26.5〜32足長でした。このページの数字は計算のめやすなので、本番では、少しずつ動かして2人で合わせてください。届かなければ近づけ、つまるなら遠くします。"),
    ("テイクオーバーゾーンは何mですか？", "日本陸上競技連盟の競技規則（2026年）では、4×100mリレーは30mです。入口から20mの所が基準線で、その先が10mです。ゾーンの中かどうかは、体ではなくバトンの位置で決まります。学校の運動会では、長さやルールが学校ごとにちがいます。"),
    ("オーバーハンドパスとアンダーハンドパスは、どちらがいいですか？", "オーバーハンドは、うでを高くのばすので渡すきょりを長くとりやすい渡し方です。アンダーハンドは、低い位置で受け取るので走る形がくずれにくく、加速しやすいとされます。どちらが合うかは、チームで練習してくらべるのがよいでしょう。"),
    ("バトンを落としたら、どうなりますか？", "競技規則では、落とした人が拾って続けます。受け渡しのとちゅうで落としたときは渡す人、受け取り終わったあとなら受け取った人が拾います。運動会では、学校の決まりにしたがってください。"),
]

REL = [("track-start-3d", "🏟️", "トラックのスタート位置 3D"), ("court-ookisa-3d", "🏐", "コートの大きさ 3D"), ("run-pace", "🏃", "ランニング目標ペース計算"),
       ("vertical-jump", "⬆️", "垂直跳び 評価シミュレーター"), ("hone-kinniku", "💪", "ほねときん肉（うでの曲げのばし）"), ("hito-karada", "🫀", "人の体のつくりと働き"), ("trampoline-jump", "🤸", "トランポリン")]

ARTICLE = f"""
    <h2>バトンパスで、リレーは何秒変わる？（結論）</h2>
    <p>同じ速さの4人でも、<b>止まって渡すか、走りながら渡すかで約4〜5秒</b>変わります。理由はかんたんで、止まって受け取ると、そのたびに0から加速し直すからです。下の表は、このページの計算です。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>走る人（設定）</th><th>1人で走ると</th><th>止まって渡す</th><th>走りながら渡す</th><th>差</th></tr></thead><tbody id="rbTb"></tbody></table></div>
    <p class="note">「走りながら渡す」は、3回とも計算どおりにできたときの理想です。本番ではもう少しおそくなります。</p>
    <p>本物の大会でも、バトンパスの力ははっきり出ます。2024年の世界リレーに出た国の代表チームを調べた研究では、<b>4人の100mのタイムをたした数より、リレーのほうが平均で約1.8秒速く</b>、とても上手なチーム（上位5%）は約2.3秒と見積もられました（{a(U['j12'],'国立スポーツ科学センターなど 2024')}）。この秒数は「利得時間」とよばれます。</p>

    <h2>テイクオーバーゾーンは「速さをそろえる場所」</h2>
    <p id="rbA1">バトンは、決められたゾーンの中で渡します。このゾーンは、休むための場所ではありません。<b>前の人の速さと、次の人の速さをそろえるための助走の場所</b>です。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>決まり</th><th>日本陸上競技連盟の競技規則（{a(U['tr'],'2026年版 TR24')}）</th></tr></thead><tbody>
      <tr><td>4×100mのゾーン</td><td>30m。入口から20mが基準線、その先に10m</td></tr>
      <tr><td>4×400mのゾーン</td><td>20m。基準線の前後に10mずつ</td></tr>
      <tr><td>ゾーンの中かどうか</td><td><b>バトンの位置</b>で決まる。体の位置ではない。外で渡すと失格</td></tr>
      <tr><td>走り出す目印</td><td>自分のレーンに1か所だけ。50mm×400mmまでのテープ</td></tr>
      <tr><td>バトン</td><td>長さ280〜300mm、直径40mm（±2mm）、重さ50g以上のつつ</td></tr>
      <tr><td>落としたとき</td><td>落とした人が拾う。受け渡しのとちゅうなら、渡す人が拾う</td></tr>
    </tbody></table></div>
    <p>4×100mのゾーンは、むかしは20mで、2018年のルール改正で30mになりました（{a(U['j10'],'国立スポーツ科学センターなど 2022')}）。</p>
    <p><b>運動会や体育のリレーは、学校ごとにルールがちがいます。</b>ゾーンの長さ、トラックの大きさ、走るきょりは、先生に聞いてください。このページの「小学6年生」は、1周200mのトラックで1人50m、ゾーン20mという設定です。</p>

    <h2>「早すぎ」「ぴったり」「おそすぎ」のちがい</h2>
    <p id="rbA2">次の人は、前の人が目印をふんだら走り出します。目印が遠すぎると早く出すぎて<b>届かない</b>。近すぎると、まだおそいうちに追いつかれて<b>つまる</b>。どちらも、バトンの速さが落ちます。</p>
    <p>日本代表の練習を調べた研究にも、同じことが出てきます。すぐ追いついた回は、前の人が大きく速さを落とし、40mを進む時間がいちばん長くなりました。次の人がにげすぎた回は、とちゅうで加速をゆるめたため、受け取ったあとの速さがいちばん低くなりました（{a(U['j10'],'2022年の論文')}）。</p>
    <ul>
      <li>目印までのきょり：<b>26.5〜32足長</b>（自分のくつで何足ぶんか）</li>
      <li>受け取った場所：ゾーンの入口から<b>平均17.7m</b>（12.3〜23.7m）</li>
      <li>そのときの2人のあいだ：<b>平均1.2m</b>（0.9〜1.5m）</li>
      <li>バトンが手から手へ移る時間：平均0.34秒</li>
    </ul>
    <p>このページの計算でいちばんよい目印は、「陸上の選手」で約42足長。本物の26.5〜32足長より遠くなります。体を前にたおして待つことや、足音を聞いて間合いを読むことを、計算に入れていないからです。<b>数字をそのまま使わず、練習で合わせてください。</b></p>

    <h2>目印の合わせ方（練習の手順）</h2>
    <ol>
      <li>次の人が、ゾーンの入口から手前へ、自分の足で「かかととつま先」をくっつけて数え、目印をはる。</li>
      <li>前の人は、本番と同じ速さで走ってくる。次の人は、目印をふんだ瞬間に<b>思いきり</b>走り出す。</li>
      <li>届かなければ、目印を1〜2足長<b>近づける</b>。つまるなら<b>遠くする</b>。</li>
      <li>何回かやって、ゾーンの後ろのほうで、2人とも速いまま渡せる場所をさがす。</li>
    </ol>
    <p>小学5・6年生の体育では、1人40〜60mくらいのリレーで「テークオーバーゾーン内で、減速の少ないバトンの受渡しをすること」が例にあげられています。うまくいかないときは、「ハイ」の声をしっかりかけることや、<b>仲間どうしでスタートマークの位置を確かめる</b>ことがすすめられています（{a(U['mext'],'文部科学省 小学校学習指導要領解説 体育編')}）。</p>

    <h2>オーバーハンドとアンダーハンド</h2>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th></th><th>オーバーハンド</th><th>アンダーハンド</th></tr></thead><tbody>
      <tr><td>受け取る形</td><td>うでを後ろへ高くのばす</td><td>腰のあたりの低い位置で受ける</td></tr>
      <tr><td>うでで進めるきょり（男子のめやす）</td><td>約1.4m</td><td>約1m</td></tr>
      <tr><td>よい所</td><td>2人のあいだを長くとれる。渡す手の高さに受ける手が来るので渡しやすい</td><td>走る形がくずれにくく、なめらかに加速しやすい</td></tr>
      <tr><td>むずかしい所</td><td>うでを高く上げるので、走る形がくずれやすい</td><td>2人が近づくので、つまりやすい</td></tr>
    </tbody></table></div>
    <p class="note">きょりと、よい所・むずかしい所は、過去の研究をまとめた {a(U['jun'],'順天堂大学の修士論文（2008年度）')} の記述をもとにしました。「つまりやすい」は、きょりの差からの説明です。</p>
    <p>この「うでをのばして、走らなくてすむきょり」を<b>利得距離</b>といいます。3Dの計算では、0.6mから1.5mまで大きく変えても、効果は1回で約0.1秒。<b>走り出すタイミングのほうが、ずっと大きく効きます。</b>日本代表の男子チームは、加速をじゃましないように、2001年からアンダーハンドを使っています（{a(U['j10'],'2022年の論文')}）。3Dの計算では、うでの上げ方で加速が変わることは入れていません。</p>

    <h2>走る順番の考え方</h2>
    <p>「自分のチーム」で24通りの順番を計算すると、同じ4人なら順番だけの差は小さく、バトンパスのほうが大きいことが分かります。だから順番は、タイムよりも<b>とくいなこと</b>で決めるのも手です。下は考え方の例で、決まりではありません。</p>
    <ul>
      <li><b>1走</b>：止まった所から走り出すのは1人だけ。スタートがとくいな人。バトンは渡すだけ。</li>
      <li><b>2走・3走</b>：受け取って、渡す。バトンパスが2回あるので、ていねいにできる人。</li>
      <li><b>4走</b>：受け取るだけ。最後まであきらめずに走れる人。</li>
      <li><b>カーブと直線</b>：400mトラックの4×100mでは、1走と3走がおもにカーブ、2走と4走がおもに直線を走ります。200mトラックで1人100mなら、全員がカーブ1つと直線1つ分です。カーブでは、体を内がわへたおして走ります（3Dでも、速さとカーブの大きさから計算してかたむけています）。</li>
    </ul>

    <h2>外がわのレーンが、前からスタートするわけ</h2>
    <p id="rbA3">レーンが分かれているリレーでは、スタートの位置が階段のようにずれています。外がわのレーンほどカーブが大きく、<b>同じ1周でも長くなる</b>からです。</p>
    <p>競技規則では、レーンの幅は1.22m。いちばん内がわのレーンは内がわのふちから30cm、ほかのレーンは線から20cm外を測ります（{a(U['tr'],'TR14')}）。ここから計算すると、1周で2レーンは1レーンより<b>約7.04m</b>、3レーンから先はとなりより<b>約7.67m</b>ずつ長くなります（2×π×1.22m）。くわしくは<a href="../track-start-3d/">トラックのスタート位置 3D</a>へ。</p>

    <h2>計算のしかた</h2>
    <p>走る速さは、短い距離走の研究でよく使われる形の式で表しました。はじめにぐんと加速し、だんだん一番速い速さに近づきます。</p>
    <p class="rb-eq">速さ ＝ いちばん速い速さ ×（1 − e<sup>−時間÷1.25秒</sup>）</p>
    <ul>
      <li><b>1.25秒</b>は、小学生の50m走の研究から決めました。6年生男子は平均8.89秒・最高の速さ6.52m/秒、女子は9.60秒・6.02m/秒（{a(U['es'],'篠原・前田 2016')}）。8.89−50÷6.52＝約1.22秒、9.60−50÷6.02＝約1.29秒で、そのあいだをとっています。</li>
      <li>この式に50mのタイムだけを入れると、最高の速さは6.57と6.01m/秒。研究の平均とほぼ同じになりました。</li>
      <li>次の人は、前の人が目印に来た瞬間に走り出し、2人のあいだが「利得距離」になったら0.3秒でバトンが移ります。</li>
      <li>追いつかれそうにないときは、ゾーンの半分をすぎた所から、次の人が速さをおさえて待ちます。</li>
      <li>「ロス」は、同じ2人でいちばんよい目印にしたときとの時間の差です。0.1秒以内を「ぴったり」としました（設定）。</li>
    </ul>

    <h2>このページで決めたこと（設定）</h2>
    <ul>
      <li>走る人の速さ：小学6年生は最高6.5m/秒（上の研究の平均に近い値）。中高生7.9m/秒、陸上の選手10.7m/秒は、めやすとして決めました。後半に少し速さが落ちる分も設定です。</li>
      <li>足長（くつの長さ）：小学6年生23cm、中高生26cm、陸上の選手29cm。</li>
      <li>利得距離：男子のめやす1.4mと1mを、身長に合わせてちぢめています。</li>
      <li>1周200mのトラックは、直線40m・レーンの幅1.05mの設定。3Dでは2番目のレーンを走らせ、レーンによる長さのちがいは計算に入れていません。</li>
      <li>合図への反応の時間、カーブでの減速、風、バトンの受けそこないは入れていません。そのため、上手なチームのタイムは、本物より速めに出ます。</li>
    </ul>
"""

REFS = [
    f"日本陸上競技連盟 競技規則 2026年版 第2部 トラック競技（TR14 トラックの計測、TR24 リレー競走）{a(U['tr'])}",
    f"松林武生ほか（2022）東京2020大会へ向けた4×100mリレーのバトンパス技術評価．Journal of High Performance Sport 10（足長・受け取った場所・利得距離・2人の速さの変化）{a(U['j10'])}",
    f"松林武生ほか（2024）陸上競技4×100mリレー日本代表チームの競技力分析：走力および利得時間からの検討．Journal of High Performance Sport 12（利得時間の平均 約1.8秒）{a(U['j12'])}",
    f"順天堂大学大学院 修士論文（2008年度）陸上競技4×100mリレーにおける走者の疾走速度について（利得距離のめやす・2つの渡し方の特徴）{a(U['jun'])}",
    f"篠原康男・前田正登（2016）疾走速度変化からみた小学生の50m走における局面構成．体育学研究 61（学年ごとの50mのタイムと最高の速さ）{a(U['es'])}",
    f"文部科学省 小学校学習指導要領（平成29年告示）解説 体育編（高学年 短距離走・リレー）{a(U['mext'])}",
]

STYLE = r"""
<style>
.rb-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6f3;border:1.5px solid #9fd0c4;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.rb-req b{color:#0b5a4c;font-size:12.5px;white-space:nowrap}.rb-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.rb-lead b{color:#8a3a00;background:linear-gradient(transparent 62%,#ffe08a 62%)}
.rb-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.rb{padding-top:14px}
.rb-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px}.rb-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:54px;padding:5px 3px;cursor:pointer;color:var(--ink)}.rb-tabs button i{display:block;font-style:normal;font-size:17px}.rb-tabs button.on{background:#8f2f1c;border-color:#8f2f1c;color:#fff;box-shadow:inset 0 -4px 0 #ffd23c}
.rb-who{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}.rb-who button{border:1.5px solid var(--line);background:#fff;border-radius:10px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.3;min-height:44px;padding:3px;cursor:pointer;color:var(--ink)}.rb-who small{display:block;font-size:11.5px;color:var(--ink-2);font-weight:700}.rb-who button.on{background:#fff4cf;border-color:#d99a00;box-shadow:0 0 0 2px #ffe08a}
#view3d.rb-st{aspect-ratio:16/9.2;border:0;border-radius:18px;background:linear-gradient(#5aa7d8 0,#cfe8f3 46%,#d9bd92 47%,#c89f6d);box-shadow:0 14px 34px rgba(90,60,30,.28)}
#view3d.rb-st .load{color:#4a2c10;font-weight:800;flex-direction:column;gap:14px;z-index:2}#view3d.rb-st .load::before{content:"";width:92px;height:14px;border-radius:7px;background:linear-gradient(90deg,#e5322d 0 16%,#fff2b0 16% 30%,#e5322d 30% 70%,#fff2b0 70% 84%,#e5322d 84%);transform:rotate(-24deg);box-shadow:0 26px 14px -10px rgba(60,30,0,.35)}
#view3d .lbl{z-index:2;background:rgba(28,24,20,.76);color:#fff;border-color:rgba(255,255,255,.25);border-radius:8px}#view3d .lbl.acc{background:#c3281f;border-color:#ffb3a8}
#rbHud{position:absolute;left:12px;top:10px;z-index:4;color:#fff;pointer-events:none;background:rgba(38,24,14,.66);border-radius:12px;padding:7px 12px 8px}
#rbBig{font-size:25px;font-weight:900;line-height:1.2;font-variant-numeric:tabular-nums}#rbBig small{font-size:15px;margin-left:2px}
#rbSub{font-size:13px;font-weight:700;margin-top:2px;line-height:1.5;font-variant-numeric:tabular-nums}
.rb-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#ffdc55,#f5b400);color:#3a2300;font:inherit;font-weight:900;font-size:15px;padding:9px 20px;min-height:46px;box-shadow:0 4px 0 #a87400,0 10px 18px rgba(60,30,0,.3);cursor:pointer;white-space:nowrap}.rb-go:active{transform:translate(-50%,3px);box-shadow:0 1px 0 #a87400}#view3d button{-webkit-tap-highlight-color:transparent}
.rb-tl{width:100%;height:34px;margin:4px 0 0;accent-color:#c3281f;touch-action:pan-y}
.rb-row{display:grid;grid-template-columns:1.35fr 1fr;gap:8px;margin-top:12px}.rb-sg{display:flex;border:1.5px solid var(--line);border-radius:11px;overflow:hidden;background:#fff}.rb-sg button{flex:1 1 0;border:0;border-left:1px solid var(--line);background:#fff;font:inherit;font-size:12.5px;font-weight:800;line-height:1.3;min-height:44px;padding:3px 2px;cursor:pointer;color:var(--ink)}.rb-sg button:first-child{border-left:0}.rb-sg button.on{background:#3b2a20;color:#fff}
.rb-msg{margin:10px 0 0;background:#fff8e6;border-left:5px solid #f0b400;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;font-weight:600}.rb-msg b{color:#9b2c12}
.rb-r{margin-top:12px}.rb-r .h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-weight:800;font-size:14.5px}.rb-r .h b{font-size:19px;color:#9b2c12;font-variant-numeric:tabular-nums;white-space:nowrap}.rb-r .h small{font-size:12px;margin-left:2px}.rb-r input[type=range]{display:block;width:100%;height:34px;margin:0;accent-color:#c3281f;touch-action:pan-y}
.rb-main{background:#fff5f8;border:2px solid #ffb3d2;border-radius:14px;padding:8px 13px 10px;margin-top:4px}.rb-main .h b{font-size:23px}.rb-main .h{align-items:center}#rbBand{display:block;width:100%;height:12px;border-radius:6px}.rb-ends{display:flex;justify-content:space-between;font-size:12px;font-weight:800;color:#7a4a5c;margin-top:4px}.rb-try{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:8px}.rb-try button,.rb-sort{border:1.5px solid #c3281f;background:#fff;color:#9b2c12;border-radius:10px;font:inherit;font-weight:800;font-size:13px;min-height:44px;padding:3px;cursor:pointer}.rb-try button:nth-child(2){background:#c3281f;color:#fff}
.rb-g2{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}.rb-lab{font-size:13.5px;font-weight:800;margin:10px 0 5px}
.rb-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}.rb-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.rb-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.rb-cards b{display:block;font-size:22px;line-height:1.3;color:#3b2a20;font-variant-numeric:tabular-nums}.rb-cards b small{display:inline;font-size:13px}.rb-cards small{display:block;font-size:12.5px;color:var(--ink);line-height:1.5;font-weight:700}.rb-cards .j1{border-color:#25a566;background:#effaf3}.rb-cards .j1 b{color:#14784a}.rb-cards .j0,.rb-cards .j2{border-color:#e9a08f;background:#fff4f1}.rb-cards .j0 b,.rb-cards .j2 b{color:#b5341f}
.rb-tip{margin:10px 0 0;font-size:14px;line-height:1.7;font-weight:600}
.rb-gr{margin-top:14px;border:1px solid var(--line);border-radius:14px;padding:9px 10px 6px;background:#fff}.rb-gr h3{margin:0 0 2px;font-size:13.5px;line-height:1.5}.rb-gr canvas{display:block;width:100%;height:190px}.rb-lg{font-size:12.5px;font-weight:700;color:var(--ink-2);display:flex;flex-wrap:wrap;align-items:center;gap:2px 4px}.rb-lg i{width:14px;height:8px;border-radius:3px;margin:0 2px 0 8px;display:inline-block}
.rb-t4{display:grid;gap:2px;margin-top:10px}.rb-t4>div{display:grid;grid-template-columns:44px 1fr 62px 44px;align-items:center;gap:8px}.rb-t4 em{font-style:normal;font-weight:900;color:#fff;border-radius:8px;text-align:center;font-size:13.5px;padding:5px 0}.rb-t4 input{width:100%;height:42px;margin:0;accent-color:#c3281f;touch-action:pan-y}.rb-t4 b{font-size:18px;text-align:right;font-variant-numeric:tabular-nums}.rb-t4 b small{font-size:11.5px}.rb-t4 button{border:1.5px solid var(--line);background:#fff;border-radius:10px;height:40px;font-size:14px;cursor:pointer;color:var(--ink)}
.rb-sort{width:100%;margin-top:8px}
.article #rbTb td{white-space:nowrap;padding-left:7px;padding-right:7px;font-size:14px}.rb-eq{background:#fff3d6;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.rb-st{aspect-ratio:1/1.12}#rbHud{left:8px;top:8px;padding:6px 10px 7px}#rbBig{font-size:19px}#rbSub{font-size:12px}.rb-go{left:calc(50% - 21px);font-size:14px;padding:8px 16px}.rb-tabs button{font-size:12.5px}.rb-row{grid-template-columns:1fr}.rb-g2{grid-template-columns:1fr}.rb-cards{gap:6px}.rb-cards div{padding:8px 8px}.rb-cards b{font-size:17.5px}.rb-cards small{font-size:11.5px}.rb-gr canvas{height:170px}.rb-sg button{font-size:12px}}
</style>
"""

BODY = r"""
  <section class="panel rb">
    <div class="rb-tabs" id="rbTabs" role="group" aria-label="見る場面">
      <button type="button" data-x="0"><i>👀</i>①見る</button><button type="button" data-x="1"><i>🎯</i>②変える</button><button type="button" data-x="2"><i>⚖️</i>③くらべる</button><button type="button" data-x="3"><i>🏃</i>④チーム</button>
    </div>
    <div class="rb-who" id="rbWho" role="group" aria-label="走る人">__WHO__</div>
    <div id="view3d" class="view3d rb-st" role="img" aria-label="トラックを走る4人のリレーの3D。前の走者が追いつき、次の走者へ走りながらバトンを渡す。目印の場所を変えると、届かない・ぴったり・つまるが変わる">
      <div class="load">走者がならんでいます…</div>
      <div id="rbHud"><div id="rbBig">リレー</div><div id="rbSub"></div></div>
      <button type="button" class="rb-go" id="rbGo">❚❚ とめる</button>
    </div>
    <input type="range" class="rb-tl" id="rbT" min="0" max="1" step="0.01" value="0" aria-label="時間を動かす">
    <div class="rb-main rb-r" id="rbP1m" hidden><div class="h"><label for="rbM">🎯 目印まで</label><b id="rbMv"></b></div><input type="range" id="rbM" min="4" max="50" step="0.5" value="17"><canvas id="rbBand" aria-hidden="true"></canvas><div class="rb-ends"><span>近い＝おそく出る</span><span>遠い＝早く出る</span></div><div class="rb-try"><button type="button" id="rbNear">近すぎ</button><button type="button" id="rbBest">ぴったり</button><button type="button" id="rbFar">遠すぎ</button></div></div>
    <p class="rb-msg" id="rbMsg" aria-live="polite"></p>

    <div id="rbP1" hidden>
      <div class="rb-cards"><div id="c1"><span>けっか</span><b></b><small></small></div><div id="c2"><span>1回のロス</span><b></b><small></small></div><div id="c3"><span>バトンがいちばんおそい時</span><b></b><small></small></div></div>
      <p class="rb-tip" id="rbTip"></p>
    </div>

    <div id="rbP2" hidden>
      <div class="rb-cards"><div id="k1"><span>走りながら渡す</span><b></b><small></small></div><div id="k2"><span>止まって渡す</span><b></b><small></small></div><div id="k3"><span>ゴールの差</span><b></b><small></small></div></div>
    </div>

    <div id="rbP3" hidden>
      <div class="rb-lab">4人の <span id="rbD">50</span>m のタイム（1人で走ったとき）</div>
      <div class="rb-t4">__T4__</div>
      <div class="rb-cards"><div id="q1"><span>たし算</span><b></b><small></small></div><div id="q2"><span>走りながら渡す（理想）</span><b></b><small></small></div><div id="q3"><span>止まって渡す</span><b></b><small></small></div></div>
      <p class="rb-tip" id="rbNote"></p>
      <button type="button" class="rb-sort" id="rbSort">いちばん速い順番をさがす（24通り）</button><p class="rb-tip" id="rbOrd" aria-live="polite"></p>
    </div>

    <div class="rb-row">
      <div class="rb-sg" id="rbCam" role="group" aria-label="カメラ"><button type="button" data-x="auto">おまかせ</button><button type="button" data-x="chase">追いかける</button><button type="button" data-x="side">横から</button><button type="button" data-x="top">真上</button></div>
      <div class="rb-sg" id="rbSpd" role="group" aria-label="速さ"><button type="button" data-x="0">渡す所だけ<br>ゆっくり</button><button type="button" data-x="1">ふつう</button><button type="button" data-x="2">ずっと<br>ゆっくり</button></div>
    </div>
    <div class="rb-gr"><h3 id="rbGt">バトンの速さのグラフ</h3><canvas id="rbG" role="img" aria-label="場所ごとの走る速さのグラフ。受け渡しの所でバトンの速さが落ちるようすが分かる"></canvas><div class="rb-lg" id="rbLg"></div></div>

    <div id="rbMore">
      <div class="rb-g2">
        <div class="rb-r"><div class="h"><label for="rbA">前の走者の速さ</label><b id="rbAv"></b></div><input type="range" id="rbA" min="4" max="8" step="0.1" value="6.3"></div>
        <div class="rb-r"><div class="h"><label for="rbB">次の走者のいちばん速い速さ</label><b id="rbBv"></b></div><input type="range" id="rbB" min="4" max="8" step="0.1" value="6.5"></div>
        <div><div class="rb-lab">次の走者の加速</div><div class="rb-sg" id="rbTau" role="group" aria-label="加速"><button type="button" data-x="1">すばやい</button><button type="button" data-x="1.25">ふつう</button><button type="button" data-x="1.6">ゆっくり</button></div></div>
        <div><div class="rb-lab">渡し方</div><div class="rb-sg" id="rbWay" role="group" aria-label="渡し方"><button type="button" data-x="0">オーバーハンド</button><button type="button" data-x="1">アンダーハンド</button></div></div>
        <div class="rb-r"><div class="h"><label for="rbL">うでをのばして渡すきょり（利得距離）</label><b id="rbLv"></b></div><input type="range" id="rbL" min="0.6" max="1.5" step="0.05" value="1.15"></div>
      </div>
    </div>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

WHO = [("小学6年生", "50m×4・200mトラック"), ("中高生", "100m×4・200mトラック"), ("陸上の選手", "100m×4・400mトラック")]
COL = ["#2f6fd0", "#e07b14", "#1f9d63", "#7a52c7"]

JS = r"""
// ================= 計算：4人の走りとバトンの受け渡し（0.01秒きざみ） =================
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const TAU = 1.25, TP = .3;   // 加速の時定数（秒）・バトンが手から手へ移る時間（秒）
// だれが走る？　V=いちばん速いときの速さ、U=次の人の所へ着くころの速さ、zone=[基準線の手前, 先]、foot=1足長(m)
const PRE = [
  { k: 'es', n: '小学6年生', s: '1人50m', D: 50, lap: 200, zone: [10, 10], V: 6.5, U: 6.3, foot: .23, h: 1.46, Mmax: 13, tr: [7, 13, 9] },
  { k: 'jh', n: '中高生', s: '1人100m', D: 100, lap: 200, zone: [20, 10], V: 7.9, U: 7.4, foot: .26, h: 1.63, Mmax: 16, tr: [11, 19, 14.2] },
  { k: 'at', n: '陸上の選手', s: '1人100m', D: 100, lap: 400, zone: [20, 10], V: 10.7, U: 10.2, foot: .29, h: 1.75, Mmax: 20, tr: [9.8, 15, 10.8] }];
const target = (r, d) => { const a = r.D * .5; return d < a ? r.V : lerp(r.V, r.U, Math.min(1, (d - a) / (r.D - a))); };   // 後半はVからUへ
function sim(o) {   // o = {R:[走者…], D, zone, M:[目印までの距離…], L:利得距離, mode:'run'|'stop', fly:[はじめの位置, 速さ], end:ゴール}
  const dt = .01, n = o.R.length, [za, zb] = o.zone, X = o.R.map((r, i) => ({ s: i ? o.D * i - (o.mode === 'stop' ? 0 : za) : (o.fly ? o.fly[0] : 0), v: i ? 0 : (o.fly ? o.fly[1] : 0), on: !i, out: false }));
  const S0 = X.map(x => x.s), ev = [], S = X.map(() => []), W = X.map(() => []), B = [], H = [], G = []; const g0 = Math.min(.75, o.L - .1); let h = 0, pass = -1, t = 0, e = { ease: false };
  for (let k = 0; k < 20000; k++) {
    const a = X[h], b = X[h + 1], gap = b ? b.s - a.s : 99, zS = o.D * (h + 1) - za, zE = o.D * (h + 1) + zb;
    if (k % 2 === 0) { X.forEach((x, i) => { S[i].push(x.s); W[i].push(x.v); }); const u = pass >= 0 ? clamp(pass / TP) : 0; B.push(pass >= 0 ? lerp(a.s, b.s, u) : a.s); G.push(pass >= 0 ? lerp(a.v, b.v, u) : a.v); H.push(h); }
    if (X[h].s >= o.end && h === n - 1) { t -= (X[h].s - o.end) / X[h].v; break; }
    let vb = null;
    if (b && o.mode !== 'stop') {
      if (!b.on && a.s >= b.s - Math.max(o.M[h], .9)) { b.on = true; e.t0 = t; }
      if (b.on && pass < 0) {   // 追いつけそうにない → ゾーンの半分をすぎたら、次の走者が速さをおさえる
        const end = zE - .8, ta = (end - o.L - a.s) / Math.max(.1, a.v); if (b.s > (zS + zE) / 2) { const need = ta > 0 ? (end - b.s) / ta : 99; if (b.v > need * 1.02 && gap > o.L) { vb = Math.max(0, Math.max(need, b.v - 5 * dt)); e.ease = true; } }
      }
    }
    if (b && pass < 0 && gap <= o.L && a.s + o.L * .5 >= zS) { pass = 0; e.t1 = t; e.s1 = b.s; e.gap = gap; e.vA = a.v; e.vB = b.v; e.zS = zS; }
    X.forEach((x, i) => {
      if (!x.on) return; const r = o.R[i]; let v = x.v + (target(r, x.s - S0[i]) - x.v) / r.tau * dt;
      if (i < h) v = Math.max(0, x.v - 2.6 * dt);
      if (i === h && b) { if (!b.on) v = Math.min(v, Math.sqrt(2 * 6 * Math.max(0, gap - g0)) + .25); if (gap < g0 && b.on) v = Math.min(v, b.v); else if (pass >= 0 && x.v > b.v) v = Math.max(b.v, x.v - 8 * dt); }
      if (i === h + 1 && vb !== null) v = vb; if (i === h + 1 && pass >= 0 && gap > o.L * 1.12) v = Math.min(v, a.v);
      x.s += (x.v + v) / 2 * dt; x.v = v;
    });
    t += dt;
    if (pass >= 0) { pass += dt; if (pass >= TP) { if (!b.on) b.on = true; e.t2 = t; e.s2 = b.s; ev.push(e); e = { ease: false }; pass = -1; h++; } }
  }
  return { T: t, dt: .02, n: B.length, S, W, B, G, H, ev, o };
}
const mk = (V, U, D) => ({ V, U, D, tau: TAU });
const ind = (r, D) => { let s = 0, v = 0, t = 0; while (s < D) { const w = v + (target(r, s) - v) / r.tau * .01; s += (v + w) * .005; v = w; t += .01; } return t - (s - D) / v; };   // 1人で走ったタイム
const fromTime = (T, p) => { let a = 2, b = 14; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; ind(mk(m, m * p.U / p.V, p.D), p.D) > T ? a = m : b = m; } return mk(a, a * p.U / p.V, p.D); };
// 1回だけの受け渡し：前の走者は速さ vA で来る。35m手前から、ゾーンの終わりの35m先まで
const one = (p, vA, rB, M, L, mode) => sim({ R: [mk(vA, vA, p.D), rB], D: 0, zone: p.zone, M: [M], L, mode, fly: [-p.zone[0] - 35, vA], end: p.zone[1] + 35 });
const memo = new Map();
function best(p, vA, rB, L) {   // いちばん速くなる目印の距離をさがす
  const k = [p.k, vA.toFixed(2), rB.V.toFixed(2), rB.U.toFixed(2), rB.tau, L.toFixed(2)].join(); if (memo.has(k)) return memo.get(k);
  let b = [99, 0], cv = []; for (let M = 1; M <= p.Mmax + .01; M += .5) { const T = one(p, vA, rB, M, L, 'run').T; cv.push([M, T]); if (T < b[0]) b = [T, M]; }
  const c = b[1]; for (let M = c - .45; M < c + .5; M += .05) { if (M < 1) continue; const T = one(p, vA, rB, M, L, 'run').T; if (T < b[0] - 1e-4) b = [T, M]; }
  const o = { T: b[0], M: b[1], cv }; memo.set(k, o); if (memo.size > 400) memo.clear(); return o;
}
const race = (p, R, L, mode, Ms) => sim({ R, D: p.D, zone: p.zone, M: Ms || [0, 1, 2].map(i => best(p, R[i].U, R[i + 1], L).M), L, mode, end: p.D * 4 });
const $ = id => document.getElementById(id);
const RB = window.RB = { tab: 0, pi: 0, way: 0, L: 1.15, M: 5, vA: 6.3, vB: 6.5, tau: TAU, tm: [], T: 0, Ta: 0, Tb: 1, play: true, spd: 0, cam: 'auto', ver: 0, ready: false, sim: null, sim2: null, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches, PRE, P: () => PRE[RB.pi], race, one, best, ind, fromTime, mk, sim };
const subs = []; RB.on = f => subs.push(f); RB.emit = e => subs.forEach(f => f(e));
const COL = ['#2f6fd0', '#e07b14', '#1f9d63', '#7a52c7'], f1 = x => x.toFixed(1), f2 = x => x.toFixed(2), df = (a, b) => (Math.round(a * 10) - Math.round(b * 10)) / 10, wayL = (p, w) => Math.round((w ? 1.0 : 1.4) * p.h / 1.75 * 20) / 20;
const rB = () => ({ ...mk(RB.vB, RB.vB * RB.P().U / RB.P().V, RB.P().D), tau: RB.tau }), team = () => { const p = RB.P(); return [0, 1, 2, 3].map(() => mk(p.V, p.U, p.D)); };
let R = {}, hold = 0, rate = 1, dragT = false, first = true;
function setP(i) { RB.pi = i; const p = PRE[i]; RB.vA = p.U; RB.vB = p.V; RB.tau = TAU; RB.way = RB.way > 1 ? 0 : RB.way; RB.L = wayL(p, RB.way); RB.M = Math.round(best(p, p.U, rB(), RB.L).M * .5 / p.foot) * p.foot; const [a, b, c] = p.tr, w = (b - a) * .07; RB.tm = [c, c - w, c + w * 1.3, c - w * 1.5].map(x => Math.round(x * 10) / 10); }
function calc(keep) {   // 計算し直して、見せる時間のはんいを決める
  const p = RB.P(); RB.sim2 = null; R = {};
  if (RB.tab === 1) { const b = best(p, RB.vA, rB(), RB.L), q = one(p, RB.vA, rB(), RB.M, RB.L, 'run'), st = one(p, RB.vA, rB(), 0, RB.L, 'stop'); RB.sim = q; const e = q.ev[0], loss = Math.max(0, q.T - b.T); R = { b, e, loss, st: st.T - q.T, min: Math.min(...q.G), judge: loss <= .1 ? 1 : e.ease ? 2 : 0 }; RB.Ta = Math.max(0, e.t0 - 1.3); RB.Tb = Math.min(q.T, e.t2 + 2.6); }
  else if (RB.tab === 2) { RB.sim = race(p, team(), RB.L, 'run'); RB.sim2 = race(p, team(), RB.L, 'stop'); R = { run: RB.sim.T, stop: RB.sim2.T }; RB.Ta = 0; RB.Tb = RB.sim2.T; }
  else { const t = RB.tab === 3 ? RB.tm.map(x => fromTime(x, p)) : team(); RB.sim = race(p, t, RB.L, 'run'); R = { run: RB.sim.T, sum: RB.tab === 3 ? RB.tm.reduce((a, b) => a + b, 0) : 4 * ind(t[0], p.D) }; if (RB.tab === 3) { R.stop = race(p, t, RB.L, 'stop').T; } RB.Ta = 0; RB.Tb = RB.sim.T; }
  if (!keep) { RB.T = RB.tab === 0 ? Math.max(0, RB.sim.ev[0].t1 - 3.4) : RB.tab === 1 ? RB.Ta : 0; RB.play = true; } RB.T = clamp(RB.T, RB.Ta, RB.Tb); hold = 0; RB.ver++; G.key = ''; panel(); draw();
}
// ---- 時間を進める（3Dが毎コマ呼ぶ） ----
RB.tick = dt => {
  if (RB.play && !dragT) {
    const e = RB.sim.ev.find(e => RB.T > e.t1 - .5 && RB.T < e.t2 + .35), n = RB.tab === 1; let g = RB.spd === 2 ? .25 : RB.spd === 1 ? 1 : e ? .2 : n ? .6 : 1.15; rate += (g - rate) * Math.min(1, dt * 7);
    if (RB.T >= RB.Tb) { hold += dt; if (hold > (n ? 1.4 : 3)) { RB.T = RB.Ta; hold = 0; } } else RB.T = Math.min(RB.Tb, RB.T + dt * rate);
  }
  draw();
};
// ---- グラフ：場所（よこ）× 速さ（たて） ----
const cv = $('rbG'), g = cv.getContext('2d'), G = { key: '' };
function graph() {
  const w = cv.clientWidth, h = cv.clientHeight, pr = Math.min(2, devicePixelRatio || 1); if (!w) return; const p = RB.P(), q = RB.sim, on = RB.tab === 1, x0 = on ? -p.zone[0] - 16 : 0, x1 = on ? p.zone[1] + 30 : p.D * 4, vm = Math.ceil(Math.max(p.V, RB.tab === 1 ? Math.max(RB.vA, RB.vB) : 0, ...(RB.tab === 3 ? q.o.R.map(r => r.V) : [0])) + .6), L = 34, B = 24, X = s => L + (s - x0) / (x1 - x0) * (w - L - 8), Y = v => h - B - v / vm * (h - B - 16);
  const key = [RB.ver, w, h].join(); if (G.key !== key) { G.key = key; const c = G.c = G.c || document.createElement('canvas'); c.width = w * pr; c.height = h * pr; const k = c.getContext('2d'); k.setTransform(pr, 0, 0, pr, 0, 0); k.fillStyle = '#fff'; k.fillRect(0, 0, w, h);
    (on ? [0] : [1, 2, 3].map(i => i * p.D)).forEach(z => { k.fillStyle = '#fff0b8'; k.fillRect(X(z - p.zone[0]), 14, X(z + p.zone[1]) - X(z - p.zone[0]), h - B - 14); }); k.fillStyle = '#7a5a00'; k.font = '700 11px sans-serif'; k.textAlign = 'center'; if (on) k.fillText('テイクオーバーゾーン', X((p.zone[1] - p.zone[0]) / 2), 11);
    k.strokeStyle = '#e3e8ec'; k.fillStyle = '#5a6672'; k.lineWidth = 1; k.textAlign = 'right'; for (let v = 0; v <= vm; v += 2) { k.beginPath(); k.moveTo(L, Y(v)); k.lineTo(w - 8, Y(v)); k.stroke(); k.fillText(v, L - 5, Y(v) + 4); } k.textAlign = 'center'; for (let s = 0; s <= (on ? p.zone[0] + p.zone[1] + 20 : x1); s += on ? 10 : p.D) { const x = X(on ? s - p.zone[0] : s); if (x > w - 14) { k.textAlign = 'right'; k.fillText(s + 'm', w - 4, h - 8); } else k.fillText(s + 'm', x, h - 8); }
    k.textAlign = 'left'; k.fillText('m/s', 4, 11);
    const line = (S, V, c, wd, a, b, al = 1, from = 0) => { k.beginPath(); let st = 0; for (let i = from; i < S.length; i++) { const s = S[i]; if (s < a || s > b) continue; st ? k.lineTo(X(s), Y(V[i])) : k.moveTo(X(s), Y(V[i])); st = 1; } k.strokeStyle = c; k.lineWidth = wd; k.globalAlpha = al; k.lineJoin = 'round'; k.stroke(); k.globalAlpha = 1; };
    const bat = (q, c, wd) => line(q.B, q.G, c, wd, x0, x1); if (on) { line(q.S[0], q.W[0], COL[0], 2.5, x0, x1); line(q.S[1], q.W[1], COL[1], 2.5, x0, x1); } if (RB.sim2) bat(RB.sim2, '#7b8794', 3); bat(q, on ? '#e5322d' : RB.sim2 ? '#1f9d63' : '#e5322d', on ? 5 : 3.5);
    if (on) { const e = R.e; k.fillStyle = '#e5322d'; k.beginPath(); k.arc(X(e.s1), Y(e.vB), 6, 0, 7); k.fill(); k.strokeStyle = '#fff'; k.lineWidth = 2; k.stroke(); } }
  if (cv.width !== Math.round(w * pr)) { cv.width = Math.round(w * pr); cv.height = Math.round(h * pr); } g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(G.c, 0, 0); g.setTransform(pr, 0, 0, pr, 0, 0);
  const now = (q, c) => { const i = clamp(Math.round(RB.T / q.dt), 0, q.n - 1), s = q.B[i]; if (s < x0) return; g.strokeStyle = c; g.globalAlpha = .45; g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(s), 14); g.lineTo(X(s), h - B); g.stroke(); g.globalAlpha = 1; g.fillStyle = c; g.beginPath(); g.arc(X(s), Y(q.G[i]), 5.5, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke(); }; if (RB.sim2) now(RB.sim2, '#5b6672'); now(q, RB.sim2 ? '#14784a' : '#b51a16');
}
// 目印の場所と、ロスの大きさの帯
function band() { const c = $('rbBand'), p = RB.P(), b = R.b; if (!b || !c.clientWidth) return; const w = c.width = c.clientWidth * 2, h = c.height = 28, k = c.getContext('2d'), n = 90, pd = 16, cl = [[0, [37, 179, 107]], [.1, [120, 196, 90]], [.3, [255, 205, 60]], [.6, [245, 138, 31]], [1.1, [215, 38, 61]]]; const at = M => { const a = b.cv, i = clamp((M - 1) / .5, 0, a.length - 1.001), j = Math.floor(i); let t = lerp(a[j][1], a[j + 1][1], i - j); if (Math.abs(M - b.M) < .5) t = Math.min(t, lerp(b.T, t, Math.abs(M - b.M) / .5)); return t - b.T; }; for (let i = 0; i < n; i++) { const x = clamp(at(lerp(1, p.Mmax, i / (n - 1))), 0, 1.099); let j = 1; while (cl[j][0] < x) j++; const u = (x - cl[j - 1][0]) / (cl[j][0] - cl[j - 1][0]), q = cl[j - 1][1].map((v, z) => Math.round(lerp(v, cl[j][1][z], u))); k.fillStyle = `rgb(${q})`; k.fillRect(pd + i / n * (w - 2 * pd), 0, (w - 2 * pd) / n + 1, h); } }
// ---- 表示 ----
const last = {}, put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).innerHTML = t; } }, seg = (id, x) => [...$(id).children].forEach(b => { const on = b.dataset.x === String(x); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
const card = (id, b, s, c) => { const e = $(id); e.children[1].innerHTML = b; e.children[2].innerHTML = s; e.className = c || ''; };
const foot = () => Math.round(RB.M / RB.P().foot * 2) / 2, J = ['おそすぎ', 'ぴったり！', 'はやすぎ'];
function panel() {
  const t = RB.tab, p = RB.P(); seg('rbTabs', t); seg('rbWho', RB.pi); seg('rbCam', RB.cam); seg('rbSpd', RB.spd); for (let i = 1; i < 4; i++) $('rbP' + i).hidden = i !== t; $('rbMore').hidden = $('rbP1m').hidden = t !== 1; $('rbT').min = RB.Ta; $('rbT').max = RB.Tb;
  if (t === 1) {
    const v = $('rbM'); v.min = Math.ceil(1 / p.foot * 2) / 2; v.max = Math.floor(p.Mmax / p.foot); v.value = foot(); put('rbMv', foot() + '<small>足長</small>（約' + f1(RB.M) + 'm）'); const a = $('rbA'), b = $('rbB'); a.min = f1(p.V * .7); a.max = f1(p.V * 1.12); a.value = RB.vA; b.min = f1(p.V * .7); b.max = f1(p.V * 1.12); b.value = RB.vB; put('rbAv', f1(RB.vA) + '<small>m/秒</small>'); put('rbBv', f1(RB.vB) + '<small>m/秒</small>'); $('rbL').value = RB.L; put('rbLv', f2(RB.L) + '<small>m</small>'); seg('rbWay', RB.way); seg('rbTau', RB.tau); band();
    const o = R; card('c1', J[o.judge], o.judge === 1 ? '2人の速さが、よくそろいました' : o.judge ? '次の走者が、待つために速さをおとしました' : '次の走者が加速する前に、追いつきました', 'j' + o.judge); card('c2', '約' + f2(o.loss) + '<small>秒</small>', o.judge === 1 ? 'この2人では、ほぼいちばん速い形です' : '3回とも同じなら 約' + f1(o.loss * 3) + '秒'); card('c3', f1(o.min) + '<small>m/秒</small>', '前の走者の速さの ' + Math.round(o.min / RB.vA * 100) + '%');
    const bf = Math.round(o.b.M / p.foot * 2) / 2; put('rbTip', o.judge === 1 ? `受け取った所は、ゾーンの入口から<b>${f1(o.e.s1 - o.e.zS)}m</b>。止まって受け取るより<b>約${f1(o.st)}秒</b>速い計算です。` : o.judge ? `目印が<b>遠すぎ</b>ます。前の走者がまだ遠いのに走り出したので、うでをのばしても届きません。目印を近づけてみましょう（この計算では${bf}足長がいちばん）。` : `目印が<b>近すぎ</b>ます。受け取ったとき、次の走者はまだ ${f1(o.e.vB)}m/秒。目印を遠くして、もっと早く走り出してみましょう（この計算では${bf}足長がいちばん）。`);
  }
  if (t === 2) { const d = df(R.stop, R.run); card('k1', f1(R.run) + '<small>秒</small>', 'バトンの速さが、あまり落ちません', 'j1'); card('k2', f1(R.stop) + '<small>秒</small>', '受け取るたびに、0から走り出します', 'j0'); card('k3', f1(d) + '<small>秒</small>', '1回あたり 約' + f1(d / 3) + '秒'); }
  if (t === 3) { const lo = p.tr[0], hi = p.tr[1]; RB.tm.forEach((x, i) => { const e = $('rt' + i); if (document.activeElement !== e) { e.min = lo; e.max = hi; e.value = x; } put('rv' + i, f1(x) + '<small>秒</small>'); }); $('rbD').textContent = p.D; card('q1', f1(R.sum) + '<small>秒</small>', '4人のタイムをたしただけ'); card('q2', f1(R.run) + '<small>秒</small>', 'たし算より 約' + f1(df(R.sum, R.run)) + '秒 速い', 'j1'); card('q3', f1(R.stop) + '<small>秒</small>', 'たし算より 約' + f1(Math.abs(df(R.stop, R.sum))) + '秒 ' + (R.stop > R.sum ? 'おそい' : '速い'), 'j0'); put('rbOrd', ''); $('rbNote').innerHTML = p.D === 100 ? `世界大会に出たチームの「たし算より速くなった秒数」は、<b>平均 約1.8秒</b>。それくらいなら <b>約${f1(R.sum - 1.8)}秒</b>です。まん中の数字は、3回とも計算どおりにできたときの「理想」です。` : 'まん中の数字は、3回とも計算どおりにできたときの「理想」です。本番では、もう少し時間がかかります。'; }
  put('rbLg', t === 1 ? '<i style="background:#2f6fd0"></i>前の走者<i style="background:#e07b14"></i>次の走者<i style="background:#e5322d"></i>バトン' : t === 2 ? '<i style="background:#1f9d63"></i>走りながら渡す<i style="background:#7b8794"></i>止まって渡す' : '<i style="background:#e5322d"></i>バトンの速さ<i style="background:#ffdf73"></i>ゾーン');
  put('rbMsg', ['4人がバトンをつなぐリレーです。地面の色は<b>バトンの速さ</b>（緑＝速い、赤＝おそい）。黄色い所が、バトンを渡してよい<b>テイクオーバーゾーン</b>です。渡すとき、2人とも走っているのが見えますか？', '前の走者がピンクの<b>目印</b>をふんだら、次の走者が走り出します。目印を動かすと、<b>届かない・ぴったり・つまる</b>が変わります。', '同じ速さの4人どうしの2チーム。ちがうのは<b>バトンの渡し方だけ</b>です。どこで差がつくかを見てください。', '4人のタイムを入れると、バトンパスでどれだけ変わるかが分かります。▲で走る順番も入れかえられます。'][t]);
  $('rbGt').textContent = t === 1 ? '走る速さ（よこ＝ゾーンの入口から）' : 'バトンの速さ（よこ＝スタートから）';
}
let lastG = 0;
function draw() {
  const T = RB.T, q = RB.sim, t = RB.tab, i = clamp(Math.round(T / q.dt), 0, q.n - 1), v = q.G[i], e = q.ev.find(e => T > e.t1 - 2.2 && T < e.t2 + 1.4), n = q.ev.indexOf(e); if (!dragT) $('rbT').value = T; put('rbGo', RB.play ? '❚❚ とめる' : '▶ 動かす');
  if (t === 1) { put('rbBig', T >= R.e.t1 ? (R.judge === 1 ? 'ぴったり！' : R.judge ? 'はやすぎて、待った' : 'おそすぎて、つまった') : R.e.ease && T > R.e.t1 - 1.6 ? '届かない…' : T > R.e.t1 - 1 && T >= R.e.t0 + .5 ? '追いついてきた！' : T >= R.e.t0 ? '次の走者、スタート！' : '目印をふむのを待つ'); put('rbSub', 'バトンの速さ ' + f1(v) + 'm/秒' + (T >= R.e.t1 ? '<br>ロス 約' + f2(R.loss) + '秒' : '')); }
  else if (t === 2) { const s2 = RB.sim2.B[clamp(Math.round(T / .02), 0, RB.sim2.n - 1)], end = T >= R.run; let a = 0, b = q.n - 1; while (a < b) { const m = (a + b) >> 1; q.B[m] < s2 ? a = m + 1 : b = m; } const d = T >= R.stop - .01 ? R.stop - R.run : Math.max(0, T - a * .02); put('rbBig', d < .15 ? 'いっしょにスタート' : '差 ' + f1(d) + '<small>秒</small>'); put('rbSub', end ? '走りながら渡すチームが先にゴール' : f1(T) + '秒　' + (d < .15 ? '走る速さは同じ' : 'きょりで約' + Math.round(q.B[i] - s2) + 'm')); }
  else { put('rbBig', T >= RB.Tb ? 'ゴール！ ' + f1(R.run) + '<small>秒</small>' : e ? (T < e.t1 ? (n + 1) + '走 → ' + (n + 2) + '走' : T < e.t2 ? 'バトンパス！' : (n + 2) + '走へ 渡った') : (q.H[i] + 1) + '走が走っています'); put('rbSub', f1(T) + '秒　' + Math.round(Math.min(q.o.end, q.B[i])) + 'm<br>バトンの速さ ' + f1(v) + 'm/秒'); }
  graph();
}
// ---- 操作 ----
const pick = (id, f) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) f(b.dataset.x); });
RB.setTab = i => { RB.tab = i; calc(); }; RB.setWho = i => { setP(i); calc(); };
pick('rbTabs', x => RB.setTab(+x)); pick('rbWho', x => RB.setWho(+x)); pick('rbCam', x => { RB.cam = x; panel(); }); pick('rbSpd', x => { RB.spd = +x; panel(); });
pick('rbWay', x => { RB.way = +x; RB.L = wayL(RB.P(), RB.way); calc(); }); pick('rbTau', x => { RB.tau = +x; calc(); });
const sl = (id, f) => { $(id).addEventListener('input', e => { f(+e.target.value); calc(); }); }; sl('rbM', x => RB.M = x * RB.P().foot); sl('rbA', x => RB.vA = x); sl('rbB', x => RB.vB = x); sl('rbL', x => { RB.L = x; const p = RB.P(); RB.way = x === wayL(p, 0) ? 0 : x === wayL(p, 1) ? 1 : 2; });
$('rbBest').addEventListener('click', () => { const p = RB.P(); RB.M = Math.round(best(p, RB.vA, rB(), RB.L).M / p.foot * 2) / 2 * p.foot; calc(); }); $('rbNear').addEventListener('click', () => { const p = RB.P(); RB.M = Math.max(1, Math.round(best(p, RB.vA, rB(), RB.L).M * .4 / p.foot) * p.foot); calc(); }); $('rbFar').addEventListener('click', () => { const p = RB.P(); RB.M = Math.min(p.Mmax, Math.round(best(p, RB.vA, rB(), RB.L).M * 1.3 / p.foot) * p.foot); calc(); });
for (let i = 0; i < 4; i++) { sl('rt' + i, x => RB.tm[i] = x); if (i) $('up' + i).addEventListener('click', () => { [RB.tm[i], RB.tm[i - 1]] = [RB.tm[i - 1], RB.tm[i]]; if (document.activeElement) document.activeElement.blur(); calc(); }); }
RB.orders = tm => { const p = RB.P(), r = tm.map(x => fromTime(x, p)), m = {}, out = []; r.forEach((a, i) => r.forEach((b, j) => { if (i !== j) m[i + '' + j] = best(p, a.U, b, RB.L).M; })); const go = a => { if (a.length === 4) { out.push([race(p, a.map(i => r[i]), RB.L, 'run', [0, 1, 2].map(k => m[a[k] + '' + a[k + 1]])).T, a]); return; } for (let i = 0; i < 4; i++) if (!a.includes(i)) go([...a, i]); }; go([]); return out.sort((x, y) => x[0] - y[0]); };
$('rbSort').addEventListener('click', () => { const o = RB.orders(RB.tm), d = o[23][0] - o[0][0], best4 = o[0][1].map(i => RB.tm[i]); RB.tm = best4; if (document.activeElement) document.activeElement.blur(); calc(); put('rbOrd', `24通りの順番を全部計算しました。いちばん速い順番と、いちばんおそい順番の差は<b>約${f2(d)}秒</b>だけ。順番よりも、バトンパスのほうがずっと大きく変わります。`); });
$('rbT').addEventListener('input', e => { dragT = true; RB.play = false; RB.T = +e.target.value; hold = 0; draw(); }); $('rbT').addEventListener('change', () => { dragT = false; });
$('rbGo').addEventListener('click', () => { if (!RB.play && RB.T >= RB.Tb - .01) RB.T = RB.Ta; RB.play = !RB.play; draw(); });
// ---- 記事の表 ----
$('rbTb').innerHTML = PRE.map(p => { const r = [0, 1, 2, 3].map(() => mk(p.V, p.U, p.D)), L = wayL(p, 0), a = race(p, r, L, 'run').T, b = race(p, r, L, 'stop').T, c = 4 * ind(r[0], p.D); return `<tr><td>${p.n}<br>${p.D}m×4人</td><td>${f1(ind(r[0], p.D))}秒</td><td>${f1(b)}秒</td><td>${f1(a)}秒</td><td><b>約${f1(df(b, a))}秒</b></td></tr>`; }).join('');
const shareText = () => { const p = RB.P(); return RB.tab === 1 ? `【リレーのバトンパス 3D】目印${foot()}足長で走り出したら「${J[R.judge]}」。ロスは約${f2(R.loss)}秒だった。` : RB.tab === 3 ? `【リレーのバトンパス 3D】4人のタイムのたし算は${f1(R.sum)}秒。バトンパスがうまくいくと、計算では${f1(R.run)}秒！` : (() => { const r = team(), a = race(p, r, RB.L, 'run').T, b = race(p, r, RB.L, 'stop').T; return `【リレーのバトンパス 3D】同じ速さの4人でも、走りながら渡すと、止まって渡すより約${f1(df(b, a))}秒速い（${p.n}・${p.D}m×4の計算）。`; })(); };
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/relay-baton/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/relay-baton/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
addEventListener('resize', () => { G.key = ''; band(); graph(); });
window.__t = Object.assign(window.__t || {}, { RB, R: () => R });
setP(0); calc();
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
    who = "".join(f'<button type="button" data-x="{i}">{n}<small>{s}</small></button>' for i, (n, s) in enumerate(WHO))
    t4 = "".join(f'<div><em style="background:{COL[i]}">{i + 1}走</em><input type="range" id="rt{i}" min="7" max="13" step="0.1" value="9" aria-label="{i + 1}走のタイム"><b id="rv{i}"></b>' + (f'<button type="button" id="up{i}" aria-label="{i + 1}走を1つ前の順番にする">▲</button>' if i else "<span></span>") + "</div>" for i in range(4))
    body = BODY.replace("__WHO__", who).replace("__T4__", t4)
    js = JS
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
    <p class="rb-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead rb-lead">{LEAD}</p>
  </div>
{body}
  <p class="rb-note">{NOTE}</p>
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
