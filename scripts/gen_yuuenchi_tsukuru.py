# -*- coding: utf-8 -*-
"""「遊園地を作るシミュレーター 3D」（リクエスト）のページを書き出す。
   python -X utf8 scripts/gen_yuuenchi_tsukuru.py  →  python -X utf8 scripts/_patch_fig3d.py yuuenchi-tsukuru
   お金と待ち時間の設定 = scripts/gen_yuuenchi_cfg.py（本文の表も、ページの計算も、同じ値から作る）
   主役の3D = sims/yuuenchi-tsukuru/view3d.js ほか、解説の図 = figs.js"""
import html as H, io, json, os, hashlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_yuuenchi_cfg import KIND, G, LAND, LAND0, calc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "yuuenchi-tsukuru"
NAME = "遊園地を作るシミュレーター 3D"
CAT = "お金・時間"
REQ = "遊園地を自分で作ってみたい。博物館のシュミレーションみたいな感じで、結構立体感出して、ステージを広くしてほしい"   # 読者のリクエスト（原文のまま）
TITLE = "遊園地を作るシミュレーター 3D｜観覧車やジェットコースターを置いて、来る人・待ち時間・もうけが分かる｜シミュラボ"
DESC = ("湖のほとりの広い土地に、観覧車・ジェットコースター・メリーゴーラウンドなど13種類を置いて、自分の遊園地を作れる無料の3Dシミュレーター。"
        "お客さんが歩いて並び、夜はいっせいに明かりがともって花火も。入園料を変えると、来る人・待ち時間・もうけ・元が取れる年数がどう変わるかも計算できます。")
OG_T = "自分の遊園地を作る 3D\n夜は、ぜんぶの明かりがともる"
OG_D = "観覧車もコースターも、置いた場所で動きだす。来る人・待ち時間・もうけ・何年で元が取れるかまで計算。"
LEAD = "乗り物を選んで、土地をタップ。<b>置いたとたんに動きだし、お客さんが並びます</b>。「夜にする」も、ぜひ押してみてください。"
NOTE = "乗り物の値段・電気・係の人数・人気は、本当の値段ではなく<b>「設定（めやす）」</b>です。計算のしかたは下の解説にぜんぶ書きました。"
SALT = [("coaster", 9, 0), ("wheel", 3, 3), ("haunt", 0, 4, 1), ("flume", 1, 7), ("swing", 12, 6, 2), ("carousel", 11, 9), ("kart", 15, 7), ("fountain", 9, 7), ("food", 7, 6, 1), ("gift", 7, 8, 1), ("food", 7, 10, 1), ("gift", 8, 4), ("food", 5, 6, 2),
        ("flower", 7, 7), ("flower", 7, 9), ("bench", 13, 10), ("flower", 14, 10), ("tree", 13, 9), ("tree", 14, 9), ("tree", 0, 8), ("tree", 0, 10), ("tree", 0, 1), ("tree", 2, 1), ("tree", 8, 1), ("tree", 8, 2), ("tree", 0, -1), ("tree", 1, -1), ("tree", 3, -1), ("tree", 5, -1), ("tree", 9, -1), ("tree", 10, -1), ("tree", 13, -1), ("tree", 17, -1), ("tree", 19, -1), ("tree", 19, -3), ("tree", 0, -3),
        ("bench", 15, 6, 2), ("flower", 16, 6), ("bench", 17, 6, 2), ("tree", 18, 6), ("tree", 19, 6), ("tree", 0, 3), ("tree", 0, 7)]
ITEMS = [[t[0], t[1] + 3, t[2] + 6, t[3] if len(t) > 3 else 0] for t in SALT]
PATH = sorted({(j + 6) * 26 + i + 3 for i, j in [(i, 5) for i in range(3, 20)] + [(8, j) for j in range(5, 12)] + [(i, j) for i in (9, 10) for j in (5, 6, 9, 10, 11)] + [(11, j) for j in range(5, 9)] + [(i, 11) for i in range(1, 20)] + [(7, 4), (7, 3), (7, 2), (7, 1), (7, 0)]})
# 園の敷地と重なる道は、建てたときに消える（見本は重ならないように作ってある）
PRICE0 = 3000
KN = [k[0] for k in ITEMS]
R0 = calc(KN, len(PATH), PRICE0)


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'
def esc(s): return H.escape(s, quote=True)
def man(y): y = y / 1e4; return f"{y:,.0f}万円" if abs(y) >= 10 else f"{y:,.1f}万円"
def oku(m): return (f"{m / 1e4:.1f}".rstrip("0").rstrip(".") + "億円") if m >= 1e4 else f"{m:,.0f}万円"


U = dict(
    toku="https://www.e-stat.go.jp/stat-search/files?toukei=00550050",
    hyo="https://www.e-stat.go.jp/stat-search/file-download?statInfId=000028877997&fileKind=0",
    kok="https://www.mlit.go.jp/jutakukentiku/build/content/001614353.docx",
    hiro="https://www.city.hiroshima.lg.jp/business/kenchiku/1006011/1021558/1021578/1012086.html",
    kuma="https://www.pref.kumamoto.jp/soshiki/115/4506.html",
    chin="https://www.mhlw.go.jp/stf/newpage_75950.html",
    pot="https://openstax.org/books/college-physics-2e/pages/7-3-gravitational-potential-energy",
    sta="https://openstax.org/books/college-physics-2e/pages/9-3-stability",
)
yrs = lambda r: f"約{r['back']:.1f}年" if r["back"] else "取れない"
r2 = calc(KN + ["coaster"], len(PATH), PRICE0); rc = lambda r, k="coaster": [x for x in r["rides"] if x[0] == k][0]
one = calc(["carousel", "food", "tree", "tree", "bench"], 8)

FAQ = [
    ("遊園地を作るには、いくらかかりますか？", f"大きさと乗り物しだいです。このページの見本（乗り物7つ・店5けん）は、設定（めやす）の値段で約{oku(R0['yen'])}になります。本物の値段は、場所や機械でまったくちがうので、作る会社の見積もりで決まります。"),
    ("入園料は、高いほどもうかりますか？", "いいえ。高くすると1人からもらうお金はふえますが、来る人がへります。このページの計算では、園の人気に合った「ちょうどよい入園料」の近くで、もうけがいちばん大きくなります。"),
    ("待ち時間を短くするには、どうすればいいですか？", f"1時間に乗れる人数をふやします。見本の園でジェットコースターをもう1つ建てると、列が分かれて、待ち時間は約{rc(R0)[4]:.0f}分から約{rc(r2)[4]:.0f}分になります。人気の乗り物をほかにも作って、お客さんを散らすのも効き目があります。"),
    ("ジェットコースターは、なぜエンジンなしで走れるのですか？", "最初に高い所まで引き上げてもらうからです。高い所にあるものは、落ちるときに速さにかわる「たくわえ」を持っています。下りで速くなり、上りで遅くなることをくり返します。"),
    ("遊園地の安全は、だれが確かめているのですか？", "遊戯施設は法律にもとづく定期検査の対象で、資格のある人が検査し、毎年、役所へ報告します。レールや車輪の軸、体をおさえる装置などを、見る・さわる・たたいて音を聞く・はかる、といった方法で調べます。"),
    ("作った遊園地は保存されますか？", "はい。この端末のブラウザに自動で保存され、次に開いたときに続きから始められます。ブラウザのデータを消すと、園も消えます。写真はボタンで保存できます。"),
]
REL = [("hakubutsukan-tsukuru", "🏛️", "博物館を作る"), ("coaster-energy", "🎢", "ジェットコースターで学ぶエネルギー"), ("themepark-1day", "🎡", "テーマパーク1日の費用"),
       ("inshoku-keiei", "🍽️", "飲食店経営シミュレーター"), ("gakkou-tsukuru", "🏫", "自分だけの学校を作る"), ("machi-jikan", "⏳", "人生の「待ち時間」"), ("kakaku-matsu", "🍱", "松竹梅の法則")]

