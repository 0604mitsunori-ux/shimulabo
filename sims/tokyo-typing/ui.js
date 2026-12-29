// 東京タイピング：3Dの画面と、ボタンをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'run'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText(); M.halt = () => { V.halt(); V.home(); };
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = !e.dataset.on.split(' ').includes(m); };
// 見る所のボタンをおしても、文字を打つ所（スマホのキーボード）はそのまま
$('kAct').addEventListener('pointerdown', e => { if (M.playing()) e.preventDefault(); });
$('kAct').addEventListener('click', e => { if (M.playing()) e.target.closest('button')?.blur(); });
// 通しで見ている間に、つまみやボタンをさわったら、通しを止めて元にもどす（さわった操作は、そのまま効く）
const quit = e => { if (!S.auto || !e.isTrusted) return; const t = e.target, r = t.type === 'range', v = t.value; V.halt(); if (r) t.value = v; }; for (const q of document.querySelectorAll('#resultPanel button:not(#kAuto), #resultPanel input')) if (!el.contains(q)) for (const t of ['click', 'input']) q.addEventListener(t, quit, true);
// スマホで打っている間は、見る所のボタンを1つにまとめる（おすたびに、つぎの見る所へ）
{ const b = document.createElement('button'); b.type = 'button'; b.id = 'kView'; b.className = 'kx-ic1'; b.setAttribute('aria-label', '見る所をかえる'); b.textContent = '👁'; el.append(b); b.addEventListener('pointerdown', e => e.preventDefault()); b.addEventListener('click', e => { e.stopPropagation(); const L = [...document.querySelectorAll('#kAct [data-g=vr] button')], i = L.findIndex(q => q.classList.contains('on')); L[(i + 1) % L.length].click(); b.blur(); }); }
await kit(V, { icon: '🚃', wait: '東京の町をじゅんびしています', file: 'tokyo-typing', labels: { auto: '▶ 見どころを通しで見る' } });
