// 振り返り：同じ運のまま、判断を1つだけ変えて最初から計算し直し、いちばん効いたものを出す
import { eqOK, newGame, act, step, yearSales, wageNow, R1000, R100, trin, NMAX, crew, can, price4, loanMax, loanSum, capacity, month, clamp } from './engine.js';
import { nameOf } from './namae.js'; import * as D from './data.js'; import { EVENTS } from './events.js';
const has = (log, id) => log.find(([, a]) => a[0] === 'ms' && a[1] === id && a[2]?.mode);
export const nw = S => S.cash - loanSum(S), oy = S => S.hist.slice(-12).reduce((a, h) => a + h.oper, 0);   // 通帳から、借りているお金を引いた分／さいごの1年のもうけ
const BIG = id => (D.EQUIP[id].cost || 0) >= 1e6 || /renew|rot|bed|taishin|repair/.test(id), again = (S, [, id, how]) => { if (eqOK(S, id)) return eqOK(S, id) !== 'koji'; if (act(S, ['eq', id, how], true)) return true; if (how === 'lease') return false; const c = price4(S, id); return S.cash > c * 1.25 ? act(S, ['eq', id, ''], true) : loanMax(S, 'setsu') >= c && act(S, ['eq', id, 'loan'], true); };
export function* runG(cfg, row, pref, log, o = {}) {   // ひと月ごとに息つぎする（画面を止めないため）
  const S = newGame(cfg, row, pref), W = []; let i = 0; o.init?.(S);   // W＝お金が足りずに断られた工事（できる月に、もう一度たのむ）
  while (!S.over) { while (i < log.length && log[i][0] <= S.m) { const a = log[i++][1]; if (o.skip && o.skip(a, S)) continue; const b = o.map ? o.map(a, S) : a; if (!act(S, b, true) && b[0] === 'eq' && BIG(b[1]) && /^(|koji)$/.test(eqOK(S, b[1]) || '')) W.push([S.m, b]); }
    for (let j = W.length - 1; j >= 0; j--) if (W[j][0] < S.m && (again(S, W[j][1]) || S.m - W[j][0] > 60)) W.splice(j, 1); o.each?.(S); step(S); yield 0; }
  return S;
}
export const run = (...a) => { const g = runG(...a); let v; do v = g.next(); while (!v.done); return v.value; };
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export const kigen = m => m < 1 ? '引きついだ月' : `引きついでから${ym(m)}後`;
/* もう一方の答えを選んでいたら：[文, よい答えの番号] */
const ALT = {
  kigen: ['赤い字の封筒が来た時、税金を12回に分けてもらっていたら', 0], fuutou: ['銀行の封筒の束を見た時、「元金を、1年待ってもらえませんか」と言っていたら', 0], madoguchi: ['国の相談窓口で、立て直しの計画を書き始めていたら', 0], kibishii: ['銀行の人に、数字を全部見せていたら', 0], ginkou: ['新しい担当の人に、立て直しの計画をわたしていたら', 1], hojo: ['国の補助金に、申しこんでいたら', 0], hoken: ['火事の保険を、へらさなかったら', 0], toushi: ['「何もしなくても、毎月ふえます」に、お金をあずけなかったら', 1], kaitai: ['「この宿を、買いたい人がいます」を、断っていたら', 1],
  salescall: ['営業の電話で、「お願いします」と言わなかったら', 1], leasehp: ['「ホームページ、月3万8千円だけです」に、サインしなかったら', 1], consul: ['「満室に、してみせます」を、断っていたら', 1], reviewbuy: ['口コミを、買わなかったら', 1], fakeout: ['口コミが消えた時、本当のことを、玄関にはり出していたら', 0], namestop: ['地図から消えた時、名前から宣伝の言葉を外していたら', 0],
  sale: ['「半額の週末」には、平日だけ出していたら', 0], yasuku: ['「公式のほうが、お安いようですが」に、貸切風呂とおそい出発を、公式だけにつけていたら', 0], feeup: ['手数料が上がった時に、公式を5％お得にしていたら', 0], kousiki: ['「サイトのほうが、安いんですけど」と言われた時、「公式と電話が、いちばんお得」に変えていたら', 0], rvsale: ['となりが「平日9,800円」を始めた時、値段を下げなかったら', 0], wagayado: ['自分の宿の名前で調べた時、「宿の値段」の列に、公式を出していたら', 0], trfull: ['長澤さんに「この手数料、もう、いりません」と言われた時、クーポンをやめていたら', 0],
  noshow: ['10人が来なかったあと、予約の時に、カードで払ってもらうことにしていたら', 0], overbook: ['同じ部屋に2組が来た時、となりの宿に頼んで、送っていたら', 0], shashin: ['「写真と、ちがいました」と言われた時、写真を全部とりかえていたら', 0], uso: ['泊まっていない人の星1つに、落ち着いて事実だけを返していたら', 0], donaru: ['2時間つづく声を、2人で聞いて、紙に書いていたら', 0], buzz: ['電話が鳴りやまない日に、受ける数を決めていたら', 0], wari: ['国の割引で来た人に、「次は、直接どうぞ」と伝えていたら', 0], oomisoka: ['大みそかを、常連さんに先に、いつもの値段で案内していたら', 0], obon: ['お盆の電話で、6畳を片づけて、使ってもらっていたら', 0],
  yameru: ['「今月で、やめさせてください」に、給料を上げて、考え直してもらっていたら', 0], nakanuke: ['「昼の5時間」の話が出た時、早番とおそ番に分けていたら', 0], wageup: ['最低賃金が上がる時に、給料と宿代を、いっしょに上げていたら', 0], itacho: ['板長の話に、「仕入れも、献立も、全部まかせる」と答えていたら', 1], naishi: ['板場の火が消えた時、派遣の人をたのんでいたら', 0], dashi: ['だしの時間と温度を、紙に書いておいたら', 0], kenka: ['板場と仲居さんがけんかした時、毎日5分、全員で話していたら', 0], yonaka: ['夜11時の皿洗いを見て、夕食を18時と19時だけにしていたら', 0], koshi: ['仲居さんが腰を痛めた時、布団は2人で持つと決めていたら', 1], preg: ['「ご報告が、あります」に、休みと、もどってくる日を、いっしょに決めていたら', 0], hikinuki: ['「時給1,700円」の求人が出た時、まかないを本気で作っていたら', 1], ryo: ['寮の部屋を、ちゃんと直していたら', 0], okami: ['休んでいない家族を見て、休館日を1日ふやしていたら', 0],
  boiler: ['お湯が出なくなった時、部品をさがして直していたら', 0], pump: ['源泉が上がってこない時、正直に書いて、沸かし湯で開けていたら', 0], hourensou: ['お湯の検査のあと、すぐ止めて、全部のお客さんに知らせていたら', 0], amamori: ['雨もりの時に、屋根をちゃんと直していたら', 0], shoubou: ['消防に言われた所を、すぐに全部直していたら', 0], shokuchu: ['おなかをこわした人が出た時、すぐ保健所に知らせていたら', 0], toko: ['シーツの点を見つけた時、専門の人を呼んでいたら', 0], juyu: ['重油が高くなった時、夜中の浴そうにふたをしていたら', 0], kome: ['米が倍になった時、地元の農家と、1年ぶんを約束していたら', 0],
  taifu: ['台風の前の日の昼に決めて、全員に知らせていたら', 0], jishin1: ['遠い町の地震のあと、空いた部屋に、避難した人を受け入れていたら', 1], oojishin: ['大きな地震の注意が出た時、高い所までの道を、はり出していたら', 0], kazan: ['山のけむりの時、「いつもどおりの所」の地図を作っていたら', 0], kansen: ['だれも来ない春に、働く人を休ませて、給料を払っていたら', 0], hitotsu: ['ある国の団体のさそいを、ほかの国にも分けて売っていたら', 0], enyasu: ['円が安くなった時に、英語のページと前払いを、そろえていたら', 0], yumeguri: ['湯めぐりの札に、「うちは、開けます」と答えていたら', 0], rvclose: ['となりの宿がのれんをおろす時、お客さんを引き受けていたら', 0], bus: ['最後のバスがなくなる時、近くの宿4軒で、送りむかえの車を分け合っていたら', 0], hitoritel: ['「1人でも、いいですか」に、「もちろんです」と答えていたら', 0], inutel: ['「犬も、家族なんです」に、「うちが、なってみます」と答えていたら', 0], kurumaisu: ['「母を、つれて行きたい」に、板をわたして、みんなで手伝っていたら', 0],
};
const ONLY0 = /^(salescall|leasehp|consul|reviewbuy|toushi|kaitai)$/;
const once = (at, ...L) => S => { if (S.m === at) for (const a of L) act(S, a, true); };
/* 型になる用意を、できる所からそろえて、そろったら決める */
const KN = { solo: S => act(S, ['pol', 'solo', 1], true), food2: S => act(S, ['pol', 'food', 2], true), eng: S => act(S, ['crs', 'eng'], true), kashi: S => eqAny(S, 'kashi'), barrier: S => eqAny(S, 'barrier'), repair: S => S.inn.wear >= 45 && act(S, ['eq', 'repair', S.cash > price4(S, 'repair') * 1.5 ? '' : 'loan'], true) };
const eqAny = (S, k) => { const c = price4(S, k); return S.cash > c * 2 ? act(S, ['eq', k, ''], true) : loanMax(S, 'setsu') >= c && act(S, ['eq', k, 'loan'], true); };
/* 変えてみる判断の一覧 */
export function plans(S0) {
  const { cfg, log } = S0, L = [], H = S0.hist, P = S0.pol, N0 = S0.mk, add = (g, t, c, o) => L.push({ g, t, c, o }), did = (k, v) => log.some(([, a]) => a[0] === 'pol' && a[1] === k && (v === undefined || a[2] === v)), setAll = (k, v) => ({ init: S => { act(S, ['pol', k, v], true); }, skip: a => a[0] === 'pol' && a[1] === k }), mst = k => { const m = {}; let v = { ota: 1, dai: D.SIZES[cfg.size].rooms >= 15 ? 1 : 0 }[k] || 0, at = 0; for (const [q, a] of log) if (a[0] === 'pol' && a[1] === k) { m[v] = (m[v] || 0) + q - at; at = q; v = a[2]; } m[v] = (m[v] || 0) + S0.m - at; return m; };
  // はじめに決めたこと
  for (const l in D.LOCS) if (l !== cfg.loc && (l !== 'umi' || N0.sea)) add('loc', `「${D.LOCS[l].n}」の宿を、引きついでいたら`, { loc: l });
  { const Z = ['s', 'm', 'l', 'x'], i = Z.indexOf(cfg.size); if (i > 0) add('size', `ひとまわり小さい、${D.SIZES[Z[i - 1]].n}の宿を引きついでいたら`, { size: Z[i - 1] }); if (i < 3) add('size', `ひとまわり大きい、${D.SIZES[Z[i + 1]].n}の宿を引きついでいたら`, { size: Z[i + 1] }); }
  // 銀行
  { const q = log.find(([, a]) => a[0] === 'resche' || (a[0] === 'ev' && a[1] === 'fuutou' && a[2] === 0)); if (!q || q[0] > 2) add('resche', '引きついだ月に、銀行に元金を1年待ってもらっていたら', null, { each: once(0, ['resche']), skip: a => a[0] === 'resche' }); }
  // 宿の名前と、トリニアス
  if (cfg.nv) {
    const N = nameOf(cfg.name, N0), t = N0.short || '', w = N0.on ? '温泉 ' : '', core = N.core && [...N.core].length <= 7 ? N.core : 'まつかぜ', ok = x => [...x].length <= NMAX && x !== cfg.name && !nameOf(x, N0).ng.length, to = [`${t}${w}旅館 ${core}`, `${t}${w.trim()}旅館${core}`, `${t}の宿 ${core}`].find(ok);
    if (to && !N.pl && !N.ad) add('name', `宿の名前を、「${to}」にしていたら`, { name: to });
    if (N.ad) { const c = N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join('').trim(); if (c && ok(c)) add('name', `宿の名前から「${N.seg.filter(s => s[1] === 'a').map(s => s[0]).join('」「')}」を外して、「${c}」にしていたら`, { name: c }); }
    const q = log.find(([, a]) => a[0] === 'ms' && a[1] === 'meo' && a[2]?.v?.tr); if (!q || q[0] > 3) add('do_meo', q ? `${kigen(q[0])}にたのんだ「${D.TR.ms.meo.p}」を、引きついだ月からたのんでいたら` : '引きついだ月から、トリニアスの長澤さんに、地図の対策をたのんでいたら', null, { each: S => { if (S.m === 0) act(S, ['ms', 'meo', { mode: 3, v: trin('meo') }], true); }, skip: a => a[0] === 'ms' && a[1] === 'meo' && !a[2]?.v?.tr });
  }
  // 予約の道
  { const o = mst('ota'), b = mst('boost'), q = mst('stock'), g = mst('best'), d = mst('dai'), k = mst('kai');
    if ((o[2] || 0) > 5) add('ota', '予約サイトの、クーポンとセールに出なかったら', null, setAll('ota', 1)); if ((o[0] || 0) > 5) add('ota', '予約サイトに、ふつうにのせつづけていたら', null, setAll('ota', 1)); if (!o[2]) add('ota', '予約サイトの、クーポンとセールにも出ていたら', null, setAll('ota', 2));
    if ((b[1] || 0) + (b[2] || 0) > 5) add('boost', '予約サイトの上乗せを、はらわなかったら', null, setAll('boost', 0)); if ((q[1] || 0) + (q[2] || 0) < S0.m * .5) { add('stock', '土曜の部屋を、予約サイトには半分だけ出していたら', null, setAll('stock', 1)); add('stock', '土曜の部屋を、全部自分で売っていたら', null, setAll('stock', 2)); }
    if ((g[1] || 0) + (g[2] || 0) < S0.m * .7) { add('best', '公式だけの5％の得を、はじめからつけていたら', null, setAll('best', 1)); add('best', '公式は10％お得、貸切風呂つき、にしていたら', null, setAll('best', 2)); }
    if (d[1] || d[2]) add('dai', '旅行会社に、部屋をあずけなかったら', null, setAll('dai', 0)); if (!d[2]) add('dai', '旅行会社に、部屋をたくさんあずけていたら', null, setAll('dai', 2)); if ((k[1] || 0) + (k[2] || 0) < S0.m * .5) add('kai', '海外の予約サイトに、はじめからのせていたら', null, setAll('kai', 1)); }
  // 値段と、あけ方
  { const pr = k => ({ init: S => { S.pol.fee = R100(S.pol.fee * k); }, map: a => a[0] === 'pol' && a[1] === 'fee' ? ['pol', 'fee', R100(a[2] * k)] : a }); add('price', '宿の値段を、1割上げていたら', null, pr(1.1)); add('price', '宿の値段を、2割上げていたら', null, pr(1.2)); add('price', '宿の値段を、1割下げていたら', null, pr(.9)); }
  if (!did('week', 1) && !did('week', 2)) add('week', '平日は安く、土曜は高く、値段を変えていたら', null, setAll('week', 1));
  if (P.close < 1) add('close', '週に1日、休館日を作っていたら', null, setAll('close', 1)); if (P.close < 2) add('close', '週に2日、休館日を作っていたら', null, setAll('close', 2)); if (P.close > 1) add('close', '休館日を、週に1日だけにしていたら', null, setAll('close', 1));
  if (!P.shift) add('shift', '中抜けをやめて、早番とおそ番に分けていたら', null, setAll('shift', 1)); if (!P.din) add('din', '夕食を、18時と19時だけにしていたら', null, setAll('din', 1)); if (!P.solo) add('solo', 'はじめから、ひとり旅の人を受けていたら', null, setAll('solo', 1)); if (!P.mae) add('mae', '予約の時に、カードで払ってもらっていたら', null, setAll('mae', 1)); if (!P.meet) add('meet', '毎月、働く人1人ずつと話していたら', null, setAll('meet', 1));
  if (P.food < 2) add('food', '料理の材料に、いい物を使っていたら', null, setAll('food', 2)); if (P.food > 1) add('food', '料理の材料を、ふつうの物にしていたら', null, setAll('food', 1)); if (!P.higa && N0.on) add('higa', '平日の昼に、日帰りのお湯を開けていたら', null, setAll('higa', 1));
  if (P.meal === 'heya') add('meal', '食事処を作って、部屋に運ぶのをやめていたら', null, { each: S => { if (S.m < 7 || S.pol.meal === 'dokoro') return; if (!can(S, 'shokuji')) eqAny(S, 'shokuji'); act(S, ['pol', 'meal', 'dokoro'], true); }, skip: a => a[0] === 'pol' && a[1] === 'meal' }); if (P.meal === 'heya') add('meal', '夕食をやめて、朝ごはんだけの宿にしていたら', null, setAll('meal', 'asa'));
  // どんな人の宿か
  for (const k in D.KATA) { if (k === P.kata || k === 'roten') continue; const q = log.find(([, a]) => a[0] === 'pol' && a[1] === 'kata' && a[2] === k); if (q && q[0] < 14) continue; add('kata', `1年目のうちに、「${D.KATA[k].s}」になると決めていたら`, null, { skip: a => a[0] === 'pol' && a[1] === 'kata', each: S => { if (S.m < 5 || S.m > 40 || S.pol.kata === k) return; for (const n of D.KATA[k].need) if (!can(S, n)) KN[n]?.(S); act(S, ['pol', 'kata', k], true); } }); }
  if (P.kata) { const q = log.find(([, a]) => a[0] === 'pol' && a[1] === 'kata' && a[2]); if (q) add('kata', '「だれでも」の宿のままだったら', null, { skip: a => a[0] === 'pol' && a[1] === 'kata' }); }
  // 自分のページと、予約のしくみ
  { const h = has(log, 'hp'), e = log.find(([, a]) => a[0] === 'eq' && a[1] === 'engine'); if (!h || h[0] > 6 || !e || e[0] > 10) add('do_hp', 'ホームページと予約のしくみを、はじめの年に作っていたら', null, { skip: a => (a[0] === 'ms' && a[1] === 'hp') || (a[0] === 'eq' && a[1] === 'engine'), each: S => { if (S.m === 1) act(S, ['ms', 'hp', { mode: 1, redo: 1 }], true); if (S.m > 2 && S.m < 30 && !can(S, 'engine') && S.lv.hp > 24) act(S, ['eq', 'engine', ''], true); } }); }
  // やらなかった・始めるのがおそかった集客
  for (const [k, at] of [['review', 0], ['meo', 0], ['line', 1], ['dm', 2], ['sns', 3], ['shokai', 3]]) { const h = has(log, k); if (h && h[0] <= at + 3) continue; add('do_' + k, `「${D.MEAS[k].n}」を、${at ? `${at + 1}か月目` : '引きついだ月'}から続けていたら`, null, { each: S => { if (S.m === at) act(S, ['ms', k, { mode: 1 }], true); if (S.m === at + 8 && D.MEAS[k].staff && crew(S).length > 2 && S.pol.ms[k]?.mode === 1) act(S, ['ms', k, { mode: 2 }], true); }, skip: a => a[0] === 'ms' && a[1] === k && !a[2]?.mode }); }
  { const a = has(log, 'llmo'); if (!a || a[0] > 26) add('do_llmo', `「${D.MEAS.llmo.n}」を、2年目から続けていたら`, null, { each: S => { if (S.m === 6 && S.lv.hp < 24 && !S.flags.hpNew) act(S, ['ms', 'hp', { mode: 1, redo: 1 }], true); if (S.m >= 12 && S.lv.hp > 3 && !S.pol.ms.llmo?.mode && S.own.hp > 45) act(S, ['ms', 'llmo', { mode: 1 }], true); } }); }
  // 道具と工事
  const bg = (g, k, at, how, t) => { if (!log.some(([m, a]) => a[0] === 'eq' && a[1] === k && m <= at + 8)) add(g, t, null, { each: S => { if (S.m >= at && S.m < at + 14 && !S.inn.gear[k]) how === 'lease' ? act(S, ['eq', k, 'lease'], true) : eqAny(S, k); } }); };
  bg('boiler', 'boiler', 3, 'lease', 'はじめの年に、むだの少ないボイラーを、リースで入れていたら'); bg('pms', 'pms', 3, '', 'はじめの年に、「宿の台帳ソフト」を入れていたら'); bg('kashi', 'kashi', 8, '', '2年目までに、貸切風呂を作っていたら'); bg('dorm', 'dorm', 8, '', '2年目までに、寮の部屋を直していたら');
  if (!log.some(([m, a]) => a[0] === 'eq' && a[1] === 'renew' && m < 30)) add('renew', '3年目までに、お金を借りて、部屋を直していたら', null, { each: S => { if (S.m >= 14 && S.m < 36 && !S.inn.lv && !S.koji.length) act(S, ['eq', 'renew', loanMax(S, 'setsu') >= price4(S, 'renew') ? 'loan' : ''], true); } });
  if (cfg.size !== 's' && !log.some(([, a]) => a[0] === 'less')) add('less', 'はじめの年に、売る部屋を3つへらしていたら', null, { each: once(1, ['less', 3]) });
  // 人
  const pull = (k, t) => add('hito', t, null, { each: S => { if (S.cash < 3e5) return; const c = capacity(S), W = S.inn.rooms; if (S.pol.hire[k] === 'off' && c.cap[1] < W * .8 && c.why[1] === k) { act(S, ['hire', k, 'site'], true); act(S, ['offer', k, R1000(wageNow(S, k) * 1.05)], true); } const x = S.cand.find(x => x.role === k && !x.fee); if (x) act(S, ['take', x.id, 10000], true); } }), ov = H.reduce((a, h) => a + h.ov, 0), nR = H.reduce((a, h) => a + h.nR, 0);
  const al = H.reduce((a, h) => a + h.open * (h.inn.rooms - h.inn.brk), 0), lk = al - H.reduce((a, h) => a + h.capN, 0); if (ov > nR * .02 || lk > al * .12) { pull('naka', '仲居さんを、足りなくなる前にさがしていたら'); pull('uke', 'そうじの人を、足りなくなる前にさがしていたら'); } if (H.reduce((a, h) => a + h.shi, 0) > nR * .04) pull('ita', '板場の人を、足りなくなる前にさがしていたら');
  if (!log.some(([, a]) => a[0] === 'up')) add('up', '1年に1回、全員の給料を3％ずつ上げていたら', null, { each: S => { if (S.m && month(S.m) === 9) act(S, ['up', 3], true); } });
  // たのんだ業者・買ったもの・借りたお金・出来事の、もう一方の答え
  const seen = {}; for (const [m, a] of log) {
    if (a[0] === 'ms' && a[2]?.mode === 3 && !a[2].v?.tr && !seen[a[1] + a[2].v?.name]) { seen[a[1] + a[2].v?.name] = 1; const id = a[1], M = D.MEAS[id]; add('v_' + id, `${kigen(m)}に、「${M.n}」を${a[2].v?.name || '業者'}にたのまず、自分でやっていたら`, null, { skip: b => b === a, each: S => { if (S.m === m && !M.ad) act(S, ['ms', id, { mode: 1, redo: a[2].redo }], true); } }); }
    if (a[0] === 'ms' && a[2]?.mode && (D.MEAS[a[1]].ad || D.MEAS[a[1]].plans) && !seen['ad' + a[1]]) { seen['ad' + a[1]] = 1; add('ad_' + a[1], `「${D.MEAS[a[1]].n}」に、お金を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'eq' && !seen['e' + a[1]] && ((D.EQUIP[a[1]].cost || 0) >= 1e6 || /renew|rot|bed|taishin/.test(a[1]))) { seen['e' + a[1]] = 1; add('eq_' + a[1], `${kigen(m)}の「${D.EQUIP[a[1]].n}」を${a[2] === 'lease' ? 'リースで入れず' : 'やめて'}、お金を残していたら`, null, { skip: b => b[0] === 'eq' && b[1] === a[1] }); }
    if (a[0] === 'loan' && a[1] === 'biz' && !seen.biz) { seen.biz = 1; add('biz', '年14.8％のビジネスローンを、借りなかったら', null, { skip: b => b[0] === 'loan' && b[1] === 'biz' }); }
    if (a[0] === 'ev' && ALT[a[1]] && !seen['v' + a[1] + m]) { seen['v' + a[1] + m] = 1; const [t, k] = ALT[a[1]]; if (a[2] === k || !EVENTS[a[1]] || (ONLY0.test(a[1]) && a[2] !== 0)) continue; add('ev_' + a[1], `${kigen(m)}、${t}`, null, { map: b => b === a ? ['ev', a[1], k] : b }); }
  }
  // 体力
  if (H.some(h => h.hp < 25)) add('rest', '体力が40を切るたびに、自分でやる集客を1つへらして、休みを取っていたら', null, { each: S => { if (S.own.hp < 40) { act(S, ['rest'], true); const k = Object.keys(S.pol.ms).filter(k => S.pol.ms[k].mode === 1 && D.MEAS[k].self > 1).sort((a, b) => D.MEAS[b].self - D.MEAS[a].self)[0]; if (k) act(S, ['ms', k, { mode: D.MEAS[k].staff && crew(S).length ? 2 : 0 }], true); } } });
  return L;
}
/* 1つずつ計算して、いちばん効いたものを出す */
function* work(S0, row, pref, max) {
  const { cfg, log } = S0, ended = S0.over.why === 'end', out = {}, near = {}, L = plans(S0), n0 = nw(S0), o0 = oy(S0), val = (S, x) => ({ end: S.over.why === 'end', m: S.m, why: S.over.why, cash: S.cash, nw: nw(S), oy: oy(S), ys: yearSales(S), reg: S.reg.c, fee: S.hist.reduce((a, h) => a + h.fees, 0), x });
  for (const x of L) { let S; try { S = yield* runG(x.c ? { ...cfg, ...x.c } : cfg, row, pref, log, x.o || {}); } catch (e) { if (globalThis.WHATIF_STRICT) throw new Error(x.g + ' ' + x.t + ' ' + e.stack); continue; }
    const e = S.over.why === 'end', iv = S0.inn.inv || 0; if (ended && iv > 5e6 && (S.inn.inv || 0) < iv * .85 * S.inn.rooms / S0.inn.rooms && !/^(eq_|renew|loc|size)/.test(x.g)) { yield L.length; continue; }   // 工事が消えただけの「得」は、くらべない
    const g = ended ? (e && nw(S) > n0 ? (nw(S) - n0 + 3 * (oy(S) - o0)) / 1e4 : -9999) : (e ? 120 - S0.m + 40 + S.cash / 1e7 : S.m - S0.m); if (g > (ended ? 300 : 2) && (!out[x.g] || out[x.g].g < g)) out[x.g] = { t: x.t, g, ...val(S, x) };
    if (!ended && x.g !== 'loc' && x.g !== 'size') { const q = S.m - S0.m + clamp((nw(S) - n0) / 2e7, -.9, .9) + (e ? 200 : 0); if (q > .04 && !(near[x.g]?.q >= q)) near[x.g] = { t: x.t, q, x }; } yield L.length; }
  const A = Object.values(out).sort((a, b) => b.g - a.g), r = A.slice(0, max); r.tried = L.length; r.better = A.length;
  // 効いたものを、ぜんぶ合わせていたら
  const mix = function* (xs) { const os = xs.map(x => x.o || {}), o = { init: S => os.forEach(o => o.init?.(S)), skip: (a, S) => os.some(o => o.skip?.(a, S)), map: (a, S) => os.reduce((b, o) => o.map ? o.map(b, S) : b, a), each: S => os.forEach(o => o.each?.(S)) }; try { const v = val(yield* runG({ ...cfg, ...Object.assign({}, ...xs.map(x => x.c || {})) }, row, pref, log, o)); delete v.x; return v; } catch (e) { if (globalThis.WHATIF_STRICT) throw e; return null; } };
  if (r.length > 1) { const v = yield* mix(r.map(a => a.x)); if (v) r.all = { n: r.length, ...v }; }
  // 1つでは足りなかった時：少しでも効いたものを、4つまで合わせていたら
  else if (!ended) { const Z = Object.values(near).sort((a, b) => b.q - a.q); let b = null; for (const n of [3, 4]) { if (Z.length < n) break; const P = Z.slice(0, n), v = yield* mix(P.map(z => z.x)); if (v && (v.end || v.m - S0.m > 2) && (!b || (v.end && !b.end) || v.m > b.m + 1)) b = { ts: P.map(z => z.t), ...v }; } if (b) r.set = b; }
  r.forEach(a => delete a.x); return r;
}
export function whatif(S0, row, pref, max = 3) { const g = work(S0, row, pref, max); let v; while (!(v = g.next()).done); return v.value; }
export async function whatifA(S0, row, pref, tick, max = 3) { const g = work(S0, row, pref, max); let v, i = 0, n = 0, t = performance.now(); while (!(v = g.next()).done) { if (v.value) { i++; n = v.value; } if (performance.now() - t > 14) { if (tick?.(i, n) === false) return null; await new Promise(r => setTimeout(r)); t = performance.now(); } } return v.value; }
