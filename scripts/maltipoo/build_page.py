# sims/maltipoo-kurasu/index.html を作り、play.html の ?v= をそろえる。リポジトリの一番上で  python -X utf8 scripts/maltipoo/build_page.py
# お金の計算は core.js、数字のもとは E:/マルプーゲーム/research と 記憶 project_maltipoo-kurasu を見る
import hashlib, json, re, pathlib
D = pathlib.Path('sims/maltipoo-kurasu'); U = 'https://shimulabo.com/sims/maltipoo-kurasu/'; LM = 'https://lattemille.com/dog-life-simulation/'
h = lambda p: hashlib.md5((D / p).read_bytes()).hexdigest()[:8]
NAME = 'マルプーと、暮らしたら。'
TITLE = '犬を飼うシミュレーションゲーム「マルプーと、暮らしたら。」（無料・ブラウザで遊べる）｜シミュラボ'
DESC = 'ペットショップでの出会いから、15年のお別れまで。5色のマルプーから1匹を選んで名前をつけ、散歩・病院・お金をやりくりする、3Dの犬の育成シミュレーションゲーム。犬と人のしあわせ度、生涯でかかるお金が分かります。無料・登録なし、スマホでも遊べます。'
COATS = [('cream', 'クリーム', '#e2c48c', 'バニラみたいな、やさしい色', 235000), ('white', 'ホワイト', '#a9b6bf', '雪みたいに、まっしろ', 228000), ('apricot', 'アプリコット', '#dc9a48', 'あたたかい、あんず色', 230000), ('red', 'レッド', '#b05f34', '深くて、つややかな赤茶', 248000), ('silver', 'シルバー', '#7f8794', '大人っぽい、けむりの色', 268000)]
SC = [('spring', '春の散歩道。川ぞいの桜'), ('summer', '夏の夕方。地面が冷えてから'), ('autumn', '秋の、落ち葉の道'), ('winter', '雪の日の、さんぽ道'), ('run', 'ドッグランで、追いかけっこ'), ('sea', '朝の砂浜'), ('cafe', '犬と行けるカフェ'), ('vet', '動物病院の診察台'), ('night', '夜の居間。ランプのそばで')]
FAQ = [
 ('無料ですか？登録はいりますか？', '無料です。登録もアプリもいりません。「子犬に会いにいく」をおすと、そのまま始まります。'),
 ('1回、どのくらいかかりますか？', '子犬の時期からお別れまで遊んで、20〜40分くらいです。読む速さで変わります。1年ごとに自動で保存されるので、とちゅうでやめても、つづきから遊べます。'),
 ('スマホでも遊べますか？', '遊べます。縦でも横でも遊べます。3Dの画面なので、古い端末では動きがおそくなることがあります。'),
 ('犬が亡くなる場面はありますか？', '選べます。はじめに「お別れまで見る」と「15歳の誕生日まで」のどちらかを選びます。つらいときは、誕生日で終わるほうを選んでください。'),
 ('かかるお金は、本当の金額ですか？', 'ペットフード協会やアニコム損保などの調査をもとに、遊びやすい数字にまとめたものです。実際の金額は、住んでいる場所・病院・犬の体の状態で変わります。'),
 ('病気の場面の対応は、そのまままねしていいですか？', 'いいえ。ゲームなので、分かりやすくしてあります。犬のようすが気になるときは、早めに動物病院に相談してください。'),
 ('つけた名前は、どこかに送られますか？', '送られません。名前も、遊んだ記録も、あなたの端末の中だけに保存されます。')]
