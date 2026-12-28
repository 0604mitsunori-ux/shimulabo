// チェス：3Dの画面と、下のボタン・グラフ・きろくをつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit, reduced } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), lab = document.querySelectorAll('#kHud small'), f0 = n => Math.round(n).toLocaleString('ja-JP'); hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
const tx = (e, s) => { if (e.textContent !== s) e.textContent = s; }, NM = { demo: '見本', brain: '頭の中' };
hooks.data = () => { const m = M.mode, th = $('#cgTh'), k = M.think, G = M.G, t = m === 'dojo' ? ['うごきかた道場', '手数'] : m === 'puzzle' ? ['チェックメイト問題', 'のこり'] : m === 'brain' ? ['読む形', '読む深さ'] : m === 'demo' ? ['通しで見る', '手数'] : ['いま', 'ようす']; tx(lab[0], t[0]); tx(lab[1], t[1]);
  hooks.hud(...(m === 'dojo' ? [M.DOJO[M.dj.i].n, M.dj.n + '手'] : m === 'puzzle' ? [(M.pz.i + 1) + '問目', Math.max(0, M.PUZ[M.pz.i].n - M.pz.st) + '手'] : m === 'brain' ? [{ start: 'はじめ', mid: 'まん中の戦い', end: 'のこり少ない', now: 'いまの対局' }[M.LB.pos], M.LB.d + '手先'] : m === 'demo' ? ['見本の対局', G.mv.length + '手'] : [$('#barN').textContent, $('#barT').textContent]));
  th.hidden = !k; if (k) { const l = k.live, s = l ? l.depth + '手先まで　' + f0(l.nodes) + '通り' : '考え中…'; if (th.dataset.s !== s) { th.dataset.s = s; th.innerHTML = '<i></i>' + s; } } };
hooks.banner = b => { const e = $('#cgBn'); e.getAnimations().forEach(a => a.cancel()); if (!b) return; e.textContent = b.s; e.style.color = b.c; const d = b.d * 1000; e.animate(reduced() ? [{ opacity: 0 }, { opacity: 1, offset: .1 }, { opacity: 1, offset: .85 }, { opacity: 0 }] : [{ opacity: 0, transform: 'scale(2.2)' }, { opacity: 1, transform: 'scale(.95)', offset: .1 }, { opacity: 1, transform: 'scale(1.03)', offset: .16 }, { opacity: 1, transform: 'scale(1)', offset: .85 }, { opacity: 0, transform: 'scale(1.04)' }], { duration: d }); };
// 通しで見ている間に、ほかのボタンをおしたら、止めて元の対局にもどす
document.querySelectorAll('#resultPanel button').forEach(e => { if (!e.closest('#view3d')) for (const ev of ['pointerdown', 'click']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
await kit(V, { icon: '♞', wait: '盤と駒をならべています', first: null, file: 'chess', labels: { auto: '▶ 通しで見る' } });
$('#view3d').addEventListener('pointerdown', e => { if (S.auto && e.target.classList.contains('cine-cv')) V.halt(); });