pt = "".join(f"<tr><td>{p:,}円</td><td>約{q['N']:,.0f}人</td><td>約{max(rc(q)[4], 1):.0f}分</td><td>{'−' if q['prof'] < 0 else ''}約{man(abs(q['prof']))}</td><td>{yrs(q)}</td></tr>" for p in (1000, 2000, 3000, 4000, 5000, 6000) for q in [calc(KN, len(PATH), p)])
kt = "".join(f"<tr><td>{k['n']}</td><td>{oku(k['yen'])}</td><td>{k.get('a', '−')}</td><td>{k['cap']}人</td><td>{k['cyc']:g}分</td><td>{k['cap'] * 60 / k['cyc']:.0f}人</td><td>{k['staff']}人</td><td>{k['kw']}kWh</td></tr>" for k in KIND.values() if "cap" in k)
kt2 = "".join(f"<tr><td>{k['n']}</td><td>{oku(k['yen'])}</td><td>{'人気 ' + str(k['a']) + '（3けんまで）' if 'a' in k else '見ばえ ' + str(k['c'])}</td><td>{str(k['staff']) + '人' if k['staff'] else '−'}</td></tr>" for k in KIND.values() if "cap" not in k)

ARTICLE = f"""
    <h2>遊園地を作るには、いくらかかる？（結論）</h2>
    <p>このページの見本（乗り物7つ・店5けん、広さ160m×128m）は、設定（めやす）の値段で計算すると、こうなります。</p>
    <div class="tbl-scroll"><table class="seo-table"><tbody>
      <tr><th>建てるお金</th><td>約{oku(R0['yen'])}</td></tr>
      <tr><th>1日に来る人（入園料{PRICE0:,}円）</th><td>約{R0['N']:,.0f}人</td></tr>
      <tr><th>1日のもうけ</th><td>約{man(R0['prof'])}</td></tr>
      <tr><th>元が取れるまで</th><td>{yrs(R0)}（1年に{G['days']}日開いた場合）</td></tr>
    </tbody></table></div>
    <p>いちばん大きいのは、はじめに建てるお金です。だから遊園地は、<b>毎日たくさんの人に来てもらって、何年もかけて取り返す</b>仕事になります。小さく作ればいいかというと、そうでもありません。メリーゴーラウンド1つと食べもの屋1けんだけの園は、門や事務の人の給料が重くて、毎日約{man(-one['prof'])}の赤字になります。</p>

    <h2>入園料を上げると、もうけはふえる？</h2>
    <p>少しならふえます。でも、<b>上げすぎると来る人がへって、もうけもへります</b>。見本の園で、入園料だけを変えた計算です。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>入園料</th><th>1日に来る人</th><th>コースターの待ち</th><th>1日のもうけ</th><th>元が取れるまで</th></tr></thead><tbody>{pt}</tbody></table></div>
    <p>安くすると人がふえますが、こんどは待ち時間がのびます。「安くて混む園」と「高くてすいている園」、どちらを作りたいかで答えが変わります。</p>

    <h2>待ち時間は、どうして決まる？</h2>
    <p id="ypA2">待ち時間を決めるのは、<b>1時間に乗れる人数</b>です。1回に乗れる人数が多いほど、1回が短いほど、列は早く進みます。</p>
    <p class="yp-eq">1時間に乗れる人数 ＝ 1回の定員 × 1時間にまわせる回数<br>コースター：24人 × 10回 ＝ <b>240人</b></p>
    <p id="ypA2b">乗りたい人がこの人数に近づくと、待ち時間は<b>急に</b>のびます。混みぐあい（乗りたい人 ÷ 乗れる人）が50%なら約6分。90%になると約30分です。同じ乗り物をもう1つ建てて45%ずつに分けると、約5分まで短くなります（このページの式で計算）。</p>
    <p>見本の園では、コースターに1時間で約{rc(R0)[1]}人が乗り、列は約{rc(R0)[5]}人、待ち時間は約{rc(R0)[4]:.0f}分です。もう1つ建てると、列が2つに分かれて約{rc(r2)[4]:.0f}分になります。</p>

    <h2>ジェットコースターは、エンジンなしでなぜ走る？</h2>
    <p id="ypA1">車両にエンジンはありません。はじめに鎖で高い所へ引き上げてもらい、あとは<b>下りで速く、上りで遅く</b>なりながら走ります。</p>
    <p class="yp-eq">速さ ＝ √（2 × 9.8 × 下りた高さ）<br>高さ20mから下りると 秒速19.8m ＝ <b>時速約71km</b></p>
    <p id="ypA1b">高さ10mの2つ目の山をこえるときは、時速約50km。上った分だけ、速さが高さにもどります。</p>
    <p>おもしろいことに、この速さは<b>重さに関係しません</b>。式の中で、重さが消えてしまうからです（まさつがない場合。{a(U['pot'],'OpenStax 物理の教科書')}の例題と同じ計算）。エンジンがないので、2つ目からの山は、1つ目より低く作ります。このページのコースターも、まさつと空気のじゃまを入れて、毎回この計算で走っています。</p>

    <h2>観覧車のゴンドラは、なぜいつも水平？</h2>
    <p id="ypA3">ゴンドラは輪に固定されているのではなく、<b>上の軸からぶら下がって</b>います。重さの中心が軸の下にあるので、かたむいても、もとの向きへもどります。</p>
    <p>ずれたときに、もとへもどす力がはたらくつり合いを「安定なつり合い」といいます（{a(U['sta'],'OpenStax 物理の教科書')}）。ふりこが、いつも真下で止まるのと同じです。</p>

    <h2>本物の遊園地の数字（国の統計）</h2>
    <p>国は、全国の遊園地・テーマパークの売上や入場者を調べています。2024年の合計です。</p>
    <div class="tbl-scroll"><table class="seo-table"><tbody>
      <tr><th>1年の売上</th><td>約8,926億円</td></tr>
      <tr><th>入場者</th><td>約7,339万人</td></tr>
      <tr><th>1人あたりの売上</th><td>約12,160円（計算）</td></tr>
      <tr><th>そのうち食堂・売店</th><td>約47%（計算）</td></tr>
      <tr><th>働く人</th><td>約5万1,800人（約77%はパートなど）</td></tr>
      <tr><th>いちばん人が来た月</th><td>8月（約740万人。1月の約1.5倍）</td></tr>
    </tbody></table></div>
    <p class="note">出典：経済産業省「特定サービス産業動態統計調査」（{a(U['toku'],'e-Stat')}、{a(U['hyo'],'表のファイル')}）。大きなテーマパークもふくむ、調査した事業所の合計です。1人あたりと割合は、このページで割り算しました。</p>
    <p>分かるのは、<b>売上の半分近くが、食べものとおみやげ</b>だということ。乗り物だけでなく、店の数もだいじです。そして月によって1.5倍も差があるので、すいている季節の工夫がいります。</p>

    <h2>計算のしかた（ぜんぶ見せます）</h2>
    <p>このページの数字は、次の順番で計算しています。値段・人気・係の人数などは、国の統計などでは確かめられなかったので、このページで決めた<b>設定（めやす）</b>です。本当の計画には使わず、「何を変えると、何が変わるか」を知るために使ってください。</p>
    <h3>1. 園の人気</h3>
    <p class="yp-eq">園の人気 ＝ 乗り物と店の人気の合計 ×（1 ＋ 0.3 × 見ばえ ÷（見ばえ ＋ {G['cHalf']}））</p>
    <p>同じ種類の2つ目からは、人気が半分だけふえます。花だん・木・噴水は「見ばえ」になり、最大で30%ふえます。</p>
    <h3>2. 来る人</h3>
    <p class="yp-eq">ちょうどよい入園料 ＝ 園の人気 × {G['kP']}円<br>来たい人 ＝ 園の人気 × {G['kN']} ×（2 − 入園料 ÷ ちょうどよい入園料）</p>
    <p>平均の待ち時間が{G['wait0']}分をこえると、その分だけ来る人がへります（× {G['waitK']} ÷（{G['waitK']} ＋ {G['wait0']}分をこえた分数））。</p>
    <h3>3. 待ち時間</h3>
    <p class="yp-eq">混みぐあい ＝ 1時間に乗りたい人 ÷ 1時間に乗れる人<br>待ち時間 ＝（1回の時間 ÷ 2）÷（1 − 混みぐあい）</p>
    <p>園は{G['hours']}時間開いていて、1人は{G['stay']}時間いると決めました。だから園の中には、いつも「来る人 × {G['stay']} ÷ {G['hours']}」人がいます。みんなが「{G['free']}分歩いたり食べたりする → 並ぶ → 乗る」をくり返すとして、つじつまが合う待ち時間をコンピューターがさがします。列の人数は「1分に乗る人 × 待ち時間」です。</p>
    <h3>4. もうけ</h3>
    <ul>
      <li><b>入るお金</b>：入園料（乗り放題つき）× 来る人 ＋ 食べもの（1人{G['foodN']}回・{G['foodY']}円）＋ おみやげ（1人{G['giftN']}回・{G['giftY']:,}円）。1けんの店が1時間に売れるのは、食べもの{G['foodCap']}回、おみやげ{G['giftCap']}回まで</li>
      <li><b>係の人</b>：（乗り物と店の係 ＋ {G['staff0']}人 ＋ 来る人100人につき2人）× {G['shift']}時間 × 時給</li>
      <li><b>電気</b>：（乗り物と店の電気 ＋ 園の明かり{G['lampKw']}kWh）× {G['hours']}時間 × {G['kwh']}円</li>
      <li><b>点検と修理</b>：建てたお金（土地をのぞく）の1年に{G['keep'] * 100:.0f}%</li>
      <li><b>仕入れ</b>：店の売上の{G['cogs'] * 100:.0f}%　<b>そのほか</b>（広告・保険・水道など）：売上の{G['other'] * 100:.0f}%</li>
    </ul>
    <p class="yp-eq">元が取れる年数 ＝ 建てるお金 ÷（1日のもうけ × 1年に開く日数）</p>
    <p>税金、借りたお金の利子、天気、建てかえのお金は入れていません。本当は、もっと長くかかります。</p>
    <h3>5. 設定の表</h3>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>乗り物</th><th>建てるお金</th><th>人気</th><th>定員</th><th>1回</th><th>1時間に乗れる</th><th>係</th><th>1時間の電気</th></tr></thead><tbody>{kt}</tbody></table></div>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>そのほか</th><th>建てるお金</th><th>効き目</th><th>係</th></tr></thead><tbody>{kt2}</tbody></table></div>
    <p class="note">ほかに、門と橋{oku(G['gate'])}、はじめの土地{oku(G['land0'])}、道1マス（8m×8m）{G['road']}万円。どれも設定です。</p>
    <p>係の人の時給には、法律で決まった下限「最低賃金」があります。2026年度の全国平均は<b>1,177円</b>（{a(U['chin'],'厚生労働省')}）。スライダーも、これより下には動きません。</p>

    <h2>安全は、点検と検査でまもる</h2>
    <p>楽しい遊園地のいちばん大事な仕事は、けがをさせないことです。観覧車やコースターなどの遊戯施設は、<b>毎年、資格のある人が検査して、役所へ報告する</b>決まりです（{a(U['hiro'],'広島市')}、{a(U['kuma'],'熊本県')}の説明）。調べることは、国の告示で細かく決まっています。</p>
    <ul>
      <li>レール、車輪の軸、ボルトなどを、<b>見る・さわる・たたいて音を聞く・はかる</b></li>
      <li>体をおさえる装置（安全バーなど）が、<b>確実に動いてロックされるか</b></li>
      <li>車輪の軸などは、目に見えないひびも専用の方法でさがす。ふだんの速さが時速40kmをこえるものは<b>1年以内ごと</b>、40km以下は3年以内ごと</li>
    </ul>
    <p class="note">出典：平成20年国土交通省告示第284号（{a(U['kok'],'国土交通省')}）。</p>
    <p>将来ほんとうに作りたい人は、「おもしろい乗り物」だけでなく、<b>毎日の点検をする人と時間とお金</b>も、はじめから計画に入れておきましょう。</p>

    <h2>上手に作る3つのコツ</h2>
    <ul>
      <li><b>人気の乗り物は、はなして置く</b>。同じ所にかたまると、道も列も混みます。3Dで人の流れを見てみましょう</li>
      <li><b>店は、列や出口の近くに</b>。1けんで売れる数には限りがあるので、人がふえたら店もふやします</li>
      <li><b>高い所に上がって、ながめる</b>。観覧車に「乗ってみる」と、園のすいている所がよく見えます</li>
    </ul>
"""

