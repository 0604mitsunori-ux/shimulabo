// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_tetsubou_game.py が作る
export const g = {};
(() => {
  'use strict';
  const PC = {"M": 28, "G": 9.80665, "L": {"fore": 0.24, "upper": 0.22, "trunk": 0.39, "thigh": 0.3, "shank": 0.3, "headc": 0.16, "headr": 0.105, "rt": 0.075, "rh": 0.055, "ank": 0.06}, "Q": {"head": 0.069, "trunk": 0.489, "upper": 0.027, "fore": 0.016, "hand": 0.006, "thigh": 0.11, "shank": 0.051, "foot": 0.011}, "C": {"trunk": 0.493, "upper": 0.529, "fore": 0.415, "thigh": 0.475, "shank": 0.406}, "R": {"trunk": 0.346, "upper": 0.262, "fore": 0.279, "thigh": 0.278, "shank": 0.274}, "T": {"el": [60, 220, 1.2], "sh": [85, 300, 2], "hiA": [70, 260, 1.6], "knA": [50, 160, 1], "hiB": [70, 260, 1.6], "knB": [50, 160, 1], "ne": [10, 60, 0.8]}, "KB": 26000, "DB": 40, "MBAR": 2.2, "KH": 60000, "DH": 300, "KC": 26000, "DC": 160, "KG": 26000, "DG": 500, "KJ": 1500, "DJ": 6, "FR": 0.4, "MU": 0.15, "MUG": 0.9, "RB": 0.014, "FLEX": 2.5, "HB1": 0.95, "HB2": 1.78, "AMP0": 24, "SWAY": 1.3, "CATCH": 0.09, "SUP": 45, "STEP": 0.6, "LIM": 20, "LIMS": 75, "STANDF": 420, "POSE": {"saka": {"e0": 85.2, "t0": -10.8, "hb0": 1, "kb0": 19.3, "ha": 96.3, "kb": 2.1, "sk": 137.7, "ek": 35.4, "hp": 124.1, "kp": 97.4, "sp": 168.1, "ep": 30, "hx": 40, "sx": 177.8}, "swing": {"off": {"el": 4, "sh": -8, "hiA": -10, "hiB": -10, "knA": 6, "knB": 6, "ne": -5}, "on": {"el": 8, "sh": 28, "hiA": 85, "hiB": 85, "knA": 25, "knB": 25, "ne": 12}, "pt": 0.24, "push": {"el": 4, "sh": 26, "hiA": 9, "hiB": 6, "knA": 46, "knB": 46, "ne": 0}, "air": {"el": 10, "sh": 49, "hiA": 50, "hiB": 42, "knA": 19, "knB": 19, "ne": 5}, "tuck": {"hiA": 120, "hiB": 120, "knA": 125, "knB": 125, "sh": 120, "el": 60, "ne": 30}}, "mae": {"t0": 352, "push": 40, "start": {"el": 5, "sh": 178, "hiA": 8, "hiB": 12, "knA": 3, "knB": 3, "ne": -8}, "off": {"el": 10, "sh": 172, "hiA": 108, "hiB": 112, "knA": 4, "knB": 4, "ne": -10}, "on": {"el": 70, "sh": 200, "hiA": 85, "hiB": 85, "knA": 130, "knB": 130, "ne": 35}}, "ashi": {"t0": 368, "push": 40, "start": {"el": 5, "sh": 140, "hiA": 84, "hiB": -5, "knA": 100, "knB": 5, "ne": 0}, "off": {"el": 2, "sh": 125, "hiA": 78, "hiB": -15, "knA": 110, "knB": 3, "ne": -15}, "on": {"el": 60, "sh": 175, "hiA": 122, "hiB": 75, "knA": 125, "knB": 75, "ne": 30}}}, "LV": {"e": {"sp": 0.5, "str": 1.03, "as": 45, "fr": 0.22, "fm": 0.08, "wait": 0.15, "slow": 0.3}, "n": {"sp": 0.7, "str": 1, "as": 0, "fr": 0.32, "fm": 0.12}, "h": {"sp": 1, "str": 0.97, "as": 0, "fr": 0.4, "fm": 0.17}}, "X1": {"a": {"el": 4, "sh": 4, "hiA": 4, "hiB": -2, "knA": 3, "knB": 3, "ne": 0}, "b": {"el": 60, "sh": 120, "hiA": 120, "hiB": 118, "knA": 125, "knB": 125, "ne": 30}, "w0": 4, "T2": 16, "EM": 500}, "PLN": [["まげない", "#cfd6e6", "never"], ["前へふれて、真下をすぎたら まげる", "#ffd36b", "low"], ["うしろへ もどるときに まげる", "#ff9d7a", "back"], ["真下にくる前だけ まげる", "#8fd0ff", "pre"]], "HOW": {"saka": "<b>①「ける！」</b>をおして足をふり上げる → <b>②</b>すぐに<b>「まげる」</b>を長おしして、おなかを棒へ → <b>③</b>足が棒をこえて体が起きてきたら、<b>はなして のばす</b>。", "swing": "前へふれて真下をすぎたら<b>「まげる」</b>、もどるときは<b>はなす</b>。くり返すと、どんどん高くなります。前へふれているとちゅうで<b>「とぶ！」</b>。早くはなすと遠くへ、おそいと体が起きて立ちやすくなります。", "mae": "<b>「スタート」</b>で前へたおれます。下へおりるときは<b>のばす</b>、真下をすぎて上がるときは<b>「まげる」</b>。20秒で何回まわれる？ とちゅうで「おりる」と着地できます。", "ashi": "片ひざを棒にかけて、うしろへ。はじめは回りきれないので、行ったり来たりしながら<b>真下をすぎたら「まげる」</b>。いきおいがたまると、くるっと1回転します。"}, "SK": [["saka", "さかあがり", "棒の上まで回れた", "ける→まげる→のばす", [200, [60, 195, 118, 110, 60, 40]]], ["sakaB", "ひじをまげて さかあがり", "ひじの角度145度より小さい", "ける→すぐに まげる", [160, [70, 200, 95, 60, 10, 60]]], ["futon", "ふとんほし", "おなかで ぶらさがって一休み", "さかあがりで、まげたまま待つ", [190, [20, 150, 128, 124, 8, 14]]], ["ori", "前回りおり", "前に回って、足で着地", "前回りで、下に来たら おりる", [60, [4, 40, 60, 50, 20, 30]]], ["mawa1", "前回り 1回転", "ぐるっと1周", "真下をすぎたら まげる", [290, [60, 205, 95, 90, 110, 110]]], ["mawa3", "れんぞく前回り 3回", "止まらずに3周", "上がるとき まげる・おりるとき のばす", [120, [20, 185, 112, 104, 4, 8]]], ["mawa10", "前回り 10回", "20秒いないに10周", "リズムよく", [30, [60, 205, 95, 90, 120, 120]]], ["ashi1", "足かけ回り 1回転", "片ひざをかけて1周", "行ったり来たりで、いきおいをためる", [330, [8, 150, 84, -5, 100, 5]]], ["ashi3", "れんぞく足かけ回り 3回", "止まらずに3周", "のびて、ちぢむ", [250, [30, 160, 100, 20, 115, 10]]], ["ashi10", "足かけ回り 10回", "20秒いないに10周", "さいしょの1回を早く", [150, [60, 175, 122, 75, 125, 75]]], ["furi", "大ぶり 45度", "ふれはばが45度をこえた", "大ぶりで、くり返しまげる", [45, [4, 10, 70, 60, 20, 30]]], ["yoko", "まよこの大ぶり", "ふれはばが80度をこえた", "もっと こぐ", [84, [4, -4, -8, -4, 5, 5]]], ["tobi", "とびおり着地", "立って着地できた", "前のふりで とぶ", [-8, [14, 95, 75, 68, 90, 84], 1]], ["tobi2", "1.5m ジャンプ", "1.5mより遠くに着地", "50度くらいまで こいで とぶ", [20, [8, 60, 70, 50, 40, 30], 1]], ["tobi3", "2m ジャンプ", "2mより遠くに着地", "早めに手をはなす", [35, [6, 20, 40, 20, 20, 10], 1]], ["pita", "ぴたっ着地", "重心が足の真上", "着地まで のびたまま", [0, [8, 172, 4, 2, 4, 3], 1]], ["dai", "大車輪（画面の中だけ）", "体が棒を1周", "こぎつづける", [180, [3, 2, 0, -3, 2, 2]]], ["chu", "宙返りおり（画面の中だけ）", "空中で300度いじょう回った", "とんでから「まげる」", [160, [60, 125, 120, 116, 125, 120], 1]]]};
//PHYS
// ---------- 物理（絵とは切りはなしてある）：8つの部分をつないだ人形。関節は式の中でつながっているので、はなれない ----------
const P = (() => {
  const D = Math.PI / 180, NL = 8, N = 10, DT = 1 / 1200;
  const Mb = PC.M, L = PC.L, Q = PC.Q, g = PC.G;
  // 点の重さ（体重に対する割合）と、根もと（手）からの道すじ：[重さ, {部分:長さ}]
  const lf = L.fore, lu = L.upper, lt = L.trunk, lh = L.thigh, ls = L.shank;
  const pts = [
    [Q.hand * 2, {}], [Q.fore * 2, { 0: lf * (1 - PC.C.fore) }], [Q.upper * 2, { 0: lf, 1: lu * (1 - PC.C.upper) }],
    [Q.trunk, { 0: lf, 1: lu, 2: lt * PC.C.trunk }], [Q.head, { 0: lf, 1: lu, 7: -L.headc }],
    [Q.thigh, { 0: lf, 1: lu, 2: lt, 3: lh * PC.C.thigh }], [Q.shank, { 0: lf, 1: lu, 2: lt, 3: lh, 4: ls * PC.C.shank }], [Q.foot, { 0: lf, 1: lu, 2: lt, 3: lh, 4: ls + .02 }],
    [Q.thigh, { 0: lf, 1: lu, 2: lt, 5: lh * PC.C.thigh }], [Q.shank, { 0: lf, 1: lu, 2: lt, 5: lh, 6: ls * PC.C.shank }], [Q.foot, { 0: lf, 1: lu, 2: lt, 5: lh, 6: ls + .02 }],
  ].map(([m, c]) => { const v = new Float64Array(NL); for (const k in c) v[k] = c[k]; return { m: m * Mb, c: v }; });
  const MT = pts.reduce((a, p) => a + p.m, 0);
  const A = [], B = new Float64Array(NL), I0 = new Float64Array(NL);
  for (let j = 0; j < NL; j++) { A.push(new Float64Array(NL)); for (const p of pts) { B[j] += p.m * p.c[j]; for (let k = 0; k < NL; k++) A[j][k] += p.m * p.c[j] * p.c[k]; } }
  const R = PC.R; I0[0] = 2 * Q.fore * Mb * (R.fore * lf) ** 2; I0[1] = 2 * Q.upper * Mb * (R.upper * lu) ** 2; I0[2] = Q.trunk * Mb * (R.trunk * lt) ** 2;
  I0[3] = I0[5] = Q.thigh * Mb * (R.thigh * lh) ** 2; I0[4] = I0[6] = Q.shank * Mb * (R.shank * ls) ** 2 + Q.foot * Mb * .05 ** 2; I0[7] = Q.head * Mb * L.headr ** 2 * .5;
  const C = (o) => { const v = new Float64Array(NL); for (const k in o) v[k] = o[k]; return v; };
  const PT = {
    hand: C({}), elbow: C({ 0: lf }), sho: C({ 0: lf, 1: lu }), hip: C({ 0: lf, 1: lu, 2: lt }), head: C({ 0: lf, 1: lu, 7: -L.headc }), top: C({ 0: lf, 1: lu, 7: -L.headc - L.headr }),
    kneeA: C({ 0: lf, 1: lu, 2: lt, 3: lh }), ankA: C({ 0: lf, 1: lu, 2: lt, 3: lh, 4: ls }), kneeB: C({ 0: lf, 1: lu, 2: lt, 5: lh }), ankB: C({ 0: lf, 1: lu, 2: lt, 5: lh, 6: ls }),
  };
  // 関節：[a, b, しるし, 下限, 上限]  角度 q = しるし*(θb-θa)
  const J = { el: [1, 0, 1, 0, 145], sh: [1, 2, 1, -25, 215], hiA: [2, 3, 1, -25, 135], knA: [3, 4, -1, 0, 140], hiB: [2, 5, 1, -25, 135], knB: [5, 6, -1, 0, 140], ne: [2, 7, -1, -30, 50] };
  const JN = Object.keys(J);
  const mat = new Float64Array(N * N), rhs = new Float64Array(N), Fq = new Float64Array(N), sn = new Float64Array(NL), cs = new Float64Array(NL);

  function make(o) {
    return Object.assign({ px: 0, py: 1, vx: 0, vy: 0, th: new Float64Array(NL), w: new Float64Array(NL), bar: { x: 0, y: 1, ox: 0, oy: 1, vx: 0, vy: 0 }, grip: true, hold: null, t: 0,
      tgt: {}, str: {}, balance: 0, side: [0, 0, 0], foot: { A: null, B: null }, work: 0, fbar: 0, fx: 0, fy: 0, ground: true, load: 0, hitB: 0, assist: 0, fr: PC.FR }, o);
  }
  function setJ(S, th2, q) { const t = S.th; t[2] = th2 * D; t[1] = t[2] - q.sh * D; t[0] = t[1] + q.el * D; t[3] = t[2] + q.hiA * D; t[4] = t[3] - q.knA * D; t[5] = t[2] + q.hiB * D; t[6] = t[5] - q.knB * D; t[7] = t[2] - (q.ne || 0) * D; }
  const jq = (S, n) => { const j = J[n]; return j[2] * (S.th[j[1]] - S.th[j[0]]); };
  function pt(S, c) { let x = S.px, y = S.py; for (let j = 0; j < NL; j++) if (c[j]) { x += c[j] * Math.sin(S.th[j]); y -= c[j] * Math.cos(S.th[j]); } return [x, y]; }
  function vel(S, c) { let x = S.vx, y = S.vy; for (let j = 0; j < NL; j++) if (c[j]) { x += c[j] * Math.cos(S.th[j]) * S.w[j]; y += c[j] * Math.sin(S.th[j]) * S.w[j]; } return [x, y]; }
  function com(S) { let x = 0, y = 0, vx = 0, vy = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c); x += p.m * a[0]; y += p.m * a[1]; vx += p.m * v[0]; vy += p.m * v[1]; } return { x: x / MT, y: y / MT, vx: vx / MT, vy: vy / MT }; }
  // 点(ox,oy)のまわりの慣性モーメント I と 角運動量 H
  function spin(S, ox, oy, ovx = 0, ovy = 0) { let I = 0, H = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c), x = a[0] - ox, y = a[1] - oy; I += p.m * (x * x + y * y); H += p.m * (x * (v[1] - ovy) - y * (v[0] - ovx)); } for (let j = 0; j < NL; j++) { I += I0[j]; H += I0[j] * S.w[j]; } return { I, H, w: H / I }; }
  function energy(S) { let k = 0, u = 0; for (const p of pts) { const a = pt(S, p.c), v = vel(S, p.c); k += .5 * p.m * (v[0] * v[0] + v[1] * v[1]); u += p.m * g * a[1]; } for (let j = 0; j < NL; j++) k += .5 * I0[j] * S.w[j] * S.w[j]; const b = S.bar; const e = S.grip || S.hold ? .5 * PC.KB * ((b.x - b.ox) ** 2 + (b.y - b.oy) ** 2) : 0; return { k, u, e, all: k + u + e }; }
  function force(c, fx, fy) { Fq[8] += fx; Fq[9] += fy; for (let j = 0; j < NL; j++) if (c[j]) Fq[j] += c[j] * (cs[j] * fx + sn[j] * fy); }
  const tmpc = new Float64Array(NL);
  function segContact(S, i, base, link, len, rad) { // 棒（丸）と、体の部分のおもて側
    const b = S.bar, a = pt(S, base), ux = sn[link], uy = -cs[link], rx = b.x - a[0], ry = b.y - a[1], s = rx * ux + ry * uy, d = rx * cs[link] + ry * sn[link], r = rad + PC.RB;
    if (s < 0 || s > len) { S.side[i] = 0; return 0; }
    if (!S.side[i]) { if (d > r * .5) S.side[i] = 1; else if (d < 0) S.side[i] = -1; else S.side[i] = 1; }
    if (S.side[i] < 0) return 0;
    const pen = r - d; if (pen <= 0) return 0;
    tmpc.set(base); tmpc[link] += s; const v = vel(S, tmpc), vn = (v[0] - b.vx) * cs[link] + (v[1] - b.vy) * sn[link];
    let f = Math.max(0, Math.min(2500, PC.KC * pen + PC.DC * vn));
    const vt = (v[0] - b.vx) * ux + (v[1] - b.vy) * uy, ft = -Math.max(-1, Math.min(1, vt / .1)) * PC.MU * f;
    const fx = -f * cs[link] + ft * ux, fy = -f * sn[link] + ft * uy; force(tmpc, fx, fy); S.bfx -= fx; S.bfy -= fy; return f;
  }
  function groundPt(S, c, rad, key, mu) {
    const a = pt(S, c), pen = rad - a[1]; if (pen <= 0) { if (key) S.foot[key] = null; return 0; }
    const v = vel(S, c); let f = Math.max(0, Math.min(3000, PC.KG * pen - PC.DG * v[1])), fx;
    if (key) { let an = S.foot[key]; if (an === null || an === undefined) an = S.foot[key] = a[0]; fx = -PC.KG * .6 * (a[0] - an) - PC.DG * v[0]; const m = mu * f; if (Math.abs(fx) > m) { fx = Math.sign(fx) * m; S.foot[key] = a[0] + fx / (PC.KG * .6); } }
    else fx = -Math.max(-1, Math.min(1, v[0] / .1)) * mu * f;
    force(c, fx, f); return f;
  }
  function step(S) {
    const th = S.th, w = S.w, b = S.bar;
    for (let j = 0; j < NL; j++) { sn[j] = Math.sin(th[j]); cs[j] = Math.cos(th[j]); }
    Fq.fill(0); S.bfx = 0; S.bfy = 0; mat.fill(0);
    let gx = 0, gy = 0;
    // 重力・遠心力
    for (let j = 0; j < NL; j++) {
      Fq[j] -= B[j] * sn[j] * g;
      for (let k = 0; k < NL; k++) { if (!A[j][k]) continue; const c = cs[j] * cs[k] + sn[j] * sn[k], s = sn[j] * cs[k] - cs[j] * sn[k]; mat[j * N + k] = A[j][k] * c; Fq[j] -= A[j][k] * s * w[k] * w[k]; }
      mat[j * N + j] += I0[j]; mat[j * N + 8] = mat[8 * N + j] = B[j] * cs[j]; mat[j * N + 9] = mat[9 * N + j] = B[j] * sn[j];
      gx += B[j] * sn[j] * w[j] * w[j]; gy -= B[j] * cs[j] * w[j] * w[j];
    }
    Fq[8] += gx; Fq[9] += gy - MT * g; mat[8 * N + 8] = MT; mat[9 * N + 9] = MT;
    // きん肉（めざす角度へ向かう力。強さに上限あり）と、関節のうごくはんい
    let pw = 0;
    for (const n of JN) {
      const j = J[n], a = j[0], c = j[1], sg = j[2], q = sg * (th[c] - th[a]), qd = sg * (w[c] - w[a]), lim = PC.T[n], mx = lim[0] * (S.str[n] === undefined ? 1 : S.str[n]);
      let tq = 0, kd = lim[2] * (S.damp || 1);
      const tg = S.tgt[n]; if (tg !== undefined) tq = Math.max(-mx, Math.min(mx, lim[1] * (tg * D - q))); if (mx < lim[0]) kd *= .25 + .75 * mx / lim[0];
      const lo = j[3] * D, hi = j[4] * D; if (q < lo) { tq += PC.KJ * (lo - q); kd += PC.DJ; } else if (q > hi) { tq += PC.KJ * (hi - q); kd += PC.DJ; }
      pw += (tq - kd * qd) * qd;
      const T = sg * (tq - 0) - kd * (w[c] - w[a]); Fq[c] += T; Fq[a] -= T; const di = kd * DT; mat[c * N + c] += di; mat[a * N + a] += di; mat[a * N + c] -= di; mat[c * N + a] -= di;
    }
    S.work += pw * DT;
    // 手と棒
    S.gx = 0; S.gy = 0;
    if (S.grip) { let fx = PC.KH * (b.x - S.px) + PC.DH * (b.vx - S.vx), fy = PC.KH * (b.y - S.py) + PC.DH * (b.vy - S.vy); Fq[8] += fx; Fq[9] += fy; S.bfx -= fx; S.bfy -= fy; S.gx = fx; S.gy = fy;
      Fq[0] -= S.fr * w[0]; mat[0] += S.fr * DT; }
    // ひざのうら・おなかの下を棒にかけている所
    if (S.hold) { const h = S.hold, l = h.link, a = pt(S, h.c), v = vel(S, h.c), o = h.off; a[0] += o * cs[l]; a[1] += o * sn[l]; v[0] -= o * sn[l] * w[l]; v[1] += o * cs[l] * w[l];
      const kk = PC.KH * h.k, dd = PC.DH * h.k; let fx = kk * (b.x - a[0]) + dd * (b.vx - v[0]), fy = kk * (b.y - a[1]) + dd * (b.vy - v[1]); const m = Math.hypot(fx, fy); if (m > h.max) { fx *= h.max / m; fy *= h.max / m; }
      force(h.c, fx, fy); Fq[l] += o * (-sn[l] * fx + cs[l] * fy); S.bfx -= fx; S.bfy -= fy; S.hx = fx; S.hy = fy; S.hf = m; Fq[l] -= S.fr * w[l]; mat[l * N + l] += S.fr * DT; }
    S.touch = 0;
    if (!S.nobar && (S.grip) && !S.hold) { S.touch += segContact(S, 0, PT.sho, 2, lt + .02, L.rt); S.touch += segContact(S, 1, PT.hip, 3, lh * .8, L.rh); S.touch += segContact(S, 2, PT.hip, 5, lh * .8, L.rh); }
    // 地面
    let fa = 0, fb = 0, hit = 0;
    if (S.ground) { fa = groundPt(S, PT.ankA, L.ank, 'A', PC.MUG); fb = groundPt(S, PT.ankB, L.ank, 'B', PC.MUG); hit += groundPt(S, PT.hip, L.rt, null, .7); hit += groundPt(S, PT.kneeA, .05, null, .7); hit += groundPt(S, PT.kneeB, .05, null, .7); hit += groundPt(S, PT.sho, .07, null, .7); hit += groundPt(S, PT.head, L.headr, null, .5);
      // 着地のあと、ふらつきを止めて立つ力（足がついている間だけ。上限あり）
      if (S.stand && fa + fb > 20) { const c = com(S), ax = (pt(S, PT.ankA)[0] + pt(S, PT.ankB)[0]) / 2, m = PC.STANDF * S.stand, f = Math.max(-m, Math.min(m, 1400 * (ax + .03 - c.x) - 260 * c.vx)); force(PT.sho, f * .5, 0); force(PT.hip, f * .5, 0); S.th2w = 1; const e = ((th[2] - 0) / D % 360 + 540) % 360 - 180, q = Math.max(-150, Math.min(150, -600 * (e - (S.lean0 || 0)) * D)); Fq[2] += (q - 38 * w[2]) * S.stand; }
      if (S.sit && hit > 20) { const e = (th[2] / D % 360 + 540) % 360 - 180; Fq[2] += Math.max(-45, Math.min(45, -160 * (e - 24) * D)) - 9 * w[2]; }
      if (S.handG && !S.grip) hit += groundPt(S, PT.hand, .03, null, .7);
    }
    S.fa = fa; S.fb = fb; S.hitF = hit;
    // おてつだい（こしを下からおす手）
    if (S.assist) { force(PT.hip, S.assist * (b.x - pt(S, PT.hip)[0]) * 1.5, S.assist); }
    if (S.wrist) { const q = Math.max(-S.wrist, Math.min(S.wrist, S.wk * S.we - 1.5 * w[0])); Fq[0] += q; }
    if (S.sup) { const q = Math.max(-PC.SUP, Math.min(PC.SUP, PC.SUP * 3 * (S.sup * D - th[2]))); Fq[2] += q - 9 * w[2]; mat[2 * N + 2] += 9 * DT; } // 手とおなかの2か所で棒をおさえて、体をささえる力
    if (S.ext) force(S.ext.c, S.ext.x, S.ext.y);
    solve();
    for (let j = 0; j < NL; j++) { w[j] += rhs[j] * DT; if (w[j] > 45) w[j] = 45; else if (w[j] < -45) w[j] = -45; th[j] += w[j] * DT; }
    S.vx += rhs[8] * DT; S.vy += rhs[9] * DT; S.px += S.vx * DT; S.py += S.vy * DT;
    // 棒のしなり（棒のまん中を、ばねにつないだ重りとして計算）
    b.vx += (S.bfx - PC.KB * (b.x - b.ox) - PC.DB * b.vx) / PC.MBAR * DT; b.vy += (S.bfy - PC.KB * (b.y - b.oy) - PC.DB * b.vy) / PC.MBAR * DT; b.x += b.vx * DT; b.y += b.vy * DT;
    S.t += DT;
  }
  function solve() { // 対称な行列をとく（コレスキー分解）
    for (let i = 0; i < N; i++) { rhs[i] = Fq[i]; for (let j = 0; j <= i; j++) { let s = mat[i * N + j]; for (let k = 0; k < j; k++) s -= mat[i * N + k] * mat[j * N + k]; mat[i * N + j] = i === j ? Math.sqrt(s > 1e-9 ? s : 1e-9) : s / mat[j * N + j]; } }
    for (let i = 0; i < N; i++) { let s = rhs[i]; for (let k = 0; k < i; k++) s -= mat[i * N + k] * rhs[k]; rhs[i] = s / mat[i * N + i]; }
    for (let i = N - 1; i >= 0; i--) { let s = rhs[i]; for (let k = i + 1; k < N; k++) s -= mat[k * N + i] * rhs[k]; rhs[i] = s / mat[i * N + i]; }
  }
  const holdPt = (S, h) => { const a = pt(S, h.c), t = S.th[h.link]; return [a[0] + h.off * Math.cos(t), a[1] + h.off * Math.sin(t)]; };
  return { holdPt, D, DT, NL, PT, J, JN, MT, pts, make, setJ, jq, pt, vel, com, spin, energy, step, C };
})();
//END

