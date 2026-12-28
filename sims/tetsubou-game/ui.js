// てつぼう：3Dの画面と、下のボタン・くらべる・図かん・実験をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, el = document.getElementById('view3d'), lab = document.querySelectorAll('#kHud small'), pops = document.createElement('div'); pops.id = 'tbPops'; pops.setAttribute('aria-hidden', 'true'); el.append(pops); for (const i of ['tbTip', 'tbToast', 'tbDemo', 'tbRes']) el.append(document.getElementById(i)); hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
M.pop = (t, col, big) => { if (el.classList.contains('og')) return; const d = document.createElement('div'); d.textContent = t; if (big) d.className = 'big'; pops.append(d); while (pops.children.length > 2) pops.firstChild.remove(); setTimeout(() => d.remove(), 1200); }; void V;
hooks.data = () => { const h = M.hd; if (!h) return; if (lab[0].textContent !== h.la) lab[0].textContent = h.la; if (lab[1].textContent !== h.lb) lab[1].textContent = h.lb; hooks.hud(h.a, h.b); };
// 通しで見ている時に、ほかのボタンをおしたら、そこで終わりにする
document.querySelectorAll('[data-m],[data-lv],#tbA,#tbB,#tbPau').forEach(e => { for (const n of ['pointerdown', 'click']) e.addEventListener(n, () => { if (S.auto) V.halt(); }, true); });
for (const i of ['tbA', 'tbB']) document.getElementById(i).addEventListener('pointerdown', () => { if (!S.auto) hooks.say?.(''); });
await kit(V, { icon: '🤸', wait: '校庭をじゅんびしています', first: ['「ける！」をおして、すぐ「まげる」を長おし', 'まずは、おてほんを見てみよう'], file: 'tetsubou', labels: { auto: '▶ 通しで見る' } });
