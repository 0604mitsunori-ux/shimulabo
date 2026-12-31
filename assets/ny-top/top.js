/* トップの「ハッピーニューイヤー」：花火と雪・筒をふる絵・ひつじの辛口。見えている間だけ動く */
(function () {
  var s = document.getElementById('nyTop'); if (!s) return; var T0 = 1798729200000, started = 0, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var LN = ['「あとでやる」が、年末まで残る年。', '並んだ列だけ、進まない年。', '充電したつもりが、ささっていない年。', 'エレベーターが目の前で閉まる年。中の人と、目が合う。', 'やる気はある。やる日が、ない年。', '自動ドアにも、気づかれない年。', '「ここだけの話」を、5か所でする年。', '運だけで勝つ年。実力は、来年でいい。', '石橋をたたきすぎて、渡る前に日が暮れる年。', '反省はする。改善は、しない年。'];
  function start() {
    if (started) return; started = 1; var h = s.querySelector('h2'), q = s.querySelector('.nyt-q b'), qb = s.querySelector('.nyt-q'), c = s.querySelector('canvas'), g = c.getContext('2d'), W = 0, H = 0, D = 1, P = [], K = [], SN = [], vis = true, raf = 0, last = 0, next = .2, i;
    if (Date.now() > T0 + 7 * 864e5) h.innerHTML = '<span>2027年の</span><span>辛口おみくじ</span>';
    var n = 0; h.querySelectorAll('span').forEach(function (e) { e.innerHTML = e.textContent.split('').map(function (ch) { return '<i style="--i:' + (n++) + '">' + ch + '</i>'; }).join(''); }); h.setAttribute('aria-label', h.textContent);
    try { gtag('event', 'ny_top_view'); } catch (e) { } s.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { try { gtag('event', 'ny_top_click'); } catch (e) { } }); });
    i = Math.floor(Math.random() * LN.length); q.textContent = LN[i]; setInterval(function () { if (!vis || document.hidden) return; i = (i + 1) % LN.length; q.textContent = LN[i]; qb.classList.remove('sw'); void qb.offsetWidth; qb.classList.add('sw'); }, 4600);
    function size() { var r = s.getBoundingClientRect(); D = Math.min(1.5, devicePixelRatio || 1); W = r.width; H = r.height; c.width = W * D; c.height = H * D; SN = []; for (var j = 0; j < Math.min(110, W / 9); j++) SN.push([Math.random() * W, Math.random() * H, .6 + Math.random() * 2, Math.random() * 6.3]); if (still) { boom(W * .2, H * .3); boom(W * .8, H * .24); for (var k = 0; k < 26; k++) step(.03); } }
    var COL = [[45, 100, 66], [18, 100, 66], [340, 95, 74], [195, 95, 72], [265, 90, 78], [130, 70, 72]];
    function boom(x, y) { var a = COL[Math.floor(Math.random() * COL.length)], b = COL[Math.floor(Math.random() * COL.length)], m = W < 700 ? 64 : 104, R = (.55 + Math.random() * .5) * Math.min(W, 900) * .26; for (var j = 0; j < m; j++) { var u = j * 2.39996, r = Math.sqrt((j + .5) / m); P.push({ x: x, y: y, vx: Math.cos(u) * r * R * 2.2, vy: Math.sin(u) * r * R * 2.2, t: 0, l: 1.3 + Math.random() * .9, c: r > .6 ? a : b, s: 1 + Math.random() * 1.5 }); } }
    function step(dt) {
      g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); next -= dt; if (next < 0 && !still) { next = .45 + Math.random() * .7; K.push({ x: W * (.05 + Math.random() * .9), y: H, to: H * (.1 + Math.random() * .4), t: 0 }); }
      g.globalCompositeOperation = 'lighter'; for (var j = K.length - 1; j >= 0; j--) { var k = K[j]; k.t += dt / .8; var e = 1 - Math.pow(1 - Math.min(1, k.t), 2.4), y = H + (k.to - H) * e; g.strokeStyle = 'rgba(255,226,160,' + (.75 * (1 - k.t * .6)) + ')'; g.lineWidth = 2; g.beginPath(); g.moveTo(k.x, y); g.lineTo(k.x, y + 26 * (1 - e) + 6); g.stroke(); if (k.t >= 1) { K.splice(j, 1); boom(k.x, k.to); } }
      for (j = P.length - 1; j >= 0; j--) { var p = P[j]; p.t += dt; if (p.t > p.l) { P.splice(j, 1); continue; } var d = Math.exp(-dt * 2.7); p.vx *= d; p.vy = p.vy * d + 46 * dt; var ox = p.x, oy = p.y; p.x += p.vx * dt; p.y += p.vy * dt; var a = Math.pow(1 - p.t / p.l, 1.3) * (p.t > .7 ? .6 + .4 * Math.sin(p.t * 34 + j) : 1); g.strokeStyle = 'hsla(' + p.c[0] + ',' + p.c[1] + '%,' + p.c[2] + '%,' + a + ')'; g.lineWidth = p.s * 1.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(ox - p.vx * .022, oy - p.vy * .022); g.lineTo(p.x, p.y); g.stroke(); }
      g.globalCompositeOperation = 'source-over'; g.fillStyle = 'rgba(255,255,255,.8)'; for (j = 0; j < SN.length; j++) { var w = SN[j]; w[1] += (14 + w[2] * 13) * dt; w[3] += dt; if (w[1] > H + 4) { w[1] = -4; w[0] = Math.random() * W; } g.beginPath(); g.arc(w[0] + Math.sin(w[3]) * 9, w[1], w[2], 0, 6.3); g.fill(); }
    }
    function loop(t) { raf = 0; if (!vis || document.hidden) return; raf = requestAnimationFrame(loop); if (t - last < 22) return; var dt = Math.min(.05, (t - last) / 1000); last = t; step(dt); }
    function go() { if (!raf && !still) { last = performance.now(); raf = requestAnimationFrame(loop); } }
    new IntersectionObserver(function (e) { vis = e[0].isIntersecting; if (vis) go(); }).observe(s); document.addEventListener('visibilitychange', go); size(); var rt; addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(size, 160); }); document.fonts && document.fonts.ready.then(size); go();
  }
  window.__nyGo = start; if (!s.hidden) start();
})();
