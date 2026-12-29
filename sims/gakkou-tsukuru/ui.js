// 自分だけの学校：3Dの画面と、下のボタン・点数をつなぐ
import { g as M } from './model.js'; import * as V from './view3d.js'; import { kit } from '../../assets/cine/kit.js';
const { hooks, S } = V, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], st = M.st; hooks.halt = () => V.halt(); hooks.share = () => M.shareText();
hooks.view = () => { $('#gtNx').hidden = S.cam !== 'near'; $('#gtNk').hidden = S.cam !== 'follow' && S.cam !== 'eye'; };
hooks.data = () => { const s = M.sim, sc = M.score(); let n = 0; if (s) for (const k of s.kids) if (!k.gone && k.c >= 0) n++; hooks.hud(`${s ? M.clock(Math.min(s.t, s.end)) : '8:00'} ${M.phase()}`, n + '人', `${Math.round(sc.total)}点${V.c && V.c.cw < 520 ? '' : ' ' + M.starTxt(sc.total)}`); };
$('#gtSlow').addEventListener('change', e => { S.slow = e.target.checked; }); $('#gtFf').addEventListener('change', e => { S.ff = e.target.checked; });
// 通しで見ている間に、ほかのボタンをおしたら、止めて元にもどす
$$('#resultPanel button,#resultPanel input,#resultPanel select').forEach(e => { if (e.id === 'kAuto' || e.closest('.kx-ic')) return; for (const ev of ['pointerdown', 'click', 'input']) e.addEventListener(ev, () => { if (S.auto) V.halt(); }, true); });
// 置くものをえらんだら、置けるカメラにもどして、屋根をはずす
$('#gtTools').addEventListener('click', e => { if (!e.target.closest('button')) return; if (S.cam !== 'all' && S.cam !== 'top') V.set.cam('all'); if (S.roof) V.set.roof(0); hooks.mark?.(); });
await kit(V, { icon: '🏫', wait: '学校をじゅんびしています', first: ['指ですべらせると、まわりから見られます', '下のボタンで部屋をえらんで、マスをタップすると置けます'], file: 'gakkou', labels: { auto: '▶ 通しで見る' } });
// 音のボタンは2つあるので、いっしょに切りかえる
const sb = $('#kSnd'), on = () => !!V.snd?.on; let busy = false; sb?.addEventListener('click', () => { if (busy) return; setTimeout(() => { if (st.snd !== on()) { busy = true; $('#gtSnd').click(); busy = false; } }, 0); }); $('#gtSnd').addEventListener('click', () => { if (busy) return; if (st.snd !== on()) { busy = true; sb?.click(); busy = false; } });
$('#view3d').addEventListener('pointerdown', e => { if (S.auto && e.target.classList.contains('cine-cv')) V.halt(); });
