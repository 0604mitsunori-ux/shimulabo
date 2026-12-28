// 見こみの表：選び方ごとに、この先を計算してくらべる（運は、本番とはべつの並びを使う。だから、当たるとはかぎらない）
import * as D from './data.js'; import * as G from './engine.js'; import { esc, man, n0, stM } from './u.js'; import { iki } from './mihon.js';
/* 計算に使う写し。会員は1人ずつ計算するので、そのまま持っていく。毎月の記録は、1年ぶんだけ */
const slim = S => JSON.stringify({ ...S, hist: S.hist.slice(-12), log: [], news: [], ev: [] });
const MEMO = new Map(), MON = 4, KEYS = ['sales', 'left', 'n', 'reg', 'far', 'ghost', 'join', 'quit'];
/* key＝決める物、V＝[値, 名前]の並び。4か月すすめて、後ろの3か月の平均と、その時の会員を出す */
export async function yosou(S, key, V, o = {}) {
  const id = [S.seed, S.m, S.log.length, key].join(); if (MEMO.has(id)) return MEMO.get(id); if (MEMO.size > 30) MEMO.clear(); const J = slim(S), n = o.n || 3, out = []; let t0 = performance.now();
  for (const [v, t] of V) {
    const r = { v, t, k: 0, e: 0, ng: '' }; for (const k of KEYS) r[k] = 0;
    for (let i = 0; i < n; i++) {
      const X = JSON.parse(J); X.last = X.hist[X.hist.length - 1] || null; X.seed = X.seed + 104729 * (i + 1) | 0; if (v !== S.pol[key] && !G.act(X, ['pol', key, v], true)) { r.ng = why(X, key, v); break; }
      for (let j = 0; j < MON && !X.over; j++) { const R = G.step(X); if (j) { r.sales += R.sales; r.left += R.oper - R.prin - R.live; r.join += R.join; r.quit += R.quit; r.k++; } if (performance.now() - t0 > 14) { await iki(); t0 = performance.now(); } }
      const L = X.last; r.e++; for (const k of ['n', 'reg', 'far', 'ghost']) r[k] += L[k];
    }
    for (const k of ['sales', 'left', 'join', 'quit']) r[k] /= Math.max(1, r.k); for (const k of ['n', 'reg', 'far', 'ghost']) r[k] = Math.round(r[k] / Math.max(1, r.e)); out.push(r);
  }
  out.key = key; MEMO.set(id, out); return out;
}
/* えらべない時の、わけ */
const NEED = { kagi: '夜も入れる鍵が、いります', studio: '教室の部屋が、いります', kobeya: '1対1の部屋が、いります', clean: '毎日のそうじが、いります' };
const why = (S, key, v) => { const L = { open: D.OPEN, cls: D.CLS, per: D.PER, tri: D.TRI, camp: D.CAMP, ban: D.BAN, koe: D.KOE, quit: D.QUIT, lock: D.LOCK, sou: D.SOU, man: D.MAN, liv: D.LIV }[key], x = L && L[v]; return (x && x.need && (NEED[x.need] || `先に、「${D.EQUIP[x.need]?.n || D.NEEDN?.[x.need] || 'べつの用意'}」が、いります`)) || 'いまは、えらべません'; };
/* ゆっくり効く物の、ひとこと */
const SLOW = { ban: '「はじめの4週」の手あては、半年、1年とたつほど、来つづける人の差になります。', koe: '声をかけると、はじめは、思い出してやめる人が出ます。もどって来る人は、あとから、ふえます。', quit: 'やめやすくすると、はじめは、やめる人がふえます。悪い口コミは、へっていきます。', lock: '約束の月が明けた時に、まとめてやめる人が出ます。', camp: '「0円」で入った人は、約束の月（1か月0円なら3か月、2か月0円なら半年）が明けると、まとめてやめていきます。この表の、もっと先の話です。', tri: '体験のやり方は、入ったあとに、つづく人の数にも効きます。', fee: 'いまの会員さんの会費は、変わりません。新しく入る人からの、会費です。', per: '1対1は、教える先生の手がいります。ほかの人を見る時間が、へることもあります。', cls: '教室に、顔なじみができるのは、もっと先です。', liv: '家に入れるお金がへると、あなたの体力が、毎月、へりやすくなります。', sou: 'きれいさは、少しずつ、口コミと、つづく人の数に出ます。', open: '開けている時間が長いほど、働く人の手と、電気代がいります。', meet: '話す時間がきくのは、先生が、やめにくくなることです。すぐには、数に出ません。', man: '重りの音や、かたづけのことは、少しずつ、口コミに出ます。', nyu: '入会金は、入る月に1回だけの、お金です。', teiin: '止めている間は、入る人も、口コミもへります。混みすぎが直ると、やめる人がへります。' };
const sg = v => (v < 0 ? '−' : '＋') + man(Math.abs(v)).replace(/^[−-]/, '');
/* くらべる表：会員の帯（同じ長さのものさし）と、売上・来ていない人・返済のあと残るお金 */
export function yosouHtml(L, cur) {
  const ok = L.filter(r => !r.ng), hi = Math.max(1, ...ok.map(r => r.n)), top = ok.length > 1 ? ok.reduce((a, b) => b.left > a.left ? b : a, ok[0]) : null, bar = r => ['reg', 'far', 'ghost'].map(k => r[k] > 0 ? `<i class="b_${k}" style="flex:${r[k]}">${r[k] / hi > .13 ? n0(r[k]) : ''}</i>` : '').join('');
  if (!ok.length) return '<p class="nt">いまは、くらべられる物がありません。</p>';
  return `<div class="ysu"><p class="nt">この先3か月の、<span>平均の見こみ（ひと月ぶん）です。</span><span>運しだいで、はずれることもあります。</span></p>
<p class="lg">${stM('reg')}${stM('far')}${stM('ghost')}</p><ul>${L.map(r => r.ng ? `<li class="ng"><b class="t">${esc(r.t)}</b><small>${esc(r.ng)}</small></li>` : `<li class="${r.v === cur ? 'cur' : ''}${r === top ? ' bst' : ''}"><b class="t">${esc(r.t)}${r.v === cur ? '<em>いま</em>' : ''}${r === top ? '<em class="b">3か月で、いちばん残る</em>' : ''}</b><p class="lf"><small>返済のあと残る</small><strong class="${r.left < 0 ? 'r' : ''}">${sg(r.left)}</strong></p>
<div class="ybar" role="img" aria-label="会員${r.n}人。通っている${r.reg}人、足が遠のいた${r.far}人、来ていない${r.ghost}人" style="--w:${r.n / hi * 100}%">${bar(r)}</div><dl><div><dt>売上</dt><dd>${man(r.sales)}</dd></div><div><dt>会員</dt><dd>${n0(r.n)}人</dd></div><div><dt>入る／やめる</dt><dd>${n0(r.join)}／${n0(r.quit)}人</dd></div></dl></li>`).join('')}</ul>${L.key === 'mk' ? '<p class="nt"><i class="prl">PR</i>「マケスク」は、長澤さんの会社の、集客の読み物です。</p>' : ''}${SLOW[L.key] ? `<p class="nt sl">${SLOW[L.key]}</p>` : ''}</div>`;
}
/* 決める物ごとの、選び方の一覧 */
const of = A => () => A.map((x, i) => [i, x.n]), yn = (a, b) => () => [[0, a], [1, b]], pct = [-10, -5, 0, 5, 10, 20];
export const LIST = {
  ban: of(D.BAN), koe: of(D.KOE), quit: of(D.QUIT), lock: of(D.LOCK), camp: of(D.CAMP), tri: of(D.TRI), open: of(D.OPEN), sou: of(D.SOU), cls: of(D.CLS), per: of(D.PER), man: of(D.MAN), liv: of(D.LIV),
  pause: yn('お休みの話は、しない', '「お休みもできます」と、伝える'), meet: yn('話す時間は、とらない', '月に1回、1人ずつ話す'), mk: yn('「マケスク」を、読まない', '「マケスク」を、毎週読む'), hiru: yn('作らない', D.PLAN.hiru.n), u25: yn('作らない', D.PLAN.u25.n), kazoku: yn('作らない', D.PLAN.kazoku.n),
  nyu: S => [...new Set([0, 3300, 5500, 11000, S.pol.nyu])].sort((a, b) => a - b).map(v => [v, v ? `入会金 ${n0(v)}円` : '入会金なし']),
  teiin: S => [0, ...[1, 1.15, 1.35].map(k => Math.round(Math.max(S.mem.length, 80) * k / 10) * 10), S.pol.teiin].filter((v, i, A) => A.indexOf(v) === i).map(v => [v, v ? `${n0(v)}人まで` : '何人でも、入れる']),
  fee: S => pct.map(k => { const v = G.R100(S.pol.fee * (1 + k / 100)); return [v, k ? `${n0(v)}円（${k > 0 ? '＋' : '−'}${Math.abs(k)}%）` : `いまのまま（${n0(v)}円）`]; }),
};
