// 自動で作ったファイル（scripts/ranking_gas/build_shop.mjs）。ここは直さない。ゲームの計算の版 5c2372b2
var TK1 = (function () {
const D = (function () {
// 店舗経営ゲームの設定（ラーメン店）。金額は円、体力は0〜100。
// 街の数字は cities.json（公的データ）。ここにある効き目・確率・値段の幅は、特記がないかぎりゲームの設定。
const START = { y: 2027, mo: 4 };                 // 2027年4月開店
const MONTHS = 120;

const WHO = {
  shugyo: { n: '修業をつんだ職人', d: '有名店で7年働いた。味には自信がある。ネットは苦手。', own: 3000000, loan: 12000000, taste: 63, svc: 46, web: .2, mng: .35 },
  chain:  { n: 'チェーンの元店長', d: '人を動かすのが得意。バイトが辞めにくい。味はこれから。', own: 3500000, loan: 12000000, taste: 53, svc: 64, web: .28, mng: .7 },
  salary: { n: '会社を辞めた人', d: '貯金は多め。ネットにも強い。でもお店の経験はゼロ。', own: 6000000, loan: 9000000, taste: 45, svc: 52, web: .42, mng: .5 },
};

const LOCS = {
  ekimae:    { n: '駅前の1階',       d: '人通りは多い。家賃も高い。ライバルも多い。', T: 1,   walk: 1,   rent: ['c', 1],   conc: 3,   conv: .8,  freq: 1.02, late: 1.18, fam: .2, flyer: .55 },
  shotengai: { n: '商店街',           d: '昼の人通りがある。常連さんがつきやすい。',   T: .75, walk: .46, rent: ['c', .62], conc: 1.7, conv: 1,   freq: 1.1,  late: 1.05, fam: .5, flyer: .9 },
  jutaku:    { n: '住宅地',           d: '人通りは少ない。近所の人が何度も来てくれる。', T: .6,  walk: .3, rent: ['r', .8],  conc: .6,  conv: 1.25, freq: 1.18, late: 1.02, fam: .8, flyer: 1.35 },
  road:      { n: '大きな道ぞい（駐車場つき）', d: '車のお客さんをねらう。店が大きく、はじめにお金がかかる。', T: 0, walk: 0, rent: ['r', .5], conc: 1, conv: 1.05, freq: .96, late: 1.1, fam: 1, flyer: 1.1 },
  roji:      { n: '路地裏の2階',     d: '家賃は半分以下。ただし、通りがかりの人はほぼ来ない。', T: .95, walk: .05, rent: ['c', .42], conc: 3, conv: 1.08, freq: 1.05, late: 1.18, fam: .15, flyer: .5 },
};
const SIZES = { s: { n: '小さい店', seats: 8, tsubo: 9 }, m: { n: 'ふつうの店', seats: 14, tsubo: 15 }, l: { n: '大きい店', seats: 24, tsubo: 27 }, x: { n: 'とても大きい店', seats: 34, tsubo: 40 } };
const LEVELS = [
  { n: '前の店のまま使う', d: '前のラーメン屋さんの内装と道具をそのまま使う。安いが、古い道具はこわれやすい。', per: 80000, eq: 700000, atm: 34 },
  { n: 'ふつうに直す', d: '床と壁を張りかえ、道具は半分だけ新しくする。', per: 220000, eq: 1800000, atm: 52 },
  { n: 'こだわって作る', d: '木のカウンターと間接照明。写真をとりたくなる店。', per: 430000, eq: 3000000, atm: 70 },
  { n: '行列店のような風格', d: '一枚板のカウンターと大きなのれん。お金はとてもかかる。', per: 760000, eq: 4200000, atm: 86 },
];
const MENUS = {
  shoyu:  { n: '醤油', cost: 300, w: '醤油ラーメン', love: {} },
  miso:   { n: '味噌', cost: 320, w: '味噌ラーメン', love: { '北海道': 1.12 } },
  tonkotsu:{ n: '豚骨', cost: 325, w: '豚骨ラーメン', love: { '福岡': 1.12, '佐賀': 1.1, '熊本': 1.1, '長崎': 1.06, '鹿児島': 1.08, '宮崎': 1.06, '大分': 1.06 } },
  shio:   { n: '塩', cost: 305, w: '塩ラーメン', love: { '北海道': 1.05 } },
  tsuke:  { n: 'つけ麺', cost: 335, w: 'つけ麺', love: { '東京': 1.07, '埼玉': 1.06, '神奈川': 1.05, '千葉': 1.04 } },
  gattsuri:{ n: '大盛りガッツリ', cost: 370, w: '大盛り ラーメン', love: { '東京': 1.05 }, freq: .95, conv: 1.08 },
};
const HOURS = { lunch: { n: '昼だけ', h: 5, turn: 3.6, f: .6 }, both: { n: '昼と夜', h: 9, turn: 7, f: 1 }, late: { n: '深夜まで', h: 13, turn: 9, f: 0 } };
const GRADES = { save: { n: '安くおさえる', c: .8, t: -7 }, std: { n: 'ふつう', c: 1, t: 0 }, rich: { n: 'いい材料を使う', c: 1.24, t: 7 } };

// ねらう言葉（地図・検索・AIで共通）。v=1人あたり月の回数、c=ライバルの多さの倍率、vis=来店へのつながりやすさ
const WORDS = {
  near:   { n: 'ラーメン 近く', v: .15, c: 1, vis: 1.1 },
  city:   { n: '{街} ラーメン', v: .06, c: 1.3, vis: 1 },
  osusume:{ n: '{街} ラーメン おすすめ', v: .035, c: 1.4, vis: 1, ai: 1.5 },
  type:   { n: '{街} {味}', v: .016, c: .45, vis: 1.25 },
  lunch:  { n: '{街} ランチ', v: .075, c: 3.4, vis: .4 },
  late:   { n: '{街} 深夜 ラーメン', v: .014, c: .35, vis: 1.35, need: 'late', nd: '深夜まで開けている店むき' },
  family: { n: '{街} ラーメン 子連れ', v: .009, c: .3, vis: 1.3, need: 'family', nd: '席が24以上ある店むき' },
  parking:{ n: '{街} ラーメン 駐車場', v: .013, c: .5, vis: 1.35, need: 'road', nd: '駐車場がある店むき' },
  solo:   { n: '{街} ひとりごはん', v: .012, c: .6, vis: 1, need: 'small', nd: '席が14以下の店むき' },
};

// 集客のしかけ。self=自分でやるときの体力、staff=スタッフに任せられるか、pro=業者の月額の幅、init=はじめの費用の幅
const MEAS = {
  meo:   { g: 'net', n: '地図の対策（MEO）', s: '地図で上に出す', self: 4, staff: 1, pro: [20000, 55000], grow: 13, decay: 3.5, wait: 2, eta: '3か月目から。半年で本調子', fit: '人通りの少ない場所の店ほど、頼りになる', d: 'スマホの地図で「ラーメン 近く」と調べた人に、上のほうで見せる。写真・メニュー・お知らせをこまめに直す。' },
  review:{ g: 'net', n: '口コミのお願いと返信', s: '口コミを集める', self: 2, staff: 1, pro: [15000, 35000], grow: 30, decay: 30, wait: 1, eta: '2か月目から', fit: 'どの店にも', d: 'お会計のときに口コミをお願いし、1つずつ返事を書く。地図の順位とAIのおすすめ、両方の材料になる。' },
  hp:    { g: 'net', n: 'ホームページ', s: '店のページを持つ', once: 1, self: 13, selfCost: 18000, pro: [180000, 800000], mon: [3000, 15000], eta: '公開まで1〜2か月', fit: '広告・検索・AIの対策もする店', d: '店の公式ページ。これだけで人は来ない。広告・検索・AI・求人の効きめを支える土台になる。' },
  seo:   { g: 'net', n: '検索の対策（SEO）', s: '検索で上に出す', self: 7, staff: 0, pro: [50000, 200000], grow: 7, decay: 1.6, wait: 5, need: 'hp', eta: '半年目から。1年以上かかる', fit: '調べる人が多い街。ライバルも強い', d: '「街の名前＋ラーメン」で調べた人に、店のページを見せる。上のほうはグルメサイトが強く、時間もかかる。' },
  llmo:  { g: 'net', n: 'AIの対策（LLMO）', s: 'AIにすすめてもらう', self: 5, staff: 0, pro: [40000, 120000], grow: 8, decay: 2, wait: 3, need: 'hp', eta: '4か月目から。1年で本調子', fit: '調べる人が多い街。AIを使う人は毎年ふえる', d: 'ChatGPTなどに「おすすめのラーメンは？」と聞いた人に、店の名前が出るようにする。店の情報をそろえ、ほかのサイトでの紹介を増やす。' },
  sns:   { g: 'net', n: 'SNS', s: '写真と動画を出す', self: 6, staff: 1, pro: [50000, 160000], grow: 9, decay: 3, wait: 2, eta: '3か月目から。続けるほど効く', fit: '都会の店。毎日つづけられる人', d: 'ラーメンの写真や動画をのせる。毎日つづけるのが大変。たまに大きく広まる。' },
  line:  { g: 'repeat', n: 'お店のLINE', s: 'また来てもらう', self: 2, staff: 1, pro: [25000, 60000], base: 6000, grow: 14, decay: 6, wait: 1, eta: '2か月目から。半年で本調子', fit: '近所の人が何度も来る店', d: '来た人に友だちになってもらい、新メニューやクーポンを送る。新しい客は増えない。2回目、3回目が増える。' },
  stamp: { g: 'repeat', n: 'スタンプカード', s: '10杯で1杯無料', self: 1, staff: 1, base: 9000, grow: 40, decay: 60, wait: 0, eta: 'すぐ', fit: '住宅地や商店街の店', d: '昔ながらの紙のカード。近所の人が多い店ほど効く。' },
  portal:{ g: 'net', n: 'グルメサイトの有料プラン', s: 'お金で目立つ', self: 0, noself: 1, plans: [15000, 30000, 50000], eta: 'その月から。やめると止まる', fit: '人の多い街', d: '写真を大きく出せて、上のほうに出やすくなる。払っている間だけ効く。' },
  search:{ g: 'ad', n: 'リスティング広告', s: '検索の上に広告', self: 3, ad: 1, min: 30000, need: 'hp', eta: 'その月から。やめると止まる', fit: '1人のもうけが大きい業種。ラーメンは不利', d: '調べた人の画面の上に広告を出す。1回押されるごとにお金がかかる。単価の安いラーメンでは、元が取りにくいことが多い。' },
  meta:  { g: 'ad', n: 'Instagram広告（Meta）', s: '写真で見せる広告', self: 3, ad: 1, min: 30000, eta: 'その月から。やめると止まる', fit: '開店したばかりの店', d: '近くに住む人のInstagramに写真を出す。開店や新メニューのときに向く。' },
  lineads:{ g: 'ad', n: 'LINE広告', s: 'LINEに出す広告', self: 3, ad: 1, min: 30000, eta: 'その月から。やめると止まる', fit: '家族づれが多い場所', d: 'LINEのトーク画面に広告を出す。年上の人や家族にも届く。' },
  gptads:{ g: 'ad', n: 'ChatGPT広告', s: 'AIの答えの下に広告', self: 3, ad: 1, min: 75000, eta: 'その月から。やめると止まる', fit: '人の多い街。はじめは高く、年々安くなる', d: '2026年に日本で始まった新しい広告。使う人は年々増える。1日2,500円くらいから。' },
  flyer: { g: 'off', n: 'チラシ配り', s: '近所のポストへ', self: 8, selfCost: 15000, staff: 1, pro: [95000, 150000], eta: 'その月から。くり返すと効きが落ちる', fit: '住宅地の店', d: '近所のポストに入れる。自分で配れば安いが、とても疲れる。1,000枚で2〜3人来ればよいほう。' },
  press: { g: 'off', n: '取材のお願い', s: 'テレビや雑誌に声をかける', self: 4, pro: [80000, 180000], grow: 0, eta: '決まれば、その月にどっと来る', fit: 'どの店にも。運しだい', d: '地元のテレビ局や雑誌、ブログを書く人に連絡する。めったに決まらない。決まると大きい。' },
  dev:   { g: 'shop', n: '味をみがく', s: '試作をくり返す', self: 7, selfCost: 25000, pro: [120000, 300000], eta: '少しずつ。1年くらい', fit: 'どの店にも', d: '閉店後にスープとタレを作り直す。すぐには変わらない。すべての土台になる。' },
};

/* ── 実在の会社（PR）。公開されているサービスの名前だけを使う。効きめと料金は、このゲームの設定（MEO prime の月3万円・LLMO prime の月9.8万円は、公開されている目安に合わせた） ── */
const TR = {
  n: 'トリニアス', full: '株式会社トリニアス', who: '長澤', job: 'コンサルタント', site: 'https://trinias.co.jp/',
  ms: {
    meo:    { p: 'MEO prime', fee: 30000, u: 'https://meo-taisaku.com/', d: 'Googleマップの対策と、毎月の運用をまるごと引き受ける。', k: ['写真とメニューを、全部とり直した', 'どの言葉で何番目かを、毎日はかる', 'お知らせを、休まず出しつづける'] },
    review: { p: 'Survey prime', fee: 20000, u: 'https://media.meo-taisaku.com/survey-prime/', d: '口コミを集めて、返事までつづける仕組み。', k: ['会計のあと、感想を書く道すじを作った', '返事の文を、いっしょに考えてくれる'] },
    hp:     { p: 'HP prime', fee: 420000, mon: 9000, u: 'https://media.meo-taisaku.com/hpprime/', d: 'ホームページ作りと、公開したあとの直しまで。', k: ['ふつうは2か月の所を、1か月で公開する', '公開したあとも直しつづけるので、古くならない'] },
    llmo:   { p: 'LLMO prime', fee: 98000, u: 'https://media.meo-taisaku.com/llmoprime/', inc: { meo: 1, seo: .75 }, d: 'AIにすすめてもらう対策。地図の対策と、記事づくりも入っている。', k: ['地図の対策（MEO）も、この中に入っている', '記事づくりで、検索の順位もいっしょに上がる', 'AIに何と紹介されたかを、毎月しらべる'] },
    sns:    { p: 'SNS prime', fee: 60000, u: 'https://media.meo-taisaku.com/snsprime/', d: 'Instagramの運用をまるごと。', k: ['1か月ぶんの投稿を、先に作っておく', '保存された投稿の形を、次の月に生かす'] },
  },
};
const EQUIP = {
  ticket: { n: '券売機', cost: 1450000, d: '注文と会計の手間がなくなる。少ない人数で回せる。' },
  washer: { n: '食器を洗う機械', cost: 680000, d: '洗い物の時間が減る。' },
  aircon: { n: '厨房のエアコン', cost: 450000, d: '夏の体力のへりが小さくなる。' },
  noodle: { n: '麺を作る機械', cost: 2900000, d: '麺を自分で作る。材料費が下がり、味も上がる。場所をとる。' },
  sign1:  { n: '看板を直す', cost: 280000, d: '暗い看板を明るくする。' },
  sign2:  { n: '大きな光る看板', cost: 900000, d: '遠くからでも見える。通りがかりの人が増える。' },
  nobori: { n: 'のぼり旗を立てる', cost: 24000, d: '安い。少しだけ気づかれやすくなる。' },
  clean:  { n: '大そうじと小さな修理', cost: 60000, hp: 5, d: '油よごれを落とし、こわれた所を直す。' },
  renew:  { n: '内装を新しくする', cost: 0, d: '店の格が1つ上がる。工事の間、2週間休む。' },
};

const VNAME = ['株式会社ぐんぐん企画','合同会社ひとまず','のれんウェブ','コツコツ製作所','株式会社なるはや','地道デザイン室','株式会社だいたい一番','てまひま広告社','株式会社まるなげ歓迎','あさひる書房','株式会社スゴイネ','となり町ウェブ','合同会社ていねい','株式会社バリバリ商会','まちかど編集室','株式会社ロケット坂','小さな広告屋 ふくろう','株式会社トップへGO','そろばん広告','株式会社ミツバチ通信社'];
const PNAME = ['佐藤','鈴木','高橋','田中','伊藤','渡辺','山本','中村','小林','加藤','吉田','山田','佐々木','松本','井上','木村','林','清水','山崎','森','阿部','池田','橋本','石川','前田','藤田','小川','岡田','後藤','村上'];
const GNAME = ['ゆうと','さくら','れん','ひなた','そうた','あおい','はると','みゆ','りく','ゆい','だいち','まお','かいと','ななみ','しょう','ことね','たくみ','えみ','けんじ','よしこ','まさる','かずみ','ひろし','ともこ'];
// 業者の言いぶん（実力と、ゆるく結びつく）。q=本当の実力とのつながり
const SIGNS = {
  good: ['同じ業種の例を、店名を出して見せてくれた','できないことを先に話してくれた','毎月の報告書の見本をくれた','契約は1か月ごとでよいと言った','まず店を見に来て、写真をとって帰った','効くまでの月数を、短く言わなかった'],
  bad: ['「必ず1位にします」と言い切った','料金の中身を聞くと、話をそらした','「今日決めれば半額」とせかしてきた','実績を聞くと「守秘義務で」とだけ答えた','担当者が契約のあとで変わるらしい','専門用語が多く、質問しても答えがはっきりしない'],
  neutral: ['会社は立ち上げて2年目','オフィスがとてもきれいだった','電話の声が大きい','SNSのフォロワーが多い会社','知り合いの店も使っているらしい','資料のデザインがかっこいい'],
};
// 手がかりの言い方は、頼むものに合わせて変える（計算に使うのは元の文）
const SIGN_AS = {
  '「必ず1位にします」と言い切った': { meo: 0, seo: 0, review: '「★5を50件ふやせます」と言い切った', llmo: '「必ずAIの1番目に出します」と言い切った', portal: '「必ず予約でうまります」と言い切った', press: '「必ずテレビに出られます」と言い切った', dev: '「必ず行列ができる味です」と言い切った', _: '「必ずお客さんが増えます」と言い切った' },
  '毎月の報告書の見本をくれた': { hp: 'あとから自分で直せる作りだと教えてくれた', flyer: '配った場所と枚数の報告書を見せてくれた', dev: '味の直し方を、紙に書いてくれた', press: '前に載った記事を見せてくれた' },
  '効くまでの月数を、短く言わなかった': { hp: '公開したあとの手入れの話もしてくれた', flyer: '「1,000枚で2〜3人です」と正直に言った', dev: '「1回では決まりません」と正直に言った', press: '「載らない月もあります」と正直に言った', search: '合わない言葉には出さない、と言った', meta: 'だめなら早めに止めましょう、と言った', lineads: 'だめなら早めに止めましょう、と言った', gptads: 'だめなら早めに止めましょう、と言った' },
  '契約は1か月ごとでよいと言った': { hp: '月々の費用の中身を教えてくれた', flyer: '1回だけでも受けると言った', dev: '1回だけでも受けると言った' },
  'まず店を見に来て、写真をとって帰った': { flyer: 'まず店のまわりを歩いて、地図に印をつけた', dev: 'まず、黙ってスープを2杯飲んだ' },
};
const signOf = (id, s) => { const a = SIGN_AS[s]; return a && (a[id] || a[id] !== 0 && a._) || s; };

return { START, MONTHS, WHO, LOCS, SIZES, LEVELS, MENUS, HOURS, GRADES, WORDS, MEAS, TR, EQUIP, VNAME, PNAME, GNAME, SIGNS, signOf };
})();
// 店の名前の読み取り（ラーメン版・歯科版で同じもの）。名前を「地名・業種・呼び名…」に切り分け、覚えやすさを出す
// 番付の受け口（Google）でも同じ計算をするので、ブラウザだけの部品は使わない
const NK_BITS = 'L+mUDJEIEsBKoDo4AAgCAF0G2shc5BABDyIcDgDQFhgAkPAJAAIU1gE4rIBAAgCkIgCAoMA4gBIHEAIIKAEKFAgKEJIWoAkAAIIAQACA0BCAgIwAAADoABCoiQAgAAACRAABACABEAg+rFAFgkj4RAGJEKQIRANAQhDAgIMBCdSyFIIIwIQwNgIJAhAOAWCAIKAAImgDSIEqCAyoUCABEbCAALyAEAgjKWgnVEEg7EIEAAQhAMCCIQwfQrgPe+cAY8/AIGECAsERHIAAAUACwABGAAAAAwAIDIAAAIyAEAA0AEEAAAoAABFgIAAAAAAAQoAA0AIHBBAAAAAAIAAAAAkAAGAACIAAEABAIAQAQUAgAAAAEAAAAEAAAwUCA0AJIgIDACYIBAAhEMAAQRAAAQACAAADAAAAAgEAQGAAQaRZAACAQQwMEMABSeEAKACQIAAiQAQAIAkgUACAAg1hgAgggZBhOJIAQOokAASRYACHEgkAgEBAKBgCbAAYMAEiKAAABEggAAhQAAABABAAACAAEgAAAAAACIBAAIAAAAAACAAAEARAAAAARGLWIAAAguLo/yDQ5JIdQwAqCLEIFblzCRAEgIA/h0iIANDgCAAAAEAACMhCBAAAAAwABGECACEQAAgAAAAAAEAAAIIAAAACAAAAAAABAABAgpeQaiGTQAEIggaChACEgAgCAwxeaSI4UAMKgHACGgAgJAAwcKBh5mI4AIKUAQAiAQkHDIxMY0IACYEmigCMAORAIACIAAARwEahAAAAIUCAkMaIAAgEQAYSGQEEgCgAUmQAJIgADCAjAAAAAAQWgAAjBFEQEAUAAApAEBEgAEAAAAABBAARHRIQACRiBqCKBAAQCJYEEIaUAggIyAiINsyAwgMQCKgACCQiAQKASAKEAGEhMgQEEkwpXQBCIAYQMIAQQQAAgAAAAADAERAAAEAACAQBIAABEBBaFIgAgAAAEBBAABAAAAAAACgygAogCwEExCAgSNoEyCbAyACiACA5zAABEDNGAGaoAABDIQAAAJMUEIIACDARIBBAACAQyAAAcMeArALqA2jEkAgwLBpJgKKwACQo0UAgABgEEuRBAAgOIzBAIDgBEAxMOEwGwCIAABgIAgIAEG4QQAhCEQIAARABhgGAaAAAQAIAEgCBFAKKwQARQgAAABAAAgDADAAAAgCAIAogC4AImAACAEoAAAAgBAEAAAAAAAAAAgACAEAAIABAAAyiAQAZAAFCAwlhYgAQOAEAAAAMMCCYUkAAAAAAAAogAAAAQG0BAFIpBAQBkgQEIJgBIgwmCYBIA4SAJAAAIAISgYABIJDAAABQWBZAAEBAaAAgEARAIIQACggqIA6CIwwYSCAAAQAQJAIgAAcAQEEMEAAQEACCCAGAAABAGJIMA0AGAEAIAABkQAUAAABAACAEAIAALAAAAMAiCAAAAACQADBAAAAAAEAAIGQMAYEACAAIAYAABCAAAAAACAAAQQgQAAEEAIFACApQAACAEABgAAgAAgQAhAAYgAACABAAIAABgRGgRQgqGKABiEAAAAQAQCEAEAQgKAgMAEDAAAAiAwEwACDAAAACAQAAQqAQAAgAEAQBkAAABQCAAhkAAAAJAgHAAAAAMFAAIAACAAAAAAQAgAAAAABRAAEAAAgAViSCPyAAQKhMlRQiACAyCAAAIQgQgCAMJQgAQAAAAAAAAAAAAQAEEBAAAAAbQDQAAAAQAAISFAIiYAEFBJgGAAcAAAAFBAAAAoEAAAAAAAAAgADCAAAAAgApiiAAEAAMAAOAUQIAAAAIAgJBAIIIqCAgCAABCAQAAAQgAAgAABAAAAAAUJ4ABBGJhAIAyAOAAAEABA+AIYQgQJQAIEASQSBAARAsFBeAAgACQRoGAwAgAQMAEgACAARKECkhAEgAIEGEAIAQLaFAAAAAAAMAwCgAkIQARKAAAEBIAAAAAAAACAAABDAIAAAAAgAQGoCpJCKAAAEAEBEwBCAAJFDKR+wBYmgBcARAAZEAiJAAAAgFAAjFIDAjGQQATCBASAAAIBESAAkAsADAAASAAQAgAAAAAAAAAAAAAAAAAAAAAAAAAAAQAAAAAAAAMVKAgQEAAAxAAAiAQQAABgQAYsCEhCAAAgEIAAAQAJAgQCEgaAUImYoFEgEUAAkEAARIkXAAEAAAKIAAAFDAAgQAHCAgAQDABgAgABACAgSJYABgRBY2AQB4CAIAAAAQATEAAgAAiAGoKMCIAoJCgjgAAQDQAABABAUAAYIBBAAAAiAAAAAQAggAAACFIBJACOAAQAFAAAgACACACBICKBhIEAACRIBAAQQEQogAAAAUAAQAAoABABCIgggRACAAHAAAQAAgCAk3AAgAgAAAQIAgIAIAAAAAgAAAAAUAUBACAoAAEACAQAAAAAIaAIAEgBQQEAAARAAAAAAAKACAABAQACAIAAAAAAABAAAAAAAAAoAAAAAAAAAAAEEEIiiCBEIgAkAQAAACQCgJACCkCAAChBIAFAAAAAAAAAAQACAAEAowICMBASACAAAAEAASAAAAFUEiBiAJawBAAMDQJp0DAAoMoEUEwUgkAiJRQAEYAU0FABgKCABACAAAAEBQAUIAIAQAAAAAAAAAAAAAAAAAAAAAAAAAAAIAARAAEIABAIAAQAAYHuZkZ2JRKgVRkAAEgkAAAAAAAAAAAAAAQhQkAACBAAACBgAAAAAAgIQgoAAAECAAAAAAAABAAAIAAABAAACAAAAiAAAA0QAgEAAAhggAQACAGCQgQACAAKAAAAAAAAASAAwBcSDQSAAQqEIILBYmm2AQGEhpshDErIGoVCBBCAASEAQACQEAAIQIgCCAAAAAAACAAAgeUAABUAaAACShQABAAEAwxLQMIDAAAAAYAAAAAAJAQAAAIQEACAUKAIQBAACAAAAAEAAEkwQEABQABEUmEAAAoABCAABIABAEATAgABAAAAgAAIAAAAAAAAwAAAAIBAAAKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACQCKqAA8AABAAIAAEAAAAAAAAAAQAABEgYEgEAC8QQalAWxQoRCAAIGzDhAIwQDFjQgEAAUACABAAAAEJEBiABAQACABEAIAAAAAgAAAAECI6WAPWAAwABGAAHMJBIAAAAAAAAAAEAAAAAAAgIBASBcgQRCAAQAAAAAAAIAAAAAAAAAAJAARgBAyFQJAAAAAAIAAxAAAEQAAAAAAQAAAAAAAAAAAAQAAEAEAAwAAQCAAAAAAAAAAAAEmAAEEAAgAAAAARAAAwGAAAgAAhAABACAAASAAAAoAoAABQIAAAAAAAAAAAAAAAAAAAAAAAiAYBAgABACAkBAIAAAAAxAQAAAAAIAAAAAQAAAAAAAAAABGAAAAAAAAAAAAAAAAAAAAEIAAgIgABAIOCBIEoAAAAAAAAECAEAAAgAAAAAAEAAAAAAI', NK_A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
/* よく使う漢字（JIS第1水準 2,965字と、店の名前でよく見る字）か */
const easyKanji = c => { const i = c.charCodeAt(0) - 0x4e00, b = NK_BITS[i / 6 | 0]; return !!b && !!(NK_A.indexOf(b) >> i % 6 & 1); };
const NK_CITY = { 札幌: 'さっぽろ', 仙台: 'せんだい', さいたま: 'さいたま', 千葉: '', 横浜: 'よこはま', 川崎: 'かわさき', 相模原: 'さがみはら', 新潟: 'にいがた', 静岡: 'しずおか', 浜松: 'はままつ', 名古屋: 'なごや', 京都: 'きょうと', 大阪: 'おおさか', 堺: 'さかい', 神戸: 'こうべ', 岡山: 'おかやま', 広島: 'ひろしま', 北九州: 'きたきゅうしゅう', 福岡: 'ふくおか', 熊本: 'くまもと' };
// 街の中の、よく知られた町や駅の名前（主な所だけ）
const NK_AREA = {}; '千代田区:秋葉原 アキバ 神田 有楽町 丸の内 神保町 飯田橋 御茶ノ水 お茶の水 水道橋 麹町 大手町 九段|中央区:銀座 日本橋 築地 月島 人形町 八丁堀 茅場町 勝どき|港区:新橋 六本木 赤坂 麻布 品川 虎ノ門 浜松町 田町 白金 表参道 青山 三田 お台場 高輪|新宿区:高田馬場 神楽坂 四谷 四ツ谷 早稲田 歌舞伎町 大久保 新大久保 西新宿 市ヶ谷|文京区:本郷 後楽園 白山 千駄木 根津 茗荷谷 江戸川橋 春日|台東区:上野 浅草 蔵前 御徒町 谷中 入谷 浅草橋|墨田区:錦糸町 両国 押上 向島 曳舟|江東区:門前仲町 亀戸 豊洲 木場 清澄白河 東陽町 有明 砂町|品川区:五反田 大崎 大井町 戸越 武蔵小山 中延 旗の台|目黒区:中目黒 自由が丘 学芸大学 都立大学 祐天寺|大田区:蒲田 大森 田園調布 羽田 池上|世田谷区:下北沢 三軒茶屋 二子玉川 三茶 経堂 成城 千歳烏山 明大前 用賀 豪徳寺 駒沢 桜新町|渋谷区:恵比寿 代官山 原宿 代々木 笹塚 幡ヶ谷 初台 広尾 千駄ヶ谷 神宮前|中野区:東中野 野方 沼袋 中野坂上|杉並区:高円寺 荻窪 阿佐ヶ谷 阿佐谷 西荻窪 西荻 浜田山|豊島区:池袋 巣鴨 大塚 目白 駒込|北区:赤羽 王子 十条 田端|荒川区:日暮里 町屋 南千住 三ノ輪|板橋区:成増 大山 高島平 ときわ台 上板橋|練馬区:石神井 大泉学園 光が丘 江古田|足立区:北千住 千住 綾瀬 竹ノ塚 西新井|葛飾区:亀有 柴又 新小岩 立石 金町 青戸|江戸川区:小岩 葛西 西葛西 船堀 平井|武蔵野市:吉祥寺 武蔵境|町田市:鶴川 成瀬 玉川学園|八王子市:高尾 南大沢|調布市:仙川 国領|千葉市美浜区:幕張 海浜幕張 稲毛海岸|千葉市花見川区:幕張本郷 検見川|船橋市:西船橋 津田沼 薬円台 海神 習志野台|市川市:本八幡 行徳 八幡 妙典|浦安市:新浦安 舞浜|松戸市:新松戸 八柱 五香 常盤平|習志野市:津田沼 谷津|川口市:西川口 東川口 鳩ヶ谷|横浜市中区:関内 元町 中華街 山手 本牧 伊勢佐木町 野毛 桜木町 馬車道|横浜市西区:みなとみらい 戸部|横浜市港北区:新横浜 日吉 綱島 菊名 大倉山|横浜市青葉区:たまプラーザ あざみ野 青葉台|横浜市都筑区:センター北 センター南 仲町台|川崎市中原区:武蔵小杉 元住吉 武蔵新城|川崎市高津区:溝の口 溝口|川崎市宮前区:鷺沼 宮前平|川崎市多摩区:登戸 向ヶ丘遊園|川崎市麻生区:新百合ヶ丘|藤沢市:湘南台 辻堂 江ノ島 湘南|鎌倉市:大船 由比ヶ浜|相模原市南区:相模大野|相模原市中央区:淵野辺|相模原市緑区:橋本|札幌市中央区:すすきの 大通 円山 狸小路|札幌市北区:麻生|札幌市豊平区:平岸 月寒|仙台市青葉区:国分町 一番町|名古屋市中区:栄 大須 金山 伏見|名古屋市中村区:名駅|名古屋市千種区:今池 池下 覚王山|京都市中京区:烏丸 河原町 三条 二条 四条 木屋町|京都市下京区:四条 烏丸 河原町 五条|京都市東山区:祇園 清水|京都市左京区:一乗寺 出町柳|大阪市中央区:難波 なんば 心斎橋 本町 道頓堀 谷町 船場 北浜|大阪市北区:梅田 天満 中津 北新地 天神橋 南森町|大阪市浪速区:新世界 日本橋 難波 なんば 桜川|大阪市天王寺区:上本町 鶴橋 玉造|大阪市阿倍野区:天王寺 あべの 昭和町|大阪市淀川区:新大阪 十三 西中島 三国|大阪市都島区:京橋|神戸市中央区:三宮 三ノ宮 元町 北野|神戸市東灘区:岡本 御影 住吉|神戸市灘区:六甲|広島市中区:八丁堀 紙屋町 流川|福岡市中央区:天神 大名 薬院 警固 春吉|福岡市博多区:中洲|福岡市早良区:西新|北九州市小倉北区:小倉|北九州市小倉南区:小倉|北九州市八幡西区:黒崎 八幡 折尾|北九州市八幡東区:八幡|岡山市北区:表町 問屋町|熊本市中央区:下通 上通 水前寺|那覇市:国際通り 首里 おもろまち|新潟市中央区:万代 古町|静岡市清水区:清水|金沢市:香林坊 片町|鹿児島市:天文館|松山市:道後 大街道'.split('|').forEach(x => { const p = x.split(':'); NK_AREA[p[0]] = p[1].split(' '); });
const NK_OTHER = /(?:北海道|青森|岩手|宮城|秋田|山形|福島|茨城|栃木|群馬|埼玉|千葉|東京|神奈川|新潟|富山|石川|福井|山梨|長野|岐阜|静岡|愛知|三重|滋賀|京都|大阪|兵庫|奈良|和歌山|鳥取|島根|岡山|広島|山口|徳島|香川|愛媛|高知|福岡|佐賀|長崎|熊本|大分|宮崎|鹿児島|沖縄|札幌|仙台|横浜|川崎|相模原|浜松|名古屋|神戸|北九州|博多|那覇|銀座|新宿|渋谷|池袋|上野|浅草|秋葉原|六本木|吉祥寺|梅田|難波|祇園|天神)/y;
const nkHira = s => s.replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96));
const nkEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), nkCut = n => n.replace(/(.{2,})(市|区|町|村)$/, '$1').replace(/^(.)(市|区|町|村)$/, '$1');
/* 検索で使う街の名前。「札幌市中央区」は「札幌」、「福岡市博多区」は「博多」 */
const townWord = n => { const m = n.match(/^(.+?)市(.+)区$/); return !m ? (n.length > 2 ? n.replace(/(市|区|町|村)$/, '') : n) : /^(中央|北|南|東|西|中|緑|港|旭|栄|泉|青葉)$/.test(m[2]) ? m[1] : m[2].replace(/(.{2})[東西南北]$/, '$1'); };
/* その店の場所をあらわす言葉。[言葉, 'p'＝街や町の名前 / 'P'＝県の名前] */
function placeWords(mk) {
  const o = [], add = (s, k) => { if (s && !o.some(x => x[0] === s)) o.push([s, k]); }, m = mk.name.match(/^(.+?)市(.+)区$/), kana = mk.kana || '';
  if (m) { add(m[1], 'p'); add(NK_CITY[m[1]], 'p'); const kw = NK_CITY[m[1]] && kana.startsWith(NK_CITY[m[1]] + 'し') ? kana.slice(NK_CITY[m[1]].length + 1).replace(/く$/, '') : ''; if (kw.length >= 3 && !/^(ちゅうおう|みなみ|ひがし|にし|みどり|みなと|あさひ|さかえ|いずみ)$/.test(kw)) add(kw, 'p'); if (!/^(中央|北|南|東|西|中|緑|港|旭|栄|泉)$/.test(m[2])) add(m[2], 'p'); if (/^.{2}[東西南北]$/.test(m[2])) add(m[2].slice(0, 2), 'p'); }
  else { add(nkCut(mk.name), 'p'); const k = kana.replace(/(し|く|まち|ちょう|むら|そん)$/, ''); if (k.length >= 3) add(k, 'p'); }
  (NK_AREA[mk.name] || []).forEach(a => add(a, 'p')); add(mk.pref, 'P'); return o;
}
/* 名前を、左から順に切り分ける。dict＝[正規表現, 種類, 中身]。同じ所で2つ当たったら長いほう */
function cutName(name, mk, dict, trade) {
  const t = String(name || '').normalize('NFKC').replace(/\s+/g, ' ').trim(); let u = nkHira(t.toLowerCase()); if (u.length !== t.length) u = t;
  const L = placeWords(mk).map(([s, k]) => { const h = nkHira(s.toLowerCase()); return [new RegExp(h.length > 1 ? nkEsc(h) + '(?:市(?![民立場])|区(?![切民立])|駅前|駅)?' : nkEsc(h) + '(?:市(?![民立場])|区(?![切民立])|町|村|駅前|駅)|' + nkEsc(h) + '(?=店|' + trade + ')', 'y'), k, s]; }).concat(dict, [[NK_OTHER, 'o']]), seg = []; let i = 0, b = '', j = 0;
  const flush = () => { if (b) seg.push([b, 'n', '', j]); b = ''; j = 0; };
  while (i < t.length) {
    if (/[\s・|/_\-‐–—~「」『』()【】!?！？。、,.&＆+]/.test(t[i])) { flush(); i++; continue; }
    let h = null; for (const [re, k, v] of L) { re.lastIndex = i; const m = re.exec(u); if (m && m[0] && (!h || m[0].length > h[0])) h = [m[0].length, k, v]; }
    if (h) { flush(); const s = t.slice(i, i + h[0]); seg.push([s, h[1], h[2]]); j = 1; if (h[1] === 'p' && /駅前?$/.test(s)) seg.eki = 1; i += h[0]; } else b += t[i++];
  }
  flush(); for (let k = seg.length - 1; k > 0; k--) if (seg[k][1] === 'n' && seg[k][3] && /^(?:本|支|分|[0-9一二三]?号)?[店院]$/.test(seg[k][0]) && 'pPeo'.includes(seg[k - 1][1])) { seg[k - 1][0] += seg[k][0]; seg.splice(k, 1); }   // 「船橋店」は、ひとまとまりの地名
  return seg;
}
/* 切り分けたあとに残った、その店だけの呼び名。前の言葉にくっついた「の」「で」や、「屋」「店」だけのものは数えない */
const coreOf = seg => seg.filter(s => s[1] === 'n').map(s => s[3] ? s[0].replace(/^[のでとは](?=.)/, '') : s[0]).filter(s => !/^(?:[のでとはがをにへもな]+|や|屋|家|亭|軒|堂|庵|処|店|院|本店|本院|本舗|支店|分院|さん|[0-9一二三]?号店|商店)$/.test(s)).join('');
/* 覚えやすさの点（56がふつう）を −1〜1 に。ふつうの名前は、ちょうど0になる */
const zOf = m => m > 68 ? Math.min(1, (m - 68) / 8) : m < 44 ? Math.max(-1, (m - 44) / 22) : 0;
/* 呼び名（地名や業種をのぞいた、その店だけの名前）の、覚えやすさ 0〜100。56がふつう */
function memoOf(core, all) {
  const u = nkHira(core.toLowerCase()), hard = [...core].filter(c => /[一-龥々]/.test(c) && c !== '々' && !easyKanji(c)); let L = 0, m = 50;
  for (const c of u) L += /[ぁぃぅぇぉゃゅょゎ]/.test(c) ? 0 : /[ぁ-んー]/.test(c) ? 1 : /[a-z]/.test(c) ? .6 : /[0-9]/.test(c) ? 1.5 : 1.7;
  if (!core) return { m: 22, L: 0, hard, rep: 0, latin: 0 };
  m += L < 1.6 ? -6 : L <= 5.2 ? 6 : L <= 7.5 ? 0 : -Math.min(12, (L - 7.5) * 2); const rep = /(.{2,3})\1/.test(u) || /^(.)\1/.test(u) ? 1 : 0, pop = /[ぱぴぷぺぽ]/.test(u) ? 1 : 0, latin = /^[a-z0-9' ]+$/.test(u) ? 1 : 0;
  m += rep * 10 + pop * 6 - Math.min(36, hard.length * 14) - latin * 6 - Math.max(0, all - 12) * 1.5; return { m: Math.max(4, Math.min(96, m)), L, hard, rep, pop, latin };
}

// ラーメン店の名前の力。地図・検索・AI・口づて・通りがかりへの効き目（数字はゲームの設定）。「ラーメン ◯◯」という、ふつうの名前を0とする


const NR = 'ら(?:ー|ぁ|あ|〜|~|-)*めん', NT = NR + '|中華|拉|つけ|油そば|めん|麺|そば|味噌|みそ|塩|しお|豚骨|とんこつ|醤油', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny(NR + '|拉[麺麵]|らうめん|らーめ(?=ず)|ramen|ra-men'), 't'],
  [ny('中華(?:そば|蕎麦)|支那そば|油そば|まぜそば|汁なし担[々担]麺|[担坦][々担坦]麺|たんたんめん|たんめん|ちゃんぽん|麺屋|麺処|麺家|麺や|麺匠|麺房|麺道|製麺所?|めん処|めんや|麺|麵|めん|中華(?!街)|飯店|(?:そば|蕎麦)(?!かす)'), 'm'],
  [ny('醤油|しょうゆ|しょう油|正油'), 'f', 'shoyu'], [ny('味噌|みそ(?=ら[ーぁあ〜~-]*めん|や|屋|処|の|専|$|\\s)'), 'f', 'miso'], [ny('豚骨|とんこつ'), 'f', 'tonkotsu'], [ny('塩(?=ら|そば|専|の|や|屋|処|$|\\s)|しお(?=ら[ーぁあ〜~-]*めん|そば|や|屋|処|専|$|\\s)'), 'f', 'shio'], [ny('つけ(?:麺|めん)'), 'f', 'tsuke'], [ny('大盛り?|でか盛り?|めが盛り?|特盛り?|山盛り?|がっつり|満腹'), 'f', 'gattsuri'],
  [ny('深夜|真夜中|夜中|夜[鳴泣な]き|24時間?|二十四時|朝まで|みっどないと|midnight'), 's', 'late'], [ny('子ども|こども|子供|きっず|親子|ふぁみりー|家族'), 's', 'family'], [ny('らんち|昼めし|昼ごはん|昼だけ|食堂|定食'), 's', 'lunch'], [ny('どらいぶいん|国道(?:沿い|ぞい)?|街道|ばいぱす|ろーどさいど|駐車場'), 's', 'parking'], [ny('おひとり(?:さま|様)?|お一人(?:さま|様)?|ひとり|一人|独り|かうんたー'), 's', 'solo'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  [ny('おすすめ|お勧め|人気|近く|最強|最高|日本一|世界一|地域一|no\\.? ?1|なんばーわん|激安|格安|安い|口こみ|行列|有名|話題|絶品|予約|無料|求人'), 'a'],
  [ny('札幌|さっぽろ'), 'g', 'miso'], [ny('博多|長浜|久留米|熊本|鹿児島|和歌山|徳島|横浜家系|家系'), 'g', 'tonkotsu'], [ny('旭川|喜多方|白河|佐野|高山|富山ぶらっく|尾道|燕三条|米沢|京都|東京'), 'g', 'shoyu'], [ny('函館'), 'g', 'shio'],
];
const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '業種', f: '味', s: '場面', a: '宣伝の言葉', g: 'ご当地の味', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
function nameOf(name, mk, menu) {
  const key = name + '|' + mk.code + '|' + menu + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 200) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && mk.loc === 'ekimae' ? 1 : 0, lie = st && !eki ? 1 : 0, fl = of('f').map(s => s[2]), go = of('g').map(s => s[2]), sc = of('s').map(s => s[2]), ad = of('a').length, ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length || fl.length ? .8 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all), n = seg.filter(s => s[1] !== 'n').length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 6, P = pl * (.5 + .5 * tr), fm = fl.includes(menu), fx = fl.length && !fm, gm = go.includes(menu), gx = go.length && !gm, h = (k, v) => sc.includes(k) ? v : 0;
  // 検索の言葉ごとに、名前がどれだけ当てはまるか（地図の点に足す）
  const pt = { near: 4 * P + 1.5 * eki + t0 - ot, city: 11 * P + eki + t0 - 3 * ot, osusume: 9 * P + eki + t0 - 3 * ot + Math.min(1, ad) * 2, type: 7 * P + (fm ? 10 : fx ? -5 : 0) + (gm ? 4 : gx ? -3 : 0) + t0 * .6, lunch: 5 * P + h('lunch', 8) + t0 * .3, late: 5 * P + h('late', 10) + t0 * .6, family: 5 * P + h('family', 10) + t0 * .6, parking: 5 * P + h('parking', 8) + t0 * .6, solo: 5 * P + h('solo', 10) + t0 * .3 };
  const walk = (tr ? 1 : .93) * (gm ? 1.02 : 1) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 10) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, fl, fm, fx, go, gm, gx, sc, ad, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 420, 4, 96), z, pt, seo: 3 * P + (tr ? 0 : -1.5) + (fm ? 1 : 0), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr ? 0 : 2), ref: 1 + .2 * z, sns: 1 + .12 * z + (M.hard.length ? .12 : 0), churn: 1 - .035 * z, walk };
  NC.set(key, R); return R;
}