REFS = [
 ('ペットフード協会「2025年 全国犬猫飼育実態調査」（平均寿命、生涯の必要経費、飼ってよかったこと）', 'https://petfood.or.jp/data-chart/'),
 ('アニコム損害保険「ペットにかける年間支出調査 2025」', 'https://prtimes.jp/main/html/rd/p/000000247.000028421.html'),
 ('第一アイペット損害保険「犬の診療費の例」', 'https://www.ipet-ins.com/dog-insurance/cost/'),
 ('ペットミー「マルプーの子犬」（子犬の平均価格。2026年11月に確認）', 'https://petmi.jp/dog/kind-182/')]
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
MODS = ['core.js', 'texts.js', 'decals.js', 'geo.js', 'world.js', 'scenes.js', 'dog.js', 'stage.js', 'sound.js', 'card.js', 'game.js']
LD = re.search(r'<div class="g-ld">.*?</div></div>|<div class="g-ld">.*?</p></div>|<div class="g-ld"><div>.*?</div>.*?</div>', (D / 'game.js').read_text(encoding='utf-8'))[0]
imap = {'imports': {'./' + m: f'./{m}?v={h(m)}' for m in MODS}}
PRE = '<link rel="modulepreload" href="../../assets/three/three.module.js">' + ''.join(f'<link rel="modulepreload" href="{m}?v={h(m)}">' for m in ('game.js', 'world.js', 'scenes.js', 'geo.js', 'dog.js', 'stage.js', 'core.js'))
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&display=swap">'
ld = lambda o: '    <script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>\n'
APP = {'@context': 'https://schema.org', '@type': ['WebApplication', 'VideoGame'], 'name': NAME, 'alternateName': '犬を飼うシミュレーションゲーム', 'url': U, 'description': DESC, 'image': 'https://shimulabo.com/ogp/maltipoo-kurasu.png', 'applicationCategory': 'GameApplication', 'operatingSystem': 'Any', 'gamePlatform': ['パソコンのブラウザ', 'スマートフォンのブラウザ'], 'genre': ['シミュレーションゲーム', '育成ゲーム', '犬'], 'inLanguage': 'ja', 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'JPY'}, 'publisher': {'@type': 'Organization', 'name': 'シミュラボ', 'url': 'https://shimulabo.com/'}}
BC = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'ホーム', 'item': 'https://shimulabo.com/'}, {'@type': 'ListItem', 'position': 2, 'name': '犬を飼うシミュレーションゲーム', 'item': U}]}
FQ = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}
base = pathlib.Path('sims/hatsukoi-school/index.html').read_text(encoding='utf-8')
HEADER = re.search(r'<header class="site-header">.*?</header>', base, re.S)[0]; FOOTER = re.search(r'<footer class="site-footer">.*?</footer>', base, re.S)[0]; REQ = re.search(r'  <section class="req-banner">.*?</section>', base, re.S)[0]
fig = lambda n, alt, cap: f'<figure class="mp-f"><img src="img/ss/{n}.webp" alt="{alt}" width="1280" height="720" loading="lazy"><figcaption>{cap}</figcaption></figure>'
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
    <meta property="og:image" content="https://shimulabo.com/ogp/maltipoo-kurasu.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:image" content="https://shimulabo.com/ogp/maltipoo-kurasu.png">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta property="og:title" content="マルプーと、暮らしたら。｜犬を飼うシミュレーションゲーム">
