// 「もし、あの時、こうしていたら」：遊んだ記録を、同じ運のまま、1つだけ変えて、はじめから計算し直す（終わりの画面で使う）
import * as D from './data.js'; import { act, step, newGame, eqOK, price4, loanMax, loanSum, yearSales, trin, work, oldFee, fixedCost, canResche, canRent, dueOf, R100, clamp } from './engine.js'; import { EVENTS } from './events.js'; import { nameOf } from './namae.js'; import { iki } from './mihon.js'; import { plain } from './advise.js';
export const nw = S => S.cash - loanSum(S), oy = S => S.hist.slice(-12).reduce((a, h) => a + h.oper, 0);
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export const kigen = m => m < 1 ? '引きついだ月' : `引きついでから${ym(m)}後`;
/* ── 1回ぶんのやり直し ──
   o = { init(S) はじめに, skip(記録,S) しなかったことにする, map(記録,S) べつの手にかえる, each(S) 毎月, from 変わりはじめる月 } */
const BUD = 1.08e6, C = S => 250 + S.mem.length, MO = D.MONTHS;                       // 計算の重さは「月×（250＋会員）」で数える。合計がこの数になったら、新しくは始めない（どのPCでも、同じ答えになる）
const at = (log, m) => { let i = 0; while (i < log.length && log[i][0] < m) i++; return i; };
const snap = S => ({ m: S.m, h: S.hist.slice(), j: JSON.stringify({ ...S, hist: 0, last: 0, log: 0 }) });
const thaw = p => { const S = JSON.parse(p.j); S.hist = p.h.slice(); S.log = []; const l = S.hist.length - 1; if (l >= 0) S.last = S.hist[l] = { ...S.hist[l] }; else S.last = null; return S; };
function runner(cfg, row, pref, log, o = {}, sn, ans, seen) { const S = sn ? thaw(sn) : newGame(cfg, row, pref); if (!sn) o.init?.(S); return { S, o, log, i: sn ? at(log, sn.m) : 0, W: [], want: {}, ans, seen, u: 0 }; }
const roleOf = id => (/^[a-z]\d+(sen|uke|gyo)/.exec(id) || [])[1];
/* お金が足りずに断られた物は、できる月に、もう一度たのむ */
const again = (S, a) => {
  const [t, id, how] = a; if (t !== 'eq') return act(S, a, true);
  if (eqOK(S, id)) return eqOK(S, id) !== 'koji'; if (act(S, ['eq', id, how], true)) return true; if (how === 'lease') return false; const c = price4(S, id); return S.cash > c * 1.25 ? act(S, ['eq', id, ''], true) : loanMax(S, 'setsu') >= c && act(S, ['eq', id, 'loan'], true);
};
const poor = (S, [t, x, y]) => t === 'eq' ? /^(|koji)$/.test(eqOK(S, x) || '') : t === 'crs' ? !S.own.u[x] && !S.proj.some(p => p.k === x) : t === 'st' ? y && !S.pol.st[x] : t === 'ms' ? x === 'hp' && y.mode === 3 && !S.flags.hpNew : t === 'pol' && x === 'kata' && y && S.pol.kata !== y && S.cash < D.KATA[y].cost;
/* その月にたのむはずだった人がいなければ、同じ役の人をさがして、来てもらう */
function hireBack(R, S) { for (const k in R.want) if (R.want[k] > 0) { const x = S.cand.filter(c => c.role === k).sort((a, b) => b.skill - a.skill)[0], n = S.staff.length; if (x) { act(S, ['take', x.id, 0], true); if (S.staff.length > n) { R.want[k]--; continue; } } if (S.pol.hire[k] === 'off') act(S, ['hire', k, S.cash > 6e5 ? 'site' : 'hello'], true); } }
function month(R) {
  const { S, log, o } = R; R.u += C(S);
  while (R.i < log.length && log[R.i][0] <= S.m) {
    const a = log[R.i++][1]; if (o.skip && o.skip(a, S)) continue; const b = o.map ? o.map(a, S) : a; if (!b || act(S, b, true)) continue;
    if (b[0] === 'take') { const k = roleOf(b[1]); if (k) R.want[k] = (R.want[k] || 0) + 1; } else if (poor(S, b)) R.W.push([S.m, b]);
  }
  for (let j = R.W.length - 1; j >= 0; j--) if (R.W[j][0] < S.m && (again(S, R.W[j][1]) || S.m - R.W[j][0] > 60)) R.W.splice(j, 1);
  if (R.ans) { hireBack(R, S); for (const e of [...S.ev]) if (!e.sel && R.ans[e.id] != null && !R.seen.has(e.id + S.m)) { let b = ['ev', e.id, R.ans[e.id]]; if (o.map) b = o.map(b, S); act(S, b, true); } }   // 遊んだ時には出なかった出来事には、同じ出来事で、べつの日にえらんだ答えを使う
  o.each?.(S); if (R.auto != null && S.m >= R.auto) plain(S); step(S);                    // 閉店した月から先は、記録がないので、ふつうの手入れ（人をさがす・体を休める・直す・出来事に答える）をつづける
}
export function* runG(cfg, row, pref, log, o = {}) { const R = runner(cfg, row, pref, log, o); while (!R.S.over) { month(R); yield 0; } return R.S; }
export function run(cfg, row, pref, log, o) { const g = runG(cfg, row, pref, log, o); let v; while (!(v = g.next()).done); return v.value; }
/* はじめに、遊んだとおりにやり直して、とちゅうの写しと、出来事の答えを集める */
function* base(S0, row, pref) {
  const evs = [], seen = new Set(), sn = [], ans = {}, R = runner(S0.cfg, row, pref, S0.log, { map: (a, S) => { if (a[0] === 'ev') { const e = S.ev.find(e => e.id === a[1] && !e.sel), E = EVENTS[a[1]]; if (e && E) { const n = E.c(S, e).length, b = typeof E.best === 'function' ? E.best(S, e) : E.best ?? 0; evs.push({ id: a[1], m: S.m, y: Math.min(a[2], n - 1), b: Math.min(b, n - 1) }); ans[a[1]] = a[2]; } } return a; } }), P0 = { ...R.S.pol }, S1 = { due: !!dueOf(R.S), rs: canResche(R.S), staff: R.S.staff.map(s => ({ id: s.id, role: s.role, skill: s.skill })) };
  while (!R.S.over && R.S.m < S0.m) { if (R.S.m && R.S.m % 12 === 0) sn.push(snap(R.S)); for (const e of R.S.ev) seen.add(e.id + R.S.m); month(R); yield 0; }
  return { S: R.S, P0, S1, evs, seen, sn, ans, u: R.u };
}

