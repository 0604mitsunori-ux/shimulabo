# -*- coding: utf-8 -*-
"""「ご飯の食べ方」（リクエスト 44dcabb7c8）のページを書き出す。
   python -X utf8 scripts/gen_gohan_tabekata.py  →  python -X utf8 scripts/_patch_fig3d.py gohan-tabekata
   主役の3D = sims/gohan-tabekata/view3d.js、解説の図 = figs.js、共通の部品 = parts.js。数字の計算はこのページの window.GT だけが持つ"""
import html as H, io, json, os, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shimulabo.com"
SLUG = "gohan-tabekata"
NAME = "ご飯の食べ方"
CAT = "健康・カラダ"
REQ = "ご飯の食べ方"   # 読者のリクエスト（原文のまま）
TITLE = "ご飯の食べ方 3D｜ひと口30回かむとどうなる？かむ・飲みこむ・はしの持ち方・配ぜんを立体で｜シミュラボ"
DESC = ("ご飯の食べ方を3Dで体験。かむ回数を変えると、口の中でご飯つぶが小さくなり、だ液とまざるようすと、1食の時間・かむ合計回数が分かります。"
        "食べたものが胃へ進む旅、早食いとゆっくりのちがい、はしの持ち方、一汁三菜のならべ方も、好きな向きから見られる無料シミュレーター。")
OG_T = "ご飯の食べ方 3D\n30回かむと、どうなる？"
OG_D = "口の中・食べものの旅・はしの持ち方・配ぜんを、ぜんぶ立体で。かむ回数を変えると、つぶの大きさも食事の時間も変わる。"
LEAD = "ご飯は「<b>よくかむ・急がない・はしは上だけ動かす・ご飯は左手前</b>」。どうしてそうするのかを、口の中や手の立体模型で見てみましょう。"
NOTE = "ご飯つぶの数や大きさ、だ液の量、胃から出ていく速さは、研究の値をもとに計算しています。人によって大きくちがうので、めやすとして見てください。体の中の形と色は、見やすくした模式図です。"


def a(url, t=None): return f'<a href="{url}" target="_blank" rel="noopener">{t or url}</a>'


U = dict(
    kam="https://www.mhlw.go.jp/shingi/2009/07/dl/s0713-10a.pdf",
    haya="https://kennet.mhlw.go.jp/information/information/teeth/h-10-002",
    chi="https://kennet.mhlw.go.jp/information/information/teeth/h-10-001",
    goh="https://pmc.ncbi.nlm.nih.gov/articles/PMC8646128/",
    nfri="https://www.naro.go.jp/project/results/files/nfri05-08.pdf",
    tokyo="https://www.hokeniryo.metro.tokyo.lg.jp/documents/d/hokeniryo/06p62-75",
    daeki="https://www.mhlw.go.jp/topics/2009/05/dl/tp0501-1f_0009.pdf",
    thai="https://pmc.ncbi.nlm.nih.gov/articles/PMC4102158/",
    jnm="https://jnm.snmjournals.org/content/56/5/721",
    msd="https://www.msdmanuals.com/ja-jp/home/03-消化器系の病気/消化器系の生物学/のどと食道",
    nid="https://www.niddk.nih.gov/health-information/digestive-diseases/digestive-system-how-it-works",
    omuta="https://www.city.omuta.lg.jp/kiji00318244/3_18244_93887_up_j8mbxege.pdf",
    kana="https://www.pref.kanagawa.jp/docs/mv4/kenken/contents14.html",
    kok="https://pubmed.ncbi.nlm.nih.gov/19875483/",
    s20="https://pmc.ncbi.nlm.nih.gov/articles/PMC7551722/",
    s23="https://pmc.ncbi.nlm.nih.gov/articles/PMC10005673/",
    ran="https://link.springer.com/article/10.1038/ejcn.2013.231",
    hashi="https://www.maff.go.jp/j/pr/aff/1605/spe2_02.html",
    nara="https://www.maff.go.jp/j/keikaku/syokubunka/oishiiwashoku/article/16/",
    nip="https://www.nippon.com/ja/japan-data/h01519/",
    caa="https://www.caa.go.jp/policies/policy/consumer_safety/child/project_001/mail/20231227/",
    gov="https://www.gov-online.go.jp/article/202212/entry-9901.html",
    kid="https://kidshealth.org/NAPNAP/en/kids/teeth.html",
)

FAQ = [
    ("ご飯はひと口で何回かむといいですか？", "めやすは「ひと口30回以上」です。厚生労働省の検討会が2009年に「噛ミング30（カミングサンマル）」としてすすめました。ただ、いつも30回かむのは大変なので、いまより5回多くかむ、ひと口を少なくする、といったことからで十分です。"),
    ("よくかむと、ご飯が甘くなるのはなぜですか？", "だ液の中の酵素が、ご飯のでんぷんを「麦芽糖」という甘い糖に切り分けるからです。長くかむほど、だ液がたくさんまざって、甘みを感じやすくなります。"),
    ("おなかいっぱいの合図は、本当に20分で届きますか？", "「食べ始めて15〜20分ほど」と説明されることが多いめやすです。スイッチのように決まった時こくに入るわけではなく、胃や小腸から出る合図が、少しずつふえていきます。人や食べ物によってもちがいます。"),
    ("はしは、どちらを動かしますか？", "上のはしだけです。下のはしは、親指のつけ根と薬指でささえて動かしません。上のはしを、えんぴつのように持って、親指・人さし指・中指で動かします。"),
    ("ご飯とみそ汁は、どちらが左ですか？", "ご飯が左の手前、みそ汁などの汁物が右の手前です。魚や肉などの主菜は汁物のおく（右おく）、野菜などの副菜はご飯のおく（左おく）に置くのが基本です。"),
    ("野菜から食べないといけませんか？", "いけない、ということはありません。健康な若い女の人の研究では、野菜から食べた日のほうが、食後30分の血糖の上がり方がゆるやかでした。でも1回の食事を調べたものなので、病気の治療や体重のことは、医師や管理栄養士に相談してください。"),
    ("小さい子やお年寄りが気をつけることは？", "食べ物を小さく切る、先に汁物やお茶でのどをうるおす、よくかんでから飲みこむ、食べている間は近くで見守る、の4つです。声が出ない、のどをつかむしぐさをするときは、つまっているおそれがあります。すぐに119番を呼び、背中を強くたたきます。"),
]

