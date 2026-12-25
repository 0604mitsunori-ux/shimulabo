/* トップの「この店、あと3ヶ月でつぶれます。」紹介
   ※このファイルは _analysis/tenpo-game/promo/build.py が作る。直接書きかえない。
   画面に入ると、のれんがかかり、シャッターが上がって店が開く。そのあと、つぶれるまでの3か月を順に見せる。
   数字は、ゲーム本体の計算で実際に起きた1回分（特設ページと同じ店）。映像は、出番の少し前に1本ずつ読む */
(function () {
  var R = document.getElementById('tenpoTop'); if (!R || R.classList.contains('js')) return;
  var V = {"assets/tenpo-top/kai-l.mp4":"?v=1f4b0009","assets/tenpo-top/kai-l.webp":"?v=90d3f9dd","assets/tenpo-top/kai-p.mp4":"?v=04217df3","assets/tenpo-top/kai-p.webp":"?v=43c4b417","ato3kagetsu/v/s1-l.mp4":"?v=98d33905","ato3kagetsu/v/s1-l.webp":"?v=a9d39bac","ato3kagetsu/v/s1-p.mp4":"?v=51b2d6cc","ato3kagetsu/v/s1-p.webp":"?v=c6fa1e0a","ato3kagetsu/v/s2-l.mp4":"?v=e8ee1e5d","ato3kagetsu/v/s2-l.webp":"?v=75c390e2","ato3kagetsu/v/s2-p.mp4":"?v=5e663688","ato3kagetsu/v/s2-p.webp":"?v=e56da6f7","ato3kagetsu/v/s3-l.mp4":"?v=08bf366f","ato3kagetsu/v/s3-l.webp":"?v=65609558","ato3kagetsu/v/s3-p.mp4":"?v=83a0654c","ato3kagetsu/v/s3-p.webp":"?v=039f3a13","ato3kagetsu/v/s4-l.mp4":"?v=8bd209f7","ato3kagetsu/v/s4-l.webp":"?v=d71a3cd2","ato3kagetsu/v/s4-p.mp4":"?v=9300c4bd","ato3kagetsu/v/s4-p.webp":"?v=c3def066"}, me = document.currentScript, B = me.src.replace(/assets\/tenpo-top\/top\.js.*$/, '');
  // のれん：布を細い帯に分けて、風でゆらす。カーソルが近づくと、手で分けたように開く
  function noren(cv, o) {
    var g = cv.getContext('2d'), W = 0, H = 0, D = 1, n = 9, pw = 40, tex = [], sh = [], vis = false, raf = 0, last = 0, t = Math.random() * 40, mx = -1, drop = o.drop ? 0 : 1, dv = 0, still = matchMedia('(prefers-reduced-motion:reduce)').matches, NS = 10, P = 8, push = [], vel = [], Q = [];
    if (still) drop = 1;
    function pan(ch, k) {                                  // 布1枚
      var c = document.createElement('canvas'), w = c.width = Math.ceil(pw * D), h = c.height = Math.ceil(H * D), x = c.getContext('2d'), s = h / 100;
      var b = x.createLinearGradient(0, 0, 0, h); b.addColorStop(0, '#6d130a'); b.addColorStop(.16, '#a92415'); b.addColorStop(.45, '#c5301d'); b.addColorStop(1, '#b92b19'); x.fillStyle = b; x.fillRect(0, 0, w, h);
      for (var i = 0; i < w; i += 1.5) { x.fillStyle = (i * 7 + k * 3) % 4 < 2 ? 'rgba(255,190,150,.022)' : 'rgba(60,0,0,.028)'; x.fillRect(i, 0, .75, h); }
      for (i = 0; i < h; i += 2) { x.fillStyle = (i * 5 + k) % 6 < 3 ? 'rgba(255,200,160,.014)' : 'rgba(50,0,0,.02)'; x.fillRect(0, i, w, 1); }
      x.fillStyle = 'rgba(70,6,0,.5)'; x.fillRect(0, 0, Math.max(1, D), h); x.fillStyle = 'rgba(255,170,130,.16)'; x.fillRect(Math.max(1, D), 0, Math.max(1, D * .8), h); x.fillStyle = 'rgba(70,6,0,.35)'; x.fillRect(w - Math.max(1, D), 0, Math.max(1, D), h);
      x.fillStyle = 'rgba(80,8,0,.42)'; x.fillRect(0, h - 6 * D, w, D); x.fillStyle = 'rgba(255,190,150,.14)'; x.fillRect(0, h - 5 * D, w, D);
      x.fillStyle = '#fff3df'; x.textAlign = 'center'; x.textBaseline = 'alphabetic';
      if (ch && ch !== '@' && ch.length === 1) { var z = Math.min(w * .74, h * .66); x.font = '900 ' + z + 'px ' + o.font; x.fillText(ch, w / 2, h * .56 + z * .375); }
      else if (ch === '@') {                               // どんぶりの印
        var cx = w / 2, cy = h * .56, r = Math.min(w * .27, h * .24); x.beginPath(); x.arc(cx, cy, r, 0, Math.PI); x.closePath(); x.fill(); x.fillRect(cx - r * .5, cy + r * .93, r, r * .2); x.fillRect(cx - r * 1.12, cy - r * .1, r * 2.24, r * .17);
        x.lineWidth = r * .15; x.lineCap = 'round'; x.strokeStyle = '#fff3df'; for (i = -1; i < 2; i++) { x.beginPath(); x.moveTo(cx + i * r * .5, cy - r * .32); x.bezierCurveTo(cx + i * r * .5 - r * .26, cy - r * .56, cx + i * r * .5 + r * .26, cy - r * .74, cx + i * r * .5, cy - r * 1.02); x.stroke(); }
      } else if (ch) { var a = ch.split('|'), q = Math.min(w / a.length * .7, h * .66 / a[0].length); x.font = '900 ' + q + 'px ' + o.font; a.forEach(function (l, i) { for (var j = 0; j < l.length; j++) x.fillText(l[j], w / 2 + ((a.length - 1) / 2 - i) * q * 1.12, h * .5 - a[0].length * q * .53 + q * (j * 1.06 + .9)); }); }
      return c;
    }
    function grad(r, v, b) { var c = document.createElement('canvas'); c.width = 32; c.height = 64; var x = c.getContext('2d'), d = x.createImageData(32, 64); for (var j = 0; j < 64; j++) for (var i = 0; i < 32; i++) { var k = (j * 32 + i) * 4, y = j / 63; d.data[k] = r; d.data[k + 1] = v; d.data[k + 2] = b; d.data[k + 3] = 255 * (1 - Math.abs(i - 15.5) / 16) * (y < .3 ? y * 1.17 : .35 + (y - .3) * .93); } x.putImageData(d, 0, 0); return c; }
    function size() {
      var r = cv.getBoundingClientRect(); if (!r.width) return; D = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height - o.pad; cv.width = Math.round(W * D); cv.height = Math.round(r.height * D);
      var m = o.text.length, wide = W >= 1000, k = m + (wide ? 1 : 0); n = Math.max(k, Math.round(W / (H * 1.24))); if ((n - k) % 2) n++; pw = W / n; NS = Math.max(7, Math.min(14, Math.round(pw / 8)));
      var s0 = (n - k) / 2, seq = []; for (var i = 0; i < n; i++) { var j = i - s0 - (wide ? 1 : 0); seq.push(j >= 0 && j < m ? o.text[j] : wide && j === -1 ? 'シミュ|ラボの' : (n - k >= 2 && (i === 0 || i === n - 1)) ? '@' : ''); }
      tex = seq.map(pan); while (push.length < n) { push.push(0); vel.push(0); } draw();
    }
    function draw() {
      if (!W) return; g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H + o.pad + 2);
      var bar = g.createLinearGradient(0, 0, 0, P); bar.addColorStop(0, '#5a3a20'); bar.addColorStop(.35, '#b98a55'); bar.addColorStop(.6, '#8b5f35'); bar.addColorStop(1, '#3a2210'); g.fillStyle = bar; g.fillRect(0, 1, W, P);
      var h = H - P * .5, y0 = P * .5, gu = .62 + .38 * Math.sin(t * .37) * Math.sin(t * .23 + 1), dy = drop < 1 ? Math.max(.02, drop) : drop;
      for (var p = 0; p < n; p++) {
        var X = p * pw, sw = gu * (.55 * Math.sin(t * .95 - p * .52) + .45 * Math.sin(t * 1.63 - p * .87 + 1.3)), T = tex[p], tw = T.width / NS, st = pw / NS, f = function (u) { return .62 * Math.sin(6.283 * (u * 1.05 + p * .37) - t * 1.35) + .38 * Math.sin(6.283 * (u * 2.2 + p * .61) + t * .9); };
        for (var i = 0; i < NS; i++) {
          var u = (i + .5) / NS, F = f(u), S = (f(u + .07) - f(u - .07)) * gu, b = pw * (.075 * sw + .028 * F * gu) + push[p] * (.75 + .25 * u), hh = h * dy * (1 - .016 * (1 + F) - .0009 * Math.abs(push[p])), a = Math.abs(S), m = .36;
          g.setTransform(D, 0, D * b * m / (hh * .5), D * hh / h, D * (X + i * st), D * y0); g.drawImage(T, i * tw, 0, tw, T.height * .5, 0, 0, st + .7, h * .5);
          g.setTransform(D, 0, D * b * (1 - m) / (hh * .5), D * hh / h, D * (X + i * st + b * m), D * (y0 + hh * .5)); g.drawImage(T, i * tw, T.height * .5, tw, T.height * .5, 0, 0, st + .7 + Math.abs(b) * .012, h * .5 + .5);
          Q[i] = [S, b, hh];
        }
        for (i = 0; i < NS; i++) { S = Q[i][0]; b = Q[i][1]; hh = Q[i][2]; g.globalAlpha = Math.min(.55, Math.abs(S) * (S < 0 ? .56 : .28)); var z = sh[S < 0 ? 0 : 1], x0 = i ? -.5 : 0, x1 = i < NS - 1 ? 1.5 : 1, w1 = x1 - x0; g.setTransform(D, 0, D * b * .36 / (hh * .5), D * hh / h, D * (X + i * st), D * y0); g.drawImage(z, (x0 + .5) * 16, 0, w1 * 16, 32, x0 * st, 0, w1 * st, h * .5); g.setTransform(D, 0, D * b * .64 / (hh * .5), D * hh / h, D * (X + i * st + b * .36), D * (y0 + hh * .5)); g.drawImage(z, (x0 + .5) * 16, 32, w1 * 16, 32, x0 * st, 0, w1 * st, h * .5); }
        g.globalAlpha = 1;
        g.setTransform(D, 0, 0, D, 0, 0); g.fillStyle = '#a32313'; for (i = 0; i < 2; i++) { var lx = X + pw * (i ? .74 : .26) - pw * .055; g.fillRect(lx, 0, pw * .11, P + 2); g.fillStyle = 'rgba(255,190,150,.25)'; g.fillRect(lx + 1, 2, pw * .11 - 2, 1.5); g.fillStyle = '#a32313'; }
      }
    }
    function step(now) {
      raf = 0; if (!vis) return; raf = requestAnimationFrame(step); var dt = Math.min(.05, (now - last) / 1000 || .016); if (now - last < 24) return; last = now; t += dt;
      if (drop !== 1) { dv += ((1 - drop) * 190 - dv * 15) * dt; drop += dv * dt; if (Math.abs(1 - drop) < .002 && Math.abs(dv) < .02) drop = 1; }
      for (var p = 0; p < n; p++) { var c = (p + .5) * pw - mx, r = pw * 1.7, to = mx < 0 ? 0 : (c < 0 ? -1 : 1) * pw * .62 * Math.exp(-c * c / (r * r)); vel[p] += ((to - push[p]) * 95 - vel[p] * 8.5) * dt; push[p] += vel[p] * dt; }
      draw();
    }
    function go() { if (still || raf || !vis) return; last = performance.now(); raf = requestAnimationFrame(step); }
    sh = [grad(40, 0, 0), grad(255, 214, 180)];
    var ro = window.ResizeObserver ? new ResizeObserver(size) : null; if (ro) ro.observe(cv); else { size(); addEventListener('resize', size); }
    if (document.fonts && document.fonts.load) document.fonts.load('900 40px ' + o.font.split(',')[0], o.text).then(size, function () {});
    if (window.IntersectionObserver) new IntersectionObserver(function (e) { vis = e[e.length - 1].isIntersecting; if (vis) go(); }).observe(cv); else { vis = true; go(); }
    var z = o.zone || cv; z.addEventListener('pointermove', function (e) { if (e.pointerType === 'touch') return; mx = e.clientX - cv.getBoundingClientRect().left; }); z.addEventListener('pointerleave', function () { mx = -1; });
    return { drop: function () { if (still) return; drop = .02; dv = 0; go(); }, size: size, set: function (x) { mx = x; }, tick: function (s) { t += s; draw(); } };
  }
  var q = function (s) { return R.querySelector(s); }, qa = function (s) { return Array.prototype.slice.call(R.querySelectorAll(s)); }, RM = matchMedia('(prefers-reduced-motion:reduce)').matches, cn = navigator.connection || {}, slow = RM || cn.saveData || /2g/.test(cn.effectiveType || '');
  // 場面：[映像, 秒, 年月, 残高, 出来事, はがれている紙の枚数]
  var S = [
    ['kai', 7.6, '2027年4月', 8851000, '開店。|借りたお金は、1,200万円。', 0],
    ['s1', 5.4, '2029年10月', -349331, '冷蔵庫がこわれた。|通帳は、0円を下回った。', 0],
    ['s2', 5.6, '2029年11月', -689199, '開店してから、いちばん混んだ月。|月末、店主がたおれた。', 1],
    ['s3', 5.2, '2029年12月', -1231030, '2週間、のれんを出せなかった。', 2],
    ['s4', 7, '2030年1月', -1536822, '閉店。|残った借金は、1,004万円。', 3]
  ];
  function track(n, p) { try { gtag('event', n, p || {}); } catch (e) {} }
  var bs = qa('.tt-sc li button'), pp = qa('.tt-s'), mo = q('.tt-mo'), ev = q('.tt-ev'), ca = q('.tt-ca'), num = q('.tt-ca b'), lg = q('.tt-lg'), ps = q('.tt-ps'), vs = q('.tt-vs'), cur = -1, t = 0, off = RM, vis = false, raf = 0, last = 0, shown = 8851000, roll = 0, L = [], mode = '';
  R.classList.add('js');
  var N = noren(q('.tt-no'), { text: '最高傑作できました', font: 'TKT,"Hiragino Mincho ProN","Yu Mincho",serif', pad: 14, zone: R, drop: 1 });
  function url(k, x) { var f = (k === 'kai' ? 'assets/tenpo-top/' : 'ato3kagetsu/v/') + k + '-' + mode + '.' + x; return B + f + V[f]; }
  function layer(i) {                                    // 場面の絵（1枚目の静止画＋映像）
    if (L[i]) return L[i]; var d = document.createElement('div'), k = S[i][0]; d.className = 'tt-v'; d.style.setProperty('--u', 'url("' + url(k, 'webp') + '")'); vs.appendChild(d); L[i] = d; return d;
  }
  function film(i) {
    if (slow) return null; var d = layer(i), v = d.firstChild; if (v) return v;
    v = document.createElement('video'); v.muted = true; v.loop = i > 0; v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.preload = 'auto'; v.tabIndex = -1; v.addEventListener('playing', function () { d.classList.add('pl'); }); v.src = url(S[i][0], 'mp4'); d.appendChild(v); return v;
  }
  function money(n) { return (n < 0 ? '−' : '') + Math.abs(Math.round(n)).toLocaleString('ja-JP'); }
  function put(n) { num.firstChild.nodeValue = money(n); ca.classList.toggle('r', n < 0); shown = n; }
  function count(to) { cancelAnimationFrame(roll); var a = shown, t0 = performance.now(); if (RM) return put(to); var f = function (n) { var k = Math.min(1, Math.max(0, (n - t0) / 1000)), e = 1 - Math.pow(1 - k, 3); put(a + (to - a) * e); if (k < 1) roll = requestAnimationFrame(f); }; roll = requestAnimationFrame(f); }
  function show(i, first) {
    var p = cur; cur = i; t = 0; bs.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i); b.style.setProperty('--p', j < i || (off && j === i) ? 1 : 0); });
    if (slow && i === 0) L.forEach(function (d) { d.classList.remove('on'); });                  // 映像を出さないときは、灯りのついた店の絵
    else { var d = layer(i), v = film(i); if (v) { try { v.currentTime = 0; } catch (e) {} if (vis) { var r = v.play(); if (r) r.catch(function () {}); } } d.style.zIndex = 2; d.classList.add('on'); L.forEach(function (x, j) { if (j !== i) { x.style.zIndex = 1; setTimeout(function () { if (cur !== i) return; x.classList.remove('on'); if (x.firstChild) x.firstChild.pause(); }, 950); } }); }
    pp.forEach(function (e, j) { e.classList.toggle('tr', j < S[i][5]); });
    mo.textContent = S[i][2]; ev.innerHTML = '<span>' + S[i][4].split('|').join('</span><span>') + '</span>'; if (first) put(S[i][3]); else { count(S[i][3]); lg.classList.remove('ch'); void lg.offsetWidth; lg.classList.add('ch'); }
  }
  function step(n) {
    raf = 0; if (!vis || off) return; raf = requestAnimationFrame(step); var dt = Math.min(.1, (n - last) / 1000); last = n;
    var d = L[cur], v = d && d.firstChild; if (v && !d.classList.contains('pl') && t < .05 && (step.w = (step.w || 0) + dt) < 4) return; step.w = 0;   // 映像が動きだすまで待つ（4秒まで）
    t += dt; bs[cur].style.setProperty('--p', Math.min(1, t / S[cur][1]).toFixed(3)); var nx = (cur + 1) % S.length;
    if (t > S[cur][1] - 2.6 && !(slow && nx === 0)) { layer(nx); film(nx); }
    if (t >= S[cur][1]) show(nx);
  }
  function go() { if (!raf && vis && !off) { last = performance.now(); raf = requestAnimationFrame(step); } }
  function run(on) { vis = on; var d = L[cur], v = d && d.firstChild; if (v) { if (on) { var r = v.play(); if (r) r.catch(function () {}); } else v.pause(); } go(); }
  function size() { var m = innerWidth <= 640 ? 'p' : 'l'; if (m === mode) return; mode = m; if (cur < 0) return; L.forEach(function (d) { d.remove(); }); L = []; show(cur, 1); }
  size(); addEventListener('resize', size);
  bs.forEach(function (b, i) { b.addEventListener('click', function () { show(i); go(); track('tenpo_top_scene', { scene: i }); }); });
  ps.addEventListener('click', function () { off = !off; ps.classList.toggle('off', off); ps.setAttribute('aria-label', off ? '自動の切りかえを始める' : '自動の切りかえを止める'); if (off) bs[cur].style.setProperty('--p', 1); else { t = 0; go(); } });
  if (RM) { ps.classList.add('off'); ps.setAttribute('aria-label', '自動の切りかえを始める'); }
  R.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a) track('tenpo_band_click', { place: 'top_frame', to: /tenpo-keiei/.test(a.href) ? 'game' : 'lp', item_id: 'top', transport_type: 'beacon' }); });
  if (!slow) layer(0).classList.add('on');               // 出番まで、シャッターは閉めておく
  function start() { if (cur >= 0) return; R.classList.add('in'); N.drop(); show(0, 1); track('tenpo_top_view'); }
  if (!window.IntersectionObserver) { vis = true; start(); go(); return; }
  if (!slow) { var pre = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { pre.disconnect(); film(0); } }, { rootMargin: '700px' }); pre.observe(R); }
  new IntersectionObserver(function (e) { var x = e[e.length - 1], big = x.intersectionRatio > .3 || x.intersectionRect.height > innerHeight * .4; if (big) start(); if (cur >= 0) run(x.isIntersecting && !document.hidden); }, { threshold: [0, .1, .2, .3, .4, .5] }).observe(q('.tt-box'));
  document.addEventListener('visibilitychange', function () { if (cur < 0) return; if (document.hidden) run(false); else { var r = R.getBoundingClientRect(); run(r.top < innerHeight && r.bottom > 0); } });
})();
