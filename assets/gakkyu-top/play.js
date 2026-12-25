// ひよっこ教員向上委員会の特設ページで、「担任、はじめました。」をその場で開く。PCは枠の中、スマホは画面いっぱい
(() => {
  const SRC = new URL('../../sims/gakkyu-tannin/play.html?from=piyo', document.currentScript.src).href, box = document.querySelector('.gts-box'), poster = box ? box.innerHTML : ''; let full = null;
  const frame = () => { const f = document.createElement('iframe'); f.src = SRC; f.title = '学級担任シミュレーションゲーム「担任、はじめました。」'; f.allow = 'fullscreen; autoplay'; const w = document.createElement('p'); w.className = 'gts-wait'; w.textContent = '教室を、ひらいています…'; return [w, f]; };
  const track = w => { try { gtag('event', 'gakkyu_play', { where: w }); } catch (e) {} };
  const close = () => { if (!full) return; full.remove(); full = null; document.documentElement.style.overflow = ''; };
  const open = where => {
    track(where);
    if (matchMedia('(max-width:820px),(max-height:500px)').matches) {
      if (full) return; full = document.createElement('div'); full.className = 'gts-full'; const b = document.createElement('button'); b.type = 'button'; b.textContent = '← 記事にもどる（1週ごとに自動で保存されています）';
      b.onclick = () => history.back(); full.append(b, ...frame()); document.body.append(full); document.documentElement.style.overflow = 'hidden'; history.pushState({ gt: 1 }, '');
    } else { if (!box.querySelector('iframe')) box.replaceChildren(...frame()); box.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
  };
  addEventListener('popstate', close); addEventListener('hashchange', close);
  document.addEventListener('click', e => { const t = e.target.closest('[data-gt-play],#gakkyuTop a[href$="#play"]'); if (!t) return; e.preventDefault(); open(t.className || 'poster'); });
  if (location.hash === '#play') open('link'); // ほかの記事やトップの「ゲームをはじめる」から来たら、そのまま始める
})();
