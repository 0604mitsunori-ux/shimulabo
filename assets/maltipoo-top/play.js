// ラテミルブログの特設ページ：「マルプーと、暮らしたら。」をその場で開く（PCは枠の中、スマホは画面いっぱい）＋ 費用の計算
(() => {
  const BASE = document.currentScript.src;
  const SRC = new URL('../../sims/maltipoo-kurasu/play.html?from=lattemille', document.currentScript.src).href, box = document.querySelector('.dls-box'); let full = null;
  const ev = (n, o) => { try { gtag('event', n, o); } catch (e) { } };
  const frame = () => { const f = document.createElement('iframe'); f.src = SRC; f.title = '犬を飼うシミュレーションゲーム「マルプーと、暮らしたら。」'; f.allow = 'fullscreen; autoplay'; const g = new Image(); g.src = new URL('hero.webp', BASE).href; g.alt = ''; const w = document.createElement('p'); w.className = 'dls-wait'; w.innerHTML = '<span>子犬をよんでいます<i></i><i></i><i></i></span>'; return [g, w, f]; };
  const close = () => { if (!full) return; full.remove(); full = null; document.documentElement.style.overflow = ''; };
  const open = where => {
    ev('maltipoo_play', { where });
    if (matchMedia('(max-width:820px),(max-height:500px)').matches) {
      if (full) return; full = document.createElement('div'); full.className = 'dls-full'; const b = document.createElement('button'); b.type = 'button'; b.textContent = '← ページにもどる（1年ごとに自動で保存されます）'; b.onclick = () => history.back();
      full.append(b, ...frame()); document.body.append(full); document.documentElement.style.overflow = 'hidden'; history.pushState({ dls: 1 }, '');
    } else { if (!box.querySelector('iframe')) box.replaceChildren(...frame()); box.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  };
  // ゲームの保存の控え（save と best だけ）
  const SO = new URL(SRC).origin, P = 'maltipoo:';
  addEventListener('message', e => {
    const f = document.querySelector('.dls-box iframe,.dls-full iframe'), d = e.data; if (!f || e.source !== f.contentWindow || e.origin !== SO || !d || d.mk !== 1) return;
    try {
      if (d.get) { const o = {}; for (const k of ['save', 'best']) { const v = localStorage.getItem(P + k); if (v !== null) o[k] = v; } f.contentWindow.postMessage({ mkBack: o }, SO); }
      else if (/^(save|best)$/.test(d.put) && typeof d.v === 'string') localStorage.setItem(P + d.put, d.v);
      else if (d.del === 'save') localStorage.removeItem(P + 'save');
    } catch (x) { }
  });
  addEventListener('popstate', close);
  document.addEventListener('click', e => { const t = e.target.closest('[data-dls-play]'); if (!t || !box) return; e.preventDefault(); open(t.dataset.dlsPlay || 'poster'); });
  if (location.hash === '#play' && box) open('link');

  // ---- 費用の計算（ゲームと同じ金額。病院代だけは、調査の平均）
  const f = document.querySelector('.dls-calc'); if (!f) return;
  const FOOD = [60000, 105000], TRIM = [12000, 50000, 96000], INS = a => a < 5 ? 36000 : a < 8 ? 46000 : a < 11 ? 64000 : 88000, MED = 89120, OTHER = 34000 + 34000 + 22000, FIRST = 66000;
  const man = n => (n / 1e4 >= 100 ? Math.round(n / 1e4) : (n / 1e4).toFixed(1)).toLocaleString() + '万円', q = s => f.querySelector(s);
  const run = () => {
    const v = n => +f.elements[n].value, y = v('y'), ins = v('ins'); let i = 0; for (let a = 0; a < y; a++) i += ins ? INS(a) : 0;
    const L = [['おむかえ', v('dog') + FIRST], ['ごはん・おやつ', FOOD[v('food')] * y], ['トリミング', TRIM[v('trim')] * y], ['病院・治療', MED * (ins ? .3 : 1) * y], ['ペット保険', i], ['予防・日用品・光熱費', OTHER * y]], T = L.reduce((a, b) => a + b[1], 0), M = Math.max(...L.map(x => x[1]));
    q('output b').textContent = man(T); q('output small').textContent = '月にすると 約' + (Math.round(T / y / 12 / 100) * 100).toLocaleString() + '円'; q('.yv').textContent = y + '年';
    q('ul').innerHTML = L.map(x => '<li><span>' + x[0] + '</span><i style="--v:' + (x[1] / M * 100).toFixed(1) + '%"></i><b>' + (x[1] ? man(x[1]) : '0円') + '</b></li>').join('');
  };
  let sent = 0; f.addEventListener('input', () => { run(); if (!sent) { sent = 1; ev('maltipoo_calc', {}); } }); f.addEventListener('submit', e => e.preventDefault()); run();
})();