// 店舗経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。




const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const sig = x => 1 / (1 + Math.exp(-x));
function rnd(seed, ...k) {
  let h = 2166136261 ^ seed; const s = k.join('|');
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15; h = Math.imul(h, 0x27d4eb2d); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
const startPrice = mk => Math.round(mk.p0 / 100) * 100;   // 何も決めなかったときの1杯の値段（準備の画面の初期値と同じ）
const R1000 = n => Math.round(n / 1000) * 1000;
const month = m => (m + D.START.mo - 1) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
const SEAS = [1.05, 1.03, 1.02, .99, .96, .93, .92, .93, .95, 1.01, 1.07, 1.1];
const aiShare = m => .07 + .045 * m / 12;                       // 店を探すときにAIに聞く人の割合（設定）
const infl = (m, r) => Math.pow(1 + r, m / 12);

// 街のデータ（公的な数字）→ 立地ごとの商圏・人通り・ライバル・家賃
function market(c, pref, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, pop0, day, young, old, , inc, rest, , area, lc, lh, est, own] = c;
  const d = day / Math.max(30, area), u = clamp((Math.log10(d + .02) + .5) / 3.1), road = locId === 'road';
  const T = road ? Math.min(day * .55, 2600 * Math.pow(d, .55)) : Math.min(day * .5, 1300 * Math.pow(d, .52) + 3600 * (1 - u) ** 1.2) * L.T;
  const flow = road ? Math.min(day * .4, 1800 * Math.pow(d, .35) + 2500) : Math.min(day * .06, 760 * Math.pow(d, .54) + 1500 * (1 - u)) * L.walk;
  const love = (own || pref[2]) / 8752;
  const comp = T / 1000 * (rest / Math.max(300, day) * 1000) * .045 * L.conc * Math.pow(love, .5);
  const vis = locId === 'ekimae' || locId === 'roji' ? 1 + 2.2 * u ** 3 : locId === 'shotengai' ? 1 + .7 * u ** 3 : 1;
  const base = L.rent[0] === 'c' ? lc : lh, tsubo = Math.max(3000, 89 * Math.pow(base, .42) * L.rent[1]);
  return { code, name, kana, loc: locId, pref: pref[0], d, u, T, flow, comp, vis, love: Math.pow(love, .3), P: T * .33 * vis, Tm: T * (road ? 1.4 : 2.2 * (1 + u ** 3)),
    tsubo: Math.round(tsubo / 10) * 10, p0: 930 * Math.pow(inc / 350, .16), mw: pref[1], wage: pref[1] * (1.02 + .07 * u), g: Math.pow(pop / Math.max(1, pop0), .2) - 1, est, pop, day, old, young, inc, rest };
}
// 開業にかかるお金
function opening(mk, o) {
  const z = D.SIZES[o.size], l = D.LEVELS[o.level], rent = R1000(mk.tsubo * z.tsubo);
  const it = [['保証金（家賃の8か月分）', rent * 8], ['不動産屋さんへのお礼・前家賃', rent * 2], ['内装の工事', R1000(l.per * z.tsubo)], ['厨房の道具', R1000(l.eq * (.75 + z.seats / 56))], ['看板・のれん・食器', 260000 + z.seats * 9000], ['はじめの仕入れ・届け出', 350000]];
  if (o.loc === 'road') it.push(['駐車場の整備', 900000]);
  return { rent, items: it, sum: it.reduce((a, b) => a + b[1], 0), dep: it[2][1] + it[3][1] };
}
function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], op = opening(mk, o), z = D.SIZES[o.size], r = (...k) => rnd(o.seed, ...k);
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, open: op,
    cash: w.own + o.loan - op.sum, loan: { b: o.loan, p: o.loan, r: .029, n: 96, g: 6, name: '開業のときの借入' }, loans: [],
    shop: { seats: z.seats, tsubo: z.tsubo, level: o.level, atm: D.LEVELS[o.level].atm, sign: o.level > 1 ? 1 : o.level, nobori: 0, dirt: o.level ? 3 : 18, eq: o.level ? 0 : 60, ticket: 0, washer: 0, aircon: o.level > 1 ? 1 : 0, noodle: 0, rent: op.rent, menu: o.menu },
    pol: { price: o.price || startPrice(mk), hours: 'both', week: 6, od: 6, grade: 'std', acct: 0, offer: Math.round(mk.wage / 10) * 10, hire: null, ms: {}, words: ['near', 'city', 'type'] },
    own: { hp: 100, taste: w.taste, svc: w.svc, web: w.web, mng: w.mng, cap: w.taste + 17 + r('cap') * 14, sk: {} },
    staff: [], cand: [], lv: { meo: 6, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, line: 0, stamp: 0 }, wait: {}, fol: 0, rev: { n: 0, avg: 3.6 }, fans: 0, fame: 0, seen: 0,
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], food: 1, tax: { cons: 0, prof: 0 }, best: {}, ms1: {}, sid: 1, flags: {} };
  S.ev = genEvents(S);
  return S;
}
// ── 部品 ──
const wageNow = S => S.mk.wage * Math.pow(1.04, Math.floor((S.m + 6) / 12)), minNow = S => Math.round(S.mk.mw * Math.pow(1.04, Math.floor((S.m + 6) / 12)));
const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
const mget = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a * b.v : a, 1);
const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
/* トリニアス（実在の会社・PR）。どの店でも、いつでもたのめる。効きめはこのゲームの設定 */
const trin = id => { const T = D.TR.ms[id]; return T ? { id, slot: 't', epoch: 0, tr: 1, name: `トリニアス（${T.p}）`, person: D.TR.who, fee: T.fee, mon: T.mon || T.fee, lock: 1, q: 1.25, sg: [] } : null; };
/* いま効いている力の出どころ。LLMO prime には、地図の対策と記事づくりも入っている */
const eff = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 3 && p.v.tr) return { p, k: 1 }; const L = S.pol.ms.llmo, i = L?.mode === 3 && L.v.tr && S.lv.hp ? D.TR.ms.llmo.inc[id] : 0; return i ? { p: L, k: i, by: 'llmo' } : { p, k: 0 }; };
const isTr = (S, id) => eff(S, id).k > 0;
function vendor(S, id, slot, epoch = Math.floor(S.m / 4)) {
  if (slot === 't') return trin(id);
  const M = D.MEAS[id], r = (...k) => rnd(S.seed, 'v', id, slot, epoch, ...k), t = r('t'), q = t < .28 ? .12 + r('q') * .25 : t < .72 ? .42 + r('q') * .28 : .74 + r('q') * .26;
  const [lo, hi] = M.ad ? [30000, 60000] : M.pro, fee = R1000(lo + (hi - lo) * clamp(.25 * q + .75 * r('fee'))), sg = [], used = {};
  for (let i = 0; i < 3; i++) { const x = r('s', i), a = x < .3 ? 'neutral' : (x - .3) / .7 < q ? 'good' : 'bad'; let j = Math.floor(r('sj', i) * D.SIGNS[a].length); while (used[a + j]) j = (j + 1) % D.SIGNS[a].length; used[a + j] = 1; sg.push(D.SIGNS[a][j]); }
  const lk = r('lock'), lock = M.once || id === 'dev' || id === 'flyer' ? 0 : q < .4 ? (lk < .5 ? 12 : lk < .7 ? 24 : 6) : lk < .5 ? 1 : lk < .8 ? 6 : 12;
  return { id, slot, epoch, name: pick(D.VNAME, r('n')), person: pick(D.PNAME, r('p')), face: Math.floor(r('f') * 6), fee, mon: M.mon ? R1000(M.mon[0] + (M.mon[1] - M.mon[0]) * r('mon')) : fee, lock: sg.includes('契約は1か月ごとでよいと言った') ? 1 : lock, q, sg };
}
const ctr = r => r < 1.5 ? .17 : r < 2.5 ? .12 : r < 3.5 ? .09 : .23 * Math.pow(r, -.95) * (r > 20 ? .55 : 1);
const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0), 0, .72);
/* 店の名前の力。cfg.nv がある店（名前の仕組みができてから始めた店）だけに効く */
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, sns: 1, churn: 1, walk: 1, stf: 0, z: 0 };
const nm = S => S.nm ?? S.cfg.name;
const nameFx = S => { if (!S.cfg.nv) return NM0; let N = nameOf(nm(S), S.mk, S.shop.menu); if (S.flags.nfix === nm(S) && N.ad) N = nameOf(N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' '), S.mk, S.shop.menu); return S.flags.furi === nm(S) && N.M.hard.length ? { ...N, ref: Math.max(N.ref, .96), churn: Math.min(N.churn, 1.006), walk: N.walk / .97, ai: Math.max(N.ai, -1) } : N; };
/* 名前だけを変えて、地図の順位をくらべる（口コミ40件・★3.8・地図の対策が半分すすんだ店で） */
function nameRank(mk, name, menu) {
  const N = nameOf(name, mk, menu), s0 = .47 * 50 + 9 * Math.log10(41) + 14 * .3 + 4, at = (k, p) => { const n = Math.max(2, mk.comp * D.WORDS[k].c * 4 + 1); return Math.max(1, 1 + n * Math.pow(clamp((68 - s0 - p) / 50), 1.15)); };
  return { N, r: ['city', 'near', 'type'].map(k => { const fa = at(k, 0), fb = at(k, N.pt[k]); return { k, n: Math.round(Math.max(2, mk.comp * D.WORDS[k].c * 4 + 1)) + 1, a: Math.round(fa), b: Math.round(fb), fa, fb }; }) };
}
function qual(S, id) { const p = S.pol.ms[id]; if (!p || !p.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = S.staff.filter(s => s.start <= S.m).sort((a, b) => b.web - a.web)[0]; return b ? b.web : 0; } return p.v.q; }
const words = S => Object.keys(D.WORDS).filter(k => { const n = D.WORDS[k].need; return !n || (n === 'late' ? S.pol.hours === 'late' : n === 'road' ? S.cfg.loc === 'road' : n === 'family' ? S.shop.seats >= 24 : S.shop.seats <= 14); });
const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name)).replace('{味}', D.MENUS[S.shop.menu].w);
function rateF(S) { return clamp(.35 + .52 * (S.rev.avg - 2.8), .2, 1.25) * (S.rev.n < 5 ? .7 : 1); }
// ねらう言葉ごとの、地図の順位・検索の順位・AIで名前が出る割合・月の検索の数
function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pop = Math.pow(1 + mk.g, S.m / 12), hpq = lv.hp, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m ? 90 : 0;
  for (const k of words(S)) {
    const w = D.WORDS[k], f = pol.words.includes(k), n = Math.max(2, mk.comp * w.c * 4 + 1);
    const base = 9 * Math.log10(1 + rev.n) + 14 * (rev.avg - 3.5) * Math.min(1, rev.n / 12);
    const s = .47 * lv.meo * (f || tm ? 1 : .68) + base + (f ? 4 : 0) + (N.pt[k] || 0) - (S.flags.pen > S.m ? 25 : 0) - stop, mp = s => Math.max(1, 1 + n * Math.pow(clamp((68 - s) / 50), 1.15)), map = mp(s);
    const s2 = lv.hp ? .52 * lv.seo * (f || ts ? 1 : .5) + .22 * hpq + 3 * Math.log10(1 + rev.n) + N.seo : 0, seo = lv.hp ? 1 + 6 * clamp((90 - s2) / 34) + mk.comp * w.c * 2 * clamp((52 - s2) / 45) : 0;
    const X = .42 * lv.llmo * (f || ta ? 1 : .5) + .12 * hpq + 9 * (rev.avg - 3.5) + 7 * Math.log10(1 + rev.n) + (pol.ms.portal?.mode ? 5 : 0) + .12 * lv.meo + S.fame * 10 + N.ai, need = 37 + 6 * Math.log(1 + mk.comp * w.c), p = Math.min(.92, sig((X - need) / 7));
    const V = mk.Tm * w.v * pop;
    sg.push({ k, f, name: wordName(S, k), n: Math.round(n), map: Math.round(map), seo: Math.round(seo), ai: p, vm: V * (1 - ai * .45), vs: V * .4 * (1 - ai * .6), va: V * ai * .55 * (w.ai || 1), vis: w.vis, ...(N.pt[k] ? { m0: Math.round(mp(s - N.pt[k])) } : 0) });
  }
  return sg;
}
// 今の店のかたちで、どこまで人をさばけるか
function capacity(S) {
  const { shop, pol, own } = S, H = D.HOURS[pol.hours], week = openWeek(S), days = week * 4.33, st = S.staff.filter(s => s.start <= S.m), od = Math.min(pol.od, week);
  const oh = od * 4.33 * (H.h + 1) * 1.12, sh = st.reduce((a, s) => a + s.hrs * (.5 + .0083 * s.skill) * (.85 + .15 * s.mood / 70), 0), per = .17 * (shop.ticket ? .84 : 1) * (shop.washer ? .92 : 1) * (S.pol.hours === 'lunch' ? .86 : 1);
  const seat = shop.seats * H.turn * (shop.ticket ? 1.07 : 1) * days, labor = (oh + sh) * (own.hp < 40 && od ? 1 - (40 - own.hp) / 40 * .2 : 1) / per;
  return { days, seat, labor, cap: Math.min(seat, labor), by: labor < seat ? 'labor' : 'seat', oh, sh, week };
}
const keyHolder = S => S.staff.some(s => s.start <= S.m && (s.type === 's' || s.skill >= 58));
const openWeek = S => keyHolder(S) ? S.pol.week : Math.min(S.pol.week, S.pol.od);
function hpPlan(S) {
  const { pol, own } = S, H = D.HOURS[pol.hours], mo = month(S.m), od = Math.min(pol.od, 7), it = [];
  const hot = mo >= 7 && mo <= 9 && !S.shop.aircon ? 1.16 : 1, last = S.hist[S.hist.length - 1], load = last ? last.load : .5;
  if (od) it.push(['店に立つ（週' + od + '日）', -Math.round(od * 4.33 * (H.h + 2) / 286 * 43 * hot * (1 + .4 * Math.max(0, load - .85)) * 10) / 10]);
  it.push([pol.acct ? '税理士とのやりとり' : 'お金の計算・仕入れ', pol.acct ? -1.5 : -5]);
  if (S.staff.length) it.push(['スタッフのシフトと相談', -Math.round(S.staff.length * 1.1 * (1.3 - own.mng) * 10) / 10]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  if (pol.hire) it.push(['求人と面接', -2]); if (pol.mk) it.push(['マケスクで勉強する', -2]);
  it.push(['休んで回復', od >= 7 ? 45 : 52]);
  const sum = it.reduce((a, b) => a + b[1], 0); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}
// ── 操作（記録して、あとで同じ運のまま計算し直せる） ──
function act(S, a, silent) {
  const [t, x, y] = a; let ok = true;
  if (t === 'pol') { S.pol[x] = y; if (x === 'offer') S.pol.offer = Math.max(minNow(S), y); }
  else if (t === 'words') S.pol.words = x.slice(0, 3);
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 });
  else if (t === 'eq') ok = buy(S, x);
  else if (t === 'take') { const c = S.cand.find(c => c.id === x); if (c) { S.cand = S.cand.filter(z => z !== c); const s = { ...c, start: S.m, since: S.m, mood: 68 }; if (c.type === 's' && c.fee) pay(S, c.fee, '人材紹介の手数料'); S.staff.push(s); } else ok = false; }
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { S.staff = S.staff.filter(z => z !== s); pay(S, Math.round(s.type === 's' ? s.wage : s.wage * s.hrs), 'やめてもらうスタッフへの手当'); S.staff.forEach(z => z.mood -= 8); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s) { s.wage += y; s.mood = clamp(s.mood + 12, 0, 100); } else ok = false; }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'name') ok = rename(S, x);
  else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  if (ok && !silent) S.log.push([S.m, a]);
  return ok;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id];
  if (cur && cur.mode === 3 && cur.v.lock > 1 && !M.once) { const left = cur.since + cur.v.lock - S.m; if (left > 0 && (p.mode !== 3 || p.v.name !== cur.v.name)) pay(S, Math.round(left * cur.v.fee * .5), `${M.n}の契約を途中でやめたお金`); }
  if (!p.mode) { delete S.pol.ms[id]; return true; }
  const q = { mode: p.mode, since: cur && cur.mode === p.mode && (p.mode !== 3 || (p.v && cur.v && p.v.name === cur.v.name)) ? cur.since : S.m, budget: p.budget || M.min || 0, plan: p.plan ?? 1 };
  if (p.mode === 3) q.v = p.v.q != null ? p.v : vendor(S, id, p.v.slot, p.v.epoch);
  if (M.once) {
    if (S.lv.hp && !p.redo) return false;
    if (p.mode === 1) { pay(S, M.selfCost, 'ホームページ作成サービスの代金'); hpAdd(S, -M.self); S.flags.hpNew = { m: S.m + 1, q: 20 + 34 * skillOf(S, id), mon: 1500 }; }
    else { pay(S, q.v.fee, `ホームページ制作（${q.v.name}）`); S.flags.hpNew = q.v.tr ? { m: S.m + 1, q: 100, mon: q.v.mon, tr: 1 } : { m: S.m + 2, q: 34 + 60 * q.v.q, mon: q.v.mon }; }
    return true;
  }
  if (id === 'dev' && p.mode === 3) { pay(S, q.v.fee, `味の相談料（${q.v.name}）`); S.own.taste += Math.max(0, 96 - S.own.taste) * .16 * q.v.q; S.own.cap = Math.max(S.own.cap, S.own.taste + 4); S.flags.devPro = S.m; return true; }
  if (id === 'llmo' && q.v?.tr) for (const k in D.TR.ms.llmo.inc) if (S.pol.ms[k]?.v?.tr) delete S.pol.ms[k];   // 中に入っているものは、二重に払わない
  S.pol.ms[id] = q; return true;
}
const price4 = (S, id) => id === 'renew' ? R1000(D.LEVELS[Math.min(3, S.shop.level + 1)].per * S.shop.tsubo * .62) : id === 'ticket' || id === 'washer' || id === 'aircon' || id === 'noodle' ? D.EQUIP[id].cost : D.EQUIP[id].cost;
function buy(S, id) {
  const s = S.shop, c = price4(S, id), E = D.EQUIP[id]; if (S.cash < c) return false;
  if (id === 'sign1') { if (s.sign >= 1) return false; s.sign = 1; } else if (id === 'sign2') { if (s.sign >= 2) return false; s.sign = 2; }
  else if (id === 'clean') { s.dirt = Math.max(0, s.dirt - 26); s.eq = Math.max(0, s.eq - 8); }
  else if (id === 'renew') { if (s.level >= 3) return false; s.level++; s.atm = D.LEVELS[s.level].atm; s.dirt = 0; s.eq = Math.max(0, s.eq - 30); if (!s.sign) s.sign = 1; mod(S, 'open', .55, 1, '内装工事で2週間お休み'); mod(S, 'walk', 1.18, 4, '新しくなった店'); }
  else { if (s[id]) return false; s[id] = 1; }
  if (E.hp) hpAdd(S, -E.hp); pay(S, c, E.n); return true;
}
/* 店の名前を変える：看板・のれんを作り直すお金がかかり、しばらくは人にも地図にも忘れられる */
const NMAX = 14, nameCost = S => R1000((210000 + S.shop.seats * 5000) * [1, 1.35, 2][S.shop.sign]);
function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板・のれんのかけかえ'); S.nm = n; S.flags.ren = S.m; mod(S, 'ref', .8, 4, '店の名前が変わって、まだ覚えられていない'); mod(S, 'map', .88, 2, '地図の登録を、新しい名前に直している'); return true; }
const loanMax = (S, k) => { const h = S.hist.slice(-6), net = h.reduce((a, b) => a + b.oper, 0) / Math.max(1, h.length); if (k === 'family') return S.flags.family ? 0 : 1000000; if (k === 'biz') { const v = Math.floor((2000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; } return S.m < 6 || S.flags.kouko > S.m - 6 ? 0 : clamp(R1000(net * 22 / 100) * 100, 0, 12000000 - S.loan.b * .3) | 0; };
function borrow(S, k, n) {
  n = Math.min(n, loanMax(S, k)); if (n <= 0) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '家族から借りたお金' }); }
  else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .15, n: 36, g: 0, name: 'ビジネスローン（年15%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k, b: n, p: n, r: .029, n: 84, g: 3, name: '追加の借入（公庫）' }); }
  gain(S, n, '借りたお金'); return true;
}
// ── 出来事 ──
function genEvents(S) {
  const out = [], ease = S.m < 18 ? 1 : S.m < 36 ? .7 : .5; if (S.over) return out;   // 店に慣れてくると、小さな出来事は減る（後半はまとめて進めやすい）
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.once && S.done[id] != null || e.x) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 6)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); if (S.cfg.nv) for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  r.forEach(e => { S.done[e.id] = S.m; if (EVENTS[e.id].init) EVENTS[e.id].init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); });
  return r;
}
// ── 1か月すすめる ──
function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = E.auto ? E.auto(S, e) : E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, shop, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.hist[S.hist.length - 1], Loc = D.LOCS[S.cfg.loc], Menu = D.MENUS[shop.menu], H = D.HOURS[pol.hours];
  const pop = Math.pow(1 + mk.g, t), prefLove = Menu.love[mk.pref] || 1, spend = {}, ch = {};
  // 施策の力がたまる／へる
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { lv.hp = Math.max(lv.hp, S.flags.hpNew.q); S.flags.hpMon = S.flags.hpNew.mon; S.flags.hpTr = S.flags.hpNew.tr || 0; S.flags.hpNew = null; }
  lv.hp = Math.max(0, lv.hp - .35 * (lv.hp > 0 && !S.flags.hpTr ? 1 : 0));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'stamp']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !lv.hp)) {
      const q = qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1;
      lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * Math.max(.12, 1 - lv[id] / cap));
      if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011);
    } else lv[id] = Math.max(id === 'meo' ? 6 : 0, lv[id] - M.decay);
  }
  if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014));   // 集客の勉強をつづけると、自分でやるときの腕が上がる
  if (pol.ms.dev?.mode === 1) own.taste += Math.max(0, own.cap - own.taste) * .042; else own.taste = Math.max(38, own.taste - .1);   // まわりの店の味も上がっていく
  // 満足度に関わるもの
  const cp = capacity(S), st = S.staff.filter(s => s.start <= m), hpF = own.hp < 40 && pol.od ? 1 - (40 - own.hp) / 40 * .22 : 1, od = Math.min(pol.od, cp.week), ownShare = cp.week ? od / cp.week : 0;
  const sSk = st.length ? st.reduce((a, s) => a + s.skill, 0) / st.length : 40, G = D.GRADES[pol.grade];
  const tasteK = own.taste + G.t + (shop.noodle ? 5 : 0), taste = tasteK * (ownShare * hpF + (1 - ownShare) * (.86 + sSk / 1000)), svcN = own.svc * (ownShare * .6 + (st.length ? 0 : .4)) + (st.length ? sSk * (1 - ownShare * .6) : 0), svc = svcN * hpF;
  // 値段の感じ方
  const p0 = mk.p0 * infl(m, .021) * (Menu.cost / 300) ** .35, fair = p0 * (.73 + .0043 * taste), pr = pol.price / fair, priceF = clamp(Math.pow(1 / pr, .9), .55, 1.25);
  // 新しいお客さん
  const N = nameFx(S), boom = m === 0 ? 1.8 : m === 1 ? 1.4 : m === 2 ? 1.12 : 1, lateF = pol.hours === 'late' ? Loc.late * (.94 + .12 * mk.u) : H.f, openF = cp.days / 26 * mget(S, 'open'), cF = 1 / (1 + .045 * mk.comp), snow = [1, 2].includes(mo) && ['北海道', '青森', '岩手', '秋田', '山形', '新潟', '富山', '石川', '福井', '長野', '福島'].includes(mk.pref) ? .87 : 1;
  const tr = S.cfg.loc === 'road' ? .0041 : .0047, look = (.8 + .1 * shop.level) * [.7, 1, 1.35][shop.sign] * (shop.nobori ? 1.05 : 1), rf = rateF(S), hpB = 1 + lv.hp / 700, all = openF * lateF * prefLove * priceF;
  ch.walk = mk.flow * 26 * tr * look * cF * SEAS[mo - 1] * snow * boom * (.86 + .14 * clamp((rev.avg - 3) / 1)) * all * mget(S, 'walk') * pop * (1 - .64 * S.seen) * N.walk;
  S.seen = clamp(S.seen + (1 - S.seen) * ch.walk / (mk.flow * .9 + 1) - S.seen * (.006 + .022 * mk.u ** 3), 0, 1);
  const W = wordTable(S); ch.map = ch.seo = ch.ai = 0; if (S.flags.stop > m) W.forEach(w => w.vm = 0);   // 登録が止まっている月は、地図に出ない
  const xm = isTr(S, 'meo') ? 1.3 : 1, xs = isTr(S, 'seo') ? 2 : 1, xa = isTr(S, 'llmo') ? 2.4 : 1;   // 写真や説明がそろっていると、同じ順位でも選ばれやすい
  for (const w of W) { w.gm = w.vm * ctr(w.map) * .36 * w.vis * rf * hpB * xm; w.gs = w.seo ? w.vs * ctr(w.seo) * .1 * w.vis * rf * xs : 0; w.ga = w.va * w.ai * .1 * w.vis * rf * xa; ch.map += w.gm; ch.seo += w.gs; ch.ai += w.ga; }
  for (const k of ['map', 'seo', 'ai']) ch[k] *= all * mget(S, k);
  const ad = (id, cost, lim, x = 1) => { const p = pol.ms[id]; if (!p?.mode || (D.MEAS[id].need && !lv.hp)) return 0; const q = qual(S, id), n = p.budget / (cost * infl(m, .03)) * (.5 + .75 * q) * x * hpB, L = mk.Tm * lim; return L * (1 - Math.exp(-n / L)) * clamp(rf, .4, 1.2) * all; };
  ch.search = ad('search', 2300, .004); ch.meta = ad('meta', 1050, .006, m < 3 ? 1.5 : 1); ch.lineads = ad('lineads', 1250, .005, .75 + .4 * Loc.fam); ch.gptads = ad('gptads', 4000 * Math.exp(-.2 * t), .0012 + aiShare(m) * .009);
  if (pol.ms.portal?.mode) ch.portal = mk.Tm * .0016 * [.55, 1, 1.32][pol.ms.portal.plan] * rf * all;
  if (pol.ms.flyer?.mode) { const p = pol.ms.flyer, run = m - p.since, n = Math.min(mk.T * 1.6, p.mode === 1 ? 2600 : p.mode === 2 ? 3200 : 10000); ch.flyer = n * .0027 * Loc.flyer * Math.pow(.88, Math.min(6, run)) * (m < 3 ? 1.6 : 1) * (p.mode === 3 ? .6 + .7 * p.v.q : 1) * all; }
  if (lv.sns > 0 || S.fol > 0) {
    S.fol = S.fol * .988 + (6 + lv.sns * 1.15) * (.7 + .9 * mk.u) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1); ch.sns = S.fol * .024 * clamp(lv.sns / 45, .15, 1.15) * all * N.sns;
    if (lv.sns > 12 && r('buzz') < .012 + .045 * lv.sns / 100) { const b = 120 + 900 * r('buzz2') ** 2.2 * (.5 + lv.sns / 100); ch.buzz = b * all; S.fol += b * 2.2; S.buzzed = m; }
  }
  ch.ref = (S.fans * .03 * sig(((last?.sat || 55) - 62) / 7) + (last?.served || 0) * .006) * all * N.ref * mget(S, 'ref');
  if (S.guest) { ch.event = S.guest; S.guest = 0; }
  const room = clamp(1 - S.fans / (mk.P / (1 + .22 * mk.comp * mget(S, 'rival')) * pop * mk.love), .06, 1), noise = .95 + .1 * r('n');
  let nw = 0; for (const k in ch) { ch[k] *= (k === 'event' ? 1 : (.35 + .65 * room)) * noise; nw += ch[k]; }
  // また来る人
  const freq = 1.28 * Loc.freq * (Menu.freq || 1) * clamp(Math.pow(1 / pr, .55), .7, 1.15) * (1 + .17 * lv.line / 100 + .07 * lv.stamp / 100 * (.7 + .6 * (Loc.conv - .8))) * SEAS[mo - 1] * openF * Math.min(1.08, lateF);
  const back = S.fans * freq * noise, want = nw + back, load = want / Math.max(1, cp.cap), served = want / Math.pow(1 + Math.pow(load, 5), .2), lost = want - served, kr = served / Math.max(1, want);
  // 満足度
  const wait = 9 * Math.max(0, load - .92) + (lost / Math.max(1, want)) * 14, sat = clamp(63 + .52 * (taste - 63) + .17 * (svc - 52) + .07 * (shop.atm - 50) - .13 * shop.dirt - 58 * Math.max(-.12, pr - 1) - wait, 5, 98);
  const conv = (.1 + .52 * sig((sat - 62) / 8.5)) * Loc.conv * (Menu.conv || 1) * (1 + .22 * lv.line / 100), churn = (.055 + .2 * (1 - sig((sat - 55) / 8.5))) * (1 - .17 * lv.line / 100 - .07 * lv.stamp / 100) * mget(S, 'churn') * N.churn;
  S.fans = Math.max(0, S.fans * (1 - churn) + (nw * kr) * conv * room);
  const rn = served * (.005 + .024 * lv.review / 100) * (.8 + .4 * r('rv')), rv = clamp(1 + 4 * sig((sat - 50) / 15) + .1 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5); if (rn > 0) { rev.avg = (rev.avg * (rev.n + 4) + rv * rn) / (rev.n + 4 + rn); rev.n += rn; }
  // お金
  S.food *= 1 + .026 / 12; const extra = 105 + 90 * clamp(svc / 100), sales = Math.round(served * (pol.price + extra)), cust = served;
  const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); };
  add('food', '材料', served * ((Menu.cost * G.c * (shop.noodle ? .88 : 1)) * S.food + 34)); const cost0 = line[0]?.[2] || 0;
  let lab = 0; for (const s of st) lab += s.type === 's' ? s.wage * 1.155 : s.wage * s.hrs; add('labor', '人件費', lab); add('rent', '家賃', shop.rent); add('util', '電気・ガス・水道', (38000 + shop.seats * 1900 + served * 26) * infl(m, .025)); add('other', 'こまかい経費', 26000 + served * 13 + sales * .013);
  let ms = 0; const sp = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } };
  for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; else if (p.mode === 1 && M.selfCost) n += M.selfCost; else if (p.mode === 2 && id === 'flyer') n += 26000; sp(id, n * (M.ad || p.v?.tr ? 1 : infl(m, .015))); }
  if (S.flags.hpMon && lv.hp) sp('hp', S.flags.hpMon); if (S.flags.lease > 0) { sp('lease', 38000); S.flags.lease--; } add('promo', '集客', ms);
  if (pol.acct) add('acct', '税理士', 22000 * infl(m, .02));
  let hireCost = 0; if (pol.hire === 'site') hireCost = 45000; add('hire', '求人広告', hireCost);
  let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; intr += l.b * l.r / 12; const g = l.t0 ?? (l.t0 = m), k = m - g >= l.g ? Math.min(l.b, l.p / l.n) : 0; l.b -= k; prin += k; } add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = 200000 * infl(m, .02);
  S.tax.prof += oper; S.tax.sales = (S.tax.sales || 0) + sales; let tax = 0;
  if (mo === 3) { const pf = Math.max(0, S.tax.prof - 1130000 - (m < 96 ? S.open.dep / 8 : 0)); tax += pf * (pf > 9e6 ? .4 : pf > 5e6 ? .33 : pf > 2.5e6 ? .27 : .2); if (m >= 35 && S.tax.sales > 1e7) tax += S.tax.sales * .0364; S.flags.taxLast = tax; S.tax.prof = 0; S.tax.sales = 0; }
  const net = oper - prin - live - tax; S.cash += net;
  // 体力・よごれ・道具
  S.wearLoad = load; const hpp = hpPlan(S); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); shop.dirt = clamp(shop.dirt + .7 + served / 2600 - (load < .8 && st.length ? .7 : 0), 0, 100); shop.eq += 1; if (own.sk) own.svc = Math.min(82, own.svc + .1); S.fame = Math.max(0, S.fame - .03);
  let sick = 0; if (own.hp <= 0 && pol.od) { sick = 1; own.hp = 46; pay(S, 120000, '病院代'); mod(S, 'open', keyHolder(S) ? .85 : .5, 2, '店主が倒れて休み'); S.flags.sick = (S.flags.sick || 0) + 1; S.fans *= .94; }
  // スタッフ
  const mk2 = wageNow(S);
  for (const s of st) { const wr = s.type === 's' ? s.wage / (mk2 * 178) : s.wage / mk2; s.skill = Math.min(s.tal, s.skill + 1.5 * (.7 + .6 * own.mng)); s.mood = clamp(s.mood + (wr - 1) * 55 + (own.mng - .42) * 9 - 13 * Math.max(0, load - .95) - (own.hp < 25 ? 3 : 0) + (64 - s.mood) * .12, 0, 100); }
  const gone = []; for (const s of st) { const pq = (s.mood < 32 ? .22 : s.mood < 48 ? .085 : s.mood < 62 ? .03 : .014) * (s.type === 's' ? .7 : 1) * (mo === 3 && s.type === 'a' ? 2.2 : 1); if (rnd(S.seed, m, 'quit', s.name) < pq) gone.push(s); } S.staff = S.staff.filter(s => !gone.includes(s));
  S.cand = []; if (pol.hire) { const ag = pol.hire === 'agent', wr = (ag ? 1 : pol.offer / mk2), base = pol.hire === 'paper' ? .28 : ag ? .55 : .8, P = base * clamp(1 + (wr - 1) * 7, .08, 1.7) * Math.pow(.965, t) * (.75 + .5 * clamp((rev.avg - 3) / 1.4)); for (let i = 0; i < (pol.hire === 'site' ? 3 : 1); i++) if (r('cd', i) < P * (i ? .5 : 1)) S.cand.push(cand(S, i, ag ? 's' : 'a')); if (S.cand.length) { } }
  // 記録
  const R = { m, y: year(m), mo, ch, nw, back, want, served, lost, sales, line, costs, oper, live, prin, tax, net, cash: S.cash, hp: own.hp, sat, taste, svc, conv, churn, fans: S.fans, rev: { ...rev }, cap: cp, load, W, spend, once: S.once, gone, sick, price: pol.price, fair, staff: S.staff.length, fol: S.fol, lv: { ...lv }, hpp };
  R.oneoff = S.once.reduce((a, b) => a + b[1], 0); S.once = []; S.hist.push(R);
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0;
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++;
  const mn = minNow(S), low = S.staff.filter(s => s.type === 'a' && s.wage < mn); S.cand.forEach(c => { if (c.type === 'a' && c.wage < mn) c.wage = Math.ceil(mn / 10) * 10; }); if (low.length) { low.forEach(s => s.wage = mn); R.mw = [mn, low.length]; } pol.offer = Math.max(pol.offer, Math.ceil(mn / 10) * 10);   // 最低賃金は毎年10月に上がる
  if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m };
  S.ev = genEvents(S); return R;
}
function cand(S, i, type) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', type, i, ...k), age = type === 's' ? 24 + Math.floor(r('a') * 26) : r('a') < .55 ? 17 + Math.floor(r('b') * 8) : 26 + Math.floor(r('b') * 38), g = r('g'), sk = type === 's' ? 42 + r('s') * 34 : 16 + r('s') * 42;
  const mw = wageNow(S), wage = type === 's' ? R1000(mw * 178 * (.94 + .2 * r('w') + sk / 700)) : S.pol.offer;
  return { id: 'c' + S.m + '_' + i, name: pick(D.PNAME, r('n1')) + ' ' + pick(D.GNAME, r('n2')), age, face: Math.floor(g * 8), type, wage, hrs: type === 's' ? 195 : [55, 80, 105][Math.floor(r('h') * 3)], skill: sk, tal: Math.min(96, sk + 18 + r('t') * 34), web: clamp((age < 30 ? .32 : .16) + r('w2') * .42), fee: type === 's' ? R1000(wage * 12 * .3) : 0, say: Math.floor(r('say') * 8) };
}
// お客さんが1人も来なくても、毎月出ていくお金
const fixedCost = (S) => { const st = S.staff.reduce((a, s) => a + (s.type === 's' ? s.wage * 1.155 : s.wage * s.hrs), 0); return S.shop.rent + 38000 + S.shop.seats * 1900 + 26000 + st + 200000 + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + (l.b > 0 && S.m - (l.t0 ?? S.m) >= l.g ? l.p / l.n : 0), 0); };
// あと何か月もつか（この店、あとNか月でつぶれます）
function runway(S) { if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.net + b.tax * .9, 0) / h.length; return n >= 0 ? Infinity : Math.floor(S.cash / -n) + 4; }
function replay(cfg, city, pref, log, upto = D.MONTHS) { const S = newGame(cfg, city, pref); let i = 0; while (!S.over && S.m < upto) { while (i < log.length && log[i][0] <= S.m) { act(S, log[i][1]); i++; } step(S); } return S; }
const yearSales = S => { const h = S.hist.slice(-12); return h.reduce((a, b) => a + b.sales, 0) * (h.length ? 12 / h.length : 0); };

