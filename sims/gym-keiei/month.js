// ひと月：ジムの1日の早送り（24時間・何人いるか） → バーベル（費用の重りが、棒にはまる → みんなで持ち上げる） → 今月の記録カード
import * as D from './data.js'; import * as G from './engine.js'; import { plates, PC, yen100 } from './lines.js'; import { factCard } from './u2.js';
import { $, $$, wj, esc, n0, man, yen, cl, ledN, ledYen, stM } from './u.js';
const slp = ms => new Promise(r => setTimeout(r, ms));
/* 時間（5時から翌4時）ごとの、ジムにいる人数。5つの時間帯の平均から、なめらかな山にする */
const HB = h => h >= 5 && h < 9 ? 0 : h >= 9 && h < 17 ? 1 : h >= 17 && h < 19 ? 2 : h >= 19 && h < 23 ? 3 : 4;
export const OH = [[10, 21], [7, 23], [0, 24], [7, 19]];   // 開けている時間（data.js の OPEN と同じならび）
export function hours(R, pol) {
  const op = h => h >= OH[pol.open][0] && h < OH[pol.open][1], L = []; for (let i = 0; i < 24; i++) { const h = (i + 5) % 24; L.push([h, op(h) ? R.at[HB(h)] : 0]); }
  return L.map(([h, v], i) => { if (!v) return [h, 0]; const a = L[(i + 23) % 24][1], b = L[(i + 1) % 24][1]; return [h, Math.max(0, (a + v * 2 + b) / ((a ? 1 : 0) + 2 + (b ? 1 : 0)))]; });
}
/* 1日の人数のグラフ。黒い線＝いっぱいになる人数 */
export function dayChart(H, cap, o = {}) {
  const W = 470, h = o.h || 150, L = 8, R = 8, T = 14, B = 22, hi = Math.max(cap * 1.12, ...H.map(x => x[1])) || 1, w = (W - L - R) / 24, Y = v => T + (1 - v / hi) * (h - T - B), yc = Y(cap);
  return `<div class="fig dayc"><svg viewBox="0 0 ${W} ${h}" role="img" aria-label="1日の、時間ごとの人数。いっぱいになるのは${n0(cap)}人">${H.map(([hr, v], i) => { const y = Y(v), over = v > cap; return `<g data-tip="${hr}時ごろ|${n0(v)}人"><rect x="${L + w * i}" y="${T}" width="${w}" height="${h - T - B}" fill="transparent"/><rect class="dh" data-i="${i}" x="${L + w * i + 1.5}" y="${y}" width="${w - 3}" height="${Math.max(0, Y(0) - y)}" rx="2" fill="${over ? '#d7263d' : '#2b4f86'}"/></g>${hr % 3 === 0 ? `<text x="${L + w * i + w / 2}" y="${h - 6}" text-anchor="middle">${hr}時</text>` : ''}`; }).join('')}<line x1="${L}" x2="${W - R}" y1="${Y(0)}" y2="${Y(0)}" stroke="#17191c"/><line x1="${L}" x2="${W - R}" y1="${yc}" y2="${yc}" stroke="#17191c" stroke-width="1.4" stroke-dasharray="5 4"/><text class="k" x="${W - R}" y="${yc - 5}" text-anchor="end">いっぱい ${n0(cap)}人</text></svg></div>`;
}
/* 会員の姿の帯：通っている／足が遠のいた／来ていない／休み。色だけに頼らず、順番と字でも分かるように */
export const memBar = (r, o = {}) => { const A = [['reg', r.reg], ['far', r.far], ['ghost', r.ghost], ['pz', r.pz || 0]].filter(x => x[1] > 0), t = A.reduce((a, x) => a + x[1], 0) || 1; return `<div class="mbar${o.c ? ' ' + o.c : ''}" role="img" aria-label="通っている人${r.reg}人、足が遠のいた人${r.far}人、来ていない人${r.ghost}人">${A.map(([k, v]) => `<i class="b_${k}" style="flex:${v / t}" data-tip="${{ reg: '通っている人', far: '足が遠のいた人', ghost: '来ていない人', pz: 'お休み中の人' }[k]}|${n0(v)}人">${v / t > .12 && !o.c ? n0(v) : ''}</i>`).join('')}</div>`; };
/* 会員ぜんぶの点。きょう来た人から、灯りがつく。さいごに、ずっと来ていない人が見える */
const dots = R => { const per = R.n <= 420 ? 1 : R.n <= 900 ? 2 : R.n <= 2100 ? 5 : 10, n = Math.round(R.n / per), g = Math.round(R.ghost / per); return `<div class="dts" id="dts" data-per="${per}" data-g="${g}" role="img" aria-label="会員${n0(R.n)}人のうち、きょう来たのは${n0(R.vday)}人">${'<i></i>'.repeat(Math.max(1, n))}</div><p class="lg dlg2"><span><i class="q d1"></i>きょう来た人</span><span><i class="q d0"></i>きょうは来なかった人</span><span><i class="q d2"></i>2か月、1回も来ていない人</span>${per > 1 ? `<span>点1つ＝${per}人</span>` : ''}</p>`; };
/* その日のひとこと：時間が来たら、下に出る */
function talks(R, S) {
  const O = [], c = i => R.cr[i], put = (h, t, k = '') => O.push([h, t, k]), op = D.OPEN[S.pol.open].b;
  if (op[0]) put(7, c(0) > .9 ? '朝7時。もう、マシンがいっぱい。' : R.at[0] > 4 ? '朝7時。いつもの人たちが、いつもの場所に。' : '朝7時。まだ、だれもいない。', c(0) > .9 ? 'r' : '');
  if (op[1]) put(13, c(1) > .85 ? 'お昼。学校のような、にぎやかさ。' : R.at[1] < 3 ? 'お昼。音楽だけが、鳴っている。' : `お昼。${n0(R.at[1])}人が、自分のペースで。`);
  if (S.pol.open === 3) put(18, `夕方6時。${n0(R.at[2])}人。あと1時間で、店をしめる。`); else if (op[3]) put(20, c(3) > 1 ? `夜8時。マシンの前に、列ができている。` : c(3) > .7 ? '夜8時。いちばん、にぎやかな時間。' : `夜8時。${n0(R.at[3])}人。もう少し、来てほしい。`, c(3) > 1 ? 'r' : '');
  const no = R.n - R.pz - R.came; put(23, no > R.came ? `今月、1度も来なかった会員が、${n0(no)}人。来た人より、多い。` : `今月、来た人は${n0(R.came)}人。1度も来なかった人は${n0(no)}人。`, no > R.came ? 'r' : ''); return O;
}
const HEAD = (R, L, t) => L.length > 1 ? `<div class="mh"><b>${G.month(L[0].m)}月〜${R.mo}月</b><span>${t}</span></div>` : `<div class="mh"><small>${R.y}年</small><b>${R.mo}月</b><span>${t}</span></div>`;
const FASTB = f => `<div class="row fst"><button class="sub" data-a="fast" aria-pressed="${!!f}">早送り</button><span class="nt">画面をさわると、先へ進みます</span></div>`;
/* o：stage sfx fact fast() calm hurry() stop() tap() X gymState barState notes n0 from first narrow */
export async function play(S, L, o) {
  const { stage, sfx } = o, R = L[L.length - 1], n = L.length, one = n === 1, k0 = () => (o.fast() ? .4 : 1), dk = $('#dk'), g = $('#g'), rest = async ms => { const t = performance.now(); while (performance.now() - t < ms * k0()) { if (o.hurry()) return true; await slp(24); } return false; }, d = plates(L), rows = d.L.filter(x => x.v > 0).sort((a, b) => b.v - a.v), H = hours(R, S.pol);
  g.dataset.scr = 'run'; dk.innerHTML = wj(`<div class="cb"><i class="clip" aria-hidden="true"></i><div class="pg mth">${HEAD(R, L, one ? 'の、ある1日' : 'の、ジム')}${one ? dayChart(H, R.cap) : `<ol class="mls">${L.map(r => `<li><span>${r.mo}月</span>${memBar(r)}<b>${n0(r.n)}<small>人</small></b></li>`).join('')}</ol><p class="lg">${stM('reg')}${stM('far')}${stM('ghost')}</p>`}<dl class="m2"><div><dt>${one ? 'いま、ジムにいる人' : '会員'}</dt><dd id="mnw">${ledN(one ? 0 : L[0].n0)}</dd></div><div><dt>${one ? 'きょう、来た人' : '売上の合計'}</dt><dd id="mvs">${one ? ledN(0) : ledYen(0)}</dd></div></dl>${one ? dots(R) : ''}<p class="mtx" id="mtx" aria-live="polite"></p>${FASTB(o.fast())}</div></div>`); o.tap();
  /* A：1日の早送り */
  if (!o.calm) {
    const DUR = one ? (o.first ? 6800 : 4600) : Math.min(6600, 1400 + n * 480); o.gymState(o.X, one ? { time: 'asa' } : {}); stage.show('gym'); stage.focus('gym', 'all'); await stage.wait('gym', 5000); sfx.play('belt'); const ms = DUR * k0(), T = one ? talks(R, S) : [], bars = $$('.dh'), li = $$('.mls li'), t0 = performance.now(); let ld = -1, ti = 0; const ds = one ? $$('#dts i') : [], per = +($('#dts')?.dataset.per || 1), gN = +($('#dts')?.dataset.g || 0), od = ds.map((e, i) => { let h = Math.imul(i + 1 + R.m * 977, 2654435761); h ^= h >>> 15; h = Math.imul(h, 2246822519); h ^= h >>> 13; return [h >>> 0, i]; }).sort((a, b) => a[0] - b[0]).map(x => ds[x[1]]); let lit = 0; const light = v => { const k = Math.min(od.length - gN, Math.round(v / per)); while (lit < k) od[lit++].className = 'on'; }; bars.forEach(e => e.classList.add('off')); li.forEach(e => e.classList.remove('on'));
    const tot = H.reduce((a, x) => a + x[1], 0) || 1; if (one) stage.play('gym', 'day', { by: R.at.map(x => Math.round(x)), cap: Math.round(R.cap), ms }); else stage.play('gym', 'day', { by: R.at.map(x => Math.round(x)), cap: Math.round(R.cap), ms: ms });
    await new Promise(done => { const f = () => { const p = o.hurry() ? 1 : Math.min(1, (performance.now() - t0) / ms); if (one) { const i = Math.min(23, Math.floor(p * 24)); if (i !== ld) { ld = i; bars.forEach((e, j) => e.classList.toggle('off', j > i)); $('#mnw').innerHTML = ledN(p >= 1 ? 0 : Math.round(H[i][1])); const cm = R.vday * H.slice(0, i + 1).reduce((a, x) => a + x[1], 0) / tot; light(cm); if (p >= 1 || i > 21) od.slice(od.length - gN).forEach(e => { e.className = 'gh'; }); $('#mvs').innerHTML = ledN(Math.round(cm)); if (i % 3 === 0 && p < 1) sfx.play('steps'); while (T[ti] && (H[i][0] >= T[ti][0] || i > 18)) { const e2 = $('#mtx'), b = document.createElement('span'); b.className = T[ti][2]; b.textContent = T[ti][1]; while (e2.children.length > 1) e2.firstChild.remove(); e2.append(b); ti++; if (i <= 18) break; } } } else { const i = Math.min(n - 1, Math.floor(p * n)); if (i !== ld) { ld = i; li.forEach((e, j) => e.classList.toggle('on', j <= i)); $('#mnw').innerHTML = ledN(L[i].n); $('#mvs').innerHTML = ledYen(L.slice(0, i + 1).reduce((a, r) => a + r.sales, 0)); sfx.play('pin'); } } if (p < 1) requestAnimationFrame(f); else done(); }; f(); });
    if (one && !o.hurry()) await rest(650); o.tap();
  }
  /* B：バーベル。重りがはまる → 持ち上がるか */
  const zz = { plates: rows.map(x => ({ k: x.k, t: x.n, yen: x.v })), men: { reg: R.reg, far: R.far, ghost: R.ghost } }, ratio = d.sales / Math.max(1, d.sum);
  if (!o.calm) {
    const hi = rows[0]?.v || 1; stage.bar({ ...zz, bare: true }); stage.show('bar'); stage.focus('bar', 'all');
    $('.cb', dk).innerHTML = wj(`<i class="clip" aria-hidden="true"></i><div class="pg mth">${HEAD(R, L, 'の、おもさ')}<p class="nt">1か月に出ていくお金が、重りになって、棒に、はまります。会費で、持ち上がるでしょうか。</p><ul class="pls">${rows.map(x => `<li id="p_${x.k}"><i style="--c:${PC[x.k]};--w:${cl(x.v / hi * 100, 3, 100)}%"></i><span>${x.n}</span><b>${man(x.v)}</b></li>`).join('')}</ul><dl class="m2"><div><dt>おもさ（出ていくお金）</dt><dd id="zw">${ledYen(0, 'r')}</dd></div><div><dt>力（会費などの売上）</dt><dd>${ledYen(d.sales)}</dd></div></dl><p class="mtx" id="zl" aria-live="polite"></p>${FASTB(o.fast())}</div>`);
    await stage.wait('bar', 4500); const ms = (o.first ? 4200 : 2700) * k0(), t0 = performance.now(); stage.play('bar', 'load', { ms }); let ld = -1, w = 0;
    await new Promise(done => { const f = () => { const p = o.hurry() ? 1 : Math.min(1, (performance.now() - t0) / ms), i = Math.min(rows.length - 1, Math.floor(p * rows.length)); while (ld < i) { ld++; $('#p_' + rows[ld].k)?.classList.add('on'); w += rows[ld].v; $('#zw').innerHTML = ledYen(w, 'r'); sfx.play('plate'); } if (p < 1) requestAnimationFrame(f); else done(); }; f(); });
    await rest(420); o.tap(); const up = d.left >= 0, zl = $('#zl'), white = R.lamp ?? (up ? 3 : 0), ph = stage.play('bar', 'lift', ratio, { white }); sfx.play('lift'); await Promise.race([ph, rest(o.first ? 5200 : 3600)]);
    sfx.play(up ? 'bell' : 'drop'); if (zl) { zl.innerHTML = up ? `<span class="g">持ち上がった。<b>${man(d.left)}</b>が、残りました。</span>` : `<span class="r">持ち上がらない。<b>${man(-d.left)}</b>、足りません。</span>`; } o.tap(); await rest(o.first ? 1700 : 1000); const wn = L.reduce((a, r) => a + r.quit, 0); if (wn && !o.hurry()) { stage.play('bar', 'fade', Math.min(12, wn)); sfx.play('fade'); await rest(900); } o.tap();
  } else { stage.bar(zz); stage.show('bar'); }
  /* C：記録カード */
  g.dataset.scr = 'rc'; dk.innerHTML = wj(`<div class="cb"><i class="clip" aria-hidden="true"></i><div class="pg mrc tn">${receipt(S, L, o, d)}</div><div class="nx"><button class="sub" data-a="fast" aria-pressed="${!!o.fast()}">早送り</button><button class="go" data-a="rcok" data-f>つぎへ</button></div></div>`); $('.nx .go', dk)?.focus({ preventScroll: true }); if (innerWidth < 900) scrollTo({ top: 0 });
}
/* やめたわけの、題 */
export const WHYN = { move: '引っこし・仕事が変わった', busy: 'いそがしくなった', rival: 'ほかの店に、うつった', notice: '「行っていない」と気づいた', fade: 'だんだん、足が遠のいた', crowd: 'こんでいて、使えない', fee: '会費が、高く感じた', ev: '出来事が、きっかけ', etc: 'そのほか' };
/* やめたわけを、人数の多い順に。合計は、いつも「やめた人」と同じ */
export const whys = (L, k = 9) => { const W = {}; for (const r of L) { for (const x in r.why || {}) W[x] = (W[x] || 0) + r.why[x]; const e = r.quit - r.quitN; if (e > 0) W.ev = (W.ev || 0) + e; } const A = Object.entries(W).filter(x => x[1] > .5).sort((a, b) => b[1] - a[1]); return A.length > k ? [...A.slice(0, k - 1), ['etc', A.slice(k - 1).reduce((a, x) => a + x[1], 0)]] : A; };
/* 今月の記録カード */
function receipt(S, L, o, d) {
  const R = L[L.length - 1], n = L.length, one = n === 1, sm = k => L.reduce((a, r) => a + (r[k] || 0), 0), off = sm('oneoff'), ct = sm('ct'), vp = sm('vatP'), left = d.left + off + ct - vp, once0 = L.flatMap(r => r.once || []).filter(x => Math.abs(x[1]) >= 1000), once = [...once0.slice(0, 6), ...(once0.length > 6 ? [[`ほか ${once0.length - 6}件`, once0.slice(6).reduce((a, x) => a + x[1], 0)]] : []), ...(ct ? [['お客さんから、あずかった消費税', ct]] : []), ...(vp ? [['あずかっていた消費税を、国に納めた', -vp]] : [])], jn = sm('join'), qt = sm('quit'), st = L[0].m ? S.hist[L[0].m - 1].n : L[0].n0 - L[0].join + L[0].quit - L[0].quitN, ex = R.n - st - jn + qt, wy = whys(L, 5);
  return `${HEAD(R, L, 'の、記録カード')}<p class="mbig"><small>通帳のお金は、</small>${left < 0 ? `<b class="r">${man(-left)}</b><span>へりました</span>` : `<b>${man(left)}</b><span>ふえました</span>`}</p>
<div class="mflow"><div><small>はじめ</small><b>${n0(st)}</b></div><i class="in">＋${n0(jn)}<small>入った</small></i>${ex ? `<i class="${ex > 0 ? 'in' : 'ou'}">${ex > 0 ? '＋' : '−'}${n0(Math.abs(ex))}<small>出来事で</small></i>` : ''}<i class="ou">−${n0(qt)}<small>やめた</small></i><div><small>いま</small><b>${n0(R.n)}</b></div></div>${memBar(R)}<p class="lg">${stM('reg', `通っている ${n0(R.reg)}人`)}${stM('far', `足が遠のいた ${n0(R.far)}人`)}${stM('ghost', `来ていない ${n0(R.ghost)}人`)}</p>
<p class="gyen"><span>会費${man(R.yen)}のうち、来ていない人の分</span><b>${man(R.gyen)}</b><i style="--w:${cl(R.gyen / Math.max(1, R.yen) * 100, 0, 100)}%"></i></p>
${wy.length ? `<h3><span>やめた人のわけ</span></h3><ul class="why">${wy.map(([k, v]) => `<li><span>${WHYN[k] || k}</span><i style="--w:${v / wy[0][1] * 100}%"></i><b>${n0(v)}人</b></li>`).join('')}</ul>` : ''}
${o.notes.length ? `<h3><span>${one ? '今月のこと' : 'この間のこと'}</span></h3><ul class="nts">${o.notes.map(([c, t]) => `<li class="${c}">${esc(t)}</li>`).join('')}</ul>` : ''}<h3><span>会費100円のゆくえ</span><small>売上 ${man(d.sales)}</small></h3>${yen100(d)}
${once.length ? `<h3><span>毎月ではない、お金の出入り</span></h3><ul class="onc">${once.map(([t, v]) => `<li><span>${esc(t)}</span><b class="${v < 0 ? 'r' : ''}">${v < 0 ? '−' : '＋'}${man(Math.abs(v))}</b></li>`).join('')}</ul>` : ''}${o.fact ? factCard(o.fact.k) : ''}`;
}
