// つみきの街：3Dの画面と、下のつまみ・点数をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s); hooks.halt = () => V.halt(); hooks.share = () => M.shareText(); let k0 = '';
hooks.data = (o, sp) => { const st = M.st, w = st.W, n = w.b.length; hooks.hud(n ? M.remain(w) + '／' + n : '0こ', w.moves + '回'); $('#view3d').classList.toggle('au', S.auto); $('#resultPanel').classList.toggle('mk-au', S.auto); $('#mkTt').classList.toggle('on', M.slowing);
  const b = w.ball, en = $('#mkEn'), e0 = b ? M.energy(w.m, w.h) : sp ? M.energy(o.m, o.h) : 0, pe = b ? Math.max(0, b.m * M.K.G * (b.y - w.yref)) : e0, ke = b ? .5 * b.m * (b.vx * b.vx + b.vy * b.vy) : 0; en.hidden = !(e0 > 0); if (e0 > 0) { $('#mkPe').textContent = Math.round(pe) + ' J'; $('#mkKe').textContent = Math.round(ke) + ' J'; $('#mkPb').style.transform = `scaleX(${Math.min(1, pe / e0)})`; $('#mkKb').style.transform = `scaleX(${Math.min(1, ke / e0)})`; }
  const k = st.phase === 'clear' ? w.moves + '回・' + st.score + '点 ' + '★'.repeat(st.stars) : ''; if (k !== k0) { k0 = k; const e = $('#mkCl'); e.hidden = !k; if (k) e.innerHTML = '<b>ぜんぶたおした！</b><span>' + k + '</span>'; } };
// 通しで見ている間に、ほかのボタンをおしたら、止めて元にもどす
document.querySelectorAll('#resultPanel button,#resultPanel input').forEach(e => { if (e.id === 'kAuto' || e.closest('.kx-ic')) return; for (const ev of ['pointerdown', 'click']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
await kit(V, { icon: '🏗', wait: 'つみきの街を組み立てています', first: ['鉄球を引っぱって、はなす', '「はなす」ボタンでも、うごきます'], file: 'tsumiki', labels: { auto: '▶ 通しで見る' } });
$('#view3d').addEventListener('pointerdown', e => { if (S.auto && e.target.classList.contains('cine-cv')) V.halt(); });
