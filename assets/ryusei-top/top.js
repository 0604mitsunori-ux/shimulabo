/* トップの「流星便」紹介の動き。失敗しても、絵と文と入口のボタンは残る。 */
(function () {
  'use strict';
  var S = document.getElementById('ryuseiTop'); if (!S) return;
  var $ = function (q) { return S.querySelector(q); }, RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var box = $('.rt-box'), film = $('.rt-film'), v = $('video'), cv = $('canvas'), tabs = [].slice.call(S.querySelectorAll('.rt-sc li button')), ps = $('.rt-ps');
  var CUT = S.dataset.cut.split(',').map(Number), END = CUT[CUT.length - 1];
  var log = function (n, o) { try { gtag('event', n, o || {}); } catch (e) { } };
  [].forEach.call(S.querySelectorAll('.rt-btn'), function (a) { a.addEventListener('click', function () { log('ryusei_top_click'); }); });

  /* ---- 今日のランキング（見えたときに1回だけ聞く・3分は覚えておく） ---- */
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  function rank() {
    var L = $('.rt-rk ol'), P = $('.rt-rk p'), K = 'ryuseiTop:rank';
    var put = function (d) {
      if (!d || !d.rows) { P.textContent = '名前を入れると、ランキングにのります'; $('.rt-rk b.t').textContent = 'みんなのランキング'; return; }
      $('.rt-rk b.t').textContent = d.p === 'day' ? '今日のランキング' : 'これまでのランキング';
      L.innerHTML = d.rows.slice(0, 3).map(function (r, i) { return '<li><i>' + (i + 1) + '</i><span>' + esc(r.name) + '</span><em>' + Number(r.score).toLocaleString('ja-JP') + '</em></li>'; }).join('');
      P.textContent = d.rows.length ? '名前を入れると、ランキングにのります' : 'まだ0人。いま遊べば、最初の1位です';
    };
    try { var c = JSON.parse(sessionStorage.getItem(K) || 'null'); if (c && Date.now() - c.t < 18e4) return put(c); } catch (e) { }
    import(new URL('sims/ryuseibin-shooting/rank.js', document.baseURI).href).then(function (R) {
      return R.board('day').then(function (d) {
        if (d.from !== 'online') return put(null);
        if (d.rows.length) return { p: 'day', rows: d.rows }; return R.board('all').then(function (a) { return { p: a.rows.length ? 'all' : 'day', rows: a.rows }; });
      });
    }).then(function (o) { if (!o) return; o.t = Date.now(); o.rows = o.rows.slice(0, 3); try { sessionStorage.setItem(K, JSON.stringify(o)); } catch (e) { } put(o); }).catch(function () { put(null); });
  }

  /* ---- 映像 ---- */
  var hold = RM, vis = false, cur = -1;
  function load() { if (v.dataset.ok) return; v.dataset.ok = 1; var s = innerWidth <= 820 ? 's' : 'l'; [].forEach.call(v.querySelectorAll('source'), function (e) { e.src = e.dataset.src.replace('*', s); }); v.load(); }
  function play() { if (hold) return; load(); var p = v.play(); if (p && p.catch) p.catch(function () { }); }
  function mark(i) { if (i === cur) return; if (cur >= 0 && !RM) { S.classList.remove('cut'); void S.offsetWidth; if (S.classList.contains('rdy')) S.classList.add('cut'); } cur = i; tabs.forEach(function (b, n) { b.classList.toggle('on', n === i); b.setAttribute('aria-pressed', n === i); b.style.setProperty('--p', 0); }); }
  tabs.forEach(function (b, i) { b.addEventListener('click', function () { load(); v.currentTime = CUT[i] + 0.02; hold = false; ps.classList.remove('off'); ps.setAttribute('aria-label', '映像を止める'); mark(i); run || vis && start(); play(); log('ryusei_top_scene', { n: i + 1 }); }); });
  ps.addEventListener('click', function () { hold = !hold; ps.classList.toggle('off', hold); ps.setAttribute('aria-label', hold ? '映像を動かす' : '映像を止める'); if (hold) v.pause(); else play(); });

  /* ---- 重力：なぞった所に引力ができて、光の弾が曲がる（万有引力と同じ、きょりの2乗に反比例） ---- */
  var X = cv.getContext('2d'), W = 0, H = 0, D = 1, B = [], Z = [], well = { x: 0, y: 0, a: 0, on: 0, until: 0 }, spawn = 0, hot = 0;
  var gl = document.createElement('canvas'); gl.width = gl.height = 48; (function (c, g) { g = c.createRadialGradient(24, 24, 0, 24, 24, 24); g.addColorStop(0, '#fff'); g.addColorStop(0.25, 'rgba(190,232,255,.85)'); g.addColorStop(1, 'rgba(80,160,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 48, 48); })(gl.getContext('2d'));
  function size() { D = Math.min(1.5, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * D; cv.height = H * D; }
  function gravity(dt, now) {
    if (well.demo) { var q = (now - well.demo) / 3600; if (q >= 1) { well.demo = 0; well.on = 0; } else { well.x = W * (0.40 + 0.24 * q + 0.03 * Math.sin(q * 9)); well.y = H * (0.34 + 0.15 * Math.sin(q * 6.6)); well.on = 1; } }
    else if (well.until && now > well.until) { well.on = 0; well.until = 0; }
    well.a += ((well.on ? 1 : 0) - well.a) * Math.min(1, dt * (well.on ? 7 : 3)); var live = well.a > 0.02 || B.length || Z.length;
    if (!live) { if (hot) { X.setTransform(1, 0, 0, 1, 0, 0); X.clearRect(0, 0, cv.width, cv.height); hot = 0; } return; } hot = 1;
    var k = Math.min(1.25, Math.max(0.62, W / 1300)), V = 760 * k, MU = 3.1e7 * k * k * k * well.a;
    if (well.on && (spawn -= dt) < 0) { spawn = 0.15; var y0 = well.y + (Math.random() - 0.5) * 330 * k; for (var j = -1; j < 2; j++) B.push({ x: -30 - Math.random() * 20, y: y0 + j * 17 * k, vx: V, vy: 0, h: [], t: 0 }); }
    var n = 3, d = dt / n;
    B = B.filter(function (b) {
      b.t += dt; for (var i = 0; i < n; i++) { var dx = well.x - b.x, dy = well.y - b.y, r2 = dx * dx + dy * dy, r = Math.sqrt(r2) || 1; if (well.a > 0.3 && r < 15 * k) { for (var s = 0; s < 7; s++) { var g = Math.random() * 6.283, u = 60 + Math.random() * 190; Z.push({ x: b.x, y: b.y, vx: Math.cos(g) * u, vy: Math.sin(g) * u, t: 0 }); } return false; } var a = MU / (r2 + 900) / r; b.vx += dx * a * d; b.vy += dy * a * d; b.x += b.vx * d; b.y += b.vy * d; }
      b.h.push(b.x, b.y); if (b.h.length > 26) b.h.splice(0, 2); return b.t < 4 && b.x < W + 160 && b.x > -240 && b.y > -160 && b.y < H + 160;
    });
    Z = Z.filter(function (p) { p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; return p.t < 0.45; });
    X.setTransform(D, 0, 0, D, 0, 0); X.clearRect(0, 0, W, H); X.globalCompositeOperation = 'lighter'; X.lineCap = 'butt';
    B.forEach(function (b) { var h = b.h, m = h.length; for (var i = 2; i < m; i += 2) { var f = i / m; X.strokeStyle = 'rgba(' + (90 + 150 * f | 0) + ',' + (165 + 80 * f | 0) + ',255,' + (0.62 * f * f).toFixed(3) + ')'; X.lineWidth = (0.6 + 3.4 * f) * k; X.beginPath(); X.moveTo(h[i - 2], h[i - 1]); X.lineTo(h[i], h[i + 1]); X.stroke(); } X.drawImage(gl, b.x - 13 * k, b.y - 13 * k, 26 * k, 26 * k); });
    Z.forEach(function (p) { X.fillStyle = 'rgba(200,170,255,' + (1 - p.t / 0.45).toFixed(3) + ')'; X.fillRect(p.x - 1.2, p.y - 1.2, 2.4, 2.4); });
    if (well.a > 0.02) {
      var R = 15 * k * (0.6 + 0.4 * well.a), x = well.x, y = well.y, t = now / 1000, G = X.createRadialGradient(x, y, R, x, y, R * 7); G.addColorStop(0, 'rgba(165,110,255,' + 0.6 * well.a + ')'); G.addColorStop(0.35, 'rgba(110,70,235,' + 0.22 * well.a + ')'); G.addColorStop(1, 'rgba(70,50,200,0)'); X.fillStyle = G; X.fillRect(x - R * 7, y - R * 7, R * 14, R * 14);
      for (var i = 0; i < 3; i++) { var pr = 1 - ((t * 0.8 + i / 3) % 1); X.strokeStyle = 'rgba(190,150,255,' + (0.5 * Math.sin(pr * Math.PI) * well.a).toFixed(3) + ')'; X.lineWidth = 1.4; X.beginPath(); X.arc(x, y, R * (1.4 + pr * 5), 0, 6.283); X.stroke(); }
      X.globalCompositeOperation = 'source-over'; X.fillStyle = 'rgba(0,0,0,' + well.a + ')'; X.beginPath(); X.arc(x, y, R, 0, 6.283); X.fill(); X.globalCompositeOperation = 'lighter'; X.lineWidth = 2.6 * k; X.strokeStyle = 'rgba(255,240,255,' + well.a + ')'; X.stroke(); X.lineWidth = 7 * k; X.strokeStyle = 'rgba(180,120,255,' + 0.4 * well.a + ')'; X.stroke();
    }
    X.globalCompositeOperation = 'source-over';
  }
  var used = false;
  function aim(e, ms) { if (RM || !S.classList.contains('rdy')) return; var r = cv.getBoundingClientRect(), y = e.clientY - r.top; if (y < 0 || y > r.height || (e.target.closest && e.target.closest('a,button'))) { if (!ms) well.on = 0; return; } well.demo = 0; well.x = e.clientX - r.left; well.y = y; well.on = 1; well.until = performance.now() + (ms || 2600); if (!used) { used = true; setTimeout(function () { S.classList.add('nohi'); }, 2600); log('ryusei_top_gravity'); } }
  box.addEventListener('pointermove', function (e) { aim(e, e.pointerType === 'mouse' ? 0 : 1500); }); box.addEventListener('pointerdown', function (e) { aim(e, 1500); }); box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') well.on = 0; });

  /* ---- まとめて動かす（見えている間だけ） ---- */
  var last = 0, run = 0;
  function frame(now) {
    if (!vis) { run = 0; return; } requestAnimationFrame(frame); var dt = Math.min(0.05, (now - (last || now)) / 1000); last = now;
    if (v.dataset.ok) { var t = v.currentTime % END, i = 0; while (i < CUT.length - 2 && t >= CUT[i + 1]) i++; mark(i); tabs[i].style.setProperty('--p', Math.min(1, (t - CUT[i]) / (CUT[i + 1] - CUT[i])).toFixed(3)); }
    if (RM) return; var r = box.getBoundingClientRect(); film.style.transform = 'translate3d(0,' + (Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / innerHeight)) * -3.4).toFixed(2) + '%,0)';
    gravity(dt, now);
  }
  function start() { vis = true; last = 0; play(); if (!run) { run = 1; requestAnimationFrame(frame); } }
  function stop() { vis = false; v.pause(); }
  var open = false;
  function enter() {
    if (open) return; open = true; rank(); log('ryusei_top_view'); if (RM) return; S.classList.add('go'); size();
    setTimeout(function () { S.classList.add('rdy'); S.classList.remove('js', 'go'); if (!used) { well.demo = performance.now(); } }, 3300);
  }
  addEventListener('resize', function () { size(); });
  if (hold) { ps.classList.add('off'); ps.setAttribute('aria-label', '映像を動かす'); }
  mark(0);
  if (!('IntersectionObserver' in window)) { enter(); start(); return; }
  if (!RM) S.classList.add('js');
  var L = new IntersectionObserver(function (es) { if (es[es.length - 1].isIntersecting) { L.disconnect(); if (!RM && !(navigator.connection && navigator.connection.saveData)) { if (document.readyState === 'complete') load(); else addEventListener('load', load); } else hold = true, ps.classList.add('off'); } }, { rootMargin: '500px 0px' }); L.observe(S);
  // 船が飛ぶのは枠のまん中。まん中が見えてから始める（途中で止まった人には、少し待って開く）
  var wait = 0;
  new IntersectionObserver(function (es) {
    var e = es[es.length - 1], r = e.intersectionRatio, on = r >= 0.2;
    if (on) { if (!vis) start(); if (r >= 0.5) enter(); else if (!open && !wait) wait = setTimeout(enter, 1100); }
    else { if (vis) stop(); clearTimeout(wait); wait = 0; }
  }, { threshold: [0, 0.2, 0.5] }).observe(S);
})();
