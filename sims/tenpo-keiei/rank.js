// 番付にのせる・番付を見る（ゲームの画面のほう。表そのものは banzuke.js）
// 送るのは「店の操作の記録」。順位は、受け口がその記録をはじめから計算し直して決める
import * as Z from './banzuke.js'; import { yearSales, nm } from './engine.js'; import { $, esc, n0 } from './u.js';
export const VER = '5c2372b2';   // ゲームの計算の版。scripts/ranking_gas/build_shop.mjs が書きかえる
const debt = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash), ended = S => S.over.why === 'end';
export const pack = S => ({ cfg: { seed: S.cfg.seed, loc: S.cfg.loc, size: S.cfg.size, level: S.cfg.level, menu: S.cfg.menu, who: S.cfg.who, loan: S.cfg.loan, price: S.cfg.price, ...(S.cfg.nv ? { nv: 1, name: S.cfg.name } : 0) }, log: S.log.map(([m, a]) => a[0] === 'ms' && a[2]?.v ? [m, [a[0], a[1], { ...a[2], v: [a[2].v.slot, a[2].v.epoch] }]] : [m, a]) });
const dev = () => { try { let d = localStorage.getItem('tkdev'); if (!d) { d = [...crypto.getRandomValues(new Uint8Array(12))].map(x => x.toString(36).padStart(2, '0')).join(''); localStorage.setItem('tkdev', d); } return d; } catch (e) { return ''; } };
// つぶれた店の番付では、店の名前に見えるあだ名は使えない（受け口と同じきまり）。送る前に、どの字のせいかを言う
const LIKE = /ラーメン|らーめん|らあめん|らぁめん|拉麺|麺|食堂|飯店|商店|本舗|軒|蕎麦|うどん|寿司|鮨|カフェ|そば$/, LIKE2 = /^.{2,}(屋|亭|店|堂|庵|楼|房|家)$/;
export const why = (S, own) => { const n = (own || '').normalize('NFKC').trim(); if (!n) return ''; if (/\d{6,}|\d+[-ー]\d+/.test(n)) return '長い数字は使えません。'; const m = ended(S) ? null : n.match(LIKE) || n.match(LIKE2); return m ? `「${m[1] || m[0]}」の字があると、本物の店がつぶれたように見えてしまうので、使えません。` : ''; };
export async function submit(S, C, shop, own) {
  const ri = C.rows.findIndex(r => r[0] === S.cfg.code), end = ended(S), b = { a: 'shop', v: VER, shop, own, dev: dev(), ri, row: C.rows[ri], ...pack(S), end, m: S.m, y: Math.round(end ? yearSales(S) : debt(S)) }; if (Z.LOCAL && !Z.MOCK) b.dry = 1;   // 手元では、本物の番付に書かない
  let o; try { const c = new AbortController(), t = setTimeout(() => c.abort(), 45000), r = await fetch(Z.GAS, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(b), signal: c.signal }); clearTimeout(t); o = await r.json(); } catch (e) { return { ok: false, e: '送れませんでした。電波のよい所で、もう一度押してください' }; }
  if (o.ok) { if (!b.dry) Z.addMine(o.id); Z.setBoard(o.board); } return o;
}