// 来年3月に来る税金の見こみ（いまのペースのまま行った場合）
function taxForecast(S) {
  const mo = month(S.m), left = (15 - mo) % 12 + 1, h = S.hist.slice(-3), av = k => h.length ? h.reduce((a, b) => a + b[k], 0) / h.length : 0, endM = S.m + left - 1;
  const pf = Math.max(0, S.tax.prof + av('oper') * left - 1130000 - (endM < 96 ? S.open.dep / 8 : 0)), sl = (S.tax.sales || 0) + av('sales') * left;
  return { left: left - 1, inc: pf * (pf > 9e6 ? .4 : pf > 5e6 ? .33 : pf > 2.5e6 ? .27 : .2), cons: endM >= 35 && sl > 1e7 ? sl * .0364 : 0 };
}
// いま気をつけること（大事な順）
function advise(S) {
  const l = S.hist[S.hist.length - 1], o = [], P = S.pol, t = taxForecast(S), man = n => Math.round(n / 1e4).toLocaleString('ja-JP') + '万円';
  if (S.cash < 0) o.push(['bad', `残高がマイナス。あと${Math.max(1, 4 - S.red)}か月のうちに0円より上へもどさないと、倒産です。`, 'money']);
  if (S.own.hp < 30 && P.od) o.push(['bad', `体力が残り${Math.round(S.own.hp)}。0になると倒れて、店を2週間休みます。`, 'staff']);
  if (l) {
    if (l.lost > l.want * .05) o.push(['warn', `先月、${Math.round(l.lost)}人が入れずに帰りました。足りないのは${l.cap.by === 'labor' ? '人手' : '席'}です。`, l.cap.by === 'labor' ? 'staff' : 'shop']);
    if (S.cand.length) o.push(['good', `バイトの応募が${S.cand.length}人来ています。`, 'staff']);
    if (t.inc + t.cons > 2e5 && t.left <= 5) o.push([S.cash < (t.inc + t.cons) * 1.4 ? 'bad' : 'warn', `${t.left ? t.left + 'か月後' : '今月末'}に、税金が約${man(t.inc + t.cons)}かかる見こみです。`, 'money']);
    if (l.nw < 260) o.push(['warn', `新しいお客さんは先月${Math.round(l.nw)}人だけ。店があることを、まだ知られていません。`, 'promo']);
    if (l.sat < 60) { const f = [['値段が、味のわりに高い', (l.price / l.fair - 1) * 58], ['味がまだ弱い', (66 - l.taste) * .52], ['接客が追いついていない', (55 - l.svc) * .17], ['店がよごれている', S.shop.dirt * .13], ['待ち時間が長い', Math.max(0, l.load - .92) * 9 + l.lost / l.want * 14]].sort((a, b) => b[1] - a[1])[0]; o.push(['warn', `もう一度来る人が少なめ。いちばんの理由は「${f[0]}」。`, 'shop']); }
    const s = S.staff.find(s => s.mood < 45); if (s) o.push(['warn', `${s.name}さんの元気がありません。やめてしまうかもしれません。`, 'staff']);
    if (S.staff.length && l.load < .42) o.push(['warn', 'お客さんの数に対して、人手が多すぎます。', 'staff']);
  } else o.push(['good', '開店の月です。まず、店を知ってもらうことから。', 'promo']);
  if (S.shop.dirt > 34) o.push(['warn', '油よごれが目立ってきました。', 'shop']);
  if (!Object.keys(P.ms).length && S.m > 0) o.push(['warn', '集客を、まだ何もしていません。', 'promo']);
  return o.slice(0, 4);
}
// 場所の見立て：ふつうに頑張った店が、2年目に毎月いくら残せそうか
function outlook(cfg, city, pref) {
  const S = newGame({ ...cfg, seed: 77 }, city, pref); S.cash = 1e9; for (const k of ['review', 'meo', 'line', 'dev']) act(S, ['ms', k, { mode: 1 }], true);
  for (let i = 0; i < 2; i++) S.staff.push({ id: 'q' + i, name: 'q', type: 'a', wage: S.pol.offer, hrs: 60, skill: 50, tal: 55, web: .3, mood: 90, start: 0 });
  let n = 0, c = 0, sv = 0; while (S.m < 24) { S.own.hp = 80; S.staff.forEach(z => z.mood = 90); S.ev = []; const l = S.hist[S.hist.length - 1]; if (l && S.m % 6 === 0) S.pol.price = Math.round(l.fair / 10) * 10; const R = step(S); if (R.m > 9) { n += R.net + R.tax; sv += R.served; c++; } }
  n /= c; const v = n - S.open.rent * .5 - S.open.sum * .01; return { net: n, served: sv / c / 26, star: v > 450000 ? 1 : v > 200000 ? 2 : v > -80000 ? 3 : v > -280000 ? 4 : 5 };
}