/* ── 出来事の、もう一方の答え ── */
export const ALT = {
  kigen: '引きつぎのお金の封筒が来た時、12回に分けてもらっていたら', okosuna: '「寝ている子は、起こすな」に、「うちは、起こします」と答えていたら', kyuryo: '給料日のひとことに、「だから、電話をかけよう」と答えていたら', kazoku: '家の通帳の話が出た夜、帳簿をテーブルに広げて、見せていたら', kinen: '1年目の写真を、うつっていない人たちにも、送っていたら', zennin: '1月4日の朝、マシンを止めて、全員で体操をしていたら', meisai: '年末のテレビの前に、来ていない人へ、こちらから手紙を書いていたら', kado: 'カードの期限が切れた人に、1人ずつ電話していたら', yametai: '「やめたいんですが」の電話で、「どこが、合いませんでしたか」と聞いていたら', hoshi1: '★1つの口コミのあと、スマホで1分でやめられるようにしていたら', kuro1: '安い店のチラシを見た時、「値段では、くらべません」と、みんなに話していたら', lease: 'マシンの契約が終わる時、もう一度リースにして、使いつづけていたら', oya: '大家さんの値上げの話に、「かべに、看板を出させてください」と答えていたら', hagaki: '5年目に、やめた人たちへ、1枚ずつ、手ではがきを書いていたら',
  h_kyujin: '受付の人が見つからなかった時、会員さんに「だれか、いませんか」と聞いていたら', h_jimu: '事務の仕事とまちがえて来た人に、「じつは、事務も、こまっていて」と話していたら', h_itaku: '給料のいらない先生に、「うちで、教えてください」と言っていたら', h_saitei: '時給の線が上がった時、長くいる人の分も、上に重ねていたら', h_sasoi: '先生が大きな会社にさそわれた時、休みと、勉強のお金をふやしていたら', h_kaeri: 'もどってきた先生に、壁の名札を、指さしていたら', h_hanaya: '先生の新しい店が開いた日、花を持って行っていたら', h_modoru: '店をしめた先生に、「うちの朝は、うるさいよ」と言っていたら', h_shinjin: '体験の人が、階段をおりられなくなった朝、2人で、あやまりの電話をかけていたら', h_chigau: '先生どうしで、週に30分、教えあっていたら', h_shikaku: '先生の試験のお金を、半分出していたら', h_ninki: '1人の先生に予約がかたよった時、はじめの3回は、先生をかえていたら', h_papa: '先生の半年のお休みに、「席は、あけておく」と答えていたら', h_tadaima: '受付の人の子どもに、「宿題の席」を作っていたら', h_teinen: 'やめどきを考えていた受付の人に、「教える係で、もう少しだけ」とたのんでいたら', h_yameru: '名札をはずした受付の人に、「まず、1週間、休んでください」と言っていたら', h_gyaku: '新しい人のほうが給料が高かった時、長くいる人に「教える手当」をつけていたら', h_rusuban: '「3日、来ないでください」と言われた時、ほんとうに3日、休んでいたら', h_gikkuri: '腰をいためた時、1週間、まかせて休んでいたら', h_koshi: '会員さんが腰をいためた時、すぐ止めて、病院について行っていたら', h_hoken: 'けがの時の保険に、店でまとめて入っていたら', h_aed: 'AEDを、月ばらいで借りていたら', h_ketsuatsu: '血圧の薬を飲んでいる人のために、昼に「ゆっくりの日」を作っていたら', h_akachan: 'おなかに赤ちゃんのいる会員さんに、お医者さんのOKが出てから、軽い表を作っていたら', h_mata: '帰る人に、「次は、いつ来ます？」と聞いていたら',
  a_sumaho: 'マシンの上でスマホを見ている人に、「あと、何回ですか？」と聞いていたら', a_getsuyo: '月曜のベンチ台の列に、2人1組の交代を、すすめていたら', a_gonda1: '教えたがりの権田さんに、「案内係」の名札をわたしていたら', a_doshin: '重りを落とす音がした時、「そっと置けたら、拍手」の週にしていたら', a_ase: 'ふく紙とスプレーを、マシンごとに置いていたら', a_nioi: 'においの話を、本人と、2人だけの所でしていたら', a_kashi: '会員証を借りて来た人を、体験にさそっていたら', a_koekake: '帰る時間を聞かれてこまっている人がいた時、その日のうちに、相手と話していたら', a_tonari: '来なくなった「赤いタオルの人」に、となりの人のカードを、とどけていたら', a_kengaku: '10回目の見学の人に、「1つだけ、さわってみます？」と言っていたら', a_mikoshi: 'お祭りのおみこしを、会員さん10人で、かつぎに行っていたら', a_ichigatsu: '1月に入った人の「週に3回」を、「週に1回」に直してもらっていたら', a_nigatsu: '2月、もどってきた人に、「おかえり」のはんこを押していたら', a_ame: '6月、雨の日のスタンプを、2つにしていたら', a_natsu: '「夏までに、間に合いますか」に、正直に答えていたら', a_obon: 'お盆に、「親子の日」をひらいていたら', a_undokai: '運動会の前に、0円の「走り方の日」をひらいていたら', a_kenshin: '健康診断の前だけ来る人たちに、「次の日も、来てください」と言っていたら', a_haya1: '閉める8分前に来た人に、「8分の人へ」の紙をわたしていたら', a_haya3: '会社の7人のために、火曜の夜を、あけておいたら', a_oka2: '大河原さんの大会に、横断幕を持って、みんなで行っていたら',
  s_denki: '電気の契約の中身を、3社ぶん、くらべていたら', s_vat: '消費税のために、税金だけの通帳を作っていたら', s_futsuka: '給料日の2日の間があいた時、会費の日を、2日早くしていたら', s_hojo: '国の補助金の紙を、自分で書いていたら', s_ochinai: '会費が落ちていない人に、1人の時に、そっと言っていたら', s_yameta: 'やめたはずの人に、その日のうちに、全部返していたら', s_course: '1対1のコースで迷っている人に、「家で、ひと晩考えてください」と言っていたら', s_yomu: '入会の時、大事な3つを、声に出して読んでいたら', s_chirashi: 'チラシのいちばん大きな字を、「さぼった人、歓迎」にしていたら', s_atesaki: 'アドレスを見せてしまった夜、すぐに、おわびしていたら', s_bank1: '信用金庫の人に、赤い所も、全部見せていたら', s_matte: '信用金庫の窓口で、「1年、待ってください」と言っていたら', s_hoken: '店の保険を、3社ぶん、くらべていたら', s_aircon: 'エアコンがこわれた時、氷と扇風機で、朝と夜だけ開けていたら', s_run: '走る機械が止まった時、2台とも、すぐ直していたら', s_sento: '銭湯と、「走ってから、つかる券」を作っていたら', s_taifu: '台風の前に、窓と看板を、守っておいたら', s_jishin: '地震の朝、シャワーとトイレを、町に開けていたら', s_shita1: '下のラーメン屋さんのために、重い台を、柱のそばへ動かしていたら', s_otonari: '音の手紙が来た時、近所を、1軒ずつ回っていたら', s_amamori: '雨もりの時、すぐに大家さんに、来てもらっていたら', s_soko: '倉庫の天井に、大きな羽根をつけていたら', s_shacho1: '近くの会社と、社員の人の、まとめた契約をしていたら', s_tatekae: '建てかえの話が出た時、「もどれる約束を、紙にしましょう」と言っていたら', s_tabi: '旅行の人のために、1日だけの券を、作っていたら',
  n_heigyo: '地図の「閉業」の字を、その夜のうちに、自分で直していたら', n_shashin: '地図の1枚目の写真を、フジさんに、かわってもらっていたら', n_taikai: '「退会」と調べる人のために、「やめ方」のページを作っていたら', n_aiuso: '「プールがある」というAIのまちがいを見て、「ない物」の一覧を、のせていたら', n_kako1: '7年前の★1つを読んだ日から、入口で、全員にあいさつをしていたら', n_konai: '体験で、先に2,200円もらい、来たら返すことにしていたら', n_denwa: 'ネットで、体験を予約できるようにしていたら', n_reviewbuy: '「★5を、30件」の話を、断っていたら', n_fakeout: '口コミが消えた朝、入口に、本当のことを書いて貼っていたら', n_salescall: '営業の電話のあと、会員さんの電話と、番号を分けていたら', n_leasehp: '7年やめられないホームページの契約に、サインしていなかったら', n_30nin: '「30日で30人」のお金の代わりに、はじめの4週間を、手あつくしていたら', n_jissen: '「人気のジム、10選」に、9万円をはらっていなかったら', n_mekiki: '「マケスク」を、毎週1つずつ読んでいたら', n_rvmap: '口コミを、1人ずつ、名前を呼んで、たのんでいたら', trstop: '長澤さんに言われた時、「はじめの3か月」の手あてを、ふやしていたら',
  b1: '0107番の札を見つけた日、すぐに電話をかけていたら',
  two1: S => S.two ? '2つ目の店を出さずに、いまの店の、床とマシンを新しくしていたら' : '「2つ目の店を」と言われた時、いまの店の、床とマシンを新しくしていたら',
  two2: (S, e) => e.b === 1 ? '2つ目の店を、1年でたたんで、1つの店にもどしていたら' : '2つ目の店を、1年でやめずに、つづけていたら',
};