/* ── 終わりの画面：のせる紙と、のせたあと ── */
const memo = k => { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } };
export function box(S, q = {}) {
  const end = ended(S), r = q.r; if (r) return done(S, r);
  return `<form class="bzf" id="bzf" autocomplete="off"><h2>${end ? '全国らーめん番付に、のせる' : '借金番付に、のせる'}</h2><p class="ex">${end ? '<span>10年つづいた店が、</span><span>10年目の売上の順でならびます。</span>' : '<span>つぶれた店は、残した借金の順。</span><span>店の名前は出ません。</span><span>出るのは、街と店主のあだ名だけです。</span>'}</p>
${end ? `<label>店の名前<input type="text" id="bz_shop" maxlength="14" value="${esc(q.shop ?? nm(S))}" required${q.k === 'shop' ? ' aria-invalid="true"' : ''}></label>` : ''}<label>店主のあだ名<input type="text" id="bz_own" maxlength="10" value="${esc(q.own ?? memo('tkown'))}" placeholder="なくてもよい"${q.k === 'own' ? ' aria-invalid="true"' : ''}></label>
<p class="nt"><span>だれでも見られます。</span><span>本名や電話番号は、書かないでください。</span></p>${q.e ? `<p class="er" role="alert">${esc(q.e)}</p>${q.k === 'own' ? '<p class="nt"><span>たとえば「はらぺこ大将」のように、店らしくないあだ名なら通ります。</span></p><div class="b2"><button type="button" class="go" data-a="bznone">あだ名なしで、のせる</button></div>' : ''}` : ''}<div class="b2"><button class="${q.k === 'own' ? 'sub' : 'go'}"${q.st ? ' disabled' : ''}>${q.st ? '番付を刷っています…' : q.k === 'own' ? '直したあだ名で、のせる' : '番付にのせる'}</button><button type="button" class="sub" data-a="bz|over">いまの番付を見る</button></div></form>`;
}
function done(S, r) {
  const end = ended(S), [a, n, on] = r.all, [ma, mn, mon] = r.mon, lg = r.long, B = r.board, pf = S.mk.pref, tw = r.town;
  return `<div class="bzf ok"><i class="hanko a">番付<br>入り</i><p class="nz">${end ? '全国らーめん番付' : '全国らーめん借金番付'}　${Z.basho(B.mon)}</p><b class="nm${mon && ma < 9 ? '' : ' l'}">${mon ? Z.rankName(ma) : `<span>今月の${n0(ma)}位に</span><span>あたる${end ? '売上' : '借金'}</span>`}</b>
<dl${lg ? ' class="f"' : ''}><div><dt>今月</dt><dd>${n0(ma)}<i>位／${n0(Math.max(mn, ma))}軒</i></dd></div><div><dt>通算</dt><dd>${n0(a)}<i>位／${n0(Math.max(n, a))}軒</i></dd></div><div><dt>${esc(pf)} ${esc(S.mk.name.replace(/^(.+?)市(.+区)$/, '$1$2'))}</dt><dd>${n0(tw[0])}<i>位／${n0(tw[1])}軒</i></dd></div>${lg ? `<div><dt>もった長さ</dt><dd>${n0(lg[0])}<i>位／${n0(lg[1])}軒</i></dd></div>` : ''}</dl>
${on ? '' : `<p>1台の端末からのるのは、いちばん${end ? '売上の大きい' : '借金の多い'}1軒だけです。前の店のほうが上でした。</p>`}<div class="b2"><button class="go" data-a="bz|mine">番付を見る</button></div></div>`;
}
export const shareLine = (S, r) => !r ? '' : r.mon[2] ? `${ended(S) ? '全国らーめん番付' : '借金番付'}・${Z.basho(r.board.mon)}で「${Z.rankName(r.mon[0])}」（${n0(r.mon[0])}位）。` : '';

/* ── 番付を見る ── */
let B = null, key = 'sm', cur = '';
const go = (c, l) => `<button class="go" data-a="bzgo|${c}|${l || ''}">この街で、店を開く</button>`;
export const VIEW = `<div class="sh bzo bz-nr"><div class="bzv" role="dialog" aria-modal="true" aria-label="全国らーめん番付"><div class="bzb"></div><div class="bzs">${Z.WAIT}</div><div class="bzi1" aria-live="polite"></div><button class="bzx1" data-a="close" data-f>とじる</button></div></div>`;
const pick = (v, i, by) => { const id = B.L[key][1][i], e = $('.bzi1', v); cur = id || ''; e.innerHTML = id ? `<div>${Z.detail(B, key, i, go)}</div>` : `<div class="em"><b>まだ、だれもいません。</b><p>${key[0] === 's' ? 'いま店を開いて、10年つづければ、東の横綱です。' : 'つぶれた店は、結果の画面からのせられます。'}</p></div>`; if (id) Z.mark($('.bzs', v), id); if (by && innerWidth < 900) e.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
async function show(o = {}) { const v = $('.bzv'); if (!v) return; $('.bzb', v).innerHTML = Z.tabs(B, key); await Z.draw($('.bzs', v), B, key, o); const me = Z.mine(), at = B.L[key][1].findIndex(id => o.hot ? id === o.hot : me.has(id)); pick(v, Math.max(0, at)); if (o.hot && at < 0) $('.bzi1', v).insertAdjacentHTML('afterbegin', `<p class="mi"><span>あなたの店は、${Z.rankName(o.at)}（${n0(o.at)}位）です。</span><span>表には、40位までがのります。</span></p>`); }
export async function open(r, end) {
  try { B = r?.board || await Z.board(); key = r ? (end ? 's' : 'd') + (r.mon[2] ? 'm' : 'a') : Z.first(B); await show({ print: 1, hot: r && (r.mon[2] || r.all[2]) ? r.id : '', at: r && (r.mon[2] ? r.mon[0] : r.all[0]) }); } catch (e) { console.warn(e); const b = $('.bzs'); if (b) b.innerHTML = Z.FAIL; }
}
export function click(e) {
  const v = e.target.closest('.bzv'); if (!v) return ''; const a = e.target.closest('[data-bz]'), k = e.target.closest('[data-bzk]');
  if (a) { pick(v, +a.dataset.bz.split('|')[1], 1); return 'tap'; } if (k && k.dataset.bzk !== key) { key = k.dataset.bzk; show({ print: 1 }); return 'print'; } if (e.target.closest('[data-bzr]')) { $('.bzs', v).innerHTML = Z.WAIT; open(); return 'tap'; } return '';
}
/* ── 街えらび：この街の1位 ── */
let T = null; export const loadTowns = f => Z.towns().then(t => { T = t; f(); });
export const town = code => !T ? '' : T[code] ? `番付で、この街の1位は<b>${esc(T[code][0])}</b>${n0(T[code][2] / 1e4)}万円` : 'この街で10年つづいた店は、番付にまだありません。';
