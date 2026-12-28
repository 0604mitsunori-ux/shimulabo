// 溶岩は何度？：3Dの画面と、ボタン・つまみをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'main'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = e.dataset.on !== m; };
$('yoAgain').addEventListener('click', () => V.again());
// さわったら、通し再生はおわる
const quit = e => { if (S.auto && e.isTrusted) V.halt(); }; for (const i of ['yoPlay', 'yoReset', 'yoAgain', 'yoType', 'yoTemp', 'yoSlope', 'yoItems', 'yoT3']) for (const t of ['click', 'input', 'pointerdown']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🌋', wait: '火山をじゅんびしています', file: 'yougan-ondo', labels: { auto: '▶ 通しで見る' } });
