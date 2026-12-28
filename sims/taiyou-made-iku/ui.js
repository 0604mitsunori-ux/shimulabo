// 太陽まで行ってみる：3Dの画面と、ボタン・説明カード・点線の丸をつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'trip'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V, tx = (e, s) => { if (e.textContent !== s) e.textContent = s; };
for (const i of ['tySky', 'tyRing', 'tyCard', 'tyRtP', 'tyHint']) el.append($(i)); hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = e.dataset.on !== m; };
hooks.data = () => { const st = M.st; tx($('tyRtP'), st.run ? '⏩ ' + M.rateText() : ''); $('tyRtP').classList.toggle('on', st.run && S.mode === 'trip'); $('tyCard').classList.toggle('hd', S.mode !== 'trip' || S.auto); el.classList.toggle('arr', st.arrived); };
const quit = e => { if (S.auto && e.isTrusted) V.halt(); }; for (const i of ['tyGo', 'tyBack', 'tyVeh', 'tyRate', 'tyD', 'tyDP', 'tyW']) for (const t of ['click', 'input']) $(i).addEventListener(t, quit, true); for (const i of ['tyRoute', 'tySky']) $(i).addEventListener('pointerdown', quit, true);
await kit(V, { icon: '☀️', wait: '宇宙をじゅんびしています', file: 'taiyou-made', labels: { auto: '▶ 通しで見る' } });
