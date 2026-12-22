/* =========================================================
   シミュラボ タイトル下の YouTube 案内（yt-promo.js）
   ※このファイルは scripts/build_yt_promo.py が作る。直接書きかえない。
   - 各シミュページの .sim-head の最後（タイトルと説明文のすぐ下）に1行の案内を出す
   - 動画はページと日付で入れかわる（同じページでも日がたつと別の動画）
   - リンク先はサイト内の /douga/（学校の端末でも開ける）
   - × で30日間かくせる（授業で映すときのため）
   ========================================================= */
(function () {
  var EP = [{"v": "r5te_WV3hKk", "t": "なぜ近親交配を続けると危険なのか？", "s": "1万の家族で10世代たしかめた", "l": "8:22", "x": 1}, {"v": "to_-bW6STMw", "t": "もしも亡くなった人が見つからないままだったら、体はどう変わる？", "s": "法医学の体温の式で15分ずつ計算", "l": "8:37", "x": 1}, {"v": "O8PqhwxwmV4", "t": "もしもカイロを貼ったまま寝たら、肌に何が起こる？", "s": "44℃で8時間を1秒ずつ計算", "l": "8:09"}, {"v": "mW_u_cJ2TMo", "t": "もしも忘年会で飲んで、翌朝運転したら、体に何が起こる？", "s": "体の中のアルコールを1分ずつ計算", "l": "8:45"}, {"v": "ySGSkX9seIY", "t": "もしも雪山で日焼け止めを塗らずにすべったら、顔は何分で日焼けする？", "s": "顔に届く紫外線を1分ずつ計算", "l": "8:39"}, {"v": "MR3Hs-GjLLg", "t": "もしもフルマラソンを補給なしで走ったら、体の糖は何km地点でなくなる？", "s": "1キロ6分のランナーで計算", "l": "9:03"}, {"v": "_fgMTi1vIRQ", "t": "もしも毎日おにぎりを1個多く食べつづけたら、10年後の体に何が起こる？", "s": "40歳の体を1日ずつ計算", "l": "9:20"}, {"v": "cyjOAYTUQUE", "t": "もしも水深40mから一気に浮かび上がったら、体に何が起こる？", "s": "体にたまる窒素を1秒ずつ計算", "l": "11:16"}, {"v": "0m1dudfA8vY", "t": "速い・大きい・鼻がいい、食べ物が1か所しかない島で残るのはどれ？", "s": "300代を100回試した", "l": "8:43"}, {"v": "ofP0SaaqI90", "t": "早生まれは損。では「入学を1年遅らせてもいい学年」を作ったら？", "s": "1000人の学年を18年追いかけた", "l": "11:09"}, {"v": "XrClD9ijcPQ", "t": "協力の村と競争の村、自由に引っ越せるようにしたら？", "s": "200年後に人が集まるのはどっち", "l": "9:45"}, {"v": "GMtcBdpQF68", "t": "優しい人は絶滅しない。では、乱暴な人が「反省」できたら？", "s": "150日後の果樹園の村", "l": "10:31"}, {"v": "BFenWTEsasE", "t": "バズった動画をまねするチャンネル、1年後に生き残るのは何個？", "s": "60チャンネルの町で100回試した", "l": "9:43"}, {"v": "lhbLLYUYS3M", "t": "あなたの目は何色型？ 4色型は200世代後の森に残る？", "s": "色の細胞が1〜4種類の生き物でくらべた", "l": "11:59"}, {"v": "ZRV6-e4h9qg", "t": "旅人を迎える村と門を閉じる村、100年後に暮らしやすいのは？", "s": "棚田の村で100回試した", "l": "9:59"}, {"v": "UYsqUKkUDFE", "t": "足の速さ・体の大きさ・鼻のよさ、300代後に残るのはどれ？", "s": "草原の谷で100回試した", "l": "9:07"}, {"v": "FE-Ddl0755A", "t": "まねする漁師と自分で探す漁師、1年後にたくさん獲るのは？", "s": "大きな湾で100回試した", "l": "9:30"}, {"v": "_eRcXrY0haQ", "t": "もしも、親の財産を子に1円も残せない町があったら？", "s": "残せる町と150年くらべてみた", "l": "9:58"}, {"v": "Q5O7wpUj_Qc", "t": "貯める町と使う町、100年後に豊かなのは？", "s": "2つの市場町を100年早送り", "l": "8:43"}, {"v": "k1nGvxteDXI", "t": "全員で同じだけ分ける町と、とった分だけ自分のものになる町。", "s": "100年後に豊かなのは？", "l": "9:40"}, {"v": "gW0fHJwhcH4", "t": "口を出す家と見守る家、20年後ひとりで生きていける大人に育つのは？", "s": "同じ50人の子どもで100回試した", "l": "10:10"}, {"v": "dJL39TIwl40", "t": "村長をくじで選ぶ村と、選挙で選ぶ村。", "s": "100年後にうまくいっているのは？", "l": "9:38"}, {"v": "RIUNkEa7ZBw", "t": "全員が150歳まで生きられる村、300年後どうなる？", "s": "80歳の村と並べて300年早送り", "l": "9:08"}, {"v": "93-rkmJ1Iis", "t": "奪う町と交換する町、200年後に栄えるのは？", "s": "砂漠の6つのオアシスを200年早送り", "l": "8:23"}, {"v": "OEXjk8rvKTY", "t": "守る村と試す村、200年後に栄えるのは？", "s": "天気が変わる谷の棚田を200年早送り", "l": "8:46"}, {"v": "Q6xXKIcol34", "t": "すぐ動く人と考えてから動く人、1年後に多く集めるのは？", "s": "霧の森で木の実集めを100回", "l": "9:04"}, {"v": "y62ExHjqXfs", "t": "すべての罪を死刑にしたら、町はどうなる？", "s": "1000人の町を30年動かした結果", "l": "8:29", "x": 1}, {"v": "khhWAN6QtGU", "t": "日本にゾンビが1体現れたら、全滅まで何日？", "s": "100回シミュレーションした結果", "l": "10:06"}, {"v": "qCl_Q5FrR5Y", "t": "優しい村に乱暴な人が1人来たら？", "s": "150日後の意外な結末", "l": "9:26"}, {"v": "Tz7QjIJqpgo", "t": "協力の港と競争の港、200年後に残るのは？", "s": "同じ島の2つの港を200年早送り", "l": "8:48"}];
  var ON = true;
  var HIDE = 'simulab:ytpromo:hide', DAYS = 30;
  var REQ = 171, CH = 'UCzu0T5y3udo8jnZwVnTtOxw';
  if (!ON || !EP.length) return;
  /* ---------- 大きな応援バナー（シミュのすぐ下）2026-12-18 ---------- */
  function big(base, list, slug, h) {
    var main = document.querySelector('main'); if (!main || document.querySelector('.ytB')) return;
    var day = Math.floor(Date.now() / 864e5), picks = [], seen = {};
    for (var i = 0; i < list.length && picks.length < 3; i++) { var e = list[(h + day + 1 + i * 7) % list.length]; if (!seen[e.v]) { seen[e.v] = 1; picks.push(e); } }
    if (!document.getElementById('ytBCss')) {
      var st = document.createElement('style'); st.id = 'ytBCss';
      st.textContent =
        '.ytB{position:relative;overflow:hidden;margin:28px 0;border-radius:22px;background:radial-gradient(120% 140% at 80% 0%,#3a1024 0%,#151a30 55%,#0b0e1a 100%);color:#fff;text-align:center;isolation:isolate}' +
        '.ytB-cv{position:absolute;left:0;top:0;width:100%;height:100%;z-index:-1;pointer-events:none}' +
        '.ytB-in{padding:30px 18px 24px;max-width:760px;margin:0 auto}' +
        '.ytB-k{display:inline-block;font-size:12.5px;font-weight:800;letter-spacing:.08em;color:#ffd23f;border:1px solid rgba(255,210,63,.5);border-radius:99px;padding:4px 12px;margin:0}' +
        '.ytB-h{font-size:clamp(22px,5.2vw,34px);line-height:1.3;font-weight:900;margin:14px 0 4px;color:#fff;border:0;padding:0;background:none}' +
        '.ytB-sh{white-space:nowrap;font-size:clamp(32px,10.5vw,84px);font-weight:900;line-height:1.05;margin:6px 0 10px;color:#ffd23f;text-shadow:0 0 24px rgba(255,120,60,.7),0 3px 0 #c4302b}' +
        '.ytB-sh span{display:inline-block;animation:ytBj 1.6s ease-in-out infinite}' +
        '@keyframes ytBj{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-8px) scale(1.08)}}' +
        '.ytB-m{font-size:15px;line-height:1.8;margin:0 auto 16px;max-width:560px;color:#e9ecf5}' +
        '.ytB-m b{color:#ffd23f;font-size:1.25em}.ytB-ib{display:inline-block}' +
        '.ytB-v{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0 0 18px}' +
        '.ytB-c{display:block;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:12px;overflow:hidden;text-decoration:none;color:#fff;text-align:left;animation:ytBf 5s ease-in-out infinite}' +
        '.ytB-c:nth-child(2){animation-delay:.8s}.ytB-c:nth-child(3){animation-delay:1.6s}' +
        '@keyframes ytBf{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}' +
        '.ytB-c:hover{border-color:#ffd23f;background:rgba(255,255,255,.14)}' +
        '.ytB-th{position:relative;display:block;aspect-ratio:16/9;background:#000}' +
        '.ytB-th img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.ytB-th i{position:absolute;left:0;right:0;top:0;bottom:0;margin:auto;width:38px;height:27px;border-radius:8px;background:#e5484d;display:flex;align-items:center;justify-content:center}' +
        '.ytB-th i::after{content:"";border-style:solid;border-width:6px 0 6px 11px;border-color:transparent transparent transparent #fff;margin-left:2px}' +
        '.ytB-th b{position:absolute;right:5px;bottom:5px;background:rgba(0,0,0,.78);color:#fff;font-size:10.5px;font-weight:700;line-height:1;padding:2px 4px;border-radius:4px}' +
        '.ytB-c em{font-style:normal;font-size:12.5px;font-weight:700;line-height:1.4;margin:7px 9px 9px;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}' +
        '.ytB-a{display:flex;flex-wrap:wrap;gap:10px;justify-content:center}' +
        '.ytB-p,.ytB-go,.ytB-su{font:inherit;font-weight:900;font-size:15.5px;line-height:1.2;border-radius:99px;padding:13px 22px;cursor:pointer;text-decoration:none;border:0;min-height:48px;display:inline-flex;align-items:center;gap:6px;box-sizing:border-box}' +
        '.ytB-p{background:#ffd23f;color:#1a1300;animation:ytBp 2s infinite}' +
        '@keyframes ytBp{0%{box-shadow:0 0 0 0 rgba(255,210,63,.55)}70%{box-shadow:0 0 0 16px rgba(255,210,63,0)}100%{box-shadow:0 0 0 0 rgba(255,210,63,0)}}' +
        '.ytB-p:active{transform:scale(.94)}' +
        '.ytB-go{background:#e5484d;color:#fff}.ytB-go:hover{background:#f05a5f}' +
        '.ytB-full .ytB-go{animation:ytBp2 1.6s infinite}' +
        '@keyframes ytBp2{0%{box-shadow:0 0 0 0 rgba(229,72,77,.7)}70%{box-shadow:0 0 0 18px rgba(229,72,77,0)}100%{box-shadow:0 0 0 0 rgba(229,72,77,0)}}' +
        '.ytB-su{background:transparent;color:#fff;border:2px solid rgba(255,255,255,.7)}.ytB-su:hover{background:rgba(255,255,255,.12)}' +
        '.ytB-g{margin:16px auto 0;max-width:420px}' +
        '.ytB-gb{height:12px;border-radius:99px;background:rgba(255,255,255,.15);overflow:hidden}' +
        '.ytB-gb i{display:block;height:100%;width:0;background:linear-gradient(90deg,#ffd23f,#ff7a3c,#e5484d);border-radius:99px;transition:width .35s}' +
        '.ytB-gt{font-size:13.5px;font-weight:700;margin:8px 0 0;color:#fff;min-height:1.6em}' +
        '.ytB-n{font-size:11.5px;line-height:1.6;margin:6px 0 0;color:#aab1c4}' +
        '.ytB-x{position:absolute;top:8px;right:10px;width:32px;height:32px;border:0;background:rgba(255,255,255,.12);color:#fff;font-size:18px;line-height:1;cursor:pointer;border-radius:50%}' +
        '.ytB-x:hover{background:rgba(255,255,255,.25)}' +
        '@media(max-width:560px){.ytB{margin:22px 0;border-radius:18px}.ytB-v{grid-template-columns:1fr 1fr}.ytB-c:nth-child(3){display:none}.ytB-in{padding:26px 14px 20px}.ytB-m{font-size:14px}.ytB-p,.ytB-go,.ytB-su{font-size:14.5px;padding:12px 18px}}' +
        '@media(prefers-reduced-motion:reduce){.ytB-sh span,.ytB-c,.ytB-p,.ytB-full .ytB-go{animation:none}}' +
        '@media print{.ytB{display:none}}';
      document.head.appendChild(st);
    }
    function el(tag, cls, txt) { var x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; }
    var sec = el('section', 'ytB'); sec.setAttribute('aria-label', 'YouTubeの応援のおねがい');
    var cv = el('canvas', 'ytB-cv'); cv.setAttribute('aria-hidden', 'true'); sec.appendChild(cv);
    var inn = el('div', 'ytB-in');
    inn.appendChild(el('p', 'ytB-k', '📣 シミュラボからの おねがい'));
    var hh = el('h2', 'ytB-h'); hh.appendChild(document.createTextNode('みんなの力で、')); hh.appendChild(document.createElement('br')); hh.appendChild(document.createTextNode('YouTubeを伸ばしたい！')); inn.appendChild(hh);
    var sh = el('p', 'ytB-sh'); sh.setAttribute('aria-label', '力をくれ！！！');
    '力をくれ！！！'.split('').forEach(function (c, i) { var sp = el('span', '', c); sp.setAttribute('aria-hidden', 'true'); sp.style.animationDelay = (i * 0.12) + 's'; sh.appendChild(sp); });
    inn.appendChild(sh);
    var m = el('p', 'ytB-m');
    var m1 = el('span', 'ytB-ib', 'みんなのリクエスト、'), m2 = el('span', 'ytB-ib', 'もう '), m3 = el('span', 'ytB-ib', ' こたえてきたでしょ！？');
    m2.appendChild(el('b', '', REQ + '件'));
    m.appendChild(m1); m.appendChild(m2); m.appendChild(m3);
    m.appendChild(document.createElement('br'));
    m.appendChild(document.createTextNode('こんどは、シミュラボのおねがいも聞いてほしい…！ 動画を1本見てくれるだけで、次のシミュを作る力になります。'));
    inn.appendChild(m);
    function track(pos, v) { try { sessionStorage.setItem('simulab:ytfrom', slug); } catch (er) {} try { gtag('event', 'yt_promo_click', { item_id: slug, video_id: v || '', pos: pos, transport_type: 'beacon' }); } catch (er) {} }
    var vids = el('div', 'ytB-v');
    picks.forEach(function (e) {
      var a = el('a', 'ytB-c'); a.href = base + 'douga/'; a.setAttribute('aria-label', 'YouTubeの動画：' + e.t);
      var th = el('span', 'ytB-th'); var im = document.createElement('img'); im.src = base + 'assets/yt/s/' + e.v + '.jpg'; im.alt = ''; im.width = 240; im.height = 135; im.loading = 'lazy'; im.decoding = 'async';
      th.appendChild(im); th.appendChild(document.createElement('i')); th.appendChild(el('b', '', e.l));
      a.appendChild(th); a.appendChild(el('em', '', e.t));
      a.addEventListener('click', function () { track('big_card', e.v); });
      vids.appendChild(a);
    });
    inn.appendChild(vids);
    var act = el('div', 'ytB-a');
    var pw = el('button', 'ytB-p', '⚡ 力をおくる'); pw.type = 'button';
    var go = el('a', 'ytB-go', '▶ 動画を見て応援する'); go.href = base + 'douga/'; go.addEventListener('click', function () { track('big_go'); });
    var su = el('a', 'ytB-su', 'チャンネル登録する'); su.href = 'https://www.youtube.com/channel/' + CH + '?sub_confirmation=1'; su.target = '_blank'; su.rel = 'noopener'; su.addEventListener('click', function () { track('big_sub'); });
    act.appendChild(pw); act.appendChild(go); act.appendChild(su); inn.appendChild(act);
    var g = el('div', 'ytB-g'), gb = el('div', 'ytB-gb'), gi = document.createElement('i'); gb.appendChild(gi); g.appendChild(gb);
    var gt = el('p', 'ytB-gt', '「力をおくる」を10回おして、ゲージを満タンにしよう'); gt.setAttribute('aria-live', 'polite'); g.appendChild(gt);
    g.appendChild(el('p', 'ytB-n', '※ゲージはこの画面の中だけのあそびです。本当に力になるのは、動画の再生とチャンネル登録です。'));
    inn.appendChild(g); sec.appendChild(inn);
    var x = el('button', 'ytB-x', '×'); x.type = 'button'; x.setAttribute('aria-label', 'この案内をかくす（30日間）');
    x.addEventListener('click', function () { try { localStorage.setItem(HIDE, String(Date.now())); } catch (er) {} sec.remove(); var t = document.querySelector('.ytp'); if (t) t.remove(); try { gtag('event', 'yt_promo_hide', { item_id: slug, pos: 'big' }); } catch (er) {} });
    sec.appendChild(x);
    // タイトルのすぐ下に出す（長澤の指示 12/18）。タイトルが無いページだけ、解説の前へ
    var hd = document.querySelector('.sim-head');
    var before = main.querySelector('article.article') || main.querySelector('nav.related');
    if (hd && hd.parentNode) hd.parentNode.insertBefore(sec, hd.nextSibling);
    else if (document.querySelector('section.hero')) main.insertBefore(sec, main.firstChild);   // トップページ：タイトルのすぐ下（mainの先頭）
    else if (before && before.parentNode) before.parentNode.insertBefore(sec, before); else main.appendChild(sec);

    /* 力のつぶ（Canvas）：ふちから「力をくれ！！！」の文字へ集まる。見えているときだけ動かす */
    var cx = cv.getContext && cv.getContext('2d'); if (!cx) return;
    var W = 0, H = 0, P = [], pow = 0, vis = false, raf = 0, tk = 0;
    var red = false; try { red = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (er) {}
    var COL = ['#ffd23f', '#ff7a3c', '#ff4d6d', '#9ad0ff'];
    function size() { var r = sec.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height; cv.width = Math.round(W * d); cv.height = Math.round(H * d); cx.setTransform(d, 0, 0, d, 0, 0); }
    function tgt() { var r = sec.getBoundingClientRect(), s = sh.getBoundingClientRect(); return { x: s.left - r.left + s.width / 2, y: s.top - r.top + s.height / 2 }; }
    function spawn(px, py, fast) {
      if (px == null) { var k = Math.floor(Math.random() * 4); px = k === 0 ? 0 : k === 1 ? W : Math.random() * W; py = k === 2 ? 0 : k === 3 ? H : Math.random() * H; }
      P.push({ x: px, y: py, vx: (Math.random() - .5) * (fast ? 6 : 1), vy: (Math.random() - .5) * (fast ? 6 : 1), s: fast ? 1.6 : .35 + Math.random() * .45, r: 1 + Math.random() * 2.2, c: COL[Math.floor(Math.random() * COL.length)] });
    }
    function draw() {
      cx.clearRect(0, 0, W, H);
      var t = tgt(), R = 90 + pow * 9 + Math.sin(tk / 40) * 10, gr = cx.createRadialGradient(t.x, t.y, 0, t.x, t.y, R);
      gr.addColorStop(0, 'rgba(255,140,60,' + (.30 + pow * .025) + ')'); gr.addColorStop(1, 'rgba(255,140,60,0)');
      cx.fillStyle = gr; cx.beginPath(); cx.arc(t.x, t.y, R, 0, 6.2832); cx.fill();
      for (var i = P.length - 1; i >= 0; i--) {
        var p = P[i], dx = t.x - p.x, dy = t.y - p.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
        p.vx = (p.vx + (dx / d * .09 - dy / d * .04) * p.s) * .975; p.vy = (p.vy + (dy / d * .09 + dx / d * .04) * p.s) * .975;
        p.x += p.vx; p.y += p.vy;
        cx.strokeStyle = p.c; cx.globalAlpha = Math.min(1, .25 + 90 / d); cx.lineWidth = p.r; cx.lineCap = 'round';
        cx.beginPath(); cx.moveTo(p.x - p.vx * 3, p.y - p.vy * 3); cx.lineTo(p.x, p.y); cx.stroke();
        if (d < 16) P.splice(i, 1);
      }
      cx.globalAlpha = 1;
    }
    function step() { raf = 0; if (!vis) return; tk++; var amb = (W < 500 ? 24 : 42) + pow * 3; if (P.length < amb && tk % 2 === 0) spawn(); draw(); raf = requestAnimationFrame(step); }
    function start() { if (red) { size(); draw(); return; } if (!raf && vis) raf = requestAnimationFrame(step); }
    size();
    if ('IntersectionObserver' in window) { new IntersectionObserver(function (en) { vis = en[0].isIntersecting; if (vis) { size(); start(); } }, { threshold: .05 }).observe(sec); } else { vis = true; start(); }
    window.addEventListener('resize', function () { size(); if (red) draw(); });
    pw.addEventListener('click', function () {
      if (pow < 10) pow++;
      gi.style.width = (pow * 10) + '%';
      var r = sec.getBoundingClientRect(), b = pw.getBoundingClientRect();
      if (!red) for (var i = 0; i < 18; i++) spawn(b.left - r.left + b.width / 2, b.top - r.top + b.height / 2, true);
      if (pow < 10) gt.textContent = 'あなたがおくった力：' + pow + ' / 10　もっと！もっと！';
      else { gt.textContent = '満タン！！ありがとう！ さいごのひと押しは、動画を見るか チャンネル登録でおねがいします 🙏'; sec.classList.add('ytB-full'); }
      if (pow === 1 || pow === 10) { try { gtag('event', 'yt_power', { item_id: slug, value: pow }); } catch (er) {} }
      if (red) draw();
    });
    try { window.__ytB = { pow: function () { return pow; }, n: function () { return P.length; }, picks: picks.map(function (e) { return e.v; }) }; } catch (er) {}
  }

  function run() {
    try {
      var head = document.querySelector('.sim-head');
      var isTop = !head && !!document.querySelector('section.hero') && /^\/(index\.html)?$/.test(location.pathname);
      if ((!head && !isTop) || document.querySelector('.ytp') || document.querySelector('.yt-video')) return;   // 動画をうめこんであるページには出さない
      var hid = 0; try { hid = parseInt(localStorage.getItem(HIDE), 10) || 0; } catch (e) {}
      if (hid && Date.now() - hid < DAYS * 864e5) return;
      var me = document.querySelector('script[src*="assets/share-counter.js"]');
      var base = me ? me.getAttribute('src').replace(/assets\/share-counter\.js.*$/, '') : '../../';
      var slug = isTop ? 'top' : (location.pathname.match(/\/sims\/([^\/]+)/) || [0, ''])[1], h = 0;
      for (var i = 0; i < slug.length; i++) h = (h * 31 + slug.charCodeAt(i)) >>> 0;
      var list = EP;
      if (document.querySelector('.breadcrumb a[href$="rika/"]')) list = EP.filter(function (e) { return !e.x; });   // 理科の授業向けページ
      if (!list.length) return;
      var ep = list[(h + Math.floor(Date.now() / 864e5)) % list.length];

      if (!document.getElementById('ytpCss')) {
        var st = document.createElement('style'); st.id = 'ytpCss';
        st.textContent =
          '.ytp{position:relative;display:flex;align-items:center;gap:12px;margin:14px 0 0;padding:8px 40px 8px 8px;border:1px solid var(--line,#e2ded4);border-radius:14px;background:#fff;text-decoration:none;color:var(--ink,#14181d);text-align:left;max-width:640px}' +
          '.ytp:hover{border-color:#e5484d;box-shadow:0 4px 14px rgba(0,0,0,.06)}' +
          '.ytp-th{position:relative;flex:0 0 auto;width:112px;aspect-ratio:16/9;border-radius:9px;overflow:hidden;background:#111}' +
          '.ytp-th img{width:100%;height:100%;object-fit:cover;display:block}' +
          '.ytp-th i{position:absolute;inset:0;margin:auto;width:30px;height:21px;border-radius:6px;background:#e5484d;display:flex;align-items:center;justify-content:center;animation:ytpP 1.8s ease-in-out infinite}' +
          '@keyframes ytpP{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}' +
          '@media(prefers-reduced-motion:reduce){.ytp-th i{animation:none}}' +
          '.ytp-th i::after{content:"";border-style:solid;border-width:5px 0 5px 9px;border-color:transparent transparent transparent #fff;margin-left:2px}' +
          '.ytp-th b{position:absolute;right:4px;bottom:4px;background:rgba(0,0,0,.78);color:#fff;font-size:10px;font-weight:700;line-height:1;padding:2px 4px;border-radius:4px}' +
          '.ytp-tx{min-width:0;flex:1 1 auto;line-height:1.45}' +
          '.ytp-k{display:block;font-size:11.5px;font-weight:800;color:#c4302b;letter-spacing:.02em}' +
          '.ytp-t{display:block;font-size:14px;font-weight:800;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}' +
          '.ytp-s{display:block;font-size:12px;color:var(--ink-2,#59616c);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
          '.ytp-x{position:absolute;top:2px;right:4px;width:30px;height:30px;border:0;background:none;color:var(--ink-3,#8b929c);font-size:18px;line-height:1;cursor:pointer;border-radius:50%}' +
          '.ytp-x:hover{background:rgba(0,0,0,.06);color:var(--ink,#14181d)}' +
          '@media(max-width:480px){.ytp{gap:10px}.ytp-th{width:92px}.ytp-t{font-size:13px}.ytp-s{display:none}}';
        document.head.appendChild(st);
      }

      var a = document.createElement('a');
      a.className = 'ytp'; a.href = base + 'douga/';
      a.setAttribute('aria-label', 'YouTubeの動画：' + ep.t);
      var th = document.createElement('span'); th.className = 'ytp-th';
      var im = document.createElement('img'); im.src = base + 'assets/yt/s/' + ep.v + '.jpg'; im.alt = ''; im.width = 240; im.height = 135; im.loading = 'lazy'; im.decoding = 'async';
      th.appendChild(im); th.appendChild(document.createElement('i'));
      var ln = document.createElement('b'); ln.textContent = ep.l; th.appendChild(ln);
      var tx = document.createElement('span'); tx.className = 'ytp-tx';
      var k = document.createElement('span'); k.className = 'ytp-k'; k.textContent = '📣 みんなの力でYouTubeを伸ばしたい！力をくれ！';
      var t = document.createElement('span'); t.className = 'ytp-t'; t.textContent = ep.t;
      var s = document.createElement('span'); s.className = 'ytp-s'; s.textContent = ep.s + '（3Dの動画・毎日19時に新作）';
      tx.appendChild(k); tx.appendChild(t); tx.appendChild(s);
      var x = document.createElement('button'); x.type = 'button'; x.className = 'ytp-x'; x.textContent = '×'; x.setAttribute('aria-label', 'この案内をかくす');
      x.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); try { localStorage.setItem(HIDE, String(Date.now())); } catch (er) {} a.remove(); var bb = document.querySelector('.ytB'); if (bb) bb.remove(); try { gtag('event', 'yt_promo_hide', { item_id: slug }); } catch (er) {} });
      a.addEventListener('click', function () { try { sessionStorage.setItem('simulab:ytfrom', slug); } catch (er) {} try { gtag('event', 'yt_promo_click', { item_id: slug, video_id: ep.v, transport_type: 'beacon' }); } catch (er) {} });
      a.appendChild(th); a.appendChild(tx); a.appendChild(x);
      // 小さい1行の案内は出さない（大きいバナーをタイトル下に出すので、二重になるため）
      big(base, list, slug, h);
    } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
