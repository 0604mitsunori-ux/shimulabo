// マルプーと暮らす：お金・体調・しあわせ度・出来事のきまり（画面なしでも動く。scripts/maltipoo/play.mjs がつりあいを確かめる）
export const clamp = (x, a = 0, b = 100) => Math.max(a, Math.min(b, x));
export const yen = n => Math.round(n).toLocaleString('ja-JP') + '円';
export const man = n => { const m = n / 1e4; return (m >= 100 ? Math.round(m).toLocaleString('ja-JP') : (Math.round(m * 10) / 10).toString()) + '万円'; };
export const COAT = {
  cream: { n: 'クリーム', p: 235000, d: 'バニラみたいな、やさしい色' }, white: { n: 'ホワイト', p: 228000, d: '雪みたいに、まっしろ' }, apricot: { n: 'アプリコット', p: 230000, d: 'あたたかい、あんず色' }, red: { n: 'レッド', p: 248000, d: '深くて、つややかな赤茶' }, silver: { n: 'シルバー', p: 268000, d: '大人っぽい、けむりの色' } };
export const PER = [{ n: 'げんきいっぱい', d: '走るのも遊ぶのも大すき。体力がある', k: 'genki' }, { n: 'あまえんぼう', d: 'いつもくっついていたい。ひとりは苦手', k: 'amae' }, { n: 'おっとり', d: 'のんびり、マイペース。おでかけは静かな所がすき', k: 'ottori' }, { n: 'こわがり', d: '大きな音と、はじめてが苦手。心をひらくと一途', k: 'kowa' }];
export const SEA = { spring: '春', summer: '夏', autumn: '秋', winter: '冬' };
const PUP = [{ a: .17, s: 'spring', l: '生後2か月', f: .16 }, { a: .33, s: 'summer', l: '生後4か月', f: .17 }, { a: .5, s: 'autumn', l: '生後6か月', f: .25 }, { a: .75, s: 'winter', l: '生後9か月', f: .25 }], SS = ['spring', 'summer', 'autumn', 'winter'];
export const turnOf = i => i < 4 ? PUP[i] : { a: i - 3, s: SS[(i - 4) % 4], l: `${i - 3}歳の${SEA[SS[(i - 4) % 4]]}`, f: 1 };
export const stageOf = a => a < 1 ? 'pup' : a < 7 ? 'adult' : a < 11 ? 'senior' : 'old';

// ---- お金（1年あたり）。もとの調査は index.html の「数字のもと」に書いた
export const PLAN = {
  food: [{ n: 'ふつうのごはん', y: 60000, d: '総合栄養食のドライフードとおやつ' }, { n: 'こだわりごはん', y: 105000, d: '素材を選んだフードとトッピング' }],
  trim: [{ n: 'おうちで', y: 12000, d: 'バリカンとはさみを買って自分で' }, { n: 'サロン隔月', y: 50000, d: '2か月に1回、プロにおまかせ' }, { n: 'サロン毎月', y: 96000, d: 'いつでも、テディベアカット' }],
  ins: [{ n: '入らない', y: 0, d: '治療費は、全額はらう' }, { n: '入る（70%補償）', y: 1, d: '治療費は、3割だけ' }] };
export const insFee = a => a < 5 ? 36000 : a < 8 ? 46000 : a < 11 ? 64000 : 88000;
export const CAT = { init: 'おむかえ', food: 'ごはん・おやつ', med: '病院・治療', prev: 'ワクチン・予防・健診', ins: 'ペット保険', trim: 'トリミング', goods: '日用品・グッズ', util: '光熱費（増えたぶん）', trip: 'おでかけ・ホテル' };
export const INIT = (c, s) => [['子犬のおむかえ（' + COAT[c].n + '）', COAT[c].p], ['混合ワクチン 2回', 13000], ['狂犬病の注射・市への登録', 6500], ['マイクロチップの名義変更', 400], ['サークル・ベッド・トイレ', 24000], ['食器・首輪・リード・ブラシ', 9500], ['キャリーバッグ', 7000], ['はじめてのごはん・シーツ', 5600]];

