/* トップの「この歯医者、あと3ヶ月でつぶれます。」紹介
   ※このファイルは _analysis/shika-game/promo/build.py が作る。直接書きかえない。
   画面に入ると、夕方の通りから歯医者の中へ歩いて入る映像が動き、歩いた所に合わせてカルテが書きたされていく。
   数字は、ゲーム本体の計算で実際に起きた1回分（特設ページと同じ医院）。映像は、出番の少し前に読む */
(function () {
  var R = document.getElementById('shikaTop'); if (!R || R.classList.contains('js')) return;
  var D = {"day":[11,11,10,8,7,6,6,10,11,10,10,11,12,12,8,11,11,11,12,12,12,12,15,15,14,13,14,15,14,14,15,15,15,15,16,17,17,17,19,19,17,19,19,19,19,12,14,13,13,12,19,19,17,16,16,16,16,15,16,16,19,18,19,14,12,11,8,8,8,7,8,8,8,7,8,8,7,8,8],"wait":[2,2,2,2,2,2,2,2,2,2,2,2,2,2,28,2,2,2,2,2,2,2,4,4,2,2,2,2,2,2,2,2,2,2,2,2,3,19,11,12,14,6,20,12,13,58,52,42,31,36,5,16,16,15,15,12,16,21,9,16,5,11,10,49,32,36,56,52,50,51,40,39,29,34,30,29,30,19,23],"map":[8,8,6,5,5,5,4,4,4,3,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],"cash":[1622,1492,1488,1467,1442,1395,1327,1231,1119,1098,1083,1156,1108,1061,1024,964,883,833,784,741,675,639,616,582,575,569,547,486,465,453,436,418,358,337,337,319,327,352,378,383,431,491,522,544,557,597,633,469,445,415,397,352,404,364,402,426,421,434,435,331,359,397,459,472,513,510,490,449,375,389,314,230,154,77,48,-34,-113,-188,-271]}, V = {"sims/shika-keiei/film/w1-pc.mp4":"?v=5cd602ec","sims/shika-keiei/film/w1-pc-av1.mp4":"?v=842a9d70","sims/shika-keiei/film/w1-sp.mp4":"?v=80447551","sims/shika-keiei/film/w1-sp-av1.mp4":"?v=4c5b348d","n-pc":"?v=666ab7ce","n-sp":"?v=2c785903"}, B = document.currentScript.src.replace(/assets\/shika-top\/top\.js.*$/, ''), FT = ",.0123456789−★、。「」〜あいおかがきくけこさしすたちっつづてでとどなにのはばひぶまみめもやらりるれろわをんクゲシジッニペミムュョリレンヶ・ー万上下予人付休位借円出助医受合営回図地士崎市帳年引待患悪手料日月本来歯残求無特生療登科約経給者腕街衛見設診通選金録長閉開院順高（）";
  var q = function (s) { return R.querySelector(s); }, qa = function (s) { return Array.prototype.slice.call(R.querySelectorAll(s)); }, RM = matchMedia('(prefers-reduced-motion:reduce)').matches, cn = navigator.connection || {}, slow = RM || cn.saveData || /2g/.test(cn.effectiveType || '');
  // 場面：映像の何秒目 → 開院から何か月目
  var T = [0, 4.7, 6.7, 8.9, 10.2, 12.4, 13.8], M = [0, 36, 42, 63, 66, 75, 78];
  function track(n, p) { try { gtag('event', n, p || {}); } catch (e) {} }
  var li = qa('.sk-l li'), ol = q('.sk-l ol'), bx = q('.sk-l'), dd = qa('.sk-k dd'), sv = q('.sk-c'), ps = q('.sk-ps'), f = q('.sk-f'), nt = q('.sk-n'), v = null, vis = false, off = slow, raf = 0, cur = -1, lm = -1, tm = 0, begun = false;
  R.classList.add('js');
  function neg(n) { return (n < 0 ? '−' : '') + Math.abs(n).toLocaleString('ja-JP'); }
  function small() { return innerWidth <= 900; }
  function entry(i) {
    if (i === cur) return; cur = i; li.forEach(function (l, j) { l.classList.toggle('on', j <= i); l.classList.toggle('now', j === i); });
    var l = li[Math.max(0, i)]; ol.style.transform = 'translateY(' + -(small() ? l.offsetTop : Math.max(0, l.offsetTop + l.offsetHeight - bx.clientHeight + 4)) + 'px)';
  }
  function vital(m) {
    if (m === lm) return; lm = m; var c = D.cash[m]; [[D.day[m], '人'], [D.wait[m], '日'], [D.map[m], '位'], [neg(c), '万円']].forEach(function (x, i) { dd[i].innerHTML = x[0] + '<i>' + x[1] + '</i>'; }); dd[0].classList.toggle('r', D.day[m] < 9); dd[3].classList.toggle('r', c < 0);
    var w = sv.clientWidth, h = sv.clientHeight, X = function (i) { return 48 + (w - 58) * i / 78; }, Y = function (n) { return 10 + (h - 28) * (1700 - n) / 2050; }, s = '', i, a = '', b = '';
    for (i = 0; i <= 78; i += 6) s += '<path class="g" d="M' + X(i) + ' 0V' + h + '"/>'; for (i = 500; i < 1700; i += 500) s += '<path class="g" d="M0 ' + Y(i) + 'H' + w + '"/>';
    for (i = 0; i <= m; i++) { var p = X(i).toFixed(1) + ' ' + Y(D.cash[i]).toFixed(1); if (D.cash[i] >= 0) a += (a ? 'L' : 'M') + p; else b += (b ? 'L' : 'M' + X(i - 1).toFixed(1) + ' ' + Y(D.cash[i - 1]).toFixed(1) + 'L') + p; }
    sv.setAttribute('viewBox', '0 0 ' + w + ' ' + h); sv.innerHTML = s + '<path class="z" d="M0 ' + Y(0) + 'H' + w + '"/><text x="6" y="' + (Y(1500) + 4) + '">1,500</text><text x="6" y="' + (Y(0) - 4) + '">0円</text><text x="' + (w - 6) + '" y="15" text-anchor="end">通帳の残り（万円）</text><path class="l" d="' + a + '"/>' + (b ? '<path class="l r" d="' + b + '"/>' : '') + '<circle class="' + (c < 0 ? 'r' : '') + '" cx="' + X(m) + '" cy="' + Y(c) + '" r="4.500"/>';
  }
  function at(t) { var i = 0; while (i < 6 && t >= T[i + 1] - .15) i++; entry(i); var j = 0; while (j < 5 && t >= T[j + 1]) j++; vital(Math.round(M[j] + (M[j + 1] - M[j]) * Math.min(1, Math.max(0, (t - T[j]) / (T[j + 1] - T[j]))))); }
  function url() { var k = f.clientWidth / Math.max(1, f.clientHeight) > 1.12 ? 'pc' : 'sp', a = document.createElement('video').canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent); if (url.no) a = false; var n = 'sims/shika-keiei/film/w1-' + k + (a ? '-av1' : '') + '.mp4'; if (!V[n]) n = n.replace('-av1', ''); return B + n + V[n]; }
  function film() {
    if (v || slow) return; v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.preload = 'auto'; v.tabIndex = -1; v.setAttribute('aria-hidden', 'true'); v.src = url();
    v.addEventListener('error', function () { if (!url.no) { url.no = 1; v.src = url(); if (vis && !off) play(); } }); v.addEventListener('playing', function () { R.classList.add('pl'); }); v.addEventListener('ended', night); f.insertBefore(v, nt);
    nt.style.backgroundImage = 'url("' + B + 'assets/shika-top/n-' + (small() ? 'sp' : 'pc') + '.webp' + V[small() ? 'n-sp' : 'n-pc'] + '")';
  }
  function night() { R.classList.add('nt'); at(14); clearTimeout(tm); tm = setTimeout(function () { if (!vis || off) return; again(); }, 5200); }
  function again() { v.currentTime = 0; entry(-1); vital(0); play(); setTimeout(function () { R.classList.remove('nt'); }, 60); }
  function play() { var r = v.play(); if (r) r.catch(function () {}); }
  function loop() { raf = 0; if (!vis || off || !v) return; if (!v.ended) at(v.currentTime); raf = requestAnimationFrame(loop); }
  function go() { if (!v || !vis || off) return; if (v.ended) { if (R.classList.contains('nt')) again(); } else play(); if (!raf) raf = requestAnimationFrame(loop); }
  function lab() { ps.textContent = off ? '動かす' : 'とめる'; }
  function start() { if (begun) return; begun = true; track('shika_top_view'); if (slow) { li.forEach(function (l) { l.classList.add('on'); }); at(14); lab(); return; } film(); entry(-1); vital(0); }
  ps.addEventListener('click', function () { off = !off; if (!off) { slow = false; film(); go(); } else if (v) v.pause(); lab(); track('shika_top_pause', { off: off ? 1 : 0 }); });
  R.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a) track('shika_top_click', { to: /shika-keiei/.test(a.href) ? 'game' : 'lp', transport_type: 'beacon' }); });
  var ww = innerWidth; addEventListener('resize', function () { if (innerWidth === ww) return; ww = innerWidth; var c = cur, m = lm; cur = -2; lm = -1; if (m >= 0) { entry(c); vital(m); } });
  function near() { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Klee+One:wght@600&family=M+PLUS+Rounded+1c:wght@800&display=swap&text=' + encodeURIComponent(FT); document.head.appendChild(l); film(); }
  if (!window.IntersectionObserver) { near(); vis = true; start(); go(); return; }
  var pre = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { pre.disconnect(); near(); } }, { rootMargin: '700px' }); pre.observe(R);
  new IntersectionObserver(function (e) { var x = e[e.length - 1]; vis = x.isIntersecting && !document.hidden; if (x.intersectionRatio > .25 || x.intersectionRect.height > innerHeight * .35) start(); if (begun) { if (vis) go(); else if (v) v.pause(); } }, { threshold: [0, .1, .25, .4] }).observe(R);
  document.addEventListener('visibilitychange', function () { var r = R.getBoundingClientRect(); vis = !document.hidden && r.top < innerHeight && r.bottom > 0; if (begun) { if (vis) go(); else if (v) v.pause(); } });
})();
