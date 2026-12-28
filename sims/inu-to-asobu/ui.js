// 犬とあそぼう：3Dの画面と、下のボタン・きもち・きろくをつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), G = M.G, K = M.K, lab = document.querySelectorAll('#kHud small'); hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
// 上の数字と、小さな地図（0〜30m）
const mp = x => (Math.max(0, Math.min(1, (x - K.XMIN) / (K.FENCE - K.XMIN))) * 100).toFixed(2) + '%', map = $('#dgMap'); for (let m = 0; m <= 30; m += 10) { const i = document.createElement('i'); i.style.left = mp(K.HX + m); i.textContent = m + 'm'; map.append(i); } const dots = ['p', 'd', 'b'].map(k => { const e = document.createElement('b'); e.className = k; map.append(e); return e; }); dots[0].style.left = mp(0); const BC = { red: '#e5484d', blue: '#2f6fe0', yellow: '#f2c200' };
hooks.data = () => { const h = M.hud || {}, t = [h.l || 'とんだきょり', 'はやさ・かくど']; for (const i of [0, 1]) if (lab[i].textContent !== t[i]) lab[i].textContent = t[i]; hooks.hud(h.d ?? '—', h.s ?? '—'); dots[1].style.left = mp(G.dog.x); dots[1].style.background = M.LOOK.coat; dots[2].style.left = mp(G.ball.x); dots[2].style.display = G.ball.state === 'hand' ? 'none' : ''; dots[2].style.background = BC[G.ballCol]; };
const ids = '#smThrow,#cSit,#cStay,#cCome,#cPraise,#smDog,#smDog2,[data-ball],[data-pose],[data-pre],[data-k],#sV,#sA'; document.querySelectorAll(ids).forEach(e => { for (const ev of ['pointerdown', 'click', 'input']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
document.querySelectorAll('[data-pose],[data-pre],[data-k]').forEach(e => e.addEventListener('click', () => { if (G.ball.state === 'hand') { V.set.cam('dog'); hooks.mark?.(); } hooks.see?.(); }));
await kit(V, { icon: '🐶', wait: '公園をじゅんびしています', first: ['右ななめ上へ すべらせて、はなす', 'ボールをなげると、犬が走ってとってくる'], file: 'inu-to-asobu', labels: { auto: '▶ 通しで見る' } });
V.controls();