<meta property="og:description" content="出会いの日から、15年。この子を、どれだけしあわせにできるだろう。無料・登録なし、ブラウザで遊べます。">
<meta property="og:type" content="website">
{FONT}
<link rel="stylesheet" href="../../assets/style.css?v=4">
<link rel="stylesheet" href="style.css?v={h('style.css')}">
<link rel="stylesheet" href="page.css?v={h('page.css')}">
<script type="importmap">{json.dumps(imap)}</script>
{PRE}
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

  <nav class="breadcrumb" aria-label="breadcrumb"><a href="../../">ホーム</a><span>›</span>ペット<span>›</span><span class="cur">犬を飼うシミュレーションゲーム</span></nav>

  <div class="sim-head">
    <div class="cat">ペット</div>
    <h1>マルプーと、暮らしたら。<small class="mp-h1">出会いから15年。犬を飼うシミュレーションゲーム</small></h1>
    <p class="lead">ペットショップで、目が合った子犬。名前をつけて、いっしょに年をとっていくゲームです。</p>
  </div>

  <div class="g-root mp-box" id="gt">{LD}</div>

  <div class="mp-share"><span id="shareCount" class="share-count" style="display:none"></span>
    <div class="share-row"><button class="btn btn-x" id="shareBtn">𝕏 でシェア</button><button class="btn btn-ghost" id="copyBtn">URLをコピー</button></div></div>

  <article class="article">

    <h2>遊び方</h2>
    <p>はじめに、5色のマルプーから1匹を選び、名前と性格を決めます。おむかえにかかったお金の明細を見たら、いっしょの暮らしの始まりです。</p>
    <div class="tbl-scroll"><table class="seo-table mp-nw"><thead><tr><th>いつ</th><th>すること</th><th>ポイント</th></tr></thead><tbody>
      <tr><td>毎回</td><td>散歩、遊び、お手入れ、おでかけ、健康診断などから、2つ選ぶ</td><td>同じことを2回つづけると、うれしさは半分くらい</td></tr>
      <tr><td>散歩のとちゅう</td><td>「もう少し歩く」か「帰ろう」を選ぶ</td><td>歩かせすぎると、バテて動けなくなる</td></tr>
      <tr><td>出来事</td><td>誤飲、骨折、かみなり、留守番、白い毛。どうするかを選ぶ</td><td>前の選択が、何年もあとに返ってくる</td></tr>
      <tr><td>1年の終わり</td><td>その年にかかったお金を、レシートで見る</td><td>ごはん・カット・保険を見直せる</td></tr>
    </tbody></table></div>
    {fig('home', '昼の居間。青緑のじゅうたんの上で、クリーム色のマルプーがこちらを見ている。右に、きょうすることを選ぶボタンがならぶ', 'きょう、いっしょにすることを2つ選ぶ。犬をさわると、なでられる。')}

    <h2>5色のマルプー</h2>
    <p>どの色も、体の強さは同じです。ちがうのは、おむかえの値段だけ。性格は「げんきいっぱい」「あまえんぼう」「おっとり」「こわがり」から選べます。</p>
    <ul class="mp-cast">{''.join(f'<li style="--pc:{c}"><img src="img/c/{i}_sit.webp" alt="{n}のマルプー" width="400" height="400" loading="lazy"><div><h3>{n}</h3><p>{d}</p><b>{p:,}円</b></div></li>' for i, n, c, d, p in COATS)}</ul>
    <p class="note">値段は、このゲームの中の金額です。子犬の販売サイトの平均価格を見て決めました。</p>

    <h2>何にいくらかかる？</h2>
    <p>ゲームでは、おむかえの日に<b>約30万円</b>、そのあと毎年<b>約20万〜40万円</b>がかかります。大きな病気やけがが重なった年は、50万円近くになることもあります。</p>
    {fig('receipt', 'おむかえの日の明細。子犬の代金、ワクチン、登録、サークル、キャリーバッグなどが、レシートのようにならぶ', 'おむかえの日の明細。子犬の代金のほかに、最初の月だけで約6.6万円。')}
    <p>実際の調査では、犬の生涯にかかるお金は平均<b>278万4,190円</b>、マルプーくらいの大きさの超小型犬では<b>300万2,239円</b>でした（ペットフード協会、2025年）。月ごと・年ごとの内わけや、費用をおさえるコツは、ラテミルブログの特設ページにまとめています。</p>
    <a class="mp-lm" href="{LM}" target="_blank" rel="noopener"><img src="img/c/cream_bliss.webp" alt="" width="400" height="400" loading="lazy"><span><b>犬を飼うと、いくらかかる？ 費用と準備のまとめ</b><small>ラテミルブログ（マルプーと暮らすブログ）</small></span></a>

    <h2>どう暮らすと、しあわせになる？</h2>
    <p>くらし方のくせを決めて、コンピューターに400回ずつ遊ばせました。</p>
    <div class="tbl-scroll"><table class="seo-table"><thead><tr><th>くらし方</th><th>点（1,000点満点）</th><th>犬のしあわせ</th><th>寿命</th><th>生涯のお金</th></tr></thead><tbody>
      __SIM__
    </tbody></table></div>
    <p>お金をかければ点が上がる、というゲームではありません。ごはんもカットもいちばん安い組み合わせで、保険に入らなくても、いっしょに歩いて、遊んで、お手入れをつづけた子は、しあわせに暮らしました。いちばん点が低かったのは、毎回ごちそうだけをあげた子です。いっぽう、寿命がいちばん長かったのは、健康診断もつづけた子でした。</p>
    <p class="note">このゲームの設定で計算した結果です。本当の犬の寿命や費用の割合ではありません。</p>

    <h2>部屋も、散歩道も、ぜんぶ3D</h2>
    <p>居間、ペットショップ、桜の川ぞい、ドッグラン、海。家具も、草むらも、犬の毛の1本1本も、プログラムで組み立てた3Dです。犬は、飛びはねて、しっぽをふり、つかれると舌を出します。</p>
    <div class="mp-sc">{''.join(f'<figure><img src="img/ss/{i}.webp" alt="{c}（3D）" width="960" height="540" loading="lazy"><figcaption>{c}</figcaption></figure>' for i, c in SC)}</div>

    <h2>犬と暮らすと、人はどう変わる？</h2>
    <p>犬を飼っている1,260人にきいた調査では、飼ってよかったこととして、<b>「毎日の生活が楽しくなった」が40.3%</b>、「心おだやかに過ごせる日が増えた」が37.9%、「気持ちが明るくなった」が33.8%でした（ペットフード協会、2025年）。ゲームの「あなたのしあわせ度」は、この答えを手がかりに作っています。お金や病気でへることもありますが、犬がしあわせだと、いっしょに上がっていきます。</p>

    <h2>犬を飼うか、まよっている人へ</h2>
    <p>先に、ゲームで15年を過ごしてみてください。どのくらいお金がかかるのか、急な病院代を出せるのか、旅行や出張のときはどうするのか。家族で遊ぶと、「うちなら、どうする？」の話し合いになります。</p>

    <h2>よくある質問</h2>
    {''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in FAQ)}

    <h2>参考にした資料</h2>
    <ul class="seo-refs">{''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(t)}</a></li>' for t, u in REFS)}</ul>
    <p class="note">登場する店・病院・犬は、すべて架空です。__CREDIT__犬と部屋は、プログラムで組み立てた3Dです。</p>
  </article>

  <section class="related"><h2>ほかのシミュレーションも</h2><div class="related-grid">__REL__</div></section>

