// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_kaji_moehirogari.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R = Math.random;


  // ---------- 火と煙のモデル（部屋ごとに「上の熱い煙の層」と「下の空気」に分けるゾーンモデル） ----------
  const G = 9.8, TA = 293, RHO = 1.2, CP = 1.05;
  const HC = 2.4, HD = 2.0, WD = 0.8, F2 = 2.6, HT = 5.0;            // 天井高・ドアの高さ・ドアのはば・2階の床の高さ・階段室の高さ（m・設定）
  const WINW = 1.65, WINH = 1.1, WINTOP = 1.9;                        // 窓（設定）
  const LEAK = 0.02;                                                  // しめたドアのすきま＝開いたドアの2%（設定）
  const VENT_D = WD * HD * Math.sqrt(HD), VENT_W = WINW * WINH * Math.sqrt(WINH), VENT_MIN = 0.25 * VENT_D;
  const TG = [600, 300, 150, 75], TGN = ['ゆっくり', 'ふつう', '速い', 'とても速い'];   // 1,055kWになるまでの秒数（NFPA 92B・Klote 1997）
  const KRC = 0.18, HK_MIN = 0.0107;                                  // 石こうボードの kρc と、熱がしみ通ったあとの値（NBSIR 83-2712）
  const T_FO = 600;                                                   // フラッシュオーバーのめやす：上の層が600℃（NIST）
  const HRRPUA = 500, O2_HI = 16, O2_LO = 12;                         // 設定
  const DET = 0.10, WAKE_Z = 0.8, CRAWL = 0.5, EXT_GO = 20, ESC_WAIT = 5, ESC_T = 25, SPREAD_T = 30, T_END = 600;   // 設定
  const ORIGINS = {
    konro: { n: 'こんろ', room: 'K', base: 0.9, shift: 1, t0: 0, x: 0.9 },
    stove: { n: 'ストーブ', room: 'L', base: 0.35, shift: 0, t0: 0, x: 6.03 },
    outlet: { n: 'コンセント', room: 'L', base: 0.25, shift: 0, t0: 40, x: 7.9 },
    tabako: { n: 'たばこ', room: 'L', base: 0.45, shift: 0, t0: 150, x: 5.3 },
  };
  const ZONES = { K: { n: '台所', A: 9.72, P: 12.6, f: 0, H: HC }, L: { n: '居間', A: 12.96, P: 15.0, f: 0, H: HC }, H: { n: '階段・2階ろうか', A: 4.84, P: 8.8, f: 0, H: HT }, B: { n: '寝室', A: 12.96, P: 15.0, f: F2, H: HC } };
  const DOORS = [{ a: 'K', b: 'L', top: HD }, { a: 'L', b: 'H', top: HD }, { a: 'B', b: 'H', top: F2 + HD }];
  const o2f = y => Math.max(0, Math.min(1, (y - O2_LO) / (O2_HI - O2_LO)));

  function makeFire(cfg0) {
    const cfg = { origin: cfg0.origin, door: !!cfg0.door, window: !!cfg0.window, alarm: !!cfg0.alarm, fuel: cfg0.fuel | 0 };
    const og = ORIGINS[cfg.origin] || ORIGINS.stove;
    const S = { t: 0, cfg, og, z: {}, fires: {}, ev: { arrive: {}, alarmAt: null, alarmRoom: null, noticeAt: null, flameCeilAt: null, flashAt: null, flash2At: null, stairSmokeAt: null, stairBlockedAt: null, extAt: null, escStart: null, escapedAt: null, shelterAt: null, weakAt: null }, ext: false, hrr: 0, peak: 0 };
    for (const k in ZONES) S.z[k] = { M: 0, T: TA, o2: 20.9, burn: 0 };
    for (const d of DOORS) { d.m = 0; d.src = d.a; }
    const cls = Math.max(0, Math.min(3, cfg.fuel + og.shift));
    S.cls = cls;
    S.fires[og.room] = { t0: og.t0, tg: TG[cls], base: og.base, Q: 0, Qd: 0, flame: 0, fo: null, f: 1 };
    const zAbs = k => { const Z = ZONES[k], s = S.z[k]; return Z.f + Z.H - (s.M * s.T / 353) / Z.A; };
    const depth = k => (S.z[k].M * S.z[k].T / 353) / ZONES[k].A;
    const clear = k => k === 'H' ? Math.max(0, Math.min(HC, zAbs('H') - F2)) : Math.max(0, ZONES[k].H - depth(k));
    const doorOpen = d => !cfg.door;
    function vents(k) {      // 部屋 k の開口の A√H の合計（開いている分）
      let v = 0;
      for (const d of DOORS) if (d.a === k || d.b === k) v += VENT_D * (doorOpen(d) ? 1 : LEAK);
      if (cfg.window && k === og.room) v += VENT_W;
      return v;
    }
    function step(dt) {
      const t = S.t; let total = 0;
      // 1) 火（部屋ごと）
      for (const k in S.fires) {
        const F = S.fires[k], Z = ZONES[k], s = S.z[k], tf = t - F.t0;
        let Qd;
        if (S.ext) { Qd = F.Q * Math.exp(-dt / 1.5); if (Qd < 0.5) Qd = 0; }
        else if (tf < 0) Qd = 3;                                        // くすぶり（設定：3kW）
        else { Qd = Math.max(3, 1055 * (tf / F.tg) * (tf / F.tg)); if (F.fo != null) Qd += (t - F.fo) / 15 * 4000; }
        const v = vents(k), Qs = 1500 * v, Mroom = RHO * Z.A * Z.H;
        let Q;
        if (S.ext) Q = Qd;
        else if (Qd > Qs) { const E = (Qd - Qs) * o2f(s.o2); Q = Qs + E; s.o2 = Math.max(0, s.o2 - 20.9 * E / 3000 / Mroom * dt); }
        else { Q = Qd; s.o2 = Math.min(20.9, s.o2 + (20.9 - s.o2) * ((Qs - Qd) / 3000) / Mroom * dt); }
        F.Qd = Qd; F.Q = Q; F.f = Qd > 0 ? Q / Qd : 1; total += Q;
        if (!S.ext && F.fo == null && tf > 0 && F.f < 0.5 && S.ev.weakAt == null && k === og.room) S.ev.weakAt = t;
        // 炎の高さ（Heskestad の式）
        const D = Math.sqrt(4 * Q / (Math.PI * HRRPUA));
        F.flame = Q > 5 ? Math.max(0.08, 0.235 * Math.pow(Q, 0.4) - 1.02 * D) : (Q > 0.5 ? 0.05 : 0);
        if (k === og.room && !S.ext && S.ev.flameCeilAt == null && F.base + F.flame >= HC) S.ev.flameCeilAt = t;
        // 上の層の温度（McCaffrey・Quintiere・Harkleroad の式）
        const hk = Math.max(Math.sqrt(KRC / Math.max(tf, 10)), HK_MIN), AT = 2 * Z.A + Z.P * Z.H;
        const dT = Math.min(980, 6.85 * Math.cbrt(Q * Q / (Math.max(v, VENT_MIN) * hk * AT)));
        s.T += (TA + dT - s.T) * Math.min(1, dt / 8);
        // 煙のわき出し（プルームがまきこむ空気：NFPA 92B の式）
        const zc = Math.max(0.1, zAbs(k) - Z.f - F.base), Qc = 0.7 * Q;
        if (Q > 0.5) s.M += (0.071 * Math.cbrt(Qc) * Math.pow(zc, 5 / 3) + 0.0018 * Qc) * dt;
        if (F.fo == null && !S.ext && s.T - 273 >= T_FO) { F.fo = t; if (k === og.room) S.ev.flashAt = t; else if (S.ev.flash2At == null) S.ev.flash2At = t; }
        s.burn = Math.max(s.burn, F.fo != null ? 1 : Math.min(0.95, Q / 1500));
      }
      S.hrr = total; S.peak = Math.max(S.peak, total);
      // 2) フラッシュオーバーした部屋から、開いたドアごしにとなりへ燃えうつる
      for (const d of DOORS) {
        if (!doorOpen(d)) continue;
        for (const [a, b] of [[d.a, d.b], [d.b, d.a]]) {
          const F = S.fires[a];
          if (F && F.fo != null && !S.fires[b] && b !== 'H' && t - F.fo >= SPREAD_T && !S.ext) S.fires[b] = { t0: t, tg: TG[3], base: 0.3, Q: 0, Qd: 0, flame: 0, fo: null, f: 1 };
        }
      }
      // 3) ドアの上の方から、となりへ流れる煙
      for (const d of DOORS) {
        d.m = 0;
        const da = Math.max(0, d.top - zAbs(d.a)), db = Math.max(0, d.top - zAbs(d.b));
        if (da === db) continue;
        const src = da > db ? d.a : d.b, dst = da > db ? d.b : d.a, dd = Math.abs(da - db), s = S.z[src], r = S.z[dst];
        if (s.T <= TA + 0.5) continue;
        let m = (2 / 3) * 0.7 * WD * (353 / s.T) * Math.sqrt(2 * G * (s.T - TA) / TA) * Math.pow(dd, 1.5) * (doorOpen(d) ? 1 : LEAK) * dt;
        m = Math.min(m, s.M * 0.5, (353 / s.T) * ZONES[src].A * dd * 0.5);
        if (m <= 0) continue;
        s.M -= m; d.m = m / dt; d.src = src;
        if (!S.fires[dst]) r.T = (r.M * r.T + m * s.T) / (r.M + m);
        r.M += m;
      }
      // 4) 開いた窓から外へ出る煙
      if (cfg.window) {
        const k = og.room, s = S.z[k], dd = Math.max(0, WINTOP - (zAbs(k) - ZONES[k].f));
        if (dd > 0 && s.T > TA + 0.5) s.M -= Math.min(s.M * 0.5, (2 / 3) * 0.7 * WINW * (353 / s.T) * Math.sqrt(2 * G * (s.T - TA) / TA) * Math.pow(dd, 1.5) * dt);
      }
      // 5) 火のない部屋の煙は、かべや天井にひやされる。部屋の高さより厚くはならない
      for (const k in ZONES) {
        const Z = ZONES[k], s = S.z[k];
        if (!S.fires[k] && s.M > 0) s.T -= (s.T - TA) * Math.min(0.5, 0.012 * (Z.A + Z.P * depth(k)) / (CP * Math.max(s.M, 0.3)) * dt);
        if (S.ext && S.fires[k]) s.T -= (s.T - TA) * Math.min(0.5, dt / 60);
        const Mmax = (353 / s.T) * Z.A * (Z.H - 0.02); if (s.M > Mmax) s.M = Mmax;
        if (S.ev.arrive[k] == null && depth(k) >= DET) S.ev.arrive[k] = t;
      }
      // 6) できごと
      const ev = S.ev;
      if (ev.stairSmokeAt == null && depth('H') >= DET) ev.stairSmokeAt = t;
      if (ev.stairBlockedAt == null && zAbs('H') <= F2 + CRAWL) ev.stairBlockedAt = t;
      if (cfg.alarm && ev.alarmAt == null) for (const k of ['K', 'H', 'B']) if (depth(k) >= DET) { ev.alarmAt = t; ev.alarmRoom = k; break; }
      if (ev.noticeAt == null) { if (cfg.alarm ? ev.alarmAt != null : clear('B') <= WAKE_Z) ev.noticeAt = t; }
      if (ev.noticeAt != null && ev.escStart == null && ev.shelterAt == null && t >= ev.noticeAt + ESC_WAIT) { if (clear('H') > CRAWL) ev.escStart = t; else ev.shelterAt = t; }
      if (ev.escStart != null && ev.escapedAt == null && t >= ev.escStart + ESC_T) ev.escapedAt = t;
      S.t = t + dt;
    }
    function extWindow() { const ev = S.ev; if (ev.noticeAt == null) return null; const a = ev.noticeAt + EXT_GO, b = ev.extAt != null ? ev.extAt : ev.flameCeilAt; if (b != null && a >= b) return null; return [a, b]; }
    function tryExt() {
      const ev = S.ev;
      if (S.ext) return 'done';
      if (ev.noticeAt == null) return 'unnoticed';
      if (S.t < ev.noticeAt + EXT_GO) return 'coming';
      if (ev.flameCeilAt != null) return 'toolate';
      S.ext = true; ev.extAt = S.t; return 'ok';
    }
    return { S, step, zAbs, depth, clear, vents, extWindow, tryExt, cls };
  }


  // ---------- 状態 ----------
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const st = { origin: 'stove', door: false, window: false, alarm: true, fuel: 1, speed: 10, run: false, done: false, calm: !!(MQ && MQ.matches) };
  let sim = makeFire(st), TT = 0, lastKey = '', msg = '';
  const DT = 0.25;
  let P = [];                                  // 炎・煙・火の粉のつぶ（絵のためのもの）
  const fmtT = s => { s = Math.max(0, Math.round(s)); const m = Math.floor(s / 60), r = s % 60; return m ? `${m}分${r ? r + '秒' : ''}` : `${r}秒`; };
  const fmtKW = q => q < 10 ? q.toFixed(1) + 'kW' : q < 1000 ? Math.round(q) + 'kW' : (q / 1000).toFixed(1) + 'MW';
  const ROOMX = { K: [0, 3.6], L: [3.6, 8.4], H: [8.4, 10.6], B: [3.6, 8.4] };

  function res() {
    const S = sim.S, e = S.ev, og = S.og, F = S.fires[og.room], r1 = v => v == null ? null : Math.round(v * 10) / 10, o = {}, tp = {}, ar = {};
    for (const k in ZONES) { o[k] = r1(sim.clear(k)); tp[k] = Math.round(S.z[k].T - 273); ar[k] = r1(e.arrive[k]); }
    const w = sim.extWindow();
    return { t: r1(S.t), origin: st.origin, room: og.room, door: st.door ? 'closed' : 'open', window: st.window ? 'open' : 'closed', alarm: st.alarm, fuel: st.fuel, growth: TGN[S.cls], growthTime: TG[S.cls],
      hrr: Math.round(S.hrr), peakHrr: Math.round(S.peak), o2: r1(S.z[og.room].o2), flameTop: r1(Math.min(HC, F.base + F.flame)), smokeLayer: o, temp: tp, smokeArrive: ar,
      flashover: e.flashAt != null, flashoverAt: r1(e.flashAt), spreadFlashoverAt: r1(e.flash2At), alarmAt: r1(e.alarmAt), alarmRoom: e.alarmRoom, noticeAt: r1(e.noticeAt), flameCeilAt: r1(e.flameCeilAt),
      extWindow: w ? [r1(w[0]), r1(w[1])] : null, stairSmokeAt: r1(e.stairSmokeAt), stairBlockedAt: r1(e.stairBlockedAt), weakAt: r1(e.weakAt), escapedAt: r1(e.escapedAt), shelterAt: r1(e.shelterAt),
      extinguished: S.ext, extAt: r1(e.extAt), phase: phase(), done: st.done };
  }
  function phase() {
    const S = sim.S, F = S.fires[S.og.room], e = S.ev;
    if (S.ext) return '消火した';
    if (S.t <= 0) return 'まだ火は出ていない';
    if (e.flashAt != null) return 'フラッシュオーバー';
    if (S.t < F.t0) return 'くすぶっている';
    if (F.f < 0.5) return '空気が足りず弱まっている';
    if (e.flameCeilAt != null) return '炎が天井にとどいた';
    return '火が育っている';
  }
  function advance(sec) {
    const n = Math.max(1, Math.round(sec / DT));
    for (let i = 0; i < n && sim.S.t < T_END; i++) sim.step(DT);
    if (sim.S.t >= T_END - 1e-6 && !st.done) { st.done = true; st.run = false; }
  }
  function reset() { g.onReset?.(); sim = makeFire(st); P = []; st.run = false; st.done = false; msg = ''; lastKey = ''; pers = { u: 0, mode: 'sleep' }; extFx = 0; }

  // ---------- ① 家 ----------
  let pers = { u: 0, mode: 'sleep' }, extFx = 0;
  const PATH = [[6.9, F2], [8.15, F2], [8.9, F2], [10.2, 0], [10.9, 0], [11.25, 0]];
  function pathPt(u) { const n = PATH.length - 1, f = clamp(u, 0, 1) * n, i = Math.min(n - 1, Math.floor(f)), k = f - i; return [lerp(PATH[i][0], PATH[i + 1][0], k), lerp(PATH[i][1], PATH[i + 1][1], k)]; }
  // 下の時間の線（0〜10分）
  let tlKey = '';
  function timeline() {
    const S = sim.S, e = S.ev, w = sim.extWindow(), pc = t => clamp(t / T_END * 100, 0, 100), b = w && !S.ext ? (w[1] == null ? Math.max(w[0], S.t) : w[1]) : 0;
    const marks = [[e.noticeAt, '🔔', '気づいた'], [e.flameCeilAt, '🔺', '炎が天井に'], [e.stairBlockedAt, '🚫', '階段が使えない'], [e.flashAt, '💥', 'フラッシュオーバー'], [e.extAt, '🧯', '消火']].filter(m => m[0] != null);
    const key = [Math.round(S.t * 2), S.ext, marks.length, w ? w[0] : 0].join('|'); if (key === tlKey) return; tlKey = key;
    $('tlN').style.width = pc(S.t) + '%'; const g = $('tlG'); g.hidden = !(b > (w ? w[0] : 0)); if (!g.hidden) { g.style.left = pc(w[0]) + '%'; g.style.width = pc(Math.min(b, T_END)) - pc(w[0]) + '%'; }
    let last = -9, up = 0; $('tlM').innerHTML = marks.sort((a, c) => a[0] - c[0]).map(m => { const x = pc(m[0]); up = x - last < 5 ? up + 1 : 0; last = x; return `<i style="left:${x}%" data-u="${up % 2}" title="${m[2]} ${fmtT(m[0])}"><b>${m[1]}</b></i>`; }).join('');
    $('tlS').innerHTML = marks.map(m => `<span>${m[1]} ${m[2]} <b>${fmtT(m[0])}</b></span>`).join('') + (g.hidden ? '' : '<span class="g">緑：大人が消火できる時間</span>') || '<span>時間の線（出火から10分）。大事なできごとが、ここにならびます</span>';
  }

  // ---------- 文字 ----------
  const MET = ['K', 'L', 'H', 'B'];
  $('kjMeters').innerHTML = MET.map(k => `<div class="kj-m"><h3><span>${k === 'H' ? '階段・2階ろうか' : ZONES[k].n}</span><em id="ms${k}">安全</em></h3><div class="row"><span>🌡 天井</span><div class="bar t"><i id="mt${k}"></i></div><b id="mT${k}"></b></div><div class="row"><span>🌫 煙の下</span><div class="bar s"><i id="mz${k}"></i></div><b id="mZ${k}"></b></div></div>`).join('');
  function logItems() {
    const S = sim.S, e = S.ev, og = S.og, L = [], add = (t, cls, s) => { if (t != null) L.push({ t, cls, s }); };
    add(e.arrive[og.room], '', `${ZONES[og.room].n}の天井に煙がたまり始めた。`);
    if (st.alarm) add(e.alarmAt, 'good', `${e.alarmRoom === 'K' ? '台所' : e.alarmRoom === 'H' ? '階段の上' : '寝室'}の警報器が鳴って、火事に気づいた。`);
    else add(e.noticeAt, 'bad', '寝室に煙がたまって、やっと目がさめた（警報器なし）。');
    add(e.stairSmokeAt, '', '階段に煙が入り、2階へ上がり始めた。');
    add(e.weakAt, 'good', '部屋を閉めきっているので、酸素が足りなくなって火が弱まった（ドアを開けると急に燃え上がるので、開けない）。');
    add(e.flameCeilAt, 'bad', '炎が天井にとどいた。初期消火はここまで。消火はあきらめて、すぐにげる。');
    add(e.stairBlockedAt, 'bad', '2階のろうかの煙が、はう高さ（50cm）まで下がった。階段は使えない。');
    add(e.escapedAt, 'good', '階段から外へ出た。外から119番。中にはもどらない。');
    add(e.shelterAt, '', '階段は煙でいっぱい。寝室のドアを閉めて、ベランダで助けを待つ（119番）。');
    add(e.extAt, 'good', '大人が消火器で火を消した（炎が天井にとどく前）。');
    add(e.flashAt, 'bad', `フラッシュオーバー。${ZONES[og.room].n}全体が一気に燃え上がった（天井付近が600℃）。`);
    add(e.flash2At, 'bad', 'となりの部屋にも燃えうつって、そこでもフラッシュオーバーが起きた。');
    return L.sort((a, b) => a.t - b.t);
  }
  function updateText() {
    const S = sim.S, e = S.ev, og = S.og, r = res();
    const key = [Math.floor(S.t * 2), st.run, st.done, st.origin, st.door, st.window, st.alarm, st.fuel, st.speed, msg, S.ext].join('|');
    if (key === lastKey) return; lastKey = key;
    $('rT').textContent = fmtT(S.t); $('rTs').textContent = st.done ? `${T_END / 60}分でおわり` : phase();
    $('rQ').textContent = fmtKW(S.hrr); $('rQs').textContent = `育ち方「${TGN[S.cls]}」・火元の酸素 ${r.o2.toFixed(1)}%`;
    $('rN').textContent = e.noticeAt != null ? fmtT(e.noticeAt) : (S.t > 0 ? 'まだ気づいていない' : '―'); $('rNs').textContent = st.alarm ? '警報器あり' : '警報器なし（煙で目がさめるまで）';
    $('rF').textContent = e.flashAt != null ? fmtT(e.flashAt) : (S.ext ? '起きなかった（消火）' : st.done ? `${T_END / 60}分では起きなかった` : 'まだ'); $('rFs').textContent = e.flashAt != null ? '部屋全体が一気に燃えた' : '天井付近が600℃で発生（めやす）';
    for (const k of MET) {
      const Tc = S.z[k].T - 273, cl = sim.clear(k), d = sim.depth(k), fo = S.fires[k] && S.fires[k].fo != null;
      $('mt' + k).style.width = clamp(Tc / 1000 * 100, 2, 100) + '%'; $('mT' + k).textContent = Math.round(Tc) + '℃';
      $('mz' + k).style.width = clamp((1 - cl / HC) * 100, 0, 100) + '%'; $('mZ' + k).textContent = d < .01 ? '煙なし' : cl.toFixed(1) + 'm';
      const em = $('ms' + k); em.className = fo ? 'f' : cl <= CRAWL || Tc > 150 ? 'd' : d >= DET ? 'w' : ''; em.textContent = fo ? '全体が燃えている' : cl <= CRAWL ? '通れない' : Tc > 150 ? '熱くて危険' : d >= DET ? (cl < 1.5 ? '低い姿勢で' : '煙あり') : '煙なし';
    }
    const w = sim.extWindow();
    let note = msg || '';
    if (!note) {
      if (S.t <= 0) note = `出火場所は「${og.n}」（${ZONES[og.room].n}）。火の育ち方は「${TGN[S.cls]}」（1,055kWになるまで${TG[S.cls]}秒）です。条件をえらんで「▶ はじめる」をおしましょう。`;
      else if (S.ext) note = `消火できました。気づいたのが${fmtT(e.noticeAt)}、消したのが${fmtT(e.extAt)}。火が小さいうちに気づけたからです。「警報器あり」をはずすと、どうなるでしょう。`;
      else if (w && S.t >= w[0] && e.flameCeilAt == null) note = '🧯 いまなら、大人が消火器で消せます（炎が天井にとどく前）。子どもは大きな声で知らせて、にげます。';
      else if (st.done) note = (e.flashAt != null ? `フラッシュオーバーは${fmtT(e.flashAt)}でした。` : 'この条件では、10分の間にフラッシュオーバーは起きませんでした。') + (e.noticeAt == null ? '家の人は、10分たっても火事に気づいていません。「🔔 警報器あり」にして、くらべてみましょう。' : e.escapedAt != null ? `気づいたのは${fmtT(e.noticeAt)}。階段が使えるうちに外へ出られました。` : e.shelterAt != null ? `気づいたのは${fmtT(e.noticeAt)}で、もう階段は煙でいっぱいでした。「🔔 警報器あり」や「🚪 ドアを閉める」でくらべてみましょう。` : '') ;
      else note = e.noticeAt == null ? '家の人は、まだ火事に気づいていません。煙は、炎より先に広がっていきます。' : e.flashAt != null ? '部屋全体が燃えています。消防隊でなければ消せません。' : '火は、時間がたつほど急に大きくなります（時間が2倍で、強さは4倍）。';
    }
    $('kjNote').textContent = note;
    $('kjLog').innerHTML = logItems().map(l => `<li class="${l.cls}"><i>${fmtT(l.t)}</i><span>${l.s}</span></li>`).join('');
    $('kjPlay').textContent = st.run ? '⏸ 止める' : st.done || S.ext ? '▶ もう一度' : S.t > 0 ? '▶ つづける' : '▶ はじめる';
    const xb = $('kjExt'), can = st.run && !S.ext && w && S.t >= w[0] && e.flameCeilAt == null;
    xb.disabled = !can; xb.textContent = S.ext ? '🧯 消火できた' : e.flameCeilAt != null ? '🧯 もう消せない（炎が天井に）' : can ? '🧯 大人が消火器で消す（いま！）' : '🧯 大人が消火器で消す';
    document.querySelectorAll('#kjOrigin button').forEach(b => b.classList.toggle('on', b.dataset.o === st.origin));
    document.querySelectorAll('#kjFuel button').forEach(b => b.classList.toggle('on', +b.dataset.f === st.fuel));
    document.querySelectorAll('#kjSpd button').forEach(b => b.classList.toggle('on', +b.dataset.s === st.speed));
    $('kjEnd').innerHTML = '🚒 <b>煙は炎より先に来て、天井から下がり、階段を上がります。</b>火の強さは時間の2乗で大きくなるので、早く気づくことがいちばん大切です。<b>住宅用火災警報器で早く気づく → 大きな声で知らせる → 姿勢を低くしてにげる → 燃えている部屋のドアを閉める → 外に出たらもどらない → 安全な場所から119番</b>。今日、自分の家の警報器がどこについているか、家の人とたしかめてみましょう。';
  }
  function personStep() {
    const S = sim.S, e = S.ev;
    if (e.escapedAt != null) { pers.mode = 'out'; pers.u = 1; }
    else if (e.escStart != null) { pers.mode = 'esc'; pers.u = clamp((S.t - e.escStart) / ESC_T, 0, 1); }
    else if (e.shelterAt != null) pers.mode = 'shelter';
    else if (e.noticeAt != null) pers.mode = 'wake';
    else pers.mode = 'sleep';
  }

  // ---------- ② 燃焼の3要素 ----------
  const tri = { k: 'none', t: 0, flame: 1, o2: 21, drops: [] };
  const TRI_TXT = {
    none: 'ろうそくが燃えています。「燃える物（ろう）」「酸素（空気）」「熱（炎の熱）」の3つがそろっているからです。1つ取りのぞいてみましょう。',
    fuel: '【燃える物を取る】しんをピンセットでつまむと、とけたろうがしんを上がれなくなり、火は消えます。ガスの元せんを閉める、燃える物を火から遠ざけるのも同じ考えです。',
    o2: '【酸素を取る】びんをかぶせると、中の酸素がへって（約21%→約17%）、火は消えます。なべにふたをする、消火器の粉やあわでおおうのも同じ考えです。火事の部屋のドアを閉めるのも、空気をへらします。',
    heat: '【熱を取る】水をかけると、熱がうばわれて温度が下がり、火は消えます。消防隊が水をかけるのは、このためです。ただし、油の火に水をかけてはいけません（炎が爆発的に広がる）。',
  };
  function triStep(dt) {
    tri.t += dt;
    if (tri.k === 'none') { tri.flame = Math.min(1, tri.flame + dt * 1.5); tri.o2 = Math.min(21, tri.o2 + dt * 4); }
    else if (tri.k === 'fuel') tri.flame = Math.max(0, tri.flame - dt / 1.6);
    else if (tri.k === 'o2') { if (tri.t > .8) { tri.o2 = Math.max(17, tri.o2 - dt * 1.0); tri.flame = clamp((tri.o2 - 17) / 3.2, 0, 1); } }
    else if (tri.k === 'heat') { if (tri.t > .5) tri.flame = Math.max(0, tri.flame - dt / .9); if (tri.t < 1.6 && !st.calm) for (let i = 0; i < 2; i++) tri.drops.push({ x: R(), a: 0 }); }
    for (const d of tri.drops) d.a += dt * 2.2; tri.drops = tri.drops.filter(d => d.a < 1);
  }
  // ---------- ③ にげる ----------
  const FACE = [1.3, 0.9, 0.4], SPD = [1.0, 0.6, 0.3], PNAME = ['立って歩く', '中ごしで進む', 'はって進む'], ROUTE_LEN = 11, SMOKE_SLOW = 0.3;
  const es = { z: 1.1, cs: 0.5, p: 0, r: 'stairs', run: false, x: 0, t: 0, out: null };
  function escCalc() {
    const face = FACE[es.p], inSmoke = face > es.z, vis = inSmoke ? 2 / es.cs : null, v = SPD[es.p] * (inSmoke ? SMOKE_SLOW : 1), blocked = es.z < FACE[2];
    return { face, inSmoke, visibility: vis, speed: v, blocked, time: ROUTE_LEN / v };
  }
  function escVerdict() {
    const k = escCalc();
    if (es.r === 'back') return { ok: false, s: '✕ もどりません。福岡市消防局は「外に出たら、絶対に中に戻らない！」とよびかけています。令和7年の住宅火災では、中にもどって（出火後再進入）亡くなった人が21人いました（消防庁）。大事な物より、命が大事です。' };
    if (es.r === 'veranda') return { ok: true, s: k.blocked ? '○ 正しい判断です。煙の下が40cmより低く、はっても煙を吸ってしまいます。部屋のドアを閉めて煙を入れないようにし、窓やベランダなど外の空気が吸える所で、大きな声と119番で助けをよびます（東京消防庁）。' : '△ 安全な方法ですが、いまは煙の下に通れる高さがあります。階段が使えるうちは、低い姿勢で階段から外へ出るのが基本です。階段が煙でいっぱいのときは、この方法をえらびます。' };
    if (k.blocked) return { ok: false, s: '✕ 煙の下が40cmより低く、はっても顔が煙の中に入ります。この階段は使えません。ドアを閉めて、窓・ベランダで助けを待つ方法をえらびましょう。' };
    if (k.inSmoke) return { ok: false, s: `✕ 「${PNAME[es.p]}」だと、顔（床から${k.face}m）が煙の中に入ります。見える距離は約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m。煙を吸うと、動けなくなるおそれがあります。もっと姿勢を低くしましょう。` };
    return { ok: true, s: `○ 「${PNAME[es.p]}」なら、顔（床から${k.face}m）は煙の下です。${ROUTE_LEN}mの道のりを約${Math.round(k.time)}秒で外へ出られます（進む速さ 毎秒${k.speed}m・設定）。口と鼻をハンカチや服でおおって進み、外に出たら119番。` + (es.p === 0 && es.z < 1.8 ? ' ただし、煙はすぐ下がってきます。低い姿勢のほうが安全です。' : '') };
  }
  function escStep(dt) {
    if (!es.run) return;
    const k = escCalc(), v = es.r === 'stairs' ? k.speed : .8, goal = es.r === 'stairs' ? (k.blocked || k.inSmoke ? Math.min(ROUTE_LEN, k.inSmoke ? 2.5 : 0) : ROUTE_LEN) : .3;
    const sp = st.calm ? 1 : 3;                 // 絵は3倍速
    es.x = Math.min(goal, es.x + v * dt * sp); es.t += dt * sp;
    if (es.x >= goal - 1e-6) { es.run = false; if (es.r === 'stairs' && goal === ROUTE_LEN) es.t = k.time; $('kjEscOut').textContent = escVerdict().s; }
  }
  function escUI() {
    $('kjEzV').textContent = es.z.toFixed(2) + 'm';
    document.querySelectorAll('#kjEc button').forEach(b => b.classList.toggle('on', +b.dataset.c === es.cs));
    document.querySelectorAll('#kjEp button').forEach(b => b.classList.toggle('on', +b.dataset.p === es.p));
    document.querySelectorAll('#kjEr button').forEach(b => b.classList.toggle('on', b.dataset.r === es.r));
    const k = escCalc();
    $('kjEscOut').textContent = `いまの設定：${PNAME[es.p]}（顔の高さ ${k.face}m）は、${k.inSmoke ? `煙の中。見える距離は約${k.visibility < 10 ? k.visibility.toFixed(1) : Math.round(k.visibility)}m。` : '煙の下。'}「▶ この方法でにげてみる」をおして、たしかめましょう。`;
  }
  function escReset() { es.run = false; es.x = 0; es.t = 0; escUI(); }
  function escGo() { es.x = 0; es.t = 0; if (es.r === 'back') { es.run = false; $('kjEscOut').textContent = escVerdict().s; return; } es.run = true; $('kjEscOut').textContent = 'にげています…'; }

  // ---------- 動き ----------
  let tPrev = performance.now(), ext3 = -1e9, tAcc = 0;
  function drawAll() { personStep(); timeline(); updateText(); }
  function simTick(dt) {
    TT += dt;
    // 計算は0.25秒きざみ。1コマで進む分がそれより短い時は、ためておく（元のページは1コマに必ず1きざみ進んで、4倍も10倍も約15倍になっていた）
    if (st.run) { tAcc += dt * st.speed; const n = Math.floor(tAcc / DT + 1e-6); if (n > 0) { tAcc -= n * DT; advance(n * DT); } if (sim.S.ext && sim.S.hrr < 1) { st.run = false; st.done = true; } } else tAcc = 0;
    if (extFx > 0) extFx = Math.max(0, extFx - dt);
    triStep(dt); escStep(dt); drawAll();
  }
  // 3Dの1コマごとに呼ばれる。3Dが止まっている間（画面の外など）は、下の loop が計算だけを進める
  const frame = dt => { ext3 = performance.now(); simTick(dt); };
  function loop(now) { const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; if (now - ext3 > 250) simTick(dt); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function play() { if (st.done || sim.S.ext) reset(); st.run = true; msg = ''; lastKey = ''; }
  function ext() {
    const r = sim.tryExt();
    msg = r === 'ok' ? '' : r === 'unnoticed' ? 'まだ火事に気づいていないので、消火できません。' : r === 'coming' ? '大人が消火器を取りに行っています（気づいてから20秒・設定）。' : r === 'toolate' ? '炎が天井にとどきました。消火はあきらめて、すぐにげます。' : '';
    if (r === 'ok') extFx = 3; lastKey = ''; return r;
  }
  $('kjPlay').addEventListener('click', () => { if (st.run) { st.run = false; lastKey = ''; } else play(); });
  $('kjReset').addEventListener('click', reset);
  $('kjExt').addEventListener('click', ext);
  $('kjOrigin').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.origin = b.dataset.o; reset(); } });
  $('kjFuel').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.fuel = +b.dataset.f; reset(); } });
  $('kjSpd').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.s; lastKey = ''; } });
  $('kjDoor').addEventListener('change', e => { st.door = e.target.checked; reset(); });
  $('kjWin').addEventListener('change', e => { st.window = e.target.checked; reset(); });
  $('kjAlarm').addEventListener('change', e => { st.alarm = e.target.checked; reset(); });
  $('kjCalm').addEventListener('change', e => { st.calm = e.target.checked; });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; $('kjCalm').checked = true; } });
  $('kjTriB').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; tri.k = b.dataset.k; tri.t = 0; tri.drops = []; if (tri.k !== 'none' && tri.flame < .5) { tri.flame = 1; tri.o2 = 21; } $('kjTriNote').textContent = TRI_TXT[tri.k]; document.querySelectorAll('#kjTriB button').forEach(x => x.classList.toggle('on', x === b)); });
  $('kjEz').addEventListener('input', e => { es.z = +e.target.value / 100; escReset(); });
  $('kjEc').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.cs = +b.dataset.c; escReset(); } });
  $('kjEp').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.p = +b.dataset.p; escReset(); } });
  $('kjEr').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { es.r = b.dataset.r; escReset(); } });
  $('kjEgo').addEventListener('click', escGo);

  // ---------- シェア ----------
  function shareText() {
    const S = sim.S, e = S.ev, og = S.og;
    if (S.t <= 0) return '🏠🔥 家の中で、火と煙はどう広がる？ 煙は炎より先に来て、階段を上がる。ドアを閉めると？ 警報器があると？ 家の火事シミュレーターでたしかめよう。';
    const cond = `${og.n}から出火・ドア${st.door ? '閉' : '開'}・警報器${st.alarm ? 'あり' : 'なし'}`;
    if (S.ext) return `🏠🧯 ${cond}でためしたら、${fmtT(e.noticeAt)}で気づいて、${fmtT(e.extAt)}で大人が消火できた。早く気づくのが大事。`;
    return `🏠🔥 ${cond}でためしたら、気づいたのは${e.noticeAt != null ? fmtT(e.noticeAt) : '10分たっても気づかず'}、フラッシュオーバーは${e.flashAt != null ? fmtT(e.flashAt) : '起きなかった'}。ドアや警報器でどう変わる？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  $('kjCalm').checked = st.calm; $('kjTriNote').textContent = TRI_TXT.none; document.querySelector('#kjTriB button[data-k="none"]').classList.add('on');
  escUI(); drawAll(true);
  requestAnimationFrame(loop);
  const bool = (v, t) => v === true || v === t || v === 1;
  // 3Dの画面へわたす物。計算は、上のプログラムのまま
  Object.assign(g, { st, tri, es, ZONES, DOORS, HRRPUA, DET, CRAWL, HC, ROUTE_LEN, PNAME, FACE, fmtT, fmtKW, phase, escCalc, frame, shareText, escGo,
    put(o) { Object.assign(st, o); for (const [i, k] of [['kjDoor', 'door'], ['kjWin', 'window'], ['kjAlarm', 'alarm']]) $(i).checked = st[k]; reset(); }, go(sec) { advance(sec); personStep(); lastKey = ''; },
    runOnly(o) { const s = sim, d = DOORS.map(x => ({ ...x })), b = { ...st }; Object.assign(st, o); sim = makeFire(st); for (let i = 0; i < T_END / DT; i++) sim.step(DT); const r = res(); sim = s; Object.assign(st, b); DOORS.forEach((x, i) => { for (const k in x) if (!(k in d[i])) delete x[k]; Object.assign(x, d[i]); }); return r; },
    triSet(k) { tri.k = k; tri.t = 0; tri.drops = []; tri.flame = 1; tri.o2 = 21; }, escSet(o) { Object.assign(es, o); es.run = false; es.x = es.t = 0; },
    save() { return { st: { ...st }, sim, pers: { ...pers }, extFx, msg, tri: { ...tri, drops: [] }, es: { ...es }, d: DOORS.map(x => ({ ...x })), tx: $('kjEscOut').textContent }; },
    back(s) { Object.assign(st, s.st); sim = s.sim; pers = s.pers; extFx = s.extFx; msg = s.msg; Object.assign(tri, s.tri); Object.assign(es, s.es); DOORS.forEach((x, i) => Object.assign(x, s.d[i])); for (const [i, k] of [['kjDoor', 'door'], ['kjWin', 'window'], ['kjAlarm', 'alarm']]) $(i).checked = st[k]; $('kjEscOut').textContent = s.tx; lastKey = tlKey = ''; drawAll(true); } });
  Object.defineProperties(g, { sim: { get: () => sim }, pers: { get: () => pers }, extFx: { get: () => extFx }, uS: { get: () => pers.mode === 'esc' && st.run ? clamp(pers.u + tAcc / ESC_T, 0, 1) : pers.u } });
  window.__t = {
    res, escCalc, escVerdict,
    set(o) {
      o = o || {};
      if (o.origin != null && ORIGINS[o.origin]) st.origin = o.origin;
      if (o.door != null) { st.door = bool(o.door, 'closed'); $('kjDoor').checked = st.door; }
      if (o.window != null) { st.window = bool(o.window, 'open'); $('kjWin').checked = st.window; }
      if (o.alarm != null) { st.alarm = !!o.alarm; $('kjAlarm').checked = st.alarm; }
      if (o.fuel != null) st.fuel = typeof o.fuel === 'string' ? Math.max(0, ['low', 'mid', 'high'].indexOf(o.fuel)) : clamp(o.fuel | 0, 0, 2);
      if (o.speed != null) st.speed = +o.speed;
      if (o.calm != null) { st.calm = !!o.calm; $('kjCalm').checked = st.calm; }
      if (o.tri != null) { tri.k = o.tri; tri.t = 0; $('kjTriNote').textContent = TRI_TXT[tri.k]; }
      if (o.esc) { Object.assign(es, o.esc); $('kjEz').value = Math.round(es.z * 100); escReset(); }
      reset(); drawAll(true);
    },
    run(sec, extAt) { reset(); const end = sec == null ? T_END : +sec; if (extAt != null) { advance(+extAt); ext(); } advance(Math.max(0, end - sim.S.t)); lastKey = ''; drawAll(true); return res(); },
    step(sec) { advance(+sec || 1); lastKey = ''; drawAll(true); return res(); },
    ext() { const r = ext(); drawAll(true); return r; },
    play() { play(); }, triRun(k, sec) { tri.k = k; tri.t = 0; tri.flame = 1; tri.o2 = 21; for (let i = 0; i < (sec || 8) * 20; i++) triStep(.05); drawAll(true); return { removed: k, flame: +tri.flame.toFixed(2), o2: +tri.o2.toFixed(1) }; },
    get s() { return { origin: st.origin, door: st.door ? 'closed' : 'open', window: st.window ? 'open' : 'closed', alarm: st.alarm, fuel: st.fuel, speed: st.speed, calm: st.calm, run: st.run, done: st.done, t: sim.S.t, particles: P.length, person: pers.mode, share: shareText(), note: $('kjNote').textContent, log: logItems(), res: res(), esc: Object.assign({}, es, escCalc()) }; },
  };
})();
