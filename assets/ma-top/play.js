// 「買った会社、全員辞めました。」をページの中で開く（PCは枠の中、スマホは画面いっぱい）＋ 会社の値段の計算
(() => {
  const ME = document.currentScript.src, box = document.querySelector('.mag-box'), R = /^[0-9a-z.\-]{10,90}$/, r = new URLSearchParams(location.search).get('r'), SRC = new URL('../../sims/ma-simulation/play.html', ME).href + (r && R.test(r) ? '#r=' + r : ''), SO = new URL(SRC).origin; let full = null;
  const ev = (n, o) => { try { gtag('event', n, o); } catch (e) { } };
  const frame = () => { const f = document.createElement('iframe'); f.src = SRC; f.title = 'M&Aシミュレーションゲーム「買った会社、全員辞めました。」'; f.allow = 'fullscreen; autoplay; clipboard-write; web-share'; return f; };
  const close = () => { if (!full) return; full.remove(); full = null; document.documentElement.style.overflow = ''; };
  const open = where => {
    ev('ma_play', { where });
    if (matchMedia('(max-width:820px),(max-height:500px)').matches) { if (full) return; full = document.createElement('div'); full.className = 'mag-full'; const b = document.createElement('button'); b.type = 'button'; b.textContent = '← ページにもどる（自動で保存されます）'; b.onclick = () => history.back(); full.append(b, frame()); document.body.append(full); document.documentElement.style.overflow = 'hidden'; history.pushState({ mag: 1 }, ''); }
    else { if (!box.querySelector('iframe')) box.replaceChildren(frame()); box.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  };
  addEventListener('message', e => {
    const f = document.querySelector('.mag-box iframe,.mag-full iframe'), d = e.data; if (!f || e.source !== f.contentWindow || e.origin !== SO || !d || d.ma !== 1) return;
    try { if (d.op === 'get') { const v = {}; for (const k of ['save', 'rank']) { const x = localStorage.getItem('ma_game:' + k); if (x) v[k] = JSON.parse(x); } f.contentWindow.postMessage({ ma: 1, op: 'got', v }, SO); } else if (d.op === 'put' && /^(save|rank)$/.test(d.k)) { if (d.v === null) localStorage.removeItem('ma_game:' + d.k); else { const s = JSON.stringify(d.v); if (s.length < 9e5) localStorage.setItem('ma_game:' + d.k, s); } } } catch (x) { }
  });
  addEventListener('popstate', close); document.addEventListener('click', e => { const t = e.target.closest('[data-mag-play]'); if (!t || !box) return; e.preventDefault(); open(t.dataset.magPlay); });
  if (box && (location.hash === '#play' || SRC.includes('#r='))) open('link');
  // 表が画面に入ったら、棒をのばす
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(L => L.forEach(x => { if (x.isIntersecting) { x.target.classList.add('on'); io.unobserve(x.target); } }), { threshold: .25 }); document.querySelectorAll('.mag-bars').forEach(x => io.observe(x)); } else document.querySelectorAll('.mag-bars').forEach(x => x.classList.add('on'));
  // ---- 会社の値段と、手数料の計算（万円）
  const f = document.querySelector('.mag-calc'); if (!f) return; const y = n => { n = Math.round(n); const a = Math.abs(n), o = Math.floor(a / 1e4), m = a % 1e4; return (n < 0 ? '−' : '') + (o ? o.toLocaleString() + '億' : '') + (m || !o ? m.toLocaleString() + '万' : '') + '円'; };
  const fee = v => { let p = 0, s = 0; for (const [t, k] of [[5e4, .05], [1e5, .04], [5e5, .03], [1e6, .02], [Infinity, .01]]) { if (v > p) s += (Math.min(v, t) - p) * k; p = t; } return Math.max(500, s); };
  const run = () => { const v = n => Math.max(0, Math.min(1e7, +f.elements[n].value || 0)), e = v('e'), row = m => { const p = e * m - v('d') + v('c'); return p > 0 ? [y(p), y(fee(p))] : ['値段がつきにくい計算', '—']; }; [['a', 3.6], ['b', 7.3]].forEach(([k, m]) => { const [p, q] = row(m); f.querySelector('.p' + k).textContent = p; f.querySelector('.f' + k).textContent = q; }); };
  let sent = 0; f.addEventListener('input', () => { run(); if (!sent) { sent = 1; ev('ma_calc', {}); } }); f.addEventListener('submit', e => e.preventDefault()); run();
})();
