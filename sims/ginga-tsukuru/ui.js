// 銀河：3Dの画面と、下のつまみ・グラフをつなぐ
import { g as G } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, el = document.querySelector('#view3d'), $ = s => document.querySelector(s); const tag = document.createElement('div'); tag.id = 'ggTag'; tag.innerHTML = '<b></b><span></span>'; el.appendChild(tag); let sg = -1;
hooks.halt = () => V.halt(); const put = (e, t) => { if (e.textContent !== t) e.textContent = t; };
hooks.data = g => { const M = G.M, st = G.st, s = G.stageOf(st.t), ty = G.classify(); hooks.hud(st.t.toFixed(1), (2 * M.Rout * G.LY / 10000).toFixed(1), M.S.toLocaleString('ja-JP')); put(tag.firstChild, (s < 4 ? 'このまま育つと ' : '') + `${ty}（${G.kindOf(ty)}）`); put(tag.lastChild, G.stageNames()[s]); put($('#kPause'), st.play ? '⏸ 止める' : '▶ 動かす'); };
hooks.share = () => G.shareText();
document.querySelectorAll('#resultPanel input,#resultPanel .gt-chips button,#resultPanel .gt-fork button,#gtGrow').forEach(e => e.addEventListener(e.tagName === 'INPUT' ? 'input' : 'click', () => { if (S.auto) V.halt(); }, true));
await kit(V, { icon: '🌌', wait: '銀河の材料を集めています', first: ['ガスの雲から、銀河が育ちます', 'ドラッグで、好きな向きから見られます'], file: 'ginga' });