REFS = [
    f"経済産業省「特定サービス産業動態統計調査」遊園地・テーマパーク（2024年の売上8,926億1,800万円・入場者73,392,984人・従業者51,796人・月別の入場者。e-Statの一覧 {a(U['toku'])} ／ 表 {a(U['hyo'])}）",
    f"国土交通省「平成20年国土交通省告示第284号」（遊戯施設の定期検査の項目・方法・合否のめやす）{a(U['kok'])}",
    f"広島市「建築設備・昇降機等の定期報告」（遊戯施設の報告は毎年）{a(U['hiro'])}",
    f"熊本県「建築基準法に基づく定期報告」（検査をする人の資格・報告先）{a(U['kuma'])}",
    f"厚生労働省「令和8年度地域別最低賃金」（全国加重平均1,177円）{a(U['chin'])}",
    f"OpenStax, College Physics 2e, 7.3 Gravitational Potential Energy（コースターの速さの例題・重さが消えること）{a(U['pot'])}",
    f"OpenStax, College Physics 2e, 9.3 Stability（安定なつり合い）{a(U['sta'])}",
]

STYLE = r"""
<style>
.uc-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#eaf6f3;border:1.5px solid #9fd0c4;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}.uc-req b{color:#0b5a4c;font-size:12.5px;white-space:nowrap}.uc-req q{quotes:"「" "」";font-weight:700;color:var(--ink);font-size:14px}
[hidden]{display:none!important}
.yp{--r:#c8321f;--n:#142a4a;width:min(1240px,96vw);margin:0 0 0 calc(50% - min(620px,48vw));display:grid;grid-template-columns:minmax(0,1fr) 292px;gap:12px}
.yp-st{position:relative;min-width:0}#view3d{height:min(78vh,700px);scroll-margin-top:72px}#view3d.put .cine-cv{cursor:crosshair}
.yp button{font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.yp-g{border:0;border-radius:99px;background:rgba(12,20,36,.6);color:#fff;font-weight:800;font-size:13.5px;min-height:44px;padding:0 15px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);white-space:nowrap}.yp-g:hover{background:rgba(12,20,36,.82)}.yp-g[aria-pressed=true]{background:#fff;color:#142a4a}
.yp-top{position:absolute;left:12px;top:12px;z-index:3;display:flex;gap:7px}#ypNight{background:linear-gradient(120deg,#2b3f8f,#7a3f9d);font-size:15px;padding:0 19px;min-height:48px;box-shadow:0 6px 20px rgba(20,20,60,.4)}#ypNight::before{content:"";display:inline-block;width:15px;height:15px;border-radius:50%;box-shadow:inset -5px 2px 0 1px #ffe08a;margin-right:8px;vertical-align:-2px}#ypNight[aria-pressed=true]{background:linear-gradient(120deg,#ffb13d,#ff7a4d);color:#3a1600}#ypNight[aria-pressed=true]::before{background:#fff3c4;box-shadow:0 0 8px #fff}
.yp-bar{position:absolute;left:12px;right:12px;bottom:12px;z-index:3;display:flex;gap:7px;overflow-x:auto;scrollbar-width:none;border-radius:99px}.yp-bar::-webkit-scrollbar{display:none}
.yp-mode{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;width:max-content;max-width:calc(100% - 24px);background:rgba(12,20,36,.82);color:#fff;border-radius:18px;padding:10px 14px 12px;text-align:center;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}.yp-mode p{margin:0 0 8px;font-size:13.5px;line-height:1.5}.yp-mode p b{font-size:15px;color:#ffd977;margin-right:4px}.yp-mode div{display:flex;gap:7px;justify-content:center;flex-wrap:wrap}
.yp-b{border:0;border-radius:12px;background:rgba(255,255,255,.16);color:#fff;font-weight:800;font-size:14px;min-height:44px;padding:0 15px;white-space:nowrap}.yp-b.pri{background:#ffcf4a;color:#3a2400}
.yp-card{position:absolute;left:12px;bottom:12px;z-index:5;width:min(330px,calc(100% - 24px));background:rgba(255,255,255,.96);color:#1c2430;border-radius:18px;padding:13px 14px 14px;box-shadow:0 14px 40px rgba(8,16,40,.4)}.yp-card .hd{display:flex;align-items:center;gap:10px;font-size:17px}.yp-card .hd .yp-ic{width:64px;height:48px;border-radius:9px}.yp-card dl{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px;margin:9px 0}.yp-card dl div{display:flex;justify-content:space-between;align-items:baseline;gap:6px;border-bottom:1px solid #e3e8ee;padding:3px 0}.yp-card dt{font-size:11.5px;color:#5a6675;font-weight:700}.yp-card dd{margin:0;font-size:14px;font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}.yp-card .hot{color:#c8321f}.yp-card .ng{margin:0 0 8px;color:#c8321f;font-size:13px;font-weight:800}.yp-card .bs{display:flex;gap:6px;flex-wrap:wrap}.yp-card .yp-b{background:#e9eef4;color:#1c2430;font-size:13px;padding:0 11px;flex:1}.yp-card .yp-b.pri{background:#ffcf4a}.yp-card .yp-b.x{position:absolute;right:6px;top:6px;width:44px;background:none;font-size:22px;padding:0}
.yp-msg{position:absolute;left:50%;top:70px;transform:translate(-50%,-8px);z-index:6;width:max-content;max-width:calc(100% - 24px);background:rgba(255,255,255,.95);color:#1c2430;border-radius:14px;padding:9px 15px;font-size:14px;font-weight:700;line-height:1.55;opacity:0;pointer-events:none;transition:.3s;box-shadow:0 10px 26px rgba(8,16,40,.3);text-align:center}.yp-msg.on{opacity:1;transform:translate(-50%,0)}.yp-msg.bad{background:#c8321f;color:#fff}.yp-msg em{font-style:normal;color:#0b6b4a}.yp-msg em.dn{color:#c8321f}
.yp-hud{position:absolute;left:50%;top:14px;transform:translateX(-50%);z-index:4;display:flex;gap:8px;pointer-events:none}.yp-hud div{background:rgba(12,20,36,.66);color:#fff;border-radius:14px;padding:6px 14px;font-size:12px;font-weight:700;min-width:92px;text-align:center}.yp-hud small{display:block;opacity:.8;font-size:11px}.yp-hud b{font-size:25px;line-height:1.1;font-variant-numeric:tabular-nums;margin-right:2px}
.yp-shot{position:absolute;inset:0;z-index:9;background:rgba(8,14,28,.8);display:grid;place-content:center;justify-items:center;gap:12px;padding:16px;border-radius:18px}.yp-shot img{max-width:100%;max-height:52vh;border:6px solid #fff;border-radius:6px;box-shadow:0 20px 50px rgba(0,0,0,.5)}.yp-shot p{margin:0;color:#fff;font-size:13px}.yp-shot a{text-decoration:none;display:inline-flex;align-items:center}
.yp-ic{display:block;background:#cfe3ea url(items.webp?v=__IV__) calc(var(--n)*100%/12) 0/1300% 100%}
.yp-side{display:flex;flex-direction:column;gap:9px;height:min(78vh,700px);min-height:420px}.yp-side h2{font-size:14px;margin:0;color:var(--ink)}
.yp-l{flex:1;min-height:0;overflow-y:auto;display:grid;grid-template-columns:1fr 1fr;gap:8px;align-content:start;grid-auto-rows:max-content;padding:2px 4px 2px 2px;scrollbar-width:thin}
.yp-it{border:2px solid transparent;border-radius:14px;background:#fff;box-shadow:0 1px 0 var(--line),0 2px 10px rgba(20,40,70,.08);padding:0 0 7px;text-align:center;color:var(--ink);overflow:hidden;min-width:0;display:flex;flex-direction:column;justify-content:flex-start}.yp-it>*{width:100%}.yp-it .yp-ic{aspect-ratio:4/3;margin-bottom:5px}.yp-it b{display:block;font-size:12.5px;line-height:1.3;padding:0 3px}.yp-it small{font-size:12px;font-weight:700;color:var(--ink-2)}.yp-it:hover{border-color:#9fc6d4}.yp-it.on{border-color:#e08a00;background:#fff6df}
.yp-tl{display:grid;grid-template-columns:1fr 1fr;gap:7px}.yp-tl button,.yp-ld button{border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font-weight:800;font-size:13.5px;min-height:46px;padding:4px 6px;line-height:1.3}.yp-tl button.on{background:#142a4a;color:#fff;border-color:#142a4a}
.yp-ld{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.yp-ld button{font-size:12px}.yp-ld button small{display:block;font-weight:700;color:var(--ink-2);font-size:11px}.yp-ld button:disabled{background:#e6f5f0;color:#0b5a4c;cursor:default}
.yp-p{margin-top:16px}.yp-k{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}.yp-k>div{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:10px 13px 11px;min-width:0}.yp-k span{display:block;font-size:12.5px;font-weight:700;color:var(--ink-2)}.yp-k b{display:block;font-size:25px;line-height:1.25;color:#142a4a;font-variant-numeric:tabular-nums;letter-spacing:-.01em}.yp-k small{font-size:12.5px;font-weight:700;color:var(--ink-2);display:block;min-height:1.5em}.yp-k small.up{color:#0b6b4a}.yp-k small.dn{color:#c8321f}.yp-k .red{color:#c8321f}
.yp-two{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:16px}.yp-two h3{font-size:15px;margin:0 0 6px}.yp-r{margin-top:10px}.yp-r label{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:14px}.yp-r label b{font-size:18px;color:#142a4a;font-variant-numeric:tabular-nums}.yp-r input{width:100%;height:38px;margin:0;accent-color:#c8321f;touch-action:pan-y}.yp-r p{margin:-3px 0 0;font-size:12.5px;color:var(--ink-2);line-height:1.5}
.yp-c{width:100%;height:auto;display:block;touch-action:pan-y;cursor:pointer}.yp-c text{font-size:12px;fill:#5a6675;font-weight:700}.yp-c .v{font-size:13px;fill:#1c2430;font-weight:800}
.yp-bars{display:grid;gap:5px;margin:0}.yp-bars div{display:grid;grid-template-columns:92px 1fr 82px;align-items:center;gap:8px;font-size:13px}.yp-bars dt{font-weight:700}.yp-bars dd{margin:0}.yp-bars i{display:block;height:13px;border-radius:0 4px 4px 0;background:#2a78d6;min-width:2px;transition:width .35s}.yp-bars .o i{background:#e0713a}.yp-bars b{font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.yp-q i{background:#2a78d6}.yp-q .hot i{background:#c8321f}.yp-q div{grid-template-columns:128px 1fr 74px}
.yp-tip{margin:14px 0 0;background:#fff6df;border-left:5px solid #e9a21c;border-radius:10px;padding:10px 14px;font-size:14.5px;line-height:1.75}.yp-n{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:10px 0 0}
.yp-nm{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px}.yp-nm label{font-weight:800;font-size:14px}.yp-nm input{font:inherit;font-size:16px;font-weight:700;border:1.5px solid var(--line);border-radius:12px;min-height:46px;padding:0 13px;width:12em;max-width:100%}.yp-nm button{border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink);font:inherit;font-weight:800;font-size:13.5px;min-height:46px;padding:0 14px;cursor:pointer}
.yp-eq{background:#eef3f8;border-radius:10px;padding:10px 14px;font-weight:700;text-align:center;line-height:1.9}.article h3{margin-top:1.4em}.article .seo-refs li{overflow-wrap:anywhere}
body.og{overflow:hidden}body.og #view3d{position:fixed!important;inset:0;z-index:99999;width:100vw!important;height:100vh!important;max-height:none!important;border-radius:0}body.og .yp-st{position:static}body.og .yp-st>:not(#view3d),body.og .cine-zoom,body.og .cine-l{display:none!important}
@media (max-width:900px){.yp{grid-template-columns:minmax(0,1fr)}.yp-side{height:auto;min-height:0}.yp-l{display:flex;overflow-x:auto;overflow-y:hidden;padding-bottom:8px;margin:0 -2vw;padding-left:2vw}.yp-it{flex:0 0 122px;padding-bottom:9px}.yp-it b{font-size:12.5px;letter-spacing:-.03em;padding:0;white-space:nowrap}.yp-it small{font-size:12.5px}#view3d{height:min(78vh,600px)}}
@media (max-width:640px){.yp-k{grid-template-columns:1fr 1fr}.yp-k b{font-size:21px}.yp-two{grid-template-columns:1fr;gap:16px}.yp-g{padding:0 13px;font-size:13px}#ypNight{font-size:14px;padding:0 15px}.yp-mode{left:12px;right:12px;width:auto;transform:none}.yp-bars div{grid-template-columns:78px 1fr 78px}.yp-q div{grid-template-columns:118px 1fr 66px}.yp-ld button{font-size:12.5px}.yp-msg{font-size:13px;left:12px;right:64px;width:auto;max-width:none;transform:translateY(-8px)}.yp-msg.on{transform:none}}
@media (prefers-reduced-motion:reduce){.yp-msg,.yp-bars i{transition:none}}
</style>
"""

