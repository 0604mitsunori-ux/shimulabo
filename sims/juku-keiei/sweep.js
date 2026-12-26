// 月のしめ：夜の机に、生徒1人ずつの答案がとどく。赤ペンが、1枚ずつ採点していく。そのあとの帳面＝その月のお金の答案（方眼の1ますが、決まった額）
import * as G from './engine.js'; import * as D from './data.js'; import { esc, n0, cl, yen, dateOf, man } from './u.js'; import { sfx } from './sfx.js'; import { stage } from './stage.js'; import { mark, rng } from './lamp.js';
/* 答案の紙。6つの型を先に描いておく */
let PAP = null; const PW = 92, PH = 122;
function papers() {
  if (PAP) return PAP; PAP = []; for (let k = 0; k < 6; k++) {
    const c = document.createElement('canvas'); c.width = PW * 2; c.height = PH * 2; const x = c.getContext('2d'), r = rng(k * 53 + 11); x.scale(2, 2);
    x.fillStyle = ['#fbf8ee', '#f8f4e6', '#fdfbf4', '#f6f1e2', '#fbf7ea', '#f9f6ec'][k]; x.fillRect(0, 0, PW, PH); x.strokeStyle = 'rgba(36,66,124,.5)'; x.lineWidth = .8; x.strokeRect(6, 6, PW - 12, 11); x.beginPath(); x.moveTo(PW * .62, 6); x.lineTo(PW * .62, 17); x.stroke();
    x.fillStyle = 'rgba(36,66,124,.62)'; x.fillRect(9, 9.5, 15, 1.8); x.fillRect(9, 12.6, 9, 1.4); x.strokeStyle = 'rgba(40,44,60,.72)'; x.lineWidth = 1; x.lineCap = 'round'; x.beginPath(); for (let i = 0; i < 4; i++) { const a = 29 + i * 5.2; x.moveTo(a, 9 + r() * 2); x.lineTo(a + 3, 14 - r() * 2); x.moveTo(a + 3, 9.5); x.lineTo(a + .5, 13.5); } x.stroke();
    for (let i = 0; i < 7; i++) { const y = 24 + i * 13.4; x.fillStyle = 'rgba(36,66,124,.6)'; x.fillRect(7, y, 4, 4); x.fillStyle = 'rgba(36,66,124,.34)'; x.fillRect(14, y + 1, 22 + r() * 26, 1.7); if (r() < .6) x.fillRect(14, y + 4.6, 12 + r() * 20, 1.5); x.strokeStyle = 'rgba(36,66,124,.4)'; x.lineWidth = .7; x.strokeRect(PW - 27, y - 1.5, 20, 9);
      x.strokeStyle = 'rgba(38,42,58,.78)'; x.lineWidth = 1.05; x.beginPath(); let a = PW - 24, b = y + 3; x.moveTo(a, b); for (let j = 0; j < 5; j++) { x.quadraticCurveTo(a + 1.5, b - 4 + r() * 7, a + 3, b + (r() - .5) * 3); a += 3; } x.stroke(); if (r() < .35) { x.beginPath(); x.moveTo(15, y + 8); for (let j = 0; j < 9; j++) x.lineTo(15 + j * 3.4, y + 7.6 + (r() - .5) * 2.2); x.stroke(); } }
    PAP.push(c); }
  return PAP;
}
/* 赤ペンのしるし。0× 1△ 2○ 3花まる。線の途中まで描ける */
const MP = [[[[12, 13], [49, 49]], [[48, 11], [11, 50]]], [[[31, 9], [8, 48], [54, 47], [29, 7]]], [Array.from({ length: 34 }, (_, i) => { const a = -1.5 - i / 33 * 6.7, q = 22 + Math.sin(i * .4) * 1.4; return [31 + Math.cos(a) * q, 30 + Math.sin(a) * q * .95]; })], [Array.from({ length: 40 }, (_, i) => { const a = i / 39 * 15, q = 2 + i / 39 * 16; return [30 + Math.cos(a) * q, 30 + Math.sin(a) * q]; }), Array.from({ length: 66 }, (_, i) => { const a = i / 65 * 6.5, q = 22.5 + Math.abs(Math.sin(a * 4)) * 5.5; return [30 + Math.cos(a) * q, 30 + Math.sin(a) * q]; })]];
function stroke(g, k, p, w = 3.2) { const P = MP[k], n = P.reduce((a, b) => a + b.length - 1, 0); let left = n * p, tip = null; g.strokeStyle = '#d9362b'; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; for (const L of P) { if (left <= 0) break; g.beginPath(); g.moveTo(L[0][0], L[0][1]); for (let i = 1; i < L.length && left > 0; i++, left--) { const q = Math.min(1, left), a = L[i - 1], b = L[i]; tip = [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q]; g.lineTo(tip[0], tip[1]); } g.stroke(); } return tip; }
/* 夜の机：木目と、スタンドの光の輪 */
function desk(w, h, d) {
  const c = document.createElement('canvas'); c.width = w * d; c.height = h * d; const x = c.getContext('2d'), r = rng(21); x.scale(d, d); x.fillStyle = '#6d4a30'; x.fillRect(0, 0, w, h);
  const ph = Math.max(70, h / 5); for (let y = -10, j = 0; y < h; y += ph, j++) { x.fillStyle = ['#74502f', '#6a462b', '#785434', '#6f4b2e', '#66442a'][j % 5]; x.fillRect(0, y, w, ph); for (let i = 0; i < 26; i++) { const Y = y + r() * ph; x.strokeStyle = `rgba(${r() < .5 ? '40,22,12' : '190,140,92'},${.05 + r() * .1})`; x.lineWidth = .6 + r() * 1.6; x.beginPath(); x.moveTo(-10, Y); x.bezierCurveTo(w * .3, Y + (r() - .5) * 16, w * .7, Y + (r() - .5) * 16, w + 10, Y + (r() - .5) * 8); x.stroke(); } x.fillStyle = 'rgba(24,12,8,.42)'; x.fillRect(0, y + ph - 1.6, w, 1.6); }
  let g = x.createRadialGradient(w * .5, h * .36, 10, w * .5, h * .46, Math.max(w, h) * .74); g.addColorStop(0, 'rgba(255,214,140,.56)'); g.addColorStop(.38, 'rgba(255,190,104,.24)'); g.addColorStop(.7, 'rgba(24,22,44,.34)'); g.addColorStop(1, 'rgba(10,14,34,.86)'); x.fillStyle = g; x.fillRect(0, 0, w, h); return c;
}
/* 赤ペン（先が X,Y） */
function pen(g, X, Y, z, a = -.62) {
  g.save(); g.translate(X, Y); g.rotate(a); g.scale(z, z); g.save(); g.globalAlpha = .3; g.fillStyle = '#1a0e08'; g.beginPath(); g.ellipse(74, 22, 78, 6, .12, 0, 7); g.fill(); g.restore();
  let q = g.createLinearGradient(0, -8, 0, 8); q.addColorStop(0, '#ff8d78'); q.addColorStop(.35, '#dc3a2c'); q.addColorStop(1, '#8c1a14'); g.fillStyle = '#3a1410'; g.beginPath(); g.moveTo(0, 0); g.lineTo(9, -2.4); g.lineTo(9, 2.4); g.fill(); g.fillStyle = '#e9e3d4'; g.beginPath(); g.moveTo(8, -2.6); g.lineTo(26, -7); g.lineTo(26, 7); g.lineTo(8, 2.6); g.fill(); g.fillStyle = q; g.beginPath(); g.roundRect(25, -7.6, 112, 15.2, 5); g.fill(); g.fillStyle = 'rgba(255,255,255,.45)'; g.fillRect(32, -5, 96, 2.2); g.fillStyle = '#f0e9d8'; g.fillRect(92, -7.6, 4, 15.2); g.fillStyle = '#7d1712'; g.beginPath(); g.roundRect(134, -6.4, 12, 12.8, 4); g.fill(); g.restore();
}
const eo = k => 1 - (1 - k) ** 3, io = k => k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2;
const ofSat = v => v >= 74 ? 3 : v >= 56 ? 2 : v >= 40 ? 1 : 0;
export function sweep(el, S, L, o = {}) {
  return new Promise(res => {
    const sum = k => L.reduce((a, b) => a + (b[k] || 0), 0), km = Math.round(L.reduce((a, b) => a + b.koma * 4.3, 0)), sl = sum('sales'), net = sum('net') + sum('oneoff'), T0 = o.fast ? 300 : Math.min(3300, 2100 + L.length * 120), T1 = o.fast ? 260 : 1150, R = L[0], E = L[L.length - 1], nm = net >= 3e5 ? 3 : net >= 0 ? 2 : net > -1.5e5 ? 1 : 0;
    el.innerHTML = `<canvas class="flr"></canvas><div class="day"></div><div class="cnt"><small>教えたコマ</small><b>0</b></div><div class="res"><dl><dt>${L.length > 1 ? `${L.length}か月の売上` : '売上'}</dt><dd>${n0(sl)}<i>円</i></dd></dl><dl class="big ${net < 0 ? 'r' : ''}"><dt>残ったお金</dt><dd>${net < 0 ? '−' : '＋'}${n0(Math.abs(net))}<i>円</i></dd></dl>${mark(nm, 'dw')}</div>${o.fact ? `<p class="fct"><i>実データ</i>${esc(o.fact.t)}　<b>${esc(o.fact.big)}${esc(o.fact.unit)}</b></p>` : ''}`; el.hidden = false;
    const c = el.querySelector('canvas'), w = el.clientWidth, h = el.clientHeight, d = Math.min(1.75, devicePixelRatio || 1), x = c.getContext('2d'), dy = el.querySelector('.day'), cb = el.querySelector('.cnt b'), sp = w < 600; c.width = w * d; c.height = h * d; x.scale(d, d); const bg = desk(w, h, d), PP = papers(), done0 = document.createElement('canvas'); done0.width = c.width; done0.height = c.height; const px = done0.getContext('2d'); px.scale(d, d);
    // 答案は、生徒1人に1枚（やめた子・卒業した子の分も）。しるしは、おうちの人の満足
    const kids = [...S.st.map(s => ofSat(s.sat)), ...(E.quit || []).map(() => 0), ...(E.out || []).map(s => s.ps ? 3 : 2)], N = Math.min(sp ? 54 : 96, Math.max(1, kids.length)), r = rng((S.seed || 1) + R.m * 7), z = cl(Math.sqrt(w * h / 330000), .62, 1.25) * (N < 14 ? 1.25 : N < 30 ? 1.08 : .9), H = [], col = Math.max(2, Math.round(Math.sqrt(N * w / h * 1.25))), rw = Math.ceil(N / col);
    const pick = i => kids[Math.floor(i * kids.length / N)] ?? 2; for (let i = 0; i < N; i++) { const q = i % col, y = Math.floor(i / col), m = Math.min(col, N - y * col); H.push({ X: w * .5 + (q - (m - 1) / 2) * w * .86 / col + (r() - .5) * 26, Y: h * .2 + (y + .5) / rw * h * .68 + (r() - .5) * 20, a: (r() - .5) * .36, k: Math.floor(r() * 6), m: pick(i), t: i / N * (T0 - 620) + r() * 60 }); }
    if (!S.st.length && !kids.length) H.length = 0; const TF = 360, TM = Math.max(130, Math.min(330, (T0 - 620) / N * 1.6)); let t0 = 0, li = 0, ph = 0, sn = 0, fin = 0, sh = 0, P = [w * .7, h * .5];
    const sheet = (g, e, X, Y, a, s, p) => { g.save(); g.translate(X, Y); g.rotate(a); g.scale(s, s); g.shadowColor = 'rgba(20,10,6,.45)'; g.shadowBlur = 9; g.shadowOffsetY = 5; g.drawImage(PP[e.k], -PW / 2, -PH / 2, PW, PH); g.shadowColor = 'transparent'; let tip = null; if (p > 0) { g.translate(-PW * .36, -PH * .29); g.scale(1.12, 1.12); tip = stroke(g, e.m, p); } g.restore(); return tip && [X + (Math.cos(a) * (tip[0] * 1.12 - PW * .36) - Math.sin(a) * (tip[1] * 1.12 - PH * .29)) * s, Y + (Math.sin(a) * (tip[0] * 1.12 - PW * .36) + Math.cos(a) * (tip[1] * 1.12 - PH * .29)) * s]; };
    const end = () => { if (fin) return; fin = 1; setTimeout(() => { el.classList.add('out'); setTimeout(() => { el.hidden = true; el.classList.remove('out', 'sh', 'done'); el.innerHTML = ''; res(); }, o.fast ? 30 : 240); }, o.hurry?.() || o.fast ? 60 : 900); };
    const f = t => {
      t0 ||= t; let e = t - t0; if (o.hurry?.() && e < T0 + T1) { t0 = t - (T0 + T1 + 1); e = T0 + T1 + 1; }
      const k1 = Math.min(1, e / T0), k2 = cl((e - T0) / T1, 0, 1), i = Math.min(L.length - 1, Math.floor(k1 * L.length)), kk = Math.min(1, k1 * L.length - i), dn = new Date(G.year(L[i].m), L[i].mo, 0).getDate(), dd = Math.min(dn, 1 + Math.floor(kk * dn));
      dy.innerHTML = `${G.year(L[i].m)}年${L[i].mo}月<b>${dd}<small>日</small></b>`; cb.textContent = n0(km * k1); const p = k1 < .34 ? 0 : k1 < .66 ? 1 : 2; if (p !== ph) { ph = p; o.time?.(p); } if (k1 < 1 && Math.floor(k1 * 5) >= sn) { sn++; sfx.play('pen'); if (sn % 2) stage.pulse('maru'); }
      x.drawImage(bg, 0, 0, w, h); while (li < H.length && H[li].t + TF + TM <= e) { sheet(px, H[li], H[li].X, H[li].Y, H[li].a, z, 1); li++; }
      const fold = eo(k2); if (!k2) x.drawImage(done0, 0, 0, w, h); let tip = null;
      if (k2) { for (let j = 0; j < H.length; j++) { const q = H[j], u = io(cl(k2 * 1.7 - (j / H.length) * .55, 0, 1)); sheet(x, q, q.X + (w * .5 + (q.k - 2.5) * 5 - q.X) * u, q.Y + (h * .42 + (q.k % 3 - 1) * 5 - q.Y) * u, q.a * (1 - u * .72), z * (1 + u * .18), 1); } }
      else for (let j = li; j < H.length && H[j].t < e; j++) { const q = H[j], v = cl((e - q.t) / TF, 0, 1), y = eo(v), m = cl((e - q.t - TF) / TM, 0, 1), tp = sheet(x, q, q.X + (w * .3) * (1 - y), q.Y - h * .8 * (1 - y), q.a + 1.1 * (1 - y), z * (1.35 - .35 * v), m); if (tp && m < 1) tip = tp; }
      const nx = tip || (k2 ? [w * .5 + w * .55 * fold, h * .42 + h * .5 * fold] : H[li] ? [H[li].X + 20, H[li].Y + 10] : P); P = [P[0] + (nx[0] - P[0]) * (tip ? .72 : .2), P[1] + (nx[1] - P[1]) * (tip ? .72 : .2)]; if (H.length) pen(x, P[0], P[1], cl(z * 1.1, .8, 1.35));
      if (k2 > .4 && !sh) { sh = 1; el.classList.add('sh'); sfx.play('paper'); } if (k2 > .72 && sh === 1) { sh = 2; sfx.play('pen'); }
      if (e < T0 + T1) requestAnimationFrame(f); else { el.classList.add('sh', 'done'); sfx.play(net < 0 ? 'bad' : 'coin'); if (net >= 0) stage.pulse('coin'); end(); }
    };
    if (o.calm) { x.drawImage(bg, 0, 0, w, h); H.forEach(q => sheet(x, q, q.X, q.Y, q.a, z, 1)); el.classList.add('sh', 'done'); cb.textContent = n0(km); dy.innerHTML = `${G.year(E.m)}年${E.mo}月`; return end(); } requestAnimationFrame(f);
  });
}