/* ── 変えてみる判断 ── [{ g:組, w:大事さ, t:文, c:はじめの上書き, o:やり直し方 }] */
const pol = (k, v) => a => a[0] === 'pol' && a[1] === k && (v == null || v(a[2]));
const setAll = (k, v, low) => ({ init: S => act(S, ['pol', k, v], true), skip: pol(k, low ? x => x <= v : null) });
const once = (m, f) => ({ from: m, each: S => { if (S.m === m) f(S); } });
const NEEDP = { ban2: ['ban', 2], clean: ['sou', 1], cls: ['cls', 1], asa: ['open', 3] };
/* 店の型にいる物を、お金と相談しながらそろえて、決める */
function toKata(k) {
  const K = D.KATA[k], eqs = { rack: ['rack'], kids: ['studio', 'kids'], pila: ['studio', 'pila'], kobeya: ['kobeya'], cam: ['cam'], open24: ['kagi'] }, ps = K.need.filter(n => NEEDP[n]);
  return { skip: a => a[0] === 'pol' && (a[1] === 'kata' || ps.some(n => NEEDP[n][0] === a[1])), each: S => {
    if (S.pol.kata === k || S.m < 3) return; const room = fixedCost(S) * .5; if (S.cash < K.cost + room) return; for (const n of ps) if (S.pol[NEEDP[n][0]] < NEEDP[n][1]) act(S, ['pol', ...NEEDP[n]], true);
    for (const n of K.need) for (const id of eqs[n] || []) if (!S.gym.gear[id] && !eqOK(S, id) && S.cash > price4(S, id) + K.cost + room) act(S, ['eq', id, ''], true);
    if (K.need.includes('open24') && S.gym.gear.kagi && S.pol.open !== 2) act(S, ['pol', 'open', 2], true); if (K.need.includes('hojin') && !S.pol.ms.hojin) act(S, ['ms', 'hojin', { mode: 1 }], true);
    if (act(S, ['pol', 'kata', k], true)) act(S, ['words', [K.w[0], 'gym', 'near']], true); } };
}
const EQT = { rack: '重い台を、ふやしていたら', run: '走る機械を、ふやしていたら', studio: '教室の部屋を、作っていたら', kobeya: '1対1の、小さな部屋を作っていたら', shower: 'シャワーを、直していたら', kiroku: '記録のタブレットを、入れていたら', gaikan: '外の顔を、きれいにしていたら', plant: 'いすと、机と、緑を、置いていたら', led: '明かりを、LEDにかえていたら', floor: '床を、はりかえていたら', cam: '見守りのカメラを、つけていたら' };
export function plans(S0, B = null) {
  const L = [], log = S0.log, H = S0.hist, n = H.length || 1, end = S0.over && S0.over.why === 'end', why = S0.over ? S0.over.why : '', cfg = S0.cfg, mk = S0.mk, P0 = B ? B.P0 : { camp: 1, tri: 1, ban: 0, koe: 0, quit: 0, lock: 0, open: 0, sou: 0, cls: 0, per: 0, man: 0, pause: 0, teiin: 0, liv: 0, meet: 0, nyu: 5500, kata: '', hiru: 0, u25: 0, kazoku: 0 }, S1 = B ? B.S1 : { due: true, rs: true, staff: [] };
  const add = (g, w, t, o, c) => { L.push({ g, w, t, o: o || {}, c }); }, sum = f => H.reduce((a, h) => a + (f(h) || 0), 0), avg = f => sum(f) / n, share = f => H.filter(f).length / n;
  const tl = k => { const q = [[0, P0[k]]]; for (const [m, a] of log) if (a[0] === 'pol' && a[1] === k) q.push([m, a[2]]); return q; }, main = k => { const q = tl(k), d = {}; q.forEach(([m, v], i) => { d[v] = (d[v] || 0) + Math.max(0, (q[i + 1] ? q[i + 1][0] : S0.m) - m); }); let b = P0[k], x = -1; for (const [, v] of q) if (d[v] > x) { x = d[v]; b = v; } return b; }, since = (k, v) => { const x = tl(k).find(z => z[1] >= v); return x ? x[0] : 999; }, late = (k, v) => since(k, v) > 2, has = (t, x) => log.some(([, a]) => a[0] === t && (x == null || a[1] === x)), first = (t, x) => { const z = log.find(([, a]) => a[0] === t && (x == null || a[1] === x)); return z ? z[0] : 999; }, W0 = 'はじめの月から、', cashMax = Math.max(S0.cash0 || 0, ...H.map(h => h.cash));
  // はじめの4週と、声かけ
  const ban = main('ban'), koe = main('koe');
  if (late('ban', 2)) add('ban', ban ? 78 : 100, W0 + '入会した人の、はじめの3回に、先生との予約をつけていたら', setAll('ban', 2, 1)); if (late('ban', 1)) add('ban', 70, W0 + '入会した人に、はじめの日の30分、使い方を教えていたら', setAll('ban', 1, 1)); if (late('ban', 3)) add('ban', ban >= 2 ? 40 : 62, W0 + '入会した人に、3か月、担当の先生をつけていたら', setAll('ban', 3));
  if (late('koe', 1)) add('koe', 94, W0 + '1週間来ない人に、その人あての一言を送っていたら', setAll('koe', 1, 1)); if (late('koe', 2)) add('koe', koe ? 48 : 80, W0 + '1か月来ない人にも、電話をかけていたら', setAll('koe', 2, 1)); if (has('pol', 'koe') && tl('koe').some(z => z[1] === 3)) add('koe', 64, 'ずっと来ていない人への手紙を、いっぺんに出さなかったら', { map: a => pol('koe', v => v === 3)(a) ? ['pol', 'koe', 2] : a, from: log.find(([, a]) => pol('koe', v => v === 3)(a))[0] });
  if (late('quit', 2)) add('quit', main('quit') ? 44 : 72, W0 + 'スマホで、1分でやめられるようにしていたら', setAll('quit', 2, 1)); if (late('quit', 1)) add('quit', 50, W0 + '電話でも、やめられるようにしていたら', setAll('quit', 1, 1)); if (late('pause', 1)) add('pause', 42, 'やめたい人に、「お休みもできます」と、伝えていたら', setAll('pause', 1));
  // 値段
  const pr = avg(h => h.pr), fee = k => ({ init: S => { S.pol.fee = R100(S.pol.fee * k); }, map: a => a[0] === 'pol' && a[1] === 'fee' ? ['pol', 'fee', R100(a[2] * k)] : a });
  if (pr < 1.12) add('fee', pr < 1.02 ? 86 : 46, '会費を、ずっと、1割高くしていたら', fee(1.1)); if (pr < 1.04) add('fee', pr < .95 ? 84 : 30, '会費を、ずっと、2割高くしていたら', fee(1.2)); if (pr > 1) add('fee', pr > 1.06 ? 82 : 28, '会費を、ずっと、1割安くしていたら', fee(.9));   // 「安すぎた」と言った店に「もっと安く」とは、すすめない
  if (tl('camp').some(z => z[1] > 0) && (main('camp') > 0 || since('camp', 1) < 999)) add('camp', main('camp') ? 76 : 34, '「0円」の割引を、ずっと、しなかったら', setAll('camp', 0)); if (main('lock') > 0) add('lock', 58, `「${['', '3か月', '半年', '1年'][main('lock')]}は、やめられない」という約束を、つけていなかったら`, setAll('lock', 0));
  const od = oldFee(S0); if (!has('feeall') && od.n > 5 && od.d / od.n > 200) add('feeall', 56, '前からの会員さんの会費も、年に1回、新しい額にそろえていたら', { from: 2, each: S => { if (S.m % 12 === 2) { const q = oldFee(S); if (q.n && q.d / q.n > 150) act(S, ['feeall'], true); } } });
  if (main('tri') !== 3) add('tri', 54, W0 + '体験の前に、30分、話を聞いていたら', setAll('tri', 3)); if (main('tri') !== 2) add('tri', 36, W0 + '先に2,200円もらって、来たら返す体験にしていたら', setAll('tri', 2)); if (main('tri') === 0) add('tri', 38, 'タダの体験を、していたら', setAll('tri', 1));
  // 教え方・開ける時間・きれいさ
  if (late('per', 2)) add('per', 83, W0 + '1対1で教えることに、力を入れていたら', setAll('per', 2, 1)); if (late('cls', 1)) add('cls', 52, 'みんなで動く教室を、週に3本、開いていたら', setAll('cls', 1, 1)); if (late('cls', 2)) add('cls', main('cls') ? 34 : 30, main('cls') ? '教室を、週に8本に、ふやしていたら' : 'みんなで動く教室を、週に8本、開いていたら', setAll('cls', 2, 1)); if (main('cls') > 1) add('cls', 33, '教室を、週に3本までに、していたら', { map: a => pol('cls')(a) && a[2] > 1 ? ['pol', 'cls', 1] : a });
  const op = main('open'); if (op !== 1) add('open', 47, op === 2 ? '夜は閉めて、7時から23時に、開けていたら' : '朝7時から、夜11時まで、開けていたら', setAll('open', 1)); if (op !== 3) add('open', 41, '朝7時に開けて、夜7時に閉めていたら', setAll('open', 3)); if (op !== 0) add('open', 32, 'ずっと、10時から21時のまま、開けていたら', setAll('open', 0));
  if (op !== 2 && cashMax > 25e5) add('open', 31, '夜は、鍵で入れる、24時間の店にしていたら', { skip: pol('open'), each: S => { if (S.m < 3 || S.pol.open === 2) return; if (!S.gym.gear.kagi) { if (!eqOK(S, 'kagi') && S.cash > price4(S, 'kagi') + fixedCost(S) * .5) act(S, ['eq', 'kagi', ''], true); } else act(S, ['pol', 'open', 2], true); } });
  if (late('sou', 1)) add('sou', 51, W0 + '毎日、朝と夜に、そうじをしていたら', setAll('sou', 1, 1)); if (late('sou', 2)) add('sou', 27, W0 + '2時間ごとに、店を見て回って、ふいていたら', setAll('sou', 2)); if (late('man', 2)) add('man', 37, '重りを、もどさない人に、「手伝いますね」と、声をかけていたら', setAll('man', 2, 1));
  const cr = H.filter(h => h.cr && Math.max(...h.cr) > 1).length; if (!main('teiin') && cr > 5) add('teiin', 45, '混みすぎる前に、「いまは満員です」と、入会を止めていたら', { each: S => { const l = S.last; if (!l) return; const x = Math.max(...l.cr); if (x > .97 && !S.pol.teiin) act(S, ['pol', 'teiin', S.mem.length], true); else if (x < .86 && S.pol.teiin) act(S, ['pol', 'teiin', 0], true); } });
  // だれの店か
  const sc = k => D.KS.reduce((a, s) => a + (mk.w[s] || 0) * (D.KATA[k].k[s] ?? .6), 0) * D.KATA[k].p / (D.KATA[k].cost > 1e6 ? 1.25 : 1), big = { koshi: 3e6, pila: 5e6, kids: 4e6, mujin: 3e6, omo: 1.6e6 }, kt = S0.pol.kata;
  Object.keys(D.KATA).filter(k => k !== kt && cashMax > (big[k] || 0)).sort((a, b) => sc(b) - sc(a)).slice(0, end ? 2 : 4).forEach((k, i) => add('kata', (kt ? 40 : 73) - i * 9, `「${D.KATA[k].s}」に、していたら`, toKata(k))); if (kt && has('pol', 'kata')) add('kata', 26, `「${D.KATA[kt].s}」に、していなかったら`, { skip: pol('kata') });
  // お金の相談
  const cs = why === 'cash', soon = f => ({ each: f });
  if (cs || n < 30) { if (first('resche') > 1 && S1.rs) add('mat', 82, 'はじめの月に、銀行に「1年、元金を待ってください」と言っていたら', { init: S => act(S, ['resche'], true), skip: a => a[0] === 'resche' }); if (S1.due && first('due') > 1) add('mat', 76, '引きつぎのお金の残りを、12回に分けてもらっていたら', { init: S => act(S, ['due'], true), skip: a => a[0] === 'due' });
    if ((first('resche') > 1 || first('yachin') > 2) && S0.m > 2) add('mat', 90, 'はじめの2か月で、銀行と、大家さんと、前の会社に、お金の相談をしていたら', { init: S => { act(S, ['due'], true); act(S, ['resche'], true); }, skip: a => a[0] === 'due' || a[0] === 'resche' || a[0] === 'yachin', from: 0, each: S => { if (S.m % 12 === 1 && canRent(S)) act(S, ['yachin'], true); } });
    if (!main('liv')) add('liv', 60, W0 + '家に入れるお金を、月15万円にしていたら', setAll('liv', 1)); if (!has('loan', 'family')) add('kari', 61, '通帳が0になる前に、親せきに、お金を借りていたら', soon(S => { if (S.cash < 4e5 && !S.flags.family) act(S, ['loan', 'family'], true); })); if (!has('loan', 'un') && S0.m > 6) add('kari', 68, '通帳がへりきる前に、公庫と信用金庫に、相談していたら', soon(S => { if (S.m > 5 && S.cash < fixedCost(S) * .8 && loanMax(S, 'un') > 4e5) act(S, ['loan', 'un', Math.min(5e6, loanMax(S, 'un'))], true); })); }
  else if (first('yachin') > 24) add('mat', 39, '大家さんに、何年かに1回、家賃の相談をしていたら', { each: S => { if (S.m % 12 === 1 && canRent(S)) act(S, ['yachin'], true); } }); if (has('loan', 'biz')) add('biz', 49, 'ビジネスローンを、借りていなかったら', { skip: a => a[0] === 'loan' && a[1] === 'biz', from: first('loan', 'biz') });
  // 集客
  const ad = sum(h => h.line.reduce((a, [k, , v]) => a + (k === 'koukoku' ? v : 0), 0)), sales = sum(h => h.sales) || 1, tr = a => a[2] && a[2].mode === 3 && a[2].v && a[2].v.tr, buys = a => a[0] === 'ms' && a[2] && a[2].mode && a[1] !== 'hp' && (D.MEAS[a[1]].ad || (a[2].mode === 3 && !tr(a)));
  if (first('ms', 'meo') > 3 || first('ms', 'review') > 3) add('meo', 74, W0 + '地図のページと、口コミの返事を、自分でしていたら', { init: S => { act(S, ['ms', 'meo', { mode: 1 }], true); act(S, ['ms', 'review', { mode: 1 }], true); } });
  if (!log.some(([, a]) => a[0] === 'ms' && (a[1] === 'meo' || a[1] === 'llmo') && tr(a)) && S0.m > 4) add('meo', 43, '3か月目から、トリニアスの「MEO prime」に、地図の対策をたのんでいたら', { from: 2, skip: a => a[0] === 'ms' && a[1] === 'meo', each: S => { if (S.m === 2) act(S, ['ms', 'meo', { mode: 3, v: trin('meo') }], true); } });
  if (log.some(([, a]) => buys(a)) && (ad / sales > .05 || ad > 8e5)) add('ads', ad / sales > .08 ? 77 : 55, log.every(([, a]) => !buys(a) || D.MEAS[a[1]].ad) ? '広告に、お金を使っていなかったら' : '広告と、業者にはらうお金を、使っていなかったら', { skip: buys, from: log.find(([, a]) => buys(a))[0] }); if (!log.some(([, a]) => a[0] === 'ms' && a[1] === 'meta') && cashMax > 1e6) add('ads', 35, '月に3万円だけ、スマホの広告を出していたら', { from: 2, each: S => { if (S.m === 2) act(S, ['ms', 'meta', { mode: 1, budget: 30000 }], true); } });
  // 道具と工事
  const eqs = new Map(); for (const [m, a] of log) if (a[0] === 'eq' && !eqs.has(a[1])) eqs.set(a[1], m); for (const [id, m] of eqs) if (id !== 'repair' && price4(S0, id) > 9e5) add('eq_' + id, 38 + Math.min(20, price4(S0, id) / 1e6), id === 'renew' ? 'マシンと内装の入れかえを、していなかったら' : `「${D.EQUIP[id].n}」を、入れていなかったら`, { skip: a => a[0] === 'eq' && a[1] === id, from: m });
  if (H.some(h => h.wear > 45 || h.brk)) add('naosu', 57, 'こわれる前に、マシンの直しを、まとめてすませていたら', { from: 2, each: S => { if (S.gym.wear > 34 && !eqOK(S, 'repair') && S.cash > price4(S, 'repair') + fixedCost(S) * .5) act(S, ['eq', 'repair', ''], true); } });
  const buy = (id, w) => { if (!eqs.has(id) && EQT[id] && cashMax > price4(S0, id) * 1.2) add('dougu', w, EQT[id], { from: 6, each: S => { if (S.m > 5 && !eqOK(S, id) && S.cash > price4(S, id) + fixedCost(S) * .7) act(S, ['eq', id, ''], true); } }); }; buy('kiroku', 42); buy('kobeya', 40); buy('gaikan', 29); buy('studio', 28); if (cr > 3) { buy('rack', 41); buy('run', 39); } if (cfg.size !== 's') buy('shower', 24);
  if (!eqs.has('renew') && cashMax > price4(S0, 'renew') * 1.2) add('renew', 44, 'マシンと内装を、お金ができた時に、新しくしていたら', { from: 6, each: S => { if (S.m > 5 && S.gym.lv < 2 && !eqOK(S, 'renew') && S.cash > price4(S, 'renew') + fixedCost(S)) act(S, ['eq', 'renew', ''], true); } });
  // 働く人・あなた
  const sh = share(h => h.cov < .9); if (sh > .12) add('hito', 40 + sh * 55, '人手が足りなくなる前に、働く人を、さがしていたら', { from: 1, each: S => { if (S.m < 1) return; const W = work(S), k = W.pres < .8 ? 'sen' : 'uke', x = S.cand.filter(c => c.role === k && c.fee < S.cash).sort((a, b) => b.skill - a.skill)[0]; if (W.cov < .97 && !S.staff.some(s => s.start > S.m)) { if (x) act(S, ['take', x.id, 0], true); else if (S.pol.hire[k] === 'off') act(S, ['hire', k, S.cash > 6e5 ? 'site' : 'hello'], true); } } });
  const uke = S1.staff.filter(s => s.role === 'uke').sort((a, b) => a.skill - b.skill)[0]; if (uke && !has('fire') && H.slice(0, 4).every(h => h.cov > 1.15)) add('hito', cs ? 71 : 36, 'はじめの月から、働く人を1人へらして、まわしていたら', { init: S => act(S, ['fire', uke.id], true) }); if (has('fire')) add('fire', 46, '働く人に、やめてもらっていなかったら', { skip: a => a[0] === 'fire', from: first('fire') });
  const gone = H.reduce((a, h) => a + (h.gone || []).length, 0); if (gone > 1 || share(h => h.avM < 48) > .3) add('kyu', 48, '働く人の給料を、はじめに1割上げて、毎年見直していたら', { init: S => act(S, ['up', 10], true), each: S => { if (S.m && S.m % 12 === 0) act(S, ['up', 3], true); } }); if (late('meet', 1) && S0.staff.length) add('meet', 34, W0 + '働く人と、1人ずつ、話す時間を作っていたら', setAll('meet', 1));
  if (why === 'body' || (S0.sick || []).length || H.some(h => h.hp < 22)) add('karada', why === 'body' ? 110 : 59, '体力がへった月に、まる1週間、店をまかせて休んでいたら', { each: S => { if (S.own.hp < 46) { act(S, ['rest'], true); if (!S.pol.st.yasumu) act(S, ['st', 'yasumu', 1], true); } } }); if (why === 'body') add('karada', 104, '自分でしていた集客を、半分、やめていたら', { skip: a => a[0] === 'ms' && a[2] && a[2].mode === 1 && !['meo', 'review'].includes(a[1]) });
  // はじめに、えらんだこと
  const loc = Object.keys(D.LOCS).filter(k => k !== cfg.loc), LT = { eki: 1.22, juta: .86, road: 1.12, shote: .92, soko: .88 }; loc.sort((a, b) => LT[b] - LT[a]).slice(0, end ? 1 : 4).forEach((k, i) => add('loc', (end ? 23 : 36) - i, `「${D.LOCS[k].n}」の店を、引きついでいたら`, {}, { loc: k }));
  const Z = ['s', 'm', 'l', 'x'], z = Z.indexOf(cfg.size); if (z > 0) add('size', end ? 22 : 38, `ひとまわり小さい店（${D.SIZES[Z[z - 1]].tsubo}坪）を、引きついでいたら`, {}, { size: Z[z - 1] }); if (z < 2) add('size', end ? 25 : 31, `ひとまわり大きい店（${D.SIZES[Z[z + 1]].tsubo}坪）を、引きついでいたら`, {}, { size: Z[z + 1] });
  const no = Object.keys(D.KEEP).find(k => !cfg.keep.includes(k)); if (no) for (const k of cfg.keep) add('keep', end ? 19 : 39, `「${D.KEEP[k].n}」のかわりに、「${D.KEEP[no].n}」を引きついでいたら`, {}, { keep: cfg.keep.map(x => x === k ? no : x) });
  if (cfg.nv && mk.short) { const N = nameOf(cfg.name, mk), nn = (mk.short + cfg.name).slice(0, 16); if (!N.pl && !nameOf(nn, mk).ng.length && nameOf(nn, mk).pl === 1) add('name', 33, `店の名前に、街の名前を入れて、「${nn}」にしていたら`, {}, { name: nn }); }
  // 出来事
  if (B) {
    const bad = new Map(); for (const e of B.evs) if (e.y !== e.b && ALT[e.id] && !bad.has(e.id)) bad.set(e.id, e); const best = id => (a, S) => { if (a[0] !== 'ev' || (id && a[1] !== id) || (!id && !bad.has(a[1]))) return a; const E = EVENTS[a[1]], e = S.ev.find(e => e.id === a[1] && !e.sel); return ['ev', a[1], typeof E.best === 'function' ? e ? E.best(S, e) : a[2] : E.best ?? 0]; }, V = [...bad.values()];
    if (V.length > 2) { const q = V.map(e => EVENTS[e.id].n.replace(/[「」]/g, '')).filter(t => t.length < 15).slice(0, 2); if (q.length === 2) add('evs', 63, `「${q[0]}」や「${q[1]}」など、${V.length}つの出来事で、べつの答えをえらんでいたら`, { map: best(''), from: V[0].m }); }
    V.forEach((e, i) => add('ev_' + e.id, (/^two/.test(e.id) && S0.two && (!end || S0.two.sum < 3e6) ? 92 : end ? 21 : 37) + (/^(s_|n_|kigen|oya|lease|kuro)/.test(e.id) ? 6 : 0) - i * .1, typeof ALT[e.id] === 'function' ? ALT[e.id](S0, e) : ALT[e.id], { map: best(e.id), from: e.m }));
  }
  if (why === 'sold') return [{ g: 'sold', w: 200, t: 'この店を、ゆずらずに、つづけていたら', o: { map: a => a[0] === 'ev' && a[1] === 'kaitori' ? ['ev', 'kaitori', 1] : a, from: Math.max(0, S0.m - 13) } }];
  return L.sort((a, b) => b.w - a.w);
}

