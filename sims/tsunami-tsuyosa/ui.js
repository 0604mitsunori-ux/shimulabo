// 津波の強さ：3Dの画面と、ボタンをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'town'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = !e.dataset.on.split(' ').includes(m); };
// 通しで見ている間に、つまみやボタンをさわったら、通しを止めて元にもどす（さわった操作は、そのまま効く）
const quit = e => { if (!S.auto || !e.isTrusted) return; const t = e.target, b = t.type === 'checkbox', r = t.type === 'range', v = b ? t.checked : t.value; V.halt(); if (b) t.checked = v; else if (r) t.value = v; }; for (const i of ['tsH', 'tsHP', 'tsV', 'tsPlay', 'tsAuto', 'tsCalm', 'tsTw', 'tsTt', 'tsSp', 'tsDest', 'eD1', 'eD2', 'eW', 'eWP', 'eDl', 'eDP', 'eA']) for (const t of ['click', 'input']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🌊', wait: '町をじゅんびしています', file: 'tsunami-tsuyosa', labels: { auto: '▶ 全部を通しで見る' } });