/* 赤ペンのひとこと。その月に、いちばん大事だったこと */
function say(S, L) {
  const R = L[L.length - 1], net = L.reduce((a, b) => a + b.net + (b.oneoff || 0), 0), rent = R.line.find(x => x[0] === 'rent')?.[2] || 0, t2 = L.reduce((a, b) => a + b.t2, 0), jn = L.reduce((a, b) => a + b.join.length, 0), qt = L.reduce((a, b) => a + b.quit.length, 0), g3 = R.gn[5];
  if (R.exam?.k === 'koko') return R.out.length > R.n * .5 ? `${R.out.length}人が卒業。教室の灯りが、いっきにへりました。` : `${R.exam.n}人の入試が、終わりました。おつかれさまでした。`;
  if (R.mo === 4 && jn) return `新しい子が、${jn}人。名前を、早くおぼえましょう。`; if (t2 > rent * 1.2 && rent) return `講習のお金が、家賃の約${Math.max(1, Math.round(t2 / rent))}か月ぶんになりました。`;
  if (R.cap.short > .1) return '教える人が、足りません。いちばん先にこまるのは、生徒です。'; if (qt > jn && qt > 1) return `やめた子が、${qt}人。わけを、1人ずつ思い出してみましょう。`; if ((R.mo === 1 || R.mo === 2) && g3 > R.n * .3) return `中3が${g3}人。3月に、いっせいにいなくなります。`;
  if (!R.n) return 'いま、生徒が1人もいません。まず、知ってもらいましょう。'; if (net < 0 && S.cash > 0 && R.n < 15) return '灯りが、まだ少なめ。赤字の月は、これからも続きます。'; if (net < 0) return 'もう一度、見なおしましょう。つかいすぎは、どこ？'; if (R.gain > .5) return '学力が、よくのびています。この調子！'; if (R.sat > 72) return 'おうちの人が、とてもよろこんでいます。'; return jn ? `新しい子が、${jn}人入りました。` : 'まずまずの1か月でした。';
}
/* 帳面：お金の答案。いちばん上が売上。出ていったお金のぶんだけ、赤い線で消していく */
export function book(S, L, notes, btn) {
  const R = L[L.length - 1], n = L.length, sum = k => L.reduce((a, b) => a + (b[k] || 0), 0), ln = {}, on = {}; for (const r of L) { for (const [k, l, v] of r.line) (ln[k] ||= [l, 0])[1] += v; for (const [l, v] of r.once) on[l] = (on[l] || 0) + v; }
  const sales = sum('sales'), net = sum('net') + sum('oneoff'), rows = [...Object.values(ln).map(([l, v]) => [esc(l), -v]), ['借りたお金の返済', -sum('prin')], ['あなたの生活費', -sum('live')], ['税金<small>1年分をまとめて</small>', -sum('tax')], ['消費税<small>1年分</small>', -sum('ct')], ...Object.entries(on).map(([l, v]) => [esc(l), v])].filter(x => Math.abs(x[1]) >= 1);
  let v = sales, lo = Math.min(0, sales), hi = Math.max(1, sales); for (const [, d] of rows) { v += d; lo = Math.min(lo, v); hi = Math.max(hi, v); } const span = hi - lo, unit = [5e3, 1e4, 2e4, 5e4, 1e5, 2e5, 5e5, 1e6].find(u => span / u <= 32) || 2e6, X = a => (a - lo) / span * 100, Z = X(0), seg = (a, b, c) => b - a > .05 ? `<i class="${c}" style="left:${a.toFixed(2)}%;width:${(b - a).toFixed(2)}%"></i>` : '';
  let i = 0, run = sales; const row = (l, b, t, c = '') => `<div class="wf ${c}" style="--i:${i++}"><span>${l}</span><span class="b" style="--z:${Z}%">${b}</span><b>${t}</b></div>`;
  let h = row(`売上<small>生徒 ${n0(R.n0)}人${sum('t2') ? '・講習' : ''}</small>`, seg(Z, X(sales), 'k'), n0(sales), 'tt'); for (const [l, d] of rows) { const a = run, b = run + d; run = b; const top = Math.max(a, b), low = Math.min(a, b); h += row(l, seg(Z, X(Math.max(0, d < 0 ? b : a)), 'k') + (d < 0 ? seg(X(Math.max(0, low)), X(Math.max(0, top)), 'x') : seg(X(Math.max(0, low)), X(Math.max(0, top)), 'u')) + (b < 0 ? seg(X(b), Z, 'm') : ''), (d < 0 ? '−' : '＋') + n0(Math.abs(d)), d > 0 ? 'up' : ''); }
  h += row(n > 1 ? '合わせて残ったお金' : '今月の残り', net < 0 ? seg(X(net), Z, 'm') : seg(Z, X(net), 'k'), (net < 0 ? '−' : '＋') + n0(Math.abs(net)), 'fin ' + (net < 0 ? 'r' : ''));
  const ask = sum('ask'), jn = L.reduce((a, b) => a + b.join.length, 0), qt = L.reduce((a, b) => a + b.quit.length, 0), nm = net >= 3e5 * n ? 3 : net >= 0 ? 2 : net > -1.5e5 * n ? 1 : 0;
  return { rows: i, net, html: `<div class="sh" data-a="rush"><div class="bk pr0"><div class="pap ans"><div class="nmb"><span>${n > 1 ? `${dateOf(L[0].m)}〜${G.month(R.m)}月` : `${G.year(R.m)}年${G.month(R.m)}月`}　お金の答案</span><b>${esc(G.nm(S))}</b></div>
<div class="wfs" style="--u:${(unit / span * 100).toFixed(3)}%;--z:${Z.toFixed(2)}%">${h}${mark(nm, 'dw big')}</div><p class="s nz unit">方眼の1ますは、${man(unit)}</p><p class="tot"><span>通帳の残り</span><b class="${S.cash < 0 ? 'r' : ''}">${yen(S.cash)}</b></p>
<p class="aka">${esc(say(S, L))}</p><p class="nwk">体験に来た子 <b>${n0(ask)}人</b>、入った子 <b>${jn}人</b>、やめた子 <b class="${qt > jn ? 'r' : ''}">${qt}人</b>。いまの生徒は、<b>${R.n}人</b>。</p></div>
<div class="rs">${notes.length ? `<ul class="memo2">${notes.slice(0, 9).map(x => Array.isArray(x) ? `<li class="${x[0]}">${esc(x[1])}</li>` : `<li>${esc(x)}</li>`).join('')}</ul>` : ''}<button class="go" data-a="rcok" data-f>${btn}</button></div></div></div>` };
}