REL = [("unchi-dekikata", "🚽", "うんちはどうやってできる？"), ("hito-karada", "🫀", "人の体のつくりと働き"), ("kome-shinsui", "🍚", "米の浸水時間"), ("curry-tsukuru", "🍛", "カレーを作る"),
       ("haisha-san", "🦷", "歯医者さんになってみよう"), ("kouso-shikkatsu", "🧪", "酵素の失活"), ("kiso-taisha", "🔥", "基礎代謝の計算")]

ARTICLE = f"""
    <h2>ご飯の食べ方は、この4つでかわる（結論）</h2>
    <p><b>①よくかむ ②急がない ③はしは上だけ動かす ④ご飯は左手前に置く。</b>どれも、おいしく、安全に、気持ちよく食べるための工夫です。</p>
    <p>かむ回数を変えると、食事はこれくらい変わります。1食を「40口」とした計算です。</p>
    <div class="tbl-scroll"><table class="seo-table gt-tb"><thead><tr><th>ひと口</th><th>1つぶが</th><th>1食の時間</th><th>かむ合計</th></tr></thead><tbody id="gtTb"></tbody></table></div>
    <p class="note">つぶの数・かむ速さは、39人が白いご飯を食べた{a(U['goh'],'2021年の研究')}の平均をもとに計算しました。40口と、口へ運んで飲みこむ3秒は、このページの設定です。</p>

    <h2>「ひと口30回」には、どんな意味がある？</h2>
    <p>厚生労働省の検討会は、2009年に<b>ひと口30回以上かむこと</b>を目標にした「噛ミング30（カミングサンマル）」を出しました。のどにつまる事故をふせぐこと、味わうことなどを考えた、昔からのめやすです（{a(U['kam'],'報告書')}）。</p>
    <p>実は、ふつうに白いご飯を食べてもらった研究でも、ひと口の平均は<b>約30回</b>でした。飲みこむ直前には、5グラムのご飯が<b>約1,125このかけら</b>になっていました（{a(U['goh'],'2021年の研究')}）。5グラムのご飯は約110つぶなので、1つぶが約10こに分かれた計算です。</p>
    <p>かたさでも変わります。10人に同じ量のお米を食べてもらうと、ふつうのかたさのご飯は約38回、やわらかいご飯は約25回でした（{a(U['nfri'],'食品総合研究所')}）。だから30回は「ぜったいの数」ではなく、めやすです。</p>
    <p>今の日本の食事は、1食で約620回、約11分という調べもあります（{a(U['tokyo'],'東京都の資料')}）。このページの計算では、ひと口およそ15回にあたります。</p>

    <h2>歯は、場所によって仕事がちがう</h2>
    <p id="gtA1">前歯は食べ物を切り、その横のとがった犬歯は引きさき、奥歯はすりつぶします（{a(U['kid'],'KidsHealth')}）。</p>
    <p>ご飯つぶを小さくするのは、おもに奥歯です。奥歯の上は山と谷になっていて、上と下がかみ合うと、谷にはさまったつぶがつぶれます。</p>

    <h2>ご飯をよくかむと、甘くなるわけ</h2>
    <p id="gtA2">ご飯のでんぷんは、ブドウ糖が長くつながったものです。長いままでは、あまり甘くありません。だ液の酵素がこれを短く切り、2つつながった「麦芽糖」ができると、甘く感じます（{a(U['daeki'],'厚生労働省の資料')}）。</p>
    <p>だ液の仕事は、ほかにもあります。つぶをまとめて飲みこみやすくする、味を舌にとどける、口の中を洗う、などです。</p>

    <h2>飲みこむとき、体の中で起きていること</h2>
    <p>のどは、空気の通り道と、食べ物の通り道が交わる場所です。</p>
    <p id="gtA3">飲みこむいっしゅんだけ、気管の入り口に「喉頭蓋（こうとうがい）」というふたがかぶさり、食べ物は食道へ進みます（{a(U['msd'],'MSDマニュアル')}）。</p>
    <p>食道は、筋肉がしぼるように動いて食べ物を送ります。水を使った検査では、健康な人なら、飲みこんで10秒で8割より多くが食道を通りぬけます（{a(U['jnm'],'検査の基準')}）。</p>

    <h2>早食いだと、「おなかいっぱい」の合図が間に合わない？</h2>
    <p>胃や小腸は、食べ物が入ると、神経やホルモンで脳へ「おなかがいっぱい」の合図を送ります（{a(U['nid'],'アメリカの国立研究所')}）。合図が効いてくるのは、食べ始めて<b>15〜20分ほど</b>と説明されています（{a(U['kana'],'神奈川県')}）。</p>
    <ul>
      <li>7分で食べると、合図が届くころには、もう食べ終わっています。</li>
      <li>20分かけると、合図が届くころに、まだおかずが少し残っています。「もう十分かな」と気づけます。</li>
    </ul>
    <p>17人が同じアイスを5分と30分で食べた研究では、30分のほうが、満腹を伝えるホルモン（PYYとGLP-1）が多く出ていました（{a(U['kok'],'2010年の研究')}）。</p>
    <p>愛知県の4,742人の調査では、食べるのが速い人ほど体格の数字（BMI）が高い傾向がありました。ただし、速食いを直すと体重がどうなるかの研究は、まだ少ないとされています（{a(U['haya'],'厚生労働省の情報サイト')}）。体の大きさは、食べる速さだけで決まるものではありません。</p>

    <h2>血糖とかむ回数・食べる速さ・順番</h2>
    <p>ご飯を食べると、血の中の糖（血糖）がふえて、しばらくするともどります。健康な体の自然な動きです。食べ方との関係は、こんな研究があります。</p>
    <ul>
      <li><b>速さ</b>：若い女の人19人では、同じ食事を20分で食べた日のほうが、10分の日より血糖の上がり下がりが小さくなりました（{a(U['s20'],'2020年の研究')}）。</li>
      <li><b>順番</b>：若い女の人18人では、20分かけて食べるとき、野菜→魚→ご飯の順だと30分後の血糖が約100mg/dL、ご飯→魚→野菜の順だと約128mg/dLでした（{a(U['s23'],'2023年の研究')}）。</li>
      <li><b>かむ回数</b>：ご飯だけを15回と30回でくらべた15人の研究では、<b>30回のほうが血糖は上がりやすい</b>という結果でした（{a(U['ran'],'2014年の研究')}）。細かくなるほど消化されやすいためと考えられます。</li>
    </ul>
    <p>「よくかめば何でもよくなる」という単純な話ではない、ということです。どれも少ない人数の、1回ごとの食事の研究です。病気や体重のことが気になる人は、自分で決めずに医師や管理栄養士に相談してください。</p>

    <h2>はしの持ち方：動かすのは、上の1本だけ</h2>
    <ol>
      <li>下のはしを、親指のつけ根にのせ、中指と薬指の間に入れて固定する。</li>
      <li>上のはしを、えんぴつのように親指・人さし指・中指で持つ。持つ所は、はし先から約3分の2。</li>
      <li>つまむときは、上のはしだけを動かす。下は動かさない。</li>
    </ol>
    <p>下が動かないと、はし先が合う場所がいつも同じになります。だから、小さなつぶも大きなおかずもつまめます（{a(U['hashi'],'農林水産省')}）。はじめは上のはし1本だけを持って、上下に動かす練習をすると、感じがつかめます。左手で持つ人は、左右を反対にして見てください。</p>

    <h2>ならべ方：ご飯は左手前、汁物は右手前</h2>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>場所</th><th>置くもの</th><th>理由・こつ</th></tr></thead><tbody>
      <tr><td>左の手前</td><td>ご飯</td><td>何度も持ち上げる茶わんが、左手の近くにある</td></tr>
      <tr><td>右の手前</td><td>みそ汁などの汁物</td><td>熱いので、手前にあると取りやすい</td></tr>
      <tr><td>右のおく</td><td>主菜（魚・肉・卵など）</td><td>皿を持たずに食べるので、右手のはしがとどきやすい</td></tr>
      <tr><td>左のおく</td><td>副菜（煮物など）</td><td>ご飯のおく</td></tr>
      <tr><td>まん中</td><td>小ばち</td><td>ご飯と汁物の間に置くと、きれいに見える</td></tr>
    </tbody></table></div>
    <p>ご飯・汁物と、おかず3つで「一汁三菜」です（{a(U['nara'],'農林水産省')}、{a(U['nip'],'nippon.com')}）。右手ではしを持つ人が食べやすい形が、昔からの「型」になりました。</p>

    <h2>のどにつまらせないために（だいじ）</h2>
    <p>2022年には、食べ物をのどにつまらせて4,696人が亡くなりました。9割以上が65歳以上の人です（{a(U['caa'],'消費者庁')}）。ご飯でも、おもちでも、パンでも起こります。小さな子どもも注意がいります。</p>
    <ul>
      <li>食べやすい大きさに、小さく切る。ミニトマトやブドウのような丸いものは、丸ごと食べさせない（{a(U['chi'],'厚生労働省の情報サイト')}）。</li>
      <li>先にお茶や汁物で、のどをうるおす。よくかまないうちに、お茶で流しこまない。</li>
      <li>ゆっくり、よくかむ。口に入れたまま、遊んだり走ったりしない。</li>
      <li>小さな子や高れいの人が食べるときは、近くで見守る。</li>
    </ul>
    <p>声が出ない、のどを両手でつかむ、というときは、つまっている合図です。まわりの人にすぐ119番を呼んでもらい、背中を強くたたきます（{a(U['gov'],'政府広報オンライン')}）。</p>

    <h2>このページの計算と設定</h2>
    <ul>
      <li>ひと口6.2g、1秒に1.2回かむ、飲みこむ前のかけら1,125こ（5gあたり）、だ液が1分に5.4gまざる速さは、{a(U['goh'],'39人の研究')}の平均です。かけらの数は、かむ回数に合わせてまっすぐふえるとしました。30回より多いところは、のばして計算しためやすです。</li>
      <li>ご飯1つぶは、炊く前のお米1つぶ約0.02gが2.2倍の重さになるとして、約0.045g（設定）です。</li>
      <li>胃に残る量は、蒸したご飯と卵の食事を189人が食べた検査（半分になるまで真ん中の人で約69分、2時間後に約16%、4時間後に約1%）に合うように作った式です（{a(U['thai'],'タイの研究')}）。油の多い食事や量の多い食事では、もっと長くなります。</li>
      <li>合図は、15分で光り始めて20分で全部光るように描きました。本当は、少しずつふえます。</li>
      <li>小腸の長さは約6〜7mです（{a(U['omuta'],'大牟田市の学習資料')}）。3Dでは短く描いています。</li>
      <li>はしの長さ22.5cm、開く角度、つまむ物の大きさは設定です。あごは、中が見えるように大きめに開けています。</li>
    </ul>
"""