// 毎月おきる出来事。p=その月に起きる確率、c=選べること。人も会社も架空。



const yen = n => n >= 10000 ? (Math.round(n / 1000) / 10).toLocaleString('ja-JP') + '万円' : Math.round(n).toLocaleString('ja-JP') + '円';
const L = S => S.hist[S.hist.length - 1] || {}, st = S => S.staff.length, act1 = (S, id) => S.pol.ms[id]?.mode > 0, rate = (S, d) => { S.rev.avg = clamp(S.rev.avg + d, 1, 4.9); };
const SALE = ['meo', 'seo', 'llmo', 'sns', 'line', 'meta', 'search', 'flyer', 'hp'];
const PITCH = {
  meo: 'お店の地図の順位、見たことありますか？ いま近くのお店は、みんな対策を始めています。', seo: '「街の名前 ラーメン」で1ページ目に出たら、すごいことになりますよ。', llmo: '最近、ChatGPTでお店を探す人がふえています。お店の名前、出てきますか？',
  sns: 'インスタの運用、丸ごとお任せください。店長さんはラーメンだけ作っていればいいんです。', line: '一度来たお客さん、そのまま忘れられていませんか？ LINEで呼びもどしましょう。', meta: 'ラーメンの写真を、近くの人のスマホにだけ出せます。', search: '検索の一番上に、今日から出せます。', flyer: '近所のポスト1万軒に、うちのスタッフが配ります。', hp: 'ホームページ、まだないですよね？ いま作ると安くできます。',
};
const EVENTS = {
  salescall: { who: 'sales', cool: 2, n: '営業の電話', p: S => S.m < 1 || S.pol.nocall ? 0 : S.m < 30 ? .34 : .2,
    init: (S, e, r) => { const c = SALE.filter(k => !act1(S, k) && !(k === 'hp' && (S.lv.hp || S.flags.hpNew)) && !((k === 'seo' || k === 'search' || k === 'llmo') && !S.lv.hp)); e.k = c[Math.floor(r('k') * c.length)] || 'meta'; e.v = vendor(S, e.k, 'call'); e.v.fee = Math.round(e.v.fee * (.8 + r('d') * .35) / 1000) * 1000; },
    t: (S, e) => `「お忙しいところすみません。${e.v.name}の${e.v.person}です。${PITCH[e.k]}${e.k === 'hp' ? `制作は${yen(e.v.fee)}、` : D.MEAS[e.k].ad ? `広告費のほかに、手数料が毎月${yen(e.v.fee)}です。` : `毎月${yen(e.v.fee)}で、`}${e.v.lock > 1 ? `契約は${e.v.lock}か月からお願いしています。` : 'いつでもやめられます。'}」`,
    more: (S, e) => e.asked ? e.v.sg.map(s => D.signOf(e.k, s)) : null, ask: { l: 'くわしく聞いてみる', s: '体力 −1', f: S => hpAdd(S, -1) },
    c: (S, e) => [{ l: 'お願いする', s: D.MEAS[e.k].n, f: S => { const M = D.MEAS[e.k]; act(S, ['ms', e.k, { mode: 3, v: e.v, budget: M.min }], true); return `${e.v.name}と契約した。`; } }, { l: '断る', s: '電話を切って、仕込みにもどる', f: () => '断った。スープの火を見にもどる。' }] },
  star1: { who: 'phone', cool: 5, n: '★1の口コミがついた', p: S => S.rev.n < 4 ? 0 : clamp((72 - (L(S).sat || 60)) / 95, .02, .4),
    t: S => { const x = L(S); return x.load > 1 ? '「30分ならんだのに、店員さんに一度も目を合わせてもらえなかった。もう行きません。」' : x.svc < 45 ? '「味はふつう。水が出てこない。頼んでも返事がない。」' : (x.price || 0) > (x.fair || 1e9) * 1.06 ? '「この味でこの値段は高い。近くにもっと安くておいしい店がある。」' : '「スープがぬるかった。期待して行ったのに残念。」'; },
    c: () => [{ l: 'ていねいに返事を書く', s: '体力 −2', f: S => { hpAdd(S, -2); S.rev.n += 1; rate(S, -.01); mod(S, 'churn', .98, 2, ''); return '読んだ人から「返事がていねい」と言われた。評価はほとんど下がらなかった。'; } }, { l: '言い返す', s: 'だって、がんばっているのに', f: (S, e, r) => { S.rev.n += 1; rate(S, -.05); if (r('x') < .5) { mod(S, 'walk', .86, 3, '口コミの言い合いが広まった'); mod(S, 'map', .8, 3, '口コミの言い合いが広まった'); return '言い合いの画像がSNSで広まった。3か月ほど、客足がにぶる。'; } return '相手はそれきりだった。でも、読んだ人は少し引いている。'; } }, { l: 'そのままにする', s: '見なかったことにする', f: S => { S.rev.n += 1; rate(S, -.05); return '★の平均が少し下がった。'; } }] },
  fridge: { who: 'owner', cool: 5, pri: .3, n: '冷蔵庫がこわれた', p: S => clamp((S.shop.eq - 14) / 420, 0, .16),
    t: () => '朝、店に入ると、床がぬれている。冷蔵庫が止まっていた。中の肉は、もう使えない。',
    c: S => [{ l: '新品に買いかえる', s: `${yen(420000)}（だめになった材料も入れて）`, f: S => { pay(S, 420000, '冷蔵庫の買いかえと、だめになった材料'); S.shop.eq = Math.max(0, S.shop.eq - 40); return '新しい冷蔵庫が入った。しばらくは安心だ。'; } }, { l: '修理する', s: `${yen(130000)}（だめになった材料も入れて）`, f: S => { pay(S, 130000, '冷蔵庫の修理と、だめになった材料'); S.shop.eq += 4; return '動くようにはなった。修理の人は「長くはもたないですよ」と言った。'; } }], auto: () => 1 },
  rival: { who: 'news', cool: 14, n: '近くに大手チェーンができる', p: S => S.m < 4 ? 0 : .012 + .014 * S.mk.u,
    t: () => '歩いて3分の場所に、有名なラーメンチェーンが店を出すらしい。1杯は、うちより200円安い。',
    c: S => [{ l: '味で勝負する', s: '体力 −9、材料代 5万円', f: S => { hpAdd(S, -9); pay(S, 50000, '試作の材料'); S.own.taste = Math.min(S.own.cap, S.own.taste + 2.2); mod(S, 'rival', 1.28, 16, '近くに大手チェーン'); mod(S, 'walk', .9, 12, '近くに大手チェーン'); return 'お客さんは少し流れた。でも「やっぱりこっち」と言う人もいる。'; } }, { l: '100円値下げする', s: '1杯のもうけが減る', f: S => { S.pol.price = Math.max(500, S.pol.price - 100); mod(S, 'rival', 1.35, 16, '近くに大手チェーン'); mod(S, 'walk', .92, 12, '近くに大手チェーン'); return '値下げした。客数は少し守れた。1杯のもうけは減った。'; } }, { l: 'いつもどおり続ける', s: '', f: S => { mod(S, 'rival', 1.42, 18, '近くに大手チェーン'); mod(S, 'walk', .84, 14, '近くに大手チェーン'); return '最初の月、はっきりと客が減った。'; } }] },
  rivalclose: { who: 'news', cool: 20, n: 'ライバルの店が閉まった', p: S => S.m < 6 ? 0 : .014,
    t: () => '向かいのラーメン屋のシャッターに、紙がはってあった。「長い間ありがとうございました」。',
    c: () => [{ l: '紙の前で、少し立ち止まる', s: '', f: S => { mod(S, 'rival', .75, 24, 'ライバルが閉店'); mod(S, 'walk', 1.08, 12, 'ライバルが閉店'); return 'あの店のお客さんが、少しずつうちに来るようになった。'; } }] },
  flour: { who: 'news', cool: 14, n: '小麦と豚骨が値上がり', p: () => .035,
    t: () => '製麺所と肉屋から、同じ日に手紙が来た。来月から値上げするという。材料代は1割ほど上がる。',
    c: S => [{ l: `ラーメンを50円値上げする`, s: `${S.pol.price.toLocaleString()}円 → ${(S.pol.price + 50).toLocaleString()}円`, f: S => { S.food *= 1.07; S.pol.price += 50; return 'メニューの値段を書きかえた。何人かが、値段の前で足を止めた。'; } }, { l: '値段はそのまま', s: 'もうけが減る', f: S => { S.food *= 1.07; return 'お客さんは気づかない。通帳だけが知っている。'; } }] },
  raise: { who: 'staff', cool: 12, n: '「時給、上がりませんか」', p: S => st(S) && S.staff.some(s => s.mood < 62) ? .16 : 0, init: (S, e) => { e.s = [...S.staff].sort((a, b) => a.mood - b.mood)[0].id; e.nm = S.staff.find(s => s.id === e.s).name; },
    t: (S, e) => `閉店後、${e.nm}さんが言いにくそうに切り出した。「となりの駅のお店、うちより時給が高いみたいで…」`,
    c: (S, e) => { const s = S.staff.find(s => s.id === e.s), up = s && s.type === 's' ? 15000 : 60; return [{ l: s?.type === 's' ? '月給を1万5千円上げる' : '時給を60円上げる', s: '', f: S => { const s = S.staff.find(s => s.id === e.s); if (s) { s.wage += up; s.mood = clamp(s.mood + 24, 0, 100); } return '「ありがとうございます！」 翌日、いつもより早く来た。'; } }, { l: '今はむずかしいと話す', s: '体力 −1', f: S => { hpAdd(S, -1); const s = S.staff.find(s => s.id === e.s); if (s) s.mood = clamp(s.mood - 13 + 14 * S.own.mng, 0, 100); return '「…わかりました」と言って、帰っていった。'; } }]; } },
  noshow: { who: 'phone', cool: 6, n: 'バイトが来ない', p: S => st(S) ? .05 : 0,
    t: S => `土曜の昼、開店10分前。${S.staff[0]?.name || 'バイト'}さんが来ない。電話もつながらない。`,
    c: S => [{ l: S.staff.length > 1 ? '残りの人だけで回す' : '一人で回す', s: '体力 −8', f: S => { hpAdd(S, -8); return 'なんとか回した。まかないを食べたのは夕方の5時だった。'; } }, { l: '昼の営業をやめる', s: '売上が少し減る', f: S => { mod(S, 'open', .96, 1, '急な休み'); return '「本日休業」の紙をはった。通りの人が、紙を見て帰っていく。'; } }] },
  back: { who: 'owner', cool: 8, pri: .4, n: 'ぎっくり腰', p: S => S.pol.od && S.own.hp < 48 ? .05 + (48 - S.own.hp) / 260 : 0,
    t: () => '寸胴を持ち上げた瞬間、腰に電気が走った。立てない。',
    c: S => [{ l: '1週間休む', s: st(S) ? 'スタッフだけで開ける' : '店を閉める', f: S => { hpAdd(S, 16); mod(S, 'open', S.staff.length ? .9 : .76, 1, '腰をいためて休み'); return '布団の中で、天井ばかり見ていた。体は少し楽になった。'; } }, { l: 'コルセットをまいて立つ', s: '体力 −14', f: S => { hpAdd(S, -14); return '痛みどめを飲んで立った。スープの味が、よくわからなかった。'; } }] },
  heat: { who: 'owner', cool: 11, n: '厨房が45度', p: S => [7, 8].includes(month(S.m)) && !S.shop.aircon ? .5 : 0,
    t: () => '寸胴の前の温度計が45度をさしている。頭がぼうっとする。',
    c: S => [{ l: '厨房にエアコンを入れる', s: yen(450000), f: S => { if (S.cash < 450000) return 'お金が足りなかった。うちわであおぐ。'; pay(S, 450000, '厨房のエアコン'); S.shop.aircon = 1; return '涼しい風が出た。もっと早く入れればよかった。'; } }, { l: '首に氷をまいて立つ', s: '体力 −9', f: S => { hpAdd(S, -9); return '8月が終わるころには、体重が5キロ減っていた。'; } }] },
  subsidy: { who: 'news', cool: 23, n: '補助金の募集が始まった', p: S => month(S.m) === 5 && S.m > 0 ? .8 : 0,
    t: () => '商工会から案内が来た。小さな店の「集客や設備」に使える補助金。通れば50万円まで。書類は12枚。',
    c: () => [{ l: '自分で書類を書く', s: '体力 −13。通るのは半分くらい', f: (S, e, r) => { hpAdd(S, -13); if (r('x') < .42 + S.own.web * .35) S.flags.sub = S.m + 3; else S.flags.subng = S.m + 3; return '夜中に12枚書いた。結果は3か月後にわかる。'; } }, { l: '代行の人にたのむ', s: '前金5万円', f: (S, e, r) => { pay(S, 50000, '補助金の書類づくりの前金'); if (r('x') < .68) { S.flags.sub = S.m + 3; S.flags.subcut = .2; } else S.flags.subng = S.m + 3; return 'むずかしい書類は、代行の人が作ってくれた。通ったら、2割わたす約束だ。'; } }, { l: '今年は見送る', s: '', f: () => '書類をゴミ箱に入れた。' }] },
  subok: { who: 'news', pri: 2, cool: 5, n: '補助金が通った', p: S => S.flags.sub === S.m ? 1 : 0, t: () => '封筒の中に「採択」の2文字があった。', c: () => [{ l: '受け取る', s: '', f: S => { const n = 500000 * (1 - (S.flags.subcut || 0)); gain(S, n, '補助金'); S.flags.subcut = 0; return `${yen(n)}が入った。`; } }] },
  subng: { who: 'news', pri: 2, cool: 5, n: '補助金は通らなかった', p: S => S.flags.subng === S.m ? 1 : 0, t: () => '「今回は見送りとなりました」。夜中に書いた12枚を思い出した。', c: () => [{ l: 'しかたない', s: '', f: () => '来年もある。' }] },
  zasshi: { who: 'sales2', once: 1, n: '「芸能人が取材に行きます」', p: S => S.m > 2 && S.m < 40 ? .05 : 0,
    t: () => '「雑誌の取材で、俳優さんがお店にうかがいます。掲載料が9万8千円かかりますが、宣伝になりますよ」',
    c: () => [{ l: 'お願いする', s: yen(98000), f: S => { pay(S, 98000, '雑誌の掲載料'); S.guest = 6; return '写真を1枚とって、10分で帰った。その雑誌を読んだというお客さんは、まだ来ない。'; } }, { l: 'お金がかかるなら断る', s: '', f: () => '本当の取材なら、店がお金を払うことはふつうない。あとで先輩に聞いた。' }] },
  lease: { who: 'sales2', once: 1, n: '「ホームページ、月3万8千円だけです」', p: S => !S.lv.hp && !S.flags.hpNew && S.m > 1 ? .09 : 0,
    ask: { l: '電卓をたたいてみる', s: '', f: () => {} }, t: (S, e) => e.asked ? '電卓をたたいた。38,000円 × 60か月 ＝ 228万円。途中ではやめられない「リース契約」だった。' : '「はじめのお金は0円。ホームページも検索の対策も全部ついて、毎月たったの3万8千円。5年契約です」',
    c: (S, e) => [{ l: '契約する', s: '月38,000円 × 5年', f: S => { S.flags.lease = 60; S.flags.hpNew = { m: S.m + 1, q: 34, mon: 0 }; return 'ホームページはできた。よくあるひな形だった。'; } }, { l: '断る', s: e.asked ? '228万円は高すぎる' : '', f: () => '断った。相場を調べると、同じ作りのページは30万円くらいだった。' }] },
  google: { who: 'phone', once: 1, n: '「地図の会社のほうの者です」', p: S => S.m > 0 && S.m < 30 ? .07 : 0,
    t: () => '「お店の地図の登録に問題があります。今日中に5万5千円をお支払いいただかないと、地図から消えてしまいます」',
    c: () => [{ l: '払う', s: yen(55000), f: S => { pay(S, 55000, '地図の「登録料」'); return '何も変わらなかった。その番号には、もうつながらない。'; } }, { l: '会社の名前を聞く', s: '', f: () => '電話が切れた。お店の地図の登録は、もともと無料だ。' }] },
  fake: { who: 'sales2', once: 1, n: '「口コミ、ふやせますよ」', p: S => S.m > 3 && S.rev.n < 90 ? .06 : 0,
    t: () => '「★5の口コミを100件、8万円で書きます。バレませんよ。となりの店もやっています」',
    c: () => [{ l: '買う', s: yen(80000), f: (S, e, r) => { pay(S, 80000, '口コミの代金'); S.flags.fakeN = 90; S.rev.n += 90; S.rev.avg = Math.min(4.8, S.rev.avg + .45); S.flags.fakeAt = S.m + 2 + Math.floor(r('w') * 5); return '次の朝、★5が100件ならんでいた。どれも同じような文だった。'; } }, { l: '断る', s: '', f: () => 'お金で書かせた口コミは、見つかると全部消される。法律にもふれる。' }] },
  fakeout: { who: 'phone', pri: 3, once: 1, n: '口コミがごっそり消えた', p: S => S.flags.fakeAt === S.m ? .85 : 0, t: () => '朝、地図を開くと、口コミが100件ほど消えていた。「ふしぜんな口コミが見つかりました」と書いてある。',
    c: () => [{ l: '頭をかかえる', s: '', f: S => { S.rev.n = Math.max(3, S.rev.n - S.flags.fakeN * 1.15); S.rev.avg = Math.max(2.6, S.rev.avg - .7); S.flags.pen = S.m + 8; hpAdd(S, -8); return '地図の順位も大きく下がった。しばらく、もどらない。'; } }] },
  coupon: { who: 'sales', once: 1, n: '半額クーポンを1,000枚', p: S => S.m > 1 && S.m < 50 ? .05 : 0,
    t: S => `「共同購入サイトで、${S.pol.price.toLocaleString()}円のラーメンを半額で売りませんか。いちどに1,000人来ますよ」。売上の半分は、サイトの取り分だという。`,
    c: () => [{ l: '売る', s: '来店 約700人。1杯の取り分は値段の4分の1', f: S => { S.guest = 700; pay(S, Math.round(700 * S.pol.price * .75), 'クーポンの値引きと手数料'); mod(S, 'churn', 1.12, 2, '安い時だけの客で大混雑'); hpAdd(S, -10); return '店の前に行列ができた。いつもの人が、列を見て帰っていった。'; } }, { l: '断る', s: '', f: () => '1杯売るごとに赤字になる計算だった。' }] },
  influ: { who: 'influ', cool: 12, n: 'インフルエンサーからの連絡', p: S => S.m < 1 ? 0 : .035 + .02 * S.mk.u,
    t: () => '「フォロワー8万人です。無料で食べさせてもらえたら、動画で紹介します！」',
    c: () => [{ l: '来てもらう', s: '2人分をごちそうする', f: (S, e, r) => { pay(S, 2500, 'ごちそうしたラーメン'); const x = r('x'), k = S.own.taste > 66 ? .1 : 0; if (x < .4 - k) return '動画は出た。再生は800回。お客さんはふえなかった。'; if (x < .84 - k) { S.guest = 110; S.fol += 180; S.fame += .05; return '「スープがやばい」という動画が、まあまあ見られた。'; } S.guest = 620; S.fol += 900; S.fame += .2; return '動画が120万回再生された。次の日から、店の前に列ができた。'; } }, { l: '断る', s: '', f: () => '「そうですかー」と返ってきた。' }] },
  tv: { who: 'tv', cool: 24, pri: .3, n: 'テレビの取材', p: S => S.rev.n > 35 && S.rev.avg > 3.6 ? .012 + S.fame * .05 + (act1(S, 'press') ? .05 * (S.pol.ms.press.mode === 3 ? .5 + S.pol.ms.press.v.q : .8) : 0) : act1(S, 'press') ? .012 : 0,
    t: () => '地元のテレビ局のディレクターが、ラーメンを食べに来た。「夕方の番組で、紹介させてもらえませんか」',
    c: S => [{ l: '受ける', s: '3か月ほど、人がどっと来る', f: S => { S.guest = Math.round(500 + 700 * S.mk.u); mod(S, 'walk', 1.5, 3, 'テレビで紹介'); mod(S, 'map', 1.4, 4, 'テレビで紹介'); S.fame += .35; S.fol += 700; hpAdd(S, -4); return '放送の次の日、開店前に40人ならんだ。'; } }, { l: '常連さんのために断る', s: '', f: S => { mod(S, 'churn', .93, 6, '常連さんがよろこんだ'); return '常連さんが、だまって頭を下げた。'; } }] },
  bento: { who: 'customer', cool: 22, n: '秋祭りの屋台', p: S => [9, 10].includes(month(S.m)) ? .4 : 0,
    t: () => '商店会の人が来た。「今年の祭り、屋台を出しませんか。人は集まりますよ」',
    c: () => [{ l: '出る', s: '体力 −11。売上のほか、店を知ってもらえる', f: (S, e, r) => { hpAdd(S, -11); const n = R(60000 + 140000 * r('x')); gain(S, n, '祭りの屋台のもうけ'); S.guest = Math.round(20 + 70 * r('y')); return `もうけは${yen(n)}。「お店はどこ？」と何人にも聞かれた。`; } }, { l: '出ない', s: '', f: () => '祭りの日、店はいつもよりひまだった。' }] },
  next: { who: 'ooya', once: 1, pri: .4, n: 'となりの部屋が空いた', p: S => (L(S).load || 0) > .82 && S.m > 8 && S.shop.seats < 34 && S.cfg.loc !== 'road' ? .2 : 0,
    t: S => `大家さんが来た。「となりが空いたんだけど、つなげて広くするかい？」。席は${Math.round(S.shop.seats * .6)}ふえる。家賃は${yen(Math.round(S.shop.rent * .5))}上がる。`,
    c: S => { const c = Math.round(S.shop.tsubo * .55 * 330000 / 10000) * 10000 + S.shop.rent * 3; return [{ l: '広げる', s: yen(c), f: S => { if (S.cash < c) return 'お金が足りなかった。大家さんは残念そうに帰った。'; pay(S, c, '店を広げる工事'); S.shop.seats += Math.round(S.shop.seats * .6); S.shop.rent = Math.round(S.shop.rent * 1.5); S.shop.tsubo = Math.round(S.shop.tsubo * 1.55); return '壁がなくなって、店が広くなった。'; } }, { l: '今のままでいい', s: '', f: () => 'となりには、マッサージ屋さんが入った。' }]; }, auto: () => 1 },
  rentup: { who: 'ooya', cool: 30, pri: .5, n: '家賃の更新', p: S => S.m > 0 && S.m % 36 === 0 ? 1 : 0,
    t: S => `契約の更新の時期だ。大家さんは「まわりも上がっているから」と、家賃を${yen(Math.round(S.shop.rent * .07))}上げたいと言う。更新のお礼も1か月分いる。`,
    c: () => [{ l: '近くの家賃を調べて話し合う', s: '体力 −4', f: (S, e, r) => { hpAdd(S, -4); pay(S, S.shop.rent, '家賃の更新料'); if (r('x') < .35 + S.own.mng * .5) return '「長くいてくれるなら」と、値上げはなしになった。'; S.shop.rent = Math.round(S.shop.rent * 1.03); return '値上げは3%にまけてもらえた。'; } }, { l: 'そのまま受け入れる', s: '', f: S => { pay(S, S.shop.rent, '家賃の更新料'); S.shop.rent = Math.round(S.shop.rent * 1.07); return '来月から、家賃が上がる。'; } }] },
  health: { who: 'hokenjo', cool: 9, n: '保健所の検査', p: S => S.shop.dirt > 34 ? .2 : .03,
    t: S => S.shop.dirt > 34 ? '検査の人が、換気扇の油を指でさわった。「これは早めに直してください」' : '検査の人が、冷蔵庫の中とまな板を見ていった。',
    c: S => S.shop.dirt > 34 ? [{ l: '業者をよんで全部そうじする', s: yen(60000) + '、体力 −4', f: S => { pay(S, 60000, '大そうじ'); hpAdd(S, -4); S.shop.dirt = Math.max(0, S.shop.dirt - 30); return '換気扇が銀色だったことを、思い出した。'; } }, { l: 'あとでやる', s: '', f: S => { S.flags.dirty = S.m; return '「また来ますね」と言って帰った。'; } }] : [{ l: 'お茶を出す', s: '', f: () => '「きれいに使っていますね」と言われた。' }] },
  poison: { who: 'hokenjo', cool: 24, pri: 3, n: '食中毒が出た', p: S => S.shop.dirt > 48 || S.own.hp < 14 && S.pol.od ? .05 : 0, t: () => 'お客さんがおなかをこわして、病院に行った。保健所の人が来て、5日間の営業停止を言いわたした。',
    c: () => [{ l: 'お客さんの家へあやまりに行く', s: '体力 −6', f: S => { hpAdd(S, -6); pay(S, 180000, 'お見舞いと消毒'); mod(S, 'open', .8, 1, '営業停止'); mod(S, 'walk', .75, 5, '食中毒のうわさ'); mod(S, 'map', .75, 5, '食中毒のうわさ'); S.fans *= .8; rate(S, -.2); S.shop.dirt = Math.min(S.shop.dirt, 10); return '玄関先で頭を下げた。「また行くよ」と言ってくれた人もいた。'; } }] },
  jouren: { who: 'customer', cool: 12, n: '常連さんのひとこと', p: S => S.fans > 120 && (L(S).sat || 0) > 63 ? .1 : 0,
    t: (S, e) => ['「仕事でいやなことがあると、ここに来るんだよ」。いつもの席で、いつもの一杯。', '「うちの子、ここのラーメンしか食べないの」。小さな子が、どんぶりをかかえている。', '「先週、東京の有名店に行ったけどさ。こっちのほうがうまいよ」'][(S.m * 7) % 3],
    c: () => [{ l: 'ありがとうございます', s: '', f: S => { hpAdd(S, 7); return 'その日は、帰り道が短く感じた。'; } }] },
  aji: { who: 'customer', cool: 8, pri: .2, n: '「最近、味が変わった？」', p: S => S.own.hp < 34 && S.pol.od && S.fans > 40 ? .3 : 0, t: () => '常連さんが、どんぶりを見たまま言った。「責めてるんじゃないよ。大将、ちゃんと寝てる？」',
    c: () => [{ l: '週に1日、休みをふやす', s: '店に立つ日を1日へらす', f: S => { S.pol.od = Math.max(3, S.pol.od - 1); return '休むのも仕事のうちだ、と言われた。'; } }, { l: '「大丈夫です」と笑う', s: '', f: () => '常連さんは、何も言わずに帰った。' }] },
  mansion: { who: 'news', once: 1, n: '近くに大きなマンション', p: S => S.m > 10 && S.mk.u > .4 ? .012 : 0, t: () => '工事の囲いが外れて、14階建てのマンションがあらわれた。300家族が入るという。', c: () => [{ l: 'チラシを入れに行く', s: '体力 −4', f: S => { hpAdd(S, -4); S.guest = 90; mod(S, 'walk', 1.12, 60, '近くに新しいマンション'); return '引っこしの荷物の横で、チラシを読んでいる人がいた。'; } }, { l: 'ながめる', s: '', f: S => { mod(S, 'walk', 1.08, 60, '近くに新しいマンション'); return '窓の明かりが、1つずつふえていく。'; } }] },
  exit: { who: 'news', once: 1, n: '人の流れが変わった', p: S => S.m > 14 && S.cfg.loc !== 'jutaku' ? .008 : 0, t: S => S.cfg.loc === 'road' ? '新しいバイパスが開通した。店の前の車が、目に見えて減った。' : '駅の反対側に、新しい改札ができた。朝の人の波が、そちらへ動いた。', c: () => [{ l: '通りをながめる', s: '', f: S => { mod(S, 'walk', .8, 120, '人の流れが変わった'); return '通りがかりの人だけにたよるのは、もうむずかしい。'; } }] },
  taxwarn: { who: 'senpai', once: 1, pri: 1, n: '「消費税の準備、していますか」', p: S => S.m === 25 ? 1 : 0, t: S => `同業の先輩に言われた。「3年目の分から消費税がくるぞ。年に${yen(Math.max(300000, (L(S).sales || 1e6) * 12 * .0364))}くらい。来年の3月にまとめて来るから、使っちゃだめだ」`, c: () => [{ l: 'カレンダーに書いておく', s: '', f: () => '3月のところに、赤い丸をつけた。' }] },
  aikyaku: { who: 'student', once: 1, pri: .6, n: '「AIに聞いたら、ここが出てきて」', p: S => (L(S).W || []).some(w => w.ai > .5) && S.m > 6 ? .6 : 0, t: S => '大きなカバンの学生が、スマホを見せた。「この辺でおすすめのラーメンは？って聞いたら、最初にこのお店が出てきました」', c: () => [{ l: '画面を見せてもらう', s: '', f: S => { S.fame += .03; hpAdd(S, 3); return '自分の店のことを、機械がほめている。ふしぎな気分だ。'; } }] },
  senpai: { who: 'senpai', once: 1, pri: .8, n: '同業の先輩が来た', p: S => S.m === 3 ? 1 : 0, t: S => { const x = L(S); return x.load > .95 ? '「混んでるね。でも、入れなくて帰った人の数、数えてる？ 人を入れるか、席をふやすか、考えどきだよ」' : x.net > 0 ? '「3か月目で黒字か。たいしたもんだ。でも、開店のお祝いで来てくれた人は、もう来ないぞ。ここからが本番だ」' : (x.nw || 0) < 350 ? '「味は悪くない。でも、店があることをだれも知らないよ。まず地図と口コミ。お金がかからないものから、やってごらん」' : '「一度来た人が、もどってきてないね。味か、値段か、せまさか。口コミを読んでごらん。全部書いてあるから」'; }, c: () => [{ l: 'メモをとる', s: '', f: () => 'メモを、レジの横にはった。' }] },
  bank: { who: 'kouko', cool: 24, n: '「追加で借りませんか」', p: S => S.m > 11 && S.hist.slice(-8).every(h => h.oper > 250000) ? .12 : 0, t: () => '公庫の担当の人が、決算書を見て言った。「順調ですね。設備や次のお店のためでしたら、ご相談に乗れますよ」', c: () => [{ l: '話を聞いておく', s: '「お金」の画面から借りられる', f: () => '名刺をもらった。' }] },
  welcome: { who: 'family', once: 1, pri: 5, n: '開店の朝', p: S => S.m === 0 ? 1 : 0, t: S => `「${nm(S)}」ののれんを、はじめて外にかけた。通帳の残りは${yen(S.cash)}。家族が、お祝いの花を置いていった。`, c: () => [{ l: 'いらっしゃいませ！', s: '', f: () => '最初のお客さんは、開店5分後に来た。' }] },
  /* ── 店の名前から起きること ── */
  namestop: { who: 'phone', cool: 11, pri: .5, n: '地図から、店が消えた', p: S => { const N = nameFx(S); return S.m > 1 && N.stf && N.ad ? Math.min(.3, .06 + .06 * N.stf) * (isTr(S, 'meo') ? .3 : 1) : 0; }, init: S => { S.flags.stop = S.m + 1; },
    t: S => `朝、地図を開くと、うちの店が出てこない。「『${nameFx(S).seg.filter(s => s[1] === 'a').map(s => s[0]).join('』『')}』のような宣伝の言葉は、店の名前に入れられません」と書いてある。`,
    c: S => [...(isTr(S, 'meo') ? [{ l: '長澤さんに電話する', s: 'その日のうちに直してもらう', f: S => { S.flags.stop = 0; S.flags.nfix = nm(S); return '「看板と同じ名前で、出し直しました」。夕方には、地図にもどっていた。'; } }] : []), { l: '宣伝の言葉を外して、登録し直す', s: '体力 −3。来月もどる', f: S => { hpAdd(S, -3); S.flags.nfix = nm(S); return '登録を出し直した。来月には、地図にもどれそうだ。'; } }, { l: '看板の写真を送って、本当の名前だと言う', s: '体力 −2。通るかは分からない', f: (S, e, r) => { hpAdd(S, -2); if (r('x') < .45) return '「確認できました」。来月から、また地図に出る。'; S.flags.stop = S.m + 4; return '返事は「きまりに合っていません」。4か月ほど、地図に出ない。'; } }, { l: 'そのままにする', s: '', f: S => { S.flags.stop = S.m + 6; return '半年ほど、地図に出ないらしい。通りがかりの人だけが、たよりだ。'; } }] },
  nameread: { who: 'student', once: 1, pri: .3, n: '「なんて読むんですか？」', p: S => S.m > 0 && nameFx(S).M?.hard.length && S.flags.furi !== nm(S) ? .3 : 0, t: S => `会計のとき、学生が看板を指さした。「おいしかったです。でも『${nameFx(S).M.hard.join('')}』って、なんて読むんですか？ 友だちに教えたいのに、打てなくて」`,
    c: () => [{ l: '看板に、ふりがなを足す', s: yen(28000), f: S => { pay(S, 28000, '看板のふりがな'); S.flags.furi = nm(S); return '小さなひらがなが、看板のすみについた。次の週、その学生が3人でやって来た。'; } }, { l: '「読めないのが、いいんです」', s: '', f: S => { S.fol += 25; return '学生は笑って、看板の写真をとった。「読めないラーメン屋」と、SNSにのっていた。'; } }] },
  /* ── コンサルタント 長澤（株式会社トリニアス・実在の会社の商材。PR）。ふつうの出来事とは別に起きる ── */
  nagasawa: { x: 1, who: 'nz0', once: 1, n: '「地図で、見てみたんです」', p: S => S.m === 1 && !isTr(S, 'meo'), t: (S, e) => { const w = wordTable(S).find(w => w.k === 'city'); return `「はじめまして。トリニアスの長澤です。スマホの地図で『${w.name}』と調べたら、こちらは${w.map}番目でした。${w.map > 3 ? 'スープのにおいは、1番なのに' : 'いい場所です。この順位、守りませんか'}」`; },
    more: (S, e) => e.asked ? [`地図の対策の仕上がり　${Math.round(S.lv.meo)}／100`, `口コミ　${Math.round(S.rev.n)}件`, `ホームページ　${S.lv.hp ? 'ある' : 'まだない'}`] : null, ask: { l: '無料で、店を診断してもらう', s: '', f: () => {} },
    c: () => [{ l: 'MEO primeをたのむ', s: `地図の対策をまるごと・月${yen(D.TR.ms.meo.fee)}`, f: S => { act(S, ['ms', 'meo', { mode: 3, v: trin('meo') }], true); return '「まかせてください」。その日の夕方までに、店の写真を60枚とって帰った。'; } }, { l: '名刺だけもらっておく', s: '「集客」のページから、いつでもたのめる', f: () => '名刺を、レジの横にはさんだ。' }] },
  trwin: { x: 1, who: 'nz5', once: 1, n: '長澤さんが、スマホを見せた', p: S => isTr(S, 'meo') && (L(S).W || []).some(w => w.f && w.map <= 3 && w.n > 4), t: S => { const w = L(S).W.filter(w => w.f && w.n > 4).sort((a, b) => a.map - b.map)[0]; return `「見てください。『${w.name}』で、${w.map}番目です」。地図のいちばん上のほうに、うちのラーメンの写真が出ていた。先月、地図から来た人は${Math.round(L(S).ch.map).toLocaleString('ja-JP')}人。`; },
    c: () => [{ l: '画面を、写真にとっておく', s: '', f: S => { hpAdd(S, 4); return 'その写真を、レジの横にはった。疲れが、少し軽くなった。'; } }] },
  trhp: { x: 1, who: 'nz3', once: 1, n: '「ページが、ないんですね」', p: S => isTr(S, 'meo') && !S.lv.hp && !S.flags.hpNew && S.m > 5 && S.cash > 1.5e6 && (L(S).net || 0) > 0, t: () => '「地図で気になった人は、次に店のページをさがします。でも、何も出てこない。もったいないです」。検索・AI・求人にも、ページはきいてくるという。',
    c: () => [{ l: 'HP primeで作ってもらう', s: `${yen(D.TR.ms.hp.fee)}。来月には公開`, f: S => { if (S.cash < D.TR.ms.hp.fee) return 'お金が足りなかった。「またの時に」と、長澤さんは言った。'; act(S, ['ms', 'hp', { mode: 3, v: trin('hp') }], true); return '湯気の写真をとるのに、2時間かかった。来月、公開される。'; } }, { l: 'いまは作らない', s: '', f: () => '「いつでも言ってください」と、長澤さんはラーメンを食べて帰った。' }] },
  trllmo: { x: 1, who: 'nz1', once: 1, n: '「次は、AIです」', p: S => isTr(S, 'meo') && !isTr(S, 'llmo') && S.lv.hp > 0 && S.m > 7 && S.cash > 1.5e6 && (L(S).net || 0) > 0, t: S => { const w = wordTable(S).find(w => w.k === 'city'); return `「地図は、もう大丈夫です。でもChatGPTに『${townWord(S.mk.name)}でおすすめのラーメンは？』と聞くと、こちらの名前が出るのは、100回のうち${Math.round(w.ai * 100)}回。ここを変えましょう」`; },
    c: () => [{ l: 'LLMO primeをたのむ', s: `月${yen(D.TR.ms.llmo.fee)}。地図の対策と記事づくりも、この中に入っている`, f: S => { act(S, ['ms', 'llmo', { mode: 3, v: trin('llmo') }], true); return '「よくある質問」の答えを、2人で30個書いた。どれも、毎日聞かれていることだった。'; } }, { l: 'まだ早い', s: '', f: () => '「AIで店をさがす人は、毎年ふえます。気が変わったら、よんでください」' }] },
  trai: { x: 1, who: 'nz2', once: 1, n: 'AIが、うちの名前を言った', p: S => isTr(S, 'llmo') && (L(S).W || []).some(w => w.f && w.ai > .5), t: S => { const w = L(S).W.filter(w => w.f).sort((a, b) => b.ai - a.ai)[0]; return `開店前、長澤さんが走ってきた。「聞いてください！ AIに『${w.name}』と聞いたら、100回のうち${Math.round(w.ai * 100)}回、こちらの名前が出ます！」`; },
    c: () => [{ l: '2人で、もう一度聞いてみる', s: '', f: S => { hpAdd(S, 4); return '「おすすめは、' + nm(S) + 'です」。機械の声を聞いて、2人で笑った。'; } }] },
};
const R = n => Math.round(n / 1000) * 1000;

