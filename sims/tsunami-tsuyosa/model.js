// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_tsunami_tsuyosa.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const G = 9.80665, P = {"rho": 1025.0, "cd": 1.2, "bw": 0.35, "ht": 1.6, "m": 50.0, "mu": 0.5, "fd": 0.15, "carH": 0.5, "h1": 1.0, "h2": 2.0}, DV = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0];
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const fmt = (v, d) => v.toLocaleString('ja-JP', { maximumFractionDigits: d == null ? 0 : d, minimumFractionDigits: d == null ? 0 : d });
  const hTxt = h => h < 1 ? Math.round(h * 100) + 'cm' : (Math.round(h * 10) / 10) + 'm';
  const kgTxt = k => k >= 1000 ? '約' + fmt(k / 1000, 1) + 'トン' : '約' + fmt(k, k < 10 ? 1 : 0) + 'kg';

  // ---------- 計算（Python 側と同じ式） ----------
  function calc(h, v) {
    const hs = Math.min(h, P.ht), F = 0.5 * P.rho * P.cd * P.bw * hs * v * v;
    const W = P.m * G, B = P.rho * G * (P.m / 1000) * Math.min(h / P.ht, 1), N = Math.max(W - B, 0);
    let r = 0;
    if (h > 0) r = N > 0 ? Math.max(F / (P.mu * N), F * hs / 2 / (N * P.fd)) : Infinity;
    const ps = r >= 1 ? 2 : (r >= 0.5 ? 1 : 0), house = h >= P.h2 ? 2 : (h >= P.h1 ? 1 : 0), car = h >= P.carH;
    return {
      depth: h, speed: v, force: F, kgf: F / G, buoyancy: B, ratio: r, person: ps, personStands: r < 1,
      personState: ['立っていられる', 'ふんばらないと立っていられない', '立っていられない'][ps],
      carFloats: car, house, houseState: h <= 0 ? '浸水なし' : ['浸水', '部分破壊', '全面破壊'][house],
      rcState: h <= 4 ? '持ちこたえる' : '表では4〜8mのあいだまで「持ちこたえる」', wallPerM: P.rho * h * v * v,
      stage: (r >= 0.5) + (r >= 1) + car + (house >= 1) + (house >= 2)
    };
  }
  const vLong = h => Math.sqrt(G * h);
  function escapeCalc(o) {
    const need = o.delay + o.dist / o.walk / 60, margin = o.arrive - need;
    return { needMin: need, walkMin: o.dist / o.walk / 60, marginMin: margin, ok: margin >= 0, reachedM: clamp((o.arrive - o.delay) * 60 * o.walk, 0, o.dist) };
  }

  // ---------- 状態 ----------
  const st = { hi: 10, h: DV[10], v: 2.2, auto: true, calm: !!(MQ && MQ.matches), run: false, t: 0, xf: -9, steadyT: 0,
    cmpX: 10, Tw: 8, Tt: 20, ct: 0, dest: 'hill', d1: 900, d2: 250, walk: 0.76, delay: 5, arrive: 25, et: 0, eRun: false, eDone: true };
  const WORLD = { person: 2.5, car0: 4.5, carL: 4, house: 10, houseW: 7, rc: 20, rcW: 11, rcH: 15, hill: 34 };
  let car, hs, debris, streaks, cam = { w: 20, xl: -2 }, seed = 1;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  function reset() {
    st.t = 0; st.xf = -6; st.steadyT = 0;
    car = { x: WORLD.car0, y: 0, rot: 0, fl: false };
    hs = { dmg: 0, k1: 0, k2: 0 };
    debris = []; streaks = [];
    for (let i = 0; i < 70; i++) streaks.push({ x: -9 + rnd() * 60, f: 0.08 + rnd() * 0.84, l: 0.5 + rnd() * 1.4, s: 0.7 + rnd() * 0.5 });
  }
  const Lf = () => Math.max(1.2, st.h * 1.8);
  const dep = x => st.h * clamp((st.xf - x) / Lf(), 0, 1);
  const tsc = () => Math.max(1, 2.5 / Math.max(st.v, 0.05));
  function spawn(x, n, big) {
    for (let i = 0; i < n; i++) debris.push({ x: x + rnd() * 5, w: big ? 0.9 + rnd() * 1.6 : 0.5 + rnd() * 0.9, t: 0.08 + rnd() * 0.12, rot: (rnd() - 0.5) * 0.6, vr: (rnd() - 0.5) * 0.8, ph: rnd() * 6.28, s: 0.55 + rnd() * 0.35, col: ['#92400e', '#a16207', '#78350f', '#b45309'][i % 4], stuck: 0, lane: rnd() });
  }
  function step(dt) {
    if (st.h <= 0) { st.xf = -9; return; }
    const k = tsc();
    st.t += dt; st.xf += st.v * k * dt;
    if (st.xf > 60) st.steadyT += dt;
    // 車
    const dc = dep(car.x + 2);
    if (dc >= P.carH) {
      car.fl = true;
      const lim = (hs.dmg < 2 ? WORLD.house : WORLD.rc) - WORLD.carL - 0.15;
      car.x = Math.min(lim, car.x + Math.min(st.v, 4) * 0.45 * k * dt);
      car.y = lerp(car.y, Math.max(0, dc - 0.45), Math.min(1, dt * 3));
      car.rot = Math.sin(st.t * 2.1) * 0.06 + (car.x < lim ? 0.05 : 0.1);
    }
    // 木造の家
    const dh = dep(WORLD.house);
    const tg = dh >= P.h2 ? 2 : (dh >= P.h1 ? 1 : 0);
    if (tg > hs.dmg) { if (hs.dmg < 1) spawn(WORLD.house + 0.5, 5, false); if (tg === 2) spawn(WORLD.house, 12, true); hs.dmg = tg; }
    if (hs.dmg >= 1) hs.k1 = Math.min(1, hs.k1 + dt * 1.4);
    if (hs.dmg >= 2) hs.k2 = Math.min(1, hs.k2 + dt * 0.75);
    // がれき
    if (!st.calm && debris.length < 7 && st.xf > 2 && rnd() < dt * 0.5) { debris.push({ x: cam.xl - 1, w: 0.5 + rnd() * 1, t: 0.08 + rnd() * 0.1, rot: 0, vr: (rnd() - 0.5) * 0.6, ph: rnd() * 6.28, s: 0.6 + rnd() * 0.3, col: '#92400e', stuck: 0, lane: rnd() }); }
    let pile = 0;
    for (const d of debris) {
      if (d.stuck) { pile++; continue; }
      if (dep(d.x) > 0.12) { d.x += st.v * d.s * k * dt; d.rot += d.vr * dt; }
      if (d.lane < 0.45 && d.x + d.w >= WORLD.rc - 0.1 && d.x < WORLD.rc && pile < 7) { d.stuck = 1; d.x = WORLD.rc - d.w - 0.1 - (pile % 3) * 0.25; pile++; }
    }
    debris = debris.filter(d => d.x < 62);
    for (const s of streaks) { s.x += st.v * s.s * k * dt; if (s.x > Math.min(st.xf, cam.xl + cam.w + 2)) s.x = cam.xl - 2 - rnd() * 3; }
  }

  // ---------- 見えるはば（がれきの計算でも使う。元のページの絵の決まりのまま） ----------
  function drawTown() {
    const tw = st.h <= 1 ? 20 : Math.min(56, 20 + (st.h - 1) * 9), a = st.calm ? 1 : 0.06;
    cam.w = lerp(cam.w, tw, a); if (Math.abs(cam.w - tw) < 0.02) cam.w = tw;
    cam.xl = -2 - (cam.w - 20) / 36 * 6;
  }

  // ---------- ② ふつうの波と津波 ----------
  let cmpFlood = 0, cmpLastT = 0;
  function cmpStep(dt) {
    st.ct += dt * st.cmpX;
    const eta = Math.sin(2 * Math.PI * st.ct / (st.Tt * 60));
    const ov = eta - 0.6;
    if (ov > 0) cmpFlood = Math.min(140, cmpFlood + Math.sqrt(G * ov) * dt * st.cmpX);
    else cmpFlood = Math.max(0, cmpFlood - 1.2 * dt * st.cmpX);
  }
  const drawCmp = () => {}, drawEsc = () => {};
  function cmpDom() {
    const Lw = G * st.Tw * st.Tw / (2 * Math.PI), Lt = st.Tt * 60 * Math.sqrt(G * 100) / 1000;
    $('tsTwV').textContent = st.Tw + '秒'; $('tsTtV').textContent = st.Tt + '分';
    $('kL').textContent = `約${fmt(Lw)}m ／ 約${fmt(Lt)}km`; $('kLs').textContent = `ふつうの波 ／ 津波（約${fmt(Lt * 1000 / Lw)}倍）`;
    $('kP').textContent = `${fmt(st.Tw / 2, 1)}秒 ／ ${fmt(st.Tt / 2, 1)}分`; $('kPs').textContent = `ふつうの波 ／ 津波（${fmt(st.Tt * 60 / st.Tw)}倍）`;
    [...$('tsSp').querySelectorAll('button[data-x]')].forEach(b => b.classList.toggle('on', +b.dataset.x === st.cmpX));
  }
  let lastKN = '';
  function cmpCount() { const a = Math.floor(st.ct / st.Tw + 0.75), b = Math.floor(st.ct / (st.Tt * 60) + 0.75), k = a + '/' + b; if (k !== lastKN) { lastKN = k; $('kN').textContent = `${fmt(a)}回 ／ ${fmt(b)}回`; $('kNs').textContent = 'ふつうの波 ／ 津波'; } }

  // ---------- ③ 逃げる ----------
  const escNow = () => { const dist = st.dest === 'hill' ? st.d1 : st.d2; return { dist, walk: st.walk, delay: st.delay, arrive: st.arrive }; };
  function escEnd() { const o = escNow(), r = escapeCalc(o); return Math.max(o.arrive, r.ok ? r.needMin : 0) + 1.5; }
  function escDom() {
    $('eD1V').textContent = fmt(st.d1) + 'm'; $('eD2V').textContent = fmt(st.d2) + 'm'; $('eWV').textContent = `秒速${fmt(st.walk, 2)}m（時速${fmt(st.walk * 3.6, 1)}km）`;
    $('eDlV').textContent = st.delay + '分後'; $('eAV').textContent = st.arrive + '分後';
    const r1 = escapeCalc({ dist: st.d1, walk: st.walk, delay: st.delay, arrive: st.arrive }), r2 = escapeCalc({ dist: st.d2, walk: st.walk, delay: st.delay, arrive: st.arrive });
    const line = r => `歩く時間 ${fmt(r.walkMin, 1)}分 → 地震の${fmt(r.needMin, 1)}分後に着く。<b style="color:${r.ok ? '#047857' : '#be123c'}">${r.ok ? `間に合う（よゆう${fmt(r.marginMin, 1)}分）` : `間に合わない（${fmt(-r.marginMin, 1)}分おそい）`}</b>`;
    $('eR1').innerHTML = line(r1); $('eR2').innerHTML = line(r2);
    const r = st.dest === 'hill' ? r1 : r2, nm = st.dest === 'hill' ? '高台' : '津波避難ビル', el = $('eRes'); el.classList.toggle('ng', !r.ok);
    let tip = '';
    if (!r.ok) { if (st.dest === 'hill' && r2.ok) tip = '近くの津波避難ビルなら間に合います。「遠く」より「高く」。'; else if (st.delay > 0 && escapeCalc({ dist: st.dest === 'hill' ? st.d1 : st.d2, walk: st.walk, delay: 0, arrive: st.arrive }).ok) tip = 'ゆれがおさまってすぐ出発すれば間に合います。「ゆれたらすぐ高い所へ」。'; else tip = 'もっと近くに、高い所や津波避難ビルがないか、ハザードマップでさがしておきましょう。'; }
    else if (r.marginMin < 5) tip = 'よゆうは少しだけ。津波は予想より早く来ることもあります。出発をもっと早く。'; else tip = '間に合っても、津波は何回も来ます。警報・注意報が解除されるまで、もどりません。';
    el.innerHTML = (r.ok ? `✓ ${nm}に、津波がとどく${fmt(r.marginMin, 1)}分前に着けます。` : `⚠ ${nm}まで、あと${fmt(st.dest === 'hill' ? st.d1 - r.reachedM : st.d2 - r.reachedM)}mの所で津波がとどきます。`) + `<small>${tip}</small>`;
    [...$('tsDest').querySelectorAll('button[data-d]')].forEach(b => b.classList.toggle('on', b.dataset.d === st.dest));
    [...$('eWP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.w - st.walk) < 0.005));
    [...$('eDP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.m === st.delay));
  }
  function escPlay() { st.et = 0; st.eRun = true; st.eDone = false; if (st.calm) { st.et = escEnd(); st.eRun = false; st.eDone = true; } }
  function escChanged() { escDom(); st.eRun = false; st.et = escEnd(); st.eDone = true; }

  // ---------- ① の表示 ----------
  const STG = [
    ['人：ふんばらないと立っていられない', 'このページのモデル（設定）。気象庁は「0.2〜0.3mでも危険」と説明', c => c.ratio >= 0.5],
    ['人：立っていられない', '水が押す力が、足でふんばれる力をこえる（設定）', c => c.ratio >= 1],
    ['車が流されるほどの力になる', '深さ50cm〜（内閣府 広報誌「ぼうさい」）', c => c.carFloats],
    ['木造の家が部分的にこわれはじめる', '深さ1m〜（気象庁「津波波高と被害程度」）', c => c.house >= 1],
    ['木造の家が全面的にこわれる', '深さ2m〜（気象庁 同上）', c => c.house >= 2],
  ];
  function dom() {
    const c = calc(st.h, st.v);
    $('tsHV').textContent = st.h <= 0 ? '0（津波なし）' : hTxt(st.h) + (st.h < 1 ? `（${fmt(st.h, 2)}m）` : '');
    $('tsVV').textContent = `秒速${fmt(st.v, 1)}m（時速${fmt(st.v * 3.6)}km）`;
    $('tsH').value = st.hi; $('tsV').value = st.v; $('tsAuto').checked = st.auto; $('tsCalm').checked = st.calm;
    [...$('tsHP').querySelectorAll('button')].forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.h - st.h) < 1e-6));
    const set = (id, cls) => { $(id).className = cls; };
    $('rP').textContent = st.h <= 0 ? '―' : c.personState; $('rPs').textContent = st.h <= 0 ? '' : (st.h >= P.ht ? '水の深さが身長をこえる' : `ふんばれる力の${c.ratio > 9.9 ? '10倍以上' : fmt(c.ratio * 100) + '%'}（設定）`); set('cP', c.person === 2 ? 'lv2' : c.person === 1 ? 'lv1' : '');
    $('rC').textContent = st.h <= 0 ? '―' : c.carFloats ? '流される' : '流されるほどではない'; $('rCs').textContent = '50cmで車が流されるほどの力（内閣府）'; set('cC', c.carFloats ? 'lv2' : '');
    $('rH').textContent = st.h <= 0 ? '―' : c.houseState; $('rHs').textContent = '1mで部分破壊・2mで全面破壊（気象庁）'; set('cH', c.house === 2 ? 'lv2' : c.house === 1 ? 'lv1' : '');
    $('rB').textContent = st.h <= 0 ? '―' : (st.h <= 4 ? '持ちこたえる' : '表からは決められない'); $('rBs').textContent = st.h <= 4 ? '気象庁の表のとおり' : '「持ちこたえる」は4〜8mのあいだまで（気象庁の表）。絵ではたおれません'; set('cB', st.h > 4 ? 'lv1' : '');
    // 力
    $('fKg').textContent = st.h <= 0 ? '0' : `${kgTxt(c.kgf)}分（${fmt(c.force)}N）`;
    const pos = k => clamp(Math.log10(Math.max(k, 1)) / 4, 0, 1) * 100;
    $('fBar').style.left = pos(c.kgf) + '%';
    const limKg = c.ratio > 0 && isFinite(c.ratio) ? c.kgf / c.ratio : 0; $('fLim').style.left = `calc(${pos(limKg)}% - 1px)`; $('fLim').style.display = limKg >= 1 ? '' : 'none';
    $('fTxt').innerHTML = st.h <= 0 ? '深さを上げると、水が押す力が出ます。' : `深さ${hTxt(st.h)}・秒速${fmt(st.v, 1)}mの流れは、人の体を<b>${kgTxt(c.kgf)}の物で横から押し続ける</b>のと同じ力です。${limKg >= 0.05 ? `黒い線は、この深さで人がふんばれる力（${kgTxt(limKg)}分・設定）。` : 'この深さでは体が浮いてしまい、足でふんばることができません。'}はば1mのかべが流れを受け止めると、${kgTxt(c.wallPerM / G)}分の力になります（計算値）。`;
    $('fEq').textContent = st.h <= 0 ? 'F = 1/2 × ρ × Cd × A × v²' : `F = 1/2 × ${fmt(P.rho)} × ${P.cd} ×（${P.bw} × ${fmt(Math.min(st.h, P.ht), 2)}）× ${fmt(st.v, 1)}² = ${fmt(c.force)}N ≒ ${fmt(c.kgf, c.kgf < 10 ? 1 : 0)}kg分`;
    $('tsStages').innerHTML = STG.map((s, i) => `<li class="${s[2](c) ? 'on' : ''}"><i>${i + 1}</i><span>${s[0]}<small>${s[1]}</small></span></li>`).join('');
    let n;
    if (st.h <= 0) n = '深さのスライダーを動かすと、津波が流れこみます。';
    else if (c.house === 2) n = `深さ${hTxt(st.h)}：木造の家が全面的にこわれる深さです。${st.h > 3 ? '大津波警報（3mをこえる）で想定される「木造の家が全壊・流失」にあたります。' : ''}がんじょうで高い建物の上か、高台にいなければ助かりません。`;
    else if (c.house === 1) n = `深さ${hTxt(st.h)}：木造の家が部分的にこわれはじめます。内閣府の被害想定は、1mで「津波に巻きこまれた人のすべてが亡くなる」と仮定しています。`;
    else if (c.carFloats) n = `深さ${hTxt(st.h)}：ひざくらいの深さでも、車が流されるほどの力があります。車で逃げていても安全ではありません。`;
    else if (c.person >= 1) n = `深さ${hTxt(st.h)}：ひざ下ほどの深さでも、流れが速いと${c.person === 2 ? '立っていられません' : 'ふんばらないと立っていられません'}。気象庁は「0.2〜0.3mほどの津波でも、たいへん危険」と説明しています。`;
    else n = `深さ${hTxt(st.h)}：このモデルでは立っていられますが、安全という意味ではありません。本当の津波では、足もとが見えず、漂流物も流れてきます。`;
    if (!st.auto) n += '（流れの速さは自分で決めた値です）';
    $('tsNote').textContent = n;
    $('tsEnd').innerHTML = '<b>まとめ</b>：津波は「高い波」ではなく、<b>おし寄せ続ける流れ</b>です。ひざ下の深さでも人は流され、50cmで車が、2mで木造の家が流されます。津波を見てからでは間に合いません。<b>ゆれたらすぐ、遠くより高い所へ</b>。';
  }
  let rsT = 0;
  function changed(now) {
    g.onReset?.();
    if (st.auto) st.v = clamp(Math.round(vLong(st.h) * 10) / 10, 0.2, 12);
    dom(); reset();
    if (st.calm) { st.xf = 999; st.run = false; settle(); } else { st.run = true; }
  }
  function settle() { st.xf = 999; for (let i = 0; i < 60; i++) step(0.1); st.xf = 999; }
  function setH(h) { let bi = 0; DV.forEach((d, i) => { if (Math.abs(d - h) < Math.abs(DV[bi] - h)) bi = i; }); st.hi = bi; st.h = DV[bi]; changed(); }

  // ---------- ループ ----------
  const VIS = { town: true, sea: true, run: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.dataset.m] = e.isIntersecting), { rootMargin: '80px' }); document.querySelectorAll('.cx-slot').forEach(e => io.observe(e)); }
  let last = performance.now(), ext3 = -1e9;
  function simTick(dt) {
    if (VIS.town || g.all) { if (st.run && !st.calm) step(dt); drawTown(); }
    if (VIS.sea || g.all) { if (!st.calm || st.cmpPlay) cmpStep(dt); cmpCount(); }
    if (VIS.run || g.all) { if (st.eRun) { st.et += dt * escEnd() / 8; if (st.et >= escEnd()) { st.et = escEnd(); st.eRun = false; st.eDone = true; } } }
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(now) { const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now; if (now - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  $('tsH').addEventListener('input', e => { st.hi = +e.target.value; st.h = DV[st.hi]; changed(); });
  $('tsHP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setH(+b.dataset.h); });
  $('tsV').addEventListener('input', e => { st.auto = false; st.v = +e.target.value; changed(); });
  $('tsAuto').addEventListener('change', e => { st.auto = e.target.checked; changed(); });
  $('tsCalm').addEventListener('change', e => { st.calm = e.target.checked; changed(); });
  $('tsPlay').addEventListener('click', () => { reset(); if (st.calm) settle(); else st.run = true; });
  $('tsTw').addEventListener('input', e => { st.Tw = +e.target.value; cmpDom(); });
  $('tsTt').addEventListener('input', e => { st.Tt = +e.target.value; cmpDom(); });
  $('tsSp').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'tsCmpRe') { st.ct = 0; cmpFlood = 0; } else { st.cmpX = +b.dataset.x; st.cmpPlay = true; } cmpDom(); });
  $('tsDest').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'tsEscPlay') { escPlay(); return; } st.dest = b.dataset.d; escDom(); escPlay(); });
  $('eD1').addEventListener('input', e => { st.d1 = +e.target.value; escChanged(); });
  $('eD2').addEventListener('input', e => { st.d2 = +e.target.value; escChanged(); });
  $('eW').addEventListener('input', e => { st.walk = +e.target.value; escChanged(); });
  $('eDl').addEventListener('input', e => { st.delay = +e.target.value; escChanged(); });
  $('eA').addEventListener('input', e => { st.arrive = +e.target.value; escChanged(); });
  $('eWP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.walk = +b.dataset.w; $('eW').value = st.walk; escDom(); escPlay(); } });
  $('eDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.delay = +b.dataset.m; $('eDl').value = st.delay; escDom(); escPlay(); } });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; changed(); } });

  // ---------- シェア ----------
  function shareText() {
    const c = calc(st.h, st.v);
    if (st.h <= 0) return '🌊 津波は深さ50cmでも、なぜ人や車を流す？ 深さと流れの速さを変えて、町に津波を流してたしかめよう。';
    return `🌊 津波の深さ${hTxt(st.h)}・秒速${fmt(st.v, 1)}mの流れ → 人は「${c.personState}」（${kgTxt(c.kgf)}分の力）、車は${c.carFloats ? '流される' : 'まだ流されない'}、木造の家は${c.houseState}。ゆれたらすぐ、遠くより高い所へ。`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  if (st.calm) st.cmpX = 1;
  reset(); changed(); cmpDom(); escDom(); st.et = escEnd();
  requestAnimationFrame(loop);
  // 3Dの画面へわたす物。計算は、上のプログラムのまま
  const sl = () => { for (const [i, k] of [['tsTw', 'Tw'], ['tsTt', 'Tt'], ['eD1', 'd1'], ['eD2', 'd2'], ['eW', 'walk'], ['eDl', 'delay'], ['eA', 'arrive']]) $(i).value = st[k]; };
  Object.assign(g, { st, cam, WORLD, P, G9: G, calc, escapeCalc, vLong, dep, Lf, tsc, fmt, hTxt, kgTxt, escNow, escEnd, escPlay, setH, frame, shareText,
    town(h, sec) { st.auto = true; st.calm = false; setH(h); for (let i = 0; i < Math.round((sec || 0) / .05); i++) { step(.05); drawTown(); } },
    sea(o) { Object.assign(st, o); if (o.t != null) { const k = st.cmpX; st.ct = 0; cmpFlood = 0; st.cmpX = 1; for (let i = 0; i < o.t * 2; i++) cmpStep(.5); st.cmpX = k; } st.cmpPlay = true; sl(); cmpDom(); cmpCount(); },
    run(o) { Object.assign(st, o); sl(); escDom(); escPlay(); },
    save() { return { st: { ...st }, car: { ...car }, hs: { ...hs }, db: debris.map(d => ({ ...d })), sk: streaks.map(d => ({ ...d })), cam: { ...cam }, fl: cmpFlood, seed }; },
    back(s) { for (const k in st) if (!(k in s.st)) delete st[k]; Object.assign(st, s.st); car = s.car; hs = s.hs; debris = s.db; streaks = s.sk; Object.assign(cam, s.cam); cmpFlood = s.fl; seed = s.seed; sl(); dom(); cmpDom(); lastKN = ''; cmpCount(); escDom(); } });
  Object.defineProperties(g, { car: { get: () => car }, hs: { get: () => hs }, debris: { get: () => debris }, flood: { get: () => cmpFlood } });
  window.__t = {
    calc, escapeCalc, vLong, DV, P,
    set(o) {
      o = o || {};
      if (o.calm != null) st.calm = !!o.calm;
      if (o.speed != null) { st.auto = false; st.v = clamp(+o.speed, 0.2, 12); } else if (o.auto != null) st.auto = !!o.auto; else if (o.depth != null) st.auto = true;
      if (o.depth != null) { let bi = 0; DV.forEach((d, i) => { if (Math.abs(d - o.depth) < Math.abs(DV[bi] - o.depth)) bi = i; }); st.hi = bi; st.h = DV[bi]; }
      changed(); if (o.settle) { st.run = false; settle(); }
      return calc(st.h, st.v);
    },
    snap(sec, tms) { reset(); const n = Math.round((sec == null ? 30 : +sec) / 0.05); for (let i = 0; i < n; i++) step(0.05); st.run = false; const c0 = st.calm; st.calm = true; drawTown(0); st.calm = c0; drawTown(tms || 1234); drawCmp(0); drawEsc(); return { xf: st.xf, carX: car.x, houseDmg: hs.dmg, camW: cam.w }; },
    run(sec) { reset(); const n = Math.round((sec == null ? 30 : +sec) / 0.05); for (let i = 0; i < n; i++) step(0.05); st.run = false; return { xf: st.xf, carX: car.x, carFloat: car.fl, houseDmg: hs.dmg, debris: debris.length }; },
    escape(o) {
      o = o || {};
      if (o.dest) st.dest = o.dest === 'bldg' ? 'bldg' : 'hill';
      if (o.dist != null) { if (st.dest === 'hill') st.d1 = +o.dist; else st.d2 = +o.dist; }
      if (o.walk != null) st.walk = +o.walk; if (o.delay != null) st.delay = +o.delay; if (o.arrive != null) st.arrive = +o.arrive;
      $('eD1').value = st.d1; $('eD2').value = st.d2; $('eW').value = st.walk; $('eDl').value = st.delay; $('eA').value = st.arrive; escChanged();
      return escapeCalc(escNow());
    },
    cmp(o) { o = o || {}; if (o.Tw) st.Tw = +o.Tw; if (o.Tt) st.Tt = +o.Tt; if (o.x) st.cmpX = +o.x; if (o.t != null) { st.ct = 0; cmpFlood = 0; const n = Math.round(+o.t / 0.5); const keep = st.cmpX; st.cmpX = 1; for (let i = 0; i < n; i++) cmpStep(0.5); st.cmpX = keep; } cmpDom(); return { t: st.ct, flood: cmpFlood, eta: Math.sin(2 * Math.PI * st.ct / (st.Tt * 60)) }; },
    get s() { return { depth: st.h, speed: st.v, auto: st.auto, calm: st.calm, run: st.run, xf: st.xf, car: { ...car }, house: { ...hs }, debris: debris.length, cam: { ...cam }, dest: st.dest, d1: st.d1, d2: st.d2, walk: st.walk, delay: st.delay, arrive: st.arrive, et: st.et, share: shareText(), res: calc(st.h, st.v) }; },
  };
})();
