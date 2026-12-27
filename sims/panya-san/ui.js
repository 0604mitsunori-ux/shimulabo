import { share } from '../../assets/cine/share.js'; share();
// パン屋さん：操作と、焼け方のグラフ
import * as V from './view3d.js';
import { clamp, lerp } from '../../assets/cine/core.js';
const { S, c, INFO, IDS, sim, H, hooks, Lmain } = { ...V, sim: V.sim, H: window.P.H }, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], el = $('#view3d'), mob = matchMedia('(max-width:640px)').matches;
$('#pySnd').addEventListener('click', () => $('#pySnd').textContent = $('#pySnd').getAttribute('aria-pressed') === 'true' ? '🔊' : '🔇');
// ── 文字の案内
const pop = $('#pyPop'); let pt = 0; hooks.say = (a, b = '', d = 0) => { clearTimeout(pt); if (!a) { pop.classList.remove('on'); return; } pop.innerHTML = '<b></b><span></span>'; pop.firstChild.textContent = a; pop.lastChild.textContent = b; pop.classList.add('on'); if (S.mode === 'show' || S.mode === 'row') pt = setTimeout(() => pop.classList.remove('on'), 6500); };
hooks.bar = k => $('#pyBar').style.width = k * 100 + '%';
hooks.clock = (h, m = 0) => { const q = Math.round((h * 60 + m) / 5) * 5; $('#pyName').textContent = `朝 ${Math.floor(q / 60)}:${String(q % 60).padStart(2, '0')}`; };
hooks.hud = (t, s) => { const b = $('#pyHud'); b.hidden = t == null; if (t == null) return; $('#pyM').textContent = Math.floor(t); $('#pyS').textContent = Math.round(H.at(s.ts, t)); $('#pyC').textContent = Math.round(H.at(s.tc, t)); $('#pyM').parentNode.style.setProperty('--k', t / 60); };
// ── ボタン
const go = $('#pyGo'), my = $('#pyMy'), third = $('#pyCut');
hooks.mode = () => {
  const m = S.mode; el.dataset.m = m; if (m !== 'make') $('#pyName').textContent = m === 'row' ? (mob ? '焼きくらべ' : INFO[S.id].n + 'の焼きくらべ') : INFO[S.id].n; go.hidden = m === 'mine'; my.hidden = m === 'make' || (m === 'mine' && !S.baking); third.hidden = m === 'make' || m === 'mine' || m === 'row'; go.textContent = m === 'make' ? '■ とめる' : (mob ? '▶ 作り方' : '▶ 作るところを見る'); my.textContent = m === 'mine' ? '🧤 いま取り出す' : m === 'result' ? '🔥 もう一度焼く' : '🔥 自分で焼く'; third.textContent = S.cut ? (mob ? '↩ もどす' : 'もとにもどす') : '🔪 切る'; $('#pyRow').classList.toggle('on', m === 'row'); $('#pyRow').setAttribute('aria-pressed', String(m === 'row')); lock(m === 'mine' && S.baking); if (m === 'mine') hooks.say(S.baking ? '' : 'かまへ入れます', '');
  $$('#pyPick button').forEach(b => { const v = b.dataset.k === S.id; b.classList.toggle('on', v); b.setAttribute('aria-pressed', String(v)); });
};
const lock = v => ['#pyT', '#pyMin'].forEach(q => $(q).disabled = v);
go.onclick = () => S.mode === 'make' ? V.reset() : V.make(); my.onclick = () => S.mode === 'mine' ? V.out() : V.mine(); third.onclick = () => S.cut ? V.reset('show') : V.cutNow();
$('#pyRow').onclick = () => S.mode === 'row' ? V.reset() : (V.row(), see());
const see = () => { const r = el.getBoundingClientRect(); if (r.top < -40 || r.bottom > innerHeight + 200) window.scrollTo({ top: r.top + scrollY - 72, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
IDS.forEach(k => { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.innerHTML = `<img src="t/${k}.jpg" alt="" width="132" height="100" loading="lazy" decoding="async"><span></span>`; b.lastChild.textContent = INFO[k].n; b.onclick = () => { const row = S.mode === 'row'; V.halt(); V.pick(k); row ? V.row() : V.reset(); }; $('#pyPick').appendChild(b); });
const live = () => { if (S.mode === 'make' || S.mode === 'mine') V.reset(); if (S.mode === 'row') { clearTimeout(live.r); live.r = setTimeout(() => V.row(), 140); hooks.data(); return; } if (S.mode === 'result') { S.mode = 'show'; hooks.mode(); } V.refresh(); };
$('#pyT').oninput = e => { S.T = +e.target.value; live(); }; $('#pyMin').oninput = e => { S.t = +e.target.value; if (S.mode === 'row') V.reset(); live(); };
$$('#pySt button').forEach(b => b.onclick = () => { S.st = +b.dataset.v; live(); });
$('#pyBack').onclick = () => { const r = H.REC[S.id]; Object.assign(S, { T: r.T, t: r.t, st: r.st }); live(); };
$('#pyShot').onclick = () => { c.draw(0); const a = document.createElement('a'); a.download = 'panya-san.png'; c.canvas.toBlob(b => { a.href = URL.createObjectURL(b); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }); };
// ── 数字とグラフ
const CO = [[0, [.80, .690, .500]], [.22, [.80, .610, .330]], [.44, [.690, .400, .135]], [.68, [.400, .180, .050]], [.95, [.165, .060, .020]], [1.22, [.036, .015, .008]], [1.52, [.010, .007, .006]]], en = v => Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055));
const ramp = b => { b = clamp(b, 0, 1.5); let i = 0; while (i < CO.length - 2 && b > CO[i + 1][0]) i++; const [a, x] = CO[i], [d, y] = CO[i + 1], k = clamp((b - a) / (d - a)); return `rgb(${x.map((v, j) => en(lerp(v, y[j], k)))})`; };
const word = b => b < .12 ? '白いまま' : b < .26 ? 'うすい黄色' : b < .53 ? 'きつね色' : b < .76 ? 'こんがり茶色' : b < 1.0 ? 'こげ茶色' : 'まっ黒';
let last = 0; hooks.data = quick => {
  const n = performance.now(); if (quick && n - last < 90) return; last = n; const s = sim(S.id, S.T, S.st), t = S.t, b = H.at(s.br, t), up = H.at(s.up, t) / s.V0;
  $('#pyT').value = S.T; $('#pyMin').value = t; $('#pyTV').textContent = S.T + '℃'; $('#pyMinV').textContent = (t % 1 ? t.toFixed(1) : t) + '分'; $$('#pySt button').forEach(q => { const v = +q.dataset.v === +S.st; q.classList.toggle('on', v); q.setAttribute('aria-pressed', String(v)); });
  $('#pyK1').style.background = ramp(b); $('#pyK1w').textContent = word(b); $('#pyK2').textContent = Math.round(H.at(s.ts, t)); $('#pyK3').textContent = Math.round(H.at(s.tc, t)); $('#pyK4').textContent = H.at(s.cr, t).toFixed(1); $('#pyK5').textContent = Math.round(clamp(up, 0, 1.2) * 100);
  const v = V.verdict(); $('#pyV').textContent = (S.mode === 'make' || S.mode === 'mine') ? '焼いているところです' : `${v.b.split('。')[0]} → ${v.a}`; graph(s, t);
};
const gv = $('#pyGraph'), g = gv.getContext('2d'); let gw = 0;
function graph(s, t) {
  const w = gv.clientWidth || 640, h = gv.clientHeight || 230, d = Math.min(2, devicePixelRatio || 1); if (gw !== w * d) { gv.width = gw = w * d; gv.height = h * d; } g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); const L = 38, R = w - 12, T = 14, Bt = h - 26, mx = 240, X = m => L + (R - L) * m / 60, Y = v => Bt - (Bt - T) * v / mx, sm = w < 460;
  const bd = (a, b, col, tx) => { g.fillStyle = col; g.fillRect(L, Y(b), R - L, Y(a) - Y(b)); g.fillStyle = '#7a5636'; g.font = `700 ${sm ? 10.5 : 11.5}px sans-serif`; g.textAlign = 'right'; g.fillText(tx, R - 6, (Y(a) + Y(b)) / 2 + 4); };
  bd(35, 70, 'rgba(255,205,120,.30)', '大きくふくらむ 35〜70℃'); bd(76, 100, 'rgba(240,225,190,.62)', 'でんぷんが固まる 76℃〜'); bd(105, mx, 'rgba(214,140,70,.13)', ''); g.fillStyle = '#9a5a26'; g.fillText('皮が茶色くなる 105℃〜', R - 6, Y(105) - 6);
  g.strokeStyle = 'rgba(120,80,40,.16)'; g.fillStyle = '#8a6a4c'; g.lineWidth = 1; g.textAlign = 'right'; g.font = '600 11px sans-serif'; for (const v of [0, 50, 100, 150, 200]) { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(R, Y(v)); g.stroke(); g.fillText(v + '℃', L - 4, Y(v) + 4); } g.textAlign = 'center'; for (const m of [0, 10, 20, 30, 40, 50, 60]) g.fillText(m + (m === 60 ? '分' : ''), Math.min(X(m), R - 6), h - 8);
  const line = (a, col, lw) => { g.beginPath(); for (let i = 0; i < a.length; i += 2) { const x = X(i * H.STEP), y = Y(Math.min(mx, a[i])); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; g.stroke(); }; line(s.tc, '#e08a2c', 3.4); line(s.ts, '#7b3513', 3.4);
  g.strokeStyle = 'rgba(70,35,15,.55)'; g.lineWidth = 1.5; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(X(t), T); g.lineTo(X(t), Bt); g.stroke(); g.setLineDash([]); for (const [a, col, nm, up] of [[s.ts, '#7b3513', '皮', -1], [s.tc, '#d2761a', '中', 1]]) { const v = H.at(a, t), x = X(t), y = Y(v); g.beginPath(); g.arc(x, y, 6, 0, 7); g.fillStyle = col; g.fill(); g.lineWidth = 2; g.strokeStyle = '#fff'; g.stroke(); const tx = `${nm} ${Math.round(v)}℃`; g.font = '800 13px sans-serif'; const tw = g.measureText(tx).width, lx = x + 12 + tw > R ? x - 12 - tw : x + 12, ly = y + (up < 0 ? -9 : 19); g.lineWidth = 4; g.strokeStyle = 'rgba(255,252,246,.95)'; g.textAlign = 'left'; g.strokeText(tx, lx, ly); g.fillStyle = col; g.fillText(tx, lx, ly); }
}
new ResizeObserver(() => hooks.data()).observe(gv);
await V.boot(); hooks.mode(); hooks.data();
if (!new URLSearchParams(location.search).get('og')) hooks.say('パンをえらんで、焼いてみよう', '指でまわすと、ぐるっと見られます');
