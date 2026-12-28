/* トップの「美容室と学習塾」紹介
   ※このファイルは _analysis/biyou-game/promo/build.py が作る。直接書きかえない。
   左右に並んだ2つの店。えらんだほうが広がって映像が動き、人数の線がのびていく。終わると明かりが消えて、となりの店へ。
   人数は、ゲーム本体の計算で実際に起きた1回分（特設ページと同じ店）。映像は、出番の少し前に読む */
(function () {
  var R = document.getElementById('bjTop'); if (!R || R.classList.contains('js')) return;
  var D = {"b":{"d":"biyou-keiei","h":"biyou3kagetsu/a/h9-","y":2027,"mo":4,"n":[37,48,59,71,80,90,98,110,123,130,137,149,157,167,175,182,187,187,194,197,196,200,204,207,213,215,220,226,231,232,229,226,218,220,224,222,222,223,225,224,218,212,211,212,208,210,213,217,220,222,227,233,240,249,256,266,273,279,286,294,302,308,315,328,329,331,334,337,339,341,366,369,373,376,374,380,383,390,395,398,402,406,408,411,420,428,437,446,456,465,474,486,471,470,469,469,477,482,488,494,500,505,509,515,508,506,504,502,508,512,519,528,315,317,323,331,336,340],"mx":528,"T":[0,10.4,11.3,14],"M":[0,111,112,117]},"j":{"d":"juku-keiei","h":"juku3kagetsu/a/h9-","y":2027,"mo":4,"n":[8,12,15,17,17,19,18,19,20,21,21,7,10,11,12,14,14,17,18,19,19,20,20,14,15,16,17,19,20,22,22,23,24,24,24,18,19,22,24,26,26,29,30,32,31,35,35,23,26,26,28,31,31,32,32,33,34,33,32,19,20,22,24,26,27,28,29,29,30,29,29,11,13,15,16,18,18],"mx":35,"T":[0,9.2,14],"M":[0,46,76]}}, V = {"sims/biyou-keiei/film/w1-pc.mp4":"?v=0a182fba","sims/biyou-keiei/film/w1-pc-av1.mp4":"?v=eb89b74f","biyou3kagetsu/a/h9-pc.webp":"?v=0a609fa2","sims/biyou-keiei/film/w1-sp.mp4":"?v=21cfd432","sims/biyou-keiei/film/w1-sp-av1.mp4":"?v=742f706c","biyou3kagetsu/a/h9-sp.webp":"?v=65a45fb5","sims/juku-keiei/film/w1-pc.mp4":"?v=81e436c7","sims/juku-keiei/film/w1-pc-av1.mp4":"?v=d31baf20","juku3kagetsu/a/h9-pc.webp":"?v=c423ec21","sims/juku-keiei/film/w1-sp.mp4":"?v=2dd5d465","sims/juku-keiei/film/w1-sp-av1.mp4":"?v=bdc2fef3","juku3kagetsu/a/h9-sp.webp":"?v=9f3b232e"}, B = document.currentScript.src.replace(/assets\/bj-top\/top\.js.*$/, ''), FT = {"Kaisei+Decol:wght@700": "0123456789、。あかくこすつでとのぶまれをヶ人室容年店月美閉開", "BIZ+UDPGothic:wght@700": "0123456789　、。あうかがくこしすたちっつでとどなのぶまめりるれをゲシジペミムュョレンヶー人前動名営塾学室容山市年店徒月木校橋氏特生福経美習見設通閉開（）？", "Klee+One:wght@600": "3あたな"};
  var RM = matchMedia('(prefers-reduced-motion:reduce)').matches, cn = navigator.connection || {}, slow = RM || cn.saveData || /2g/.test(cn.effectiveType || '');
  function track(n, p) { try { gtag('event', n, p || {}); } catch (e) {} }
  function small() { return innerWidth <= 900; }
  function shop(k, el) { var c = el.querySelector('.bj-c'); return { k: k, el: el, num: c.querySelector('p b'), ym: c.querySelector('em'), sv: c.querySelector('svg'), nt: el.querySelector('.bj-n'), v: null, m: -1, r: 0 }; }
  var S = { b: shop('b', R.querySelector('.bjb')), j: shop('j', R.querySelector('.bjj')) }, ps = R.querySelector('.bj-ps'), qb = R.querySelector('.bj-q'), cur = 'b', off = slow, vis = false, begun = false, raf = 0, tm = 0, hv = 0;
  R.classList.add('js');
  function line(s, m) {
    if (m === s.m) return; s.m = m; var d = D[s.k], a = d.n, w = s.sv.clientWidth || 300, h = s.sv.clientHeight || 52, mx = d.mx, p = '', i; s.num.textContent = a[m]; var t = d.mo - 1 + m; s.ym.textContent = (d.y + Math.floor(t / 12)) + '年' + (t % 12 + 1) + '月';
    for (i = 0; i <= m; i++) p += (i ? 'L' : 'M') + (2 + (w - 6) * i / (a.length - 1)).toFixed(1) + ' ' + (h - 3 - (h - 8) * a[i] / mx).toFixed(1); var x = 2 + (w - 6) * m / (a.length - 1), y = h - 3 - (h - 8) * a[m] / mx;
    s.sv.setAttribute('viewBox', '0 0 ' + w + ' ' + h); s.sv.innerHTML = (s.k === 'b' ? [['#7a4a5c', 7, 1.6], ['#c98a72', 4, .4], ['#ffd2b0', 1.6, -1.2]] : [['rgba(8,14,34,.75)', 7, 0], ['#fff', 3, 0]]).map(function (q) { return '<path d="' + p + '" stroke="' + q[0] + '" stroke-width="' + q[1] + '" transform="translate(0 ' + q[2] + ')"/>'; }).join('') + '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="5" fill="' + (s.k === 'b' ? '#ffd2b0' : '#ffdf8e') + '"/>';
  }
  function at(s, t) { var T = D[s.k].T, M = D[s.k].M, j = 0; while (j < T.length - 2 && t >= T[j + 1]) j++; line(s, Math.round(M[j] + (M[j + 1] - M[j]) * Math.min(1, Math.max(0, (t - T[j]) / (T[j + 1] - T[j]))))); }
  function url(s) { var a = document.createElement('video').canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent) && !s.no, n = 'sims/' + D[s.k].d + '/film/w1-' + (small() ? 'sp' : 'pc'); n += (a ? '-av1' : '') + '.mp4'; if (!V[n]) n = n.replace('-av1', ''); return B + n + V[n]; }
  function film(s) {
    if (s.v || slow) return; var v = s.v = document.createElement('video'); v.muted = true; v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.preload = 'auto'; v.tabIndex = -1; v.setAttribute('aria-hidden', 'true'); v.src = url(s);
    v.addEventListener('error', function () { if (!s.no) { s.no = 1; v.src = url(s); if (S[cur] === s) go(); } }); v.addEventListener('playing', function () { s.el.classList.add('pl'); }); v.addEventListener('ended', function () { end(s); }); s.el.insertBefore(v, s.nt);
    var n = D[s.k].h + (small() ? 'sp' : 'pc') + '.webp'; s.nt.style.backgroundImage = 'url("' + B + n + V[n] + '")';
  }
  function end(s) { s.el.classList.add('nt'); at(s, 99); clearTimeout(tm); tm = setTimeout(function () { if (!vis || off || S[cur] !== s) return; if (small()) again(s); else pick(s.k === 'b' ? 'j' : 'b', 1); }, 4200); }
  function again(s) { if (s.v) s.v.currentTime = 0; at(s, 0); s.el.classList.remove('nt'); go(); }
  function play(v) { var r = v.play(); if (r) r.catch(function () {}); }
  function loop() { raf = 0; var s = S[cur], v = s.v; if (!vis || off || !v) return; if (!v.ended) at(s, v.currentTime); if (v.currentTime > 7) film(S[cur === 'b' ? 'j' : 'b']); raf = requestAnimationFrame(loop); }
  function go() { var s = S[cur], v = s.v; if (!begun || !vis || off) return; if (!v) { film(s); v = s.v; if (!v) return; } if (!v.ended) play(v); else if (!s.el.classList.contains('nt')) again(s); else end(s); if (!raf) raf = requestAnimationFrame(loop); }
  function pick(k, auto) {
    if (k === cur && !auto) return; var o = S[cur], s = S[k]; clearTimeout(tm); cur = k; R.setAttribute('data-on', k); o.el.classList.remove('go'); s.el.classList.add('go'); if (o !== s && o.v) o.v.pause(); if (o !== s && o.el.classList.contains('nt')) setTimeout(function () { if (S[cur] !== o) { o.el.classList.remove('nt'); if (o.v) o.v.currentTime = 0; at(o, 0); } }, 900);
    if (!slow) { film(s); if (s.el.classList.contains('nt')) again(s); } go(); if (!auto) track('bj_top_side', { shop: k });
  }
  function lab() { ps.textContent = off ? '動かす' : 'とめる'; R.classList.toggle('of', off); }
  function start() { if (begun) return; begun = true; track('bj_top_view'); R.classList.add('mv'); S[cur].el.classList.add('go'); if (slow) { R.setAttribute('data-on', ''); lab(); return; } film(S[cur]); at(S.b, 0); at(S.j, 0); }
  ps.addEventListener('click', function () { off = !off; if (!off) { slow = false; if (!R.getAttribute('data-on')) R.setAttribute('data-on', cur); at(S[cur], 0); go(); } else { clearTimeout(tm); for (var k in S) if (S[k].v) S[k].v.pause(); } lab(); track('bj_top_pause', { off: off ? 1 : 0 }); });
  qb.addEventListener('click', function () { if (!small()) pick(cur === 'b' ? 'j' : 'b'); });
  ['b', 'j'].forEach(function (k) { var e = S[k].el; e.addEventListener('pointerenter', function (x) { if (x.pointerType !== 'mouse' || small() || off) return; clearTimeout(hv); hv = setTimeout(function () { pick(k); }, 170); }); e.addEventListener('pointerleave', function () { clearTimeout(hv); }); e.addEventListener('focusin', function () { if (!small() && !off) pick(k); }); });
  R.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a) track('bj_top_click', { to: (/keiei/.test(a.href) ? 'game_' : 'lp_') + (a.closest('.bjb') ? 'biyou' : 'juku'), transport_type: 'beacon' }); });
  var ww = innerWidth; addEventListener('resize', function () { if (innerWidth === ww) return; ww = innerWidth; for (var k in S) { var m = S[k].m; S[k].m = -1; if (m >= 0) line(S[k], m); } });
  function near() { for (var k in FT) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + k + '&display=swap&text=' + encodeURIComponent(FT[k]); document.head.appendChild(l); } film(S[cur]); }
  if (!window.IntersectionObserver) { near(); vis = true; start(); go(); return; }
  var pre = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { pre.disconnect(); near(); } }, { rootMargin: '700px' }); pre.observe(R);
  new IntersectionObserver(function (e) { var x = e[e.length - 1]; vis = x.isIntersecting && !document.hidden; if (x.intersectionRatio > .25 || x.intersectionRect.height > innerHeight * .35) start(); if (begun) { if (vis) go(); else for (var k in S) if (S[k].v) S[k].v.pause(); } }, { threshold: [0, .1, .25, .4] }).observe(R);
  var io = new IntersectionObserver(function (e) { e.forEach(function (x) { S[x.target === S.b.el ? 'b' : 'j'].r = x.intersectionRatio; }); if (small() && begun && !slow) { var k = S.j.r > S.b.r + .12 ? 'j' : S.b.r > S.j.r + .12 ? 'b' : cur; if (k !== cur) pick(k, 1); } }, { threshold: [0, .2, .4, .6, .8, 1] }); io.observe(S.b.el); io.observe(S.j.el);
  document.addEventListener('visibilitychange', function () { var r = R.getBoundingClientRect(); vis = !document.hidden && r.top < innerHeight && r.bottom > 0; if (begun) { if (vis) go(); else for (var k in S) if (S[k].v) S[k].v.pause(); } });
})();
