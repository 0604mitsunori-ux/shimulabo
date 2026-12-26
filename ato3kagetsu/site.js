// この店、あと3ヶ月でつぶれます。特設ページの動き（数字はすべてゲーム本体の計算。_analysis/tenpo-game/site/ で作る）
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], D = JSON.parse($('#dt').textContent), RM = matchMedia('(prefers-reduced-motion:reduce)').matches, GAME = '../sims/tenpo-keiei/';
const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), man = n => (n < 0 ? '−' : '') + n0(Math.abs(n) / 1e4) + '万円';
const ev = (n, p) => { try { gtag('event', n, p); } catch (e) { } }, tall = () => innerWidth <= innerHeight, press = (L, b) => L.forEach(x => x.setAttribute('aria-pressed', x === b));
const seen = (el, f, o = {}) => { const io = new IntersectionObserver(E => E.forEach(e => { if (o.every) f(e.isIntersecting); else if (e.isIntersecting) { io.disconnect(); f(true); } }), { rootMargin: o.m || '0px', threshold: o.t || 0 }); io.observe(el); };

/* ── 3Dの場面（動画）：見えている1本だけ動かす ── */
const bg = v => { if (v?.dataset.s) { v.style.cssText = v.dataset.s; delete v.dataset.s; } }, slow = RM || navigator.connection?.saveData, mode = () => tall() ? 'p' : 'l';
function run(v) { bg(v); if (slow || !v) return; const e = $('video', v), m = mode(); if (v.dataset.m !== m) { v.dataset.m = m; v.classList.remove('pl'); e.src = e.dataset[m]; e.onplaying = () => v.classList.add('pl'); } e.play().catch(() => { }); }
const halt = v => $('video', v)?.pause();

/* ── 表紙と、最後の3か月 ── */
const sto = $('#top'), sv = $$('.vd', sto), sh = ['.k3', '.k2', '.k1'].map(q => $(q, sto)), AT = [.15, .37, .59, .79], HU = [[-349331, 31, '5'], [-689199, 32, '0'], [-1231030, 18, '33'], [-1536822, 28, '32']]; let step = -9, hc = 0, hv = 0, ht = 0;
function roll(i) {
  const a = [hc, hv], b = HU[i], t0 = performance.now(); cancelAnimationFrame(ht); $('#hh').textContent = b[2]; $('#hh').className = +b[2] < 30 ? 'r' : '';
  const f = t => { const k = RM ? 1 : cl((t - t0) / 900), e = 1 - (1 - k) ** 3; hc = a[0] + (b[0] - a[0]) * e; hv = a[1] + (b[1] - a[1]) * e; $('#hc').innerHTML = yen(hc) + '<i>円</i>'; $('#hv').innerHTML = n0(hv) + '<i>人</i>'; if (k < 1) ht = requestAnimationFrame(f); }; f(t0);
}
function story() {
  const r = sto.getBoundingClientRect(), H = r.height - innerHeight; if (r.bottom < -200) { sv.forEach(halt); step = step === -9 ? -9 : step; return; }
  const p = cl(-r.top / H), s = AT.filter(x => p >= x).length - 1; if (s === step) return; const f = step === -9; step = s; sto.dataset.s = s; const i = Math.max(0, s);
  bg(sv[i]); bg(sv[i + 1]); sv.forEach((v, j) => { v.classList.toggle('on', j === i); if (j === i) run(v); else setTimeout(() => step !== s || halt(v), 1200); }); sh.forEach((e, j) => e.classList.toggle('tr', s > j)); if (s >= 0) roll(s); else { hc = 133174; hv = 29; }
  if (!slow && !f) { const n = $('video', sv[i + 1] || sv[i]); if (n && !n.src) { n.preload = 'auto'; } } if (s === 3) ev('ato3_story_end');
}
$('.dn').onclick = e => { e.preventDefault(); const r = sto.getBoundingClientRect(); scrollTo({ top: scrollY + r.top + (r.height - innerHeight) * .24, behavior: RM ? 'auto' : 'smooth' }); };

/* ── 上の帯 ── */
const hd = $('#hd'); let tick = 0;
function scr() { tick = 0; story(); hd.classList.toggle('on', sto.getBoundingClientRect().bottom < innerHeight * .5 && $('#owari').getBoundingClientRect().top > innerHeight * .5); }
addEventListener('scroll', () => tick ||= requestAnimationFrame(scr), { passive: true });

