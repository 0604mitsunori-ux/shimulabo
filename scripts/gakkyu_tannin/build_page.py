# sims/gakkyu-tannin/index.html を作る。リポジトリの一番上で  python -X utf8 scripts/gakkyu_tannin/build_page.py
# 先に fonts.py（ゲームの字）を回しておくこと。?v= は中身から自動でつく
import hashlib, json, re, pathlib
D = pathlib.Path('sims/gakkyu-tannin'); U = 'https://shimulabo.com/sims/gakkyu-tannin/'
PIYO = 'https://piyopiyo-teacher.com/gakkyu-tannin-simulation/'
h = lambda p: hashlib.md5((D / p).read_bytes()).hexdigest()[:8]
NAME = '担任、はじめました。'
TITLE = '学級崩壊シミュレーションゲーム「担任、はじめました。」（無料・ブラウザで遊べる）｜シミュラボ'
DESC = 'くじ引きで決まった5年2組の担任になって、1年をすごす学級担任シミュレーションゲーム。掲示物、毎週の出来事、放課後の使い方を選んで、信頼・学力・道徳を守ります。選び方をまちがえると、生活指導の案件、残業、そして学級崩壊。無料・登録なし、スマホでも遊べます。'

KIDS = [
 ('aoi', '水野 あおい', 'みずの', 'まとめ役', '#4d9ed0', 'しっかり者。「だいじょうぶです」が口ぐせ。', '助けを求めるのが、いちばん苦手。'),
 ('hayato', '大森 はやと', 'おおもり', 'ムードメーカー', '#e2a91f', '教室を1秒で笑わせる。授業も1秒で止める。', '静かな日ほど、よく見てあげたい。'),
 ('rio', '神崎 りお', 'かんざき', '空気をにぎる人', '#8a6cc4', '一言も言わずに、クラスの空気を変える。', '強く見える子ほど、こわがっている。'),
 ('taiga', '鬼塚 たいが', 'おにづか', '力のリーダー', '#cf3f3a', 'カッとなる。でも、情にあつい。', '怒りの下に、いつも理由がある。'),
 ('natsuki', '早川 なつき', 'はやかわ', '運動のエース', '#2f6db5', '負けずぎらい。全力しか知らない。', '「勝つ」以外の役わりを、わたしてみる。'),
 ('sora', '小野寺 そら', 'おのでら', '', '#3aa0c8', 'じっとしていられない。ひらめきは天才的。', '注意の回数より、仕組みを一つ。'),
 ('shun', '佐伯 しゅん', 'さえき', '', '#3b4a7a', '塾で夜がおそい優等生。98点で落ちこむ。', '「まちがい」を、おもしろがってみせる。'),
 ('yuki', '白川 ゆき', 'しらかわ', '', '#8b97a6', '朝、教室に入れない日がある。', '急がせない。安心できる場所を、一つ。'),
 ('linh', 'グエン・リン', '', '', '#e07b2c', 'ベトナムから転入。日本語は勉強中。', '話せることと、教科書がわかることは、べつ。'),
 ('misaki', '高木 みさき', 'たかぎ', '', '#c4485b', '「先生、あのね！」と、何でも知らせに来る。', '正しさを、やさしさに変える手つだいを。'),
 ('kei', '森下 けい', 'もりした', '', '#7a5a44', '本ばかり読む、もの静かな観察者。', '一人でいる時間を、守る。'),
 ('yuta', '春日 ゆうた', 'かすが', '', '#9c4a52', '弟と妹を送ってから来る。よく遅刻する。', '「おそい」の前に、「来てくれた」。')]
