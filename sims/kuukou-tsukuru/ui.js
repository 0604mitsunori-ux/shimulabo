// 自分だけの空港：3Dの画面と、下のつまみ・点数をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], st = M.st; hooks.halt = () => V.halt(); hooks.share = () => M.shareText(); let hm = '';
const hs = $$('#kHud small'), names = { plane: ['重さ', '離陸の速さ', '必要な滑走路'], air: ['時刻', '飛んだ便', '空で待つ'] };
hooks.tab = () => { const t = st.tab === 'air' ? 'air' : 'plane'; if (hm !== t) { hm = t; hs.forEach((e, i) => { e.textContent = names[t][i]; }); $$('.kx-row[data-on]').forEach(e => { e.hidden = e.dataset.on !== t; }); } };
hooks.data = (m, h) => { hooks.tab(); if (hm === 'plane') { const P = M.P; hooks.hud((P.m / 1000).toFixed(1) + 'トン', '時速' + M.fmt(P.vlo * 3.6) + 'km', P.ok ? M.fmt(P.need) + 'm' : '走れない'); } else { const D = M.D, mi = Math.floor(h * 60 + 1e-6); hooks.hud(D ? Math.floor(mi / 60) + ':' + String(Math.floor(mi % 60 / 5) * 5).padStart(2, '0') : st.play && M.A.open ? '6:00' : 'じゅんび中', D ? D.done + '／' + D.N + '便' : '—', D ? D.pl.filter(p => p.s === 'hold').length + '機' : '—'); } };
$('#kkSlow').addEventListener('change', e => { S.slow = e.target.checked; });
// 通しで見ている間に、ほかのボタンをおしたら、止めて元にもどす
$$('#resultPanel button,#resultPanel input').forEach(e => { if (e.id === 'kAuto' || e.closest('.kx-ic')) return; for (const ev of ['pointerdown', 'click', 'input']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
for (const id of ['tabP', 'tabA', 'kkGoA', 'kkGoP']) $('#' + id).addEventListener('click', () => hooks.tab());
$('#kkTools').addEventListener('click', () => { if (S.cam !== 'all' && S.cam !== 'top') { V.set.cam('all'); hooks.mark?.(); } });
await kit(V, { icon: '✈️', wait: '空港をじゅんびしています', first: ['指ですべらせると、まわりから見られます', 'つばさ・エンジン・座席・色を変えると、形が変わります'], file: 'kuukou', labels: { auto: '▶ 通しで見る' } });
$('#view3d').addEventListener('pointerdown', e => { if (S.auto && e.target.classList.contains('cine-cv')) V.halt(); });