//GAME
// ---------- 遊びの進行（絵とは切りはなしてある）：ボタン→めざす角度を変えるだけ。体の動きは P.step がきめる ----------
const HIP = { c: P.PT.hip, link: 2, off: PC.L.rt + PC.RB, k: .5, max: 1500 }, KNEE = { c: P.PT.kneeA, link: 3, off: -.045, k: .5, max: 2200 };
function Act(mode, o) {
  o = Object.assign({ str: 1, assist: 0, hb: mode === 'swing' ? PC.HB2 : PC.HB1, amp: PC.AMP0, phase: 0 }, o || {});
  const D = P.D, S = P.make({ py: o.hb }), X = PC.POSE[mode], b = S.bar; b.y = b.oy = o.hb; S.wrist = 0; S.sup = 0; S.fr = o.fr || PC.FR;
  const E = { S, mode, o, ph: 'ready', bend: false, t: 0, tr: 0, ev: [], got: new Set(), n: 0, turn: 0, amp: 0, ampMax: 0, best: 0, res: null, rec: [], stand: 0, eMax: 0, still: 0, dMin: 9, elAt: null, kick: null, land: null, tuckHang: 0, hist: [], air: 0, spinAir: 0, still0: 0, lastTurn: 0 };
  const set = q => Object.assign(S.tgt, q), T = () => S.th[2] / D;
  const say = (k, d) => E.ev.push([k, d]), give = k => { if (!E.got.has(k)) { E.got.add(k); say('skill', k); } };
  for (const n of P.JN) S.str[n] = n === 'ne' ? 1 : o.str;
  if (mode === 'saka') {
    const q = { el: X.e0, sh: 0, hiA: -20, knA: 25, hiB: X.hb0, knB: X.kb0, ne: 0 }; let lo = 20, hi = 170;
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; q.sh = m; P.setJ(S, X.t0, q); if (P.pt(S, P.PT.ankB)[1] > PC.L.ank - .002) hi = m; else lo = m; }
    P.setJ(S, X.t0, q); set(q);
  } else if (mode === 'swing') { P.setJ(S, o.amp * -1, X.off); set(X.off); E.ph = 'go'; }
  else { const q = X.start; P.setJ(S, X.t0, q); set(q); S.hold = mode === 'ashi' ? KNEE : HIP; const a = P.holdPt(S, S.hold); /* 手とかける所が同じ棒に来るように、うでの角度をあわせる */ fitArms(q, X.t0); set(q); E.on = fitArms(Object.assign({}, X.on), 200); E.off = fitArms(Object.assign({}, X.off), 200); fitArms(q, X.t0); }
  function fitArms(q, t0) { let bs = 9, bq = null; for (let e = 0; e <= 140; e += 2) for (let s = 60; s <= 215; s += 2) { q.el = e; q.sh = s; S.px = 0; S.py = o.hb; P.setJ(S, t0, q); const a = P.holdPt(S, S.hold), d = Math.hypot(a[0], a[1] - o.hb) + e * .0002; if (d < bs) { bs = d; bq = [e, s]; } } q.el = bq[0]; q.sh = bq[1]; P.setJ(S, t0, q); return q; }
  const T00 = T(); let lastPhi = null, phiSum = 0;

  function act() {
    if (E.res) return;
    if (mode === 'saka') { if (E.ph === 'ready') { E.ph = 'kick'; E.tr = 0; E.kick = P.jq(S, 'hiA') / D; say('kick'); } }
    else if (mode === 'swing') { if (E.ph === 'go') { E.ph = 'push'; E.tr = 0; say('jump'); } }
    else if (E.ph === 'ready') { E.ph = 'go'; E.tr = 0; S.sup = 0; const c = P.com(S), s = mode === 'mae' ? 1 : -1; S.push = { t: .22, f: X.push * s }; say('start'); }
    else if (E.ph === 'go') drop();
  }
  function drop() { S.hold = null; S.sup = 0; S.wrist = 0; E.ph = 'drop'; E.tr = 0; say('drop'); }
  function finish(ok, why) { if (E.res) return; const c = P.com(S); E.res = Object.assign({ ok, why, turns: E.n, amp: E.ampMax, t: E.t }, E.land || {}); say('end', E.res); }

  function control() {
    const t = E.tr, bend = E.bend && !(o.wait && E.ph === 'kick' && t < o.wait);
    if (mode === 'saka' && E.ph !== 'drop' && E.ph !== 'back') {
      const TT = T();
      if (E.ph === 'ready') { const a = Math.sin((E.t + o.phase) * Math.PI * 2 / PC.SWAY); set({ hiA: -13 + 11 * a, knA: 27 - 7 * a }); return; }
      if (E.ph === 'top') { if (t > 1.1) finish(true, 'ok'); set({ hiA: 8, hiB: 14, knA: 4, knB: 4, sh: 178, el: 6, ne: -8 }); return; }
      if (!E.bent && !bend) set({ hiA: X.ha, knA: 5, hiB: X.kb, knB: 0, sh: X.sk, el: X.ek, ne: 20 });
      else if (bend) { E.bent = true; set({ hiA: X.hp, knA: X.kp, hiB: X.hp, knB: X.kp, sh: X.sp, el: X.ep, ne: 30 }); }
      else set({ hiA: X.hx, knA: 0, hiB: X.hx, knB: 0, sh: X.sx, el: 8, ne: -10 });
      const a = P.holdPt(S, HIP), d = Math.hypot(a[0] - b.x, a[1] - b.y); if (TT > 60) { if (d < E.dMin) { E.dMin = d; } E.turn = Math.max(E.turn, TT); }
      if (TT > 90 && E.elAt === null) { E.elAt = 180 - P.jq(S, 'el') / D; }
      if (TT > 150 && E.dInv === undefined) { E.dInv = d; }
      if (bend && !S.hold && TT > 60 && d < PC.CATCH) { S.hold = HIP; E.ph = 'on'; say('on'); }
      if (S.hold && !bend && TT < 200) { S.hold = null; E.slip = true; }
      const c = P.com(S);
      S.sup = 0; if (S.hold && !bend && TT > 262 && c.y > b.y - .02) S.sup = 348;
      if (S.hold && TT > 300 && c.y > b.y + .05 && Math.abs(S.w[2]) < 2.5 && !bend) { E.stand += P.DT; if (E.stand > .3) { E.ph = 'top'; S.sup = 350; E.tr = 0; say('top'); give('saka'); if (E.elAt < 145) give('sakaB'); E.topT = E.t; } } else E.stand = 0;
      if (S.hold && Math.hypot(S.w[2], 0) < 3.5 && TT > 150 && TT < 300) { E.tuckHang += P.DT; if (E.tuckHang > 2) give('futon'); }
      if (!S.hold && t > .75 && TT < 100 || t > 9) { E.ph = 'back'; E.tr = 0; say('miss'); }
      return;
    }
    if (E.ph === 'back') { set({ hiA: 12, knA: 14, hiB: 10, knB: 14, sh: 105, el: 20, ne: 0 }); S.hold = null; S.sup = 0; if (t > 1.1) finish(false, whySaka()); return; }
    if (mode === 'swing' && E.ph === 'go') {
      set(bend ? X.on : X.off); const c = P.com(S), phi = Math.atan2(c.x - b.x, b.y - c.y) / D, dir = c.vx * Math.cos(phi * D) + c.vy * Math.sin(phi * D);
      if (lastPhi !== null) { let dp = phi - lastPhi; if (dp > 180) dp -= 360; if (dp < -180) dp += 360; phiSum += dp; E.rate = (E.rate || 0) * .97 + dp / P.DT * .03; } else phiSum = phi; lastPhi = phi; E.phi = phiSum; E.dir = dir;
      if (E.pd !== undefined && Math.sign(E.pd) !== Math.sign(dir)) { E.amp = Math.abs(phiSum); E.swings = (E.swings || 0) + 1; say('peak', E.amp); if (E.amp >= 45) give('furi'); if (E.amp >= 80) give('yoko'); } E.pd = dir; E.ampMax = Math.max(E.ampMax, Math.abs(phiSum));
      if (Math.abs(phiSum) > 330) give('dai'); if (E.t > PC.LIMS) act(); return;
    }
    if (E.ph === 'push') { set(X.push); if (t >= X.pt) { const c = P.com(S); S.grip = false; E.ph = 'air'; E.tr = 0; E.rel = { x: c.x, y: c.y, vx: c.vx, vy: c.vy }; E.t0air = T(); say('air'); } return; }
    if (mode === 'swing' && E.ph === 'air') {
      if (bend || o.sense === 0) set(bend ? X.tuck : X.air);
      else { // 着地のときに体が起きているように、体をのばす／ちぢめるを選ぶ（まわるいきおいH は変えられない。I だけが変わる）
        const c = P.com(S), tau = (c.vy + Math.sqrt(Math.max(.01, c.vy * c.vy + 2 * PC.G * Math.max(.02, c.y - .5)))) / PC.G;
        if (tau < .13) set(X.air); else { const q = P.spin(S, c.x, c.y, c.vx, c.vy), le = ((T() + 540) % 360 + 360) % 360 - 180; let need = -le + 4; if (q.H > 0 && need < -150) need += 360; const I = q.H / (need * D / tau || 1e-6), u = I <= 0 ? (q.H * need < 0 ? 0 : 1) : Math.max(0, Math.min(1, (3.2 - I) / 2)); E.u = u;
          const mix = (a, b) => a + (b - a) * u; set({ el: mix(4, 60), sh: mix(4, 120), hiA: mix(4, 118), hiB: mix(-2, 116), knA: mix(4, 120), knB: mix(4, 120), ne: mix(0, 30) }); }
      }
      E.spinAir = T() - E.t0air; if (S.fa + S.fb + S.hitF > 60) touch(); if (t > 6) finish(false, 'lost'); return;
    }
    if ((mode === 'mae' || mode === 'ashi') && E.ph === 'ready') return;
    if ((mode === 'mae' || mode === 'ashi') && E.ph === 'go') {
      if (S.push) { S.push.t -= P.DT; if (S.push.t <= 0) { S.push = null; S.ext = null; } else S.ext = { c: P.PT.sho, x: S.push.f, y: 0 }; }
      set(bend ? E.on : E.off); const dir = mode === 'mae' ? -1 : 1, c = P.com(S), phi = Math.atan2(c.x - b.x, b.y - c.y) / D;
      if (lastPhi !== null) { let dp = phi - lastPhi; if (dp > 180) dp -= 360; if (dp < -180) dp += 360; phiSum += dp * dir; E.rate = (E.rate || 0) * .97 + dp * dir / P.DT * .03; } lastPhi = phi; E.phi = phi; E.prog = phiSum;
      if (phiSum > E.best) E.best = phiSum; const n = Math.floor((phiSum + 12) / 360); if (n > E.n) { E.n = n; E.lastTurn = E.t; say('turn', n); const k = mode === 'mae' ? 'mawa' : 'ashi'; give(k + '1'); if (n >= 3) give(k + '3'); if (n >= 10) give(k + '10'); }
      E.dir = (c.vx * Math.cos(phi * D) + c.vy * Math.sin(phi * D)) * dir; E.dph = phi * dir;
      if (phiSum > E.still0 + 5 || Math.abs(phi) > 45) { E.still = 0; E.still0 = Math.max(E.still0, phiSum); } else E.still += P.DT;
      if (E.still > 3.2 || E.t - E.lastTurn > 22) { E.why = 'stop'; drop(); } if (E.t > PC.LIM) { E.why = 'time'; finish(true, 'time'); } return;
    }
    if (E.ph === 'drop') { set({ hiA: 48, hiB: 42, knA: 22, knB: 22, sh: 60, el: 6, ne: 5 }); if (t > .12 && S.fa + S.fb > 40) { S.grip = false; touch(); } if (t > 1.6) { S.grip = false; if (S.hitF + S.fa + S.fb > 30) touch(); } return; }
    if (E.ph === 'land') {
      const L = E.land; L.hit = S.hitF > 40 ? (L.hit || 0) + P.DT : 0; if (L.hit > .06) L.sit = true;
      if (!L.sit && !L.ok) L.sit = true;
      if (L.sit) { S.stand = null; S.sit = true; S.damp = 3; set({ hiA: 88, hiB: 80, knA: 62, knB: 55, sh: 60, el: 14, ne: 10 }); }
      else { S.damp = 7; for (const n of ['hiA', 'hiB', 'knA', 'knB']) S.str[n] = 2.2; const u = Math.min(1, Math.max(0, (t - .35) / .95)), v = u * u * (3 - 2 * u); S.stand = Math.min(1, t / .04); S.lean0 = -22 * (1 - v) - 1; set({ hiA: 72 - 68 * v, hiB: 66 - 62 * v, knA: 88 - 84 * v, knB: 84 - 80 * v, sh: 95 + 78 * v, el: 12, ne: 0 }); }
      if (t > 1.7) { const c = P.com(S), up = !L.sit && c.y > .52; L.up = up; L.dbg = c.y.toFixed(2) + ',' + T().toFixed(0) + 'le' + L.le.toFixed(0); score(); finish(true); }
    }
  }
  function touch() { const c = P.com(S), ax = (P.pt(S, P.PT.ankA)[0] + P.pt(S, P.PT.ankB)[0]) / 2, bal = c.x - ax + c.vx * Math.sqrt(Math.max(.2, c.y) / PC.G); E.ph = 'land'; E.tr = 0; E.land = { dist: ax - b.ox, bal, vy: c.vy, vx: c.vx, lean: T() % 360, sit: false, spin: E.spinAir, feet: S.fa + S.fb > S.hitF }; { const L = E.land, le = ((L.lean + 540) % 360) - 180; L.le = le; L.ok = L.feet && Math.abs(bal) < PC.STEP && le > -75 && le < 62; } say('touch', { x: ax, v: Math.hypot(c.vx, c.vy) }); }
  function score() {
    const L = E.land, d = Math.abs(L.dist), k = L.up ? 1 : .4, off = Math.min(1, Math.abs(L.bal) / PC.STEP);
    if (mode === 'swing') { L.pD = Math.round(d * 100); L.pP = Math.round((L.up ? 100 : 20) * (1 - .6 * off)); L.pts = L.pD + L.pP; if (L.up) { give('tobi'); if (L.dist >= 1.5) give('tobi2'); if (L.dist >= 2) give('tobi3'); if (Math.abs(L.bal) < .12) give('pita'); if (Math.abs(L.spin) > 300) give('chu'); } }
    else { L.pD = E.n * 100; L.pP = Math.round((L.up ? 60 : 15) * (1 - .6 * off)); L.pts = L.pD + L.pP; if (mode === 'mae' && L.up && E.best > 110) give('ori'); }
  }
  function whySaka() { if (!E.bent) return 'nobend'; if (E.slip) return 'early'; if (E.dMin >= PC.CATCH) return E.turn < 95 ? (E.bendT < .1 ? 'soon' : 'late') : 'far'; return 'weak'; }
  // 「いま まげるとよい」時（おてほん・ヒント・自動テストが、同じきまりを使う）
  E.want = (ld = 0) => { // ld 秒だけ先を読む（ヒントを、指が動くまでの時間だけ早く出すため）
    if (mode === 'saka') return E.ph === 'kick' ? E.tr > .17 : E.ph === 'on' ? T() < 248 : false;
    if (E.ph !== 'go') return false; if (mode === 'swing') { const f = E.phi + (E.rate || 0) * ld; return E.dir > 0 && f > -6 && f < 78; }
    const f = E.dph + (E.rate || 0) * ld; return E.dir > 0 && f > (mode === 'ashi' ? 5 : -14) && f < 112;
  };
  E.wantAct = (ld = 0) => mode === 'swing' ? E.ph === 'go' && E.amp >= 45 && E.dir > 0 && E.phi + (E.rate || 0) * ld > (o.jp || 19) && E.phi < 32 : E.ph === 'ready';
  function tick() {
    E.t += P.DT; E.tr += P.DT; if (E.ph === 'kick' && E.bend && E.bendT === undefined && E.tr >= (o.wait || 0)) E.bendT = E.tr;
    control(); if (o.assist && mode === 'saka' && (E.ph === 'kick' || E.ph === 'on') && T() > 25 && T() < 300) S.assist = o.assist; else S.assist = 0;
    if (E.ph !== 'ready' || mode === 'saka' || mode === 'swing') P.step(S);
    if (E.fr === undefined || E.t - E.fr > 1 / 60 - 1e-6) { E.fr = E.t; if (E.rec.length < 60 * 40) E.rec.push({ t: E.t, x: S.px, y: S.py, th: Float32Array.from(S.th), b: E.bend, ph: E.ph, bx: b.x, by: b.y, h: !!S.hold, g: S.grip, d: null }); }
  }
  E.act = act; E.tick = tick; E.setBend = v => { if (v !== E.bend) E.bend = v; }; E.T = T;
  return E;
}
//ENDG