ADULTS = [('tadokoro', '田所先生', '学年主任', '#a8434f', 'こまったときの味方。金曜日に、一言くれる。'), ('hasumi', '蓮見教頭', '教頭', '#5f6b7a', '締め切りと、大事な話を、いっしょに持ってくる。'), ('aizawa', '相沢先生', 'となりの1組', '#2f5f9a', '同じ学年の担任。となりの教室は、いつも楽しそう。'), ('mishima', '三島先生', '保健室', '#5b9fb8', '子どもの顔色も、あなたの顔色も、見ている。'), ('gouda', '剛田先生', '生活指導主任', '#2b4a86', '廊下から声がする。じつは、涙もろい。')]
SC = [('gate', '4月、桜の校門'), ('staffn', '夜の職員室。机の上は、紙の山'), ('ground', '運動会の運動場'), ('hall', '朝の廊下'), ('hoken', '保健室'), ('camp', '林間学校の、キャンプファイヤー'), ('gym', '体育館。6年生を送る会'), ('lot', '金曜日の夜。車が、1台だけ'), ('bad', '荒れてしまった、5年2組')]
FAQ = [
 ('無料ですか？登録はいりますか？', '無料です。登録もアプリも要りません。「はじめる」をおすと、そのまま遊べます。'),
 ('1回、どのくらいかかりますか？', '1年間（24週）で45〜60分くらい、「1学期だけ」（10週）なら20分くらいです。読む速さで変わります。1週ごとに自動で保存されるので、とちゅうでやめても、つづきから遊べます。'),
 ('スマホでも遊べますか？', '遊べます。縦でも横でも遊べます。「はじめる」をおすと、画面いっぱいに広がります。'),
 ('学級崩壊したら、最初からやり直しですか？', 'いいえ。通知表に「分かれ道だった、3つの選択」が出ます。その週から、やり直せます。'),
 ('先生になったことがなくても、遊べますか？', '遊べます。学校の言葉は、せりふの中で分かるように書いています。子どもの側から見ていた教室が、教卓の側からどう見えるかを、ためしてみてください。'),
 ('この選び方をすれば、本当の学級もうまくいきますか？', 'いいえ。ゲームなので、出来事も点数も、分かりやすくしてあります。本当の学級には、正解の一覧はありません。気になることがあるときは、同じ学年の先生や管理職に、早めに相談してください。'),
 ('登場する学校や子どもは、本物ですか？', '本物ではありません。学校も、子どもも、先生も、出来事も、このゲームのために作りました。人物の絵はChatGPT、音楽はElevenLabsで作り、教室や校庭は、プログラムで組み立てた3Dです。'),
 ('入れた名前は、どこかに送られますか？', '送られません。名前も、遊んだ記録も、あなたの端末の中だけに保存されます。')]
REFS = [
 ('埼玉県教育委員会「学級運営等の改善を図るための指導事例集」（国の委託研究「学級経営の充実に関する調査研究」2000年の要点をのせた資料）', 'https://www.pref.saitama.lg.jp/documents/26960/419854.pdf'),
 ('文部科学省「教員勤務実態調査（令和4年度）集計【確定値】」', 'https://www.mext.go.jp/content/000289497.pdf'),
 ('文部科学省「生徒指導提要（改訂版）」（不適切な指導と考えられ得る例・105ページ）', 'https://www.mext.go.jp/content/20230220-mxt_jidou01-000024699-201-1.pdf'),
 ('文部科学省「いじめ防止対策推進法」（第22条・第23条）', 'https://www.mext.go.jp/a_menu/shotou/seitoshidou/1337278.htm')]
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
def kid(i, n, y, lead, c, d, hint):
    nm = f'<ruby>{n}<rt>{y}</rt></ruby>' if y else n
    return f'<li style="--pc:{c}"><img src="img/c/{i}_n.webp" alt="{n}{"（" + lead + "）" if lead else ""}" width="150" height="256" loading="lazy"><div><h3>{nm}</h3>{f"<b>{lead}</b>" if lead else ""}<p>{d}</p><p class="hi">{hint}</p></div></li>'