/* ── 休んでいれば：通帳と体力 ── */
const cv = $('#cv'), ST = D.story; let ai = 0;
function chart(anim) {
  const W = Math.max(300, cv.parentElement.clientWidth - parseFloat(getComputedStyle(cv.parentElement).paddingLeft) * 2), sm = W < 560, H = sm ? 470 : 500, A = D.alt[ai], L = sm ? 58 : 62, R = sm ? 12 : 24, T = 40, h1 = sm ? 250 : 268, y2 = T + h1 + 62, h2 = H - y2 - 30, X = m => L + m / 120 * (W - L - R), Y = c => T + (12000 - c) / 14000 * h1, Z = v => y2 + (100 - v) / 100 * h2;
  cv.setAttribute('viewBox', `0 0 ${W} ${H}`); cv.style.height = H + 'px'; let g = '', g2 = '', g3 = '';
  for (const v of [0, 5000, 10000]) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v ? '#e3d8c0' : '#1d1915'}" stroke-width="${v ? 1 : 1.4}"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end">${v ? n0(v / 10) + '万' : '0円'}</text>`;
  for (const v of [0, 50, 100]) g += `<line x1="${L}" x2="${W - R}" y1="${Z(v)}" y2="${Z(v)}" stroke="${v ? '#e9dfca' : '#1d1915'}" stroke-width="${v ? 1 : 1.4}"/><text x="${L - 8}" y="${Z(v) + 4}" text-anchor="end">${v}</text>`;
  for (let y = 0; y <= 10; y += 2) g += `<text x="${X(y * 12)}" y="${H - 8}" text-anchor="${y === 10 ? 'end' : y ? 'middle' : 'start'}">${y ? y + '年' : '開店'}</text>`;
  g += `<text class="tl" x="4" y="22">通帳の残り</text><text class="tl" x="4" y="${y2 - 18}">店主の体力</text>`;
  const line = (a, y, s, c, w) => `<path class="ln ${c}" d="${a.map((v, i) => (i ? 'L' : 'M') + X(i + s).toFixed(1) + ' ' + y(v).toFixed(1)).join('')}" fill="none" stroke="${c === 'q' ? '#1d1915' : '#c5301d'}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" pathLength="1"/>`;
  g += line(A.cash, Y, 1, 'q', 2.2) + line(A.hp, Z, 1, 'q', 1.5) + line(ST.cash, Y, 1, 's', 3) + line(ST.hp, Z, 1, 's', 1.9);
  g += ST.sick.map(m => `<circle cx="${X(m + 1)}" cy="${Z(0)}" r="${sm ? 3.6 : 4.6}" fill="#c5301d" stroke="#fffdf7" stroke-width="2"/>`).join('');
  const X0 = X(ST.m), Y0 = Y(ST.cash.at(-1)), x1 = X(A.m), yb = Y(A.cash.at(-1)), cross = (x, y, c) => `<path d="M${x - 6} ${y - 6}l12 12m0-12l-12 12" stroke="${c}" stroke-width="3.4"/>`;
  g2 += cross(X0, Y0, '#c5301d') + `<text class="tl rr" x="${sm ? X0 - 4 : X0 + (A.end ? 14 : -12)}" y="${Y0 + (sm ? 27 : A.end ? 6 : 27)}" text-anchor="${A.end && !sm ? 'start' : 'middle'}" style="font-size:${sm ? 14 : 16}px">実際　2年10か月で閉店</text>`;
  g3 += A.end ? `<circle cx="${x1}" cy="${yb}" r="5.5" fill="#1d1915" stroke="#fffdf7" stroke-width="2"/><text class="tl" x="${x1 + 4}" y="${Math.min(...A.cash.slice(sm ? -66 : -32).map(Y)) - 13}" text-anchor="end" style="font-size:${sm ? 14 : 16}px">もしも　10年つづいた</text>` : `${cross(x1, yb, '#1d1915')}<text class="tl" x="${x1 + 14}" y="${yb - 14}" style="font-size:${sm ? 14 : 16}px">もしも　3年7か月で閉店</text>`;
  g += `<g class="e2">${g2}</g><g class="e3">${g3}</g>`; g += `<text x="${X(ST.sick[8] + 1) + 12}" y="${Z(0) - 9}" class="rr" style="font-weight:700;paint-order:stroke;stroke:#fffdf7;stroke-width:5px;fill:#c5301d">● たおれた月（9回）</text>`;
  g += `<g class="hh" visibility="hidden"><line y1="${T}" y2="${y2 + h2}" stroke="#6f6453"/><circle class="c1" r="5" fill="#c5301d" stroke="#fffdf7" stroke-width="2"/><circle class="c2" r="5" fill="#1d1915" stroke="#fffdf7" stroke-width="2"/><g class="tt"><rect width="176" height="82" fill="#1d1915"/><text x="12" y="21" style="fill:#f3e8d3;font-weight:700"></text><text x="12" y="44" style="fill:#ffb09a"></text><text x="12" y="66" style="fill:#fff6e6"></text></g></g><rect class="hit" x="${L}" y="${T - 10}" width="${W - L - R}" height="${y2 + h2 - T + 10}" fill="transparent"/>`;
  cv.innerHTML = g; if (anim && !RM) for (const [q, d] of [['.e2', 900], ['.e3', anim === 1 ? 2300 : 1500]]) if (anim === 1 || q === '.e3') $(q, cv).animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300, delay: d, fill: 'backwards' }); if (anim && !RM) $$('.ln', cv).forEach(p => { if (anim === 1 || p.classList.contains('q')) { p.style.strokeDasharray = 1; p.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: p.classList.contains('q') ? 1700 : 1000, easing: 'ease-in-out', fill: 'both', delay: p.classList.contains('q') && anim === 1 ? 900 : 0 }).onfinish = () => { p.style.strokeDasharray = ''; }; } });
  const hh = $('.hh', cv), hit = $('.hit', cv), [t1, t2, t3] = $$('.tt text', cv), mv = e => { const b = cv.getBoundingClientRect(), m = cl(Math.round((e.clientX - b.left) / b.width * W - L) / (W - L - R) * 120, 1, 120), i = Math.round(m) - 1, q = ST.cash[i], w = A.cash[i], x = X(i + 1); hh.setAttribute('visibility', 'visible'); $('line', hh).setAttribute('x1', x); $('line', hh).setAttribute('x2', x); for (const [c, v] of [['.c1', q], ['.c2', w]]) { const o = $(c, hh); o.setAttribute('visibility', v == null ? 'hidden' : 'inherit'); if (v != null) { o.setAttribute('cx', x); o.setAttribute('cy', Y(v)); } } $('.tt', hh).setAttribute('transform', `translate(${x > W - 210 ? x - 188 : x + 12} ${T + 4})`); t1.textContent = `${Math.floor(i / 12) + 1}年目の${(i + 3) % 12 + 1}月`; t2.textContent = '実際　' + (q == null ? '閉店のあと' : man(q * 1e3) + `・体力${ST.hp[i]}`); t3.textContent = 'もしも　' + (w == null ? '閉店のあと' : man(w * 1e3) + `・体力${A.hp[i]}`); };
  hit.onpointermove = mv; hit.onpointerdown = mv; cv.onpointerleave = () => hh.setAttribute('visibility', 'hidden');
}
const al = $$('.al button'); al.forEach(b => b.onclick = () => { ai = +b.dataset.a; press(al, b); chart(2); ev('ato3_whatif', { k: D.alt[ai].k }); });
chart(); seen(cv, () => chart(1), { t: .35 });

/* ── 街の灯り ── */
const ma = $('#machi'), mp = $('#mp'), mt = $('.mt', ma), cc = $('.cc', ma), LC = ['ekimae', 'shotengai', 'jutaku', 'road', 'roji'], LN = ['駅前', '商店街', '住宅地', '大きな道ぞい', '路地裏'], MI = ['', '◎ とても堅い', '○ 堅い', '△ ふつう', '▲ きびしい', '× かなり危ない'];
const M = { loc: 0, sel: -1, hov: -1, on: 0, pts: null, rows: null, G: null, DT: null, t0: 0, v: null, from: null };
const RAMP = [[150, 78, 54], [190, 100, 44], [226, 150, 50], [252, 202, 86], [255, 244, 210]], NR = 25; let spr = null;
function sprites() { spr = []; for (let i = 0; i < NR; i++) { const k = i / (NR - 1) * 4, a = Math.min(3, Math.floor(k)), f = k - a, c = RAMP[a].map((v, j) => Math.round(v + (RAMP[a + 1][j] - v) * f)), s = document.createElement('canvas'); s.width = s.height = 48; const g = s.getContext('2d'), r = g.createRadialGradient(24, 24, 0, 24, 24, 24), z = i / (NR - 1), core = .1 + .06 * z; r.addColorStop(0, `rgba(${c.map(v => Math.min(255, v + 60 * z))},1)`); r.addColorStop(core, `rgba(${c},${.86 + .14 * z})`); r.addColorStop(core + .09, `rgba(${c},${.12 + .26 * z})`); r.addColorStop(.55, `rgba(${c},${.02 + .09 * z})`); r.addColorStop(1, `rgba(${c},0)`); g.fillStyle = r; g.fillRect(0, 0, 48, 48); spr.push(s); } }
const starOf = (p, l) => +String(p[2])[l], lvl = s => (5 - s) / 4;
function layout() {
  const s = ma.getBoundingClientRect(), a = mt.getBoundingClientRect(), b = cc.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1); M.W = s.width; M.H = s.height; mp.width = M.W * dpr; mp.height = M.H * dpr; M.dpr = dpr; const st = b.left < a.right; M.st = st;
  const R = st ? { x: 6, y: a.bottom - s.top + 14, w: M.W - 12, h: b.top - a.bottom - 28 } : { x: a.left - s.left, y: 66, w: b.right - a.left, h: M.H - 150 }, k = Math.min(R.w / 14.3, R.h / 15.6), ox = R.x + (R.w - 13.9 * k) / 2 + (st ? 0 : -10), oy = R.y + (R.h - 15.4 * k) / 2; M.k = k;
  const ik = st ? k * .62 : Math.min(k * .8, (M.H - 116 - (a.bottom - s.top)) / 6.1), I = M.I = { x: st ? 14 : a.left - s.left, y: st ? R.y + 6 : M.H - 96 - 6.1 * ik, w: 7.2 * ik, h: 6.1 * ik };
  M.pts.forEach(p => { const lo = p[0] / 1e3, la = p[1] / 1e3; if (la < 29.6 && lo < 135) { p.x = I.x + (lo - 122.7) * .885 * ik + 4; p.y = I.y + (29.8 - la) * ik; } else if (la < 29) { p.x = ox + (lo - 128.6) * .81 * k; p.y = oy + (45.6 - la - 1.6) * k; p.y = Math.min(p.y, R.y + R.h - 6); } else { p.x = ox + (lo - 128.6) * .81 * k; p.y = oy + (45.6 - la) * k; } });
}
function paint(t) {
  const g = mp.getContext('2d'), d = M.dpr, kk = cl(M.k / 55, .55, 1.15); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, M.W, M.H); const I = M.I; g.strokeStyle = 'rgba(255,246,230,.2)'; g.lineWidth = 1; g.strokeRect(I.x - .5, I.y - .5, I.w, I.h);
  g.globalCompositeOperation = 'lighter'; const e = (t - M.t0) / 1000; let more = 0; for (let i = 0; i < M.pts.length; i++) { const p = M.pts[i], q = cl((e - (p[0] / 1e3 - 122.9) / 23 * .75) / .5); if (q < 1) more = 1; const v = M.from[i] + (lvl(starOf(p, M.loc)) - M.from[i]) * q; p.v = v; const s = (17 + 13 * v + p.s * 9) * kk * (1 + (q < 1 && q > 0 ? .5 * Math.sin(q * Math.PI) : 0)); g.globalAlpha = v > .7 && !RM ? .86 + .14 * Math.sin(t / 620 + i * 1.7) : .92; g.drawImage(spr[Math.round(v * (NR - 1))], p.x - s / 2, p.y - s / 2, s, s); }
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; for (const i of M.fl || []) { const p = M.pts[i], z = cl(M.k / 60, .7, 1.05); g.strokeStyle = '#fff6e6'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(p.x, p.y + 1); g.lineTo(p.x, p.y - 17 * z); g.stroke(); g.fillStyle = '#e23a22'; g.beginPath(); g.moveTo(p.x, p.y - 17 * z); g.lineTo(p.x + 12 * z, p.y - 13 * z); g.lineTo(p.x, p.y - 8.5 * z); g.fill(); }
  for (const [i, a] of [[M.sel, 1], [M.hov, .8]]) if (i >= 0 && !(a < 1 && i === M.sel)) { const p = M.pts[i], nm = M.rows ? M.rows[i][1] : ''; g.strokeStyle = a === 1 ? '#ff6a4d' : '#fff6e6'; g.lineWidth = 2; const r = a === 1 && !RM ? 11 + 2.4 * Math.sin(t / 300) : 9; g.beginPath(); g.arc(p.x, p.y, r, 0, 7); g.stroke(); g.font = '700 14px "Hiragino Sans","BIZ UDPGothic",sans-serif'; const w = g.measureText(nm).width + 16, lx = cl(p.x + 16, 4, M.W - w - 4), ly = p.y - 13; g.fillStyle = a === 1 ? '#c5301d' : 'rgba(29,25,21,.92)'; g.fillRect(lx, ly, w, 26); g.fillStyle = '#fff6e6'; g.textBaseline = 'middle'; g.fillText(nm, lx + 8, ly + 14); }
  return more;
}
let lt = 0; const loop = t => { if (!M.on || !M.pts) { M.raf = 0; return; } M.raf = requestAnimationFrame(loop); if (t - lt < 32) return; lt = t; paint(t); };
const kick = () => { if (!M.pts) return; if (RM) { M.t0 = -1e5; paint(0); } else if (M.on && !M.raf) M.raf = requestAnimationFrame(loop); };
function setLoc(i) { if (!M.pts) return; M.from = M.pts.map(p => p.v ?? 0); M.loc = i; M.t0 = performance.now(); press($$('#lc button'), $$('#lc button')[i]); $('#mc').textContent = n0(D.cnt[LC[i]][0]); kick(); if (M.sel >= 0) card(); }
$$('#lc button').forEach((b, i) => b.onclick = () => { setLoc(i); ev('ato3_map_loc', { loc: LC[i] }); });
function card() {
  const r = M.rows[M.sel], pf = M.pref[+r[0].slice(0, 2) - 1], p = M.pts[M.sel], q = LC.map((l, i) => ({ i, st: starOf(p, i), rent: M.G.opening(M.G.market(r, pf, l), { size: l === 'road' ? 'l' : 'm', level: 1, loc: l }).rent })), L = LC[M.loc];
  $('#cd').innerHTML = `<h3><small>${esc(pf[0])}</small>${esc(r[1])}</h3><dl><dt>人口</dt><dd>${n0(r[3])}人</dd><dt>昼の人口</dt><dd>${n0(r[5])}人</dd><dt>飲食店</dt><dd>${n0(r[10])}軒</dd><dt>10万人あたり</dt><dd>${n0(r[10] / Math.max(1, r[3]) * 1e5)}軒</dd></dl><ol>${q.map(o => `<li><button type="button" data-i="${o.i}" aria-pressed="${o.i === M.loc}"><span>${LN[o.i]}</span><span>家賃 月${n0(o.rent / 1e3) / 10 >= 1 ? (Math.round(o.rent / 1e3) / 10).toLocaleString('ja-JP') + '万円' : n0(o.rent) + '円'}</span><b>${MI[o.st]}</b></button></li>`).join('')}</ol>${M.tw ? `<p class="t1" data-nosnippet>${M.tw[r[0]] ? `番付で、この街の1位<br><b>${esc(M.tw[r[0]][0])}</b>${man(M.tw[r[0]][2])}` : 'この街で10年つづいた店は、番付にまだありません。'}</p>` : ''}<a class="go" href="${GAME}?city=${r[0]}&loc=${L}">この街で、店を開く</a>`;
  $$('#cd ol button').forEach(b => b.onclick = () => setLoc(+b.dataset.i)); $('#cd .go').onclick = () => ev('ato3_play', { from: 'map', city: r[0], loc: L });
}
const pick = i => { if (i < 0) return; M.sel = i; $('#sg').hidden = true; card(); kick(); if (RM) paint(0); }, near = (x, y, d) => { let b = -1, m = d * d; M.pts.forEach((p, i) => { const q = (p.x - x) ** 2 + (p.y - y) ** 2; if (q < m) { m = q; b = i; } }); return b; };
async function town() {
  const [a, c, G] = await Promise.all([fetch('a/map.json?v=8d3e3ed9').then(r => r.json()), fetch(GAME + 'cities.json').then(r => r.json()), import('../sims/tenpo-keiei/engine.js')]); M.rows = c.rows; M.pref = c.pref; M.G = G; M.pts = a; a.forEach((p, i) => { p.s = cl((Math.log10(Math.max(1e3, c.rows[i][3])) - 3) / 3); p.v = 0; }); M.from = a.map(() => 0); sprites(); layout(); M.t0 = performance.now(); pick(c.rows.findIndex(r => r[0] === '12204')); layout(); kick(); BZ.then(z => z.towns()).then(t => { if (!t) return; M.tw = t; M.fl = c.rows.map((r, i) => t[r[0]] ? i : -1).filter(i => i >= 0).sort((x, y) => a[x].y - a[y].y); if (M.fl.length) $('.mt .ct').insertAdjacentHTML('beforeend', `<br>旗の立つ街（10年つづいた店がある）　<span>${n0(M.fl.length)}</span>`); card(); layout(); if (RM) paint(0); });
  mp.onpointermove = e => { if (e.pointerType === 'touch') return; const b = mp.getBoundingClientRect(), i = near(e.clientX - b.left, e.clientY - b.top, 20); mp.style.cursor = i < 0 ? 'default' : 'pointer'; if (i !== M.hov) { M.hov = i; if (RM) paint(0); } }; mp.onpointerleave = () => { M.hov = -1; }; mp.onclick = e => { const b = mp.getBoundingClientRect(), i = near(e.clientX - b.left, e.clientY - b.top, 30); if (i >= 0) { pick(i); ev('ato3_map_pick', { city: M.rows[i][0] }); } };
  const q = $('#q'), sg = $('#sg'); let cur = -1; const list = () => { const s = q.value.trim(); cur = -1; if (!s) { sg.hidden = true; return; } const kana = s.replace(/[ァ-ヶ]/g, x => String.fromCharCode(x.charCodeAt(0) - 96)), L = []; M.rows.forEach((r, i) => { const n = r[1].includes(s) || (M.pref[+r[0].slice(0, 2) - 1][0] + r[1]).includes(s), k = r[2].startsWith(kana); if (n || k || r[2].includes(kana)) L.push([r[1].startsWith(s) || k ? 0 : n ? 1 : 2, -r[3], i]); }); L.sort((x, y) => x[0] - y[0] || x[1] - y[1]); sg.innerHTML = L.length ? L.slice(0, 12).map(([, , i]) => `<li><button type="button" data-i="${i}">${esc(M.rows[i][1])}<small>${esc(M.pref[+M.rows[i][0].slice(0, 2) - 1][0])}</small></button></li>`).join('') : '<li><p>見つかりません。ひらがなでも、さがせます。</p></li>'; sg.hidden = false; };
  q.oninput = list; q.onfocus = list; q.onkeydown = e => { const B = $$('button', sg); if (e.key === 'Escape') sg.hidden = true; else if (e.key === 'Enter') { (B[Math.max(0, cur)])?.click(); q.blur(); } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); cur = cl(cur + (e.key === 'ArrowDown' ? 1 : -1), 0, B.length - 1); B.forEach((b, i) => b.classList.toggle('on', i === cur)); B[cur]?.scrollIntoView({ block: 'nearest' }); } }; sg.onclick = e => { const b = e.target.closest('button'); if (b) { pick(+b.dataset.i); q.value = ''; ev('ato3_map_search'); } }; document.addEventListener('pointerdown', e => { if (!e.target.closest('.sr')) sg.hidden = true; });
  $('#rn').onclick = () => { const L = M.rows.map((r, i) => i).filter(i => M.rows[i][3] > 2e4 && starOf(M.pts[i], M.loc) < 5); pick(L[Math.floor(Math.random() * L.length)]); };
}
seen(ma, () => town().catch(e => { console.warn(e); $('#cd').innerHTML = `<p>街の数字を読みこめませんでした。ゲームの中でも、街をえらべます。</p><a class="go" href="${GAME}">店を開く</a>`; }), { m: '700px' }); seen(ma, v => { M.on = v; if (v) kick(); }, { every: 1 });

/* ── 営業の電話 ── */
const dp = $('#dp'), CL = D.calls, IM = k => `<i style="background-image:url(${GAME}img/${k}.webp)"></i>`; let ci = 0, rec = [], ty = 0;
const dots = () => `<div class="bl" aria-hidden="true">${CL.map((c, i) => `<i class="${i < ci ? 'd' : ''}"></i>`).join('')}</div>`;
function ring() { const T = [['電話が鳴っている。', '仕込みの、まっ最中です。'], ['また、電話だ。', 'スープの火を、弱める。'], ['昼どきに、鳴る。', 'お客さんが、3人ならんでいます。'], ['閉店まぎわの、電話。', '床を、みがいていたところ。'], ['知らない番号だ。', '口コミの数を、数えていたところ。']][ci]; dp.dataset.n = ci; dp.innerHTML = `<div class="ca rg"><div class="fa">${IM('v1_2')}<b class="pu" aria-hidden="true">プルルル</b><b class="pu b" aria-hidden="true">プルルル</b></div><div class="tx"><h3>${T[0]}</h3><p>${T[1]}</p><div class="bs"><button type="button" class="go" data-c="pick">電話に出る</button></div>${dots()}</div></div>`; }
function type(el, s, f) { clearInterval(ty); if (RM) { el.textContent = s; return f?.(); } let i = 0; const a = document.createElement('span'), b = document.createElement('span'); b.style.opacity = 0; b.textContent = s; el.replaceChildren(a, b); const end = () => { clearInterval(ty); el.textContent = s; el.onclick = null; f?.(); }; ty = setInterval(() => { i += 2; if (i >= s.length) return end(); a.textContent = s.slice(0, i); b.textContent = s.slice(i); }, 34); el.onclick = end; }
function talk(asked) {
  const c = CL[ci], ch = c.c.map((x, i) => `<button type="button" data-c="ch" data-i="${i}">${esc(x.l)}${x.s ? `<small>${esc(x.s)}</small>` : ''}</button>`).join('');
  if (!asked) { dp.innerHTML = `<div class="ca"><div class="fa">${IM(c.im)}<u>${c.w}</u></div><div class="tx"><h3${c.n[0] === '「' ? '' : ' class="pn"'}>${esc(c.n)}</h3><p class="se" aria-live="polite"></p><div class="bs">${c.ask ? `<button type="button" class="as" data-c="ask">${esc(c.ask.l)}<small>体力 −1</small></button>` : ''}${ch}</div></div></div>`; type($('.se', dp), c.t); $('.bs button', dp).focus({ preventScroll: true }); return; }
  clearInterval(ty); const se = $('.se', dp); se.textContent = c.ask.t ? c.ask.t : c.t; se.onclick = null; se.classList.add('dn2'); if (c.ask.sg) se.insertAdjacentHTML('afterend', `<ul class="mm">${c.ask.sg.map(s => `<li>${esc(s)}</li>`).join('')}</ul>`); $('.as', dp).remove(); $('.bs button', dp).focus({ preventScroll: true });
}
function done(i) {
  clearInterval(ty); const c = CL[ci], x = c.c[i]; rec.push({ k: c.k, i, yen: x.yen, ok: x.ok }); const se = $('.se', dp); se.textContent = $('.mm', dp) || !c.ask?.t || !se.classList.contains('dn2') ? c.t : c.ask.t; se.classList.add('dn2'); const last = ci === CL.length - 1;
  $('.bs', dp).outerHTML = `<div class="rs" role="status">${esc(x.r)}${x.r2 ? `<b>${x.r2}</b>` : ''}${x.yen ? `<b class="r">${x.yl || '通帳から'}　−${n0(x.yen)}<i>円</i></b>` : ''}</div><div class="bs"><button type="button" class="go" data-c="${last ? 'sum' : 'next'}">${last ? '5本の結果を見る' : 'つぎの電話'}</button></div>`; $('.bs .go', dp).focus({ preventScroll: true }); ev('ato3_call', { k: c.k, i });
}
function sum() {
  const bad = rec.filter(r => !r.ok).length, y = rec.reduce((a, r) => a + r.yen, 0), good = rec.find(r => r.k === 'good')?.i === 0; dp.innerHTML = `<div class="ca en2"><div class="fa">${IM(bad >= 3 ? 'ow_3' : bad ? 'ow_2' : 'ow_1')}<u>あなた</u></div><div class="tx su"><h3 class="pn">${bad >= 4 ? 'ぜんぶ、引き受けて<br>しまった。' : bad >= 2 ? '電話を切ったあと、<br>手がふるえた。' : bad ? '1本だけ、<br>やられた。' : '5本とも、<br>切りぬけた。'}</h3><dl><dt>出ていくお金</dt><dd class="${y > 6e5 ? 'r' : ''}">${n0(y)}円</dd><dt>当たりの会社に</dt><dd>${good ? 'たのめた' : 'たのまなかった'}</dd></dl><p>ゲームの中では、どの会社が当たりか、毎回かわります。</p><div class="bs"><a class="go" href="${GAME}" data-p="call">店を開く</a><button type="button" data-c="again">もう一度、電話に出る</button></div></div></div>`;
}
dp.addEventListener('click', e => { const b = e.target.closest('[data-c]'); if (!b) return; const k = b.dataset.c; if (k === 'pick') talk(); else if (k === 'ask') talk(1); else if (k === 'ch') done(+b.dataset.i); else if (k === 'next') { ci++; ring(); $('.go', dp).focus({ preventScroll: true }); } else if (k === 'sum') { ci++; sum(); } else { ci = 0; rec = []; ring(); } });
ring();

/* ── 品書き ── */
const TZ = $$('.tz'), sx = $('#sx');
function strip(i) { const m = D.meas[i]; press(TZ, TZ[i]); sx.innerHTML = `<div><h3>${esc(m.n)}</h3><p class="d">${esc(m.d)}</p></div><dl>${m.r.map(([a, b]) => `<dt>${a}</dt><dd>${esc(b)}</dd>`).join('')}</dl>`; }
TZ.forEach((b, i) => b.onclick = () => strip(i)); strip(4); seen($('.sw'), () => $('.sw').classList.add('in'), { t: .3 });

/* ── 30軒ずつ ── */
const RW = $$('.rw'), ym = $('#ym'); let yr = 0;
function years(m) { D.street.forEach((s, j) => { let n = 0; $$('.ro i', RW[j]).forEach((e, i) => { const x = s.L[i] <= m && s.L[i] < 120; e.classList.toggle('x', x); if (!x) n++; }); $('b', RW[j]).textContent = n; RW[j].classList.toggle('z', n === 0); }); ym.textContent = m >= 120 ? '10年' : m <= 0 ? '開店' : `${Math.floor(m / 12) + 1}年目`; }
function play10() { cancelAnimationFrame(yr); if (RM) return years(120); const t0 = performance.now() + 700; let lm = -1; years(0); const f = t => { const m = cl(Math.floor((t - t0) / 1000 * 11), 0, 120); if (m !== lm) { lm = m; years(m); } if (m < 120) yr = requestAnimationFrame(f); }; yr = requestAnimationFrame(f); }
if (!RM) years(0); seen($('#tn'), play10, { t: tall() ? .12 : .3 }); $('#rp').onclick = () => { play10(); ev('ato3_street_again'); };

/* ── ゲームの画面 ── */
const TB = $$('.tb button'), FG = $$('.fr figure'), tab = i => { TB.forEach((b, j) => { b.setAttribute('aria-selected', i === j); b.tabIndex = i === j ? 0 : -1; }); FG.forEach((f, j) => f.classList.toggle('on', i === j)); $('#tx').textContent = D.tabs[i]; };
TB.forEach((b, i) => { b.onclick = () => tab(i); b.onkeydown = e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (d) { const j = (i + d + TB.length) % TB.length; tab(j); TB[j].focus(); } }; }); tab(0);

/* ── 番付 ── */
const bk = $('#banzuke'), bs = $('#bs'), be = $('#be'), bt = $('#bt'), BZ = import('../sims/tenpo-keiei/banzuke.js?v=cba2887f'); let Z = null, bb = null, bkey = 'sm', bi = 0;
const goto = (c, l) => `<a class="go" href="${GAME}?city=${c}${l ? '&loc=' + l : ''}" data-p="banzuke">この街で、店を開く</a>`;
function bpick(i, by) { bi = i; const id = bb.L[bkey][1][i]; be.innerHTML = id ? Z.detail(bb, bkey, i, goto) : bkey[0] === 's' ? `<div class="em"><b>${bkey === 'sm' ? Z.basho(bb.mon) + 'は、<br>' : ''}まだ、だれもいません。</b><p>いま店を開いて、10年つづければ、東の横綱です。</p><a class="go" href="${GAME}" data-p="banzuke">店を開く</a></div>` : `<div class="em"><b>まだ、だれもいません。</b><p>つぶれた店は、結果の画面からのせられます。店の名前は出ません。</p><a class="go" href="${GAME}" data-p="banzuke">店を開く</a></div>`; if (id) Z.mark(bs, id); if (by) { ev('ato3_rank_pick', { key: bkey, i: i + 1 }); if (tall() || innerWidth <= 1020) be.scrollIntoView({ block: 'nearest', behavior: RM ? 'auto' : 'smooth' }); } }
async function bdraw(print) { bt.innerHTML = Z.tabs(bb, bkey); const me = Z.mine(), at = bb.L[bkey][1].findIndex(id => me.has(id)); await Z.draw(bs, bb, bkey, { print }); bpick(Math.max(0, at)); }
async function ranks() { try { Z = await BZ; bb = await Z.board(); bkey = Z.first(bb); await bdraw(); seen(bs, () => { bs.classList.remove('bz-pr'); void bs.offsetWidth; bs.classList.add('bz-pr'); }, { t: .25 }); } catch (e) { console.warn(e); bs.innerHTML = Z?.FAIL || ''; } }
bk.onclick = e => { if (e.target.closest('[data-bzr]')) { bs.innerHTML = Z.WAIT; ranks(); return; } const a = e.target.closest('[data-bz]'), b = e.target.closest('[data-bzk]'); if (a) bpick(+a.dataset.bz.split('|')[1], 1); else if (b && b.dataset.bzk !== bkey) { bkey = b.dataset.bzk; bdraw(1); ev('ato3_rank_tab', { key: bkey }); } };
seen(bk, ranks, { m: '900px' });

/* ── さわれる3Dの店 ── */
const vb = $('#vb'), vc = $('#vc'), vg = $('#vg'); let V = null; const vs = { loc: 'ekimae', urban: .62, month: 4, time: 'night', seats: 14, level: 2, sign: 1, name: 'あなたの店', crowd: .6, staff: 1, owner: true, tired: .1, dirt: 0 };
vg.onclick = async () => {
  vg.disabled = true; vg.textContent = '店を、建てています…'; ev('ato3_3d'); await new Promise(r => setTimeout(r, 60));
  try { const { ShopView } = await import('../sims/tenpo-keiei/shop3d.js'); V = new ShopView(vb); if (!V.ok) throw Error('no gl'); const sm = () => tall() || innerWidth <= 820, fit = () => V.safe(sm() ? { top: 90, bottom: 270, left: 6, right: 6 } : { top: 70, bottom: 130, left: 40, right: 40 }); V.safe(sm() ? { top: innerHeight * .37, bottom: innerHeight * .16, left: 0, right: 0 } : { top: 60, bottom: 90, left: innerWidth * .35, right: 60 }); V.set(vs); await V.ready; V.start(); setTimeout(fit, 700); addEventListener('resize', fit); $('.v3').classList.add('on'); vc.hidden = false; seen($('.v3'), v => v ? V.start() : V.stop(), { every: 1 }); }
  catch (e) { console.warn(e); vg.remove(); $('#vp').textContent = 'この端末では、3Dを動かせませんでした。写真のままで、ごめんなさい。'; }
};
vc.onclick = e => { const b = e.target.closest('button'); if (!b || !V) return; const k = b.parentElement.dataset.k, v = b.dataset.v; press($$('button', b.parentElement), b); if (k === 'focus') return V.focus(v); const o = { [k]: k === 'level' || k === 'month' ? +v : v }; if (k === 'level') { o.sign = [0, 1, 1, 2][v]; o.dirt = v === '0' ? .3 : 0; } if (k === 'month') o.snow = v === '1'; Object.assign(vs, o); V.set(o); };

/* ── おわり ── */
addEventListener('load', () => setTimeout(() => sv.forEach(bg), 900)); const en = $('.en .vd'); seen(en, () => bg(en), { m: '1200px' }); seen(en, v => v ? run(en) : halt(en), { every: 1, m: '200px' }); const U = 'https://shimulabo.com/ato3kagetsu/', TX = '「この店、あと3ヶ月でつぶれます。」日本の1,892の街から選んで、ラーメン店を10年つづけるゲーム。';
$('#shx').href = 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(TX + '\n#この店あと3ヶ月でつぶれます\n') + '&url=' + encodeURIComponent(U); $('#shl').href = 'https://social-plugins.line.me/lineit/share?url=' + encodeURIComponent(U); $('#shc').onclick = async e => { try { await navigator.clipboard.writeText(U); e.target.textContent = 'コピーしました'; } catch (x) { e.target.textContent = U; } ev('share', { method: 'copy' }); };
document.addEventListener('click', e => { const a = e.target.closest('a[href*="sims/tenpo-keiei"]'); if (a && !a.closest('#cd')) ev('ato3_play', { from: a.dataset.p || a.closest('section,header')?.id || 'x' }); });
let rz = 0, lw = innerWidth; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (innerWidth !== lw) { lw = innerWidth; chart(); } if (M.pts) { layout(); kick(); if (RM) paint(0); } step = -9; scr(); if (en.dataset.m && en.dataset.m !== mode()) run(en); }, 180); }); scr();
/* #banzuke などの直リンク：上の絵が読みこまれて高さが変わっても、行き先に合わせ直す（さわったら、やめる） */
{ const t = location.hash.length > 1 && document.getElementById(location.hash.slice(1)); if (t) { const ro = new ResizeObserver(() => t.scrollIntoView({ behavior: 'instant', block: 'start' })), off = () => ro.disconnect(); ro.observe(document.body); for (const e of ['wheel', 'touchstart', 'pointerdown', 'keydown']) addEventListener(e, off, { once: true, passive: true }); setTimeout(off, 5000); } }
