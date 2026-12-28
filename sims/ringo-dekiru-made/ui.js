// りんごができるまで：3Dの画面と、ボタン・カレンダーをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d'), D = document;
{ const s = D.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'main'; el.before(s); s.append(el); }
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V;
hooks.share = () => M.shareText(); hooks.mode = m => { for (const e of D.querySelectorAll('#kAct [data-on]')) e.hidden = e.dataset.on !== m; if (m !== 'main') { hooks.spd(''); hooks.ask(''); } };
const sp = $('rgSp'), ask = $('rgAsk'); let s0 = '', a0 = ''; hooks.spd = t => { if (t !== s0) { s0 = t; sp.textContent = t; sp.hidden = !t; } };
// 満開と摘果で止まったとき、画面の中でえらべるようにする（下のボタンと同じはたらき）
hooks.ask = k => { if (k === a0) return; a0 = k; ask.hidden = !k; el.classList.toggle('ask', !!k); if (!k) { ask.innerHTML = ''; return; } const src = [...D.querySelectorAll(k === 'pol' ? '#rgPol button' : '#rgThin button')]; ask.innerHTML = `<b>${k === 'pol' ? '🐝 どの品種の花粉をつける？' : '✂ 実を、どれだけへらす？'}</b><div></div>`; for (const b of src) { const n = D.createElement('button'); n.type = 'button'; n.textContent = b.textContent; n.onclick = () => b.click(); ask.lastChild.append(n); } };
hooks.gb = () => D.querySelectorAll('#rgGB button').forEach(x => x.classList.toggle('on', x.dataset.g === M.st.g)); hooks.mark0 = 0;
// さわったら、通し再生はおわる
const quit = e => { if (S.auto && (e.isTrusted || e.detail === 7)) V.halt(); }; for (const i of ['rgPlay', 'rgReset', 'rgVar', 'rgSpd', 'rgPol', 'rgThin', 'rgTime', 'rgCutR', 'rgCutB', 'rgGB']) for (const t of ['click', 'input', 'pointerdown']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🍎', wait: 'りんご畑をじゅんびしています', file: 'ringo-dekiru-made', labels: { auto: '▶ 通しで見る' } });
