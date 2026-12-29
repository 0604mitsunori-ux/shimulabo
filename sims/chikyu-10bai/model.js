// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_chikyu_10bai.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

  // ---------- 定数（出どころは記事の「参考にした資料」：NASA Planetary / Earth Fact Sheet） ----------
  const DE = 12756, RM = 6371.0, ME = 5.9722e24, MJ = 1898e24, GE = 9.820, VE = 11.186, RHO = 5513, HE = 8.5, EYE = .0015, KMIN = .1, KMAX = 10;
  const BODY = {
    moon: { n: '月', e: '🌙', d: 3475, g: 1.6, v: 2.4 }, mercury: { n: '水星', e: '⚪', d: 4879, g: 3.7, v: 4.3 },
    mars: { n: '火星', e: '🔴', d: 6792, g: 3.7, v: 5.0 }, venus: { n: '金星', e: '🟡', d: 12104, g: 8.9, v: 10.4 },
    earth: { n: '地球', e: '🌍', d: 12756, g: 9.8, v: 11.2 }, neptune: { n: '海王星', e: '🔵', d: 49528, g: 11.0, v: 23.5 },
    uranus: { n: '天王星', e: '🔵', d: 51118, g: 8.7, v: 21.3 }, saturn: { n: '土星', e: '🪐', d: 120536, g: 9.0, v: 35.5 },
    jupiter: { n: '木星', e: '🟠', d: 142984, g: 23.1, v: 59.5 },
  };
  const MILES = ['moon', 'mercury', 'mars', 'venus', 'earth', 'neptune', 'uranus', 'saturn'];
  const MILE_TXT = { moon: '🌙 月と同じくらいの大きさ！', mercury: '⚪ 水星と同じくらいの大きさ！', mars: '🔴 火星と同じくらいの大きさ！', venus: '🟡 金星と同じくらいの大きさ！',
    earth: '🌍 いまの地球の大きさ', neptune: '🔵 海王星と同じくらいの大きさ！', uranus: '🔵 天王星と同じくらいの大きさ！', saturn: '🪐 土星の大きさをこえた！' };

  const st = { k: 1, mode: 'A', jump: .30, ball: 20, w: 30, paused: false, tour: false, tourT: 0 };
  const an = { kd: 1, kc: 1, mix: 0, T: 0, shake: 0, kPrev: 1 };
  let dirty = true;

  // ---------- 計算 ----------
  function calcMix(k, m) {
    const lk = Math.log(k), gR = Math.exp(lerp(lk, -2 * lk, m)), mR = Math.exp(lerp(3 * lk, 0, m));
    const R = RM * k, g = GE * gR, vEsc = VE * Math.sqrt(mR / k);
    const jump = st.jump / gR, v0 = Math.sqrt(st.ball * GE), esc = vEsc <= VE * (1 + 1e-9);
    let near = 'earth', best = 1e9; for (const key in BODY) { const dd = Math.abs(Math.log(DE * k / BODY[key].d)); if (dd < best) { best = dd; near = key; } }
    return { k, diameterKm: DE * k, radiusKm: R, massRatio: mR, massKg: ME * mR, massJupiter: ME * mR / MJ, densityKgM3: RHO * mR / (k * k * k),
      gravity: g, gravityRatio: gR, weightEarthKg: st.w, weightKg: st.w * gR, jumpEarthM: st.jump, jumpM: jump, jumpAirSec: 2 * Math.sqrt(2 * jump / g),
      ballEarthM: st.ball, ballM: st.ball / gR, ballAirSec: Math.SQRT2 * v0 / g, escapeKms: vEsc, escapeRatio: vEsc / VE,
      horizonKm: Math.sqrt(2 * R * EYE + EYE * EYE), scaleHeightKm: HE / gR, rocketKms: VE, rocketEscapes: esc,
      rocketMaxKm: esc ? null : R * VE * VE / (vEsc * vEsc - VE * VE), nearest: BODY[near].n, nearestRatio: DE * k / BODY[near].d };
  }
  function calc(k, mode) { const c = calcMix(clamp(+k || 1, .01, 100), mode === 'B' ? 1 : 0); c.mode = mode === 'B' ? 'B' : 'A'; return c; }

  // ---------- 数字の書き方 ----------
  const nf = (v, dg) => v.toLocaleString('ja-JP', { minimumFractionDigits: 0, maximumFractionDigits: dg || 0 });
  function fm(m) { if (m < 1) return nf(m * 100, m < .1 ? 1 : 0) + 'cm'; if (m < 1000) return nf(m, m < 10 ? 1 : 0) + 'm'; return nf(m / 1000, m < 1e4 ? 1 : 0) + 'km'; }
  function fkm(km) { if (km < 1) return nf(km * 1000) + 'm'; if (km < 10) return nf(km, 1) + 'km'; return nf(km) + 'km'; }
  function bai(v) { if (v >= 100) return nf(v) + '倍'; if (v >= 10) return nf(v, 1) + '倍'; if (v >= .995) return nf(v, 2) + '倍'; const iv = 1 / v; return nf(iv, iv < 10 ? 1 : 0) + '分の1'; }
  function fsec(s) { if (s < 1) return nf(s, 2) + '秒'; if (s < 60) return nf(s, 1) + '秒'; return Math.floor(s / 60) + '分' + Math.round(s % 60) + '秒'; }
  const kTxt = k => nf(k, k < 1 ? 2 : 1) + '倍';
  const k2v = k => Math.round(Math.log(k / KMIN) / Math.log(KMAX / KMIN) * 1000), v2k = v => KMIN * Math.pow(KMAX / KMIN, v / 1000);

  const LINE = ['moon', 'mars', 'earth0', 'saturn', 'jupiter', 'now'];
  // ---------- ② ジャンプ・犬・木 ----------
  const jp = { t: 0, vh: 7.5, landed: false, ev: 0 };
  function jumpDur(c) { return clamp(c.jumpAirSec, .9, 3.2); }
  // いまのジャンプの高さと姿勢（0=立つ 1=しゃがむ 2=空中）
  function jumpNow(cm) {
    const apex = cm.jumpM, D = jumpDur(cm), t = jp.t % (.35 + D + .35 + .45), land = jp.ev; jp.ev = 0; let y = 0, pose = 0;
    if (t < .35) pose = 1; else if (t < .35 + D) { y = apex * (1 - Math.pow(2 * (t - .35) / D - 1, 2)); pose = 2; } else pose = t < .35 + D + .2 ? 1 : 0;
    return { y, pose, apex, land };
  }
  const tagJ = cm => { const r = cm.jumpAirSec; return r > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(r)}）` : r < .9 / 1.15 ? `🐢 スロー（本当は${fsec(r)}）` : ''; };
  const tagB = cm => { const r = cm.ballAirSec; return r > 3.2 * 1.15 ? `⏩ 早送り（本当は${fsec(r)}）` : r < 1 / 1.15 ? `🐢 スロー（本当は${fsec(r)}）` : ''; };
  function stepJump(dt, cm) {
    const D = jumpDur(cm), t = jp.t % (.35 + D + .35 + .45); jp.vh = lerp(jp.vh, Math.max(7.5, cm.jumpM * 1.22 + 2.5), 1 - Math.exp(-dt * 3));
    if (t >= .35 && t < .35 + D) jp.landed = false; else if (t >= .35 + D && !jp.landed) { jp.landed = true; jp.ev = 1; if (cm.gravityRatio > 2.5 && g.on === 'jump') an.shake = Math.max(an.shake, .25); }
  }

  // ---------- ② ボール ----------
  const bp = { t: 0, vw: 28, landed: false, ev: 0 };
  // s：-1=投げる前 0〜1=とんでいる 1=落ちた
  function ballNow(cm) { const D = clamp(cm.ballAirSec, 1, 3.2), t = bp.t % (.45 + D + 1.2), land = bp.ev; bp.ev = 0; return { R: cm.ballM, s: t < .45 ? -1 : t < .45 + D ? (t - .45) / D : 1, land }; }
  function stepBall(dt, cm) {
    const D = clamp(cm.ballAirSec, 1, 3.2), t = bp.t % (.45 + D + 1.2); bp.vw = lerp(bp.vw, Math.max(8, cm.ballM * 1.2, st.ball * 1.12), 1 - Math.exp(-dt * 3));
    if (t >= .45 && t < .45 + D) bp.landed = false; else if (t >= .45 + D && !bp.landed) { bp.landed = true; bp.ev = 1; }
  }

  // ---------- ③ 体重計 ----------
  const sp = { y: 0, v: 0 };
  function stepScale(dt, cm) { const target = clamp(Math.log10(cm.gravityRatio) * 3, -3, 6); if (!st.paused) { const a = (target - sp.y) * 120 - sp.v * 9; sp.v += a * dt; sp.y += sp.v * dt; } }
  // スロット（体重計の数字）
  const SLOT = $('ckSlot'); let slotStr = '';
  (function buildSlot() {
    let html = '';
    for (let i = 0; i < 5; i++) { if (i === 4) html += '<span class="c dot">.</span>'; html += `<span class="c"><span class="s" data-i="${i}">${['&nbsp;', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(v => `<span>${v}</span>`).join('')}</span></span>`; }
    SLOT.innerHTML = html + '<span class="u">kg</span>';
  })();
  function setSlot(v) {
    const s = (Math.round(v * 10) / 10).toFixed(1), [ip, dp] = s.split('.'); const pad = ip.padStart(4, ' ');
    const str = pad + dp; if (str === slotStr) return; slotStr = str;
    SLOT.querySelectorAll('.s').forEach((el, i) => { const ch = str[i], idx = ch === ' ' ? 0 : +ch + 1; el.style.transitionDelay = (i * .07) + 's'; el.style.transform = `translateY(${-idx * 1.1}em)`; el.parentNode.classList.toggle('off', ch === ' '); });
    SLOT.setAttribute('aria-label', s + 'kg');
  }

  // ---------- ④ ロケット ----------
  const rk = { t: 0, sig: '', top: 3, landed: false };
  function rocketPhase(cm) {
    const esc = cm.rocketEscapes, amax = esc ? 0 : cm.rocketMaxKm / cm.radiusKm;
    const UP = 2.8, HOLD = .5, DOWN = 2.6, REST = 1.4;
    const t = rk.t; let a = 0, ph = 'pad';
    if (esc) { if (t < .4) ph = 'pad'; else if (t < .4 + 3.4) { const u = (t - .4) / 3.4; a = 3.4 * u * u; ph = 'up'; } else { a = 9; ph = 'gone'; } }
    else { if (t < .4) ph = 'pad'; else if (t < .4 + UP) { const u = (t - .4) / UP; a = amax * (1 - (1 - u) * (1 - u)); ph = 'up'; } else if (t < .4 + UP + HOLD) { a = amax; ph = 'top'; } else if (t < .4 + UP + HOLD + DOWN) { const u = (t - .4 - UP - HOLD) / DOWN; a = amax * (1 - u * u * (3 - 2 * u)); ph = 'down'; } else { a = 0; ph = 'back'; } }
    const len = esc ? .4 + 3.4 + 1.8 : .4 + UP + HOLD + DOWN + REST;
    return { a, ph, amax, len, esc };
  }
  function stepRocket(dt, cm) {
    const sig = cm.escapeKms.toFixed(3); if (sig !== rk.sig) { rk.sig = sig; rk.t = 0; rk.landed = false; }
    const P = rocketPhase(cm); if (rk.t > P.len) { rk.t = 0; rk.landed = false; }
    const topT = P.esc ? 3.2 : P.amax * 1.35; rk.top = lerp(rk.top, topT, 1 - Math.exp(-dt * 4)); if (Math.abs(rk.top / topT - 1) > 3) rk.top = topT;
  }

  // ---------- 文字の更新 ----------
  const CMPB = ['moon', 'mars', 'saturn', 'jupiter'];
  function noteText(c, mode) {
    const k = c.k;
    if (Math.abs(k - 1) < .005) return '🌍 いまの地球です。スライダーを右へ動かすと大きく、左へ動かすと小さくなります。A と B をくらべてみましょう。';
    if (mode === 'A') return k > 1
      ? `🪨 同じ岩のまま${kTxt(k)}になると、重さは${bai(c.massRatio)}、表面の重力は${bai(c.gravityRatio)}。体がとても重く感じて、ジャンプは${fm(c.jumpM)}しか上がれません。宇宙へ飛び出すには秒速${nf(c.escapeKms, 1)}kmが必要です。`
      : `🪨 同じ岩のまま${kTxt(k)}になると、重さは${bai(c.massRatio)}、重力も${bai(c.gravityRatio)}に。体がかるく、ジャンプで${fm(c.jumpM)}も上がれます。そのかわり、空気が宇宙へにげやすくなります。`;
    return k > 1
      ? `🎈 重さはそのままで${kTxt(k)}にふくらむと、中身がスカスカになり、表面の重力は${bai(c.gravityRatio)}。ジャンプで${fm(c.jumpM)}も上がれます。空気も宇宙へにげやすくなります。`
      : `🎈 重さはそのままで${kTxt(k)}にちぢむと、中身がぎゅっとつまり、表面の重力は${bai(c.gravityRatio)}。体がとても重く感じます。`;
  }
  function ui() {
    const cm = calcMix(an.kd, an.mix), ct = calc(st.k, st.mode);
    $('ckKv').textContent = kTxt(an.kd);
    $('ckD').textContent = fkm(cm.diameterKm); $('ckDs').textContent = `いまの地球の${kTxt(an.kd)}・${cm.nearest}${Math.abs(Math.log(cm.nearestRatio)) < .06 ? 'と同じくらい' : 'に近い'}`;
    $('ckM').textContent = 'いまの地球の' + bai(cm.massRatio); $('ckMs').textContent = `木星の${cm.massJupiter >= .1 ? nf(cm.massJupiter, 2) + '倍' : bai(cm.massJupiter)}`;
    $('ckG').textContent = nf(cm.gravity, cm.gravity < 1 ? 3 : cm.gravity < 10 ? 2 : 1) + 'm/s²'; $('ckGs').textContent = 'いまの地球の' + bai(cm.gravityRatio);
    $('ckR').textContent = nf(cm.densityKgM3, cm.densityKgM3 < 10 ? 2 : 0) + 'kg/m³'; $('ckRs').textContent = an.mix < .5 ? '同じ岩なので、いまの地球と同じ' : `いまの地球の${bai(cm.densityKgM3 / RHO)}`;
    $('ckNote').textContent = noteText(cm, st.mode);
    $('ckJv').textContent = fm(st.jump); $('ckBv').textContent = fm(st.ball); $('ckWv').textContent = st.w + 'kg';
    $('ckJ').textContent = fm(cm.jumpM); $('ckJs').textContent = `地球では${fm(st.jump)}`;
    $('ckJt').textContent = fsec(cm.jumpAirSec); $('ckJts').textContent = `地球では${fsec(2 * Math.sqrt(2 * st.jump / GE))}`;
    $('ckB').textContent = fm(cm.ballM); $('ckBs').textContent = `地球では${fm(st.ball)}`;
    $('ckBt').textContent = fsec(cm.ballAirSec); $('ckBts').textContent = '同じ速さ・同じ角度（45度）で投げたとき';
    setSlot(ct.weightKg);
    $('ckCmp').innerHTML = CMPB.map(k => `<div>${BODY[k].e} ${BODY[k].n}なら<b>${nf(st.w * BODY[k].g / 9.8, 1)}kg</b></div>`).join('');
    $('ckWnote').textContent = `⚖ 地球で${st.w}kgの人は、ここでは体重計が約${nf(ct.weightKg, 1)}kgをさします。体の重さ（質量）は${st.w}kgのまま。体重計は「星に引っぱられる力」をはかっているので、数字が変わります。（月・火星・土星・木星は NASA の資料の重力で計算）`;
    $('ckV').textContent = `秒速${nf(cm.escapeKms, 1)}km`; $('ckVs').textContent = `いまの地球は秒速${nf(VE, 1)}km`;
    $('ckRk').textContent = ct.rocketEscapes ? '🌌 飛び出せる' : '↩ もどってくる'; $('ckRks').textContent = ct.rocketEscapes ? (Math.abs(st.k - 1) < .005 ? 'ちょうど、ぎりぎり' : '必要な速さより速い') : `高さ約${fkm(ct.rocketMaxKm)}まで上がって落ちてくる`;
    $('ckAe').textContent = bai(cm.escapeRatio);
    $('ckH').textContent = '約' + fkm(cm.horizonKm); $('ckHs').textContent = `いまの地球なら約${fkm(Math.sqrt(2 * RM * EYE))}`;
    $('ckA').textContent = '約' + fkm(cm.scaleHeightKm); $('ckAs').textContent = 'この高さ上がるごとに、空気のこさが約0.37倍に（いまの地球は8.5km）';
    document.querySelectorAll('#ckMode button').forEach(b => b.classList.toggle('on', b.dataset.m === st.mode));
    document.querySelectorAll('#ckPre button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.k / st.k - 1) < .01));
    $('ckPlay').textContent = st.paused ? '▶ 再生' : '⏸ 一時停止';
    $('ckTour').textContent = st.tour ? '⏹ ツアーをとめる' : '🎬 0.1倍→10倍 ツアー';
    if (document.activeElement !== $('ckK')) $('ckK').value = k2v(st.k);
  }

  // ---------- トースト ----------
  let toastUntil = -1;
  function toast(s, sec) { $('ckToast').textContent = s; toastUntil = an.T + (sec || 2.2); $('ckToast').classList.add('show'); }

  // ---------- 動かす ----------
  function setK(k, fromTour) { st.k = clamp(k, KMIN, KMAX); if (!fromTour) st.tour = false; dirty = true; }
  function sim(dt) {
    if (st.paused) return;
    an.T += dt; jp.t += dt; bp.t += dt; rk.t += dt;
    if (st.tour) { st.tourT += dt; const u = clamp(st.tourT / 16, 0, 1); setK(KMIN * Math.pow(KMAX / KMIN, ease(u)), true); if (u >= 1) { st.tour = false; dirty = true; } }
    const kOld = an.kd;
    const mOld = an.mix;
    an.kd = Math.exp(lerp(Math.log(an.kd), Math.log(st.k), 1 - Math.exp(-dt * 5)));
    an.kc = Math.exp(lerp(Math.log(an.kc), Math.log(an.kd), 1 - Math.exp(-dt * 1.6)));
    an.mix = lerp(an.mix, st.mode === 'B' ? 1 : 0, 1 - Math.exp(-dt * 4)); if (Math.abs(an.mix - (st.mode === 'B' ? 1 : 0)) < 1e-3) an.mix = st.mode === 'B' ? 1 : 0;
    if (Math.abs(Math.log(an.kd / st.k)) < 1e-4) an.kd = st.k;
    // 惑星の大きさを通りすぎたとき
    let hit = null;
    for (const m of MILES) { const r = BODY[m].d / DE; if ((kOld - r) * (an.kd - r) < 0 || (an.kd === r && kOld !== r)) hit = m; }
    if (an.kd >= KMAX - 1e-6 && kOld < KMAX - 1e-6) hit = 'max';
    if (hit) {
      toast(hit === 'max' ? '🪐 10倍！ 土星より大きく、木星（地球の約11.2倍）まで あと少し' : MILE_TXT[hit]);
      g.onHit?.(hit);
      an.shake = Math.max(an.shake, .45);
    }
    an.shake = Math.max(0, an.shake - dt * 1.8);
    if (toastUntil >= 0 && an.T > toastUntil) { toastUntil = -1; $('ckToast').classList.remove('show'); }
    if (an.kd !== kOld || an.mix !== mOld) dirty = true;
  }
  let lastDt = 1 / 60, tPrev = performance.now(), ext = -1e9;
  function drawAll() {
    const dt = st.paused ? 0 : lastDt, cm = calcMix(an.kd, an.mix); stepJump(dt, cm); stepBall(dt, cm); stepScale(dt, cm); stepRocket(dt, cm);
    if (dirty) { ui(); dirty = false; }
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が数字だけを進める
  const frame = dt => { ext = performance.now(); lastDt = dt; sim(dt); drawAll(); };
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; if (now - ext > 250) { lastDt = dt; sim(dt); drawAll(); } requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  $('ckK').addEventListener('input', e => setK(v2k(+e.target.value)));
  $('ckMode').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.dataset.m === st.mode) return; st.mode = b.dataset.m; an.shake = .35; toast(st.mode === 'A' ? '🪨 A：同じ岩のまま大きくなる' : '🎈 B：重さはそのままでふくらむ', 1.8); dirty = true; });
  $('ckPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setK(+b.dataset.k); });
  $('ckTour').addEventListener('click', () => { if (st.tour) { st.tour = false; } else { st.tour = true; st.tourT = 0; st.paused = false; st.k = KMIN; } dirty = true; });
  $('ckPlay').addEventListener('click', () => { st.paused = !st.paused; tPrev = performance.now(); dirty = true; });
  $('ckJin').addEventListener('input', e => { st.jump = +e.target.value / 100; dirty = true; });
  $('ckBin').addEventListener('input', e => { st.ball = +e.target.value; dirty = true; });
  $('ckWin').addEventListener('input', e => { st.w = +e.target.value; dirty = true; });
  const bar = $('ckBar'), barHome = bar.parentNode, barNext = bar.nextSibling;
  $('ckFs').addEventListener('click', () => {
    const el = $('ckStage');
    if (document.fullscreenElement) document.exitFullscreen && document.exitFullscreen();
    else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
    else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  });
  document.addEventListener('fullscreenchange', () => {
    const fs = !!document.fullscreenElement; $('ckFs').textContent = fs ? '✕ もどる' : '⛶ 全画面';
    if (fs) $('ckStage').insertBefore(bar, $('ckStage').firstChild); else barHome.insertBefore(bar, barNext);
  });
  function setTop() { const hd = document.querySelector('.site-header'); document.documentElement.style.setProperty('--ck-top', ((hd ? hd.offsetHeight : 56) + 6) + 'px'); }
  setTop(); window.addEventListener('resize', setTop);

  // ---------- シェア ----------
  function shareText() {
    const c = calc(st.k, st.mode);
    return `🌍地球が${kTxt(st.k)}の大きさになったら（${st.mode === 'A' ? '同じ岩のまま' : '重さはそのまま'}）→ 重力は${bai(c.gravityRatio)}、体重${st.w}kgの人は体重計で${nf(c.weightKg, 1)}kg、ジャンプ${fm(st.jump)}は${fm(c.jumpM)}に！ ロケットは${c.rocketEscapes ? '宇宙へ飛び出せる' : 'もどってくる'}🚀`;
  }

  // ---------- はじめる ----------
  ui(); drawAll(true);
  requestAnimationFrame(loop);
  Object.assign(g, { st, an, jp, bp, sp, rk, BODY, LINE, DE, RM, VE, HE, RHO, EYE, calc, calcMix, now: () => calcMix(an.kd, an.mix), rocketPhase, jumpNow, ballNow, tagJ, tagB, nf, fm, fkm, bai, fsec, kTxt, setK, frame, toast, shareText, touch: () => { dirty = true; } });
  window.__t = {
    step(sec) { const p = st.paused; st.paused = false; const n = Math.max(1, Math.round(sec * 60)); for (let i = 0; i < n; i++) { lastDt = sec / n; sim(sec / n); } st.paused = p; lastDt = 1 / 60; dirty = true; drawAll(true); },
    set(o) {
      o = o || {};
      if (o.mode != null && (o.mode === 'A' || o.mode === 'B')) st.mode = o.mode;
      if (o.k != null) setK(+o.k);
      if (o.jumpCm != null) { st.jump = clamp(Math.round(+o.jumpCm), 10, 60) / 100; $('ckJin').value = st.jump * 100; }
      if (o.ballM != null) { st.ball = clamp(Math.round(+o.ballM), 5, 50); $('ckBin').value = st.ball; }
      if (o.w != null) { st.w = clamp(Math.round(+o.w), 15, 80); $('ckWin').value = st.w; }
      if (o.paused != null) st.paused = !!o.paused;
      if (o.tour === true) { st.tour = true; st.tourT = 0; st.k = KMIN; } else if (o.tour === false) st.tour = false;
      if (o.snap !== false) { an.kd = st.k; an.kc = st.k; an.mix = st.mode === 'B' ? 1 : 0; g.onSnap?.(); }
      dirty = true; drawAll(true);
    },
    get s() {
      return { k: st.k, mode: st.mode, kShown: an.kd, camera: an.kc, mix: an.mix, paused: st.paused, tour: st.tour, T: an.T, jumpCm: st.jump * 100, ballM: st.ball, w: st.w,
        slot: slotStr, toast: toastUntil >= 0 ? $('ckToast').textContent : '', rocketPhase: rocketPhase(calcMix(an.kd, an.mix)).ph, particles: 0, calc: calc(st.k, st.mode), share: shareText() };
    },
    calc,
  };
})();
