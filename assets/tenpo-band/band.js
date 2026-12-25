/* 「この店、あと3ヶ月でつぶれます。」の紹介（各ページの上の帯と、道具のあとの1枚）
   ※このファイルは _analysis/tenpo-game/promo/build.py が作る。直接書きかえない。
   - 帯：風でゆれる「最高傑作できました」ののれん＋カウンターのお客さん
   - 1枚：ふつうにがんばった30軒の灯りが、10年でどう消えるか（ゲーム本体の計算）
   - × で30日間、両方かくせる（授業で映すときのため） */
(function () {
  if (window.__tkb) return; window.__tkb = 1;
  var me = document.currentScript || document.querySelector('script[src*="tenpo-band/band.js"]'), B = me.src.replace(/band\.js.*$/, ''), R = B.replace(/assets\/tenpo-band\/$/, '');
  var KEY = 'simulab:tenpoband', L = [51,26,63,120,99,36,32,33,21,39,33,120,39,23,51,36,51,21,24,39,41,40,40,39,51,21,14,30,14,42], CSS = "@font-face{font-family:TKB;src:url(@B@tk.woff?v=c2ba3d6d) format('woff');font-display:swap}.tkb,.tkp{--mi:TKB,\"Hiragino Mincho ProN\",\"Yu Mincho\",serif;--sh:#c5301d;--sh2:#94210f;box-sizing:border-box;line-height:1.5;color:#fff4e2;text-align:left;-webkit-font-smoothing:antialiased}.tkb *,.tkp *{box-sizing:border-box;margin:0}.tkb{position:relative;height:var(--tkbh);overflow:hidden;background:#17110e;isolation:isolate;-webkit-tap-highlight-color:transparent}.tkb.tkb-a{position:absolute;left:0;right:0}.tkb-v,.tkb-v img,.tkb-v video{position:absolute;inset:0;width:100%;height:100%}.tkb-v img,.tkb-v video{object-fit:cover;object-position:42% 100%;max-width:none;border-radius:0}.tkb-v video{opacity:0;transition:opacity .6s}.tkb-v video.on{opacity:1}.tkb-l{position:absolute;inset:0;z-index:2;text-decoration:none!important;color:inherit}.tkb canvas{position:absolute;left:0;top:0;width:100%;z-index:3;pointer-events:none;height:calc(var(--tkbn) + 10px)}.tkb-v:after{content:\"\";position:absolute;inset:0;background:linear-gradient(rgba(12,6,4,.7) 0,rgba(12,6,4,.5) calc(var(--tkbn) - 4px),rgba(12,6,4,0) calc(var(--tkbn) + 26px))}.tkb-r{position:absolute;z-index:4;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:space-between;gap:10px;height:46px;padding:0 6px 0 14px;background:#f6eedc url(@B@kami.webp?v=4713d7d7) 50% 50%/600px;color:#1d1915;pointer-events:none;box-shadow:0 -6px 18px rgba(0,0,0,.4)}.tkb-t{font:900 min(4.7vw,(100vw - 128px)/14.3,21px)/1 var(--mi);white-space:nowrap;font-feature-settings:\"palt\";letter-spacing:.005em}.tkb-t b{color:var(--sh);font-size:1.55em;line-height:0;margin:0 .03em;vertical-align:-.06em;font-weight:900}.tkb-d{display:none}@media(min-width:700px) and (max-width:999px){.tkb-d{display:block;margin-left:auto;margin-right:6px;font-size:13px;line-height:1.5;color:#4a4136;white-space:nowrap}.tkb-d br{display:none}}.tkb a.tkb-g,.tkp a.tkp-g{pointer-events:auto;display:inline-flex;align-items:center;justify-content:center;background:var(--sh);color:#fff8ec;font:900 15px/1 var(--mi);letter-spacing:.08em;text-decoration:none;white-space:nowrap;border-radius:0;box-shadow:0 3px 0 var(--sh2);transition:transform .12s,box-shadow .12s,filter .2s}.tkb a.tkb-g{height:33px;padding:0 13px 2px;margin-bottom:3px}.tkb a.tkb-g:hover,.tkp a.tkp-g:hover{filter:brightness(1.12);color:#fff8ec}.tkb a.tkb-g:active,.tkp a.tkp-g:active{transform:translateY(2px);box-shadow:0 1px 0 var(--sh2)}.tkb button.tkb-x{position:absolute;z-index:6;right:2px;top:calc(var(--tkbn) + 1px);width:40px;height:40px;border:0;padding:0;background:none;cursor:pointer;color:#fff}.tkb-x:before{content:\"×\";display:block;width:24px;height:24px;margin:8px;border-radius:50%;background:rgba(12,8,6,.72);font:400 17px/23px sans-serif;text-align:center}.tkb-x:hover:before{background:#000}.tkb :focus-visible,.tkp :focus-visible{outline:3px solid #efb22f;outline-offset:-3px}@media(min-width:1000px){.tkb-v img,.tkb-v video{object-position:50% 100%}.tkb-v:before{content:\"\";position:absolute;inset:0;z-index:1;background:linear-gradient(90deg,rgba(12,9,10,.86) 0,rgba(12,9,10,.55) calc(50% - 400px),rgba(12,9,10,0) calc(50% - 250px),rgba(12,9,10,0) calc(50% + 215px),rgba(12,9,10,.84) calc(50% + 290px),rgba(12,9,10,.92) 100%)}.tkb-r{left:50%;right:auto;width:min(1240px,100% - 124px);transform:translateX(-50%);height:auto;top:calc(var(--tkbn) + 3px);background:none;box-shadow:none;padding:0;color:#fff4e2;align-items:center}.tkb-t{position:relative;transform:rotate(-1.4deg);background:#f7f0df url(@B@kami.webp?v=4713d7d7) 50% 50%/520px;color:#1d1915;font-size:23px;line-height:1.3;padding:7px 20px 11px 18px;box-shadow:0 10px 24px rgba(0,0,0,.55);white-space:normal}.tkb-t span{display:block;white-space:nowrap}.tkb-t b{font-size:1.5em;vertical-align:-.05em}.tkb-t:before,.tkb-t:after{content:\"\";position:absolute;width:52px;height:14px;top:-6px;background:rgba(239,190,80,.86);clip-path:polygon(0 0,3% 12%,0 26%,3% 42%,0 58%,3% 74%,0 100%,100% 100%,97% 84%,100% 66%,97% 50%,100% 34%,97% 16%,100% 0)}.tkb-t:before{left:-19px;transform:rotate(-30deg)}.tkb-t:after{right:-19px;transform:rotate(28deg)}.tkb-d{display:block;margin-left:auto;font-size:13.5px;line-height:1.65;text-shadow:0 1px 8px #000,0 0 3px #000;text-align:right;margin-right:8px;white-space:nowrap}.tkb a.tkb-g{height:48px;font-size:20px;padding:0 24px 3px;box-shadow:0 4px 0 var(--sh2),0 10px 24px rgba(0,0,0,.4);margin:0}.tkb button.tkb-x{right:4px}}@media(min-width:1000px) and (max-width:1190px){.tkb-d{display:none}}@media print{.tkb,.tkp{display:none!important}}.tkp{margin:34px 0;background:#121a23;padding:26px 28px 18px;position:relative;overflow:hidden}.tkp-k{font-size:12.5px;color:#d9c8a6;margin-bottom:8px!important}.tkp-h{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 24px;align-items:end}.tkp-t{font:900 clamp(23px,3.4vw,33px)/1.42 var(--mi);letter-spacing:.02em;font-feature-settings:\"palt\";color:#fff4e2}.tkp-t span{display:inline-block}.tkp-y{font:900 15px/1.4 var(--mi);white-space:nowrap;text-align:right;color:#fff4e2}.tkp-y b{font-weight:900;font-size:34px;line-height:1.15;color:#efb22f;display:block;font-variant-numeric:tabular-nums}.tkp-y i{font-style:normal;font-size:24px;color:#efb22f;margin:0 .12em;font-variant-numeric:tabular-nums}.tkp-s{display:grid;grid-template-columns:repeat(10,1fr);gap:7px 0;margin:16px 0 18px}.tkp-s i{position:relative;display:block;aspect-ratio:1.6;background:url(@R@ato3kagetsu/a/ie0.webp?v=a93b2510) calc(var(--k)*33.3333%) 0/400% 100%}.tkp-s i:after{content:\"\";position:absolute;inset:0;background:url(@R@ato3kagetsu/a/ie1.webp?v=6f1de501) calc(var(--k)*33.3333%) 0/400% 100%}.tkp-s i.x:after{opacity:0;animation:tkpx .75s linear}@keyframes tkpx{0%,14%,30%,44%{opacity:1}9%,22%,37%{opacity:.25}60%,100%{opacity:0}}.tkp-f{display:flex;align-items:center;gap:12px 22px;flex-wrap:wrap}.tkp-f p{font:900 clamp(17px,2.2vw,21px)/1.5 var(--mi);margin-right:auto;color:#fff4e2}.tkp-f p span{display:inline-block}.tkp a.tkp-g{height:50px;padding:0 28px 3px;font-size:20px;box-shadow:0 4px 0 var(--sh2)}.tkp a.tkp-m{color:#fff4e2;font:900 15px/1.5 var(--mi);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:5px;padding:10px 0}.tkp a.tkp-m:hover{color:#efb22f}.tkp small{display:block;font-size:12px;line-height:1.7;color:#a99c86;margin-top:14px}@media(max-width:620px){.tkp{margin:28px -6px;padding:22px 16px 16px}.tkp-t{font-size:clamp(18px,(100vw - 62px)/12.6,25px)}.tkp-s{grid-template-columns:repeat(6,1fr);gap:5px 0;margin:12px 0 16px}.tkp-h{grid-template-columns:1fr;gap:6px}.tkp-y{display:flex;align-items:baseline;justify-content:space-between;text-align:left}.tkp-y b{font-size:27px}.tkp-f a.tkp-g{flex:1 1 100%;order:2}.tkp-f a.tkp-m{order:3;margin:auto}.tkp-f p{flex:1 1 100%}}@media(prefers-reduced-motion:reduce){.tkp-s i.x:after{animation:none}}", V = {"l": "?v=3c3b29ab", "p": "?v=05ea84c9", "ml": "?v=93e56f9b", "mp": "?v=29c71195"};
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
  window.TenpoNoren = noren;
  function track(n, p) { try { gtag('event', n, p); } catch (e) {} }
  function run() {
    try {
      var main = document.querySelector('main.wrap'), hd = document.querySelector('.site-header'), slot = document.querySelector('.tkb-slot'), sim = main && main.querySelector(':scope>.sim-head');
      if (document.documentElement.lang !== 'ja' || !hd || (!sim && !slot) || document.querySelector('.tkb')) return;
      if (window.top !== window.self) { if (slot) slot.remove(); if (main) main.classList.add('tkb-off'); return; }   // ほかのページの中に表示されているとき
      var slug = slot ? (location.pathname.match(/([a-z]+)\/(?:index\.html)?$/) || [0, 'top'])[1] : (location.pathname.match(/\/sims\/([^\/]+)/) || [0, ''])[1], h = 0, big = !!document.querySelector('#hk,.rs-wrap,#gt');
      try { h = parseInt(localStorage.getItem(KEY), 10) || 0; } catch (e) {}
      if (h && Date.now() - h < 30 * 864e5) { if (slot) slot.remove(); if (main) main.classList.add('tkb-off'); return; }
      var st = document.createElement('style'); st.textContent = CSS.replace(/@B@/g, B).replace(/@R@/g, R); document.head.appendChild(st);
      var still = matchMedia('(prefers-reduced-motion:reduce)').matches, GAME = R + 'sims/tenpo-keiei/', LP = R + 'ato3kagetsu/', b = null, k = null;
      var click = function (el, place) { el.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a) track('tenpo_band_click', { place: place, to: /tenpo-keiei/.test(a.href) ? 'game' : 'lp', item_id: slug, transport_type: 'beacon' }); }); };
      if (!big) {
        b = document.createElement('aside'); b.className = 'tkb'; b.setAttribute('aria-label', 'シミュラボの最高傑作、できました');
        b.innerHTML = '<span class="tkb-v" aria-hidden="true"><picture><source media="(min-width:1000px)" srcset="' + B + 'obi-l.webp' + V.l + '"><img src="' + B + 'obi-p.webp' + V.p + '" alt="" decoding="async"></picture></span>' +
          '<a class="tkb-l" href="' + LP + '" aria-label="シミュラボの最高傑作、できました。「この店、あと3ヶ月でつぶれます。」の特設ページを見る"></a><canvas aria-hidden="true"></canvas>' +
          '<div class="tkb-r"><p class="tkb-t"><span>この店、あと<b>3</b>ヶ月で</span><span>つぶれます。</span></p><p class="tkb-d">ラーメン店を10年つづける、<br>経営ゲーム。無料・登録なし</p><a class="tkb-g" href="' + GAME + '">店を開く</a></div>' +
          '<button class="tkb-x" type="button" aria-label="この案内をかくす（30日間）"></button>';
        if (slot) slot.replaceWith(b); else { b.className = 'tkb tkb-a'; hd.insertAdjacentElement('afterend', b); }   // 場所はCSSであけてある（main は動かさない）
        noren(b.querySelector('canvas'), { text: '最高傑作できました', font: 'TKB,"Hiragino Mincho ProN","Yu Mincho",serif', pad: 10, zone: b });
        click(b, 'band');
        b.querySelector('.tkb-x').addEventListener('click', function () { try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {} b.remove(); if (main) main.classList.add('tkb-off'); if (k) k.remove(); track('tenpo_band_hide', { item_id: slug }); });
        var cn = navigator.connection || {};
        if (!still && !cn.saveData && !/2g/.test(cn.effectiveType || '')) {
          var vid = function () { var w = innerWidth >= 1000 ? 'l' : 'p', v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.preload = 'auto'; v.tabIndex = -1; v.src = B + 'obi-' + w + '.mp4' + V['m' + w]; v.addEventListener('playing', function () { v.classList.add('on'); }, { once: true }); b.querySelector('.tkb-v').appendChild(v);
            if (window.IntersectionObserver) new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { var p = v.play(); if (p) p.catch(function () {}); } else v.pause(); }).observe(b); else v.play().catch(function () {}); };
          if (document.readyState === 'complete') setTimeout(vid, 300); else addEventListener('load', function () { setTimeout(vid, 300); });
        }
      } else if (main) main.classList.add('tkb-off');
      // 道具のあとに出す1枚
      var at = main && sim && !slot && main.querySelector('.article'); if (!at) return;
      k = document.createElement('aside'); k.className = 'tkp'; k.setAttribute('aria-label', '店舗経営ゲーム「この店、あと3ヶ月でつぶれます。」の紹介'); var end = L.filter(function (m) { return m >= 120; }).length;
      k.innerHTML = '<p class="tkp-k">店舗経営ゲーム「この店、あと3ヶ月でつぶれます。」より</p><div class="tkp-h"><p class="tkp-t"><span>ふつうにがんばった' + L.length + '軒。</span><br><span>10年後、残ったのは' + end + '軒。</span></p><p class="tkp-y" aria-hidden="true"><b>10年</b><span>残った店<i>' + end + '</i>軒</span></p></div><div class="tkp-s" role="img" aria-label="' + L.length + '軒の店のうち、10年後も灯りがついているのは' + end + '軒"></div>' +
        '<div class="tkp-f"><p><span>あなたなら、</span><span>何年つづけられますか？</span></p><a class="tkp-m" href="' + LP + '">どうして、つぶれたのか</a><a class="tkp-g" href="' + GAME + '">店を開く</a></div><small>船橋市の駅前・14席・借り入れ900万円。運のちがう30とおりを、ゲーム本体の計算で自動で遊ばせた結果です。</small>';
      var s = k.querySelector('.tkp-s'), it = L.map(function (m, i) { var e = document.createElement('i'); e.style.setProperty('--k', (i * 7 + ((i / 10) | 0) * 3) % 4); if (m < 120) e.className = 'x'; s.appendChild(e); return e; }), yb = k.querySelector('.tkp-y b'), yn = k.querySelector('.tkp-y i');
      at.parentNode.insertBefore(k, at); click(k, 'poster');
      if (still || !window.IntersectionObserver) return;
      it.forEach(function (e) { e.className = ''; }); yb.textContent = '1年目'; yn.textContent = L.length;
      var io = new IntersectionObserver(function (e) { if (!e[e.length - 1].isIntersecting) return; io.disconnect(); track('tenpo_poster_view', { item_id: slug }); var t0 = 0, m0 = -1, f = function (n) { t0 = t0 || n; var m = Math.min(120, Math.floor((n - t0 - 500) / 82)); if (m > m0 && m >= 0) { m0 = m; L.forEach(function (x, i) { if (x < 120 && x <= m) it[i].className = 'x'; }); yb.textContent = m >= 120 ? '10年' : Math.floor(m / 12) + 1 + '年目'; yn.textContent = L.filter(function (x) { return x >= 120 || x > m; }).length; } if (m < 120) requestAnimationFrame(f); }; requestAnimationFrame(f); }, { threshold: .45 }); io.observe(s);
    } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
