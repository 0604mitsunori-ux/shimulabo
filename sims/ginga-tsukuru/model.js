// 銀河のモデル・時間・下のつまみとグラフ（元のページのプログラム。scripts/renew_ginga_tsukuru.py が作る）
export const g = {};
(() => {
  const C = {"G": 43009.1, "KPC_LY": 3261.56, "T_UNIT": 9.7779, "SUN_R": 7.9103251204944875, "SUN_R_LY": 25800, "SUN_V": 227, "R_MW": 15.330087442818774, "S_LIST": [20, 30, 50, 80, 100, 150, 200, 300, 500, 800, 1000, 1500, 2000, 3000, 4000], "S_MW": 2000, "M_MW": 5.7, "GAS_F": 0.35, "MW_P": {"si": 12, "spin": 70, "bulge": 18, "gas": 40, "arms": 4, "bar": true, "dm": 100, "lumpy": 20}, "E_SPIN": 35, "S0_GAS": 15, "B_A": 45, "B_B": 20, "IRR_L": 60, "IRR_S": 300, "RC0": 5.0, "V0SQ": 32530.378112844497, "T_CLOUD": 2.0, "T_COL": 7.0, "T_DONE": 13.0, "C0": 3.0, "SEED": 20261215};
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const G = C.G, TU = C.T_UNIT, LY = C.KPC_LY, SL = C.S_LIST, TD = C.T_DONE;

  // ---------- 銀河のモデル（出どころと設定は記事の「参考にした資料」） ----------
  const P = Object.assign({}, C.MW_P);   // si, spin, bulge, gas, arms, bar, dm, lumpy
  function classify(p) {
    p = p || P;
    if (p.lumpy >= C.IRR_L && SL[p.si] <= C.IRR_S) return 'Irr';
    if (p.spin < C.E_SPIN) return 'E' + clamp(Math.round(7 * p.spin / C.E_SPIN), 0, 7);
    if (p.gas < C.S0_GAS) return p.bar ? 'SB0' : 'S0';
    return (p.bar ? 'SB' : 'S') + (p.bulge >= C.B_A ? 'a' : p.bulge >= C.B_B ? 'b' : 'c');
  }
  const kindOf = t => t === 'Irr' ? '不規則銀河' : t[0] === 'E' ? '楕円銀河' : t.indexOf('0') > 0 ? 'レンズ状銀河' : t.indexOf('SB') === 0 ? '棒渦巻銀河' : '渦巻銀河';
  function model(p) {
    const S = SL[p.si], type = classify(p), ell = type[0] === 'E', irr = type === 'Irr', len = type.indexOf('0') > 0 && !ell;
    const q = Math.cbrt(S / C.S_MW), fs = .6 + .4 * p.spin / C.MW_P.spin, Rout = C.R_MW * q * fs;
    const Mstar = C.M_MW * S / C.S_MW, Mgas = C.GAS_F * p.gas / 100 * Mstar;
    let Mb, Md, ab, ad;
    if (ell) { Mb = Mstar + Mgas; Md = 0; ab = Rout / 5; ad = 1; }
    else { Mb = p.bulge / 100 * Mstar; Md = Mstar - Mb + Mgas; ab = .5 * q * (1 + p.bulge / 100); ad = Rout / (irr ? 2 : 4.38); }
    const M = { S, type, ell, irr, len, q, Rout, Mstar, Mgas, Mb, Md, ab, ad, rc: C.RC0 * q, v0sq: p.dm / 100 * C.V0SQ * q * q };
    const spiral = !ell && !irr && !len;
    M.spiral = spiral; M.m = p.arms; M.bar = !!p.bar && !ell && !irr;
    M.Amax = spiral ? Math.min(.85, .35 + .5 * p.gas / 100) : 0;                    // うでのこさ（設定）
    M.pitch = (26 - 20 * Math.min(1, p.bulge / 60)) * RAD; M.cot = 1 / Math.tan(M.pitch);   // うでの開きぐあい（設定）
    M.Rbar = .26 * Rout; M.Rin = M.bar ? M.Rbar : .14 * Rout; M.Rcr = .62 * Rout;      // 棒の長さ、うでのはじまり、波と星が同じ速さで回る場所（設定）
    M.Op = vparts(M, M.Rcr).tot / M.Rcr / TU;                                          // うずまきの形が回る速さ rad/億年
    const sn = clamp((p.spin - C.E_SPIN) / (100 - C.E_SPIN), 0, 1);
    M.hz = Rout * (irr ? .12 : lerp(.1, .022, sn) * (len ? 1.3 : 1));                  // 円盤の厚み（設定）
    M.eccS = irr ? .12 : lerp(.13, .035, sn);
    M.qflat = ell ? 1 - .1 * (7 * p.spin / C.E_SPIN) : .7;                              // まるい部分のつぶれ方
    M.fy = (spiral || irr) ? .08 + .4 * p.gas / 100 : .02 * p.gas / 100;                // 若い星になれる点の割合（設定）
    M.fh = (spiral || irr) ? .006 + .03 * p.gas / 100 : 0;                             // 星雲になれる点の割合（設定）
    M.N = (matchMedia('(pointer: coarse)').matches ? 26000 : 40000) + 1400 * p.si;
    return M;
  }
  function vparts(M, r) {
    const r2 = r * r, vb = G * M.Mb * r2 / Math.pow(r2 + M.ab * M.ab, 1.5), vd = G * M.Md * r2 / Math.pow(r2 + M.ad * M.ad, 1.5), vh = M.v0sq * r2 / (r2 + M.rc * M.rc);
    return { vis: Math.sqrt(vb + vd), dark: Math.sqrt(vh), tot: Math.sqrt(vb + vd + vh) };
  }

  // ---------- 時間（早送りの場面わけ） ----------
  const cOf = t => 1 + (C.C0 - 1) * (1 - sm((t - C.T_CLOUD) / (C.T_COL - C.T_CLOUD)));   // 雲の大きさ（できあがり＝1）
  const TH = [0]; { const h = .05; for (let k = 1; k <= Math.round(TD / h); k++) { const c = cOf((k - .5) * h); TH.push(TH[k - 1] + h / (c * c)); } }
  // ちぢむと速く回る（角運動量をたもつ）ので、回った角度は ∫ dt / c² に比例する
  function theta(t) { if (t <= 0) return 0; if (t >= TD) return TH[TH.length - 1] + (t - TD); const x = t / .05, k = Math.floor(x); return lerp(TH[k], TH[k + 1], x - k); }
  function glob(t) {
    const c = cOf(t), Th = theta(t);
    return { t, c, Th, F: sm((t - 4.5) / 4), A: M.Amax * sm((t - 8) / 4.5), An: sm((t - 8) / 4.5), B: M.bar ? sm((t - 8.5) / 4) : 0, SF: sm((t - 2.5) / 6), phiP: M.Op * Th };
  }
  const stageOf = t => t < C.T_CLOUD ? 0 : t < 5.5 ? 1 : t < 8.5 ? 2 : t < TD ? 3 : 4;
  function stageNames() {
    if (M.ell) return ['① ガスの雲', '② ちぢんで少し回る', '③ まるくまとまる', '④ 星が年をとる', '⑤ できあがり'];
    if (M.irr) return ['① ガスの雲', '② ちぢんで速く回る', '③ かたまりに分かれる', '④ あちこちで星が生まれる', '⑤ できあがり'];
    if (M.len) return ['① ガスの雲', '② ちぢんで速く回る', '③ 円盤になる', '④ うでができない', '⑤ できあがり'];
    return ['① ガスの雲', '② ちぢんで速く回る', '③ 円盤になる', '④ うでができる', '⑤ できあがり'];
  }

  // ---------- 点（星）を用意する ----------
  const st = { t: 0, play: true, speed: 1, tilt: 52 * RAD, az: .6, halo: false, lite: false, name: '', dragged: false, calm: !!(MQ && MQ.matches) };
  let M = null, N = 0, NB = 0, A = null, clumps = [], puffIdx = [], buckets = [];
  function alloc(n) {
    const f = () => new Float32Array(n);
    A = { n, Rf: f(), ph0: f(), om: f(), ecc: f(), kap: f(), eps: f(), zf: f(), nu: f(), zph: f(), zc: f(), f1: f(), f2: f(), f3: f(), f4: f(), f5: f(), f6: f(), armW: f(), barW: f(), lnR: f(), sz: f(), vt: f(),
      kind: new Uint8Array(n), cls: new Uint8Array(n), bright: new Uint8Array(n), wx: f(), wy: f(), wz: f(), ai: f(), sx: f(), sy: f() };
  }
  function build() {
    M = model(P); N = M.N; if (!A || A.n !== N) alloc(N);
    const r = rng(C.SEED), rc = rng(C.SEED + 7), L = P.lumpy / 100, NC = 7, Rout = M.Rout;
    clumps = []; for (let j = 0; j < NC; j++) { const Rc = Rout * (.12 + .68 * rc()), ph = TAU * rc(), sig = Rout * (.07 + .1 * rc()); clumps.push({ Rc, ph, sig, om: vparts(M, Rc).tot / Rc / TU }); }
    NB = M.ell ? N : Math.round(N * (M.irr ? .04 : Math.max(.03, P.bulge / 100)));
    const u = new Float64Array(16), h = Rout / (M.irr ? 1.8 : 4.2), prog = M.ell ? clamp(P.spin / C.E_SPIN, 0, 1) : .6;
    for (let i = 0; i < N; i++) {
      for (let k = 0; k < 16; k++) u[k] = r();
      const g1 = Math.sqrt(-2 * Math.log(u[8] + 1e-9)) * Math.cos(TAU * u[9]), g2 = Math.sqrt(-2 * Math.log(u[8] + 1e-9)) * Math.sin(TAU * u[9]);
      A.bright[i] = u[14] < .06 ? 1 : 0; A.sz[i] = 1.05 + .75 * u[15]; A.armW[i] = 0; A.barW[i] = 0; A.lnR[i] = 0;
      if (i < NB) {                                   // まるい部分（バルジ・楕円銀河）：かたむいた輪の上を回る
        const rr = Math.max(.02 * Rout, M.ab / Math.sqrt(Math.pow(.004 + .936 * u[0], -2 / 3) - 1));
        let ct = 2 * u[1] - 1, stn = Math.sqrt(1 - ct * ct), pn = TAU * u[2], nx = stn * Math.cos(pn), ny = stn * Math.sin(pn), nz = ct;
        if (nz < 0 && u[3] < prog) { nx = -nx; ny = -ny; nz = -nz; }
        let ax = -ny, ay = nx, az = 0, al = Math.hypot(ax, ay); if (al < 1e-4) { ax = 1; ay = 0; al = 1; } ax /= al; ay /= al;
        const bx = ny * az - nz * ay, by = nz * ax - nx * az, bz = nx * ay - ny * ax;
        A.kind[i] = 2; A.sz[i] = .75 + .45 * u[15]; A.Rf[i] = rr; A.ph0[i] = TAU * u[4]; A.om[i] = vparts(M, rr).tot / rr / TU * .75;
        A.f1[i] = ax; A.f2[i] = ay; A.f3[i] = az; A.f4[i] = bx; A.f5[i] = by; A.f6[i] = bz;
        A.cls[i] = u[5] < .55 ? 0 : u[5] < .9 ? 1 : 2; A.vt[i] = vparts(M, rr).tot * .75 * Math.abs(nz) * (nz >= 0 ? 1 : -1);
        continue;
      }
      let R = -h * Math.log((1 - u[0] * .999) * (1 - u[1] * .999)); if (R > Rout) R = Rout * Math.sqrt(u[6]); R = Math.max(R, .02 * Rout);
      const cl = Math.floor(u[7] * NC) % NC;
      if (M.irr && u[11] < .3 + .6 * L) {             // 不規則銀河：星のかたまり
        const K = clumps[cl]; A.kind[i] = 4; A.Rf[i] = K.Rc; A.ph0[i] = K.ph; A.om[i] = K.om;
        A.f1[i] = g1 * K.sig; A.f2[i] = g2 * K.sig; A.f3[i] = (2 * u[10] - 1) * K.sig * .7; A.zc[i] = (2 * u[10] - 1) * Rout * .8;
        A.cls[i] = u[13] < .5 + .4 * P.gas / 100 ? 4 : 3; A.f4[i] = u[12] < M.fy + .2 ? 1 : 0; A.f5[i] = u[12] > 1 - M.fh * 2 ? 1 : 0; A.vt[i] = K.om * TU * K.Rc;
        continue;
      }
      const vc = vparts(M, R).tot, kd = .94 + .06 * u[3];
      A.kind[i] = 0; A.Rf[i] = R; A.om[i] = vc / R / TU * kd; A.vt[i] = vc * kd;
      A.ph0[i] = u[5] < L * .8 ? clumps[cl].ph + g1 * .38 : TAU * u[2];      // はじめの雲のむら
      A.ecc[i] = Math.min(.3, Math.abs(g1) * M.eccS); A.kap[i] = 1.41 * A.om[i]; A.eps[i] = TAU * u[4];
      A.zf[i] = g2 * M.hz; A.nu[i] = 2.3 * A.om[i]; A.zph[i] = TAU * u[5];
      A.zc[i] = (2 * u[10] - 1) * Math.sqrt(Math.max(.04 * Rout * Rout, 1.1 * Rout * Rout - R * R));
      A.f4[i] = u[11] < M.fy ? 1 : 0;                                         // 若い青い星になれる
      A.f5[i] = (u[12] < M.fh && R > M.Rin && R < .92 * Rout) ? 1 : 0;           // 赤い星雲になれる
      A.cls[i] = u[13] < .5 ? 3 : u[13] < .8 ? 4 : u[13] < .93 ? 1 : 2;
      if (M.spiral) { A.armW[i] = R <= M.Rin ? 0 : sm((R - M.Rin) / (.45 * M.Rin + .04 * Rout)); A.lnR[i] = Math.log(Math.max(R, M.Rin) / M.Rin) * M.cot; }
      if (M.bar) A.barW[i] = 1 - sm((R - .7 * M.Rbar) / (.6 * M.Rbar));
    }
    buckets = [[], [], [], [], []]; for (let i = 0; i < N; i++) buckets[A.cls[i]].push(i);
    puffIdx = []; const stp = Math.max(1, Math.floor((N - NB) / 44)); for (let i = NB; i < N; i += stp) puffIdx.push(i);
    if (!puffIdx.length) { const s2 = Math.max(1, Math.floor(N / 44)); for (let i = 0; i < N; i += s2) puffIdx.push(i); }
    binCache = null; dirty.main = dirty.curve = true; domKey = ''; dwBuild();
  }

  // ---------- 絵の部品 ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x, d];
  }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(6,10,30,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
  }
  function sprite(r, g, b, soft) {
    const s = document.createElement('canvas'); s.width = s.height = 48; const p = s.getContext('2d'), gr = p.createRadialGradient(24, 24, 0, 24, 24, 24);
    if (soft) { gr.addColorStop(0, `rgba(${r},${g},${b},.55)`); gr.addColorStop(.45, `rgba(${r},${g},${b},.22)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`); }
    else { gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.18, `rgba(${r},${g},${b},.85)`); gr.addColorStop(.5, `rgba(${r},${g},${b},.22)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`); }
    p.fillStyle = gr; p.fillRect(0, 0, 48, 48); return s;
  }
  const SP_GAS1 = sprite(160, 110, 255, true), SP_GAS2 = sprite(255, 110, 150, true);
  const CLS = [[255, 222, 170], [255, 190, 130], [255, 150, 120], [255, 244, 225], [214, 226, 255]], GASC = [176, 124, 255];
  function makeBg(W, Hh, d) {
    const b = document.createElement('canvas'); b.width = Math.round(W * d); b.height = Math.round(Hh * d); const c = b.getContext('2d'); c.setTransform(d, 0, 0, d, 0, 0);
    const g = c.createRadialGradient(W / 2, Hh / 2, 0, W / 2, Hh / 2, Math.max(W, Hh) * .75); g.addColorStop(0, '#0b1030'); g.addColorStop(.55, '#060819'); g.addColorStop(1, '#02030a'); c.fillStyle = g; c.fillRect(0, 0, W, Hh);
    const r = rng(4242), k = Math.min(W, Hh) / 420;
    for (let i = 0; i < 4; i++) { const x = r() * W, y = r() * Hh, rx = (6 + r() * 9) * k, an = r() * Math.PI; c.save(); c.translate(x, y); c.rotate(an); c.scale(1, .3 + r() * .4); const gg = c.createRadialGradient(0, 0, 0, 0, 0, rx); gg.addColorStop(0, 'rgba(200,200,255,.28)'); gg.addColorStop(1, 'rgba(200,200,255,0)'); c.fillStyle = gg; c.beginPath(); c.arc(0, 0, rx, 0, TAU); c.fill(); c.restore(); }
    for (let i = 0; i < 190; i++) { const x = r() * W, y = r() * Hh, s = (.4 + r() * r() * 1.3) * Math.max(.8, k * .8), a = .18 + r() * .6, t = r(); c.fillStyle = t < .2 ? `rgba(170,200,255,${a})` : t < .35 ? `rgba(255,214,170,${a})` : `rgba(255,255,255,${a})`; c.beginPath(); c.arc(x, y, s, 0, TAU); c.fill(); }
    return b;
  }
  let BG = null, bgKey = '';
  function glowE(c, cx, cy, rx, ry, col, a0, a1) {
    if (rx < 1 || a0 <= .003) return; c.save(); c.translate(cx, cy); c.scale(1, Math.max(.04, ry / rx));
    const g = c.createRadialGradient(0, 0, 0, 0, 0, rx); g.addColorStop(0, `rgba(${col},${a0})`); g.addColorStop(.4, `rgba(${col},${a1})`); g.addColorStop(1, `rgba(${col},0)`);
    c.fillStyle = g; c.beginPath(); c.arc(0, 0, rx, 0, TAU); c.fill(); c.restore();
  }

  const perf = { ms: 0 }; function drawMain() {}
  // ---------- ② うでのひみつ（巻きつき問題と密度波） ----------
  const DW_MAX = 10, dw = { tau: 0, play: false, Md: null, own: true, a: null, b: null, Rt: 0, omT: 0, ph0T: 0, cot: 1 / Math.tan(24 * RAD) };
  function dwBuild() {
    dw.own = !!(M && M.spiral); const Md = dw.own ? M : model(C.MW_P); dw.Md = Md;
    const r = rng(99), Rout = Md.Rout, Rin = .16 * Rout, nA = 460, nB = 1700;
    const a = { n: nA, R: new Float32Array(nA), ph: new Float32Array(nA), om: new Float32Array(nA) }, b = { n: nB, R: new Float32Array(nB), ph: new Float32Array(nB), om: new Float32Array(nB), y: new Uint8Array(nB) };
    for (let i = 0; i < nA; i++) { const R = Rout * (.16 + .82 * r()), gph = (r() + r() + r() - 1.5) * .16; a.R[i] = R; a.ph[i] = (i % 2) * Math.PI - Math.log(R / Rin) * dw.cot + gph; a.om[i] = vparts(Md, R).tot / R / TU; }
    for (let i = 0; i < nB; i++) { let R = -Rout / 3.4 * Math.log((1 - r() * .999) * (1 - r() * .999)); if (R > Rout || R < .08 * Rout) R = Rout * Math.sqrt(.02 + .98 * r()); b.R[i] = R; b.ph[i] = TAU * r(); b.om[i] = vparts(Md, R).tot / R / TU; b.y[i] = r() < .3 ? 1 : 0; }
    dw.a = a; dw.b = b; dw.Rin = Rin; dw.Rt = .42 * Rout; dw.omT = vparts(Md, dw.Rt).tot / dw.Rt / TU; dw.OmIn = vparts(Md, Rin).tot / Rin / TU; dw.OmOut = vparts(Md, Rout * .98).tot / (Rout * .98) / TU;
    dw.Op = vparts(Md, .62 * Rout).tot / (.62 * Rout) / TU; dirty.wave = true; waveKey = '';
  }
  const dwArm = (R, tau) => dw.Op * tau - Math.log(Math.max(R, dw.Rin) / dw.Rin) * dw.cot;
  function dwStarB(tau) {   // 右の図の★の場所と、うでの中にいるか
    const ph = .9 + dw.omT * tau, th = ph - dwArm(dw.Rt, tau), d = .8 * Math.sin(2 * th) / 2;
    return { ph: ph - d, inArm: Math.cos(2 * (th - d)) > .25 };
  }
  function drawWave() {
    const cv = $('gtWave'), [W, Hh, c] = fit(cv), small = W < 560, tau = dw.tau, Md = dw.Md;
    c.fillStyle = '#05071a'; c.fillRect(0, 0, W, Hh);
    const pw = small ? W : W / 2, ph_ = small ? Hh / 2 : Hh, rad = Math.min(pw, ph_) * .5 - (small ? 30 : 34), sc = rad / Md.Rout, fs = small ? 10.5 : 12;
    const panels = [[pw / 2, ph_ / 2 + 4], small ? [pw / 2, ph_ + ph_ / 2 + 4] : [pw + pw / 2, ph_ / 2 + 4]];
    c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 1; c.beginPath(); if (small) { c.moveTo(0, ph_); c.lineTo(W, ph_); } else { c.moveTo(pw, 0); c.lineTo(pw, Hh); } c.stroke();
    panels.forEach(([cx, cy], pi) => {
      c.strokeStyle = 'rgba(255,255,255,.1)'; c.setLineDash([3, 5]); c.beginPath(); c.arc(cx, cy, rad, 0, TAU); c.stroke(); c.setLineDash([]);
      glowE(c, cx, cy, rad * .22, rad * .22, '255,214,150', .8, .25);
      c.globalCompositeOperation = 'lighter';
      if (pi === 0) {
        // 左：うでが「同じ星のならび」だった場合 → 内側が先に進んで、巻きつく
        c.lineJoin = 'round'; c.strokeStyle = 'rgba(120,165,255,.3)'; c.lineWidth = Math.max(1.5, rad * .035);
        for (let a = 0; a < 2; a++) { c.beginPath(); for (let j = 0; j <= 220; j++) { const R = dw.Rin + (Md.Rout * .98 - dw.Rin) * j / 220, ph = a * Math.PI - Math.log(R / dw.Rin) * dw.cot + vparts(Md, R).tot / R / TU * tau, x = cx + R * Math.cos(ph) * sc, y = cy - R * Math.sin(ph) * sc; j ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
        c.fillStyle = 'rgba(190,215,255,.9)'; const A2 = dw.a;
        for (let i = 0; i < A2.n; i++) { const ph = A2.ph[i] + A2.om[i] * tau; c.fillRect(cx + A2.R[i] * Math.cos(ph) * sc - .9, cy - A2.R[i] * Math.sin(ph) * sc - .9, 1.9, 1.9); }
      } else {
        // 右：うでが「混んでいる場所の波」の場合 → 星は入れかわるが、形は残る
        const B2 = dw.b; c.lineCap = 'round'; c.lineJoin = 'round';
        for (const [wd, al] of [[.2, .1], [.1, .14]]) { c.strokeStyle = `rgba(120,165,255,${al})`; c.lineWidth = rad * wd; for (let a = 0; a < 2; a++) { c.beginPath(); for (let j = 0; j <= 50; j++) { const R = dw.Rin * 1.25 + (Md.Rout * .97 - dw.Rin * 1.25) * j / 50, ph = dwArm(R, tau) + a * Math.PI, x = cx + R * Math.cos(ph) * sc, y = cy - R * Math.sin(ph) * sc; j ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); } }
        for (let pass = 0; pass < 2; pass++) {
          c.fillStyle = pass ? 'rgba(160,200,255,.95)' : 'rgba(255,236,210,.8)';
          for (let i = 0; i < B2.n; i++) {
            const R = B2.R[i]; let ph = B2.ph[i] + B2.om[i] * tau, ind = 0;
            if (R > dw.Rin) { const w = sm((R - dw.Rin) / (.5 * dw.Rin)), th = ph - dwArm(R, tau), d = .8 * w * Math.sin(2 * th) / 2; ph -= d; ind = w * (.5 + .5 * Math.cos(2 * (th - d))); }
            const blue = B2.y[i] && ind > .62; if (blue !== !!pass) continue;
            const s = pass ? 2.3 : 1.7; c.fillRect(cx + R * Math.cos(ph) * sc - s / 2, cy - R * Math.sin(ph) * sc - s / 2, s, s);
          }
        }
      }
      c.globalCompositeOperation = 'source-over';
      // ★ 追いかける星
      let sp, inArm = true;
      if (pi === 0) sp = -Math.log(dw.Rt / dw.Rin) * dw.cot + dw.omT * tau;
      else {
        c.lineWidth = 2; c.lineCap = 'round';
        for (let j = 26; j >= 1; j--) { const t1 = tau - j * .012, t0 = tau - (j + 1) * .012; if (t0 < 0) continue; const p0 = dwStarB(t0), p1 = dwStarB(t1); c.strokeStyle = (p1.inArm ? 'rgba(125,211,252,' : 'rgba(253,224,71,') + (.75 * (1 - j / 27)) + ')'; c.beginPath(); c.moveTo(cx + dw.Rt * Math.cos(p0.ph) * sc, cy - dw.Rt * Math.sin(p0.ph) * sc); c.lineTo(cx + dw.Rt * Math.cos(p1.ph) * sc, cy - dw.Rt * Math.sin(p1.ph) * sc); c.stroke(); }
        const q = dwStarB(tau); sp = q.ph; inArm = q.inArm;
      }
      const tx = cx + dw.Rt * Math.cos(sp) * sc, ty = cy - dw.Rt * Math.sin(sp) * sc;
      c.strokeStyle = '#fde047'; c.lineWidth = 2; c.beginPath(); c.arc(tx, ty, 7, 0, TAU); c.stroke(); c.fillStyle = '#fde047'; c.font = `700 ${small ? 12 : 13}px ${FONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('★', tx, ty + .5);
      const top = cy - ph_ / 2 - 4 + 15, bot = cy + ph_ / 2 - 4 - 15, x0 = cx - pw / 2, lim = x0 + pw;
      c.save(); c.beginPath(); c.rect(x0, top - 15, pw, ph_); c.clip();
      const pl = (txt, y, col, bg) => { c.font = `700 ${fs}px ${FONT}`; let f = fs; while (f > 8.5 && c.measureText(txt).width + 16 > pw - 6) { f -= .5; c.font = `700 ${f}px ${FONT}`; } const w = c.measureText(txt).width + 14; c.fillStyle = bg; c.beginPath(); c.roundRect ? c.roundRect(cx - w / 2, y - (f + 10) / 2, w, f + 10, (f + 10) / 2) : c.rect(cx - w / 2, y - (f + 10) / 2, w, f + 10); c.fill(); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, cx, y + .5); };
      pl(pi === 0 ? '❌ もしも：うで＝同じ星のならび' : '⭕ 本当は：うで＝混んでいる場所の波', top, '#fff', pi === 0 ? 'rgba(190,60,90,.88)' : 'rgba(30,120,110,.9)');
      pl(pi === 0 ? (tau < .3 ? '★はずっと同じうでの中。でも…' : 'うでが巻きついてしまう（巻きつき問題）') : (inArm ? '★は いま うでの中（混んでいて、ゆっくり）' : '★は うでを出て、次のうでへ向かう'), bot, pi === 0 ? '#fecdd3' : '#a7f3d0', 'rgba(6,10,30,.8)');
      c.restore();
    });
  }
  let waveKey = '';
  function waveDom() {
    const key = Math.round(dw.tau * 100) + '|' + dw.play + '|' + dw.own; if (key === waveKey) return; waveKey = key;
    const tau = dw.tau, turns = om => (om * tau / TAU).toFixed(1) + '周';
    $('gtTauV').textContent = tau.toFixed(1) + '億年'; $('wIn').textContent = turns(dw.OmIn); $('wOut').textContent = turns(dw.OmOut);
    $('wWind').textContent = ((dw.OmIn - dw.OmOut) * tau / TAU).toFixed(1) + '周ぶん';
    $('wPass').textContent = Math.max(0, Math.floor((dw.omT - dw.Op) * tau * 2 / TAU + .25)) + '回';
    $('gtWPlay').textContent = dw.play ? '⏸ 止める' : tau >= DW_MAX ? '▶ もう一度' : tau > 0 ? '▶ つづける' : '▶ 回してみる';
    $('gtWaveNote').textContent = (dw.own ? '①で作った銀河の回る速さを使っています。' : 'いまの銀河には うでがないので、「天の川ふう」の銀河で説明します。') +
      (tau < .2 ? '左も右も、はじめは同じ2本のうでです。「▶ 回してみる」をおして、★の星を追いかけてみましょう。' :
        '内側の星は' + turns(dw.OmIn) + '、外側の星は' + turns(dw.OmOut) + '回りました。内側ほど短い時間で1周するので、左のうでは' + ((dw.OmIn - dw.OmOut) * tau / TAU).toFixed(1) + '周ぶんも巻きつきました。右は、星がうでを通りぬけていくので、うでの形が残ります。');
  }

  // ---------- ③ 回転曲線 ----------
  let binCache = null;
  function bins() {
    if (binCache) return binCache; const nb = 12, s = new Float64Array(nb), n = new Float64Array(nb), Rm = M.Rout;
    for (let i = 0; i < N; i++) { if (A.kind[i] === 2) continue; const b = Math.min(nb - 1, Math.floor(A.Rf[i] / Rm * nb)); s[b] += A.vt[i]; n[b]++; }
    binCache = []; for (let b = 0; b < nb; b++) if (n[b] >= 6) binCache.push({ r: (b + .5) / nb * Rm, v: s[b] / n[b] }); return binCache;
  }
  function rotCurve(n) {
    n = n || 10; const out = [], bs = bins();
    for (let k = 1; k <= n; k++) { const r = M.Rout * 1.2 * k / n, p = vparts(M, r); let near = null; bs.forEach(b => { if (!near || Math.abs(b.r - r) < Math.abs(near.r - r)) near = b; });
      out.push({ ly: Math.round(r * LY), kpc: +r.toFixed(2), v: +p.tot.toFixed(1), visible: +p.vis.toFixed(1), dark: +p.dark.toFixed(1), stars: near && Math.abs(near.r - r) < M.Rout / 10 ? +near.v.toFixed(1) : null }); }
    return out;
  }
  function drawCurve() {
    const cv = $('gtCurve'), [W, Hh, c] = fit(cv), small = W < 520, L = small ? 40 : 52, Rr = 12, T0 = 14, B = small ? 40 : 44;
    c.fillStyle = '#070a1f'; c.fillRect(0, 0, W, Hh);
    const rmax = Math.max(M.Rout * 1.3, C.SUN_R * 1.25), showSun = true; let vm = C.SUN_V * 1.1;
    for (let j = 1; j <= 60; j++) vm = Math.max(vm, vparts(M, rmax * j / 60).tot * 1.08); vm = Math.ceil(vm / 50) * 50;
    const X = r => L + r / rmax * (W - L - Rr), Y = v => Hh - B - v / vm * (Hh - T0 - B);
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.lineWidth = 1;
    for (let v = 0; v <= vm; v += vm > 400 ? 100 : 50) { c.strokeStyle = 'rgba(255,255,255,.1)'; c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(W - Rr, Y(v)); c.stroke(); c.fillStyle = '#c7d2fe'; c.textAlign = 'right'; c.textBaseline = 'middle'; c.fillText(v, L - 5, Y(v)); }
    const rly = rmax * LY, stepL = [2000, 5000, 10000, 20000, 50000].find(s => rly / s <= (small ? 5 : 8)) || 50000;
    c.textAlign = 'center'; c.textBaseline = 'top';
    for (let l = 0; l <= rly; l += stepL) { const x = X(l / LY); c.strokeStyle = 'rgba(255,255,255,.07)'; c.beginPath(); c.moveTo(x, T0); c.lineTo(x, Hh - B); c.stroke(); c.fillStyle = '#c7d2fe'; c.fillText(l === 0 ? '0' : (l / 10000) + '万', x, Hh - B + 5); }
    c.fillText('中心からの距離（光年）', (L + W - Rr) / 2, Hh - B + (small ? 21 : 23));
    c.save(); c.translate(small ? 9 : 12, (T0 + Hh - B) / 2); c.rotate(-Math.PI / 2); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('回る速さ（km/秒）', 0, 0); c.restore();
    const n = 90, pts = []; for (let j = 0; j <= n; j++) { const r = rmax * j / n; pts.push([r, j ? vparts(M, r) : { vis: 0, dark: 0, tot: 0 }]); }
    // 見える物質だけの線と、じっさいの線のあいだ＝ダークマターのぶん
    c.fillStyle = 'rgba(167,139,250,.2)'; c.beginPath(); pts.forEach(([r, p], j) => j ? c.lineTo(X(r), Y(p.tot)) : c.moveTo(X(r), Y(p.tot))); for (let j = n; j >= 0; j--) c.lineTo(X(pts[j][0]), Y(pts[j][1].vis)); c.closePath(); c.fill();
    const line = (key, col, w, dash) => { c.strokeStyle = col; c.lineWidth = w; c.setLineDash(dash || []); c.beginPath(); pts.forEach(([r, p], j) => j ? c.lineTo(X(r), Y(p[key])) : c.moveTo(X(r), Y(p[key]))); c.stroke(); c.setLineDash([]); };
    line('dark', '#c4b5fd', 1.5, [3, 4]); line('vis', '#fdba74', 2.2, [7, 5]); line('tot', '#7dd3fc', 3.2);
    // ふち
    const xe = X(M.Rout); c.strokeStyle = 'rgba(255,255,255,.45)'; c.setLineDash([4, 4]); c.lineWidth = 1; c.beginPath(); c.moveTo(xe, T0); c.lineTo(xe, Hh - B); c.stroke(); c.setLineDash([]);
    pill(c, W, Hh, '銀河のふち', xe, T0 + 12, 'c', '#e0e7ff', small ? 10 : 11);
    // ①の星
    c.fillStyle = '#fde047'; bins().forEach(b => { c.beginPath(); c.arc(X(b.r), Y(b.v), small ? 3 : 3.6, 0, TAU); c.fill(); });
    // 天の川銀河の太陽
    if (showSun) { const x = X(C.SUN_R), y = Y(C.SUN_V); c.fillStyle = '#f87171'; c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(x, y, 5.5, 0, TAU); c.fill(); c.stroke(); pill(c, W, Hh, '☀ 太陽 秒速' + C.SUN_V + 'km', x, y - 19, 'c', '#fecaca', small ? 10 : 11); }
    // 差の矢印
    const pe = vparts(M, M.Rout); if (pe.tot - pe.vis > vm * .06) { const x = xe - 12, y1 = Y(pe.vis), y2 = Y(pe.tot); c.strokeStyle = '#ddd6fe'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(x, y1 - 3); c.lineTo(x, y2 + 3); c.moveTo(x - 4, y2 + 8); c.lineTo(x, y2 + 3); c.lineTo(x + 4, y2 + 8); c.moveTo(x - 4, y1 - 8); c.lineTo(x, y1 - 3); c.lineTo(x + 4, y1 - 8); c.stroke(); pill(c, W, Hh, 'この差がダークマター', x - 8, (y1 + y2) / 2, 'r', '#ede9fe', small ? 10 : 11, 'rgba(91,33,182,.85)'); }
  }

  // ---------- 画面の文字 ----------
  const man = l => (l / 10000).toFixed(1) + '万光年';
  const spinWord = v => v < C.E_SPIN ? '弱い' : v < 60 ? '中くらい' : v < 85 ? '強い' : 'とても強い';
  const gasWord = v => v < C.S0_GAS ? 'ほとんどない' : v < 35 ? '少なめ' : v < 65 ? 'ふつう' : '多い';
  const lumpWord = v => v < 30 ? 'なめらか' : v < C.IRR_L ? '少しむら' : 'でこぼこ';
  function reason() {
    const t = M.type;
    if (M.irr) return '星が少ない小さな銀河（' + M.S + '億個）で、材料のむらが大きい（' + P.lumpy + '）ので、形のそろわない「不規則銀河（Irr）」になりました。あちこちのかたまりで、青い若い星が生まれています。';
    if (M.ell) return '回転が弱い（' + P.spin + '）ので、平らな円盤になれず、まるい「楕円銀河（' + t + '）」になりました。うでや棒はできません。回転を' + C.E_SPIN + '以上にすると、円盤ができます。' + (t === 'E0' ? '' : '真上から見るとまるく、真横から見るとつぶれて見えます。');
    if (M.len) return '回転が強い（' + P.spin + '）ので円盤になりましたが、ガスが少ない（' + P.gas + '）ので、うでができません。「レンズ状銀河（' + t + '）」です。ガスを' + C.S0_GAS + '以上にすると、うでができます。';
    return '回転が強い（' + P.spin + '）ので平らな円盤になり、ガスがある（' + P.gas + '）ので、うでができました。バルジが星の' + P.bulge + '%なので ' + t.slice(-1) + '型（' + (t.slice(-1) === 'a' ? 'うでがきつく巻く' : t.slice(-1) === 'b' ? '中くらいの巻き' : 'うでがゆるく開く') + '）。' + (M.bar ? '棒があるので「棒渦巻銀河（' + t + '）」です。' : '棒がないので「渦巻銀河（' + t + '）」です。');
  }
  const FORK = [['楕円銀河', ['E0', 'E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7']], ['レンズ状銀河', ['S0', 'SB0']], ['渦巻銀河', ['Sa', 'Sb', 'Sc']], ['棒渦巻銀河', ['SBa', 'SBb', 'SBc']], ['不規則銀河', ['Irr']]];
  function presetFor(t) {
    const p = Object.assign({}, C.MW_P, { lumpy: 20 });
    if (t === 'Irr') return Object.assign(p, { si: 3, spin: 55, bulge: 5, gas: 80, lumpy: 85, bar: false });
    if (t[0] === 'E') return Object.assign(p, { spin: +t[1] * 5, gas: 5, bulge: 40, bar: false });
    p.bar = t.indexOf('SB') === 0; const k = t.slice(-1);
    if (k === '0') return Object.assign(p, { gas: 5, bulge: 40 });
    return Object.assign(p, { bulge: k === 'a' ? 55 : k === 'b' ? 30 : 10, gas: k === 'a' ? 25 : k === 'b' ? 40 : 60, arms: k === 'c' ? 4 : 2 });
  }
  const PRE = [['天の川ふう', C.MW_P], ['まるい楕円銀河', presetFor('E2')], ['レンズ状銀河', presetFor('S0')], ['きつく巻いた渦巻', presetFor('Sa')], ['ゆるく開いた渦巻', presetFor('Sc')], ['棒渦巻', presetFor('SBb')], ['小さな不規則銀河', presetFor('Irr')], ['ダークマターなし', Object.assign({}, C.MW_P, { dm: 0 })]];
  const same = (a, b) => ['si', 'spin', 'bulge', 'gas', 'arms', 'dm', 'lumpy'].every(k => a[k] === b[k]) && !!a.bar === !!b.bar;
  let domKey = '', timeKey = '';
  function dom() {
    const stg = stageOf(st.t), tk = Math.round(Math.min(st.t, TD) * 100) + '|' + stg + '|' + st.play + '|' + (st.t >= TD);
    if (tk !== timeKey) {
      timeKey = tk;
      $('gtSteps').innerHTML = stageNames().map((s, i) => `<span class="${i === stg ? 'on' : i < stg ? 'done' : ''}">${s}</span>`).join('');
      if (document.activeElement !== $('gtTime')) $('gtTime').value = Math.round(Math.min(st.t, TD) * 100);
      $('gtTimeV').textContent = st.t >= TD ? 'できあがり' : st.t.toFixed(1) + '億年';
      $('gtPlay').textContent = st.play ? '⏸ 止める' : '▶ 動かす';
    }
    const key = JSON.stringify(P) + '|' + st.speed + '|' + Math.round(st.tilt / RAD) + '|' + st.halo + '|' + N; if (key === domKey) return; domKey = key;
    const ty = M.type, pe = vparts(M, M.Rout), dly = 2 * M.Rout * LY;
    $('gtS').value = P.si; $('gtSpin').value = P.spin; $('gtBulge').value = P.bulge; $('gtGas').value = P.gas; $('gtArms').value = P.arms; $('gtDm').value = P.dm; $('gtDm2').value = P.dm; $('gtLump').value = P.lumpy; $('gtTilt').value = Math.round(st.tilt / RAD);
    $('gtSV').textContent = M.S.toLocaleString('ja-JP') + '億個'; $('gtSS').textContent = '画面の点は' + N.toLocaleString('ja-JP') + '個。点1つが、星 約' + (+(M.S * 1e8 / N / 1e4).toPrecision(2)).toLocaleString('ja-JP') + '万個ぶんです。';
    $('gtSpinV').textContent = P.spin + '（' + spinWord(P.spin) + '）'; $('gtBulgeV').textContent = '星の' + P.bulge + '%';
    $('gtGasV').textContent = P.gas + '（' + gasWord(P.gas) + '）'; $('gtArmsV').textContent = P.arms + '本';
    $('gtArmsS').textContent = M.spiral ? 'うでの本数です。本当は、銀河が自分で決めます。' : 'いまの銀河（' + kindOf(ty) + '）には、うでができません。';
    $('gtDmV').textContent = $('gtDm2V').textContent = '天の川ふうの' + (P.dm / 100).toFixed(2).replace(/0$/, '') + '倍'; $('gtLumpV').textContent = P.lumpy + '（' + lumpWord(P.lumpy) + '）';
    $('gtBarV').textContent = P.bar ? (M.bar ? 'あり' : 'あり（この種類ではできない）') : 'なし'; $('gtTiltV').textContent = Math.round(st.tilt / RAD) + '°';
    [...$('gtBar').querySelectorAll('button')].forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === !!P.bar));
    [...$('gtSpeed').querySelectorAll('button')].forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    [...$('gtView').querySelectorAll('button[data-v]')].forEach(b => b.classList.toggle('on', +b.dataset.v === Math.round(st.tilt / RAD)));
    $('gtHalo').classList.toggle('on', st.halo);
    [...$('gtPre').querySelectorAll('button')].forEach((b, i) => b.classList.toggle('on', same(P, PRE[i][1])));
    [...$('gtFork').querySelectorAll('button')].forEach(b => b.classList.toggle('on', b.dataset.t === ty));
    $('sType').textContent = ty; $('sTypeS').textContent = kindOf(ty);
    $('sD').textContent = '約' + man(dly); $('sDS').textContent = '天の川銀河の' + (dly / 100000).toFixed(2) + '倍';
    $('sN').textContent = M.S.toLocaleString('ja-JP') + '億個'; $('sNS').textContent = '天の川ふう（' + C.S_MW + '億個）の' + (M.S / C.S_MW).toFixed(2) + '倍';
    $('sV').textContent = '秒速' + Math.round(pe.tot) + 'km'; $('sVS').textContent = '1周 約' + (TAU * M.Rout / pe.tot * TU).toFixed(1) + '億年';
    $('gtNote').textContent = reason();
    // ③
    let pk = 0; for (let j = 1; j <= 60; j++) pk = Math.max(pk, vparts(M, M.Rout * j / 60).tot);
    const ratio = pe.tot / pk, frac = pe.dark * pe.dark / (pe.tot * pe.tot);
    $('cV').textContent = '秒速' + Math.round(pe.tot) + 'km'; $('cVis').textContent = '秒速' + Math.round(pe.vis) + 'km'; $('cFrac').textContent = Math.round(frac * 100) + '%';
    $('cShape').textContent = ratio >= .9 ? 'ほぼ平ら' : ratio >= .75 ? '少し下がる' : '大きく下がる'; $('cShapeS').textContent = 'いちばん速い所の' + Math.round(ratio * 100) + '%';
    $('gtCurveNote').textContent = P.dm === 0 ? 'ダークマターが0だと、外側ほどおそくなります（ふちの速さは、いちばん速い所の' + Math.round(ratio * 100) + '%）。本当の渦巻銀河は外側でも速さが変わらないので、見えない重さ＝ダークマターがあると考えられています。'
      : 'ふちでは、見える物質だけなら秒速' + Math.round(pe.vis) + 'kmのはずが、ダークマターの重さが加わって秒速' + Math.round(pe.tot) + 'kmで回っています。スライダーを0にして、外側が下がるのをたしかめてみましょう。';
    // ④
    const rs = Math.min(C.SUN_R, M.Rout), ps = vparts(M, rs), inside = C.SUN_R <= M.Rout, T = TAU * rs / ps.tot * TU, sunT = TAU * C.SUN_R / C.SUN_V * TU;
    const where = inside ? '中心から2万5800光年の所' : 'ふち（中心から' + man(rs * LY) + '）';
    $('gtCmp').innerHTML = '<table><thead><tr><th></th><th>天の川銀河</th><th>あなたの銀河' + (st.name ? '「' + esc(st.name) + '」' : '') + '</th></tr></thead><tbody>' + [
      ['種類', '棒渦巻銀河（Sc または SBc とされることが多い）', '<b>' + ty + '</b>（' + kindOf(ty) + '）'],
      ['直径', '約10万光年', '<b>約' + man(dly) + '</b>（' + (dly / 100000).toFixed(2) + '倍）'],
      ['星の数', '約1000億〜2000億個', '<b>' + M.S.toLocaleString('ja-JP') + '億個</b>'],
      ['回る速さ', '太陽の場所（中心から2万5800光年）で 秒速約' + C.SUN_V + 'km', where + 'で <b>秒速' + Math.round(ps.tot) + 'km</b>'],
      ['1周の時間', '太陽は 約' + sunT.toFixed(1) + '億年〜2.5億年', where + 'の星は <b>約' + T.toFixed(1) + '億年</b>'],
      ['うで', '4本（NASAの解説。数え方には、いくつかの説があります）', M.spiral ? '<b>' + P.arms + '本</b>' : 'なし'],
      ['棒', 'あり', M.bar ? 'あり' : 'なし'],
    ].map(r => '<tr><th>' + r[0] + '</th><td>' + r[1] + '</td><td>' + r[2] + '</td></tr>').join('') + '</tbody></table>';
    $('gtEnd').innerHTML = '<b>🌌 まとめ</b>　いまの銀河は「<b>' + ty + '（' + kindOf(ty) + '）</b>」。直径は約' + man(dly) + '、星は' + M.S.toLocaleString('ja-JP') + '億個。ふちの星は秒速' + Math.round(pe.tot) + 'kmで、約' + (TAU * M.Rout / pe.tot * TU).toFixed(1) + '億年かけて1周します。回転・ガス・ダークマターを変えて、形と回り方がどう変わるか、ためしてみましょう。';
  }
  const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));

  // ---------- ループ ----------
  const dirty = { main: true, wave: true, curve: true };
  const vis = {};
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { vis[e.target.id] = e.isIntersecting; if (e.isIntersecting) dirty[{ gtMain: 'main', gtWave: 'wave', gtCurve: 'curve' }[e.target.id]] = true; }), { rootMargin: '120px' }); ['gtMain', 'gtWave', 'gtCurve'].forEach(id => io.observe($(id))); }
  const seen = id => vis[id] !== false;
  const rate = () => (st.t < TD ? .85 : .2) * st.speed;      // 1秒で進む時間（億年）。育つまでは速く、できあがったらゆっくり
  function sim(dt) {
    if (st.play) { st.t += rate() * dt; dirty.main = true; }
    if (dw.play) { dw.tau = Math.min(DW_MAX, dw.tau + dt * .3); if (dw.tau >= DW_MAX) dw.play = false; if (document.activeElement !== $('gtTau')) $('gtTau').value = Math.round(dw.tau * 100); dirty.wave = true; }
  }
  function drawAll(force) {
    if ((dirty.main && seen('gtMain')) || force) { drawMain(); dirty.main = false; }
    if ((dirty.wave && seen('gtWave')) || force) { drawWave(); dirty.wave = false; }
    if ((dirty.curve && seen('gtCurve')) || force) { drawCurve(); dirty.curve = false; }
    dom(); waveDom();
  }
  let lastT = 0;
  function loop(ts) { const dt = Math.min(.05, lastT ? (ts - lastT) / 1000 : .016); lastT = ts; sim(dt); drawAll(); requestAnimationFrame(loop); }

  // ---------- 操作 ----------
  function setP(o, regrow) {
    if (o.stars != null) { let bi = 0; SL.forEach((v, i) => { if (Math.abs(Math.log(v / o.stars)) < Math.abs(Math.log(SL[bi] / o.stars))) bi = i; }); P.si = bi; }
    if (o.si != null) P.si = clamp(Math.round(+o.si), 0, SL.length - 1);
    if (o.spin != null) P.spin = clamp(Math.round(+o.spin), 0, 100);
    if (o.bulge != null) P.bulge = clamp(Math.round(+o.bulge), 0, 80);
    if (o.gas != null) P.gas = clamp(Math.round(+o.gas), 0, 100);
    if (o.arms != null) P.arms = clamp(Math.round(+o.arms), 2, 6);
    if (o.bar != null) P.bar = !!o.bar;
    if (o.dm != null) P.dm = clamp(Math.round(+o.dm / 5) * 5, 0, 200);
    if (o.lumpy != null) P.lumpy = clamp(Math.round(+o.lumpy), 0, 100);
    build(); if (regrow) grow(); dom(); waveDom();
  }
  function grow() { st.t = 0; st.play = true; dirty.main = true; timeKey = ''; }
  $('gtPre').innerHTML = '<span class="gt-lab">ためす</span>' + PRE.map((p, i) => `<button type="button" data-i="${i}">${p[0]}</button>`).join('');
  $('gtPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP(PRE[+b.dataset.i][1]); });
  $('gtFork').innerHTML = FORK.map(r => '<div class="row"><span>' + r[0] + '</span>' + r[1].map(t => `<button type="button" data-t="${t}">${t}</button>`).join('') + '</div>').join('');
  $('gtFork').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP(presetFor(b.dataset.t)); });
  [['gtS', 'si'], ['gtSpin', 'spin'], ['gtBulge', 'bulge'], ['gtGas', 'gas'], ['gtArms', 'arms'], ['gtDm', 'dm'], ['gtDm2', 'dm'], ['gtLump', 'lumpy']].forEach(([id, k]) => $(id).addEventListener('input', e => setP({ [k]: +e.target.value })));
  $('gtBar').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setP({ bar: b.dataset.v === '1' }); });
  $('gtGrow').addEventListener('click', grow);
  $('gtPlay').addEventListener('click', () => { st.play = !st.play; timeKey = ''; });
  $('gtTime').addEventListener('input', e => { st.play = false; st.t = +e.target.value / 100; dirty.main = true; });
  $('gtSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.speed = +b.dataset.v; domKey = ''; } });
  $('gtView').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.halo) st.halo = !st.halo; else st.tilt = +b.dataset.v * RAD; dirty.main = true; domKey = ''; dom(); });
  $('gtTilt').addEventListener('input', e => { st.tilt = +e.target.value * RAD; dirty.main = true; domKey = ''; dom(); });
  $('gtName').addEventListener('input', e => { st.name = e.target.value.slice(0, 16); domKey = ''; dom(); });
  $('gtTau').addEventListener('input', e => { dw.play = false; dw.tau = +e.target.value / 100; dirty.wave = true; });
  $('gtWPlay').addEventListener('click', () => { if (dw.play) { dw.play = false; waveKey = ''; return; } if (dw.tau >= DW_MAX) dw.tau = 0; dw.play = true; });
  $('gtWRe').addEventListener('click', () => { dw.play = false; dw.tau = 0; $('gtTau').value = 0; dirty.wave = true; });
  window.addEventListener('resize', () => { dirty.main = dirty.wave = dirty.curve = true; });


  // ---------- 画像で保存 ----------
  function makeShot() {
    const S = 1080, cv = document.createElement('canvas'); cv.width = cv.height = S; const c = cv.getContext('2d');
    { const V = window.V.c; V.draw(0); const w = V.canvas.width, h = V.canvas.height, q = Math.min(w, h); c.fillStyle = '#000'; c.fillRect(0, 0, S, S); c.drawImage(V.canvas, (w - q) / 2, (h - q) / 2, q, q, 0, -40, S, S); }
    const ty = M.type, g = c.createLinearGradient(0, S - 250, 0, S); g.addColorStop(0, 'rgba(2,3,10,0)'); g.addColorStop(.45, 'rgba(2,3,10,.82)'); g.addColorStop(1, 'rgba(2,3,10,.95)'); c.fillStyle = g; c.fillRect(0, S - 250, S, 250);
    c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = '#fff'; c.font = `800 58px ${FONT}`; let nm = st.name.trim() || '名前のない銀河', f = 58; while (f > 30 && c.measureText(nm).width > S - 96) { f -= 2; c.font = `800 ${f}px ${FONT}`; } c.fillText(nm, 48, S - 128);
    c.font = `700 32px ${FONT}`; c.fillStyle = '#c7d2fe'; c.fillText(ty + '（' + kindOf(ty) + '）　直径 約' + man(2 * M.Rout * LY) + '　星 ' + M.S.toLocaleString('ja-JP') + '億個', 48, S - 78);
    c.font = `600 24px ${FONT}`; c.fillStyle = '#a5b4fc'; c.fillText('回転 ' + P.spin + '／バルジ ' + P.bulge + '%／ガス ' + P.gas + '／ダークマター ' + (P.dm / 100) + '倍' + (M.spiral ? '／うで ' + P.arms + '本' : '') + (M.bar ? '／棒あり' : ''), 48, S - 38);
    c.textAlign = 'right'; c.fillStyle = '#e0e7ff'; c.font = `700 24px ${FONT}`; c.fillText('シミュラボ「銀河を作ろう」 shimulabo.com', S - 40, 50);
    return cv;
  }
  $('gtSave').addEventListener('click', () => {
    const b = $('gtSave'), o = '📷 画像で保存';
    try { makeShot().toBlob(bl => { if (!bl) { b.textContent = '保存できませんでした'; return; } const a = document.createElement('a'), u = URL.createObjectURL(bl); a.href = u; a.download = 'ginga-' + M.type + '.png'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 5000); b.textContent = '✓ 保存しました'; }, 'image/png'); }
    catch (e) { b.textContent = '保存できませんでした'; }
    setTimeout(() => b.textContent = o, 1800);
  });

  // ---------- シェア ----------
  function shareText() {
    const ty = M.type;
    return `🌌 自分で銀河を育てたら「${ty}（${kindOf(ty)}）」になった！${st.name.trim() ? ' 名前は「' + st.name.trim() + '」。' : ''} 直径 約${man(2 * M.Rout * LY)}・星${M.S.toLocaleString('ja-JP')}億個。回転やダークマターを変えると、形も回り方も変わる。`;
  }

  // ---------- はじめる ----------
  if (st.calm) { st.t = TD + 1; st.play = false; }     // 動きを減らす設定の端末では、できあがった銀河を止めて見せる
  build(); drawAll(true);
  requestAnimationFrame(loop);
  Object.assign(g, { C, LY, MW: C.MW_P, P, st, glob, stageOf, stageNames, classify, kindOf, presetFor, setP, grow, shareText, touch() { domKey = ''; dom(); }, set(o) { setP(o); if (o.tilt != null) st.tilt = o.tilt * RAD; if (o.t != null) st.t = o.t; } }); Object.defineProperties(g, { M: { get: () => M }, A: { get: () => A }, N: { get: () => N } });
  window.__t = {
    // set({stars(億個), spin, bulge, gas, arms, bar, dm, lumpy, tilt(°), az, t(億年), play, tau, name, halo})
    set(o) {
      o = o || {}; setP(o);
      if (o.tilt != null) st.tilt = clamp(+o.tilt, 0, 90) * RAD;
      if (o.az != null) st.az = +o.az;
      if (o.t != null) st.t = Math.max(0, +o.t);
      if (o.play != null) st.play = !!o.play;
      if (o.halo != null) st.halo = !!o.halo;
      if (o.tau != null) { dw.play = false; dw.tau = clamp(+o.tau, 0, DW_MAX); $('gtTau').value = Math.round(dw.tau * 100); }
      if (o.name != null) { st.name = String(o.name).slice(0, 16); $('gtName').value = st.name; }
      domKey = timeKey = waveKey = ''; drawAll(true); return this.s;
    },
    // run(秒)：そのぶん画面の時間を進める（育つまでは1秒＝0.85億年、できあがったあとは1秒＝0.2億年。速さボタンの倍率もかかる）
    run(sec) { sec = Math.max(0, +sec || 0); const n = Math.max(1, Math.round(sec * 30)), was = st.play; st.play = true; for (let i = 0; i < n; i++) sim(sec / n); st.play = was; drawAll(true); return this.s; },
    grow() { grow(); drawAll(true); return this.s; },
    classify() { return classify(); },
    rotCurve(n) { return rotCurve(n); },
    shot() { return makeShot().toDataURL('image/png').length; },
    get s() {
      const pe = vparts(M, M.Rout), g = glob(st.t);
      return { stars: M.S, si: P.si, spin: P.spin, bulge: P.bulge, gas: P.gas, arms: P.arms, bar: P.bar, dm: P.dm, lumpy: P.lumpy, type: M.type, kind: kindOf(M.type), dots: N, bulgeDots: NB, lite: st.lite,
        diameterLy: Math.round(2 * M.Rout * LY), edgeV: +pe.tot.toFixed(1), edgeVisible: +pe.vis.toFixed(1), darkFrac: +(pe.dark * pe.dark / (pe.tot * pe.tot)).toFixed(3),
        t: +st.t.toFixed(2), stage: stageOf(st.t), stageName: stageNames()[stageOf(st.t)], cloud: +g.c.toFixed(3), flat: +g.F.toFixed(3), armsAmp: +g.A.toFixed(3), barAmp: +g.B.toFixed(3),
        play: st.play, speed: st.speed, tilt: Math.round(st.tilt / RAD), calm: st.calm, drawMs: +perf.ms.toFixed(2), wave: { tau: dw.tau, play: dw.play, own: dw.own }, name: st.name, visible: Object.assign({}, vis), share: shareText() };
    },
  };
})();