export function fresh(o) {
  return { v: 1, name: o.name, coat: o.coat, sex: o.sex, per: o.per, end: o.end ?? 1, seed: o.seed || (Math.random() * 1e9 | 0), i: 0, dog: 52, hum: 58, hp: 92, sta: 60, bond: 20, teeth: 100, joint: 94, wt: 50, skill: 0, chk: 0, neu: 0, mat: 0, tag: 0, plan: { food: 0, trim: 1, ins: 1 }, pay: { init: 0, food: 0, med: 0, prev: 0, ins: 0, trim: 0, goods: 0, util: 0, trip: 0 }, saved: 0, sumD: 0, sumH: 0, sumT: 0, care: 0, seen: [], ill: [], log: [], cnt: { walk: 0, play: 0, care: 0, train: 0, trip: 0, chk: 0, rest: 0, treat: 0 }, snaps: [], hist: [], cond: {} };
}
export const rnd = s => { s.seed = (s.seed + 0x6D2B79F5) | 0; let t = Math.imul(s.seed ^ s.seed >>> 15, 1 | s.seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const total = s => Object.values(s.pay).reduce((a, b) => a + b, 0);
export const age = s => turnOf(s.i).a;
export const K = s => PER[s.per].k;
export const he = s => s.sex === 'm' ? '男の子' : '女の子';
export function pay(s, k, n) { s.pay[k] += n; s.ty = (s.ty || 0) + n; (s.tl ||= {})[k] = (s.tl[k] || 0) + n; return n; }
export function add(s, e) { const o = {}; for (const k in e) { if (typeof s[k] !== 'number' || k === 'i') continue; const b = s[k]; let v = e[k]; if (k === 'dog' || k === 'hum') v = v > 0 ? v * clamp((104 - b) / 58, .10, 1) : v * 1.25; s[k] = clamp(b + v); if (k === 'dog' || k === 'hum') o[k] = Math.round(s[k]) - Math.round(b); } return o; }
// 治療費。保険があれば3割
export function bill(s, n, ins = 1) { const f = ins && s.plan.ins ? Math.round(n * .3) : n; pay(s, 'med', f); s.saved += n - f; return { full: n, pay: f, ins: f !== n }; }

// ---- 1回のはじまり：くらしの費用と、時間の流れ
export function begin(s) {
  const t = turnOf(s.i), a = t.a, f = t.f; s.ty = 0; s.tl = {}; s.used = {}; s.snow = 0;
  pay(s, 'food', PLAN.food[s.plan.food].y * f * (a < 1 ? .8 : 1)); pay(s, 'trim', PLAN.trim[s.plan.trim].y * (a < .4 ? 0 : f)); if (s.plan.ins) pay(s, 'ins', insFee(a) * f); if (a >= 1) pay(s, 'prev', 34000 * f); pay(s, 'goods', 34000 * f); pay(s, 'util', 22000 * f);
  const base = (a < 5 ? 14000 : a < 10 ? 24000 : 46000) * f; bill(s, base);
  // 毎年かかるお薬
  for (const k in s.cond) if (s.cond[k].y) { bill(s, s.cond[k].y); }
  add(s, { dog: ((36 + (s.hp - 70) * .25 + (s.teeth - 60) * .12 + (s.joint - 75) * .10 + s.bond * .10) - s.dog) * .30, hum: ((38 + (s.dog - 50) * .22 + s.bond * .10) - s.hum) * .30, teeth: a < 1 ? -2 : -9, sta: (60 - s.sta) * .5, joint: a < 7 ? -.6 : -3.2, hp: a < 7 ? 1.5 : a < 11 ? -2 : -4.4 });
  add(s, s.plan.food ? { hp: 1.6, dog: 2, wt: 0 } : { hp: .3 }); add(s, [{ dog: -2, hum: 1 }, { dog: 0 }, { dog: 1, hum: 1 }][s.plan.trim]); for (const k in s.cond) if (s.cond[k].e) add(s, s.cond[k].e);
  if (s.wt > 66) add(s, { joint: -2.5, hp: -1.5 }); return t;
}
export function finish(s) { const t = turnOf(s.i), a = t.a; s.sumD += s.dog * t.f; s.sumH += s.hum * t.f; s.sumT += t.f; const c = (s.hp * .34 + s.teeth * .16 + s.joint * .14 + s.dog * .16 + (100 - Math.abs(s.wt - 50) * 2) * .10 + Math.min(100, s.chk) * .10) / 100; s.care += c * t.f; s.chk = clamp(s.chk - 12); s.hist.push([a, Math.round(s.dog), Math.round(s.hum), Math.round(s.ty)]); return { cost: s.ty, list: Object.entries(s.tl).sort((p, q) => q[1] - p[1]) }; }
// 何歳まで生きるか（世話の平均で 12〜18歳）
export function life(s) { const c = s.sumT ? s.care / s.sumT : .7, u = ((s.lf ??= Math.round(rnd(s) * 100) / 100) - .5) * 1.0; return clamp(12.2 + (c - .52) * 17 + u - (s.bad || 0), 11.5, 18.4); }
export const over = s => s.end ? turnOf(s.i + 1).a > life(s) && age(s) >= 11 : age(s) >= 15;
export const mood = s => s.hp < 38 ? 'ill' : s.dog >= 74 ? 'happy' : s.dog >= 42 ? 'ok' : 'sad';

// ---- 毎日の過ごし方
export const ACTS = {
  walk: { n: 'おさんぽ', d: '体力と ごきげん', ic: 'walk', c: 0 }, play: { n: 'あそぶ', d: 'ボールで全力', ic: 'ball', c: 0 }, care: { n: 'おていれ', d: 'ブラシと歯みがき', ic: 'brush', c: 0 }, train: { n: 'トレーニング', d: 'できた！をふやす', ic: 'bone', c: 0 },
  trip: { n: 'おでかけ', d: '公園・海・カフェ', ic: 'car', c: 1500 }, chk: { n: '健康診断', d: '早く見つける', ic: 'heart', c: 18000 }, treat: { n: 'ごちそう', d: 'とくべつごはん', ic: 'bowl', c: 2500 }, rest: { n: 'ゆっくりする', d: 'なでて、お昼寝', ic: 'moon', c: 0 } };
export const TRIPS = { run: { n: 'ドッグラン', c: 1500, d: 'リードなしで、思いきり走る' }, cafe: { n: '犬と行けるカフェ', c: 3500, d: 'いっしょにパンケーキ' }, sea: { n: '海へ1泊旅行', c: 42000, d: '犬と泊まれる宿と、朝の砂浜' } };
const half = (s, k) => (s.used[k] = (s.used[k] || 0) + 1) > 1 ? .45 : 1;
const sc = (e, m) => { const o = {}; for (const k in e) o[k] = e[k] > 0 ? e[k] * m : e[k]; return o; };
export function act(s, k, o = {}) {
  const m = half(s, k), a = age(s), p = K(s), st = stageOf(a); s.cnt[k]++; let e = {}, c = 0, r = '';
  if (k === 'play') { e = { dog: 9 + (p === 'genki' ? 3 : 0) - (a >= 11 ? 4 : 0), hum: 4, bond: 5, sta: -10, wt: -4, joint: a >= 7 ? -1.5 : 0 }; r = a >= 11 ? '走るのはゆっくり。でも、目はボールを追いかけてる' : 'はあはあ言いながら「もう1回！」の顔'; }
  if (k === 'care') { e = { dog: p === 'kowa' ? 2 : 4, hum: 2, bond: 5, teeth: 24, hp: 3 }; s.fur = .3; r = s.cnt.care === 1 ? 'はじめての歯ブラシに、ぺろぺろ。毎日少しずつ、なれていこう' : '毛玉なし、歯もつるつる。ほめられて、とくいげ'; }
  if (k === 'train') { e = { dog: 5, hum: 6, bond: 8, skill: a < 1 ? 26 : 13 }; r = ['「おすわり」ができた！', '「まて」で3秒、とまれた', '呼んだら、走って戻ってきた', '「おて」と「おかわり」、完ぺき', 'もう、目を見るだけで伝わるみたい'][Math.min(4, s.cnt.train - 1)]; }
  if (k === 'treat') { c = 2500; pay(s, 'food', c); e = { dog: 7, hum: 3, bond: 2, wt: 11, teeth: -5 }; r = 'お皿がぴかぴか。しっぽが、とれそう'; }
  if (k === 'rest') { e = { dog: 6 + (p === 'amae' ? 5 : 0) + (a >= 7 ? 3 : 0), hum: 10, bond: 7, hp: 2, sta: 8 }; r = 'ひざの上が、あったかい。いっしょに、うとうと'; }
  if (k === 'chk') { c = 18000; pay(s, 'prev', c); e = { hp: 6, chk: 46, dog: p === 'kowa' ? -4 : -2, hum: 5 }; r = a >= 7 ? '血液検査とエコーも。今の体のことが、よくわかった' : '「とっても元気ですよ」。安心をもらって帰ろう'; }
  if (k === 'trip') { const q = TRIPS[o.t]; c = q.c; pay(s, 'trip', c); e = o.t === 'run' ? { dog: 12 + (p === 'genki' ? 4 : p === 'kowa' ? -4 : 0) - (a >= 11 ? 4 : 0), hum: 6, bond: 4, sta: 4, wt: -6 } : o.t === 'cafe' ? { dog: 7 + (p === 'ottori' ? 5 : 0), hum: 9, bond: 5, wt: 3 } : { dog: 16, hum: 16, bond: 12, wt: -3 }; r = { run: '友だちと、ぐるぐる追いかけっこ', cafe: '足もとで、いい子に待てた。となりの席の人とも、おしゃべり', sea: 'はじめての波に、ぴょん！　足あとが、ふたりぶん' }[o.t]; if (o.t === 'sea' && s.cnt.sea) r = '今年も来たね、この海'; if (o.t === 'sea') s.cnt.sea = (s.cnt.sea || 0) + 1; }
  void st; e = sc(e, m); return { d: add(s, e), c, r: m < 1 ? r + '（同じことの2回めは、うれしさひかえめ）' : r };
}
// ---- さんぽ：もう少し歩くか、帰るか
export function walkStart(s, time) { const t = turnOf(s.i), a = t.a, p = K(s); const max = (a < .3 ? 34 : a < 1 ? 70 : a < 7 ? 100 : a < 11 ? 78 : 50) * (p === 'genki' ? 1.12 : 1) * (.6 + s.hp / 250) * (.85 + s.sta / 400); const heat = t.s === 'summer' ? (time === 'noon' ? 2.3 : time === 'eve' ? 1.35 : 1) : t.s === 'winter' && time !== 'noon' ? 1.12 : 1; return { time, max, en: max, heat, n: 0, gain: 0, rest: 0, hot: t.s === 'summer' && time === 'noon' }; }
export function walkStep(s, w) { w.n++; const c = (17 + rnd(s) * 8 + w.n * 1.6) * w.heat; w.en -= c; w.gain += [6, 4.5, 3.6, 2.8, 2, 1.4][Math.min(5, w.n - 1)]; return w.en <= 0; }
export const walkRest = w => { w.rest++; w.en = Math.min(w.max, w.en + w.max * (w.rest === 1 ? .30 : .12)); };
export function walkEnd(s, w, bate) { const m = half(s, 'walk'), a = age(s), p = K(s); s.cnt.walk++; const g = w.gain * (p === 'genki' ? 1.15 : 1) + (w.rest ? 1.5 : 0); if (!bate) return { d: add(s, sc({ dog: g, hum: 3 + g * .38, bond: 3 + w.n * .6, sta: 5 + w.n * 1.6, wt: -3 - w.n * 1.3, joint: a >= 11 && w.n > 3 ? -3 : a >= 7 ? 1.5 : .5, hp: 1 + w.n * .4 }, m)) }; const b = w.hot ? bill(s, 45000) : null; if (b) s.log.push([age(s), '熱中症', b.pay]); return { b, d: add(s, { dog: -6, hum: -5, sta: -8, hp: w.hot ? -14 : -5 }) }; }

// ---- 出来事。w=起こりやすさ、sc=場所、ac=犬のようす、who=話す人
const any = () => 1, A = age;
const med = (n, l, e, r, x = {}) => ({ l, med: n, e, r, ...x });
export const EV = [
  { id: 'night', fix: 0, t: 'はじめての夜', sc: 'living.night', ac: 'sad', tx: s => `電気を消すと、サークルから「くぅーん…」。${s.name}は、お母さんやきょうだいと離れて、はじめての夜です。`, ch: [{ l: 'そばにふとんを敷いて、声だけかける', e: { dog: 7, hum: -3, bond: 9 }, r: 'あなたの寝息が聞こえて、安心したみたい。すうすう眠りはじめた' }, { l: '湯たんぽとタオルを入れて、見守る', e: { dog: 5, hum: 0, bond: 5 }, r: 'まるくなって、タオルに顔をうずめた。あったかいね' }, { l: 'かわいそうで、毎晩いっしょのベッドへ', e: { dog: 8, hum: -5, bond: 6, skill: -8 }, r: 'ぐっすり。でも、ひとりで眠る練習は、少し遠のいたかも' }] },
  { id: 'chew', fix: 1, t: 'やられた…！', sc: 'living.day', on: [1, 5], ac: 'bow', tx: s => `お風呂から出ると、部屋じゅうティッシュの雪。まんなかで${s.name}が、しっぽをぶんぶん。`, ch: [{ l: '静かに片づけて、かじっていいおもちゃを渡す', e: { dog: 5, hum: -1, bond: 5, skill: 8 }, r: 'おもちゃをかじったら、すかさず「いい子！」。覚えるのが早い' }, { l: '「こらー！」と大きな声で叱る', e: { dog: -9, hum: -3, bond: -6 }, r: 'びくっ。何を叱られたのかは、伝わっていないみたい' }, { l: 'かわいくて、写真を撮ってしまう', e: { dog: 4, hum: 7, bond: 3, skill: -5 }, r: 'スマホの待ち受けが、決まりました。片づけは、そのあとで' }] },
  { id: 'neu', fix: 2, t: '手術の相談', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => s.sex === 'f' ? `「${s.name}ちゃんも、6か月ですね。避妊手術は、子宮の病気を防ぎ、乳腺の腫瘍も減らせるといわれています。全身麻酔なので、リスクもご説明しますね」` : `「${s.name}くんも、6か月ですね。去勢手術は、精巣や前立腺の病気の予防になります。全身麻酔なので、リスクもご説明しますね」`, ch: [{ l: '手術をお願いする', cost: s => s.sex === 'f' ? 45000 : 32000, k: 'prev', e: { dog: -5, hum: -2, hp: 2 }, r: s => 'エリザベスカラーで、とぼとぼ帰宅。10日で元気いっぱいに戻りました', x: s => { s.neu = 1; }, ac2: 'cone' }, { l: '説明を聞いて、今回は見送る', e: { hum: -1 }, r: '考えて決めたことなら、それも選び方のひとつ。年に1回の健診は、欠かさずに' }] },
  { id: 'gulp', fix: 3, t: 'おもちゃが、足りない', sc: 'living.day', on: [1], ac: 'sad', tx: s => `ぬいぐるみの目が、ひとつありません。${s.name}は、口をもぐもぐ。…のみこんだ？`, ch: [med(17000, 'すぐ動物病院に電話して、連れて行く', { dog: -4, hum: -4, bond: 3 }, '吐かせる処置で、ぽろっと出てきた。「早く来てくれて、よかったです」', { ac2: 'vet' }), { l: 'ひと晩、様子を見る', e: { dog: -10, hum: -10, hp: -10 }, med: 77760, r: '朝、何度も吐いてぐったり。内視鏡で取り出すことになった。早く動くほど、軽くすむ', ac2: 'vet' }] },
  // ---- 元気なころ
  { id: 'friend', w: s => A(s) < 11 ? 1.2 : .4, t: '友だちができた', sc: 'walk', fr: 1, ac: 'bow', tx: s => `いつもの道で、よく会うトイプードル。${s.name}が、おしりを高く上げて「あそぼう！」`, ch: [{ l: '飼い主さんに声をかけて、少し遊ばせる', e: { dog: 9, hum: 7, bond: 3 }, r: 'くるくる回って、大はしゃぎ。人のほうも、連絡先を交換した' }, { l: 'おたがい、あいさつだけして通りすぎる', e: { dog: 2, hum: 1, skill: 3 }, r: '「いい子に、すれちがえたね」。それも立派なおさんぽ' }] },
  { id: 'alone', w: s => A(s) >= 1 ? (K(s) === 'amae' ? 1.6 : 1) : 0, t: 'おるすばん', sc: 'living.eve', ac: 'sad', tx: s => `仕事が続いて、帰りが遅い日がふえました。玄関で待つ${s.name}の、しっぽが少し下がっています。`, ch: [{ l: '見守りカメラと、知育おもちゃを用意する', cost: 9000, k: 'goods', e: { dog: 5, hum: 3 }, r: 'カメラの中で、おもちゃと格とう中。仕事のあいまに、にやにや' }, { l: '昼間だけ、ペットシッターさんにお願いする', cost: 24000, k: 'trip', e: { dog: 8, hum: 1 }, r: '「おりこうでしたよ」の写真が、毎日とどく' }, { l: '帰ったら、そのぶんたくさん抱きしめる', e: s => ({ dog: K(s) === 'amae' ? 2 : 3, hum: 4, bond: 4 }), r: '玄関で、10分間のぎゅー。明日は少し早く帰ろう' }] },
  { id: 'thunder', w: s => /summer/.test(turnOf(s.i).s) ? (K(s) === 'kowa' ? 2.2 : 1) : 0, t: 'かみなりの夜', sc: 'living.night', ac: 'shiver', tx: s => `ゴロゴロ…ドーン！　${s.name}が、ソファのすみで小さくふるえています。`, ch: [{ l: 'カーテンを閉めて、音楽をかけ、いつもどおりにする', e: { dog: 5, hum: 2, bond: 5 }, r: 'あなたが平気な顔をしていると、少しずつ、ふるえが止まった' }, { l: 'だっこで、朝まで', e: { dog: 6, hum: -4, bond: 6 }, r: '寝不足。でも、腕の中の寝顔は、世界一' }] },
  { id: 'skin', w: s => A(s) >= 1 ? 1 + (s.used.care ? 0 : .6) : 0, t: 'かゆい、かゆい', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => `耳とおなかを、しきりにかく${s.name}。「外耳炎と皮膚炎ですね。たれ耳の子は、むれやすいんです」`, ch: [med(7000, '塗り薬と、耳そうじを続ける', { dog: 1, hum: -1, hp: 1 }, '3週間で、すっかりきれいに。お手入れの日を、カレンダーに書いた'), med(21000, 'アレルギーの検査もしてもらう', { dog: 4, hum: 1, hp: 4 }, '合わない食べ物がわかった。ごはんを変えたら、毛もつやつや')] },
  { id: 'tummy', w: s => A(s) < 8 ? .9 : .5, t: 'おなかが、ゆるい', sc: 'living.day', ac: 'lie', tx: s => `朝から3回。${s.name}は、少し元気がありません。`, ch: [med(6400, '病院で診てもらう', { dog: 1, hum: -1, hp: 2 }, 'お薬と、やさしいごはん。2日で、いつものうんち'), { l: '元気と食欲はあるので、半日だけ様子を見る', e: { dog: -2, hum: -3, hp: -2 }, r: '夕方には、けろり。ぐったりする、血がまじる、吐く、のときは迷わず病院へ' }] },
  { id: 'patella', w: s => A(s) >= 1 && A(s) <= 9 ? .9 + (s.wt > 62 ? .9 : 0) + (s.mat ? -.4 : .2) : 0, big: 1, t: 'スキップみたいな歩き方', sc: 'vet.day', who: 'vet', ac: 'limp', tx: s => `うしろ足を、ひょい、と上げて歩く${s.name}。「膝のお皿がずれる、膝蓋骨脱臼です。小さな犬に多い病気なんですよ」`, ch: [med(254000, '手術をお願いする', { dog: -4, hum: -4, joint: 26, hp: 3 }, 'リハビリをがんばって、2か月後には、また走れるように', { ac2: 'cone' }), { l: '床にマットを敷き、体重を管理して見守る', cost: 28000, k: 'goods', med: 12000, e: { dog: 0, hum: -1, joint: 6 }, r: 'つるつるの床が、ふかふかに。軽いうちなら、こういう道もある', x: s => { s.mat = 1; } }, { l: '痛がらないので、そのままにする', e: { dog: -6, hum: -2, joint: -18 }, r: '少しずつ、上げる回数がふえてきた…。気になったら、早めに相談を' }] },
  { id: 'bone', w: s => A(s) >= .7 && A(s) <= 5 && !s.mat ? .7 : 0, big: 1, t: 'ソファから、ジャンプ！', sc: 'vet.day', who: 'vet', ac: 'limp', tx: s => `着地した瞬間、「キャン！」。${s.name}の前足は、折れていました。「トイ犬種の前足は、鉛筆くらいの細さなんです」`, ch: [med(308700, '手術で、つなぐ', { dog: -8, hum: -8, joint: -4, hp: -3 }, 'ギプスがとれるまで、2か月。ソファの前に、階段を置いた', { x: s => { s.mat = 1; }, ac2: 'cone' })] },
  { id: 'human', w: s => A(s) >= 1 && A(s) <= 12 ? .8 : 0, t: '机の上の、チョコレート', sc: 'living.day', ac: 'eat', tx: s => `包み紙だけが、床に。${s.name}の口のまわりが、茶色い。チョコは、犬には毒です。`, ch: [med(26000, '食べた量と時間をメモして、すぐ病院へ', { dog: -4, hum: -4, hp: -1 }, '早い処置で、大事にはならなかった。食べ物は、もう絶対に出しっぱなしにしない'), { l: '少しだから、と様子を見る', med: 68000, e: { dog: -12, hum: -11, hp: -14 }, r: '夜中に、ふるえと嘔吐。夜間救急へ走った。量が少なく見えても、まず電話を' }] },
  { id: 'lost', w: s => A(s) >= 1 && A(s) <= 9 && !s.tag ? .55 : 0, t: '玄関が、あいていた', sc: 'walk', ac: 'run', tx: s => `宅配の人とお話ししているすきに、${s.name}が外へ…！　名前を呼びながら、走りました。`, ch: [{ l: '警察・保健所・動物病院に、すぐ連絡する', e: { dog: -3, hum: -8, bond: 6 }, r: '2時間後、マイクロチップの番号で見つかった。登録しておいて、本当によかった', x: s => { s.tag = 1; } }, { l: s => s.skill > 45 ? '「おいで！」と、いつもの声で呼ぶ' : '大声で追いかける', e: { dog: 0, hum: -4 }, r: s => s.skill > 45 ? 'ぴたっと止まって、一直線に戻ってきた。練習が、命を守った' : '追いかけっこだと思って、どんどん遠くへ。1時間かけて、やっと抱きとめた', x: s => { s.tag = 1; } }] },
  { id: 'hotel', w: s => A(s) >= 1 ? .8 : 0, t: '3日間の、出張', sc: 'living.eve', ac: 'sit', tx: s => `スーツケースのふたに、${s.name}が座って動きません。「おいていくの？」の顔です。`, ch: [{ l: 'ペットホテルに預ける', cost: 18000, k: 'trip', e: s => ({ dog: K(s) === 'kowa' ? -6 : -2, hum: 1 }), r: 'お迎えのとき、ガラスごしに2本足で立って、大よろこび' }, { l: 'なれた友だちに、泊まりに来てもらう', cost: 6000, k: 'trip', e: { dog: 3, hum: 3 }, r: '送られてくる写真、だいぶ甘やかされている' }, { l: '犬と泊まれるホテルを探して、いっしょに行く', cost: 26000, k: 'trip', e: { dog: 7, hum: 5, bond: 5 }, r: '仕事のあと、知らない町をいっしょに歩いた' }] },
  { id: 'heatday', w: s => turnOf(s.i).s === 'summer' && A(s) >= 1 ? 1.5 : 0, t: '夏バテ', sc: 'living.day', ac: 'pant', tx: s => `猛暑日が、10日連続。${s.name}は床にべたっとして、ごはんを半分のこしました。`, ch: [{ l: 'エアコンはつけっぱなし。水飲み場をふやす', cost: 9000, k: 'util', e: { dog: 6, hum: 1, hp: 3 }, r: '26度の部屋で、おなかを出して昼寝。電気代は…見なかったことに', ac2: 'roll' }, { l: '冷たいマットを買って、エアコンは節約', cost: 4000, k: 'goods', e: { dog: -3, hum: 0, hp: -5 }, r: '犬は、汗で体を冷やせない。留守のときこそ、エアコンを' }] },
  { id: 'blue', w: s => A(s) >= 1 ? 1.1 : 0, t: 'あなたが、泣いた日', sc: 'living.night', ac: 'look', tx: s => `うまくいかないことが、続きました。暗い部屋で座っていると、${s.name}がそっと来て、ひざに、あごをのせました。`, ch: [{ l: '「ありがとう」と、なでる', e: { dog: 6, hum: 12, bond: 9 }, r: 'なにも言わない。でも、ずっと、そこにいてくれた' }, { l: '夜の散歩に、いっしょに出る', e: { dog: 9, hum: 10, bond: 7, sta: 4 }, r: '月がきれいだった。明日も、たぶん大丈夫' }] },
  { id: 'quake', w: s => A(s) >= 1 ? .5 : 0, t: '夜中の、地震', sc: 'living.night', ac: 'shiver', tx: s => `スマホが鳴って、部屋がゆれました。${s.name}を抱きしめて、ふと思います。「避難するとき、この子は？」`, ch: [{ l: 'ペット用の防災バッグを作る', cost: 12000, k: 'goods', e: { dog: 3, hum: 5 }, r: 'フードと水を5日分、お薬手帳、写真。キャリーで過ごす練習も、はじめた' }, { l: '近くの避難所のルールを、調べておく', e: { hum: 3, dog: 1 }, r: '「同行避難」と「同室」は、ちがうらしい。知っているだけで、動ける' }] },
  { id: 'rainbow', w: s => A(s) >= 1 ? .8 : 0, t: '雨あがり', sc: 'walk', ac: 'happy', tx: s => `水たまりをのぞきこむ${s.name}。空には、大きな虹。`, ch: [{ l: '水たまりも、入っていいよ！', e: { dog: 10, hum: 2, bond: 4 }, r: 'ばしゃばしゃ！　どろんこの足あとが、家までつづく', dirt: 1 }, { l: 'だっこして、虹を見る', e: { dog: 5, hum: 7, bond: 6 }, r: 'ほっぺに、鼻がつめたい。写真より、覚えていたい' }] },
  { id: 'over', w: s => s.wt > 64 ? 2.4 : 0, t: '抱っこが、重い', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => `「${s.name}ちゃん、去年より600gふえました。人でいうと、10kg近い増え方です。足腰と心臓に、ひびきますよ」`, ch: [{ l: 'ごはんを量って、おやつは1日分から引く', e: { dog: -2, hum: 0, wt: -26, hp: 4 }, r: '3か月で、くびれが復活。ジャンプも軽い' }, { l: '「かわいいから、いいか」', e: { dog: 2, hum: 1, wt: 6, joint: -6, hp: -4 }, r: 'ころころ。…かわいいのと、元気なのは、べつの話かも' }] },
  { id: 'bday1', at: 1, t: '1歳の、おたんじょうび', sc: 'living.night', on: [2, 3], hat: 1, ac: 'happy', tx: s => `小さかった${s.name}が、1歳になりました。人でいうと、もう18歳くらい。`, ch: [{ l: '犬用ケーキで、お祝い', cost: 3500, k: 'food', e: { dog: 10, hum: 8, bond: 6 }, r: '3秒で完食。ぼうしは、5秒でずれた' }, { l: '1年分の写真を、アルバムにする', cost: 4000, k: 'goods', e: { dog: 4, hum: 12, bond: 5 }, r: 'はじめての夜の写真で、手が止まる。大きくなったね' }] },
  // ---- シニア
  { id: 'dental', w: s => A(s) >= 4 ? Math.max(0, (78 - s.teeth) / 16) : 0, big: 1, t: '口のにおい', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => `「歯ぐきが赤いですね。歯周病です。ひどくなると、あごの骨や心臓にも関わるんです」`, ch: [med(97300, '全身麻酔で、歯石をとり、ぐらつく歯を抜く', { dog: 3, hum: -2, hp: 5 }, '「おもちゃを、またかじるようになりました」。今日から、毎日歯みがき', { x: s => { s.teeth = 82; } }), { l: '今日から、歯みがきをがんばる', cost: 3000, k: 'goods', e: { dog: -4, hum: 0, hp: -7, teeth: 10 }, r: '固まった歯石は、歯ブラシでは取れない。進む前に、もう一度相談を' }] },
  { id: 'eye', w: s => A(s) >= 8 ? .8 : 0, t: '目が、すこし白い', sc: 'vet.day', who: 'vet', ac: 'look', tx: s => `「初期の白内障です。年をとると、めずらしくありません。目薬で、進み方をみていきましょう」`, ch: [med(9000, '目薬を続ける', { dog: 1, hum: -1 }, '家具の場所は、変えないでおこう。声をかけてから、さわろう', { cond: ['eye', { n: '目薬と通院', y: 26000 }] }), { l: '家の中の、段差と角をなくす', cost: 12000, k: 'goods', e: { dog: 4, hum: 0, joint: 4 }, r: '見えにくくても、鼻と耳と記憶がある。いつもの道を、いつもどおり歩ける', x: s => { s.mat = 1; } }] },
  { id: 'heart', w: s => A(s) >= 9 ? 1.0 : 0, big: 1, t: 'コホッ、という咳', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => s.chk > 20 ? '「前の健診のときの、心臓の雑音ですね。僧帽弁の病気です。早く見つかったので、お薬で、ゆっくりにできますよ」' : '「心臓の弁の病気が、進んでいます。小さな犬に多いんです。今日から、お薬をはじめましょう」', ch: [{ l: '毎日のお薬を、はじめる', med: s => s.chk > 20 ? 24000 : 78000, e: { dog: -1, hum: -4, hp: 4 }, r: 'ごはんに混ぜて、ぺろり。咳がへって、また階段の下で待つように', cond: ['heart', { n: '心臓のお薬', y: 98000, e: { hp: 1.2 } }] }, { l: '年だから、と様子を見る', e: { dog: -8, hum: -6, hp: -20 }, r: '夜、眠れないほどの咳。「年のせい」に見える病気は、多い', x: s => { s.bad = (s.bad || 0) + .7; } }] },
  { id: 'tumor', w: s => A(s) >= 7 ? .8 : 0, big: 1, t: 'なでていて、気づいた', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => `わき腹に、小さなしこり。「細胞を調べましょう。毎日さわっていたから、気づけたんですね」`, ch: [med(90400, '手術で、とる', { dog: -5, hum: -5, hp: 4 }, s => '結果は、良性。力がぬけて、待合室で少し泣いた', { ac2: 'cone' }), { l: '小さいので、しばらく見る', e: { dog: 0, hum: -6, hp: -9 }, r: '大きさを写真に残して、月に1回はかる。大きくなったら、すぐに病院へ' }] },
  { id: 'disc', w: s => A(s) >= 5 ? .55 + (s.wt > 62 ? .6 : 0) + (s.mat ? -.2 : .2) : 0, big: 1, t: '抱き上げたら、「キャン！」', sc: 'vet.day', who: 'vet', ac: 'lie', tx: s => `うしろ足に、力が入りません。「椎間板ヘルニアです。まひが進む前に、決めましょう」`, ch: [med(261170, '手術を受ける', { dog: -6, hum: -8, joint: 14, hp: 1 }, '3週間後、よろよろと立った。拍手したら、しっぽをふった', { x: s => { s.mat = 1; }, ac2: 'cone' }), med(46000, 'お薬と、安静で治す', { dog: -7, hum: -4, joint: -8 }, 'サークルの中で、1か月。退屈そう。でも、痛みはとれてきた', { x: s => { s.mat = 1; } })] },
  { id: 'pyo', w: s => s.sex === 'f' && !s.neu && A(s) >= 6 ? 2.0 : 0, big: 1, t: '水を、たくさん飲む', sc: 'vet.day', who: 'vet', ac: 'lie', tx: s => `ぐったりして、水ばかり飲む${s.name}。「子宮に、うみがたまっています。すぐ手術しないと、命に関わります」`, ch: [med(186000, 'すぐに、手術をお願いする', { dog: -8, hum: -10, hp: -6 }, 'まにあった。集中治療室のガラスごしに、しっぽが1回だけ、ゆれた', { x: s => { s.neu = 1; }, ac2: 'cone' })] },
  { id: 'pros', w: s => s.sex === 'm' && !s.neu && A(s) >= 7 ? 1.6 : 0, t: 'おしっこが、出にくい', sc: 'vet.day', who: 'vet', ac: 'sit', tx: s => '「前立腺が大きくなっています。去勢していない男の子に、多いんですよ」', ch: [med(82000, '検査して、去勢手術も受ける', { dog: -4, hum: -4, hp: 3 }, 'おしっこも、うんちも、すっきり。若いころとは、麻酔の心配がちがった', { x: s => { s.neu = 1; }, ac2: 'cone' }), med(18000, 'お薬で、様子をみる', { dog: -2, hum: -2, hp: -5 }, '少し楽になった。ときどき、ぶり返す')] },
  { id: 'step', w: s => A(s) >= 9 && s.joint < 78 ? 1.5 : 0, t: 'ソファに、のれなくなった', sc: 'living.day', on: [4], ac: 'sad', tx: s => `ジャンプしようとして、やめる${s.name}。こっちを見て、小さく「わん」。`, ch: [{ l: 'スロープと、すべらないマットを置く', cost: 18000, k: 'goods', e: { dog: 9, hum: 4, joint: 8 }, r: 'とことこ。自分でのぼれて、ちょっと、とくいげ', x: s => { s.mat = 1; } }, { l: '毎回、抱っこでのせてあげる', e: { dog: 7, hum: 3, bond: 8 }, r: '「のせて」の合図が、できた。何回でも、はいどうぞ' }] },
  { id: 'white', w: s => A(s) >= 8 ? 1.2 : 0, t: '白い毛が、ふえた', sc: 'living.eve', ac: 'lie', tx: s => `夕日の中で、よく見ると、口のまわりが白い。${s.name}も、わたしも、年をとったね。`, ch: [{ l: 'ゆっくり、ブラシをかける', e: { dog: 8, hum: 7, bond: 7 }, r: '目を細めて、ふう、とため息。この時間が、すき' }, { l: '若いころの写真と、見くらべる', e: { dog: 3, hum: 10, bond: 4 }, r: '変わったところも、変わらないところも、ぜんぶ、かわいい' }] },
  { id: 'food', w: s => A(s) >= 11 ? 1.3 : 0, t: 'ごはんを、のこす', sc: 'living.day', on: [4], ac: 'sniff', tx: s => `においをかいで、ぷい。${s.name}の背中が、少しほそくなりました。`, ch: [{ l: 'あたためて、ささみのゆで汁をかける', cost: 6000, k: 'food', e: { dog: 9, hum: 3, hp: 4 }, r: '湯気に、鼻がぴくぴく。…食べた！' }, med(24000, '検査をして、食べられる方法を相談する', { dog: 3, hum: 0, hp: 9 }, '腎臓の数値が、少し高い。合うごはんを、教えてもらった')] },
  { id: 'yoru', w: s => A(s) >= 12 ? 1.4 : 0, t: '夜中の、ひとりごと', sc: 'living.night', on: [4], ac: 'stand', tx: s => `3時。${s.name}が、壁にむかって「わん、わん」。昼と夜が、わからなくなることがあるそうです。`, ch: [{ l: '昼に日なたぼっこと、短い散歩をふやす', e: { dog: 7, hum: -2, hp: 3 }, r: '夜、眠れる日がふえてきた。いっしょに、朝日を見る日もある' }, med(16000, '病院で相談して、ひとりで抱えない', { dog: 4, hum: 6 }, '「がんばりすぎないでくださいね」。その一言で、だいぶ楽になった'), { l: '家族で、当番を決める', e: { dog: 4, hum: 3, bond: 3 }, r: 'みんな眠い。でも、みんな、やさしい' }] },
  { id: 'nappy', w: s => A(s) >= 13 ? 1.2 : 0, t: 'まにあわなかった', sc: 'living.day', on: [4], ac: 'sad', tx: s => `床に、水たまり。${s.name}が、申しわけなさそうに見上げます。`, ch: [{ l: '「だいじょうぶ、だいじょうぶ」と笑う', cost: 9000, k: 'goods', e: { dog: 9, hum: 1, bond: 7 }, r: 'トイレをふやして、おむつも用意した。子犬のころに、もどったみたいだね' }, { l: 'ふう…と、ため息が出てしまう', e: { dog: -4, hum: -3 }, r: 'つかれる日も、ある。あとで、ぎゅっと抱きしめた' }] },
  { id: 'bday10', at: 10, t: '10歳の、おたんじょうび', sc: 'living.night', on: [2, 3], hat: 1, ac: 'happy', tx: s => `ろうそくを、10本ぶん。人でいうと、56歳くらい。${s.name}は、まだまだ、ケーキのほうが気になります。`, ch: [{ l: '10年ぶんの「ありがとう」を言う', cost: 4500, k: 'food', e: { dog: 10, hum: 12, bond: 8 }, r: 'わかっているのか、いないのか。手を、ぺろっとなめた' }] },
  { id: 'bday15', at: 15, t: '15歳の、おたんじょうび', sc: 'living.night', on: [4, 3], hat: 1, ac: 'happy', tx: s => `市から、長寿のお祝い状がとどきました。${s.name}、15歳。人でいうと、76歳くらい。`, ch: [{ l: 'お祝い状と、ならんで写真をとる', cost: 4500, k: 'food', e: { dog: 11, hum: 14, bond: 8 }, r: 'カメラを見て、きりっ。…と思ったら、あくび' }] },
];
export function pick(s) {
  const a = age(s); let e = EV.find(e => e.fix === s.i) || EV.find(e => e.at === a); if (e) { s.seen.push(e.id); return e; }
  const L = EV.filter(e => e.w && !s.seen.includes(e.id)).map(e => { let w = Math.max(0, e.w(s)); if (e.big && s.lastBig && s.i - s.lastBig < 2) w *= .15; return [e, w]; }).filter(x => x[1] > 0); let t = L.reduce((n, x) => n + x[1], 0) * rnd(s); e = L[L.length - 1]?.[0]; for (const x of L) { t -= x[1]; if (t <= 0) { e = x[0]; break; } }
  if (!e) return null; if (e.big) s.lastBig = s.i; s.seen.push(e.id); return e;
}
const val = (v, s) => typeof v === 'function' ? v(s) : v;
export const chLabel = (c, s) => ({ l: val(c.l, s), cost: val(c.cost || 0, s), med: val(c.med || 0, s) });
export function choose(s, e, k) {
  const c = e.ch[k], q = chLabel(c, s), o = { r: val(c.r, s), b: null, cost: q.cost, ac: c.ac2, dirt: c.dirt }; if (q.cost) pay(s, c.k || 'goods', q.cost); if (q.med) o.b = bill(s, q.med); o.d = add(s, val(c.e || {}, s)); const big = (q.cost + (o.b ? o.b.pay : 0)); if (big > 60000) add(s, { hum: -3 }); if (c.x) c.x(s); if (c.cond) s.cond[c.cond[0]] = c.cond[1]; if (q.med) s.ill.push(e.id); s.log.push([age(s), e.t, big]); return o;
}

// ---- さいごの、しあわせスコア
export const RANK = [[880, 'S', '世界一しあわせなふたり'], [780, 'A', 'しっぽが止まらない毎日'], [680, 'B', 'ひだまりみたいな暮らし'], [540, 'C', 'ふつうの、だいじな毎日'], [0, 'D', 'まだまだ、しあわせにできる']];
export function result(s) { const D = s.sumD / s.sumT, H = s.sumH / s.sumT, yrs = age(s) + (s.end ? .5 : 0), L = Math.min(1, yrs / 16); const pt = Math.round(clamp((D - 28) / 60, 0, 1) * 560 + clamp((H - 28) / 60, 0, 1) * 300 + L * 140); const r = RANK.find(x => pt >= x[0]); return { D: Math.round(D), H: Math.round(H), pt, rank: r[1], title: r[2], age: age(s), days: Math.round((yrs - .16) * 365), total: total(s), month: total(s) / ((yrs - .16) * 12), walks: Math.round((yrs - .3) * 365 * (.7 + Math.min(.6, s.cnt.walk * .05))) }; }
// 病気やケガの平均額（出典つきでページにも出す）