// ── 送られた記録を、同じ種・同じ街で計算し直す係 ──
// 画面のボタンやつまみでできない操作が1つでもあれば断る。点はここで出した数字だけを使う（送られた点は信じない）
const own_ = (o, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(o, k), int_ = (n, a, b) => Number.isInteger(n) && n >= a && n <= b;
const okName = n => typeof n === 'string' && n.length >= 1 && n.length <= NMAX && n === n.trim();
function okCfg(c) {
  return !!c && int_(c.seed, 0, 1e9) && own_(D.LOCS, c.loc) && own_(D.SIZES, c.size) && (c.size !== 'x' || c.loc === 'road') && int_(c.level, 0, 3) && own_(D.MENUS, c.menu) && own_(D.WHO, c.who)
    && int_(c.loan, 0, D.WHO[c.who].loan) && c.loan % 5e5 === 0 && (c.price == null || (int_(c.price, 500, 1500) && c.price % 10 === 0)) && (c.nv == null || (c.nv === 1 && okName(c.name)));
}
function okAct(S, a) {
  const [t, x, y] = a, s = S.shop;
  if (t === 'pol') return x === 'price' ? int_(y, 400, 2000) && y % 10 === 0 : x === 'hours' ? own_(D.HOURS, y) : x === 'grade' ? own_(D.GRADES, y) : x === 'acct' || x === 'nocall' ? y === 0 || y === 1
    : x === 'hire' ? y === null || y === 'paper' || y === 'site' || y === 'agent' : x === 'od' ? int_(y, 0, 7) : x === 'week' ? int_(y, 1, 7) : x === 'offer' ? int_(y, minNow(S), 3000) : x === 'mk' ? !!S.cfg.nv && (y === '1' || y === null) : false;
  if (t === 'name') return !!S.cfg.nv && okName(x);
  if (t === 'words') return Array.isArray(x) && x.length <= 3 && x.every(k => own_(D.WORDS, k)) && new Set(x).size === x.length;
  if (t === 'ms') {
    if (!own_(D.MEAS, x) || !y || !int_(y.mode, 0, 3)) return false; const M = D.MEAS[x], cur = S.pol.ms[x];
    if (!y.mode) return true; if (M.plans) return y.mode === 1 && int_(y.plan, 0, M.plans.length - 1);
    if (y.mode === 1 && (M.noself || M.self == null)) return false; if (y.mode === 2 && !(M.staff && (S.staff.length || cur && cur.mode === 2))) return false;
    if (y.mode === 3) {   // 業者は「番号と時期」だけを受け取り、腕も値段もここで作り直す
      if (!M.pro && !M.ad || !Array.isArray(y.v)) return false; const [slot, ep] = y.v;
      if (cur && cur.mode === 3 && cur.v.slot === slot && cur.v.epoch === ep) y.v = cur.v; else if (slot === 't' && S.cfg.nv && trin(x)) y.v = trin(x); else if (int_(slot, 0, 2) && ep === Math.floor(S.m / 4)) y.v = vendor(S, x, slot, ep); else return false;
    } else delete y.v;
    return !M.ad || !y.budget || (int_(y.budget, M.min, 300000) && y.budget % 5000 === 0);
  }
  if (t === 'eq') return own_(D.EQUIP, x) && (x === 'sign1' ? s.sign < 1 : x === 'sign2' ? s.sign < 2 : x === 'renew' ? s.level < 3 : x === 'clean' || !s[x]);
  if (t === 'take') return S.cand.some(c => c.id === x);
  if (t === 'fire') return S.staff.some(c => c.id === x);
  if (t === 'raise') { const p = S.staff.find(c => c.id === x); return !!p && y === (p.type === 's' ? 10000 : 30); }
  if (t === 'loan') return (x === 'family' || x === 'kouko' || x === 'biz') && Number.isFinite(y) && y > 0;
  if (t === 'talk') return typeof x === 'string' && /^[a-z]{2,8}_(\d|call)_\d{1,2}$/.test(x);
  if (t === 'ask') { const e = S.ev.find(e => e.id === x); return !!e && !e.sel && !e.asked && !!EVENTS[x].ask; }
  if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); return !!e && int_(y, 0, EVENTS[x].c(S, e).length - 1); }
  return false;
}
const LOCN = { ekimae: '駅前', shotengai: '商店街', jutaku: '住宅地', road: '大きな道ぞい', roji: '路地裏' }, MSN = { meo: '地図', review: '口コミ', seo: '検索', llmo: 'AI', sns: 'SNS', line: 'お店のLINE', stamp: 'スタンプカード', portal: 'グルメサイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', press: '取材', dev: '味の研究' };
const yr_ = m => m >= 12 ? Math.floor(m / 12) + '年' + (m % 12 ? m % 12 + 'か月' : '') : m + 'か月';
// どんな店だったか。w は画面に出すための短い形、how はシートで読むための文
function howTo(S, c, use, staff) {
  const top = Object.keys(use).map(k => [k, use[k]]).sort((a, b) => b[1] - a[1]).filter(x => x[1] >= 6).slice(0, 4), man = Math.round(c.loan / 1e4), sick = S.flags.sick || 0;
  return { w: [c.loc, S.shop.seats, man, S.pol.price, S.lv.hp ? 1 : 0, top, staff, sick],
    how: `${LOCN[c.loc]}・${S.shop.seats}席・借りたお金${man.toLocaleString('ja-JP')}万円・1杯${S.pol.price}円／${(S.lv.hp ? ['ホームページ'] : []).concat(top.map(x => MSN[x[0]] + ' ' + yr_(x[1]))).join('、') || '集客なし'}／${staff ? `スタッフ 最大${staff}人` : 'ずっと1人'}・たおれた${sick}回` };
}
function judge(cfg, city, pref, log) {
  if (!okCfg(cfg) || !Array.isArray(log) || log.length > 6000) return { e: 'cfg' };
  const S = newGame({ seed: cfg.seed, code: city[0], loc: cfg.loc, size: cfg.size, level: cfg.level, menu: cfg.menu, who: cfg.who, loan: cfg.loan, price: cfg.price == null ? undefined : cfg.price, ...(cfg.nv ? { nv: 1, name: cfg.name } : { name: '' }) }, city, pref); if (S.cash < 0) return { e: 'cash' };
  let i = 0, staff = 0; const use = {};
  while (!S.over) {
    for (; i < log.length && Array.isArray(log[i]) && log[i][0] === S.m; i++) { const a = log[i][1]; if (!Array.isArray(a) || !okAct(S, a) || !act(S, a, true)) return { e: 'act', i, a: String(a && a[0]) }; }
    for (const k in S.pol.ms) if (S.pol.ms[k].mode) use[k] = (use[k] || 0) + 1; staff = Math.max(staff, S.staff.length); step(S);
  }
  if (i !== log.length) return { e: 'rest', i };
  const end = S.over.why === 'end';
  return { end, m: S.m, ys: Math.round(yearSales(S)), cash: Math.round(S.cash), debt: Math.round([S.loan].concat(S.loans).reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash)), ...howTo(S, cfg, use, staff) };
}

