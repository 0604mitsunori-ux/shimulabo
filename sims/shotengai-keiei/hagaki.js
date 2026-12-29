// 通りの絵はがき：はじめの通りと、おわりの通りを、1枚の絵にする。保存する・知らせる
import * as D from './data.js'; import * as G from './engine.js'; import { n0, short, dateOf, LK } from './u.js'; import { rankOf } from './end.js';
const W = 1200, H = 675, F1 = "'Kaisei Tokumin',serif", F2 = "'Zen Kaku Gothic New',sans-serif", INK = '#1f2328', PAP = '#fbf3df', CC = { nama: '#d8432b', soza: '#ef8a4b', kashi: '#f2b632', kusu: '#2e8b57', fuku: '#6d5b8f', kura: '#2a78a8', bunka: '#2f9fc4', serv: '#3f9e97', meshi: '#c9552f', yoru: '#46407a', iba: '#6f9a3d' }, WALL = ['#e9dcc0', '#cfd8d6', '#c98f6b', '#e6cfa6', '#b9cfc8', '#d8c3b0', '#aebcc4', '#ead9b8'], ART = [['#2f9fc4', '#f2b632', '#fff'], ['#d8432b', '#f7efdc', '#6d5b8f'], ['#6d5b8f', '#f2b632', '#fff'], ['#2e8b57', '#f7efdc', '#d8432b'], ['#ef8a4b', '#2f9fc4', '#fff']];
const ken = p => p === '北海道' || /[都道府県]$/.test(p) && p !== '京都' ? p : p === '東京' ? '東京都' : p === '大阪' || p === '京都' ? p + '府' : p + '県';
const pic = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = s; });
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const put = (g, t, x, y, px, o = {}) => { let s = px; const f = z => `${o.w || 900} ${z}px ${o.f || F2}`; g.font = f(s); while (o.max && s > 11 && g.measureText(t).width > o.max) g.font = f(--s); g.textAlign = o.al || 'left'; g.textBaseline = 'alphabetic'; if (o.st) { g.lineJoin = 'round'; g.lineWidth = o.sw || 6; g.strokeStyle = o.st; g.strokeText(t, x, y); } g.fillStyle = o.c || INK; g.fillText(t, x, y); return g.measureText(t).width; };
/* 店1軒。ラベルの絵（labels.webp・1ます 176×132）を、店先にはめる */
function mise(g, lb, l, x, y, w, h) {
  const c = CC[D.KIND[l.k]?.c] || '#2a78a8', o = l.st === 'open', q = { work: 'work', hiro: 'hiro', ie: 'ie', gone: 'work' }[l.st], fy = y + 16, fh = h - 16, i = LK.indexOf(o ? l.k : q);
  if (l.st === 'hiro' || l.st === 'gone') { g.fillStyle = '#bfe0ea'; g.fillRect(x + 1, y, w - 2, 16); } else { g.fillStyle = WALL[(l.id * 5 + 3) % 8]; g.fillRect(x + 1, y, w - 2, 16); g.fillStyle = l.live ? '#ffd873' : '#71858c'; g.fillRect(x + w * .2, y + 4, w * .2, 8); g.fillRect(x + w * .6, y + 4, w * .2, 8); }
  if (o || q) { if (lb && i >= 0) g.drawImage(lb, i % 12 * 176 + 4, Math.floor(i / 12) * 132 + 4, 168, 124, x + 1, fy, w - 2, fh); else { g.fillStyle = o ? '#fff3cf' : '#d9cfb6'; g.fillRect(x + 1, fy, w - 2, fh); } }
  else {
    g.fillStyle = '#a3d1c3'; g.fillRect(x + 1, fy, w - 2, fh); g.fillStyle = '#7fb3a6'; for (let v = fy + 4; v < y + h; v += 4) g.fillRect(x + 1, v, w - 2, 1.4); g.fillStyle = `rgba(96,84,62,${(.05 + (l.old || 0) * .3).toFixed(2)})`; g.fillRect(x + 1, fy, w - 2, fh);
    if (l.art) { const a = ART[l.id % 5]; [[.3, .55, .2], [.62, .45, .16], [.68, .75, .12]].forEach(([u, v, r], k) => { g.fillStyle = a[k]; g.beginPath(); g.arc(x + w * u, fy + fh * v, w * r, 0, 7); g.fill(); }); }
    if (l.st === 'ok') { g.fillStyle = '#fff6d8'; g.fillRect(x + w * .24, fy + fh * .3, w * .52, fh * .34); g.strokeStyle = '#d8432b'; g.lineWidth = 1.5; g.strokeRect(x + w * .24, fy + fh * .3, w * .52, fh * .34); put(g, '貸します', x + w / 2, fy + fh * .53, 9, { al: 'center', max: w * .48, c: '#b5331f' }); }
  }
  if (o) { const n = 6, s = (w - 2) / n; for (let k = 0; k < n; k++) { g.fillStyle = k % 2 ? '#fff8e6' : c; g.beginPath(); g.moveTo(x + 1 + k * s, fy - 3); g.lineTo(x + 1 + (k + 1) * s, fy - 3); g.lineTo(x + 1 + (k + 1) * s, fy + 6); g.arc(x + 1 + (k + .5) * s, fy + 6, s / 2, 0, Math.PI); g.closePath(); g.fill(); } }
  g.strokeStyle = INK; g.lineWidth = 1.6; g.strokeRect(x + 1, y, w - 2, h);
}
/* 通り1本：上に20軒・道・下に20軒 */
function toori(g, lb, wk, L, walk, x, y, w, seed) {
  const cw = w / 20, h = 66, rd = 30; g.fillStyle = '#e8dcc2'; g.fillRect(x, y + h, w, rd); g.fillStyle = '#d9caa9'; for (let i = 0; i < 40; i++) g.fillRect(x + i * w / 40, y + h, 1.2, rd); g.fillStyle = 'rgba(216,67,43,.22)'; g.fillRect(x, y + h + 3, w, 3); g.fillRect(x, y + h + rd - 6, w, 3);
  L.forEach((l, i) => mise(g, lb, l, x + i % 20 * cw, i < 20 ? y : y + h + rd, cw, h));
  let r = seed % 2147483646 + 1; const R = () => (r = r * 16807 % 2147483647) / 2147483647, n = Math.round(Math.max(2, Math.min(34, walk / 24)));
  for (let i = 0; i < n; i++) { const px = x + 14 + (i + R() * .8) / n * (w - 40), py = y + h + rd - 3 - R() * 5, k = Math.floor(R() * 12), f = R() < .5 ? -1 : 1; if (wk) { g.save(); g.translate(px, py); g.scale(f, 1); g.drawImage(wk, k * 120, 0, 120, 96, -17, -27, 34, 27.2); g.restore(); } else { g.fillStyle = ['#d8432b', '#2a78a8', '#2e8b57', '#6d5b8f', '#ef8a4b'][k % 5]; rr(g, px - 4, py - 13, 8, 13, 3); g.fill(); g.fillStyle = '#f3cfa8'; g.beginPath(); g.arc(px, py - 17, 4, 0, 7); g.fill(); } }
}
export async function hagaki(S, o = {}) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'), nm = S.cfg.name, H0 = S.hist, end = S.over?.why === 'end', n = G.openN(S), wa = H0.length ? H0.slice(-12).reduce((a, h) => a + h.walk, 0) / Math.min(12, H0.length) : S.W0, al = G.allies(S).filter(l => !l.home).length, V = S.log.filter(([, a]) => a[0] === 'do' && (a[2] === 'talk' || a[2] === 'vote')).length; let L0; try { L0 = G.newGame({ ...S.cfg }, S.mk).lots; } catch { L0 = S.lots.map((l, i) => ({ ...l, st: { 1: 'open', 2: 'ok', 3: 'gone', 4: 'hiro', 5: 'work' }[S.o0?.[i]] || 'shut' })); }
  try { await Promise.all([document.fonts.load(`800 48px ${F1}`, nm + '0123456789軒'), document.fonts.load(`900 20px ${F2}`, nm + 'はじめ'), document.fonts.load(`700 20px ${F2}`, 'はじめ')]); } catch { }
  const [lb, wk] = await Promise.all([pic(o.lb || 'img/labels.webp'), pic(o.wk || 'img/walk.webp')]); g.imageSmoothingQuality = 'high';
  g.fillStyle = PAP; g.fillRect(0, 0, W, H);
  // 空と、雲と、通りの門
  g.fillStyle = '#2f9fc4'; g.fillRect(0, 0, W, 132); g.fillStyle = '#f7efdc'; for (const [x, y, s] of [[226, 120, .8], [262, 30, .5], [938, 118, .8], [1096, 128, .95]]) { for (const [a, b, r] of [[0, 0, 26], [28, -10, 30], [58, 2, 24], [-26, 6, 18]]) { g.beginPath(); g.arc(x + a * s, y + b * s, r * s, 0, 7); g.fill(); } } g.fillStyle = PAP; g.fillRect(0, 128, W, 8); g.fillStyle = INK; g.fillRect(0, 128, W, 3);
  g.fillStyle = '#2f6b57'; g.fillRect(322, 66, 16, 64); g.fillRect(862, 66, 16, 64); rr(g, 300, 18, 600, 82, 14); g.fillStyle = '#d8432b'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); rr(g, 310, 28, 580, 62, 9); g.lineWidth = 2; g.strokeStyle = '#ffd873'; g.stroke();
  for (let i = 0; i < 22; i++) for (const y of [23, 95]) { g.fillStyle = '#ffe9a8'; g.beginPath(); g.arc(322 + i * 26.5, y, 3.6, 0, 7); g.fill(); }
  put(g, nm, 600, 76, 48, { f: F1, w: 800, al: 'center', c: '#fff8e6', max: 540 });
  put(g, `${ken(S.mk.pref)} ${short(S.mk.name)}`, 28, 44, 24, { c: '#fff', max: 258, st: '#23789a', sw: 5 }); put(g, `${dateOf(0)}〜`, 28, 72, 17, { c: '#fff', st: '#23789a', sw: 4 }); put(g, dateOf(Math.max(0, S.m - 1)), 28, 94, 17, { c: '#fff', st: '#23789a', sw: 4 });
  put(g, end ? '10年、のこりました。' : 'なくなりました。', 1172, 44, 21, { al: 'right', c: '#fff', st: '#23789a', sw: 5, max: 262 }); put(g, `「${rankOf(S)}」`, 1180, 74, 19, { al: 'right', c: '#ffe9a8', st: '#23789a', sw: 5, max: 270 });
  // はじめ と おわり
  const row = (y, t, k, L, wn, c, sd) => { put(g, t, 74, y + 40, 22, { al: 'center', c: '#5d5a50' }); const s = String(k); g.font = `800 58px ${F1}`; const w0 = g.measureText(s).width; put(g, s, 74 - 12, y + 100, 58, { f: F1, w: 800, al: 'center', c }); put(g, '軒', 74 - 10 + w0 / 2, y + 100, 20, { c }); put(g, `1日 ${n0(wn)}人`, 74, y + 130, 16, { al: 'center', w: 700, c: '#5d5a50' }); toori(g, lb, wk, L, wn, 148, y, 1028, sd); };
  row(150, 'はじめ', L0.filter(l => l.st === 'open').length, L0, S.W0, '#5d5a50', 11); row(346, end ? '10年後' : 'さいご', n, S.lots, wa, n >= S.open0 ? '#2e7a4e' : '#b5331f', 29);
  g.fillStyle = INK; g.fillRect(24, 330, W - 48, 1.4);
  // 数と、しるし
  const y = 540; g.fillStyle = '#2f6b57'; g.fillRect(0, y, W, H - y); g.fillStyle = 'rgba(255,255,255,.05)'; for (let i = 0; i < 260; i++) g.fillRect((i * 97) % W, y + (i * 53) % (H - y), 2, 1);
  [['会いに行った回数', n0(V), '回'], ['味方になった人', n0(al), '人'], ['入った店／出た店', `${S.cnt.open}／${S.cnt.close + (S.cnt.sotsu || 0)}`, '軒'], ['1日に歩いた人', `${n0(S.W0)}→${n0(wa)}`, '人']].forEach(([t, v, u], i) => { const x = [28, 238, 448, 738][i], w = [196, 196, 276, 434][i]; rr(g, x, y + 16, w, 72, 6); g.fillStyle = PAP; g.fill(); put(g, t, x + 14, y + 38, 15, { w: 700, c: '#5d5a50' }); const a = put(g, v, x + 14, y + 78, 38, { f: F1, w: 800, c: '#1f2328', max: w - 52 }); put(g, u, x + 20 + a, y + 78, 18, { c: '#5d5a50' }); });
  put(g, 'この商店街、あと3ヶ月でなくなります。', 28, H - 17, 21, { f: F1, w: 700, c: '#fff8e6' }); put(g, 'シミュラボ　shimulabo.com　※ゲームの中の結果です', 1172, H - 17, 16, { w: 700, al: 'right', c: '#cfe3d8' });
  cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', `${nm}の絵はがき。はじめ${S.open0}軒、${end ? '10年後' : 'さいご'}${n}軒`); return cv;
}
const blob = cv => new Promise(r => cv.toBlob(r, 'image/png'));
export const canShare = () => { try { return !!navigator.canShare?.({ files: [new File([new Uint8Array(4)], 'a.png', { type: 'image/png' })] }); } catch { return false; } };
export async function hagakiOut(cv, how, t) { const b = await blob(cv); if (!b) return false; if (how === 'share' && canShare()) { try { await navigator.share({ files: [new File([b], 'shotengai.png', { type: 'image/png' })], text: t }); return true; } catch (e) { return e?.name === 'AbortError'; } } const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'shotengai-hagaki.png'; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return true; }
