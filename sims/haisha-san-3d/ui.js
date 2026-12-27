import { share } from '../../assets/cine/share.js'; share();
// 歯医者さん3D：ボタンと表示
import * as V from './view3d.js';
import { clamp } from '../../assets/cine/core.js';
const { S, c, hooks, STEPS, LV, lvOf } = V, MQ = matchMedia('(max-width:640px)'), $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], el = $('#view3d');
$('#hsSnd').addEventListener('click', () => $('#hsSnd').textContent = $('#hsSnd').getAttribute('aria-pressed') === 'true' ? '🔊' : '🔇');
// ── 文字の案内
const pop = $('#hsPop'); let pt = 0; hooks.say = (a, b = '') => { clearTimeout(pt); if (!a) { pop.classList.remove('on'); return; } pop.innerHTML = '<b></b><span></span>'; pop.firstChild.textContent = a; pop.lastChild.textContent = b; pop.classList.add('on'); if (/home|room|grow/.test(S.mode)) pt = setTimeout(() => pop.classList.remove('on'), 6500); };
hooks.bar = k => $('#hsBar').style.width = k * 100 + '%';
STEPS.forEach((t, i) => { const e = document.createElement('li'); e.textContent = t; e.dataset.i = i; $('#hsStep').appendChild(e); });
hooks.step = i => { $('#hsStep').hidden = i < 0; $$('#hsStep li').forEach((e, k) => { e.className = k < i ? 'ok' : k === i ? 'on' : ''; }); };
// ── 自分で治すときの表示
const HUD = { drill: '残りのむし歯', fill1: 'つめた量', cure1: 'かたさ', fill2: 'つめた量', cure2: 'かたさ', polish: 'つるつる度' };
hooks.self = o => {
  const b = $('#hsHud'); b.hidden = !o || o.step === 'done'; $('#hsSkip').hidden = b.hidden; if (b.hidden) return; $('#hsHn').textContent = HUD[o.step]; const v = o.step === 'drill' ? 1 - o.p : o.p; $('#hsHv').textContent = Math.round(clamp(v) * 100); b.style.setProperty('--k', clamp(v)); b.dataset.s = o.step;
  const w = $('#hsWarn'), g = o.gap ?? 9; w.hidden = o.step !== 'drill' || (g > .16 && !o.ok); w.textContent = o.ok ? 'そこは、元気な歯です' : g < .08 ? '神経の、すぐ上です' : '神経に近づいています';
};
// ── ボタン
const go = $('#hsGo'), my = $('#hsMy'), th = $('#hsRm'), title = { home: 'おく歯に、むし歯', room: '診療室', auto: '治療を見る', self: '自分で治す', grow: 'むし歯の進み方' };
hooks.mode = () => {
  const m = S.mode, mob = MQ.matches; el.dataset.m = m; $('#hsName').textContent = title[m]; go.textContent = m === 'auto' ? '■ とめる' : mob ? '▶ 治療を見る' : '▶ 治療をはじめから見る'; my.textContent = m === 'self' ? (S.done ? '↩ もう一度' : '■ やめる') : '🦷 自分で治す'; go.hidden = m === 'self' && !S.done; my.hidden = m === 'auto'; th.hidden = m === 'auto' || (m === 'self' && !S.done); th.textContent = m === 'room' ? '🦷 口の中へ' : mob ? '🛋 診療室' : '🛋 診療室を見る';
  const gr = m === 'grow'; $('#hsFix').textContent = S.fix === 1 ? '治しているところ…' : S.fix === 2 ? '↩ 治す前にもどす' : '🩺 この段階の治し方を見る'; $('#hsFix').disabled = S.fix === 1; $('#hsX').classList.toggle('on', gr && !!S.xr); $('#hsX').setAttribute('aria-pressed', String(gr && !!S.xr)); $('#hsIn').classList.toggle('on', gr); $('#hsIn').setAttribute('aria-pressed', String(gr)); data();
};
const see = () => { const r = el.getBoundingClientRect(); if (r.top < -40 || r.bottom > innerHeight + 200) window.scrollTo({ top: r.top + scrollY - 72, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
go.onclick = () => S.mode === 'auto' ? V.home() : V.auto(); my.onclick = () => S.mode === 'self' && !S.done ? V.home() : V.self(); th.onclick = () => S.mode === 'room' ? V.home() : V.room(); $('#hsSkip').onclick = () => V.skip();
// ── 進み方
const TX = [
  ['CO', '穴があく前', '表面の結晶がくずれて、白くにごって見えます。痛みはありません。', 'けずらずに、フッ化物と歯みがきで、もとにもどせることがあります。'],
  ['C1', 'エナメル質に穴', '歯のいちばん外の、かたい層に小さな穴があきました。痛みは、ほとんどありません。', '悪いところを小さくけずって、つめます。'],
  ['C2', '象牙質まで', '入り口は小さくても、中のやわらかい層で横に広がります。痛むことがあります。', 'けずって、歯と同じ色の樹脂などをつめます。大きいときは、型をとって作ったものを入れます。'],
  ['C3', '神経まで', '歯髄（神経と血管）まで細菌が入りました。がまんできないほど痛むことがあります。', '神経を取り、根の中をきれいにしてから、ゴムなどの材料をつめます。土台を作って、かぶせます。'],
  ['C4', '根だけになった', '歯の頭がくずれて、根だけが残っています。あごの骨の中に、膿がたまることもあります。', '多くの場合、歯を抜くことになります。'],
];
const MID = [.5, 1.05, 2, 3, 4]; LV.forEach((t, i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = '<b></b><span></span>'; b.firstChild.textContent = t;  b.onclick = () => { V.grow(MID[i]); see(); }; $('#hsLv').appendChild(b); });
$('#hsS').oninput = e => V.grow(+e.target.value); $('#hsIn').onclick = () => { S.mode === 'grow' ? V.home() : V.grow(S.s); see(); };
$('#hsX').onclick = async () => { const v = !(S.mode === 'grow' && S.xr); if (S.mode !== 'grow') await V.grow(S.s); V.xray(v); if (v) hooks.say('レントゲン', '枠を指で動かすと、いろいろな所を調べられます'); see(); };
$('#hsFix').onclick = async () => { if (S.fix === 2) { V.grow(S.s); return; } if (S.mode !== 'grow') await V.grow(S.s); see(); V.fix(); };
const SH = ['穴の前', '表面の穴', '象牙質', '神経', '根だけ']; function data() { const l = lvOf(S.s), t = TX[l], mob = MQ.matches; $('#hsS').value = S.s; $$('#hsLv button').forEach((b, i) => { b.lastChild.textContent = mob ? SH[i] : TX[i][1]; b.classList.toggle('on', i === l); b.setAttribute('aria-pressed', String(i === l)); }); $('#hsT').textContent = `${t[0]}：${t[1]}`; $('#hsD').textContent = t[2]; $('#hsC').textContent = t[3]; $('#hsLast').dataset.l = l; }
hooks.data = data; MQ.addEventListener('change', () => hooks.mode());
$('#hsShot').onclick = () => { c.draw(0); const a = document.createElement('a'); a.download = 'haisha-san.png'; c.canvas.toBlob(b => { a.href = URL.createObjectURL(b); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }); };
const ld = el.querySelector('.load');
// 最初の1枚が、画面に本当に出るまで「じゅんび中」を見せておく（黒い画面を見せない）
const cv = document.createElement('div'); cv.id = 'hsCover'; cv.innerHTML = '<i>🦷</i><span>診療室のじゅんび中…</span>'; el.appendChild(cv); const cs = cv.lastChild; hooks.load = p => { cs.textContent = `診療室のじゅんび中… ${Math.round((p || 0) * 100)}%`; };
await V.boot(); ld?.remove(); hooks.mode();
{ const gl = c.r.getContext(), t0 = performance.now(); let n = 0, sy = null; const open = () => { cv.classList.add('off'); setTimeout(() => cv.remove(), 600); if (!new URLSearchParams(location.search).get('og')) hooks.say('おく歯に、むし歯があります', '下のボタンから、治療をはじめよう'); }; c.on(() => { n++; }); const chk = () => { if (n >= 3 && !sy && gl.fenceSync) { sy = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); } if ((sy && gl.getSyncParameter(sy, gl.SYNC_STATUS) === gl.SIGNALED) || (n > 3 && !gl.fenceSync) || (n && performance.now() - t0 > 12000)) { open(); return; } setTimeout(chk, 60); }; chk(); }
