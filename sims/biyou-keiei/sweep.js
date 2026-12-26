// 月のしめ：床に落ちた髪を、ほうきではくと、その月の結果が出る。そのあとの帳面＝売上の毛束を、出ていったお金で切っていく
import * as G from './engine.js'; import { esc, n0, cl, sgn, yen, dateOf } from './u.js'; import { hueOf, MEC, SCI, strip } from './tress.js'; import { sfx } from './sfx.js'; import { stage } from './stage.js';
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mix = (a, b, k) => a.map((x, i) => Math.round(x + (b[i] - x) * k)), css = (c, a = 1) => `rgba(${c.join(',')},${a})`;
/* 切った髪のかたまり（1つが、お客さん1人）。色ごとに5つの形を先に描いておく */
const TU = new Map();
function tufts(col) {
  if (TU.has(col)) return TU.get(col); const L = [], b = rgb(col), dk = mix(b, [16, 10, 16], .55), hi = mix(b, [255, 238, 220], .5);
  for (let k = 0; k < 6; k++) { const c = document.createElement('canvas'), r = rng(k * 71 + 5), W = 96, H = 60; c.width = W; c.height = H; const x = c.getContext('2d'), cv = (r() - .5) * 34, len = 50 + r() * 32, n = 13; x.lineCap = 'round';
    for (const sh of [1, 0]) for (let i = 0; i < n; i++) { const u = (i / (n - 1) - .5) * 2, y0 = 30 + u * 5 + (r() - .5) * 3, y1 = 30 + u * 9 + (r() - .5) * 6; x.strokeStyle = sh ? 'rgba(40,24,20,.13)' : css(mix(dk, mix(b, hi, r()), .35 + r() * .65)); x.lineWidth = sh ? 4 : 1.3 + r() * 1.1; x.beginPath(); x.moveTo(W / 2 - len / 2 + r() * 6, y0 + sh * 4); x.quadraticCurveTo(W / 2, (y0 + y1) / 2 + cv + sh * 4, W / 2 + len / 2 - r() * 9, y1 + sh * 4); x.stroke(); }
    L.push(c); }
  TU.set(col, L); return L;
}
/* 板の床 */
function floor(w, h, d) {
  const c = document.createElement('canvas'); c.width = w * d; c.height = h * d; const x = c.getContext('2d'), r = rng(9); x.scale(d, d); const ph = Math.max(34, h / 7);
  for (let y = 0, j = 0; y < h; y += ph, j++) { let X = -r() * 200; while (X < w) { const L = 190 + r() * 210, t = r(), b = mix([214, 190, 160], [190, 160, 128], t); x.fillStyle = css(b); x.fillRect(X, y, L, ph); for (let i = 0; i < 9; i++) { x.strokeStyle = `rgba(120,86,60,${.05 + r() * .09})`; x.lineWidth = .6 + r(); const Y = y + r() * ph; x.beginPath(); x.moveTo(X, Y); x.bezierCurveTo(X + L * .3, Y + (r() - .5) * 7, X + L * .7, Y + (r() - .5) * 7, X + L, Y); x.stroke(); } x.strokeStyle = 'rgba(84,56,40,.34)'; x.lineWidth = 1; x.strokeRect(X + .5, y + .5, L, ph); X += L; } }
  let g = x.createRadialGradient(w * .55, h * .3, 20, w * .55, h * .4, Math.max(w, h) * .8); g.addColorStop(0, 'rgba(255,244,226,.42)'); g.addColorStop(.6, 'rgba(255,240,224,0)'); g.addColorStop(1, 'rgba(44,22,34,.34)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  g = x.createLinearGradient(0, 0, 0, h * .3); g.addColorStop(0, 'rgba(33,20,30,.4)'); g.addColorStop(1, 'rgba(33,20,30,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h * .3); return c;
}
/* ほうき（上から見た、幅の広いほうき） */
function broom(x, X, h, k) {
  const r = rng(3), t = h * .03, b = h * .97; x.save(); x.shadowColor = 'rgba(30,16,24,.4)'; x.shadowBlur = 16; x.shadowOffsetX = -6; x.shadowOffsetY = 8;
  x.lineCap = 'round'; x.strokeStyle = '#8a6440'; x.lineWidth = 15; x.beginPath(); x.moveTo(X - 24, h * .5); x.lineTo(X - 24 - h * .9, h * 1.32); x.stroke(); x.strokeStyle = '#c79a66'; x.lineWidth = 5; x.beginPath(); x.moveTo(X - 26, h * .49); x.lineTo(X - 28 - h * .9, h * 1.3); x.stroke();
  const g = x.createLinearGradient(X - 38, 0, X, 0); g.addColorStop(0, '#4a2a45'); g.addColorStop(.4, '#7a4470'); g.addColorStop(1, '#3a1f36'); x.fillStyle = g; x.beginPath(); x.roundRect(X - 38, t, 34, b - t, 9); x.fill(); x.restore();
  for (let i = 0; i < h * 1.1; i++) { const y = t + 5 + (b - t - 10) * r(), l = 22 + r() * 13 + k * 9 * r(); x.strokeStyle = r() < .5 ? '#c7a06a' : r() < .5 ? '#9b7343' : '#e6c896'; x.lineWidth = 1 + r(); x.beginPath(); x.moveTo(X - 5, y); x.quadraticCurveTo(X + l * .6, y + (r() - .5) * 3, X + l, y - k * 7 + (r() - .5) * 9); x.stroke(); }
}
const eo = k => 1 - (1 - k) ** 3, io = k => k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2;
/* はく動き：3回にわけて、すすむ */
const push = k => { const S = [[0, .4, 0, .36], [.4, .47, .36, .33], [.47, .76, .33, .74], [.76, .82, .74, .71], [.82, 1, .71, 1.12]]; for (const [a, b, p, q] of S) if (k <= b) return p + (q - p) * io((k - a) / (b - a)); return 1.12; };
export function sweep(el, S, L, o = {}) {
  return new Promise(res => {
    const sum = k => L.reduce((a, b) => a + (b[k] || 0), 0), sv = Math.round(sum('served')), sl = sum('sales'), net = sum('net') + sum('oneoff'), T0 = o.fast ? 260 : Math.min(2900, 1750 + L.length * 130), T1 = o.fast ? 240 : 1500, R = L[0];
    el.innerHTML = `<canvas class="flr"></canvas><div class="day"></div><div class="cnt"><small>切った人</small><b>0</b><i>人</i></div><div class="res"><dl><dt>${L.length > 1 ? `${L.length}か月の売上` : '売上'}</dt><dd>${n0(sl)}<i>円</i></dd></dl><dl class="big ${net < 0 ? 'r' : ''}"><dt>残ったお金</dt><dd>${net < 0 ? '−' : '＋'}${n0(Math.abs(net))}<i>円</i></dd></dl></div>${o.fact ? `<p class="fct"><i>実データ</i>${esc(o.fact.t)}　<b>${esc(o.fact.big)}${esc(o.fact.unit)}</b></p>` : ''}`; el.hidden = false;
    const c = el.querySelector('canvas'), w = el.clientWidth, h = el.clientHeight, d = Math.min(1.75, devicePixelRatio || 1), x = c.getContext('2d'), rv = el.querySelector('.res'), dy = el.querySelector('.day'), cb = el.querySelector('.cnt b'); c.width = w * d; c.height = h * d; x.scale(d, d); const fl = floor(w, h, d), pile = document.createElement('canvas'); pile.width = c.width; pile.height = c.height; const px = pile.getContext('2d'); px.scale(d, d);
    // だれの髪が、何人ぶん
    const W = {}; for (const r of L) for (const p of r.ppl) W[p.id] = (W[p.id] || 0) + p.v; const ids = Object.keys(W), tot = ids.reduce((a, k) => a + W[k], 0) || 1, N = Math.min(w < 600 ? 420 : 720, sv), r = rng(S.seed + R.m), z = cl(Math.sqrt(w * h / 420000), .55, 1.15), H = [];
    for (let i = 0; i < N; i++) { let u = r() * tot, id = ids[0]; for (const k of ids) if ((u -= W[k]) <= 0) { id = k; break; } const col = id === 'me' ? MEC : hueOf({ id }); H.push({ im: tufts(col)[Math.floor(r() * 6)], X: w * (.02 + .93 * r()), Y: h * (.17 + .78 * r()), a: r() * 6.3, s: z * (.62 + r() * .5), t: Math.pow(r(), .85) * (T0 - 430), dx: (r() - .5) * 90, k: r(), q: r() }); }
    H.sort((a, b) => a.t - b.t); let t0 = 0, li = 0, ph = 0, sn = 0, sw = 0, done = 0; const put = (g, e, X, Y, a, s, al) => { g.save(); g.translate(X, Y); g.rotate(a); g.globalAlpha = al; g.drawImage(e.im, -48 * s, -30 * s, 96 * s, 60 * s); g.restore(); };
    const end = () => { if (done) return; done = 1; setTimeout(() => { el.classList.add('out'); setTimeout(() => { el.hidden = true; el.classList.remove('out'); el.innerHTML = ''; res(); }, o.fast ? 30 : 240); }, o.hurry?.() || o.fast ? 60 : 760); };
    const f = t => {
      t0 ||= t; let e = t - t0; if (o.hurry?.() && e < T0 + T1) { t0 = t - (T0 + T1 + 1); e = T0 + T1 + 1; }
      const k1 = Math.min(1, e / T0), k2 = cl((e - T0) / T1), i = Math.min(L.length - 1, Math.floor(k1 * L.length)), kk = Math.min(1, k1 * L.length - i), dn = new Date(G.year(L[i].m), L[i].mo, 0).getDate(), dd = Math.min(dn, 1 + Math.floor(kk * dn));
      dy.innerHTML = `${G.year(L[i].m)}年${L[i].mo}月<b>${dd}<small>日</small></b>`; cb.textContent = n0(sv * k1); const p = k1 < .42 ? 0 : k1 < .72 ? 1 : 2; if (p !== ph) { ph = p; o.time?.(p); } if (k1 < 1 && Math.floor(k1 * 3) >= sn) { sn++; sfx.play('snips'); stage.pulse('snip'); }
      x.drawImage(fl, 0, 0, w, h);
      if (!k2) { while (li < H.length && H[li].t + 430 <= e) { put(px, H[li], H[li].X, H[li].Y, H[li].a, H[li].s, 1); li++; } x.drawImage(pile, 0, 0, w, h); for (let j = li; j < H.length && H[j].t < e; j++) { const q = H[j], v = cl((e - q.t) / 430), y = eo(v); put(x, q, q.X - q.dx * (1 - y), q.Y - h * .75 * (1 - v * v * .35 - v * .65), q.a - 2.4 * (1 - y), q.s * (1.25 - .25 * v), Math.min(1, v * 3)); } }
      else { const bx = -60 + (w + 120) * push(k2), v = push(Math.min(1, k2 + .02)) - push(k2); if (sw < 3 && k2 > [0, .47, .82][sw]) { sw++; sfx.play('sweep'); } for (const q of H) { const fr = bx + 14 + q.q * (30 + 26 * k2), m = q.X < fr; if (m) { q.X = fr; q.Y += ((q.k - .5) * h * .9 + h * .52 - q.Y) * .035; q.a += v * 14 * (q.k - .3); } put(x, q, q.X, q.Y, q.a, q.s, 1); } broom(x, bx, h, cl(v * 60)); rv.style.setProperty('--x', cl((bx - 30) / w) * 100 + '%'); }
      if (e < T0 + T1) requestAnimationFrame(f); else { rv.style.setProperty('--x', '100%'); el.classList.add('done'); sfx.play(net < 0 ? 'bad' : 'coin'); if (net >= 0) stage.pulse('coin'); end(); }
    };
    if (o.calm) { x.drawImage(fl, 0, 0, w, h); rv.style.setProperty('--x', '100%'); cb.textContent = n0(sv); dy.innerHTML = `${G.year(R.m)}年${R.mo}月`; return end(); } requestAnimationFrame(f);
  });
}

/* 帳面：いちばん上が売上の毛束。出ていったお金のぶんだけ、右から切られていく。さいごにのこった長さが、今月の残り */
export function book(S, L, notes, btn) {
  const R = L[L.length - 1], n = L.length, sum = k => L.reduce((a, b) => a + (b[k] || 0), 0), ln = {}, on = {}; for (const r of L) { for (const [k, l, v] of r.line) (ln[k] ||= [l, 0])[1] += v; for (const [l, v] of r.once) on[l] = (on[l] || 0) + v; }
  const sales = sum('sales'), net = sum('net') + sum('oneoff'), rows = [...Object.values(ln).map(([l, v]) => [esc(l), -v]), ['借りたお金の返済', -sum('prin')], ['あなたの生活費', -sum('live')], ['税金<small>1年分をまとめて</small>', -sum('tax')], ['消費税<small>1年分</small>', -sum('ct')], ...Object.entries(on).map(([l, v]) => [esc(l), v])].filter(x => Math.abs(x[1]) >= 1);
  let v = sales, lo = Math.min(0, sales), hi = Math.max(1, sales); for (const [, d] of rows) { v += d; lo = Math.min(lo, v); hi = Math.max(hi, v); } const X = a => (a - lo) / (hi - lo) * 100, Z = X(0), seg = (a, b, c) => b - a > .05 ? `<i class="${c}" style="left:${a.toFixed(2)}%;width:${(b - a).toFixed(2)}%"></i>` : '';
  let i = 0, run = sales; const row = (l, b, t, c = '') => `<div class="wf ${c}" style="--i:${i++}"><span>${l}</span><span class="b" style="--z:${Z}%">${b}</span><b>${t}</b></div>`;
  let h = row(`売上<small>のべ${n0(sum('served'))}人</small>`, seg(Z, X(sales), 'k'), n0(sales), 'tt'); for (const [l, d] of rows) { const a = run, b = run + d; run = b; const top = Math.max(a, b), low = Math.min(a, b); h += row(l, seg(Z, X(Math.max(0, d < 0 ? b : a)), 'k') + (d < 0 ? seg(X(Math.max(0, low)), X(Math.max(0, top)), 'x') : seg(X(Math.max(0, low)), X(Math.max(0, top)), 'u')) + (b < 0 ? seg(X(b), Z, 'm') : ''), (d < 0 ? '−' : '＋') + n0(Math.abs(d)), d > 0 ? 'up' : ''); }
  h += row(n > 1 ? '合わせて残ったお金' : '今月の残り', net < 0 ? seg(X(net), Z, 'm') : seg(Z, X(net), 'k'), (net < 0 ? '−' : '＋') + n0(Math.abs(net)), 'fin ' + (net < 0 ? 'r' : ''));
  const nw = sum('nw'), kp = L.reduce((a, b) => a + b.conv * b.nw, 0);
  return { rows: i, net, html: `<div class="sh" data-a="rush"><div class="bk pr0"><div class="pap" style="--hair:url(${strip('#5b2a55')})"><div class="tg ${net < 0 ? 'a' : 'k'}"><i></i>${net < 0 ? '赤字' : '黒字'}</div><h2>${n > 1 ? `${dateOf(L[0].m)}〜${G.month(R.m)}月` : `${G.month(R.m)}月`}のしめ<small>${esc(G.nm(S))}　営業 ${Math.round(L.reduce((a, b) => a + b.cap.days, 0))}日</small></h2>
<div class="wfs">${h}</div><p class="tot"><span>通帳の残り</span><b class="${S.cash < 0 ? 'r' : ''}">${yen(S.cash)}</b></p>
<p class="nwk">はじめて来た人 <b>${n0(nw)}人</b>。そのうち、また来てくれそうな人 <b>${n0(kp)}人</b>（${nw >= 1 ? Math.round(kp / nw * 100) : 0}％）。</p></div>
<div class="rs">${notes.length ? `<ul class="memo2">${notes.slice(0, 9).map(x => Array.isArray(x) ? `<li class="${x[0]}">${esc(x[1])}</li>` : `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<button class="go" data-a="rcok" data-f>${btn}</button></div></div></div>` };
}
