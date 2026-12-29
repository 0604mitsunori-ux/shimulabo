// 博物館を作る：3Dの画面と、下のボタン・点数をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], st = M.st; hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
hooks.view = () => { $('#hkNx').hidden = S.cam !== 'near'; };
hooks.data = () => { const D = M.D, sc = M.score(M.curS()); hooks.hud(`${st.dayNo + 1}日目（${M.WD[st.dayNo % 7]}） ${D ? M.clock() : '開館前'}`, (D ? D.vs.length : 0) + '人', `${Math.round(sc.total)}点${V.c && V.c.cw < 520 ? '' : ' ' + M.starTxt(sc.total)}`); };
$('#hkSlow').addEventListener('change', e => { S.slow = e.target.checked; });
// 通しで見ている間に、ほかのボタンをおしたら、止めて元にもどす
$$('#resultPanel button,#resultPanel input').forEach(e => { if (e.id === 'kAuto' || e.closest('.kx-ic')) return; for (const ev of ['pointerdown', 'click', 'input']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
// 置くものをえらんだら、置けるカメラにもどす
$('#hkTools').addEventListener('click', e => { if (e.target.closest('button') && S.cam !== 'all' && S.cam !== 'top') { V.set.cam('all'); hooks.mark?.(); } });
await kit(V, { icon: '🏛️', wait: '博物館をじゅんびしています', first: ['指ですべらせると、まわりから見られます', '下のボタンで展示をえらんで、マスをタップすると置けます'], file: 'hakubutsukan', labels: { auto: '▶ 通しで見る' } });
$('#view3d').addEventListener('pointerdown', e => { if (S.auto && e.target.classList.contains('cine-cv')) V.halt(); });
