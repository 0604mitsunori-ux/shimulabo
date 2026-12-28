// 海が熱湯だったら：3Dの画面と、ボタン・つまみをつなぐ
import { g as M } from './model.js'; const $ = i => document.getElementById(i), el = $('view3d');
{ const s = document.createElement('div'); s.className = 'cx-slot'; s.dataset.m = 'main'; el.before(s); s.append(el); }
const lp = document.querySelector('.un-lp'), li = [...lp.querySelectorAll('b')]; let ang = 0, tp = performance.now(), hi = -1, kk = 0;
const V = await import('./view3d.js'), { kit } = await import('../../assets/cine/kit.js'), { hooks, S } = V, tx = (e, s) => { if (e.textContent !== s) e.textContent = s; };
hooks.share = () => M.shareText();
hooks.mode = m => { for (const e of document.querySelectorAll('#kAct [data-on]')) e.hidden = !e.dataset.on.split(' ').includes(m); };
hooks.data = T => { const b = $('unGo'), s = M.st.play ? '⏸ 一時停止' : T >= 99.9 ? '🔁 もう一度' : '▶ 温度を上げる'; tx(b, s); el.classList.toggle('hot', T >= 60 && S.mode !== 'deep');
  const n = performance.now(), dt = Math.min(.1, (n - tp) / 1000), k = M.scene(T).steam; tp = n; kk += (k - kk) * (1 - Math.exp(-dt * 1.2)); if (S.mode !== 'earth') return; ang = (ang + dt * (22 + 150 * k)) % 360; lp.style.setProperty('--a', ang.toFixed(1) + 'deg'); lp.style.setProperty('--k', kk.toFixed(3)); const i = Math.floor(((ang + 45) % 360) / 90); if (i !== hi) { hi = i; li.forEach((e, j) => e.classList.toggle('on', j === i)); } };
$('unGo').addEventListener('click', () => M.play()); $('unNow').addEventListener('click', () => { M.st.play = false; M.setT(20.9); });
const quit = e => { if (S.auto && e.isTrusted) V.halt(); }; $('unTop').addEventListener('click', () => M.setDepth(0)); $('unVent').addEventListener('click', () => M.setDepth(M.K.VENT_D)); for (const i of ['unGo', 'unNow', 'unTop', 'unVent', 'unT', 'unPre', 'unPlay', 'unReset', 'unD', 'unDP', 'unDeep']) for (const t of ['click', 'input', 'pointerdown']) $(i).addEventListener(t, quit, true);
await kit(V, { icon: '🌊', wait: '海をじゅんびしています', file: 'umi-nettou', labels: { auto: '▶ 通しで見る' } });
