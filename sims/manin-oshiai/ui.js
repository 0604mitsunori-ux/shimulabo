// 満員電車の押し合い：3Dの画面と、ボタンをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText();
// 通しで見ている間に、つまみやボタンをさわったら、通しを止めて元にもどす（さわった操作は、そのまま効く）
const quit = e => { if (!S.auto || !e.isTrusted) return; const t = e.target, r = t.type === 'range', v = t.value; V.halt(); if (r) t.value = v; }; for (const q of document.querySelectorAll('#resultPanel button:not(#kAuto), #resultPanel input')) if (!el.contains(q)) for (const t of ['click', 'input']) q.addEventListener(t, quit, true);
await kit(V, { icon: '🚃', wait: '電車をじゅんびしています', file: 'manin-oshiai', labels: { auto: '▶ 通しで見る' } });
