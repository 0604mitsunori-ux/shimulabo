// 流星便：画面まわり（題名・計器・結果・ランキング表）とゲームのつなぎ
import { Game, MODES, WEAPON, BOSS } from './game.js';
import { Sound } from './audio.js';
import * as Rank from './rank.js';
const $ = i => document.getElementById(i), root = $('rs'), num = n => Math.round(n).toLocaleString('ja-JP'), esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const KM = { easy: 'やさしい', normal: 'ふつう', hard: 'むずかしい' }; let G = null, mode = 'normal', bodyNow = null, res = null;
const show = (id, v) => { $(id).hidden = !v; }, touch = matchMedia('(pointer:coarse)').matches; root.classList.toggle('touch', touch);
let mt = 0; const msg = (a, b, cls = '', t = 2600) => { const e = $('rsMsg'); e.className = 'rs-msg ' + cls; e.innerHTML = `<b>${a}</b>${b ? `<span>${b}</span>` : ''}`; e.hidden = false; void e.offsetWidth; e.classList.add('on'); clearTimeout(mt); mt = setTimeout(() => { e.classList.remove('on'); }, t); };
const pips = (n, m) => { let s = ''; for (let i = 0; i < m; i++) s += `<i class="${i < n ? 'on' : ''}"></i>`; return s; };
const old = {}; const put = (id, v, html) => { if (old[id] === v) return; old[id] = v; html ? $(id).innerHTML = v : $(id).textContent = v; };
const ui = {
  hud(g) {
    put('hScore', num(g.score)); put('hMul', '×' + g.mult); $('hMulW').classList.toggle('hot', g.mult > 1); $('hMulB').style.transform = `scaleX(${g.mult > 1 ? Math.max(0, Math.min(1, g.multT / 12)) : 0})`; put('hBest', num(Math.max(Rank.best(), g.score)));
    put('hShield', pips(Math.max(0, g.shield), Math.max(g.M.shield, g.shield)), 1); put('hLife', '×' + Math.max(0, g.lives - (g.s.dead ? 0 : 1))); const w = WEAPON[g.w]; put('hWn', w.n); $('hW').style.setProperty('--c', w.css); put('hLv', pips(g.lv, 4), 1); put('hWell', pips(g.stock, 3), 1); $('hWellG').style.transform = `scaleX(${g.stock >= 3 ? 1 : g.gauge})`; $('rsBomb').classList.toggle('ready', g.stock > 0); put('bombN', String(g.stock));
    if (bodyNow) { const d = Math.max(0, Math.hypot(bodyNow.x - g.s.x, bodyNow.y - g.s.y) - bodyNow.R); $('hBody').classList.toggle('near', d < 2.3); }
  },
  pop(t, x, y, c = '') { const e = document.createElement('span'); e.className = 'rs-pop ' + c; e.textContent = t; e.style.left = Math.max(small() ? 22 : 9, Math.min(small() ? 78 : 91, x * 100)) + '%'; e.style.top = Math.max(12, Math.min(88, y * 100)) + '%'; const b = $('rsPops'); if (b.children.length > 9) b.firstChild.remove(); b.append(e); setTimeout(() => e.remove(), 1300); },
  stage(n, s) { bodyNow = null; show('hBody', false); put('hStage', `${n}`); msg(s.name, `ステージ ${n}　${s.en || ''}`, 'stage', 2900); },
  body(b) { bodyNow = b; show('hBody', !!b); if (b) { put('hBn', b.name); put('hBg', b.g + ' m/s²'); } },
  boss(n, r) { show('hBoss', !!n); if (n) { put('hBossN', n); $('hBossB').style.transform = `scaleX(${r})`; } },
  warn(n) { msg('大型機 接近', n, 'warn', 2500); },
  pause(v) { show('rsPause', v); }, sound(v) { $('rsSnd').setAttribute('aria-pressed', v); $('rsSnd').classList.toggle('off', !v); try { localStorage.setItem('ryuseibin:snd', v ? '1' : '0'); } catch (e) { } },
  deliver(lap, next) { show('rsMsg', false); $('rsPops').textContent = ''; show('rsDeliver', true); $('dvN').textContent = lap; $('dvGo').onclick = () => { show('rsDeliver', false); next(); }; Sound.stop(1.2); $('dvGo').focus({ preventScroll: true }); },
  over(g) { result(g); }
};
function result(g) {
  const r = g.rec; res = { score: g.score, mode: g.mode, stage: r.stage, sec: g.play, rec: { ...r }, sent: false }; const nb = Rank.saveBest(g.score); root.classList.remove('playing'); show('rsHud', false); show('rsMsg', false); show('rsOver', true);
  $('ovScore').textContent = num(g.score); $('ovNew').hidden = !nb || g.score <= 0; $('ovMeta').textContent = `${KM[g.mode]}・ステージ${r.stage}まで・${Math.floor(g.play / 60)}分${String(Math.floor(g.play % 60)).padStart(2, '0')}秒`;
  $('ovRec').innerHTML = [['こわした数', r.kill], ['曲げて当てた弾', r.curve], ['スイングバイ', r.swing], ['いちばん高い倍率', '×' + r.best]].map(([a, b]) => `<div><span>${a}</span><b>${b}</b></div>`).join(''); $('ovName').value = Rank.myName(); $('ovErr').textContent = ''; $('ovForm').hidden = false; $('ovDone').hidden = true; $('ovCont').hidden = r.stage < 2; $('ovCont').textContent = `ステージ${r.stage}から（0点で）`; $('ovSend').disabled = false;
}
$('ovForm').addEventListener('submit', async e => {
  e.preventDefault(); if (!res || res.sent) return; const c = Rank.checkName($('ovName').value); if (c.e) { $('ovErr').textContent = c.e; return; } res.sent = true; $('ovSend').disabled = true; $('ovErr').textContent = 'のせています…';
  const r = await Rank.submit({ ...res, name: c.n }); if (r.e) { res.sent = false; $('ovSend').disabled = false; $('ovErr').textContent = r.e; return; }
  $('ovForm').hidden = true; const d = $('ovDone'); d.hidden = false; d.innerHTML = r.from === 'online' ? `<b>${r.rank}位</b>に入りました！` : r.local ? `この端末に記録しました。<small>${esc(r.msg || '')}</small>` : `この端末で<b>${r.rank}位</b>です！`; res.rank = r.rank; me = r; Sound.pick(); draw(tab, true);
});
let me = null, tab = 'day';
async function draw(p, fresh) {
  tab = p; for (const b of document.querySelectorAll('.rk-tabs button')) b.setAttribute('aria-pressed', b.dataset.p === p); const v = await Rank.board(p, fresh); if (tab !== p) return; const R = v.rows, mine = x => me && x.name === me.name && x.at === me.at;
  $('rkNote').textContent = v.from === 'online' ? 'みんなのランキングです。' : Rank.online() ? 'いまはつながらないので、この端末の記録を出しています。' : 'いまは、この端末で遊んだ記録だけがのります。';
  const top = [1, 0, 2].map(i => { const x = R[i]; return `<div class="p${i + 1}${x && mine(x) ? ' me' : ''}"><i>${i + 1}</i><b>${x ? esc(x.name) : '—'}</b><span>${x ? num(x.score) : 'あなたかも'}</span><small>${x ? `${KM[x.mode] || ''}・ステージ${x.stage}` : ''}</small></div>`; }).join(''); $('rkTop').innerHTML = top;
  $('rkList').innerHTML = R.slice(3, 30).map((x, i) => `<li class="${mine(x) ? 'me' : ''}"><i>${i + 4}</i><b>${esc(x.name)}</b><small>${KM[x.mode] || ''}・ステージ${x.stage}</small><span>${num(x.score)}</span></li>`).join(''); $('rkEmpty').hidden = R.length > 0; const t3 = R.slice(0, 3); $('ttTop').innerHTML = t3.length ? t3.map((x, i) => `<li><i>${i + 1}</i><b>${esc(x.name)}</b><span>${num(x.score)}</span></li>`).join('') : ''; $('ttRank').hidden = !t3.length;
}
for (const b of document.querySelectorAll('.rk-tabs button')) b.onclick = () => draw(b.dataset.p);
// ---- 画面いっぱい ----
const full = v => { root.classList.toggle('full', v); document.documentElement.classList.toggle('rs-lock', v); $('rsFull').setAttribute('aria-pressed', v); setTimeout(() => G && G.resize(), 30); };
const small = () => matchMedia('(max-width:820px)').matches || touch;
$('rsFull').onclick = () => { const v = !root.classList.contains('full'); full(v); if (v && !touch && root.requestFullscreen) root.requestFullscreen().catch(() => { }); else if (!v && document.fullscreenElement) document.exitFullscreen(); }; document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && root.classList.contains('full') && !touch) full(false); });
function play(stage = 1) { if (!G || G.state === 'load') return; for (const i of ['rsTitle', 'rsOver', 'rsPause', 'rsDeliver']) show(i, false); show('rsHud', true); root.classList.add('playing'); if (small()) full(true); else root.scrollIntoView({ block: 'center', behavior: 'smooth' }); for (const k in old) delete old[k]; Rank.begin(stage); G.start(mode, stage); Sound.toggle(!$('rsSnd').classList.contains('off')); document.activeElement && document.activeElement.blur(); if (window.gtag) gtag('event', 'ryusei_start', { mode }); }
function home() { for (const i of ['rsOver', 'rsPause', 'rsHud', 'rsDeliver']) show(i, false); show('rsTitle', true); root.classList.remove('playing'); $('rsMsg').classList.remove('on'); G.quit(); full(false); if (document.fullscreenElement) document.exitFullscreen(); }
$('ttGo').onclick = () => play(1); $('ovAgain').onclick = () => play(1); $('ovCont').onclick = () => play(res.stage); $('ovHome').onclick = home; $('psHome').onclick = home; $('psGo').onclick = () => G.pause(); $('rsPauseB').onclick = () => G.pause(); $('rsSnd').onclick = () => { Sound.init(); ui.sound(Sound.toggle()); };
$('rsBomb').addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); G.fireWell(); });
for (const b of document.querySelectorAll('#ttMode button')) b.onclick = () => { mode = b.dataset.m; for (const c of document.querySelectorAll('#ttMode button')) c.setAttribute('aria-pressed', c === b); };
const txt = () => res ? `【流星便】${num(res.score)}点（${KM[res.mode]}・ステージ${res.stage}）${res.rank && Rank.online() ? `・ランキング${res.rank}位` : ''}。弾が重力で曲がる宇宙シューティング、きみは何点？` : '【流星便】弾が重力で曲がる、3Dの宇宙シューティング。月やブラックホールの引力を使って、星の種をとどけよう。', url = 'https://shimulabo.com/sims/ryuseibin-shooting/';
const tw = () => window.open('https://twitter.com/intent/tweet?text=' + encodeURIComponent(txt() + '\n#流星便 #シミュラボ\n') + '&url=' + encodeURIComponent(url)); $('ovX').onclick = tw; $('shareBtn').addEventListener('click', tw);
$('copyBtn').addEventListener('click', async () => { try { await navigator.clipboard.writeText(txt() + ' ' + url); $('copyBtn').textContent = 'コピーしました'; setTimeout(() => $('copyBtn').textContent = '結果をコピー', 1800); } catch (e) { } });
try { if (localStorage.getItem('ryuseibin:snd') === '0') { Sound.toggle(false); ui.sound(false); } } catch (e) { }
draw('day').then(() => { if ($('rkEmpty').hidden) return; draw('all').then(() => { if (!$('rkEmpty').hidden) draw('day'); }); });
(async () => {
  try { G = new Game($('rsCv'), ui); } catch (e) { console.error(e); $('rsLoad').innerHTML = 'この端末では3Dのゲームを動かせません。<br>ちがうブラウザか、新しい端末でためしてください。'; return; }
  window.__t = Object.assign(window.__t || {}, { G, ui, Rank, BOSS, play, full, home, Sound, setMode: m => { mode = m; } });
  new IntersectionObserver(e => { G.visible = e[e.length - 1].isIntersecting; if (!G.visible && G.state === 'play' && !root.classList.contains('full')) G.pause(true); }, { threshold: 0.02 }).observe(root); G.visible = true; new ResizeObserver(() => G.resize()).observe(root);
  try { await G.load(p => { $('rsBar').style.transform = `scaleX(${p})`; }); } catch (e) { console.error(e); $('rsLoad').textContent = '読みこみに失敗しました。ページを開きなおしてください。'; return; }
  root.classList.add('ready'); show('rsLoad', false); show('rsTitle', true); window.__t.ready = true;
})();
