// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_yakyu_hit_tsunagu.py が作る
export const g = {};
const GM = g;   // 3Dの画面（view3d.js）とのつなぎ
(() => {
  'use strict';
  const K = {"M": 0.14529, "R": 0.03689, "BASE": 27.432, "PD": 18.4404, "PLW": 0.2159, "FL": 97.536, "FC": 121.92, "SKIN": 28.956, "CD": 0.326, "EA": 0.214, "RHO": 1.2, "G": 9.80665, "RBAT": 0.03315, "RSW": 0.7112, "CY": 0.6096, "EAK": 0.0026, "DXMAX": 18.0, "BMAX": 50.0, "LATEMS": 20.0, "ZLO": 0.5, "ZHI": 1.05, "ZMID": 0.78, "PIN": 0.68, "PEXT": 1.8, "PREL": 1.8, "WIND": 0.9, "FH": 3.0, "FARM": 1.0, "FSPD": 7.0, "FREACT": 0.5, "GARM": 0.8, "GSPD": 5.2, "FJUMP": 2.6, "GANG": 10, "GB0": 0.85, "GB1": 0.45, "GDEC": 5.5, "RDELAY": 0.9, "RLEAD_T": 0.3, "LEAD": 3.0, "TURN": 0.25, "XFER": 1.1, "THROW": 33.0, "MARGIN": 0.3, "PS": 1.25, "ASX": 4.0, "ASY": 1.1, "AST": 5.0, "AAIM": -1.5, "PXW": 0.52, "PZ0": 0.2, "PZ1": 1.36, "RSPD": 8.2296, "AVG": 0.2443}, CHS = [{"n": "コツン・コロスケ", "t": "ゴロを転がす", "hand": 1, "mph": 63, "att": -3, "late": 0, "fps": 27, "col": "#f59e0b"}, {"n": "スルリ・ハヤテ", "t": "足がとても速い（左打ち）", "hand": -1, "mph": 64, "att": 4, "late": 0, "fps": 30, "col": "#06b6d4"}, {"n": "ビシット・ライナ", "t": "ライナーを打つ", "hand": 1, "mph": 70, "att": 7, "late": 0, "fps": 27, "col": "#3b82f6"}, {"n": "ドカン・ソラタ", "t": "フライを上げる", "hand": 1, "mph": 74, "att": 14, "late": 0, "fps": 27, "col": "#ef4444"}, {"n": "ユルリ・オソミ", "t": "ふり遅れ気味（左打ち）", "hand": -1, "mph": 67, "att": 10, "late": 4, "fps": 27, "col": "#22c55e"}, {"n": "ドッシリ・ガンタ", "t": "力はあるが足がおそい", "hand": 1, "mph": 72, "att": 12, "late": 0, "fps": 23, "col": "#a855f7"}, {"n": "ピタリ・アテル", "t": "低いライナーを打つ", "hand": 1, "mph": 66, "att": 6, "late": 0, "fps": 27, "col": "#ec4899"}, {"n": "ポツリ・シズク", "t": "小がらでコツコツ（左打ち）", "hand": -1, "mph": 61, "att": 5, "late": 0, "fps": 27, "col": "#14b8a6"}, {"n": "ニコリ・ハレ", "t": "バランスがよい", "hand": 1, "mph": 65, "att": 8, "late": 0, "fps": 27, "col": "#f97316"}], PT = [{"k": "fast", "n": "ストレート", "kmh": 140, "bx": 0.0, "bz": 0.0, "w": 0.55}, {"k": "slow", "n": "おそい球", "kmh": 118, "bx": 0.0, "bz": 0.12, "w": 0.25}, {"k": "curve", "n": "カーブ", "kmh": 108, "bx": 0.22, "bz": 0.34, "w": 0.2}], FLD = [{"n": "投", "x": 0.0, "y": 17.54, "of": 0}, {"n": "捕", "x": 0.0, "y": -1.3, "of": 0}, {"n": "一", "x": 14.71, "y": 22.64, "of": 0}, {"n": "二", "x": 9.22, "y": 39.95, "of": 0}, {"n": "遊", "x": -9.22, "y": 39.95, "of": 0}, {"n": "三", "x": -14.71, "y": 22.64, "of": 0}, {"n": "左", "x": -36.82, "y": 75.5, "of": 1}, {"n": "中", "x": 0.0, "y": 94.0, "of": 1}, {"n": "右", "x": 36.82, "y": 75.5, "of": 1}], SV = {"la": [[-30, 144, 2311], [-25, 221, 3333], [-20, 475, 4390], [-15, 809, 5333], [-10, 1273, 6518], [-5, 2079, 7504], [0, 3432, 8395], [5, 4973, 9177], [10, 7194, 9383], [15, 5998, 9437], [20, 4721, 9166], [25, 3829, 8685], [30, 2337, 7421], [35, 1085, 5940], [40, 391, 4463], [45, 148, 3496], [50, 97, 2989], [55, 48, 2533]], "ev": [[40, 63, 378], [45, 86, 647], [50, 164, 1141], [55, 268, 1769], [60, 490, 2950], [65, 1148, 4868], [70, 1834, 7145], [75, 2069, 9125], [80, 2315, 11465], [85, 2819, 14313], [90, 3946, 17560], [95, 6241, 19831], [100, 9469, 19489], [105, 7375, 11578], [110, 1952, 2677], [115, 139, 184]], "cls": {"g": [14562, 54560], "l": [17913, 27986], "f": [7811, 30679], "p": [178, 12310]}, "tot": [40464, 125535]}, MIX = [0.7386, 0.1647, 0.0187, 0.078], LV = [{"k": "easy", "n": "やさしい", "slow": 6, "mag": 3.5, "mark": 1}, {"k": "normal", "n": "ふつう", "slow": 4, "mag": 2.5, "mark": 1}, {"k": "hard", "n": "むずかしい", "slow": 2.5, "mag": 1.8, "mark": 0}];
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const rad = d => d * Math.PI / 180, deg = r => r * 180 / Math.PI, sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const G = K.G, Q = Math.PI / 4, MPH = 0.44704, FT = 0.3048, LIM = K.R + K.RBAT, B1 = K.BASE / Math.SQRT2;
  const KD = K.RHO * Math.PI * K.R * K.R * K.CD / (2 * K.M);
  const BP = [[0, 0], [B1, B1], [0, 2 * B1], [-B1, B1], [0, 0], [0, K.PD]];   // 0本塁 1〜3塁 4本塁 5投手
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const gauss = r => { let u = 0; for (let i = 0; i < 6; i++) u += r(); return (u - 3) * Math.SQRT2; };
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  let RM = !!(MQ && MQ.matches);
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { RM = e.matches; });
  const pc = n => { let c = 0; while (n) { c += n & 1; n >>= 1; } return c; };
  const a3 = x => x.toFixed(3).replace(/^0\./, '.');

  // ---------- 投球・ミート・打球 ----------
  const fenceR = phi => K.FL + (K.FC - K.FL) * Math.cos(2 * Math.min(Math.abs(phi), Q));
  function pitchInfo(pt, zt) { const v0 = pt.kmh / 3.6, D = K.PD - K.PEXT - K.CY, T = (Math.exp(KD * D) - 1) / (KD * v0), vp = v0 * Math.exp(-KD * D), vz = (zt - K.PREL + G * T * T / 2) / T - G * T; return { T, vp, desc: deg(Math.atan2(-vz, vp)) }; }
  // dx：しんが左右に何cmずれたか。dy：しんがボールの中心より何cm上か（−で下）。timing：ms（−で早い）
  function contactCalc(o) {
    const ch = o.ch || CHS[2], pt = o.pt || PT[0], zt = o.zt == null ? K.ZMID : o.zt, P = pitchInfo(pt, zt), dx = o.dx || 0, dy = o.dy || 0, tm = (o.timing || 0) + ch.late;
    const beta = -deg(ch.mph * MPH / K.RSW * tm / 1000), E = -dy / 100;
    if (Math.abs(beta) > K.BMAX) return { ok: false, why: tm < 0 ? 'early' : 'late' };
    if (Math.abs(E) >= LIM * 0.98 || Math.abs(dx) > K.DXMAX) return { ok: false, why: 'off' };
    const ea = K.EA - K.EAK * dx * dx, b = rad(beta), psi = Math.asin(E / LIM), al = rad(ch.att), de = rad(P.desc), vb = ch.mph * MPH;
    const nh = [-Math.sin(b), Math.cos(b)], n = [Math.cos(psi) * nh[0], Math.cos(psi) * nh[1], Math.sin(psi)];
    const vbat = [vb * Math.cos(al) * nh[0], vb * Math.cos(al) * nh[1], vb * Math.sin(al)], vball = [0, -P.vp * Math.cos(de), -P.vp * Math.sin(de)];
    const dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2];
    const pn = -dot(vball, n), bn = dot(vbat, n), on = ea * pn + (1 + ea) * bn;
    if (pn + bn <= 0 || on <= 0) return { ok: false, why: 'tip' };
    const u = [0, 1, 2].map(i => vball[i] - vbat[i]), un = dot(u, n), ut = u.map((x, i) => x - un * n[i]);
    const vo = [0, 1, 2].map(i => on * n[i] + vball[i] + pn * n[i] - (2 / 7) * ut[i]);
    if (ch.hand < 0) vo[0] = -vo[0];
    const v = Math.hypot(vo[0], vo[1], vo[2]);
    return { ok: true, v, ang: deg(Math.asin(vo[2] / v)), dir: deg(Math.atan2(vo[0], vo[1])), beta, ea, zt };
  }
  // 重力＋空気の抵抗。地面に落ちたあとは、まっすぐ転がっておそくなる（設定）
  function flight(v, ang, dir, h0, dt) {
    dt = dt || 0.004; const e = rad(ang), d = rad(dir);
    let x = 0, y = K.CY, z = h0 == null ? K.ZMID : h0, vx = v * Math.cos(e) * Math.sin(d), vy = v * Math.cos(e) * Math.cos(d), vz = v * Math.sin(e), t = 0, apex = z, hr = false, wall = false, past = false;
    const pts = [[0, x, y, z]];
    while (t < 14) {
      const k = KD * Math.hypot(vx, vy, vz), mx = vx - k * vx * dt / 2, my = vy - k * vy * dt / 2, mz = vz + (-G - k * vz) * dt / 2, k2 = KD * Math.hypot(mx, my, mz);
      const px = x, py = y, pz = z; x += mx * dt; y += my * dt; z += mz * dt; vx -= k2 * mx * dt; vy -= k2 * my * dt; vz += (-G - k2 * mz) * dt; t += dt;
      if (z > apex) apex = z;
      if (!past && y > 0) { const ph = Math.atan2(x, y), r = Math.hypot(x, y), rf = fenceR(ph); if (Math.abs(ph) <= Q && r >= rf) { past = true; const r0 = Math.hypot(px, py), f = clamp((rf - r0) / ((r - r0) || 1), 0, 1), zc = pz + (z - pz) * f; if (zc > K.FH) hr = true; else { x = px + (x - px) * f; y = py + (y - py) * f; t = t - dt + dt * f; pts.push([t, x, y, Math.max(0, zc)]); const td = Math.sqrt(2 * Math.max(0, zc) / G); t += td; pts.push([t, x, y, 0]); wall = true; z = 0; break; } } }
      if (z <= 0 && vz < 0) { const f = pz / ((pz - z) || 1); x = px + (x - px) * f; y = py + (y - py) * f; t = t - dt + dt * f; z = 0; pts.push([t, x, y, 0]); break; }
      pts.push([t, x, y, z]);
    }
    const vh = wall ? 0 : Math.hypot(vx, vy), imp = Math.atan2(-vz, vh || 1e-9), ph = Math.atan2(x, y), fair = hr || (y > 0 && Math.abs(ph) <= Q + 1e-9);
    const ux = Math.sin(d), uy = Math.cos(d), v1 = wall ? 0 : vh * Math.max(0.2, K.GB0 - K.GB1 * Math.sin(Math.max(0, imp)));
    let sMax = v1 * v1 / (2 * K.GDEC);
    if (!hr && !wall && fair) { let s = 0; while (s < sMax) { const X1 = x + ux * (s + 1), Y1 = y + uy * (s + 1); if (Math.hypot(X1, Y1) >= fenceR(Math.atan2(X1, Y1)) - 0.4) break; s += 1; } sMax = Math.min(sMax, s); }
    const tRoll = v1 > 0 ? (v1 - Math.sqrt(Math.max(0, v1 * v1 - 2 * K.GDEC * sMax))) / K.GDEC : 0;
    return { v, ang, dir, pts, T: t, xe: x, ye: y, dist: Math.hypot(x, y), apex, hr, wall, fair, ux, uy, v1, sMax, tRoll, dt };
  }
  function ballAt(F, t) {
    if (t <= F.T) { const p = F.pts; let i = clamp(Math.floor(t / F.dt), 0, p.length - 2); while (i > 0 && p[i][0] > t) i--; while (i < p.length - 2 && p[i + 1][0] < t) i++; const a = p[i], b = p[i + 1], f = clamp((t - a[0]) / ((b[0] - a[0]) || 1), 0, 1); return [a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f]; }
    const tau = Math.min(t - F.T, F.tRoll), s = Math.min(F.sMax, Math.max(0, F.v1 * tau - K.GDEC * tau * tau / 2)); return [F.xe + F.ux * s, F.ye + F.uy * s, 0];
  }
  const kindOf = a => a < K.GANG ? 'g' : a < 25 ? 'l' : a <= 50 ? 'f' : 'p';
  const KN = { g: 'ゴロ', l: 'ライナー', f: 'フライ', p: 'ポップフライ' };
  function who(x, y, t, ground) { let best = -1, bm = 0; for (let i = 0; i < FLD.length; i++) { const f = FLD[i], m = Math.hypot(f.x - x, f.y - y) - ((ground ? K.GARM : K.FARM) + (ground && !f.of ? K.GSPD : K.FSPD) * Math.max(0, t - K.FREACT)); if (m <= 0 && m < bm) { bm = m; best = i; } } return best; }
  function fieldBall(F) {
    const g = F.ang < K.GANG, n = F.pts.length, si = Math.max(1, Math.round(0.02 / F.dt));
    for (let k = si; k < n; k += si) { const p = F.pts[k]; if (p[3] > K.FJUMP) continue; const r = who(p[1], p[2], p[0], g); if (r >= 0) return { i: r, t: p[0], x: p[1], y: p[2], z: p[3], air: !g }; }
    for (let tau = 0; tau < 40; tau += 0.02) { const t = F.T + tau, b = ballAt(F, t), r = who(b[0], b[1], t, true); if (r >= 0) return { i: r, t, x: b[0], y: b[1], z: 0, air: false }; }
    const b = ballAt(F, F.T + 40); return { i: 7, t: F.T + 40, x: b[0], y: b[1], z: 0, air: false };
  }
  const runT = (spd, nb, lead) => (nb * K.BASE - (lead || 0)) / spd + K.TURN * (nb - 1);
  // 打球の結果を決める（守備・送球・走塁はこのページの設定）。bases：[一塁,二塁,三塁] のランナー
  function resolve(F, bases, outs, bat) {
    bases = bases || [null, null, null]; outs = outs || 0; bat = bat || { spd: K.RSPD, no: 0, col: '#f97316' };
    const R = { F, kind: '', n: 0, runs: 0, outs: 0, moves: [], nb: bases.slice(), fb: null, thr: null, type: kindOf(F.ang), cover: {} };
    const fin = () => { let e = R.fb ? R.fb.t : Math.min(F.T + 0.5, 4); for (const m of R.moves) e = Math.max(e, m.outAt != null ? m.outAt : m.t0 + m.dur); if (R.thr) e = Math.max(e, R.thr.t1); if (R.kind === 'hr') e = Math.max(e, F.T); R.tEnd = e + 0.5; return R; };
    const mv = (r, from, to, t0, lead, bat1) => R.moves.push({ r, from, to, t0, dur: runT(r.spd, to - from, lead), bat: !!bat1 });
    if (F.hr) { R.kind = 'hr'; R.n = 4; R.text = 'ホームラン'; bases.forEach((r, b) => { if (r) { mv(r, b + 1, 4, K.RLEAD_T, K.LEAD); R.runs++; } }); mv(bat, 0, 4, K.RDELAY, 0, true); R.runs++; R.nb = [null, null, null]; return fin(); }
    if (!F.fair) { R.kind = 'foul'; R.text = 'ファウル'; return fin(); }
    const fb = R.fb = fieldBall(F), f = FLD[fb.i];
    R.cover[fb.i === 2 ? 0 : 2] = BP[1]; R.cover[fb.i === 3 ? 4 : 3] = BP[2]; if (fb.i !== 5) R.cover[5] = BP[3];
    if (fb.air) {
      R.kind = 'out'; R.outs = 1; R.text = KN[R.type] + '（アウト）'; R.thr = { to: 5, t0: fb.t + K.XFER, t1: fb.t + K.XFER + Math.hypot(fb.x, fb.y - K.PD) / K.THROW };
      R.moves.push({ r: bat, from: 0, to: 1, t0: K.RDELAY, dur: runT(bat.spd, 1, 0), bat: true, outAt: fb.t });
      if (outs < 2 && bases[2] && f.of) { const tr = K.RLEAD_T + K.BASE / bases[2].spd, tt = K.XFER + Math.hypot(fb.x, fb.y) / K.THROW; if (tr < tt) { R.kind = 'sac'; R.text = '犠牲フライ'; R.runs = 1; R.moves.push({ r: bases[2], from: 3, to: 4, t0: fb.t + K.RLEAD_T, dur: K.BASE / bases[2].spd }); R.nb[2] = null; R.thr = { to: 4, t0: fb.t + K.XFER, t1: fb.t + tt }; } }
      return fin();
    }
    const arr = b => fb.t + K.XFER + Math.hypot(fb.x - BP[b][0], fb.y - BP[b][1]) / K.THROW, tb = n => K.RDELAY + runT(bat.spd, n, 0);
    if (arr(1) < tb(1)) { R.kind = 'out'; R.outs = 1; R.text = (R.type === 'g' ? 'ゴロ' : '一塁') + '（アウト）'; R.thr = { to: 1, t0: fb.t + K.XFER, t1: arr(1) }; R.moves.push({ r: bat, from: 0, to: 1, t0: K.RDELAY, dur: runT(bat.spd, 1, 0), bat: true, outAt: arr(1) }); return fin(); }
    let n = 1; while (n < 3 && tb(n + 1) + K.MARGIN <= arr(n + 1)) n++;
    let ahead = 5; const dest = [0, 0, 0];
    for (let b = 2; b >= 0; b--) { const r = bases[b]; if (!r) continue; const from = b + 1, cap = ahead >= 4 ? 4 : ahead - 1; let d = Math.min(4, from + n); while (d < cap && K.RLEAD_T + runT(r.spd, d + 1 - from, K.LEAD) + K.MARGIN <= arr(d + 1)) d++; d = Math.min(d, cap); dest[b] = d; ahead = d; }
    if (ahead < 4) n = Math.min(n, ahead - 1);
    R.kind = 'hit'; R.n = n; R.nb = [null, null, null];
    bases.forEach((r, b) => { if (!r) return; mv(r, b + 1, dest[b], K.RLEAD_T, K.LEAD); if (dest[b] >= 4) R.runs++; else R.nb[dest[b] - 1] = r; });
    mv(bat, 0, n, K.RDELAY, 0, true); R.nb[n - 1] = bat;
    R.text = n === 1 ? (!f.of && Math.hypot(fb.x, fb.y) < 50 ? '内野安打' : 'ヒット') : n === 2 ? 'ツーベースヒット' : 'スリーベースヒット';
    const to = Math.min(4, n + 1); R.thr = { to, t0: fb.t + K.XFER, t1: arr(to) };
    return fin();
  }
  const isHit = k => k === 'hit' || k === 'hr';
  function hitRate(vk, ang, nd) { nd = nd || 13; let h = 0; for (let i = 0; i < nd; i++) { const d = -42 + 84 * i / (nd - 1), R = resolve(flight(vk / 3.6, ang, d, K.ZMID, 0.01)); if (isHit(R.kind)) h++; } return h / nd; }

  // ---------- 実験1：打率とつながり ----------
  function adv(b, k, go2) { if (k === 1 && go2) return [((b & 1) << 1) | 1, pc(b >> 1)]; const nb = (b << k) | (1 << (k - 1)); return [nb & 7, pc(nb >> 3)]; }
  function exactInning(p, mix, go2) {
    const w = mix ? MIX : [1, 0, 0, 0], E = new Float64Array(32), Z = new Float64Array(32);
    for (let o = 2; o >= 0; o--) for (let it = 0; it < 400; it++) for (let b = 0; b < 8; b++) {
      let e = (1 - p) * (o < 2 ? E[(o + 1) * 8 + b] : 0), z = (1 - p) * (o < 2 ? Z[(o + 1) * 8 + b] : 1);
      for (let k = 1; k <= 4; k++) { if (!w[k - 1]) continue; const a = adv(b, k, go2); e += p * w[k - 1] * (a[1] + E[o * 8 + a[0]]); if (a[1] === 0) z += p * w[k - 1] * Z[o * 8 + a[0]]; }
      E[o * 8 + b] = e; Z[o * 8 + b] = z;
    }
    return { mean: E[0], p0: Z[0] };
  }
  function simInning(o) {
    o = o || {}; const avg = o.avg == null ? K.AVG : o.avg, n = o.n || 10000, mix = !!o.mix, go2 = o.go2 !== false, r = rng(o.seed == null ? (Date.now() & 0xffffff) + SEEDN++ : o.seed);
    const dist = [0, 0, 0, 0, 0, 0], smp = []; let tot = 0, hits = 0, pa = 0;
    for (let i = 0; i < n; i++) {
      let outs = 0, b = 0, runs = 0, seq = '';
      while (outs < 3) { pa++; if (r() < avg) { hits++; let k = 1; if (mix) { const u = r(); k = u < MIX[0] ? 1 : u < MIX[0] + MIX[1] ? 2 : u < MIX[0] + MIX[1] + MIX[2] ? 3 : 4; } const a = adv(b, k, go2); b = a[0]; runs += a[1]; if (i < 12) seq += '①②③Ⓗ'[k - 1]; } else { outs++; if (i < 12) seq += '×'; } }
      tot += runs; dist[Math.min(5, runs)]++; if (i < 12) smp.push([seq, runs]);
    }
    const ex = exactInning(avg, mix, go2);
    return { avg, n, mix, go2, mean: tot / n, p0: dist[0] / n, dist: dist.map(x => x / n), hitRate: hits / pa, samples: smp, exact: ex.mean, exactP0: ex.p0 };
  }
  let SEEDN = 1;

  // ---------- 状態 ----------
  const st = { mode: 'idle', lv: 0, inn: 3, auto: false, mark: true, ring: true, sound: false, inning: 1, outs: 0, balls: 0, strikes: 0, bases: [null, null, null], runs: [0, 0, 0], order: 0,
    stats: { ab: 0, h: 0, bb: 0, k: 0, lob: 0, streak: 0, maxStreak: 0, pitches: 0 }, pitch: null, ts: 0, tm: 0, sw: null, play: null, tp: 0, wait: 0, next: null, banner: null, cur: { x: 0, z: K.ZMID }, last: null, marks: [], demo: false, down: false, best: {} };
  let TT = 0, R0 = rng(20261217), RA = rng(99173);
  const LSK = 'shimulabo_yakyu_hit_tsunagu_v1';
  try { const b = JSON.parse(localStorage.getItem(LSK) || 'null'); if (b && typeof b === 'object') st.best = b; } catch (_) {}
  const EI = { avg: K.AVG, mix: false, go2: true, res: null }, EX = { v: 143, ang: 14, dir: -20 };
  const total = () => st.runs.reduce((a, b) => a + b, 0), batter = () => CHS[st.order % CHS.length];
  const mkRunner = () => { const c = batter(); return { spd: c.fps * FT, no: (st.order % CHS.length) + 1, col: c.col }; };
  const PART = [];

  // ---------- 音（はじめはオフ） ----------
  function snd(kind) { GM.sfx?.(kind); }

  // ---------- 試合の進行 ----------
  function banner(text, sub, col, dur) { st.banner = { text, sub: sub || '', col: col || '#fff', t0: TT, dur: dur || 1.5 }; }
  function later(sec, fn) { st.mode = 'wait'; st.wait = sec; st.next = fn; }
  function newGame() {
    st.inning = 1; st.outs = st.balls = st.strikes = 0; st.bases = [null, null, null]; st.runs = Array(st.inn).fill(0); st.order = 0; st.play = null; st.sw = null; st.pitch = null; st.demo = false; cam.zt = 0;
    st.stats = { ab: 0, h: 0, bb: 0, k: 0, lob: 0, streak: 0, maxStreak: 0, pitches: 0 }; st.last = null; banner('プレイボール！', '1回の攻げき', '#fde047', 1.2); later(1.0, nextPitch); ui();
  }
  function stopGame() { st.mode = 'idle'; st.pitch = null; st.sw = null; st.play = null; st.next = null; st.banner = null; st.demo = false; cam.zt = 0; ui(); }
  const isStrike = (x, z) => Math.abs(x) <= K.PLW + K.R && z >= K.ZLO - K.R && z <= K.ZHI + K.R;
  function nextPitch(force) {
    const r = R0; let u = r(), pt = PT[PT.length - 1]; for (const p of PT) { if (u < p.w) { pt = p; break; } u -= p.w; }
    let x, z; if (r() < K.PIN) { x = (r() * 2 - 1) * K.PLW; z = lerp(K.ZLO, K.ZHI, r()); } else { const side = Math.floor(r() * 4), off = K.R + 0.09 + r() * 0.13; if (side === 0) { x = K.PLW + off; z = lerp(K.ZLO, K.ZHI, r()); } else if (side === 1) { x = -K.PLW - off; z = lerp(K.ZLO, K.ZHI, r()); } else if (side === 2) { x = (r() * 2 - 1) * K.PLW; z = K.ZHI + off; } else { x = (r() * 2 - 1) * K.PLW; z = K.ZLO - off; } }
    if (force) { if (force.k) pt = PT.find(p => p.k === force.k) || pt; if (force.x != null) x = force.x; if (force.z != null) z = force.z; }
    const P = pitchInfo(pt, z), s = isStrike(x, z); let plan = null;
    if (st.auto) { const a = RA; if (s ? a() > 0.1 : a() > 0.82) plan = { dx: gauss(a) * K.ASX, dy: K.AAIM + gauss(a) * K.ASY, timing: clamp(gauss(a) * K.AST, -18, 18) }; }
    st.pitch = { pt, x, z, T: P.T, vp: P.vp, strike: s, plan }; st.mode = 'windup'; st.tm = 0; st.ts = 0; st.sw = null; st.play = null; st.demo = false; cam.zt = 0; ui();
  }
  function trySwing() { if (st.mode !== 'pitch' || st.sw) return false; const p = st.pitch, lv = LV[st.lv]; return doSwing({ dx: (st.cur.x - p.x) * 100 / lv.mag, dy: (st.cur.z - p.z) * 100 / lv.mag, timing: (st.ts - p.T * lv.slow) / lv.slow * 1000 }); }
  function doSwing(o) { if (st.mode !== 'pitch' || st.sw) return false; const p = st.pitch, c = contactCalc({ dx: o.dx, dy: o.dy, timing: o.timing, ch: batter(), pt: p.pt, zt: p.z }); st.sw = { o, c, at: st.ts, cur: { x: st.cur.x, z: st.cur.z }, launchAt: Math.max(st.ts, p.T * LV[st.lv].slow) }; snd('whoosh'); return true; }
  function strike(kind) {
    const S = st.stats; if (kind !== 'foul') { S.pitches++; st.last = { text: kind === 'look' ? '見のがしストライク' : '空振り', sw: st.sw ? st.sw.o : null, kind: 'strike' }; }
    if (kind !== 'foul' || st.strikes < 2) st.strikes++;
    if (st.strikes >= 3) { st.outs++; S.ab++; S.k++; S.streak = 0; banner('三振', kind === 'look' ? '見のがし' : '空振り', '#cbd5e1'); snd('out'); afterPA(); return; }
    banner(kind === 'look' ? 'ストライク' : kind === 'foul' ? 'ファウル' : '空振り', st.balls + 'ボール ' + st.strikes + 'ストライク', kind === 'foul' ? '#fde047' : '#e2e8f0', 0.9); later(RM ? 1.6 : 1.0, nextPitch); ui();
  }
  function ballCall() {
    st.stats.pitches++; st.balls++; st.last = { text: 'ボール', kind: 'ball' };
    if (st.balls >= 4) { const b = st.bases, bat = mkRunner(); if (b[0]) { if (b[1]) { if (b[2]) addRun(1); b[2] = b[1]; } b[1] = b[0]; } b[0] = bat; st.stats.bb++; banner('フォアボール', '一塁へ', '#93c5fd'); afterPA(); return; }
    banner('ボール', st.balls + 'ボール ' + st.strikes + 'ストライク', '#93c5fd', 0.9); later(RM ? 1.6 : 1.0, nextPitch); ui();
  }
  function addRun(n) { if (n > 0) st.runs[st.inning - 1] += n; }
  function afterPA() { st.order = (st.order + 1) % CHS.length; st.balls = st.strikes = 0; later(RM ? 2.4 : 1.6, st.outs >= 3 ? endHalf : nextPitch); ui(); }
  function endHalf() {
    st.stats.lob += st.bases.filter(Boolean).length; st.bases = [null, null, null]; st.play = null; st.pitch = null; cam.zt = 0;
    if (st.inning >= st.inn) { st.mode = 'over'; const t = total(), key = 'i' + st.inn; if (!(st.best[key] >= t)) { st.best[key] = t; if (!GM.demo) try { localStorage.setItem(LSK, JSON.stringify(st.best)); } catch (_) {} } banner('試合おわり', st.inn + '回で ' + t + '点', '#fde047', 1e9); snd('cheer'); ui(); return; }
    st.inning++; st.outs = 0; banner('チェンジ', st.inning + '回の攻げき', '#fde047', 1.4); later(1.5, nextPitch); ui();
  }
  function startPlay(c, demo) {
    const F = flight(c.v, c.ang, c.dir, c.zt == null ? K.ZMID : c.zt), P = resolve(F, demo ? null : st.bases, demo ? 0 : st.outs, mkRunner());
    st.play = P; st.tp = RM ? P.tEnd : 0; st.mode = 'play'; st.demo = !!demo; if (!demo) st.stats.pitches++;
    st.last = { text: P.text, v: c.v * 3.6, ang: c.ang, dir: c.dir, dist: F.dist, hang: F.T, sw: demo ? null : (st.sw ? st.sw.o : null), kind: P.kind };
    if (F.fair || F.hr) { st.marks.push({ v: c.v * 3.6, ang: c.ang, hit: isHit(P.kind) }); if (st.marks.length > 80) st.marks.shift(); chartDirty = true; }
    if (RM) cam.zt = clamp(Math.max((F.ye + 14 - 61) / 66, (Math.abs(F.xe) + 8 - 42) / 33), 0, 1);
    snd('crack'); ui();
  }
  function endPlay() {
    const P = st.play, S = st.stats;
    if (st.demo) { st.demo = false; st.mode = 'idle'; banner(P.text, '実験の打球', isHit(P.kind) ? '#4ade80' : '#cbd5e1', 2.2); ui(); return; }
    if (P.kind === 'foul') { strike('foul'); return; }
    if (isHit(P.kind)) { S.ab++; S.h++; S.streak++; S.maxStreak = Math.max(S.maxStreak, S.streak); st.bases = P.nb; addRun(P.runs); banner(P.text + '！', P.runs ? P.runs + '点入った！' : S.streak >= 2 ? S.streak + '本つながった！' : 'ナイスバッティング', P.kind === 'hr' ? '#fca5a5' : '#4ade80', 1.6); if (P.runs) snd('cheer'); }
    else { st.outs++; if (P.kind === 'sac') { st.bases = P.nb; addRun(1); } else { S.ab++; S.streak = 0; } banner(P.text, P.kind === 'sac' ? '三塁ランナーが帰って1点' : st.outs + 'アウト', '#cbd5e1', 1.5); snd('out'); }
    afterPA();
  }
  function tick(dt) {
    TT += dt; cam.z += (cam.zt - cam.z) * (RM ? 1 : Math.min(1, dt * 4));
    for (let i = PART.length - 1; i >= 0; i--) { const p = PART[i]; p.life -= dt; p.y -= 26 * dt; if (p.life <= 0) PART.splice(i, 1); }
    if (st.mode === 'wait') { st.wait -= dt; if (st.wait <= 0) { const f = st.next; st.next = null; if (f) f(); } }
    else if (st.mode === 'windup') { st.tm += dt; if (st.tm >= K.WIND) { st.mode = 'pitch'; st.ts = 0; ui(); } }
    else if (st.mode === 'pitch') {
      const p = st.pitch, lv = LV[st.lv], tA = p.T * lv.slow; st.ts += dt;
      if (st.auto && p.plan && !st.sw) { const tx = p.x + p.plan.dx * lv.mag / 100, tz = p.z + p.plan.dy * lv.mag / 100, q = Math.min(1, dt * 6); st.cur.x += (tx - st.cur.x) * q; st.cur.z += (tz - st.cur.z) * q; if (st.ts >= tA + p.plan.timing * lv.slow / 1000) { st.cur.x = tx; st.cur.z = tz; doSwing(p.plan); } }
      if (st.sw) { if (st.ts >= st.sw.launchAt) { if (st.sw.c.ok) startPlay(st.sw.c); else strike('swing'); } }
      else if (st.ts > tA + K.LATEMS * lv.slow / 1000 + 0.05) { if (p.strike) strike('look'); else ballCall(); }
    } else if (st.mode === 'play') {
      const P = st.play; st.tp += dt * K.PS; const b = playBall(P, Math.min(st.tp, P.tEnd));
      cam.zt = clamp(Math.max(cam.zt, (b[1] + 14 - 61) / 66, (Math.abs(b[0]) + 8 - 42) / 33), 0, 1);
      for (const m of P.moves) if (m.to === 4 && m.outAt == null && !m.done && st.tp >= m.t0 + m.dur) { m.done = true; if (!RM) PART.push({ x: 0, y: 0, life: 1.2, text: '+1点' }); }
      if (st.tp >= P.tEnd) endPlay();
    }
  }

  // ---------- 絵：球場（上から見た図） ----------
  const cvP = $('view3d'), cvB = $('htBars'), cvC = $('htCurve'), cvA = $('htAng'), cvH = $('htHeat');
  function fit(c) { const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1), pw = Math.round(w * d), ph = Math.round(h * d); if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; } const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x]; }
  function rr(c, x, y, w, h, r) { c.beginPath(); if (c.roundRect) c.roundRect(x, y, w, h, r); else c.rect(x, y, w, h); }
  function txt(c, s, x, y, size, col, align, bold) { c.font = (bold === false ? '600 ' : '800 ') + size + 'px ' + FONT; c.fillStyle = col; c.textAlign = align || 'left'; c.textBaseline = 'middle'; c.fillText(s, x, y); }
  const cam = { z: 0, zt: 0 };
  let VS = 4, OX = 0, OY = 0;
  const X = x => OX + x * VS, Y = y => OY - y * VS;
  function view(W, H) { const Vw = lerp(84, 150, cam.z), Vh = lerp(70, 136, cam.z); VS = Math.min(W / Vw, H / Vh); OX = W / 2; OY = H - (H - Vh * VS) / 2 - 9 * VS; }
  function poly(c, pts, fill, stroke, lw, open) { c.beginPath(); for (let i = 0; i < pts.length; i++) { if (i) c.lineTo(X(pts[i][0]), Y(pts[i][1])); else c.moveTo(X(pts[i][0]), Y(pts[i][1])); } if (!open) c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); } }
  const pol = (r, d) => [r * Math.sin(rad(d)), r * Math.cos(rad(d))];
  const FEN = []; for (let d = -45; d <= 45; d += 3) FEN.push(pol(fenceR(rad(d)), d));
  const FAIR = [[0, 0]].concat(FEN);
  const STAND = FEN.concat(FEN.slice().reverse().map(p => { const r = Math.hypot(p[0], p[1]); return [p[0] * (r + 9) / r, p[1] * (r + 9) / r]; }));
  const STRIPES = []; for (let k = 0; k * 11 < K.FC; k += 2) { const o = [], inn = []; for (let d = -45; d <= 45; d += 5) { const rf = fenceR(rad(d)); o.push(pol(Math.min((k + 1) * 11, rf), d)); inn.unshift(pol(Math.min(k * 11, rf), d)); } STRIPES.push(o.concat(inn)); }
  const DIRT = (() => { const o = [[0, 0]], b = K.PD / Math.SQRT2, s = b + Math.sqrt(b * b - K.PD * K.PD + K.SKIN * K.SKIN), x1 = s / Math.SQRT2, a1 = Math.atan2(x1, x1 - K.PD); for (let i = 0; i <= 24; i++) { const a = lerp(a1, -a1, i / 24); o.push([K.SKIN * Math.sin(a), K.PD + K.SKIN * Math.cos(a)]); } return o; })();
  const INGRASS = [[0, 2.6], [B1 - 2.6, B1], [0, 2 * B1 - 2.6], [-(B1 - 2.6), B1]];
  const CROWD = (() => { const r = rng(77), o = [], cols = ['#fca5a5', '#fde68a', '#93c5fd', '#e2e8f0', '#fdba74', '#a7f3d0']; for (let i = 0; i < 300; i++) { const d = -45 + 90 * r(), R = fenceR(rad(d)) + 1.6 + r() * 6.6, p = pol(R, d); o.push([p[0], p[1], cols[Math.floor(r() * cols.length)]]); } return o; })();
  function fposAt(P, i, t) {
    const f = FLD[i], fb = P && P.fb; if (!fb) return [f.x, f.y];
    if (i === fb.i) { const t0 = K.FREACT * 0.6, q = fb.t <= t0 ? (t >= fb.t ? 1 : 0) : sm((t - t0) / (fb.t - t0)); return [lerp(f.x, fb.x, q), lerp(f.y, fb.y, q)]; }
    const cv = P.cover[i]; if (cv) { const q = sm((t - 0.4) / 1.6) * 0.94; return [lerp(f.x, cv[0], q), lerp(f.y, cv[1], q)]; }
    const q = sm((t - 0.5) / 2) * (f.of ? 0.22 : 0.08); return [lerp(f.x, fb.x, q), lerp(f.y, fb.y, q)];
  }
  function playBall(P, t) {
    const F = P.F, fb = P.fb; if (!fb) return ballAt(F, t);
    if (t <= fb.t) return ballAt(F, t);
    const th = P.thr; if (!th || t < th.t0) return [fb.x, fb.y, 1.2];
    const q = clamp((t - th.t0) / ((th.t1 - th.t0) || 1), 0, 1), b = BP[th.to]; return [lerp(fb.x, b[0], q), lerp(fb.y, b[1], q), 1.2 + 2.2 * Math.sin(q * Math.PI)];
  }
  function movePos(m, t) { const q = clamp((t - m.t0) / (m.dur || 1), 0, 1), bc = Math.min(3.9999, m.from + (m.to - m.from) * q), i = Math.floor(bc), f = bc - i; return [lerp(BP[i][0], BP[i + 1][0], f), lerp(BP[i][1], BP[i + 1][1], f)]; }
  function peg(c, x, y, r, col, label, ring) { const px = X(x), py = Y(y); c.beginPath(); c.ellipse(px + 1, py + r * 0.55, r * 0.95, r * 0.45, 0, 0, 6.3); c.fillStyle = 'rgba(0,0,0,.28)'; c.fill(); c.beginPath(); c.arc(px, py, r, 0, 6.3); c.fillStyle = col; c.fill(); c.lineWidth = ring ? 2.5 : 1.5; c.strokeStyle = ring || '#fff'; c.stroke(); if (label && r >= 7) txt(c, label, px, py + 0.5, Math.round(r * 1.15), '#fff', 'center'); }
  const drawField = () => { };   // 大きな画面は 3D（view3d.js）

  // ---------- 絵：ミートまど（キャッチャーの後ろから見た図） ----------
  const drawPad = () => { };

  // ---------- 絵：グラフ ----------
  function axes(c, W, H, m, xl, yl) { c.fillStyle = '#0b1220'; c.fillRect(0, 0, W, H); c.strokeStyle = '#475569'; c.lineWidth = 1; c.beginPath(); c.moveTo(m.l, m.t); c.lineTo(m.l, H - m.b); c.lineTo(W - m.r, H - m.b); c.stroke(); txt(c, xl, (m.l + W - m.r) / 2, H - 9, 11, '#cbd5e1', 'center', false); txt(c, yl, m.l - 2, m.t - 10, 11, '#cbd5e1', 'left', false); }
  function drawBars() {
    const [W, H, c] = fit(cvB), m = { l: 34, r: 10, t: 26, b: 40 }, R = EI.res; axes(c, W, H, m, '1回に入った点', '回数の割合'); if (!R) return;
    const pw = W - m.l - m.r, ph = H - m.t - m.b, bw = pw / 6, mx = Math.max(0.5, Math.ceil(R.dist[0] * 10) / 10);
    for (let g = 0; g <= 2; g++) { const y = H - m.b - ph * g / 2; txt(c, Math.round(mx * 50 * g) + '%', m.l - 4, y, 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, y); c.lineTo(W - m.r, y); c.stroke(); }
    R.dist.forEach((v, i) => { const h = ph * v / mx, x = m.l + bw * i + bw * 0.14; c.fillStyle = i === 0 ? '#64748b' : '#facc15'; rr(c, x, H - m.b - h, bw * 0.72, h, 3); c.fill(); txt(c, (v * 100).toFixed(v < 0.1 ? 1 : 0) + '%', x + bw * 0.36, H - m.b - h - 8, 10.5, '#fff', 'center'); txt(c, i === 5 ? '5点〜' : i + '点', x + bw * 0.36, H - m.b + 10, 10.5, '#cbd5e1', 'center', false); });
  }
  let curveKey = '', curvePts = [];
  function drawCurve() {
    const [W, H, c] = fit(cvC), m = { l: 38, r: 12, t: 26, b: 40 }, key = EI.mix + '|' + EI.go2; axes(c, W, H, m, '打率', '1回の平均得点');
    if (key !== curveKey) { curveKey = key; curvePts = []; for (let a = 150; a <= 450; a += 10) curvePts.push([a / 1000, exactInning(a / 1000, EI.mix, EI.go2).mean]); }
    const pw = W - m.l - m.r, ph = H - m.t - m.b, mx = Math.max(1, Math.ceil(curvePts[curvePts.length - 1][1] * 2) / 2), xx = a => m.l + pw * (a - 0.15) / 0.3, yy = v => H - m.b - ph * v / mx;
    for (let g = 0; g <= 2; g++) { const v = mx * g / 2; txt(c, v.toFixed(2), m.l - 4, yy(v), 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, yy(v)); c.lineTo(W - m.r, yy(v)); c.stroke(); }
    for (const a of [0.15, 0.25, 0.35, 0.45]) txt(c, a3(a), xx(a), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    c.setLineDash([4, 4]); c.strokeStyle = '#60a5fa'; c.beginPath(); c.moveTo(xx(K.AVG), m.t); c.lineTo(xx(K.AVG), H - m.b); c.stroke(); c.setLineDash([]);
    c.strokeStyle = '#facc15'; c.lineWidth = 2.5; c.beginPath(); curvePts.forEach((p, i) => i ? c.lineTo(xx(p[0]), yy(p[1])) : c.moveTo(xx(p[0]), yy(p[1]))); c.stroke();
    if (EI.res) { c.beginPath(); c.arc(xx(EI.res.avg), yy(Math.min(mx, EI.res.mean)), 5.5, 0, 6.3); c.fillStyle = '#fff'; c.fill(); c.strokeStyle = '#ef4444'; c.lineWidth = 2; c.stroke(); }
  }
  let angKey = -1, angPts = [];
  function drawAng() {
    const [W, H, c] = fit(cvA), m = { l: 36, r: 10, t: 26, b: 40 }; axes(c, W, H, m, '打球角度', 'ヒットになる割合');
    const pw = W - m.l - m.r, ph = H - m.t - m.b, xx = a => m.l + pw * (a + 30) / 90, yy = v => H - m.b - ph * v;
    for (let g = 0; g <= 4; g++) { txt(c, g * 25 + '%', m.l - 4, yy(g / 4), 10, '#94a3b8', 'right', false); c.strokeStyle = 'rgba(148,163,184,.15)'; c.beginPath(); c.moveTo(m.l, yy(g / 4)); c.lineTo(W - m.r, yy(g / 4)); c.stroke(); }
    for (const a of [-30, -10, 10, 25, 50]) txt(c, a + '°', xx(a), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    for (const b of SV.la) { const v = b[1] / b[2]; c.fillStyle = 'rgba(96,165,250,.75)'; c.fillRect(xx(b[0]) + 1, yy(v), pw * 5 / 90 - 2, ph * v); }
    if (angKey !== EX.v) { angKey = EX.v; angPts = []; for (let a = -28; a <= 58; a += 4) angPts.push([a, hitRate(EX.v, a)]); }
    c.strokeStyle = '#facc15'; c.lineWidth = 2.5; c.beginPath(); angPts.forEach((p, i) => i ? c.lineTo(xx(p[0]), yy(p[1])) : c.moveTo(xx(p[0]), yy(p[1]))); c.stroke();
    c.setLineDash([4, 4]); c.strokeStyle = '#fff'; c.lineWidth = 1; c.beginPath(); c.moveTo(xx(EX.ang), m.t); c.lineTo(xx(EX.ang), H - m.b); c.stroke(); c.setLineDash([]);
  }
  const HV = [], HA = []; for (let v = 60; v <= 190; v += 10) HV.push(v); for (let a = -20; a <= 60; a += 4) HA.push(a);
  let HEAT = null, heatCol = 0, chartDirty = true;
  function heatStep() { if (!HEAT) HEAT = HV.map(() => null); if (heatCol >= HV.length) return; HEAT[heatCol] = HA.map(a => hitRate(HV[heatCol], a, 9)); heatCol++; drawHeat(); if (heatCol < HV.length) setTimeout(heatStep, 0); }
  const heatColor = v => { const t = clamp(v, 0, 1), a = [30, 41, 59], b = [249, 115, 22], d = [254, 240, 138], p = t < 0.6 ? t / 0.6 : (t - 0.6) / 0.4, s = t < 0.6 ? a : b, e = t < 0.6 ? b : d; return 'rgb(' + [0, 1, 2].map(i => Math.round(lerp(s[i], e[i], p))).join(',') + ')'; };
  function drawHeat() {
    const [W, H, c] = fit(cvH), m = { l: 36, r: 10, t: 26, b: 40 }; axes(c, W, H, m, '打球速度（時速km）', '打球角度');
    const pw = W - m.l - m.r, ph = H - m.t - m.b, cw = pw / HV.length, chh = ph / HA.length, xx = v => m.l + pw * (v - 55) / 140, yy = a => H - m.b - ph * (a + 22) / 84;
    if (HEAT) HV.forEach((v, i) => { const col = HEAT[i]; if (!col) return; HA.forEach((a, j) => { c.fillStyle = heatColor(col[j]); c.fillRect(m.l + cw * i, H - m.b - chh * (j + 1), cw + 0.5, chh + 0.5); }); });
    for (const v of [60, 100, 140, 180]) txt(c, String(v), xx(v), H - m.b + 10, 10, '#cbd5e1', 'center', false);
    for (const a of [-20, 10, 25, 50]) { txt(c, a + '°', m.l - 4, yy(a), 10, '#94a3b8', 'right', false); if (a > -20) { c.setLineDash([3, 4]); c.strokeStyle = 'rgba(255,255,255,.45)'; c.beginPath(); c.moveTo(m.l, yy(a)); c.lineTo(W - m.r, yy(a)); c.stroke(); c.setLineDash([]); } }
    for (const q of [['ゴロ', -6], ['ライナー', 17.5], ['フライ', 37], ['ポップ', 55]]) { c.font = '800 10.5px ' + FONT; const tw = c.measureText(q[0]).width + 8; rr(c, m.l + 3, yy(q[1]) - 8, tw, 16, 5); c.fillStyle = 'rgba(2,6,23,.7)'; c.fill(); txt(c, q[0], m.l + 7, yy(q[1]), 10.5, '#fff'); }
    for (const k of st.marks) { const x = xx(clamp(k.v, 55, 195)), y = yy(clamp(k.ang, -22, 62)); c.lineWidth = 2; if (k.hit) { c.beginPath(); c.arc(x, y, 5, 0, 6.3); c.strokeStyle = '#fff'; c.stroke(); } else { c.strokeStyle = '#e2e8f0'; c.beginPath(); c.moveTo(x - 4, y - 4); c.lineTo(x + 4, y + 4); c.moveTo(x + 4, y - 4); c.lineTo(x - 4, y + 4); c.stroke(); } }
    const x = xx(EX.v), y = yy(EX.ang); c.save(); c.translate(x, y); c.rotate(Math.PI / 4); c.fillStyle = '#38bdf8'; c.fillRect(-5, -5, 10, 10); c.strokeStyle = '#fff'; c.lineWidth = 1.5; c.strokeRect(-5, -5, 10, 10); c.restore();
  }

  // ---------- 画面の文字 ----------
  function ui() {
    const S = st.stats, a = $('htAct'), busy = st.mode === 'windup' || st.mode === 'wait' || st.mode === 'play';
    a.textContent = st.mode === 'pitch' ? '🏏 スイング' : st.mode === 'over' ? '⚾ もう一度' : st.mode === 'idle' ? '⚾ プレイボール' : st.mode === 'windup' ? '投げます…' : '…'; a.disabled = busy && st.mode !== 'windup';
    $('htStop').style.display = st.mode === 'idle' ? 'none' : '';
    $('htStat').textContent = st.mode === 'idle' ? 'まだ始まっていません。' + st.inn + '回で何点取れるかな？' : st.mode === 'over' ? '試合おわり：' + st.inn + '回で ' + total() + '点（' + S.ab + '打数' + S.h + '安打・残塁' + S.lob + '）' : st.inning + '回　' + st.outs + 'アウト　' + st.balls + 'ボール ' + st.strikes + 'ストライク　ランナー：' + (['一塁', '二塁', '三塁'].filter((_, i) => st.bases[i]).join('・') || 'なし') + '　打つ人：' + batter().n + '（' + batter().t + '）';
    const L = st.last;
    $('rRes').textContent = L ? L.text : '—'; $('rResS').textContent = L && L.dist != null ? '落ちた所まで ' + L.dist.toFixed(1) + 'm・' + L.hang.toFixed(1) + '秒' : L ? '' : 'まだ打っていません';
    $('rV').textContent = L && L.v != null ? '時速' + L.v.toFixed(0) + 'km' : '—'; $('rAng').textContent = L && L.ang != null ? L.ang.toFixed(0) + '°' : '—'; $('rAngS').textContent = L && L.ang != null ? KN[kindOf(L.ang)] + '・' + (Math.abs(L.dir) < 5 ? 'センター方向' : L.dir < 0 ? 'レフト方向' : 'ライト方向') : '地面からの角度';
    const o = L && L.sw; $('rOff').textContent = o ? (o.dy > 0 ? '上' : '下') + 'に' + Math.abs(o.dy).toFixed(1) + 'cm' : '—'; $('rOffS').textContent = o ? '左右' + Math.abs(o.dx).toFixed(1) + 'cm・' + (Math.abs(o.timing) < 0.5 ? 'ぴったり' : (Math.abs(o.timing) / 1000).toFixed(3) + '秒' + (o.timing < 0 ? '早い' : 'おそい')) : '上下・左右・タイミング';
    $('htLine').innerHTML = st.runs.map((r, i) => '<span' + (i === st.inning - 1 && st.mode !== 'idle' && st.mode !== 'over' ? ' class="cur"' : '') + '>' + (i + 1) + '回<b>' + (i < st.inning || st.mode === 'over' ? r : '') + '</b></span>').join('') + '<span class="tot">計<b>' + total() + '</b></span>';
    $('gRuns').textContent = total() + '点'; const be = st.best['i' + st.inn]; $('gBest').textContent = 'ベスト（' + st.inn + '回）' + (be != null ? be + '点' : '—');
    $('gAvg').textContent = S.ab ? a3(S.h / S.ab) : '—'; $('gAvgS').textContent = S.ab + '打数' + S.h + '安打' + (S.bb ? '・四球' + S.bb : '') + (S.k ? '・三振' + S.k : '');
    $('gLob').textContent = S.lob + '人'; $('gStreak').textContent = S.maxStreak + '本';
    if (st.mode === 'over') { const t = total(); $('htNote').textContent = (t >= st.inn * 2 ? 'すごい！ ' : t >= st.inn ? 'ナイスゲーム！ ' : '') + st.inn + '回で' + t + '点でした。ヒット' + S.h + '本のうち、いちばん続いたのは' + S.maxStreak + '本。残塁は' + S.lob + '人。ヒットが同じ回に集まると、点になります。'; }
    else if (st.mode !== 'idle' && L) $('htNote').textContent = L.kind === 'strike' || L.kind === 'ball' ? L.text + '。' + (L.kind === 'ball' ? 'わくの外の球は、ふらなくてOK。' : 'カーソルをボールの中心の少し下に合わせて、輪が重なった時にスイング。') : L.text + '：' + (L.ang != null ? '打球角度' + L.ang.toFixed(0) + '°（' + KN[kindOf(L.ang)] + '）・時速' + L.v.toFixed(0) + 'km。' + (L.ang < 5 ? 'もう少し下をたたくと、ライナーになります。' : L.ang > 30 ? 'もう少し上（中心の近く）をたたくと、ライナーになります。' : 'よい角度です。') : '');
    for (const [id, k] of [['htLv', 'lv'], ['htInnSel', 'inn']]) $(id).querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.v === st[k]));
  }
  function labels() {
    $('vAvg').textContent = a3(EI.avg) + '（' + (EI.avg * 10).toFixed(2) + '割）';
    $('htMix').querySelectorAll('button').forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === EI.mix)); $('htRun').querySelectorAll('button').forEach(b => b.classList.toggle('on', (b.dataset.v === '1') === EI.go2));
    $('vV').textContent = '時速' + EX.v + 'km'; $('vA').textContent = EX.ang + '°（' + KN[kindOf(EX.ang)] + '）'; $('vD').textContent = EX.dir === 0 ? 'センター' : (EX.dir < 0 ? 'レフトへ ' : 'ライトへ ') + Math.abs(EX.dir) + '°';
    const F = flight(EX.v / 3.6, EX.ang, EX.dir), R = resolve(F), hr = hitRate(EX.v, EX.ang);
    $('htExOut').innerHTML = 'この打球は <b>' + R.text + '</b>（落ちた所まで ' + F.dist.toFixed(1) + 'm・' + F.T.toFixed(2) + '秒' + (R.fb ? '、' + FLD[R.fb.i].n + 'が' + R.fb.t.toFixed(1) + '秒でとる' : '') + '）。<br>同じ速さ・角度で、向きを13通りに変えると、ヒットになるのは <b>' + (hr * 100).toFixed(0) + '％</b>（このページの守備での計算）。';
    drawAng(); drawHeat();
  }
  function runSim(seed) {
    const R = EI.res = simInning({ avg: EI.avg, n: 10000, mix: EI.mix, go2: EI.go2, seed });
    $('htSimOut').innerHTML = '打率 <b>' + a3(R.avg) + '</b> の打者が続くと、1回の平均は <b>' + R.mean.toFixed(3) + '点</b>（計算で出した値は ' + R.exact.toFixed(3) + '点）。9回分なら約 <b>' + (R.mean * 9).toFixed(1) + '点</b>。<br>1点も入らない回が <b>' + (R.p0 * 100).toFixed(1) + '％</b>、1点以上入る回が ' + ((1 - R.p0) * 100).toFixed(1) + '％。3人続けてヒットの確率は ' + (Math.pow(R.avg, 3) * 100).toFixed(1) + '％です。';
    $('htSmp').innerHTML = R.samples.map(s => '<li><span>' + s[0] + '</span><b' + (s[1] ? '' : ' class="z"') + '>' + s[1] + '点</b></li>').join('');
    drawBars(); drawCurve(); return R;
  }

  // ---------- 操作 ----------
  function chips(id, list, cb) { list.forEach(([v, n]) => { const b = document.createElement('button'); b.type = 'button'; b.dataset.v = v; b.textContent = n; b.addEventListener('click', () => cb(v)); $(id).appendChild(b); }); }
  chips('htLv', LV.map((l, i) => [i, l.n]), v => { st.lv = +v; ui(); });
  chips('htInnSel', [[1, '1回'], [3, '3回'], [5, '5回']], v => { if (st.mode !== 'idle' && st.mode !== 'over') return; st.inn = +v; st.runs = Array(st.inn).fill(0); st.mode = 'idle'; st.banner = null; ui(); });
  chips('htMix', [[0, 'ぜんぶシングルヒット'], [1, '長打もまじる（2025年の割合）']], v => { EI.mix = v === 1; labels(); runSim(); });
  chips('htRun', [[1, '二塁から、シングルで帰る'], [0, '1つずつ進む']], v => { EI.go2 = v === 1; labels(); runSim(); });
  function act() { if (st.mode === 'idle' || st.mode === 'over') { newGame(); GM.see?.(); } else if (st.mode === 'pitch') trySwing(); }
  $('htAct').addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); act(); });
  $('htAct').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); act(); } });
  $('htStop').addEventListener('click', stopGame);
  GM.hook = (el, plane) => {   // 3Dの画面に、指とマウスの操作をつなぐ
    const setCur = e => { const q = plane(e); st.cur.x = clamp(q[0], -K.PXW, K.PXW); st.cur.z = clamp(q[1], K.PZ0, K.PZ1); }, no = () => st.auto || GM.busy || (st.mode !== 'pitch' && st.mode !== 'windup' && st.mode !== 'wait');
    el.addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); el.focus({ preventScroll: true }); if (no()) return; try { el.setPointerCapture(e.pointerId); } catch (_) {} st.down = true; setCur(e); if (e.pointerType === 'mouse') trySwing(); });
    el.addEventListener('pointermove', e => { if (no()) return; if (e.pointerType === 'mouse' || st.down) setCur(e); });
    const up = e => { if (!st.down) return; st.down = false; if (no()) return; if (e.type === 'pointerup' && e.pointerType !== 'mouse') { setCur(e); trySwing(); } };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault());
  };
  document.addEventListener('keydown', e => {
    const t = e.target && e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || t === 'A' || t === 'SUMMARY' || (t === 'BUTTON' && e.target.id !== 'htAct')) return;
    const r = cvP.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
    if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) act(); return; }
    if (st.mode !== 'pitch' && st.mode !== 'windup') return; const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.code]; if (!d) return; e.preventDefault(); const s = e.shiftKey ? 0.008 : 0.03; st.cur.x = clamp(st.cur.x + d[0] * s, -K.PXW, K.PXW); st.cur.z = clamp(st.cur.z + d[1] * s, K.PZ0, K.PZ1);
  });
  $('oAuto').addEventListener('change', e => { st.auto = e.target.checked; }); $('oMark').addEventListener('change', e => { st.mark = e.target.checked; }); $('oRing').addEventListener('change', e => { st.ring = e.target.checked; });
  $('aAvg').addEventListener('input', e => { EI.avg = +e.target.value / 1000; $('vAvg').textContent = a3(EI.avg) + '（' + (EI.avg * 10).toFixed(2) + '割）'; runSim(); });
  $('htSim').addEventListener('click', () => runSim());
  let lr = 0; for (const [id, k] of [['eV', 'v'], ['eA', 'ang'], ['eD', 'dir']]) $(id).addEventListener('input', e => { EX[k] = +e.target.value; cancelAnimationFrame(lr); lr = requestAnimationFrame(labels); });
  function flyDemo(o) { if (st.mode !== 'idle' && st.mode !== 'over') return false; o = o || EX; st.mode = 'idle'; st.banner = null; st.bases = [null, null, null]; st.sw = null; st.pitch = null; cam.zt = 0; startPlay({ v: o.v / 3.6, ang: o.ang, dir: o.dir, zt: K.ZMID }, true); return true; }
  $('htExGo').addEventListener('click', () => { if (!flyDemo()) { $('htExOut').innerHTML += '<br>試合のとちゅうは飛ばせません。「試合をやめる」をおしてから、ためしてください。'; return; } GM.see?.(); });
  function shareText() { const S = st.stats; if (st.mode === 'over' || S.ab > 0) return '⚾ ミートを自分で当てる野球ゲームで、' + (st.mode === 'over' ? st.inn + '回 ' : '') + total() + '点！（' + S.ab + '打数' + S.h + '安打・最長' + S.maxStreak + '本つながった）ヒットをつないで点を取ろう。'; return '⚾ ミートカーソルを自分で動かして当てる野球ゲーム。3割バッターが続くと、1回に何点入る？ ヒットをつないで点を取ろう。'; }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }
  let rz = 0; window.addEventListener('resize', () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(() => { drawBars(); drawCurve(); drawAng(); drawHeat(); }); });

  // ---------- はじめる ----------
  function frame(dt) { if (!st.paused) tick(Math.min(0.05, dt)); if (chartDirty) { chartDirty = false; drawHeat(); } }
  ui(); labels(); runSim(20261217); setTimeout(heatStep, 300);
  const r3 = v => Math.round(v * 1000) / 1000;
  const outOf = (c, R) => ({ result: R.kind, text: R.text, v: r3(c.v * 3.6), angle: r3(c.ang), dir: r3(c.dir), type: R.type, dist: r3(R.F.dist), hang: r3(R.F.T), bases: R.n, runs: R.runs, fielder: R.fb ? FLD[R.fb.i].n : null, fieldedAt: R.fb ? r3(R.fb.t) : null });
  const mkB = b => (b || [0, 0, 0]).map(x => x ? { spd: K.RSPD, no: 9, col: '#f97316' } : null);
  Object.defineProperties(GM, Object.getOwnPropertyDescriptors({ K, CHS, PT, FLD, LV, BP, st, EX, KN, PART, tick, frame, ui, total, batter, fposAt, playBall, ballAt, movePos, flight, resolve, contactCalc, nextPitch, doSwing, trySwing, newGame, stopGame, kindOf, shareText, act, labels, flyDemo, a3, get TT() { return TT; } }));
  window.__t = {
    K, CHS, PT, FLD, SV, MIX, LV,
    // ミートの計算だけ（画面は変えない）。dx・dy は cm（dy は＋でしんが上）、timing は ms（−で早い）。ch：打順の番号（0〜8）、pitch：球種のキー、bases：[1,0,1] など、outs
    hit(o) { o = o || {}; const c = contactCalc({ dx: o.dx, dy: o.dy, timing: o.timing, ch: o.ch != null ? CHS[o.ch] : undefined, pt: o.pitch ? PT.find(p => p.k === o.pitch) : undefined, zt: o.zt }); if (!c.ok) return { result: 'miss', text: c.why === 'tip' ? 'かすっただけ' : '空振り', why: c.why }; return outOf(c, resolve(flight(c.v, c.ang, c.dir, c.zt), mkB(o.bases), o.outs || 0)); },
    // 打球を直接決める。v は時速km
    ball(o) { o = o || {}; const c = { v: (o.v == null ? 143 : o.v) / 3.6, ang: o.angle == null ? 14 : o.angle, dir: o.dir || 0 }; return outOf(c, resolve(flight(c.v, c.ang, c.dir, K.ZMID), mkB(o.bases), o.outs || 0)); },
    hitRate(o) { o = o || {}; return r3(hitRate(o.v == null ? 143 : o.v, o.angle == null ? 14 : o.angle, o.n)); },
    simInning(o) { const R = simInning(o); return { avg: R.avg, n: R.n, mean: r3(R.mean), exact: r3(R.exact), p0: r3(R.p0), exactP0: r3(R.exactP0), dist: R.dist.map(r3), hitRate: r3(R.hitRate), samples: R.samples }; },
    exact(avg, mix, go2) { const e = exactInning(avg, !!mix, go2 !== false); return { mean: r3(e.mean), p0: r3(e.p0) }; },
    pitchInfo(k) { const P = pitchInfo(PT.find(p => p.k === k) || PT[0], K.ZMID); return { T: r3(P.T), vp: r3(P.vp * 3.6), desc: r3(P.desc) }; },
    start(o) { o = o || {}; if (o.innings) st.inn = o.innings; if (o.level != null) st.lv = o.level; if (o.auto != null) { st.auto = !!o.auto; $('oAuto').checked = st.auto; } if (o.seed != null) { R0 = rng(o.seed); RA = rng(o.seed + 7); } newGame(); },
    stop() { stopGame(); },
    // 次の球を投げさせる（コースを決められる）→ ずれを決めてふる → 結果が出るまで進める
    swing(o) { o = o || {}; if (st.mode === 'idle' || st.mode === 'over') newGame(); let g = 0; while (st.mode === 'wait' && g++ < 5000) tick(0.01); if (st.mode !== 'windup' && st.mode !== 'pitch') return null; if (o.pitch || o.x != null || o.z != null) { const keep = st.auto; st.auto = false; nextPitch({ k: o.pitch, x: o.x, z: o.z }); st.auto = keep; } st.pitch.plan = null; while (st.mode === 'windup' && g++ < 9000) tick(0.01); const p = st.pitch, lv = LV[st.lv], tA = p.T * lv.slow + (o.timing || 0) * lv.slow / 1000; while (st.mode === 'pitch' && st.ts < tA - 0.002 && g++ < 99999) tick(0.002); if (o.take) { while (st.mode === 'pitch' && g++ < 99999) tick(0.01); return { result: st.last && st.last.text }; } st.cur.x = p.x + (o.dx || 0) * lv.mag / 100; st.cur.z = p.z + (o.dy || 0) * lv.mag / 100; doSwing({ dx: o.dx || 0, dy: o.dy || 0, timing: o.timing || 0 }); while ((st.mode === 'pitch' || st.mode === 'play') && g++ < 99999) tick(0.01); return { result: st.last && st.last.kind, text: st.last && st.last.text, v: st.last && st.last.v != null ? r3(st.last.v) : null, angle: st.last && st.last.ang != null ? r3(st.last.ang) : null }; },
    fly(o) { return flyDemo(o ? { v: o.v == null ? EX.v : o.v, ang: o.angle == null ? EX.ang : o.angle, dir: o.dir == null ? EX.dir : o.dir } : null); },
    // おてほん（自動）で、試合が終わるまで早送りする
    autoGame(o) { o = o || {}; this.start({ innings: o.innings || 3, level: o.level || 0, auto: true, seed: o.seed }); let g = 0; while (st.mode !== 'over' && g++ < 400000) tick(0.02); st.auto = false; $('oAuto').checked = false; ui(); return this.s; },
    set(o) { o = o || {}; if (o.calm != null) RM = !!o.calm; if (o.level != null) st.lv = o.level; if (o.avg != null) { EI.avg = o.avg; $('aAvg').value = Math.round(o.avg * 1000); } if (o.mix != null) EI.mix = !!o.mix; if (o.go2 != null) EI.go2 = !!o.go2; if (o.ex) { Object.assign(EX, o.ex); $('eV').value = EX.v; $('eA').value = EX.ang; $('eD').value = EX.dir; } ui(); labels(); if (o.avg != null || o.mix != null || o.go2 != null) runSim(o.seed); },
    pause(b) { st.paused = b !== false; },
    step(sec) { const n = Math.max(1, Math.round(sec * 100)); for (let i = 0; i < n; i++) tick(sec / n); drawField(); drawPad(); },
    heatDone() { return heatCol >= HV.length; },
    get s() { const S = st.stats; return { mode: st.mode, level: st.lv, innings: st.inn, inning: st.inning, outs: st.outs, balls: st.balls, strikes: st.strikes, bases: st.bases.map(b => b ? 1 : 0), runs: st.runs.slice(), total: total(), order: st.order, stats: Object.assign({}, S), avg: S.ab ? r3(S.h / S.ab) : null, last: st.last ? Object.assign({}, st.last) : null, pitch: st.pitch ? { k: st.pitch.pt.k, x: r3(st.pitch.x), z: r3(st.pitch.z), strike: st.pitch.strike, T: r3(st.pitch.T) } : null, cur: { x: r3(st.cur.x), z: r3(st.cur.z) }, marks: st.marks.length, calm: RM, sound: st.sound, auto: st.auto, banner: st.banner ? st.banner.text : null, cam: r3(cam.z), sim: EI.res ? { avg: EI.res.avg, mean: r3(EI.res.mean), exact: r3(EI.res.exact) } : null, ex: Object.assign({}, EX), share: shareText() }; },
  };
})();
