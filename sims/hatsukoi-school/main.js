import { Game } from './game.js';
const root = document.getElementById('hk'), $ = s => root.querySelector(s), ld = $('.hk-ld');
const S = { 2: ['音：ぜんぶ', '<path d="M4 9v6h4l5 4V5L8 9zM16 9a4 4 0 010 6M18.5 6.5a8 8 0 010 11"/>'], 1: ['音：声なし', '<path d="M9 18V6l10-2v11"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="15" r="2.5"/>'], 0: ['音：なし', '<path d="M4 9v6h4l5 4V5L8 9zM16 9l6 6M22 9l-6 6"/>'] };
async function boot() {
  let g; try { g = new Game(root); } catch (e) { console.error(e); ld.innerHTML = '<div style="padding:20px;text-align:center">この端末では、3Dの画面を表示できませんでした。<br>ほかのブラウザで、ためしてください。</div>'; return; }
  window.HK = g; const u = new URLSearchParams(location.search), c = u.get('c'), s = parseInt(u.get('s'), 10); if (/^(hinata|kanade|ritsu|minato|taiga|hiyori|mio|kirari|shizuku|rin)$/.test(c || '')) { if (s >= 0 && s <= 100) g.chal = { c, s }; else g.jump = c; } if (g.jump || g.chal) { let mv = false; const no = () => { mv = true; }; for (const k of ['wheel', 'touchstart', 'pointerdown', 'keydown']) addEventListener(k, no, { once: true, passive: true }); const go = () => { if (!mv) scrollTo({ top: root.getBoundingClientRect().top + scrollY - 66, behavior: 'instant' }); }; go(); for (const t of [300, 900, 1800, 3200]) setTimeout(go, t); }
  const b = $('.hk-b-snd'), st = () => g.snd.on ? (g.snd.vo ? 2 : 1) : 0, dr = () => { const [t, p] = S[st()]; b.innerHTML = `<svg viewBox="0 0 24 24">${p}</svg>`; b.setAttribute('aria-label', t); b.title = t; }; dr();
  const toast = m => { let t = $('.hk-toast'); if (!t) { t = document.createElement('div'); t.className = 'hk-toast'; root.append(t); } t.textContent = m; t.classList.remove('on'); void t.offsetWidth; t.classList.add('on'); };
  b.onclick = () => { g.snd.start(); const n = (st() + 2) % 3; g.snd.setOn(n > 0); g.snd.setVoice(n === 2); dr(); toast(S[n][0]); };
  $('.hk-b-auto').onclick = e => { g.auto = !g.auto; e.currentTarget.setAttribute('aria-pressed', g.auto); toast(g.auto ? '自動で進みます' : '自動を止めました'); if (g.auto && g.adv && g.autoGo) g.autoGo(); }; $('.hk-b-log').onclick = () => g.logv(); $('.hk-b-full').onclick = () => g.full(!root.classList.contains('full'));
  $('.hk-b-quit').onclick = () => { const a = root.dataset.s; if (a === 'title') { g.full(false); return; } if (a === 'play' && !confirm('タイトルにもどりますか？（この回の点は消えます）')) return; g.title(); };
  g.title(); const T = performance.now(), w = () => { if (g.world.cur || performance.now() - T > 25e3) { ld.classList.add('off'); setTimeout(() => ld.remove(), 700); if (g.jump) g.select(g.jump); } else setTimeout(w, 120); }; w();
}
boot();
