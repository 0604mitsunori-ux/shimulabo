/* トップの「商店街」紹介
   ※このファイルは組み立ての道具が作る。直接書きかえない。
   見えたらシャッターが上がり、1978年から50年ぶんを歩く映像（14秒）が流れる。終わると、また閉まる。映像は、出番の少し前に読む */
(function () {
  var R = document.getElementById('sgTop'); if (!R || R.classList.contains('js')) return;
  var V = {"sims/shotengai-keiei/film/w1-pc.mp4":"?v=c4a8c428","sims/shotengai-keiei/film/w1-pc-av1.mp4":"?v=97adff88","sims/shotengai-keiei/film/w1-sp.mp4":"?v=1bb27e1b","sims/shotengai-keiei/film/w1-sp-av1.mp4":"?v=bceff3dc"}, F = {"Kaisei+Tokumin:wght@800": "3、。あくこすでとなにのまりるヶ事商塚店月本理街長魚鮮", "Zen+Kaku+Gothic+New:wght@700": "3、。あいうかがくこござしすたでとなにのまめりるをゲシジペミムュョレンヶー事動商営塚店月本特理経街見設長間魚鮮"}, cn = navigator.connection || {}, slow = matchMedia('(prefers-reduced-motion:reduce)').matches || cn.saveData || /2g/.test(cn.effectiveType || '');
  var ps = R.querySelector('.sg-ps'), v = null, vis = false, off = slow, seen = false, tm = 0, no = 0; R.classList.add('js');
  function track(n, p) { try { gtag('event', n, p || {}); } catch (e) {} }
  function url() { var a = document.createElement('video').canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent) && !no, n = 'sims/shotengai-keiei/film/w1-' + (innerWidth <= 900 ? 'sp' : 'pc') + (a ? '-av1' : '') + '.mp4'; if (!V[n]) n = n.replace('-av1', ''); return n + V[n]; }
  function film() {
    if (v || slow) return; v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.preload = 'auto'; v.tabIndex = -1; v.setAttribute('aria-hidden', 'true'); v.src = url();
    v.addEventListener('error', function () { if (!no) { no = 1; v.src = url(); go(); } }); v.addEventListener('playing', function () { R.classList.add('pl'); }); v.addEventListener('ended', shut); R.insertBefore(v, R.querySelector('.sg-sh'));
  }
  function run() { var r = v && v.play(); if (r) r.catch(function () {}); }
  function open() { clearTimeout(tm); if (!vis || off) return; film(); try { v.currentTime = 0; } catch (e) {} R.classList.add('up'); tm = setTimeout(run, 260); }
  function shut() { R.classList.remove('up'); clearTimeout(tm); tm = setTimeout(open, 4200); }
  function go() { if (!seen || off || !vis) return; if (R.classList.contains('up')) { if (v && v.ended) shut(); else run(); } else { clearTimeout(tm); tm = setTimeout(open, 900); } }
  function stop() { clearTimeout(tm); if (v) v.pause(); }
  function lab() { ps.textContent = off ? '動かす' : 'とめる'; }
  if (slow) R.classList.add('up'); lab();
  ps.addEventListener('click', function () { off = !off; if (off) stop(); else { slow = false; seen = true; if (!v) { film(); R.classList.add('up'); run(); } else go(); } lab(); track('sg_top_pause', { off: off ? 1 : 0 }); });
  R.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a) track('sg_top_click', { to: /keiei/.test(a.href) ? 'game' : 'lp', transport_type: 'beacon' }); });
  function near() { for (var k in F) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + k + '&display=swap&text=' + encodeURIComponent(F[k]); document.head.appendChild(l); } film(); }
  if (!window.IntersectionObserver) { near(); vis = seen = true; go(); return; }
  var pre = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { pre.disconnect(); near(); } }, { rootMargin: '700px' }); pre.observe(R);
  new IntersectionObserver(function (e) { var x = e[e.length - 1]; vis = x.isIntersecting && !document.hidden; if (!seen && (x.intersectionRatio > .35 || x.intersectionRect.height > innerHeight * .4)) { seen = true; track('sg_top_view'); } if (vis) go(); else stop(); }, { threshold: [0, .1, .35, .5] }).observe(R);
  document.addEventListener('visibilitychange', function () { var r = R.getBoundingClientRect(); vis = !document.hidden && r.top < innerHeight && r.bottom > 0; if (vis) go(); else stop(); });
})();