return { ver: '5c2372b2', judge: judge, LOCN: LOCN };
})();
// 街の行が本物かを確かめる目印（1つ10文字 × 1892）と、県ごとの数字
var TK1_CITY = 'V1iNj-Cs5Zp7e8hd0uVZUmdUt2bc4nIkGr6WE-oD2l-T-rp-Bvc8mLNZlswGDMinCEIWjD89Tm8oDtitx05dEYedlduLWqvuvylCPmK1595M3vjAL2_a0-AKhYeZDjyhZhLk6Uz2fxhR3uNa2AqHHW5YipEfv9uYnkXR4IuPILt2JCYYob_VtzlycpR9iJ3GekRknA84GGBC3DV0hSZgT64jKUoLx1gna_BTYYH12IkZibRXgiY4_equ3V3xyJlgRU1-aX28W1hSOAqUbJAMqXFq8Ikkasp2GjhHJwxhwogVLJixB2jLq2z7uIm7OLWcjXv94sLzQvkMtdxCNWqV4rZes3LCY3ArZTJj8T9wFKzRRZoKSmw7NLsQZWHkheHQk5dpeoxGwsM0eO2p4UmXmRhfwWPXwAUFaccrqoRC_6QU8D5kHqrUN3R4kpMOW2_bV600DXxQQ18-aNu93s-BuMfb_yr85BGei0WGvmzWzyx-bLeKrZxlW6-_MypO5noIMu_Je6UzMh-gNIOjYlsxz2FralfPfB65LQxpy032a9zDtJ1Frckyrf--_wOEIqNwIPHX2ivV_AveDOZ6caoTwF-oQGkB1vk-kTyAKOuGYq5L4irOa8dD--GmvqDVOH0pbBpTPlOo3IaC38R18TTwAPp04NOorlG0Aj6E0gA-Wi4fRU2geGuJEkwENVF3-6Qaa7pVWYd_RuhI62Cbd30EpqpXG-GqnMxrN8c8i04hvNFVkqExlg7t70rcgIDY0u70O-E98WCa2NJ-gggBc7zNBjPO_FfNagjwez0j0hwq83zw-mYxeYmQAocBPHSiavHhNc5cfwtdbPil-YrnApbUooLapddWxYBugfOZjToraGty6DV8wHc5Q9h0oLUD25MouggxgWj8fcjdKdMQORnnQ2C57KEiULQAuNzRJURcGo6oW1TPv1DkW9etpJgUmYjpYR7SAI9H1sz4e1blWJW3aRueKjFc743oyF9qpn48rlNfKqlUabjkGBf_K5mwXePmPIWx-eiS5qwBouHGivHZLo_W9_3yo4LTl_QWzF7pgi23ereJeP5JQcHH1_ImGu5D78AnCyoFv1sVByMsMhCaVHFI6afkQ1_8q9QhFVkQLjq-hV1NQ4pFMPMlFeIV0-xjEp8ZwGqeAAXXLffZ3iPkaj58T77zeOsxwR8_OMflDXDW-P2dER1hbZPsjJy3vs_uwwrwKGFCZYoWjGoju2uKSBYRdrpmwCQui2xs-Mdu-6u7q4Ndcn4973EjHXoAVxyjffEO5puo_7WDQeuD8GRSQ9nZHfEXK4m76Mp7MarreA4E6W67Fs8_Y7xTSzPAniy4Rlp4HvfAFNI1MApXU_8-6Itrc_S1I-qYKnig9W1JJTMgZW-qBtUDAmu1c2wjJNRzVK64LJaR4x190slQh7S4DzR5vea01V4QY7CXFjtqNJCGlvYGMAgBNUWJFiCDhwk7RrzD3k1hxw8_VpO4f5pTae0R3Y8nePiTeGvO3azp0nIFZPiZdKJlINpGm-flNTpGxWM3qVC2ql476eceln_I0UzuOZ9dvYVMYKvGa-gAy71n6CMEj2UUUSlbgejr1_DGn6huMW0SEfMxCi6gpZWiOR5O3SGBYGKAbdMkZAnrgdmmHWVnoJOlIXC0YTkFcG0hAgt6P9VdS-pQyTD5fR90YBV8aAEQRw-7ZpF2r5Md6bGDftPgiZH1KSAk6kxcf_6BdAC_Zvb_nhg2_NKDAc-hhE2IZr6tFvetL-zhcU6WA5wpqDFsehh6tetyno7RD753s-yAI26K8QoG2SxozDiWKW0tzpT55yS4Q6fAwNc4IRV5L2XLG0hFGg3V25CRwhO2ebzHYlEYwZDGwNtyWG1xRlZRZtxADctpl2_lRWKJkt-dXB_sugzCmj7KwtEj7GHD4sXF_jXbHLE9m53xGFKYNRP_s3WGOk31JOp4W_akVpesPERkFW34KevKdzrieZcSJzefBJezBcDVbc6Hm5hPGeF3w3Jqhr00difrVgxtHn7tdAKMZmzTUEM0zHoW4nPvoeL9yWVKulUq3nlCul5cRRVAmlkDnfLbg_IwHRGuXUbVuNca2ajBhpPJ7WUwq3YODXm09JlJLZq6aRJ7ielqAHDY7BstPpqD7qV2RzbFmoN0cbY7lC5EY1nSLp-q5_8DKcuciqtEb4j3Rn8aGkSyo6CgbGhlRNh3f21Do7G282YmAoXubslAnhS0_6tbLuDQ3cN_j75Lzjax9icM0z2vXoKRUgGA3TvUsY9yTIUPq3-uFLCW-z4JZYB-d0KygOGB8FC08UovHdb_1u3T_iX6zMU_dqaLmAEQvGenrVpZF88eC9kGZObPRtcnRjiiYgy0_MNbXbj_h4f8NVoW3KKXuqUYYL83GXcsVQW0Ztju9wNBxW_v52YFthr4VsT5kiHDABY0LdkLxvRY6eDETbIv8ZyY34_Lvf9WKgvYXh6a09fl5cO6PR7EboPnmrzG_m_GLqvbWv4xSQ2f36tGFL3yimAxXP9KrfDZsasfyl6xJLp5Zu9t0pvBFM1iedR6kBfAHIZNdem1OiCjMzOMl_d9wflOTDiD9owGAU1FCt8vBQ9hxMywzbgkttJzbb8ZBzdV5iYAJyqZwX5HpWaw7Uq3OkG-NgrsyxZX-X0yvvvBMpftHE-2OYqkaC3vVIKUeGikcw7t4yOJbuxR7aaOB_Uv9JR42QDdfqciCZ6ZGjC5BXSJihCL7z8B0cx5ICzCkpgI5U_x7oVod6J8on8jI3bKLCkrGjc--chNwodoMV7G89J7pkpsJSyBNmOrH89nwkE9rzyvitYqBOD2kzL2WQnbvQlSf8zNoXhSVq-6NFFECggt7hcSQwmG7j0YZbPglVTKSm5EDIEi2oac27pvQtMEqaM5SgmeIb8raArIAo-_sghyS6t-wLiBRu8t--yFDxrwjogII1wu4Y0xZ2Q7-vUYM5fyq0Bmhks4iOwk6OYLsQ9cZ1fAkG_YIGbUaWnOPGPmkiE7ncJQIUD9Oes9geK-vXZSVXExFFVGqRIOda3Xp6xSi-jYDZpoK54vjLo9FL1P-vqGv69zKDmewq3AvZs_DVq3L0SkYigA6h-eCI6WNgh5qvmql6Z2XvKOHc0iRYbcK5Em8SKYD3AiOrfgtH91CJy20a9oeTkGCpaq3XL2sHejEMdbAOGsoTgj6yJOI9PqlyE1XWRlgpvksGKG0-NY8Hc2HxZCWkagVGvV5bVTZoHVDLpGbB9CLbDjMcvkt39lIjXN2QrWBaoJ_jeXorsNfhKXtB9Tf6WOmJA87FZYMrQhbi-qY4fvWV1PIzRrXNgXgOF-I7amGPJqT7oYMmbeWPAjabRd_cNIy3xxLPiL8anxo4Cw-QWDIimSxqGjl7YfmWCCIYongpUPzACw701RGa30hz9xLwDQuFN6uRM0_ilCZl2nwvwOzHN8NbMQ23nAbct-YoLO7H3Ycg5wyHF80sDCm808W-pY0q_eFMp6KuibjuiXIlXx62N4QoEmiL13C5Gs8gi8usVvWRe4vGdiF0d0oxD4oJZD3hSPRKR9ZqG8yyobDyRhpW0lgnvS0C-p_GWI9LCqI2pp2uu18A4b-YGrdv-dWN2j7sKB-c87HfA37KsCXKAXiX8-h37Sr71oldckOk9hePe2XNJNQq_hXpK0PFYjJKgfgqZm39yiyLROK2HyzMpoqrrtqZ40qavmbA9SWE_abewko7kPrHvsIoFHr-tq6i1tThkNX2upyDPFOJSxEhS8tIe8CB0g10BmCWzu7BE10qSwFq2sB-7AbtIcYLhheXvK4DzN5nTEMjqCZh174zFraxJUdZqqXBHYAXq1pqzcUhSeULBTkxD8eyJldI0KHT0z_uQiW7yZSUgV9rxU8-Uh2VvSH452av8sxA6Gfblrqmu2QLFkHOz6RLT1k12yto1ln0Z6C_VJMwtUrv1auW-AEFeiVJKUqrzYYKOjUH6JP-qAR5tde7iLt2K2Sf9A1l2byRoK35dE_xwyooX421kLMicG1X8x5hQMFFkJPBMt2swNJNWitSThpBDcl2UsqHCZrtOJa9uEH8YFDUgoF1kAJCX1XuETYBiYH8L5DWRpxFQzJ30sFF5LJVkUMl7x_CuqnwL2mrHhxCz3I4ZM7wc51t26UQc2qFdUIy6lr5BzNTd7afv1E2r_uzbsUoPizFi0x2ASHLvHLsegIvGG4utSmjL82jt_42dzYrDpahcJZ5blRO5Xk-dFBc0YQQvEYqoqOKK2Kat24Z1RaLTSYztm6rqGWIbZsPR_pJJC6u5zuvIaowuIqrXztLdC4JG9Z_vhSSIgi1gBgm6CWcQx4VyubkqfW49hMVX4VBYF5NxZwPJVJ-AO4mPfrFcMy33UDYtsusEQ3cjTxr0djnknxkV8LkodX0gRCg-PKXKczEpgQy3IdWMElSIEsO6GDtPqRCqjM3YLwqs19oy38352Y57NHrbnfGJ_cih81FWU56WINKza-R0um6GTvwlcZr8AMKknqUkGnE9z_7YHdgcMRlSsFhcG0DB6qN3qrGgkFQynYnZ5NYnZT0swJhOhynt1TwzQz5L81IyQdAzxNSdwOS-wR--_4MZL4gM9q_c250Z8CDa95tEsnkDDLycqHtlg-eS3Mc_7r_q7ND2E3tE7lDIuZGcwTHWDFUtjYzMx7plINyIxS1EtPpnPOye2yCTsZt1IiPg4X7vZNn1BCmnTEJQ8WqP9j7V2zyNPERFXh-HH_BiL6VUDdeFk10CBFodI3J05kNM1bPrfooyBFBp9OKOXr4oIT8fn-oAzFqp6ij4sG5XQcroxhvTeHOSO3EH8QTQKKbsIiJtVLEwG9Rh6ybzOvGx7h-vrg58rVfg0ITVMr1GFVbGfNFoi4MOQWMVNviwxZL-761ky8r2Z9hNb0YzHIrr0wlpm-yw5aE5ofI1nD0pFy8ifUUW23m33W4fvZk6GQzVh2BKYHMbKgiJL8mu15XXUs6SM8YyVyeXYN68oOyYnPXw4Yc6TcA36CQ43AmQpmfX-rbZFnO2p6PEF_S3QV1s_3l_ZY-cl0C8rsls0oZ_Skc2Oa59nWvnzKHvG5ALzyAbFlxbsr9KNf_DTdXPWP7-bvJpw0GGo8-4mI6w5Kl8USnQHncWg1RDnDSVg19sSIDT04QDJe8c3GEOtx3NCVV4aus_LkUDde4HXBYB3OfuGuWPgrpDIIyu6BQdC6RFXN1V0LOQAnqElgZzWQlSUCr-b9uIOpgxOx8dmrTMCFWfEUc8gubT6du5p3pwaPj64y3J2em6g-wW4h1EUzrnnyFc5zZGsXJfk0jrA_SbGL_7Zg6R5jkUzqA1YPObnPlywIQQtuuRqkKbk6bUKnhGT-vU0pfdcYwI9XOPJJdwtwkAUXUcMOrL-7nBXZKSaOrD2zvJkmZWK7MPHsYUwUznKyzMggk0VPr6SlKQelXMD0lDvXt10DKHrxR6paZwW0hHN7C4VzRKFiOV3aLqw1fqZF0MXGAVBh56TkX3j7gewoNUR4a_FpCZRArT67m9CkM_prBbf8vK_ctOgVgteSVkqjj-NWfmwkGRGTwwAocgFXCQBwfHHjwXiYHkA-TYP84IIZ-r4el9Z4MoEIS103GujUIyMQqx41xP9aG4uQ2CpmAubgZEETlEmYNgRLU6o_Y5s-nhk08LLe5wWgRVXWMfhaF87AhnTlY-i1l65QH5C3NDBGebcwazvnqHZ42yv__7pPWWG_JLc7P6nWtrrz89x855u0HBc8xWKco1yRln2C-ZkjcGldIAS3yqtYo_OOAPGMYQYsLMzW2X25ZL7QZAhdo1mS-IWok1fD2_CZjo9N8a-O3KocbQO4WWyurZ_ZGnkBLT5MytR7QkqsCFeDB8zUE3BcgUMWq2OdcWn55ESYxRbD7cyRDql4DoA4GTlGkIy3gYJisySzgksCI8DpBBtVMy0qHHBBSKzU1aYEYU24Um4QPStnXsDrFK9UJf8tcWaG_LMbYFV8ahNTqiTsyf7PgqmzZLvewFtF5FxwutYq7iIT2McH7N8d2Fm3rLMUfQlXAtr00TsuTNgiFSMJa2bxSUiEzZdThWbbiSCZa7tJeNXrscEhYzi01l1WPnu7ZtPvoL_RwuKkAnix9YgRrqMGAkSyVWQLZi-YtHv2WlvTLcsEtK2Uf7GijZLhBf27dgmL_dRUIEM7rdmARUzIwXgpgYP52A4ZQQhTkKnTdW3_p4U_Mr7vcQiww0qOh4b0MU4LpynbCWBgF_A3qelNMOZWuFWna87U7c1K_KU1x6fbp0_1_2uS7azA_bfvzjvNO8Tsgfvs06HW4WoyXeH9Z-ZZu6YbOrWyc6glp3PheUQrq47DgXURtFGpLrSdCZPjC8_H6XJBJ2AULXOYBm7XnMbrAhTXt5_amWW8TVT-9n148yGs96sGzxuPBZjIPH8a1jkOuXVAaqUUgM9P82fH4nnEyJsU695Kn08ucbgQgCN305m8wH0t1ei16CdiCBce1vXq81nM9emltVLDSkHSOpRx8X4aiObe115Sm-J3DWSIfHKb6MD2G9fut-IXSzKYlKtY_o7gLGmYAsIK1pmnUWNVD47e1Ye-nKVIvwFtkX6PHMsY7HrUNartWXtMwa4jEJYSbpy_i0HhZpCZJt737Ipu2IG3cuE2FKsvs6Frug55T5wxbhnnoiOlq9H-CnwlPGmhZsrV4dgUZ6DSlUo7XvD9kJkgChGg63Xi2C0O2oVC18AiAcJEG7DSPSZcCLKO-Iqr5WJeWIBcteMncXOHlrPVpFD1kl-pCfvfZ2r8QiUmQlH0i9Q8_iOfp3-N569Z3ujmbWK_zv4fnlxn4Qt8Kp0ZJVGd7UG3qzd5SVjluy48yeqCvLVT2W9ChD1Adp2e43zp9SBrF1x9YB0d8Vr2-wXl2MUU6UUxzc0ylQfIKmsYnIJVszCUlc1qyfrB1uLAITmrHIR_aFCGAVw-Xm17UHG02yLairZbiNq3OQAP55_GKRRNe8iCPJWoIDMw5lA6gaBcTPoObFVlmSNXDXCO4uYVKSCWq3AWOhcPSDTErd1YwG0M2CHuye4cW2PwZMs1X97q7W7hHVh6_ADvxEF38vNAJbl7J6veh6yhGm93O0eChMbwhx21Nem5vPIAbNjlv8WGSSKBT9rUQmNKBxCSR_voTvIjUDTXVyfx68a4La_lbmAiAzFG9xoSnNkq68gRmdmXZPWljKOaHnfP4wf0Dlk-ACKM7R4ICAAsL1NJuhZGtPwJNfYRTMmZVksMe7hOfMDJX8cKyJXhcQXKLt7GoOLE7DV8APm_XE0rZgsHty5HWWDVHP_56Xxn9o2dP0-b-d2YNf0WMc9JEI5LWvQuyGpZ9vwW9mSb6Q4S5SguWjSCpc9xiPy0YOMoTFQPxHobeEjzzmoFnea9iZhL0dn9RL5AJkFwil0d6D3JaVGC5ROyRc-L6Ns25f2Mf_69oKl7nE7b6yx-k98uHIXN63kLBHuPivhbg9nW52wqiGkeDf2uOLjD6njm560t-bLuPqdPN-D1UyiVnbHSR3JPes_mGr1XSt4KyjzzoLp4GlZIgfbgzldey4Mo80xbY8o1cMTnJvRGAVgj0XOduL8q-ixsKX6YLaPS7upQ1-V_lf3Tz1auozJ1NJtmO5ns_FpCa3Ndqyr2u5BZEnWLFWLPnw56LHzePvAi8x7bc3jhrjh-3SzL-EPlfXoKkFcTuVhWvogf13g7EMTvmnSA0l7vkaNMNh42Lg0diVLEaCTgMsrIhWT1lq_MOEbkcqvOTtNtQwjYd2fOLkIgRB-53kjrmN51Tx5SC027jAY27hXznMnWT6JBbz1VFoN1AqzvovswDG94TXkUeSDGagXfCQvcT5nZeVEMcZWTlRLXnzBWgs90ULHNK04Q1TqPTYjFRfacsoEGYOOjPxe5yanriBot1EupCGAt9NTXU_HCGjDE8cuAfiuejXHb-bgO4FgYA60lgHDWKMAbWmbdcDK6z_zZix8UYeuSeMh4Au5qQU3nXO31fxdvVPz72mEnPlGS2txYHI0jDUXXPcvXJKR4k60bCNeUUbMCgQk0L-GP-UW4CI8XFHK0W1SCljuhHCz83jxIwjkKkF4w2-gFwMIt9JM32utdWYAaacwAfECmoT0ydV5D4CwrjvvTEj9ayxKYp9BWANGcmYcYGcq8Ry_tEIcE__NzNdQUaLFcjifHI-QEf0SY77t3IK2pUKmM5a_iPQTT6plgZ4W6k_QXtX0ttDOdDYFL5PfbHASCevDXrc4hTaOdipLb6JecM9pm5YPI2QKsDqCoEJHkFXS17wbBnLj3oEnKmNjwYPgqUClMOFT09sQmU1xEhEyGhpu8FqiAPqTnWeShyNcOyXyeVzGcI_s19SgGCbHLxh8kFeCEHyKjvIXreSyhbJMtYrV7tQIqBCZqi-RCPK5xYCaKaHYNVuAR-ANsEm_p7Dn_Hn9AfK1LT2BiDp5dgJX4jIYcYeY2K-L0npntLtL7EbeyxScYs2s8bqpsZWfw8G3Ur2yIyPLpi7G8dnDw2E5NrLGejfYzdPY3AI1_qy_bd3j3DwboSMA838xZRIUMBmpJTIbJhRvkIDMkBVEyZKivfvfYPkqd7JtOYQVgKyg1emqVqMixkm61jd_q0cT14r-XLvmv1VE4Zw7EWACJcNeopACuZ4ArMP3xSs7z6qFstGXzTa-RUBhpoPFu0OaEcmf9IhfqiZwORtabGm_qw1Dm5YmSxzLZvOH6lfjSr-ITs8xYf7pxZcYMttPaHZnEoLQboCgSCNhNeygbC7Bb7SDwbTKXFiQFk9xdRHK3XqHkoL8v2RbaL5mGT2b1yC7sEl0geQLc7oa20-O3fexOBH2BicRqDSZEMnipLaNjM3XS8xPJ8g4tWHgZ0gjv4uHQdmn_3rAjsJ4k5hXtP-JiemmWAfDJpeajd2j0Gv_S_OclAgvhaNJkMgD05dVqN0F2b3wBtoydfR1EMxhsN1RcjU-aJZRcEccD60dmdYRacOh-JYZMmy5xJLPmMa5YhZkwGWh8FHSQO3WmlOM645eecP4DGj3a0B-4T6XQnJvYVuNEn6Pssm2ZDXwzMMIqkFy9tGpmXE8g0HYuQWpwNuGUh87YXOkH_y5ZOnwH7gr5BbsLppGD_f6jm3jzUYs1ZunFyGVHdKRmtJUo08hQeTWazJ-FQ5neDVFzQfv0X9xq3P3oKO5bhhwzRcDHrDU4vQf9dNtobJWXrBWlCsCEBDrQ9mS36wk-R7RC0NTKpE9nGVLVhZ73O1epdt0GPF9bUGeNoooto98c7knwMQXnXa7YZluiw4BcWRDcmhagP7c56vhZBOOAvmi1XJJUJdNLpr0VD_P_0gBt3A9a7eTMY7mh0Zut2NJ-bIsvFIPAezD1njFTvRggpi05ma2C3oWEZbjLKjFxLv0skL3eExHNhg60nbot7MiUvsNSA97XhcOLb4h80E_klFhJBZWtrqmcE4bfqt25NWG2MR6w8GA8qj7vUu9nAgS8TZi0-KYiV-UWc6435MGn-I5-5Wlhij9uAWGJNMFLGcYXbjLLdvU97ow--8im038wEGZxlK_balnEfLKN5zzc5ZRO6sdQq1U11xHh9T0W6lQ2dUl7QdcDWDXhs6ScvaRvotT5hHzFJRueYt3r2Tpb_LMHpY-flP4lT2JuqKm3pwIXfTK2nah0F2wgd7YKcUKCTIf_BhpU3DYGdO6k2cTHw956UTquCSmiERLDt8rwbktxfbNnoH6OQgmqj7KQcyf-9_Ag8tj6Da21bdFEZ5eB_1Q888hOHqZwsN8ypEK9fEibIQd9uylDEzIJHRVazqfXWBcIstOIDZyrPvp_wv-tihLYTCTHVzxYbfnrX-SJRvM-KXiOi0jAx-p5s8ohDmoVuWj0UwPz1QufxkIlDKxmzIa25SqML0lfuJG-gV7fKjQ-P1pVtjfcx654O2MW6KQexxMkEwz8MBj-RM3aJ0gTIuTpP08OmhBAi7MlwpOyGJvbC7_WiU5rsxn1TZ4ViRMabd0wmYL_MFg_Wast-327xGDmelyjuhTlPZeAKsHcKKmcF2eBaKxtVsvWNBLTB5oe0QeucnATs1RRP-tPBaP_zKwgJu8WSpGvfAj4_W8mBtrEnsSat1MMB8JEEQZOBblqqmQzpBtuLHgYBa5_-SO3s8Jnm_xhKdbur68IX288RUoqVVpAZADQYWcbdXg44nSM_827BfIXxboW6IlyyNhJBHloqpdeD5ftyltuc4j5Sq-z5_NsUx-46-RAcVGpnwwtM9mAT27ThI2P8h4Lr-Zj1g8x3juvMvqT4KBAHt8tZrXpsBp5O84_oa6rfNLY7tbk-1FAQ7Ur7OrCnxivhsR94Qes2-Hp5Md-utr6a6_h74P2EIeVrJkdsas33nGPUP2ilMjZkh_xYj6LNwnrhnA1ri15KXL26vz7WgylEMCtY1EZPBzl0mWF1ke81xtLn0WxXZ8pB8C9gq5aVpLV1PnmgXFQVIB90MuuVjF37vNsHM_yomX1GpMgfXVuJqWRC_lLnnYXF5l8G6yF1wh9cAWjPok3CIExJSVVk2q1SqVbloPmemfic-jSuWKrwE1GXyxb-fiJrQFnaEYT-zajB0vjweZA3ABjpYqjvOeRLwQBshu_l3t0CvQABUGl_ZaOmVb8cAaWP3dcGywKmSLjltd8ctOFiwJsp69j23B9tn9fDhFTb85RaewrYKzh2TK8E4Q1EFocIc8L858croOsWdCW4XG1B2nzohlegrBijVfEZ_gp6mbtvdrU7X2O1Q8fL2Jk8vtVmfWvy8vd4j7gozrqQvDjcFqJVQOPISD4ybhcAl2qw4ouYG4-TgBm0pzVViRWGQkMIOPtv0D-OOpOFIGfLAHX5EOcYvkgeA4A5UlgLZ36Yie3EHf1sQVvkspEdsyU04UJ5XtnO2DopBKKCt6LtuVtRrAGLRAsGagHbP3q4TaggPwnC7qYdII0QseZn7ExxPtX2XqQNqpTrO3aoI5vgfqr0DTxnS5pazlxLR4MRQMNOmZMVRMaPR21crDDwW3kWQHxGjfWnyHJjXP4gt-eZlTVVqBohpOExtQYnr5KwCenyy9OgeJR4720Hl_npwsYPi7zFNHS2Gcfgn3c5c3s93fK5vNmSxgR7ezpyRo-NPuIFWntY2phCbk3HV7TF2EspqM67oHoprFQOly7jyO1H-EnNGjeTD3mNA0jXkJi8_Z4JaOj1Bws-Z2ieEW8YReKoGUG3hV10bXhioh3P7p6-IW7gokojPDNO1SKkHiVS_-yZQPmF3ef9MovvviZrbtTQW_t6CKW2H3xMjrJxAdyu85PEZ9XQuGff8Cr4GlLPkuAVhSRvV0vPlhtlTd1QaWNTaqdwfXKlbf9-Ir7fwqsxzDzwLTuobPa4ts-u8-rOncNBCXw21kMhoDSpe6CRDXF4g69PxeImbInj143y_bcKcOsC4iBtccemJmMk0Tx0LRzjwOw3FAy9MAwgi9_GE3y1YIEzRmVw4rCydVT5T8MXjdynp3HWjPonpFZTKKl3AVCyfS9SVD9JdrLVVfX38MRGQrGo2fZHHlYhtIjDh0SnuzyBpMayqfhDTgZcveUjKTLow0ZZjexfY9yQXgllLTF1xZEY3DjpGZQXOttW8Ivh_1C5Hr5F2CIQDMb7DIPpQ3-XaHAb1nC_0n-aKGl5KUdP9cvjarfnpyl7gxDfuYUjappR8lXbrGMsuyTPy9IGhlCuKKrqvuEzM_obf5j6J4NCwvk0gtDMFHo-bPSVeDWLI2BI6sdq_d8OUMwZZvCu7C8a-7q5nPjN2PSxPfGScPKUpKVa4--bpJl9NWwyvyaC9fwZa-9qHWrLm2es3KvcUCdQnsbgkoyG1p0VdYwDjb7Dx4fA_MwKaxkwdcKde1FMqQVVNEgWCPftAiiKwRWylcLnUFrxSjZawhT3Zn1K6XTIANhzP8WjA-VtPtO4VO_jrn3A9jCizgVQ2G1gxm_aD-1o8fP4HnaSamf0xavfSedelsjKcoaODNY6jG-ufrcqVAixuZ2ki9bT8BExNtnAhzw1vJDg_3Mg--sKyyY0TFXCD-8xxWFP_OUnRbEfsz_9vQUkwWvR0FW1Me_CsDK2-cOMKrLAeNnV6IblSnHW5HuEXYKdI5bRxbNQmOo1rFGeRMpYQSnSA1FcMt8S63EOdREYMMDKBXrgXu8EAQu2IPKBNUp7UulLOSxJWNP_PYHXCdFD8jByld5aPovDCbQhjXh62hkhhRWTRMV08ZUZeRjvZmbOb3-fa-YwMWsyvyfAkQYFKBVII_zB95hp7u1T-G_-0vcMjB9Xt0gm7s6W6zfCSwzIc10RCHxtJkWMLe1rEZDjULFVW4kIDrIPG-ObcEx2sc5Tppk7FHNPl_O99ol4IH-Es7r_l_js21Rvslg42MS2VDZz4umqIlHtb4cxu7wJt5Mmy45tU-P0Ekr4Errg7LEUeJpwcPCGq-qARLQK_CJ14TOsnfPN4CD9kiwwBU-MZRspLtFvY-fpfnK86GwD9Nj0HsFQrIszCTdqDKilhbx3paBcaHzUF3jFsJ78vKWaBdj2JhTq1pwzZoKbjbBWpef1Lk9o4jGt24dHukBAP9DSE9SrQufHJKhjv0NNTIIPO8Uo5z5FrmIPyT6g6KED2BHJMZZ2Vzq0OtjDBffdZ2B21Aa7P8iiMctYg1TcrFCCrpx_6MiW8kXwMU7JWyDSS8gN3e9llJMl6aQTK8MHutA8AiKs47VnLBt_5UAerdITOOvWGcrB9gFG_od0OKIiygYLNgW3N77Wdb8w1bUxByYDhCLPij0AsmcA6jWKRwyX14EwrbMMRmf9oaDH8YNjah1_5m1rwo3SPmIh8QREE4WD0fMLURQAbXBxGYZkjHireqXyFW-OUNhgIUQUfHI3EmWjp95dWUYC5stOwgIUP7DWrAXadprTL7GixMaiPnkSD0fzIgJ9f3ETr9g5UTiNq7H4-ztLepT-wZUfRPCry1bCyNZDuUH-bU-ut13Y22BX3TG4j9NhSvs6C-Oe8suM8o25m1KYnQ5EW_wIFteYp9EFBLK9jdBss5eoe0HYmx0TOveS86tLdGVHv341mwoyqPNrOTS-KLPw9vK2KyThSJ8TigzOxdK-ZvUZP5oaQzEHGrD5BAsKNTak1Jne3XOoW-DIbriNYsWMLOVtd0U-zkNXZNTLA-Yy1dtQoVMDtHAibk4-8NFniPzDoJ30qxqKbBbzeW4TtRnMgGFbEFpThOax1rWQfBBEfjzGo4Qh5Ih9NSYX_qsnS7wkNUpKvzHFhXEsM5gjM6_LQpT-yqlC953v_qWxYBAkvPUQgMQaAIrkWZoTUaLHyJpfGzcn9AvcdQ0hChGbunV5Dapd3KvdC1aZmCdhzHsQm9-x5z_i_Jolckn5JYuw13olFgl2V6dtai0znNgpXzSbddgddF289Z0PoCWS73PlplSqysewzJyy2qkdJN-vhp7u2mbwV-RD2IKahDFtSgINZQyAJH-7PycdrEqz1v8vhUJeiayLevuiHk-AfPzBq5hPMmI_fzScO5-26LCPHlJ97GBMpqb7H001pNY-Nf_02sg_JISZWCgkfZnV64XTC-9Lu7PKEwz--AsU0vflJYbroNBVkq582tmyv8TYD1lhLmTW4Nfy3GPnBJsX6E4EujVyrKPRLvJeW-t2zttOqyVGG9sz_p05mlvI2aYaWNYcY04G8eQBb0NdbYiXFLN-_KIZbbGlL--enqal-qbj0sjE7YGfE9ox98-Lr7nsmvwhuLTfRdZgvspfGmjluPBWkgUWVyPxZgWKshyiOJmXVaeXh03IF8ZPaiWzR8lJGH20SrtcH92j3SoBc6OgetjZC8eWUT11jOMsJmVg_9R0Pz3cDLnA8MJSt1_Puip5n8ETt2QVOhlKGgG0YoHvPqRrVLbIJ5p_hJkV4qECaIO-eXpELphGWP_SZm88368OQS9rqWSwaFBFZ21rmvT9XoX4KcZTwg6SK1-FjUhNdq_cstyMLlUnHzFsOm1fwk9U2JvriBO8c7XzbjCBjMEhyhUOm43DLWU_9POA0JkFkvZl7tnKPQn42a0aj5iDEUiS99kO7qFk_2_dk-x_478Fvy_vyLC-iuJgDQlQRhUXUkG8WiF7CvxM0UGvaAGGi50OTOMW5BdhQGcIklaZA6mHC7FFMJKu-xwJzg3GLjdlqOqJZcZRNhm9Ipoqkpwwmq8y0X-IvK8yxAKLJzYkXHoN5pSBadldEzOfEAwEeMpGuKyRaTfss_H0roSgbwyDxGJ0denTz6HVo_pyMa9EeDMbmiBQrJLqQIXdF6arOZfLW6Doyex9pvLSNG8GVYHfGCsZTiVF1sSPysJC6zvuIh7xGaaJIAWvxBmmhdRIv1qkXn8AdVAt5MV1Q3EXsQLBmUKJg5LMlIlg_Zm_4tsA3lLNCv2i3S37KWSDv8zgF6CqX_3micYb97GqV4ryJAqGFCSWFOJ1csM0iliuAn-sTgQxG1QE6IEPp0BBntZgFFHYIz40vqAEznEmgSh_ODvRWmrGWFwpTagvANXjBpFbr-ELciBwFlzRiNpYaq0q6-cFBPXEITMGpggmy2zBCWsdiDoy0G2pIuGzmqiofqedDwPdNwmU042dc7WUy_0SByljY7FZ_utICOwMMWh2af4Vx2so6FVAKSpEG6RWqTpCI7napJT6MoeGLYUR8x30QrsbMBEtf1Oy68J7sfdiMP7r-_JH7y_zCeNy08qIxWPGe1kIUdrsfsCQcFUYYpz7nqCsFHHjWXxhPPtOQcxJ9lW4IfWnE5ORZpmMskvt4uh-SbcKkbLoCzshP33EXv-VFaN62utsIcxcfgWxpNdnEYjK3awunISCKYwqYA3s1-A2_mTx0NvAPniz76r-5tXjnybnTDpeALQBlnj7ejIMRKdup3C9FslEnv-zgcOpISR444FAlOR-0SlK7mhVLd6X4P7dtkMKmzb3bqLJ0R0rP8KSX8sccPiTb2Qi9QLS04SwQQI0c-6gF_CP_b4d4w6KMJmJLQQSoAVh8yvtPm3XapR4vQ-YiuSzJVs9D0HJIlZAvcnTxj8I0jxlUlkyX_AqskzlP18z6XGmG9MW_N5rojTHvWxbSmNpcnLW0CPCl_5z37s1Q5OEYjLCdsDPUsLzdxSJh76-9BgWlGJwzlXUx9dYSSjdarpxxbELYnHd6VzuSLyA2MKRnHrwnpaKvuDDpTJHVQY43jsdqgmu_5LdRC3VDHBy0vN7prsbws8VYACvUnYtkbG5WwqIORQ_Uk_K3E3NpIyg8qzJLR_zuCSUAl4ePErEYx99r4jB1UjGtpWQiRMccrU53VPGteEQcPJfjqqi1mQppG1CCCaCdzNmR5M8AASOxT-WP9w6U8GLC8vAkUmVTd48fOLIspqPxRzbk-FdCR-p6obJ7JeiRwgXlgThwVlLqJwBxj0ro5SY6ZolJ--eA3WkroWMHbm8HA_WCxmSY8eP3fRfl85ebeH6laqnQzdWm28Nhsn0C_zHouyWobpS_H6dCOPjvNtVrgKvrSt4jRfa7_Kv5ig_l2OrsQZ_xieW3UcaBPmOW5CxQwd1R_aKrbAVZy4s0dgepBNYD6YlWfnZLNvWpsL4RGBUxGxQXxN4dMxo9E83OwaGxmE-j8X62LwLWz09xL_hvavXz5IJuRiXH33kdfSHVMuOhzLOE-0j7kahKUTKcK_BVizcXVLayyKPnxWqpuS0Mb6ewMcsUHDupcLWN_3cerQkkld671SZIlQgsGGYkp5t89hnc69dmkTN0psr_ZTDOnJ9uMTx9Fwv6rO3J7e-Kq_5wDsryj82BCQ3XlfpRrRJZns__1RyN5aOgCDY-BnBmuhf4eGvd1T754cy4xG1-7apOdjOe4Z0VtHi17gyVWnxFHO_ghARHBhcECKoU_2fXRQcOeiCEz5gxIz9-fq7tSUGdXeIJiSA7ueepnW-jqhUfCwUetCRORgN0U874QaDOs3Kl3jzPYfr3lLb41kZnKrd9nwfNcr0q9tvECpXrmDNAJQnV4HaOyx99hixq9LhBx-_PTbShBa1s_8MUVatRjmrwGxe_aj4oRQrCmD21FlRKf78ShGb_68hcDUPVSBBkhjlS0p6GWkSmKyemIG1y0PzS6BAZ_B27y7LKHE10Xj4hrACqKMI7XGtL3ZtaOzbFb2Se8tliZyIHgGOXTZB2BrbBFnUwOLDbsXLop62J5ES6SuKYWZU1FI5d28pVpjHrmRkKtGDfLDL3Ey9BRjTtspk8-mPfRJXI8EgdwSYMalo6ILZxZuMOqgKyYBhbABZxo8_ZAwxftaDwjI7edXYMTV-GzMcKh492a53n6zAYOLKNiS6pH2c3gPrQrACexQQZZJIn6Xmld6hG5NNwCbxvn6Is8a17g9YKhpbNAz4qL5UF72zffZLu3u5tMF8mWBqf-JBYf-q3UomTyHNuMMt_I8Bn2E1m_9Cfd1kXFDrJxRPmXnS1Df3mgyOqLfDwWVgo30_K44oe5RzppHHaz6KuW1CAmAVLT1EqqVYEAqL5cepo38VcnVMj5a3RBXey12LRIE4gCecmI6ph8ScF0v7j_U_UZKSmlCSnNl8MEoy-mAe6LgRHhzR199jgNud370wDw82_vFt6mlanMPOvVWJ4Wz6e2tMZCWQnDG7I9yhdWWC2gNcnH_BX-xbohMzo7SZ2o-lmwBk9QqQ9A-ZzuMkaRdlJlQgHIpKX6KHD8ocXDBZwn0nFc5Ey14TLtZp8fHzqPtxDZ2iA0p8JS6eBB33x2StputNGWPl4cc24gKVsVGGdwhACFfwr75E0sr6DiG6w3JRR0-L6FIgTK36hiVsH8vNuyHw5HrwrFpli1QxnFER9ywFV_3ML0c2scgulS4G-FkbUfNuYP93m2APMJQtx0UxyrOXHby9Dnn6yJ1nOnEhZN3Ju-Kvj-Ot2Y-1J2kcA7-mPTqV7flOnY7FSXEneSauY6UN1sYhIll5RteMfv7diGKHMGvnfWYTbKRVtJCQZObCjFD4KCOhiM94-u71Y6FTUt9bGMmdy9PCUGYt4XrCoamZRxs80dNpYLtMo9l7uXI8OKExTIHy1FBip1-2dQFzKwjODYIOkUYetRgeKGYCZartWreNrQLHCaVltZrZbp3_zfTyZ0xfC7wwjdVlH1L8PqL6jimqxMmaG18YnpJek7azpBjCZhTFWGTbXbtuA4t1RTOVTsTMtTb7m0hH77sZVUzwsOPXJs5Y9gQ0Yg30g6b5nsdndHx9a5dkGXrSo0ZlPk1teR5awL3KuFh1ZAgrejPev0nlAm6ETHgPKB7S45VXhrtS8TdMuO8_hPyH5_oj2W3URxXAYsLlKvwCK3rcgxnAGeK0r0eTcgAS9T_rw-45Cxgy16faC1tJgX4Zk7PR0rAzj3XMXQNkDLPMTNHaynQJhs5OGLlEmwRD_mRN9f4jKe-GDGRqmASEhwKeHoEcf4GOK-hpk2IqqJ3mfHyzQbFeTcF5vRRKef_kryYa2WOWy73a8vZtV66zbdQY5LJ2nJ77QmaT17mzDUxskn86qzmUbFWlKaoSwa9Ug2Azh9Hny88joh0vIqlK79jszv3L_XsZfRW_7epleeiuGWYfF9pQYO0UmHl1I7EOoK2Vn_XsJ_BTrItX-HM2lTpaXndlj55_5ZWCwPIyX-Q4H9mxkE7YxHv5OEdN_yVGfuHpnvafCYRxszKIp2QWw4dCXDcOhqQe7dtOnRmHCl5ViwkJoMA3v2YSEfOOmo3pxHVO3OtzhWYF13BfdNp4AMPYNBEK00yJSHezPKmsHAohdH1Y8SFkT8PmydORJm9R7xeQ5vA8BFpEpeZQuDxY275-ltz_um8qDDyjjqAT0lKrrqmid_ZiX9BHnbkQTe0eNBd0JNtchHLe7AoKFkTJIu8XlS6Xt88lBSQh60xVXXn8_9_MIFu5dNOFXTPl_T9vRKJ7PcyCZsoZNDO6R8MvU0Ba4yfpUV8N8vrNtpoArc_zsXyVBgxtsqFMIpT0bl23tjsWxKscTl31BqPIA1X7xuEAn_jck-ymGXK8KIlMrplYl_u8mayn-cOjUwEORu8kj6YQG50izsqoDOixwnqu8T58y-R8parp5FEtotvC1rGRdeX7pVXW22YfdtoP6tX8MV0mK-PPnlBRDHGhmPMbzdC11u5Ynq-n4qArmUKEyOOWcoi_x3LiNlo-U6CHMtNqBtmhxvemjWW9j__as1yMFy7IH3dXFtq1aJMZ05X-xGJuIxgwX3UDcpeN0JV16utgzUrilPRq7TLdm7aeUebYwAf4ip-s89IdiYr8SqJA10uRght2tV9-zGTLlMHXnz-9E6oHN8q-tJMMY2s7V9AmGHzIpCiDvG8rlAeQF2XJ6r1GKAAD1AAOkrSCEHA6cFuw_BD3WJZhHDKZPdBGi29flhrqjssFFGlnVZ5aUHPZfX_4rbfb5WGeVIR1FUQIjMwOSE8ar50uDnYY8rnSOog7QldxH352OmtYnd5pfIMjtJZaerIi8X81qHAvZ2Xl3u2SQjFojtiimATkUaOjO_UO5nCi_i-ZFlBaq4rvdtyJu50YAEx3GUvijvhO_M1mkcGbMORlQnMGW41Gx08bqThllepb2-1_5x1xPyJ9c6sE8fTGctiTTJjXJDr1JC214C4knZvdlJinZiAZCrFSryGhGzMfXP4BbwacswiGJKaS4rW4fMQVTx2OPE-ec_DjpcT5tUebMtawZwXV17TkyrC6Kh_K_28qT1GD3TJb_NihiXJoSeMDu4kIQ7Mhjv6N6p5YDHzJ_IGKL08Oz-U8MZdxdEjrjuAGftIkH0ZR36dZXQxkkhhzNVbLKXDvHIfnQ8BkOp6wIBFV05PSXuefAkRLE0MPzuXoBx5r_8IMrXqRljXpNPTXKkPmv8UZe1-mcnxkQ3CKUbn-A6lF5wd3uHcIscOe4zT27_PDlzgV5N3Ppb-oQDOMqz';
var TK1_PREF = [["北海道",1131,7627,"札幌市"],["青森",1090,9757,"青森市"],["岩手",1090,11244,"盛岡市"],["宮城",1098,14207,"仙台市"],["秋田",1090,11919,"秋田市"],["山形",1092,21695,"山形市"],["福島",1094,13031,"福島市"],["茨城",1136,10094,"水戸市"],["栃木",1125,13592,"宇都宮市"],["群馬",1120,9835,"前橋市"],["埼玉",1196,11134,"さいたま市"],["千葉",1195,10098,"千葉市"],["東京",1280,9364,"東京都区部"],["神奈川",1279,8335,"横浜市"],["新潟",1108,16863,"新潟市"],["富山",1119,13507,"富山市"],["石川",1113,9974,"金沢市"],["福井",1112,9153,"福井市"],["山梨",1113,7853,"甲府市"],["長野",1117,10683,"長野市"],["岐阜",1121,8512,"岐阜市"],["静岡",1154,9932,"静岡市"],["愛知",1195,10310,"名古屋市"],["三重",1143,6940,"津市"],["滋賀",1136,8453,"大津市"],["京都",1180,7698,"京都市"],["大阪",1231,7408,"大阪市"],["兵庫",1172,4810,"神戸市"],["奈良",1107,7932,"奈良市"],["和歌山",1101,6005,"和歌山市"],["鳥取",1090,6701,"鳥取市"],["島根",1092,8332,"松江市"],["岡山",1104,8174,"岡山市"],["広島",1141,7941,"広島市"],["山口",1101,5839,"山口市"],["徳島",1103,6551,"徳島市"],["香川",1092,7572,"高松市"],["愛媛",1093,5501,"松山市"],["高知",1086,10544,"高知市"],["福岡",1114,7604,"福岡市"],["佐賀",1095,7946,"佐賀市"],["長崎",1087,4821,"長崎市"],["熊本",1092,7303,"熊本市"],["大分",1096,8250,"大分市"],["宮崎",1085,7860,"宮崎市"],["鹿児島",1090,7456,"鹿児島市"],["沖縄",1086,6290,"那覇市"]];

