// バレーボール：3Dの画面と、得点板・ボタン・実験をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = i => document.getElementById(i), el = $('view3d'), P = $('vbPops'), tx = (e, s) => { if (e.textContent !== s) e.textContent = s; }; for (const i of ['vbSc', 'vbRal', 'vbCall', 'vbPt', 'vbPops', 'vbPause', 'vbPlay', 'vbRes']) el.append($(i)); hooks.share = () => M.shareText();
const pool = new Map(), call = $('vbCall').children, pt = $('vbPt').children; let ph = '';
hooks.data = () => {
  const G = M.G, dm = G.o.demo, sm = innerWidth <= 640, nm = M.human(0) && M.human(1) ? ['1P', '2P'] : dm ? ['CPU', 'CPU'] : ['きみ', 'あいて']; for (const i of [0, 1]) { tx($('s' + i), String(G.sc[i])); tx($('s' + i + 'n'), nm[i]); $('s' + i + 'd').classList.toggle('on', G.serve === i && G.ph !== 'over'); }
  const r = $('vbRal'); tx(r, G.rally > 0 && G.ph !== 'over' && !S.win ? 'ラリー ' + G.rally : ''); r.classList.toggle('hot', G.rally >= 7); el.classList.toggle('play', M.live && !M.done);
  // 打点と「入る窓」
  const q = G.call, on = q && G.ph !== 'over' && !dm && q.t < 2.4; $('vbCall').classList.toggle('on', !!on); if (on) { $('vbCall').classList.toggle('r', !!q.s); $('vbCall').classList.toggle('low', q.w < 4); tx(call[0], '打点 ' + q.h.toFixed(2) + ' m'); tx(call[1], '入る窓 ' + q.w.toFixed(1) + '°'); tx(call[2], M.AIMN[q.aim] + ' ' + Math.round(q.v * 3.6) + 'km/h'); }
  const d = G.ph === 'dead' && !dm; $('vbPt').classList.toggle('on', d); if (d && ph !== 'dead') { tx(pt[0], G.why); tx(pt[1], nm[G.wside] + 'の ポイント'); $('vbPt').classList.toggle('r', !!G.wside); } ph = G.ph;
  // 「ぴったり！」などのことば
  if (dm) G.pops.length = 0; for (const [o, e] of pool) if (!G.pops.includes(o)) { e.remove(); pool.delete(o); } for (const o of G.pops) { let e = pool.get(o); if (!e) { e = document.createElement('div'); e.textContent = o.s; e.style.color = o.c; if (o.big) e.className = 'big'; P.append(e); pool.set(o, e); o.z = V.pzOf(o.x); } const [x, y] = V.spot(o.x, o.y, o.z), a = o.t < .12 ? o.t / .12 : 1, k = o.t > .7 ? 1 - (o.t - .7) / .3 : 1, w = e.offsetWidth / 2, z = .6 + .4 * a + .25 * Math.sin(a * Math.PI); e.style.opacity = k; e.style.transform = `translate(${Math.max(w + 6, Math.min(el.clientWidth - w - 6, x)) - w}px,${Math.max(sm ? 78 : 96, y - o.t * 26 - 14)}px) scale(${z.toFixed(3)})`; }
};
for (const i of ['vbPlay', 'vbStart', 'resA', 'resN']) $(i).addEventListener('click', () => { if (S.auto) V.halt(); hooks.say?.(''); }, true); document.querySelectorAll('#vbMenu [data-lv],#vbMenu [data-md],#vbMenu [data-pt]').forEach(b => b.addEventListener('click', () => { if (S.auto) V.halt(); }, true));
$('kAuto').addEventListener('click', e => { if (M.live && !M.done) { e.stopImmediatePropagation(); hooks.say?.('試合が終わったら見られます', '', 2.5); } }, true);
await kit(V, { icon: '🏐', wait: '体育館をじゅんびしています', file: 'volleyball', labels: { auto: '▶ 通しで見る' } });