//DRAW
  const D = P.D, TAU = Math.PI * 2, $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const SUN = [.80, -.60]; // 光の来る向き（画面の右上のおく）
  const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  const mixc = (a, b, t) => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(lerp(v, q[i], t)).toString(16).padStart(2, '0')).join(''); };

  // 見え方：ななめ横から見た絵。z は おくゆき（右上へずらす）
  function View(w, h) { return { w, h, s: 160, cx: 0, cy: 1, gx: w / 2, gy: h * .5, X(x, z = 0) { return this.gx + (x - this.cx) * this.s + z * this.s * .42; }, Y(y, z = 0) { return this.gy - (y - this.cy) * this.s - z * this.s * .20; } }; }

  // 先の細さがちがう筒（光の当たる側と、かげの側）
  function limb(c, x1, y1, r1, x2, y2, r2, col, o) {
    const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1e-3, a = Math.atan2(dy, dx), nx = -dy / L, ny = dx / L;
    c.beginPath(); c.arc(x1, y1, r1, a + Math.PI / 2, a + Math.PI * 1.5); c.arc(x2, y2, r2, a - Math.PI / 2, a + Math.PI / 2); c.closePath();
    if (o && o.flat) { c.fillStyle = col; c.fill(); return; }
    const r = Math.max(r1, r2), mx = (x1 + x2) / 2, my = (y1 + y2) / 2, k = nx * SUN[0] + ny * SUN[1], g = c.createLinearGradient(mx - nx * r, my - ny * r, mx + nx * r, my + ny * r);
    const lit = mixc(col, '#ffd9a0', .42 * Math.abs(k) + .10), dark = mixc(col, '#3b2a5c', .40 * Math.abs(k) + .16), far = o && o.far ? .20 : 0, q = z => far ? mixc(z, '#4a3560', far) : z;
    if (k < 0) { g.addColorStop(0, q(lit)); g.addColorStop(.32, q(col)); g.addColorStop(1, q(dark)); } else { g.addColorStop(0, q(dark)); g.addColorStop(.68, q(col)); g.addColorStop(1, q(lit)); }
    c.fillStyle = g; c.fill();
  }
  const COL = { skin: '#f2b98f', hair: '#3a2a2a', shirt: '#fbfaf5', trim: '#d2453b', shorts: '#27467f', sock: '#f4f4f0', shoe: '#f7f7f7', sole: '#c94b3a' };

  // ゆれるもの（髪・服のすそ）：重りをつないだひもとして計算（ベルレ法）
  function Strand(n, len) { const p = []; for (let i = 0; i < n; i++) p.push([0, 0, 0, 0]); return { p, len, init: false,
    step(ax, ay, dx, dy, stiff, dt, wind) { const q = this.p; if (!this.init || Math.hypot(q[0][0] - ax, q[0][1] - ay) > .8) { for (let i = 0; i < n; i++) { q[i][0] = q[i][2] = ax + dx * len * i; q[i][1] = q[i][3] = ay + dy * len * i; } this.init = true; }
      q[0][0] = ax; q[0][1] = ay; for (let i = 1; i < n; i++) { const a = q[i], vx = (a[0] - a[2]) * .93, vy = (a[1] - a[3]) * .93; a[2] = a[0]; a[3] = a[1]; a[0] += vx + wind * dt * dt; a[1] += vy - 9.8 * dt * dt; const tx = q[i - 1][0] + dx * len, ty = q[i - 1][1] + dy * len; a[0] += (tx - a[0]) * stiff; a[1] += (ty - a[1]) * stiff; }
      for (let k = 0; k < 2; k++) for (let i = 1; i < n; i++) { const a = q[i - 1], b = q[i], ex = b[0] - a[0], ey = b[1] - a[1], d = Math.hypot(ex, ey) || 1e-6; b[0] = a[0] + ex / d * len; b[1] = a[1] + ey / d * len; } } }; }
  const HA = [[-2.75, .3], [-2.35, .34], [-1.95, .4], [-1.5, .5], [-1.05, .62], [-.62, .8]]; // 髪のつけ根の角度（頭のうしろ〜てっぺん〜前がみ）
  const HS = 1.17; // 頭は絵だけ少し大きくかく
  function Cloth() { return { hair: HA.map(() => Strand(4, .034)), tail: Strand(5, .034), hemF: Strand(3, .034), hemB: Strand(3, .036), sl: Strand(3, .026), shF: Strand(2, .05), shB: Strand(2, .05), t: 0 }; }
  function joints(S) { const o = {}; for (const k in P.PT) o[k] = P.pt(S, P.PT[k]); return o; }
  function headFrame(S) { const t = S.th[7]; return { n: [Math.cos(t), Math.sin(t)], u: [-Math.sin(t), Math.cos(t)] }; }
  function stepCloth(C, S, dt) {
    if (dt <= 0) return; dt = Math.min(dt, .03); C.t += dt; const j = joints(S), f = headFrame(S), wind = Math.sin(C.t * 1.7) * .5 - .4, R = PC.L.headr * HS;
    HA.forEach((h, i) => { const a = h[0], px = j.head[0] + (f.n[0] * Math.cos(a + 0) + f.u[0] * -Math.sin(a)) * R * .96, py = j.head[1] + (f.n[1] * Math.cos(a) + f.u[1] * -Math.sin(a)) * R * .96;
      const ox = (px - j.head[0]) / R, oy = (py - j.head[1]) / R, d = [ox * .55 - f.n[0] * .5 - f.u[0] * .55, oy * .55 - f.n[1] * .5 - f.u[1] * .55]; if (i > 3) { d[0] = ox * .5 + f.n[0] * .5 - f.u[0] * .5; d[1] = oy * .5 + f.n[1] * .5 - f.u[1] * .5; } const m = Math.hypot(d[0], d[1]) || 1; C.hair[i].step(px, py, d[0] / m, d[1] / m, .16, dt, wind); });
    C.tail.step(j.head[0] - f.n[0] * R * .80 + f.u[0] * R * .35, j.head[1] - f.n[1] * R * .80 + f.u[1] * R * .35, -f.n[0], -f.n[1], .035, dt, wind);
    const t = S.th[2], n = [Math.cos(t), Math.sin(t)], u = [Math.sin(t), -Math.cos(t)], hx = j.hip[0] - u[0] * .045, hy = j.hip[1] - u[1] * .045;
    C.hemF.step(hx + n[0] * .078, hy + n[1] * .078, u[0] * .97 + n[0] * .24, u[1] * .97 + n[1] * .24, .3, dt, wind); C.hemB.step(hx - n[0] * .076, hy - n[1] * .076, u[0] * .97 - n[0] * .24, u[1] * .97 - n[1] * .24, .3, dt, wind);
    const ua = [j.elbow[0] - j.sho[0], j.elbow[1] - j.sho[1]], um = Math.hypot(ua[0], ua[1]); C.sl.step(lerp(j.sho[0], j.elbow[0], .42), lerp(j.sho[1], j.elbow[1], .42), ua[0] / um, ua[1] / um, .25, dt, wind);
  }
  // 人形をかく。o.flat=色 なら かげ絵、o.C=ゆれるもの、o.face='smile'|'try'|'oops'
  function drawKid(c, V, S, o) {
    o = o || {}; const j = joints(S), s = V.s, fl = o.flat, F = o.flat ? { flat: 1 } : null, FF = fl ? F : { far: 1 }, col = k => fl || COL[k], za = .155, zl = .062;
    const x = (p, z) => V.X(p[0], z), y = (p, z) => V.Y(p[1], z), L = (a, za1, ra, b, zb, rb, k, ff) => limb(c, x(a, za1), y(a, za1), ra * s, x(b, zb), y(b, zb), rb * s, col(k), ff);
    const mid = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
    const foot = (an, th, z, on, ff) => { let a; if (on) a = 0; else a = th - Math.PI / 2 + .95; const dx = Math.cos(a), dy = Math.sin(a), ux = -dy, uy = dx, h = [an[0] - dx * .035 - ux * .022, an[1] - dy * .035 - uy * .022], t = [an[0] + dx * .115 - ux * .026, an[1] + dy * .115 - uy * .026];
      if (!fl) limb(c, x(h, z), y(h, z) + .012 * s, .036 * s, x(t, z), y(t, z) + .010 * s, .024 * s, COL.sole, ff); limb(c, x(h, z), y(h, z), .037 * s, x(t, z), y(t, z), .025 * s, col('shoe'), ff);
      if (!fl) { c.strokeStyle = ff ? '#8f6b8c' : '#d2453b'; c.lineWidth = .011 * s; c.beginPath(); c.moveTo(x([an[0] + dx * .03 + ux * .02, an[1] + dy * .03 + uy * .02], z), y([an[0] + dx * .03 + ux * .02, an[1] + dy * .03 + uy * .02], z)); c.lineTo(x([an[0] + dx * .055 - ux * .02, an[1] + dy * .055 - uy * .02], z), y([an[0] + dx * .055 - ux * .02, an[1] + dy * .055 - uy * .02], z)); c.stroke(); } };
    const arm = (z, ff) => { const e = [j.elbow[0], j.elbow[1]], ze = z * 1.12; L(j.sho, z * .78, .036, e, ze, .029, 'skin', ff); L(e, ze, .029, j.hand, z, .021, 'skin', ff);
      if (!fl && o.C) { const q = o.C.sl.p; L(j.sho, z * .78, .045, [q[1][0], q[1][1]], z * .95, .047, 'shirt', ff); } else L(j.sho, z * .78, .045, mid(j.sho, e, .5), z * .95, .044, 'shirt', ff);
      const hx = x(j.hand, z), hy = y(j.hand, z); c.beginPath(); c.arc(hx, hy, .031 * s, 0, TAU); c.fillStyle = fl || (ff ? mixc(COL.skin, '#4a3560', .25) : COL.skin); c.fill(); if (!fl && !ff) { c.strokeStyle = 'rgba(120,60,40,.55)'; c.lineWidth = Math.max(.7, .006 * s); for (let i = -1; i < 2; i++) { c.beginPath(); c.arc(hx + i * .012 * s, hy - .004 * s, .016 * s, -.4, 1.4); c.stroke(); } } };
    const leg = (k, a, th, z, ff, on) => { L(j.hip, z, .062, k, z, .043, 'skin', ff); L(k, z, .043, mid(k, a, .38), z, .042, 'skin', ff); L(mid(k, a, .38), z, .042, a, z, .027, 'skin', ff); L(mid(k, a, .58), z, .0365, a, z, .029, 'sock', ff); foot(a, th, z, on, ff); L(j.hip, z, .079, mid(j.hip, k, .56), z, .068, 'shorts', ff);
      if (!fl) { const m = mid(j.hip, k, .56), ang = Math.atan2(k[1] - j.hip[1], k[0] - j.hip[0]); c.strokeStyle = ff ? '#b9a9c0' : '#fff'; c.lineWidth = .010 * s; c.beginPath(); c.moveTo(x([m[0] - Math.sin(ang) * .066, m[1] + Math.cos(ang) * .066], z), y([m[0] - Math.sin(ang) * .066, m[1] + Math.cos(ang) * .066], z)); c.lineTo(x([m[0] + Math.sin(ang) * .066, m[1] - Math.cos(ang) * .066], z), y([m[0] + Math.sin(ang) * .066, m[1] - Math.cos(ang) * .066], z)); c.stroke(); } };
    const onA = !!S.fa && S.ground !== false && j.ankA[1] < .085, onB = !!S.fb && S.ground !== false && j.ankB[1] < .085;
    arm(za, FF); leg(j.kneeB, j.ankB, S.th[6], zl, FF, onB);
    // 首・頭
    const f = headFrame(S), hx = x(j.head), hy = y(j.head), R = PC.L.headr * s * HS, N = [f.n[0], -f.n[1]], U = [f.u[0], -f.u[1]];
    limb(c, x(j.sho), y(j.sho), .036 * s, hx, hy, .036 * s, col('skin'), F);
    // 胴
    const t = S.th[2], n = [Math.cos(t), Math.sin(t)], u = [Math.sin(t), -Math.cos(t)], at = (a, b) => [j.sho[0] + u[0] * a + n[0] * b, j.sho[1] + u[1] * a + n[1] * b], T = PC.L.trunk;
    const body = [at(-.035, .01), at(.0, .062), at(.10, .080), at(.22, .074), at(T - .05, .080), at(T + .03, .078), at(T + .055, 0), at(T + .03, -.078), at(T - .06, -.078), at(.22, -.062), at(.10, -.076), at(0, -.058)];
    const path = P2 => { c.beginPath(); for (let i = 0; i < P2.length; i++) { const a = P2[i], b = P2[(i + 1) % P2.length], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; if (!i) { const z = P2[P2.length - 1]; c.moveTo(V.X((z[0] + a[0]) / 2), V.Y((z[1] + a[1]) / 2)); } c.quadraticCurveTo(V.X(a[0]), V.Y(a[1]), V.X(mx), V.Y(my)); } c.closePath(); };
    path(body);
    if (fl) { c.fillStyle = fl; c.fill(); } else {
      const nx = n[0], ny = -n[1], k = nx * SUN[0] + ny * SUN[1], m = at(.2, 0), g = c.createLinearGradient(V.X(m[0]) - nx * .08 * s, V.Y(m[1]) - ny * .08 * s, V.X(m[0]) + nx * .08 * s, V.Y(m[1]) + ny * .08 * s), li = mixc(COL.shirt, '#ffcf92', .5 * Math.abs(k)), da = mixc(COL.shirt, '#7a6aa8', .22 + .38 * Math.abs(k));
      if (k > 0) { g.addColorStop(0, da); g.addColorStop(.6, COL.shirt); g.addColorStop(1, li); } else { g.addColorStop(0, li); g.addColorStop(.4, COL.shirt); g.addColorStop(1, da); } c.fillStyle = g; c.fill();
      c.save(); path(body); c.clip(); c.strokeStyle = 'rgba(96,80,130,.30)'; c.lineWidth = .012 * s; const fold = clamp((S.th[3] - t) / 1.8, 0, 1); for (let i = 0; i < 3; i++) { const a = at(T - .11 + i * .035, .085), b = at(T - .15 + i * .045, -.02 - fold * .04); c.beginPath(); c.moveTo(V.X(a[0]), V.Y(a[1])); c.quadraticCurveTo(V.X(at(T - .16 + i * .04, .03)[0]), V.Y(at(T - .16 + i * .04, .03)[1]), V.X(b[0]), V.Y(b[1])); c.stroke(); }
      c.restore(); c.strokeStyle = COL.trim; c.lineWidth = .014 * s; const a = at(-.022, .042), b = at(-.018, -.040), q = at(.022, .004); c.beginPath(); c.moveTo(V.X(a[0]), V.Y(a[1])); c.quadraticCurveTo(V.X(q[0]), V.Y(q[1]), V.X(b[0]), V.Y(b[1])); c.stroke();
      const po = at(.115, .038); c.fillStyle = COL.trim; c.beginPath(); c.arc(V.X(po[0]), V.Y(po[1]), .013 * s, 0, TAU); c.fill();
    }
    if (!fl) { // 髪（うしろ）→ 顔 → 髪（前）
      const C = o.C, hs = (st, w0, w1, colr) => { const q = st.p; for (let i = 1; i < q.length; i++) { c.strokeStyle = colr; c.lineCap = 'round'; c.lineWidth = lerp(w0, w1, i / (q.length - 1)) * s; c.beginPath(); c.moveTo(V.X(q[i - 1][0]), V.Y(q[i - 1][1])); c.lineTo(V.X(q[i][0]), V.Y(q[i][1])); c.stroke(); } };
      if (C) { hs(C.tail, .062, .016, COL.hair); const q = C.tail.p[0]; c.fillStyle = COL.trim; c.beginPath(); c.arc(V.X(q[0]), V.Y(q[1]), .022 * s, 0, TAU); c.fill(); }
      const g = c.createRadialGradient(hx + SUN[0] * R * .5, hy + SUN[1] * R * .5, R * .1, hx, hy, R * 1.15); g.addColorStop(0, '#ffdcb6'); g.addColorStop(.55, COL.skin); g.addColorStop(1, '#c98670'); c.fillStyle = g;
      const loc = (a, b) => [hx + (N[0] * a + U[0] * b) * R, hy + (N[1] * a + U[1] * b) * R], mv = p => c.moveTo(p[0], p[1]), qt = (p, q) => c.quadraticCurveTo(p[0], p[1], q[0], q[1]);
      c.beginPath(); mv(loc(-.9, .1)); qt(loc(-.95, 1), loc(.05, 1)); qt(loc(.92, .98), loc(.92, .22)); qt(loc(.92, .02), loc(1.07, -.17)); qt(loc(1.04, -.26), loc(.92, -.27)); qt(loc(.95, -.72), loc(.55, -.92)); qt(loc(-.05, -.98), loc(-.5, -.55)); qt(loc(-.86, -.4), loc(-.9, .1)); c.fill();
      // 髪のかたまり
      const hg = c.createRadialGradient(hx + SUN[0] * R * .8, hy + SUN[1] * R * .9, R * .05, hx, hy, R * 1.3); hg.addColorStop(0, '#a8683c'); hg.addColorStop(.35, '#54362e'); hg.addColorStop(1, '#2b1f28'); c.fillStyle = hg; c.beginPath(); mv(loc(.88, .52)); qt(loc(.86, 1.16), loc(.05, 1.15)); qt(loc(-1.12, 1.12), loc(-1.08, .05)); qt(loc(-1.02, -.55), loc(-.52, -.66)); qt(loc(-.42, -.3), loc(-.30, .02)); qt(loc(-.02, .28), loc(.16, .52)); qt(loc(.5, .7), loc(.88, .52)); c.fill();
      if (C) C.hair.forEach((h, i) => hs(h, i > 3 ? .040 : .046, .010, i % 2 ? '#4a3230' : COL.hair));
      const e = loc(-.18, -.10); c.fillStyle = '#e8a883'; c.beginPath(); c.ellipse(e[0], e[1], R * .15, R * .2, Math.atan2(U[1], U[0]) - Math.PI / 2, 0, TAU); c.fill();
      const ey = loc(.50, .06), fa = o.face || 'smile', ra = Math.atan2(N[1], N[0]); c.fillStyle = '#2a1b22'; c.strokeStyle = '#2a1b22'; c.lineWidth = Math.max(1, R * .10); c.lineCap = 'round';
      if (fa === 'happy') { c.beginPath(); c.arc(ey[0], ey[1] + 0, R * .14, ra + Math.PI, ra + TAU); c.stroke(); } else { c.beginPath(); c.ellipse(ey[0], ey[1], R * .10, R * (fa === 'try' ? .13 : .175), ra, 0, TAU); c.fill(); c.fillStyle = '#fff'; const g2 = loc(.54, .13); c.beginPath(); c.arc(g2[0], g2[1], R * .042, 0, TAU); c.fill(); }
      c.strokeStyle = '#4a3230'; c.lineWidth = Math.max(1, R * .075); c.beginPath(); mv(loc(.34, fa === 'try' ? .42 : .38)); const br = loc(.70, fa === 'try' ? .27 : .38); c.lineTo(br[0], br[1]); c.stroke();
      const ch = loc(.36, -.30); c.fillStyle = 'rgba(232,92,80,.38)'; c.beginPath(); c.arc(ch[0], ch[1], R * .17, 0, TAU); c.fill();
      c.strokeStyle = '#8c3b34'; c.lineWidth = Math.max(1, R * .08); c.beginPath(); if (fa === 'try') { mv(loc(.55, -.50)); const q = loc(.80, -.48); c.lineTo(q[0], q[1]); c.stroke(); } else if (fa === 'oops') { const q = loc(.66, -.52); c.fillStyle = '#8c3b34'; c.beginPath(); c.ellipse(q[0], q[1], R * .09, R * .12, ra, 0, TAU); c.fill(); } else { mv(loc(.44, -.46)); qt(loc(.62, -.72), loc(.84, -.44)); if (fa === 'happy') { c.closePath(); c.fillStyle = '#a63a38'; c.fill(); } c.stroke(); }
    } else { c.fillStyle = fl; c.beginPath(); c.arc(hx, hy, R * 1.04, 0, TAU); c.fill(); }
    leg(j.kneeA, j.ankA, S.th[4], -zl, F, onA);
    if (!fl && o.C) { const a = o.C.hemF.p, b = o.C.hemB.p, i0 = at(T - .07, .075), i1 = at(T - .07, -.075); c.fillStyle = '#efe9ea'; c.beginPath(); c.moveTo(V.X(i0[0]), V.Y(i0[1])); c.lineTo(V.X(a[1][0]), V.Y(a[1][1])); c.lineTo(V.X(a[2][0]), V.Y(a[2][1])); const m = at(T + .028, 0); c.quadraticCurveTo(V.X(m[0]), V.Y(m[1]), V.X(b[2][0]), V.Y(b[2][1])); c.lineTo(V.X(b[1][0]), V.Y(b[1][1])); c.lineTo(V.X(i1[0]), V.Y(i1[1])); c.closePath(); c.fill(); c.strokeStyle = 'rgba(96,80,130,.35)'; c.lineWidth = .007 * s; c.stroke(); }
    if (!o.noNear) arm(-za, F);
    return j;
  }
  const BL = .8; // 鉄棒の半分の長さ（m・設定）
  function arrow(c, x1, y1, x2, y2, col, w) { const a = Math.atan2(y2 - y1, x2 - x1), h = w * 3; c.strokeStyle = c.fillStyle = col; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2 - Math.cos(a) * h * .8, y2 - Math.sin(a) * h * .8); c.stroke(); c.beginPath(); c.moveTo(x2, y2); c.lineTo(x2 - Math.cos(a - .45) * h, y2 - Math.sin(a - .45) * h); c.lineTo(x2 - Math.cos(a + .45) * h, y2 - Math.sin(a + .45) * h); c.fill(); }
  function tag(c, x, y, t, col, px, bg) { c.font = '800 ' + px + 'px ' + FONT; const w = c.measureText(t).width + px * .9, h = px * 1.6; x = clamp(x, w / 2 + 3, c.canvas._w - w / 2 - 3); c.fillStyle = bg || 'rgba(255,253,246,.94)'; c.beginPath(); if (c.roundRect) c.roundRect(x - w / 2, y - h / 2, w, h, px * .35); else c.rect(x - w / 2, y - h / 2, w, h); c.fill(); c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, x, y + px * .06); }