// ── 店舗経営ゲーム「この店、あと3ヶ月でつぶれます。」の番付の受け口（シート「店舗経営」。最初の1軒がのったときに、自動でできる） ──
//   POST {a:'shop', v, shop, own, dev, ri, row, cfg, log, end, m, y, dry} → {ok, id, all:[順位, 軒数, のったか], mon, town, long, board}
//   GET  ?g=tenpo&p=board → {mon, L:{sm,sa,dm,da}, R}   ?g=tenpo&p=town → {T:{街コード:[店, 店主, 10年目の売上]}}
//   のせたくない店は、シートの「隠す」に 1 を入れる（最大で数分後に消える）
var TK_SHEET = '店舗経営', TK_HEAD = ['日時', '隠す', '店の名前', '店主', '街コード', '街', '結果', 'つづいた月', '10年目の売上', '通帳の残り', '残った借金', 'どんな店だったか', '内訳', '端末', '指紋', '版', '操作の記録'], TK_TOP = 40, TK_MAX = 20000;
// 実在の大きな店の名前は、番付には使えないようにする
var TK_REAL = ['一蘭', '一風堂', '天下一品', '幸楽苑', '日高屋', '来来亭', '丸源', '山岡家', '町田商店', '二郎', 'スガキヤ', 'すがきや', '餃子の王将', '大阪王将', 'リンガーハット', '麺屋武蔵', '中本', '味千', '金久右衛門', '魁力屋', 'ばんから', '8番らーめん', 'くるまやラーメン', 'どさん子', '花月嵐', '一点張', '吉村家', '家系総本山', '資さん', '丸亀製麺', '吉野家', 'すき家', '松屋', 'なか卯', 'ココイチ', 'マクドナルド', 'マック', 'モスバーガー', 'サイゼリヤ', 'ガスト', 'バーミヤン', 'スシロー', 'くら寿司', 'はま寿司', 'かっぱ寿司', '鳥貴族', '山頭火', '六角家', '壱角家', '武蔵家', '蒙古タンメン', '博多風龍', '桂花', '第一旭', '新福菜館', 'すみれ', '純連', '喜多方ラーメン坂内', '坂内', '神座', '河童ラーメン', '横綱ラーメン', 'ラーメン横綱', 'とみ田', '飯田商店', '日清', 'マルちゃん', 'サッポロ一番'];
function tkKeep_(c, k, j) { try { c.put(k, j, 60); } catch (e) {} }   // 控えは10万バイトまで。大きすぎるときは置かない
function tkSha_(s) { return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8)); }
// ふつうの名前にもふくまれる短い名前（健二郎・小松屋・マックスなど）は、頭からその名前で始まるときだけ断る
var TK_SOFT = ['二郎', '中本', '松屋', 'マック', 'ガスト', '丸源', '坂内', '日清', '桂花', '神座', '純連', 'すみれ'];
function tkReal_(n, own) {
  const t = n.replace(/[\s・._\-~*]/g, ''), s = t.replace(/^(家系|中華|元祖|本家|麺や|麺屋|麺処|らーめん|ラーメン|拉麺|つけ麺|中華そば|油そば|まぜそば|蒙古タンメン)+/, '');
  return TK_REAL.some(w => TK_SOFT.indexOf(w) < 0 && t.indexOf(w) >= 0) || (s.indexOf('マックス') !== 0 && TK_SOFT.some(w => own ? t === w && w !== 'すみれ' : s.indexOf(w) === 0));
}
// たたんだ店の番付には、店の名前を出さない。店主の名前にも、店の名前のような字は使えない（実在の店が「つぶれた」と読まれないように）
function tkShopish_(n) { return /ラーメン|らーめん|らあめん|らぁめん|ラーメソ|拉麺|麺|食堂|飯店|商店|本舗|軒|蕎麦|うどん|寿司|鮨|カフェ|そば$/.test(n) || /^.{2,}(屋|亭|店|堂|庵|楼|房|家)$/.test(n); }
function tkSheet_(make) {
  const ss = SpreadsheetApp.getActiveSpreadsheet(); let s = ss.getSheetByName(TK_SHEET); if (s || !make) return s;
  s = ss.insertSheet(TK_SHEET, ss.getSheets().length); s.appendRow(TK_HEAD); s.setFrozenRows(1); s.getRange(1, 1, 1, TK_HEAD.length).setFontWeight('bold').setBackground('#f3e8d3');
  ['C:G', 'L:Q'].forEach(a => s.getRange(a).setNumberFormat('@')); s.getRange('A:A').setNumberFormat('yyyy/mm/dd hh:mm:ss'); s.getRange('I:K').setNumberFormat('#,##0'); s.getRange('L:Q').setWrapStrategy(SpreadsheetApp.WrapStrategy.CLIP);
  return s;
}
const tkMon_ = t => new Date(t + 324e5).toISOString().slice(0, 7);   // 日本の時刻の「年-月」
const tkS_ = v => String(v).replace(/^'/, '');   // 書くときに付けた「'」が残っていても、同じに読む
function tkRows_(s) {
  const n = s ? s.getLastRow() - 1 : 0; if (n < 1) return [];
  return s.getRange(2, 1, n, 15).getValues().filter(r => r[0] instanceof Date).map(r => ({ at: r[0].getTime(), hide: !!r[1], shop: tkS_(r[2]), own: tkS_(r[3]), code: ('0' + tkS_(r[4])).slice(-5), place: tkS_(r[5]), end: tkS_(r[6]) === '10年', m: Number(r[7]), ys: Number(r[8]), cash: Number(r[9]), debt: Number(r[10]), w: tkS_(r[12]), dev: tkS_(r[13]), id: tkS_(r[14]).slice(0, 8), fp: tkS_(r[14]) }));
}
// 1台の端末からは、いちばん良い1軒だけ（ひとりで番付をうめないように）
function tkList_(rows, end, mon) {
  const v = end ? 'ys' : 'debt', seen = {}; return rows.filter(r => !r.hide && r.end === end && (!mon || tkMon_(r.at) === mon)).sort((a, b) => b[v] - a[v] || a.at - b.at).filter(r => !r.dev || (!seen[r.dev] && (seen[r.dev] = 1)));
}
function tkView_(rows, now) {
  const mon = tkMon_(now), R = {}, L = {}, w = r => { try { return JSON.parse(r.w); } catch (e) { return null; } };
  [['sm', true, mon], ['sa', true, ''], ['dm', false, mon], ['da', false, '']].forEach(([k, end, m]) => { const a = tkList_(rows, end, m); L[k] = [a.length, a.slice(0, TK_TOP).map(r => { R[r.id] = [r.end ? r.shop : '', r.own, r.code, r.place, r.m, r.ys, r.cash, r.debt, w(r), new Date(r.at + 324e5).toISOString().slice(0, 10)]; return r.id; })]; });
  return { at: now, mon: mon, L: L, R: R, n: rows.filter(r => !r.hide).length };
}
function tkTown_(rows, now) { const T = {}; rows.filter(r => !r.hide && r.end).sort((a, b) => b.ys - a.ys || a.at - b.at).forEach(r => { if (T[r.code]) T[r.code][3]++; else T[r.code] = [r.shop, r.own, r.ys, 1]; }); return { at: now, T: T }; }
function tkPlace_(rows, me) {
  const v = me.end ? 'ys' : 'debt', f = mon => { const a = tkList_(rows, me.end, mon), i = a.findIndex(r => r.fp === me.fp); return i >= 0 ? [i + 1, a.length, 1] : [a.filter(r => r[v] > me[v]).length + 1, a.length, 0]; };
  const c = rows.filter(r => !r.hide && r.end === me.end), t = c.filter(r => r.code === me.code);
  return { all: f(''), mon: f(tkMon_(me.at)), town: [t.filter(r => r[v] > me[v]).length + 1, t.length], long: me.end ? null : [c.filter(r => r.m > me.m).length + 1, c.length] };
}
// 店の名前は14文字まで（Code.gs の name_ は10文字まで）。きまりは同じ：10文字ずつずらして、全部が通るかを見る
const tkUrl_ = n => /\d{6,}/.test(n) || /\d+[-ー]\d+/.test(n) || /https?:|www\.|\.(com|jp|net|org|io|co)\b|@/i.test(n);
function tkName_(v) {
  const n = String(v == null ? '' : v).slice(0, 60).normalize('NFKC').replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e<>"'`\\]/g, '').replace(/\s+/g, ' ').trim(), a = Array.from(n);
  if (!a.length || a.length > 14) return null; if (a.length <= 10) return name_(n);
  const low = n.toLowerCase().replace(/[\s・._\-ー~*]/g, ''); if (tkUrl_(n)) return null;
  return NG1.indexOf(low) >= 0 || NG.some(w => low.indexOf(w) >= 0) ? null : n;
}
function shopPost_(b) {
  const c = CacheService.getScriptCache(), now = Date.now(), mk = 'tk:n' + Math.floor(now / 60000), cnt = Number(c.get(mk) || 0); if (cnt >= 40) return { ok: false, e: 'いま混みあっています。少し待ってから、もう一度押してください' }; c.put(mk, String(cnt + 1), 120);
  if (b.v !== TK1.ver) return { ok: false, k: 'ver', e: 'ゲームが新しくなっています。ページを読みこみ直してから、もう一度押してください' };
  const end = !!b.end, shop = tkName_(b.shop), own = b.own ? name_(b.own) : '';
  if (end && (!shop || tkReal_(shop))) return { ok: false, k: 'shop', e: 'その店の名前は、番付には使えません。べつの名前にしてください' };
  if (own === null || (own && (tkReal_(own, 1) || (!end && tkShopish_(own))))) return { ok: false, k: 'own', e: end || own === null || tkReal_(own, 1) ? 'その店主の名前は、番付には使えません。べつの名前にしてください' : '店主の名前に、店の名前のような字は使えません' };
  const r = b.row, i = b.ri, bad = d => ({ ok: false, k: 'log', d: d, e: 'この店の記録は、番付にのせられませんでした' });
  if (!Array.isArray(r) || !Number.isInteger(i) || i < 0 || i * 10 >= TK1_CITY.length || tkSha_(JSON.stringify(r)).slice(0, 10) !== TK1_CITY.substr(i * 10, 10)) return bad('city');
  const pf = TK1_PREF[Number(String(r[0]).slice(0, 2)) - 1], keep = JSON.stringify([b.cfg, b.log]), R = TK1.judge(b.cfg, r, pf, b.log); if (R.e) return bad(R.e + (R.a ? ':' + R.a : ''));
  if (R.end !== end || R.m !== b.m || !(Math.abs((end ? R.ys : R.debt) - Number(b.y)) <= 2 + (end ? R.ys : R.debt) * 1e-4)) return bad('num');
  const fp = tkSha_(r[0] + keep).slice(0, 16), dev = b.dev ? tkSha_(String(b.dev).slice(0, 40) + prop_('SECRET')).slice(0, 10) : '', place = pf[0] + ' ' + String(r[1]).replace(/^(.+?)市(.+区)$/, '$1$2');
  const me = { at: now, hide: false, shop: shop || '', own: own, code: String(r[0]), place: place, end: end, m: R.m, ys: end ? R.ys : 0, cash: R.cash, debt: end ? 0 : R.debt, w: JSON.stringify(R.w), dev: dev, id: fp.slice(0, 8), fp: fp };
  const lock = LockService.getScriptLock(); if (!lock.tryLock(12000)) return { ok: false, e: 'いま混みあっています。少し待ってから、もう一度押してください' };
  try {
    const s = tkSheet_(!b.dry), rows = tkRows_(s), old = rows.find(x => x.fp === fp); let mine = old || me;
    if (old && old.hide) return bad('hide'); if (!old && rows.length >= TK_MAX) return { ok: false, e: '番付がいっぱいです' };
    if (!old) {
      rows.push(me);
      if (!b.dry) { const z = Utilities.base64Encode(Utilities.gzip(Utilities.newBlob(keep)).getBytes()); s.appendRow([new Date(now), '', cell_(me.shop), cell_(me.own), cell_(me.code), cell_(place), cell_(end ? '10年' : '閉店'), me.m, me.ys, me.cash, me.debt, cell_(R.how), cell_(me.w), cell_(dev), cell_(fp), cell_(TK1.ver), cell_(z.length < 49000 ? z : '')]); }
    }
    const V = tkView_(rows, now), o = Object.assign({ ok: true, id: mine.id, dup: !!old, ys: mine.ys, debt: mine.debt }, tkPlace_(rows, mine), { board: V });
    if (!b.dry && !old) { tkKeep_(c, 'tk:b', JSON.stringify(V)); c.remove('tk:t'); }
    return o;
  } finally { lock.releaseLock(); }
}
function shopGet_(p) {
  const c = CacheService.getScriptCache(), t = p === 'town', k = t ? 'tk:t' : 'tk:b'; let j = c.get(k);
  if (!j) { const rows = tkRows_(tkSheet_(false)); j = JSON.stringify(t ? tkTown_(rows, Date.now()) : tkView_(rows, Date.now())); tkKeep_(c, k, j); }
  return ContentService.createTextOutput(j).setMimeType(ContentService.MimeType.JSON);
}
