// 地震のゆれ：3Dの画面と、ボタン・つまみをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'main'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = e.dataset.on !== m; $('jyWarn').style.display = m === 'main' ? '' : 'none'; };
// さわったら、通し再生はおわる
const quit = e => { if (S.auto && e.isTrusted) V.halt(); }; for (const i of ['jyPlay', 'jyReset', 'jyShindo', 'jyFix', 'jyT', 'jyTP', 'jyBT', 'jyBP', 'jyBS']) for (const t of ['click', 'input', 'pointerdown']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🏠', wait: '部屋をじゅんびしています', file: 'jishin-yure-shindo', labels: { auto: '▶ 通しで見る' } });
