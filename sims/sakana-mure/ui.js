// 魚の群れ：3Dの画面と、下のボタン・つまみ・グラフをつなぐ
import { g as G } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s); hooks.share = () => G.shareText();
const L = document.createElement('div'); L.id = 'smL'; L.innerHTML = '<span><i style="background:#ff3b2e"></i>はなれる</span><span><i style="background:#2ee66a"></i>そろえる</span><span><i style="background:#3a9bff"></i>よる</span><span><i style="background:#ffd23c"></i>見えている仲間</span>'; $('#view3d').appendChild(L);
let n = 0; hooks.data = () => { if (n++ % 10) return; const w = G.world(); hooks.hud(w.ord.toFixed(2), w.n, w.eaten); hooks.unit(0, G.word(w.ord)); };
hooks.mode = () => { $('#kRule').classList.toggle('on', S.rule); $('#kCol').classList.toggle('on', S.col); L.classList.toggle('on', S.rule); const cv = V.c?.canvas; if (cv) cv.style.touchAction = G.mode() === 'pred' ? 'none' : 'pan-y'; document.querySelectorAll('.kx [data-g=cam] button').forEach(b => b.classList.toggle('on', b.dataset.v === S.cam)); };
G.onUi = () => hooks.mode(); document.querySelector('#resultPanel').addEventListener('click', e => { if (S.auto && !e.target.closest('.kx') && e.target.closest('button')) V.halt(); }, true); document.querySelectorAll('#resultPanel .sm-sl input').forEach(i => i.addEventListener('pointerdown', () => { if (S.auto) V.halt(); }));
const K = await kit(V, { icon: '🐟', wait: '海をじゅんびしています', first: ['海をタップすると、エサが落ちるよ', '横になぞると、まわりを見わたせます'], file: 'sakana-mure', labels: { auto: '▶ 通しで見る' } }); void K; hooks.mode();