def ad(i, n, r, c, d): return f'<li style="--pc:{c}"><img src="img/c/{i}_n.webp" alt="{n}（{r}）" width="150" height="256" loading="lazy"><div><h3>{n}</h3><b>{r}</b><p>{d}</p></div></li>'
MODS = ['core.js', 'data/ev_fixed.js', 'data/ev_chara.js', 'data/ev_pool.js', 'data/cast.js', 'data/boards.js', 'data/weeks.js', 'data/texts.js', 'art.js', 'decals.js', 'geo.js', 'world.js', 'scenes.js', 'sound.js', 'card.js', 'font.js', 'game.js']
# 読みこみ中の画面（ゲームが動きだすまでの間も出す）と、部品の先読み
LD = re.search(r'<div class="g-ld">.*?</div></div>', (D / 'game.js').read_text(encoding='utf-8'))[0]
PRE = '<link rel="modulepreload" href="../../assets/three/three.module.js">' + ''.join(f'<link rel="modulepreload" href="{m}?v={h(m)}">' for m in ('game.js', 'world.js', 'scenes.js', 'geo.js', 'core.js'))
imap = {'imports': {'./' + m: f'./{m}?v={h(m)}' for m in MODS}}
ld = lambda o: '    <script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>\n'
APP = {'@context': 'https://schema.org', '@type': ['WebApplication', 'VideoGame'], 'name': NAME, 'alternateName': '学級担任シミュレーションゲーム', 'url': U, 'description': DESC, 'image': 'https://shimulabo.com/ogp/gakkyu-tannin.png', 'applicationCategory': 'GameApplication', 'operatingSystem': 'Any', 'gamePlatform': ['パソコンのブラウザ', 'スマートフォンのブラウザ'], 'genre': ['シミュレーションゲーム', '学校'], 'inLanguage': 'ja', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}, 'publisher': {'@type': 'Organization', 'name': 'シミュラボ', 'url': 'https://shimulabo.com/'}}
BC = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'ホーム', 'item': 'https://shimulabo.com/'}, {'@type': 'ListItem', 'position': 2, 'name': '学級担任シミュレーションゲーム', 'item': U}]}
FQ = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
base = pathlib.Path('sims/hatsukoi-school/index.html').read_text(encoding='utf-8')
HEADER = re.search(r'<header class="site-header">.*?</header>', base, re.S)[0]; FOOTER = re.search(r'<footer class="site-footer">.*?</footer>', base, re.S)[0]; REQ = re.search(r'  <section class="req-banner">.*?</section>', base, re.S)[0]
fig = lambda n, alt, cap: f'<figure class="gtp-f"><img src="img/ss/{n}.webp" alt="{alt}" width="1280" height="720" loading="lazy"><figcaption>{cap}</figcaption></figure>'
html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <!-- seo-head -->
    <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
    <link rel="icon" type="image/png" sizes="32x32" href="../../favicon-32x32.png">
    <link rel="icon" type="image/png" sizes="16x16" href="../../favicon-16x16.png">
    <link rel="apple-touch-icon" href="../../apple-touch-icon.png">
    <meta property="og:site_name" content="シミュラボ">
    <meta property="og:url" content="{U}">
    <meta property="og:image" content="https://shimulabo.com/ogp/gakkyu-tannin.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="https://shimulabo.com/ogp/gakkyu-tannin.png">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta property="og:title" content="担任、はじめました。｜学級担任シミュレーションゲーム">
<meta property="og:description" content="30人の1年を、あずかる。学級崩壊させずに、3月まで行けるか。無料・登録なし、ブラウザで遊べます。">
<meta property="og:type" content="website">
<link rel="stylesheet" href="../../assets/style.css?v=4">
<link rel="stylesheet" href="style.css?v={h('style.css')}">
<link rel="stylesheet" href="page.css?v={h('page.css')}">
<script type="importmap">{json.dumps(imap)}</script>
{PRE}
<link rel="modulepreload" href="../../assets/three/three.module.js">
    <!-- seo-internal -->
    <link rel="canonical" href="{U}">
    <meta property="og:locale" content="ja_JP">
    <meta name="robots" content="index,follow">
{ld(APP)}{ld(BC)}{ld(FQ)}    <!-- ga4 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
    <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
    <!-- adsense -->
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4521532459480990"
         crossorigin="anonymous"></script>
</head>
<body>

{HEADER}