/* 「〜していたら」を、することの形に（合わせてためした時の、一覧に使う） */
const DO = [[/(話|出|ふや|わた|指さ|押|返|直|動か|まわ|へら|さが)していたら$/, '$1す'], [/していたら$/, 'する'], [/(言|さそ|教えあ)っていたら$/, '$1う'], [/もらっていたら$/, 'もらう'], [/行っていたら$/, '行く'], [/(作|送|断|守|貼|回|入)っていたら$/, '$1る'], [/て(お)?いたら$/, (a, o) => o ? 'ておく' : 'て＿'], [/(聞|書|置|開|ひら|ふ)いて＿$/, '$1く'], [/て＿$/, 'る'], [/えらんでいたら$/, 'えらぶ'], [/引きついでいたら$/, '引きつぐ'], [/んでいたら$/, 'む'], [/(もら|はら)っていなかったら$/, '$1わない'], [/使っていなかったら$/, '使わない'], [/していなかったら$/, 'しない'], [/ていなかったら$/, 'ない'], [/(出さ|し)なかったら$/, '$1ない']];
export const toDo = t => DO.reduce((x, [r, y]) => x.replace(r, y), t.replace(/^はじめの月から、/, ''));

/* ── ぜんぶためして、組ごとに、いちばん良かった物を残す ── */
const val = (S, p) => ({ g: p && p.g, t: p && p.t, end: S.over ? S.over.why === 'end' : false, m: S.m, why: S.over ? S.over.why : '', cash: S.cash, nw: nw(S), oy: oy(S), ys: yearSales(S), n: S.last ? S.last.n : 0, reg: S.last ? S.last.reg : 0, p });
const mixO = ps => { const O = ps.map(p => p.o); return { init: S => O.forEach(o => o.init?.(S)), skip: (a, S) => O.some(o => o.skip?.(a, S)), map: (a, S) => O.reduce((x, o) => x && o.map ? o.map(x, S) : x, a), each: S => O.forEach(o => o.each?.(S)) }; };
function* work0(S0, row, pref, max) {
  const g0 = base(S0, row, pref); let v; while (!(v = g0.next()).done) yield 0; const B = v.value, ended = S0.over.why === 'end', b0 = nw(B.S), o0 = oy(B.S), iv = B.S.gym.inv || 0, L = plans(S0, B), N = L.length; let used = B.u; const lim = Math.min(MO, S0.m + 14), one = B.u, out = [], near = [], live = [];
  const open = (o, c) => { const f = c || o.init ? 0 : o.from || 0, sn = [...B.sn].reverse().find(x => x.m <= f); const R = runner(c ? { ...S0.cfg, ...c } : S0.cfg, row, pref, S0.log, o, sn, B.ans, B.seen); if (!ended) R.auto = S0.m; return R; }, scoreE = S => (nw(S) - b0 + 3 * (oy(S) - o0)) / 1e4, keep = (A, x) => { const i = A.findIndex(z => z.g === x.g); if (i < 0) A.push(x); else if (x.s > A[i].s) A[i] = x; };
  const fr = p => p.c || p.o.init ? 0 : Math.floor((p.o.from || 0) / 12) * 12; let tried = 0, plan = 0, e = used; for (const p of L) { if (e > BUD * (ended ? .84 : .5)) break; plan++; e += ended ? one * Math.pow(1 - fr(p) / MO, 1.2) : one * (lim - fr(p)) / Math.max(1, S0.m); } plan += ended ? 1 : 9;   // だいたい何通りためせるか（画面の「○／○」に使う）
  if (ended) {                                                                        // 10年つづいた：さいごの通帳と、もうけでくらべる。効きそうな順に、計算の重さがゆるすかぎり
    for (const p of L) {
      if (used > BUD * .84) break; const R = open(p.o, p.c); while (!R.S.over) { month(R); yield 0; } used += R.u; tried++; const S = R.S, x = val(S, p); x.s = x.end ? scoreE(S) : -9999; if (!(iv > 5e6 && (S.gym.inv || 0) < iv * .85 && !/^(eq_|renew|loc|size)/.test(p.g)) && x.end && nw(S) > b0 && x.s > 200) keep(out, x); yield plan;
    }
  } else {                                                                            // とちゅうで閉店した：まず1年ちょっと先まで見て、長くもちそうな物だけ、10年まで
    for (const p of L) {
      if (used > BUD * .5) break; const R = open(p.o, p.c); while (!R.S.over && R.S.m < lim) { month(R); yield 0; } used += R.u; R.u = 0; tried++; const S = R.S, d = S.m - S0.m;
      if (!S.over) live.push({ R, p, g: p.g, s: nw(S) / 1e6 + oy(S) / 1.5e6 }); else if (d > 1) keep(out, { ...val(S, p), s: d + clamp((nw(S) - b0) / 5e7, -.4, .4) }); if (!p.c) { const q = d + clamp((nw(S) - b0) / 2e6, -.9, .9) + (S.over ? 0 : 200 + nw(S) / 1e6); if (q > .04) keep(near, { p, g: p.g, s: q }); } yield plan;
    }
    const best = []; live.sort((a, b) => b.s - a.s).forEach(x => { const i = best.filter(z => z.g === x.g).length; if (i < 1) best.push(x); }); let k = 0;
    for (const x of best) { if (used > BUD * .78 || k >= 7) break; while (!x.R.S.over) { month(x.R); yield 0; } used += x.R.u; k++; const S = x.R.S, z = val(S, x.p); keep(out, { ...z, s: z.end ? 1000 + clamp(nw(S) / 1e7, -50, 500) : S.m - S0.m + clamp((nw(S) - b0) / 5e7, -.4, .4) }); yield plan; }
    live.length = 0;
  }
  const A = out.sort((a, b) => b.s - a.s), r = A.slice(0, max); r.tried = tried; r.better = ended ? A.length : new Set([...A, ...near.filter(x => x.s > 2)].map(x => x.g)).size; r.base = { nw: b0, m: B.S.m };
  const both = function* (ps) { const c = Object.assign({}, ...ps.map(p => p.c || {})), R = open(mixO(ps), Object.keys(c).length ? c : null); while (!R.S.over) { month(R); yield 0; } used += R.u; return val(R.S, null); };
  if (r.length > 1 && used < BUD) { const x = yield* both(r.map(x => x.p)); if (ended ? x.end && x.nw > r[0].nw : x.end || x.m > r[0].m) r.all = { k: r.length, ...x, p: 0 }; }
  // 1つだけでは足りない時：効いた物から順に、1つずつ重ねて、長くなった物だけ残す
  if (!ended && !r.some(x => x.end) && !(r.all && r.all.end) && S0.over.why !== 'sold') {
    near.sort((a, b) => b.s - a.s); let q = near.slice(0, 2), x = null; if (q.length > 1) { x = yield* both(q.map(z => z.p)); yield plan; for (const z of near.slice(2, 16)) { if (x.end || used > BUD || q.length > 5) break; const y = yield* both([...q, z].map(z => z.p)); yield plan; if (y.end || y.m - x.m > 1) { x = y; q = [...q, z]; } } }
    if (x && (x.end || x.m - S0.m > 2) && x.m > Math.max(r.all ? r.all.m : 0, r[0] ? r[0].m : 0)) r.set = { ts: q.map(z => toDo(z.p.t)), pr: q.some(z => /トリニアス|長澤|マケスク/.test(z.p.t)) ? 1 : 0, ...x, p: 0 };
  }
  for (const x of r) delete x.p; r.used = used; return r;
}
export function whatif(S0, row, pref, max = 3) { const g = work0(S0, row, pref, max); let v; while (!(v = g.next()).done); return v.value; }
/* 画面を止めないように、少しずつ計算する。tick(いま何通り目, 全部で何通り) が false を返したら、やめる */
export async function whatifA(S0, row, pref, tick, max = 3) {
  const g = work0(S0, row, pref, max); let v, i = 0, n = 0, t = performance.now(); if (tick && tick(0, 0) === false) return null;
  while (!(v = g.next()).done) { if (v.value) { i++; n = Math.max(v.value, i); } if (performance.now() - t > 14) { if (tick && tick(i, n) === false) return null; await iki(); t = performance.now(); } } return v.value;
}
