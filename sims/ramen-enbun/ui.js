// ラーメンのスープと塩分：3Dの画面と、下のボタン・棒グラフ・実験をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), G = M.G, lab = document.querySelectorAll('#kHud small'); hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
hooks.data = () => { const h = M.hud || {}, ch = G.mode === 'ch'; hooks.hud(h.s ?? '0.00', Math.round(Math.max(0, G.v / M.V0) * 100), ch ? h.g : h.r); const t = ch ? ['スープの塩', 'ねらい'] : ['とった食塩', h.over ? '目標を こえた' : '今日 あと']; if (lab[0].textContent !== t[0]) lab[0].textContent = t[0]; if (lab[2].textContent !== t[1]) lab[2].textContent = t[1]; };
hooks.mode = () => { $('#kCam').textContent = { eat: '🔍 ちかくで見る', up: '🏮 お店を見る', shop: '🍜 どんぶりを見る' }[S.cam]; };
document.querySelectorAll('#resultPanel .rm-chips button,#resultPanel .rm-act button,#rmRes button').forEach(e => { for (const ev of ['pointerdown', 'click']) e.addEventListener(ev, () => { if (S.auto) V.halt(); if (e.closest('.rm-act') && S.cam === 'shop') { S.cam = 'eat'; V.recam(); hooks.mode(); } }, true); });
await kit(V, { icon: '🍜', wait: 'ラーメンを作っています', first: ['下へなぞると、どんぶりがかたむく', 'タップすると、めんをすする'], file: 'ramen', labels: { auto: '▶ 通しで見る' } }); hooks.mode();