{REQ}

</main>

{FOOTER}

<script type="module">
import {{ Game }} from './game.js';
const g = window.__g = new Game(document.getElementById('gt'), {{ links: '<a class="lk" href="{LM}" target="_blank" rel="noopener">犬を飼うお金と準備を、ラテミルブログでくわしく読む</a>' }});
g.start();
</script>
<script src="../../assets/share-counter.js?v=4"></script>
<script>(()=>{{const u='{U}',t='マルプーと、暮らしたら。\\n出会いから15年。この子を、どれだけしあわせにできるだろう。犬を飼うシミュレーションゲーム\\n#マルプーと暮らしたら';document.getElementById('shareBtn').addEventListener('click',()=>open('https://twitter.com/intent/tweet?text='+encodeURIComponent(t+'\\n')+'&url='+encodeURIComponent(u),'_blank','noopener'));const c=document.getElementById('copyBtn');c.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(u);c.textContent='コピーしました';setTimeout(()=>c.textContent='URLをコピー',1800);}}catch(e){{prompt('このURLをコピーしてください',u);}}}});}})();
ShareCounter.initSim({{ simId:'maltipoo-kurasu', badgeEl:document.getElementById('shareCount'), shareBtnIds:['shareBtn'] }});</script>
<script src="../../assets/lang-toggle.js?v=4"></script>
</body>
</html>
'''
sim = json.loads(pathlib.Path('scripts/maltipoo/sim.json').read_text(encoding='utf-8'))
html = html.replace('__SIM__', '\n      '.join(f"<tr><td>{r['n']}</td><td>{r['pt']}点</td><td>{r['dog']}</td><td>約{r['life']}歳</td><td>約{r['yen']}万円</td></tr>" for r in sim))
html = html.replace('__CREDIT__', '人物と犬の絵の一部はChatGPT、音楽はElevenLabsで作りました。' if (D / 'img/c/staff_shop.webp').exists() else '音楽はElevenLabsで作りました。')
idx = pathlib.Path('index.html').read_text(encoding='utf-8'); cards = {}
for m in re.finditer(r"\{ href: 'sims/([\w-]+)/', emoji: '([^']+)', title: '([^']+)'", idx): cards[m[1]] = (m[2], m[3])
cards.setdefault('pet-hiyou', ('🐕', 'ペットの生涯費用シミュレーター'))
want = [k for k in ['inu-to-asobu', 'pet-hiyou', 'inu-nadenade', 'gakkyu-tannin', 'tenpo-keiei', 'hatsukoi-school', 'ryuseibin-shooting', 'yuuenchi-tsukuru', 'sensei-ni-nattara'] if k in cards and pathlib.Path('sims', k, 'index.html').exists()][:6]
html = html.replace('__REL__', ''.join(f'<a class="related-card" href="../{k}/"><span class="e">{cards[k][0]}</span><span>{cards[k][1]}</span></a>' for k in want))
(D / 'index.html').write_text(html, encoding='utf-8', newline='\n')
play = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>マルプーと、暮らしたら。｜犬を飼うシミュレーションゲーム</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{U}">
{FONT}
<link rel="stylesheet" href="style.css?v={h('style.css')}">
<script type="importmap">{json.dumps(imap)}</script>
{PRE}
<style>html,body{{margin:0;height:100%;overflow:hidden;background:#fbeed8}}#gt{{position:fixed;inset:0;width:100%;height:100%}}</style>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-R72MT9H7PT"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-R72MT9H7PT");</script>
</head>
<body>
<div id="gt" class="g-root">{LD}</div>
<script type="module">
import {{ Game, pull }} from './game.js';
const g = window.__g = new Game(document.getElementById('gt'), {{ solo: 1, links: '<a class="lk" href="{LM}#hiyou" target="_top">犬を飼うお金と準備を、ラテミルブログでくわしく読む</a>' }});
await pull();
g.start();
</script>
</body>
</html>
'''
(D / 'play.html').write_text(play, encoding='utf-8', newline='\n')
print('ok', len(html), 'LD', len(LD), 'rel', want)