REFS = [
    f"厚生労働省（2009）歯科保健と食育の在り方に関する検討会報告書「歯・口の健康と食育〜噛ミング30を目指して〜」{a(U['kam'])}",
    f"厚生労働省 健康日本21アクション支援システム（e-ヘルスネット）：速食いと肥満の関係 {a(U['haya'])} ／ 食品による窒息事故 {a(U['chi'])}",
    f"Choy ほか (2021) Impact of food texture modifications on oral processing behaviour, bolus properties and postprandial glucose responses, Current Research in Food Science（白いご飯のひと口の量・かむ回数・かけらの数・だ液）{a(U['goh'])}",
    f"食品総合研究所（2005）加水量の異なる米飯の咀嚼量（ご飯のかたさとかむ回数・時間）{a(U['nfri'])}",
    f"東京都 保健医療局の資料（1食のかむ回数 620回・11分。もとは斎藤滋『よく噛んで食べる』）{a(U['tokyo'])}",
    f"厚生労働省：つば（唾液）の大切な働き（でんぷんを麦芽糖に分解）{a(U['daeki'])}",
    f"KidsHealth：Mouth &amp; Teeth（歯の種類と仕事）{a(U['kid'])}",
    f"MSDマニュアル家庭版：のどと食道（喉頭蓋・ぜん動）{a(U['msd'])}",
    f"NIDDK：Your Digestive System &amp; How it Works（消化と、脳への合図）{a(U['nid'])}",
    f"Antoniou ほか (2015) Comprehensive Radionuclide Esophagogastrointestinal Transit Study, J Nucl Med 56, 721–727（食道を通る速さの基準）{a(U['jnm'])}",
    f"Vasavid ほか (2014) Normal Solid Gastric Emptying Values Measured by Scintigraphy Using Asian-style Meal（タイ・健康な189人の胃の検査）{a(U['thai'])}",
    f"神奈川県：“早食い”は肥満のもと（満腹中枢と15〜20分）{a(U['kana'])}",
    f"Kokkinos ほか (2010) Eating slowly increases the postprandial response of the anorexigenic gut hormones, peptide YY and glucagon-like peptide-1（5分と30分）{a(U['kok'])}",
    f"Saito ほか (2020) Eating Fast Has a Significant Impact on Glycemic Excursion in Healthy Women（10分と20分）{a(U['s20'])}",
    f"Imai ほか (2023) Eating Vegetables First Regardless of Eating Speed Has a Significant Reducing Effect on Postprandial Blood Glucose and Insulin in Young Healthy Women, Nutrients（食べる速さと順番・18人）{a(U['s23'])}",
    f"Ranawana ほか (2014) Mastication effects on the glycaemic index, Eur J Clin Nutr 68, 137–139（15回と30回）{a(U['ran'])}",
    f"農林水産省：きれいな「箸」の持ち方とマナー {a(U['hashi'])} ／ 一汁三菜のならべ方 {a(U['nara'])}",
    f"nippon.com：和食の配膳の基本 {a(U['nip'])}",
    f"大牟田市：小腸・大腸の学習資料 {a(U['omuta'])}",
    f"消費者庁：餅による窒息事故の注意（2023年12月）{a(U['caa'])} ／ 政府広報オンライン：餅による窒息に要注意 {a(U['gov'])}",
]

