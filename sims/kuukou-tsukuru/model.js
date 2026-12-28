// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_kuukou_tsukuru.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id), VW = g;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, PI = Math.PI;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const fmt = n => Math.round(n).toLocaleString('ja-JP');

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = {"k":{"COLS":12,"ROWS":11,"CELL":350,"RHO":1.225,"G":9.80665,"CLMAX":2.1,"VLO":1.2,"ETA":0.8,"MU":0.02,"SAFE":1.9,"M0":4000,"M_SEAT":138,"M_WING":62,"M_ENG":11,"M_PAX":92,"FUEL_S":148,"LD":16.5,"TSFC":1.9e-05,"FUEL_USE":0.9,"VCRUISE":250,"DAY":960,"ARR_WIN":900,"OPEN_H":6,"END":1080,"APPR_V":3.5,"ROLL_V":2.4,"TAXI_V":1.4,"DIVERT":40,"TURN0":18,"TURN_SEAT":0.09,"FUEL_T":14,"BREAK_P0":0.12,"BREAK_P1":0.03,"BREAK_T":25,"LOAD":0.78,"TERM_CAP":2600,"PARK_CAP":1900,"F0":8,"F1":0.62,"POP0":35,"XW":10,"WIND_TEST":12,"W_MAX":30,"SEAT_FULL":300,"S_DONE":30,"S_WAIT":25,"S_TW":5,"S_FUEL":5,"S_HANG":5,"S_TERM":5,"S_PARK":5,"S_WIND":10,"S_SIZE":10},"ty":[{"id":"rw","n":"滑走路","e":"🛫","d":"飛行機が着陸・離陸する道。2マス以上、まっすぐ（横か、たて）にならべます。1マス＝350m。長いほど、大きい飛行機が使えます。"},{"id":"tw","n":"誘導路","e":"🟡","d":"飛行機が地上を走る道。滑走路とゲートをつなぎます。"},{"id":"term","n":"ターミナル","e":"🏢","d":"お客さんが手続きをして、待つ建物。1マスで1日2,600人まで（設定）。"},{"id":"gate","n":"搭乗口（ゲート）","e":"🚪","d":"飛行機が止まって、お客さんが乗り降りする所。ターミナルのとなりに置き、誘導路とつなげます。"},{"id":"tower","n":"管制塔","e":"🗼","d":"飛行機に「着陸してよい」「離陸してよい」と伝える所。1つ必要です。"},{"id":"apron","n":"駐機場","e":"🛩️","d":"ゲートがあくのを地上で待つ場所。誘導路としても通れます。"},{"id":"hangar","n":"格納庫","e":"🔧","d":"飛行機を点検・修理する建物。あると、点検のおくれがへります（設定）。"},{"id":"fuel","n":"燃料しせつ","e":"⛽","d":"飛行機の燃料をためておく所。あると、出発までの時間が14分短くなります（設定）。"},{"id":"park","n":"駐車場","e":"🚗","d":"お客さんの車を止める所。1マスで1日1,900人ぶん（設定）。"}],"pcol":[["あか","#e11d48"],["あお","#2563eb"],["みどり","#16a34a"],["きいろ","#f59e0b"],["むらさき","#7c3aed"],["ピンク","#ec4899"],["くろ","#1f2937"]],"p0":{"wing":125,"eng":2,"pow":120,"seats":160,"col":1},"lim":{"wing":[20,600,5],"pow":[5,320,5],"seats":[10,555,5]},"start":[[2,2,"rw"],[3,2,"rw"],[4,2,"rw"],[5,2,"rw"],[6,2,"rw"],[7,2,"rw"],[8,2,"rw"],[9,2,"rw"],[5,3,"tw"],[4,4,"tw"],[5,4,"tw"],[6,4,"tw"],[7,4,"tw"],[5,5,"gate"],[5,6,"term"],[6,6,"term"],[8,5,"tower"],[5,7,"park"],[6,7,"park"]],"ref":[["羽田 C滑走路",3360],["新千歳 A滑走路",3000],["釧路空港",2500],["稚内空港",2200],["新潟 A滑走路",1314],["仙台 A滑走路",1200]]};
  const K = CFG.k, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, LIM = CFG.lim;
  const TY = {}; CFG.ty.forEach(t => { TY[t.id] = t; });
  const KEY = 'shimulabo-kuukou-tsukuru-v1';
  const WDN = ['北', '北東', '東', '南東', '南', '南西', '西', '北西'];
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }
  const cc = c => [c % COLS + .5, ((c / COLS) | 0) + .5];

  // ---------- 状態 ----------
  const st = { tab: 'plane', p: Object.assign({}, CFG.p0), g: [], name: '', wd: 6, ws: 4, dayNo: 0, pop: K.POP0, hist: [], seed: 1218, tool: 'rw', play: !RM, speed: 3 };
  let A = null, P = null, TR = null, D = null, dirty = true, acc = 0, TT = 0, last = 0, domKey = '', hover = -1, fx = [];
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); return g; }
  function fixPlane(o) {
    const q = Object.assign({}, CFG.p0, o || {}), r = (v, k) => { const [a, b, s] = LIM[k]; v = +v; if (!isFinite(v)) v = CFG.p0[k]; return clamp(Math.round(v / s) * s, a, b); };
    return { wing: r(q.wing, 'wing'), eng: clamp(Math.round(+q.eng) || 2, 1, 4), pow: r(q.pow, 'pow'), seats: r(q.seats, 'seats'), col: clamp((+q.col) | 0, 0, CFG.pcol.length - 1) };
  }
  function save() { if (VW.quiet) return; try { localStorage.setItem(KEY, JSON.stringify({ v: 1, p: st.p, g: st.g, name: st.name, wd: st.wd, ws: st.ws, dayNo: st.dayNo, pop: st.pop, hist: st.hist.slice(-60), seed: st.seed })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.p = fixPlane(o.p); st.name = String(o.name || '').slice(0, 16);
      st.wd = clamp((+o.wd) | 0, 0, 7); st.ws = clamp(Math.round(+o.ws) || 0, 0, 18); st.dayNo = Math.max(0, o.dayNo | 0); st.pop = clamp(+o.pop || K.POP0, 0, 100);
      st.hist = Array.isArray(o.hist) ? o.hist.filter(h => h && isFinite(h.n) && isFinite(h.pop)).slice(-60) : []; st.seed = (o.seed | 0) || 1218; return true;
    } catch (_) { return false; }
  }

  // ---------- ① 飛行機の計算（式は解説にのせているものと同じ） ----------
  function calcPlane(p) {
    const T = p.eng * p.pow * 1000, empty = K.M0 + K.M_SEAT * p.seats + K.M_WING * p.wing + K.M_ENG * T / 1000, pax = K.M_PAX * p.seats, fuel = K.FUEL_S * p.wing;
    const m = empty + pax + fuel, W = m * K.G;
    const vs = Math.sqrt(2 * W / (K.RHO * p.wing * K.CLMAX)), vlo = K.VLO * vs;      // 揚力 L=½ρV²S·C_L が重さと同じになる速さ（失速の速さ）→ その1.2倍で離陸
    const a = K.ETA * T / m - K.MU * K.G, ok = a > .05;
    const rollAt = hw => ok ? Math.pow(Math.max(vlo - hw, 0), 2) / (2 * a) : Infinity, needAt = hw => rollAt(hw) * K.SAFE;
    const Dg = (m - fuel / 2) * K.G / K.LD, burn = K.TSFC * Dg, hours = fuel * K.FUEL_USE / burn / 3600, range = K.VCRUISE * hours * 3.6;
    const clLo = K.CLMAX / (K.VLO * K.VLO), liftAt = v => .5 * K.RHO * v * v * p.wing * clLo;   // 離陸のときの揚力係数（離陸の速さで揚力＝重さ）
    return { T, empty, pax, fuel, m, W, vs, vlo, a, ok, roll: rollAt(0), need: needAt(0), rollAt, needAt, D: Dg, burn, hours, range, liftAt };
  }

  // ---------- ② 空港のつながりを調べる ----------
  const pass = t => t === 'tw' || t === 'apron';
  function field(c) {   // マス c から、誘導路・駐機場を通って行けるマスまでの歩数
    if (A.fc[c]) return A.fc[c];
    const d = new Int16Array(NC).fill(-1), par = new Int16Array(NC).fill(-1), q = [c]; d[c] = 0;
    for (let i = 0; i < q.length; i++) { const u = q[i]; for (const n of NB[u]) if (d[n] < 0 && pass(st.g[n])) { d[n] = d[u] + 1; par[n] = u; q.push(n); } }
    return (A.fc[c] = { d, par });
  }
  function chain(f, from, to) { const a = [from]; let c = from, k = 0; while (c !== to && k++ < NC) { c = f.par[c]; if (c < 0) return null; a.push(c); } return a; }
  function route(ri, c) {   // 滑走路 ri からマス c までの道 [滑走路のマス, …, c]
    const key = ri + ':' + c; if (key in A.rc) return A.rc[key];
    const f = field(c); let best = null, bc = 1e9;
    for (const rcl of A.R[ri].cells) for (const n of NB[rcl]) { if (st.g[n] === 'rw') continue; const cost = n === c ? 0 : (pass(st.g[n]) ? f.d[n] : -1); if (cost >= 0 && cost < bc) { bc = cost; best = [rcl, n]; } }
    let path = null; if (best) { const ch = chain(f, best[1], c); if (ch) path = [best[0]].concat(ch); }
    return (A.rc[key] = path);
  }
  function windOn(r, wd, ws) {   // 滑走路にそった風と、横からの風
    const th = wd * PI / 4, e = ws * Math.sin(th), n = ws * Math.cos(th);   // 東から・北からふく分
    if (r.dir === 'h') return { head: Math.abs(e), cross: Math.abs(n), fwd: e >= -1e-9, num: e >= -1e-9 ? '09' : '27' };
    return { head: Math.abs(n), cross: Math.abs(e), fwd: n < -1e-9, num: n < -1e-9 ? '18' : '36' };
  }
  function analyze() {
    const g = st.g, R = []; P = calcPlane(st.p);
    for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS;) { if (g[y * COLS + x] !== 'rw') { x++; continue; } const cs = []; while (x < COLS && g[y * COLS + x] === 'rw') cs.push(y * COLS + x++); if (cs.length >= 2) R.push({ dir: 'h', cells: cs }); }
    for (let x = 0; x < COLS; x++) for (let y = 0; y < ROWS;) { if (g[y * COLS + x] !== 'rw') { y++; continue; } const cs = []; while (y < ROWS && g[y * COLS + x] === 'rw') cs.push(COLS * y++ + x); if (cs.length >= 2) R.push({ dir: 'v', cells: cs }); }
    const inR = new Uint8Array(NC), cnt = {}; CFG.ty.forEach(t => { cnt[t.id] = 0; });
    R.forEach((r, i) => { r.len = r.cells.length * K.CELL; r.x = []; R.forEach((q, j) => { if (j !== i && q.cells.some(c => r.cells.includes(c))) r.x.push(j); }); r.cells.forEach(c => { inR[c] = 1; }); });
    const gates = [], badGates = [], aprons = [];
    for (let c = 0; c < NC; c++) { const t = g[c]; if (!t) continue; cnt[t]++; if (t === 'gate') (NB[c].some(n => g[n] === 'term') ? gates : badGates).push(c); if (t === 'apron') aprons.push(c); }
    A = { R, inR, cnt, gates, badGates, aprons, fc: {}, rc: {} };
    R.forEach((r, i) => {
      r.gates = gates.filter(c => route(i, c)); r.link = r.gates.length > 0;
      const w = windOn(r, st.wd, st.ws); Object.assign(r, w); r.ord = w.fwd ? r.cells.slice() : r.cells.slice().reverse(); r.need = P.needAt(w.head);
      r.fit = r.len >= r.need; r.xok = w.cross <= K.XW + 1e-9; r.use = r.link && r.fit && r.xok && cnt.tower > 0;
    });
    A.useIdx = R.map((r, i) => i).filter(i => R[i].use).sort((a, b) => R[a].cross - R[b].cross || R[b].len - R[a].len);
    A.open = A.useIdx.length > 0; A.maxLen = R.reduce((m, r) => Math.max(m, r.len), 0);
    let wok = 0; for (let d = 0; d < 8; d++) if (cnt.tower > 0 && R.some(r => { const w = windOn(r, d, K.WIND_TEST); return r.link && w.cross <= K.XW + 1e-9 && r.len >= P.needAt(w.head); })) wok++;
    A.windOK = wok;
    // 足りないもののメッセージ
    const m = [];
    if (!P.ok) m.push('✈ エンジンの力が足りなくて、飛行機が走り出せません。「① 飛行機を作る」でエンジンを強くしてください。');
    else if (!cnt.tower) m.push('🗼 管制塔を1つ置いてください。管制塔がないと、開港できません。');
    else if (!R.length) m.push('🛫 滑走路を2マス以上、まっすぐ（横か、たて）にならべてください。');
    else if (!gates.length) m.push(badGates.length ? '🚪 搭乗口（ゲート）のとなりに、ターミナルを置いてください。' : '🚪 搭乗口（ゲート）を、ターミナルのとなりに置いてください。');
    else if (!R.some(r => r.link)) m.push('🟡 滑走路とゲートを、誘導路でつなげてください。');
    else if (!R.some(r => r.link && r.fit)) { const r = R.filter(q => q.link).sort((a, b) => (a.need - a.len) - (b.need - b.len))[0]; m.push(`📏 滑走路が短くて、あなたの飛行機は使えません。必要な長さは${fmt(r.need)}m、今は${fmt(r.len)}m。あと${Math.ceil((r.need - r.len) / K.CELL)}マスのばすか、飛行機を作り直してください。`); }
    else if (!A.open) m.push(`🌬 横風が強すぎます（${WDN[st.wd]}の風 ${st.ws}m/s。横風の上限は${K.XW}m/s）。風向きを変えるか、向きのちがう滑走路を作ってください。`);
    A.err = m[0] || '';
  }

  // ---------- 1日の動き（0.25分きざみ） ----------
  const wantN = () => Math.round(K.F0 + K.F1 * st.pop);
  function newDay(seed, N) {
    const r = rng(seed), sched = []; for (let i = 0; i < N; i++) sched.push((i + .15 + .7 * r()) * K.ARR_WIN / N);
    return { t: 0, r, sched, si: 0, pl: [], busy: A.R.map(() => 0), res: {}, N, done: 0, div: 0, cancel: 0, waitSum: 0, id: 1, over: false, land: 0 };
  }
  function mkLeg(pts, v) { const d = [0]; for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return { pts, d, len: d[d.length - 1], u: 0, v }; }
  function legPos(p) {
    const l = p.leg, u = clamp(l.u, 0, l.len); let i = 1; while (i < l.d.length - 1 && l.d[i] < u) i++;
    const a = l.pts[i - 1], b = l.pts[i] || a, seg = (l.d[i] - l.d[i - 1]) || 0, t = seg ? clamp((u - l.d[i - 1]) / seg, 0, 1) : 0;
    if (seg > 1e-6) p.ang = Math.atan2(b[1] - a[1], b[0] - a[0]); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
  }
  const rwFree = (Dd, ri) => !Dd.busy[ri] && A.R[ri].x.every(j => !Dd.busy[j]);
  function findSpot(Dd, ri) {
    let best = null; for (const c of A.R[ri].gates) { if (Dd.res[c]) continue; const p = route(ri, c); if (p && (!best || p.length < best.path.length)) best = { c, path: p, kind: 'gate' }; }
    if (best) return best;
    for (const c of A.aprons) { if (Dd.res[c]) continue; const p = route(ri, c); if (!p) continue; if (!A.gates.some(gc => field(gc).d[c] >= 0)) continue; if (!best || p.length < best.path.length) best = { c, path: p, kind: 'apron' }; }
    return best;
  }
  const turnTime = (Dd) => K.TURN0 + K.TURN_SEAT * st.p.seats + (A.cnt.fuel ? 0 : K.FUEL_T) + (Dd.r() < (A.cnt.hangar ? K.BREAK_P1 : K.BREAK_P0) ? K.BREAK_T : 0);
  function step(Dd, dt, live) {
    Dd.t += dt;
    while (Dd.si < Dd.sched.length && Dd.sched[Dd.si] <= Dd.t) { Dd.si++; if (!A.open) { Dd.cancel++; continue; } Dd.pl.push({ id: Dd.id++, s: 'hold', w: 0, ph: Dd.r() * TAU, ang: 0, alt: 1 }); }
    for (let i = Dd.pl.length - 1; i >= 0; i--) {
      const p = Dd.pl[i]; let gone = false;
      if (p.s === 'hold') {
        let ok = false;
        for (const ri of A.useIdx) {
          if (!rwFree(Dd, ri)) continue; const sp = findSpot(Dd, ri); if (!sp) continue;
          const r = A.R[ri], o = r.ord, a = cc(o[0]), b = cc(o[1]), dx = b[0] - a[0], dy = b[1] - a[1];
          Dd.busy[ri] = p.id; Dd.res[sp.c] = p.id; p.r = ri; p.dst = sp.c; p.kind = sp.kind; p.path = sp.path;
          p.leg = mkLeg([[a[0] - dx * 7, a[1] - dy * 7], a], K.APPR_V); p.s = 'appr'; ok = true; break;
        }
        if (!ok) { p.w += dt; if (p.w >= K.DIVERT || Dd.t >= K.DAY) { Dd.div++; gone = true; } }
      } else if (p.s === 'appr') {
        p.leg.u += p.leg.v * dt; p.alt = 1 - clamp(p.leg.u / p.leg.len, 0, 1);
        if (p.leg.u >= p.leg.len) {
          const o = A.R[p.r].ord, ei = o.indexOf(p.path[0]), mi = Math.min(o.length - 1, Math.ceil(o.length * .55)), end = Math.max(ei, mi), pts = [cc(o[0]), cc(o[end])]; if (end !== ei) pts.push(cc(o[ei]));
          p.leg = mkLeg(pts, K.ROLL_V); p.s = 'roll'; p.alt = 0; Dd.land++; if (live) { const q = cc(o[0]); VW.fx?.('land', q, p); }
        }
      } else if (p.s === 'roll') {
        p.leg.u += p.leg.v * dt * (1 - .45 * clamp(p.leg.u / (p.leg.len || 1), 0, 1));
        if (p.leg.u >= p.leg.len - 1e-6) { if (Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0; p.leg = mkLeg(p.path.map(cc), K.TAXI_V); p.s = 'taxi'; }
      } else if (p.s === 'taxi') {
        p.leg.u += p.leg.v * dt;
        if (p.leg.u >= p.leg.len) { if (p.kind === 'gate') { p.s = 'gate'; p.tt = p.tt0 = turnTime(Dd); } else p.s = 'apw'; }
      } else if (p.s === 'apw') {
        p.w += dt; let best = null, bd = 1e9;
        for (const gc of A.gates) { if (Dd.res[gc]) continue; const f = field(gc); if (f.d[p.dst] >= 0 && f.d[p.dst] < bd) { bd = f.d[p.dst]; best = gc; } }
        if (best != null) { const ch = chain(field(best), p.dst, best); if (ch) { Dd.res[best] = p.id; delete Dd.res[p.dst]; p.dst = best; p.kind = 'gate'; p.leg = mkLeg(ch.map(cc), K.TAXI_V); p.s = 'taxi'; } }
      } else if (p.s === 'gate') {
        p.tt -= dt;
        if (p.tt <= 0) {
          let best = null; for (const ri of A.useIdx) { const pth = route(ri, p.dst); if (pth && (!best || pth.length < best.path.length)) best = { ri, path: pth }; }
          if (best) { const out = best.path.slice().reverse(); delete Dd.res[p.dst]; p.r = best.ri; p.rc = out[out.length - 1]; p.leg = mkLeg(out.slice(0, -1).map(cc), K.TAXI_V); p.s = 'taxo'; }
        }
      } else if (p.s === 'taxo') {
        p.leg.u += p.leg.v * dt; if (p.leg.u >= p.leg.len) p.s = 'rwq';
      } else if (p.s === 'rwq') {
        if (rwFree(Dd, p.r)) { Dd.busy[p.r] = p.id; const o = A.R[p.r].ord, pts = [legPos(p), cc(p.rc)]; if (p.rc !== o[0]) pts.push(cc(o[0])); p.leg = mkLeg(pts, K.TAXI_V * 1.5); p.s = 'line'; }
        else p.w += dt;
      } else if (p.s === 'line') {
        p.leg.u += p.leg.v * dt;
        if (p.leg.u >= p.leg.len) { const o = A.R[p.r].ord, a = cc(o[0]), b = cc(o[o.length - 1]), n = o.length - 1, dx = (b[0] - a[0]) / n, dy = (b[1] - a[1]) / n; p.leg = mkLeg([a, b, [b[0] + dx * 7, b[1] + dy * 7]], .8); p.rl = n; p.s = 'toff'; }
      } else if (p.s === 'toff') {
        p.leg.v = Math.min(7, p.leg.v + 2.4 * dt); p.leg.u += p.leg.v * dt; p.alt = clamp((p.leg.u - .6 * p.rl) / (p.leg.len - .6 * p.rl), 0, 1);
        if (p.leg.u >= p.rl && Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0;
        if (p.leg.u >= p.leg.len) { Dd.done++; Dd.waitSum += p.w; gone = true; }
      }
      if (gone) { if (Dd.busy[p.r] === p.id) Dd.busy[p.r] = 0; Dd.pl.splice(i, 1); }
    }
    if ((Dd.t >= K.DAY && !Dd.pl.length && Dd.si >= Dd.sched.length) || Dd.t >= K.END) Dd.over = true;
  }
  function scoreOf(res) {
    const N = res.N, seats = st.p.seats, need = Math.max(1, N * 2 * seats * K.LOAD), c = A.cnt;
    const s = { done: K.S_DONE * (N ? res.done / N : 0), wait: res.done ? K.S_WAIT * clamp(1 - res.wait / K.W_MAX, 0, 1) : 0, tower: c.tower ? K.S_TW : 0, fuel: c.fuel ? K.S_FUEL : 0, hangar: c.hangar ? K.S_HANG : 0,
      term: K.S_TERM * Math.min(1, c.term * K.TERM_CAP / need), park: K.S_PARK * Math.min(1, c.park * K.PARK_CAP / need), wind: K.S_WIND * A.windOK / 8, size: A.open ? K.S_SIZE * Math.min(1, seats / K.SEAT_FULL) : 0 };
    s.total = s.done + s.wait + s.tower + s.fuel + s.hangar + s.term + s.park + s.wind + s.size; s.stars = s.total / 20; return s;
  }
  function result(Dd) {
    const n = Dd.done + Dd.div, res = { N: Dd.N, done: Dd.done, div: Dd.div, cancel: Dd.cancel + (Dd.N - Dd.done - Dd.div - Dd.cancel), wait: n ? (Dd.waitSum + Dd.div * K.DIVERT) / n : 0, pax: Math.round(Dd.done * 2 * st.p.seats * K.LOAD) };
    res.cancel = Math.max(0, Dd.N - Dd.done - Dd.div); res.score = scoreOf(res); res.pop = res.score.total; return res;
  }
  function simDay(seed, N) { const Dd = newDay(seed, N); let k = 0; while (!Dd.over && k++ < 8000) step(Dd, .25, false); return result(Dd); }
  const trial = () => simDay(st.seed * 7 + 1, wantN());
  function commit(res) { VW.fx?.('day', res); st.dayNo++; st.pop = clamp(res.pop, 0, 100); st.hist.push({ n: res.done, want: res.N, pop: +res.pop.toFixed(1), wait: +res.wait.toFixed(1), pax: res.pax }); if (st.hist.length > 60) st.hist.shift(); dirty = true; save(); }
  function sync() { analyze(); TR = trial(); dirty = false; D = null; acc = 0; domKey = ''; }
  function placeAt(c, type, force) {
    if (c < 0 || c >= NC) return false;
    if (type === 'erase') { if (!st.g[c]) return false; st.g[c] = ''; }
    else { if (!TY[type]) return false; if (st.g[c] === type) { if (force) return true; st.g[c] = ''; } else st.g[c] = type; }
    dirty = true; save(); return true;
  }
  function resetAll() { st.g = startGrid(); st.p = fixPlane(CFG.p0); st.name = ''; st.wd = 6; st.ws = 4; st.dayNo = 0; st.pop = K.POP0; st.hist = []; try { localStorage.removeItem(KEY); } catch (_) { } $('kkName').value = ''; dirty = true; domKey = ''; ctlSync(); }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function geom(p) { const q = Math.sqrt(p.seats / LIM.seats[1]), w = Math.sqrt(p.wing / LIM.wing[1]), e = Math.sqrt(p.pow / LIM.pow[1]); return { fl: .5 + .5 * q, fw: .062 + .075 * q, sp: .4 + .82 * w, cr: .1 + .13 * w, es: .024 + .034 * e }; }
  function engPos(p, G, L) {   // エンジンの位置（機首が +x）
    const sp = G.sp * L, cr = G.cr * L, hx = G.fl * L / 2, le = y => cr * .6 - Math.abs(y) / (sp / 2) * cr * .95 + G.es * L * .75, w = y => [le(y), y], tail = [-hx * .8, 0];
    if (p.eng === 1) return [tail]; if (p.eng === 2) return [w(-sp * .2), w(sp * .2)]; if (p.eng === 3) return [w(-sp * .2), w(sp * .2), tail];
    return [w(-sp * .15), w(-sp * .3), w(sp * .15), w(sp * .3)];
  }
  function planeBody(g, L, p, sil, glow) {
    const G = geom(p), fl = G.fl * L, fw = G.fw * L, sp = G.sp * L, cr = G.cr * L, hx = fl / 2, col = CFG.pcol[p.col][1], es = G.es * L;
    const fill = (c, s) => { g.fillStyle = sil ? '#000' : c; g.fill(); if (!sil && s) { g.strokeStyle = s; g.lineWidth = Math.max(.6, L * .008); g.stroke(); } };
    // エンジン（つばさの下にあるので先にかく。尾のエンジンは胴体の上）
    const eg = engPos(p, G, L), drawEng = ([ex, ey]) => {
      if (!sil && glow) { const gl = es * (2 + 3.5 * glow); const gr = g.createLinearGradient(ex - es * 1.3, 0, ex - es * 1.3 - gl, 0); gr.addColorStop(0, 'rgba(255,255,255,.75)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(ex - es * 1.3 - gl, ey - es * .35, gl, es * .7); }
      rr(g, ex - es * 1.3, ey - es * .5, es * 2.6, es, es * .45); fill('#475569', '#1e293b');
      if (!sil) { g.fillStyle = '#cbd5e1'; g.fillRect(ex + es * .95, ey - es * .5, es * .25, es); }
    };
    eg.filter(q => q[1] !== 0).forEach(drawEng);
    // 主翼
    g.beginPath(); g.moveTo(cr * .6, 0); g.lineTo(-cr * .35, -sp / 2); g.lineTo(-cr * .78, -sp / 2); g.lineTo(-cr * .5, 0); g.lineTo(-cr * .78, sp / 2); g.lineTo(-cr * .35, sp / 2); g.closePath(); fill('#e5ebf2', '#94a3b8');
    // 水平尾翼
    const tx = -hx * .86, ts = sp * .34, tc = cr * .5; g.beginPath(); g.moveTo(tx + tc * .7, 0); g.lineTo(tx - tc * .2, -ts / 2); g.lineTo(tx - tc * .6, -ts / 2); g.lineTo(tx - tc * .3, 0); g.lineTo(tx - tc * .6, ts / 2); g.lineTo(tx - tc * .2, ts / 2); g.closePath(); fill('#e5ebf2', '#94a3b8');
    // 胴体
    g.beginPath(); g.moveTo(hx, 0); g.quadraticCurveTo(hx * .86, -fw / 2, hx * .6, -fw / 2); g.lineTo(-hx * .7, -fw / 2); g.quadraticCurveTo(-hx * .95, -fw * .3, -hx, 0); g.quadraticCurveTo(-hx * .95, fw * .3, -hx * .7, fw / 2); g.lineTo(hx * .6, fw / 2); g.quadraticCurveTo(hx * .86, fw / 2, hx, 0); g.closePath(); fill('#f8fafc', '#94a3b8');
    eg.filter(q => q[1] === 0).forEach(drawEng);
    if (sil) return;
    g.fillStyle = col; g.fillRect(-hx * .66, -fw * .1, hx * 1.3, fw * .2);                                     // 色の線
    g.beginPath(); g.moveTo(-hx * .6, 0); g.lineTo(-hx * .98, -fw * .16); g.lineTo(-hx * .98, fw * .16); g.closePath(); g.fill();   // 垂直尾翼（上から見ると細い）
    g.fillStyle = col; g.globalAlpha = .85; g.beginPath(); g.moveTo(-cr * .5, -sp / 2); g.lineTo(-cr * .35, -sp / 2); g.lineTo(-cr * .2, -sp * .42); g.lineTo(-cr * .42, -sp * .42); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(-cr * .5, sp / 2); g.lineTo(-cr * .35, sp / 2); g.lineTo(-cr * .2, sp * .42); g.lineTo(-cr * .42, sp * .42); g.closePath(); g.fill(); g.globalAlpha = 1;
    g.fillStyle = '#0f172a'; g.beginPath(); g.moveTo(hx * .9, -fw * .2); g.quadraticCurveTo(hx * .97, 0, hx * .9, fw * .2); g.lineTo(hx * .82, fw * .3); g.quadraticCurveTo(hx * .86, 0, hx * .82, -fw * .3); g.closePath(); g.fill();   // 操縦席のまど
    if (L > 70) { g.fillStyle = 'rgba(30,41,59,.55)'; const n = Math.round(6 + 26 * Math.sqrt(p.seats / LIM.seats[1])); for (let i = 0; i < n; i++) { const x = lerp(-hx * .6, hx * .7, i / (n - 1)); g.fillRect(x, -fw * .36, L * .006 + .6, L * .006 + .6); g.fillRect(x, fw * .36 - L * .006 - .6, L * .006 + .6, L * .006 + .6); } }
    // 航行灯：左のつばさが赤、右のつばさが緑、尾が白（JAXA「航空機ガイドブック」）
    const lr = Math.max(1, L * .013); g.fillStyle = '#ef4444'; g.beginPath(); g.arc(-cr * .45, -sp / 2, lr, 0, TAU); g.fill(); g.fillStyle = '#22c55e'; g.beginPath(); g.arc(-cr * .45, sp / 2, lr, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(-hx, 0, lr * .8, 0, TAU); g.fill();
  }
  function drawPlane(g, x, y, ang, L, p, alt, glow) {
    const sc = 1 + alt * .32;
    g.save(); g.translate(x + L * (.03 + alt * .22), y + L * (.04 + alt * .3)); g.rotate(ang); g.scale(sc * .97, sc * .97); g.globalAlpha = .24 - alt * .1; planeBody(g, L, p, true); g.restore();
    g.save(); g.translate(x, y); g.rotate(ang); g.scale(sc, sc); planeBody(g, L, p, false, glow); g.restore();
  }

  // 飛行機と空港の絵は3D（view3d.js）がかく。ここはグラフだけ
  function drawLift() {
    const [W, Hh, g] = fit($('kkLift')); g.clearRect(0, 0, W, Hh);
    const sm = W < 420, ml = sm ? 40 : 52, mr = 12, mt = 16, mb = sm ? 34 : 38, pw = W - ml - mr, ph = Hh - mt - mb;
    g.font = `700 ${sm ? 10.5 : 12}px ${FONT}`; g.textBaseline = 'middle';
    if (!P.ok) { g.fillStyle = '#7f1d1d'; g.textAlign = 'center'; g.fillText('エンジンの力が足りなくて、走り出せません', W / 2, Hh / 2); return; }
    const vmax = P.vlo * 1.35, fmax = P.W * 1.9, X = v => ml + v / vmax * pw, Y = f => mt + ph - f / fmax * ph;
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.fillStyle = '#64748b';
    for (let i = 0; i <= 4; i++) { const f = fmax * i / 4, y = Y(f); g.beginPath(); g.moveTo(ml, y); g.lineTo(W - mr, y); g.stroke(); g.textAlign = 'right'; g.fillText(fmt(f / 1000), ml - 5, y); }
    for (let i = 0; i <= 4; i++) { const v = vmax * i / 4, x = X(v); g.textAlign = 'center'; g.fillText(fmt(v * 3.6), x, mt + ph + 11); }
    g.textAlign = 'center'; g.fillText('速さ（時速 km）', ml + pw / 2, Hh - 9); g.save(); g.translate(sm ? 9 : 11, mt + ph / 2); g.rotate(-PI / 2); g.fillText('力（kN）', 0, 0); g.restore();
    // 重さ
    g.strokeStyle = '#dc2626'; g.setLineDash([6, 4]); g.lineWidth = 2; g.beginPath(); g.moveTo(ml, Y(P.W)); g.lineTo(W - mr, Y(P.W)); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#dc2626'; g.textAlign = 'left'; g.fillText(`重さ ${fmt(P.W / 1000)}kN`, ml + 6, Y(P.W) - 10);
    // 揚力の曲線
    g.strokeStyle = '#0284c7'; g.lineWidth = 3; g.beginPath(); for (let i = 0; i <= 60; i++) { const v = vmax * i / 60, x = X(v), y = Y(Math.min(fmax, P.liftAt(v))); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    g.fillStyle = '#0284c7'; g.textAlign = 'right'; g.fillText('揚力', X(vmax * .98), Y(Math.min(fmax, P.liftAt(vmax * .98))) + 14);
    // 離陸の速さ
    g.strokeStyle = '#16a34a'; g.lineWidth = 1.5; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(X(P.vlo), mt); g.lineTo(X(P.vlo), mt + ph); g.stroke(); g.setLineDash([]);
    g.fillStyle = '#15803d'; g.textAlign = 'center'; g.fillText(`ここで、うく（時速${fmt(P.vlo * 3.6)}km）`, clamp(X(P.vlo), ml + 80, W - mr - 80), mt + 8);
    // 動く点と、小さい飛行機
    const u = RM ? 1 : clamp((TT % 6) / 4.2, 0, 1), v = P.vlo * 1.2 * u * u * (3 - 2 * u), L = P.liftAt(v), up = clamp((L - P.W) / P.W, 0, .45);
    g.fillStyle = '#0284c7'; g.beginPath(); g.arc(X(v), Y(Math.min(fmax, L)), 6, 0, TAU); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 2; g.stroke();
    g.strokeStyle = '#94a3b8'; g.lineWidth = 3; g.beginPath(); g.moveTo(ml, mt + ph - 2); g.lineTo(W - mr, mt + ph - 2); g.stroke();
    drawPlane(g, X(v), mt + ph - 12 - up * ph * .5, -up * .5, sm ? 34 : 44, st.p, up * 1.4, .4);
  }

  function drawHist() {
    const [W, Hh, g] = fit($('kkHist')); g.clearRect(0, 0, W, Hh); const sm = W < 420, ml = 30, mr = 30, mt = 14, mb = 22, pw = W - ml - mr, ph = Hh - mt - mb, h = st.hist.slice(-30);
    g.font = `700 ${sm ? 10.5 : 12}px ${FONT}`; g.textBaseline = 'middle';
    if (!h.length) { g.fillStyle = '#64748b'; g.textAlign = 'center'; g.fillText('「▶ 開港する」か「＋1日」で、1日が終わると記録されます', W / 2, Hh / 2); return; }
    const mx = Math.max(10, ...h.map(d => d.want || d.n)), bw = pw / Math.max(h.length, 8);
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; for (let i = 0; i <= 2; i++) { const y = mt + ph - ph * i / 2; g.beginPath(); g.moveTo(ml, y); g.lineTo(W - mr, y); g.stroke(); g.fillStyle = '#0369a1'; g.textAlign = 'right'; g.fillText(fmt(mx * i / 2), ml - 4, y); g.fillStyle = '#d97706'; g.textAlign = 'left'; g.fillText(String(i * 50), W - mr + 4, y); }
    h.forEach((d, i) => { const x = ml + i * bw; g.fillStyle = '#e0f2fe'; g.fillRect(x + bw * .15, mt + ph - (d.want || d.n) / mx * ph, bw * .7, (d.want || d.n) / mx * ph); g.fillStyle = '#38bdf8'; g.fillRect(x + bw * .15, mt + ph - d.n / mx * ph, bw * .7, d.n / mx * ph); });
    g.strokeStyle = '#f59e0b'; g.lineWidth = 2.5; g.beginPath(); h.forEach((d, i) => { const x = ml + (i + .5) * bw, y = mt + ph - d.pop / 100 * ph; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
    g.fillStyle = '#f59e0b'; h.forEach((d, i) => { g.beginPath(); g.arc(ml + (i + .5) * bw, mt + ph - d.pop / 100 * ph, 3, 0, TAU); g.fill(); });
    g.fillStyle = '#64748b'; g.textAlign = 'center'; g.fillText('■ 便数（うすい色は来たかった便）　● 人気度', W / 2, Hh - 9);
  }

  // ---------- 文字のところ ----------
  const starTxt = v => { const n = clamp(Math.round(v / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  function el(tag, txt, cls) { const e = document.createElement(tag); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; }
  function updateDOM() {
    const s = TR.score, key = [st.tab, JSON.stringify(st.p), st.g.join(','), st.wd, st.ws, st.dayNo, st.pop, st.tool, st.play, st.speed, st.name].join('|'); if (key === domKey) return; domKey = key;
    $('tabP').classList.toggle('on', st.tab === 'plane'); $('tabA').classList.toggle('on', st.tab === 'air'); $('tabP').setAttribute('aria-selected', st.tab === 'plane'); $('tabA').setAttribute('aria-selected', st.tab === 'air');
    $('pnlP').hidden = st.tab !== 'plane'; $('pnlA').hidden = st.tab !== 'air';
    // ① 飛行機
    $('kkWingV').textContent = `${st.p.wing} m²`; $('kkPowV').textContent = `${st.p.pow} kN`; $('kkSeatV').textContent = `${st.p.seats} 席`;
    [...$('kkEng').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.p.eng)); [...$('kkCol').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.p.col));
    $('pMass').textContent = `${(P.m / 1000).toFixed(1)}トン`; $('pMassS').textContent = `機体${(P.empty / 1000).toFixed(1)}＋お客さん${(P.pax / 1000).toFixed(1)}＋燃料${(P.fuel / 1000).toFixed(1)}`;
    $('pVlo').textContent = `時速${fmt(P.vlo * 3.6)}km`; $('pVloS').textContent = `このとき揚力 ${fmt(P.liftAt(P.vlo) / 1000)}kN ＝ 重さ`;
    $('pNeed').textContent = P.ok ? `${fmt(P.need)}m` : '走れない'; $('pNeedS').textContent = P.ok ? `走る距離${fmt(P.roll)}m × ${K.SAFE}` : 'エンジンの力が足りません';
    $('pRange').textContent = `${fmt(P.range)}km`; $('pRangeS').textContent = `時速${fmt(K.VCRUISE * 3.6)}kmで 約${P.hours.toFixed(1)}時間`;
    const pn = $('pNote'), okLen = A.maxLen >= P.need; pn.className = 'kk-note' + (P.ok && (okLen || !A.maxLen) ? '' : ' ng');
    pn.textContent = !P.ok ? '✈ エンジンの力が足りなくて、走り出せません。エンジンを強くするか、数をふやすか、機体を軽くしてください。'
      : !A.maxLen ? `この飛行機には、${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）以上の滑走路が必要です。「② 空港を作る」で滑走路を置いてください。`
        : okLen ? `✅ あなたの空港のいちばん長い滑走路（${fmt(A.maxLen)}m）で使えます。必要な長さは${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）です。`
          : `📏 あなたの空港のいちばん長い滑走路は${fmt(A.maxLen)}m。この飛行機には${fmt(P.need)}m（${Math.ceil(P.need / K.CELL)}マス）必要です。滑走路をのばすか、つばさを大きく・エンジンを強く・座席を少なくしてください。`;
    const bars = $('kkBars'), rows = [['me' + (P.ok ? '' : ' ng'), 'あなたの飛行機に必要な長さ', P.ok ? P.need : 0], ['ap' + (okLen ? '' : ' ng'), 'あなたの空港のいちばん長い滑走路', A.maxLen]].concat(CFG.ref.map(([n, l]) => ['', n, l]));
    const mx = Math.max(4000, ...rows.map(r => r[2])); bars.textContent = '';
    rows.forEach(([cls, n, l]) => { const li = el('li', null, cls); li.appendChild(el('span', n)); li.appendChild(el('b', l ? `${fmt(l)}m` : '―')); const bar = el('div', null, 'bar'), u = el('u'); u.style.width = (clamp(l / mx, 0, 1) * 100).toFixed(1) + '%'; bar.appendChild(u); li.appendChild(bar); bars.appendChild(li); });
    // ② 空港
    $('sPop').textContent = `${starTxt(s.total)} ${s.total.toFixed(0)}点`; $('sPopS').textContent = '1日ためした結果';
    $('sFl').textContent = `${TR.done}／${TR.N}便`; $('sFlS').textContent = !A.open ? '開港できません' : TR.div ? `${TR.div}便は、ほかの空港へ` : TR.done >= TR.N ? 'ぜんぶ受け入れ' : `${TR.N - TR.done}便は受け入れられず`;
    $('sPax').textContent = `${fmt(TR.pax)}人`; $('sPaxS').textContent = `1便に${Math.round(st.p.seats * K.LOAD)}人（${st.p.seats}席）`;
    $('sWait').textContent = `${TR.wait.toFixed(1)}分`; $('sWaitS').textContent = '1便あたりの平均';
    const an = $('aNote'); an.className = 'kk-note' + (A.open ? '' : ' ng');
    if (!A.open) an.textContent = A.err;
    else { const r = A.R[A.useIdx[0]]; an.textContent = `✅ 開港できます。使う滑走路は ${r.num}（長さ${fmt(r.len)}m・必要${fmt(r.need)}m・向かい風${r.head.toFixed(1)}m/s・横風${r.cross.toFixed(1)}m/s）。` + (TR.div ? `ゲートが足りず、${TR.div}便がほかの空港へ行きました。ゲートや駐機場をふやしましょう。` : TR.wait > 8 ? '待ち時間が長めです。ゲートをふやすか、誘導路を滑走路のはしにつなげましょう。' : !A.cnt.fuel ? '燃料しせつを置くと、出発が早くなります。' : !A.cnt.hangar ? '格納庫を置くと、点検のおくれがへります。' : A.windOK < 8 ? '向きのちがう滑走路があると、風に強くなります。' : 'いい空港です！'); }
    [...$('kkTools').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.v === st.tool));
    $('kkToolInfo').textContent = st.tool === 'erase' ? '🧽 けす：タップしたマスを空き地にもどします。' : `${TY[st.tool].e} ${TY[st.tool].n}：${TY[st.tool].d}`;
    $('kkPlay').textContent = st.play ? '⏸ 止める' : '▶ 開港する'; [...$('kkSpeed').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    [...$('kkWd').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.wd)); $('kkWsV').textContent = st.ws ? `${st.ws} m/s` : '風なし';
    const rowsB = [['① 便を受け入れられた割合', s.done, K.S_DONE], ['② 待ち時間の短さ', s.wait, K.S_WAIT], ['③ 管制塔', s.tower, K.S_TW], ['④ 燃料しせつ', s.fuel, K.S_FUEL], ['⑤ 格納庫', s.hangar, K.S_HANG], ['⑥ ターミナルの広さ', s.term, K.S_TERM], ['⑦ 駐車場の広さ', s.park, K.S_PARK], [`⑧ 風に強い（8方位のうち${A.windOK}）`, s.wind, K.S_WIND], ['⑨ 飛行機の大きさ', s.size, K.S_SIZE]];
    const tb = el('table'), th = el('tr'); ['項目', '点', '満点'].forEach(x => th.appendChild(el('th', x))); tb.appendChild(th);
    rowsB.forEach(([n, v, m]) => { const tr = el('tr'); tr.appendChild(el('td', n)); tr.appendChild(el('td', v.toFixed(1))); tr.appendChild(el('td', String(m))); tb.appendChild(tr); });
    const tr = el('tr'); tr.appendChild(el('td', '合計')); tr.appendChild(el('td', s.total.toFixed(1))); tr.appendChild(el('td', '100')); tb.appendChild(tr); const bk = $('kkBreak'); bk.textContent = ''; bk.appendChild(tb);
    const end = $('kkEnd'); end.textContent = ''; end.appendChild(el('b', `${st.name || 'あなたの空港'}`)); end.appendChild(document.createTextNode(`：人気度 ${starTxt(s.total)} ${s.total.toFixed(0)}点。1日に${TR.done}便、お客さん${fmt(TR.pax)}人、待ち時間は平均${TR.wait.toFixed(1)}分。飛行機は ${st.p.seats}席・重さ${(P.m / 1000).toFixed(1)}トンで、${P.ok ? fmt(P.need) + 'm' : '―'}の滑走路が必要です（どれもこのページの設定・めやす）。`));
  }
  function ctlSync() { const set = (id, k) => { const e = $(id), [a, b, s] = LIM[k]; e.min = a; e.max = b; e.step = s; e.value = st.p[k]; }; set('kkWing', 'wing'); set('kkPow', 'pow'); set('kkSeat', 'seats'); $('kkWs').value = st.ws; $('kkName').value = st.name; }

  // ---------- 操作 ----------
  (() => {
    const col = $('kkCol'); CFG.pcol.forEach(([n, c], i) => { const b = el('button'); b.type = 'button'; b.dataset.v = i; const dot = el('i'); dot.style.background = c; b.appendChild(dot); b.appendChild(document.createTextNode(n)); b.addEventListener('click', () => { st.p.col = i; domKey = ''; save(); }); col.appendChild(b); });
    const eg = $('kkEng'); [1, 2, 3, 4].forEach(n => { const b = el('button', `${n}つ`); b.type = 'button'; b.dataset.v = n; b.addEventListener('click', () => { st.p.eng = n; dirty = true; save(); }); eg.appendChild(b); });
    const tl = $('kkTools'); CFG.ty.map(t => [t.id, `${t.e} ${t.n}`]).concat([['erase', '🧽 けす']]).forEach(([id, n]) => { const b = el('button', n); b.type = 'button'; b.dataset.v = id; b.addEventListener('click', () => { st.tool = id; domKey = ''; }); tl.appendChild(b); });
    const wd = $('kkWd'); WDN.forEach((n, i) => { const b = el('button', n); b.type = 'button'; b.dataset.v = i; b.addEventListener('click', () => { st.wd = i; dirty = true; save(); }); wd.appendChild(b); });
    [['kkWing', 'wing'], ['kkPow', 'pow'], ['kkSeat', 'seats']].forEach(([id, k]) => $(id).addEventListener('input', e => { st.p[k] = +e.target.value; st.p = fixPlane(st.p); dirty = true; save(); }));
    $('kkWs').addEventListener('input', e => { st.ws = clamp(+e.target.value | 0, 0, 18); dirty = true; save(); });
    $('kkName').addEventListener('input', e => { st.name = String(e.target.value || '').slice(0, 16); domKey = ''; save(); });
    const tab = t => { st.tab = t; domKey = ''; if (t === 'air') hover = -1; };
    $('tabP').addEventListener('click', () => tab('plane')); $('tabA').addEventListener('click', () => tab('air')); $('kkGoA').addEventListener('click', () => { tab('air'); $('resultPanel').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); }); $('kkGoP').addEventListener('click', () => { tab('plane'); $('resultPanel').scrollIntoView({ block: 'start', behavior: RM ? 'auto' : 'smooth' }); });
    $('kkPlay').addEventListener('click', () => { st.play = !st.play; domKey = ''; });
    const days = n => { if (!A.open) { $('aNote').scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); return; } for (let i = 0; i < n; i++) { sync(); commit(simDay(st.seed + st.dayNo * 31, wantN())); } sync(); };
    $('kkD1').addEventListener('click', () => days(1)); $('kkD7').addEventListener('click', () => days(7));
    [...$('kkSpeed').querySelectorAll('button')].forEach(b => b.addEventListener('click', () => { st.speed = +b.dataset.v; domKey = ''; }));
    $('kkClear').addEventListener('click', () => { st.g = new Array(NC).fill(''); dirty = true; save(); });
    $('kkRe').addEventListener('click', resetAll);
    const shareText = () => { const s = TR.score; return `✈ ${st.name || 'わたしの空港'}：人気度${starTxt(s.total)} ${s.total.toFixed(0)}点・1日${TR.done}便・お客さん${fmt(TR.pax)}人・待ち時間${TR.wait.toFixed(1)}分。${st.p.seats}席の飛行機（必要な滑走路${P.ok ? fmt(P.need) : '―'}m）も自分で作ったよ！`; };
    st._share = shareText;
    function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  })();

  // ---------- 毎フレーム ----------
  function loop(now) {
    const dt = Math.min(.1, (now - (last || now)) / 1000); last = now; TT += dt;
    if (dirty) sync();
    updateDOM();
    if (st.tab === 'air') {
      if (st.play && A.open) {
        if (!D) D = newDay(st.seed + st.dayNo * 31, wantN());
        acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed); let k = 0;
        while (acc >= .25 && k++ < 400) { VW.snap?.(D); step(D, .25, true); acc -= .25; if (D.over) { commit(result(D)); D = null; acc = 0; break; } }
      }
      drawHist();
    } else drawLift();
    requestAnimationFrame(loop);
  }

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  ctlSync(); sync(); updateDOM();
  requestAnimationFrame(loop);
  const brk = () => { const s = TR.score, o = {}; Object.keys(s).forEach(k => { o[k] = +s[k].toFixed(2); }); return Object.assign(o, { flights: TR.done, wanted: TR.N, diverted: TR.div, passengers: TR.pax, waitMin: +TR.wait.toFixed(2), open: A.open, windOK: A.windOK }); };
  const pinfo = () => ({ ok: P.ok, mass_t: +(P.m / 1000).toFixed(2), weight_kN: +(P.W / 1000).toFixed(1), stall_kmh: +(P.vs * 3.6).toFixed(1), liftoff_kmh: +(P.vlo * 3.6).toFixed(1), lift_kN: +(P.liftAt(P.vlo) / 1000).toFixed(1), accel: +P.a.toFixed(3), roll_m: Math.round(P.roll), runway_m: Math.round(P.need), range_km: Math.round(P.range), hours: +P.hours.toFixed(2) });
  Object.assign(g, { CFG, K, COLS, ROWS, NC, NB, TY, WDN, LIM, st, cc, geom, engPos, starTxt, fmt, fixPlane, placeAt, sync, ctlSync, resetAll, shareText: () => st._share(), redo() { domKey = ''; }, fresh() { D = null; acc = 0; } });
  const RO = { A: () => A, P: () => P, TR: () => TR, D: () => D, acc: () => acc, TT: () => TT, RM: () => RM }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] }); g.setTT = v => { TT = v; };
  window.__t = {
    CFG,
    // plane({wing, engine, power, size, color})：飛行機を作りかえて、計算結果を返す。runway_m が必要な滑走路の長さ（m）
    plane(o) { o = o || {}; const q = Object.assign({}, st.p); if (o.wing != null) q.wing = o.wing; if (o.engine != null) q.eng = o.engine; if (o.power != null) q.pow = o.power; if (o.size != null) q.seats = o.size; if (o.color != null) q.col = o.color; st.p = fixPlane(q); ctlSync(); sync(); save(); return Object.assign({ wing: st.p.wing, engine: st.p.eng, power: st.p.pow, size: st.p.seats }, pinfo()); },
    // place(type, x, y)：type は 'rw' 'tw' 'term' 'gate' 'tower' 'apron' 'hangar' 'fuel' 'park'。'erase' で消す
    place(type, x, y) { const ok = placeAt(y * COLS + x, type, true); sync(); return ok; },
    remove(x, y) { const ok = placeAt(y * COLS + x, 'erase', true); sync(); return ok; },
    clear() { st.g = new Array(NC).fill(''); sync(); save(); return this.s; },
    wind(dir, speed) { st.wd = clamp(dir | 0, 0, 7); st.ws = clamp(Math.round(+speed) || 0, 0, 18); ctlSync(); sync(); save(); return A.R.map(r => ({ dir: r.dir, len: r.len, num: r.num, head: +r.head.toFixed(2), cross: +r.cross.toFixed(2), need: Math.round(r.need), use: r.use })); },
    name(s) { st.name = String(s == null ? '' : s).slice(0, 16); ctlSync(); domKey = ''; save(); return st.name; },
    tab(t) { st.tab = t === 'air' || t === 'airport' ? 'air' : 'plane'; domKey = ''; return st.tab; },
    set(o) { o = o || {}; if (o.play != null) st.play = !!o.play; if (o.speed != null) st.speed = +o.speed; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.pop != null) { st.pop = clamp(+o.pop, 0, 100); sync(); } domKey = ''; return this.s; },
    // run(days)：早送り。1日ごとの結果を返す
    run(days) { st.play = false; const out = []; for (let i = 0; i < Math.max(1, days | 0); i++) { sync(); const r = simDay(st.seed + st.dayNo * 31, wantN()); commit(r); out.push({ wanted: r.N, flights: r.done, diverted: r.div, passengers: r.pax, wait: +r.wait.toFixed(2), popularity: +r.pop.toFixed(2) }); } sync(); return { last: out[out.length - 1], days: out, score: brk() }; },
    score() { if (dirty) sync(); return brk(); },
    reset() { resetAll(); sync(); return this.s; },
    get s() { if (dirty) sync(); return { tab: st.tab, plane: Object.assign({}, st.p), info: pinfo(), name: st.name, wind: { dir: st.wd, speed: st.ws }, day: st.dayNo + 1, pop: st.pop, play: st.play, speed: st.speed, tool: st.tool, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS,
      runways: A.R.map(r => ({ dir: r.dir, len: r.len, num: r.num, link: r.link, fit: r.fit, xok: r.xok, use: r.use, need: Math.round(r.need) })), gates: A.gates.length, badGates: A.badGates.length, count: Object.assign({}, A.cnt), open: A.open, err: A.err,
      live: D ? { t: +D.t.toFixed(2), planes: D.pl.map(p => p.s), done: D.done, div: D.div } : null, hist: st.hist.slice(), score: brk(), share: st._share() }; },
  };
})();
