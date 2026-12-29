// 地球が10倍：3Dの画面と、ボタン・つまみをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'main'; el.before(s); s.append(el); el.append($('ckToast')); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V, tg = $('ckTag');
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = !e.dataset.on.split(' ').includes(m); };
hooks.data = s => { if (tg.textContent !== s) { tg.textContent = s; tg.hidden = !s; } };
// 通しで見ている間に、つまみやボタンをさわったら、通しを止めて元にもどす
const quit = e => { if (S.auto && e.isTrusted) V.halt(); }; for (const i of ['ckK', 'ckMode', 'ckPre', 'ckTour', 'ckPlay', 'ckJin', 'ckBin', 'ckWin']) for (const t of ['click', 'input', 'pointerdown']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🌍', wait: '地球をじゅんびしています', file: 'chikyu-10bai', labels: { auto: '▶ 全部を通しで見る' } });