STYLE = r"""
<style>
.gt-req{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff6e6;border:1.5px solid #ecc88a;border-radius:12px;padding:9px 13px;margin:12px 0 14px;font-size:13.5px;line-height:1.6}
.gt-req b{color:#8a4b00;font-size:12.5px;white-space:nowrap}.gt-req q{quotes:"「" "」";font-weight:800;color:var(--ink);font-size:15px}
.gt-lead b{color:#8a3b12;background:linear-gradient(transparent 62%,#ffe3b0 62%)}
.gt-note{font-size:12.5px;line-height:1.7;color:var(--ink-2);margin:6px 0 12px}
.panel.gt{padding-top:14px}
.gt-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:10px}.gt-tabs button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:14px;line-height:1.35;min-height:54px;padding:5px 3px;cursor:pointer;color:var(--ink)}.gt-tabs button i{display:block;font-style:normal;font-size:18px}.gt-tabs button.on{background:#7a3a1a;border-color:#7a3a1a;color:#fff;box-shadow:inset 0 -4px 0 #ffb65c}
#view3d.gt-st{aspect-ratio:16/9.4;border:0;border-radius:18px;background:radial-gradient(circle at 50% 30%,#fffaf0 0,#fdeccd 55%,#f3d5a6 100%);box-shadow:0 12px 30px rgba(120,70,20,.2)}
#view3d.gt-st .load{color:#7a3a1a;font-weight:700;flex-direction:column;gap:14px;z-index:2}#view3d.gt-st .load::before{content:"";width:110px;height:58px;border-radius:8px 8px 60px 60px;background:linear-gradient(#fff 0 26%,#b8482c 26%);box-shadow:0 -16px 0 -6px #fff,0 8px 20px rgba(120,70,20,.25)}
#view3d .lbl{z-index:2;background:rgba(255,255,255,.94);color:#3a2415;border-color:rgba(122,58,26,.25);border-radius:8px}#view3d .lbl.acc{background:#b8482c;border-color:#b8482c;color:#fff}
#gtFlash{position:absolute;inset:0;z-index:3;opacity:0;pointer-events:none;background:#fdeccd}
#gtHud{position:absolute;left:10px;top:10px;z-index:4;pointer-events:none;max-width:74%;background:rgba(255,253,247,.92);border-radius:12px;padding:7px 12px 8px;color:#3a2415;box-shadow:0 3px 12px rgba(120,70,20,.14)}
#gtBig{font-size:25px;font-weight:900;line-height:1.2;font-variant-numeric:tabular-nums}#gtBig small{font-size:14px;margin-left:2px}
#gtSub{font-size:13px;font-weight:700;margin-top:2px;line-height:1.5}
.gt-go{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;border:0;border-radius:999px;background:linear-gradient(#ffc56b,#f09a2c);color:#3a1d00;font:inherit;font-weight:900;font-size:16px;padding:10px 22px;min-height:48px;box-shadow:0 5px 0 #a85f0c,0 12px 22px rgba(120,70,20,.25);cursor:pointer;white-space:nowrap}.gt-go:active{transform:translate(-50%,4px);box-shadow:0 1px 0 #a85f0c}#view3d button{-webkit-tap-highlight-color:transparent}
.gt-msg{margin:10px 0 0;background:#fff8ea;border-left:5px solid #f09a2c;border-radius:10px;padding:10px 13px;font-size:14.5px;line-height:1.7;min-height:70px;font-weight:600}.gt-msg b{color:#a03a1c}
.gt-r{margin-top:12px}.gt-r .h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;font-weight:800;font-size:14.5px}.gt-r .h b{font-size:20px;color:#a03a1c;font-variant-numeric:tabular-nums}.gt-r input[type=range]{width:100%;height:36px;margin:0;accent-color:#d9651f;touch-action:pan-y}
.gt-sc{display:flex;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--ink-2);margin-top:-3px}
.gt-b{display:grid;gap:6px;margin-top:12px}.gt-b.c3{grid-template-columns:repeat(3,1fr)}.gt-b.c2{grid-template-columns:1fr 1fr}.gt-b button{border:1.5px solid var(--line);background:#fff;border-radius:12px;font:inherit;font-weight:800;font-size:13.5px;line-height:1.35;min-height:50px;padding:5px 4px;cursor:pointer;color:var(--ink)}.gt-b button small{display:block;font-size:11.5px;font-weight:700;color:var(--ink-2)}.gt-b button.on{background:#7a3a1a;border-color:#7a3a1a;color:#fff}.gt-b button.on small{color:#ffdca8}
.gt-h{margin:12px 0 -7px;font-size:12.5px;font-weight:800;color:var(--ink-2)}
.gt-m{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;margin-top:10px}.gt-m span{display:block;text-align:center;font-size:12.5px;font-weight:800;border-radius:8px;padding:6px 2px;background:#f4ede2;color:#8a7a68;line-height:1.35}.gt-m span.on:nth-child(1){background:#e2613f;color:#fff}.gt-m span.on:nth-child(2){background:#f0b13a;color:#3a2400}.gt-m span.on:nth-child(3){background:#3d9a63;color:#fff}
.gt-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:10px}.gt-cards.t2{grid-template-columns:1fr 1fr}.gt-cards div{background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:9px 11px 10px;min-width:0}.gt-cards div.on{border-color:#f09a2c;box-shadow:0 0 0 2px #ffe3b0}.gt-cards span{display:block;font-size:12px;font-weight:700;color:var(--ink-2);line-height:1.4}.gt-cards b{display:block;font-size:20px;line-height:1.3;color:#7a3a1a;font-variant-numeric:tabular-nums}.gt-cards small{display:block;font-size:12px;color:var(--ink);line-height:1.5;font-weight:700}
.gt-safe{display:flex;gap:10px;align-items:flex-start;margin-top:14px;border:1.5px solid #e8a196;background:#fff3f0;border-radius:12px;padding:10px 13px;font-size:13.5px;line-height:1.7;font-weight:600}.gt-safe i{font-style:normal;font-size:20px;line-height:1.2}.gt-safe b{color:#b3301a}
.article .gt-tb th,.article .gt-tb td{white-space:nowrap;padding-left:6px;padding-right:6px}.article .seo-refs li{overflow-wrap:anywhere}
[hidden]{display:none!important}
@media (max-width:640px){#view3d.gt-st{aspect-ratio:1/1.24}#gtHud{max-width:92%;padding:5px 10px 6px}#gtBig{font-size:20px}#gtSub{font-size:12px}.gt-go{left:calc(50% - 21px);font-size:15px;padding:9px 18px;min-height:46px}.gt-tabs button{font-size:12.5px}.gt-cards{grid-template-columns:1fr 1fr;gap:6px}.gt-cards div{padding:8px 9px}.gt-cards b{font-size:18px}.gt-cards small{font-size:11.5px}.gt-b button{font-size:13px}}
</style>
"""