//MAIN
  // ---------- ほぞん・音 ----------
  const KEY = 'simulab:tetsubou:v1'; let sv = { best: {}, got: {}, run: 0, lv: 'e' }; try { const v = JSON.parse(localStorage.getItem(KEY)); if (v && v.best) sv = Object.assign(sv, v); } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  const snd = true, wg = null, AC = null, SFX = { kick() {}, on() {}, ok() {}, miss() {}, turn() {}, land() {}, jump() {}, creak() {}, skill() {}, tap() {} };

  // ---------- しんこう ----------
  const LV = PC.LV, MODES = ['saka', 'swing', 'mae', 'ashi'];
  const MT_ = { saka: { b: 'ける！', b2: 'もう1回', bs: '足をふり上げる', a: 'まげる', as: '長おし。はなすと のばす', nm: 'さかあがり' }, swing: { b: 'とぶ！', b2: 'もう1回', bs: '手をはなす', a: 'まげる', as: '長おし。はなすと のばす', nm: '大ぶりジャンプ' }, mae: { b: 'スタート', go: 'おりる', b2: 'もう1回', bs: '前へたおれる', a: 'まげる', as: '長おし。はなすと のばす', nm: '前回り' }, ashi: { b: 'スタート', go: 'おりる', b2: 'もう1回', bs: 'うしろへたおれる', a: 'まげる', as: '長おし。はなすと のばす', nm: '足かけ回り' } };
  const SK = PC.SK, skn = {}; SK.forEach(s => skn[s[0]] = s);
  let mode = 'saka', lv = LV[sv.lv] ? sv.lv : 'e', E = null, C = Cloth(), st = 'demo', demoW = false, demoT = 0, hold = false, run = true, vis = true, acc = 0, last = 0, slow = 1, streak = 0, cue = '', lastRun = null, model = null, tries = 0, seedN = (Date.now() & 0xffff) || 1;
  const dust = [], trail = [], pops = []; let DPR = 1, shake = 0, camx = 0, faceS = 'smile', resT = 0, gph = null, flash = 0, wasF = 0;
  function newAct(demo) { const r = rng(seedN++), L = LV[demo ? 'e' : lv]; const e = Act(mode, { str: L.str * (demo ? 1 : .98 + .04 * r()), assist: mode === 'saka' && !demo ? L.as : 0, wait: demo ? 0 : L.wait, fr: mode === 'mae' ? L.fm : L.fr, phase: r() * PC.SWAY, amp: PC.AMP0 }); return e; }
  function toDemo() { st = 'demo'; E = newAct(true); C = Cloth(); demoT = 0; demoW = false; E.setBend(false); hold = false; trail.length = 0; gph = null; resBox(null); ui(); }
  function toPlay(first) { st = 'play'; E = newAct(false); C = Cloth(); hold = false; resT = 0; trail.length = 0; gph = null; faceS = 'smile'; pops.length = 0; resBox(null); tries++; ui(); if (first && mode !== 'swing') press(); }
  function press() { // 左のボタン
    if (st === 'demo') { toPlay(true); return; } if (st === 'res') { if (performance.now() - resT > 450) toPlay(false); return; }
    E.act(); ui();
  }
  function bend(v) { if (v === hold) return; if (v && st === 'demo') toPlay(false); if (st === 'res') v = false; hold = v; if (st === 'play') { E.setBend(v); if (v && snd) SFX.tap(); } $('tbA').classList.toggle('dn', v); $('tbA').querySelector('b').textContent = v ? 'まげている' : 'まげる'; }
  const fmt = (v, d = 0) => v.toFixed(d);
  const WHY = {
    nobend: ['うでをまげて、体をちぢめよう', 'けったあと、「まげる」をおさないと、体が棒からはなれていきます。'],
    late: ['「まげる」を、もう少し早く', 'まげる前に、おなかが棒からはなれてしまいました。'], far: ['おなかが棒からはなれた', '足が上がりはじめたら、すぐに「まげる」。うでとおなかで棒に近づきます。'],
    soon: ['「まげる」が、少し早かった', '足をふり上げるいきおいがつく前に、ちぢんでしまいました。けって、ひと呼吸おいてから。'], early: ['のばすのが、少し早かった', 'まだ頭が下のときに、体をのばしました。足が棒をこえて、体が起きてくるまで「まげる」をおしたまま。'],
    weak: ['まわるいきおいが、あと少し', '足がうしろにあるときに「ける！」と、大きくふり上げられます。'], stop: ['いきおいが止まった', '真下をすぎてから上がるときに「まげる」、おりるときに「のばす」と、いきおいがふえます。'], time: ['時間です！', ''], ok: ['できた！', ''] };
  function onEv(k, d) {
    const j = joints(E.S), pop = (t, col, big) => g.pop?.(t, col, big, j.head);
    if (k === 'kick') { SFX.kick(); puff(P.pt(E.S, P.PT.ankB)[0], 10, .8); } else if (k === 'on') { SFX.on(); pop('おなかが 棒についた', '#1c6e8c'); if (st === 'play') slow = .75; }
    else if (k === 'turn') { SFX.turn(d); pop(d + '回', '#c4442b', 1); flash = 1; } else if (k === 'air') SFX.jump(); else if (k === 'peak' && d > 25 && snd) SFX.creak(d / 45);
    else if (k === 'touch') { SFX.land(d.v); const n = Math.round(clamp(d.v * 11, 12, 60)); puff(d.x, n, d.v * .34); puff(d.x + .1, n >> 1, d.v * .3); if (!RM) shake = clamp(d.v * 1.3, 1, 7); if (E.land.ok === false) faceS = 'oops'; else faceS = 'try'; }
    else if (k === 'skill' && st === 'play') { if (!sv.got[d]) { sv.got[d] = 1; save(); zukan(); toast('📖 図かんに「' + skn[d][1] + '」'); SFX.skill(); } else sv.got[d]++; }
    else if (k === 'top') { SFX.ok(); faceS = 'happy'; pop('くるん！', '#c4442b', 1); } else if (k === 'miss') { SFX.miss(); faceS = 'oops'; }
    else if (k === 'end' && st === 'play') result(d);
  }
  let toastT = 0; function toast(t) { const b = $('tbToast'); b.textContent = t; b.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => b.classList.remove('on'), 2600); }
  function result(r) {
    st = 'res'; resT = performance.now(); bend(false); let ti, sub = '', big, val, ok = false; const bk = mode + '_' + lv, old = sv.best[bk] || 0; sv.run++;
    if (mode === 'saka') {
      lastRun = { rec: E.rec, el: E.elAt, d: E.dMin, dInv: E.dInv, ok: r.ok, why: r.why, bt: E.bendT, kt: E.rec.findIndex(q => q.ph !== 'ready') }; ok = r.ok;
      if (r.ok) { streak++; const pE = clamp((165 - E.elAt) / 35, 0, 1) * 30, pD = clamp((.28 - (E.dInv === undefined ? .3 : E.dInv)) / .26, 0, 1) * 40, pT = clamp((2.1 - (E.topT - E.rec[Math.max(0, lastRun.kt)].t)) / 1.0, 0, 1) * 30; val = Math.round(pE + pD + pT); big = val + '点'; ti = streak > 1 ? 'できた！ れんぞく ' + streak + '回' : 'さかあがり、できた！'; sub = '頭が下のとき、おなかと棒は ' + fmt(E.dInv * 100) + 'cm、ひじは ' + fmt(E.elAt) + '度でした。'; if (streak > (sv.best['st_' + lv] || 0)) sv.best['st_' + lv] = streak; }
      else { streak = 0; const w = WHY[r.why] || WHY.weak; ti = 'おしい！ ' + w[0]; sub = w[1]; val = 0; big = E.turn > 60 ? fmt(Math.min(99, clamp((E.turn + 11) / 340, 0, 1) * 100)) + '%まで回れた' : ''; gph = missFrame(); }
      cmpReady();
    } else if (mode === 'swing') { val = r.pts || 0; ok = !!r.up; big = val + '点'; ti = r.up ? (Math.abs(r.bal) < .15 ? 'ぴたっ！ 着地せいこう' : '着地せいこう！') : 'しりもち。でも とんだ！'; sub = 'きょり ' + fmt(r.dist * 100) + 'cm ＋ しせい ' + r.pP + '点（ふれはば ' + fmt(r.amp) + '度）。' + (r.up ? '' : r.le > 25 ? 'うしろにたおれぎみ。もう少しあとで手をはなすと、体が起きます。' : '前のふりの、まん中へんで「とぶ！」がねらい目です。'); }
    else { val = r.turns; ok = r.turns > 0; big = val + '回転'; const w = WHY[r.why] || ['', '']; ti = r.why === 'time' ? '20秒で ' + val + '回転！' : val ? val + '回転！' + (r.up ? ' 着地もOK' : '') : 'あと ' + fmt(Math.max(1, 348 - E.best)) + '度で 1回転！'; sub = val ? '真下をすぎてから「まげる」、てっぺんをこえたら「のばす」。' : WHY.stop[1]; if (mode === 'mae' && !val && r.up) { ti = '前回りおり、できた！'; ok = true; } }
    const isBest = val > old; if (isBest) { sv.best[bk] = val; } save(); if (ok) { faceS = 'happy'; if (mode !== 'saka') SFX.ok(); } resBox({ ti, sub, big, best: isBest && old > 0, first: isBest && !old, ok }); ui();
  }
  function missFrame() { let b = null, m = -1; for (const q of E.rec) { if (q.ph !== 'kick' && q.ph !== 'on') continue; const t = q.th[2] / D; if (t > m) { m = t; b = q; } } if (!b) return null; const a = P.holdPt({ px: b.x, py: b.y, th: b.th }, HIP); return { px: b.x, py: b.y, th: b.th, d: Math.hypot(a[0] - b.bx, a[1] - b.by), a, bx: b.bx, by: b.by }; }
  function resBox(o) { const b = $('tbRes'); if (!o) { b.classList.remove('on'); return; } $('tbResT').textContent = o.ti; $('tbResB').textContent = o.big || ''; $('tbResS').textContent = o.sub; $('tbResN').textContent = o.best ? '🎉 自己ベスト！' : o.first ? '⭐ はじめての記録' : sv.best[mode + '_' + lv] ? 'ベスト ' + sv.best[mode + '_' + lv] + (mode === 'mae' || mode === 'ashi' ? '回転' : '点') : ''; b.classList.toggle('ok', !!o.ok); setTimeout(() => { if (st === 'res') b.classList.add('on'); }, 250); }
  function puff(x, n, v) { for (let i = 0; i < n && dust.length < 190; i++) { const a = Math.random() * Math.PI, q = Math.random(); dust.push({ x: x + (Math.random() - .5) * .25, y: .02, z: (Math.random() - .5) * .4, vx: Math.cos(a) * v * (.5 + q * 1.5), vy: Math.sin(a) * v * (.4 + q * .9), r: .02 + Math.random() * .055, a: 0, l: .5 + Math.random() * .9, g: Math.random() < .3 }); } }

  function size() { DPR = Math.min(2, window.devicePixelRatio || 1); }
  function camera() {}
  function hud() {
    let a, b, la, lb; const S = E.S;
    if (mode === 'saka') { const h = P.holdPt(S, HIP), d = Math.hypot(h[0] - S.bar.x, h[1] - S.bar.y); la = 'おなかと棒'; a = fmt(d * 100) + 'cm'; lb = 'ひじの角度'; b = fmt(180 - P.jq(S, 'el') / D) + '°'; }
    else if (mode === 'swing') { la = 'ふれはば'; a = fmt(Math.min(360, E.ph === 'go' ? Math.max(E.amp, Math.abs(E.phi || 0)) : E.ampMax)) + '°'; lb = E.ph === 'air' ? 'まわる速さ' : 'とんだ きょり'; b = E.ph === 'air' ? fmt(Math.abs((() => { const m = P.com(S); return P.spin(S, m.x, m.y, m.vx, m.vy).w; })()) / TAU, 1) + '回/秒' : E.land ? fmt(E.land.dist * 100) + 'cm' : '—'; }
    else { la = 'まわった数'; a = E.n + '回'; lb = 'のこり'; b = fmt(Math.max(0, PC.LIM - E.t)) + '秒'; }
    g.hd = { a, b, la, lb };
  }
  function ui() { const m = MT_[mode], b = $('tbB'); b.querySelector('b').textContent = st === 'res' ? 'もう1回' : (st === 'play' && m.go && E.ph !== 'ready') ? m.go : m.b; b.querySelector('small').textContent = st === 'res' ? 'すぐ はじまる' : (st === 'play' && m.go && E.ph !== 'ready') ? '手をはなして着地' : m.bs; $('tbDemo').hidden = st !== 'demo'; document.querySelectorAll('[data-m]').forEach(q => { const on = q.dataset.m === mode; q.classList.toggle('on', on); q.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-lv]').forEach(q => { const on = q.dataset.lv === lv; q.classList.toggle('on', on); q.setAttribute('aria-pressed', on); }); $('tbHow').innerHTML = HOW[mode]; }
  const HOW = PC.HOW;

  // ---------- 1コマすすめる ----------
  function demoStep() { // おてほん：E.want() のとおりにボタンをおすだけ。体の動きは、遊ぶときと同じ計算
    if (E.res) { demoT += P.DT; if (demoT > 1.5) toDemo(); return; } if (E.wantAct() && E.t > .75 && E.ph !== 'push' && !(mode === 'swing' && E.amp < 45)) { if (mode === 'swing') E.setBend(false); E.act(); demoB = 1; } if (E.ph !== 'push' && E.ph !== 'air' && E.ph !== 'land') { const w = E.want(); if (w !== demoW) { demoW = w; } E.setBend(w); } if ((mode === 'mae' || mode === 'ashi') && E.t > 13 && E.ph === 'go' && !E.res) toDemo();
  }
  const slowK = (X, l) => !LV[l].slow ? 1 : X.mode === 'saka' && X.ph === 'kick' && X.want() && !X.bend ? LV[l].slow : X.mode === 'swing' && X.wantAct() ? .15 : 1; // やさしい：「いま」の所だけ、時間をゆっくりにする
  let demoB = 0;
  function advance(dt) {
    const sp = LV[st === 'demo' ? 'n' : lv].sp * slow * (st === 'demo' ? .85 : 1); acc += Math.min(dt, .05) * sp; let n = 0; while (acc >= P.DT && n++ < 70) { acc -= P.DT; if (st === 'demo') demoStep(); E.tick(); if (E.ev.length) { const ev = E.ev; E.ev = []; for (const e of ev) onEv(e[0], e[1]); } }
    const tg = st === 'play' ? slowK(E, lv) : 1; slow = lerp(slow, tg, tg < slow ? .35 : .05); stepCloth(C, E.S, dt * sp); camera(.09); demoB *= .93;
    cue = ''; if (st === 'play' && lv !== 'h') { if (E.ph === 'ready') cue = mode === 'saka' && E.S.tgt.hiA > -16 ? '' : 'b'; else if (lv === 'e' || tries < 4) { const ld = .22 * LV[lv].sp, w = E.want(ld); if (w && !hold) cue = 'a'; else if (!w && hold) cue = 'u'; if (mode === 'swing' && E.wantAct(ld)) cue = 'b'; } }
    if (snd && wg) { const m = P.com(E.S), v = Math.hypot(m.vx, m.vy); wg.gain.setTargetAtTime(st === 'res' ? 0 : clamp((v - 1.6) * .035, 0, .14), AC.currentTime, .05); wg.f.frequency.setTargetAtTime(300 + v * 140, AC.currentTime, .05); }
    const f = E.S.fa + E.S.fb; if (f > 1500 && wasF < 1500 && E.ph !== 'land') puff(P.pt(E.S, P.PT.ankA)[0], 5, .5); wasF = f;
    const a = P.pt(E.S, P.PT.ankA); trail.push([a[0], a[1], 0]); for (const t of trail) t[2] += dt * sp; while (trail.length && (trail[0][2] > .34 || trail.length > 60)) trail.shift();
    for (let i = dust.length - 1; i >= 0; i--) { const d = dust[i]; d.a += dt * sp; if (d.a > d.l) { dust.splice(i, 1); continue; } const q = Math.exp(-3.2 * dt * sp); d.vx *= q; d.vy = d.vy * q - (d.g ? 5 : .5) * dt * sp; d.x += (d.vx - .12) * dt * sp; d.y = Math.max(.005, d.y + d.vy * dt * sp); }
    for (let i = pops.length - 1; i >= 0; i--) { pops[i].a += dt; if (pops[i].a > 1.1) pops.splice(i, 1); } shake *= .86; flash *= .92;
  }
  let cu = '';
  function loop(dt) {
    if (!run) return; advance(dt); hud(); const A = $('tbA'), B = $('tbB'); if (st === 'demo') { A.classList.toggle('dm', E.bend); B.classList.toggle('dm', demoB > .3); } else { A.classList.remove('dm'); B.classList.remove('dm'); }
    if (cue !== cu) { cu = cue; A.classList.toggle('cue', cue === 'a'); A.classList.toggle('rel', cue === 'u'); B.classList.toggle('cue', cue === 'b'); $('tbTip').textContent = cue === 'a' ? 'いま、まげる！' : cue === 'u' ? 'はなして、のばす！' : cue === 'b' ? (mode === 'swing' ? 'いま、とぶ！' : mode === 'saka' ? '足がうしろ。いま、ける！' : 'スタートをおす') : ''; }
  }

//REST
  // ---------- くらべる（コマ送り） ----------
  function runModel() { const A = Act('saka', { str: 1, fr: .22, phase: 0 }); let g = 0; while (!A.res && g++ < 1200 * 6) { if (A.ph === 'ready' && A.t > .35 && Math.sin(A.t * TAU / PC.SWAY) < -.85) A.act(); A.setBend(A.want()); A.tick(); } return { rec: A.rec, el: A.elAt, d: A.dMin, dInv: A.dInv, ok: !!(A.res && A.res.ok), kt: A.rec.findIndex(q => q.ph !== 'ready'), bt: A.bendT }; }
  let ci = 0, cplay = false, cacc = 0, cc = null, cx2 = null, CV = null, cT = 0; const N0 = 78; // コマ数（1コマ＝1/60秒）
  function cmpSize() { cc = $('tbCmp'); cx2 = cc.getContext('2d'); const r = cc.getBoundingClientRect(); if (!r.width) return; cc.width = Math.round(r.width * DPR); cc.height = Math.round(r.height * DPR); cc._w = r.width; cc._h = r.height; CV = View(r.width, r.height); }
  const at = (R, i) => R.rec[clamp(R.kt - 6 + i, 0, R.rec.length - 1)], rq = q => ({ px: q.x, py: q.y, th: q.th });
  const gapOf = q => { const a = P.holdPt(rq(q), HIP); return { d: Math.hypot(a[0] - q.bx, a[1] - q.by), a }; };
  function cmpReady() { ci = Math.min(N0 - 1, 34); $('tbCr').value = ci; cplay = true; ci = 0; cacc = 0; cmpDraw(); }
  function cmpDraw() {
    if (!model || !cc || !cc._w) return; const g = cx2, w = cc._w, h = cc._h, s = Math.min(h / 2.15, w / 2.0); g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, w, h); const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#fdf1e0'); q.addColorStop(1, '#f3d8be'); g.fillStyle = q; g.fillRect(0, 0, w, h);
    CV.s = s; CV.cx = .02; CV.cy = 0; CV.gx = w * .48; CV.gy = h * .93; g.fillStyle = '#d9a981'; g.fillRect(0, CV.Y(0), w, h); g.fillStyle = 'rgba(90,50,60,.18)'; g.fillRect(0, CV.Y(0), w, 2);
    const me = lastRun, a = at(model, ci), A = rq(a), bx = CV.X(a.bx), by = CV.Y(a.by); g.strokeStyle = '#6b7488'; g.lineWidth = .05 * s; g.beginPath(); g.moveTo(CV.X(0), CV.Y(0)); g.lineTo(bx, by); g.globalAlpha = .28; g.stroke(); g.globalAlpha = 1;
    g.save(); g.globalAlpha = me ? .55 : 1; if (me) drawKid(g, CV, A, { flat: '#2f7fb8' }); else drawKid(g, CV, A, { face: 'try', C: null }); g.restore();
    let gm = null; if (me) { const b = at(me, ci); drawKid(g, CV, rq(b), { face: 'try', C: null }); gm = gapOf(b); }
    g.fillStyle = '#48505f'; g.beginPath(); g.arc(bx, by, .03 * s, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(bx + .008 * s, by - .010 * s, .010 * s, 0, TAU); g.fill();
    const mo = gapOf(a), ln = (z, col) => { g.strokeStyle = col; g.lineWidth = 3; g.setLineDash([5, 4]); g.beginPath(); g.moveTo(bx, by); g.lineTo(CV.X(z.a[0]), CV.Y(z.a[1])); g.stroke(); g.setLineDash([]); }; ln(mo, '#1f6fa8'); if (gm) ln(gm, '#d2351f');
    const el = q => 180 - P.jq({ th: q.th }, 'el') / D; $('tbCm').innerHTML = '<b style="color:#1f6fa8">おてほん</b> すきま ' + fmt(mo.d * 100) + 'cm・ひじ ' + fmt(el(a)) + '°'; $('tbCy').innerHTML = me ? '<b style="color:#c4351f">あなた</b> すきま ' + fmt(gm.d * 100) + 'cm・ひじ ' + fmt(el(at(me, ci))) + '°' : '<b style="color:#c4351f">あなた</b> さかあがりを1回すると、ここに重なります';
    const T = a.th[2] / D, ph = ci < 6 ? '① かまえ' : T < 40 ? '② ける・足をふり上げる' : T < 165 ? '③ ちぢんで、おなかを棒へ' : T < 285 ? '④ 棒をまわる' : '⑤ のばして、体を起こす'; $('tbCp').textContent = ph + '（けってから ' + fmt(Math.max(0, (ci - 6) / 60), 2) + '秒）';
    $('tbCr').value = ci;
  }
  // ---------- 図かん ----------
  function zukan() {
    const box = $('tbZu'); box.textContent = ''; let n = 0; SK.forEach(k => { const got = !!sv.got[k[0]]; if (got) n++; const d = document.createElement('div'); d.className = 'tb-card' + (got ? ' got' : ''); const q = document.createElement('canvas'); q.width = 176; q.height = 152; q.setAttribute('aria-hidden', 'true'); const b = document.createElement('b'), s = document.createElement('small'); b.textContent = got ? k[1] : '？？？'; s.textContent = got ? k[2] : 'ヒント：' + k[3]; d.append(q, b, s); box.append(d); card(q, k, got); }); $('tbZn').textContent = n + ' / ' + SK.length;
  }
  function card(q, k, got) { const g = q.getContext('2d'), p = k[4], S = P.make({ py: 1 }); q._w = 176; const j = p[1], o = { el: j[0], sh: j[1], hiA: j[2], hiB: j[3], knA: j[4], knB: j[5], ne: 0 }; P.setJ(S, p[0], o); const V2 = View(176, 152), m = P.com(S); V2.s = 82; V2.gx = 88; V2.gy = 78; V2.cx = lerp(m.x, 0, .35); V2.cy = lerp(m.y, 1, .35); const w = g.createLinearGradient(0, 0, 0, 152); if (got) { w.addColorStop(0, '#8a74a6'); w.addColorStop(.7, '#f7b07e'); w.addColorStop(1, '#ffe0a0'); } else { w.addColorStop(0, '#ddd6cf'); w.addColorStop(1, '#ece6dc'); } g.fillStyle = w; g.fillRect(0, 0, 176, 152); const air = p[2]; const X0 = V2.X(0), Y0 = V2.Y(1); if (!air) { g.strokeStyle = got ? '#3f6c92' : '#b5aea6'; g.lineWidth = 5; g.beginPath(); g.moveTo(X0, Y0); g.lineTo(X0, 152); g.stroke(); } drawKid(g, V2, S, got ? { face: 'happy', C: null } : { flat: '#a9a29b' }); if (!air) { g.fillStyle = got ? '#48505f' : '#8d867f'; g.beginPath(); g.arc(X0, Y0, 5, 0, TAU); g.fill(); } }

  // ---------- 実験 ----------
  const X1 = PC.X1; let lab = 0; const LC = [null, null, null], L1 = { u: 0, a: 0, turns: 0 }, L2 = { run: null, lines: {}, w: 0 }, L3 = { v: .1 };
  const mixQ = (a, b, u) => { const o = {}; for (const k in a) o[k] = lerp(a[k], b[k], u); return o; };
  function labI(u) { const S = P.make({ px: 0, py: 0 }); P.setJ(S, 0, mixQ(X1.a, X1.b, u)); const m = P.com(S); return { S, m, I: P.spin(S, m.x, m.y).I }; }
  function labSize() { ['lb1', 'lb2', 'lb3'].forEach((id, i) => { const q = $(id), r = q.getBoundingClientRect(); if (!r.width) return; q.width = Math.round(r.width * DPR); q.height = Math.round(r.height * DPR); q._w = r.width; q._h = r.height; LC[i] = { g: q.getContext('2d'), w: r.width, h: r.height, V: View(r.width, r.height) }; }); }
  const bgL = (o) => { const g = o.g; g.setTransform(DPR, 0, 0, DPR, 0, 0); const q = g.createLinearGradient(0, 0, 0, o.h); q.addColorStop(0, '#33406f'); q.addColorStop(1, '#8a6f9c'); g.fillStyle = q; g.fillRect(0, 0, o.w, o.h); return g; };
  const I0_ = labI(0).I, L0_ = I0_ * X1.w0;
  function lab1(dt) {
    const o = LC[0]; if (!o) return; const r = labI(L1.u), w = L0_ / r.I; L1.a += w * dt; const g = bgL(o), s = o.h / 2.25, cx = o.w * .29, cy = o.h * .5, RR = Math.min(s * .84, cx - 8); const S = P.make({ px: 0, py: 0 }), q = mixQ(X1.a, X1.b, L1.u); P.setJ(S, L1.a / D, q); const m = P.com(S); o.V.s = s; o.V.cx = m.x; o.V.cy = m.y; o.V.gx = cx; o.V.gy = cy;
    g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2; g.beginPath(); g.arc(cx, cy, RR, 0, TAU); g.stroke(); drawKid(g, o.V, S, { face: 'smile', C: null }); g.strokeStyle = '#ffd36b'; g.fillStyle = '#ffd36b'; const len = clamp(w / 14, .1, 1) * 2.6, r2 = RR; g.lineWidth = 6; g.beginPath(); g.arc(cx, cy, r2, -.3 - len * .0, -.3 - len, true); g.stroke(); const a = -.3 - len, ax = cx + Math.cos(a) * r2, ay = cy + Math.sin(a) * r2; g.beginPath(); g.moveTo(ax + Math.sin(a) * 15, ay - Math.cos(a) * 15); g.lineTo(ax + Math.cos(a) * 11, ay + Math.sin(a) * 11); g.lineTo(ax - Math.cos(a) * 11, ay - Math.sin(a) * 11); g.fill();
    const bx = o.w * .60, bw = o.w * .36, bar = (y, t, v, k, col, tx) => { g.font = '800 12px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.fillText(t, bx, y); g.textAlign = 'right'; g.fillText(tx, bx + bw, y + 31); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(bx, y + 6, bw, 10); g.fillStyle = col; g.fillRect(bx, y + 6, bw * clamp(k, 0, 1), 10); };
    bar(o.h * .16, '回りにくさ I', r.I, r.I / I0_, '#8fd0ff', fmt(r.I, 2) + ' kg·m²'); bar(o.h * .44, '回る速さ ω', w, w / (X1.w0 * 4.6), '#ffd36b', fmt(w / TAU, 2) + ' 回/秒'); bar(o.h * .72, 'いきおい L＝I×ω', L0_, .5, '#8ce0a8', fmt(r.I * w, 1) + '（同じ）');
    $('l1o').innerHTML = '体をのばしたときとくらべて、回りにくさは <b>' + fmt(r.I / I0_, 2) + '倍</b>、回る速さは <b>' + fmt(I0_ / r.I, 2) + '倍</b>。かけ算した「いきおい」は、ずっと同じです。';
  }
  const PLN = PC.PLN;
  function l2start(i) { const A = Act('swing', { amp: PC.AMP0, fr: .32 }); L2.run = { i, A, e0: null, raw: [], pts: [], t: 0 }; L2.w = i; document.querySelectorAll('[data-pl]').forEach(b => b.classList.toggle('on', +b.dataset.pl === i)); }
  function lab2(dt) {
    const o = LC[1]; if (!o) return; if (!L2.run) l2start(1); const R = L2.run, A = R.A;
    if (A.t < X1.T2) { let n = Math.min(75, Math.round(Math.min(dt, .04) * 1.6 / P.DT)); while (n-- > 0 && A.t < X1.T2) { const p = PLN[R.i], f = A.dir > 0; A.setBend(p[2] === 'never' ? false : p[2] === 'low' ? f && A.phi > -6 && A.phi < 78 : p[2] === 'back' ? !f && A.phi > -78 && A.phi < 6 : f && A.phi < -2); A.tick(); A.ev.length = 0; if (R.pts.length < A.t / .06) { const e = P.energy(A.S); if (R.e0 === null) { const Z = P.make({ py: PC.HB2 }); Z.bar.y = Z.bar.oy = PC.HB2; P.setJ(Z, 0, PC.POSE.swing.off); R.e0 = P.energy(Z).u; } R.raw.push(e.k + e.u - R.e0); const z = R.raw.slice(-17); R.pts.push([A.t, z.reduce((a, b) => a + b, 0) / z.length]); } } if (A.t >= X1.T2) { L2.lines[R.i] = { pts: R.pts, amp: A.amp }; l2txt(); } }
    const g = bgL(o), s = o.h / 3.35, V2 = o.V; V2.s = s; V2.cx = 0; V2.cy = PC.HB2; V2.gx = Math.min(o.w * .24, s * 1.45); V2.gy = o.h * .52; const x0 = V2.X(0), y0 = V2.Y(PC.HB2); g.strokeStyle = '#a9b6d6'; g.lineWidth = 4; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, o.h); g.stroke(); drawKid(g, V2, A.S, { face: A.bend ? 'try' : 'smile', C: null }); g.fillStyle = '#e8ecf5'; g.beginPath(); g.arc(x0, y0, 5, 0, TAU); g.fill();
    const L = o.w * .50, Rr = o.w - 10, T = 26, B = o.h - 24, my = X1.EM; g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(L, T); g.lineTo(L, B); g.lineTo(Rr, B); g.stroke(); g.font = '700 11px ' + FONT; g.fillStyle = '#fff'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText('エネルギー J（1秒の平均）', L, T - 10); g.textAlign = 'right'; g.fillText(X1.T2 + '秒', Rr, B + 15); g.textAlign = 'left'; g.fillText('0', L, B + 15);
    for (let v = 100; v <= my; v += 100) { const y = B - (B - T) * v / my; g.strokeStyle = 'rgba(255,255,255,.12)'; g.beginPath(); g.moveTo(L, y); g.lineTo(Rr, y); g.stroke(); g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,.75)'; g.fillText(v, L - 4, y + 4); }
    const pl = (p, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.beginPath(); p.forEach((q, i) => { const x = L + (Rr - L) * q[0] / X1.T2, y = B - (B - T) * clamp(q[1] / my, 0, 1); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); }; for (const k in L2.lines) if (+k !== R.i) { g.globalAlpha = .6; pl(L2.lines[k].pts, PLN[k][1], 2); g.globalAlpha = 1; } pl(R.pts, PLN[R.i][1], 3);
  }
  function l2txt() { const r = PLN.map((p, i) => L2.lines[i] ? '<li><i style="background:' + p[1] + '"></i>' + p[0] + '：' + X1.T2 + '秒後のふれはば <b>' + fmt(L2.lines[i].amp) + '度</b></li>' : '').join(''); $('l2o').innerHTML = r ? '<ul>' + r + '</ul>' : ''; }
  function l3calc(u) { // うでと足のまげぐあいだけを変える。重心が棒の真横に来る向きまで、体ごと回してくらべる（いちばん力がいる向き）
    const S = P.make({ px: 0, py: 1.05 }), q = { el: lerp(6, 64, u), sh: lerp(60, 212, u), hiA: lerp(60, 100, u), hiB: lerp(52, 92, u), knA: lerp(6, 40, u), knB: lerp(10, 46, u), ne: 20 }; P.setJ(S, 90, q); let m = P.com(S); P.setJ(S, 90 + 90 - Math.atan2(m.x, 1.05 - m.y) / D, q); m = P.com(S); return { S, m, d: Math.abs(m.x), tq: PC.M * PC.G * Math.abs(m.x) };
  }
  function lab3() {
    const o = LC[2]; if (!o) return; const r = l3calc(L3.v), g = bgL(o), V2 = o.V, s = Math.min(o.h / 1.55, o.w / 2.0); V2.s = s; V2.cx = 0; V2.cy = 1.05; V2.gx = o.w * .40; V2.gy = o.h * .55; const x0 = V2.X(0), y0 = V2.Y(1.05); g.strokeStyle = '#a9b6d6'; g.lineWidth = 5; g.globalAlpha = .5; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0, o.h); g.stroke(); g.globalAlpha = 1; drawKid(g, V2, r.S, { face: 'try', C: null }); g.fillStyle = '#fff'; g.beginPath(); g.arc(x0, y0, 6, 0, TAU); g.fill();
    const mx = V2.X(r.m.x), my = V2.Y(r.m.y); g.strokeStyle = '#ffd36b'; g.setLineDash([5, 4]); g.lineWidth = 2; g.beginPath(); g.moveTo(x0, y0 - .42 * s); g.lineTo(x0, y0 + .5 * s); g.moveTo(mx, y0 - .42 * s); g.lineTo(mx, my); g.stroke(); g.setLineDash([]); g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y0 - .36 * s); g.lineTo(mx, y0 - .36 * s); g.stroke(); arrow(g, mx, my, mx, my + .46 * s, '#ff7a5c', 5); g.fillStyle = '#fff'; g.beginPath(); g.arc(mx, my, 6, 0, TAU); g.fill(); g.fillStyle = '#ff7a5c'; g.beginPath(); g.arc(mx, my, 3.4, 0, TAU); g.fill(); tag(g, (x0 + mx) / 2, y0 - .47 * s, '横のきょり ' + fmt(r.d * 100) + 'cm', '#7a4a00', 12); tag(g, mx + 8, Math.min(o.h - 14, my + .56 * s), '重さ ' + fmt(PC.M * PC.G) + ' N', '#b03a20', 12);
    const bx = o.w - 34, H = o.h - 60; g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(bx, 34, 18, H); const k = clamp(r.tq / l3calc(0).tq, 0, 1); g.fillStyle = mixc('#8ce0a8', '#ff7a5c', k); g.fillRect(bx, 34 + H * (1 - k), 18, H * k); g.font = '800 11px ' + FONT; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('ひつような力', bx - 6, 20);
    $('l3o').innerHTML = '棒のまわりに体を持ち上げておくのに、<b>' + fmt(r.tq) + ' N·m</b> の回す力がいります（重さ ' + fmt(PC.M * PC.G) + ' N × ' + fmt(r.d, 2) + ' m）。うでをのばしたときの <b>' + fmt(r.tq / l3calc(0).tq * 100) + '%</b> です。';
  }
  function setLab(i) { lab = i; [0, 1, 2].forEach(k => { $('lab' + k).hidden = k !== i; }); document.querySelectorAll('[data-lab]').forEach(b => { const on = +b.dataset.lab === i; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); labSize(); if (i === 2) lab3(); }
  let labVis = false, cmpVis = false, lt = 0;
  function loop2(t) { requestAnimationFrame(loop2); const dt = Math.min(.05, (t - lt) / 1000 || 0); lt = t; if (document.hidden) return; if (cmpVis && cplay) { cacc += dt * 60 * .4; if (cacc >= 1) { ci += Math.floor(cacc); cacc %= 1; if (ci >= N0) { ci = 0; } cmpDraw(); } } if (labVis && !RM || labVis && lab === 1) { if (lab === 0) lab1(dt); else if (lab === 1) lab2(dt); } }

  // ---------- 操作 ----------
  const setMode = m => { mode = m; streak = 0; tries = 0; $('tbCmpBox').hidden = m !== 'saka'; toDemo(); camera(1); if (m === 'saka') { cmpSize(); cmpDraw(); } };
  const setLv = l => { lv = l; sv.lv = l; streak = 0; save(); if (st === 'play') toPlay(false); ui(); };
  const A_ = $('tbA'), B_ = $('tbB'), held = new Set();
  const snc = () => bend(held.size > 0);
  A_.addEventListener('pointerdown', e => { e.preventDefault(); try { A_.setPointerCapture(e.pointerId); } catch (x) { } held.add(e.pointerId); snc(); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) A_.addEventListener(n, e => { held.delete(e.pointerId); snc(); }); window.addEventListener('blur', () => { held.clear(); snc(); });
  B_.addEventListener('pointerdown', e => { e.preventDefault(); press(); }); for (const b of [A_, B_]) b.addEventListener('contextmenu', e => e.preventDefault()); B_.addEventListener('click', e => { if (e.detail === 0) press(); });
  document.addEventListener('keydown', e => { const t = e.target.tagName; if (e.ctrlKey || e.metaKey || e.altKey || t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || !vis) return; if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) { held.add('k'); snc(); } } else if (e.key === 'Enter' && t !== 'BUTTON' && t !== 'A' && t !== 'SUMMARY' && !e.repeat) { e.preventDefault(); press(); } }); document.addEventListener('keyup', e => { if (e.code === 'Space') { held.delete('k'); snc(); } });
  document.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.m))); document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => setLv(b.dataset.lv)));
  $('tbPau').addEventListener('click', () => { run = !run; $('tbPau').textContent = run ? '⏸ とめる' : '▶ うごかす'; $('tbPau').setAttribute('aria-pressed', !run); });
  $('tbResX').addEventListener('click', () => { const b = $('tbCmpBox'); (mode === 'saka' ? b : $('tbZuBox')).scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' }); });
  $('tbCr').max = N0 - 1; $('tbCr').addEventListener('input', () => { cplay = false; $('tbCk').textContent = '▶ うごかす'; ci = +$('tbCr').value; cmpDraw(); }); const stepC = d => { cplay = false; $('tbCk').textContent = '▶ うごかす'; ci = clamp(ci + d, 0, N0 - 1); cmpDraw(); }; $('tbC0').addEventListener('click', () => stepC(-1)); $('tbC1').addEventListener('click', () => stepC(1)); $('tbCk').addEventListener('click', () => { cplay = !cplay; $('tbCk').textContent = cplay ? '⏸ とめる' : '▶ うごかす'; });
  document.querySelectorAll('[data-lab]').forEach(b => b.addEventListener('click', () => setLab(+b.dataset.lab))); $('l1s').addEventListener('input', e => { L1.u = +e.target.value / 100; if (RM) lab1(.02); }); $('l3s').addEventListener('input', e => { L3.v = +e.target.value / 100; lab3(); }); document.querySelectorAll('[data-pl]').forEach(b => b.addEventListener('click', () => l2start(+b.dataset.pl)));
  // シェア
  const shareText = () => { const p = [], u = ['', '回転']; MODES.forEach(m => { const b = Math.max(...Object.keys(LV).map(l => sv.best[m + '_' + l] || 0)); if (b) p.push(MT_[m].nm + ' ' + b + (m === 'mae' || m === 'ashi' ? '回転' : '点')); }); return (p.length ? 'てつぼうの記録：' + p.join('・') + '。' : '') + 'わざ図かん ' + $('tbZn').textContent + '｜てつぼう シミュレーター'; };
  const fl = s => { const b = $('copyBtn'), o = '結果をコピー'; b.textContent = s; setTimeout(() => b.textContent = o, 1600); };

  let rz = 0, lw = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (Math.abs(innerWidth - lw) < 2) return; lw = innerWidth; size(); cmpSize(); cmpDraw(); labSize(); if (lab === 2) lab3(); }, 150); }); lw = innerWidth;
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.target.id === 'view3d') vis = e.isIntersecting; else if (e.target.id === 'tbCmp') cmpVis = e.isIntersecting; else labVis = e.isIntersecting; })); io.observe($('view3d')); io.observe($('tbCmp')); io.observe($('tbLab')); } else labVis = cmpVis = true;
  E = newAct(true); size(); toDemo(); zukan(); setLab(0); lab1(0); cmpSize(); setTimeout(() => { model = runModel(); if (!lastRun) { ci = 30; cmpDraw(); cplay = !RM; $('tbCk').textContent = cplay ? '⏸ とめる' : '▶ うごかす'; } }, 60);
  if (RM) { run = false; $('tbPau').textContent = '▶ うごかす'; hud(); const wk = () => { if (!run) { run = true; $('tbPau').textContent = '⏸ とめる'; } }; A_.addEventListener('pointerdown', wk); B_.addEventListener('pointerdown', wk); }
  requestAnimationFrame(loop2);

  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ P, PC, Act, HIP, KNEE, LV, BL, SFX, dust, trail, joints, headFrame, setMode, setLv, press, bend, toDemo, toPlay, shareText, frame: loop, setRun: v => { if (run !== v) $('tbPau').click(); }, tap: () => { if (st !== 'play' || E.ph === 'ready') press(); }, get E() { return E; }, get C() { return C; }, get st() { return st; }, get mode() { return mode; }, get lv() { return lv; }, get hold() { return hold; }, get faceS() { return faceS; }, get gph() { return gph; }, get resT() { return resT; }, get run() { return run; } }));
  // ---------- テスト用 ----------
  const jitter = (r, ms) => (r() + r() + r() - 1.5) / 1.5 * ms * 2;
  window.__t = {
    PC, P, Act, get E() { return E; }, get s() { return { mode, lv, st, ph: E.ph, T: +E.T().toFixed(1), res: E.res, got: Object.keys(sv.got), best: sv.best, streak, model: model && { ok: model.ok, el: model.el, dInv: model.dInv } }; }, setMode, setLv, press, bend, l3calc, labI,
    // 自動プレイ：ヒントどおりにおす人が、ms ミリ秒くらいずれておすとき（seed で毎回変わる）
    // rt=ヒントを見てから指が動くまでの時間（ミリ秒・本当の時間）、ms=ばらつき
    play(m, l, rt, ms, seed) { const r = rng(seed), L = LV[l], X = Act(m, { str: L.str * (.98 + .04 * r()), assist: m === 'saka' ? L.as : 0, wait: L.wait, phase: r() * PC.SWAY, fr: m === 'mae' ? L.fm : L.fr }), t0 = .3 + r(), q = [], dl = () => Math.max(0, rt + jitter(r, ms)) / 1000; let w = false, js = 0, T = 0; const ld = l === 'h' ? 0 : .22 * L.sp; while (!X.res && X.t < 100) { T += P.DT / (L.sp * slowK(X, l)); if (X.ph === 'ready' && X.t > t0) X.act(); else if (m === 'swing' && !js && X.wantAct(ld)) { js = 1; q.push([T + dl(), 'a']); } const n = X.want(ld); if (n !== w) { w = n; q.push([T + dl(), n]); } while (q.length && q[0][0] <= T) { const z = q.shift(); if (z[1] === 'a') { X.setBend(false); X.act(); } else if (X.ph !== 'push' && X.ph !== 'air') X.setBend(z[1]); } X.tick(); } return { ok: m === 'saka' ? X.res.ok : m === 'swing' ? !!X.res.up : X.n > 0, n: X.n, pts: X.res && X.res.pts, why: X.res && X.res.why, dist: X.res && X.res.dist }; },
    many(m, l, rt, ms, n) { let w = 0, a = []; for (let i = 0; i < n; i++) { const q = this.play(m, l, rt, ms, 91 * i + 3); if (q.ok) w++; a.push(m === 'swing' ? q.pts : m === 'saka' ? q.why : q.n); } return { win: w + '/' + n, a }; },
    // でたらめ操作：関節がはなれない・角度のはんい・数の異常がないか
    fuzz(m, sec, seed) { const r = rng(seed); let X = Act(m, {}), mx = 0, bad = 0, jm = 0, hi = 0, runs = 1, sl = 0; for (let t = 0; t < sec; t += P.DT) { if (r() < .004) X.setBend(r() < .5); if (r() < .0012) X.act(); if (X.res && r() < .001) { X = Act(m, {}); runs++; } X.tick(); const S = X.S; for (let j = 0; j < P.NL; j++) { if (!isFinite(S.th[j]) || !isFinite(S.w[j])) bad++; mx = Math.max(mx, Math.abs(S.w[j])); } for (const n of P.JN) { const q = P.jq(S, n) / D, J = P.J[n]; jm = Math.max(jm, J[3] - q, q - J[4]); } const c = P.com(S); hi = Math.max(hi, c.y); if (c.y < 0 || Math.abs(c.x) > 12) sl++; } return { bad, runs, maxW: +mx.toFixed(1), overLimitDeg: +jm.toFixed(1), topY: +hi.toFixed(2), out: sl }; },
  };
})();
