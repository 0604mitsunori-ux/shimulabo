// いま気をつけること・場所の見立て・街の中の順番（画面が使う、engine の読みもの）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js';
const n0 = n => Math.round(n).toLocaleString('ja-JP'), man = n => Math.abs(n) >= 1e8 ? (Math.round(n / 1e6) / 100) + '億円' : n0(n / 1e4) + '万円', avg = (h, k) => h.length ? h.reduce((a, b) => a + (typeof k === 'function' ? k(b) : b[k]), 0) / h.length : 0;

/* [重さ, 種類, 文, 行き先のページ] を作り、重い順に7つまで返す */
export function advise(S) {
  const o = [], l = S.last, P = S.pol, r = G.runway(S), plan = G.hpPlan(S), h3 = S.hist.slice(-3), add = (w, k, t, to) => o.push([w, k, t, to]), n = k => S.staff.filter(s => s.role === k).length, dh = n('dh');
  if (S.over) return [];
  if (S.cash < 0) add(100, 'bad', `通帳が0円を下回っています。あと${Math.max(1, 4 - S.red)}か月のうちにもどさないと、倒産です。`, 'money');
  else if (r != null && r <= 6) add(95, 'bad', `このペースだと、あと${r}か月で倒産します。`, 'money');
  else if (r != null && r <= 14) add(74, 'warn', `このペースだと、あと${r}か月で倒産します。`, 'money');
  const sk = (S.sick || []).filter(x => x > S.m - 30).length; if (sk >= 2) add(93, 'bad', `この2年半で${sk}回、倒れています。もう1回倒れたら、医院を続けられません。`, 'me');
  if (plan.end < 8) add(92, 'bad', 'このままだと、来月あなたが倒れます。', 'me'); else if (plan.end < 24) add(72, 'warn', `体力が減りつづけています。来月は${Math.round(plan.end)}になる見こみです。`, 'me');
  if (S.cand.length) add(90, 'good', `${S.cand.map(c => c.name).join('さん、')}さんから応募が来ています。返事は今月中に。`, 'staff');
  if (l) {
    if (l.wait >= 9) add(70, 'warn', `新しい予約が、${Math.round(l.wait)}日先までいっぱいです。先月は約${n0(l.lostN)}人が、待てずによそへ行きました。${{ chair: '診療台が足りません。', dh: '衛生士がいません。', staff: '人手が足りません。' }[l.cap.by] || ''}`, l.cap.by === 'chair' ? 'shop' : 'staff');
    else if (l.reLost > 20) add(66, 'warn', `定期検診に来たい人のうち、約${n0(l.reLost)}人をことわっています。`, 'staff');
    if (l.load < .4 && S.m > 2) add(l.load < .25 ? 68 : 58, 'warn', `診療台の${l.load < .25 ? 'ほとんど' : '半分以上'}が、あいています。先月みられたのは、できる人数の${Math.round(l.load * 100)}%。`, 'promo');
    if (S.rev.n >= 6 && S.rev.avg < 3.6) add(64, 'warn', `口コミが★${S.rev.avg.toFixed(1)}。4.0を下回ると、地図で見つけても選ばれにくくなります。`, l.svc < 54 ? 'staff' : 'me');
    const nt = avg(h3, h => h.oper - h.prin - h.live); if (S.hist.length >= 14 && nt < 0 && (r == null || r > 14)) add(50, 'warn', `直近3か月は、毎月${man(-nt)}ずつ減っています。`, 'money');
    const g = S.shop; if (g.brk) add(78, 'warn', `診療台が${g.brk}台、こわれて使えません。`, 'shop'); if (g.wear > 72) add(52, 'warn', '診療台が古くなり、こわれやすくなっています。', 'shop'); if (g.dirt > 38) add(48, 'warn', '待合室がよごれてきました。', 'shop');
    const mvs = V.open(S).filter(x => x.mv && x.mv.at >= S.m - 2); if (mvs.length) add(56, 'warn', `${mvs[0].n}が、${D.MOVES[mvs[0].mv.k].n}を始めています。`, 'town'); const nb = S.rv.find(x => x.st === 'new'); if (nb) add(60, 'warn', `${nb.d}m先で、${nb.n}が工事中です。あと${Math.max(1, nb.op - S.m)}か月で開院します。`, 'town');
    const cr = Object.entries(l.spend).map(([k, v]) => [k, v, (CHN[k] || []).reduce((a, c) => a + (l.ch[c] || 0), 0)]).filter(x => D.MEAS[x[0]]?.g === 'ad' && x[1] >= 50000 && x[1] / Math.max(.4, x[2]) > 45000)[0]; if (cr) add(46, 'warn', `${D.MEAS[cr[0]].n}は、1人に来てもらうのに${man(cr[1] / Math.max(.4, cr[2]))}かかっています。`, 'promo');
  }
  if (!dh && (S.vac || 0) >= 1) add(62, 'warn', `衛生士のいない月が、${S.vac}か月つづいています。${P.hire.dh === 'off' ? '募集もしていません。' : '歯石とりも検診も、あなたがしています。'}`, 'staff'); else if (!dh && P.hire.dh === 'off') add(62, 'warn', '衛生士がいません。歯石とりも定期検診も、あなたがすることになります。', 'staff');
  if (!n('rc')) add(57, 'warn', '受付がいません。電話のとりこぼしがふえ、レセプト作りもあなたの仕事になります。', 'staff'); if (!n('da')) add(56, 'warn', '助手がいません。1台ずつしか、みられません。', 'staff');
  const low = [...S.staff].filter(s => s.start <= S.m).sort((a, b) => a.mood - b.mood)[0]; if (low && low.mood < 43) add(low.role === 'dh' ? 76 : 65, 'warn', `${low.name}さん（${D.ROLES[low.role].s}）が、辞めそうな顔をしています。`, 'staff');
  if (!S.lv.hp && !S.flags.hpNew && S.m >= 1) add(55, 'warn', '医院のホームページがありません。名前で調べた人が、選ばずに帰っています。', 'promo');
  if (S.m >= 1 && !P.ms.meo?.mode && !P.ms.review?.mode) add(54, 'warn', '地図の対策も、口コミのお願いもしていません。', 'promo');
  const t = G.taxForecast(S), tx = t.inc + t.cons; if (t.left <= 4 && tx > 3e5 && l) add(tx > S.cash * .5 ? 73 : 45, 'warn', `${t.left ? t.left + 'か月後' : '今月'}に、税金がおよそ${man(tx)}出ていきます。`, 'money');
  if (!G.socOn(S) && G.fullN(S) + S.staff.filter(s => s.start > S.m && s.fte >= .75).length === 4) add(53, 'warn', `常勤があと1人ふえると、社会保険に必ず入ることになります。医院の負担が、毎月およそ${man(G.socCost(S) * 1.25)}ふえます。`, 'staff');
  if (S.loan.g && S.m < 12 && S.m >= 8) add(44, 'warn', `${12 - S.m}か月後から、毎月${man(S.loan.p / S.loan.n)}の返済が始まります。`, 'money');
  return o.sort((a, b) => b[0] - a[0]).slice(0, 7).map(x => x.slice(1));
}
export const CHN = { search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'], sns: ['sns', 'buzz'], portal: ['portal'] };

/* 街の中の順番：1か月にみた人数（ライバルは、かかりつけの人数と新しい患者さんから） */
export const visitsOf = r => r.fans * .27 + r.nw * 5;
export function standing(S) { const L = V.open(S).map(r => ({ r, id: r.id, n: r.n, v: visitsOf(r) })); L.push({ me: 1, id: 'me', n: G.nm(S), v: S.last ? S.last.served : 0 }); L.sort((a, b) => b.v - a.v); return { L, rank: L.findIndex(x => x.me) + 1, of: L.length, sum: L.reduce((a, b) => a + b.v, 0) }; }

/* 場所の見立て：ふつうにがんばる院長を、3つの運で3年ずつ動かしてみる */
const memo = {};
export function outlook(cfg, city, pref) {
  const key = [cfg.code || city[0], cfg.loc, cfg.size, cfg.level, cfg.who, cfg.naikan].join(); if (memo[key]) return memo[key]; let net = 0, live = 0, ns = 0; const N = 3;
  for (let i = 0; i < N; i++) { const S = G.newGame({ name: 'x', naikan: 'pro', ...cfg, nv: 0, seed: 1100 + i * 41, loan: D.WHO[cfg.who].loan }, city, pref); while (!S.over && S.m < 34) { plain(S); G.step(S); } const h = S.hist.slice(-12); net += avg(h, x => x.oper - x.prin - x.live) / N; ns += avg(h, 'nw') / N; if (!S.over && S.cash > 0) live++; }
  return memo[key] = { net, live, nw: ns, star: net > 6e5 ? 1 : net > 2.5e5 ? 2 : net > -1.5e5 ? 3 : net > -7e5 ? 4 : 5 };
}
const SKIP = ['reviewbuy', 'gift', 'media', 'leasehp', 'consul', 'setsu', 'machine', 'salescall', 'bunin'];
/* ふつうにがんばる院長：募集を出し、地図・口コミ・ホームページ・検索を自分でやり、疲れたら休む */
function plain(S) {
  const A = (...a) => G.act(S, a, true), P = S.pol, n = k => S.staff.filter(s => s.role === k).length, on = (k, p) => { if (!P.ms[k]?.mode && !(D.MEAS[k].need && !S.lv.hp)) A('ms', k, p); }, m = S.m, l = S.last;
  for (const e of S.ev) if (!e.sel) { const c = EVENTS[e.id].c(S, e), x = c[0].s || ''; A('ev', e.id, SKIP.includes(e.id) || (S.own.hp < 30 && /体力 −/.test(x)) || (/万円/.test(x) && S.cash < 4e6) ? c.length - 1 : 0); }
  if (m === 0) { on('review', { mode: 1 }); on('meo', { mode: 1 }); } if (m === 1 && !S.lv.hp && !S.flags.hpNew && S.own.hp > 50) A('ms', 'hp', { mode: 1 }); if (m === 3) on('line', { mode: 1 }); if (m === 5) on('hagaki', { mode: 1 }); if (m === 9 && S.own.hp > 45) on('seo', { mode: 1 }); if (m === 14 && S.own.hp > 45) on('llmo', { mode: 1 });
  const w = { da: Math.max(1, Math.round((S.shop.chairs - 1) * .45)), rc: 1 + (l && l.served > 520 ? 1 : 0), dh: l && l.reLost > 25 ? Math.min(n('dh') + 1, Math.max(1, Math.floor(S.shop.chairs * .7))) : Math.max(1, n('dh')) };
  for (const k in w) { const h = n(k) < w[k] ? (k === 'dh' || (l && l.load > .9) ? 'site' : 'hello') : 'off'; if (P.hire[k] !== h) A('hire', k, h); } for (const c of [...S.cand]) if (n(c.role) < w[c.role]) A('take', c.id, 0);
  if (S.staff.filter(s => s.start <= m).length >= 3 && m > 5) for (const k of ['review', 'meo', 'line', 'hagaki']) if (P.ms[k]?.mode === 1 && S.staff.some(s => s.web > .3)) A('ms', k, { mode: 2 });
  if (S.own.hp < 42) A('rest'); for (let i = 0; i < 6 && G.hpPlan(S).sum < (S.own.hp < 45 ? 5 : S.own.hp < 65 ? 0 : -6); i++) { const k = ['seo', 'llmo', 'hagaki', 'line', 'meo', 'review'].find(k => P.ms[k]?.mode === 1); if (!k) break; A('ms', k, D.MEAS[k].staff && S.staff.filter(s => s.start <= m).length >= 2 ? { mode: 2 } : { mode: 0 }); }
}
import { EVENTS } from './events.js';
