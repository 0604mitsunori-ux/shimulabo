// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_hakubutsukan_tsukuru.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id), VW = g;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, PI = Math.PI;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);   // 動きを減らす設定
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = {"ex":[{"id":"dino","n":"恐竜の骨格","e":"🦖","cat":"自然","a":15,"cost":236,"up":0.9,"dw":2,"bg":"#3f3a2d"},{"id":"fossil","n":"化石","e":"🦴","cat":"自然","a":8,"cost":62,"up":0.2,"dw":0,"bg":"#57534e"},{"id":"mineral","n":"鉱物","e":"💎","cat":"自然","a":7,"cost":54,"up":0.2,"dw":0,"bg":"#312e81"},{"id":"insect","n":"昆虫の標本","e":"🦋","cat":"自然","a":7,"cost":46,"up":0.2,"dw":0,"bg":"#fef9c3"},{"id":"stuffed","n":"動物のはく製","e":"🦌","cat":"自然","a":9,"cost":88,"up":0.3,"dw":0,"bg":"#d9f99d"},{"id":"shell","n":"貝がら","e":"🐚","cat":"自然","a":5,"cost":28,"up":0.1,"dw":0,"bg":"#cffafe"},{"id":"pottery","n":"土器","e":"🏺","cat":"歴史","a":6,"cost":42,"up":0.2,"dw":0,"bg":"#fef3c7"},{"id":"armor","n":"よろい","e":"🛡️","cat":"歴史","a":10,"cost":118,"up":0.4,"dw":0,"bg":"#1f2937"},{"id":"tools","n":"古い道具","e":"🔨","cat":"歴史","a":5,"cost":31,"up":0.1,"dw":0,"bg":"#e7e5e4"},{"id":"paint","n":"絵","e":"🖼️","cat":"美術","a":8,"cost":96,"up":0.4,"dw":0,"bg":"#fce7f3"},{"id":"meteor","n":"隕石","e":"☄️","cat":"宇宙","a":10,"cost":124,"up":0.3,"dw":0,"bg":"#0f172a"},{"id":"space","n":"宇宙（星と惑星の模型）","e":"🪐","cat":"宇宙","a":12,"cost":168,"up":0.6,"dw":1,"bg":"#0b1026"},{"id":"train","n":"古い乗り物","e":"🚂","cat":"くらし","a":9,"cost":102,"up":0.4,"dw":0,"bg":"#e0f2fe"},{"id":"hands","n":"体験コーナー","e":"🖐️","cat":"体験","a":13,"cost":142,"up":1.1,"dw":3,"bg":"#fef08a"}],"fac":[{"id":"path","n":"通路","e":"🟫","cost":3,"up":0.01,"bg":"#ead9b5"},{"id":"rest","n":"休けい所","e":"🪑","cost":26,"up":0.15,"bg":"#ecfccb"},{"id":"shop","n":"売店","e":"🛍️","cost":58,"up":0.5,"bg":"#fff7ed"},{"id":"wc","n":"トイレ","e":"🚻","cost":34,"up":0.3,"bg":"#e0e7ff"}],"k":{"COLS":10,"ROWS":9,"ENT":84,"DAY":480,"LAST_IN":420,"OPEN_H":9.5,"CAP_OK":4,"CAP_MAX":8,"PATIENCE":8,"AVOID":2,"PICK_R":3,"STAM0":26,"STAM_R":20,"REST_GAIN":30,"REST_DW":5,"REST_MAX":2,"WC_P":0.24,"WC_DW":3,"SHOP_P":0.36,"SHOP_DW":3,"SHOP_YEN":640,"WANT_P0":0.3,"WANT_PA":0.04,"Q_CROWD":0.4,"DW0":1,"DW_A":5,"MONEY0":620,"BASE_RUN":2.8,"REFUND":0.5,"FEE0":400,"FAIR0":260,"FAIR_A":11.5,"PRICE_OK0":1.5,"N0":10,"N_POP":2.2,"WKND":1.45,"PF0":1.35,"PF1":0.5,"PFMIN":0.25,"N_R0":0.92,"N_R1":0.16,"V_PT":2,"V_MAX":24,"M_MAX":15,"F_MAX":12,"C_MAX":20,"R_REST":8,"R_WC":4,"R_SHOP":3,"P_MAX":14,"S_SEE":0.45,"S_CROWD":0.25,"S_REST":0.1,"S_WC":0.08,"S_PRICE":0.12},"start":[[4,7,"path"],[4,6,"path"],[4,5,"path"],[1,4,"path"],[2,4,"path"],[3,4,"path"],[4,4,"path"],[5,4,"path"],[6,4,"path"],[7,4,"path"],[1,3,"path"],[1,2,"path"],[1,1,"path"],[2,1,"path"],[3,1,"path"],[4,1,"path"],[5,1,"path"],[6,1,"path"],[7,1,"path"],[7,2,"path"],[7,3,"path"],[4,2,"path"],[4,3,"path"],[2,2,"fossil"],[6,2,"mineral"],[1,5,"insect"],[7,5,"pottery"],[3,6,"rest"]]};
  const K = CFG.k, EX = CFG.ex, FAC = CFG.fac, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, ENT = K.ENT;
  const TY = {}; EX.forEach(e => { e.ex = true; TY[e.id] = e; }); FAC.forEach(f => { TY[f.id] = f; });
  const KEY = 'shimulabo-hakubutsukan-tsukuru-v1';
  const WD = ['月', '火', '水', '木', '金', '土', '日'];
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }

  // ---------- 状態 ----------
  const st = { g: [], money: K.MONEY0, dayNo: 0, fee: K.FEE0, hist: [], tot: {}, seed: 2611, tool: 'path', play: false, speed: 1.5, snd: false, lastS: null, lastDay: null };
  let A = null, D = null, occ = new Int16Array(NC), heat = new Float32Array(NC), fx = [], dirty = true, acc = 0, TT = 0, domKey = '', hover = -1, msgT = 0;
  const disp = { pop: 0, parts: [0, 0, 0, 0, 0, 0], spark: 0 };
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); g[ENT] = 'path'; return g; }
  function save() { if (VW.quiet) return; try { localStorage.setItem(KEY, JSON.stringify({ v: 1, g: st.g, money: st.money, dayNo: st.dayNo, fee: st.fee, hist: st.hist.slice(-60), tot: st.tot, seed: st.seed, lastS: st.lastS, lastDay: st.lastDay })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.g[ENT] = 'path';
      st.money = isFinite(+o.money) ? +o.money : K.MONEY0; st.dayNo = Math.max(0, o.dayNo | 0); st.fee = clamp(+o.fee || 0, 0, 2000);
      st.hist = Array.isArray(o.hist) ? o.hist.filter(h => h && isFinite(h.n) && isFinite(h.pop)).slice(-60) : []; st.tot = (o.tot && typeof o.tot === 'object') ? o.tot : {};
      st.seed = (o.seed | 0) || 2611; st.lastS = o.lastS || null; st.lastDay = o.lastDay || null; return true;
    } catch (_) { return false; }
  }

  // ---------- 館内のつながりを調べる ----------
  function bfs(src) { const d = new Int16Array(NC).fill(-1), q = []; src.forEach(c => { if (d[c] < 0) { d[c] = 0; q.push(c); } }); for (let i = 0; i < q.length; i++) { const c = q[i]; for (const n of NB[c]) if (d[n] < 0 && st.g[n] === 'path') { d[n] = d[c] + 1; q.push(n); } } return d; }
  function analyze() {
    const reach = bfs([ENT]), spots = {}, ok = new Uint8Array(NC); let up = 0, nEx = 0, nUn = 0;
    for (let c = 0; c < NC; c++) {
      const t = st.g[c]; if (!t) continue; up += TY[t].up; if (t === 'path') continue;
      let r = false; for (const n of NB[c]) if (st.g[n] === 'path' && reach[n] >= 0) { (spots[t] = spots[t] || []).push(n); r = true; }
      ok[c] = r ? 1 : 0; if (TY[t].ex) { nEx++; if (!r) nUn++; }
    }
    const fields = { exit: reach }; Object.keys(spots).forEach(k => { fields[k] = bfs(spots[k]); });
    const types = EX.filter(e => spots[e.id]).map(e => e.id);
    let best = 0, sumA = 0, bestId = ''; types.forEach(id => { sumA += TY[id].a; if (TY[id].a > best) { best = TY[id].a; bestId = id; } });
    const nspot = {}; Object.keys(spots).forEach(k => { nspot[k] = new Set(spots[k]).size; });
    A = { reach, fields, types, nspot, ok, up, nEx, nUn, best, bestId, sumA, fair: K.FAIR0 + K.FAIR_A * sumA, has: { rest: !!spots.rest, wc: !!spots.wc, shop: !!spots.shop } };
  }
  const priceOK = () => clamp(K.PRICE_OK0 - st.fee / A.fair, 0, 1);
  const priceF = () => clamp(K.PF0 - K.PF1 * st.fee / A.fair, K.PFMIN, K.PF0);
  const dwellOf = id => K.DW0 + Math.round(TY[id].a / K.DW_A) + TY[id].dw;

  // ---------- 人気度（100点） ----------
  function rates(S) { return S && S.n ? { see: S.want ? S.seen / S.want : 1, crowd: S.T ? S.crowdT / S.T : 0, rest: S.tired ? S.restOK / S.tired : 1 } : { see: 1, crowd: 0, rest: 1 }; }
  function score(S) {
    if (!A.types.length) return { V: 0, M: 0, F: 0, C: 0, R: 0, P: 0, total: 0, stars: 0, r: rates(null) };
    const r = rates(S), V = Math.min(K.V_MAX, K.V_PT * A.types.length), M = A.best, F = K.F_MAX * clamp(r.see, 0, 1), C = K.C_MAX * (1 - clamp(r.crowd, 0, 1));
    const R = (A.has.rest ? K.R_REST * clamp(r.rest, 0, 1) : 0) + (A.has.wc ? K.R_WC : 0) + (A.has.shop ? K.R_SHOP : 0), P = K.P_MAX * priceOK();
    const total = V + M + F + C + R + P; return { V, M, F, C, R, P, total, stars: total / 20, r };
  }
  const curS = () => (D && D.S.n >= 5) ? D.S : st.lastS;
  function demand(r) {
    if (!A.types.length) return 0; const h = st.hist.slice(-3), pop = h.length ? h.reduce((a, b) => a + b.pop, 0) / h.length : score(st.lastS).total;
    return Math.round((K.N0 + K.N_POP * pop) * priceF() * ((st.dayNo % 7 >= 5) ? K.WKND : 1) * (K.N_R0 + K.N_R1 * r()));
  }

  // ---------- 1日のシミュレーション（1ティック＝1分） ----------
  const newS = () => ({ n: 0, sat: 0, T: 0, crowdT: 0, want: 0, seen: 0, good: 0, tired: 0, restOK: 0, wcNeed: 0, wcOK: 0, shop: 0, peak: 0 });
  function startDay(nFix) {
    const r = rng(st.seed + st.dayNo * 7919 + 13), N = nFix != null ? Math.max(0, nFix | 0) : demand(r), arr = [];
    for (let i = 0; i < N; i++) arr.push(Math.floor(K.LAST_IN * (i % 2 ? (r() + r()) / 2 : r()))); arr.sort((a, b) => a - b);
    occ.fill(0); D = { t: 0, r, arr, ai: 0, vs: [], S: newS(), per: {}, view: {}, N, nid: 0, done: false };
  }
  function spawn() {
    const r = D.r; let want = A.types.filter(id => r() < K.WANT_P0 + K.WANT_PA * TY[id].a); if (!want.length && A.bestId) want = [A.bestId];
    D.vs.push({ id: D.nid++, c: ENT, p: ENT, want, want0: want.length, seen: 0, good: 0, st: K.STAM0 + r() * K.STAM_R, T: 0, cr: 0, dw: 0, tg: null, in: -1, face: -1,
      wc: r() < K.WC_P ? 1 : 0, wcAt: 20 + Math.floor(r() * 40), shop: r() < K.SHOP_P ? 1 : 0, tired: 0, rested: 0, wait: 0, kid: r() < .35, hue: Math.floor(r() * 360), ox: (r() - .5) * .52, oy: (r() - .5) * .52, mv: 0, busy: 0 });
    occ[ENT]++;
  }
  const can = (k, c) => A.fields[k] && A.fields[k][c] >= 0;
  function pick(v) {
    if (D.t >= K.DAY) { v.want.length = 0; return 'exit'; }
    if (v.wc === 1 && v.T >= v.wcAt) { if (can('wc', v.c)) return 'wc'; v.wc = 3; }
    if (v.st <= 0 && v.want.length) { v.tired = 1; if (v.rested < K.REST_MAX && can('rest', v.c)) return 'rest'; v.want.length = 0; }
    if (v.want.length) {
      let b = null, bd = 1e9; for (const id of v.want) { if (!can(id, v.c)) continue; const d = A.fields[id][v.c] + D.r() * K.PICK_R + K.AVOID * (D.view[id] || 0) / A.nspot[id]; if (d < bd) { bd = d; b = id; } }
      if (b) return b; v.want.length = 0;
    }
    if (v.shop === 1) { if (can('shop', v.c)) return 'shop'; v.shop = 0; }
    return 'exit';
  }
  function facing(c, k) { for (const n of NB[c]) if (st.g[n] === k) return n; return -1; }
  function finish(v) {
    const S = D.S, see = v.want0 ? Math.min(1, v.good / v.want0) : 0, crowd = v.T ? v.cr / v.T : 0, restOK = v.tired ? (v.rested ? 1 : 0) : 1, wcOK = v.wc === 3 ? 0 : 1;
    const sat = 100 * (K.S_SEE * see + K.S_CROWD * (1 - crowd) + K.S_REST * restOK + K.S_WC * wcOK + K.S_PRICE * priceOK());
    S.n++; S.sat += sat; S.T += v.T; S.crowdT += v.cr; S.want += v.want0; S.seen += v.seen; S.good += v.good;
    if (v.tired) { S.tired++; if (v.rested) S.restOK++; } if (v.wc) { S.wcNeed++; if (v.wc === 2) S.wcOK++; } if (v.shop === 2) S.shop++;
    if (v.in < 0) occ[v.c]--; v.done = true; v.sat = sat;
  }
  function stepV(v) {
    v.T++; v.p = v.c; v.mv = 0;
    if (v.in >= 0) { if (--v.dw <= 0) { v.in = -1; occ[v.c]++; v.tg = null; } return; }
    const cr = occ[v.c] > K.CAP_OK; if (cr) v.cr++;
    if (v.dw > 0) { v.dw--; if (v.dw === 0) { v.busy = 0; if (v.at) { D.view[v.at]--; v.at = null; } } return; }
    if (!v.tg) v.tg = pick(v);
    const f = A.fields[v.tg]; if (!f || f[v.c] < 0) { v.want = v.want.filter(x => x !== v.tg); v.tg = null; if (!A || A.reach[v.c] < 0) finish(v); return; }
    if (f[v.c] === 0) {
      const k = v.tg; v.tg = null;
      if (k === 'exit') { finish(v); return; }
      const fc = facing(v.c, k); v.face = fc;
      if (k === 'rest') { v.in = fc; occ[v.c]--; v.dw = K.REST_DW; v.st += K.REST_GAIN; v.rested++; return; }
      if (k === 'wc') { v.in = fc; occ[v.c]--; v.dw = K.WC_DW; v.wc = 2; return; }
      if (k === 'shop') { v.in = fc; occ[v.c]--; v.dw = K.SHOP_DW; v.shop = 2; return; }
      const q = cr ? K.Q_CROWD : 1, pe = D.per[k] || (D.per[k] = { v: 0, g: 0 });
      v.seen++; v.good += q; pe.v++; pe.g += q; v.dw = dwellOf(k); v.st -= v.dw * .5; v.busy = cr ? 2 : 1; v.at = k; D.view[k] = (D.view[k] || 0) + 1; v.want = v.want.filter(x => x !== k); return;
    }
    let nb = -1, bo = 1e9; for (const n of NB[v.c]) if (f[n] === f[v.c] - 1) { const o = occ[n] + D.r() * .9; if (o < bo) { bo = o; nb = n; } }
    if (nb < 0) return;
    if (occ[nb] >= K.CAP_MAX && v.wait < K.PATIENCE) { v.wait++; if (!cr) v.cr++; return; }
    v.wait = 0; occ[v.c]--; v.c = nb; occ[nb]++; v.st--; v.mv = 1;
  }
  function tick(anim) {
    while (D.ai < D.arr.length && D.arr[D.ai] <= D.t) { spawn(); D.ai++; }
    const vs = D.vs; for (let i = 0; i < vs.length; i++) if (!vs[i].done) stepV(vs[i]);
    let w = 0; for (let i = 0; i < vs.length; i++) { const v = vs[i]; if (!v.done) vs[w++] = v; else if (anim && !RM && fx.length < 50 && !VW.fx?.(v)) fx.push({ c: v.c, ch: v.sat >= 70 ? '♥' : v.sat >= 50 ? '♪' : '…', col: v.sat >= 70 ? '#e11d48' : v.sat >= 50 ? '#d97706' : '#64748b', life: 1, ox: v.ox }); }
    vs.length = w; if (w > D.S.peak) D.S.peak = w;
    D.t++;
    if (D.t >= K.DAY + 60) { for (const v of vs) finish(v); vs.length = 0; }
    if (D.t >= K.DAY && !vs.length) endDay();
  }
  function endDay() {
    const S = D.S, sc = score(S.n ? S : null), inc = (S.n * st.fee + S.shop * K.SHOP_YEN) / 10000, exp = K.BASE_RUN + A.up;
    Object.keys(D.per).forEach(k => { const t = st.tot[k] || (st.tot[k] = { v: 0, g: 0 }); t.v += D.per[k].v; t.g += D.per[k].g; });
    const rec = { d: st.dayNo + 1, n: S.n, pop: +sc.total.toFixed(1), sat: S.n ? +(S.sat / S.n).toFixed(1) : 0, crowd: S.T ? +(100 * S.crowdT / S.T).toFixed(1) : 0, inc: +inc.toFixed(2), exp: +exp.toFixed(2), shop: S.shop, peak: S.peak };
    st.money = +(st.money + inc - exp).toFixed(2); st.hist.push(rec); if (st.hist.length > 60) st.hist.shift();
    if (S.n) st.lastS = S; st.lastDay = rec; st.dayNo++; D.done = true; D = null; occ.fill(0); save(); domKey = ''; dirty = true;
    return rec;
  }
  function runDay(nFix) { if (!D) startDay(nFix); let g = 0; const d = st.dayNo; while (st.dayNo === d && g++ < K.DAY + 80) tick(false); return st.lastDay; }
  function relayout() {
    analyze();
    if (D) { occ.fill(0); D.vs = D.vs.filter(v => st.g[v.c] === 'path' && A.reach[v.c] >= 0); D.view = {}; D.vs.forEach(v => { v.at = null; v.tg = null; v.dw = 0; v.in = -1; v.busy = 0; v.p = v.c; v.want = v.want.filter(x => A.types.indexOf(x) >= 0); occ[v.c]++; }); }
    dirty = true; domKey = '';
  }

  // ---------- 置く・消す ----------
  function say(s) { $('hkNote').textContent = s; msgT = TT; }
  function placeAt(c, tool, quiet) {
    if (c < 0 || c >= NC) return false;
    if (c === ENT) { if (!quiet) say('入口は動かせません。入口から通路をつなげていきましょう。'); return false; }
    const cur = st.g[c];
    if (tool === 'erase' || cur === tool) { if (!cur) return false; st.money = +(st.money + TY[cur].cost * K.REFUND).toFixed(2); st.g[c] = ''; if (!quiet) { say(`${TY[cur].n}を消しました（${fmtMan(TY[cur].cost * K.REFUND)}もどりました）。`); beep(300, .05); } }
    else {
      const T = TY[tool]; if (!T) return false; const back = cur ? TY[cur].cost * K.REFUND : 0;
      if (st.money + back < T.cost) { if (!quiet) { say(`予算が足りません。${T.n}は${fmtMan(T.cost)}、今の予算は${fmtMan(st.money)}です。開館して入館料をためましょう。`); beep(160, .08); } return false; }
      st.money = +(st.money + back - T.cost).toFixed(2); st.g[c] = tool; if (!quiet) beep(T.ex ? 660 : 520, .05);
    }
    relayout(); save();
    if (!quiet && tool !== 'erase' && st.g[c] && st.g[c] !== 'path' && !A.ok[c]) say(`${TY[st.g[c]].n}を置きました。でも、まだ通路がつながっていません。となりに通路を置いて、入口までつなげましょう。`);
    else if (!quiet && st.g[c]) say(`${TY[st.g[c]].n}を置きました（${fmtMan(TY[st.g[c]].cost)}）。`);
    return true;
  }
  function resetAll(keepGrid) { st.g = keepGrid ? st.g : startGrid(); st.fee = K.FEE0; st.money = K.MONEY0; st.dayNo = 0; st.hist = []; st.tot = {}; st.lastS = null; st.lastDay = null; D = null; occ.fill(0); heat.fill(0); fx = []; st.play = false; relayout(); save(); }

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function beep(f, d) { if (!st.snd) return; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); const o = AC.createOscillator(), g = AC.createGain(); o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(.07, AC.currentTime); g.gain.exponentialRampToValueAtTime(.001, AC.currentTime + d + .08); o.connect(g); g.connect(AC.destination); o.start(); o.stop(AC.currentTime + d + .1); } catch (_) { } }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function poly(g, p, fill, stroke, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function line(g, p, col, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.strokeStyle = col; g.lineWidth = lw || 1; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
  function circ(g, x, y, r, fill, stroke, lw) { g.beginPath(); g.arc(x, y, r, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function ell(g, x, y, a, b, rot, fill) { g.beginPath(); g.ellipse(x, y, a, b, rot || 0, 0, TAU); g.fillStyle = fill; g.fill(); }
  function star(g, x, y, r, col) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, q = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fillStyle = col; g.fill(); }
  function twinkle(g, x, y, r, a) { g.globalAlpha = clamp(a, 0, 1); line(g, [x - r, y, x + r, y], '#fff', 1); line(g, [x, y - r, x, y + r], '#fff', 1); g.globalAlpha = 1; }
  // 館の中の絵は3D（view3d.js）がかく。ここは計算とグラフだけ
  function clock() { const m = Math.round(K.OPEN_H * 60 + (D ? Math.min(D.t, K.DAY) : 0)); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); }
  const PARTS = [['V', '種類の多さ', 'V_MAX', '#f59e0b'], ['M', '目玉展示', 'M_MAX', '#ef4444'], ['F', '動線', 'F_MAX', '#10b981'], ['C', '混雑の少なさ', 'C_MAX', '#3b82f6'], ['R', '休けい所など', null, '#8b5cf6'], ['P', '料金', 'P_MAX', '#ec4899']];
  const pmax = p => p[2] ? K[p[2]] : K.R_REST + K.R_WC + K.R_SHOP;
  function drawMeter(dt) {
    const [W, Hh, g] = fit($('hkMeter')), sc = score(curS()), tall = W < 520, k = RM ? 1 : clamp(dt * 5, 0, 1);
    if (sc.total > disp.pop + .4 && !RM) disp.spark = 1; disp.pop = lerp(disp.pop, sc.total, k); PARTS.forEach((p, i) => { disp.parts[i] = lerp(disp.parts[i], sc[p[0]], k); }); disp.spark = Math.max(0, disp.spark - dt * .8);
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#fffbeb'; g.fillRect(0, 0, W, Hh);
    const gw = tall ? W : W * .44, gh = tall ? Hh * .5 : Hh, cx = gw / 2, R = Math.min(gw * .4, gh * .62), cy = gh * .5 + R * .52;
    [[0, 40, '#fca5a5'], [40, 70, '#fde68a'], [70, 100, '#86efac']].forEach(([a, b, col]) => { g.beginPath(); g.arc(cx, cy, R, PI + PI * a / 100, PI + PI * b / 100); g.strokeStyle = col; g.lineWidth = R * .2; g.lineCap = 'butt'; g.stroke(); });
    for (let i = 0; i <= 10; i++) { const a = PI + PI * i / 10; line(g, [cx + Math.cos(a) * R * .86, cy + Math.sin(a) * R * .86, cx + Math.cos(a) * R * .78, cy + Math.sin(a) * R * .78], '#78350f', i % 5 ? 1 : 2); }
    g.fillStyle = '#78350f'; g.font = `700 ${Math.max(9, R * .1)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; [0, 50, 100].forEach(v => { const a = PI + PI * v / 100; g.fillText(v, cx + Math.cos(a) * R * .66, cy + Math.sin(a) * R * .66); });
    const na = PI + PI * clamp(disp.pop, 0, 100) / 100; line(g, [cx - Math.cos(na) * R * .08, cy - Math.sin(na) * R * .08, cx + Math.cos(na) * R * .84, cy + Math.sin(na) * R * .84], '#b91c1c', Math.max(2.5, R * .035)); circ(g, cx, cy, R * .08, '#3b2a1a');
    if (disp.spark > 0) for (let i = 0; i < 6; i++) { const a = na + (i - 2.5) * .22, rr2 = R * (1.02 + (1 - disp.spark) * .25); g.globalAlpha = disp.spark; star(g, cx + Math.cos(a) * rr2, cy + Math.sin(a) * rr2, R * .05, '#f59e0b'); } g.globalAlpha = 1;
    const sy = cy + R * .26, sr = Math.min(R * .13, gw * .05), st5 = disp.pop / 20;
    for (let i = 0; i < 5; i++) { const x = cx + (i - 2) * sr * 2.3; star(g, x, sy, sr, '#e5e7eb'); const f = clamp(st5 - i, 0, 1); if (f > 0) { g.save(); g.beginPath(); g.rect(x - sr, sy - sr, sr * 2 * f, sr * 2); g.clip(); star(g, x, sy, sr, '#f59e0b'); g.restore(); } }
    g.fillStyle = '#78350f'; g.font = `900 ${R * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(Math.round(disp.pop) + '点', cx, cy - R * .3);
    g.font = `700 ${Math.max(10, R * .11)}px ${FONT}`; g.fillText('人気度', cx, cy - R * .54);
    const bx = tall ? 14 : gw + 6, bw = (tall ? W : W - gw) - 28, by0 = tall ? gh + 4 : Hh * .08, bh = ((tall ? Hh - gh : Hh * .86) - 6) / 6, fs = clamp(bh * .36, 10, 13.5);
    PARTS.forEach((p, i) => {
      const y = by0 + i * bh, mx = pmax(p), v = disp.parts[i]; g.fillStyle = '#44403c'; g.font = `800 ${fs}px ${FONT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(p[1], bx, y + bh * .28);
      g.textAlign = 'right'; g.fillText(`${v.toFixed(1)} / ${mx}`, bx + bw, y + bh * .28);
      g.fillStyle = '#f1f5f9'; rr(g, bx, y + bh * .52, bw, bh * .3, bh * .15); g.fill(); const fw = bw * clamp(v / mx, 0, 1); if (fw > 1) { g.fillStyle = p[3]; rr(g, bx, y + bh * .52, Math.max(fw, bh * .3), bh * .3, bh * .15); g.fill(); }
    });
  }
  function drawHist() {
    const [W, Hh, g] = fit($('hkHist')), h = st.hist.slice(-30); g.clearRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hh);
    if (!h.length) { g.fillStyle = '#64748b'; g.font = `700 13px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('開館すると、ここに毎日の記録が出ます', W / 2, Hh / 2); return; }
    const L = 36, Rr = 34, T = 22, B = 22, pw = W - L - Rr, ph = Hh - T - B, mx = Math.max(50, ...h.map(d => d.n)), nice = Math.ceil(mx / 50) * 50, bw = pw / Math.max(h.length, 10);
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.font = `700 10px ${FONT}`; g.textBaseline = 'middle';
    for (let i = 0; i <= 4; i++) { const y = T + ph * (1 - i / 4); g.beginPath(); g.moveTo(L, y); g.lineTo(L + pw, y); g.stroke(); g.fillStyle = '#b45309'; g.textAlign = 'right'; g.fillText(Math.round(nice * i / 4), L - 4, y); g.fillStyle = '#1d4ed8'; g.textAlign = 'left'; g.fillText(25 * i, L + pw + 4, y); }
    h.forEach((d, i) => { const x = L + i * bw, bh2 = ph * d.n / nice; g.fillStyle = ((d.d - 1) % 7 >= 5) ? '#f59e0b' : '#fcd34d'; g.fillRect(x + bw * .15, T + ph - bh2, bw * .7, bh2); });
    g.beginPath(); h.forEach((d, i) => { const x = L + (i + .5) * bw, y = T + ph * (1 - d.pop / 100); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.strokeStyle = '#1d4ed8'; g.lineWidth = 2; g.lineJoin = 'round'; g.stroke();
    h.forEach((d, i) => { circ(g, L + (i + .5) * bw, T + ph * (1 - d.pop / 100), 2.4, '#1d4ed8'); });
    g.fillStyle = '#44403c'; g.textAlign = 'center'; g.textBaseline = 'top'; const stp = Math.ceil(h.length / 8); h.forEach((d, i) => { if (i % stp === 0 || i === h.length - 1) g.fillText(d.d + '日', L + (i + .5) * bw, T + ph + 5); });
    g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#b45309'; g.fillText('■ 来館者数（人）こい色は土日', L, 10); g.textAlign = 'right'; g.fillStyle = '#1d4ed8'; g.fillText('● 人気度（点）', W - 6, 10);
  }

  // ---------- 文字の表示 ----------
  const fmtMan = v => (Math.round(v * 10) / 10).toLocaleString('ja-JP', { maximumFractionDigits: 1 }) + '万円';
  const starTxt = p => { const n = clamp(Math.round(p / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  function crowdNow() { if (!D || !D.vs.length) return null; let n = 0, m = 0; for (const v of D.vs) { if (v.in >= 0) continue; m++; if (occ[v.c] > K.CAP_OK) n++; } return m ? 100 * n / m : 0; }
  const crowdLab = p => p < 8 ? 'すいている' : p < 22 ? 'ふつう' : p < 40 ? '混んでいる' : '大こんざつ';
  function rankRows() {
    const m = {}; Object.keys(st.tot).forEach(k => { if (TY[k]) m[k] = { v: st.tot[k].v, g: st.tot[k].g }; }); if (D) Object.keys(D.per).forEach(k => { const o = m[k] || (m[k] = { v: 0, g: 0 }); o.v += D.per[k].v; o.g += D.per[k].g; });
    return Object.keys(m).filter(k => m[k].v > 0).map(k => ({ id: k, n: TY[k].n, e: TY[k].e, v: m[k].v, good: Math.round(100 * m[k].g / m[k].v) })).sort((a, b) => b.v - a.v);
  }
  function advice(sc) {
    if (!A.nEx) return '展示がまだありません。パレットから展示をえらんで置きましょう。';
    if (!A.types.length) return '展示に通路がつながっていません。展示のとなりに通路を置いて、入口までつなげましょう。';
    if (A.nUn) return `通路がつながっていない展示が${A.nUn}こあります（赤い「！」）。となりに通路を置きましょう。`;
    const lack = PARTS.map(p => ({ p, r: sc[p[0]] / pmax(p) })).sort((a, b) => a.r - b.r)[0];
    const tip = { V: '展示の種類をふやすと、点が上がります。', M: '目玉になる展示（恐竜の骨格・体験コーナー・宇宙など）を置くと、点が上がります。', F: '見たい展示を回りきれていません。休けい所を置くか、展示を入口の近くにまとめましょう。',
      C: '通路が混んでいます。通路を2列にする、人気の展示をはなす、同じ種類をもう1つ置く、などをためしましょう。', R: !A.has.rest ? '休けい所がありません。つかれた人が帰ってしまいます。' : !A.has.wc ? 'トイレを置くと、点が上がります。' : !A.has.shop ? '売店を置くと、点と収入がふえます。' : '休けい所が遠いようです。まん中あたりにも置いてみましょう。',
      P: '入館料が、今の展示にくらべて高いようです。下げるか、展示をふやしましょう。' }[lack.p[0]];
    return `いちばんのばせるのは「${lack.p[1]}」。${tip}`;
  }
  function renderDom() {
    const S = curS(), sc = score(S), ld = st.lastDay, cn = crowdNow(), liveN = D ? D.S.n + D.vs.length : null;
    const key = [sc.total.toFixed(1), st.money, st.dayNo, st.fee, D ? D.S.n : -1, D ? D.vs.length : -1, cn == null ? -1 : Math.round(cn), st.tool, st.play, st.speed, st.snd, A.nUn, A.types.length].join('|');
    if (key === domKey) return; domKey = key;
    $('sPop').textContent = starTxt(sc.total); $('sPopS').textContent = `${sc.total.toFixed(1)}点（100点満点）`;
    $('sVis').textContent = D ? `${liveN}人` : ld ? `${ld.n}人` : '―'; $('sVisS').textContent = D ? `今日これまで（予想 ${D.N}人）` : ld ? `${ld.d}日目の合計` : '開館すると出ます';
    const satV = (D && D.S.n) ? D.S.sat / D.S.n : ld ? ld.sat : null; $('sSat').textContent = satV == null ? '―' : `${satV.toFixed(0)}%`; $('sSatS').textContent = satV == null ? '帰る人の気持ち' : satV >= 75 ? 'とても満足' : satV >= 60 ? 'まあ満足' : satV >= 45 ? 'ふつう' : 'ざんねん…';
    const cv = cn != null ? cn : ld ? ld.crowd : null; $('sCrowd').textContent = cv == null ? '―' : crowdLab(cv); $('sCrowdS').textContent = cv == null ? '混んだ所にいる人の割合' : `${cn != null ? '今、混んだマスにいる人' : '混んだ時間の割合'} ${cv.toFixed(0)}%`;
    $('mMoney').textContent = fmtMan(st.money); $('mMoney').style.color = st.money < 0 ? '#dc2626' : '';
    $('mIn').textContent = ld ? fmtMan(ld.inc) : '―'; $('mInS').textContent = ld ? `入館料＋売店（${ld.shop}人）` : '入館料＋売店';
    $('mOut').textContent = ld ? fmtMan(ld.exp) : fmtMan(K.BASE_RUN + A.up); $('mOutS').textContent = `運営費${K.BASE_RUN}万＋維持費${(Math.round(A.up * 100) / 100)}万`;
    const net = ld ? ld.inc - ld.exp : null; $('mNet').textContent = net == null ? '―' : (net >= 0 ? '＋' : '−') + fmtMan(Math.abs(net)); $('mNet').style.color = net != null && net < 0 ? '#dc2626' : ''; $('mNetS').textContent = net == null ? '収入−支出' : net >= 0 ? '黒字' : '赤字';
    $('hkFeeV').textContent = st.fee === 0 ? '無料' : st.fee.toLocaleString('ja-JP') + '円';
    $('hkFeeS').textContent = A.types.length ? `今の展示だと、ちょうどいい料金のめやすは ${Math.round(A.fair).toLocaleString('ja-JP')}円。なっとく度 ${(priceOK() * 100).toFixed(0)}%（設定・めやす）` : '展示を置くと、ちょうどいい料金のめやすが出ます。';
    $('hkPlay').textContent = st.play ? '⏸ 止める' : (D ? '▶ つづきを見る' : '▶ 開館する');
    $('hkSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('hkSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    document.querySelectorAll('#hkTools button').forEach(b => { const on = b.dataset.v === st.tool; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    document.querySelectorAll('#hkSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    const T = TY[st.tool]; $('hkToolInfo').innerHTML = st.tool === 'erase' ? '<b>🧹 けす</b>：タップした所のものを消します（費用の半分がもどります）。' : `<b>${T.e} ${T.n}</b>：置く費用 ${T.cost}万円・1日の維持費 ${T.up}万円${T.ex ? `・人気の点 ${T.a}点（${T.cat}）` : T.id === 'path' ? '・来館者が歩く所' : T.id === 'rest' ? '・つかれた人が休める' : T.id === 'shop' ? `・帰りに買い物（1人${K.SHOP_YEN}円）` : '・行きたい人が使える'}`;
    if (TT - msgT > 6 || !$('hkNote').textContent) $('hkNote').textContent = advice(sc);
    $('hkBreak').innerHTML = '<table><thead><tr><th>項目</th><th>点</th><th>満点</th></tr></thead><tbody>' + PARTS.map(p => `<tr><td>${p[1]}</td><td>${sc[p[0]].toFixed(1)}</td><td>${pmax(p)}</td></tr>`).join('') + `<tr><td><b>合計（人気度）</b></td><td><b>${sc.total.toFixed(1)}</b></td><td>100</td></tr></tbody></table>`;
    const rk = rankRows(); $('hkRank').innerHTML = rk.length ? '<ol class="hk-rank">' + rk.map((r, i) => `<li><i>${i + 1}位</i><span><b>${r.e} ${r.n}</b><em>${r.v.toLocaleString('ja-JP')}人が見た・ゆっくり見られた ${r.good}%</em></span><span class="bar"><u style="width:${Math.max(3, 100 * r.v / rk[0].v).toFixed(1)}%"></u></span></li>`).join('') + '</ol>' : '<div class="hk-empty">開館すると、展示ごとの人気ランキングが出ます。</div>';
    const tv = st.hist.reduce((a, b) => a + b.n, 0); $('hkEnd').innerHTML = st.hist.length ? `<b>${st.dayNo}日間</b>で、のべ <b>${tv.toLocaleString('ja-JP')}人</b> が来館しました。今の人気度は <b>${starTxt(sc.total)} ${sc.total.toFixed(1)}点</b>、展示は <b>${A.types.length}種類</b>、予算は <b>${fmtMan(st.money)}</b> です。${advice(sc)}` : `まだ開館していません。「▶ 開館する」をおすと、来館者がやって来ます。${advice(sc)}`;
    drawHist();
  }

  // ---------- 動かす ----------
  let last = 0;
  function loop(ts) {
    const dt = Math.min(.1, (ts - last) / 1000 || .016); last = ts; TT += dt;
    if (st.play) {
      if (!D) startDay(); acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed); let n = 0;
      while (acc >= 1 && n++ < 240) { acc -= 1; if (!D) startDay(); const d0 = st.dayNo; tick(true); if (st.dayNo !== d0) { const r = st.lastDay; say(`${r.d}日目がおわりました：来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%・収支 ${(r.inc - r.exp) >= 0 ? '＋' : '−'}${fmtMan(Math.abs(r.inc - r.exp))}`); beep(880, .12); } }
      if (acc > 1) acc = 1; if (!D) startDay();
    }
    const hk = RM ? 1 : clamp(dt * 4, 0, 1); for (let c = 0; c < NC; c++) heat[c] = lerp(heat[c], D ? occ[c] : 0, hk);
    for (const f of fx) f.life -= dt * 1.1; fx = fx.filter(f => f.life > 0);
    drawMeter(dt); renderDom();
    requestAnimationFrame(loop);
  }

  // ---------- そうさ ----------
  const tb = $('hkTools'), mk = (v, label, cost) => `<button type="button" data-v="${v}" aria-pressed="false">${label}${cost != null ? `<small>${cost}万</small>` : ''}</button>`;
  tb.innerHTML = '<span class="hk-lab">通路・しせつ</span>' + FAC.map(f => mk(f.id, `${f.e} ${f.n}`, f.cost)).join('') + mk('erase', '🧹 けす') + '<span class="hk-lab">展示（14種類）</span>' + EX.map(e => mk(e.id, `${e.e} ${e.n}`, e.cost)).join('');
  tb.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.tool = b.dataset.v; domKey = ''; msgT = -99; });
  $('hkSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.v; domKey = ''; });
  $('hkFee').addEventListener('input', e => { st.fee = +e.target.value; domKey = ''; save(); });
  $('hkPlay').addEventListener('click', () => { st.play = !st.play; domKey = ''; beep(600, .06); });
  function skip(n) { st.play = false; let v = 0, r = null; for (let i = 0; i < n; i++) { r = runDay(); v += r.n; } say(n === 1 ? `${r.d}日目がおわりました：来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%` : `${n}日進めました：のべ ${v.toLocaleString('ja-JP')}人が来館。さいごの日は 来館者 ${r.n}人・人気度 ${r.pop}点・満足度 ${r.sat.toFixed(0)}%`); beep(880, .12); domKey = ''; }
  $('hkD1').addEventListener('click', () => skip(1)); $('hkD7').addEventListener('click', () => skip(7)); $('hkD30').addEventListener('click', () => skip(30));
  $('hkSnd').addEventListener('click', () => { st.snd = !st.snd; domKey = ''; beep(700, .08); });
  function twice(id, label, fn) { let armed = 0; $(id).addEventListener('click', () => { const b = $(id); if (Date.now() - armed < 3500) { armed = 0; b.textContent = label; fn(); } else { armed = Date.now(); b.textContent = 'もう一度おすと実行します'; setTimeout(() => { if (armed && Date.now() - armed >= 3400) { armed = 0; b.textContent = label; } }, 3500); } }); }
  twice('hkClear', '🧹 ぜんぶ消す（通路も）', () => { for (let c = 0; c < NC; c++) if (c !== ENT && st.g[c]) { st.money += TY[st.g[c]].cost * K.REFUND; st.g[c] = ''; } st.money = +st.money.toFixed(2); relayout(); save(); say('ぜんぶ消しました（費用の半分がもどりました）。入口から通路を置いていきましょう。'); });
  twice('hkRe', '↩ はじめから', () => { resetAll(false); $('hkFee').value = st.fee; say('はじめの博物館にもどしました。'); });
  window.addEventListener('resize', () => { dirty = true; domKey = ''; });

  // ---------- シェア ----------
  function shareText() { const sc = score(curS()), ld = st.lastDay; return `🏛 わたしの博物館：人気度${starTxt(sc.total)} ${sc.total.toFixed(0)}点${ld ? `・1日の来館者 ${ld.n}人・満足度 ${ld.sat.toFixed(0)}%` : ''}（展示${A.types.length}種類）。展示と通路をならべて、人気の博物館を作ろう！`; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  analyze(); $('hkFee').value = st.fee; st.play = !RM; disp.pop = score(curS()).total;
  requestAnimationFrame(loop);
  const brk = () => { const s = score(curS()); return { total: +s.total.toFixed(2), stars: +s.stars.toFixed(2), variety: +s.V.toFixed(2), star: +s.M.toFixed(2), flow: +s.F.toFixed(2), crowd: +s.C.toFixed(2), rest: +s.R.toFixed(2), price: +s.P.toFixed(2), rates: s.r }; };
  Object.assign(g, { CFG, K, COLS, ROWS, NC, NB, TY, EX, FAC, ENT, WD, st, placeAt, resetAll, score, curS, clock, starTxt, relayout, startDay, runDay, tick, shareText, startGrid, redo() { domKey = ''; }, fresh() { D = null; occ.fill(0); acc = 0; }, setAcc(v) { acc = v; }, getDay: () => ({ D, occ: occ.slice(), acc }), putDay(o) { D = o.D; occ.set(o.occ); acc = o.acc; fx = []; } });
  const RO = { A: () => A, D: () => D, occ: () => occ, heat: () => heat, acc: () => acc, TT: () => TT, RM: () => RM }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] });
  window.__t = {
    CFG,
    // place(x, y, type)：type は 'path' 'rest' 'shop' 'wc' か展示のid（'dino' など）。'erase' で消す。予算が足りないと false
    place(x, y, type) { const c = y * COLS + x; if (type !== 'erase' && st.g[c] === type) return true; return placeAt(c, type, true); },   // 画面のタップとちがい、同じものを重ねても消えない
    remove(x, y) { return placeAt(y * COLS + x, 'erase', true); },
    clear() { for (let c = 0; c < NC; c++) if (c !== ENT) st.g[c] = ''; relayout(); save(); return this.s; },
    // set({money, fee, seed, speed, play, tool, sound})
    set(o) { o = o || {}; if (o.money != null) st.money = +o.money; if (o.fee != null) { st.fee = clamp(+o.fee, 0, 2000); $('hkFee').value = st.fee; } if (o.seed != null) st.seed = o.seed | 0; if (o.speed != null) st.speed = +o.speed; if (o.play != null) st.play = !!o.play; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.sound != null) st.snd = !!o.sound; domKey = ''; save(); return this.s; },
    // run(days, {visitors})：早送り。visitors を入れると、1日の来館者数をその数に固定（くらべる実験用）
    run(days, o) { st.play = false; const out = []; for (let i = 0; i < Math.max(1, days | 0); i++) out.push(runDay(o && o.visitors != null ? o.visitors : null)); const r = out[out.length - 1], b = brk(); domKey = ''; return { popularity: b.total, stars: b.stars, visitors: r.n, satisfaction: r.sat, crowd: r.crowd, money: st.money, breakdown: b, days: out }; },
    score() { return brk(); },
    reset(keepGrid) { resetAll(!!keepGrid); $('hkFee').value = st.fee; return this.s; },
    get s() { return { day: st.dayNo + 1, money: st.money, fee: st.fee, fair: Math.round(A.fair), tool: st.tool, play: st.play, speed: st.speed, sound: st.snd, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS, entrance: [ENT % COLS, (ENT / COLS) | 0],
      types: A.types.slice(), exhibits: A.nEx, unreachable: A.nUn, has: Object.assign({}, A.has), upkeep: +A.up.toFixed(2), inside: D ? D.vs.length : 0, clock: clock(), lastDay: st.lastDay, hist: st.hist.slice(), ranking: rankRows(), score: brk(), share: shareText() }; },
  };
})();
