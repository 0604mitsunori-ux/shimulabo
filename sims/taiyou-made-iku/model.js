// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_taiyou_made_iku.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const AU = 149597870.7, RS = 695700, RE = 6378.1, S0 = 1361, SIG = 5.670374419e-8, GSUN = 274.0, G0 = 9.80665, MI = 1.609344;
  const TRIP = AU - RS, PK_KMH = 430000 * MI, PK_D = RS + 3.8e6 * MI, ANG_E = Math.asin(RS / AU);
  const VEH = {
    walk: { e: '🚶', n: '歩く', v: 4.8, flip: true, s: '時速4.8km', ss: '1分で80m歩く速さ' },
    bike: { e: '🚲', n: '自転車', v: 15, flip: true, s: '時速15km', ss: 'ふつうに走るときのめやす' },
    car: { e: '🚗', n: '車', v: 100, flip: true, s: '時速100km', ss: '高速道路の速さ' },
    shin: { e: '🚄', n: '新幹線', v: 320, flip: true, s: '時速320km', ss: '東北新幹線「はやぶさ」の最高速度' },
    plane: { e: '✈️', n: '旅客機', v: 916, flip: false, s: '時速916km', ss: 'ボーイング787の巡航速度' },
    probe: { e: '🛰️', n: '探査機', v: PK_KMH, flip: false, s: '時速約69万km', ss: 'パーカー・ソーラー・プローブの最高速度（秒速約192km）' },
    light: { e: '✨', n: '光', v: 299792.458 * 3600, flip: false, s: '秒速29万9792km', ss: '1秒で約30万km進む、宇宙でいちばん速い速さ' },
  };
  const VK = Object.keys(VEH);
  const WP = [
    { k: 'iss', km: 400, e: '🛰', bar: 'ISS', name: 'ISS（国際宇宙ステーション）の高さ', t: '国際宇宙ステーション（ISS）の高さ、約400kmです。ISSはこの高さで、地球のまわりを回っています。太陽までの道のりの、まだ入り口です。' },
    { k: 'moon', km: 384400, e: '🌙', bar: '月', name: '月のきょり', t: '月と同じきょり（約38万4400km）まで来ました。それでも、太陽までの道のりの約0.26%です。' },
    { k: 'venus', km: AU - 108.2e6, e: '🟡', bar: '金星の通り道', bs: '金星', name: '金星の通り道', t: '金星の通り道（太陽から約1億820万km）です。ここでは、光と熱の強さが地球の約1.9倍になります。' },
    { k: 'mercury', km: AU - 57.9e6, e: '🟤', bar: '水星の通り道', bs: '水星', name: '水星の通り道', t: '水星の通り道（太陽から約5790万km）です。光と熱は地球の約6.7倍。空の太陽は、地球から見るより約2.6倍大きく見えます。' },
    { k: 'parker', km: AU - PK_D, e: '🛰', bar: '探査機の最接近', bs: '最接近', name: '探査機がいちばん近づいた所', t: 'パーカー・ソーラー・プローブが2024年12月24日に通った場所（太陽の表面から約610万km）です。人がつくった物で、いちばん太陽に近づいた所です。' },
    { k: 'sun', km: TRIP, e: '☀️', bar: '太陽', name: '太陽の表面（光球）', t: '太陽の表面（光球）に着きました！ ここには地面はなく、とても熱いガスがうずまいています。③で、着いたらどうなるかを見てみましょう。' },
  ];
  const RATES = { hour: 1, day: 24, year: 365.25 * 24, century: 36525 * 24 };
  const RATE_T = { hour: '1時間', day: '1日', year: '1年', century: '100年' };
  const AUTO_SEC = 24, LMAX = Math.log10(1 + TRIP / 10);
  const DPRE = { earth: AU, venus: 108.2e6, mercury: 57.9e6, parker: PK_D, near: RS * 1.05 };
  const D_MIN = RS * 1.02, D_MAX = AU;

  const st = { v: 'shin', km: 0, run: false, rate: 'auto', hold: 0, passed: {}, log: {}, d: AU, w: 30, rateNow: 0, arrived: false };
  let T = 0, card = { until: -1, html: '' }, dirty = true;

  // ---------- 数字の書き方 ----------
  const loc = v => Math.round(v).toLocaleString('ja-JP');
  function fmtH(h) {
    const s = h * 3600;
    if (s <= 0) return '0秒';
    if (s < .1) return (s * 1000).toFixed(1) + 'ミリ秒';
    if (s < 60) return s < 10 ? s.toFixed(1) + '秒' : Math.round(s) + '秒';
    if (h < 1) return Math.floor(s / 60) + '分' + Math.round(s % 60) + '秒';
    if (h < 48) return Math.floor(h) + '時間' + Math.round(h % 1 * 60) + '分';
    const d = h / 24;
    if (d < 365.25) return d < 10 ? d.toFixed(1) + '日' : Math.round(d) + '日';
    const y = d / 365.25;
    if (y < 100) return y.toFixed(1) + '年';
    return loc(y) + '年';
  }
  function kmJ(km) {
    if (km < 1e4) return loc(km) + 'km';
    const man = Math.round(km / 1e4); if (man < 1e4) return loc(man) + '万km';
    const oku = Math.floor(man / 1e4), r = man % 1e4; return oku + '億' + (r ? r + '万' : '') + 'km';
  }
  const bai = v => v < 10 ? v.toFixed(1) + '倍' : v < 1000 ? Math.round(v) + '倍' : loc(v) + '倍';
  const angR = d => Math.asin(RS / d) / ANG_E;
  const flux = d => S0 * (AU / d) * (AU / d);
  const plateC = d => Math.pow(flux(d) / SIG, .25) - 273.15;
  const X = km => .5 * Math.log10(1 + km / 10) / LMAX + .5 * km / TRIP;      // 道のりのバーの位置（0〜1）
  function invX(p) { if (p <= 0) return 0; if (p >= 1) return TRIP; let lo = 0, hi = TRIP; for (let i = 0; i < 64; i++) { const m = (lo + hi) / 2; if (X(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; }
  const hoursAt = km => km / VEH[st.v].v;

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    return [w, h, d];
  }
  const rc = $('tyRoute'), rcx = rc.getContext('2d');
  const sk = $('tySky');
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function drawEmoji(c, e, x, y, size, flip) {
    c.save(); c.translate(x, y); if (flip) c.scale(-1, 1);
    c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore();
  }

  function rateText() { if (st.rate === 'auto' && !st.run) return 'おまかせ'; return st.rate === 'auto' ? '1秒で約' + fmtH(Math.max(st.rateNow, 1 / 3600)) : '1秒で' + RATE_T[st.rate]; }

  // ---------- 道のりのバー ----------
  const PAD = 18;
  function drawRoute() {
    const [w, h, d] = fit(rc), c = rcx; c.setTransform(d, 0, 0, d, 0, 0);
    c.fillStyle = '#0b1020'; c.fillRect(0, 0, w, h);
    const x0 = PAD, x1 = w - PAD, y = h * .5, px = km => x0 + (x1 - x0) * X(km);
    const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, '#3b82f6'); g.addColorStop(.7, '#f59e0b'); g.addColorStop(1, '#ef4444');
    c.strokeStyle = 'rgba(148,163,184,.35)'; c.lineWidth = 6; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    c.strokeStyle = g; c.beginPath(); c.moveTo(x0, y); c.lineTo(px(st.km), y); c.stroke();
    c.fillStyle = '#60a5fa'; c.beginPath(); c.arc(x0, y, 7, 0, 6.3); c.fill();
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle';
    const lab = [['地球', 0, 1, 'l']].concat(WP.map((p, i) => [w < 520 && p.bs ? p.bs : p.bar, p.km, i % 2 ? 1 : -1, p.k === 'sun' ? 'r' : p.k === 'parker' ? 'r' : 'c']));
    lab[0][2] = 1;
    for (const [t, km, side, al] of lab) {
      const xx = px(km), ok = km > 0 && st.km >= km;
      if (km > 0) { c.fillStyle = ok ? '#fde68a' : '#94a3b8'; c.beginPath(); c.arc(xx, y, ok ? 4.5 : 3.5, 0, 6.3); c.fill(); }
      c.fillStyle = ok || km === 0 ? '#fde68a' : '#cbd5e1';
      const tw = c.measureText(t).width; let tx = al === 'l' ? xx - 4 : al === 'r' ? xx - tw + 4 : xx - tw / 2; tx = clamp(tx, 3, w - tw - 3);
      c.textAlign = 'left'; c.fillText(t, tx, y + side * 27);
      c.strokeStyle = 'rgba(148,163,184,.4)'; c.lineWidth = 1; c.beginPath(); c.moveTo(xx, y + side * 8); c.lineTo(xx, y + side * 19); c.stroke();
    }
    drawEmoji(c, VEH[st.v].e, clamp(px(st.km), x0 + 6, x1), y - 1, 20, VEH[st.v].flip);
  }

  // ---------- 文字の更新 ----------
  function noteText() {
    if (st.arrived) return `☀ ${VEH[st.v].n}で太陽の表面に着きました。かかった時間は${fmtH(hoursAt(TRIP))}です。`;
    if (st.km === 0) return `👆「出発！」をおすと、${VEH[st.v].n}で太陽に向かいます。ずっと${VEH[st.v].s}で進むと、着くまで${fmtH(hoursAt(TRIP))}かかります。`;
    const last = WP.filter(p => st.km >= p.km).pop();
    return last ? `${last.e} ${last.name}を通りすぎました。` + (st.run ? '' : '（とまっています）') : '🚀 地球を出発しました。';
  }
  function ui() {
    if (!dirty) return; dirty = false;
    const V = VEH[st.v], dS = AU - st.km;
    document.querySelectorAll('#tyVeh button').forEach(b => b.classList.toggle('on', b.dataset.v === st.v));
    document.querySelectorAll('#tyRate button').forEach(b => b.classList.toggle('on', b.dataset.r === st.rate));
    $('tySp').textContent = V.s; $('tySpS').textContent = V.ss;
    $('tyEl').textContent = fmtH(hoursAt(st.km)); $('tyElS').textContent = `${kmJ(st.km)}進みました（${(st.km / TRIP * 100).toFixed(st.km / TRIP < .01 ? 3 : 1)}%）`;
    $('tyLeft').textContent = kmJ(TRIP - st.km); $('tyLeftS').textContent = '太陽の中心までは、これに約70万km（太陽の半径）をたした距離';
    $('tyTot').textContent = fmtH(hoursAt(TRIP)); $('tyTotS').textContent = '休まずに進んだ場合';
    $('tySz').textContent = bai(angR(dS));
    $('tyRt').textContent = rateText(); $('tyRtS').textContent = st.rate === 'auto' ? '近い所はゆっくり、遠い所は速く進めます' : '画面の1秒＝乗り物の中の' + RATE_T[st.rate];
    $('tyGo').textContent = st.arrived ? '🔁 もう一度' : st.run ? '⏸ 一時停止' : st.km > 0 ? '▶ つづける' : '🚀 出発！';
    $('tyLog').innerHTML = WP.map(p => `<li class="${st.km >= p.km ? 'ok' : ''}"><span>${st.km >= p.km ? '✅' : p.e} ${p.name}</span><span>${st.km >= p.km ? '' : 'あと '}${st.km >= p.km ? fmtH(hoursAt(p.km)) + 'で通過' : fmtH(hoursAt(p.km - st.km))}</span></li>`).join('');
    $('tyNote').textContent = noteText();
    // ②
    const d = st.d, ar = angR(d), fx = flux(d), t = plateC(d);
    $('tyDV').textContent = `${kmJ(d)}・表面まで ${kmJ(d - RS)}`;
    $('tyD').value = Math.round(Math.log(d / D_MIN) / Math.log(D_MAX / D_MIN) * 1000);
    $('tyAng').textContent = '地球から見た ' + bai(ar); $('tyAngS').textContent = `空にしめる角度（視直径）は約${(2 * Math.asin(RS / d) * 180 / Math.PI).toFixed(ar < 20 ? 2 : 0)}度（地球からは約0.53度）`;
    $('tyFx').textContent = '地球の ' + bai(fx / S0); $('tyFxS').textContent = `1平方メートルに約${loc(fx)}ワット`;
    $('tyPl').textContent = '約' + loc(t) + '℃'; $('tyPlS').textContent = `${loc(t + 273.15)}K。地球の位置では約${loc(plateC(AU))}℃`;
    $('tySkyNote').textContent = skyNote(d, t);
    document.querySelectorAll('#tyDP button').forEach(b => b.classList.toggle('on', Math.abs(DPRE[b.dataset.d] / d - 1) < .002));
    // ③
    $('tyWt').textContent = `体重${st.w}kgの人が太陽の表面で体重計にのると、約${loc(st.w * GSUN / G0)}kgをさします（地面がないので、本当はのれません）。`;
  }
  function skyNote(d, t) {
    if (d > 1.2e8) return '🌍 地球のあたりです。空の太陽は、手をのばした先の小指のつめで、かくれるくらいの大きさです。';
    if (d > 8e7) return '🟡 金星の通り道のあたり。太陽は地球から見るより少し大きく、光と熱も強くなっています。';
    if (d > 2e7) return '🟤 水星の通り道のあたり。黒い板は300℃をこえます。';
    if (d > 3e6) return '🛰 探査機がいちばん近づいたあたり。太陽が空の大きな部分をしめ、黒い板は1500℃をこえます。';
    return '☀ 表面のすぐそばです。太陽が空いっぱいに広がり、黒い板の温度は、太陽の表面の温度（約5500℃）に近づきます。';
  }

  // ---------- 動かす ----------
  function cardShow(p) {
    const extra = p.k === 'sun' ? `<br>${VEH[st.v].n}で、かかった時間：<b style="display:inline;font-size:inherit">${fmtH(hoursAt(TRIP))}</b>` : `<br>出発から ${fmtH(hoursAt(p.km))}`;
    $('tyCard').innerHTML = `<b>${p.e} ${p.name}</b>${p.t}${extra}`; card.until = T + (p.k === 'sun' ? 6 : 3.4);
  }
  function passCheck(silent) {
    for (const p of WP) {
      if (st.km >= p.km && !st.passed[p.k]) { st.passed[p.k] = true; if (!silent) { cardShow(p); if (st.rate === 'auto' && p.k !== 'sun') st.hold = 1.6; } }
      if (st.km < p.km) st.passed[p.k] = false;
    }
  }
  function sim(dt) {
    T += dt;
    if (st.run) {
      const k0 = st.km;
      if (st.rate === 'auto') { if (st.hold > 0) st.hold -= dt; else st.km = invX(X(st.km) + dt / AUTO_SEC); }
      else st.km += VEH[st.v].v * RATES[st.rate] * dt;
      if (st.km >= TRIP) { st.km = TRIP; st.run = false; st.arrived = true; }
      if (st.hold <= 0 && dt > 0) st.rateNow = (st.km - k0) / VEH[st.v].v / dt;
      passCheck(false); dirty = true;
    }
    if (card.until >= 0 && T > card.until) { card.until = -1; }
  }
  const onScreen = c => { const r = c.getBoundingClientRect(); return r.bottom > -40 && r.top < (window.innerHeight || 800) + 40; };
  function drawAll(force) {   // 大きな絵は 3D（view3d.js）
    if (force || onScreen(rc)) drawRoute();
    $('tyCard').classList.toggle('show', card.until >= 0);
    ui();
  }
  const frame = dt => { sim(dt); drawAll(false); };   // 3Dの1コマごとに呼ばれる

  // ---------- 操作 ----------
  function setV(k) { if (!VEH[k]) return; st.v = k; st.km = 0; st.run = false; st.arrived = false; st.hold = 0; passCheck(true); card.until = -1; dirty = true; }
  function go() {
    if (st.arrived || st.km >= TRIP) { st.km = 0; st.arrived = false; passCheck(true); }
    if (st.run) st.run = false; else { st.run = true; st.hold = 0; }
    dirty = true;
  }
  function back() { st.km = 0; st.run = false; st.arrived = false; st.hold = 0; passCheck(true); card.until = -1; dirty = true; }
  function setD(d) { st.d = clamp(d, D_MIN, D_MAX); dirty = true; }
  $('tyVeh').innerHTML = VK.map(k => `<button type="button" data-v="${k}"><span class="e">${VEH[k].e}</span>${VEH[k].n}</button>`).join('');
  $('tyVeh').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setV(b.dataset.v); });
  $('tyRate').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.rate = b.dataset.r; st.hold = 0; dirty = true; } });
  $('tyGo').addEventListener('click', go); $('tyBack').addEventListener('click', back);
  $('tyD').addEventListener('input', e => setD(D_MIN * Math.pow(D_MAX / D_MIN, +e.target.value / 1000)));
  $('tyDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setD(DPRE[b.dataset.d]); });
  $('tyW').addEventListener('input', e => { st.w = +e.target.value; dirty = true; });
  // 道のりのバーをなぞる
  function dragKind(canvas, onMove) {
    let p = null;
    canvas.addEventListener('pointerdown', e => { p = { id: e.pointerId, x: e.clientX, y: e.clientY, drag: e.pointerType === 'mouse', lx: e.clientX }; try { canvas.setPointerCapture(e.pointerId); } catch (er) {} if (p.drag) onMove(e, p, true); });
    canvas.addEventListener('pointermove', e => {
      if (!p || e.pointerId !== p.id) return;
      if (!p.drag && Math.abs(e.clientX - p.x) > 6 && Math.abs(e.clientX - p.x) >= Math.abs(e.clientY - p.y)) p.drag = true;
      if (p.drag) onMove(e, p, false);
    });
    const end = (e, cancel) => { if (!p || e.pointerId !== p.id) return; if (!p.drag && !cancel) onMove(e, p, true); p = null; };
    canvas.addEventListener('pointerup', e => end(e, false)); canvas.addEventListener('pointercancel', e => end(e, true));
  }
  dragKind(rc, e => { const r = rc.getBoundingClientRect(); st.km = invX(clamp((e.clientX - r.left - PAD) / (r.width - 2 * PAD), 0, 1)); st.run = false; st.arrived = st.km >= TRIP; passCheck(true); dirty = true; });
  dragKind(sk, (e, p, first) => { if (first && e.type === 'pointerup') return; const r = sk.getBoundingClientRect(); const dx = e.clientX - p.lx; p.lx = e.clientX; setD(st.d * Math.exp(-dx / r.width * 4.2)); });

  // ---------- シェア ----------
  function shareText() {
    const V = VEH[st.v];
    if (st.arrived) return `${V.e}${V.n}（${V.s}）で太陽まで行ってみたら、着くまで${fmtH(hoursAt(TRIP))}かかりました☀️ 太陽の表面は約5500℃、地面はないガスのかたまり！`;
    return `${V.e}${V.n}（${V.s}）で太陽の表面まで行くと、${fmtH(hoursAt(TRIP))}☀️ 太陽の中心から${kmJ(st.d)}の所では、光と熱が地球の${bai(flux(st.d) / S0)}、黒い板は約${loc(plateC(st.d))}℃に。`;
  }
  function flash(s) { $('tyCard').innerHTML = `<b>${s}</b>`; card.until = T + 2; }

  // ---------- はじめる ----------
  passCheck(true); drawAll(true);
  const setKm = km => { st.km = clamp(km, 0, TRIP); st.run = false; st.arrived = st.km >= TRIP; passCheck(true); dirty = true; }, touch = () => { dirty = true; }, cardOff = () => { card.until = -1; $('tyCard').classList.remove('show'); };
  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ st, K: { AU, RS, RE, S0, GSUN, G0, TRIP, PK_D }, VEH, VK, WP, X, invX, angR, flux, plateC, fmtH, kmJ, bai, loc, hoursAt, rateText, get cardOn() { return card.until >= 0; }, frame, drawAll, setKm, setD, touch, cardOff, passCheck, shareText }));
  window.__t = {
    step(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) sim(sec / n); dirty = true; drawAll(true); },
    set(o) {
      if (o.v != null) setV(o.v);
      if (o.rate != null && (o.rate === 'auto' || RATES[o.rate])) { st.rate = o.rate; st.hold = 0; }
      if (o.km != null) { st.km = clamp(+o.km, 0, TRIP); st.arrived = st.km >= TRIP; passCheck(true); }
      if (o.go === true) { st.km = 0; st.arrived = false; passCheck(true); st.run = true; st.hold = 0; }
      if (o.run != null) st.run = !!o.run && !st.arrived;
      if (o.back === true) back();
      if (o.d != null) setD(+o.d);
      if (o.dPreset != null && DPRE[o.dPreset]) setD(DPRE[o.dPreset]);
      if (o.w != null) st.w = clamp(Math.round(+o.w), 15, 80), $('tyW').value = st.w;
      dirty = true; drawAll(true);
    },
    get s() {
      const dS = AU - st.km;
      return { T, v: st.v, speedKmh: VEH[st.v].v, km: st.km, kmLeft: TRIP - st.km, frac: st.km / TRIP, hours: hoursAt(st.km), totalHours: hoursAt(TRIP), totalText: fmtH(hoursAt(TRIP)),
        run: st.run, arrived: st.arrived, rate: st.rate, rateNowH: st.rateNow, passed: Object.keys(st.passed).filter(k => st.passed[k]), sizeRatio: angR(dS), card: card.until >= 0 ? $('tyCard').textContent : '',
        d: st.d, angRatio: angR(st.d), fluxWm2: flux(st.d), fluxRatio: flux(st.d) / S0, plateC: plateC(st.d), w: st.w, scaleKg: st.w * GSUN / G0, share: shareText() };
    },
  };
})();
