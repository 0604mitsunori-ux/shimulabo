// サンタの世界一周：3Dの画面と、ボタンをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'fly'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = !e.dataset.on.split(' ').includes(m); };
// 音：ページのボタンと、3Dの画面のボタンを、いつも同じにする
{ let b = 0; const a = $('stSnd'), k = $('kSnd'); a.addEventListener('click', () => { if (b) return; b = 1; if (!!V.snd?.on !== M.sndOn) k.click(); b = 0; }); k.addEventListener('click', () => setTimeout(() => { if (b) return; b = 1; if (!!V.snd?.on !== M.sndOn) a.click(); b = 0; })); }
// 通しで見ている間に、つまみやボタンをさわったら、通しを止めて元にもどす（さわった操作は、そのまま効く）
const quit = e => { if (!S.auto || !e.isTrusted) return; const t = e.target.closest('input,button') || e.target, r = t.type === 'range', v = t.value; V.halt(); if (r) t.value = v; }; for (const e of [...['gT', 'gPlay', 'sN', 'sR', 'sK', 'sS', 'sL', 'mT', 'mNow', 'mPlay'].map($), ...document.querySelectorAll('[data-lv],[data-dir]')]) if (e) for (const t of ['click', 'input']) e.addEventListener(t, quit, true);
await kit(V, { icon: '🎅', wait: 'そりを じゅんびしています', file: 'santa-sekai', labels: { auto: '▶ 全部を通しで見る' } });