BODY = r"""
  <section class="panel gt">
    <div class="gt-tabs" id="gtTabs" role="group" aria-label="見る場面">
      <button type="button" data-i="0"><i>🦷</i>①かむ</button><button type="button" data-i="1"><i>🚶</i>②体の旅</button><button type="button" data-i="2"><i>🥢</i>③はし</button><button type="button" data-i="3"><i>🍱</i>④ならべ方</button>
    </div>
    <div id="view3d" class="view3d gt-st" role="img" aria-label="口の中の立体模型。上と下の歯がご飯をかむと、つぶが小さくなり、だ液とまざって1つにまとまる。場面を切りかえると、体の中の食べものの旅、はしの持ち方、一汁三菜のならべ方を見られる">
      <div class="load">ご飯をよそっています…</div>
      <div id="gtFlash"></div>
      <div id="gtHud"><div id="gtBig">いただきます</div><div id="gtSub"></div></div>
      <button type="button" class="gt-go" id="gtGo">🍚 もうひと口</button>
    </div>

    <div id="gtP0">
      <div class="gt-r"><div class="h"><label for="gtN">ひと口で かむ回数</label><b><span id="gtNv">30</span>回</b></div><input type="range" id="gtN" min="5" max="50" step="1" value="30"><div class="gt-sc"><span>5回</span><span>30回（めやす）</span><span>50回</span></div></div>
      <div class="gt-slot"><p class="gt-msg" id="gtMsg" aria-live="polite"></p></div>
      <div class="gt-m" id="gtM" aria-hidden="true"><span>つぶが大きい</span><span>もう少し</span><span>まとまった</span></div>
      <div class="gt-cards"><div><span>ご飯1つぶが</span><b id="cP"></b><small id="cPs"></small></div><div><span>まざった だ液（ひと口）</span><b id="cS"></b><small id="cSs"></small></div><div><span>1食の時間</span><b id="cT"></b><small>40口食べるとして</small></div><div><span>1食で かむ合計</span><b id="cA"></b><small id="cAs"></small></div></div>
    </div>

    <div id="gtP1" hidden>
      <div class="gt-b c3" id="gtMode"><button type="button" data-x="bite">👣 ひと口<small>口から小腸へ</small></button><button type="button" data-x="fast">💨 早食い<small>7分で食べる</small></button><button type="button" data-x="slow">🍵 ゆっくり<small>20分で食べる</small></button></div>
      <div class="gt-slot"></div>
      <div id="gtMeal"><div class="gt-r"><div class="h"><label for="gtT">1食を食べる時間</label><b><span id="gtTv">20</span>分</b></div><input type="range" id="gtT" min="5" max="30" step="1" value="20"><div class="gt-sc"><span>5分</span><span id="gtTc"></span><span>30分</span></div></div>
      <div class="gt-cards t2"><div id="cF"><span>早食い（7分）で、合図が届き始めるとき</span><b></b><small></small></div><div id="cW"><span id="cWt"></span><b></b><small></small></div></div></div>
    </div>

    <div id="gtP2" hidden>
      <p class="gt-h">つまむもの</p>
      <div class="gt-b c3" id="gtFood"><button type="button" data-x="0">🍚 ご飯<small>ひと口ぶん</small></button><button type="button" data-x="1">🫘 豆<small>小さい</small></button><button type="button" data-x="2">🍳 たまご<small>大きい</small></button></div>
      <p class="gt-h">下のはしは…</p>
      <div class="gt-b c2" id="gtLow"><button type="button" data-x="0">動かさない（正しい）</button><button type="button" data-x="1">いっしょに動かすと？</button></div>
      <div class="gt-slot"></div>
      <p class="gt-h">見る向き</p>
      <div class="gt-b c3" id="gtView"><button type="button" data-x="side">横から</button><button type="button" data-x="front">はし先から</button><button type="button" data-x="self">自分から</button></div>
    </div>

    <div id="gtP3" hidden>
      <div class="gt-b c3" id="gtOrd"><button type="button" data-x="0">🍱 ならべ方<small>一汁三菜</small></button><button type="button" data-x="1">🥬 野菜から<small>野菜→魚→ご飯</small></button><button type="button" data-x="2">🍚 ご飯から<small>ご飯→魚→野菜</small></button></div>
      <div class="gt-slot"></div>
      <div class="gt-cards t2" id="gtG"><div id="cV"><span>野菜から 食べた日</span><b>約100<small style="display:inline">mg/dL</small></b><small>食べ始めて30分の血糖</small></div><div id="cR"><span>ご飯から 食べた日</span><b>約128<small style="display:inline">mg/dL</small></b><small>食べ始めて30分の血糖</small></div></div>
    </div>

    <p class="gt-safe"><i>⚠️</i><span><b>のどにつまらせないために：</b>よくかむ・急がない。小さな子や高れいの人には、小さく切って、そばで見守りましょう。</span></p>

    <div style="text-align:center;margin-top:18px;"><span id="shareCount" class="share-count" style="display:none"></span></div>
    <div class="share-row">
      <button class="btn btn-x" id="shareBtn">𝕏 でシェア</button>
      <button class="btn btn-ghost" id="copyBtn">結果をコピー</button>
    </div>
  </section>
"""