<main class="wrap">

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>教員・先生<span>›</span><span class="cur">学級担任シミュレーションゲーム</span></nav>

  <div class="sim-head">
    <div class="cat">教員・先生</div>
    <h1>担任、はじめました。<small class="gtp-h1">学級崩壊させずに1年をすごす、学級担任シミュレーションゲーム</small></h1>
    <p class="lead">くじ引きで決まった30人。あなたは、今日から5年2組の担任です。</p>
  </div>

  <div class="g-root gtp-box" id="gt">{LD}</div>

  <div class="gtp-share"><span id="shareCount" class="share-count" style="display:none"></span>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 でシェア</button><button class="btn btn-ghost" id="copyBtn">URLをコピー</button></div></div>

  <article class="article">

    <h2>遊び方</h2>
    <p>3月31日の職員室で、3つの封筒から1つを選ぶところから始まります。どのクラスになるかは、くじ引きです。リーダー役の子も、クラスのようすも、毎回ちがいます。</p>
    <div class="tbl-scroll"><table class="seo-table gtp-nw"><thead><tr><th>いつ</th><th>すること</th><th>ポイント</th></tr></thead><tbody>
      <tr><td>月曜日</td><td>教室のうしろにはる掲示物を、1つ選ぶ</td><td>5週間、じわじわ効く。逆効果のものもある</td></tr>
      <tr><td>1週間</td><td>クラスで起きた出来事に、答えを選ぶ</td><td>小さな選択が、何週間もあとに返ってくる</td></tr>
      <tr><td>放課後</td><td>授業の準備、保護者への電話、相談、帰る、から2つ</td><td>生活指導の案件が入った日は、1つだけ</td></tr>
      <tr><td>金曜日</td><td>1週間のふりかえり。何時に学校を出たかも出る</td><td>月の時間外が45時間をこえると、体力がけずられる</td></tr>
    </tbody></table></div>
    {fig('board', '教室のうしろの壁に、今週の掲示物を1つ選ぶ画面。忘れ物チェック表、声のものさし、学級目標がならぶ', '月曜日の画面。名前入りの「忘れ物チェック表」を、はるか、はらないか。')}
    <p>1年間は24週です。時間がないときは、4月から7月までの「1学期だけ」も選べます。パソコンでは、クリックかスペースキーで進み、数字のキーで答えを選べます。</p>

    <h2>何をまちがえると、学級崩壊する？</h2>
    <p>画面の左の色えんぴつが、5年2組のいまのようすです。<b>信頼・学力・道徳のどれかが赤い線（15）まで減るか、「ギスギス」が92をこえると、学級崩壊です。</b>1回だけ、立て直しの話し合いが開かれます。そこから、もう一度くずれると、終わりです。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>はかるもの</th><th>減る・ふえるきっかけ</th><th>くずれると</th></tr></thead><tbody>
      <tr><td>信頼</td><td>話を聞かずに決めつける、約束を忘れる</td><td>学級崩壊</td></tr>
      <tr><td>学力</td><td>授業の準備をしない週がつづく</td><td>学級崩壊</td></tr>
      <tr><td>道徳</td><td>いやな言葉や、仲間はずれを見すごす</td><td>学級崩壊</td></tr>
      <tr><td>ギスギス</td><td>怒鳴る、比べる、後回しにする</td><td>案件がふえる。92で学級崩壊</td></tr>
      <tr><td>保護者の信頼</td><td>連絡がおそい、悪いことだけ電話する</td><td>臨時の保護者会</td></tr>
      <tr><td>体力</td><td>残業、一人でかかえこむ</td><td>先生が、休むことになる</td></tr>
    </tbody></table></div>
    {fig('choice', '9月1日の教室。空いたままの席を見て、どう動くかを選ぶ画面。4枚の付箋に、4つの答えがならぶ', '9月1日。空いたままの席が、一つだけある。先生は、どう動く？')}
    {fig('after', '放課後の画面。生活指導の案件が入ったため、できることは1つだけで、「帰る」が選べない', '案件が入った日の放課後。もう18時をすぎていて、「帰る」は選べない。')}

    <h2>12人の子どもたち</h2>
    {fig('roster', 'くじ引きで決まった5年2組の名簿。6人の子どもの顔と、去年の担任のメモがならぶ', 'くじ引きのあとに出る名簿。去年の担任のメモが、空白のこともある。')}
    <p>5年2組は30人です。くじ引きのたびに、下の12人の中から何人かが入ります。上の5人は、クラスの空気を動かすリーダー役です。</p>
    <ul class="gtp-cast">{''.join(kid(*k) for k in KIDS)}</ul>
    <h3>学校の大人たち</h3>
    <ul class="gtp-cast">{''.join(ad(*k) for k in ADULTS)}</ul>

    <h2>「きびしいだけの先生」は、平均7週で学級崩壊した</h2>
    <p>選び方のくせを決めて、コンピューターに1年間を2,000回ずつ遊ばせました。3月の修了式まで行けた割合は、こうなりました。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>選び方</th><th>3月まで行けた</th><th>学級崩壊</th><th>先生が休む</th><th>つづいた週（平均）</th></tr></thead><tbody>
      <tr><td>きびしく叱る答えばかり選ぶ</td><td>0%</td><td>99.2%</td><td>0.8%</td><td>6.8週</td></tr>
      <tr><td>一人でかかえこむ答えばかり選ぶ</td><td>0%</td><td>89.5%</td><td>10.4%</td><td>8.0週</td></tr>
      <tr><td>何でも許す答えばかり選ぶ</td><td>0%</td><td>92.1%</td><td>7.9%</td><td>9.3週</td></tr>
      <tr><td>でたらめに選ぶ</td><td>0.5%</td><td>86.9%</td><td>12.7%</td><td>10.5週</td></tr>
      <tr><td>2回に1回、いい答えを選ぶ</td><td>67.8%</td><td>7.8%</td><td>24.4%</td><td>21.7週</td></tr>
      <tr><td>10回に3回、まちがえる</td><td>95.9%</td><td>0.1%</td><td>4.0%</td><td>23.7週</td></tr>
      <tr><td>10回に1回、まちがえる</td><td>100%</td><td>0%</td><td>0%</td><td>24週</td></tr>
    </tbody></table></div>
    <p>まちがえない先生でなくても、だいじょうぶです。3割まちがえても、ほとんどの場合、3月まで行けました。あぶないのは、同じくせで選びつづけることです。</p>
    <p class="note">このゲームの設定で計算した結果です。本当の学級で起こる割合ではありません。「いい答え」は、そのときのクラスのようすに合わせて、点がいちばん高くなる答えです。くせで選ぶ先生も、10回に2回くらいは、ほかの答えを選びます。</p>

    <h2>背景は、ぜんぶ3Dの学校</h2>
    <p>教室、職員室、保健室、体育館。机も、桜も、散らかったプリントも、プログラムで組み立てた3Dです。クラスのギスギスが上がると、教室の机は乱れ、掲示物には落書きがふえていきます。</p>
    <div class="gtp-sc">{''.join(f'<figure><img src="img/ss/{i}.webp" alt="{t}（3D）" width="960" height="540" loading="lazy"><figcaption>{t}</figcaption></figure>' for i, t in SC)}</div>

    <h2>本当の学級崩壊は、どんなときに起きる？</h2>
    <p>国の委託で、学級がうまく機能しなくなった小学校の<b>150学級</b>をくわしく調べた研究があります（2000年に最終報告）。担任の性別・学年・学級の人数とのはっきりした関係は、見つかりませんでした。150学級の内わけでは、5年生が43学級で、いちばん多くなっています。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>見られた要因（1学級に平均3つほど）</th><th>学級の数</th></tr></thead><tbody>
      <tr><td>教師の学級経営が、柔軟性を欠いている</td><td>104</td></tr>
      <tr><td>授業の内容と方法に、不満をもつ子がいる</td><td>96</td></tr>
      <tr><td>いじめなどへの対応がおくれた</td><td>51</td></tr>
      <tr><td>校長のリーダーシップや、校内の連携ができていない</td><td>51</td></tr>
      <tr><td>学校と家庭の対話が足りず、対応がおくれた</td><td>47</td></tr>
      <tr><td>特別な配慮や支援が必要な子がいる</td><td>37</td></tr>
    </tbody></table></div>
    <p>報告書は、「先生の責任が7割」という意味ではない、とことわっています。ほかの先生が担当しても、立て直しがとてもむずかしかった例が、3割ほどありました。大切だとされたのは、早めの対応と、校内や家庭との協力です。ゲームで「一人でかかえこむ」がいちばん損になるのは、この研究を手がかりにしています。</p>
    <p>「大声で怒鳴る」は、国の手引き「生徒指導提要」で、不適切な指導と考えられ得る例にあげられています。いじめが疑われるときは、学校が事実を確かめ、教育委員会などの設置者に報告することが、法律で決まっています。担任が一人で決めることでは、ありません。</p>

    <h2>先生の1日は、10時間45分</h2>
    <p>国の調査では、小学校の先生が平日に学校で働く時間は、平均<b>10時間45分</b>でした（2022年度の10・11月）。6年前より30分へっています。それでも、決まった勤務時間の7時間45分より、3時間長くなっています。ゲームの金曜日に出る退勤時刻は、この数字に近くなるように決めました。</p>
    {fig('friday', '金曜日のふりかえりの画面。退勤は19時11分。駐車場に、車が1台', '金曜日の画面。夜の駐車場に、自分の車だけがのこっている。')}

    <h2>6つの結末と、6つの先生タイプ</h2>
    <p>最後に、1年の成績が通知表になって出ます。S「伝説の5年2組」、A「笑い声のする教室」、B「でこぼこの、ゴール」、C「毎日が、綱わたり」、それに「学級崩壊」と「先生の、お休み」の6つです。選び方のくせから、「号令一発タイプ」「ぜんぶ背負うタイプ」など、6つの先生タイプも分かります。通知表は、画像で保存できます。</p>
    <p>子どもとのきずなが深まっていると、修了式の日に、手紙がとどきます。</p>

    <h2>はじめて担任をもつ先生へ</h2>
    <p>4月の前に、一度くずしてみてください。失敗しても、だれも傷つかない場所で、「あ、これは早く相談するやつだ」と気づけます。学年の先生と見くらべながら遊ぶと、選び方のちがいが、そのまま話のたねになります。ゲームの出来事を、実際の学級ではどう考えるかは、先生向けサイトでくわしく説明しています。</p>
    <a class="gtp-pi" href="{PIYO}" target="_blank" rel="noopener"><b>学級崩壊を防ぐ、4月からの動き方</b><small>ひよっこ教員向上委員会（先生向けサイト）</small></a>

    <h2>よくある質問</h2>
    <dl class="faq">{''.join(f'<dt>{q}</dt><dd>{a}</dd>' for q, a in FAQ)}</dl>

    <h2>参考にした資料</h2>
    <ul class="seo-refs">{''.join(f'<li>{t}<br><a href="{u}" target="_blank" rel="noopener">{u}</a></li>' for t, u in REFS)}</ul>
  </article>

  <nav class="related" aria-label="related">
    <h2>関連するシミュレーター</h2>
    <div class="related-grid">__REL__</div>
  </nav>