BODY = r"""
  <section class="yp" aria-label="遊園地を作る">
    <div class="yp-st">
      <div id="view3d" class="cine" role="img" aria-label="湖のほとりの遊園地の3D。観覧車やジェットコースターが動き、お客さんが歩いている"><div class="load"><span id="ypLoad">遊園地の土地を用意しています…</span></div></div>
      <div class="yp-top"><button type="button" class="yp-g" id="ypNight" aria-pressed="false"><span>夜にする</span></button><button type="button" class="yp-g" id="ypFw" hidden>花火をあげる</button></div>
      <div class="yp-hud" id="ypHud" hidden></div>
      <div class="yp-msg" id="ypMsg" role="status"></div>
      <div class="yp-bar" id="ypBar"><button type="button" class="yp-g" data-cam="all">全体</button><button type="button" class="yp-g" data-cam="fly">空からぐるっと</button><button type="button" class="yp-g" data-cam="walk">園内を歩く</button><button type="button" class="yp-g" id="ypWait" aria-pressed="false">待ち時間</button><button type="button" class="yp-g" id="ypPic">写真をとる</button><button type="button" class="yp-g" id="ypSnd">音</button></div>
      <div class="yp-mode" id="ypMode" hidden></div>
      <div class="yp-card" id="ypCard" hidden></div>
      <div class="yp-shot" id="ypShot" hidden><img alt="作った遊園地の写真"><p>スマホは、画像を長おしでも保存できます</p><div><a class="yp-b pri" href="#">画像を保存</a> <button type="button" class="yp-b" onclick="this.closest('.yp-shot').hidden=true">閉じる</button></div></div>
    </div>
    <div class="yp-side">
      <h2>建てる物を選んで、土地をタップ</h2>
      <div class="yp-l">__LIST__</div>
      <div class="yp-tl"><button type="button" data-tool="road">道をひく</button><button type="button" data-tool="rub">道をけす</button></div>
      <div class="yp-ld" aria-label="土地を広げる">__LAND__</div>
    </div>
  </section>

  <section class="panel yp-p">
    <div class="yp-k">
      <div><span>1日に来る人</span><b id="kN">−</b><small id="dN"></small></div>
      <div><span>1日のもうけ</span><b id="kP">−</b><small id="dP"></small></div>
      <div><span>建てたお金</span><b id="kY">−</b><small id="dY"></small></div>
      <div><span>元が取れるまで</span><b id="kB">−</b><small id="dB"></small></div>
    </div>
    <div class="yp-two">
      <div>
        <h3>値段や時間を変えてみる</h3>
        <div class="yp-r"><label for="sP">入園料（乗り放題つき）<b id="vP"></b></label><input type="range" id="sP" min="0" max="8000" step="100"><p id="nP"></p></div>
        <div class="yp-r"><label for="sW">係の人の時給<b id="vW"></b></label><input type="range" id="sW" min="1180" max="2000" step="20"></div>
        <div class="yp-r"><label for="sD">1年に開く日数<b id="vD"></b></label><input type="range" id="sD" min="100" max="365" step="5"></div>
      </div>
      <div>
        <h3>入園料を変えると、1日のもうけはこう変わる</h3>
        <svg class="yp-c" id="ypC" viewBox="0 0 440 230" role="img" aria-label="よこが入園料、たてが1日のもうけの線のグラフ"></svg>
      </div>
    </div>
    <p class="yp-tip" id="ypTip"></p>
    <div class="yp-two">
      <div><h3>1日のお金の出入り</h3><dl class="yp-bars" id="ypM"></dl></div>
      <div><h3>乗り物ごとの待ち時間</h3><dl class="yp-bars yp-q" id="ypQ"></dl></div>
    </div>
    <p class="yp-n" id="ypV"></p>
    <div class="yp-nm"><label for="ypName">園の名前</label><input id="ypName" type="text" maxlength="10" autocomplete="off"><button type="button" id="ypSample">見本の園にもどす</button><button type="button" id="ypEmpty">空の土地から始める</button></div>
    <div class="share-row" style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px"><button type="button" class="btn btn-primary" id="shareBtn" style="width:auto">この園をシェアする</button><button type="button" class="btn" id="copyBtn" style="width:auto">文をコピー</button><span id="shareCount"></span></div>
  </section>
"""