JS = r"""
const $ = id => document.getElementById(id), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const GT = window.GT = { tab: 0, n: 30, c: 0, ph: 'in', pt: 0, mode: 'bite', b: 0, T: 20, m: 0, play: true, food: 0, low: false, view: 'side', q: 0, ord: 0, a: 0, st: 0, busy: false, ready: false, reduce: matchMedia('(prefers-reduced-motion:reduce)').matches };
const subs = []; GT.on = f => subs.push(f); GT.emit = e => subs.forEach(f => f(e));
// ---- ① かむ（39人の研究の平均をもとにした計算） ----
const BITE = 6.2, RATE = 1.2, BITES = 40, REST = 3, GRAIN = .045, NAVG = 30.3, PAVG = 1125 / 5 * GRAIN, SIR = 5.4;   // ひと口g・1秒にかむ回数・1食の口数（設定）・運ぶ＋飲みこむ秒（設定）・ご飯1つぶg（設定）・平均の回数・そのときの1つぶのかけら数・だ液g/分
GT.pieces = n => 1 + (PAVG - 1) * n / NAVG; GT.saliva = n => SIR * (n / RATE) / 60; GT.meal = n => BITES * (n / RATE + REST) / 60; GT.total = n => BITES * n; GT.grains = Math.round(BITE / GRAIN);
GT.level = n => n < 10 ? 0 : n < 25 ? 1 : 2;   // 飲みこみやすさ（めやす・設定）
GT.nOf = T => Math.max(1, Math.round((T * 60 / BITES - REST) * RATE));   // 1食の時間から、ひと口のかむ回数へもどす
// ---- ② 胃と合図 ----
const SIG0 = 15, SIG1 = 20; const left1 = t => t <= 0 ? 1 : 1 - Math.pow(1 - Math.exp(-.0232 * t), 3);   // 189人の胃の検査（半分69分・2時間16%・4時間1%）に合わせた形
GT.eaten = (m, T) => clamp(m / T); GT.sig = m => clamp((m - SIG0) / (SIG1 - SIG0)); GT.left1 = left1;
GT.stomach = (m, T) => { const e = Math.min(m, T); let s = 0; for (let i = 0; i < 20; i++) s += left1(m - e * (i + .5) / 20); return s / 20 * e / T; };   // 胃の中にある量（1食＝1）
GT.at15 = T => T <= SIG0 ? { done: true, min: SIG0 - T } : { done: false, rest: 1 - SIG0 / T };
// ---- 表示 ----
const last = {}, put = (id, t) => { if (last[id] !== t) { last[id] = t; $(id).innerHTML = t; } }, seg = (id, x) => [...$(id).children].forEach(b => { const on = b.dataset.x === String(x); b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
const mmss = x => { let s = Math.round(x * 6) * 10; return Math.floor(s / 60) + '分' + (s % 60 ? s % 60 + '秒' : ''); }, comma = x => x.toLocaleString('en-US');
const STG = [['口', 'かんで、だ液とまぜる'], ['食道', '筋肉がしぼるように送る'], ['胃', 'もんで、どろどろにする'], ['小腸', '栄養をすいとる']]; GT.stage = b => b < .24 ? 0 : b < .42 ? 1 : b < .68 ? 2 : 3;
const FOOD = [['ご飯', 1.7], ['豆', .9], ['たまご焼き', 2.6]]; GT.FOOD = FOOD; GT.deg = i => 2 * Math.asin(FOOD[i][1] / 2 / 15) * 180 / Math.PI;   // はし先から15cmの所を中心に開くときの角度（設定）
const ORD = [[], ['野菜', '魚', 'ご飯'], ['ご飯', '魚', '野菜']];
function draw() {
  const t = GT.tab; document.querySelectorAll('#gtTabs button').forEach((b, i) => { b.classList.toggle('on', i === t); b.setAttribute('aria-pressed', i === t); }); for (let i = 0; i < 4; i++) $('gtP' + i).hidden = i !== t; const sl = $('gtP' + t).querySelector('.gt-slot'); if (last.sl !== t) { last.sl = t; sl.appendChild($('gtMsg')); }
  if (t === 0) {
    const n = GT.n, L = GT.level(n), c = Math.floor(GT.c + 1e-6), P = GT.pieces(c); put('gtNv', String(n));
    put('gtBig', GT.ph === 'swal' ? 'ごくん' : GT.ph === 'in' ? 'ぱくっ' : c + '<small>回 かんだ</small>');
    put('gtSub', GT.ph === 'in' ? 'ご飯つぶは 約' + GT.grains + 'つぶ' : (Math.round(P) < 2 ? 'まだ 1つぶのまま' : '1つぶが 約' + Math.round(P) + 'こに') + '（約3倍速）');
    [...$('gtM').children].forEach((e, i) => e.classList.toggle('on', i === L));
    put('cP', '約' + Math.round(GT.pieces(n)) + 'こに'); put('cPs', 'ひと口で 約' + comma(Math.round(GT.pieces(n) * GT.grains / 50) * 50) + 'こ'); put('cS', '約' + GT.saliva(n).toFixed(1) + 'g'); put('cSs', '小さじ1杯は5g'); put('cT', '約' + mmss(GT.meal(n))); put('cA', comma(GT.total(n)) + '回'); put('cAs', n > 16 ? '今の食事の約' + (GT.total(n) / 620).toFixed(1) + '倍' : n > 14 ? '今の食事（620回）くらい' : '今の食事は約620回');
    put('gtMsg', L === 0 ? '<b>つぶが大きいまま</b>です。このまま飲みこむと、のどにつまることがあります。1食も約' + mmss(GT.meal(n)) + 'で終わってしまいます。' : L === 1 ? 'つぶが小さくなって、だ液がまざってきました。もう少しかむと、<b>つるんとまとまって</b>飲みこみやすくなります。' : n <= 36 ? '1つぶが約' + Math.round(GT.pieces(n)) + 'こに分かれて、<b>だ液で1つにまとまりました</b>。飲みこみやすい形です。長くかむと、甘みも感じやすくなります。' : 'とても細かくなりました。30回は目標のめやすで、<b>多いほどよい、というわけではありません</b>。おいしく食べられる回数で大丈夫です。');
    put('gtGo', '🍚 もうひと口');
  } else if (t === 1) {
    const bite = GT.mode === 'bite'; seg('gtMode', bite ? 'bite' : GT.T === 7 ? 'fast' : GT.T === 20 ? 'slow' : ''); $('gtMeal').hidden = bite;
    if (bite) { const s = GT.stage(GT.b); put('gtBig', '①②③④'[s] + ' ' + STG[s][0]); put('gtSub', STG[s][1]);
      put('gtMsg', ['まず<b>口</b>です。歯でつぶして、だ液とまぜます。30回かむと約25秒です。', '<b>食道</b>は、食べ物の後ろ側をしぼって、下へ送ります。気管の入り口には、ふたがかぶさっています。', '<b>胃</b>は、食べ物をもんでどろどろにします。ご飯と卵の食事では、半分が出ていくまで約70分かかりました。', '<b>小腸</b>は約6〜7mもある長い管です。小さくなった栄養を、かべからすいとります。'][s]);
    } else { const m = GT.m, f = GT.eaten(m, GT.T), g = GT.sig(m), A = GT.at15(GT.T), B = GT.at15(7);
      put('gtTv', String(GT.T)); put('gtTc', 'ひと口 約' + GT.nOf(GT.T) + '回かむ速さ'); if (document.activeElement !== $('gtT')) $('gtT').value = GT.T;
      put('gtBig', '食べ始めて ' + Math.floor(m) + '<small>分</small>'); put('gtSub', (f >= 1 ? 'もう食べ終わった' : 'のこり ' + Math.round((1 - f) * 100) + '%') + '・合図 ' + (g <= 0 ? 'まだ' : g < 1 ? '届き始めた' : '届いた'));
      const w = (id, a) => { const e = $(id), x = a.done ? (a.min < .5 ? 'ちょうど食べ終わり' : 'もう食べ終わっている') : 'まだ' + Math.round(a.rest * 100) + '%のこっている', y = a.done ? (a.min < .5 ? '合図と食べ終わりが同じころ' : a.min + '分前に完食') : '「もう十分かな」と気づける'; if (last[id] !== x + y) { last[id] = x + y; e.children[1].textContent = x; e.children[2].textContent = y; } }; w('cF', B); w('cW', A); put('cWt', GT.T + '分かけて、合図が届き始めるとき'); $('cF').classList.toggle('on', GT.T === 7); $('cW').classList.toggle('on', GT.T !== 7);
      put('gtMsg', g <= 0 ? (f >= 1 ? '早く食べたので、<b>合図が届く前に食べ終わりました</b>。胃には、もう1食ぶんが入っています。' : '玉1つが、ひと口4回ぶんです。食べ物が胃にたまると、胃や小腸から脳へ、<b>「おなかいっぱい」の合図</b>が出ます。') : A.done ? '合図が届き始めました。でも、もう全部食べたあとです。足りないと感じたら、<b>少し待ってから</b>おかわりを考えてみましょう。' : '合図が届き始めました。まだ食べている途中なので、<b>おなかの声を聞きながら</b>食べられます。'); }
    put('gtGo', GT.play ? '❚❚ とめる' : (bite ? GT.b >= 1 : GT.m >= 30) ? '↻ もう一度' : '▶ つづける');
  } else if (t === 2) {
    seg('gtFood', GT.food); seg('gtLow', GT.low ? 1 : 0); seg('gtView', GT.view); const F = FOOD[GT.food];
    put('gtBig', GT.low ? 'はし先が ずれる' : '上のはしだけ、約' + Math.round(GT.deg(GT.food)) + '°'); put('gtSub', GT.low ? '下も動くと、合う場所が変わる' : F[0] + '（約' + F[1] + 'cm）をつまめる');
    put('gtMsg', GT.low ? '下のはしもいっしょに動くと、はし先の合う場所が毎回ずれます。だから<b>つまんだ物が落ちやすい</b>のです。下は、親指のつけ根と薬指でしっかりささえます。' : '下のはしは、親指のつけ根と薬指でささえて<b>動かしません</b>。上のはしは、えんぴつのように持って、親指・人さし指・中指で動かします。持つ所は、先から約3分の2です。');
    put('gtGo', GT.play ? '❚❚ とめる' : '▶ 動かす');
  } else {
    seg('gtOrd', GT.ord); $('gtG').hidden = GT.ord === 0; $('cV').classList.toggle('on', GT.ord === 1); $('cR').classList.toggle('on', GT.ord === 2); const O = ORD[GT.ord];
    if (GT.ord === 0) { put('gtBig', 'ご飯は左、汁は右'); put('gtSub', '一汁三菜の基本のならべ方'); put('gtMsg', '左の手前に<b>ご飯</b>、右の手前に<b>汁物</b>。右のおくに魚などの<b>主菜</b>、左のおくに野菜などの<b>副菜</b>、まん中に<b>小ばち</b>です。よく持ち上げる茶わんとおわんが、手前に来ます。'); }
    else { const s = Math.min(2, Math.floor(GT.st)); put('gtBig', GT.st >= 3 ? (GT.ord === 1 ? '野菜から → 約100' : 'ご飯から → 約128') : '①②③'[s] + ' ' + O[s]); put('gtSub', GT.st >= 3 ? '30分後の血糖（mg/dL）' : O.join(' → ')); put('gtMsg', '健康な若い女の人18人が、同じ食事を20分かけて食べた研究です。30分後の血糖は、<b>野菜から約100、ご飯から約128</b>でした。1回の食事を調べたもので、「この順番でないといけない」という意味ではありません。病気や体重のことは、医師や管理栄養士に相談しましょう。'); }
    put('gtGo', GT.ord ? '↻ もう一度' : '↻ ならべ直す');
  }
}
GT.setTab = i => { if (i === GT.tab) return; GT.tab = i; GT.play = true; if (i === 0) again(); if (i === 1) { GT.b = 0; GT.m = 0; } if (i === 2) GT.q = 0; if (i === 3) { GT.a = 0; GT.st = 0; } if (GT.reduce) { GT.play = false; GT.b = .5; GT.m = 17; GT.q = .5; GT.a = 1; if (i === 0) { GT.ph = 'chew'; GT.c = GT.n; } } GT.emit('tab'); };
const again = () => { GT.ph = 'in'; GT.pt = 0; GT.c = 0; }; GT.again = again;
let hold = 0;
GT.tick = dt => {   // 3Dが毎コマ呼ぶ
  if (GT.busy) return;
  if (GT.tab === 0) { if (hold > 0) { hold -= dt; if (hold <= 0) { GT.ph = 'swal'; GT.pt = 0; draw(); } return; }
    if (GT.ph === 'in') { GT.pt += dt / 1.1; if (GT.pt >= 1) { GT.ph = 'chew'; GT.pt = 0; } } else if (GT.ph === 'chew') { GT.c = Math.min(GT.n, GT.c + dt * 3.4); if (GT.c >= GT.n) hold = 1.1; } else { GT.pt += dt / 1.7; if (GT.pt >= 1) again(); } draw(); }
  if (GT.tab === 1 && GT.play) { if (GT.mode === 'bite') { GT.b = Math.min(1, GT.b + dt / 15); if (GT.b >= 1) GT.play = false; } else { GT.m = Math.min(30, GT.m + dt * 1.6); if (GT.m >= 30) GT.play = false; } draw(); }
  if (GT.tab === 2 && GT.play) GT.q = (GT.q + dt / 6.4) % 1;
  if (GT.tab === 3) { GT.a = Math.min(1, GT.a + dt / 2.6); if (GT.ord && GT.a >= 1 && GT.st < 3) { GT.st = Math.min(3, GT.st + dt / 1.9); draw(); } }
};
GT.on(() => draw());
const tap = (id, f) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (b) f(b.dataset.x); });
$('gtTabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) GT.setTab(+b.dataset.i); });
$('gtN').addEventListener('input', e => { GT.n = +e.target.value; GT.ph = 'chew'; GT.c = GT.n; hold = 2.6; GT.emit('n'); });
tap('gtMode', x => { GT.play = true; GT.b = GT.m = 0; GT.mode = x === 'bite' ? 'bite' : 'meal'; if (x !== 'bite') { GT.T = x === 'fast' ? 7 : 20; } GT.emit('mode'); });
$('gtT').addEventListener('input', e => { GT.T = +e.target.value; GT.m = 0; GT.play = true; GT.emit('T'); });
tap('gtFood', x => { GT.food = +x; GT.emit('food'); }); tap('gtLow', x => { GT.low = x === '1'; GT.q = 0; GT.play = true; GT.emit('low'); }); tap('gtView', x => { GT.view = x; GT.emit('view'); });
tap('gtOrd', x => { GT.ord = +x; GT.st = 0; GT.a = GT.ord ? 1 : 0; GT.emit('ord'); });
$('gtGo').addEventListener('click', () => {
  if (GT.tab === 0) { hold = 0; again(); } else if (GT.tab === 3) { GT.st = 0; if (!GT.ord) GT.a = 0; }
  else { if (GT.play) GT.play = false; else { if (GT.tab === 1 && GT.mode === 'bite' && GT.b >= 1) GT.b = 0; if (GT.tab === 1 && GT.m >= 30) GT.m = 0; GT.play = true; } } GT.emit('go');
});
if (GT.reduce) { GT.ph = 'chew'; GT.c = GT.n; hold = 1e9; }
// ---- 記事の表 ----
$('gtTb').innerHTML = [5, 10, 15, 30, 40].map(n => `<tr><td>${n}回</td><td>約${Math.round(GT.pieces(n))}こに</td><td>約${mmss(GT.meal(n))}</td><td>${comma(GT.total(n))}回</td></tr>`).join('');
const shareText = () => GT.tab === 1 && GT.mode === 'meal' ? `【ご飯の食べ方】${GT.T}分で食べると、「おなかいっぱい」の合図が届き始めるころ、${GT.at15(GT.T).done ? 'もう食べ終わっていた。' : 'まだ' + Math.round(GT.at15(GT.T).rest * 100) + '%のこっていた。'}` : `【ご飯の食べ方】ひと口${GT.n}回かむと、ご飯1つぶが約${Math.round(GT.pieces(GT.n))}こに。1食の時間は約${mmss(GT.meal(GT.n))}、かむ合計は${comma(GT.total(GT.n))}回だった。`;
$('shareBtn').addEventListener('click', () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText() + '\n#シミュラボ\n') + '&url=' + encodeURIComponent('https://shimulabo.com/sims/gohan-tabekata/'), '_blank', 'noopener'));
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(shareText() + ' https://shimulabo.com/sims/gohan-tabekata/'); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1600); } catch (e) {} });
window.__t = Object.assign(window.__t || {}, { GT });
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
    body = BODY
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
    <p class="gt-req"><b>💌 リクエストから生まれました</b><q>{esc(REQ)}</q></p>
    <p class="lead gt-lead">{LEAD}</p>
  </div>
{body}
  <p class="gt-note">{NOTE}</p>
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