{REQ}

</main>

{FOOTER}

<script type="module">
import {{ Game }} from './game.js';
const g = new Game(document.getElementById('gt'), {{ links: '<a href="{PIYO}" target="_blank" rel="noopener">学級崩壊を防ぐ考え方は、ひよっこ教員向上委員会で</a>' }});
g.run(g.title);
</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>(()=>{{const u='{U}',t='担任、はじめました。\\n学級崩壊させずに、3月まで行けるか。学級担任シミュレーションゲーム\\n#担任はじめました';document.getElementById('shareBtn').addEventListener('click',()=>open('https://twitter.com/intent/tweet?text='+encodeURIComponent(t+'\\n')+'&url='+encodeURIComponent(u),'_blank','noopener'));const c=document.getElementById('copyBtn');c.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(u);c.textContent='コピーしました';setTimeout(()=>c.textContent='URLをコピー',1800);}}catch(e){{prompt('このURLをコピーしてください',u);}}}});}})();
ShareCounter.initSim({{ simId:'gakkyu-tannin', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
'''
idx = pathlib.Path('index.html').read_text(encoding='utf-8'); cards = {}
for m in re.finditer(r"\{ href: 'sims/([\w-]+)/', emoji: '([^']+)', title: '([^']+)'", idx): cards[m[1]] = (m[2], m[3])
want = [k for k in ['sensei-ni-nattara', 'class-gae-3d', 'kyoushitsu-3d', 'gakkou-tsukuru', 'hatsukoi-school', 'ryuseibin-shooting'] if k in cards and pathlib.Path('sims', k, 'index.html').exists()][:6]
html = html.replace('__REL__', ''.join(f'<a class="related-card" href="../{k}/"><span class="e">{cards[k][0]}</span><span>{cards[k][1]}</span></a>' for k in want))
(D / 'index.html').write_text(html, encoding='utf-8', newline='\n')
# play.html（埋めこみ用）の ?v= もそろえる
p = (D / 'play.html').read_text(encoding='utf-8')
p = re.sub(r'<link rel="stylesheet" href="style\.css[^"]*">(\n<script type="importmap">.*?</script>)?', f'<link rel="stylesheet" href="style.css?v={h("style.css")}">\n<script type="importmap">{json.dumps(imap)}</script>', p, count=1, flags=re.S)
p = re.sub(r'(?:<link rel="modulepreload"[^>]*>)+\n', '', p); p = p.replace('</script>\n<style>', '</script>\n' + PRE + '\n<style>', 1); p = re.sub(r'<div id="gt" class="g-root">.*?</div>\n(?=<script type="module">)', lambda m: '<div id="gt" class="g-root">' + LD + '</div>\n', p, flags=re.S)
(D / 'play.html').write_text(p, encoding='utf-8', newline='\n')
print('ok', len(html), 'rel', want)