JS = r"""
window.__err=null;addEventListener('error',e=>{window.__err=(window.__err||'')+(e.message||e)+' '});addEventListener('unhandledrejection',e=>{window.__err=(window.__err||'')+(e.reason&&(e.reason.stack||e.reason))+' ';const l=$('ypLoad');if(l&&!window.__ok)l.textContent='3Dを表示できない端末のようです。下の数字は、そのまま試せます'});
const KIND=__KIND__,G=__G__,LAND=__LANDJ__,SAMPLE=__SAMPLE__,KEY='yuuenchi-tsukuru-1',$=i=>document.getElementById(i);
const fresh=e=>({items:e?[]:SAMPLE.items.map(x=>x.slice()),path:e?[17*26+12,17*26+13]:SAMPLE.path.slice(),land:[],price:e?1000:SAMPLE.price,wage:G.wage,days:G.days,name:'シミュラボ遊園地'});
let S=fresh();try{const o=JSON.parse(localStorage.getItem(KEY)||'null');if(o&&Array.isArray(o.items)&&o.items.every(x=>KIND[x[0]]&&x.length===4)&&Array.isArray(o.path))S=Object.assign(fresh(),o)}catch(e){}
if(new URLSearchParams(location.search).has('og')||new URLSearchParams(location.search).has('new'))S=fresh();
const YP=window.YP={KIND,G,LAND,get S(){return S},lands:()=>[__LAND0__,...LAND.filter(l=>S.land.includes(l.id)).map(l=>l.r)]};
const num=n=>Math.round(n).toLocaleString('ja-JP'),man=YP.man=y=>{const m=y/1e4;return (m<0?'−':'')+(Math.abs(m)>=1e4?(Math.abs(m)/1e4).toFixed(1)+'億円':num(Math.abs(m))+'万円')},oku=YP.oku=m=>m>=1e4?(Math.round(m/1e3)/10).toFixed(1).replace(/\.0$/,'')+'億円':num(m)+'万円';YP.min=m=>{m=Math.max(1,Math.round(m));return m<60?m+'分':Math.floor(m/60)+'時間'+(m%60?m%60+'分':'')};
// ───── 計算（scripts/gen_yuuenchi_cfg.py の calc と同じ） ─────
const calc=YP.calc=(o={})=>{const s=Object.assign({},S,o),it=s.items,cnt={};for(const [k] of it)cnt[k]=(cnt[k]||0)+1;let A=0,C=0,staff=0,kw=G.lampKw,land=G.land0+LAND.filter(l=>s.land.includes(l.id)).reduce((a,l)=>a+l.yen,0),bd=G.gate+s.path.length*G.road,food=0,gift=0;const seen={},R=[];
it.forEach(([k],i)=>{const q=KIND[k],m=seen[k]||0;seen[k]=m+1;bd+=q.yen;staff+=q.staff;kw+=q.kw;if(q.c){C+=q.c;return}if(q.cap)R.push({i,k,a:q.a*(1+G.dup*(cnt[k]-1))/cnt[k],mu:q.cap*60/q.cyc,cyc:q.cyc,r:q.ride});else if(m<3)A+=q.a;if(k==='food')food++;if(k==='gift')gift++});
const sa=R.reduce((a,r)=>a+r.a,0);A+=sa;const As=A*(1+G.cMax*C/(C+G.cHalf)),P0=G.kP*As,P=s.price,f=P0?Math.max(0,2-P/P0):0,Nw=sa?G.kN*As*f:0,W=(X,r)=>r.cyc/2/Math.max(1e-9,1-X*r.a/sa/r.mu);
const flow=n=>{if(!R.length||n<=0)return [0,0];let lo=0,hi=Math.min(...R.map(r=>r.mu*sa/r.a))*.9999;for(let i=0;i<50;i++){const X=(lo+hi)/2;let T=G.free;for(const r of R)T+=r.a/sa*(W(X,r)+r.r);if(X*T/60>n)hi=X;else lo=X}const X=(lo+hi)/2;return [X,R.reduce((a,r)=>a+r.a/sa*W(X,r),0)]};
let lo=0,hi=Nw,N=0;for(let i=0;i<40;i++){N=(lo+hi)/2;const w=flow(N*G.stay/G.hours)[1];if(N>Nw*G.waitK/(G.waitK+Math.max(0,w-G.wait0)))hi=N;else lo=N}const n=N*G.stay/G.hours,[X,w]=flow(n);for(const r of R){r.x=X*r.a/sa;r.w=X?W(X,r):0;r.q=r.x*r.w/60;r.rho=r.x/r.mu}
const fs=Math.min(N*G.foodN,food*G.foodCap*G.hours)*G.foodY,gs=Math.min(N*G.giftN,gift*G.giftCap*G.hours)*G.giftY,inE=N*P,inS=fs+gs,st=staff+G.staff0+N*G.staffK,cW=st*G.shift*s.wage,cE=kw*G.hours*G.kwh,cK=bd*1e4*G.keep/s.days,cG=inS*G.cogs,cO=(inE+inS)*G.other,prof=inE+inS-cW-cE-cK-cG-cO,yen=bd+land;
return {A,As,P0,P,N,n,X,w,rides:R,fs,gs,inE,inS,st,cW,cE,cK,cG,cO,prof,yen,back:prof>0?yen*1e4/(prof*s.days):Infinity,perFood:food?fs/food:0,perGift:gift?gs/gift:0,per:n?X*G.stay/n:0}};
// ───── 画面 ─────
const yr=b=>b===Infinity?'取れない':b>=100?'100年以上':'約'+b.toFixed(1)+'年',dl=(id,v,t,good=1)=>{const e=$(id);if(!v){e.textContent='';return}e.textContent=(v>0?'▲ ':'▼ ')+t;e.className=v*good>0?'up':'dn'};
let last=YP.last=calc(),base=last,bt=0;
const draw=()=>{const r=last;$('kN').textContent='約'+num(r.N)+'人';$('kP').textContent=(r.prof<0?'':'約')+man(r.prof);$('kP').className=r.prof<0?'red':'';$('kY').textContent='約'+oku(r.yen);$('kB').textContent=yr(r.back);$('kB').className=r.back===Infinity?'red':'';
$('vP').textContent=num(S.price)+'円';$('vW').textContent=num(S.wage)+'円';$('vD').textContent=S.days+'日';$('sP').value=S.price;$('sW').value=S.wage;$('sD').value=S.days;$('nP').textContent=r.P0?'この園に「ちょうどよい入園料」は 約'+num(Math.round(r.P0/100)*100)+'円（設定）':'乗り物を建てると、お客さんが来ます';
const M=[['入園料',r.inE,0],['店の売上',r.inS,0],['係の人',r.cW,1],['そのほか',r.cO,1],['仕入れ',r.cG,1],['点検・修理',r.cK,1],['電気',r.cE,1]],mx=Math.max(1,...M.map(m=>m[1]));$('ypM').innerHTML=M.map(([t,v,o])=>`<div class="${o?'o':''}"><dt>${o?'出 ':'入 '}${t}</dt><dd><i style="width:${v/mx*100}%"></i></dd><b>${man(v)}</b></div>`).join('');
const K={};for(const x of r.rides){const q=K[x.k]||=(K[x.k]={k:x.k,n:0,w:x.w});q.n++}const L=Object.values(K).sort((a,b)=>b.w-a.w),mw=Math.max(30,...L.map(x=>x.w));$('ypQ').innerHTML=L.map(x=>`<div class="${x.w>=30?'hot':''}"><dt>${KIND[x.k].n}${x.n>1?'×'+x.n:''}</dt><dd><i style="width:${Math.max(1,x.w/mw*100)}%"></i></dd><b>約${YP.min(x.w)}</b></div>`).join('')||'<p class="yp-n">まだ乗り物がありません</p>';
$('ypV').textContent=(r.N>=1?`お客さん1人あたりの売上は約${num((r.inE+r.inS)/r.N)}円、1日に乗れるのは1人平均 約${r.per.toFixed(1)}回。園の中には、いつも約${num(r.n)}人います`:'')+(YP.vis&&YP.vis<.95?`（3Dで見えている1人は、約${(1/YP.vis).toFixed(1)}人分）`:'')+(r.N>=1?'。':'');chart();tip()};
const chart=()=>{const r=last,s=$('ypC');if(!r.P0||!r.rides.length){s.innerHTML='<text x="220" y="115" text-anchor="middle">乗り物を建てると、グラフが出ます</text>';YP.pts=null;return}const mxP=Math.max(2000,Math.ceil(r.P0*2/1000)*1000),Q=[];for(let i=0;i<=24;i++){const p=mxP*i/24;Q.push([p,calc({price:p}).prof/1e4])}let hi=Math.max(...Q.map(q=>q[1]),10),lo=Math.min(...Q.map(q=>q[1]),0);const st=[5,10,20,50,100,200,500,1000,2000].find(v=>(hi-Math.max(lo,-hi))/v<=5)||5000;hi=Math.ceil(hi/st)*st;lo=Math.max(Math.floor(lo/st)*st,-Math.ceil(hi*.6/st)*st);const x=p=>58+p/mxP*366,y=v=>190-(Math.max(v,lo)-lo)/(hi-lo)*166;let h='';for(let v=lo;v<=hi+.1;v+=st)h+=`<line x1="58" x2="424" y1="${y(v)}" y2="${y(v)}" stroke="${Math.abs(v)<.1?'#8a96a5':'#e3e8ee'}"/><text x="52" y="${y(v)+4}" text-anchor="end">${v<0?'−':''}${num(Math.abs(v))}</text>`;const sp=mxP>8000?4000:mxP>4000?2000:1000;for(let p=0;p<=mxP;p+=sp)h+=`<text x="${x(p)}" y="208" text-anchor="middle">${num(p)}円</text>`;h+=`<text x="52" y="14" text-anchor="end">万円</text>`;h+=`<path d="M${Q.map(q=>x(q[0]).toFixed(1)+' '+y(q[1]).toFixed(1)).join('L')}" fill="none" stroke="#2a78d6" stroke-width="2.5" stroke-linejoin="round"/>`;const px=x(Math.min(S.price,mxP)),py=y(r.prof/1e4),L=px>300;h+=`<line x1="${px}" x2="${px}" y1="${py}" y2="190" stroke="#c8321f" stroke-dasharray="3 4"/><circle cx="${px}" cy="${py}" r="6.5" fill="#c8321f" stroke="#fff" stroke-width="2"/><text class="v" x="${px+(L?-11:11)}" y="${Math.max(20,py-11)}" text-anchor="${L?'end':'start'}">いま ${man(r.prof)}</text><g id="ypX"></g><text x="241" y="226" text-anchor="middle">入園料（タップでも変えられます）</text>`;s.innerHTML=h;YP.pts={x,y,mxP}};
const at=e=>{const b=$('ypC').getBoundingClientRect(),q=YP.pts;if(!q)return null;const p=((e.clientX-b.left)/b.width*440-58)/366*q.mxP;return Math.max(0,Math.min(8000,Math.round(p/100)*100))};$('ypC').addEventListener('pointermove',e=>{const p=at(e),g=$('ypX');if(p==null||!g||e.pointerType!=='mouse')return;const v=calc({price:p}).prof/1e4,X=YP.pts.x(p),Y=YP.pts.y(v),L=X>300;g.innerHTML=`<line x1="${X}" x2="${X}" y1="24" y2="190" stroke="#8a96a5"/><circle cx="${X}" cy="${Y}" r="4.5" fill="#2a78d6" stroke="#fff" stroke-width="2"/><text class="v" x="${X+(L?-9:9)}" y="36" text-anchor="${L?'end':'start'}">${num(p)}円 → ${man(v*1e4)}</text>`});$('ypC').addEventListener('pointerleave',()=>{const g=$('ypX');if(g)g.innerHTML=''});$('ypC').addEventListener('click',e=>{const p=at(e);if(p!=null){hold();S.price=p;YP.commit('入園料を'+num(p)+'円に')}});
const tip=()=>{const r=last,e=$('ypTip');if(!r.rides.length){e.innerHTML='まずは乗り物を1つ。<b>メリーゴーラウンド</b>や<b>ゴーカート</b>なら、安く始められます。';return}const b=r.rides.reduce((a,x)=>x.w>a.w?x:a),T=[];const c1=calc({items:[...S.items,[b.k,0,0,0]]}),w1=c1.rides.find(x=>x.k===b.k).w;T.push(`いちばん混むのは<b>${KIND[b.k].n}</b>（約${YP.min(b.w)}待ち）。もう1つ建てると、約${YP.min(w1)}待ちになります。`);const tr=(d,t)=>[d.prof-r.prof,t],O=[];for(const d of [-500,500])if(S.price+d>=0)O.push(tr(calc({price:S.price+d}),`入園料を${num(S.price+d)}円にする`));for(const k of ['food','gift'])O.push(tr(calc({items:[...S.items,[k,0,0,0]]}),`${KIND[k].n}をふやす`));O.sort((a,b)=>b[0]-a[0]);if(O[0][0]>2e4)T.push(`もうけをふやすなら、<b>${O[0][1]}</b>と、1日 約${man(O[0][0])}ふえる計算です。`);else if(r.prof>0)T.push('入園料と店の数は、ちょうどよいバランスです。');if(r.prof<0)T.push('いまは赤字です。乗り物をふやすか、値段を見直してみましょう。');e.innerHTML=T.join('')};
const hold=()=>{const n=performance.now();if(n-bt>1500)base=last;bt=n};
YP.commit=why=>{if(why)hold();last=YP.last=calc();YP.onChange&&YP.onChange(last);draw();const a=base,b=last,dN=Math.round(b.N)-Math.round(a.N),dP=Math.round((b.prof-a.prof)/1e4),dY=Math.round(b.yen-a.yen);dl('dN',dN,num(Math.abs(dN))+'人');dl('dP',dP,num(Math.abs(dP))+'万円');dl('dY',dY,oku(Math.abs(dY)),-1);if(isFinite(a.back)&&isFinite(b.back)&&Math.abs(a.back-b.back)>=.05)dl('dB',b.back-a.back,Math.abs(b.back-a.back).toFixed(1)+'年',-1);else $('dB').textContent='';
if(why&&YP.tell){const s=(v,u)=>`<em class="${v<0?'dn':''}">${v<0?'−':'＋'}${num(Math.abs(v))}${u}</em>`;YP.tell(why+(dN||dP?`<br>来る人 ${s(dN,'人')}　1日のもうけ ${s(dP,'万円')}`:''))}try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}};
for(const [id,k,t] of [['sP','price',v=>'入園料を'+num(v)+'円に'],['sW','wage',v=>'時給を'+num(v)+'円に'],['sD','days',v=>'1年に'+v+'日開く']])$(id).addEventListener('input',e=>{hold();S[k]=+e.target.value;YP.commit(t(S[k]))});
document.querySelectorAll('[data-land]').forEach(b=>b.addEventListener('click',()=>{const l=LAND.find(x=>x.id===b.dataset.land);if(S.land.includes(l.id))return;S.land.push(l.id);lands();YP.onLand&&YP.onLand(l);YP.commit(l.n+'を買った')}));
const lands=()=>document.querySelectorAll('[data-land]').forEach(b=>{b.disabled=S.land.includes(b.dataset.land)});
const nm=$('ypName');nm.value=S.name;nm.addEventListener('input',()=>{S.name=nm.value.trim()||'わたしの遊園地';YP.onName&&YP.onName(S.name);try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}});
const reset=e=>{if(!confirm(e?'いまの園を片づけて、空の土地から始めますか？':'いまの園を片づけて、見本の園にもどしますか？'))return;const n=S.name;S=fresh(e);S.name=n;lands();base=calc();last=YP.last=base;YP.onReset&&YP.onReset();YP.commit()};$('ypSample').onclick=()=>reset(0);$('ypEmpty').onclick=()=>reset(1);
const txt=()=>`わたしの遊園地「${S.name}」は、1日 約${num(last.N)}人が来る園になりました。元が取れるまで ${yr(last.back)}！ #シミュラボ`;$('copyBtn').onclick=async()=>{try{await navigator.clipboard.writeText(txt()+' https://shimulabo.com/sims/yuuenchi-tsukuru/');$('copyBtn').textContent='コピーしました'}catch(e){$('copyBtn').textContent='コピーできませんでした'}setTimeout(()=>$('copyBtn').textContent='文をコピー',1800)};$('shareBtn').addEventListener('click',()=>{const u='https://shimulabo.com/sims/yuuenchi-tsukuru/';if(navigator.share)navigator.share({text:txt(),url:u}).catch(()=>{});else window.open('https://twitter.com/intent/tweet?text='+encodeURIComponent(txt())+'&url='+encodeURIComponent(u),'_blank','noopener')});
lands();draw();YP.ready=draw;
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
    for i, k in enumerate(KIND): KIND[k]["x"] = i
    lst = "".join(f'<button type="button" class="yp-it" data-k="{k}"><i class="yp-ic" style="--n:{q["x"]}"></i><b>{q["n"]}</b><small>{oku(q["yen"])}</small></button>' for k, q in KIND.items())
    land = "".join(f'<button type="button" data-land="{l["id"]}">{l["n"]}<small>{oku(l["yen"])}</small></button>' for l in LAND)
    dn = dict(staff=0, kw=0)
    body = BODY.replace("__LIST__", lst).replace("__LAND__", land)
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    js = JS.replace("__KIND__", J(KIND)).replace("__G__", J(G)).replace("__LAND0__", J(LAND0)).replace("__LANDJ__", J(LAND)).replace("__SAMPLE__", J(dict(items=ITEMS, path=PATH, price=PRICE0)))
    iv = os.path.join(ROOT, "sims", SLUG, "items.webp"); iv = hashlib.md5(open(iv, "rb").read()).hexdigest()[:6] if os.path.isfile(iv) else "0"
    style = STYLE.replace("__IV__", iv)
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
<link rel="stylesheet" href="../../assets/cine/cine.css">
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
{style}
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
